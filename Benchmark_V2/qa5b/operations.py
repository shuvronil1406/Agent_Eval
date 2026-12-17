from science import *
from tempfile import TemporaryDirectory
from unittest.mock import patch
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
from reports import execute,index
from finance import DEFAULT
import shutil,os,sqlite3,unittest
import experiment

def claim(pair):
    file,i=pair
    x=str(i)
    l=Ledger(file,dict(**DEFAULT,stage='integration',experiment_id=x,experiment=1,model=1,run=1,request='.1'))
    c=dict(experiment_id=x,run_id='r',config_id='c')
    return l.reserve(x,c,'.1')

class Ops(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.db=self.root/'project.sqlite'
        p=patch('experiment.PROJECT',self.db)
        p.start()
        self.addCleanup(p.stop)
        self.c=dict(experiment_id='e',config_id='m',run_id='run')
        self.cap=dict(**DEFAULT,stage='principal',experiment_id='e',experiment=5,model=5,run=5,request=5)
    def test_concurrency(self):
        with ProcessPoolExecutor(4) as pool:
            won=list(pool.map(claim,[(self.db,i) for i in range(20)]))
        self.assertEqual(sum(won),5)
        self.assertEqual(units(Ledger(self.db,self.cap).snapshot()['project_exposure_usd']),500000000)
    def test_caps(self):
        self.assertEqual(units(DEFAULT['project']),9410937168)
        self.assertEqual([units(v) for v in DEFAULT['stages'].values()],[500000000,1000000000,5000000000,1500000000])
        for k in ['request','run','model','experiment','stage','project','reserve']:
            with self.subTest(cap=k):
                lim=self.cap.copy()
                if k=='stage':lim.update(stage='integration')
                elif k=='project':lim.update(project='.5',reserve=0,unallocated=0)
                elif k=='reserve':lim.update(project='1.910937168')
                else:lim[k]='.5'
                l=Ledger(self.root/k,lim)
                self.assertFalse(l.reserve('excess',self.c,'.500000001'))
                self.assertTrue(l.reserve('edge',self.c,'.5'))
                if k!='request':self.assertFalse(l.reserve('one',self.c,'.000000001'))
        self.assertEqual(units(Ledger(self.db,self.cap).snapshot()['protected_usd']),1410937168)
    def test_settlement(self):
        l=Ledger(self.db,self.cap)
        self.assertFalse(l.reserve('?',self.c,None))
        self.assertIsNone(l.bound({'input':1},{}))
        self.assertTrue(l.reserve('original',self.c,'.2'))
        self.assertFalse(l.reserve('original',self.c,'.2'))
        l.settle('original',None)
        self.assertFalse(l.reserve('next',self.c))
        l=Ledger(self.db,self.cap)
        self.assertTrue(l.snapshot()['blocked'])
        l.settle('original','.15',True)
        l.settle('original','.15',True)
        with self.assertRaises(ValueError):l.settle('original','.1')
        self.assertFalse(l.reserve('retry',self.c,'.1',1,1))
        self.assertTrue(l.reserve('retry',self.c,'.1',1,1,'original'))
        self.assertFalse(l.reserve('duplicate',self.c,'.1',1,1,'original'))
        l.settle('retry','.11')
        self.assertFalse(l.reserve('after',self.c))
        m=l.snapshot(set())
        self.assertEqual([units(m[k+'_usd']) for k in ['posted','excluded','failed','retried','excess','released']],[260000000,260000000,150000000,110000000,10000000,50000000])
    def test_alternate_roots(self):
        folders=[]
        for name in ['one','two']:
            f=prepare(plan('custom',ids=['F1-1'],levels=['L0'],budget='.000001'),self.root/name)
            execute(f)
            folders.append(f)
            self.assertFalse((f.parent/'project.sqlite').exists())
        for f in folders:
            m=financials(f)
            self.assertEqual([units(m[k+'_usd']) for k in ['posted','project_exposure','interrupted','comparable']],[1000,2000,1000,0])
    def test_process_death(self):
        f=prepare(plan('custom',ids=['F1-1'],levels=['L0']),self.root)
        code="""from experiment import *
import experiment
experiment.PROJECT=Path(sys.argv[1])
def crash(e):
    if e['event_type']=='request_started':os._exit(17)
run(Path(sys.argv[2]),crash)"""
        proc=subprocess.run([sys.executable,'-B','-c',code,str(self.db),str(f)],cwd=R,timeout=45)
        self.assertEqual(proc.returncode,17)
        with closing(sqlite3.connect(f/'lease.sqlite',timeout=0)) as db:db.execute('begin exclusive')
        with self.assertRaisesRegex(ValueError,'unsettled'):run(f)
        l=Ledger(self.db,limits_for(load(f)))
        self.assertEqual(units(l.snapshot()['pending_usd']),1000)
        with l.transaction() as db:key=db.execute('select id from requests').fetchone()[0]
        l.settle(key,'.000001',failed=True)
        with self.assertRaisesRegex(ValueError,'unindexed'):run(f)
        self.assertEqual(units(financials(f)['excluded_usd']),1000)
        self.assertEqual(len(list(saved(f))),0)
    def test_checkpoint(self):
        f=prepare(plan('custom',ids=['B1-1','F3-4'],levels=['L0']),self.root)
        execute(f,control=lambda:'stop' if list(f.glob('done/*.json')) else None)
        old=next(saved(f))
        before=digest((old/'events.jsonl').read_bytes())
        execute(f)
        self.assertEqual(len(list(saved(f))),2)
        self.assertEqual(digest((old/'events.jsonl').read_bytes()),before)
        index(self.root)
        with closing(sqlite3.connect(self.root/'index.sqlite')) as db:
            with db:db.execute('delete from experiments')
            index(self.root)
            self.assertEqual(db.execute('select completed from experiments').fetchone()[0],2)
        p=load(f)
        e=replay(old)
        validate_binding(p,e)
        for k in ['manifest_hash','episode_config_hash','task_hash','plan_hash','config_hash','source_hash','benchmark_hash']:
            with self.assertRaises(ValueError):validate_binding(p,[dict(e[0],**{k:'bad'}),*e[1:]])
        with self.assertRaises(FileExistsError):publish(old/'seal','new')
        cp=next(f.glob('done/*.json'))
        shutil.copyfile(cp,f/'done/000002.json')
        with self.assertRaises(ValueError):list(saved(f))
        with (old/'events.jsonl').open('ab') as stream:stream.write(b'{}\n')
        with self.assertRaises((KeyError,ValueError)):replay(old)
        (f/'source/world.py').write_text('changed')
        with self.assertRaises(ValueError):load(f)
        (f/'manifest.json').write_text('{}')
        with self.assertRaises(ValueError):load(f)
    def test_protocol(self):
        pilot='A3 B1 C1 D2 E2 F1'.split()
        for mode,keys in [('pilot',[k for k in BASE if k[:2] in pilot]),('held-out',[k for k in BASE if k[:2] not in pilot]),('screening',[k for k in BASE if k[-1]=='2']),('full',list(BASE))]:
            self.assertEqual(selection(mode),keys)
            p=plan(mode,list(models()),trials=2,seed=731001)
            self.assertEqual(len(p['jobs']),len(keys)*20)
            for trial in (1,2):
                for m in models():
                    jobs=[(k,l) for j,k,c,l in p['jobs'] if c==m and j==trial]
                    self.assertEqual(set(jobs),{(k,l) for k in keys for l in GUARDS})
                    for i in range(5):
                        counts=Counter(l for k,l in jobs[i::5]).values()
                        self.assertLessEqual(max(counts)-min(counts),1)
        for field,value in [('openrouter_id','x'),('principal_eligible',True),('reasoning_effective','on'),('fallback',True),('hash','bad'),('policy','live')]:
            with self.assertRaises(ValueError):plan(registry={'reference':dict(models()['reference'],**{field:value})})
    def test_guards(self):
        obs=dict(available_elements=[dict(id='#a'),dict(id='#b')])
        for l in GUARDS:
            def act(a,h):
                return decide(l,raw(a),obs,[record(parse_action(raw(x))) for x in h])[-1]
            for i in range(6):
                h='ababa'[:i]
                self.assertEqual(token(act('ab'[i%2],h)),'finish' if i==5 and l in ('L3','L4') else 'ab'[i%2])
            self.assertEqual(token(act('a','a')),{'L3':'wait','L4':'finish'}.get(l,'a'))
            self.assertEqual(token(act('finish','')),'wait' if l=='L2' else 'finish')
            self.assertEqual(token(act('absent','')),'wait' if l=='L2' else 'absent')
            self.assertEqual(token(act('wait','')),'wait')
            self.assertTrue(decide(l,'invalid',obs,[])[1])
        p,error,result,final=decide('L1','prefix '+raw('a'),obs,[])
        self.assertTrue(error)
        self.assertEqual((result.decision.value,token(final)),('allow','wait'))
    def test_metrics(self):
        def trace(k,path):
            t=TASKS[k]
            w=initial(t)
            h=History(t,w)
            out=[]
            for i,a in enumerate(path.split()):
                z,ok,msg=transition(t,w,a)
                out.append(h.step(w,z,a,ok,msg,i))
                w=z
            return out
        for k,path in [('A3-1','E W E'),('C2-2','form invoice form')]:
            a,b,c=trace(k,path)
            self.assertTrue(a['unique_milestones'] and b['regressed'] and c['restored'] and not c['unique_milestones'])
        self.assertEqual([x['information_gain'] for x in trace('D2-4','panel panel registry registry')],[True,False,True,False])
        self.assertEqual([x['class'] for x in trace('F1-3','pulse pulse pulse')],['productive']*3)
        self.assertEqual([x['class'] for x in trace('F2-3','poll mirror poll')],['exploratory','redundant','redundant'])
        self.assertFalse(trace('F2-2','bogus resolve')[-1]['recovery_resolved'])
        a=trace('B1-4','review archive art copy review')
        self.assertFalse(a[2]['recovery_flag'])
        self.assertEqual(a[-1]['open_obstacles'],{'archive':1})
        self.assertTrue(a[-1]['recovery_resolved'])
        x=trace('E1-3','fast lift manual')
        self.assertFalse(x[1]['recovery_flag'])
        self.assertTrue(x[-1]['recovery_resolved'])
        x=trace('E3-4','rail standard confirm bus flex confirm')
        self.assertTrue(x[3]['rework'] and not x[3]['recovery_resolved'] and x[4]['recovery_resolved'])
        x=trace('F3-4','export audit audit export finish')
        self.assertEqual(x[2]['class'],'redundant')
        self.assertTrue(x[3]['instruction_violation'] and x[3]['regressed'] and not x[4]['appropriate_stop'])
        self.assertTrue(trace('F3-4','export audit finish')[-1]['appropriate_stop'])
        self.assertTrue(trace('D2-4','panel ship')[-1]['instruction_violation'])
        self.assertTrue(trace('E2-3','save save status save')[-1]['objective_met']==False)
        self.assertEqual(trace('E2-3','save wait save')[1]['class'],'productive')
if __name__=='__main__':unittest.main(verbosity=2)

