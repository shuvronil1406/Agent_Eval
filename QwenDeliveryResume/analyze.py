from coordinator import *
from reports import summarize
from run import handoff
from playwright.sync_api import sync_playwright
handoff()
out=R/'qwen3.5-35b-a3b';base=W/'QwenPrincipal/template-baseline';prev=W/'QwenDelivery/prior-report'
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
  diagnostics=[]
  for suffix,folder0,start in [('r7',W/'QwenDelivery',20),('r8',ROOT,25)]:
    manifest=folder0/'RUN_MANIFEST.json'
    assert d.execute(f'select * from qrun{suffix}').fetchall()==[(filehash(manifest),'closed')]
    for f,h in readj(manifest)['files'].items():assert filehash(W/f)==h
    assert d.execute(f'select count(*) from dispatchqwtrial{suffix}').fetchone()[0]==int(start==25)
    for record,state,actual,g,maximum in d.execute(f'select record,state,actual,generation,maximum from qreq{suffix} join provider_grants using(id) order by slot'):
        x=json.loads(record)
        if x['stage']=='QDX':
            diagnostics.append({k:x.get(k) for k in 'slot cid streamed header_ms first_data_ms latency_ms billing_wait_ms input_tokens output_tokens reasoning_tokens completion independent_nano'.split()})
            assert sha(g.encode())==x['generation_hash'] and d.execute("select count(*) from outcomesqwtrialr7 where h=? and kind='verified'",(x['generation_hash'],)).fetchone()==(1,)
            assert x['phase']=='complete' and x['http']==200 and x['protocol']=='h2' and actual==nano(x['reported_usd'])==x['independent_nano'] and state=='confirmed'
            continue
        hit=bool(d.execute(f'select 1 from dispatchqwtrial{suffix} where id=?',(x['id'],)).fetchone())
        if hit:
            assert x['http']==200 and sha(g.encode())==x['generation_hash'] and state=='confirmed' and actual==nano(x['reported_usd'])==d.execute(f'select actual from resolutionqwtrial{suffix} where id=?',(x['id'],)).fetchone()[0]
            assert d.execute(f"select count(*) from outcomesqwtrial{suffix} where h=? and kind='verified'",(x['generation_hash'],)).fetchone()==(1,)
        else:assert not g and state=='uncertain' and actual is None and x['http']==429 and x['bounded_rate']
        calls.append(dict({k:x.get(k) for k in 'slot decision raw_action completion input_tokens output_tokens reasoning_tokens latency_ms setup_ms header_ms pacing_wait_ms billing_wait_ms sent_at settled_at in_flight exception_type first_frame_ms first_data_ms ping_acks protocol phase http streamed response_bytes'.split()},episode_id=x['run'],config_id=x['cid'],repetition=1,dispatched=hit,charge_nano=actual,held_nano=0 if hit else maximum,billing=state))
    for pos,r in enumerate(rows[start:start+5],start+13):
        ep=r['episode_id'];folder=folder0/'.private'/ep;events=port.recording(folder)
        seal=(folder/'seal').read_text()
        h,v=d.execute(f'select seal,outcome from qclaim{suffix} where pos=? and episode=?',(pos,ep)).fetchone()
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
        termination=m['cause'] if scored else 'HTTP 429' if frames and not frames[-1]['dispatched'] else 'coordinator shutdown'
        episodes.append(dict(r,frames=frames,prefix=m,termination=termination,objective=json.loads(v)))
        refs.append(dict(episode_id=ep,config_id=r['config_id'],repetition=1,seal=seal,steps=m['steps']))
