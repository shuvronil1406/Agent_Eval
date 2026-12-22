import unittest, tempfile, pickle
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
from admission import *
from simulate import diagnostic, runner
from transport import Credential

def reseal(x,**delta):
    return seal({**{k:v for k,v in x.items() if k!="hash"},**delta})

class Cases(unittest.TestCase):
    def setUp(self):
        self.db=read("MOE_MODEL_REGISTRY.json")
        self.c=index(self.db["configs"])["M4"]
        self.m,self.r,_=resolve(self.db,self.c)
        self.obs=dict(goal="goal",visible_state="state",feedback=".",available_elements=[],history=[])
        self.b=prepare(self.db,self.c,self.obs)
        self.e=estimate(self.b,self.r)
        self.p=self.r["pricing"]
        self.rates=[self.p["prompt"],self.p["completion"],self.p["input_cache_read"],"0","0","0"]
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"simulation.sqlite"
        self.bank=Simulation(self.path)
        self.req=self.bank.plan(self.c,self.b,self.e,self.r,self.rates)
        self.res=dict(accepted=True,id="generation",route=self.r["tag"],model=self.c["model"],
                      usage=dict(prompt_tokens=100,completion_tokens=10,total_tokens=110,cost="0.00001",
                      completion_tokens_details=dict(reasoning_tokens=0)))
        self.bill=dict(generation="generation",model=self.c["model"],route=self.r["tag"],cost="0.00001",effective_mode="off")
    def record(self):
        return measurement(self.c,self.m,self.r,self.res,self.bill,self.e,self.req["maximum"],10)
    def reserve(self):
        return self.bank.reserve(self.req,self.b)
    def consume(self):
        grant=self.reserve()
        self.bank.consume(self.req,self.b,grant)
        return grant
    def test_new_model(self):
        mid="test/new"
        m=reseal(self.m,id=mid,routes=[dict(self.r,model_id=mid)])
        c=reseal(self.c,id="M100",model=mid,model_hash=m["hash"])
        self.db["models"].append(m)
        self.db["configs"].append(c)
        self.assertEqual(prepare(self.db,c,self.obs)["model"],mid)
    def test_duplicate(self):
        self.assertRaises(Hold,index,[self.c,self.c])
    def test_hash(self):
        self.assertRaises(Hold,resolve,self.db,dict(self.c,hash="0"))
    def test_dense(self):
        m=reseal(self.m,architecture="dense")
        self.assertRaises(Hold,resolve,dict(models=[m]),reseal(self.c,model_hash=m["hash"]))
    def test_schedule(self):
        modes=dict(schedule(self.db))
        self.assertEqual(modes["M6"],{})
        self.assertEqual(modes["M1"]["reasoning"]["effort"],"low")
        for cid in ("M2","M3","M4","M5","M7","M8"):
            self.assertEqual(modes[cid]["reasoning"],dict(enabled=cid in ("M3","M5","M8"),exclude=True))
    def test_efforts(self):
        m=self.db["models"][0]
        for mode in ("low","medium","high"):
            self.assertEqual(reason(m,m["routes"][0],mode)["reasoning"]["effort"],mode)
        self.assertRaises(Hold,reason,m,m["routes"][0],"off")
    def test_unsupported(self):
        for mode in ("unknown","unsupported","low"):
            self.assertRaises(Hold,reason,self.m,self.r,mode)
        self.assertRaises(Hold,reason,self.m,dict(self.r,supported_parameters=[]),"on")
    def test_model_swap(self):
        self.assertRaises(Hold,validate_fixture,self.db,self.c,self.obs,dict(self.b,model="substitute"))
    def test_provider_swap(self):
        self.assertRaises(Hold,validate_fixture,self.db,self.c,self.obs,dict(self.b,provider={}))
    def test_mode_swap(self):
        self.assertRaises(Hold,validate_fixture,self.db,self.c,self.obs,dict(self.b,reasoning={}))
    def test_parameter_rejection(self):
        self.res["accepted"]=False
        self.assertIsNone(self.record()["effective"])
    def test_unknown_reasoning(self):
        self.res["usage"].pop("completion_tokens_details")
        self.assertIsNone(self.record()["reasoning"])
        self.assertFalse(self.record()["reasoning_available"])
    def test_downgrade(self):
        self.c=index(self.db["configs"])["M5"]
        self.bill["effective_mode"]="on"
        self.assertIn("reasoning mismatch",self.record()["deviations"])
    def test_missing_usage(self):
        self.res.pop("usage")
        self.assertIsNone(self.record()["input"])
    def test_numeric_only(self):
        self.res["choices"]=[dict(reasoning="PRIVATE_SENTINEL")]
        self.assertNotIn("PRIVATE_SENTINEL",json.dumps(self.record()))
        self.assertEqual(self.record()["effective"],"off")
    def test_optional(self):
        for t in ("A","B"):
            info=dict(tier=t,binding=digest(self.r),nonbillable=True,identity="stub",revision="1",
                      template="test",compatibility="fixture",limitations="synthetic")
            self.assertEqual(estimate(self.b,self.r,[(info,lambda b:123)])["input"],123)
            self.assertEqual(estimate(self.b,self.r,[(dict(info,binding="other"),lambda b:123)])["tier"],"C")
    def test_framing(self):
        self.assertGreater(self.e["input"],self.e["bytes"])
    def test_unicode(self):
        b=prepare(self.db,self.c,dict(self.obs,feedback="界"))
        self.assertEqual(estimate(b,self.r)["bytes"],self.e["bytes"]+2)
    def test_limits(self):
        rows=read("GENERIC_ESTIMATOR_VALIDATION.json")
        self.assertEqual(sum(bool(x.get("expected_hold")) for x in rows),len(self.db["configs"]))
        self.assertGreater(rows[1]["estimate"]["input"],rows[0]["estimate"]["input"])
    def test_tier_d(self):
        self.assertRaises(Hold,estimate,self.b,self.r,(),False)
        self.assertEqual(estimate(self.b,self.r)["tier"],"C")
    def test_discrepancy(self):
        self.res["usage"]["prompt_tokens"]=99999
        self.assertIn("estimate exceeded",self.record()["deviations"])
    def test_isolate(self):
        self.db["configs"][0]=reseal(self.db["configs"][0],mode="unsupported")
        self.assertIsNone(dict(schedule(self.db))["M1"])
        self.assertIsNotNone(dict(schedule(self.db))["M4"])
    def test_prices(self):
        self.assertRaises(Hold,exposure,self.e,self.r,self.rates[:-1]+[None])
        self.assertIn("unresolved pricing",preflight(self.db,self.c,self.obs)["holds"])
        self.assertFalse(APPROVED)
    def test_race(self):
        def attempt(i):
            try: self.reserve()
            except Hold: return 0
            return 1
        with ThreadPoolExecutor(2) as pool: self.assertEqual(sum(pool.map(attempt,range(2))),1)
    def test_reuse(self):
        self.assertRaises(Hold,self.bank.consume,self.req,self.b,self.consume())
    def test_expiry(self):
        self.req["expires"]=1
        self.bank._plans[self.req["id"]]=digest(self.req)
        self.assertRaises(Hold,self.reserve)
    def test_payload(self):
        self.assertRaises(Hold,self.bank.consume,self.req,dict(self.b,temperature=1),self.reserve())
    def test_excess(self):
        self.consume()
        self.assertRaises(Hold,reconcile,self.bank,self.req,self.record(),lambda _:dict(self.bill,cost="1"))
        self.assertEqual(self.bank.monitor()[0]["actual"],1000000000)
        self.assertEqual(self.bank.monitor()[0]["state"],"excess")
    def test_restart(self):
        self.consume()
        self.assertRaises(Hold,reconcile,self.bank,self.req,self.record(),lambda _:dict(cost=None))
        self.bank=Simulation(self.path)
        self.assertEqual(self.bank.monitor()[0]["state"],"uncertain")
        req=self.bank.plan(self.c,self.b,self.e,self.r,self.rates)
        self.assertRaises(Hold,self.bank.reserve,req,self.b)
    def test_route_change(self):
        self.consume()
        self.assertRaises(Hold,reconcile,self.bank,self.req,self.record(),lambda _:dict(self.bill,route="other"))
        self.assertEqual(self.bank.monitor()[0]["state"],"discrepancy")
    def test_reconciliation(self):
        self.consume()
        reconcile(self.bank,self.req,self.record(),lambda _:self.bill)
        self.assertEqual(self.bank.monitor()[0]["state"],"confirmed")
    def test_secret(self):
        f=self.path.with_suffix(".env")
        f.write_text("OPENROUTER_API_KEY=synthetic_private_example")
        cred=Credential(f)
        self.assertFalse(cred.safe("synthetic_private_example"))
        self.assertRaises(TypeError,pickle.dumps,cred)
        self.assertRaises(TypeError,json.dumps,cred)
        for n in ("SIMULATED_REPLAY.json","DASHBOARD.html","MULTI_MODEL_REPORT.html"):
            self.assertNotRegex((D/n).read_text(encoding="utf8"),"synthetic_private_example|sk-or-|OPENROUTER_API_KEY")

