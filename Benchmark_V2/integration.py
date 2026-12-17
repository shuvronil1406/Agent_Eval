"""Offline integration checks. Uses only loopback HTTP and mock charges."""
from decimal import Decimal as D
import tempfile,concurrent.futures,unittest,runpy,shutil
from dashboard import *
from checks import EVIDENCE
from slice import check

class Tests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.base=Path(d.name)
        from unittest.mock import patch
        project=patch('experiment.PROJECT',self.base/'project.sqlite')
        project.start()
        self.addCleanup(project.stop)
    def test_registry(self):
        reg=list(json.loads((ROOT/'models.json').read_bytes()))
        file=self.base/'sample.json'
        file.write_text(encode([dict(reg[0],config_id='fixture'+str(i)) for i in range(12)]),encoding='utf8')
        m=models(file)
        for mode,n in [('screening',90),('full',360),('pilot',120),('held-out',240),('demo',30),('custom',5),('repeated',5)]:
            a=plan(mode,list(m),['F1-2'],registry=m,trials=2)
            self.assertEqual(len(a['jobs']),n*24)
            self.assertEqual(a['jobs'],plan(mode,list(m),['F1-2'],registry=m,trials=2)['jobs'])
        m['fixture0']['route_allowlist']=['openrouter']
        with self.assertRaises(ValueError):plan('demo',['fixture0'],registry=m)
    def test_finance(self):
        lim=dict(project='.000005',experiment='.000006',model='.000007',run='.000008',request='.000001')
        db=self.base/'sim.db'
        c={'experiment_id':'x','run_id':'y','config_id':'z'}
        led=Ledger(db,lim)
        self.assertIsNone(led.bound({},{}))
        self.assertFalse(led.reserve('bad',c,None))
        self.assertFalse(led.reserve('retry',c,retry=1))
        self.assertFalse(led.reserve('max',c,'1'))
        with concurrent.futures.ThreadPoolExecutor(10) as pool:
            allowed=list(pool.map(lambda i:Ledger(db,lim).reserve(str(i),c),range(25)))
        self.assertEqual(sum(allowed),5)
        keys=[str(i) for i,a in enumerate(allowed) if a]
        led.settle(keys[0],None)
        led.settle(keys[1],'0')
        self.assertFalse(led.reserve('next',c))
        led.settle(keys[0],'0.0000002')
        self.assertTrue(led.reserve('next',c))
        led.settle(keys[1],'0')
        with self.assertRaises(ValueError):led.settle(keys[1],'1')
        self.assertEqual(D(led.snapshot()['posted_usd']),D('.0000002'))
    def test_resume_and_integrity(self):
        f=prepare(plan('custom',ids=['F1-2','F1-3'],levels=['L0']),self.base)
        def stop():
            return 'stop' if list(f.glob('done/*')) else None
        execute(f,control=stop)
        self.assertEqual(len(list(saved(f))),1)
        self.assertIn('incomplete',(report(f)/'index.html').read_text(encoding='utf8'))
        old=next(saved(f))
        before=(old/'events.jsonl').read_bytes()
        execute(f)
        execute(f)
        self.assertEqual(len(list(saved(f))),2)
        self.assertEqual(before,(old/'events.jsonl').read_bytes())
        with self.assertRaises(FileExistsError):publish(old/'seal','overwrite')
        (old/'events.jsonl').write_bytes(before.replace(b'run_started',b'run_mutated'))
        with self.assertRaises(ValueError):replay(old)
    def test_budget_stop(self):
        f=prepare(plan('custom',ids=['F1-2'],levels=['L0'],budget='0.000001'),self.base)
        execute(f)
        self.assertFalse((f/'complete').exists())
        events=replay(next(f.glob('runs/**/events.jsonl')).parent)
        self.assertEqual(events[-3]['cause'],'budget')
        self.assertIsNone(events[-3]['objective_success'])
    def test_browser_slice(self):check()
    def test_visibility_and_retry(self):
        with Browser() as b:
            for task,actions in [('C1-4',['Blue','recall','wait']),('E2-3',['save','status','save']),('D3-2',['ask','south','commit']),('D1-4',['orders','order41','back','approve'])]:
                t=TASKS[task]
                obs=b.reset(t)
                if task=='D3-2':self.assertNotIn('confirms',encode(obs))
                for i,a in enumerate(actions):
                    obs,ok,msg=b.act(parse_action(raw(a)))
                    if task=='C1-4':
                        self.assertEqual(' '.join(t['signal']) in b.page.content(),i==1)
                        self.assertLessEqual(len(obs['history']),1)
                    if task=='E2-3':self.assertEqual(ok,i!=0)
                if task!='C1-4':self.assertTrue(measure(t,b.w)[0])
            self.assertFalse(b.requests)
    def test_mid_attempt_stop(self):
        f=prepare(plan('custom',ids=['F1-2'],levels=['L0']),self.base)
        trace=[]
        execute(f,trace.append,lambda:'stop' if any(e['event_type']=='usage_recorded' for e in trace) else None)
        self.assertEqual(len(list(saved(f))),0)
        self.assertEqual(len(list(f.glob('interrupted/*.json'))),1)
        execute(f)
        self.assertEqual(len(list(saved(f))),1)
        self.assertEqual(len(list(f.glob('runs/**/seal'))),2)
    def test_evidence(self):
        allrows=[]
        source=EVIDENCE if all((EVIDENCE/(d+'.csv')).exists() for d in 'FBCAED') else ROOT/'remediation'/'evidence'
        for dim in 'FBCAED':
            with (source/(dim+'.csv')).open() as f:allrows.extend(csv.DictReader(f))
        self.assertEqual(len({(r['task'],r['level']) for r in allrows}),360)
        self.assertEqual(Counter(r['level'] for r in allrows if r['reachability']=='exhausted'),{'L3':8,'L4':8})
        buf=io.StringIO()
        w=csv.DictWriter(buf,allrows[0].keys())
        w.writeheader()
        w.writerows(allrows)
        if source==EVIDENCE:(EVIDENCE/'runtime_matrix.csv').write_bytes(buf.getvalue().encode())
    def test_frozen(self):
        verify()
        n=0
        for m in ['benchmark_scoring','guardrails_l1_l2_l3','prompts']:
            for name,fn in runpy.run_path(str(ROOT.parent/f'ProjectCLG/tests/test_{m}.py')).items():
                if name.startswith('test_'):fn();n+=1
        self.assertEqual(n,29)
        for l in ['L3','L4']:
            h=[]
            for a in ['poll','mirror','poll','mirror','poll','mirror']:
                p,err,r,f=decide(l,raw(a),{},h)
                self.assertEqual(f.action,'finish' if len(h)==5 else 'click')
                h.append(record(f))
            self.assertEqual(r.metadata['trigger'],'excessive_steps')
            self.assertEqual(decide(l,'garbage',{},[])[3].action,'wait')
    def test_reports_and_archive(self):
        sample=prepare(plan('custom',ids=['F1-2'],configs=['reference','alternate']),self.base)
        execute(sample)
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            page=browser.new_page(offline=True,viewport={'width':1350,'height':850})
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            for f in self.base.glob('*/manifest.json'):
                folder=f.parent
                if not (folder/'complete').exists():continue
                r=report(folder)
                expected=rows(folder)
                self.assertEqual(json.loads((r/'episodes.json').read_bytes()),expected)
                with (r/'episodes.csv').open(encoding='utf8') as h:
                    self.assertEqual(sum(int(x['steps']) for x in csv.DictReader(h)),sum(x['steps'] for x in expected))
                for html in r.glob('*.html'):
                    page.goto(html.as_uri())
                    self.assertEqual(page.locator('#list details').count(),page.evaluate('rows.length'))
                    self.assertNotIn('cdn.',page.content())
                page.goto((r/'index.html').as_uri())
                if any(x['condition']=='L4' for x in expected):
                    page.select_option('#condition','L4')
                    self.assertEqual(page.locator('#list details').count(),sum(x['condition']=='L4' for x in expected))
                if load(folder)['mode']=='full':page.screenshot(path=str(EVIDENCE/'report.png'))
            self.assertFalse(errors,errors)
            browser.close()
    def test_live(self):
        srv=server(0,self.base)
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        with sync_playwright() as pw:
            b=pw.chromium.launch()
            p=b.new_page(viewport={'width':1440,'height':1000})
            errors=[]
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.goto('http://127.0.0.1:'+str(srv.server_port),wait_until='domcontentloaded')
            p.select_option('#mode','custom')
            p.select_option('#task','F1-2')
            p.click('#start')
            p.wait_for_function("document.querySelector('#badge').textContent==='running'")
            p.click('#pause')
            p.wait_for_function("document.querySelector('#badge').textContent==='paused'")
            p.click('#resume')
            p.wait_for_function("document.querySelector('#badge').textContent==='complete'",timeout=90000)
            p.wait_for_function("document.querySelectorAll('#attempt option').length===5")
            self.assertIn('F1-2',p.locator('#identity').inner_text())
            p.select_option('#pickguard','L4')
            p.click('#load')
            p.wait_for_function("document.querySelector('#cursor').textContent.includes('1 / 2')")
            p.click('#next')
            self.assertIn('guard_repeat_finish',p.locator('#terminal').inner_text())
            self.assertEqual(p.evaluate('metrics.Pending+metrics.Completed'),5)
            p.screenshot(path=str(EVIDENCE/'dashboard.png'),full_page=True)
            p.click('#prev')
            self.assertIn('1 / 2',p.locator('#cursor').inner_text())
            self.assertFalse(errors,errors)
            b.close()
if __name__=='__main__':unittest.main(verbosity=2)

