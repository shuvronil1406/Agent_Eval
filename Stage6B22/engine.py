"""Offline integration. No inference transport or production plan issuer."""
import os, sys, json, sqlite3, time, math
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

os.environ.pop("OPENROUTER_API_KEY", None)
D = Path(__file__).resolve().parent
sys.path[:0] = [str(D.parent / p) for p in ("Stage6B1","Stage6A")]
from authority import Authority, Hold, need, digest, nano, PROJECT
from transport import payload

def read(name):
    return json.loads((D/name).read_bytes())

def save(name, obj):
    (D/name).write_bytes((json.dumps(obj,indent=2,allow_nan=False)+"\n").encode())

def seal(obj):
    return dict(obj,hash=digest(obj))

def verify(obj):
    need(obj["hash"] == digest({k:v for k,v in obj.items() if k!="hash"}))

def index(rows):
    out = {}
    for x in rows:
        verify(x)
        need(x["id"] not in out)
        out[x["id"]] = x
    return out

def reason(m,r,mode):
    cap = m["reasoning"]
    need(mode in m["modes"] and mode not in ("unsupported","unknown"))
    if mode == "native":
        need(cap is None and m["native_nonthinking"])
        return {}
    if mode=="default" and cap is None:
        need(m["native_nonthinking"])
        return {}
    need(cap is not None and "reasoning" in r["supported_parameters"])
    params = {"exclude":True}
    if mode in ("off","on"):
        need(mode=="on" or cap.get("mandatory") is False)
        params["enabled"] = mode=="on"
    elif mode!="default":
        efforts=cap.get("supported_efforts",[])
        need(mode in (efforts if efforts is not None else m["documented_efforts"]))
        params["effort"]=mode
    return {"reasoning":params}

def resolve(db,c,cohort="MoE"):
    verify(c)
    m=index(db["models"])[c["model"]]
    need(m["open_weight"] and (not cohort or m["architecture"]==cohort))
    need(c["model_hash"]==m["hash"])
    routes=[r for r in m["routes"] if r["tag"]==c["route"]]
    need(len(routes)==1)
    r=routes[0]
    need(r["status"]==0 and r["model_id"]==m["id"] and r["quantization"]==c["quantization"])
    need(set(("temperature","max_tokens","top_p"))<=set(r["supported_parameters"]))
    need(0<c["output"]<=min(256,r["max_completion_tokens"] or 0))
    return m,r,reason(m,r,c["mode"])

def prepare(db,c,obs):
    need(index(db["configs"])[c["id"]]==c)
    m,r,args=resolve(db,c)
    # Reuse accepted public frame validation and system prompt.
    p=seal(dict(model=m["id"],provider=r["tag"],provider_label=r["provider_name"],
        context=r["context_length"],supported=["temperature","top_p","max_completion_tokens"],
        status="mock",temperature=0,top_p=1,timeout=25,max_completion_tokens=c["output"],reasoning=None))
    body=payload(p,obs)
    body["max_tokens"]=body.pop("max_completion_tokens")
    body.update(args)
    return body

