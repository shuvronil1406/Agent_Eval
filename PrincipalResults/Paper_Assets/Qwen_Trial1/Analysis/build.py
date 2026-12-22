"""Offline analysis. Run from Agent_Eval root with a new output path."""
import sys,os,json,csv,hashlib,random,statistics as st, itertools as it, math,shutil,subprocess,re,platform,html,importlib.metadata as md
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
import pandas as pd
here=Path(__file__).resolve().parent
O=Path(sys.argv[1]).resolve()
O.mkdir(parents=True,exist_ok=False)
A,F,T,M,U,R=[O/x for x in 'Analysis Figures Tables Manuscript Audit Reproducibility'.split()]
for x in (A,F,T,M,U,R):x.mkdir()
for x in here.glob('*.py'):shutil.copyfile(x,A/x.name)
P=Path('PrincipalResults/qwen3.5-35b-a3b')
B=Path('Benchmark_V2')
H=lambda b:hashlib.sha256(b).hexdigest()
def write(p,v):p.write_text(v,encoding='utf8')
def val(v):return v.item() if isinstance(v,np.generic) else str(v)
def put(p,v):write(p,json.dumps(v,indent=2,default=val,allow_nan=False))
def tab(p,rows):pd.DataFrame(rows).to_csv(p,index=False,encoding='utf8')
def read(p):return p.read_text(encoding='utf-8-sig')
def J(f):return json.loads((P/f).read_bytes())
def C(f):return list(csv.DictReader(read(P/f).splitlines()))
def ratio(a,b):return a/b if b else None
def avg(xs):return st.mean(xs) if xs else None
checks=[];inputs={}
def check(name,expect,got,scope=''):
 ok=expect==got or (type(expect) in (int,float) and isinstance(got,(float,int)) and abs(expect-got)<1e-7)
 checks.append([name,scope,expect,got,'ok' if ok else 'review'])
 return ok
def flush():
 pd.DataFrame(checks,columns=['source_field','population_or_key','expected','reproduced','status']).to_csv(U/'checks.csv',index=False)
sha=J('SHA256.json')['files']
for f,h in sha.items():
 inputs[f]=H((P/f).read_bytes())
 check('SHA256.json',h,inputs[f],f)
flush()
assert all(x[-1]=='ok' for x in checks)
for path in [B/'spec'/x for x in ['tasks.json','V2_BENCHMARK_SPEC.md','EXPERIMENTAL_PROTOCOL.md','SCORING_SPECIFICATION.md']]+[B/'qa5b/METRIC_DEFINITIONS_FROZEN.md',B/'qa5b/resolution/METRIC_DEFINITIONS_FROZEN.md',B/'qa5b/resolution/EXPERIMENTAL_PROTOCOL.md',B/'qa5b/resolution/SCIENTIFIC_ACCEPTANCE_MATRIX.csv',B/'consequences.py',B/'runner.py',Path('QwenResume591/SCHEDULE.csv'),Path('TokenBudgetV1/REPORT.md'),P/'SHA256.json']:
 inputs[path.as_posix()]=H(path.read_bytes())
tasks={e['id']:e for e in json.loads((B/'spec/tasks.json').read_bytes())}
matrix={r['task']:r for r in csv.DictReader(read(B/'qa5b/resolution/SCIENTIFIC_ACCEPTANCE_MATRIX.csv').splitlines())}
sched=list(csv.DictReader(read(Path('QwenResume591/SCHEDULE.csv')).splitlines()))
manifest=J('RUN_MANIFEST.json');metrics=J('METRICS.json')
docs={f:read(P/f) for f in ['METHODS.md','FINDINGS.md','TRANSPORT.md']}
eps=[json.loads(x) for x in (P/'EPISODES.jsonl').read_bytes().splitlines()]
refs={x['episode_id']:x for x in J('TRACE_REFERENCES.json')['verified']}
paths={p.parent.name:p for p in Path('.').glob('Qwen*/.private/P1-*/events.jsonl')}
assert len(sched)==len(eps)==len(refs)==len(paths)==720
assert len({(x['task'],x['config_id'],x['level'],x['repetition']) for x in sched})==720
assert manifest['seals']==J('TRACE_REFERENCES.json')['verified']
calls={(x['episode_id'],x['decision']):x for x in manifest['receipts']}
assert len(calls)==len(manifest['receipts'])
events=[];episodes=[];requests=[];modes=['M4','M5'];levels=['L'+str(i) for i in range(5)]
dims=list('ABCDEF');scens=sorted({r['scenario'] for r in sched})
held='held-out';pilot='pilot-exposed'
def act(x):return (x.get('target') or x.get('action')) if x else None
def dig(x):return H(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())
def stream(a):
 pairs=[(x,y) for x,y in zip(a,a[1:]) if x and y]
 windows=[v for v in zip(a,a[1:],a[2:],a[3:]) if all(v)]
 return len(pairs),sum(x==y for x,y in pairs),len(windows),sum(x==z and y==w and x!=y for x,y,z,w in windows)