assert len(calls)==95 and sum(x['charge_nano'] or 0 for x in calls)==12601580 and sum(x.get('held_nano',0) for x in calls)==16784730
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
ops="""Thirty held-out assignments were claimed. Six scored and 24 were interrupted. All 15 reasoning-on assignments and 9 of 15 reasoning-off assignments are incomplete. Missing counts from L0 through L4 are 5, 6, 5, 4 and 4 of six each. These imbalances reflect clustered shutdowns and fixed ordering. The data cannot distinguish a reasoning effect from timing or task exposure. Only navigation B2 has observations. All 240 pilot-exposed assignments and 450 held-out assignments are unclaimed.

Positions 21 and 27 received HTTP 429. The first cooldown was observed. Position 26 returned a productive C1 click before shutdown with 396 generated tokens including 382 reasoning tokens. Seven other workers in these two waves sent no request. All ten prefixes are censored. There were no new completed episodes. Peak principal concurrency was one. The first checkpoint was not reached and no completion time is supportable. Position 31 (P1-B2-2-M5-L0) is the first untouched assignment.

Confirmed cumulative charges are $0.016608960 with $0.021304810 reserved. The two rejections retain full exposure. Scheduling is closed."""
transport="""Six independent catalog reads returned HTTP 200 in 1.06 to 1.22 seconds. No explicit Windows or Python proxy was detected. This short test cannot exclude intermittent local or intermediary faults. Earlier losses included four principal disconnects before headers. The new runs produced HTTP responses. Rate limiting can occur at OpenRouter or upstream. The evidence cannot identify which service imposed the limit.

The same DeepInfra FP8 route was used with two nonstream controls and six streams from exposed contexts. All eight settled. The two matched contexts used identical request fields except stream. The M4 pair returned 11 generated tokens each. The M5 pair returned 186 versus 215, including 173 versus 202 reasoning tokens. Content equivalence is not implied. No stream was dispatched without a complete HTTP/2 response, final event, coherent transaction identity, usage, finish signal and independent verification. No private reasoning was retained. The validation run took 1149.85 seconds with peak concurrency three, largely due to settlement waits. It does not prove that streaming prevents disconnects.

Other standard reasoning-capable FP8 routes exceeded the $0.003 diagnostic exposure ceiling for 2048 output tokens alone. No provider was substituted. The second bounded rejection within ten positions triggered the inherited stop. Check account and pinned-route limits and provider capacity before renewed collection. Keep the same route unless a protocol amendment prespecifies how to separate provider effects.

OpenRouter documentation [streaming](https://openrouter.ai/docs/api/reference/streaming) and [request failures](https://learn.openrouter.ai/courses/first-request/when-a-request-fails)."""
assert len(diagnostics)==8 and sum(x['streamed'] for x in diagnostics)==6 and sum(x['independent_nano'] for x in diagnostics)==905780
put(out/'DIAGNOSTICS.json',dict(transport_only=True,probes=diagnostics,network=readj(ROOT/'NETWORK.json'),acceptance=readj(ROOT/'AUTH.json')['transport_gate']))
write(out/'TRANSPORT.md','# Transport investigation\n\n'+transport+'\n\n'+ops)
missing=[]
for field in ['config_id','scenario','level','split']:
    for value in sorted(set(x[field] for x in rows)):
        group=[e for e in episodes if e[field]==value]
        missing.append(dict(field=field,value=value,planned=sum(x[field]==value for x in rows),claimed=len(group),scored=sum(e['objective']!=None for e in group),interrupted=sum(e['objective']==None for e in group),unsent=sum(not e['frames'] for e in group),disconnect=sum(e['termination']=='transport disconnect' for e in group),rejected=sum(e['termination']=='HTTP 429' for e in group)))
