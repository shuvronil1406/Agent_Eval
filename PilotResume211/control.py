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
    return rows[210:]
CELLS=scope()
def validate(cell):
    check(211<=cell["order"]<=240 and cell==CELLS[cell["order"]-211] and port.runner.digest({k:v for k,v in cell.items() if k!="cell_hash"})==cell["cell_hash"],"cell")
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
    return raw,dict(stage="PilotResume211",experiment="pilot-resume211",run="unit-"+str(cell["matched_unit"]),plan=PLAN,cell=cell["cell_hash"],position=cell["order"],
        level=cell["level"],trial=cell["trial"],config=cell["config_hash"],cid=cell["config"],model=cell["model"],route=cell["route"],
        requested_provider=P["provider"],requested_quantization=cell["precision"],requested_tier=cell["tier"],reasoning=cell["reasoning"],
        payload=sha(raw),mapping=bound,input=n,wire_bytes=len(raw),framing=e["framing"],output=256,rates=x["pricing"],
        price_hash=digest(x["pricing"]),pricing_epoch=meta["utc_epoch"],expected_nano=n*a+32*o,maximum=maximum,exposure_nano=maximum,
        expires=min(int(time.time())+25,int(meta["utc_epoch"])+60))

PREV="ec5a03d70ef5b61c02331f4fab34da9e9dde797e9282a4c43bb65c813480d454"
import math
WIDTH=json.loads((A/"HISTORICAL_FIXTURES.json").read_bytes())["public_bytes"]
ENVELOPE=[max(1000+500*j,900+math.ceil(1.12*(WIDTH[str(j)][3] if str(j) in WIDTH else 5310+650*(j-8))))*190+256000 for j in range(12)]
def needed(pos,done=0):
    return sum(ENVELOPE[done:])+((10-pos%10)%10)*sum(ENVELOPE)
HELD=1617420
R149=ROOT.parent/"PilotResume149"
R164=ROOT.parent/"PilotResume164"
R197=ROOT.parent/"PilotResume197"
LINK="5c684b5c6cda30c4f909ed8a6662c8bac8485b474f8a30fb6f8370301623a181"
LINK164="0c48b73a08b7eb1430997490a82eb3deb249e0002a0de96cf73345fbe96e9f39"
LINK149="01f6a3f3327645247f4dcaf7b9daa7580c5f3d9a68b957ddead6f02835ba33ba"
PF=ROOT.parent/"PilotFinal"
PFSHA="15a4f2e5e3005b2398dfcbbabdb4f6a74e1ffc0777ba73742b5f15f5d5be5e8c"
PC=ROOT.parent/"PilotCompletion"
PCSHA="0fa45625c27becaedb6a969895c50a22fc469c4b5f78ce00c46dc282bb9a9313"
AVAILABLE=741835600
B31=ROOT.parent/"Stage7B31"
HANDOFF="bf37d97f2936e9a8b7f4d46ff174e3415acbb0d4f0bedf25661a01d490ffcbfc"
def exposure(rows):
    return sum(x["maximum"] if x["actual"] is None else x["actual"] for x in rows)
def coverage(rows,pos,done,amount):
    future=needed(pos,done)+amount
    check(exposure(rows)+future<=AVAILABLE,"complete unit coverage")
def capacity(rows,cid,value,unit="unit-2"):
    group=[r for r in rows if r["run"]==unit]
    block=[r for r in group if r["config"]==C[cid]["hash"]]
    check(len(rows)<360 and len(group)<120 and len(block)<60,"attempts")
    check(0<=value<=2000000 and exposure(rows)+value<=AVAILABLE and exposure(rows)+value+258331380<=9410937168,"pilot")
    check(exposure(group)+value<=240000000,"unit")
    check(exposure(block)+value<=120000000,"block")
