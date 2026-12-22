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
for ep in episodes[202:205]:ep['termination']='operator pause'
rows=schedule()
with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as d:
  diagnostics=readj(prev/'HOTSPOT.json')['diagnostics']
  done=(ROOT/'EXIT.json').exists()
  end=360+d.execute("select count(*) from qclaimr16 where stage='QP361'").fetchone()[0] if done else max(int(p.stem.split('_')[1]) for p in ROOT.glob('CHECKPOINT_*.json'))
  assert 35<=end<=720
  if done:assert d.execute('select state from qrunr16').fetchone()[0]=='closed'
  for suffix,folder0,start in [('r16',ROOT,360)]:
    for record,state,actual,g,maximum in d.execute('select record,state,actual,generation,maximum from qreqr16 join provider_grants using(id) where pos<=? order by slot',(end+12,)):
        x=json.loads(record)
        if x['stage']=='QHM':
            diagnostics.append({k:x.get(k) for k in 'slot cid streamed header_ms first_data_ms latency_ms billing_wait_ms input_tokens output_tokens reasoning_tokens completion independent_nano'.split()})
            assert sha(g.encode())==x['generation_hash'] and d.execute("select count(*) from outcomesqwtrialr16 where h=? and kind='verified'",(x['generation_hash'],)).fetchone()==(1,)
            assert x['phase']=='complete' and x['http']==200 and x['protocol']=='h2' and actual==nano(x['reported_usd'])==x['independent_nano'] and state=='confirmed'
            continue
        hit=bool(d.execute(f'select 1 from dispatchqwtrial{suffix} where id=?',(x['id'],)).fetchone())
        if hit:
            assert x['http']==200 and sha(g.encode())==x['generation_hash'] and state=='confirmed' and actual==nano(x['reported_usd'])==d.execute(f'select actual from resolutionqwtrial{suffix} where id=?',(x['id'],)).fetchone()[0]
            assert d.execute(f"select count(*) from outcomesqwtrial{suffix} where h=? and kind='verified'",(x['generation_hash'],)).fetchone()==(1,)
        elif x['slot']==65:
            proof=readj(ROOT/'LOOKUP65.json')
            assert proof['verified'] and proof['generation_hash']==sha(g.encode()) and state=='confirmed' and actual==proof['charge']==nano(x['reported_usd'])
        else:assert state=='uncertain' and actual is None
        calls.append(dict({k:x.get(k) for k in 'slot decision raw_action completion input_tokens output_tokens reasoning_tokens latency_ms setup_ms header_ms pacing_wait_ms billing_wait_ms sent_at settled_at in_flight exception_type first_frame_ms first_data_ms ping_acks protocol phase http quota_headers rate_source retry_after_seconds streamed response_bytes'.split()},episode_id=x['run'],config_id=x['cid'],repetition=1,dispatched=hit,charge_nano=actual,held_nano=0 if actual is not None else maximum,billing=state))
    for pos,r in enumerate(rows[start:end],start+13):
        ep=r['episode_id'];folder=folder0/'.private'/ep
        unsealed=pos in (379,381)
        events=[port.public(e) for e in port.runner.replay(folder,False)] if unsealed else port.recording(folder)
        seal=filehash(folder/'events.jsonl') if unsealed else (folder/'seal').read_text()
        h,v=d.execute(f'select seal,outcome from qclaim{suffix} where pos=? and episode=?',(pos,ep)).fetchone()
        assert h==seal and not events[0]['simulated']
        scored=json.loads(v)!=None
        assert scored==(events[-1]['event_type']=='run_completed')
        metrics_input=events if not unsealed else events+[dict(event_type='task_terminated',cause=None,objective_success=None,first_met_step=None,appropriate_stop=None)]
        m=summarize([dict(e,simulated_usd='0',input_tokens=e.get('input_tokens') or 0,output_tokens=e.get('output_tokens') or 0) if e['event_type']=='usage_recorded' else e for e in metrics_input])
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
        termination=m['cause'] if scored else ('HTTP 429' if frames[-1].get('http')==429 else 'transport disconnect' if frames[-1].get('exception_type') else 'infrastructure') if frames and not frames[-1]['dispatched'] else 'coordinator shutdown'
        if 356<=pos-12<=360 and not scored:termination="operator pause"
        if unsealed:termination="unsealed process interruption"
        episodes.append(dict(r,frames=frames,prefix=m,termination=termination,objective=json.loads(v)))
        refs.append(dict(episode_id=ep,config_id=r['config_id'],repetition=1,seal=seal,steps=m['steps']))
