"""Metadata only. Fixed host and paths. Do not log raw responses."""
import os,sys,http.client,json,re,datetime,hashlib
from decimal import Decimal
from pathlib import Path
D=Path(__file__).resolve().parent
A=D.parent/"Stage6A"
sys.path.insert(0,str(A))
import provider_auth as auth

def main():
    key=os.environ.pop(auth.KEY_NAME,None) or auth._read(A/".env")
    if not re.fullmatch("[!-~]{16,512}",key):sys.exit("credential unavailable")
    def get(path,private=False):
        c=http.client.HTTPSConnection("openrouter.ai",timeout=20)
        try:
            c.request("GET","/api/v1/"+path,headers={"Authorization":"Bearer "+key} if private else {})
            r=c.getresponse()
            if r.status!=200:return r.status,{}
            raw=r.read(4000000)
            if key.encode() in raw:sys.exit("credential echo blocked")
            return 200,json.loads(raw,parse_float=Decimal)["data"]
        finally:c.close()
    stamp=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
    code,k=get("key",True)
    if code!=200:sys.exit("key HTTP "+str(code))
    account={n:k.get(n) for n in ("limit","limit_remaining","usage","limit_reset")}
    account["budget_present"]=bool(k.get("effective_budget") or k.get("budgets"))
    account["effective_remaining"]=(k.get("effective_budget") or {}).get("remaining_usd")
    if sys.argv[1:]==["--supplement"]:
        code,models=get("models")
        if code!=200:sys.exit("models unavailable")
        snap=json.loads((D/"VERIFIED_MODEL_REGISTRY.json").read_bytes())
        if str(account["usage"])!=str(snap["account"]["usage"]):sys.exit("usage changed")
        snap["account"].update(account)
        snap["catalog_at"]=stamp()
        for x in models:
            if x["id"] in snap["models"]:
                snap["models"][x["id"]]["catalog"]={n:x.get(n) for n in ("pricing","supported_parameters","supported_reasoning_efforts","default_parameters")}
        out=json.dumps(snap,indent=2,default=str)
        if key in out or "sk-or-" in out:sys.exit("credential echo blocked")
        (D/"VERIFIED_MODEL_REGISTRY.json").write_bytes(out.encode())
        print(account["effective_remaining"],snap["models"]["qwen/qwen3.5-27b"].get("catalog"))
        return
    code,c=get("credits",True)
    account["credit_http"]=code
    account["remaining"]=c["total_credits"]-c["total_usage"] if code==200 else None
    account["authenticated"]=True
    account["at"]=stamp()
    candidates=json.loads((A/"CANDIDATE_MODEL_CONFIGURATIONS.json").read_bytes())
    models={}
    for item in candidates:
        name=item["model"]
        if name in models:continue
        if not re.fullmatch(r"[\w.-]+/[\w.-]+",name):sys.exit("model")
        status,data=get("models/"+name+"/endpoints")
        endpoints=[{n:e.get(n) for n in ("name","tag","provider_name","status","context_length","max_prompt_tokens","max_completion_tokens","pricing","supported_parameters","quantization","supported_reasoning_efforts")} for e in data.get("endpoints",[])]
        models[name]=dict(at=stamp(),http=status,id=data.get("id"),endpoints=endpoints)
    doc=dict(account=account,models=models,profiles=[dict(id=x["config_id"],model=x["model"],requested=x["reasoning"],hash=x["hash"],effective=None) for x in candidates])
    out=json.dumps(doc,indent=2,default=str)
    if key in out or re.search('sk-or-|Bearer ',out,re.I):sys.exit("credential echo blocked")
    (D/"VERIFIED_MODEL_REGISTRY.json").write_bytes(out.encode())
    print(account,{n:(v["http"],len(v["endpoints"])) for n,v in models.items()})

if __name__=="__main__":
    try:main()
    except Exception as exc:sys.exit(type(exc).__name__)

