from session import *
from unittest.mock import patch
import unittest,socket
META=json.loads((ROOT/"METADATA.json").read_bytes())
class Fake:
    def __init__(self,fault=""):
        self.fault=fault
        self.sent=0
    def metadata(self):return dict(META,utc_epoch=time.time()),1
    def send(self,bank,raw,q,t):
        bank.take(raw,q,t)
        self.sent+=1
        if self.fault=="timeout":raise TimeoutError()
        if self.fault=="retry" and self.sent==1:return 429,{},0
        g="gen-fixture-"+str(self.sent)
        n=5 if q["step"]=="B" else 0
        action=dict(action="click",target="#blue" if n else "#pulse")
        if self.sent>=3:action=dict(action="finish")
        if self.fault=="wait" and not n:action=dict(action="wait")
        self.data=dict(model=q["mapping"]["canonical"],provider_name=P["provider"],id=g,total_cost=".00002514",
            service_tier="default",native_tokens_prompt=101,native_tokens_completion=11,native_tokens_reasoning=n)
        if self.fault=="bill":self.data["total_cost"]=".00003"
        if self.fault=="revision":self.data["model"]+="-unknown"
        text="" if self.fault=="length" and n else json.dumps(action)
        return 200,dict(model=q["model"],provider=P["provider"],id=g,usage=dict(prompt_tokens=101,completion_tokens=11,total_tokens=112,
            cost=".00002514",completion_tokens_details=dict(reasoning_tokens=n)),choices=[dict(message=dict(content=text,reasoning="hidden-fixture"),finish_reason="stop" if text else "length")]),None
    def bill(self,g):return self.data
    def rejection(self,*args):return True

def seeded(path):
    b=Bank(path/"fixture.sqlite")
    b._file.touch()
    with closing(sqlite3.connect(PROJECT.as_uri()+"?mode=ro",uri=True)) as old,b.tx() as db:
        db.execute("create table seq63(phase,retried)")
        db.execute("insert into seq63 values('closed',0)")
        db.execute("create table slots63(id,slot,parent,meta,record)")
        row=list(old.execute("select * from provider_grants where stage='6B.3'").fetchone())
        row[1]="fixture"
        db.execute("insert into provider_grants values("+",".join("?"*len(row))+")",row)
        db.execute("insert into slots63 values(?,?,?,?,?)",old.execute("select * from slots63 where slot=1").fetchone())
    return b

class Tests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)
        self.bank=seeded(self.path)
        self.ev=self.bank.start(META["catalog"])
        self.f=Fake()
        self.s=Session(self.bank,self.f)
        self.m=self.ev["mapping"]
        self.r=dict(model=self.m["requested"],provider=P["provider"],revision=None,service_tier=None,quantization=None)
        connect=socket.socket.connect
        def local(sock,a):
            if a[0] not in ("127.0.0.1","::1"):raise AssertionError("external")
            return connect(sock,a)
        guard=patch.object(socket.socket,"connect",local)
        guard.start()
        self.addCleanup(guard.stop)
    def test_all_models(self):
        for mid,v in read("snapshot.json").items():
            m=identity.mapping(mid,dict(v["catalog"],verified_epoch=time.time()))
            identity.validate(m,[dict(self.r,model=mid),dict(self.r,model=m["canonical"],quantization="FP8")],P)
    def test_reject(self):
        for k,v in [("model",self.r["model"]+"-20260225"),("model","qwen/qwen3.5-27b"),("model","other"),("revision","r2"),
                    ("quantization","fp4"),("provider","other"),("service_tier","priority"),("service_tier","flex")]:
            with self.subTest(k=k,v=v):self.assertRaises(Blocked,identity.validate,self.m,[self.r,dict(self.r,**{k:v})],P)
        self.assertRaises(Blocked,identity.mapping,self.r["model"],dict(META["catalog"],canonical_slug="changed"))
    def test_capture(self):
        self.f.fault="revision"
        self.assertRaises(Blocked,self.s.attempt,"B",OBS)
        with self.bank.tx() as db:
            self.assertEqual(db.execute("select count(*) from identities631").fetchone()[0],2)
        self.assertIn("unknown",self.s.rows[0]["generation_identity"]["model"])
    def test_history(self):
        self.assertEqual(self.ev["additional_nano"],0)
        self.assertEqual(self.bank.monitor()[0]["actual"],25140)
        self.assertRaises(Blocked,self.bank.start,META["catalog"])
        self.assertRaises(Blocked,self.s.attempt,"A",OBS)
        self.bank.finish()
        self.assertRaises(Blocked,self.s.attempt,"B",OBS)
    def test_interrupted(self):
        self.f.fault="timeout"
        self.assertRaises(Blocked,self.s.attempt,"B",OBS)
        self.assertEqual(self.bank.monitor()[-1]["state"],"uncertain")
    def test_bill(self):
        self.f.fault="bill"
        self.assertRaises(Blocked,self.s.attempt,"B",OBS)
        self.assertEqual(self.bank.monitor()[-1]["state"],"discrepancy")
    def test_retry(self):
        self.f.fault="retry"
        r=self.s.attempt("B",OBS)
        self.assertEqual(r["slot"],3)
        self.assertEqual(r["parent"],self.s.rows[0]["id"])
    def test_limit(self):
        self.f.fault="wait"
        r=self.s.run(self.path/"trace")
        self.assertEqual((self.f.sent,r["outcome"],r["stop"]),(9,None,"integration_budget"))
        self.assertEqual(sum(x["maximum"] for x in self.bank.monitor()),100000000)
    def test_exposure(self):
        with self.bank.tx() as db:db.execute("update provider_grants set maximum=90000001")
        self.assertRaises(Blocked,self.s.attempt,"B",OBS)
    def test_synthetic_truncation(self):
        self.f.fault="length"
        r=self.s.run(self.path/"trace")
        self.assertTrue(r["dashboard"] and r["replay"] and r["outcome"])
        self.assertTrue(self.s.rows[0]["parse_error"])
        self.assertNotIn("hidden-fixture",json.dumps(self.s.rows))
    def test_credential(self):
        self.assertFalse(provider.permitted())
        self.assertRaises(Blocked,Session,Bank(),self.f)
        self.assertEqual(identity.project({"model":"sk-or-synthetic"},"response")["model"],"[redacted]")
    def test_payload(self):
        raw,q=quote("B",OBS,*self.f.metadata())
        b=json.loads(raw)
        self.assertEqual(b["provider"]["quantizations"],["fp8"])
        self.assertEqual(b["service_tier"],"default")
        req,t=self.bank.reserve63(raw,q)
        self.assertRaises(Blocked,self.bank.take,raw+b" ",req,t)
        self.bank.take(raw,req,t)
        self.assertRaises(Blocked,self.bank.take,raw,req,t)
if __name__=="__main__":unittest.main(verbosity=2)