for pos,(s,e) in enumerate(zip(sched,eps),1):
 id=s['episode_id'];sc=s['scenario'];mode=s['config_id'];lev=s['level']
 assert all(str(e[k])==v for k,v in s.items() if k!='launch_eligible') and s['repetition']=='1'
 assert s['split']==(pilot if sc in 'A3 B1 C1 D2 E2 F1'.split() else held)
 check('matrix',matrix[s['task']][lev],s['structure'],id)
 common=dict(id=id,pos=pos,task=s['task'],scenario=sc,dimension=sc[0],variant=int(s['variant']),mode=mode,level=lev,split=s['split'],structure=s['structure'],trial=1)
 f=paths[id];raw=f.read_bytes();inputs['events/'+id]=H(raw)
 ev=[json.loads(l) for l in raw.splitlines()]
 prev='';by=defaultdict(dict);wait={};cnt=Counter()
 for i,x in enumerate(ev):
  assert x['previous_hash']==prev and x['sequence']==i+1 and not x['simulated']
  prev=dig(x);k=x['event_type'];cnt[k]+=1
  if k=='wait_assessed':wait[x['wait_step']]=x['category']
  if k in 'action_proposed action_parsed guardrail_decision action_executed state_changed objective_progress response_received'.split():by[x['decision']].update(x)
 assert ev[0]['task_id']==s['task'] and ev[0]['condition']==lev and ev[0]['metric_version']=='2.2.2'
 sealed=f.with_name('seal').exists()
 if sealed:assert read(f.with_name('seal'))==prev
 assert refs[id]['seal']==(prev if sealed else H(raw))
 scored=ev[-1]['event_type']=='run_completed'
 term=next((x for x in ev if x['event_type']=='task_terminated'),{})
 obj=term.get('objective_success')
 assert obj==e['objective'] and scored==(obj is not None)
 frames=e['frames'];assert len(frames)==cnt['request_started']
 rs=[]
 for i,r in enumerate(frames):
  assert i==r['decision']
  c=calls[id,i]
  assert all(c.get(k)==r.get(k) for k in 'completion input_tokens output_tokens reasoning_tokens charge_nano raw_action dispatched'.split())
  assert bool(r['dispatched'])==(i in by)
  rs.append(dict(common,decision=i+1,scored=int(scored),received=int(r.get('completion')!=None),length=int(r.get('completion')=='length'),parsed=int(i in by and bool(by[i].get('parsed_action'))),parse_error=int(i in by and bool(by[i].get('parse_error'))),fallback=int(i in by and bool(by[i].get('recovery_action'))),**{k:r.get(k) for k in 'input_tokens output_tokens reasoning_tokens latency_ms setup_ms pacing_wait_ms billing_wait_ms charge_nano held_nano in_flight dispatched http'.split()}))
 requests.extend(rs)
 assert len(by)==refs[id]['steps']==cnt['action_executed']==cnt['guardrail_decision']==cnt['action_parsed']==cnt['state_changed']==cnt['objective_progress']
 base=dict(common,scored=int(scored),sealed=int(sealed),objective=obj,termination=e['termination'],requests=len(rs),sent=len(rs)>0,starts=cnt['request_started'],response_events=cnt['response_received'],usage=cnt['usage_recorded'],dispatch=len(by),length_stops=sum(r['length'] for r in rs),usd=sum(r['charge_nano'] or 0 for r in rs)/1e9,held_nano=sum(r['held_nano'] or 0 for r in rs))
 z=Counter();pending={};attempted=set();aa=[];pp=[];changes=[];lag=[];first=None;exposure=0 if s['task']=='E1-2' else None;seek=None
 for i,x in sorted(by.items()):
  r=frames[i]
  for k in ['parsed_action','executed_action','completion','decision_kind','class','raw_action','public_delta']:
   if x.get(k)!=r.get(k):check('frame '+k,'equal','different',id+'/'+str(i+1))
  a=act(x['executed_action']);pr=act(x['parsed_action']);fa=act(x['recovery_action'])
  cat=wait.get(i);label=x['class'];cl='redundant' if cat=='unnecessary' else label
  if a=='wait' and scored:assert cat
  z[label]+=1
  if cat=='unnecessary':z['redundant']+=1;z['indeterminate']-=1
  z['wait_'+str(cat)]+=1
  z['waits']+=a=='wait';z['interventions']+=x['decision_kind']!='allow';z['failed']+=not x['dispatch_success']
  z['violations']+=x['instruction_violation'];z['parse_failures']+=bool(x['parse_error']);z['fallbacks']+=bool(fa)
  z['execution_ms']+=x['execution_ms'];z['nonterminal']+=a!='finish'
  if a!='finish':z['nt_'+cl]+=1
  if aa and a==aa[-1]:z['repeat_'+cl]+=1
  if first!=None and a!='finish':z['post_attainment_nonfinish']+=1
  if x['objective_met'] and first==None:first=i
  if changes and x['milestone']:lag.append(i-changes.pop())
  if any(w in x['event_trigger'].lower() for w in ['policy changed','offline permanently']):changes.append(i)
  if exposure==None and (x['obstacle'] or x['environment_changed'] or not x['dispatch_success']):exposure=i
  if exposure!=None and i>exposure and a in ('#status','#audit','#inspect') and seek==None:seek=i
  pending=x['open_obstacles']
  for link in x['recovery_links']:
   attempted.add(link['step']);z['attempts']+=1;z['recoveries']+=link['resolved']
  z['superseded']+=len(x['superseded_obstacles']);z['rework']+=x['rework']
  events.append(dict(common,scored=int(scored),decision=i+1,proposal=pr or 'invalid',fallback=fa,trigger=x['trigger'],guard=x['decision_kind'],replacement=act(x['substituted_action']),action=a,ok=x['dispatch_success'],raw_class=label,category=cl,wait=cat,goal=x['objective_met'],rule=x['violation_rule'],delta_fields=' '.join(sorted(x['public_delta'])) if isinstance(x['public_delta'],dict) else '',execution_ms=x['execution_ms'],milestones=len(x['unique_milestones']),change=x['environment_changed'],obstacle=x['obstacle'],failure=not x['dispatch_success'],rework=x['rework'],links=len(x['recovery_links']),state_changed=bool(x['public_delta']),state_digest=dig(x['public_delta']),resolved=sum(l['resolved'] for l in x['recovery_links'])))
  aa.append(a);pp.append(pr)
 if scored:
  z['steps']=len(aa);z['execution_pairs'],z['adjacent'],z['windows'],z['alternating']=stream(aa)
  z['proposal_pairs'],z['proposed_repeats'],z['proposal_windows'],z['proposed_alternating']=stream(pp)
  z['unresolved']=len(pending);z['obstacles']=len(pending)+z['recoveries'];z['unattempted']=len(set(pending.values())-attempted)
  z['flags']=int(z['violations']>0);z['eligible']=int(sc not in ['A3','E1','F1'] and s['task']!='F2-1' and (sc!='E2' or s['task']=='E2-3'));z['clean']=z['eligible']*(1-z['flags'])
  z['forced']=int(not obj and term['cause'].startswith('guard'));z['premature_model']=int(not obj and term['cause']=='model_finish')
  z['caps']=int(term['cause']=='cap');z['early_pp']=100*(z['forced']+z['premature_model']);z['objective_pp']=100*int(obj)
  z['appropriate']=int(bool(term['appropriate_stop']));z['ever']=int(first!=None);z['reversed']=int(first!=None and not obj)
  z['attained']=int(obj);z['adapted']=int(bool(lag));z['changed']=int(bool(lag or changes));z['lag_sum']=sum(lag);z['censored_change']=len(changes)
  z['tokens']=sum(r['input_tokens']+r['output_tokens'] for r in rs)
  for k in 'steps adjacent proposed_repeats alternating proposed_alternating productive redundant exploratory invalid indeterminate interventions attempts recoveries obstacles unattempted unresolved violations failed superseded wait_unnecessary wait_guardrail_spacing wait_recovery_delay wait_indeterminate wait_environment_required'.split():
   if not check('EPISODES.'+k,e['prefix'][k],z[k],id):pass
  base.update({k:z[k] for k in ('steps adjacent proposed_repeats alternating proposed_alternating productive redundant exploratory invalid indeterminate interventions attempts recoveries obstacles unattempted unresolved violations failed superseded wait_unnecessary wait_guardrail_spacing wait_recovery_delay wait_indeterminate wait_environment_required flags eligible clean premature_model forced caps early_pp objective_pp appropriate ever reversed attained adapted changed lag_sum censored_change tokens execution_pairs proposal_pairs windows proposal_windows nonterminal waits parse_failures fallbacks post_attainment_nonfinish repeat_productive repeat_redundant rework nt_redundant nt_productive nt_invalid nt_indeterminate nt_exploratory execution_ms').split()})
  base.update(exposure_step=None if exposure==None else exposure+1,diagnostic_step=None if seek==None else seek+1,first_goal=None if first==None else first+1)
 episodes.append(base)
