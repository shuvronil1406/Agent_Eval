from coordinator import *
def checkpoint(b,cells,folder):
    with b.tx() as d:
        stage=cells[0]['stage']
        n,paid,hold=b.totals(d,stage)
        uncertain=d.execute("select count(*),coalesce(sum(maximum),0) from provider_grants where stage=? and state='uncertain'",(stage,)).fetchone()
        check(hold==uncertain[1] and (not hold or stage=='QP21'),'hold')
        settled=n-uncertain[0]
        check(tuple(d.execute("select count(*),sum(g.actual),count(distinct g.generation) from provider_grants g join qreqr7 r using(id) join resolutionqwtrialr7 v using(id) where g.stage=? and g.state='confirmed' and g.actual=v.actual and g.consumed=1 and r.record is not null",(stage,)).fetchone())==(settled,paid,settled),'ledger')
        check(d.execute('select count(*) from dispatchqwtrialr7').fetchone()[0]==(settled if stage=='QP21' else 0),'release')
        for c in cells:
            pos=c['order']
            ep,h,v=d.execute('select episode,seal,outcome from qclaimr7 where pos=? and ended is not null',(pos,)).fetchone()
            check(ep==c['episode_id'],'claim')
            records=[json.loads(r[0]) for r in d.execute('select record from qreqr7 where pos=? order by decision',(pos,))]
            check(1<=len(records)<=12 and all(x['decision']==i and x['run']==ep and ((x['billing_status']=='confirmed' and x['independent_nano']==nano(x['reported_usd'])) or (i==len(records)-1 and json.loads(v)==None and x['billing_status']=='uncertain')) for i,x in enumerate(records)),'receipts')
            if stage=='QDX':
                check(len(records)==1 and h==records[0]['payload']==c['expected'],'validation');check(records[0]['status']=='complete','incomplete')
            else:
                path=folder/ep;ev=port.recording(path)
                check((path/'seal').read_text()==h and ev[0]['task_id']==c['task'] and ev[0]['condition']==c['level'] and (ev[-1]['event_type']=='run_interrupted' if json.loads(v)==None else ev[-3]['objective_success']==json.loads(v)) and len(records)-int(json.loads(v)==None)==sum(e['event_type']=='action_executed' for e in ev),'replay')
        return dict(attempts=n,nano=paid,held=hold)
prior=W/'QwenTransport'
def handoff():
    check(filehash(prior/'RUN_MANIFEST.json')==auth['link4'],'prior')
    proof=readj(prior/'independent-4.json')
    qualified=readj(prior/'QUALIFIED.json')
    check((qualified['verified'],qualified['M4'],qualified['M5'])==(22,10,12),'qualification')
    with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as db:
        check(db.execute('select * from qrunr4').fetchone()==(auth['link4'],'closed'),'closed')
        total=0
        for slot,r,g,state,v in db.execute("select slot,record,generation,state,actual from qreqr4 join provider_grants using(id) order by slot"):
            x=json.loads(r)
            check(x['generation_hash']==sha(g.encode()) and x['http']==200,'generation')
            if slot==1:
                valid(x);check(v==1405480,'qualification charge');continue
            if slot==10:
                check(proof['generation_hash']==x['generation_hash'] and proof['verified'] and state=='uncertain' and v is None,'independent')
                v=proof['nano']
            else:check(state=='confirmed' and v==x['independent_nano'],'charge')
            check(v==nano(x['reported_usd']),'amount');total+=v
        check(total==3000760 and db.execute('select count(*) from dispatchqwtrialr4').fetchone()[0]==8,'prior total')
        for i,r in enumerate(schedule()[:5],13):
            path=prior/'.private'/r['episode_id']
            check(port.recording(path)[-1]['event_type']=='run_interrupted' and db.execute('select seal from qclaimr4 where pos=?',(i,)).fetchone()[0]==(path/'seal').read_text(),'prefix')
        check(db.execute('select * from qrunr5').fetchone()==(auth['link5'],'closed'),'prior closed')
        for i,r in enumerate(schedule()[5:15],18):
            path=W/'QwenContinuous/.private'/r['episode_id']
            check(port.recording(path)[-1]['event_type'] in ('run_completed','run_interrupted') and db.execute('select seal from qclaimr5 where pos=?',(i,)).fetchone()[0]==(path/'seal').read_text(),'prefix')
        check(db.execute('select * from qrunr6').fetchone()==(auth['link6'],'closed'),'prior closed')
        for i,r in enumerate(schedule()[15:20],28):
            path=W/'QwenStable/.private'/r['episode_id']
            check(port.recording(path)[-1]['event_type'] in ('run_completed','run_interrupted') and db.execute('select seal from qclaimr6 where pos=?',(i,)).fetchone()[0]==(path/'seal').read_text(),'prefix')
def probes():
    replay=readj(W/'PilotResume211/REPLAY_INDEX.json')
    cells=[];obs={}
    with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as db:
        for pos,(pilot,mode) in enumerate([(31,'M4'),(151,'M5'),(31,'M4'),(151,'M5'),(71,'M4'),(101,'M5'),(171,'M4'),(231,'M5')],25):
            task=CELLS[pilot-1]['task']
            check(port.runner.TASKS[task]['split']=='pilot','split')
            f=replay[pilot-1]['frames'][0]
            obs[pos]={k:f[k] for k in port.runner.CONTRACT['public']}
            r=dict(delivery=pos>=27,episode_id='DX-'+str(pos),source_pilot=pilot,config_id=mode,task=task)
            payload=sha(encode(body(cell(r,pos,'QDX'),obs[pos])))
            check(not db.execute("select 1 from provider_grants where payload=? and state='uncertain'",(payload,)).fetchone(),'prior hold')
            base=encode(body(cell(dict(r,delivery=False),pos,'QDX'),obs[pos]))
            check(not db.execute("select 1 from provider_grants where payload=? and state='uncertain'",(sha(base),)).fetchone(),'prior uncertain')
            cells.append(cell(dict(r,expected=payload),pos,'QDX'))
    check(len(set(c['expected'] for c in cells))==8,'distinct')
    return cells,obs
