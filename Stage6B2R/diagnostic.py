"""Sequential, one-shot diagnostic bridge. Production has no approved entry."""
from admission_v2 import *
import time,sqlite3,http.client,threading
from uuid import uuid4
from authority import Authority,PROJECT,APPROVED
from transport import Credential,Blocked,decode,registry,payload,fingerprint,usage
from gateway import mock_profile,usd
from episode import runner,episode,recording

class Connector:
    def __init__(self,authority,fixture_wire=None):
        self.a=authority
        self.fixture=fixture_wire
    def exchange(self,r,b,grant):
        raw=encode(b)
        need(sha(raw)==r['payload'])
        if self.fixture is not None:
            need(self.a._scope=='fixture')
            return self._post(raw,None,r,grant)
        need(type(self.a) is Authority and APPROVED.get(r['id'])==digest(r))
        # No production entry exists at this revision. No HTTP before consumption.
        import provider_auth
        key=os.environ.pop(provider_auth.KEY_NAME,None) or provider_auth._read(ROOT.parent/'Stage6A/.env')
        need(bool(key))
        return self._post(raw,key,r,grant)
    def _post(self,raw,key,r,grant):
        need(type(raw) is bytes and sha(raw)==r['payload'])
        need((key is None)==(self.a._scope=='fixture'))
        self.a.consume(r,json.loads(raw),grant)
        if key is None:
            need(self.fixture is not None and self.a._scope=='fixture')
            conn=self.fixture()
            headers={"Content-Type":"application/json"}
        else:
            # Authentication and actual connection creation only in exchange.
            need(type(self.a) is Authority and bool(APPROVED))
            conn=http.client.HTTPSConnection("openrouter.ai",timeout=25)
            headers={"Content-Type":"application/json","Authorization":"Bearer "+key}
        try:
            conn.request("POST","/api/v1/chat/completions",raw,headers)
            res=conn.getresponse()
            data=res.read(2000001)
            need(len(data)<=2000000 and (key is None or key.encode() not in data))
            body=json.loads(data,parse_float=Decimal)
            need(key is None or key not in json.dumps(body,default=str))
            return res.status,body
        finally:conn.close()

class Session:
    def __init__(self,authority,estimator,wire,reconcile,folder,rates,limits):
        self.a=authority
        self.mock=authority._scope=='fixture'
        need(self.mock==estimator.fixture and self.mock==(wire is not None))
        if not self.mock:need(type(authority) is Authority and bool(APPROVED))
        self.est=estimator
        self.mode='simulated_diagnostic' if self.mock else 'live_diagnostic'
        self.ledger=self
        self.experiment='6B.2'
        self.identity=dict(experiment_id=self.experiment,run_id=uuid4().hex,config_id='qwen-none')
        self.folder=folder
        folder.mkdir(exist_ok=False)
        self.conn=Connector(authority,wire)
        self.reconcile=reconcile
        self.rates=list(rates)
        self.limits=limits
        self.history=[]
        self.emit=lambda e:None
        self.lock=threading.Lock()
        self.stop=False
        self.profile=self.config('none')
    def config(self,effort):
        p=mock_profile(registry()['qwen-'+effort])
        p.update(provider=ROUTE,provider_label='Chutes',pricing=self.rates,status='mock' if self.mock else 'verified')
        p['hash']=fingerprint({k:v for k,v in p.items() if k!='hash'})
        return p
    def snapshot(self):
        rows=self.a.monitor()
        confirmed=sum(x['actual'] or 0 for x in rows)
        pending=sum(x['maximum'] for x in rows if x['state'] in ('pending','uncertain'))
        return dict(approved_usd=usd(20000000),posted_usd=usd(confirmed),remaining_usd=usd(max(0,20000000-confirmed-pending)),reserved_usd=usd(pending),pending_usd=usd(pending))
    def save(self,row):
        with (self.folder/'journal.jsonl').open('ab') as f:
            f.write(encode(row)+b'\n')
            f.flush()
            os.fsync(f.fileno())
        self.emit(row.copy())
    def call(self,obs=None):
        with self.lock:
            if self.stop:raise Blocked("stopped")
            if len(self.history)>=4:raise Blocked("integration_budget")
            self.stop=True
            try:return self.once(obs)
            except Blocked:raise
            except Exception:pass
            raise Blocked("financial_or_transport_hold")
    def once(self,obs):
        slot=len(self.history)+1
        item=PLAN[slot-1]
        b=json.loads(encode(item['body']))
        if slot<=2:
            need(obs is None and digest(b)==item['candidate_serialization_sha256'])
        else:
            need(obs is not None)
            b['messages']=payload(self.profile,obs)['messages']
        cfg=self.config(b['reasoning']['effort'])
        est=self.est.estimate(b)
        amounts=cost(est,self.rates)
        containment(*self.limits,amounts['maximum'])
        r=dict(id='diagnostic-'+str(slot),stage='6B.2',experiment=self.experiment,run=self.identity['run_id'],
            config=cfg['hash'],route=ROUTE,model=MODEL,payload=digest(b),expires=int(time.time())+60,
            verified=True,input=est['input'],output=256,rates=self.rates,maximum=amounts['maximum'],
            headroom=[self.limits[2],self.limits[1],self.limits[1],20000000,20000000,20000000])
        if self.mock:self.a._plans[r['id']]=digest(r)
        grant=self.a.reserve(r,b)
        row=dict(request_id=r['id'],request_hash=r['payload'],status='reserved',mode=self.mode,
            remaining_requests=4-slot,estimate=est,estimated_nano=amounts['estimated'],estimate_max_usd=usd(r['maximum']),
            input_bound=r['input'],reasoning_requested=cfg['reasoning'],route=ROUTE,model=MODEL,
            simulated_usd=None,confirmed_usd=None,billing_status='uncertain')
        self.save(row)
        start=time.monotonic()
        try:
            status,body=self.conn.exchange(r,b,grant)
            scrub=Credential()
            need(scrub.safe(json.dumps(body,default=str)))
            row.update(usage(body))
            out=decode(status,body,cfg,scrub)
            row.update(out)
            report=self.reconcile(out.copy())
            need(report['generation']==out['response_id'])
            row['reconciled_nano']=nano(report['cost'])
            if nano(report['cost'])<=r['maximum'] and report['route']==ROUTE and report['model']==MODEL:
                # A contradictory amount must keep the ledger on hold across restarts.
                need(out['reported_usd'] is not None and Decimal(str(report['cost']))==Decimal(out['reported_usd']))
            self.a.settle(r['id'],report)
            row['simulated_usd' if self.mock else 'confirmed_usd']=str(report['cost'])
            row.update(billing_status='confirmed',status='complete')
            row.update(compare(est,out,report,r['maximum']))
            if slot<=2:
                ob=json.loads(b['messages'][1]['content'])
                action,error,_,_=runner.decide('L0',out['raw_action'],ob,[])
                row.update(parse_error=error,parsed_action=None if error else action.to_dict())
                need(not error)
            self.stop=False
            return out
        finally:
            if self.stop:
                row['status']='halted'
                row['billing_status']=self.a.monitor()[-1]['state']
            row['latency_ms']=round(1000*(time.monotonic()-start),2)
            self.history.append(row)
            self.save(row)
    def browser(self,browser,listener=lambda e:None):
        need(len(self.history)==2 and not self.stop)
        try:return episode(browser,runner.TASKS['F1-1'],'L0',self,self.folder/'browser',listener)
        finally:self.stop=True


