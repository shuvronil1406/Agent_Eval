from coordinator import *
def checkpoint(b,cells,folder):
    with b.tx() as d:
        stage=cells[0]['stage']
        n,paid,hold=b.totals(d,stage)
        uncertain=d.execute("select count(*),coalesce(sum(maximum),0) from provider_grants where stage=? and state='uncertain'",(stage,)).fetchone()
        check(hold==uncertain[1] and (not hold or stage=='QP591'),'hold')
        settled=n-uncertain[0]
        check(tuple(d.execute("select count(*),sum(g.actual),count(distinct g.generation) from provider_grants g join qreqr19 r using(id) join resolutionqwtrialr19 v using(id) where g.stage=? and g.state='confirmed' and g.actual=v.actual and g.consumed=1 and r.record is not null",(stage,)).fetchone())==(settled,paid,settled),'ledger')
        check(d.execute('select count(*) from dispatchqwtrialr19').fetchone()[0]==(settled if stage=='QP591' else 0),'release')
        for c in cells:
            pos=c['order']
            ep,h,v=d.execute('select episode,seal,outcome from qclaimr19 where pos=? and ended is not null',(pos,)).fetchone()
            check(ep==c['episode_id'],'claim')
            records=[json.loads(r[0]) for r in d.execute('select record from qreqr19 where pos=? order by decision',(pos,))]
            check(1<=len(records)<=12 and all(x['decision']==i and x['run']==ep and ((x['billing_status']=='confirmed' and x['independent_nano']==nano(x['reported_usd'])) or (i==len(records)-1 and json.loads(v)==None and x['billing_status']=='uncertain')) for i,x in enumerate(records)),'receipts')
            if stage=='QHM':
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
        check(db.execute('select * from qrunr7').fetchone()==(auth['link7'],'closed'),'prior closed')
        for i,r in enumerate(schedule()[20:25],33):
            path=W/'QwenDelivery/.private'/r['episode_id']
            check(port.recording(path)[-1]['event_type']=='run_interrupted' and db.execute('select seal from qclaimr7 where pos=?',(i,)).fetchone()[0]==(path/'seal').read_text(),'prefix')
        v=readj(W/'QwenDelivery/VALIDATION.json')['results']
        check(len(v)==8 and sum(x['stream'] for x in v)==6 and all(x['valid'] for x in v),'validation')
        x=json.loads(db.execute('select record from qreqr7 where slot=9').fetchone()[0])
        check(x['position']==33 and x['bounded_rate'] and x['http']==429 and time.time()-x['settled_at']>=max(60,x['retry_after_seconds']),'cooldown')
        check(db.execute('select * from qrunr8').fetchone()==(auth['link8'],'closed'),'handoff')
        for i,r in enumerate(schedule()[25:30],38):
            path=W/'QwenDeliveryResume/.private'/r['episode_id']
            check(port.recording(path)[-1]['event_type']=='run_interrupted' and db.execute('select seal from qclaimr8 where pos=?',(i,)).fetchone()[0]==(path/'seal').read_text(),'prefix')
        x=json.loads(db.execute('select record from qreqr8 where slot=2').fetchone()[0])
        check(x['bounded_rate'] and time.time()-x['settled_at']>=x['retry_after_seconds'],'cooldown')
        check(db.execute('select * from qrunr9').fetchone()==(auth['link9'],'closed'),'prior')
        for i,r in enumerate(schedule()[30:35],43):
            path=W/'QwenPaced/.private'/r['episode_id']
            check(port.recording(path)[-1]['event_type'] in ('run_completed','run_interrupted') and db.execute('select seal from qclaimr9 where pos=?',(i,)).fetchone()[0]==(path/'seal').read_text(),'prefix')
        check(tuple(db.execute("select sum(actual),sum(case when actual is null then maximum else 0 end) from provider_grants where stage like 'Q%' and stage not in ('QP591')").fetchone())==(auth['paid']-proof['nano'],auth['held']+2416790),'full ledger')
        check(tuple(db.execute("select count(*),count(ended),sum(outcome='null') from (select outcome,ended from qclaimr4 where stage='QP1' union all select outcome,ended from qclaimr5 union all select outcome,ended from qclaimr6 where stage='QP16' union all select outcome,ended from qclaimr7 where stage='QP21' union all select outcome,ended from qclaimr8 union all select outcome,ended from qclaimr9)").fetchone())==(35,35,27),'counts')
        rec=json.loads(db.execute('select record from qreqr10 where slot=1').fetchone()[0])
        check(rec['bounded_rate'] and rec['http']==429 and rec['liability_nano']==2278660,'prior hold')
        parent=W/'QwenHotspotResume'
        check(db.execute('select * from qrunr11').fetchone()==(auth['link11'],'closed'),'previous')
        check(tuple(db.execute("select count(*),sum(actual),count(distinct generation) from provider_grants where stage='QP36' and state='confirmed'").fetchone())==(135,14444780,135),'ledger')
        check(db.execute('select count(*) from dispatchqwtrialr11').fetchone()[0]==135,'dispatch')
        for i,r in enumerate(schedule()[35:65],48):
            path=parent/'.private'/r['episode_id']
            check(port.recording(path)[-1]['event_type']=='run_completed' and db.execute('select seal from qclaimr11 where pos=?',(i,)).fetchone()[0]==(path/'seal').read_text(),'prefix')
        check(not readj(parent/'QUEUE.json')['active'] and not readj(parent/'queue.tmp')['queue'],'idle')
        parent=W/'QwenHotspot66'
        check(db.execute('select * from qrunr12').fetchone()==(auth['link12'],'closed'),'pause')
        check(tuple(db.execute("select count(*),sum(actual),count(distinct generation) from provider_grants where stage='QP66' and state='confirmed'").fetchone())==(468,86897820,468),'ledger')
        check(db.execute('select count(*) from dispatchqwtrialr12').fetchone()[0]==468,'dispatch')
        check(tuple(db.execute("select count(*),count(ended),sum(outcome='null') from qclaimr12").fetchone())==(140,140,3),'prior count')
        for i,r in enumerate(schedule()[65:205],78):
            path=parent/'.private'/r['episode_id']
            check(db.execute('select seal from qclaimr12 where pos=? and episode=?',(i,r['episode_id'])).fetchone()[0]==(path/'seal').read_text(),'prefix')
        check(not readj(parent/'QUEUE.json')['active'] and not readj(parent/'QUEUE.json')['queue'] and readj(parent/'PAUSED.json')['next_untouched']==206,'idle')
        parent=W/'QwenResume206'
        check(db.execute('select * from qrunr13').fetchone()==(auth['link13'],'closed'),'previous')
        check(tuple(db.execute("select count(*),sum(actual),count(distinct generation) from provider_grants where stage='QP206' and state='confirmed'").fetchone())==(581,120286540,581),'ledger')
        check(db.execute('select count(*) from dispatchqwtrialr13').fetchone()[0]==581,'dispatch')
        check(tuple(db.execute("select count(*),count(ended),sum(outcome='null') from qclaimr13").fetchone())==(90,90,6),'prior count')
        for i,r in enumerate(schedule()[205:295],218):
            path=parent/'.private'/r['episode_id']
            check(db.execute('select seal from qclaimr13 where pos=? and episode=?',(i,r['episode_id'])).fetchone()[0]==(path/'seal').read_text(),'prefix')
        check(not readj(parent/'QUEUE.json')['active'] and not readj(parent/'QUEUE.json')['queue'],'idle')
        parent=W/'QwenResume296'
        check(db.execute('select * from qrunr14').fetchone()==(auth['link14'],'closed'),'previous')
        check(tuple(db.execute("select count(*),sum(actual),count(distinct generation) from provider_grants where stage='QP296' and state='confirmed'").fetchone())==(74,12386200,74),'ledger')
        check(db.execute('select count(*) from dispatchqwtrialr14').fetchone()[0]==72,'dispatch')
        check(tuple(db.execute("select count(*),count(ended),sum(outcome='null') from qclaimr14").fetchone())==(10,10,2),'prior count')
        for i,r in enumerate(schedule()[295:305],308):
            path=parent/'.private'/r['episode_id']
            check(db.execute('select seal from qclaimr14 where pos=? and episode=?',(i,r['episode_id'])).fetchone()[0]==(filehash(path/'events.jsonl') if i>=316 else (path/'seal').read_text()),'prefix')
        check(not readj(parent/'EXIT.json')['live_enabled'] and (parent/'.private/cancel').exists(),'idle')
        parent=W/'QwenResume306'
        check(db.execute('select * from qrunr15').fetchone()==(auth['link15'],'closed'),'previous')
        check(tuple(db.execute("select count(*),sum(actual),count(distinct generation) from provider_grants where stage='QP306' and state='confirmed'").fetchone())==(267,32627300,267),'ledger')
        check(db.execute('select count(*) from dispatchqwtrialr15').fetchone()[0]==267,'dispatch')
        check(tuple(db.execute("select count(*),count(ended),sum(outcome='null') from qclaimr15").fetchone())==(55,55,5),'prior count')
        for i,r in enumerate(schedule()[305:360],318):
            path=parent/'.private'/r['episode_id']
            check(db.execute('select seal from qclaimr15 where pos=? and episode=?',(i,r['episode_id'])).fetchone()[0]==(path/'seal').read_text(),'prefix')
        check(not readj(parent/'QUEUE.json')['active'] and not readj(parent/'QUEUE.json')['queue'] and readj(parent/'PAUSED.json')['next_untouched']==361,'idle')
        parent=W/'QwenResume361'
        check(db.execute('select * from qrunr16').fetchone()==(auth['link16'],'closed'),'previous')
        check(tuple(db.execute("select count(*),sum(actual),count(distinct generation) from provider_grants where stage='QP361' and state='confirmed'").fetchone())==(66,30504160,66),'ledger')
        check(db.execute('select count(*) from dispatchqwtrialr16').fetchone()[0]==65,'dispatch')
        check(tuple(db.execute("select count(*),count(ended),sum(outcome='null') from qclaimr16").fetchone())==(10,10,2),'prior count')
        for i,r in enumerate(schedule()[360:370],373):
            path=parent/'.private'/r['episode_id']
            check(db.execute('select seal from qclaimr16 where pos=? and episode=?',(i,r['episode_id'])).fetchone()[0]==(filehash(path/'events.jsonl') if i in (379,381) else (path/'seal').read_text()),'prefix')
        check(not readj(parent/'EXIT.json')['live_enabled'] and readj(parent/'LOOKUP65.json')['verified'],'idle')
        parent=W/'QwenResume371'
        check(db.execute('select * from qrunr17').fetchone()==(auth['link17'],'closed'),'previous')
        check(tuple(db.execute("select count(*),sum(actual),count(distinct generation) from provider_grants where stage='QP371' and state='confirmed'").fetchone())==(778,165488240,778),'ledger')
        check(db.execute('select count(*) from dispatchqwtrialr17').fetchone()[0]==778,'dispatch')
        check(tuple(db.execute("select count(*),count(ended),sum(outcome='null') from qclaimr17").fetchone())==(160,160,4),'prior count')
        for i,r in enumerate(schedule()[370:530],383):
            path=parent/'.private'/r['episode_id']
            check(db.execute('select seal from qclaimr17 where pos=? and episode=?',(i,r['episode_id'])).fetchone()[0]==(path/'seal').read_text(),'prefix')
        check(not readj(parent/'QUEUE.json')['active'] and not readj(parent/'QUEUE.json')['queue'],'idle')
        parent=W/'QwenResume531'
        check(db.execute('select * from qrunr18').fetchone()==(auth['link18'],'closed'),'previous')
        check(tuple(db.execute("select count(*),sum(actual),count(distinct generation) from provider_grants where stage='QP531' and state='confirmed'").fetchone())==(287,65153940,287),'ledger')
        check(db.execute('select count(*) from dispatchqwtrialr18').fetchone()[0]==287,'dispatch')
        check(tuple(db.execute("select count(*),count(ended),sum(outcome='null') from qclaimr18").fetchone())==(60,60,5),'prior count')
        for i,r in enumerate(schedule()[530:590],543):
            path=parent/'.private'/r['episode_id']
            check(db.execute('select seal from qclaimr18 where pos=? and episode=?',(i,r['episode_id'])).fetchone()[0]==(path/'seal').read_text(),'prefix')
        check(not readj(parent/'QUEUE.json')['active'] and not readj(parent/'QUEUE.json')['queue'] and readj(parent/'PAUSED.json')['next_untouched']==591,'idle')
