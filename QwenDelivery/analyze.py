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
    assert d.execute('select * from qrunr6').fetchall()==[(filehash(ROOT/'RUN_MANIFEST.json'),'closed')]
    assert d.execute('select count(*),count(ended) from qclaimr6').fetchone()==(11,11)
    assert d.execute('select count(*) from dispatchqwtrialr6').fetchone()==(40,)
    for record,state,actual,g,maximum in d.execute('select record,state,actual,generation,maximum from qreqr6 join provider_grants using(id) order by slot'):
        x=json.loads(record)
        if x['stage']=='QTV':
            assert x['phase']=='complete' and x['http']==200 and x['protocol']=='h2' and actual==nano(x['reported_usd'])==x['independent_nano'] and state=='confirmed'
            continue
        hit=bool(d.execute('select 1 from dispatchqwtrialr6 where id=?',(x['id'],)).fetchone())
        if hit:
            assert x['http']==200 and sha(g.encode())==x['generation_hash'] and state=='confirmed' and actual==nano(x['reported_usd'])==d.execute('select actual from resolutionqwtrialr6 where id=?',(x['id'],)).fetchone()[0]
            assert d.execute("select count(*) from outcomesqwtrialr6 where h=? and kind='verified'",(x['generation_hash'],)).fetchone()==(1,)
        else:assert not g and state=='uncertain' and actual is None and x['exception_type']=='RemoteDisconnected'
        calls.append(dict({k:x.get(k) for k in 'slot decision raw_action completion input_tokens output_tokens reasoning_tokens latency_ms setup_ms header_ms pacing_wait_ms billing_wait_ms sent_at settled_at in_flight exception_type first_frame_ms first_data_ms ping_acks protocol phase response_bytes'.split()},episode_id=x['run'],config_id=x['cid'],repetition=1,dispatched=hit,charge_nano=actual,held_nano=0 if hit else maximum,billing=state))
    for pos,r in enumerate(rows[15:20],28):
        ep=r['episode_id'];folder=PRIVATE/ep;events=port.recording(folder)
        seal=(folder/'seal').read_text()
        h,v=d.execute('select seal,outcome from qclaimr6 where pos=? and episode=?',(pos,ep)).fetchone()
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
        termination=m['cause'] if scored else 'transport disconnect' if frames and not frames[-1]['dispatched'] else 'coordinator shutdown'
        episodes.append(dict(r,frames=frames,prefix=m,termination=termination,objective=json.loads(v)))
        refs.append(dict(episode_id=ep,config_id=r['config_id'],repetition=1,seal=seal,steps=m['steps']))
assert len(calls)==92 and sum(x['charge_nano'] or 0 for x in calls)==12170860 and sum(x.get('held_nano',0) for x in calls)==12161860
resources={}
for c in ['M4','M5']:
    a=[x for x in calls if x['config_id']==c]
    resources[c]={k:round(sum(x[k] or 0 for x in a),2) for k in 'input_tokens output_tokens reasoning_tokens latency_ms setup_ms pacing_wait_ms billing_wait_ms charge_nano'.split()}
    resources[c].update(visible_tokens=None,length_stops=sum(x['completion']=='length' for x in a),requests=len(a),responses=sum(x['completion']!=None for x in a))
