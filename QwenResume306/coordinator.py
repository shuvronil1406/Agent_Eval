from session import *
from boundary import observation,refresh
from supervision import Monitor
from concurrent.futures import ThreadPoolExecutor
from collections import Counter,deque
import threading,signal,math,statistics
W=ROOT.parent
R=W/'PrincipalResults'
def readj(p):return json.loads(p.read_bytes())
def filehash(p):return sha(p.read_bytes())
def csvrows(p):
    with p.open(encoding='utf8') as f:return list(csv.DictReader(f))
auth=readj(ROOT/'AUTH.json')
def schedule():
    check(filehash(R/'SCHEDULE.csv')==auth['parent']=='6c29e9093288dadda54c89909e6a3bd0778795431a3ea51c43b8f19b05b03448','parent')
    check(filehash(ROOT/'SCHEDULE.csv')==auth['schedule'] and filehash(R/'COMPATIBILITY.csv')==auth['compat'] and filehash(R/'CONFIGURATIONS.json')==auth['config'],'schedule')
    check(filehash(W/'QWEN_FIVE_WORKERS.md')==auth['authorization'] and filehash(R/'PLAN.json')==auth['plan'],'auth')
    rows=csvrows(ROOT/'SCHEDULE.csv')
    check(rows==[r for r in csvrows(R/'SCHEDULE.csv') if r['config_id'] in ('M4','M5')],'subset')
    check(len(rows)==len(set(r['episode_id'] for r in rows))==720 and all(r['repetition']=='1' and r['launch_eligible']=='False' for r in rows),'scope')
    check(Counter((r['config_id'],r['split']) for r in rows)=={(c,s):n for c in ['M4','M5'] for s,n in [('held-out',240),('pilot-exposed',120)]},'split')
    check(len(set(r['scenario'] for r in rows))==18 and all(len(set(t['scenario'] for t in rows[j:j+40]))==1 for j in range(0,720,40)),'scenario')
    check(all(set((r['config_id'],r['level']) for r in rows if r['task']==t)=={(c,'L'+str(i)) for c in ('M4','M5') for i in range(5)} for t in set(x['task'] for x in rows)),'matched')
    return rows
def cell(r,pos,stage):
    cid=r['config_id'];cfg=CONFIGS[cid]
    c=dict(r,config=cid,config_hash=C[cid]['hash'],principal_hash=cfg['hash'],order=pos,worker=(pos-13)%5+1,stage=stage,matched_unit=r.get('scenario','compat'),reasoning=cfg['mode'],generation=cfg['generation'],canonical=cfg['canonical'],route=cfg['route'],model=cfg['model'])
    c['delivery']=stage=='QP306' or r.get('delivery',False)
    c['generation']=dict(c['generation'],stream=c['delivery'])
    c['cell_hash']=digest(c)
    return c
def body(c,obs):
    observation(obs)
    b=prepare(DB,C[c['config']],obs)
    b['provider']['quantizations']=['fp8'];b.update(service_tier='default',max_tokens=2048,stream=c['delivery'])
    check({k:v for k,v in b.items() if k!='messages'}==c['generation'],'generation')
    return b
def valid(x):
    check(x['status']=='complete' and x['billing_status']=='confirmed' and x['independent_nano']==nano(x['reported_usd']) and x['output_tokens']<=2048 and x['measurement']=='native','billing')
    check(x['independent_reasoning']==x['reasoning_tokens'] and (x['reasoning_tokens']>0)==(x['cid']=='M5'),'mode')
    check(x['completion']=='stop' and x['raw_action'].strip() and not x['refused'],'compatibility')
    port.runner.parse_action(x['raw_action'])
