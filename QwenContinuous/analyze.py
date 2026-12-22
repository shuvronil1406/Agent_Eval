from coordinator import *
from reports import summarize
from run import handoff
from playwright.sync_api import sync_playwright
handoff()
out=R/'qwen3.5-35b-a3b';base=W/'QwenPrincipal/template-baseline';prev=ROOT/'prior-report'
def get(p):return p.read_text(encoding='utf8')
def write(p,s):p.write_bytes(s.encode())
def put(p,d):write(p,json.dumps(d,indent=2)+'\n')
def table(name,rows):
    with (out/name).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for f,h in readj(ROOT/'RUN_MANIFEST.json')['files'].items():assert filehash(W/f)==h
for f,h in readj(prev/'SHA256.json')['files'].items():assert filehash(prev/f)==h
episodes=[json.loads(x) for x in get(prev/'EPISODES.jsonl').splitlines()]
calls=readj(prev/'RUN_MANIFEST.json')['receipts']
refs=readj(prev/'TRACE_REFERENCES.json')['verified']
rows=schedule()
with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as d:
    assert d.execute('select * from qrunr5').fetchall()==[(filehash(ROOT/'RUN_MANIFEST.json'),'closed')]
    assert d.execute('select count(*),count(ended) from qclaimr5').fetchone()==(10,10)
    assert d.execute('select count(*) from dispatchqwtrialr5').fetchone()==(39,)
    for record,state,actual,g,maximum in d.execute('select record,state,actual,generation,maximum from qreqr5 join provider_grants using(id) order by slot'):
        x=json.loads(record)
        hit=bool(d.execute('select 1 from dispatchqwtrialr5 where id=?',(x['id'],)).fetchone())
        if hit:
            assert x['http']==200 and sha(g.encode())==x['generation_hash'] and state=='confirmed' and actual==nano(x['reported_usd'])==d.execute('select actual from resolutionqwtrialr5 where id=?',(x['id'],)).fetchone()[0]
            assert d.execute("select count(*) from outcomesqwtrialr5 where h=? and kind='verified'",(x['generation_hash'],)).fetchone()==(1,)
        else:assert not g and state=='uncertain' and actual is None and x['exception_type']=='RemoteDisconnected'
        calls.append(dict({k:x.get(k) for k in 'slot decision raw_action completion input_tokens output_tokens reasoning_tokens latency_ms setup_ms header_ms pacing_wait_ms billing_wait_ms sent_at settled_at in_flight exception_type'.split()},episode_id=x['run'],config_id=x['cid'],repetition=1,dispatched=hit,charge_nano=actual,held_nano=0 if hit else maximum,billing=state))
    for pos,r in enumerate(rows[5:15],18):
        ep=r['episode_id'];folder=PRIVATE/ep;events=port.recording(folder)
        seal=(folder/'seal').read_text()
        h,v=d.execute('select seal,outcome from qclaimr5 where pos=? and episode=?',(pos,ep)).fetchone()
        assert h==seal and not events[0]['simulated']
        scored=json.loads(v)!=None
        assert scored==(events[-1]['event_type']=='run_completed')
        m=summarize([dict(e,simulated_usd='0',input_tokens=e.get('input_tokens') or 0,output_tokens=e.get('output_tokens') or 0) if e['event_type']=='usage_recorded' else e for e in events])
        for k in ['simulated_usd','billed_usd']:m.pop(k,None)
        if not scored:m.update(premature=None,appropriate_stop=None,objective_success=None)
        frames=[dict(x) for x in calls if x['episode_id']==ep]
        for frame in frames:
            for e in events:
                if e.get('decision')==frame['decision']:
                    for k in 'visible_state feedback proposed_action parse_error parsed_action trigger decision_kind final_action executed_action dispatch_success public_delta class recovery_links instruction_violation'.split():
                        if k in e:frame[k]=e[k]
            assert bool(frame.get('executed_action'))==frame['dispatched']
            if frame.get('decision_kind')=='modify':frame['attribution']='controller substitution'
        assert m['steps']==sum(f['dispatched'] for f in frames)
        m.update(reasoning_tokens=sum(f['reasoning_tokens'] or 0 for f in frames) if scored else None,visible_tokens=None)
        termination=m['cause'] if scored else 'transport disconnect' if frames else 'shutdown before send'
        episodes.append(dict(r,frames=frames,prefix=m,termination=termination,objective=json.loads(v)))
        refs.append(dict(episode_id=ep,config_id=r['config_id'],repetition=1,seal=seal,steps=m['steps']))
assert len(calls)==50 and sum(x['charge_nano'] or 0 for x in calls)==7545580 and sum(x.get('held_nano',0) for x in calls)==5285780
resources={}
for c in ['M4','M5']:
    a=[x for x in calls if x['config_id']==c]
    resources[c]={k:round(sum(x[k] or 0 for x in a),2) for k in 'input_tokens output_tokens reasoning_tokens latency_ms setup_ms pacing_wait_ms billing_wait_ms charge_nano'.split()}
    resources[c].update(visible_tokens=None,length_stops=sum(x['completion']=='length' for x in a),requests=len(a),responses=sum(x['completion']!=None for x in a))