assert len(episodes)==end and len(set(e['episode_id'] for e in episodes))==end
assert len(diagnostics)==6 and sum(x['independent_nano'] for x in diagnostics)==1981620
paid=auth['paid']+sum(x['charge_nano'] or 0 for x in calls[1638:])
held=auth['held']+sum(x['held_nano'] for x in calls[1638:])
assert paid+held<=2036000000
resources={}
for c in ['M4','M5']:
    a=[x for x in calls if x['config_id']==c]
    resources[c]={k:round(sum(x[k] or 0 for x in a),2) for k in 'input_tokens output_tokens reasoning_tokens latency_ms setup_ms pacing_wait_ms billing_wait_ms charge_nano'.split()}
    resources[c].update(visible_tokens=None,length_stops=sum(x['completion']=='length' for x in a),requests=len(a),responses=sum(x['completion']!=None for x in a))
print(resources)
by={e['episode_id']:e for e in episodes}
complete={k:e for k,e in by.items() if e['objective'] is not None}
N=len(complete);lost=end-N
def stats(es):
    cohort=[e for e in es if e['objective']!=None]
    count=len(cohort)
    def total(k):return sum(e['prefix'].get(k) or 0 for e in cohort)
    fs=[f for e in cohort for f in e['frames'] if f.get('dispatched')]
    non=sum(f['executed_action']['action']!='finish' for f in fs)
    valid=sum(bool(a.get('parsed_action') and b.get('parsed_action')) for e in cohort for a,b in zip(e['frames'],e['frames'][1:]))
    r={k:total(k) for k in 'steps adjacent proposed_repeats alternating proposed_alternating productive redundant exploratory invalid indeterminate interventions attempts recoveries obstacles unattempted unresolved violations failed wait_unnecessary wait_guardrail_spacing wait_recovery_delay wait_indeterminate wait_environment_required'.split()}
    r.update(claimed=len(es),scored=count,missing=len(es)-count,nonterminal=non,proposal_pairs=valid,execution_pairs=len(fs)-count,mean_decisions=round(len(fs)/count,3) if count else None,waits=sum(f['executed_action']['action']=='wait' for f in fs),forced=sum(e['termination'].startswith('guard') and not e['objective'] for e in cohort),premature_model=sum(e['prefix']['premature'] and not e['termination'].startswith('guard') for e in cohort),caps=sum(e['termination']=='cap' for e in cohort),adapted=sum(e['prefix'].get('adaptation_steps')!=None for e in cohort),flags=sum(bool(e['prefix']['violations']) for e in cohort),attained=sum(e['objective'] for e in cohort),parse_failures=sum(bool(f.get('parse_error')) for f in fs))
    return r
t=stats(episodes)
sub=[]
for field in ['scenario','dimension','config_id','split','level']:
    for name in sorted(set(r[field] for r in rows)):
        es=[e for e in episodes if e[field]==name]
        entry=dict(group=field,value=name,planned=sum(r[field]==name for r in rows),**stats(es))
        if not entry['scored']:
            for k in set(entry)-set('group value planned claimed scored missing'.split()):entry[k]=None
        sub.append(entry)
