import random
def measures(e):
    p=e['prefix']
    return dict(productive=p['productive'],redundant=p['redundant'],decisions=p['steps'],tokens=p['input_tokens']+p['output_tokens'],usd=sum(f['charge_nano'] for f in e['frames'])/1e9,early_pp=100*int(bool(p['premature'])),objective_pp=100*int(e['objective']))
def avg(a):return sum(a)/len(a) if a else None
def group_summary(group):
    a=[r for r in group if r['status']=='paired']
    counts=Counter(r['objective_transition'] for r in a)
    z=dict(planned=len(group),paired=len(a),missing=len(group)-len(a),gain=counts['gain'],loss=counts['loss'],both_met=counts['both met'],both_missed=counts['both missed'])
    endpoints=lambda col:[measures(complete[r[col+'_episode_id']]) for r in a]
    basevals,compvals=endpoints('base'),endpoints('comparison')
    for k in keys:
        z[k]=avg([b[k]-c[k] for b,c in zip(compvals,basevals)])
        if k in ['usd','tokens','decisions']:
            total=sum(c[k] for c in basevals)
            z[k+'_saving_fraction']=1-sum(b[k] for b in compvals)/total if total else None
    for lo in [0,1]:
        bounds=[]
        for r in group:
            b=by[r['comparison_episode_id']]['objective']
            c=by[r['base_episode_id']]['objective']
            bounds.append(100*((lo if b is None else b)-(1-lo if c is None else c)))
        z['upper_pp' if lo else 'lower_pp']=avg(bounds)
    return z
keys=list(measures(next(iter(complete.values()))))
groups=[];cluster={};scenario_values={}
for name in sorted(set(r['comparison'] for r in pairs['scheduled'])):
    section=[r for r in pairs['scheduled'] if r['comparison']==name]
    for split in ['held-out','pilot-exposed','all']:
        block=[r for r in section if split=='all' or r['split']==split]
        for subset in ['unconditional','unrestricted']:
            g=[r for r in block if subset=='unconditional' or not r['restricted']]
            groups.append(dict(comparison=name,split=split,subset=subset,**group_summary(g)))
    scenarios={}
    for sc in sorted(set(r['scenario'] for r in section if r['split']=='held-out')):
        g=[r for r in section if r['scenario']==sc]
        z=group_summary(g)
        scenarios[sc]=z if z['paired']==4 else None
    scenario_values[name]=scenarios
table('MATCHED.csv',groups)
dims='ABCDEF'
scs={d:sorted(s for s in next(iter(scenario_values.values())) if s.startswith(d)) for d in dims}
assert all(len(v)==2 for v in scs.values())
rng=random.Random(201217)
draws=[[rng.choice(scs[d]) for d in dims for _ in range(2)] for _ in range(10000)]
def summarize_clusters(name,scenarios):
    missing=[s for s,v in scenarios.items() if v is None]
    result=dict(missing=missing,dimensions={})
    for d,ss in scs.items():
        result['dimensions'][d]={k:avg([scenarios[s][k] for s in ss]) for k in keys} if not set(ss).intersection(missing) else None
    if not missing:
        outk={}
        for k in keys:
            vals={s:v[k] for s,v in scenarios.items()}
            boot=sorted(sum(vals[s] for s in draw)/12 for draw in draws)
            loo=[sum(avg([vals[s] for s in scs[d] if s!=omit]) for d in dims)/6 for omit in vals]
            outk[k]=dict(mean=avg(list(vals.values())),percentile95=[boot[249],boot[9749]],leave_one_out=[min(loo),max(loo)])
        result['overall']=outk
    cluster[name]=result
for name,scenarios in scenario_values.items():summarize_clusters(name,scenarios)
primary={r['base_config']:r['comparison'] for r in pairs['scheduled'] if r['base_level']=='L0' and r['comparison_level']=='L4'}
if set(primary)=={'M4','M5'}:
    off,on=[scenario_values[primary[k]] for k in ('M4','M5')]
    summarize_clusters('M5 minus M4 difference in L4 minus L0',{s:{k:on[s][k]-off[s][k] for k in keys} if on[s] and off[s] else None for s in off})
