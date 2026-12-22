from coordinator import *
import http.client,urllib.request
out=dict(contexts=[],proxy_schemes=[k for k in urllib.request.getproxies() if k in ('http','https','all')])
with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as db:
 for suffix,pos in [('r2',2),('r3',10)]:
    g,m,r=db.execute(f'select generation,maximum,record from provider_grants join qreq{suffix} using(id) where pos=?',(pos,)).fetchone()
    assert not g
    assert not db.execute(f'select 1 from idsqwtrial{suffix} where slot=?',(json.loads(r)['slot'],)).fetchone()
    assert not db.execute(f'select 1 from receiptsqwtrial{suffix} join qreq{suffix} using(id) where pos=?',(pos,)).fetchone()
    x=json.loads(r);c=matrix()[0][pos-1]
    out['contexts'].append(dict(position=pos,source_pilot=c['source_pilot'],decision=c['decision'],task=CELLS[int(c['source_pilot'])-1]['task'],mode=c['config'],generation_id_available=False,hold_nano=m,seconds=x['settled_at']-x['sent_at'],exception=x.get('exception_type')))
conn=http.client.HTTPSConnection('openrouter.ai',timeout=20)
try:
    conn.request('GET','/api/v1/activity',headers={'Authorization':'Bearer '+provider.key()})
    r=conn.getresponse();out['activity_http']=r.status
    if r.status==200:
        rows=json.loads(r.read(8000000))['data']
        out['individual_evidence']=any(any(k in row for k in ('generation_id','choices','messages','completion_text')) for row in rows)
except Exception as e:out['category']=type(e).__name__
finally:conn.close()
save('RECOVERY.json',out);print(out)
