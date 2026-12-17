"""Read-only reconciliation for offline scripted evidence. No execution or inference."""
from reports import *
from decimal import Decimal

def reconcile(folder):
    p=load(folder)
    seen=set()
    totals=Counter()
    failures={k:[] for k in GUARDS}
    for i,path in enumerate(saved(folder)):
        events=replay(path)
        head=events[0]
        t=TASKS[head['task_id']]
        assert head['task_hash']==digest(t)
        assert head['simulated'] and head['provider']=='offline'
        assert [head[k] for k in ('trial_id','task_id','config_id','condition')]==p['jobs'][i]
        assert head['attempt_id']==path.name and head['attempt_id'] not in seen
        seen.add(head['attempt_id'])
        recs=json.loads((path/'private/receipts.json').read_bytes())
        receipts=[e for e in events if e['event_type']=='state_changed']
        usage=[e for e in events if e['event_type']=='usage_recorded']
        assert len(recs)==len(receipts)==len(usage)
        state=initial(t)
        for step,(r,e,u) in enumerate(zip(recs,receipts,usage)):
            assert step==e['decision']==r['index']
            assert r['before']==state and digest(r)==e['receipt_hash']
            assert r['frame']==e['snapshot_hash']
            state=r['after']
            assert u['billed_usd'] is None and u['billing_status']=='simulated'
            assert u['input_tokens']+u['output_tokens']==u['total_tokens']
            totals['mock_nano_usd']+=units(u['simulated_usd'])
        s=summarize(events)
        assert s['objective_success']==measure(t,state)[0]
        if not s['objective_success']:failures[head['condition']].append(t['id'])
        totals['episodes']+=1
        totals['steps']+=s['steps']
        totals['events']+=len(events)
    db=sqlite3.connect('file:'+folder.as_posix()+'/mock.sqlite?mode=ro',uri=True)
    posted=db.execute("select coalesce(sum(amount),0) from charges where status='posted'").fetchone()[0]
    db.close()
    if not list(folder.glob('interrupted/*.json')):assert posted==totals['mock_nano_usd']
    if (folder/'complete').exists():assert len(seen)==len(p['jobs'])
    print(folder.name,p['mode'],dict(totals),'unmet by level',failures)

if __name__=='__main__':
    verify()
    for mf in sorted(RESULTS.glob('*/manifest.json')):reconcile(mf.parent)