def history(db):
    old=db.execute("select state,actual from provider_grants where scope='actual' and stage in ('6B.3','6B.3.1') order by rowid").fetchall()
    check([tuple(r) for r in old]==[("discrepancy",25140),("confirmed",81860),("confirmed",28780),("confirmed",31200)],"historical")
    check(db.execute("select count(*) from resolution631 join provider_grants using(id) where state='discrepancy'").fetchone()[0]==1,"resolution")
    check(all(db.execute("select phase from "+t).fetchone()[0]=="closed" for t in ("seq63","seq631")),"old grant")
    check(not db.execute("select 1 from provider_grants where scope='actual' and stage not in ('6B.3','6B.3.1','7B.1','7B.2','7B.2.1','7B.2.2','7B.2.4','7B.3','7B.3.1','PilotCompletion','PilotFinal','PilotResume149','PilotResume164','PilotResume197','PilotResume211')").fetchone(),"unexpected spend")
    check([tuple(r) for r in db.execute("select * from unit71")]==[(PLAN,11,"closed")],"predecessor")
    check(tuple(db.execute("select count(*),sum(actual),sum(maximum),count(distinct generation) from provider_grants join attempts71 using(id) where scope='actual' and stage='7B.1' and state='confirmed' and consumed=1").fetchone())==(40,5124600,23695800,40),"carry")
    check(db.execute("select count(*) from provider_grants where stage='7B.1'").fetchone()[0]==40 and db.execute("select count(distinct seal) from cells71 where position between 1 and 10 and outcome is not null").fetchone()[0]==10,"sealed")
    check(not db.execute("select generation from provider_grants where scope='actual' and generation is not null group by generation having count(*)>1").fetchone(),"generation")
PREVIOUS="ad3eeab2eb7230dbd71931781bf6b64643fe948f868b822a1159aaef5f9ef152"
OLD=ROOT.parent/"Stage7B2"
def carry(db):
    check(tuple(db.execute("select cursor,state from unit72").fetchone())==(14,"closed"),"prior")
    old=[dict(r) for r in db.execute("select * from provider_grants join attempts72 using(id) where stage='7B.2' order by slot")]
    check(len(old)==35 and sum(r["maximum"] for r in old)==19815270 and all(r["state"]=="confirmed" for r in old[:-1]),"carry")
    r=old[-1]
    a=json.loads(db.execute("select detail from settlement721 where id=?",(r["id"],)).fetchone()[0])
    check(a==json.loads((PRIOR/"SETTLEMENT.json").read_bytes()) and a["state"]=="confirmed" and a["independent_nano"]==51600 and r["state"]=="uncertain","resolution")
    r.update(state="confirmed",actual=a["independent_nano"])
    check(sum(x["actual"] for x in old)==1755320,"prior cost")
    check(tuple(db.execute("select cursor,state from unit721").fetchone())==(18,"closed"),"previous")
    last=[dict(r) for r in db.execute("select * from provider_grants join attempts721 using(id) where stage='7B.2.1' order by slot")]
    r=last[-1]
    a=json.loads(db.execute("select detail from settlement722 where id=?",(r["id"],)).fetchone()[0])
    check(len(last)==25 and a==json.loads((PRE/"SETTLEMENT.json").read_bytes()) and a["state"]=="confirmed" and r["state"]=="uncertain" and a["charge"]==284040,"hold")
    r.update(state="confirmed",actual=a["charge"])
    check(sum(x["maximum"] for x in old+last)==33798740 and sum(x["actual"] for x in old+last)==5086620,"carry")
    check(tuple(db.execute("select cursor,state from unit722").fetchone())==(25,"closed"),"previous cursor")
    more=[dict(x) for x in db.execute("select * from provider_grants join attempts722 using(id) where stage='7B.2.2' order by slot")]
    rows=old+last+more
    check(len(rows)==122 and sum(r["run"]=="unit-3" for r in rows)==40 and all(r["state"]=="confirmed" for r in rows),"history")
    check(sum(r["maximum"] for r in rows)+23695800==101805740 and sum(r["actual"] for r in rows)+5124600==25269840,"prior balance")
    return rows
PRE=ROOT.parent/"Stage7B22"
PREHASH="c6ddf618dd8aeb91341051cde238df67e8eafc7729b84481fda1efe2e34826fb"
PRIOR=ROOT.parent/"Stage7B21"
LAST="5622862ceb4e9820b6e36493b86586e7a636b95931800bb71706aa63d7b08e4a"
BLOCKED=ROOT.parent/"Stage7B23"
HOLD="5f64e8a637fc7487c38d5aea8cd9ee268b450fdfa9dd7b7947d719125aeb921a"
C1=ROOT.parent/"Stage7B24"
C1HASH="3e5c7542da75b255da2459cfeab6e08b3b20e60ae6a081203de3a83ba79bb53e"
def previous(db):
    history(db)
    prev=carry(db)
    c1=list(db.execute("select * from provider_grants where stage='7B.2.4' and scope='actual'"))
    check(len(c1)==140 and all(r["state"]=="confirmed" for r in c1),"prior")
    check(tuple(db.execute("select cursor,state from unit724").fetchone())==(41,"closed"),"prior cursor")
    check(23695800+sum(r["maximum"] for r in prev+c1)==219807820 and 5124600+sum(r["actual"] for r in prev+c1)==46347960,"carry")