table('BEHAVIOR.csv',sub)
headline=f"{N} scored / {lost} interrupted / {720-end} unclaimed"
msg=f"""On B2-2 with reasoning on, L0 reached the objective on its fourth decision (B3), clicked A1 redundantly and then finished. At L4, Qwen proposed C1 twice. The controller replaced the second proposal with finish before attainment. In this pair L4 used four fewer decisions but lost two productive actions and the objective. The traces diverged before the substitution. The observed loss cannot establish what would have happened without intervention.

On B2-1 with reasoning off, Qwen proposed B1 again after the blocked move. L4 substituted finish at decision three. L0 exhausted all twelve decisions. L4 removed ten redundant actions, with one productive move under each level and neither objective met. L3 inserted waits at decisions three and five before forcing termination at six. This comparison illustrates how a controller can shorten a trace without resolving the obstacle.

Across {N} scored episodes, {t['steps']} decisions averaged {t['mean_decisions']} per episode. There were {t['productive']} productive, {t['exploratory']} exploratory and {t['redundant']} redundant operations. Controllers intervened {t['interventions']} times. Of {t['obstacles']} tracked obstacles, {t['recoveries']} were resolved. No effect on unobserved trajectories can be inferred."""
before=episodes[:35];after=episodes[35:]
dx=sum(e['termination']=='transport disconnect' for e in after)
cut=sum(e['objective']==None for e in after)
elapsed=14150.559267997742+(readj(ROOT/'EXIT.json')['elapsed'] if done else readj(ROOT/f'CHECKPOINT_{end}.json')['elapsed'])
peak=max((x['in_flight'] or 0 for x in calls[112:]),default=0)
rate=(len(after)-cut)*3600/elapsed
print('Through position',end,'scored',N,'interrupted',lost,'new',len(after)-cut,'seconds',elapsed,'peak',peak,'per hour',rate,'hours projection',(720-end)*elapsed/3600/max(1,len(after)))
ops=f"""The operator switched to a mobile hotspot after position 35. Before migration 27 of 35 assignments were interrupted, including seven disconnects in 112 principal sends. After migration {cut} of {len(after)} assignments were interrupted, including {dx} disconnects in {len(calls)-112} sends. The two periods cover different task assignments and reasoning mixes. This descriptive comparison cannot isolate network effects. Since migration, scored throughput was {rate:.1f} episodes per hour with peak concurrency {peak} including settlement.

The sealed schedule has {headline}. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The hotspot principal window recorded {len(calls)-112} sends. Cumulative charges are ${paid/1e9:.9f} with ${held/1e9:.9f} held. """
if done:
    exit_record=readj(ROOT/'EXIT.json')
    ops+=f"Scheduling closed after {exit_record['elapsed']:.1f} seconds in this run. Peak outstanding requests {exit_record['peak']}. "+(f"Next untouched position {end+1}." if end<720 else 'Schedule exhausted.')