def live(rows):
    now=time.time();b=Bank();b.expires=auth['expires'];b.plan=filehash(ROOT/'RUN_MANIFEST.json')
    group=[cell(r,i,'QP591') for i,r in enumerate(rows,13)]
    for c in group[590:]:
        t=port.runner.TASKS[c['task']]
        check(port.runner.digest(t)==c['realization'] and int(c['seed'])==t['seed'] and t['trial']==1 and t['max_decisions']==12,'task identity')
    b.cells={c['order']:c for c in group[590:]}
    for trial in range(3):
        try:
            meta=refresh(Wire(),group[590]);break
        except Blocked as e:
            if trial==2 or getattr(e,'category','') not in ('network','os_error','unreachable','timeout','service','stale','tls'):raise
            time.sleep(5*2**trial)
    for c in group[590:]:
        if c['config'] in ('M4','M5'):route(c,*meta,8000000)
    watch=Monitor(PRIVATE);provider.watch=watch
    a=Coordinator(b,watch);b.turn=a
    started=False;reason='blocked';done=590;results=[]
    def stop(*args):a.stop.set();watch.closed=True
    signal.signal(signal.SIGINT,stop);signal.signal(signal.SIGTERM,stop)
    try:
        watch.enable();watch.pulse('start')
        check(not watch.closed and not (PRIVATE/'cancel').exists(),'stopped')
        (PRIVATE/'consumed').touch(exist_ok=False)
        a.meta=meta;a.epoch=watch.health.epoch;b.room=int(meta[1]*10**9)
        provider._active=True;b.start();started=True
        a.limit.restore(readj(W/'QwenResume531/QUEUE.json')['pace'])
        watch.pulse('ready')
        a.limit.limit=2;a.meta=None;a.peak=0
        clean_waves=0;start=time.time()
        for j in range(590,720,5):
            wave=a.wave(group[j:j+5],PRIVATE,Wire)
            done=j+5
            clean_waves=0 if any(x.get('censored') for x in wave) else clean_waves+1
            a.persist()
            progress=dict(completed=done,elapsed=time.time()-start,peak=a.peak,attempts=len(a.history),prior_attempts=2770)
            save('PROGRESS.json',progress)
            if done%40==0:
                handoff();ledger=checkpoint(b,group[max(590,done-40):done],PRIVATE)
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
    files='pace delivery channel socket_test run coordinator supervision health exchange watch control wire session boundary provider billing fixtures'.split()
    paths=[ROOT/(k+'.py') for k in files]+[ROOT/k for k in ['AUTH.json','HOTSPOT.json','CAPACITY.json','RATE_TEST.json','NETWORK.json','STREAM_TEST.json','BILLING_TEST.json','TRANSPORT.json','OFFLINE.json','SCHEDULE.csv']]+[Path(x.__file__) for x in [port,identity,port.runner]]
    manifest=dict(files={str(p.relative_to(W)):filehash(p) for p in paths},auth=auth,positions=[591,720],hotspot=filehash(ROOT/"VALIDATION.json"),validation=filehash(W/"QwenDelivery/VALIDATION.json"))
    if sys.argv[1:]==['--seal']:save('RUN_MANIFEST.json',manifest)
    elif sys.argv[1:]==['--live']:
        check(readj(ROOT/'RUN_MANIFEST.json')==manifest,'manifest')
        try:live(rows)
        finally:(PRIVATE/'done').touch()
