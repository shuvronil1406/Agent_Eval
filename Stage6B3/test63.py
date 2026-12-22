import unittest,socket
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
from session import *
from wire import clean

class Fixture:
    def __init__(self):
        self.fault=""
        self.sent=[]
        self.reject=set()
        self.last={}
    def metadata(self):
        return dict(json.loads((ROOT/"METADATA.json").read_bytes()),utc_epoch=time.time()),Decimal("1")
    def send(self,bank,raw,q,t):
        bank.take(raw,q,t)
        self.sent.append(raw)
        i=len(self.sent)
        if i in self.reject:return 429,{},0
        if self.fault=="timeout":raise TimeoutError()
        if self.fault=="interrupt":raise KeyboardInterrupt()
        if self.fault=="503":return 503,{},0
        g="gen-fixture"+str(i)
        reason=int(q["reasoning"]=="on" or self.fault=="reason")
        model=q["model"]
        label=P["provider"]
        self.last=dict(id=g,total_cost=".000024",provider_name=label,model=model,native_tokens_prompt=100,native_tokens_completion=10)
        if self.fault=="excess":self.last.update(total_cost="0.011")
        if self.fault=="disputed":self.last.update(total_cost=".000025")
        if self.fault=="billing":self.last={}
        action=dict(action="click",target="#blue" if q["step"]!="C" else "#pulse")
        if q["step"]=="C" and i>3:action=dict(action="finish")
        if self.fault=="wait" and q["step"]=="C":action=dict(action="wait")
        return 200,dict(id=g,model=model,provider=label if self.fault!="route" else "other",
            choices=[dict(message=dict(content=json.dumps(action),reasoning="hidden fixture"),finish_reason="stop")],
            usage={} if self.fault=="usage" else dict(prompt_tokens=100,completion_tokens=10,total_tokens=110,
                completion_tokens_details=dict(reasoning_tokens=reason),cost=".000024")),None
    def bill(self,g):return dict(self.last)
    def rejection(self,status,data):return status==429

class Tests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.bank=Bank(self.root/"fixture.sqlite")
        self.bank.start()
        self.f=Fixture()
        self.s=Session(self.bank,self.f)
        self.raw,self.q=quote("A",OBS,*self.f.metadata())
        orig=socket.socket.connect
        def local(sock,addr):
            if addr[0] not in ("127.0.0.1","::1"):raise AssertionError("network denied")
            return orig(sock,addr)
        guard=patch.object(socket.socket,"connect",local)
        guard.start()
        self.addCleanup(guard.stop)
    def test_early(self):
        result=self.s.run(self.root/"browser")
        self.assertTrue(result["dashboard"] and result["replay"])
        self.assertTrue(result["outcome"])
        self.assertLess(len(self.f.sent),10)
        self.assertNotIn("hidden fixture",json.dumps(self.s.rows))
    def test_exhaust(self):
        self.f.fault="wait"
        result=self.s.run(self.root/"browser")
        self.assertEqual(len(self.f.sent),10)
        self.assertIsNone(result["outcome"])
        self.assertEqual(result["stop"],"integration_budget")
    def test_retry(self):
        self.f.reject={1}
        self.s.attempt("A",OBS)
        a,b=self.s.rows
        self.assertEqual(a["id"],b["parent"])
        self.assertNotEqual(a["id"],b["id"])
        self.assertEqual(self.f.sent[0],self.f.sent[1])
        self.assertEqual(sum(x["maximum"] for x in self.bank.monitor()),20000000)
    def test_second(self):
        self.f.reject={1,3}
        self.s.attempt("A",OBS)
        self.assertRaises(Blocked,self.s.attempt,"B",OBS)
        self.assertEqual(len(self.f.sent),3)
    def test_retry_failed(self):
        self.f.reject={1,2}
        self.assertRaises(Blocked,self.s.attempt,"A",OBS)
        self.assertEqual(len(self.f.sent),2)
    def test_faults(self):
        for fault in ("excess","disputed","reason","route","usage","billing","timeout","503","interrupt"):
            with self.subTest(fault=fault),TemporaryDirectory() as d:
                bank=Bank(Path(d)/"fixture.sqlite")
                bank.start()
                f=Fixture()
                f.fault=fault
                s=Session(bank,f)
                self.assertRaises(Blocked,s.attempt,"A",OBS)
                self.assertEqual(len(f.sent),1)
                self.assertRaises(Blocked,s.attempt,"A",OBS)
                if fault=="excess":self.assertEqual(bank.monitor()[0]["actual"],11000000)
                if fault in ("timeout","503","interrupt","billing"):self.assertEqual(bank.monitor()[0]["state"],"uncertain")
    def test_denied(self):
        with patch.object(provider,"key",return_value="authorized-looking-fixture"):
            self.assertRaises(Blocked,Wire().send,self.bank,self.raw,self.q,"fake")
            self.assertRaises(Blocked,Session,Bank(),self.f)
        self.assertRaises(Blocked,clean,b'{"data":"fixture_secret"}',"fixture_secret")
    def test_tamper(self):
        q,t=self.bank.reserve63(self.raw,self.q)
        for b,v in [(self.raw+b" ",q),(self.raw,dict(q,route="other"))]:
            self.assertRaises(Blocked,self.bank.take,b,v,t)
        self.bank.take(self.raw,q,t)
        self.assertRaises(Blocked,self.bank.take,self.raw,q,t)
        self.assertRaises(Blocked,Bank(self.root/"fixture.sqlite").start)
        self.assertEqual(self.bank.monitor()[0]["state"],"uncertain")
    def test_expiry(self):
        q,t=self.bank.reserve63(self.raw,self.q)
        with patch.object(time,"time",return_value=q["expires"]+1):
            self.assertRaises(Blocked,self.bank.take,self.raw,q,t)
    def test_concurrent(self):
        def run(_):
            try:self.bank.reserve63(self.raw,self.q)
            except Blocked:return 0
            return 1
        with ThreadPoolExecutor(2) as pool:self.assertEqual(sum(pool.map(run,range(2))),1)
    def test_cap(self):
        self.s.attempt("A",OBS)
        with self.bank.tx() as db:db.execute("update provider_grants set maximum=90000001")
        self.assertRaises(Blocked,self.s.attempt,"B",OBS)
    def test_gates(self):
        m,_=self.f.metadata()
        for x in [dict(m,utc_epoch=0),dict(m,routes=[]),dict(m,key_sufficient=False),dict(m,reasoning={})]:
            self.assertRaises(Blocked,quote,"A",OBS,x,1)
        self.assertRaises(Blocked,quote,"A",OBS,m,0)
        self.assertRaises(Blocked,quote,"A",dict(OBS,goal="other"),m,1)
    def test_finish(self):
        self.bank.finish()
        self.assertRaises(Blocked,self.s.attempt,"A",OBS)
    def test_observer(self):
        self.s.attempt("A",OBS)
        self.s.attempt("B",OBS)
        with port.runner.Browser() as b:
            port.episode(b,port.runner.TASKS["F1-1"],"L0",self.s,self.root/"browser",lambda e:1/0)
        self.assertEqual(port.recording(self.root/"browser")[-1]["event_type"],"run_completed")
if __name__=="__main__":unittest.main(verbosity=2)


