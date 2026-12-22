import os
os.environ.pop("OPENROUTER_API_KEY",None)
from diagnostic import *
import unittest,tempfile
from observer import observer
from concurrent.futures import ThreadPoolExecutor

class Fixture(Authority):
    def __init__(self,path):
        self._scope="fixture"
        self._file=path
        self._plans={}
        sqlite3.connect(path).close()

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        root=Path(t.name)
        self.sent=[]
        self.fail=''
        self.s=Session(Fixture(root/'test.sqlite'),Estimator(True),self.connection,self.bill,root/'diag',
              ['0.00000018','0.0000015','0.000000045','0','0','0'],[20000000,20000000,100000000])
    def connection(self):
        outer=self
        class Fake:
            def request(self,method,path,raw,headers):
                outer.assertEqual(method,"POST")
                outer.assertEqual(path,"/api/v1/chat/completions")
                outer.assertNotIn("Authorization",headers)
                self.status,self.data=outer.send(raw)
            def getresponse(self):return self
            def read(self,n):return encode(self.data)
            def close(self):pass
        return Fake()
    def send(self,raw):
        b=json.loads(raw)
        self.sent.append(b)
        if self.fail=='timeout':raise TimeoutError
        n=self.s.est.estimate(b)['prompt']+(500 if self.fail=='tokens' else 0)
        action=runner.raw('blue' if len(self.sent)<=2 else 'wait')
        return 200,dict(id='gen-'+str(len(self.sent)),provider='Chutes',model=MODEL,
            choices=[dict(message=dict(role='assistant',content=action),finish_reason='stop')],
            usage=dict(prompt_tokens=n,completion_tokens=12,total_tokens=n+12,cost='0.01' if self.fail=='over' else '0.00003'))
    def bill(self,out):
        if self.fail=='unknown':raise TimeoutError
        return dict(route=ROUTE,model=MODEL,generation=out['response_id'],cost=out['reported_usd'])
    def test_bridge(self):
        s=self.s
        s.call()
        s.call()
        with observer() as (url,listen),runner.Browser() as b:
            ui=b.browser.new_page()
            ui.goto(url)
            self.assertIsNone(s.browser(b,listen))
            ui.wait_for_function("document.querySelector('pre').textContent.includes('run_interrupted')",timeout=4000)
            text=ui.inner_text('pre')
            self.assertIn('simulated_diagnostic',text)
            self.assertIn('action_executed',text)
            ui.close()
        replay=recording(s.folder/'browser')
        self.assertEqual(replay[-1]['reason'],'integration_budget')
        self.assertEqual(len(self.sent),4)
        self.assertTrue(all(x['prompt_delta']==0 for x in s.history))
        (ROOT/'SIMULATED_REPLAY.json').write_bytes(encode(dict(mode=s.mode,requests=s.history,events=replay))) if os.getenv('RECORD_FIXTURE')=='1' else None
    def test_missing(self):
        self.s.rates[3]=None
        self.assertRaises(Blocked,self.s.call)
        self.assertFalse(self.sent)
    def test_containment(self):
        self.s.limits[0]=10000000000
        self.assertRaises(Blocked,self.s.call)
        self.assertFalse(self.sent)
    def test_wrong_charge(self):
        self.s.reconcile=lambda out:dict(generation=out["response_id"],route=ROUTE,model=MODEL,cost="0.00005")
        self.assertRaises(Blocked,self.s.call)
        self.assertRaises(Blocked,self.s.call)
        self.assertEqual(len(self.sent),1)
    def test_route_mismatch(self):
        self.s.reconcile=lambda out:dict(generation=out["response_id"],route="other",model=MODEL,cost=out["reported_usd"])
        self.assertRaises(Blocked,self.s.call)
        self.assertEqual(self.s.a.monitor()[0]["state"],"discrepancy")
    def test_pending(self):
        self.fail='unknown'
        self.assertRaises(Blocked,self.s.call)
        self.assertRaises(Blocked,self.s.call)
        self.assertEqual(self.s.a.monitor()[0]['state'],'uncertain')
    def test_over(self):
        self.fail='over'
        self.assertRaises(Blocked,self.s.call)
        self.assertEqual(self.s.a.monitor()[0]['actual'],10000000)
    def test_tokens(self):
        self.fail='tokens'
        self.assertRaises(Blocked,self.s.call)
        self.assertTrue(self.s.stop)
    def test_estimator(self):
        est=self.s.est.estimate(PLAN[0]['body'])
        self.assertGreater(est['formatting'],0)
        self.assertGreater(est['allowance'],0)
        self.assertEqual(est['serialized'],PLAN[0]['candidate_serialization_sha256'])
    def test_race(self):
        self.fail='timeout'
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda _:self.assertRaises(Blocked,self.s.call),range(4)))
        self.assertEqual(len(self.sent),1)
    def test_lock(self):
        self.assertFalse(APPROVED)
        self.assertRaises(Hold,Connector(Authority()).exchange,{'id':'x','payload':digest({})},{},'x')
if __name__=='__main__':unittest.main(verbosity=2)

