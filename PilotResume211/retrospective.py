from analysis_block import *
def review():
    cells=[]
    plan=readj(A/'PILOT_MANIFEST.json')['rows']
    ds={r['position']:r for r in readj(R197/'DASHBOARD_VALIDATION.json')}
    settlements={r['slot']:r for r in readj(R197/'SETTLEMENT_RECORDS.json')}
    stop=readj(R197/'INTERRUPTION.json')
    check(stop['position']==210 and stop['decision']==4 and stop['sealed'] and not any(stop[k] for k in ('grant','inference_sent','browser_dispatch')),'stop')
    with closing(getdb()) as db:
        handoff(db)
        for n in range(201,211):
            path=R197/'.private'/f'ep{n}'
            ev=port.runner.replay(path)
            h,t=ev[:2]
            c=plan[n-1]
            check(h['cell_hash']==c['cell_hash'] and h['condition']==c['level'] and t['seed']==c['seed'] and h['trial_id']==1 and h['task_hash']==c['realization'],'condition')
            init=(t['reset_hash'],ev[2]['visible_state'])
            if n==201:first=init
            check(first==init and not ev[2]['history'],'reset')
            d=ds[n]
            check(d['dashboard'] and d['replay'] and ev[-1]['event_type']==('run_interrupted' if n==210 else 'run_completed') and ev[-3]['objective_success']==d['objective'] and (d['objective'] is None)==(n==210),'terminal')
            seal=(path/'seal').read_text()
            check(tuple(db.execute('select cell,seal,outcome from cellsr197 where position=?',(n,)).fetchone())==(c['cell_hash'],seal,json.dumps(d['objective'])),'seal')
            rows=list(db.execute('select * from attemptsr197 join provider_grants using(id) where position=? order by slot',(n,)))
            calls=[x for x in ev if x['event_type']=='usage_recorded']
            check(0<len(rows)==len(calls)==d['attempts']==sum(x['event_type']=='action_executed' for x in ev)<=12,'count')
            for r,x in zip(rows,calls):
                a=json.loads(r['record'])
                receipt=settlements[r['slot']]
                check(a['status']=='complete' and a['measurement']=='native' and r['generation'] and r['actual']==a['independent_nano']==nano(a['reported_usd'])==receipt['actual'] and receipt['dispatched'] and a['id']==x['reservation_id'],'usage')
            cells.append(dict(position=n,seal=seal,attempts=len(rows),status='censored' if n==210 else 'complete',objective=d['objective'],config=c['config'],posted_nano=sum(r['actual'] for r in rows)))
    check(cells[-1]['attempts']==4,'prefix')
    for mode in ['M4','M5']:
        group=[x for x in cells if x['config']==mode]
        check(len(group)==5 and sum(x['attempts'] for x in group)<=60 and sum(x['posted_nano'] for x in group)<=120000000,'block')
    return dict(retrospective=True,passed=True,prior=LINK,last=210,prior_cursor=210,next_untouched=211,available_nano=AVAILABLE,next_required=needed(211),cells=cells)
if __name__=='__main__':save('CHECKPOINT_210.json',review())