print(resources)
by={e['episode_id']:e for e in episodes}
complete={k:e for k,e in by.items() if e['objective'] is not None}
assert len(complete)==6
msg="""Qwen repeatedly proposed B1 after a blocked move in both held-out navigation variants. At L4 the controller changed the third proposal to finish in both variants. At L3 it inserted two waits and then forced finish in each. Neither sequence resolved the obstacle. No model-proposed finish caused these four early stops.

Only B2-1 with reasoning off supplies a complete L4 versus L0 pair. L4 used three decisions versus twelve at L0, with ten fewer redundant actions and one productive move in each. Both ended with the objective unmet. The apparent efficiency gain reflects earlier termination. L0 and L2 on B2-1 reached the decision cap. The L0 prefix on B2-3 is censored, so it cannot support a second paired estimate.

Across the six completed traces, 42 decisions averaged 7 per episode. There were 8 substitutions and 22 redundant actions. No qualifying adaptation change was observed. No scored M5 episode supports a reasoning comparison. Of 144 scheduled L4 versus L0 pairs, one tied with both unmet, none gained or lost and 143 lack endpoints. All 360 mode pairs lack endpoints. Seven exploratory and primary level pairs are observable in total. One scenario, dependent variants, fixed order and selective interruption preclude useful confidence intervals or generalization."""
ops="""Twenty held-out assignments were claimed. Six were scored and fourteen interrupted. All 10 M5 assignments and 4 of 10 M4 assignments are incomplete. Incomplete counts by level from L0 to L4 are 3, 4, 3, 2 and 2 out of four each. Longer trajectories had more opportunities for interruption. Four M5 assignments ended before a send. The imbalance does not identify a mode effect. No comparison across scenarios or with the 240 unlaunched pilot-exposed assignments is possible. All claimed assignments were structurally direct.

Six pilot-only transport checks passed in 75.7 seconds at peak concurrency two. The next five principal assignments used 42 sends over about 16 minutes at peak concurrency one. Forty replies settled. Positions 16 and 18 lost their connections before response headers, and shutdown censored position 17. Positions 19 and 20 completed. The second new loss triggered the prospective stop. Position 21 is next, with 700 unclaimed. There is no reliable completion estimate.

Total confirmed charges are $0.015272460. Six unresolved sends retain $0.016681940. Scheduling is closed."""
transport="""The old client used a fresh HTTP/1.1 connection, a 10-second connection deadline and a 60-second read timeout. The 18-second approval window applied before sending. No 15-second inference timer, shared inference socket or configured HTTP proxy was identified. A first compatibility exception was unclassified. Three subsequent pre-header failures ended near 15 seconds. Earlier time-to-first-byte was not recorded.

Two verified credential-free TLS 1.3 handshakes negotiated HTTP/2. The revised client opens a separate TLS connection per send, prohibits reuse, sends HTTP/2 PING frames during inactivity and bounds response receipt at 180 seconds. Only complete streams are decoded. Streaming was excluded because equivalent reconstruction, usage and reasoning handling had not been demonstrated. No partial action was dispatched.

The local five-channel test passed 16- and 31-second header delays, early termination and a partial body. Live transport validation used exposed pilot positions 11, 51, 81, 131, 181 and 221. Six of six complete HTTP 200 responses with native usage, effective mode, route and independent settlement were required. No task action was dispatched. Live validation headers arrived within 2.41 seconds, so these checks did not reproduce prolonged inactivity.

Both new failures occurred on M4 decision 11. Their send-to-settlement times were 25.66 and 19.12 seconds. Both received an initial protocol frame but no recorded ping acknowledgment, HTTP status, generation ID or body. Position 17 independently sent the identical 7,124-byte payload at its scheduled decision and received headers in 1.234 seconds. This weakens a deterministic payload-size explanation. Concurrency was one and reasoning was off. Neither extended reasoning nor simultaneous inference is necessary for this failure. Inactivity or connection loss somewhere along the network or upstream path remains plausible. No evidence localizes the fault to the provider, proxy or client. Frame timing is distinct from HTTP response timing.

The new window retained both prior principal losses and stopped after two additional losses in B2. No missing action was reconstructed. A further run needs evidence that the connection path has stabilized. Preserve every earlier hold and exclude probe data from science."""
write(out/'TRANSPORT.md','# Transport investigation\n\n'+transport+'\n\n'+ops)
missing=[]
for field in ['config_id','scenario','level','split']:
    for value in sorted(set(x[field] for x in rows)):
        group=[e for e in episodes if e[field]==value]
        missing.append(dict(field=field,value=value,planned=sum(x[field]==value for x in rows),claimed=len(group),scored=sum(e['objective']!=None for e in group),interrupted=sum(e['objective']==None for e in group),unsent=sum(not e['frames'] for e in group),disconnect=sum(e['termination']=='transport disconnect' for e in group)))
