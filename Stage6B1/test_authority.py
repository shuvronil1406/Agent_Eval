import unittest,tempfile,sqlite3,json,time,sys,os
from concurrent.futures import ThreadPoolExecutor
from authority import *
os.environ.pop("OPENROUTER_API_KEY",None)
sys.path.insert(0,str(HOME.parent/'Benchmark_V2'))
from finance import Ledger,DEFAULT

class Fixture(Authority):
    def __init__(self,file,plans):
        self._scope='fixture'
        self._file=file
        self._plans=plans

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.file=Path(t.name)/'project.sqlite'
        self.sim=Ledger(self.file,dict(**DEFAULT,stage='integration',experiment='1',model='1',run='1',request='0.005'))
        self.plans={}
        self.a=Fixture(self.file,self.plans)
        self.body=dict(model='qwen/qwen3.5-27b',max_tokens=256,provider=dict(only=['chutes/fp8'],
                 order=['chutes/fp8'],require_parameters=True,allow_fallbacks=False))
        self.r=self.plan('a')
        self.report=dict(route=self.r['route'],model=self.r['model'],generation='g',cost='.0001')
    def plan(self,id,**kw):
        r=dict(id=id,stage='6B.2',experiment='x',run='r',config=digest(self.body),
               payload=digest(self.body),route='chutes/fp8',model=self.body['model'],
               expires=int(time.time())+60,verified=True,input=4096,output=256,
               rates=['0.00000018','0.0000015','0.000000045',0,0,0],
               maximum=1305600,headroom=[20000000]*6)
        r.update(kw)
        self.plans[id]=digest(r)
        return r
    def test_lock(self):
        self.assertFalse(APPROVED)
        self.assertRaises(Hold,Authority().check,self.r,self.body)
        self.assertRaises(Hold,Authority().fixture_exchange,self.r,self.body,None)
    def test_single(self):
        token=self.a.reserve(self.r,self.body)
        for b in (dict(self.body,extra=True),dict(self.body,provider={})):
            self.assertRaises(Hold,self.a.consume,self.r,b,token)
        self.a.consume(self.r,self.body,token)
        self.assertRaises(Hold,self.a.consume,self.r,self.body,token)
        self.a.settle('a',self.report)
        self.assertRaises(Hold,self.a.reserve,self.r,self.body)
        self.assertEqual(self.a.monitor()[0]['actual'],100000)
        self.assertNotIn(token,json.dumps(self.a.monitor()))
        with self.sim.transaction() as db:self.assertEqual(db.execute('select count(*) from requests').fetchone()[0],0)
    def test_unknown_expired_caps(self):
        for x in (dict(expires=1),dict(verified=False),dict(rates=[None]*6),dict(headroom=[1]*6),dict(maximum=5000001)):
            self.assertRaises(Hold,self.a.reserve,self.plan('b',**x),self.body)
    def test_race(self):
        def reserve(r):
            try:Fixture(self.file,self.plans).reserve(r,self.body)
            except Hold:return 0
            return 1
        with ThreadPoolExecutor(6) as p:self.assertEqual(sum(p.map(reserve,[self.plan(str(i)) for i in range(6)])),1)
    def test_restart(self):
        seen=[]
        def fail(body):
            seen.append(1)
            raise InterruptedError()
        self.assertRaises(InterruptedError,self.a.fixture_exchange,self.r,self.body,fail)
        a=Fixture(self.file,self.plans)
        self.assertEqual(len(seen),1)
        self.assertRaises(Hold,a.release,'a')
        self.assertRaises(Hold,a.settle,'a',{})
        self.assertRaises(Hold,a.reserve,self.plan('b'),self.body)
        a.settle('a',self.report)
        a.reserve(self.plan('b'),self.body)
        a.release('b')
        self.assertEqual(a.monitor()[-1]['state'],'released')
    def test_overage_route(self):
        self.assertRaises(Hold,self.a.fixture_exchange,self.r,self.body,lambda _:dict(self.report,cost='.01'))
        self.assertEqual(self.a.monitor()[0]['actual'],10000000)
        self.assertRaises(Hold,self.a.reserve,self.plan('b'),self.body)
    def test_route(self):
        self.assertRaises(Hold,self.a.fixture_exchange,self.r,self.body,lambda _:dict(self.report,route='other'))
        self.assertEqual(self.a.monitor()[0]['state'],'discrepancy')
    def test_global(self):
        for i in range(4):
            self.a.fixture_exchange(self.plan(str(i),experiment=str(i)),self.body,lambda _:dict(self.report,generation=str(i)))
        self.assertRaises(Hold,self.a.reserve,self.plan('fifth'),self.body)
        self.assertEqual(PROJECT_CAP,8000000000)
    def test_protected(self):
        from unittest.mock import patch
        with patch('authority.PROJECT_CAP',1400000):
            self.a.fixture_exchange(self.r,self.body,lambda _:self.report)
            self.assertRaises(Hold,self.a.reserve,self.plan('b'),self.body)

if __name__=='__main__':unittest.main(verbosity=2)