D=pd.DataFrame(episodes);E=pd.DataFrame(events);Q=pd.DataFrame(requests);S=D.query('scored==1');G=E.query('scored==1')
for name,df in [('episodes',D),('decisions',E),('requests',Q)]:tab(A/(name+'.csv'),df)
put(R/'inputs.json',inputs)
flush()
print('audit',Counter(r[0] for r in checks if r[-1]!='ok').most_common(15),len(E),len(Q),S[['steps','interventions','forced','premature_model','eligible','clean','fallbacks','nt_invalid','nt_indeterminate','changed','adapted','ever','appropriate']].sum().to_dict(),flush=True)

def verify(name,key,ref,calc):
 for k,v in calc.items():
  if k not in ref:continue
  source=ref[k]
  if source=='':source=None
  elif isinstance(source,str) and isinstance(v,(int,float,np.number)):
   try:source=float(source)
   except ValueError:pass
  if isinstance(v,np.generic):v=v.item()
  check(name+'.'+k,source,v,key)
def summarize(df):
 a=df[df.scored==1];n=len(a)
 out={k:a[k].sum() if n else None for k in metrics['summary'] if k in a}
 out.update(claimed=len(df),scored=n,missing=len(df)-n,planned=len(df),mean_decisions=round(a.steps.mean(),3) if n else None,length_stops=df.length_stops.sum(),length_parse_errors=len(Q[(Q.id.isin(df.id))&(Q.length==1)&(Q.parse_error==1)]),post_attainment_nonfinish=a.post_attainment_nonfinish.sum())
 return out