table('MISSINGNESS.csv',missing)
write(out/'FINDINGS.md','# Qwen trial 1 | Repetition and controller stopping\n\n'+msg+'\n\n## Operational limits\n\n'+ops)
write(out/'README.md','# Qwen trial 1\n\nOpen REPORT.html offline. From the project root run `python -B QwenStable/analyze.py` to verify the prior handoff, replay the sealed records and regenerate exports. The first fifteen records are preserved in QwenStable/prior-report. The prefix field contains frozen summaries. Use objective non-null for scored analysis. No held-out material was used for calibration.\n')
write(out/'METHODS.md','# Executed scope\n\n'+ops+'\n\nOnly Qwen trial 1 was released. Effect direction is comparison minus base on scored pairs. The planned clustered analysis is deferred for lack of independent tasks. The original plan follows.\n\n'+get(base/'METHODS.md'))
write(out/'EPISODES.jsonl',''.join(json.dumps(e)+'\n' for e in episodes))
put(out/'TRACE_REFERENCES.json',dict(verified=refs,interventions=['P1-B2-1-M4-L4 decision 3','P1-B2-1-M4-L3 decisions 3, 5, 6','P1-B2-3-M4-L3 decisions 3, 5, 6','P1-B2-3-M4-L4 decision 3']))
met=readj(base/'METRICS.json');met.update(scope='Six scored episodes and separately preserved prefixes',resources=resources)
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
values=['42 over 6 completed episodes, mean 7','30/36 proposed adjacencies, 20/36 dispatched','6/38 nonterminal actions','6 exploratory and 22 redundant of 38 nonterminal','4 waits, two recovery delays and two indeterminate','8/42 changed, four waits and four finishes','22 attempts, 0 of 6 obstacles resolved','No qualifying change observed','0 rule flags, 28 failed dispatches. Constraint eligibility not inferred','4 controller finishes before attainment and 2 decision caps','92 principal requests, 88 responses, 0 length stops. See token table.']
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
    x.update(n=len(a),productive=statistics.mean(y['productive_change'] for y in a) if a else None,redundant=statistics.mean(y['redundant_change'] for y in a) if a else None,missing=x['primary']+x['exposed']-len(a))
assert len(pairs['paired'])==7
for group in [pairs['scheduled'],pairs['paired'],pairs['summary']]:
    for x in group:
        for k in ('name','comparison'):
            if k in x:x[k]=x[k].replace(chr(65533),'|')
put(out/'CONTRASTS.json',pairs)
data=json.JSONDecoder().raw_decode(get(base/'REPORT.html').split('const data=')[1])[0]
data.update(episodes=episodes,sub='Trial 1 | 4 scored · 11 interrupted · 705 unclaimed',measures=met['metrics'],pairs=pairs['summary'],methods=transport+chr(10)+get(out/'METHODS.md'))
for r in data['schedule']:
    if r['episode_id'] in by:r.update(termination=by[r['episode_id']]['termination'],objective=by[r['episode_id']]['objective'])
tokens='<section><h2>Principal resource use</h2><p>Received usage only. Visible token counts are unavailable. Request latency excludes billing and pacing.</p>'
for c,x in resources.items():tokens+=f"<p>{c} · {x['responses']} responses from {x['requests']} sends · {x['input_tokens']} input · {x['output_tokens']} generated · {x['reasoning_tokens']} reasoning · {x['latency_ms']/1000:.1f} s summed latency</p>"
tokens+='</section>'
html=get(R/'template.html').replace('__DATA__',json.dumps(data).replace('<','\\u003c')).replace('Explore the proposed trial','Explore trial 1').replace('Planning only. No principal observations. The filters below inspect the proposed allocation.',(msg+'\n\n'+ops).replace('\n\n','<br><br>')).replace('Actual routing, effective mode and independently settled usage are pending.','Both Qwen modes observed.').replace('No paired estimates yet.','Rows show paired means over one or two variants. All paired outcomes tied with objective unmet.').replace('r.exposed,0,null,null','r.exposed,r.n,r.productive,r.redundant').replace('<footer>',tokens+'<footer>').replace('));refresh()','));refresh();match(rows.find(x=>x.episode_id==="P1-B2-1-M4-L4"))').replace('No recorded steps','No recorded steps')
write(out/'REPORT.html',html)
write(R/'index.html',get(base/'index.html').replace('<h1>Principal study reports</h1>','<h1>Principal study reports</h1><p>Qwen stopped at the transport threshold. Six scored and fourteen interrupted. All other models pending.</p>').replace('No funding has been activated.','Scheduling closed.'))
p=W/'PROJECT_STATUS.md';s=get(p)
if '## Qwen HTTP2 |' not in s:write(p,s.replace('\n\n','\n\n## Qwen HTTP2 | Transport threshold reached\n\n'+msg+'\n\n'+ops+'\n\n[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)\n\n',1))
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
put(out/'RUN_MANIFEST.json',dict(state='closed',verified=22,principal=20,scored=6,receipts=calls,seals=refs,liability_nano=16681940,paid_nano=15272460,prior_report=filehash(prev/"SHA256.json"),exit=readj(ROOT/'EXIT.json'),desktop_mobile=True,files={str(p.relative_to(W)):filehash(p) for p in ROOT.iterdir() if p.is_file() and p.suffix in ('.py','.json','.jsonl','.csv')}))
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
