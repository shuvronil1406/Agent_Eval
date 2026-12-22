import sys,os,json,sqlite3,time,hashlib,secrets
from pathlib import Path
from decimal import Decimal
from contextlib import closing
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/"Stage6B22"))
from engine import read,prepare,index,resolve,estimate,seal
from authority import Authority, PROJECT, digest, nano, APPROVED
import provider
from transport import Blocked,usage
from gateway import usd
import port
P=json.loads((ROOT/"plan.json").read_bytes())
DB=read("MOE_MODEL_REGISTRY.json")
C=index(DB["configs"])
EX={x["id"]:x for x in read("REQUEST_EXAMPLES.json")}
PLAN=read("VERIFICATION_PLAN.json")
OBS=json.loads(EX[P["steps"]["A"]]["body"]["messages"][1]["content"])
def check(ok,code):
    if not ok: raise Blocked(code)
def encode(b):
    return json.dumps(b,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def identities():
    check(not PLAN["authorized"] and not APPROVED,"legacy")
    for slot in PLAN["slots"][:2]:
        cid=slot["configuration"]
        b=prepare(DB,C[cid],OBS)
        check(b==EX[cid]["body"] and sha(encode(b))==slot["example"]==EX[cid]["decision"]["payload"],"example")
    a,b=[EX[P["steps"][i]]["body"].copy() for i in "AB"]
    check(a.pop("reasoning")==dict(enabled=False,exclude=True) and b.pop("reasoning")==dict(enabled=True,exclude=True) and a==b,"contrast")

def quote(step,obs,meta,room):
    identities()
    c=C[P["steps"][step]]
    m,r,args=resolve(DB,c)
    check(0<=time.time()-meta["utc_epoch"]<60,"stale")
    check(all(meta.get(k) is True for k in ("key_checked","usage_checked","effective_checked","key_sufficient","credit_sufficient"))
          and room>=Decimal(".01"),"headroom")
    candidates=[x for x in meta["routes"] if x["tag"]==c["route"]==P["tag"]]
    check(len(candidates)==1,"route")
    x=candidates[0]
    check(x["model_id"]==c["model"] and x["provider_name"]==P["provider"] and x["quantization"]==P["quantization"]
          and x["service_tier"] in P["standard"] and x["status"]==0,"route")
    check(meta["reasoning"]==m["reasoning"] and set(("reasoning","max_tokens","top_p","temperature"))<=set(x["supported_parameters"])
          and x["max_completion_tokens"]>=256,"parameters")
    check(step=="C" or obs==OBS,"observation")
    body=prepare(DB,c,obs)
    raw=encode(body)
    e=estimate(body,x)
    p=x["pricing"]
    check(p==r["pricing"] and set(p)=={"prompt","completion","input_cache_read","discount"} and p["discount"]==0,"rates")
    a,b,d=[nano(p[k]) for k in ("prompt","completion","input_cache_read")]
    check(0<d<=a and b>0,"rates")
    exposure=(e["input"]+len(raw)-e["bytes"])*(a+d)+256*b
    check(0<exposure<=P["reserve"],"exposure")
    return raw,dict(stage=P["stage"],experiment=P["experiment"],run=P["run"],step=step,config=c["hash"],cid=c["id"],
        model=c["model"],route=c["route"],reasoning=c["mode"],payload=sha(raw),wire_bytes=len(raw),framing=e["framing"],
        input=len(raw)+e["framing"],output=256,tier="C",pricing_epoch=meta["utc_epoch"],rates=p,
        expected_nano=e["input"]*a+32*b,exposure_nano=exposure,maximum=P["reserve"],
        expires=min(int(time.time())+25,int(meta["utc_epoch"])+60))

class Bank(Authority):
    def __init__(self,fixture=None):
        super().__init__()
        if fixture is not None:
            check(fixture.name=="fixture.sqlite" and fixture.resolve()!=PROJECT.resolve(),"fixture")
            self._scope="fixture"
            self._file=fixture.resolve()
        self.plans={}
    def start(self):
        if self._scope=="actual":
            check(provider.permitted(),"disabled")
            check(self._file==PROJECT.resolve() and not PROJECT.is_symlink(),"anchor")
        with closing(sqlite3.connect(self._file)) as db:
            check(db.execute("pragma integrity_check").fetchone()[0]=="ok","integrity")
            tables={r[0] for r in db.execute("select name from sqlite_master where type='table'")}
            if "requests" in tables:check(not db.execute("select 1 from requests where simulated is not 1").fetchone(),"unknown prior")
            if "provider_grants" in tables:
                check(not db.execute("select 1 from provider_grants where scope=? and (state not in ('confirmed','released') or stage=?)",(self._scope,P["stage"])).fetchone(),"prior")
        with self.tx() as db:
            db.execute("CREATE TABLE IF NOT EXISTS seq63(run TEXT PRIMARY KEY,phase TEXT,retried INTEGER)")
            db.execute("CREATE TABLE IF NOT EXISTS slots63(id TEXT PRIMARY KEY,slot INTEGER UNIQUE,parent TEXT,meta TEXT,record TEXT)")
            check(not db.execute("select 1 from seq63").fetchone(),"restart")
            db.execute("insert into seq63 values(?,?,0)",(P["run"],"A"))
    def finish(self):
        self.plans.clear()
        with self.tx() as db:db.execute("update seq63 set phase='closed'")
    def reserve63(self,raw,p,parent=None):
        check(sha(raw)==p["payload"] and p["expires"]>time.time(),"binding")
        check(self._scope=="fixture" or provider.permitted(),"disabled")
        token=secrets.token_hex(32)
        with self.tx() as db:
            phase,retried=db.execute("select phase,retried from seq63").fetchone()
            check(phase==p["step"] and phase in ("A","B","C"),"phase")
            rows=db.execute("select * from provider_grants where scope=?",(self._scope,)).fetchall()
            check(all(x["state"] in ("confirmed","released") for x in rows),"pending")
            own=[x for x in rows if x["stage"]==P["stage"]]
            last=db.execute("select * from slots63 order by slot desc limit 1").fetchone()
            retry=last and json.loads(last["record"])["status"]=="rejected"
            if retry:
                check(not retried and last["id"]==parent and json.loads(last["meta"])["payload"]==p["payload"],"retry")
                db.execute("update seq63 set retried=1")
            else:check(parent is None,"parent")
            check(len(own)<10 and sum(x["maximum"] for x in own)+p["maximum"]<=100000000,"integration_budget")
            check(sum(x["actual"] or 0 for x in rows)+p["maximum"]<=500000000 and
                  sum(x["actual"] or 0 for x in own)+p["maximum"]<=100000000,"balance")
            req=dict(p,id=secrets.token_hex(16),slot=len(own)+1,parent=parent)
            db.execute("insert into slots63 values(?,?,?,?,NULL)",
                (req["id"],req["slot"],parent,json.dumps(req)))
            db.execute("insert into provider_grants values(?,?,?,?,?,?,?,?,?,?,?,?,?,'pending',0,NULL,NULL)",
                 (req["id"],self._scope,p["stage"],p["experiment"],p["run"],p["config"],p["route"],p["model"],
                  p["payload"],digest(req),digest(token),p["expires"],p["maximum"]))
        self.plans[req["id"]]=digest(req)
        return req,token
    def take(self,raw,q,t):
        check(self._scope=="fixture" or provider.permitted(),"disabled")
        check(self.plans.get(q["id"])==digest(q) and sha(raw)==q["payload"] and q["expires"]>time.time(),"grant")
        with self.tx() as db:
            check(db.execute("select phase from seq63").fetchone()[0]==q["step"],"closed")
            check(db.execute("update provider_grants set consumed=1,state='uncertain' where binding=? and token=? and state='pending' and consumed=0 and expires>?",
                             (digest(q),digest(t),time.time())).rowcount==1,"reuse")
    def complete(self,q,row,generation,amount,error):
        with self.tx() as db:
            if generation and db.execute("select 1 from provider_grants where generation=?",(generation,)).fetchone():error="duplicate generation"
            state="uncertain" if amount is None else "excess" if amount>q["maximum"] else "discrepancy" if error else "confirmed"
            check(db.execute("update provider_grants set state=?,actual=?,generation=? where binding=? and state='uncertain'",
                (state,amount,generation,digest(q))).rowcount==1,"settlement")
            row.update(billing_status=state,stop=error,remaining_attempts=10-q["slot"],liability_nano=q["maximum"] if state=="uncertain" else 0)
            db.execute("update slots63 set record=? where id=?",(json.dumps(row),q["id"]))
            phase="closed" if error else q["step"] if row["status"]=="rejected" else {"A":"B","B":"C","C":"C"}[q["step"]]
            db.execute("update seq63 set phase=?",(phase,))
        if error:raise Blocked(error)


