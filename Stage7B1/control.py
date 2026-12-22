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
import port,identity
DB=read("MOE_MODEL_REGISTRY.json")
C=index(DB["configs"])
def check(ok,code):
    if not ok: raise Blocked(code)
def encode(b):
    return json.dumps(b,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
import csv
from transport import SYSTEM
A=ROOT.parent/"Stage7A"
P=dict(provider="DeepInfra",tag="deepinfra/fp8",standard=[None,"default","standard"],quantization="fp8")
PLAN="e0f615a2376df3eac31a011e607614b064d9da77ddf107d2503618b7c89f0951"
PRIVATE=ROOT/".private"
def save(name,data):
    (ROOT/name).write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+"\n").encode())
def scope():
    check(sha((A/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())=="43408c97347197775ff9f50a74d31a03843da66a1463e5b8d6f5e9aad9153c28","stage7a")
    check(sha((A/"PILOT_MANIFEST.json").read_bytes())==PLAN and sha((A/"FIRST_BLOCK.csv").read_bytes())=="56fbf6cc529dc3d433eb170b3defa05081d25eedcaf9fdf9a841c97d4363507a","plan")
    plan=json.loads((A/"PILOT_MANIFEST.json").read_bytes())
    rows=plan["rows"]
    check(len(rows)==len({(x["task"],x["level"],x["config"]) for x in rows})==240 and all(port.runner.TASKS[x["task"]]["split"]=="pilot" for x in rows),"membership")
    with (A/"FIRST_BLOCK.csv").open(encoding="utf8") as f:csvrows=list(csv.DictReader(f))
    check(len(csvrows)==10 and not plan["live_enabled"] and not APPROVED,"scope")
    for i,(x,y) in enumerate(zip(rows,csvrows)):
        check(y=={k:json.dumps(v,sort_keys=True) if isinstance(v,dict) else str(v) for k,v in x.items()},"csv")
        check((x["order"],x["task"],x["seed"],x["trial"],x["config"],x["level"])==(i+1,"C1-1",206,1,"M5" if i<5 else "M4",["L4","L1","L2","L0","L3"][i%5]),"schedule")
        check(x["prompt"]==sha(SYSTEM.encode()) and x["config_hash"]==C[x["config"]]["hash"] and port.runner.digest(port.runner.TASKS[x["task"]])==x["realization"],"binding")
    return rows[:10]
CELLS=scope()
def validate(cell):
    check(1<=cell["order"]<=10 and cell==CELLS[cell["order"]-1] and port.runner.digest({k:v for k,v in cell.items() if k!="cell_hash"})==cell["cell_hash"],"cell")
def route(cell,meta,room,required):
    validate(cell)
    check(0<=time.time()-meta["utc_epoch"]<60,"stale")
    check(all(meta.get(k) is True for k in ("key_checked","usage_checked","effective_checked","key_sufficient","credit_sufficient"))
          and room>=Decimal(required)/10**9,"headroom")
    m,r,_=resolve(DB,C[cell["config"]])
    candidates=[v for v in meta["routes"] if v["tag"]==P["tag"]]
    check(len(candidates)==1,"route")
    x=candidates[0]
    check(x["provider_name"]==P["provider"] and x["status"]==0 and x["quantization"]=="fp8" and x["service_tier"] in P["standard"] and x["model_id"]==cell["model"],"route")
    check(x["pricing"]==r["pricing"] and meta["reasoning"]==m["reasoning"] and x["max_completion_tokens"]>=256
          and {"temperature","top_p","reasoning","max_tokens"}<=set(x["supported_parameters"]),"price or capability")
    bound=identity.mapping(cell["model"],meta["catalog"])
    check(bound["canonical"]==cell["canonical"],"revision")
    return x,bound
def quote(cell,obs,meta,room):
    x,bound=route(cell,meta,room,0)
    b=prepare(DB,C[cell["config"]],obs)
    b["provider"]["quantizations"]=[cell["precision"]]
    b["service_tier"]=cell["tier"]
    check({k:v for k,v in b.items() if k!="messages"}==cell["generation"],"payload")
    raw=encode(b)
    e=estimate(b,x)
    a,o,d=[nano(x["pricing"][k]) for k in ("prompt","completion","input_cache_read")]
    n=len(raw)+e["framing"]
    maximum=n*(a+d)+256*o
    check(0<maximum<=2000000 and Decimal(maximum)<=room*10**9,"pilot_budget")
    return raw,dict(stage="7B.1",experiment="pilot-7B1",run="unit-1",plan=PLAN,cell=cell["cell_hash"],position=cell["order"],
        level=cell["level"],trial=cell["trial"],config=cell["config_hash"],cid=cell["config"],model=cell["model"],route=cell["route"],
        requested_provider=P["provider"],requested_quantization=cell["precision"],requested_tier=cell["tier"],reasoning=cell["reasoning"],
        payload=sha(raw),mapping=bound,input=n,wire_bytes=len(raw),framing=e["framing"],output=256,rates=x["pricing"],
        price_hash=digest(x["pricing"]),pricing_epoch=meta["utc_epoch"],expected_nano=n*a+32*o,maximum=maximum,exposure_nano=maximum,
        expires=min(int(time.time())+25,int(meta["utc_epoch"])+60))

def capacity(rows,cid,value):
    for subset,limit in [(rows,1000000000),([r for r in rows if r["stage"]=="7B.1"],240000000),
                         ([r for r in rows if r["config"]==C[cid]["hash"] and r["stage"]=="7B.1"],120000000)]:
        check(sum(r["maximum"] for r in subset)+value<=limit and
              sum(r["actual"] if r["actual"] is not None else r["maximum"] for r in subset)+value<=limit,"pilot_budget")
    check(sum(r["actual"] or 0 for r in rows)+166980+value<=8000000000,"project")
def history(db):
    old=db.execute("select state,actual from provider_grants where scope='actual' and stage in ('6B.3','6B.3.1') order by rowid").fetchall()
    check([tuple(r) for r in old]==[("discrepancy",25140),("confirmed",81860),("confirmed",28780),("confirmed",31200)],"historical")
    check(db.execute("select count(*) from resolution631 join provider_grants using(id) where state='discrepancy'").fetchone()[0]==1,"resolution")
    check(all(db.execute("select phase from "+t).fetchone()[0]=="closed" for t in ("seq63","seq631")),"old grant")
    check(not db.execute("select 1 from provider_grants where scope='actual' and stage not in ('6B.3','6B.3.1','7B.1')").fetchone(),"unexpected spend")
class Bank(Authority):
    def __init__(self,fixture=None):
        super().__init__()
        if fixture is not None:
            check(fixture.name=="fixture.sqlite" and fixture.resolve()!=PROJECT.resolve(),"fixture")
            self._scope="fixture"
            self._file=fixture.resolve()
            self._file.touch(exist_ok=True)
        self.plans={}
    def gate(self):
        check(self._scope=="fixture" or (provider.permitted() and self._file==PROJECT.resolve() and not PROJECT.is_symlink()),"disabled")
    def start(self):
        self.gate()
        with self.tx() as db:
            if self._scope=="actual":history(db)
            db.execute("create table if not exists unit71(plan text primary key, cursor integer, state text)")
            check(not db.execute("select 1 from unit71").fetchone(),"consumed")
            db.execute("insert into unit71 values(?,1,'ready')",(PLAN,))
            db.execute("create table cells71(position integer primary key,cell text unique,seal text,outcome text)")
            db.execute("create table attempts71(id text primary key,slot integer unique,position integer,meta text,record text)")
            db.execute("create table ids71(slot integer,source text,data text,primary key(slot,source))")
    def finish(self):
        self.plans.clear()
        with self.tx() as db:db.execute("update unit71 set state='closed'")
    def rows(self,db):
        if self._scope=="actual":history(db)
        return db.execute("select * from provider_grants where scope=? and stage='7B.1'",(self._scope,)).fetchall()
    def state(self,db,pos,phase):
        check(tuple(db.execute("select plan,cursor,state from unit71").fetchone())==(PLAN,pos,phase),"position or authority")
    def begin(self,cell):
        self.gate()
        validate(cell)
        with self.tx() as db:
            pos=cell["order"]
            self.state(db,pos,"ready")
            rows=self.rows(db)
            check(all(r["state"]=="confirmed" for r in rows),"liability")
            capacity(rows,cell["config"],120000000 if pos in (1,6) else 24000000)
            db.execute("insert into cells71 values(?,?,NULL,NULL)",(pos,cell["cell_hash"]))
            db.execute("update unit71 set state='running'")
    def checkpoint(self,pos,seal,outcome):
        with self.tx() as db:
            self.state(db,pos,"running")
            db.execute("update cells71 set seal=?,outcome=? where position=?",(seal,json.dumps(outcome),pos))
            db.execute("update unit71 set cursor=?,state=?",(pos+1,"closed" if pos==10 or outcome is None else "ready"))
    def reserve(self,raw,p):
        self.gate()
        pos=p["position"]
        check(1<=pos<=10 and p["plan"]==PLAN and p["cell"]==CELLS[pos-1]["cell_hash"] and p["cid"]==CELLS[pos-1]["config"],"cell")
        check(sha(raw)==p["payload"] and p["expires"]>time.time() and time.time()-p["pricing_epoch"]<60,"binding")
        check(0<p["maximum"]==p["exposure_nano"]<=2000000,"pilot_budget")
        check({k:v for k,v in json.loads(raw).items() if k!="messages"}==CELLS[pos-1]["generation"],"generation")
        token=secrets.token_hex(32)
        with self.tx() as db:
            self.state(db,pos,"running")
            rows=self.rows(db)
            check(all(r["state"]=="confirmed" for r in rows),"unresolved")
            count=db.execute("select count(*) from attempts71 where position=?",(pos,)).fetchone()[0]
            check(len(rows)<120 and count<12,"pilot_budget")
            capacity(rows,p["cid"],p["maximum"])
            q=dict(p,id=secrets.token_hex(16),slot=len(rows)+1,decision=count)
            db.execute("insert into attempts71 values(?,?,?,?,NULL)",(q["id"],q["slot"],pos,json.dumps(q)))
            db.execute("insert into provider_grants values(?,?,?,?,?,?,?,?,?,?,?,?,?,'pending',0,NULL,NULL)",
                (q["id"],self._scope,p["stage"],p["experiment"],p["run"],p["config"],p["route"],p["model"],
                 p["payload"],digest(q),digest(token),p["expires"],p["maximum"]))
        self.plans[q["id"]]=digest(q)
        return q,token
    def take(self,raw,q,t):
        self.gate()
        check(self.plans.get(q["id"])==digest(q) and sha(raw)==q["payload"] and q["expires"]>time.time(),"grant")
        with self.tx() as db:
            self.state(db,q["position"],"running")
            check(db.execute("update provider_grants set consumed=1,state='uncertain' where binding=? and token=? and state='pending' and consumed=0 and expires>?",
                             (digest(q),digest(t),time.time())).rowcount==1,"reuse")
    def capture(self,q,source,data):
        value=identity.project(data,source)
        with self.tx() as db:db.execute("insert into ids71 values(?,?,?)",(q["slot"],source,json.dumps(value)))
        return value
    def complete(self,q,row,generation,amount,error):
        with self.tx() as db:
            if generation and db.execute("select 1 from provider_grants where generation=?",(generation,)).fetchone():error="duplicate generation"
            state="uncertain" if amount is None else "excess" if amount>q["maximum"] else "discrepancy" if error else "confirmed"
            check(db.execute("update provider_grants set state=?,actual=?,generation=? where binding=? and state='uncertain'",
                             (state,amount,generation,digest(q))).rowcount==1,"settlement")
            rows=self.rows(db)
            row.update(billing_status=state,stop=error,remaining_attempts=120-len(rows),liability_nano=q["maximum"] if amount is None else 0,
                remaining_unit_admission=240000000-sum(x["maximum"] for x in rows),
                remaining_config_admission=120000000-sum(x["maximum"] for x in rows if x["config"]==q["config"]),
                remaining_pilot_nano=1000000000-sum(x["actual"] or x["maximum"] if x["actual"] is None else x["actual"] for x in rows))
            db.execute("update attempts71 set record=? where id=?",(json.dumps(row),q["id"]))
        if error:raise Blocked(error)