def estimate(body,route,plugins=(),generic=True):
    need(route["model_id"]==body["model"] and body["provider"]["only"]==[route["tag"]])
    for tier in ("A","B"):
        for info,count in plugins:
            if info["tier"]!=tier or info["binding"]!=digest(route): continue
            if not all(info.get(k) for k in ("identity","revision","template","compatibility","limitations")): continue
            if tier=="A" and info.get("nonbillable") is not True: continue
            try: n=count(json.loads(json.dumps(body)))
            except (ImportError,FileNotFoundError): continue
            need(type(n) is int and n>0)
            return check_context(body,route,dict(tier=tier,input=n,source=info))
    if not generic: raise Hold("D: no estimate")
    need(all(isinstance(x["content"],str) for x in body["messages"]))
    size=len(json.dumps(body,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode())
    framing=128+32*len(body["messages"])
    return check_context(body,route,dict(tier="C",bytes=size,framing=framing,input=size+framing))

def check_context(b,r,e):
    need(e["input"]+b["max_tokens"]<=r["context_length"])
    need(not r.get("max_prompt_tokens") or e["input"]<=r["max_prompt_tokens"])
    return dict(e,output=b["max_tokens"],payload=digest(b),route=digest(r))

def exposure(e,r,rates):
    need(e["route"]==digest(r) and len(rates)==6 and None not in rates)
    need(list(rates[:2])==[r["pricing"]["prompt"],r["pricing"]["completion"]])
    i,o=e["input"],e["output"]
    n=sum(nano(v)*k for v,k in zip(rates,(i,o,i,i,o,1)))
    need(0<n<=5000000)
    return n

def measurement(c,m,r,response,bill,e,reserved,latency):
    """Only numeric usage and controlled labels cross the response boundary."""
    verify(c)
    verify(m)
    need(m["hash"]==c["model_hash"] and r["tag"]==c["route"] and digest(r)==e["route"])
    need(type(latency) in (float,int) and math.isfinite(latency) and latency>=0)
    u=response.get("usage") or {}
    def num(x):
        need(x is None or type(x) is int and x>=0)
        return x
    a,b,t=(num(u.get(k)) for k in ("prompt_tokens","completion_tokens","total_tokens"))
    pd=u.get("prompt_tokens_details") or {}
    cd=u.get("completion_tokens_details") or {}
    q=num(cd.get("reasoning_tokens"))
    errors=[]
    accepted=response.get("accepted")
    if accepted is not True: errors.append("rejected or unknown")
    if response.get("model")!=m["id"] or response.get("route")!=r["tag"]: errors.append("substitution")
    if None in (a,b,t) or a+b!=t or (q is not None and q>b): errors.append("usage")
    if (a or 0)>e["input"] or (b or 0)>e["output"]: errors.append("estimate exceeded")
    mode=c["mode"]
    if q is None: errors.append("reasoning unknown")
    elif (mode in ("native","off") and q) or (mode not in ("native","off","default") and not q):
        errors.append("reasoning mismatch")
    state=bill.get("effective_mode")
    if state!=mode or mode=="default": errors.append("mode unverified")
    cost=u.get("cost")
    paid=bill.get("cost")
    if (None in (cost,paid) or nano(cost)!=nano(paid) or nano(paid)>reserved or
        not response.get("id") or response["id"]!=bill.get("generation") or
        bill.get("route")!=r["tag"] or bill.get("model")!=m["id"]): errors.append("billing")
    return dict(requested=mode,parameters=reason(m,r,mode),model_capability=m["reasoning"],
        provider_parameters=r["supported_parameters"],accepted=accepted is True if accepted is not None else None,
        effective=None if errors else mode,evidence="usage and independent metadata" if not errors else None,
        input=a,completion=b,total=t,reasoning=q,reasoning_available=q is not None,
        cache_read=num(pd.get("cached_tokens")),cache_write=num(pd.get("cache_write_tokens")),
        other={group+"."+k:num(v) for group,fields in [("input",pd),("output",cd)] for k,v in fields.items()
               if k in ("audio_tokens","image_tokens","video_tokens","accepted_prediction_tokens","rejected_prediction_tokens")},
        utilization=t/r["context_length"] if t is not None else None,
        reported_nano=nano(cost) if cost is not None else None,
        reconciled_nano=nano(paid) if paid is not None and "billing" not in errors else None,
        estimated_nano=reserved,reserved_nano=reserved,latency_ms=latency,deviations=errors)

class Simulation(Authority):
    """Temporary fixture DB only. Inherit locking, grant, restart and excess handling."""
    def __init__(self,path):
        need(path.resolve()!=PROJECT.resolve() and path.name=="simulation.sqlite")
        self._scope="fixture"
        self._file=path.resolve()
        self._plans={}
        sqlite3.connect(path).close()

    def plan(self,c,body,e,r,rates):
        verify(c)
        need(e["payload"]==digest(body) and c["model"]==body["model"] and c["route"]==r["tag"])
        p=dict(id=uuid4().hex,stage="6B.2",experiment="fixture",run="simulation",config=c["hash"],
            payload=digest(body),model=c["model"],route=c["route"],output=e["output"],input=e["input"],
            maximum=exposure(e,r,rates),rates=rates,verified=True,headroom=[20000000]*6,expires=int(time.time())+60)
        self._plans[p["id"]]=digest(p)
        return p

