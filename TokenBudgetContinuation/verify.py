from budget import *
from exchange import ack,pack,response_path,request_path
from supervision import binding
from statistics import mean,median
items,targets,doc=compile_plan()
check(encode(doc)==encode(readj(ROOT/'PLAN.json')) and sha(encode(doc))==readj(ROOT/'TEST.json')['plan'],'plan')
live=readj(ROOT/'MEASUREMENTS.json')
check(len(live)==12 and passes(live) and all(m['cap']==2048 for m in live),'selection')
challenges=[readj(p) for p in sorted(PRIVATE.glob('request-*.json'))]
check(len(challenges)==13 and len(set(v['nonce'] for v in challenges))==13,'one use')
with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as db:
    db.row_factory=sqlite3.Row
    check(tuple(db.execute('select * from unitbudgetext').fetchone())==(sha(encode(doc)),13,'closed'),'closed')
    rows=db.execute("select * from provider_grants join attemptsbudgetext using(id) where stage='TokenBudgetContinuation' order by slot").fetchall()
    check(len(rows)==12 and len(set(r['generation'] for r in rows))==12,'unique')
    for j,(r,m) in enumerate(zip(rows,live)):
        q=json.loads(r['meta']);v=json.loads(r['record'])
        check(r['state']=='confirmed' and r['consumed']==1 and r['binding']==digest(q) and r['slot']==j+1 and (r['payload'],r['maximum'],m['cap'])==targets[j],'grant')
        check(q['baseline']==items[j%12][2]['source'] and all(m[k]==a for k,a in measure(v).items()),'match')
        check(r['actual']==m['paid_nano']==v['independent_nano']==nano(v['reported_usd'])==db.execute('select actual from resolutionbudgetext where id=?',(r['id'],)).fetchone()[0]<=r['maximum']<=3000000,'settlement')
        check(db.execute('select kind from outcomesbudgetext where h=? order by n desc',(v['generation_hash'],)).fetchone()[0]=='verified','independent')
        z=challenges[j+1]
        check(z['grant']==binding(q) and z['payload']==q['payload'] and request_path(PRIVATE,z).read_bytes()==pack(z) and response_path(PRIVATE,z).read_bytes()==pack(ack(z)),'supervision')
check(not readj(ROOT/'EXIT.json')['enabled'] and (PRIVATE/'done').is_file() and (PRIVATE/'consumed').is_file(),'shutdown')
paid=sum(r['actual'] for r in rows)
check(paid==5314880 and paid<=AVAILABLE and sum(r['maximum'] for r in rows)==29129920,'charges')
check(all((m['pilot'],m['decision'],m['slot'])==(p,i,j) for j,((p,i),m) in enumerate(zip(PICKS,live),1)),'positions')
save('VERIFICATION.json',dict(verified_settlements=len(rows),paid_nano=paid,additional_held=0,remaining_nano=AVAILABLE-paid,live_enabled=False,selected=2048))
