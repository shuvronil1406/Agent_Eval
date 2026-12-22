from coordinator import *
import billing
with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as d:
    g,r,h,deadline=d.execute('select generation,record,h,deadline from provider_grants join qreqr4 using(id) join windowsqwtrialr4 using(slot) where slot=10 and state="uncertain"').fetchone()
    x=json.loads(r)
    check(h==sha(g.encode())==x['generation_hash'] and d.execute('select count(*) from readsqwtrialr4 where h=?',(h,)).fetchone()[0]==3,'binding')
    check(d.execute('select state from qrunr4').fetchone()[0]=='closed','live')
for i,delay in enumerate([0,16,30],4):
    path=ROOT/f'independent-{i}.json'
    check(not path.exists() and time.time()+delay+2<deadline,'window')
    time.sleep(delay)
    row=dict(slot=10,attempt=i,generation_hash=h,start=time.time())
    path.open('x').close()
    try:
        status,b,_=billing.get(g,deadline-time.time())
        row['status']=status
        if status==200:
            billing.validate(x,g,b)
            check(time.time()<deadline and x['reasoning_tokens']==b['native_tokens_reasoning']>0,'verification')
            row.update(verified=True,nano=nano(b['total_cost']),identity=identity.project(b,'generation'),tokens={k:b.get('native_tokens_'+k) for k in ('prompt','completion','reasoning','cached')})
    except Exception as e:row['failure']=type(e).__name__
    row['ended']=time.time();save(path.name,row);print(i,row.get('verified'),row.get('failure'))
    if row.get('status')!=404 and ('status' in row or row.get('failure') not in ('TimeoutError','RemoteDisconnected','ConnectionResetError','SSLEOFError')):break
