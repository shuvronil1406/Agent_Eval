from coordinator import *
import http.client
out={}
for name in ('key','endpoint'):
 c=http.client.HTTPSConnection('openrouter.ai',timeout=20)
 try:
    c.request('GET','/api/v1/'+provider.paths[name],headers={'Authorization':'Bearer '+provider.key()} if name=='key' else {})
    r=c.getresponse()
    info=out[name]=dict(http=r.status)
    for k,v in r.getheaders():
        if k.lower().startswith(('x-ratelimit','retry-after','ratelimit')) and v.isdigit():info[k]=int(v)
    if r.status==200:
        data=json.loads(r.read())['data']
        if name=='endpoint':data=next(x for x in data['endpoints'] if x['tag']=='deepinfra/fp8')
        else:info.update(budget_present=data.get('limit')!=None,budgets=len(data.get('budgets') or []),free=data.get('is_free_tier'))
        for k in ['rpm','tpm','concurrency','max_concurrent_requests','requests_per_minute','tokens_per_minute']:
            if type(data.get(k))==int:info[k]=data[k]
        info['deprecated_rate_field']=bool(data.get('rate_limit'))
 except Exception as e:out[name]=dict(error=type(e).__name__)
 finally:c.close()
d=sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)
for t in ('r7','r8'):
 x=json.loads(d.execute(f"select record from qreq{t} order by slot desc limit 1").fetchone()[0])
 out[t]={k:x.get(k) for k in 'http retry_header_present reset_after_seconds retry_after_seconds bounded_rate in_flight'.split()}
print(out);save('CAPACITY.json',out)
print(d.execute("select count(*),sum(actual),sum(state='uncertain') from provider_grants").fetchone())
