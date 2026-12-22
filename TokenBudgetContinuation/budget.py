from session import *
from boundary import refresh,observation
from supervision import Monitor
import signal
from collections import Counter
PILOT=ROOT.parent/'PilotResume211'
SOURCE='402ac394948477061acbfded70a647ccfc26139b809dde32778cc7e05171385e'
PICKS=[(19,1),(41,0),(57,2),(71,3),(126,0),(149,4),(171,4),(191,2),(207,4),(91,0),(161,0),(61,0)]
def readj(p):return json.loads(p.read_bytes())
def measure(x):
    text=x['raw_action']
    try:port.runner.parse_action(text);ok=True
    except port.runner.parse_action.__globals__['ActionValidationError']:ok=False
    r=x['reasoning_tokens']
    return dict(length=x['completion']=='length',visible=bool(text.strip()),executable=ok,reasoning=r,generated=x['output_tokens'],other=None if r is None else x['output_tokens']-r,latency_ms=x['latency_ms'])
def sources():
    inv=PILOT/'INTEGRATION_EXTENSION_MANIFEST.json'
    check(sha(inv.read_bytes())==SOURCE,'manifest')
    for n in ['REPLAY_INDEX.json','port.py','identity.py','FINANCIAL_AUDIT.json']:
        check(sha((PILOT/n).read_bytes())==readj(inv)['files'][n],'input')
    d=readj(PILOT/'REPLAY_INDEX.json')
    records={}
    for name in dict.fromkeys(r['origin'] for r in d):
        for line in (ROOT.parent/name/'LIVE_REQUEST_RECORDS.jsonl').read_bytes().splitlines():
            x=json.loads(line)
            k=x['position'],x['decision']
            check(k not in records,'duplicate')
            records[k]=x
    check(len(records)==1404,'grants')
    return d,records
def body(c,obs,cap):
    b=prepare(DB,C[c['config']],obs)
    b['provider']['quantizations']=[c['precision']]
    b['service_tier']=c['tier']
    check({k:v for k,v in b.items() if k!='messages'}==c['generation'],'generation')
    b['max_tokens']=cap
    return b
def compile_plan():
    d,records=sources()
    items=[]
    for j,(p,i) in enumerate(PICKS):
        c=CELLS[p-1]
        x=records[p,i]
        obs={k:d[p-1]['frames'][i][k] for k in port.runner.CONTRACT['public']}
        observation(obs)
        h=sha(encode(body(c,obs,256)))
        m=measure(x)
        check(h==x['payload'] and m['length']==(j<9) and m['executable']==(j>=9),'baseline')
        items.append((c,obs,dict(pilot=p,decision=i,source=h,mode=c['config'],scenario=c['scenario'],baseline=m)))
    targets=[]
    tiers=[]
    for cap in [2048,4096]:
        batch=[]
        for c,obs,_ in items:
            b=body(c,obs,cap)
            spec=resolve(DB,C[c['config']])[1]
            e=estimate(b,spec)
            raw=encode(b)
            rates=spec['pricing']
            n=e['input']*(nano(rates['prompt'])+nano(rates['input_cache_read']))+cap*nano(rates['completion'])
            batch.append((sha(raw),n,cap))
        eligible=max(v[1] for v in batch)<=LIMIT[cap]
        tiers.append(dict(cap=cap,eligible=eligible,min_nano=min(v[1] for v in batch),max_nano=max(v[1] for v in batch)))
        if eligible:targets.extend(batch)
    check(len(targets)==len(set(x[0] for x in targets))==24 and sum(x[1] for x in targets[:12])<=AVAILABLE,'scope')
    doc=dict(version=1,pilot=SOURCE,criteria='First ascending tier with all 12 nonblank, schema-valid and no length stops. No task outcomes. If none pass, no validated allowance.',contexts=[t[2] for t in items],tiers=tiers,targets=targets,ceiling_nano=AVAILABLE,per_request_nano=LIMIT)
    frozen=ROOT.parent/'TokenBudgetV1'/'PLAN.json'
    check(sha(frozen.read_bytes())=='f77279a448eb84fc70ac79887c381535b30d44b4fe56842b8af0e0cd89b3d751' and doc['contexts']==readj(frozen)['contexts'],'baseline')
    return items,targets,doc