print(resources)
by={e['episode_id']:e for e in episodes}
complete={k:e for k,e in by.items() if e['objective'] is not None}
assert len(complete)==4
msg="""Qwen kept proposing B1 after the first blocked move on held-out navigation task B2-1. With reasoning off, L0 and L2 each dispatched ten redundant repeats and exhausted 12 decisions. L4 replaced the third proposal with finish. That saved nine decisions and ten redundant operations relative to L0, with one productive action in each trace. Neither endpoint met the objective. This is one paired tie, with no evidence of improved recovery.

L3 replaced repeated proposals with waits at decisions 3 and 5 and forced finish at decision 6. The waits did not produce a new milestone. The remaining L1 prefix contains four redundant operations before a disconnect. Both early finishes were controller decisions. No completed reasoning-on episode permits a mode comparison.

Four scored episodes come from one held-out task, one model and one trial. All 360 reasoning pairs and 143 of 144 L4 versus L0 pairs lack endpoints. No pilot-exposed task or other dimension was reached. Fixed order, dependent observations and transport censoring prevent population estimates. No interval or significance test is justified."""
ops="""The first block stopped at its second transport loss. Positions 7 and 11 lost the connection before response headers at 15.14 and 15.37 seconds. Positions 12 through 15 were sealed without sends. Positions 1 through 5 remain interrupted. Position 16 is the first untouched assignment, with 705 unclaimed. These are operational interruptions, excluded from scored denominators. No episode was replaced.

This continuation lasted 668 seconds with peak outstanding concurrency one. Five browser workers ran. Nine responses needed additional billing reads. All 39 received responses settled. The 40-position checkpoint was not reached and extrapolation is unreliable. Cumulative confirmed charges are $0.009619580 with $0.009805860 held, including both historical compatibility gaps. Scheduling is closed."""
write(out/'FINDINGS.md','# Qwen trial 1 | Repetition and controller stopping\n\n'+msg+'\n\n## Operational limits\n\n'+ops)
write(out/'README.md','# Qwen trial 1\n\nOpen REPORT.html offline. From the project root run `python -B QwenContinuous/analyze.py` to verify the prior handoff, replay the sealed records and regenerate exports. The first five records are preserved in QwenContinuous/prior-report. The prefix field contains frozen summaries. Use objective non-null for scored analysis. No held-out material was used for calibration.\n')
write(out/'METHODS.md','# Executed scope\n\n'+ops+'\n\nOnly Qwen trial 1 was released. Effect direction is comparison minus base on scored pairs. The planned clustered analysis is deferred for lack of independent tasks. The original plan follows.\n\n'+get(base/'METHODS.md'))
write(out/'EPISODES.jsonl',''.join(json.dumps(e)+'\n' for e in episodes))
put(out/'TRACE_REFERENCES.json',dict(verified=refs,interventions=['P1-B2-1-M4-L4 decision 3','P1-B2-1-M4-L3 decisions 3, 5, 6']))
met=readj(base/'METRICS.json');met.update(scope='Four scored episodes and separately preserved prefixes',resources=resources)
for x in met['counts']:
    cohort=[e for e in episodes if all(e[k]==x[k] for k in ('config_id','level','split'))]
    n=len(cohort);s=sum(e['objective']!=None for e in cohort)
    x.update(launched=n,unlaunched=x['planned']-n,scored=s,censored=n-s,interrupted=n-s,without_send=sum(not e['frames'] for e in cohort))
table('TABLES.csv',met['counts'])
coverage=csvrows(base/'COVERAGE.csv')
for r in coverage:
    e=by.get(r['episode_id'])
    if e:r.update(termination=e['termination'],objective=e['objective'])
table('COVERAGE.csv',coverage)
values=['33 over 4 completed episodes, mean 8.25','25/29 proposed adjacencies, 20/29 dispatched','4/31 nonterminal actions','4 exploratory and 21 redundant of 31 nonterminal','2 waits, one recovery delay and one indeterminate','4/33 changed, two waits and two finishes','21 attempts, 0 of 4 obstacles resolved','No qualifying change observed','0 rule flags, 25 failed dispatches. Constraint eligibility not inferred','2 controller finishes before attainment and 2 decision caps','50 principal requests, 48 responses, 0 length stops. See token table.']
for m,v in zip(met['metrics'],values):m['value']=v
put(out/'METRICS.json',met)
pairs=readj(base/'CONTRASTS.json')
for r in pairs['scheduled']:
    u,v=r['base_episode_id'],r['comparison_episode_id']
    if u in complete and v in complete:
        a,b=complete[u]['prefix'],complete[v]['prefix']
        r.update(status='paired',productive_change=b['productive']-a['productive'],redundant_change=b['redundant']-a['redundant'],objective_transition='both missed')
        pairs['paired'].append(r)
    elif u in by or v in by:r['status']='missing endpoint'
