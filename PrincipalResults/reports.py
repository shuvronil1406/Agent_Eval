"""Build only the locked, zero-observation edition. Never replace an empirical export."""
import json,hashlib,csv,sqlite3,itertools
from collections import Counter
from pathlib import Path
D=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')
def text(p):return p.read_text(encoding='utf-8-sig')
def table(p,rows):
 with p.open('w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def check(x):
 if not x:raise ValueError('Verification failed')
def verify(folder,files):
 for n,h in files.items():check(sha(folder/n)==h)
def inventory(folder,names):return {n:sha(folder/n) for n in names}
plan=read(D/'PLAN.json');verify(D,plan['files']);verify(D.parent,plan['inputs'])
configs=read(D/'CONFIGURATIONS.json')
models=list(dict.fromkeys(c['model'] for c in configs.values()))
folders=[D/m.split('/')[1] for m in models]+[D/'comparison']
for folder in folders:
 p=folder/'EPISODES.jsonl'
 if p.exists() and p.stat().st_size:raise RuntimeError('Existing observations protected')
ledger=D.parent/'Benchmark_V2/results_5b/project.sqlite'
db=sqlite3.connect(ledger.as_uri()+'?mode=ro',uri=True)
stages=[r[0] for r in db.execute('select distinct stage from provider_grants')]
check(set(stages)<=set('6B.3 6B.3.1 7B.1 7B.2 7B.2.1 7B.2.2 7B.2.4 7B.3 7B.3.1 PilotCompletion PilotFinal PilotResume149 PilotResume164 PilotResume197 PilotResume211 TokenBudgetV1 TokenBudgetContinuation'.split()))
db.close()
save(D/'LEDGER_CHECK.json',dict(scope='principal and new compatibility only',grants=0,dispatches=0,confirmed_nano=0,held_nano=0,authority_nano=0,scheduling=False,historical_stages_excluded=sorted(stages)))
rows=list(csv.DictReader((D/'SCHEDULE.csv').open(encoding='utf8')))
for r in rows:
 r.update(model=configs[r['config_id']]['model'],objective=None,termination=None)
check(len(rows)==2880 and len(set(r['episode_id'] for r in rows))==2880)
dictionary=text(D.parent/'Benchmark_V2/qa5b/METRIC_DEFINITIONS_FROZEN.md')
measures=[dict(name=l.split('|')[1].strip(),definition=l.split('|')[2].strip(),numerator=None,denominator=None,value=None,events=None,episode_mean=None,exclusions=None,missing=None) for l in dictionary.splitlines() if l.startswith('| ') and not l.startswith('| Measure')]
check(len(measures)==11)
names=dict(zip(sorted(set(r['scenario'] for r in rows)),['Implication depth','Binding constraints','Spatial navigation','Workflow release','Scheduling','Gate requirements','Cue loss','Reference access','Balance feedback','Distractions','Missing evidence','Authority clarity','Outage discovery','Temporary failures','Policy change','Productive charging','Loop topology','Stopping feedback']))
methods=text(D/'METHODS.md')
template=text(D/'template.html')
levels=['L0','L1','L2','L3','L4']
def pairs(rs):
 index={(r['task'],r['config_id'],r['level'],r['repetition']):r for r in rs}
 lines=[];groups={}
 def add(a,b,name,kind):
  check(all(a[k]==b[k] for k in ['task','realization','seed','repetition','model','split']))
  x=groups.setdefault(name,dict(name=name,primary=0,exposed=0))
  x['primary' if a['split']=='held-out' else 'exposed']+=1
  lines.append(dict(comparison=name,kind=kind,task=a['task'],variant=a['variant'],scenario=a['scenario'],split=a['split'],repetition=a['repetition'],base_config=a['config_id'],comparison_config=b['config_id'],base_episode_id=a['episode_id'],comparison_episode_id=b['episode_id'],base_level=a['level'],comparison_level=b['level'],restricted='exhausted' in [a['structure'],b['structure']],status='unlaunched',productive_change=None,redundant_change=None,objective_transition=None))
 for (t,c,l,trial),a in index.items():
  for h in levels[levels.index(l)+1:]:
   add(a,index[t,c,h,trial],f'{c} · {h} minus {l}','prespecified' if l=='L0' and h=='L4' else 'exploratory')
  if c in ['M2','M4','M7']:
   on='M'+str(int(c[1])+1)
   add(a,index[t,on,l,trial],f'{on} minus {c} · {l}','mode')
 summaries=sorted(groups.values(),key=lambda x:('L4 minus L0' not in x['name'],x['name']))
 return lines,summaries
def build(folder,rs,label,dependencies):
 ids=sorted(set(r['config_id'] for r in rs));cs={k:configs[k] for k in ids}
 check(len(rs)==360*len(ids))
 rs.sort(key=lambda r:int(r['order']))
 primary=sum(r['split']=='held-out' for r in rs);restricted=sum(r['structure']=='exhausted' for r in rs)
 lines,summary=pairs(rs)
 check(sum(x['kind']=='prespecified' and x['split']=='held-out' for x in lines)==48*len(ids))
 table(folder/'COVERAGE.csv',rs)
 (folder/'EPISODES.jsonl').touch(exist_ok=True)
 counts=[]
 for c in ids:
  for l in levels:
   for split in ['held-out','pilot-exposed']:
    sub=[x for x in rs if x['config_id']==c and x['level']==l and x['split']==split]
    counts.append(dict(config_id=c,repetition=1,level=l,split=split,planned=len(sub),unlaunched=len(sub),restricted=sum(r['structure']=='exhausted' for r in sub),launched=0,scored=0,censored=0,interrupted=0))
 table(folder/'TABLES.csv',counts)
 save(folder/'METRICS.json',dict(plan=sha(D/'PLAN.json'),scope='unlaunched',configs=cs,counts=counts,metrics=measures,behavior_version='2.2.2',interpretation='1.0.0',resolution_dictionary=text(D.parent/'Benchmark_V2/qa5b/resolution/METRIC_DEFINITIONS_FROZEN.md'),exposure=None,avoidance=None,recognition=None,obstacle_response=None,attempts=None,resolution=None,resources=None))
 save(folder/'CONTRASTS.json',dict(plan=sha(D/'PLAN.json'),scheduled=lines,paired=[],estimates=None,gains=None,losses=None,ties=None,missing_observed=None,unlaunched=len(lines),summary=summary))
 save(folder/'TRACE_REFERENCES.json',dict(verified=[],helpful_interventions=[],disruptive_interventions=[],reason='No principal episodes launched'))
 (folder/'METHODS.md').write_text(methods,encoding='utf8')
 modes=', '.join(c+' '+cs[c]['mode'] for c in ids)
 desc=f'{len(rs):,} planned episodes · {primary:,} held-out · {len(rs)-primary:,} pilot-exposed · 0 observed'
 out=f"""# {label} | Principal study

**No principal observations have been collected.** {desc}. The planned conditions are {modes}.

The primary analysis pairs {48*len(ids)} held-out L4 and L0 assignments. Of all planned assignments, {restricted} have an exhausted QA reachability classification. They remain in the unconditional design. No attempted outcome, intervention example, gain, loss, tie, spending contrast or interval can be estimated. Unlaunched assignments are distinct from censored attempts.

## Evidence to inspect

Use trace IDs to link initial cue, expiry and later recovery, repeated navigation steps and blocked moves, charge units versus stale pulses, release after prerequisites, evidence searches and justified deferrals, and immediate versus delayed retries. Compare raw proposal, parser recovery, controller replacement, receipt, next state and objective evidence. Report each intervention direction only when observed. Preserve continuation after attainment, reversal and premature or forced finish separately.

## Limits

Provider and quantization differences can confound cross-model contrasts. Low and native have no off/on partner. A single trial cannot quantify within-task variation. Exposure is post-assignment. Truncation can suppress visible proposals. No noninferiority claim is planned. See [methods](METHODS.md), [allocation](TABLES.csv) and [scheduled pairs](CONTRASTS.json).
"""
 (folder/'FINDINGS.md').write_text(out,encoding='utf8')
 payload=dict(title=label,sub=desc,plan=sha(D/'PLAN.json'),configs=cs,methods=methods,names=names,episodes=[],measures=measures,pairs=summary,schedule=[{k:v for k,v in r.items() if k not in ('config_hash','realization','launch_eligible')} for r in rs])
 html=template.replace('__DATA__',json.dumps(payload,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c'))
 (folder/'REPORT.html').write_text(html,encoding='utf8')
 save(folder/'SHA256.json',dict(plan_sha256=sha(D/'PLAN.json'),model_inventories=dependencies,files=inventory(folder,'README.md REPORT.html FINDINGS.md METHODS.md TABLES.csv COVERAGE.csv METRICS.json EPISODES.jsonl CONTRASTS.json TRACE_REFERENCES.json'.split())))
combined=[];deps={}
for mid,folder in zip(models,folders):
 build(folder,[r for r in rows if r['model']==mid],mid.split('/')[1],{})
for folder in folders[:-1]:
 inv=read(folder/'SHA256.json');verify(folder,inv['files']);check(inv['plan_sha256']==sha(D/'PLAN.json'))
 deps[folder.name]=sha(folder/'SHA256.json')
 rs=list(csv.DictReader((folder/'COVERAGE.csv').open(encoding='utf8')))
 for r in rs:r.update(objective=None,termination=None)
 combined.extend(rs)
check(sorted(combined,key=lambda r:int(r['order']))==rows)
build(folders[-1],combined,'Five-model comparison',deps)
verify(folders[-1],read(folders[-1]/'SHA256.json')['files'])
print('Verified model allocations and comparison',len(combined))