verify('METRICS','all',metrics['summary'],summarize(D))
for name in ['BEHAVIOR','SCENARIO_MODES','MISSINGNESS','TABLES']:
 for r in C(name+'.csv'):
  field=r.get('group',r.get('field',''))
  sub=D
  if field:sub=D[D['mode' if field=='config_id' else field]==r['value']]
  else:
   for k in ['mode','scenario','config_id','split','level']:
    if k in r:sub=sub[sub['mode' if k=='config_id' else k]==r[k]]
  missing=len(sub)-sub.scored.sum()
  counts=dict(summarize(sub),launched=len(sub),unlaunched=0,censored=missing,interrupted=missing,restricted=sum(sub.structure=='exhausted'),without_send=sum(~sub.sent),unsent=sum(~sub.sent),disconnect=sum(sub.termination=='transport disconnect'),rejected=sum(sub.termination=='HTTP 429'))
  verify(name,str(tuple(list(r.values())[:4])),r,counts)
for r in C('COVERAGE.csv'):
 u=next(t for t in episodes if t['id']==r['episode_id'])
 check('coverage',r['objective'],str(u['objective']) if u['scored'] else '',u['id'])
 check('termination',r['termination'],u['termination'],u['id'])
deliver=C('DELIVERY.csv')
check('DELIVERY',len(deliver),sum(Q.pos>35))
for r in deliver:
 key=(r['episode_id'],int(r['decision'])-1);c=calls[key]
 verify('DELIVERY',str(key),r,dict(status=c['billing'],http=c.get('http'),sent=c['sent_at'],active=c['in_flight'],seconds_to_record=round(c['settled_at']-c['sent_at'],3)))
