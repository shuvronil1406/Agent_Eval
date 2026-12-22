"""Restricted OpenRouter metadata adapter. Never export key or account numbers."""
import os,sys,json,time,http.client,hashlib
from pathlib import Path
from decimal import Decimal
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/"Stage6A"))
import provider_auth
def key():
    return os.environ.pop(provider_auth.KEY_NAME,None) or provider_auth._read(D.parent/"Stage6A/.env")

def get(path,private=False):
    secret=key() if private else None
    conn=http.client.HTTPSConnection("openrouter.ai",timeout=25)
    try:
        headers={"Authorization":"Bearer "+secret} if secret else {}
        conn.request("GET","/api/v1/"+path,headers=headers)
        res=conn.getresponse()
        if res.status!=200:return res.status,None
        data=res.read(16000000)
        if secret and secret.encode() in data:raise ValueError("credential echo")
        return 200,json.loads(data,parse_float=Decimal)["data"]
    finally:conn.close()

def metadata():
    ex=json.loads((D.parent/"Stage6B22/REQUEST_EXAMPLES.json").read_bytes())
    body=next(x["body"] for x in ex if x["id"]=="M4")
    model=body["model"]
    tag=body["provider"]["only"][0]
    public={"utc_epoch":time.time()}
    room=[]
    from concurrent.futures import ThreadPoolExecutor
    paths=("models/"+model+"/endpoints","models","key","credits")
    with ThreadPoolExecutor(4) as pool:
        jobs={p:pool.submit(get,p,p in ("key","credits")) for p in paths}
    for path in paths:
        try:
            status,x=jobs[path].result()
            public[path]=status
            if status!=200:continue
            if path=="key":
                effective=x["effective_budget"]
                limit=x["limit"]
                remaining=x["limit_remaining"]
                usage=x["usage"]
                if usage is None or (limit is not None and remaining is None):raise ValueError()
                caps=[remaining] if limit is not None else []
                if effective is not None:caps.append(effective["remaining_usd"])
                if any(type(v) not in (int,Decimal) or not Decimal(v).is_finite() for v in caps+[usage]):raise ValueError()
                room.extend(caps)
                public.update(key_checked=True,usage_checked=True,effective_checked=True,
                              key_sufficient=all(v>=Decimal(".002") for v in caps))
            elif path=="credits":
                if any(type(x[k]) not in (int,Decimal) for k in ("total_credits","total_usage")):raise ValueError()
                amount=x["total_credits"]-x["total_usage"]
                room.append(amount)
                public["credit_sufficient"]=amount>=Decimal(".002")
            elif path=="models":
                cat=next(v for v in x if v["id"]==model)
                public["reasoning"]=cat["reasoning"]
                public["catalog"]=dict(id=cat["id"],canonical_slug=cat["canonical_slug"],verified_epoch=time.time())
            else:
                public["routes"]=[{k:r[k] for k in ("model_id","provider_name","tag","quantization","service_tier","pricing","status","uptime_last_30m","supported_parameters","context_length","max_completion_tokens","max_prompt_tokens","supports_implicit_caching") if k in r} for r in x["endpoints"] if r["tag"].split("/")[0]==tag.split("/")[0]]
        except Exception as err:public[path]=type(err).__name__
    return public,min(room,default=0)


_active=False
def permitted():
    return _active and (D/".private"/"consumed").is_file()
