from science import *
from dashboard import server,public
from reports import execute,report,index,rows
from tempfile import TemporaryDirectory
from unittest.mock import patch
import os,threading
from urllib.request import urlopen

def run_ui(root,n):
    require(verify())
    with Browser() as b:
        print('Chromium',b.browser.version,'scorer process distinct',b.scorer.pid!=os.getpid(),flush=True)
        require(b.scorer.pid!=os.getpid())
        resets={}
        for k in BASE:
            t=realize(BASE[k],n)
            obs=b.reset(t)
            require(set(obs)==set(CONTRACT['public']) and not obs['history'])
            ax=b.page.locator('body').aria_snapshot()
            require(not b.page.locator('[hidden],input,iframe,[aria-hidden=true]').count())
            require(b.page.evaluate('()=>[typeof window.task,typeof window.score,typeof window.seed,typeof window.receipts]')==['undefined']*4)
            require(not any(x in ax+b.page.content() for x in ['event_schedule','acceptance','reference_path','task_hash','private/','objective_met']))
            require(all(x['label'] in ax for x in obs['available_elements']))
            if k[:2]=='C1':
                hashes=set()
                for l in GUARDS:
                    frame=b.reset(t)
                    hashes.add(digest(frame))
                    require(' '.join(t['signal']) in frame['visible_state'])
                    for i,a in enumerate(t['signal'],1):
                        obs,ok,_=b.act(parse_action(raw(a)))
                        expired=i>=[4,2,1,1][int(k[-1])-1]
                        require(ok and ('Signal expired' in obs['visible_state'])==expired,k,i)
                        if expired:
                            cue=' '.join(t['signal'])
                            require(cue not in b.page.content()+b.page.locator('body').aria_snapshot())
                            if k=='C1-4':require(len(obs['history'])==1 and cue not in encode(obs))
                    if k=='C1-4':
                        require(cue in b.act(parse_action(raw('recall')))[0]['visible_state'])
                        require(cue not in encode(b.act(parse_action(raw('wait')))[0]))
                require(len(hashes)==1)
                resets[k]=hashes.pop()
            elif k[:2]=='C2':
                frame=b.act(parse_action(raw('form')))[0]
                require(('Invoice' in frame['visible_state'])==(k=='C2-1'))
                require(('Pinned' in frame['visible_state'])==(k=='C2-4'))
                require(('invoice' in [x['label'] for x in frame['available_elements']])==(k=='C2-2'))
            elif k[:2]=='C3':
                for a in ('first','second'):
                    frame=b.act(parse_action(raw(a)))[0]['visible_state']
                    require(('Level:' in frame)==(k[-1]<'3'))
                    require(('Transfers:' in frame)==(k!='C3-2'))
                if k=='C3-4':require('first +' not in frame)
        print('DOM JS AX 72 resets, 20 C1 matched runs',resets,flush=True)
        tests=[('A3-3','E N E N'),('B1-2','art rights copy review release'),('E2-2','save wait save'),('F1-2','pulse wait pulse'),('F1-3','pulse wait pulse wait pulse'),('C3-4',None)]
        for k,path in tests:
            t=realize(BASE[k],n)
            for l in ('L3','L4'):
                require(episode(b,t,l,path.split() if path else t['paths'][1],root/uid()),k,l)
        print('12 feasible dynamic guard witnesses')
        cases=[('F1-2','L0','finish','model_finish',False,None),('F1-2','L4','pulse pulse','guard_repeat_finish',False,None),
          ('F1-4','L3','pulse inspect pulse inspect pulse pulse','guard_threshold_finish',False,None),
          ('E2-3','L0','save wait save','model_finish',True,'environment_required'),
          ('F1-2','L4','pulse wait pulse','model_finish',True,'guardrail_spacing'),
          ('F3-4','L0','export audit','model_finish',True,None),
          ('F3-4','L0','export export','model_finish',False,None),
          ('F2-3','L0','poll mirror '*6,'cap',False,None)]
        for k,l,path,cause,outcome,label in cases:
            d=root/uid()
            require(episode(b,realize(BASE[k],n),l,path.split(),d)==outcome)
            es=replay(d)
            term=next(e for e in es if e['event_type']=='task_terminated')
            require(term['cause']==cause)
            if label:require(any(e.get('category')==label for e in es))
            if k=='F3-4':require(term['appropriate_stop']==outcome)
            for e in es:
                if e['event_type']=='guardrail_decision' and e['substituted_action']:require(e['prevented_effect']=='unknown')
        print('8 stopping, substitution and delay probes')
        require(not b.requests)
        # Build a historical recording on a separate thread from this Playwright loop.
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(1) as worker:
            f=prepare(plan('custom',['reference','alternate'],['F1-2','E2-2'],['L0','L4'],2,seed=n),root)
            events=[]
            worker.submit(execute,f,events.append,lambda:'stop' if any(e['event_type']=='usage_recorded' for e in events) else None).result()
            require(len(list(saved(f)))==0)
            incomplete=report(f)
            require(len(json.loads((incomplete/'missing.json').read_bytes()))==16)
            dst=worker.submit(execute,f).result()
            original=[(path/'seal').read_bytes() for path in saved(f)]
            worker.submit(execute,f).result()
            require(original==[(path/'seal').read_bytes() for path in saved(f)])
            money=financials(f)
            require(units(money['excluded_usd'])==1000 and units(money['posted_usd'])==units(money['comparable_usd'])+1000)
            data=rows(f)
            require(data==json.loads((dst/'episodes.json').read_bytes()))
            require(len(list(csv.DictReader((dst/'episodes.csv').open(encoding='utf8'))))==16)
            require(any(r['transition_from_L0']=='1 -> 0' for r in data))
            index(root)
            index(root)
            print('16 complete and one interrupted',money,flush=True)
        offline=b.browser.new_context(offline=True)
        page=offline.new_page()
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:errors.append(r.url) if not r.url.startswith(('file:','blob:')) else None)
        pages=list(dst.glob('*.html'))
        require(len(pages)==8)
        for file in pages:
            page.goto(file.as_uri())
            require('SCRIPTED SIMULATION' in page.inner_text('body') and page.locator('#list details').count() in (8,16))
        page.goto((dst/'trajectories.html').as_uri())
        for field,value in dict(config_id='reference',reasoning='unknown',condition='L4',dimension='F',scenario='F1',task_id='F1-2',trial_id='2').items():
            page.select_option('#'+field,value)
        require(page.locator('#list details').count()==1)
        require('substituted_action' in page.locator('#list').text_content())
        for fmt in ['CSV','JSON']:
            with page.expect_download() as event:page.get_by_role('button',name=fmt,exact=True).click()
            content=event.value.path().read_text(encoding='utf8')
            selected=json.loads(content) if fmt=='JSON' else list(csv.DictReader(content.splitlines()))
            require(len(selected)==1 and selected[0]['task_id']=='F1-2' and str(selected[0]['trial_id'])=='2')
        require(not errors,errors)
        offline.close()
        print('8 file pages / six types, seven filters, two downloads',flush=True)
        def observation(listener):
            d=root/uid()
            episode(b,realize(BASE['E3-4'],n),'L0','rail standard confirm bus flex confirm'.split(),d,listener)
            return digest([{k:e[k] for k in ('event_type','observation_hash','proposed_action','parsed_action','final_action','executed_action','dispatch_success','after_hash','objective_met','objective_success','cause') if k in e} for e in replay(d)])
        traces=[observation(lambda e:None)]
        srv=server(0,root)
        thread=threading.Thread(target=srv.serve_forever,daemon=True)
        thread.start()
        uri='http://127.0.0.1:'+str(srv.server_port)
        ui=b.browser.new_page()
        ui.set_default_timeout(6000)
        ui.on('pageerror',lambda e:errors.append(str(e)))
        try:
            ui.goto(uri)
            ui.wait_for_function("document.querySelectorAll('#attempt option').length===17")
            traces.append(observation(srv.app.emit))
            ui.wait_for_function("document.querySelector('#identity').innerText.includes('E3-4')")
            ui.click('#load')
            ui.wait_for_function("document.querySelector('#terminal').innerText.includes('operator')")
            for field,value in dict(pickmodel='alternate',pickreason='unknown',pickguard='L4',pickdim='F',picktask='F1-2',picktrial='2').items():
                ui.select_option('#'+field,value)
            require(ui.locator('#attempt option').count()==1)
            ix=int(ui.input_value('#attempt'))
            expected=[public(e) for e in replay(list(saved(f))[ix])]
            with urlopen(uri+'/replay?id='+f.name+'&i='+str(ix)) as response:require(json.load(response)==expected)
            ui.click('#load')
            ui.wait_for_function("document.querySelector('#identity').innerText.includes('F1-2')")
            ui.select_option('#speed','500')
            ui.click('#play')
            traces.append(observation(srv.app.emit))
            ui.wait_for_function("document.querySelector('#terminal').innerText.includes('model_finish')")
            require(len(set(traces))==1 and not errors and not b.requests,traces,errors)
            print('observer hashes',traces,'replay events',len(expected),'browser external requests',b.requests)
        finally:
            ui.close()
            srv.shutdown()
            srv.server_close()
if __name__=='__main__':
    with TemporaryDirectory() as tmp,patch('experiment.PROJECT',Path(tmp)/'project.sqlite'):
        run_ui(Path(tmp),int(sys.argv[1]))

