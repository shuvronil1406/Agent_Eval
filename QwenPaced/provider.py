"""Restricted OpenRouter metadata adapter. No raw responses or credentials in logs."""
import os,sys,json,time,http.client,ssl,socket,secrets,threading
from pathlib import Path
from decimal import Decimal
from email.utils import parsedate_to_datetime
from concurrent.futures import ThreadPoolExecutor
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/"Stage6A"))
import provider_auth
_active=False
def permitted():return _active and (D/".private"/"consumed").is_file()
_env=os.environ.pop(provider_auth.KEY_NAME,None)
source="process" if _env else "Stage6A/.env"
def key():return _env or provider_auth._read(D.parent/"Stage6A/.env")
model="qwen/qwen3.5-35b-a3b"
paths=dict(key="key",credits="credits",catalog="models",endpoint="models/"+model+"/endpoints")
class Failure(Exception):
    def __init__(self,category,path,stage="schema",retry=False):
        self.category,self.path,self.stage,self.retry=category,path,stage,retry
        super().__init__(category)
def need(o,k,path,nullable=False):
    if type(o)!=dict:raise Failure("type",path)
    name=path+"."+k
    if k not in o:raise Failure("missing",name)
    if o[k] is None and not nullable:raise Failure("null",name)
    return o[k]
def money(o,k,path):
    v=need(o,k,path)
    if type(v) not in (int,Decimal):raise Failure("type",path+"."+k)
    if not Decimal(v).is_finite() or v<0:raise Failure("invalid_amount",path+"."+k)
    return Decimal(v)
def normalize(name,x):
    if name=="key":
        limit=need(x,"limit","key",True)
        remaining=need(x,"limit_remaining","key",True)
        money(x,"usage","key")
        effective=need(x,"effective_budget","key",True)
        caps=[]
        if (limit is None)!=(remaining is None):raise Failure("contradiction","key.limit_remaining")
        if limit is not None:
            if money(x,"limit_remaining","key")>money(x,"limit","key"):raise Failure("contradiction","key.limit_remaining")
            caps.append(remaining)
        if effective is not None:caps.append(money(effective,"remaining_usd","key.effective_budget"))
        if "budgets" in x:
            if type(x["budgets"])!=list:raise Failure("type","key.budgets")
            if x["budgets"] and effective is None:raise Failure("contradiction","key.effective_budget")
            for b in x["budgets"]:caps.append(money(b,"remaining_usd","key.budgets"))
        if any(v<Decimal(".002") for v in caps):raise Failure("insufficient","key.headroom","admission")
        return dict(key_checked=True,usage_checked=True,effective_checked=True,key_sufficient=True),caps
    if name=="credits":
        balance=money(x,"total_credits","credits")-money(x,"total_usage","credits")
        if balance<Decimal(".002"):raise Failure("insufficient","credits.headroom","admission")
        return dict(credit_sufficient=True),[balance]
    if name=="catalog":
        if type(x)!=list:raise Failure("type","catalog")
        items=[v for v in x if type(v)==dict and v.get("id")==model]
        if len(items)!=1:raise Failure("unsupported","catalog.id")
        v=items[0]
        slug=need(v,"canonical_slug","catalog")
        if slug!=model+"-20260224":raise Failure("contradiction","catalog.canonical_slug")
        reasoning=need(v,"reasoning","catalog")
        if need(reasoning,"mandatory","catalog.reasoning") is not False:raise Failure("unsupported","catalog.reasoning.mandatory")
        return dict(reasoning=reasoning,catalog=dict(id=model,canonical_slug=slug,verified_epoch=time.time())),[]
    routes=need(x,"endpoints","endpoint")
    if type(routes)!=list:raise Failure("type","endpoint.endpoints")
    items=[v for v in routes if type(v)==dict and v.get("tag")=="deepinfra/fp8"]
    if len(items)!=1:raise Failure("unsupported","endpoint.tag")
    r=items[0]
    for k,val in [("provider_name","DeepInfra"),("model_id",model),("quantization","fp8"),("status",0)]:
        if type(need(r,k,"endpoint"))!=type(val) or r[k]!=val:raise Failure("contradiction","endpoint."+k)
    if need(r,"service_tier","endpoint",True) not in (None,"default","standard"):raise Failure("contradiction","endpoint.service_tier")
    params=need(r,"supported_parameters","endpoint")
    if type(params)!=list or not all(type(k)==str for k in params) or not {"temperature","top_p","reasoning","max_tokens"}<=set(params):raise Failure("unsupported","endpoint.supported_parameters")
    for k in ("context_length","max_completion_tokens"):
        if type(need(r,k,"endpoint"))!=int or r[k]<256:raise Failure("unsupported","endpoint."+k)
    price=need(r,"pricing","endpoint")
    from control import resolve,DB,C
    frozen=resolve(DB,C["M4"])[1]["pricing"]
    for k,v in frozen.items():
        if type(need(price,k,"endpoint.pricing"))!=type(v) or price[k]!=v:raise Failure("contradiction","endpoint.pricing."+k)
    if price!=frozen:raise Failure("contradiction","endpoint.pricing")
    return dict(routes=[{k:r[k] for k in "model_id provider_name tag quantization service_tier pricing status uptime_last_30m supported_parameters context_length max_completion_tokens max_prompt_tokens supports_implicit_caching".split() if k in r}]),[]