def passes(group):
    return len(group)==len(PICKS) and all(r['visible'] and r['executable'] and not r['length'] for r in group)
def request(bank,adapter,item,pos,live):
    c,obs,base=item
    cap=bank.targets[pos-1][2]
    s=Session(bank,adapter,c)
    s.intact=lambda:sha(encode(body(c,obs,256)))==base['source']
    def admit(current):
        if live:
            provider.watch.wait(max(0,getattr(adapter,'next_allowed',0)-time.monotonic()))
            provider.watch.readiness()
        meta,room=refresh(adapter,c)
        spec,bound=route(c,meta,room,0)
        check(spec['max_completion_tokens']>=cap and current==obs and s.intact(),'context')
        b=body(c,obs,cap)
        e=estimate(b,spec)
        raw=encode(b)
        rates=spec['pricing']
        maximum=e['input']*(nano(rates['prompt'])+nano(rates['input_cache_read']))+cap*nano(rates['completion'])
        check(room*10**9>=HELD+40+sum(v[1] for v in bank.targets[pos-1:((pos-1)//12+1)*12]),'headroom')
        p=dict(id=secrets.token_hex(16),stage='TokenBudgetContinuation',experiment='sensitivity',run='budget-'+str(cap),plan=bank.plan,cell=c['cell_hash'],position=pos,config=c['config_hash'],cid=c['config'],model=c['model'],route=c['route'],reasoning=c['reasoning'],payload=sha(raw),mapping=bound,input=e['input'],output=cap,rates=rates,pricing_epoch=meta['utc_epoch'],maximum=maximum,exposure_nano=maximum,expires=min(int(time.time())+25,int(meta['utc_epoch'])+60),baseline=base['source'])
        if live:
            provider.watch.context=s.intact
            provider.watch.pulse('supervision',pos,dict(p,decision=0))
        return (raw,*bank.reserve(raw,p))
    s.admit=admit
    x=s.call(obs)
    check(x['billing_status']=='confirmed' and x['status']=='complete' and not x['refused'],'response')
    return dict(slot=pos,pilot=base['pilot'],decision=base['decision'],cap=cap,paid_nano=x['independent_nano'],**measure(x))
def live_run():
    items,targets,doc=compile_plan()
    check(encode(doc)==encode(readj(ROOT/'PLAN.json')) and readj(ROOT/'TEST.json')['plan']==sha(encode(doc)),'plan')
    bank=Bank()
    bank.targets=targets
    bank.plan=sha(encode(doc))
    watch=Monitor(PRIVATE);watch.enable();provider.watch=watch
    signal.signal(signal.SIGINT,lambda *_:setattr(watch,'closed',True))
    adapter=Wire();adapter.spacing=30
    results=[];started=False;reason='interrupted'
    try:
        watch.pulse('start')
        (PRIVATE/'consumed').open('x').close()
        provider._active=True
        bank.start();started=True
        for pos in range(1,len(targets)+1):
            if pos==13 and sum(r['paid_nano'] for r in results)+sum(t[1] for t in targets[12:])>AVAILABLE:
                reason='insufficient full tier budget';break
            item=items[(pos-1)%len(items)]
            result=request(bank,adapter,item,pos,True)
            results.append(result)
            save('MEASUREMENTS.json',results)
            if pos%len(items)==0:
                print('Tier',result['cap'],len(results),flush=True)
                if passes(results[-len(items):]):reason='criteria met';break
        else:reason='eligible tiers exhausted'
    except BaseException as exc:
        reason=type(exc).__name__+(' '+str(exc)[:70] if isinstance(exc,Blocked) else '')
    finally:
        watch.closed=True;watch.health.stop.set();provider._active=False
        if started:bank.finish()
        save('EXIT.json',dict(reason=reason,completed=len(results),worker=os.getpid(),enabled=False))
        (PRIVATE/'done').touch()
        print(reason)
if __name__=='__main__' and sys.argv[1:]==['--live']:live_run()