def matrix():
    rows=[r for r in csvrows(R/'COMPATIBILITY.csv') if r['config_id'] in ('M4','M5')]
    d=readj(W/'PilotResume211/REPLAY_INDEX.json')
    contexts={};old=[];pending=[]
    with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as db:
        for r in rows:
            p,i=int(r['source_pilot']),int(r['decision'])
            check(CELLS[p-1]['task'][:2] in ('C1','A3','F1','B1','D2','E2'),'pilot context')
            f=d[p-1]['frames'][i]
            obs={k:f[k] for k in port.runner.CONTRACT['public']}
            c=cell(dict(r,expected=r['request_sha256']),len(pending)+1,'QHM')
            check(sha(encode(body(c,obs)))==c['expected'],'exact')
            if r['evidence']=='pending':
                contexts[c['order']]=obs;pending.append(c)
            else:
                rec=db.execute("select record,actual from attemptsbudgetext join provider_grants using(id) where payload=? and state='confirmed'",(c['expected'],)).fetchall()
                check(len(rec)==1,'reuse');x=json.loads(rec[0][0]);valid(x)
                check(x['independent_nano']==rec[0][1] and x['cid']==c['config'],'prior')
                old.append(c['expected'])
    check(len(set(old))==12 and len(pending)==12 and all(len({r['context_sha256'] for r in rows if r['config_id']==cfg})==12 for cfg in ('M4','M5')),'matrix')
    check(sum(int(c['conditional_nano']) for c in pending)<=36000000,'calibration')
    return pending,contexts,old
def proposal(c,obs,meta,room,plan,decision):
    spec,bound=route(c,meta,room,0)
    b=body(c,obs);raw=encode(b);e=estimate(b,spec);rates=spec['pricing']
    maximum=e['input']*(nano(rates['prompt'])+nano(rates['input_cache_read']))+2048*nano(rates['completion'])
    if c['stage']=='QHM':check(sha(raw)==c['expected'],'calibration request')
    e['input']=len(raw)+e['framing']
    check(e['input']+2048<=spec['context_length'] and (not spec.get("max_prompt_tokens") or e["input"]<=spec["max_prompt_tokens"]),"context")
    maximum=e['input']*(nano(rates['prompt'])+nano(rates['input_cache_read']))+2048*nano(rates['completion'])
    return raw,dict(id=secrets.token_hex(16),stage=c['stage'],experiment=c['stage'],run=c['episode_id'],plan=plan,cell=c['cell_hash'],position=c['order'],worker=c['worker'],config=c['config_hash'],cid=c['config'],model=c['model'],route=c['route'],reasoning=c['reasoning'],payload=sha(raw),mapping=bound,input=e['input'],output=2048,rates=rates,pricing_epoch=meta['utc_epoch'],maximum=maximum,exposure_nano=maximum,expires=min(int(time.time())+25,int(meta['utc_epoch'])+60),decision=decision)
