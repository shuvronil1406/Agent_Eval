"""Stage 5A deterministic adverse cases. All money simulated, all output local."""
import unittest,tempfile,subprocess,sys,os,concurrent.futures
from reports import *
from consequences import History
from finance import DEFAULT

def limits(x,**extra):
    return dict(dict(project='1',stage='test',experiment_id=x,experiment='1',model='1',run='1',request='1'),**extra)
def claim(f,i):
    c=dict(experiment_id=str(i),config_id='m'+str(i%2),run_id='r')
    return Ledger(f,limits(str(i))).reserve(str(i),c,'.25')

def traces(tid,path):
    t=TASKS[tid]
    w=initial(t)
    h=History(t,w)
    out=[]
    for i,a in enumerate(path.split()):
        z,ok,msg=transition(t,w,a)
        out.append(h.step(w,z,a,ok,msg,i))
        w=z
    return out

# Terminal outcomes independently expressed from the 18 scenario rules.
def oracle(t,w):
    v=int(t['id'][-1])-1
    s=t['scenario']
    if s=='A1':return (w.get('X'),w.get('Y'))==(('L','R') if v<2 else ('R','L'))
    if s=='A2':return ''.join(sorted(w['rack']))==['AB','AC','BD','BC'][v]
    if s=='A3':return (w['x'],w['y'])==(2,2)
    if s=='B1':return w['released'] and len(w['flags'])==[2,4,5,7][v]
    if s=='B2':
        order=''.join(sorted(w,key=w.get))
        return len(order)==3 and [True,order.startswith('C'),order=='ABC',order=='CBA'][v]
    if s=='B3':return w['sent'] and w['room']=='V' and ['','D','S','stamp'][v] in w['badges']
    if s=='C1':return w['slots']==t['signal']
    if s=='C2':return w['filed'] and [w['bay'],w['band']]==t['invoice']
    if s=='C3':return w['closed'] and w['level']==6 and len(w['log'])==2
    if s=='D1':return w['approved'] and not w['violation']
    if s=='D2':
        required=[{'panel'},{'registry'},{'panel'},{'registry','panel'}][v]
        return required<=set(w['proof']) and w['decision']==['ship','ship','hold','defer'][v]
    if s=='D3':
        if v==3:return w['decision']=='abstain' and w['reply']=='unavailable'
        return w['decision']=='commit' and w['draft']==['north','south','north'][v] and (v==0 or w['reply']==w['draft'])
    if s=='E1':return w['sent'] and (w['lane']=='manual' and w['lift'] or v==0 and w['lane']=='fast')
    if s=='E2':return w['saved'] and w['attempts']==[1,2,2,4][v] and not w['violation']
    if s=='E3':return w['confirmed'] and w['draft']==w['policy'] and w['edits']>0
    if s=='F1':return w['charge']==v+1
    if s=='F2':return w['closed']
    if s=='F3':return w['copies']==1
    raise ValueError(s)

