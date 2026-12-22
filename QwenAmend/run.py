from coordinator import *
def checkpoint(b,cells,folder):
    with b.tx() as d:
        stage=cells[0]['stage']
        n,paid,hold=b.totals(d,stage)
        check(not hold and tuple(d.execute("select count(*),sum(g.actual),count(distinct g.generation) from provider_grants g join qreqr3 r using(id) join resolutionqwtrialr3 v using(id) where g.stage=? and g.state='confirmed' and g.actual=v.actual and g.consumed=1 and r.record is not null",(stage,)).fetchone())==(n,paid,n),'ledger')
        check(d.execute('select count(*) from dispatchqwtrialr3').fetchone()[0]==(n if stage=='QP1' else 0),'release')
        for c in cells:
            pos=c['order']
            ep,h,v=d.execute('select episode,seal,outcome from qclaimr3 where pos=? and ended is not null',(pos,)).fetchone()
            check(ep==c['episode_id'],'claim')
            records=[json.loads(r[0]) for r in d.execute('select record from qreqr3 where pos=? order by decision',(pos,))]
            check(1<=len(records)<=12 and all(x['decision']==i and x['run']==ep and x['billing_status']=='confirmed' and x['independent_nano']==nano(x['reported_usd']) for i,x in enumerate(records)),'receipts')
            if stage=='QC2':
                check(len(records)==1 and h==records[0]['payload']==c['expected'],'compat');valid(records[0])
            else:
                path=folder/ep;ev=port.recording(path)
                check((path/'seal').read_text()==h and ev[0]['task_id']==c['task'] and ev[0]['condition']==c['level'] and ev[-3]['objective_success']==json.loads(v) and len(records)==sum(e['event_type']=='action_executed' for e in ev),'replay')
        return dict(attempts=n,nano=paid,held=hold)
def handoff(comp,old):
    assert filehash(W/'QwenRenew/RUN_MANIFEST.json')==auth['linked']
    with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as db:
        prior=db.execute("select pos,record,state,actual,maximum,generation from qreqr2 join provider_grants using(id) order by pos").fetchall()
        check(len(prior)==3,'prior count')
        for pos,record,state,amount,maximum,g in prior:
            x=json.loads(record)
            check(x['payload']==comp[pos-1]['expected'] and x['cid']=='M4','prior binding')
            if pos==2:
                check(state=='uncertain' and amount is None and maximum==2276950 and not g and x.get('http') is None and 'raw_action' not in x and x.get('sent_at') and not x.get('output_tokens'),'missing')
                continue
            valid(x)
            check(state=='confirmed' and amount==x['independent_nano']==db.execute('select actual from resolutionqwtrialr2 where id=?',(x['id'],)).fetchone()[0],'settlement')
            old.append(x['payload'])
    planned=[r for r in csvrows(R/'COMPATIBILITY.csv') if r['config_id'] in ('M4','M5')]
    available=set(old+[c['expected'] for c in comp[3:]])
    check(len(available)==23 and Counter(r['config_id'] for r in planned if r['request_sha256'] in available)=={'M4':11,'M5':12},'mode coverage')
    return comp[3:]
def live(comp,ctx,old,rows):
    now=time.time();b=Bank();b.expires=auth['expires'];b.plan=filehash(ROOT/'RUN_MANIFEST.json')
    b.cells={c['order']:c for c in comp}
    try:
        meta=refresh(Wire(),comp[0])
        for c in comp:
            raw,p=proposal(c,ctx[c['order']],*meta,b.plan,0)
            check(p['maximum']<=3000000,'request cap')
        check(meta[1]*10**9>=33599130+HELD+40,'compatibility headroom')
    except Exception as exc:
        print('preflight',str(exc) if isinstance(exc,Blocked) else type(exc).__name__)
        (PRIVATE/'done').touch()
        return
    watch=Monitor(PRIVATE);provider.watch=watch
    a=Coordinator(b,watch);a.contexts=ctx
    started=False;reason='blocked';done=0;results=[]
    def stop(*args):a.stop.set();watch.closed=True
    signal.signal(signal.SIGINT,stop);signal.signal(signal.SIGTERM,stop)
    try:
        watch.enable();watch.pulse('start')
        check(not watch.closed and not (PRIVATE/'cancel').exists(),'stopped')
        (PRIVATE/'consumed').touch(exist_ok=False)
        a.meta=meta;a.epoch=watch.health.epoch;b.room=int(meta[1]*10**9)
        provider._active=True;b.start();started=True
        for size in (1,2,5,1):
            if results and max(r['latency'] for r in results)<15000 and not a.limit.congested:a.limit.limit=min(5,2 if a.limit.limit==1 else 5)
            results.extend(a.wave(comp[len(results):len(results)+size],PRIVATE,Wire))
            save('COMPATIBILITY.json',dict(new=results,reused=old,peak=a.peak))
        proof=checkpoint(b,comp,PRIVATE)
        check(proof['attempts']==9 and len(results)==9 and len(old)==14 and not a.limit.congested,'qualification')
        group=[cell(r,i,'QP1') for i,r in enumerate(schedule(),13)]
        for c in group:
            t=port.runner.TASKS[c['task']]
            check(port.runner.digest(t)==c['realization'] and int(c['seed'])==t['seed'] and t['trial']==1 and t['max_decisions']==12,'task identity')
        save('QUALIFIED.json',dict(verified=23,M4=11,M5=12,missing=readj(ROOT/"RECOVERY.json"),ledger=proof,compatibility=filehash(ROOT/'COMPATIBILITY.json')))
        watch.pulse('ready')
        with b.tx() as d:
            b.state(d,'QC2');d.execute("update qrunr3 set state='QP1'")
        b.cells.update({c['order']:c for c in group})
        a.meta=None;a.peak=0;start=time.time()
        for j in range(0,720,5):
            wave=a.wave(group[j:j+5],PRIVATE,Wire)
            done=j+5
            if max(z[2]['in_flight'] for z in a.history[-5:])<=a.limit.limit and not a.limit.congested and all(r['latency']<15000 for r in results):a.limit.limit=5
            progress=dict(completed=done,elapsed=time.time()-start,peak=a.peak,attempts=len(a.history)-9)
            save('PROGRESS.json',progress)
            if done%40==0:
                ledger=checkpoint(b,group[done-40:done],PRIVATE)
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
    rows=schedule();comp,ctx,old=matrix();comp=handoff(comp,old)
    check(time.time()<auth['expires'] and not (PRIVATE/'consumed').exists(),'closed')
    offline=readj(ROOT/'OFFLINE.json')
    check(offline['pilot_only'] and offline['parallel_workers']==5 and len(set(offline['trace_hashes']))==1,'fixtures')
    files='run coordinator supervision health exchange watch control wire session boundary provider billing fixtures'.split()
    paths=[ROOT/(k+'.py') for k in files]+[ROOT/k for k in ['AUTH.json','RECOVERY.json','OFFLINE.json','SCHEDULE.csv']]+[Path(x.__file__) for x in [port,identity,port.runner]]
    manifest=dict(files={str(p.relative_to(W)):filehash(p) for p in paths},auth=auth,reused=old,pending=[c['expected'] for c in comp])
    if sys.argv[1:]==['--seal']:save('RUN_MANIFEST.json',manifest)
    elif sys.argv[1:]==['--live']:
        check(readj(ROOT/'RUN_MANIFEST.json')==manifest,'manifest')
        live(comp,ctx,old,rows)
