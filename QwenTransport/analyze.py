from coordinator import *
from reports import summarize
from playwright.sync_api import sync_playwright
from run import handoff
out=R/'qwen3.5-35b-a3b';base=W/'QwenPrincipal/template-baseline'
def get(p):return p.read_text(encoding='utf8')
def write(p,s):p.write_bytes(s.encode())
def put(p,d):write(p,json.dumps(d,indent=2)+'\n')
def table(name,rows):
    with (out/name).open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
rows=schedule();pending,ctx,old=matrix();last=handoff(pending,old)[0]
proof=readj(ROOT/'independent-4.json')
for f,h in readj(ROOT/'RUN_MANIFEST.json')['files'].items():assert filehash(W/f)==h
episodes=[];refs=[];calls=[];seals={}
with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as d:
    assert d.execute('select * from qrunr4').fetchall()==[(filehash(ROOT/'RUN_MANIFEST.json'),'closed')]
    assert d.execute('select count(*) from qreqr4').fetchone()==(10,)
    assert d.execute('select count(*) from dispatchqwtrialr4').fetchone()==(8,)
    assert d.execute('select count(*) from qclaimr4 where ended is not null').fetchone()==(6,)
    for slot,record,state,actual,g in d.execute('select slot,record,state,actual,generation from qreqr4 join provider_grants using(id) order by slot'):
        x=json.loads(record)
        assert sha(g.encode())==x['generation_hash'] and x['http']==200
        if slot==10:
            assert state=='uncertain' and actual is None and proof['verified'] and proof['generation_hash']==x['generation_hash'] and proof['ended']<d.execute('select deadline from windowsqwtrialr4 where slot=10').fetchone()[0]
            actual=proof['nano']
        else:
            assert state=='confirmed' and actual==d.execute('select actual from resolutionqwtrialr4 where id=?',(x['id'],)).fetchone()[0]
        assert actual==nano(x['reported_usd'])
        if slot==1:
            valid(x);assert x['payload']==last['expected'] and actual==1405480
            continue
        hit=bool(d.execute('select 1 from dispatchqwtrialr4 where id=?',(x['id'],)).fetchone())
        assert hit==(slot!=10)
        calls.append(dict({k:x.get(k) for k in 'slot decision raw_action completion input_tokens output_tokens reasoning_tokens latency_ms setup_ms header_ms pacing_wait_ms billing_wait_ms sent_at settled_at in_flight'.split()},episode_id=x['run'],config_id=x['cid'],repetition=1,dispatched=hit,charge_nano=actual,billing='verified' if hit else 'independent verification after shutdown'))
    for pos,r in enumerate(rows[:5],13):
        ep=r['episode_id'];folder=PRIVATE/ep;events=port.recording(folder)
        seals[ep]=(folder/'seal').read_text()
        assert d.execute('select episode,seal,outcome from qclaimr4 where pos=?',(pos,)).fetchone()==(ep,seals[ep],'null')
        assert events[-1]['event_type']=='run_interrupted' and not events[0]['simulated']
        m=summarize([dict(e,simulated_usd='0') if e['event_type']=='usage_recorded' else e for e in events])
        for k in ['simulated_usd','billed_usd','premature','appropriate_stop']:m.pop(k,None)
        m['objective_success']=None
        frames=[dict(x) for x in calls if x['episode_id']==ep]
        for frame in frames:
            for e in events:
                if e.get('decision')==frame['decision']:
                    for k in 'visible_state feedback proposed_action parse_error parsed_action trigger decision_kind final_action executed_action dispatch_success public_delta class'.split():
                        if k in e:frame[k]=e[k]
            assert bool(frame.get('executed_action'))==frame['dispatched']
        assert m['steps']==sum(f['dispatched'] for f in frames)
        m.update(reasoning_tokens=sum(f['reasoning_tokens'] for f in frames),visible_tokens=None)
        episodes.append(dict(r,frames=frames,prefix=m,termination='interrupted',objective=None))
        refs.append(dict(episode_id=ep,config_id=r['config_id'],repetition=1,seal=seals[ep],steps=m['steps']))
