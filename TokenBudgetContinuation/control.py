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
sys.path.append(str(ROOT.parent/"PilotResume211"))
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
    order="A3-1 A3-3 A3-2 A3-4 F1-2 F1-1 F1-4 F1-3 B1-4 B1-2 B1-3 B1-1 D2-2 D2-1 D2-4 D2-3 E2-4 E2-1 E2-2 E2-3".split()
    for i,x in enumerate(rows[40:]):
        config=x["config"]
        check(config in ("M4","M5") and (x["order"],x["matched_unit"],x["block"],x["task"],x["trial"])==(41+i,5+i//10,9+i//5,order[i//10],1),"order")
        if i%10==0:
            group=rows[i+40:i+50]
            check(all(len({c["config"] for c in g})==1 and sorted(c["level"] for c in g)==["L0","L1","L2","L3","L4"] for g in [group[:5],group[5:]]) and group[0]["config"]!=group[-1]["config"],"block")
        for k in "trial model canonical prompt route tier precision reasoning generation config_hash benchmark protocol".split():
            check(x[k]==rows[5 if config=="M4" else 0][k],k)
        t=port.runner.TASKS[x["task"]]
        check(x["realization"]==port.runner.digest(t) and t["seed"]==x["seed"] and t["max_decisions"]==12 and x["fresh"] and not x["launch_eligible"],"binding")
    return rows
CELLS=scope()
def validate(cell):
    check(1<=cell["order"]<=240 and CELLS[cell["order"]-1]==cell,"source")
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
HELD=1617420
AVAILABLE=90823240
LIMIT={2048:3000000,4096:6000000}
def exposure(rows):return sum(x["maximum"] if x["actual"] is None else x["actual"] for x in rows)
def append_once(db,key,amount,proof):
    check(type(amount)==int and amount>=0 and bool(proof),"proof")
    db.execute("create table if not exists resolutionbudgetext(id text primary key,actual integer,proof text)")
    db.execute("insert or ignore into resolutionbudgetext values(?,?,?)",(key,amount,proof))
    check(tuple(db.execute("select actual,proof from resolutionbudgetext where id=?",(key,)).fetchone())==(amount,proof),"conflicting settlement")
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
            if self._scope=="actual":
                check(tuple(db.execute("select cursor,state from unitr211").fetchone())==(241,"closed"),"pilot")
                check(tuple(db.execute("select count(*),sum(actual),sum(state='confirmed') from provider_grants where stage='TokenBudgetV1'").fetchone())==(24,9176760,24),"carry")
                check(not db.execute("select 1 from provider_grants where stage='TokenBudgetContinuation'").fetchone(),"prior")
            check(not db.execute("select 1 from sqlite_master where name='unitbudgetext'").fetchone(),"consumed")
            db.execute("create table unitbudgetext(plan text primary key,cursor integer,state text)")
            db.execute("insert into unitbudgetext values(?,1,'running')",(self.plan,))
            db.execute("create table attemptsbudgetext(id text primary key,slot integer unique,position integer unique,meta text,record text)")
            db.execute("create table idsbudgetext(slot integer,source text,data text,primary key(slot,source))")
    def finish(self):
        self.plans.clear()
        with self.tx() as db:db.execute("update unitbudgetext set state='closed'")
    def rows(self,db):
        return db.execute("select * from provider_grants join attemptsbudgetext using(id) where scope=? and stage='TokenBudgetContinuation' order by slot",(self._scope,)).fetchall()
    def state(self,db,pos,phase):
        check(tuple(db.execute("select * from unitbudgetext").fetchone())==(self.plan,pos,phase),"cursor")
    def reserve(self,raw,p):
        self.gate()
        pos=p["position"]
        check(1<=pos<=len(self.targets)<=100 and p["plan"]==self.plan and (p["payload"],p["maximum"],p["output"])==self.targets[pos-1],"frozen request")
        check(sha(raw)==p["payload"] and p["expires"]>time.time() and 0<=time.time()-p["pricing_epoch"]<60,"binding")
        check(0<p["maximum"]==p["exposure_nano"]<=LIMIT[p["output"]] and p["stage"]=="TokenBudgetContinuation","cap")
        token=secrets.token_hex(32)
        with self.tx() as db:
            self.state(db,pos,"running")
            rows=self.rows(db)
            check(len(rows)==pos-1 and all(r["state"]=="confirmed" for r in rows),"order")
            check(exposure(rows)+p["maximum"]<=AVAILABLE,"budget")
            q=dict(p,slot=pos,decision=0)
            if "id" not in q and self._scope=="fixture":q["id"]=secrets.token_hex(16)
            if self._scope=="actual":provider.watch.guard(q)
            db.execute("insert into attemptsbudgetext values(?,?,?,?,NULL)",(q["id"],q["slot"],pos,json.dumps(q)))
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
            check(0<=time.time()-q["pricing_epoch"]<60,"stale")
            if self._scope=="actual":provider.watch.guard(q,True)
            check(db.execute("update provider_grants set consumed=1,state='uncertain' where binding=? and token=? and state='pending' and consumed=0 and expires>?",
                             (digest(q),digest(t),time.time())).rowcount==1,"reuse")
    def capture(self,q,source,data):
        value=identity.project(data,source)
        with self.tx() as db:db.execute("insert into idsbudgetext values(?,?,?)",(q["slot"],source,json.dumps(value)))
        return value
    def complete(self,q,row,generation,amount,error):
        with self.tx() as db:
            if generation and db.execute("select 1 from provider_grants where generation=?",(generation,)).fetchone():error="duplicate generation"
            state="uncertain" if amount is None else "excess" if amount>q["maximum"] else "discrepancy" if error else "confirmed"
            check(db.execute("update provider_grants set state=?,actual=?,generation=? where binding=? and state='uncertain'",
                             (state,amount,generation,digest(q))).rowcount==1,"settlement")
            if amount is not None:append_once(db,q["id"],amount,digest([q["payload"],generation,amount]))
            rows=self.rows(db)
            row.update(billing_status=state,stop=error,remaining_attempts=len(self.targets)-len(rows),liability_nano=q["maximum"] if amount is None else 0,
                remaining_unit_admission=240000000-exposure(x for x in rows if x["run"]==q["run"]),
                remaining_config_admission=120000000-exposure(x for x in rows if x["run"]==q["run"] and x["config"]==q["config"]),
                remaining_test_nano=100000000-sum(x["actual"] or x["maximum"] if x["actual"] is None else x["actual"] for x in rows))
            db.execute("update attemptsbudgetext set record=? where id=?",(json.dumps(row),q["id"]))
            if not error:db.execute("update unitbudgetext set cursor=cursor+1")
        if error:raise Blocked(error)
