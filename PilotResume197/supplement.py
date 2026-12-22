from analysis_block import *
def spatial():
    evidence=[]
    with closing(getdb()) as db:
        for r in db.execute("select record from attempts73 where position between 41 and 80 order by slot"):
            x=json.loads(r[0])
            if x['cid']!='M5':continue
            proof=json.loads(db.execute("select proof from outcomes73 where h=? and kind='verified'",(x['generation_hash'],)).fetchone()[0])
            u=proof['usage']
            check(x['completion']=='length' and x['raw_action']=='' and u['reasoning']==u['completion']==x['reasoning_tokens']==x['output_tokens']==256,"budget evidence")
            evidence.append(dict(position=x['position'],decision=x['decision'],finish=x['completion'],visible_characters=len(x['raw_action']),native=u))
    check(len(evidence)==176,"spatial")
    save('A3_BUDGET_RECHECK.json',evidence)
def analyze(data):
    spatial()
    required=['art rights','art rights copy review','art rights copy review price','art rights copy review price seal archive']
    out=[]
    for r in data:
        sc=r['scenario']
        if sc not in ['F1','B1','D2','E2'] or r['status']=='unlaunched':continue
        action=[]
        flags=set()
        sources={}
        for j,f in enumerate(r['frames'],1):
            a=f.get('executed_action') or {}
            k=(a.get('target') or a.get('action') or '').lstrip('#')
            delta=f.get('public_delta') or {}
            fb=delta.get('feedback','')
            if sc=='B1' and k in required[r['variant']-1].split() and f.get('dispatch_success'):flags.add(k)
            if sc=='D2' and k in ('registry','panel'):sources[k]=fb
            action.append(dict(step=j,proposal=f.get('raw_action',f.get('withheld')),trigger=f.get('trigger'),executed=k or None,feedback=fb,progress=f.get('current_progress'),before=f['visible_state'],after=delta.get('visible_state'),evidence=sources.copy() if sc=='D2' else None,classification=f.get('class'),rework=f.get('rework')))
        out.append(dict(position=r['position'],task=r['task'],status=r['status'],actions=action,missing_checks=sorted(set(required[r['variant']-1].split())-flags) if sc=='B1' else None,interventions=r.get('interventions'),cause=r.get('cause'),objective=r['objective_success']))
    save('SCENARIO_PATHS.json',out)
    groups=[]
    for task in dict.fromkeys(r['task'] for r in data):
        for c in ['M4','M5']:
            rows=[r for r in data if r['task']==task and r['config']==c and r['status']!='unlaunched']
            lat=sorted(f['inference_ms'] for r in rows for f in r['frames'] if f.get('inference_ms')!=None)
            groups.append(dict(task=task,mode=c,attempted=len(rows),scored=sum(r['status']=='complete' for r in rows),n_latency=len(lat),median_ms=statistics.median(lat) if lat else None,p95_ms=lat[math.ceil(.95*len(lat))-1] if lat else None,**{k:sum(r[k] for r in rows) if rows and all(r.get(k)!=None for r in rows) else None for k in 'posted_nano admitted_nano requests parsed truncated empty refusals input_tokens output_tokens reasoning_tokens reasoning_available'.split()}))
    save('RESOURCES.json',groups)
if __name__=='__main__':spatial()