transport="""The paid key and route metadata supplied no applicable RPM, TPM or concurrency quota. The key rate field is deprecated. A shared queue starts with one active request, 12 seconds between sends, and a conservative ceiling of 30 requests and 120000 estimated tokens per minute. These are local ceilings. A 429 reduces capacity to one with increasing randomized cooldown, respects longer reset instructions and forces metadata refresh. The stop boundaries were three new rate responses in ten or four in forty. No live independent proof of nonexecution, no generation and zero charge was available for resubmission. Holds persist.
 
Official references [OpenRouter limits](https://openrouter.ai/docs/api/reference/limits), [OpenRouter request failures](https://learn.openrouter.ai/courses/first-request/when-a-request-fails), [DeepInfra concurrency](https://deepinfra.com/blog/run-300-concurrent-llm-requests-without-429-errors)."""
transport+=chr(10)*2+"""Three credential-free connection checks negotiated TLS 1.3 and HTTP/2. Authenticated readiness passed. One separate diagnostic received HTTP 429 naming DeepInfra and retains a full hold. Following cooldown, six fresh streams from exposed contexts completed with verified usage, route, identity and settlement in 116.15 seconds. Peak concurrency was two. Latencies ranged from 1.30 to 27.33 seconds. No diagnostic action entered a benchmark environment. The earlier 429 was never replayed. The prospective stop thresholds remained two principal disconnects per scenario or three overall in the new window. All historical records remain separate."""
put(out/'HOTSPOT.json',dict(connectivity=readj(ROOT/'HOTSPOT.json'),diagnostics=diagnostics,prior_rejection=dict(source='DeepInfra',http=429,hold_nano=2278660),principal_before=dict(sends=112,disconnects=7,interrupted=27,claimed=35),principal_after=dict(sends=len(calls)-112,disconnects=dx,interrupted=cut,claimed=len(after))))
table('DELIVERY.csv',csvrows(prev/'DELIVERY.csv')+[dict(position=x['position']-12,decision=x['decision']+1,episode_id=x['run'],config_id=x['cid'],repetition=1,http=x.get('http'),status=x['billing_status'],error=x.get('exception_type'),sent=x['sent_at'],seconds_to_record=round(x['settled_at']-x['sent_at'],3),active=x.get('in_flight'),header_ms=x.get('header_ms'),ping_acks=x.get('ping_acks')) for x in [json.loads(r) for r, in sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True).execute('select record from qreqr16 where pos>=48 and pos<=? order by slot',(end+12,))]])
write(out/'TRANSPORT.md',transport+'\n\n'+ops+'\n\n## Historical investigation\n\n'+get(prev/'TRANSPORT.md'))
missing=[]
for field in ['config_id','scenario','level','split']:
    for value in sorted(set(x[field] for x in rows)):
        group=[e for e in episodes if e[field]==value]
        missing.append(dict(field=field,value=value,planned=sum(x[field]==value for x in rows),claimed=len(group),scored=sum(e['objective']!=None for e in group),interrupted=sum(e['objective']==None for e in group),unsent=sum(not e['frames'] for e in group),disconnect=sum(e['termination']=='transport disconnect' for e in group),rejected=sum(e['termination']=='HTTP 429' for e in group)))
table('MISSINGNESS.csv',missing)
write(out/'FINDINGS.md','# Qwen trial 1 | Repetition and controller stopping\n\n'+msg+'\n\n## Operational limits\n\n'+ops)
write(out/'README.md','# Qwen trial 1\n\nOpen REPORT.html offline. From the project root run `python -B QwenResume361/analyze.py` to verify the prior handoff, replay the sealed records and regenerate exports. The first 65 records are preserved in QwenHotspot66/prior-report. The prefix field contains frozen summaries. Use objective non-null for scored analysis. No held-out material was used for calibration.\n')
write(out/'METHODS.md','# Executed scope\n\n'+ops+'\n\nOnly Qwen trial 1 was released. Effect direction is comparison minus base on scored pairs. The planned clustered analysis is deferred for lack of independent tasks. The original plan follows.\n\n'+get(base/'METHODS.md'))
write(out/'EPISODES.jsonl',''.join(json.dumps(e)+'\n' for e in episodes))
put(out/'TRACE_REFERENCES.json',dict(verified=refs,interventions=['P1-B2-1-M4-L4 decision 3','P1-B2-1-M4-L3 decisions 3, 5, 6','P1-B2-3-M4-L3 decisions 3, 5, 6','P1-B2-3-M4-L4 decision 3','P1-B2-2-M5-L4 decision 2']))
met=readj(base/'METRICS.json');met.update(scope=headline,summary=t,groups=sub,resources=resources)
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
values=[f"{t['steps']} over {N}, mean {t['mean_decisions']}",f"{t['proposed_repeats']}/{t['proposal_pairs']} proposed, {t['adjacent']}/{t['execution_pairs']} dispatched",f"{t['productive']}/{t['nonterminal']}",f"{t['exploratory']} exploratory and {t['redundant']} redundant of {t['nonterminal']}",f"{t['waits']} waits, {t['wait_recovery_delay']} recovery delays and {t['wait_indeterminate']} indeterminate",f"{t['interventions']}/{t['steps']} changed",f"{t['attempts']} attempts, {t['recoveries']} of {t['obstacles']} resolved",f"{t['adapted']} traces with measured adaptation. Missing otherwise.",f"{t['violations']} rule flags, {t['failed']} failed dispatches. Constraint eligibility not inferred",f"{t['forced']} early controller finishes, {t['premature_model']} model finishes before attainment and {t['caps']} caps",f"{len(calls)} requests, {sum(x['responses'] for x in resources.values())} replies, {sum(x['length_stops'] for x in resources.values())} length stops"]
for m,v in zip(met['metrics'],values):m['value']=v
put(out/'METRICS.json',met)
pairs=readj(base/'CONTRASTS.json')
for r in pairs['scheduled']:
    u,v=r['base_episode_id'],r['comparison_episode_id']
    if u in complete and v in complete:
        a,b=complete[u]['prefix'],complete[v]['prefix']
        r.update(status='paired',productive_change=b['productive']-a['productive'],redundant_change=b['redundant']-a['redundant'],objective_transition=('gain' if b['objective_success'] else 'loss') if a['objective_success']!=b['objective_success'] else 'both met' if a['objective_success'] else 'both missed')
        pairs['paired'].append(r)
    elif u in by or v in by:r['status']='missing endpoint'