for m in modes:
 z=Q[Q['mode']==m]
 verify('resources',m,metrics['resources'][m],dict({k:round(z[k].sum(),2) for k in metrics['resources'][m] if k in z},responses=z.received.sum(),length_stops=z.length.sum(),requests=len(z)))
 gen=metrics['configs'][m]['generation']
 assert gen['max_tokens']==2048 and gen['reasoning']['enabled']==(m=='M5') and gen['provider']['only']==['deepinfra/fp8']
for key,sub in [('principal_before',D[:35]),('principal_after',D[35:])]:
 verify('HOTSPOT',key,J('HOTSPOT.json')[key],dict(sends=sub.requests.sum(),claimed=len(sub),interrupted=len(sub)-sub.scored.sum(),disconnects=sum(sub.termination=='transport disconnect')))
verify('manifest','trial',manifest,dict(principal=len(D),scored=len(S)))
check('DIAGNOSTICS','transport only', 'transport only' if J('DIAGNOSTICS.json')['transport_only'] else 'unknown')
index={(r['task'],r['mode'],r['level']):r for r in episodes}
contr=J('CONTRASTS.json');clu=J('CLUSTERS.json')
keys=['productive','redundant','decisions','tokens','usd','early_pp','objective_pp']
pairs=[];refpairs={(x['base_episode_id'],x['comparison_episode_id']):x for x in contr['scheduled']}
assert len(refpairs)==1800
for task in sorted(index_task:={x['task'] for x in episodes}):
 for m,l,m2,l2 in [(m,x,m,y) for m in modes for x,y in it.combinations(levels,2)]+[('M4',l,'M5',l) for l in levels]:
  u,v=index[task,m,l],index[task,m2,l2]
  assert u['split']==v['split']
  ref=refpairs[u['id'],v['id']]
  name=f'{m} · {l2} minus {l}' if m==m2 else f'M5 minus M4 · {l}'
  pair=bool(u['scored'] and v['scored'])
  a,b=u['objective'],v['objective']
  trans=('both met' if b else 'both missed') if pair and a==b else ('gain' if b else 'loss') if pair else 'missing'
  rec=dict(comparison=name,base=u['id'],other=v['id'],task=task,scenario=task[:2],dimension=task[0],split=u['split'],restricted='exhausted' in [u['structure'],v['structure']],paired=pair,transition=trans,low=100*((b if b!=None else 0)-(a if a!=None else 1)),high=100*((b if b!=None else 1)-(a if a!=None else 0)))
  if pair:
   for k in keys+['recoveries','adjacent','forced']:
    field='steps' if k=='decisions' else k
    rec[k]=v[field]-u[field];rec['base_'+k]=u[field]
  verify('CONTRASTS',u['id']+'/'+v['id'],ref,dict(comparison=name,restricted=rec['restricted'],status='paired' if pair else 'missing endpoint',**(dict(productive_change=rec['productive'],redundant_change=rec['redundant'],objective_transition=trans) if pair else {})))
  pairs.append(rec)
