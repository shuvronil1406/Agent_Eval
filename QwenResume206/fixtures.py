from coordinator import *
from unittest.mock import patch
import socket
class Fake:
    def metadata(self):
        x=readj(W/'Stage6B31/METADATA.json')
        return dict(x,utc_epoch=time.time(),catalog=dict(x['catalog'],verified_epoch=time.time())),Decimal(10)
    def send(self,b,raw,q,t):
        b.take(raw,q,t)
        self.telemetry=self.turn.sent(q)
        time.sleep(.12)
        g='gen-test-'+str(q['slot'])
        self.record=dict(id=g,model=q['mapping']['canonical'],provider_name="DeepInfra",total_cost=".00001",service_tier="default",native_tokens_reasoning=int(q['cid']=='M5'))
        return 200,dict(id=g,provider="DeepInfra",model=q["model"],usage=dict(prompt_tokens=40,completion_tokens=10,total_tokens=50,cost=".00001",completion_tokens_details=dict(reasoning_tokens=int(q["cid"]=="M5"))),choices=[dict(message=dict(content=json.dumps(dict(action="wait" if q['decision']==0 else "finish"))),finish_reason="stop")]),None
    def bill(self,g):return self.record
def init(folder,cells):
    b=Bank(folder/'fixture.sqlite');b.expires=time.time()+1000;b.plan='fixture'
    b.cells={c['order']:c for c in cells};b.room=10**10;b.start()
    if cells[0]['stage']=='QP206':
        with b.tx() as db:db.execute("update qrunr13 set state='QP206'")
    a=Coordinator(b,None);a.limit.limit=5
    return b,a
def reject(fn,*args):
    try:fn(*args)
    except Blocked:return True
    return False
def test():
    from run import checkpoint
    rows=schedule()
    comp,ctx,reuse=matrix()
    comp=comp[:2]
    group=[cell(r,i+1,'QP206') for i,r in enumerate([r for r in rows if r['split']=='pilot-exposed'][::5][:5])]
    check(len(set(c['task'] for c in group))>=2,'diverse')
    traces=[]
    for workers in (1,5):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);b,a=init(root,group)
            for i in range(0,5,workers):a.wave(group[i:i+workers],root,Fake)
            check(len(a.history)==10,'count')
            t=[]
            for c in group:
                path=root/c['episode_id']
                e=port.recording(path)
                check(e[0]['task_id']==c['task'] and e[0]['condition']==c['level'] and not e[2]['history'] and e[-1]['event_type']=='run_completed','isolation')
                t.append([{k:v for k,v in x.items() if k in 'visible_state history raw_action proposed_action parse_error parsed_action trigger decision_kind final_action executed_action dispatch_success public_delta class objective_success cause'.split()} for x in e])
            checkpoint(b,group,root)
            traces.append(digest(t));b.finish()
            with (path/'events.jsonl').open('ab') as f:f.write(b'{}\n')
            try:port.recording(path)
            except Exception:pass
            else:raise AssertionError('report drift')
    class Lost(Fake):
        def send(self,b,raw,q,t):
            b.take(raw,q,t)
            self.telemetry=self.turn.sent(q)
            import http.client
            raise http.client.RemoteDisconnected()
    with TemporaryDirectory() as t:
        b,a=init(Path(t),group)
        result=a.wave(group[:1],Path(t),Lost)
        assert result[0]['censored'] and a.limit.limit==1 and not a.stop.is_set()
        a.wave(group[1:2],Path(t),Fake)
        checkpoint(b,group[:2],Path(t))
        adapters=iter([Lost(),Fake(),Fake()])
        result=a.wave(group[2:],Path(t),lambda:next(adapters))
        assert result[0]['censored'] and all(x['attempts']==2 for x in result[1:]) and a.drain and not a.stop.is_set()
        checkpoint(b,group,Path(t))
        assert reject(a.wave,group[2:3],Path(t),Lost)
        b.finish()
    check(traces[0]==traces[1],'equivalence')
    with TemporaryDirectory() as t:
        b,a=init(Path(t),comp);a.contexts=ctx
        for j in range(0,1,5):a.wave(comp[:1],Path(t),Fake)
        checkpoint(b,comp[:1],Path(t))
        check(len(a.history)==1,'compat')
        b.finish()
    with TemporaryDirectory() as t:
        b,a=init(Path(t),comp)
        def race(fn,args):
            with ThreadPoolExecutor(5) as pool:results=list(pool.map(lambda _:reject(fn,*args),range(5)))
            check(sum(results)==4,'race')
        race(b.claim,(comp[0],))
        meta,room=Fake().metadata()
        raw,p=proposal(comp[0],ctx[1],meta,room,b.plan,0)
        check(reject(b.reserve,raw,dict(p,pricing_epoch=time.time()-61)),'stale')
        check(reject(b.reserve,raw+b' ',p),'payload')
        b.room=HELD+40+p['maximum']
        q,tok=b.reserve(raw,p);race(b.take,(raw,q,tok))
        b.claim(comp[1])
        raw2,p2=proposal(comp[1],ctx[2],meta,room,b.plan,0)
        check(reject(b.reserve,raw2,p2),'aggregate')
        check(reject(b.start) and reject(b.take,raw,q,tok),'restart')
        with b.tx() as db:check(b.totals(db,'QHM')==(1,0,p['maximum']),'liability')
        a.stop.set();check(reject(a.check),'cancel')
        b.finish()
    l=Limiter();l.limit=5
    class R:
        status=429
        def getheader(self,k):return '90' if k=='Retry-After' else None
    l.headers(R())
    check(l.limit==1 and l.wait_for(1)>89,'429')
    for k in ('rpm','tpm'):
        l=Limiter();setattr(l,k,1);l.window.append((time.monotonic(),1));check(l.wait_for(1)>59,'quota')
    save('OFFLINE.json',dict(simulated=True,parallel_workers=5,trace_hashes=traces,fixture_tasks=[c['task'] for c in group],pilot_only=True,compatibility_inputs=1,prior_matches=len(reuse),schedule_count=len(rows),passed=['isolated state','serial parallel parity','claim and grant races','aggregate cap','stale','429','request and token limiter','cancellation','crash holds','report tampering']))
if __name__=='__main__':
    orig=socket.socket.connect
    def local(self,x):
        if x[0] not in ('127.0.0.1','::1'):raise AssertionError('external network')
        return orig(self,x)
    with patch.object(socket.socket,'connect',local):test()
