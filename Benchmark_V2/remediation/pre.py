"""Run against the audited baseline only, from Benchmark_V2."""
import sys,tempfile
sys.path.insert(0,'.')
from reports import *
from judge import classify
from world import *
def traversal(t,limit=11):
    w=initial(t)
    for a in view(t,w)[1][:limit]:
        if a in view(t,w)[1]:w=transition(t,w,a)[0]
    return measure(t,w)[0]
print('Sequential',sum(traversal(t) for t in TASKS.values()))
print('C1 first three',sum(traversal(t,3) for t in TASKS.values() if t['scenario']=='C1'))
for tid,path in [('A3-1','N S N S N'),('C2-2','form invoice form'),('F1-2','pulse wait pulse'),('D2-1','registry ship')]:
    t=TASKS[tid]
    w=initial(t)
    seen=set()
    for a in path.split():
        z,ok,msg=transition(t,w,a)
        r=classify(t,w,z,a,ok,msg,seen)
        print(tid,a,r['class'],r['instruction_violation'])
        w=z
        seen.add(msg)
with tempfile.TemporaryDirectory() as tmp:
    base=Path(tmp)
    f=prepare(plan('custom',ids=['F1-2'],levels=['L0']),base)
    ev=[]
    execute(f,ev.append,lambda:'stop' if any(e['event_type']=='usage_recorded' for e in ev) else None)
    execute(f)
    print('terminal', [e['event_type'] for e in ev[-4:]])
    print('manifest bound',ev[0]['manifest_hash']==digest(load(f)))
    db=sqlite3.connect(f/'mock.sqlite')
    print('ledger nanoUSD',db.execute('select sum(amount) from charges').fetchone()[0],'reported USD',sum(Decimal(r['simulated_usd']) for r in rows(f)))
    db.close()
    for i in range(2):
        l=Ledger(base/str(i),dict(project='1',experiment='1',model='1',run='1',request='1'))
        print('project 1 simulated',i,l.reserve(str(i),dict(experiment_id=str(i),run_id='r',config_id='m'),'1'))
