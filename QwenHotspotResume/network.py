import http.client,ssl,time,json,urllib.request,concurrent.futures
from pathlib import Path
def check(i):
    start=time.monotonic()
    c=http.client.HTTPSConnection('openrouter.ai',timeout=22)
    row={'test':i}
    try:
        c.connect();row.update(tls=c.sock.version(),connect=round(time.monotonic()-start,3))
        c.request('GET','/api/v1/models/qwen/qwen3.5-35b-a3b/endpoints')
        r=c.getresponse();row.update(status=r.status,headers=round(time.monotonic()-start,3))
        routes=json.loads(r.read())['data']['endpoints']
        row['routes']=[(x['tag'],x['quantization'],x['status'],x['pricing']['prompt'],x['pricing']['completion'],'reasoning' in x['supported_parameters']) for x in routes]
    except Exception as e:row.update(error=type(e).__name__)
    finally:c.close()
    return row
with concurrent.futures.ThreadPoolExecutor(3) as pool:rows=list(pool.map(check,range(6)))
Path('NETWORK.json').write_text(json.dumps(rows,indent=2))
print(any(k in urllib.request.getproxies() for k in ['http','https','all']),[(x.get('status'),x.get('headers'),x.get('error')) for x in rows])
print(next((x['routes'] for x in rows if 'routes' in x),[])[:16])