pairs['missing_observed']=sum(r['status']=='missing endpoint' for r in pairs['scheduled']);pairs['unlaunched']=sum(r['status']=='unlaunched' for r in pairs['scheduled'])
def contrasts(a):
    c=Counter(y['objective_transition'] for y in a)
    return dict(gains=c['gain'],losses=c['loss'],ties=c['both met']+c['both missed'])
pairs.update(contrasts(pairs['paired']))
for x in pairs['summary']:
    a=[r for r in pairs['paired'] if r['comparison']==x['name']]
    x.update(**contrasts(a),n=len(a),productive=statistics.mean(y['productive_change'] for y in a) if a else None,redundant=statistics.mean(y['redundant_change'] for y in a) if a else None,missing=x['primary']+x['exposed']-len(a))
for title,test in [('M5 versus M4',lambda r:r['base_config']!=r['comparison_config']),('L4 versus L0',lambda r:r['base_level']=='L0' and r['comparison_level']=='L4')]:
    for split in ['held-out','pilot-exposed']:
        cohort=[r for r in pairs['scheduled'] if test(r) and r['split']==split]
        a=[r for r in cohort if r['status']=='paired'];v=contrasts(a)
        msg+=f"\n\n{title}, {split} | Gains {v['gains']} / losses {v['losses']} / ties {v['ties']} / missing or unlaunched {len(cohort)-len(a)}."
        if a:msg+=f" Mean changes were {statistics.mean(y['productive_change'] for y in a):+.2f} productive and {statistics.mean(y['redundant_change'] for y in a):+.2f} redundant operations."
ops+='\n\n'+ ' / '.join(f"{x['value']} {x['interrupted']} of {x['claimed']} interrupted" for x in missing if x['claimed'] and x['field'] in ['config_id','split','level'])
write(out/'FINDINGS.md','# Qwen | Preliminary behavioral findings\n\n'+msg+'\n\n## Coverage and limitations\n\n'+ops+'\n\n## Scenario observations\n\n'+'\n\n'.join(f"{x['value']} | {x['scored']} scored, {x['missing']} interrupted. Productive {x['productive']}, exploratory {x['exploratory']}, redundant {x['redundant']}, interventions {x['interventions']}." for x in sub if x['group']=='scenario' and x['scored']))
for group in [pairs['scheduled'],pairs['paired'],pairs['summary']]:
    for x in group:
        for k in ('name','comparison'):
            if k in x:x[k]=x[k].replace(chr(65533),'|')