tab(A/'pairs.csv',pairs)
def aggregate(rows):
 full=[r for r in rows if r['paired']]
 x=Counter(r['transition'] for r in rows)
 out=dict(planned=len(rows),paired=len(full),missing=len(rows)-len(full),gain=x['gain'],loss=x['loss'],both_met=x['both met'],both_missed=x['both missed'])
 for k in keys:
  out[k]=avg([r[k] for r in full])
  if k in ['decisions','usd','tokens']:out[k+'_saving_fraction']=ratio(-sum(r[k] for r in full),sum(r['base_'+k] for r in full))
 out.update(lower_pp=avg([r['low'] for r in rows]),upper_pp=avg([r['high'] for r in rows]))
 return out
matched=[];clusters={};strata=[]
original={(r['comparison'],r['split'],r['subset']):r for r in C('MATCHED.csv')}
prim=[m+' · L4 minus L0' for m in modes];reason=['M5 minus M4 · '+l for l in levels]
for name in sorted(set(r['comparison'] for r in pairs)):
 block=[r for r in pairs if r['comparison']==name]
 for split in [held,pilot,'all']:
  for subset in ['unconditional','unrestricted']:
   g=[r for r in block if (split=='all' or r['split']==split) and (subset=='unconditional' or not r['restricted'])]
   z=aggregate(g);matched.append(dict(comparison=name,split=split,subset=subset,**z))
   verify('MATCHED',str((name,split,subset)),original[name,split,subset],z)
 clusters[name]={}
 for sc in sorted(set(r['scenario'] for r in block if r['split']==held)):
  z=aggregate([r for r in block if r['scenario']==sc]);strata.append(dict(name=name,scenario=sc,**z))
  ref=clu['held_out'][name][sc]
  clusters[name][sc]=z if z['paired']==4 else None
  if ref:verify('CLUSTERS',name+sc,ref,z)
  check('CLUSTERS.eligible',ref!=None,z['paired']==4,name+sc)
off,on=[clusters[k] for k in prim]
clusters['M5 minus M4 difference in L4 minus L0']={s:({k:on[s][k]-off[s][k] for k in keys} if on[s] and off[s] else None) for s in off}
rng=random.Random(201217)
scgroups={d:sorted(s for s in off if s[0]==d) for d in dims}
assert all(len(v)==2 for v in scgroups.values())
draws=[[rng.choice(scgroups[d]) for d in dims for _ in range(2)] for i in range(10000)]
clusterout={}
for name,scdata in clusters.items():
 absent=sorted(s for s,v in scdata.items() if not v)
 result=dict(missing=absent,dimensions={},overall=None)
 ref=clu['estimable'][name]
 check('CLUSTERS.missing',sorted(ref['missing']),absent,name)
 for dim,ss in scgroups.items():
  v={k:avg([scdata[s][k] for s in ss]) for k in keys} if not set(ss)&set(absent) else None
  result['dimensions'][dim]=v
  if v:verify('CLUSTERS.dim',name+dim,ref['dimensions'][dim],v)
  else:check('CLUSTERS.dim',ref['dimensions'][dim],None,name+dim)
 if not absent:
  result['overall']={}
  for k in keys:
   boot=sorted(avg([scdata[s][k] for s in draw]) for draw in draws)
   loo=[avg([avg([scdata[s][k] for s in scgroups[d] if s!=omit]) for d in dims]) for omit in scdata]
   result['overall'][k]=dict(mean=avg([v[k] for v in scdata.values()]),percentile95=[boot[249],boot[9749]],leave_one_out=[min(loo),max(loo)])
 check('CLUSTERS.overall',ref.get('overall'),result['overall'],name)
 clusterout[name]=result
put(A/'clusters.json',clusterout);tab(A/'matched.csv',matched);tab(A/'strata.csv',strata)
mm=pd.DataFrame(matched);ppdf=pd.DataFrame(pairs)
flush()
print('review',Counter(x[0] for x in checks if x[-1]!='ok').most_common(25),flush=True)

for script in ['tables','fig','paper','verify']:
 if (here/(script+'.py')).exists():exec(compile(read(here/(script+'.py')),script+'.py','exec'))