def live(rows):
    now=time.time();b=Bank();b.expires=auth['expires'];b.plan=filehash(ROOT/'RUN_MANIFEST.json')
    group=[cell(r,i,'QP21') for i,r in enumerate(rows,13)]
    for c in group[20:]:
        t=port.runner.TASKS[c['task']]
        check(port.runner.digest(t)==c['realization'] and int(c['seed'])==t['seed'] and t['trial']==1 and t['max_decisions']==12,'task identity')
    b.cells={c['order']:c for c in group[20:]}
    for trial in range(3):
        try:
            meta=refresh(Wire(),group[20]);break
        except Blocked as e:
            if trial==2 or getattr(e,'category','') not in ('network','os_error','unreachable','timeout','service','stale','tls'):raise
            time.sleep(5*2**trial)
    for c in group[20:]:
        if c['config'] in ('M4','M5'):route(c,*meta,8000000)
    tests,contexts=probes()
    b.cells.update({c['order']:c for c in tests})
    for c in tests:
        _,p=proposal(c,contexts[c['order']],*meta,b.plan,0)
        check(p['maximum']<=3000000,'probe exposure')
    watch=Monitor(PRIVATE);provider.watch=watch
    a=Coordinator(b,watch);b.turn=a
    started=False;reason='blocked';done=20;results=[]
    def stop(*args):a.stop.set();watch.closed=True
    signal.signal(signal.SIGINT,stop);signal.signal(signal.SIGTERM,stop)
    try:
        watch.enable();watch.pulse('start')
        check(not watch.closed and not (PRIVATE/'cancel').exists(),'stopped')
        (PRIVATE/'consumed').touch(exist_ok=False)
        a.meta=meta;a.epoch=watch.health.epoch;b.room=int(meta[1]*10**9)
        provider._active=True;b.start();started=True
        a.contexts=contexts
        for size in (1,1,1,2,3):
            a.limit.limit=size
            results.extend(a.wave(tests[len(results):len(results)+size],PRIVATE,Wire))
            save('VALIDATION.json',dict(results=results,peak=a.peak,elapsed=time.time()-now))
        check(checkpoint(b,tests,PRIVATE)['attempts']==8 and len(results)==8 and sum(x['stream'] for x in results)==6,'gate')
        with b.tx() as db:
            b.state(db,'QDX');db.execute("update qrunr7 set state='QP21'")
        watch.pulse('ready')
        a.limit.limit=1;a.meta=None;a.peak=0
        clean_waves=0;start=time.time()
        for j in range(20,720,5):
            wave=a.wave(group[j:j+5],PRIVATE,Wire)
            done=j+5
            clean_waves=0 if any(x.get('censored') for x in wave) else clean_waves+1
            a.limit.limit=1 if not clean_waves else min(5,clean_waves+1,a.limit.rpm)
            progress=dict(completed=done,elapsed=time.time()-start,peak=a.peak,attempts=len(a.history)-8,prior_attempts=92)
            save('PROGRESS.json',progress)
            if done%40==0:
                handoff();ledger=checkpoint(b,group[max(20,done-40):done],PRIVATE)
                save(f'CHECKPOINT_{done}.json',dict(progress,scenario=group[j]['scenario'],ledger=ledger))
                watch.pulse('episode',done)
        reason='complete'
    except BaseException as exc:
        a.abort(exc)
        import traceback
        save('STOP.json',dict(errors=a.failures,locations=[(Path(x.filename).name,x.lineno) for x in traceback.extract_tb(exc.__traceback__)]))
    finally:
        stop()
        if watch.health:watch.health.stop.set()
        provider._active=False
        if started:b.finish()
        save('EXIT.json',dict(reason=reason,completed=done,compat=len(results),pid=os.getpid(),elapsed=time.time()-now,peak=a.peak,errors=a.failures,live_enabled=False))
        (PRIVATE/'done').touch();print(reason,done,a.failures[:2])
if __name__=='__main__':
    rows=schedule();handoff()
    check(time.time()<auth['expires'] and not (PRIVATE/'consumed').exists(),'closed')
    offline=readj(ROOT/'OFFLINE.json')
    check(offline['pilot_only'] and offline['parallel_workers']==5 and len(set(offline['trace_hashes']))==1,'fixtures')
    files='delivery channel socket_test run coordinator supervision health exchange watch control wire session boundary provider billing fixtures'.split()
    paths=[ROOT/(k+'.py') for k in files]+[ROOT/k for k in ['AUTH.json','NETWORK.json','STREAM_TEST.json','BILLING_TEST.json','TRANSPORT.json','OFFLINE.json','SCHEDULE.csv']]+[Path(x.__file__) for x in [port,identity,port.runner]]
    manifest=dict(files={str(p.relative_to(W)):filehash(p) for p in paths},auth=auth,positions=[21,720],validation=probes()[0])
    if sys.argv[1:]==['--seal']:save('RUN_MANIFEST.json',manifest)
    elif sys.argv[1:]==['--live']:
        check(readj(ROOT/'RUN_MANIFEST.json')==manifest,'manifest')
        try:live(rows)
        finally:(PRIVATE/'done').touch()
