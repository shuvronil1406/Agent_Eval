"""Deterministic metadata only. No execution endpoint, account access or private task loading."""
from pathlib import Path
from collections import Counter
import json,sys,random,hashlib,csv,math
from decimal import Decimal
D=Path(__file__).resolve().parent
W=D.parent;B=W/'Benchmark_V2';S=W/'Stage6B22';T=W/'TokenBudgetV1'
sys.path.insert(0,str(S))
from engine import resolve,prepare,estimate,verify
from transport import SYSTEM
def read(p):return json.loads(Path(p).read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def packed(x):return json.dumps(x,separators=(',',':'),sort_keys=True,allow_nan=False).encode()
def digest(x):return hashlib.sha256(packed(x)).hexdigest()
def save(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n',encoding='utf8')
def table(p,rows):
 with Path(p).open('w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def need(x,msg):
 if not x:raise ValueError(msg)
def inventory(folder,names):return {n:sha(folder/n) for n in names}
def plan():
 frozen=B/'BENCHMARK_FREEZE_MANIFEST.json';f=read(frozen)
 bind=read(W/'Stage7A/PILOT_MANIFEST.json')['bindings']
 need(sha(frozen)==bind['freeze']=='18af777301ba4c9b9075a60c20054de3ce6cb0483af8cb4e6c8bbb80e3f8216b','freeze')
 for name,h in f['production_sources'].items():need(sha((B/'spec' if name in ('tasks.json','contracts.json') else B)/name)==h,name)
 for name,h in f['guard_dependencies'].items():need(sha(W/name)==h,name)
 for name,h in f['evidence_sha256'].items():
  if name.endswith(('.md','SCIENTIFIC_ACCEPTANCE_MATRIX.csv')):need(sha(B/name)==h,name)
 need(bind['prompt']==hashlib.sha256(SYSTEM.encode()).hexdigest(),'instructions')
 reg=read(S/'MOE_MODEL_REGISTRY.json');pub=read(D/'PUBLIC_ROUTES.json');snap=read(S/'snapshot.json')
 settings=read(T/'principal-generation.v1.json');cap=settings['selected_max_tokens']
 need(cap==2048 and sha(T/'PLAN.json')==settings['selection']['context_plan_sha256'],'allowance')
 evidence=read(T/'MEASUREMENTS.json')[24:]
 contexts=read(T/'PLAN.json')['contexts']
 pilot=read(W/'PilotResume211/REPLAY_INDEX.json')
 need(len(evidence)==len(contexts)==12,'context count')
 prior=read(W/'TokenBudgetContinuation/PLAN.json')
 configs={};screen=[];prices={};source=[]
 for c in reg['configs']:
  mid=c['model'];cid=c['id'];m,old,args=resolve(reg,c);verify(m)
  a=pub['models'][mid];cat=a['catalog'];route,=a['routes'];arch=a['architecture']
  experts=next(arch[k] for k in ['num_local_experts','num_experts','n_routed_experts'] if k in arch)
  k=arch.get('num_experts_per_tok',arch.get('top_k_experts'))
  need(cat['id']==a['endpoint_id']==mid==route['model_id'] and cat['canonical_slug']==snap[mid]['catalog']['canonical_slug'],cid+' identity')
  need(a['card']==cat['hugging_face_id']==m['sources'][0].split('.co/')[1] and a['license'].lower()==m['license'].lower() and a['revision'],cid+' publisher')
  need(m['architecture']=='MoE' and (experts,k)==(m['routed_experts'],m['top_k']),cid+' architecture')
  need(route['tag']==c['route'] and route['quantization']==c['quantization'] and route['status']==0 and route['service_tier'] in (None,'standard','default') and route['max_completion_tokens']>=cap,cid+' route')
  need(cat['reasoning']==m['reasoning'] and old['pricing']==route['pricing'] and set(['temperature','top_p','max_tokens',*args])<=set(route['supported_parameters']),cid+' capabilities')
  rates=route['pricing']
  prices[cid]=[math.ceil(Decimal(rates[n])*10**9) for n in ('prompt','completion')]
  for j,(cx,proof) in enumerate(zip(contexts,evidence)):
   p=cx['pilot'];i=cx['decision'];fr=pilot[p-1]['frames'][i]
   obs={key:fr[key] for key in ('goal','visible_state','feedback','available_elements','history')}
   b=prepare(reg,c,obs);b['provider']['quantizations']=[c['quantization']];b.update(max_tokens=cap,service_tier='default')
   need(b['reasoning']==args['reasoning'] if args else 'reasoning' not in b,'native distinction')
   need(b['provider']['allow_fallbacks']==False and b['provider']['only']==[c['route']],'route pin')
   gen={k:v for k,v in b.items() if k!='messages'}
   if not j:
    configs[cid]=dict(model=mid,mode=c['mode'],canonical=cat['canonical_slug'],route=c['route'],quantization=c['quantization'],license=m['license'],architecture='MoE',experts=experts,top_k=k,publisher_revision=a['revision'],registry_hash=c['hash'],generation=gen,pricing=rates,public_match=True,effective_mode=None,native_usage_verified=None,eligible=False)
    configs[cid]['hash']=digest(configs[cid])
    source.append(dict(config_id=cid,model=mid,mode=c['mode'],license=m['license'],experts=experts,top_k=k,route=c['route'],quantization=c['quantization'],input_per_million=prices[cid][0]/1000,output_per_million=prices[cid][1]/1000,public='matched',effective='pending',usage='pending',card=m['sources'][0],endpoint=m['sources'][2]))
   need(gen==configs[cid]['generation'],'settings drift')
   raw=packed(b);h=hashlib.sha256(raw).hexdigest()
   reuse=cid==cx['mode']
   if reuse:need(h==prior['targets'][j][0] and proof['pilot']==p and proof['decision']==i and proof['cap']==cap and proof['visible'] and proof['executable'] and not proof['length'],'reuse')
   n=estimate(b,route)['input'];a0,o=prices[cid];cache=rates.get('input_cache_read')
   conditional=n*(a0+math.ceil(Decimal(cache or '0')*10**9))+cap*o
   screen.append(dict(config_id=cid,repetition=1,episode_id=f'compat-{cid}-{j+1:02}',source_pilot=p,decision=i,request_sha256=h,context_sha256=digest(b['messages']),input_bound=n,conditional_nano=conditional,cache_quote=cache or 'unknown',evidence='reuse for action screen' if reuse else 'pending',authorized=False))
 need(len(set(x['context_sha256'] for x in screen))==12 and len(configs)==8,'fixed contexts')
 tasks=sorted(f['default_task_hashes']);scenes=sorted(set(x[:2] for x in tasks))
 exposed=set('A3 B1 C1 D2 E2 F1'.split())
 qa={r['task']:{l:r[l] for l in ['L0','L1','L2','L3','L4']} for r in csv.DictReader((B/'qa5b/resolution/SCIENTIFIC_ACCEPTANCE_MATRIX.csv').open(encoding='utf-8-sig'))}
 trial=1;rng=random.Random(20261217+trial);levels=['L0','L1','L2','L3','L4'];rng.shuffle(levels)
 dims={d:[s for s in scenes if s[0]==d] for d in 'ABCDEF'}
 for v in dims.values():rng.shuffle(v)
 rows=[];block=0
 while any(dims.values()):
  for d in rng.sample(list(dims),6):
   if not dims[d]:continue
   sc=dims[d].pop();variants=[t for t in tasks if t.startswith(sc)];rng.shuffle(variants)
   for task in variants:
    for cid in rng.sample(list(configs),len(configs)):
     c=configs[cid]
     for level in levels[block:]+levels[:block]:
      rows.append(dict(order=len(rows)+1,episode_id=f'P{trial}-{task}-{cid}-{level}',config_id=cid,repetition=trial,task=task,scenario=sc,dimension=d,variant=int(task[-1]),level=level,seed=200+scenes.index(sc),split='pilot-exposed' if sc in exposed else 'held-out',structure=qa[task][level],realization=f['default_task_hashes'][task],config_hash=c['hash'],launch_eligible=False))
    block=(block+1)%5
 need(len(set(x['episode_id'] for x in rows))==len(rows)==2880 and sum(x['split']=='held-out' for x in rows)==1920,'allocation')
 need(all(len({(r['task'],r['config_id']) for r in rows[j:j+5]})==1 and len({r['level'] for r in rows[j:j+5]})==5 for j in range(0,len(rows),5)),'block')
 table(D/'SCHEDULE.csv',rows);table(D/'COMPATIBILITY.csv',screen);table(D/'ROUTES.csv',source)
 save(D/'CONFIGURATIONS.json',configs)
 costs=[]
 for label,dec,inp,on,off in [('pilot-scale',6,560,425,16),('planning',6,2000,425,16),('long',10,6000,1024,64),('stress illustration',12,16000,2048,2048)]:
  total=sum(360*dec*(i*inp+o*(on if configs[c]['mode'] in ('low','on') else off)) for c,(i,o) in prices.items())
  costs.append(dict(case=label,episodes=2880,requests=dec*2880,input_each=inp,combined_low_on=on,combined_off_native=off,conditional_usd=total/1e9,pace_hours=round((dec*2880-1)/120,2),hours_at_35s=round(dec*2880*35/3600,2)))
 table(D/'COSTS.csv',costs)
 pending=[r for r in screen if r['evidence']=='pending']
 need(len(pending)==84,'reuse')
 print(costs,sum(r['conditional_nano'] for r in pending)/1e9,max(r['conditional_nano'] for r in pending)/1e9,Counter(x['structure'] for x in rows))
 save(D/'PLAN.json',dict(version=1,state='sealed offline candidate only',live_enabled=False,authorized_usd=0,approved_repetitions=None,proposed_initial_trials=1,additional_repetitions=0,seed=20261218,episodes=2880,held_out=1920,compatibility_pending=84,compatibility_price_scenario_nano=sum(r['conditional_nano'] for r in pending),protocol={k:v for k,v in bind.items() if k!='pricing'},public_checked_utc=pub['utc'],inputs={str(p.relative_to(W)):sha(p) for p in [frozen,S/'MOE_MODEL_REGISTRY.json',T/'PLAN.json',T/'MEASUREMENTS.json',T/'principal-generation.v1.json',B/'qa5b/METRIC_DEFINITIONS_FROZEN.md',B/'qa5b/resolution/METRIC_DEFINITIONS_FROZEN.md',B/'qa5b/resolution/EXPERIMENTAL_PROTOCOL.md',B/'spec/SCORING_SPECIFICATION.md',B/'spec/EXPERIMENTAL_PROTOCOL.md']},files=inventory(D,['CONFIGURATIONS.json','COMPATIBILITY.csv','SCHEDULE.csv','ROUTES.csv','PUBLIC_ROUTES.json','COSTS.csv','METHODS.md','plan.py'])))
if __name__=='__main__':plan()
