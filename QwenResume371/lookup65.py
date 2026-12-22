from coordinator import *
import billing
with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as d:
 g,r,h=d.execute('select r.generation,r.record,w.h from receiptsqwtrialr16 r join qreqr16 q using(id) join windowsqwtrialr16 w using(slot) where slot=65 and q.record is null and q.pos=379').fetchone()
 x=json.loads(r)
 assert sha(g.encode())==h==x['generation_hash'] and x['http']==200 and (PRIVATE/'cancel').exists()
 assert d.execute('select count(*) from readsqwtrialr16 where h=?',(h,)).fetchone()[0]<16
p=ROOT/'LOOKUP65.json'
row=dict(slot=65,start=time.time(),generation_hash=h,verified=False)
with p.open('x') as f:json.dump(row,f)
try:
 status,b,_=billing.get(g,25)
 row['http']=status
 if status==200:
    billing.validate(x,g,b)
    assert (x['reasoning_tokens']>0)==(x['reasoning']=='on')
    row.update(verified=True,charge=nano(b['total_cost']),identity=identity.project(b,'generation'),usage={k:b.get('native_tokens_'+k) for k in ('prompt','completion','reasoning','cached')})
except Exception as e:row['failure']=type(e).__name__
row['ended']=time.time()
save('LOOKUP65.json',row)
print(row.get('http'),row.get('verified'),row.get('charge'),row.get('failure'))
