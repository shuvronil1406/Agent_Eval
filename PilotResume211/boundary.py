from control import *
import math
class Fault(Blocked):
    def __init__(self,category,path):
        self.category,self.path=category,path
        super().__init__(category+" "+path)
def field(o,k,types,base="",expected=...):
    path=base+"."+k if base else k
    if type(o)!=dict:raise Fault("malformed",base or "metadata")
    if k not in o:raise Fault("missing",path)
    v=o[k]
    if v is None and type(None) not in types:raise Fault("null",path)
    if type(v) not in types or type(v)==str and not v and k not in ("feedback","goal","visible_state"):raise Fault("malformed",path)
    if expected is not ... and v!=expected:raise Fault("contradictory",path)
    return v
def refresh(adapter,c):
    try:meta,room=adapter.metadata()
    except provider.Failure as err:
        fault=Fault(err.category,err.path)
        fault.origin=err.stage
        raise fault from None
    now=time.time()
    def fresh(o,k,path):
        v=field(o,k,(int,float),path)
        if not math.isfinite(v):raise Fault("malformed",path+"."+k)
        if not 0<=now-v<60:raise Fault("stale",path+"."+k)
    fresh(meta,"utc_epoch","metadata")
    for k in ("key_checked","effective_checked","usage_checked","key_sufficient","credit_sufficient"):field(meta,k,(bool,),"account",True)
    if type(room) not in (Decimal,int) or not Decimal(room).is_finite() or room<0:raise Fault("malformed","account.headroom")
    cat=field(meta,"catalog",(dict,))
    fresh(cat,"verified_epoch","catalog")
    field(cat,"id",(str,),"catalog",c["model"])
    field(cat,"canonical_slug",(str,),"catalog",c["canonical"])
    cfg=field(C,c["config"],(dict,),"registry")
    for k,v in [("mode",c["reasoning"]),("route",c["route"]),("hash",c["config_hash"]),("model",c["model"]),("output",256)]:field(cfg,k,(type(v),),"registry",v)
    model,route_spec,_=resolve(DB,cfg)
    reasoning=field(meta,"reasoning",(dict,))
    field(reasoning,"mandatory",(bool,),"reasoning",model["reasoning"]["mandatory"])
    routes=field(meta,"routes",(list,))
    matches=[r for r in routes if field(r,"tag",(str,),"routes")==c["route"]]
    if len(matches)!=1:raise Fault("contradictory","routes.tag")
    r=matches[0]
    for k,v in [("model_id",c["model"]),("provider_name","DeepInfra"),("quantization","fp8"),("status",0)]:field(r,k,(type(v),),"route",v)
    if field(r,"service_tier",(str,type(None)),"route") not in P["standard"]:raise Fault("contradictory","route.service_tier")
    for k in ("max_completion_tokens","context_length"):
        if field(r,k,(int,),"route")<256:raise Fault("contradictory","route."+k)
    if r.get("max_prompt_tokens")!=None and field(r,"max_prompt_tokens",(int,),"route")<=0:raise Fault("malformed","route.max_prompt_tokens")
    if not all(type(v)==str for v in field(r,"supported_parameters",(list,),"route")):raise Fault("malformed","route.supported_parameters")
    price=field(r,"pricing",(dict,),"route")
    for k in ("prompt","completion","input_cache_read","discount"):
        ref=route_spec["pricing"][k]
        v=field(price,k,(type(ref),),"pricing")
        try:
            if not Decimal(v).is_finite() or Decimal(v)<0:raise ValueError()
        except Exception:raise Fault("malformed","pricing."+k)
        if v!=ref:raise Fault("contradictory","pricing."+k)
    return meta,room
def observation(obs):
    hist=field(obs,"history",(list,),"observation")
    for frame in [obs]+hist:
        for k in ("goal","visible_state","feedback"):field(frame,k,(str,),"observation")
        for e in field(frame,"available_elements",(list,),"observation"):
            for k in ("id","label"):field(e,k,(str,),"element")
    encode(obs)
def admit(s,obs):
    stage="metadata"
    idx=len(s.rows)
    pos=s.cell["order"]
    try:
        if not s.mock:
            delay=max(0,getattr(s.adapter,"next_allowed",0)-time.monotonic())
            if delay:provider.watch.wait(delay)
            provider.watch.readiness()
            s.pace_ms=round(delay*1000,2)
        meta,room=refresh(s.adapter,s.cell)
        stage="observation"
        observation(obs)
        stage="serialization_estimate"
        raw,p=quote(s.cell,obs,meta,room)
        if room*10**9<HELD+getattr(s.adapter,"holds",0)+p["maximum"]+needed(pos,idx+1):raise Fault("insufficient","account.remaining_unit")
        stage="grant"
        for k,t in (("maximum",int),("expires",int),("payload",str),("position",int),("exposure_nano",int),("cid",str),("cell",str)):field(p,k,(t,),"grant")
        if p["position"]!=pos or p["payload"]!=sha(raw):raise Fault("contradictory","grant.binding")
        if getattr(s,"intact",lambda: s.mock)() is not True:raise Fault("changed","browser.context")
        if not s.mock:
            stage="supervision"
            p["id"]=secrets.token_hex(16)
            provider.watch.context=s.intact
            provider.watch.pulse(stage,pos,dict(p,decision=idx))
            check(s.intact(),"context")
        req,t=s.bank.reserve(raw,p)
        return raw,req,t
    except Exception as exc:
        category,path=(exc.category,exc.path) if isinstance(exc,Fault) else ("missing" if isinstance(exc,KeyError) else "blocked" if isinstance(exc,Blocked) else "malformed",stage)
        try:evidence=sha(encode([s.cell["cell_hash"],obs,stage,path,category]))
        except Exception:evidence=sha(encode([s.cell["cell_hash"],stage,path,category]))
        with s.bank.tx() as db:
            grant=db.execute("select consumed from provider_grants join attemptsr211 using(id) where position=? order by slot limit 1 offset ?",(pos,idx)).fetchone()
            s.fault=dict(stage=getattr(exc,"origin",stage),field=path,category=category,position=pos,decision=idx,digest=evidence,grant=grant!=None,inference_sent=False,metadata_read_attempted=not s.mock,browser_dispatch=False,objective=None)
            db.execute("insert into faultsr211 values(?,?,?)",(pos,idx,json.dumps(s.fault)))
        raise Blocked("pilot_budget" if isinstance(exc,Blocked) and str(exc)=="pilot_budget" else "pregrant_"+category) from None
def protected(browser,s,path,listen):
    sealed=False
    try:
        result=port.episode(browser,port.runner.TASKS[s.cell["task"]],s.cell["level"],s,path,listen)
        port.recording(path)
        sealed=True
        return result
    finally:
        if hasattr(s,"fault"):
            report=dict(s.fault,sealed=sealed)
            target=path.parent/(path.name+".interruption.json")
            target.write_bytes(encode(report))
            if not s.mock:save("INTERRUPTION.json",report)

