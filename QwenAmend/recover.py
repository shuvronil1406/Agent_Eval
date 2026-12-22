from coordinator import *
import http.client
with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as db:
    assert db.execute('select generation from provider_grants join qreqr2 using(id) where pos=2').fetchone()==(None,)
    assert not db.execute('select 1 from idsqwtrialr2 where slot=2').fetchone()
    assert not db.execute('select 1 from receiptsqwtrialr2 join qreqr2 using(id) where pos=2').fetchone()
out=dict(position=2,source_pilot=41,decision=0,task='A3-1',mode='M4',generation_id_available=False,hold_nano=2276950)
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