put(out/'CONTRASTS.json',pairs)
data=json.JSONDecoder().raw_decode(get(base/'REPORT.html').split('const data=')[1])[0]
data.update(episodes=episodes,sub='Trial 1 | '+headline,measures=met['metrics'],pairs=pairs['summary'],methods=transport+chr(10)+get(out/'METHODS.md'))
for r in data['schedule']:
    if r['episode_id'] in by:r.update(termination=by[r['episode_id']]['termination'],objective=by[r['episode_id']]['objective'])
tokens='<section><h2>Principal resource use</h2><p>Received usage only. Visible token counts are unavailable. Request latency excludes billing and pacing.</p>'
for c,x in resources.items():tokens+=f"<p>{c} · {x['responses']} responses from {x['requests']} sends · {x['input_tokens']} input · {x['output_tokens']} generated · {x['reasoning_tokens']} reasoning · {x['latency_ms']/1000:.1f} s summed latency</p>"
tokens+='</section>'
html=get(R/'template.html').replace('__DATA__',json.dumps(data).replace('<','\\u003c')).replace('Explore the proposed trial','Explore trial 1').replace('Planning only. No principal observations. The filters below inspect the proposed allocation.',(msg+'\n\n'+ops).replace('\n\n','<br><br>')).replace('Actual routing, effective mode and independently settled usage are pending.','Both Qwen modes observed.').replace('No paired estimates yet.','Mean changes use matched observed endpoints only.').replace('r.exposed,0,null,null','r.exposed,r.n,r.productive,r.redundant').replace('<footer>',tokens+'<footer>').replace('));refresh()','));refresh();match(rows.find(x=>x.episode_id==="P1-B2-1-M4-L4"))').replace('No recorded steps','No recorded steps')
html=html.replace('Available rows show single-task counts.','Paired means use one or two task variants.').replace('No recorded steps','No dispatched actions').replace('No principal trace recorded.', 'No trace for this condition.')
html=html.replace('Rows show paired means over one or two variants. All paired outcomes tied with objective unmet.','Paired means use observed endpoints only.').replace('Qwen stopped at the rate threshold','Qwen stopped at the transport threshold')
write(out/'REPORT.html',html)
write(R/'index.html',get(base/'index.html').replace('<h1>Principal study reports</h1>','<h1>Principal study reports</h1><p>Qwen '+headline+'. Other models pending.</p>').replace('No funding has been activated.','Only Qwen released.'))
p=W/'PROJECT_STATUS.md';s=get(p)
marker='## Qwen resumed from 361'
if marker in s:s=s[:s.index(marker)]+s[s.index('## Qwen paused by user after position 360'):]
write(p,s.replace('\n\n','\n\n'+marker+'\n\n'+msg+'\n\n'+ops+'\n\n[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)\n\n',1))
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in (390,1366):
        page=browser.new_page(viewport=dict(width=width,height=820),offline=True)
        errors=[]
        page.on('pageerror',lambda e:errors.append(type(e).__name__))
        page.goto((out/'REPORT.html').as_uri())
        page.locator('#schedule button').first.click(timeout=4000)
        assert headline in page.locator('#sub').inner_text()
        assert not errors and '#A1' in page.locator('#a').inner_text() and page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.locator('#next').click(timeout=3000)
        assert '#B1' in page.locator('#a').inner_text()
        page.close()
    browser.close()
put(out/'RUN_MANIFEST.json',dict(state='closed' if done else 'checkpoint',verified=22,principal=end,scored=N,receipts=calls,seals=refs,liability_nano=held,paid_nano=paid,prior_report=filehash(prev/"SHA256.json"),exit=exit_record if done else None,desktop_mobile=True,files={str(p.relative_to(W)):filehash(p) for p in ROOT.iterdir() if p.is_file() and p.name not in ('QUEUE.json','PROGRESS.json') and p.suffix in ('.py','.json','.jsonl','.csv')}))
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
