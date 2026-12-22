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
    check(cell["config"] in ("M4","M5") and cell["generation"]==dict(CONFIGS[cell["config"]]["generation"],stream=cell.get("delivery",False)) and cell["model"]==provider.model,"source")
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
    check(x["pricing"]==r["pricing"] and meta["reasoning"]==m["reasoning"] and x["max_completion_tokens"]>=2048
          and {"temperature","top_p","reasoning","max_tokens"}<=set(x["supported_parameters"]),"price or capability")
    bound=identity.mapping(cell["model"],meta["catalog"])
    check(bound["canonical"]==cell["canonical"],"revision")
    return x,bound
HELD=1617420+33821390
CONFIGS=json.loads((ROOT.parent/"PrincipalResults/CONFIGURATIONS.json").read_bytes())
LIMITS={"QHM":(6,3000000,18000000),"QP306":(4980,8000000,1720676930)}
def exposure(rows):return sum(x["maximum"] if x["actual"] is None else x["actual"] for x in rows)
def append_once(db,key,amount,proof):
    check(type(amount)==int and amount>=0 and bool(proof),"proof")
    db.execute("create table if not exists resolutionqwtrialr15(id text primary key,actual integer,proof text)")
    db.execute("insert or ignore into resolutionqwtrialr15 values(?,?,?)",(key,amount,proof))
    check(tuple(db.execute("select actual,proof from resolutionqwtrialr15 where id=?",(key,)).fetchone())==(amount,proof),"conflicting settlement")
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
            if self._scope=='actual':
                check(tuple(db.execute("select * from qrun").fetchone())==(json.loads((ROOT/'AUTH.json').read_bytes())['prior'],'closed') and db.execute('select count(*) from qreq').fetchone()[0]==0,'prior session')
                check(tuple(db.execute("select count(*),sum(actual),sum(state='uncertain') from provider_grants").fetchone())==(2848,538249800,19),"prior ledger")
                check(tuple(db.execute("select * from qrunr2").fetchone())==(json.loads((ROOT/'AUTH.json').read_bytes())['linked'],'closed'),'linked')
                check(tuple(db.execute("select count(*),sum(actual),sum(case when actual is null then maximum else 0 end) from provider_grants where stage='QC1'").fetchone())==(3,123920,2276950),'carry')
                check(tuple(db.execute("select * from qrunr3").fetchone())==(json.loads((ROOT/'AUTH.json').read_bytes())['link3'],'closed'),'linked3')
                check(tuple(db.execute("select count(*),sum(actual),sum(case when actual is null then maximum else 0 end) from provider_grants where stage='QC2'").fetchone())==(8,544600,2243130),'carry3')
                check(tuple(db.execute("select * from qrunr4").fetchone())==(json.loads((ROOT/'AUTH.json').read_bytes())['link4'],'closed'),'linked4')
                check(tuple(db.execute("select count(*),sum(actual) from provider_grants where stage='QP1'").fetchone())==(9,2728820),'carry4')
                check(tuple(db.execute("select * from qrunr5").fetchone())==(json.loads((ROOT/'AUTH.json').read_bytes())['link5'],'closed'),'linked5')
                check(tuple(db.execute("select count(*),sum(actual),sum(case when actual is null then maximum else 0 end) from provider_grants where stage='QP6'").fetchone())==(41,4544820,5285780),'carry5')
                check(tuple(db.execute("select * from qrunr6").fetchone())==(json.loads((ROOT/'AUTH.json').read_bytes())['link6'],'closed'),'linked6')
                check(tuple(db.execute("select count(*),sum(actual),sum(case when actual is null then maximum else 0 end) from provider_grants where stage='QP16'").fetchone())==(42,4625280,6876080),'carry6')
                check(tuple(db.execute("select * from qrunr7").fetchone())==(json.loads((ROOT/'AUTH.json').read_bytes())['link7'],'closed'),'linked7')
                check(tuple(db.execute("select count(*),sum(actual) from provider_grants where stage='QDX'").fetchone())==(8,905780),'probes')
                check(tuple(db.execute("select count(*),sum(maximum) from provider_grants where stage='QP21' and state='uncertain'").fetchone())==(1,2311530),'hold')
                check(tuple(db.execute("select * from qrunr8").fetchone())==(json.loads((ROOT/'AUTH.json').read_bytes())['link8'],'closed'),'linked8')
                check(tuple(db.execute("select count(*),sum(actual),sum(case when actual is null then maximum else 0 end) from provider_grants where stage='QP26'").fetchone())==(2,430720,2311340),'prior rate')
                check(tuple(db.execute("select * from qrunr9").fetchone())==(json.loads((ROOT/'AUTH.json').read_bytes())['link9'],'closed'),'prior')
                check(tuple(db.execute("select count(*),sum(actual),sum(case when actual is null then maximum else 0 end) from provider_grants where stage='QP31'").fetchone())==(17,5683500,7594840),'previous')
                check(tuple(db.execute("select * from qrunr10").fetchone())==(json.loads((ROOT/'AUTH.json').read_bytes())['link10'],'closed'),'previous')
                check(tuple(db.execute("select cursor,state from unitr211").fetchone())==(241,'closed'),"pilot")
                check(tuple(db.execute("select count(*),sum(actual) from provider_grants where stage in ('6B.3','6B.3.1')").fetchone())==(4,166980),"integration")
            check(not db.execute("select 1 from sqlite_master where name='qrunr15'").fetchone(),"consumed")
            db.execute("create table qrunr15(plan text primary key,state text)")
            db.execute("insert into qrunr15 values(?,?)",(self.plan,'QP306' if self._scope=='actual' else 'QHM'))
            db.execute("create table qclaimr15(pos integer primary key,episode text unique,stage text,hash text,worker integer,started real,ended real,seal text,outcome text)")
            db.execute("create table qreqr15(id text primary key,slot integer unique,pos integer,decision integer,meta text,record text,unique(pos,decision))")
            db.execute("create table idsqwtrialr15(slot integer,source text,data text,primary key(slot,source))")
            db.execute("create table dispatchqwtrialr15(id text primary key)")
    def state(self,d,stage):
        check(time.time()<self.expires and tuple(d.execute("select * from qrunr15").fetchone())==(self.plan,stage),"inactive")
    def finish(self):
        with self.tx() as d:d.execute("update qrunr15 set state='closed'")
        self.plans.clear()
    def claim(self,c):
        self.gate()
        with self.tx() as d:
            self.state(d,c["stage"])
            check(c==self.cells[c["order"]] and c["order"]==(317 if self._scope=="actual" else 0)+d.execute("select count(*)+1 from qclaimr15").fetchone()[0],"claim")
            d.execute("insert into qclaimr15 values(?,?,?,?,?,?,NULL,NULL,NULL)",(c["order"],c["episode_id"],c["stage"],c["cell_hash"],c["worker"],time.time()))
    def end(self,c,h,v):
        with self.tx() as d:check(d.execute("update qclaimr15 set ended=?,seal=?,outcome=? where pos=? and ended is null",(time.time(),h,json.dumps(v),c["order"])).rowcount==1,"duplicate end")
    def totals(self,d,stage):
        return tuple(d.execute("select count(*),coalesce(sum(actual),0),coalesce(sum(case when actual is null then maximum else 0 end),0) from provider_grants where stage=?",(stage,)).fetchone())
    def snapshot(self,stage):
        with self.tx() as db:n,paid,held=self.totals(db,stage)
        return dict(approved_usd=usd(LIMITS[stage][2]),posted_usd=usd(paid),pending_usd=usd(held),reserved_usd=usd(held),remaining_usd=usd(LIMITS[stage][2]-paid-held))
    def reserve(self,raw,p):
        self.gate()
        pos=p['position'];c=self.cells[pos];stage=c['stage'];limit,each,cap=LIMITS[stage]
        check(p['stage']==stage and p['plan']==self.plan and p['cell']==c['cell_hash'] and p['cid']==c['config'] and p['config']==c['config_hash'],"cell")
        check(sha(raw)==p['payload'] and p['expires']>time.time() and 0<=time.time()-p['pricing_epoch']<60,"binding")
        check({k:v for k,v in json.loads(raw).items() if k!='messages'}==c['generation'] and p['output']==2048,"settings")
        if stage=='QHM':check(p['payload']==c["expected"],"context")
        price=p['rates']
        check(price==CONFIGS[c['config']]['pricing'] and len(raw)+192==p['input'],"price")
        value=p['input']*(nano(price['prompt'])+nano(price['input_cache_read']))+2048*nano(price['completion'])
        check(0<value==p['maximum']==p['exposure_nano']<=each,"request limit")
        token=secrets.token_hex(32)
        with self.tx() as d:
            self.state(d,stage)
            check(d.execute("select 1 from qclaimr15 where pos=? and hash=? and ended is null",(pos,c['cell_hash'])).fetchone(),"claim")
            count=d.execute("select count(*) from qreqr15 where pos=?",(pos,)).fetchone()[0]
            check(count==p['decision'] and count<(1 if stage=='QHM' else 12),"sequence")
            check(not d.execute("select 1 from qreqr15 where pos=? and record is null",(pos,)).fetchone(),"sequential")
            n,paid,held=self.totals(d,stage)
            check(n<limit and paid+held+value<=cap,"aggregate cap")
            check(held+paid+value+HELD+40<=self.room,"external cap")
            check(d.execute("select count(*) from qreqr15 where record is null").fetchone()[0]<5,"parallel cap")
            q=dict(p,slot=d.execute("select count(*)+1 from qreqr15").fetchone()[0],reserved_at=time.time())
            if self._scope=="actual":provider.watch.guard(q)
            d.execute("insert into qreqr15 values(?,?,?,?,?,NULL)",(q['id'],q['slot'],pos,count,json.dumps(q)))
            d.execute("insert into provider_grants values(?,?,?,?,?,?,?,?,?,?,?,?,?,'pending',0,NULL,NULL)",
                (q["id"],self._scope,p["stage"],p["experiment"],p["run"],p["config"],p["route"],p["model"],p["payload"],digest(q),digest(token),p["expires"],p["maximum"]))
        self.plans[q["id"]]=digest(q)
        return q,token
    def take(self,raw,q,t):
        self.gate()
        check(self.plans.get(q["id"])==digest(q) and sha(raw)==q["payload"] and q["expires"]>time.time(),"grant")
        with self.tx() as db:
            self.state(db,q["stage"])
            check(0<=time.time()-q["pricing_epoch"]<60,"stale")
            if self._scope=="actual":provider.watch.guard(q,True)
            check(db.execute("update provider_grants set consumed=1,state='uncertain' where binding=? and token=? and state='pending' and consumed=0 and expires>?",
                             (digest(q),digest(t),time.time())).rowcount==1,"reuse")
    def capture(self,q,source,data):
        value=identity.project(data,source)
        with self.tx() as db:db.execute("insert into idsqwtrialr15 values(?,?,?)",(q["slot"],source,json.dumps(value)))
        return value
    def complete(self,q,row,generation,amount,error):
        with self.tx() as db:
            if generation and db.execute("select 1 from provider_grants where generation=?",(generation,)).fetchone():error="duplicate generation"
            state="uncertain" if amount is None else "excess" if amount>q["maximum"] else "discrepancy" if error else "confirmed"
            check(db.execute("update provider_grants set state=?,actual=?,generation=? where binding=? and state='uncertain'",
                             (state,amount,generation,digest(q))).rowcount==1,"settlement")
            if amount is not None:append_once(db,q["id"],amount,digest([q["payload"],generation,amount]))

            row.update(billing_status=state,stop=error,settled_at=time.time(),liability_nano=q['maximum'] if amount is None else 0)
            check(db.execute("update qreqr15 set record=? where id=? and record is null",(json.dumps(row),q["id"])).rowcount==1,"record")
        if error:raise Blocked(error)