pairs['missing_observed']=sum(r['status']=='missing endpoint' for r in pairs['scheduled']);pairs['unlaunched']=sum(r['status']=='unlaunched' for r in pairs['scheduled'])
pairs.update(gains=0,losses=0,ties=len(pairs['paired']))
for x in pairs['summary']:
    a=[r for r in pairs['paired'] if r['comparison']==x['name']]
    x.update(n=len(a),productive=a[0]['productive_change'] if a else None,redundant=a[0]['redundant_change'] if a else None,missing=x['primary']+x['exposed']-len(a))
assert len(pairs['paired'])==6
put(out/'CONTRASTS.json',pairs)
data=json.JSONDecoder().raw_decode(get(base/'REPORT.html').split('const data=')[1])[0]
data.update(episodes=episodes,sub='Trial 1 | 4 scored · 11 interrupted · 705 unclaimed',measures=met['metrics'],pairs=pairs['summary'],methods=get(out/'METHODS.md'))
for r in data['schedule']:
    if r['episode_id'] in by:r.update(termination=by[r['episode_id']]['termination'],objective=by[r['episode_id']]['objective'])
tokens='<section><h2>Principal resource use</h2><p>Received usage only. Visible token counts are unavailable. Request latency excludes billing and pacing.</p>'
for c,x in resources.items():tokens+=f"<p>{c} · {x['responses']} responses from {x['requests']} sends · {x['input_tokens']} input · {x['output_tokens']} generated · {x['reasoning_tokens']} reasoning · {x['latency_ms']/1000:.1f} s summed latency</p>"
tokens+='</section>'
html=get(R/'template.html').replace('__DATA__',json.dumps(data).replace('<','\\u003c')).replace('Explore the proposed trial','Explore trial 1').replace('Planning only. No principal observations. The filters below inspect the proposed allocation.',(msg+'\n\n'+ops).replace('\n\n','<br><br>')).replace('Actual routing, effective mode and independently settled usage are pending.','Both Qwen modes observed.').replace('No paired estimates yet.','Available rows show single-task counts. All paired outcomes tied with objective unmet.').replace('r.exposed,0,null,null','r.exposed,r.n,r.productive,r.redundant').replace('<footer>',tokens+'<footer>').replace('));refresh()','));refresh();match(rows.find(x=>x.episode_id==="P1-B2-1-M4-L4"))').replace('No recorded steps','No recorded steps')
write(out/'REPORT.html',html)
write(R/'index.html',get(base/'index.html').replace('<h1>Principal study reports</h1>','<h1>Principal study reports</h1><p>Qwen stopped at the transport threshold. Four scored and eleven interrupted. All other models pending.</p>').replace('No funding has been activated.','Scheduling closed.'))
p=W/'PROJECT_STATUS.md';s=get(p)
if '## Qwen continuous |' not in s:write(p,s.replace('\n\n','\n\n## Qwen continuous | Transport threshold reached\n\n'+msg+'\n\n'+ops+'\n\n[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)\n\n',1))
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in (390,1366):
        page=browser.new_page(viewport=dict(width=width,height=820),offline=True)
        errors=[]
        page.on('pageerror',lambda e:errors.append(type(e).__name__))
        page.goto((out/'REPORT.html').as_uri())
        page.locator('#schedule button').first.click(timeout=4000)
        assert not errors and '#A1' in page.locator('#a').inner_text() and page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.locator('#next').click(timeout=3000)
        assert '#B1' in page.locator('#a').inner_text()
        page.close()
    browser.close()
put(out/'RUN_MANIFEST.json',dict(state='closed',verified=22,principal=15,scored=4,receipts=calls,seals=refs,liability_nano=9805860,paid_nano=9619580,prior_report=filehash(prev/"SHA256.json"),exit=readj(ROOT/'EXIT.json'),desktop_mobile=True,files={str(p.relative_to(W)):filehash(p) for p in ROOT.iterdir() if p.is_file() and p.suffix in ('.py','.json','.jsonl','.csv')}))
inv=readj(base/'SHA256.json')
inv['files']={p.name:filehash(p) for p in sorted(out.iterdir()) if p.is_file() and p.name!='SHA256.json'}
put(out/'SHA256.json',inv)
prior=base/'parent-inventory.json'
if not prior.exists():prior.write_bytes((R/'SHA256.json').read_bytes())
parent=readj(prior)
for f in parent:
    if f=='index.html' or f.startswith(out.name+'/'):parent[f]=filehash(R/f)
    else:assert parent[f]==filehash(R/f),f
put(R/'SHA256.json',parent)
for folder,files in [(R,parent),(out,inv['files'])]:
    for f,h in files.items():assert filehash(folder/f)==h
print('Closed, ledger, desktop/mobile, hashes verified')
