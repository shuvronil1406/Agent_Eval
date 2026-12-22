from control import *
from statistics import median
def forecast():
    requests=[]
    for folder in [ROOT.parent/"Stage7B1",OLD,PRIOR,PRE,C1]:
        for line in (folder/"LIVE_REQUEST_RECORDS.jsonl").read_bytes().splitlines():
            x=json.loads(line)
            if x["actual"] is None:x["actual"]={13:51600,17:284040}[x["position"]]
            requests.append(x)
    check((len(requests),sum(x['maximum'] for x in requests),sum(x['actual'] for x in requests))==(302,219807820,46347960),"history")
    tasks=json.loads((A/"HISTORICAL_FIXTURES.json").read_bytes())["by_task"]
    base=median([median(t) for k,t in tasks.items() if k.startswith("C1")])
    units=[]
    cum=219807820
    for c in CELLS[::10]:
        t=c['task']
        group=[]
        for mode in ('M4','M5'):
            subset=[x for x in requests if x["cid"]==mode]
            n=min(60,math.ceil(len(subset)/4*median(tasks[t])/base))
            group.append(dict(config=mode,prior_calls=len(subset),calls=n,**{k:math.ceil(n*sum(x[k] for x in subset)/len(subset)) for k in ["maximum","actual"]}))
        cum+=sum(g["maximum"] for g in group)
        units.append(dict(first=c['order'],task=t,historical=tasks[t],scaled=group,cumulative_admission_nano=cum,stress_nano=needed(c['order']),fits_scaled=cum<=10**9))
    check(max(ENVELOPE)<=2000000 and needed(41)<240000000,"stress")
    return dict(method="C1 calls by mode per variant including partials scaled by ratio of median historical decisions to C1 median, rounded up and capped. Mean C1 nano-USD per call. Stress uses 12 Stage 7A high-width decisions per cell and full output. No guarantee.",envelope=ENVELOPE,units=units)
if __name__=='__main__':save('FORECAST.json',forecast())
