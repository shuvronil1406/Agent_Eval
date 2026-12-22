"""6B.1.0. Only reviewed immutable plan entries can be reserved. No network."""
import hashlib,json,sqlite3,time,secrets
from contextlib import contextmanager,closing
from pathlib import Path
from decimal import Decimal,ROUND_CEILING
from types import MappingProxyType

HOME=Path(__file__).resolve().parent
PROJECT=HOME.parent/'Benchmark_V2/results_5b/project.sqlite'
ANCHOR='8a229f9a89018150e5fb088349bd7952caf081316af3b534d9c6d70d7e0eacde'
# No approved plan or balance attestation in 6B.1.
APPROVED=MappingProxyType({})
PROJECT_CAP=9410937168-1410000000-937168
STAGE_CAP=500000000
PLAN_CAP=20000000
REQUEST_CAP=5000000

class Hold(Exception):pass
def need(ok):
    if not ok:raise Hold('financial hold')
def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def nano(amount):
    d=Decimal(str(amount))
    need(d.is_finite() and d>=0)
    return int((d*10**9).to_integral_value(rounding=ROUND_CEILING))

class Authority:
    def __init__(self):
        need(hashlib.sha256(str(PROJECT.resolve()).casefold().encode()).hexdigest()==ANCHOR)
        self._file=PROJECT.resolve()
        self._scope='actual'
        self._plans=APPROVED

    @contextmanager
    def tx(self):
        if self._scope=='actual':
            need(self._file==PROJECT.resolve() and self._file.exists() and self._plans is APPROVED)
        with closing(sqlite3.connect(self._file.as_uri()+'?mode=rw',uri=True,timeout=10)) as db,db:
            db.row_factory=sqlite3.Row
            db.execute('BEGIN IMMEDIATE')
            db.execute("""CREATE TABLE IF NOT EXISTS provider_grants(
            id TEXT PRIMARY KEY,scope TEXT,stage TEXT,experiment TEXT,run TEXT,config TEXT,
            route TEXT,model TEXT,payload TEXT,binding TEXT,token TEXT UNIQUE,expires INTEGER,
            maximum INTEGER,state TEXT,consumed INTEGER,actual INTEGER,generation TEXT)""")
            yield db

    def check(self,r,body):
        # Exact hashes pinned by a separate approval, never supplied by the dashboard.
        need(self._plans.get(r["id"])==digest(r) and r["payload"]==digest(body))
        need(r["stage"]=="6B.2" and r["expires"]>time.time() and r["verified"] is True)
        need(r["model"]==body["model"] and body["provider"]==dict(only=[r["route"]],
             order=[r["route"]],allow_fallbacks=False,require_parameters=True))
        need(body["max_tokens"]==r["output"] and 0<r["output"]<=256)
        need(type(r["input"]) is int and r["input"]>0)
        # Additional reasoning rate is only an explicit surcharge.
        counts=(r["input"],r["output"],r["input"],r["input"],r["output"],1)
        rates=r["rates"]
        need(len(rates)==6 and None not in rates)
        maximum=sum(nano(p)*n for p,n in zip(rates,counts))
        need(0<maximum==r["maximum"]<=REQUEST_CAP)
        need(all(type(x) is int and x>=maximum for x in r["headroom"]) and len(r["headroom"])==6)

    def reserve(self,r,body):
        token=secrets.token_hex(32)
        with self.tx() as db:
            self.check(r,body)
            rows=db.execute("SELECT * FROM provider_grants WHERE scope=?",(self._scope,)).fetchall()
            need(all(x["state"] in ("confirmed","released") for x in rows))
            spent=sum(x["actual"] or 0 for x in rows)
            need(len(rows)<4 and spent+r["maximum"]<=min(PROJECT_CAP,STAGE_CAP,PLAN_CAP,*r["headroom"]))
            need(not any(x["id"]==r["id"] for x in rows))
            db.execute("INSERT INTO provider_grants VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,'pending',0,NULL,NULL)",
                (r["id"],self._scope,r["stage"],r["experiment"],r["run"],r["config"],r["route"],
                 r["model"],r["payload"],digest(r),digest(token),r["expires"],r["maximum"]))
        return token

    def consume(self,r,body,token):
        with self.tx() as db:
            self.check(r,body)
            need(db.execute("""UPDATE provider_grants SET consumed=1,state='uncertain'
                WHERE scope=? AND binding=? AND token=? AND state='pending' AND consumed=0""",
                (self._scope,digest(r),digest(token))).rowcount==1)

    def release(self,request):
        with self.tx() as db:
            need(db.execute("""UPDATE provider_grants SET state='released'
            WHERE id=? AND scope=? AND consumed=0 AND state='pending'""",(request,self._scope)).rowcount==1)

    def settle(self,request,report):
        with self.tx() as db:
            x=db.execute("SELECT * FROM provider_grants WHERE id=? AND scope=?",(request,self._scope)).fetchone()
            need(x and x["state"]=="uncertain" and x["consumed"])
            if report.get("cost") is None:raise Hold("unknown charge")
            amount=nano(report["cost"])
            generation=report.get("generation")
            unique=generation and not db.execute("SELECT 1 FROM provider_grants WHERE generation=?",(generation,)).fetchone()
            ok=unique and report.get("route")==x["route"] and report.get("model")==x["model"]
            state="excess" if amount>x["maximum"] else "confirmed" if ok else "discrepancy"
            db.execute("UPDATE provider_grants SET state=?,actual=?,generation=? WHERE id=?",
                       (state,amount,generation,request))
        need(state=="confirmed")

    def monitor(self):
        with self.tx() as db:
            return [dict(x) for x in db.execute("""SELECT scope,route,model,state,maximum,actual,consumed
              FROM provider_grants WHERE scope=?""",(self._scope,))]

    def fixture_exchange(self,r,body,wire):
        need(self._scope=="fixture")
        token=self.reserve(r,body)
        self.consume(r,body,token)
        self.settle(r["id"],wire(body))