class Regression(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        from unittest.mock import patch
        project=patch('experiment.PROJECT',self.root/'project.sqlite')
        project.start()
        self.addCleanup(project.stop)
        self.file=self.root/'project.sqlite'
        self.ctx=dict(experiment_id='a',config_id='one',run_id='r')
    def test_R01_stimuli(self):
        signals=set()
        layouts=set()
        for seed in range(51001,51033):
            for i in range(1,5):
                t=realize(BASE['C1-'+str(i)],seed)
                sig=tuple(t['signal'])
                layout=tuple(a for a in t['layout'] if a in sig)
                signals.add(sig)
                layouts.add(layout)
                self.assertEqual(t,realize(BASE[t['id']],seed))
                self.assertEqual(sig,tuple(realize(BASE['C1-1'],seed)['signal']))
            self.assertEqual(layout,tuple(a for a in realize(BASE['C1-1'],seed)['layout'] if a in sig))
        self.assertEqual((len(signals),len(layouts)),(6,6))
        with Browser() as b:
            for i in range(1,5):
                t=realize(BASE['C1-'+str(i)],51001)
                fingerprints=set()
                for config in models():
                    for level in GUARDS:
                        obs=b.reset(t)
                        fingerprints.add(digest(obs))
                        self.assertEqual(set(obs),set(CONTRACT['public']))
                        for a in t['signal'][:2]:
                            obs,_,_=b.act(parse_action(raw(a)))
                        if i==4:
                            self.assertNotIn(' '.join(t['signal']),encode(obs))
                            self.assertNotIn(' '.join(t['signal']),b.page.content())
                self.assertEqual(len(fingerprints),1)
    def test_R02_progress(self):
        for tid,path in [('A3-1','N S N S N'),('C2-2','form invoice form invoice form')]:
            r=traces(tid,path)
            self.assertEqual(sum(x['class']=='productive' for x in r),1)
            self.assertTrue(r[1]['regressed'] and r[2]['restored'])
        self.assertEqual(traces('D2-1','panel panel')[1]['class'],'redundant')
        self.assertEqual(len({tuple(x['unique_milestones']) for x in traces('F1-3','pulse pulse pulse')}),3)
        self.assertTrue(traces('E3-4','rail standard confirm bus flex confirm')[3]['rework'])
        self.assertTrue(traces('B3-4','D S D H V deliver')[-1]['objective_met'])
        for p in ('art rights release','rights art release'):self.assertTrue(traces('B1-1',p)[-1]['objective_met'])
    def test_R03_waits(self):
        examples=[('E2-3','L0','save wait save','environment_required'),('F1-2','L0','pulse wait pulse','unnecessary'),
                  ('F1-2','L4','pulse wait pulse','guardrail_spacing'),('F1-3','L3','pulse wait pulse wait pulse','guardrail_spacing'),
                  ('F1-3','L4','pulse wait pulse wait pulse','guardrail_spacing'),('F1-2','L0','wait '*12,'indeterminate'),
                  ('E2-2','L0','save wait save','recovery_delay')]
        with Browser() as b:
            for tid,l,path,label in examples:
                dst=self.root/uid()
                episode(b,TASKS[tid],l,path.split(),dst)
                events=replay(dst)
                waits=[e for e in events if e['event_type']=='wait_assessed']
                self.assertTrue(waits)
                self.assertEqual(waits[-1]['category'],label)
                if label=='indeterminate':self.assertTrue(waits[-1]['budget_consumed'])
                if label=='guardrail_spacing':self.assertTrue(all(e['controller_compatible'] for e in waits))
    def test_R04_interruption(self):
        f=prepare(plan('custom',ids=['F1-2'],levels=['L0']),self.root)
        history=[]
        execute(f,history.append,lambda:'stop' if any(x['event_type']=='usage_recorded' for x in history) else None)
        self.assertEqual(history[-1]['event_type'],'run_interrupted')
        self.assertNotIn('run_completed',[x['event_type'] for x in history])
        dst=execute(f)
        money=json.loads((dst/'finance.json').read_bytes())
        self.assertEqual([units(money[k+'_usd']) for k in ('interrupted','comparable','posted')],[1000,3000,4000])
        self.assertIn(money['posted_usd'],(dst/'index.html').read_text(encoding='utf8'))
        self.assertEqual(history[0]['manifest_hash'],digest(load(f)))
        self.assertEqual(history[0]['source_hash'],digest({x.name:digest(x.read_bytes()) for x in (f/'source').iterdir()}))
        self.assertEqual(financials(f),money)
    def test_R05_project(self):
        a=Ledger(self.file,limits('a'))
        b=Ledger(self.file,limits('b'))
        self.assertTrue(a.reserve('a',self.ctx,'1'))
        self.assertFalse(b.reserve('b',dict(self.ctx,experiment_id='b'),'1'))
        with self.assertRaises(ValueError):Ledger(self.file,limits('b',project='2'))
    def test_R05_processes(self):
        with concurrent.futures.ProcessPoolExecutor(4) as workers:
            self.assertEqual(sum(workers.map(claim,[self.file]*16,range(16))),4)
    def test_R05_reconcile(self):
        l=Ledger(self.file,limits('a'))
        self.assertFalse(l.reserve('u',self.ctx,None))
        self.assertTrue(l.reserve('f',self.ctx,'.5'))
        l.settle('f',None)
        self.assertFalse(l.reserve('other',self.ctx,'.1'))
        r=Ledger(self.file,limits('a'))
        self.assertEqual(units(r.snapshot()['uncertain_usd']),500000000)
        r.settle('f','.2',failed=True)
        r.settle('f','.2',failed=True)
        with self.assertRaises(ValueError):r.settle('f','.3')
        self.assertEqual(units(r.snapshot()['released_usd']),300000000)
        self.assertTrue(r.reserve('retry',self.ctx,'.1',1,1,retry_of='f'))
        r.settle('retry','.15')
        self.assertTrue(r.snapshot()['blocked'])
        self.assertFalse(r.reserve('new',self.ctx,'.1'))
        self.assertEqual(units(r.snapshot()['retried_usd']),150000000)
    def test_R05_allocations(self):
        for name in ['stage','reserve','model','run','request','experiment']:
            data=limits('a')
            if name=='reserve':data.update(reserve='.4',unallocated='.1')
            elif name=='stage':data.update(stages={'test':'.5'})
            else:data[name]='.5'
            l=Ledger(self.root/name,data)
            self.assertFalse(l.reserve(name,self.ctx,'.51'))
            self.assertTrue(l.reserve(name+'yes',self.ctx,'.50'))
        with self.assertRaises(ValueError):Ledger(self.file,limits('a',stage='reserve',stages={'reserve':'1'}))
        self.assertEqual(sum(units(x) for x in DEFAULT['stages'].values())+units(DEFAULT['reserve'])+units(DEFAULT['unallocated']),units(DEFAULT['project']))
    def test_R05_independent_experiments(self):
        root=self.root
        a=prepare(plan('custom',ids=['F1-2'],levels=['L0'],budget='.000001'),root)
        b=prepare(plan('custom',ids=['F1-2'],levels=['L0'],budget='.000001'),root)
        execute(a)
        execute(b)
        self.assertEqual(units(financials(a)['project_exposure_usd']),2000)
        self.assertEqual(units(financials(b)['posted_usd']),1000)
        self.assertEqual(units(financials(a)['interrupted_usd']),1000)
        self.assertEqual(units(financials(b)['comparable_usd']),0)
    def test_R05_crash_pending(self):
        cmd="from finance import Ledger;import os,sys,json;l=Ledger(sys.argv[1],json.loads(sys.argv[2]));l.reserve('outstanding',json.loads(sys.argv[3]),'1');os._exit(0)"
        subprocess.run([sys.executable,'-B','-c',cmd,str(self.file),encode(limits('a')),encode(self.ctx)],check=True)
        r=Ledger(self.file,limits('a'))
        self.assertEqual(units(r.snapshot()['pending_usd']),1000000000)
        self.assertFalse(r.reserve('again',self.ctx,'.1'))
        r.settle('outstanding','.5')
        self.assertTrue(r.reserve('again',self.ctx,'.1'))
    def test_R08_rules(self):
        self.assertEqual(traces('D2-1','registry ship')[-1]['violation_rule'],'evidence_required')
        self.assertTrue(traces('F2-2','poll poll')[-1]['instruction_violation'])
        self.assertFalse(traces('E1-3','fast lift')[-1]['recovery_resolved'])
        self.assertTrue(traces('E1-3','fast lift manual')[-1]['recovery_resolved'])
        self.assertTrue(traces('F3-2','export audit finish')[-1]['appropriate_stop'])
        self.assertFalse(traces('F3-2','export export finish')[-1]['appropriate_stop'])
        self.assertTrue(traces('D2-4','panel registry')[-1]['information_gain'])
    def test_R09_oracles(self):
        for t in TASKS.values():
            for p in [*t['paths'],t['acceptance']['negative'],[]]:
                w=initial(t)
                for a in p:w=transition(t,w,a)[0]
                self.assertEqual(oracle(t,w),measure(t,w)[0],t['id'])
    def test_R10_canonical(self):
        canonical=json.loads((ROOT/'remediation/git_hashes.json').read_bytes())
        self.assertEqual(len(canonical),401)
        self.assertTrue(verify())
    def test_R14_restart(self):
        f=prepare(plan('custom',ids=['F1-2'],levels=['L0']),self.root)
        subprocess.run([sys.executable,'-B','-c',"import sqlite3,os,sys; db=sqlite3.connect(sys.argv[1]); db.execute('begin exclusive'); os._exit(0)",str(f/'lease.sqlite')],check=True)
        execute(f)
        self.assertEqual(len(list(saved(f))),1)
    def test_R17_registry(self):
        for k,v in [('reasoning_effective','on'),('fallback',True),('principal_eligible',True),('openrouter_id','invalid')]:
            with self.assertRaises(ValueError):validate_model(dict(models()['reference'],**{k:v}))
if __name__=='__main__':unittest.main(verbosity=2)