B3=ROOT.parent/"Stage7B3"
PARENT="eadd2a808487c28e17bf3b112b721732f6999defb8cea8102acaf34d174a9bf1"
def settled(db):
    previous(db)
    check(tuple(db.execute("select cursor,state from unit73").fetchone())==(121,"closed"),"cursor")
    a=db.execute("select detail from settlement731 join attempts73 using(id) where slot=440").fetchall()
    check(len(a)==1 and json.loads(a[0][0])==json.loads((B31/"SETTLEMENT.json").read_bytes()) and json.loads(a[0][0])["charge"]==164440,"settlement")
    check(tuple(db.execute("select count(*),sum(maximum),sum(actual) from provider_grants where stage='7B.3'").fetchone())==(440,319594840,84793260),"history")
    check(tuple(db.execute("select count(*),sum(maximum),sum(actual) from provider_grants join attempts73 using(id) where position=121").fetchone())==(6,5156070,457100),"carry")
def handoff(db):
    settled(db)
    check(tuple(db.execute("select cursor,state from unitr197").fetchone())==(210,"closed"),"previous closed")
    check(tuple(db.execute("select count(*),sum(actual),sum(maximum),max(position),sum(position=210) from attemptsr197 join provider_grants using(id) where state='confirmed'").fetchone())==(70,7549540,44597140,210,4),"prior requests")
    check(db.execute("select count(*) from dispatchr197").fetchone()[0]==70 and db.execute("select count(*) from resolutionr197").fetchone()[0]==70,"previous dispatch")
    check(tuple(db.execute("select cursor,state from unitr164").fetchone())==(196,"closed"),"previous closed")
    check(tuple(db.execute("select count(*),sum(actual),sum(maximum),max(position),sum(position=196) from attemptsr164 join provider_grants using(id) where state='confirmed'").fetchone())==(207,50118900,180647870,196,1),"prior requests")
    check(db.execute("select count(*) from dispatchr164").fetchone()[0]==207,"previous dispatch")
    check([tuple(x) for x in db.execute("select position=196,count(*),sum(actual) from attemptsr164 join provider_grants using(id) where position>=191 group by position=196")]==[(0,44,14348040),(1,1,36620)],"partial")
    check(tuple(db.execute("select count(*),sum(r.actual) from resolutionr164 r join attemptsr164 using(id)").fetchone())==(207,50118900) and db.execute("select count(*) from resolutionr164").fetchone()[0]==207,"prior holds")
    check(tuple(db.execute("select cursor,state from unit731").fetchone())==(128,"closed"),"prior")
    check(tuple(db.execute("select count(*),sum(actual),sum(maximum) from attempts731 join provider_grants using(id)").fetchone())==(59,12586680,65842740),"grants")
    r=db.execute("select * from attempts731 join provider_grants using(id) where slot=59").fetchone()
    x=json.loads(r["record"])
    check(r["position"]==128 and r["consumed"] and r["state"]=="uncertain" and r["actual"] is None and r["generation"] is None and r["maximum"]==660130 and x["http"]==429 and x["accepted"] is False and all(x.get(k) is None for k in ("generation_hash","reported_usd","input_tokens","output_tokens","total_tokens","raw_action")),"429")
    check(db.execute("select count(*) from dispatch731").fetchone()[0]==58 and not db.execute("select 1 from dispatch731 where id=?",(r["id"],)).fetchone() and not db.execute("select 1 from receipts731 where id=?",(r["id"],)).fetchone(),"delivery")
    check(db.execute("select count(*) from attempts731 join provider_grants using(id) where state='confirmed'").fetchone()[0]==58,"settlement")
    check(not db.execute("select 1 from sqlite_master where name='resolutionr211'").fetchone() or not db.execute("select 1 from resolutionr211 where id=?",(r['id'],)).fetchone(),"recompute after disposition")
    check(tuple(db.execute("select cursor,state from unitpc").fetchone())==(144,"closed"),"PC closed")
    check(tuple(db.execute("select count(*),sum(actual),sum(maximum),sum(state='confirmed') from attemptspc join provider_grants using(id)").fetchone())==(117,24874500,103329430,116),"pc grants")
    check(tuple(db.execute("select count(*),sum(actual),sum(maximum) from attemptspc join provider_grants using(id) where position>=141").fetchone())==(24,2016200,19014220),"partial")
    r=db.execute("select * from attemptspc join provider_grants using(id) where slot=117").fetchone()
    x=json.loads(r["record"])
    check(r['position']==144 and r['consumed'] and r['state']=='uncertain' and r['maximum']==957290 and r['generation'] is None and r['actual'] is None and x['http']==429 and x['accepted'] is False and all(x.get(k) is None for k in ("generation_hash","reported_usd","input_tokens","output_tokens","total_tokens","raw_action")),"144 rejection")
    check(not db.execute("select 1 from receiptspc where id=?",(r['id'],)).fetchone() and not db.execute("select 1 from dispatchpc where id=?",(r['id'],)).fetchone() and not db.execute("select 1 from resolutionpc where id=?",(r['id'],)).fetchone(),"delivery")
    check(tuple(db.execute("select cursor,state from unitpf").fetchone())==(148,"closed"),"closed")
    check(db.execute("select 1 from sqlite_master where name='stop_pf' and tbl_name='attemptspf'").fetchone(),"stop")
    check(tuple(db.execute("select count(*),sum(actual),sum(maximum),max(position),sum(position=148) from attemptspf join provider_grants using(id) where state='confirmed'").fetchone())==(24,6161700,19153110,148,7),"PF")
    check(db.execute("select count(*) from attemptspf").fetchone()[0]==24 and db.execute("select count(*) from dispatchpf").fetchone()[0]==24,"prior")
    check(tuple(db.execute("select cursor,state from unitr149").fetchone())==(163,"closed"),"R149")
    check(tuple(db.execute("select count(*),sum(actual),sum(maximum),max(position),sum(position=163) from attemptsr149 join provider_grants using(id) where state='confirmed'").fetchone())==(95,23949960,76212420,163,7),"prior")
    check(tuple(db.execute("select count(*),sum(actual) from attemptsr149 join provider_grants using(id) where position>=161").fetchone())==(31,9980120),"partial")
    check(db.execute("select count(*) from attemptsr149").fetchone()[0]==95 and db.execute("select count(*) from dispatchr149").fetchone()[0]==95,"prior dispatch")
