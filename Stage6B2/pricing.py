"""Public metadata only. No credentials, redirects or inference."""
import datetime,http.client,json
from pathlib import Path
c=http.client.HTTPSConnection("openrouter.ai",timeout=20)
c.request("GET","/api/v1/models/qwen/qwen3.5-27b/endpoints")
r=c.getresponse()
if r.status!=200:raise SystemExit(r.status)
d=json.loads(r.read())['data']
rows=[x for x in d["endpoints"] if x.get("tag")=="chutes/fp8"]
if len(rows)!=1:raise SystemExit('route unavailable or ambiguous')
x=rows[0]
print(d['id'],sorted(x))
out=dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),model=d['id'],
         endpoint={k:x.get(k) for k in ('tag','provider_name','quantization','pricing','status','context_length','max_prompt_tokens','max_completion_tokens','supported_parameters','supported_reasoning_efforts')})
print(out)
with Path(__file__).with_name('endpoint.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2)
