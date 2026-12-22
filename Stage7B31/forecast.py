from control import *
from statistics import median
def forecast():
    hist=json.loads((A/"HISTORICAL_FIXTURES.json").read_bytes())['by_task']
    old=json.loads((B3/'REPLAY_INDEX.json').read_bytes())[:121]
    out=[]
    for sc in ('C1','A3','F1','B1'):
        obs=[x for x in old if x['scenario']==sc]
        n=sum(x['requests'] for x in obs)
        unit_cost=sum(x['admitted_nano'] for x in obs)/n
        factor=n/sum(median(hist[x['task']]) for x in obs)
        cum=539402660
        for i in [122,*range(131,241,10)]:
            c=CELLS[i-122]
            count=9 if i==122 else 10
            size=median(hist[c['task']])
            calls=min(12*count,math.ceil(count*size*factor))
            estimate=math.ceil(calls*unit_cost)
            cum+=estimate
            out.append(dict(scenario=sc,observed_requests=n,first=i,task=c['task'],historical_median=size,calls=calls,estimated_admission=estimate,cumulative=cum,stress=needed(i),fits_scaled=cum<=10**9))
    return dict(method="All observed requests including censored prefixes. Scale target historical decisions by observed to historical request ratio within each scenario. B1 uses only one incomplete prefix. Stress controls entry and is recomputed before grants.",envelope=ENVELOPE,projections=out)