def safe(r):
    return r["state"]=="confirmed" or (r["state"]=="uncertain" and r["actual"] is None and r["generation"] is None and r["record"] and json.loads(r["record"]).get("bounded_rate") is True)
def append_once(db,key,amount,proof):
    check(type(amount)==int and amount>=0 and bool(proof),"proof")
    db.execute("create table if not exists resolutionr211(id text primary key,actual integer,proof text)")
    db.execute("insert or ignore into resolutionr211 values(?,?,?)",(key,amount,proof))
    check(tuple(db.execute("select actual,proof from resolutionr211 where id=?",(key,)).fetchone())==(amount,proof),"conflicting settlement")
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
            if self._scope=="actual":handoff(db)
            db.execute("create table if not exists unitr211(plan text primary key, cursor integer, state text, predecessor text)")
            check(not db.execute("select 1 from unitr211").fetchone(),"consumed")
            db.execute("insert into unitr211 values(?,211,'ready',?)",(PLAN,LINK))
            db.execute("create table sealsr211(pos integer primary key,detail text)")
            db.execute("create table faultsr211(position integer,decision integer,detail text,primary key(position,decision))")
            db.execute("create table cellsr211(position integer primary key,cell text unique,seal text,outcome text)")
            db.execute("create table attemptsr211(id text primary key,slot integer unique,position integer,meta text,record text)")
            db.execute("create table idsr211(slot integer,source text,data text,primary key(slot,source))")
    def finish(self):
        self.plans.clear()
        with self.tx() as db:db.execute("update unitr211 set state='closed'")
    def rows(self,db):
        if self._scope=="actual":handoff(db)
        return db.execute("select * from provider_grants join attemptsr211 using(id) where scope=? and stage='PilotResume211'",(self._scope,)).fetchall()
    def state(self,db,pos,phase):
        check(tuple(db.execute("select plan,cursor,state from unitr211").fetchone())==(PLAN,pos,phase),"position or authority")
    def begin(self,cell):
        self.gate()
        validate(cell)
        with self.tx() as db:
            pos=cell["order"]
            check(pos>=211,"prior")
            self.state(db,pos,"ready")
            rows=self.rows(db)
            check(all(safe(r) for r in rows),"liability")
            unit="unit-"+str(cell["matched_unit"])
            if pos==211 or pos%10==1:coverage(rows,pos,0,0)
            capacity(rows,cell["config"],0,unit)
            db.execute("insert into cellsr211 values(?,?,NULL,NULL)",(pos,cell["cell_hash"]))
            db.execute("update unitr211 set state='running'")
    def checkpoint(self,pos,seal,outcome,recovered=False):
        with self.tx() as db:
            self.state(db,pos,"running")
            db.execute("update cellsr211 set seal=?,outcome=? where position=?",(seal,json.dumps(outcome),pos))
            if outcome is None and not recovered:
                db.execute("update unitr211 set state='closed'")
                return
            db.execute("update unitr211 set cursor=?,state=?",(pos+1,"closed" if pos==240 else "checking" if pos%10==0 else "ready"))
    def reserve(self,raw,p):
        self.gate()
        pos=p["position"]
        check(211<=pos<=240 and p["plan"]==PLAN and p["cell"]==CELLS[pos-211]["cell_hash"] and p["cid"]==CELLS[pos-211]["config"],"cell")
        check(sha(raw)==p["payload"] and p["expires"]>time.time() and time.time()-p["pricing_epoch"]<60,"binding")
        check(0<p["maximum"]==p["exposure_nano"]<=2000000,"pilot_budget")
        check({k:v for k,v in json.loads(raw).items() if k!="messages"}==CELLS[pos-211]["generation"],"generation")
        token=secrets.token_hex(32)
        with self.tx() as db:
            self.state(db,pos,"running")
            rows=self.rows(db)
            check(all(safe(r) for r in rows),"unresolved")
            count=db.execute("select count(*) from attemptsr211 where position=?",(pos,)).fetchone()[0]
            check(len(rows)<360 and count<12,"pilot_budget")
            check(p["run"]=="unit-"+str(CELLS[pos-211]["matched_unit"]) and p["stage"]=="PilotResume211","binding")
            coverage(rows,pos,count+1,p["maximum"])
            capacity(rows,p["cid"],p["maximum"],p["run"])
            q=dict(p,slot=len(rows)+1,decision=count)
            if "id" not in q and self._scope=="fixture":q["id"]=secrets.token_hex(16)
            if self._scope=="actual":provider.watch.guard(q)
            db.execute("insert into attemptsr211 values(?,?,?,?,NULL)",(q["id"],q["slot"],pos,json.dumps(q)))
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
        with self.tx() as db:db.execute("insert into idsr211 values(?,?,?)",(q["slot"],source,json.dumps(value)))
        return value
    def complete(self,q,row,generation,amount,error):
        with self.tx() as db:
            if generation and db.execute("select 1 from provider_grants where generation=?",(generation,)).fetchone():error="duplicate generation"
            state="uncertain" if amount is None else "excess" if amount>q["maximum"] else "discrepancy" if error else "confirmed"
            check(db.execute("update provider_grants set state=?,actual=?,generation=? where binding=? and state='uncertain'",
                             (state,amount,generation,digest(q))).rowcount==1,"settlement")
            if amount is not None:append_once(db,q["id"],amount,digest([q["payload"],generation,amount]))
            rows=self.rows(db)
            row.update(billing_status=state,stop=error,remaining_attempts=360-len(rows),liability_nano=q["maximum"] if amount is None else 0,
                remaining_unit_admission=240000000-exposure(x for x in rows if x["run"]==q["run"]),
                remaining_config_admission=120000000-exposure(x for x in rows if x["run"]==q["run"] and x["config"]==q["config"]),
                remaining_pilot_nano=741835600-sum(x["actual"] or x["maximum"] if x["actual"] is None else x["actual"] for x in rows))
            db.execute("update attemptsr211 set record=? where id=?",(json.dumps(row),q["id"]))
        if error:raise Blocked(error)
