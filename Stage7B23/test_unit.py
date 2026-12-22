from run import *
from unittest.mock import patch
import socket,unittest,multiprocessing
OBS=dict(goal="fixture",visible_state="fixture",feedback="",history=[],available_elements=[])
class Fake:
    def __init__(self,fault=None):self.fault=fault
    def metadata(self):
        x=json.loads((ROOT.parent/"Stage6B31/METADATA.json").read_bytes())
        return dict(x,utc_epoch=time.time(),catalog=dict(x["catalog"],verified_epoch=time.time())),Decimal("1")
    def send(self,b,raw,q,t):
        b.take(raw,q,t)
        if self.fault=="timeout":raise TimeoutError()
        g="gen-test-"+str(q["slot"])
        self.record=dict(id=g,model=q["mapping"]["canonical"],provider_name="DeepInfra",total_cost=".00001",service_tier="default")
        if self.fault=="excess":self.record["total_cost"]=".003"
        if self.fault=="drift":self.record["provider_name"]="other"
        act=dict(action="finish")
        if not self.fault and q["decision"]<3:
            act=dict(action="click",target="#recall" if q["position"]<=20 and q["decision"]==2 else ["#Gold","#Red","#Blue"][q["decision"]])
        return 200,dict(id=g,provider="DeepInfra",model=q["model"],usage={} if self.fault=="usage" else
            dict(prompt_tokens=40,completion_tokens=10,total_tokens=50,cost=".00001",completion_tokens_details=dict(reasoning_tokens=int(q["cid"]=="M5"))),
            choices=[dict(message=dict(content=json.dumps(act),reasoning="secret-fixture"),finish_reason="stop")]),None
    def bill(self,g):return {} if self.fault=="missing" else self.record
def race(path):
    b=Bank(path)
    try:b.reserve(*quote(CELLS[15],OBS,*Fake().metadata()))
    except Blocked:return 0
    return 1
class Tests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.b=Bank(self.root/"fixture.sqlite")
        self.raw,self.p=quote(CELLS[15],OBS,*Fake().metadata())
        orig=socket.socket.connect
        def local(s,addr):
            if addr[0] not in ("127.0.0.1","::1"):raise AssertionError("network")
            return orig(s,addr)
        guard=patch.object(socket.socket,"connect",local)
        guard.start()
        self.addCleanup(guard.stop)
    def begin(self):
        self.b.start()
        self.b.begin(CELLS[15])
    def test_ten(self):
        report=unit(self.b,Fake(),self.root)
        self.assertEqual(len(report),15)
        for i in range(15,30):
            path=self.root/f"ep{i+11:02}"
            events=port.recording(path)
            self.assertEqual(events[0]["condition"],CELLS[i]["level"])
            obs=[e for e in events if e["event_type"]=="observation_generated"]
            self.assertFalse(obs[0]["history"])
            self.assertEqual("#recall" in str(obs[0]["available_elements"]),i<10)
            self.assertIn("expired",obs[2 if 10<=i<20 else 1]["visible_state"])
            if i<10:
                self.assertEqual(len(obs[2]["history"]),1)
                self.assertNotIn("expired",obs[3]["visible_state"])
            self.assertNotIn("secret-fixture",json.dumps(events))
            self.assertEqual(port.runner.replay(path)[1]["seed"],206)
            self.assertTrue((path/"private/receipts.json").exists())
        self.assertRaises(Blocked,self.b.start)
        self.assertRaises(Blocked,self.b.begin,CELLS[15])
        with self.b.tx() as db:self.b.state(db,41,"closed")
    def test_hold(self):
        self.b.start()
        with self.b.tx() as db:db.execute("update unit723 set cursor=31,state='checking'")
        self.assertRaises(Blocked,checkpoint,self.b,self.root,[],30)
        self.assertRaises(Blocked,self.b.begin,CELLS[20])
        self.b.finish()
    def test_scope(self):
        self.begin()
        for x in [*CELLS[:15],dict(CELLS[15],order=10),dict(CELLS[15],order=41),dict(CELLS[15],level="L4"),CELLS[15],CELLS[16]]:
            self.assertRaises(Blocked,self.b.begin,x)
    def test_key_not_authority(self):
        with patch.object(provider,"key",return_value="synthetic"):
            self.assertRaises(Blocked,Bank().start)
            self.assertRaises(Blocked,Wire().send,self.b,self.raw,{},None)
            self.assertRaises(Blocked,Session,Bank(),Fake(),CELLS[15])
    def test_expiry(self):
        self.begin()
        q,t=self.b.reserve(self.raw,self.p)
        with patch.object(time,"time",return_value=q["expires"]+1):self.assertRaises(Blocked,self.b.take,self.raw,q,t)
    def test_process(self):
        self.begin()
        with multiprocessing.get_context("spawn").Pool(2) as pool:
            self.assertEqual(sum(pool.map(race,[self.b._file]*2)),1)
    def test_tamper_restart(self):
        self.begin()
        q,t=self.b.reserve(self.raw,self.p)
        self.assertRaises(Blocked,self.b.take,self.raw+b" ",q,t)
        self.assertRaises(Blocked,self.b.take,self.raw,dict(q,position=41),t)
        self.b.take(self.raw,q,t)
        self.assertRaises(Blocked,self.b.take,self.raw,q,t)
        other=Bank(self.b._file)
        self.assertRaises(Blocked,other.start)
        self.assertRaises(Blocked,other.reserve,self.raw,self.p)
        self.assertEqual(other.monitor()[0]["state"],"uncertain")
    def test_limits(self):
        r=dict(run="unit-2",config=C["M5"]["hash"],stage="7B.2.3",maximum=120000000,actual=1)
        self.assertRaises(Blocked,capacity,[r],"M5",1)
        self.assertRaises(Blocked,capacity,[dict(r,maximum=240000000)],"M4",1)
        self.assertRaises(Blocked,capacity,[dict(r,stage="other",actual=1000000000)],"M4",1)
        self.assertRaises(Blocked,quote,CELLS[15],dict(OBS,goal="x"*12000),*Fake().metadata())
    def test_stale(self):
        m,r=Fake().metadata()
        for x in [dict(m,utc_epoch=time.time()-61),dict(m,routes=[]),dict(m,credit_sufficient=False)]:
            self.assertRaises(Blocked,quote,CELLS[15],OBS,x,r)
    def test_faults(self):
        for f in ("excess","drift","usage","timeout","missing"):
            with self.subTest(f=f),TemporaryDirectory() as tmp:
                b=Bank(Path(tmp)/"fixture.sqlite")
                b.start();b.begin(CELLS[15])
                s=Session(b,Fake(f),CELLS[15])
                self.assertRaises(Blocked,s.call,OBS)
                self.assertRaises(Blocked,b.reserve,self.raw,self.p)
                if f=="excess":self.assertEqual(b.monitor()[0]["actual"],3000000)
    def test_isolation(self):
        self.begin()
        s=Session(self.b,Fake(),CELLS[15])
        with port.runner.Browser() as b:
            self.assertNotEqual(b.scorer.pid,os.getpid())
            self.assertNotIn("OPENROUTER_API_KEY",os.environ)
            result=port.episode(b,port.runner.TASKS["C1-2"],"L2",s,self.root/"observer",lambda e:1/0)
            self.assertIs(result,True)
        self.assertEqual(port.recording(self.root/"observer")[-1]["event_type"],"run_completed")
if __name__=="__main__":unittest.main(verbosity=2)


