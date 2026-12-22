from budget import *
from exchange import ack,pack,response_path,request_path
from supervision import binding
from statistics import mean,median
items,targets,doc=compile_plan()
check(encode(doc)==encode(readj(ROOT/'PLAN.json')) and sha((ROOT/'PLAN.json').read_bytes())=='f77279a448eb84fc70ac79887c381535b30d44b4fe56842b8af0e0cd89b3d751','plan hash')
d,x=sources()
responses=[(p,i,measure(r)) for (p,i),r in x.items() if r.get('completion')]
check(len(responses)==1402 and sum(m['length'] for p,i,m in responses if d[p-1]['status']=='complete')==361,'denominators')
def counts(ms):
    return dict(responses=len(ms),at_limit=sum(m['generated']==256 for m in ms),length=sum(m['length'] for m in ms),all_reasoning=sum(m['reasoning']==256 for m in ms),blank=sum(not m['visible'] for m in ms),invalid=sum(not m['executable'] for m in ms))
pilot={c:{sc:counts([m for p,i,m in responses if d[p-1]['config']==c and (sc=='all' or d[p-1]['scenario']==sc)]) for sc in ['C1','A3','F1','B1','D2','E2','all']} for c in ['M4','M5']}
import subprocess
continuation=ROOT.parent/'TokenBudgetContinuation'
subprocess.run([sys.executable,'-B',str(continuation/'verify.py')],check=True)
all_rows=readj(ROOT/'MEASUREMENTS.json')
live=all_rows[:24]
added=readj(continuation/'MEASUREMENTS.json')
check(all_rows[24:]==added and passes(added),'combined')
check(len(live)==24 and not passes(live[:12]) and not passes(live[12:]),'selection')
challenges=[readj(p) for p in sorted(PRIVATE.glob('request-*.json'))]
check(len(challenges)==25 and len(set(v['nonce'] for v in challenges))==25,'one use')
with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as db:
    db.row_factory=sqlite3.Row
    check(tuple(db.execute('select * from unitbudget1').fetchone())==(sha(encode(doc)),25,'closed'),'closed')
    rows=db.execute("select * from provider_grants join attemptsbudget1 using(id) where stage='TokenBudgetV1' order by slot").fetchall()
    check(len(rows)==24 and len(set(r['generation'] for r in rows))==24,'unique')
    for j,(r,m) in enumerate(zip(rows,live)):
        q=json.loads(r['meta']);v=json.loads(r['record'])
        check(r['state']=='confirmed' and r['consumed']==1 and r['binding']==digest(q) and r['slot']==j+1 and (r['payload'],r['maximum'],m['cap'])==targets[j],'grant')
        check(q['baseline']==items[j%12][2]['source'] and all(m[k]==a for k,a in measure(v).items()),'match')
        check(r['actual']==m['paid_nano']==v['independent_nano']==nano(v['reported_usd'])==db.execute('select actual from resolutionbudget1 where id=?',(r['id'],)).fetchone()[0]<=r['maximum']<=2000000,'settlement')
        check(db.execute('select kind from outcomesbudget1 where h=? order by n desc',(v['generation_hash'],)).fetchone()[0]=='verified','independent')
        z=challenges[j+1]
        check(z['grant']==binding(q) and z['payload']==q['payload'] and request_path(PRIVATE,z).read_bytes()==pack(z) and response_path(PRIVATE,z).read_bytes()==pack(ack(z)),'supervision')
check(not readj(ROOT/'EXIT.json')['enabled'] and (PRIVATE/'done').is_file() and (PRIVATE/'consumed').is_file(),'shutdown')
summary={}
for cap,group in [(256,[c['baseline'] for c in doc['contexts']]),(512,live[:12]),(1024,live[12:]),(2048,added)]:
    summary[cap]=dict(visible=sum(m['visible'] for m in group),valid=sum(m['executable'] for m in group),length=sum(m['length'] for m in group),mean_reasoning=mean(m['reasoning'] for m in group),mean_generated=mean(m['generated'] for m in group),mean_nonreasoning=mean(m['other'] for m in group),median_latency_ms=median(m['latency_ms'] for m in group),paid_nano=sum(m.get('paid_nano',0) for m in group))
paid=sum(r['actual'] for r in rows)
check(paid==9176760 and paid<=AVAILABLE,'total')
paid+=readj(continuation/'VERIFICATION.json')['paid_nano']
check(paid==14491640 and paid==sum(x['paid_nano'] for x in all_rows) and paid<=AVAILABLE,'cumulative')
save('VERIFICATION.json',dict(pilot=pilot,matched=summary,attempts=len(all_rows),verified_settlements=len(all_rows),selected=2048,paid_nano=paid,additional_held=0,remaining_nano=AVAILABLE-paid,live_enabled=False))
print(pilot['M5'],summary)
