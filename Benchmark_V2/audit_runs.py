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
        t=realize(BASE[head['task_id']],p['seed'],head['trial_id'],p['version']) if p.get('version') in ('2.1.0',VERSION) else BASE[head['task_id']]
        if p.get('version') in ('2.1.0',VERSION):validate_binding(p,events)
        if not (head['task_hash'] == digest(t)):raise AssertionError('audit_runs.py check 15')
        if not (head['simulated'] and head['provider'] == 'offline'):raise AssertionError('audit_runs.py check 16')
        if not ([head[k] for k in ('trial_id', 'task_id', 'config_id', 'condition')] == p['jobs'][i]):raise AssertionError('audit_runs.py check 17')
        if not (head['attempt_id'] == path.name and head['attempt_id'] not in seen):raise AssertionError('audit_runs.py check 18')
        seen.add(head['attempt_id'])
        recs=json.loads((path/'private/receipts.json').read_bytes())
        receipts=[e for e in events if e['event_type']=='state_changed']
        usage=[e for e in events if e['event_type']=='usage_recorded']
        if not (len(recs) == len(receipts) == len(usage)):raise AssertionError('audit_runs.py check 23')
        state=initial(t)
        for step,(r,e,u) in enumerate(zip(recs,receipts,usage)):
            if not (step == e['decision'] == r['index']):raise AssertionError('audit_runs.py check 26')
            if not (r['before'] == state and digest(r) == e['receipt_hash']):raise AssertionError('audit_runs.py check 27')
            if not (r['frame'] == e['snapshot_hash']):raise AssertionError('audit_runs.py check 28')
            state=r['after']
            if not (u['billed_usd'] is None and u['billing_status'] == 'simulated'):raise AssertionError('audit_runs.py check 30')
            if not (u['input_tokens'] + u['output_tokens'] == u['total_tokens']):raise AssertionError('audit_runs.py check 31')
            totals['mock_nano_usd']+=units(u['simulated_usd'])
        s=summarize(events)
        if not (s['objective_success'] == measure(t, state)[0]):raise AssertionError('audit_runs.py check 34')
        if not s['objective_success']:failures[head['condition']].append(t['id'])
        totals['episodes']+=1
        totals['steps']+=s['steps']
        totals['events']+=len(events)
    money=financials(folder,p)
    if units(money['comparable_usd'])!=totals['mock_nano_usd']:raise ValueError('comparable charges mismatch')
    if units(money['posted_usd'])!=units(money['comparable_usd'])+units(money['excluded_usd']):raise ValueError('total mismatch')
    print('Simulated ledger',money)
    if (folder/'complete').exists() and not (len(seen) == len(p['jobs'])):raise AssertionError("runtime invariant")
    print(folder.name,p['mode'],dict(totals),'unmet by level',failures)

if __name__=='__main__':
    verify()
    for mf in sorted([*RESULTS.glob('*/manifest.json'),*PREVIOUS.glob('*/manifest.json'),*ARCHIVE.glob('*/manifest.json')]):reconcile(mf.parent)