def get(name,left):
    secret=key() if name in ("key","credits") else None
    if name in ("key","credits") and not secret:raise Failure("credential_missing","credential.source","load")
    conn=http.client.HTTPSConnection("openrouter.ai",timeout=min(25,left))
    try:
        conn.request("GET","/api/v1/"+paths[name],headers={"Authorization":"Bearer "+secret} if secret else {})
        res=conn.getresponse()
        retry=res.getheader("Retry-After")
        delay=0 if not retry else int(retry) if retry.isdigit() else max(0,parsedate_to_datetime(retry).timestamp()-time.time())
        raw=res.read(16000000) if res.status==200 else b""
        if secret and secret.encode() in raw:raise Failure("credential_echo",name,"security")
        return res.status,raw,delay
    finally:conn.close()
def emit(row):
    with (D/"ENDPOINT_CHECKS.jsonl").open("a",encoding="utf8") as f:
        f.write(json.dumps(row)+"\n");f.flush();os.fsync(f.fileno())
def acquire(names,fetch=get,log=emit,phase="combined"):
    start=time.time();deadline=start+60
    batch=secrets.token_hex(8)
    meta=dict(utc_epoch=start)
    room=[]
    pending=list(names);due={n:start for n in names}
    ids={n:secrets.token_hex(8) for n in names}
    def one(n,i):
        stamp=time.time()
        status=None;delay=0;issue=None;result=None;reading=False;code=None
        try:
            if not start<=stamp<deadline:raise Failure("stale",n,"deadline")
            if i and due[n]>stamp:time.sleep(due[n]-stamp)
            stamp=time.time()
            if stamp>=deadline:raise Failure("stale",n,"deadline")
            reading=True
            status,raw,delay=fetch(n,deadline-stamp)
            reading=False
            if status!=200:
                kind={401:"authentication",403:"authorization_scope",408:"timeout",429:"rate_limit"}.get(status,"service" if status>=500 else "http")
                raise Failure(kind,n,"http",status in (408,429,500,502,503,504))
            obj=json.loads(raw,parse_float=Decimal)
            result=normalize(n,need(obj,"data",n))
        except Failure as e:issue=e
        except ssl.SSLCertVerificationError:issue=Failure("certificate",n,"network")
        except ssl.SSLError as e:
            code=e.errno
            issue=Failure("tls",n,"network",isinstance(e,ssl.SSLEOFError) or getattr(e,"reason","") in ("UNEXPECTED_EOF_WHILE_READING","TLSV1_ALERT_INTERNAL_ERROR"))
        except TimeoutError:issue=Failure("timeout",n,"network",True)
        except (ConnectionError,socket.gaierror,http.client.IncompleteRead):issue=Failure("network",n,"network",True)
        except OSError as exc:
            import errno
            transient=exc.errno in {errno.ENETUNREACH,errno.EHOSTUNREACH,errno.ENETDOWN,errno.ETIMEDOUT,errno.ECONNRESET,errno.ECONNABORTED} or getattr(exc,"winerror",None) in {10050,10051,10053,10054,10060,10065}
            code=getattr(exc,"winerror",None) or exc.errno
            transient=transient or (reading and not isinstance(exc,(PermissionError,FileNotFoundError)) and code not in (5,13,10013))
            issue=Failure("unreachable" if transient else "os_error",n,"network" if transient else "internal",transient)
        except http.client.HTTPException:issue=Failure("protocol",n,"transport")
        except (json.JSONDecodeError,UnicodeError):issue=Failure("invalid_json",n,"decode")
        except Exception:issue=Failure("adapter",n,"internal")
        end=time.time()
        if not start<=end<deadline:issue=Failure("stale",n,"deadline")
        row=dict(os_code=code,phase=phase,batch=batch,correlation=ids[n],endpoint=n,checked_epoch=stamp,latency_ms=round((end-stamp)*1000,2),retry=i,http=status,stage=issue.stage if issue else "validated",field=issue.path if issue else n,category=issue.category if issue else "ok")
        return row,result,issue,end+max(delay,(2,5,0)[i])
    first=None
    for i in range(3):
        if i==0 and len(pending)>1:
            with ThreadPoolExecutor(4) as pool:results=list(pool.map(lambda n:one(n,i),pending))
        else:
            results=[]
            for n in pending:
                a=one(n,i);results.append(a)
                if a[2] and not a[2].retry:break
        pending=[];fatal=None
        for row,result,issue,at in results:
            log(row)
            if issue:
                first=first or issue
                if issue.retry and i<2 and at<deadline:
                    pending.append(row["endpoint"]);due[row["endpoint"]]=at
                elif fatal is None:fatal=issue
            else:
                meta.update(result[0]);room.extend(result[1])
        if fatal:raise fatal
        if not pending:break
    if time.time()>=deadline:raise Failure("stale","metadata","deadline")
    return meta,min(room) if room else None
def metadata():
    return acquire(tuple(paths))
if __name__=="__main__":
    for name in paths:
        try:
            acquire([name],phase="isolated")
            print(name,"validated",flush=True)
        except Failure as e:
            print(name,e.category,e.path,flush=True);sys.exit(1)