class UI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.browser=runner.Browser()
        cls.browser.__enter__()
    @classmethod
    def tearDownClass(cls):
        cls.browser.__exit__(None,None,None)
    def page(self,name):
        p=self.browser.browser.new_page()
        self.addCleanup(p.close)
        errors=[]
        p.on("pageerror",lambda e:errors.append(str(e)))
        p.on("request",lambda r: errors.append("network") if r.url.startswith("http") else None)
        self.addCleanup(self.assertEqual,errors,[])
        p.context.set_offline(True)
        p.goto((D/name).as_uri())
        return p
    def test_dashboard(self):
        p=self.page("DASHBOARD.html")
        p.get_by_label("Family").select_option("Qwen3.5")
        p.get_by_label("Reasoning").select_option("on")
        self.assertIn("M5",p.inner_text("table"))
        p.get_by_label("Batch").select_option("All conditions")
        self.assertEqual(p.locator("tr").count(),9)
        p.get_by_text("Replay matching").click()
        p.get_by_text("Pause",exact=True).click()
        self.assertIn("Paused",p.inner_text("pre"))
        p.get_by_text("Resume").click()
        p.locator("pre").filter(has_text="M2").wait_for(timeout=8000)
        p.get_by_text("Stop",exact=True).click()
        self.assertEqual(p.inner_text("pre"),"Stopped")
    def test_report(self):
        p=self.page("MULTI_MODEL_REPORT.html")
        p.get_by_label("Mode",exact=True).select_option("native")
        self.assertIn("decision limit",p.inner_text("body"))
        self.assertIn("Unknown",p.inner_text("body"))
        self.assertNotIn("M5",p.inner_text("body"))
    def test_observer(self):
        db=read("MOE_MODEL_REGISTRY.json")
        events,rows=diagnostic(self.browser,db,db["configs"][0],lambda e:1/0)
        self.assertEqual(events[-1]["reason"],"integration_budget")
        self.assertEqual(len(rows),2)

if __name__=="__main__": unittest.main(verbosity=2)