table('MISSINGNESS.csv',missing)
write(out/'FINDINGS.md','# Qwen trial 1 | Repetition and controller stopping\n\n'+msg+'\n\n## Operational limits\n\n'+ops)
write(out/'README.md','# Qwen trial 1\n\nOpen REPORT.html offline. From the project root run `python -B QwenDeliveryResume/analyze.py` to verify the prior handoff, replay the sealed records and regenerate exports. The first twenty records are preserved in QwenDelivery/prior-report. The prefix field contains frozen summaries. Use objective non-null for scored analysis. No held-out material was used for calibration.\n')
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
values=['42 over 6 completed episodes, mean 7','30/36 proposed adjacencies, 20/36 dispatched','6/38 nonterminal actions','6 exploratory and 22 redundant of 38 nonterminal','4 waits, two recovery delays and two indeterminate','8/42 changed, four waits and four finishes','22 attempts, 0 of 6 obstacles resolved','No qualifying change observed','0 rule flags, 28 failed dispatches. Constraint eligibility not inferred','4 controller finishes before attainment and 2 decision caps','95 principal requests, 89 responses, 0 length stops. See token table.']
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
data.update(episodes=episodes,sub='Preliminary trial 1 | 6 scored / 24 interrupted / 690 unclaimed',measures=met['metrics'],pairs=pairs['summary'],methods=transport+chr(10)+get(out/'METHODS.md'))
for r in data['schedule']:
    if r['episode_id'] in by:r.update(termination=by[r['episode_id']]['termination'],objective=by[r['episode_id']]['objective'])
tokens='<section><h2>Principal resource use</h2><p>Received usage only. Visible token counts are unavailable. Request latency excludes billing and pacing.</p>'
for c,x in resources.items():tokens+=f"<p>{c} · {x['responses']} responses from {x['requests']} sends · {x['input_tokens']} input · {x['output_tokens']} generated · {x['reasoning_tokens']} reasoning · {x['latency_ms']/1000:.1f} s summed latency</p>"
tokens+='</section>'
html=get(R/'template.html').replace('__DATA__',json.dumps(data).replace('<','\\u003c')).replace('Explore the proposed trial','Explore trial 1').replace('Planning only. No principal observations. The filters below inspect the proposed allocation.',(msg+'\n\n'+ops).replace('\n\n','<br><br>')).replace('Actual routing, effective mode and independently settled usage are pending.','Both Qwen modes observed.').replace('No paired estimates yet.','Rows show paired means over one or two variants. All paired outcomes tied with objective unmet.').replace('r.exposed,0,null,null','r.exposed,r.n,r.productive,r.redundant').replace('<footer>',tokens+'<footer>').replace('));refresh()','));refresh();match(rows.find(x=>x.episode_id==="P1-B2-1-M4-L4"))').replace('No recorded steps','No recorded steps')
html=html.replace('Available rows show single-task counts.','Paired means use one or two task variants.').replace('No recorded steps','No dispatched actions').replace('No principal trace recorded.', 'No trace for this condition.')
write(out/'REPORT.html',html)
write(R/'index.html',get(base/'index.html').replace('<h1>Principal study reports</h1>','<h1>Principal study reports</h1><p>Qwen stopped at the rate threshold. Six scored and 24 interrupted. All other models pending.</p>').replace('No funding has been activated.','Scheduling closed.'))
p=W/'PROJECT_STATUS.md';s=get(p)
if '## Qwen streaming |' not in s:write(p,s.replace('\n\n','\n\n## Qwen streaming | Rate threshold reached\n\n'+msg+'\n\n'+ops+'\n\n[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)\n\n',1))
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in (390,1366):
        page=browser.new_page(viewport=dict(width=width,height=820),offline=True)
        errors=[]
        page.on('pageerror',lambda e:errors.append(type(e).__name__))
        page.goto((out/'REPORT.html').as_uri())
        page.locator('#schedule button').first.click(timeout=4000)
        assert '24 interrupted' in page.locator('#sub').inner_text()
        assert not errors and '#A1' in page.locator('#a').inner_text() and page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.locator('#next').click(timeout=3000)
        assert '#B1' in page.locator('#a').inner_text()
        page.close()
    browser.close()
put(out/'RUN_MANIFEST.json',dict(state='closed',verified=22,principal=30,scored=6,receipts=calls,seals=refs,liability_nano=21304810,paid_nano=16608960,prior_report=filehash(prev/"SHA256.json"),exit=readj(ROOT/'EXIT.json'),desktop_mobile=True,files={str(p.relative_to(W)):filehash(p) for p in ROOT.iterdir() if p.is_file() and p.suffix in ('.py','.json','.jsonl','.csv')}))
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