assert sum(x['charge_nano'] for x in calls)==3000760
assert all(sum(e['prefix'][k] for e in episodes)==n for k,n in [('productive',5),('exploratory',3),('interventions',0),('redundant',0)])
resources={k:round(sum(x[k] for x in calls),2) for k in 'input_tokens output_tokens reasoning_tokens latency_ms setup_ms pacing_wait_ms billing_wait_ms charge_nano'.split()}
resources.update(visible_tokens=None,length_stops=sum(x['completion']=='length' for x in calls),requests=9)
print(resources)
msg="""On held-out navigation task B2-1, Qwen M5 proposed A1 first under every guardrail level. All five clicks were productive. L1, L2 and L4 then dispatched exploratory B1 clicks. L0 also returned B1, but billing verification interrupted processing before dispatch. The controllers allowed all eight dispatched actions. No substitution or model stopping decision explains the interruption.

These are five censored prefixes from the same task. No objective endpoint is scored. None of the 360 mode or 144 L4 versus L0 contrasts has paired endpoints. The other 715 episodes remain untouched, starting at schedule position 6 (P1-B2-1-M4-L4). No inference about guardrail effects, the other dimensions, pilot-exposed tasks, throughput or completion time is supported.

Compatibility passed with 10 M4 and 12 M5 measurements. M4 first decisions on A3-1 and F1-1 remain operationally missing with full holds. Nine principal calls returned HTTP 200 at concurrency one. The billing reader classified a lookup as invalid and closed the run after 204.89 seconds including compatibility. A fourth, read-only lookup within the original window verified the exact generation, cost and native token counts. Keep this independent settlement linked to the original pending ledger entry without charging it twice.

Confirmed cumulative cost is $0.005074760 including $0.003000760 principal. The two unresolved compatibility sends retain $0.004520080. Scheduling is disabled. Follow-up requires fresh linked authority and a settlement handoff before position 6. Do not reopen positions 1 through 5."""
transport="""Both historical sends ended about 15 seconds after sending. Only F1-1 recorded RemoteDisconnected. A peer or intermediary closing the connection fits the timing. The location and cause remain unknown. No configured HTTP proxy, pooled connection or shared worker socket was found. The original client had a 60-second timeout. A fresh verified TLS session now precedes each grant, with a 10-second connection timeout, TCP keepalives, explicit close and separate header timing. POST is single-use. Keepalives cannot guarantee a reply. The preflight catalog TLS failure cleared before activation. Offline disconnect tests passed. No principal concurrency above one was tested live. The billing exception bucket conflates transport, decoding and incomplete data. Split those categories and retain bounded read-only recovery for transient failures only."""
write(out/'FINDINGS.md','# Qwen trial 1 | Interrupted navigation traces\n\n'+msg+'\n\n## Transport evidence\n\n'+transport)
write(out/'README.md','# Qwen trial 1\n\nOpen REPORT.html offline. Run `python -B QwenTransport/analyze.py` from the workspace root to verify and regenerate the report from the local ledger and sealed traces. Prefix counts exclude unexecuted responses.\n')
write(out/'EPISODES.jsonl',''.join(json.dumps(e)+'\n' for e in episodes))
put(out/'TRACE_REFERENCES.json',dict(verified=refs,helpful_interventions=[],disruptive_interventions=[]))
ids=set(seals)
met=readj(base/'METRICS.json');met.update(scope='interrupted prefixes only',resources=resources)
for x in met['counts']:
    if x['config_id']=='M5' and x['split']=='held-out':x.update(launched=1,unlaunched=x['planned']-1,censored=1,interrupted=1)
table('TABLES.csv',met['counts'])
coverage=csvrows(base/'COVERAGE.csv')
for r in coverage:
    if r['episode_id'] in ids:r['termination']='interrupted'
table('COVERAGE.csv',coverage)
values=['8 dispatched, 0 complete episodes','0 adjacent repeats','5 productive actions','3 exploratory, 0 redundant','0 waits','0 changes in 8 decisions','No completed estimate','No completed estimate','No completed estimate','5 censored, 0 scored',f"9 requests, {resources['output_tokens']} generated, {resources['reasoning_tokens']} reasoning, {resources['length_stops']} length stops"]
for m,v in zip(met['metrics'],values):m['value']=v
put(out/'METRICS.json',met)
pairs=readj(base/'CONTRASTS.json')
for r in pairs['scheduled']:
    if {r['base_episode_id'],r['comparison_episode_id']}&ids:r['status']='missing endpoint'
pairs['missing_observed']=sum(r['status']=='missing endpoint' for r in pairs['scheduled']);pairs['unlaunched']=len(pairs['scheduled'])-pairs['missing_observed']
put(out/'CONTRASTS.json',pairs)
data=json.JSONDecoder().raw_decode(get(base/'REPORT.html').split('const data=')[1])[0]
data.update(episodes=episodes,sub='Trial 1 | 5 interrupted · 715 untouched · 0 scored',measures=met['metrics'],methods=transport+'\n\nOriginal planning protocol\n'+data['methods'])
for r in data['schedule']:
    if r['episode_id'] in ids:r['termination']='interrupted'
html=get(R/'template.html').replace('__DATA__',json.dumps(data).replace('<','\\u003c')).replace('Explore the proposed trial','Explore trial 1').replace('Planning only. No principal observations. The filters below inspect the proposed allocation.',msg.replace('\n\n','<br><br>')).replace('Actual routing, effective mode and independently settled usage are pending.','M5 observed on DeepInfra. M4 principal pending.').replace('Operational definition and denominator','Frozen definition and denominator').replace("'Observed'],data.measures","'Prefix events only'],data.measures")
write(out/'REPORT.html',html)
write(R/'index.html',get(base/'index.html').replace('<h1>Principal study reports</h1>','<h1>Principal study reports</h1><p>Qwen paused after five interrupted episodes. All other models pending.</p>').replace('No funding has been activated.','Qwen scheduling closed.'))
p=W/'PROJECT_STATUS.md';s=get(p)
if '## Qwen transport |' not in s:write(p,s.replace('\n\n','\n\n## Qwen transport | Closed after first five prefixes\n\n'+msg+'\n\n[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)\n\n',1))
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
put(out/'RUN_MANIFEST.json',dict(state='closed',verified=22,principal=5,scored=0,receipts=calls,seals=seals,liability_nano=4520080,paid_nano=5074760,settlement=proof,exit=readj(ROOT/'EXIT.json'),desktop_mobile=True,files={str(p.relative_to(W)):filehash(p) for p in ROOT.iterdir() if p.is_file() and p.suffix in ('.py','.json','.jsonl','.csv')}))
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
