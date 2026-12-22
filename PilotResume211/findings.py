from analysis_block import *
NAMES=dict(C1="Sequence retention",A3="Spatial problem solving",F1="Productive repetition",B1="Workflow completion",D2="Missing information",E2="Temporary failures")
def group(data):
    complete=[r for r in data if r['status']=='complete']
    def total(k):return sum(r.get(k) or 0 for r in complete)
    return dict(scheduled=len(data),attempted=sum(r['status']!='unlaunched' for r in data),scored=len(complete),met=total('objective_success'),forced=sum(r['cause'].startswith('guard') for r in complete),cap=sum(r['cause']=='cap' for r in complete),no_obstacle=sum(not r['opportunities'] for r in complete),**{k:total(k) for k in 'productive redundant steps rework interventions premature attempts recoveries unresolved invalid truncated empty'.split()})
def facts(data,pairs):
    summary=[]
    for scenario,name in NAMES.items():
        g=[r for r in data if r['scenario']==scenario]
        summary.append(dict(scenario=scenario,name=name,all=group(g),modes={mode:group([r for r in g if r['config']==mode]) for mode in ['M4','M5']},variants={task:group([r for r in g if r['task']==task]) for task in dict.fromkeys(r['task'] for r in g)}))
    save('DIMENSIONS.json',summary)
    observations=[]
    for r in data:
        for i,f in enumerate(r['frames']):
            if f.get('decision_kind') is None:continue
            a=f.get('executed_action') or {}
            target=a.get('target')
            observations.append(dict(position=r['position'],task=r['task'],step=i+1,prior=f['visible_state'],proposal=f.get('raw_action'),parse_error=f.get('parse_error'),trigger=f.get('trigger'),controller=f['decision_kind'],executed=a,classification=f.get('class'),after=(f.get('public_delta') or {}).get('visible_state'),feedback=(f.get('public_delta') or {}).get('feedback'),pulse=target=='#pulse',repeat=bool(i and target and target==(r['frames'][i-1].get('executed_action') or {}).get('target'))))
    save('OPERATIONS.json',observations)
    aggregate=[]
    for feasible in [False,True]:
        for sc in ['all',*NAMES]:
            for contrast in dict.fromkeys(p['contrast'] for p in pairs):
                subset=[p for p in pairs if p['contrast']==contrast and (sc=='all' or p['task'].startswith(sc)) and (not feasible or p['feasible'])]
                ok=[p for p in subset if p['paired']]
                if not subset:continue
                sums={}
                for k in subset[0]['delta']:
                    vals=[p['delta'][k] for p in ok if p['delta'][k]!=None]
                    sums[k]=dict(n=len(vals),sum=sum(vals) if vals else None)
                aggregate.append(dict(scenario=sc,feasible_only=feasible,contrast=contrast,n=len(ok),missing=len(subset)-len(ok),transitions=Counter(p['transition'] for p in ok),deltas=sums))
    save('PAIRED_SUMMARY.json',aggregate)
    return summary,aggregate
def findings(data,pairs):
    summary,agg=facts(data,pairs)
    g=group(data)
    lines=['# Guardrails in action','', (ROOT/'OBSERVATIONS.md').read_text(encoding='utf-8-sig').strip(),'','## Scheduled coverage and unconditional observations','',
        f"{g['attempted']} attempted of 240 scheduled. {g['scored']} independently scored. All operation totals below use scored episodes. Prefixes are available separately. No imputation.",'',
        '|Scenario|Attempted|Scored|Met|Productive|Redundant|Rework|Interventions|Forced ends|Cap|Premature|No obstacle|Recovery attempts|Resolved|Unresolved|',
        '|---|'+'---:|'*14]
    for s in summary:
        r=s['all']
        lines.append('|'+s['scenario']+' '+s['name']+'|'+'|'.join(str(r[k]) if r['scored'] or k in ['attempted','scored'] else '—' for k in 'attempted scored met productive redundant rework interventions forced cap premature no_obstacle attempts recoveries unresolved'.split())+'|')
    lines+=["","## Matched outcomes by scenario","","Gains and losses refer to the second condition. Ties include both met and both missed. Missing includes unlaunched and interrupted endpoints.","","|Scenario|Change|Gain|Loss|Tie|Missing|","|---|---|---:|---:|---:|---:|"]
    for sc in NAMES:
        for label in ["L4 minus L0","M5 minus M4"]:
            cells=[x for x in agg if not x["feasible_only"] and x["scenario"]==sc and x["contrast"].startswith(label)]
            gains=sum(v for x in cells for k,v in x["transitions"].items() if k.startswith("miss") and k.endswith("met"))
            losses=sum(v for x in cells for k,v in x["transitions"].items() if k.startswith("met") and k.endswith("miss"))
            ties=sum(x["n"] for x in cells)-gains-losses
            missing=sum(x["missing"] for x in cells)
            lines.append(f"|{sc}|{label}|{gains}|{losses}|{ties}|{missing}|")
    for flag in (False,True):
        lines+=['','## '+('Pairs without structurally restricted cells' if flag else 'Matched outcomes including structural restrictions'),'','Signed totals over scored pairs. Changes are second minus first. Each column uses the listed paired denominator.','',
        '|Contrast|Pairs|Missing|Miss to met|Met to miss|Both met|Both missed|Steps|Productive|Redundant|Rework|Interventions|Premature|','|---|'+'---:|'*12]
        for a in agg:
            if a['scenario']!='all' or a['feasible_only']!=flag:continue
            lines.append('|'+a['contrast']+'|'+ '|'.join(str(v) for v in [a['n'],a['missing'],*[a['transitions'][k] for k in ['miss → met','met → miss','met → met','miss → miss']],*[a['deltas'][k]['sum'] for k in 'steps productive redundant rework interventions premature'.split()]])+'|')
    lines+=['','## Interpretation and limits','',
    'The frozen QA search exhausted A3-2, A3-4, F1-4, B1-4, B1-3 and E2-4 at L3 and L4. The second table excludes any pair touching an exhausted cell. Each mode uses the same model and fixed settings except the registered thinking mapping. F1-1 had earlier integration exposure. Pilot contexts start fresh. Comparisons are descriptive for one trial, one model and one scenario per dimension. Fixed order, incomplete coverage and historical interruptions limit interpretation.',
    '', 'An empty response can produce a parser recovery wait. A controller can then modify that recovery or force termination. Neither is a voluntary wait or finish. Fewer steps in a failed episode do not establish efficiency. A reasoning token count measures output allocation and cannot establish cognitive improvement. A zero recovery count without an obstacle supplies no evidence of unsuccessful recovery.',
    '', 'Positions 13, 17 and 121 have censored prefixes with settled charges. Position 25 is an unsealed interruption. Positions 128 and 144 are censored prefixes with unresolved billing. Position 148 was censored by an operator stop. Position 163 was censored before the eighth grant when supervision failed. Position 196 ended after Registry, before the second grant. Position 210 ended after four settled decisions when metadata readiness failed. The schedule, missing endpoints and exact order are in the replay index. No favorable condition selection or principal lineup decision follows from these observations.']
    notes='\n'.join(lines)+'\n'
    (ROOT/'FINDINGS.md').write_bytes(notes.encode())
    return notes