from pace import Pace as Limiter,eligible
class Coordinator:
    def __init__(self,b,watch):
        self.b=b;self.watch=watch;self.live=b._scope=='actual'
        self.limit=Limiter();self.stop=threading.Event();self.meta=None;self.lock=threading.RLock()
        self.queue=[];self.inflight=0;self.peak=0;self.history=[];self.failures=[];self.losses=Counter();self.drain=False;self.rejections=[21,27]
        self.gate=threading.Lock();self.pending=set()
    def freeze(self,h):
        with self.gate:self.pending.add(h)
    def unfreeze(self,h):
        with self.gate:self.pending.discard(h)
    def permit(self):
        while True:
            self.check()
            if self.gate.acquire(timeout=.15):
                if not self.pending:return
                self.gate.release()
            self.pause(.15)
    def check(self):
        check(not self.stop.is_set() and time.time()<self.b.expires,'cancelled')
        if self.live:self.watch.check()
    def pause(self,seconds):
        if self.live:self.watch.wait(seconds)
        else:time.sleep(.005)
    def begin(self,cells):
        self.check()
        check(not self.queue and not self.inflight,'wave overlap')
        for c in cells:self.b.claim(c)
        self.queue=[c['order'] for c in cells];self.persist()
    def abort(self,e):
        self.stop.set()
        self.failures.append(str(e)[:120] if isinstance(e,Blocked) else type(e).__name__)
    def persist(self):
        if not self.live:return
        with self.lock:
            state=dict(queue=self.queue,active=self.inflight,prior_and_new=self.rejections,transport=dict(self.losses),pace=self.limit.state(),plan=self.b.plan,stamp=time.time())
            tmp=ROOT/'queue.tmp'
            tmp.write_bytes(encode(state))
            for attempt in range(30):
                try:os.replace(tmp,ROOT/'QUEUE.json');break
                except PermissionError:
                    if attempt==29:raise
                    time.sleep(.04)
    def headers(self,r):
        with self.gate,self.lock:
            self.limit.headers(r)
            if r.status==429:self.epoch=-1
            self.persist()
        if r.status not in (200,429):self.stop.set()
    def before_send(self):
        self.check()
        self.start=time.monotonic()
    def sent(self,q):
        with self.lock:
            check(self.queue[0]==q['position'],'turn')
            self.limit.window.append((time.monotonic(),q['input']+2048))
            self.inflight+=1;self.peak=max(self.peak,self.inflight)
            self.queue.append(self.queue.pop(0));self.persist()
            return dict(sent_at=time.time(),in_flight=self.inflight,allowed=self.limit.limit)
    def admit(self,s,obs):
        c=s.cell;pos=c['order'];started=time.monotonic()
        while True:
            self.check()
            if self.limit.reason:raise Blocked(self.limit.reason)
            with self.lock:
                ready=self.queue[0]==pos and self.inflight<self.limit.limit
            if ready:break
            time.sleep(.04)
        estimate_tokens=len(encode(body(c,obs)))+192+2048
        if self.live:
            while True:
                self.check()
                with self.lock:
                    if self.limit.reason:raise Blocked(self.limit.reason)
                    delay=self.limit.wait_for(estimate_tokens)
                if delay<=0:break
                self.pause(min(.25,delay))
            self.permit();self.gate.release()
            self.watch.readiness()
            if self.limit.congested and not self.limit.stable:self.meta=None
        if not self.meta or not 0<=time.time()-self.meta[0]['utc_epoch']<25 or (self.live and self.epoch!=self.watch.health.epoch):
            for attempt in range(3):
                try:
                    self.meta=refresh(s.adapter,c);break
                except Blocked as e:
                    if attempt==2 or getattr(e,'category','') not in ('network','os_error','unreachable','timeout','service','stale'):raise
                    self.pause(5*2**attempt)
            if self.live:self.epoch=self.watch.health.epoch
            self.b.room=int(self.meta[1]*10**9)
        raw,p=proposal(c,obs,*self.meta,self.b.plan,len(s.rows))
        check(s.intact(),'context')
        if self.live:
            s.adapter.prepare()
            self.watch.context=s.intact
            self.watch.pulse('supervision',p['position'],p)
            check(s.intact(),'context')
        self.check()

        if self.live:
            self.gate.acquire()
            if self.limit.reason or estimate_tokens>self.limit.tpm:
                self.gate.release()
                raise Blocked(self.limit.reason or 'quota')
            if self.pending or self.limit.wait_for(estimate_tokens)>0 or self.inflight>=self.limit.limit:
                self.gate.release()
                s.adapter.close()
                self.meta=None
                return self.admit(s,obs)
            s.adapter.locked=True
        s.pace_ms=round(1000*(time.monotonic()-started),2)
        return (raw,*self.b.reserve(raw,p))
    def process(self,s,obs):
        s.adapter.telemetry={}
        try:
            x=Session.call(s,obs)
            check(x['billing_status']=='confirmed' and x['status']=='complete','settlement')
            if self.live:
                check(s.intact(),'context after reconciliation')
                self.unfreeze(x['generation_hash'])
                with self.lock:self.limit.success();self.persist()
            return x
        except BaseException as exc:
            row=s.rows[-1] if s.rows else {}
            if row.get('bounded_rate') and row.get('http')==429 and row['billing_status']=='uncertain':
                with self.lock:
                    pos=s.cell['order']-12 if s.cell['stage']=='QP306' else 'diagnostic'
                    self.limit.block_until=max(self.limit.block_until,time.monotonic()+max(60,row.get('retry_after_seconds',0)))
                    if self.limit.reason:self.abort(Blocked(self.limit.reason))
                    self.rejections.append(pos);s.lost=True;self.persist()
                raise
            if s.cell['stage']=='QP306' and row.get('billing_status')=='uncertain' and row.get('sent_at') and not row.get('http') and row.get('http_status') in (None,200) and row.get('exception_type') in ('RemoteDisconnected','TimeoutError','ConnectionResetError','ConnectionAbortedError','SSLEOFError','IncompleteRead'):
                with self.lock:
                    key=(s.cell['order']-13)//40
                    self.losses[key]+=1;self.limit.limit=1
                    if self.losses[key]>=2 or sum(self.losses.values())>=3:self.drain=True
                    s.lost=True
                raise
            self.abort(exc);raise
        finally:
            with self.lock:
                if self.live:s.adapter.unlock();s.adapter.close()
                if s.adapter.telemetry:
                    self.inflight-=1
                    self.history.append((s.cell['order'],time.time(),s.adapter.telemetry))
    def episode(self,c,root,adapter):
        s=Session(self.b,adapter,c);adapter.turn=self
        s.admit=lambda obs:self.admit(s,obs)
        s.call=lambda obs:self.process(s,obs)
        try:
            if c['stage']=='QHM':
                obs=self.contexts[c['order']]
                s.intact=lambda:sha(encode(body(c,obs)))==c['expected']
                x=s.call(obs)
                if self.live:check(x['streamed']==c['delivery'] and x['protocol']=='h2' and x['phase']=='complete' and x['completion'] and x['measurement']=='native' and x['independent_reasoning']==x['reasoning_tokens'],'transport acceptance')
                self.b.end(c,c['expected'],None)
                return dict(position=c['order'],latency=x['latency_ms'],charge=x['independent_nano'],concurrency=x['in_flight'],config=c['config'],reasoning=x['reasoning_tokens'],stream=c['delivery'],valid=True)
            path=root/c['episode_id']
            task=port.runner.TASKS[c['task']]
            check(task['seed']==int(c['seed']) and task['trial']==1 and task['max_decisions']==12,'task')
            if not self.live:check(task['split']=='pilot','fixture split')
            from contextlib import ExitStack
            with ExitStack() as stack:
                for trial in range(3):
                    self.check()
                    try:
                        browser=stack.enter_context(port.runner.Browser());break
                    except Exception:
                        if trial==2:raise
                        self.pause(2**trial)
                outcome=port.episode(browser,task,c['level'],s,path)
            ev=port.recording(path)
            if getattr(s,'lost',False):
                check(ev[-1]['event_type']=='run_interrupted' and len(s.rows)-1==sum(e['event_type']=='action_executed' for e in ev),'prefix')
                self.b.end(c,(path/'seal').read_text(),None)
                self.check()
                return dict(position=c['order'],id=c['episode_id'],attempts=len(s.rows),objective=None,censored=True)
            check(ev[-3]['objective_success']==outcome,'objective')
            self.b.end(c,(path/'seal').read_text(),outcome)
            check(outcome is not None and 1<=len(s.rows)<=12 and len(s.rows)==sum(e['event_type']=='action_executed' for e in ev),'incomplete')
            return dict(position=c['order'],id=c['episode_id'],attempts=len(s.rows),objective=outcome)
        except BaseException as e:
            self.abort(e);raise
        finally:
            with self.lock:self.queue.remove(c['order']);self.persist()
    def wave(self,cells,root,factory):
        check(not self.drain,"transport threshold")
        self.begin(cells)
        with ThreadPoolExecutor(max_workers=5) as pool:
            futures=[pool.submit(self.episode,c,root,factory()) for c in cells]
            for f in futures:f.add_done_callback(lambda f:self.abort(f.exception()) if f.exception() else None)
            return [f.result() for f in futures]