put(out/'CLUSTERS.json',dict(held_out=scenario_values,estimable=cluster,seed=201217,draws=10000))
modes=[]
for sc in sorted({e['scenario'] for e in episodes}):
 for mode in ['M4','M5']:
    es=[e for e in episodes if e['scenario']==sc and e['config_id']==mode]
    stops=[f for e in es for f in e['frames'] if f.get('completion')=='length']
    extra=sum(sum(1 for f in e['frames'] if f['decision']>e['prefix']['first_met_step'] and (f.get('executed_action') or {}).get('action')!='finish') for e in es if e['objective'] is not None and e['prefix'].get('first_met_step')!=None)
    modes.append(dict(scenario=sc,mode=mode,length_stops=len(stops),length_parse_errors=sum(bool(f.get('parse_error')) for f in stops),post_attainment_nonfinish=extra,**stats(es)))
table('SCENARIO_MODES.csv',modes)
note="""P1-A3-3-M5-L1 dispatched E and S, then ten length stops produced ten invalid responses. The runner dispatched fallback waits on all ten. Counting those waits as deliberate model choices would misrepresent the trace.

P1-F1-3-M5-L0 made three productive pulses and finished. In the matched L3 trace the controller inserted two waits between the three productive pulses. P1-E2-4-M5-L1 reached the objective on its fourth save after two intervening waits. Only the last save was classified productive. The trace does not isolate the effect of waiting.

P1-D2-1-M4-L1 repeated Registry redundantly, checked Panel and reached the objective on Ship. It tried Ship again before finishing. In contrast, P1-C2-2-M4-L0 spent all twelve decisions waiting without attainment."""
msg=note+chr(10)*2+msg
msg+=f"""

Across scored episodes, {sum(r['post_attainment_nonfinish'] for r in modes)} non-finish actions followed first attainment. Among all received responses, {sum(r['length_stops'] for r in modes)} hit the ceiling and {sum(r['length_parse_errors'] for r in modes)} of these failed parsing. The fixed 2,048-token ceiling constrains interpretation of reasoning-mode differences. A single model, one repetition, a fixed order, route-specific latency and uneven missingness limit generalization. Timing and network changes may coincide with scenario changes."""
methods="""Trial 1 used the frozen Qwen schedule. MATCHED.csv gives available-pair differences and worst-case objective bounds in percentage points using known endpoints. Savings fractions use matched base totals. The held-out unconditional L4 minus L0 comparison is primary. Restricted cells remain in it. CLUSTERS.json requires all four variants per scenario and both scenarios per held-out dimension. Incomplete strata remain unavailable. Complete estimates weight dimensions equally and use synchronized within-dimension scenario resampling with seed 201217, 10,000 draws, percentile intervals and dimension-balanced leave-one-out ranges. Exchangeability was not assumed. No significance tests or rankings. SCENARIO_MODES.csv counts length stops on all received responses and behavior on scored episodes. Unsealed interruptions at 304, 305, 367 and 369 have prefix hashes only. The archived pre-execution plan below describes the original proposal."""
for mode,name in primary.items():
 v=cluster[name]
 msg+=f" Held-out {mode} L4 minus L0 has {12-len(v['missing'])} of 12 complete scenario clusters."
 if v['missing']:msg+=' The full clustered contrast is unavailable.'
write(out/'METHODS.md','# Executed Qwen analysis\n\n'+methods+'\n\n'+ops+'\n\n## Archived proposal\n\n'+get(base/'METHODS.md'))

for row in groups:
    if row['comparison'] in primary.values() and row['split']=='held-out' and row['subset']=='unconditional':
        msg+=chr(10)*2+f"{row['comparison']} on held-out tasks averaged {row['decisions']:+.2f} decisions, {row['productive']:+.2f} productive and {row['redundant']:+.2f} redundant operations per available pair. Objective transitions included {row['gain']} gains, {row['loss']} losses and {row['both_met']+row['both_missed']} ties, with {row['missing']} missing pairs."
