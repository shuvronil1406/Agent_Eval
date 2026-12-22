"""Descriptive estimates over one fixed variant. No network."""
from evidence import *
def load(n):return json.loads((ROOT/n).read_bytes())
def ratio(n,d):return n/d if d else None
def p95(v):return sorted(v)[math.ceil(.95*len(v))-1] if v else None
def comparisons(episodes):
    fields="steps interventions productive redundant attempts recoveries unique input_tokens output_tokens reasoning_tokens posted_nano inference_ms".split()
    by={(r["config"],r["level"]):r for r in episodes}
    def compare(a,b):
        paired=a["status"]==b["status"]=="complete"
        result=dict(contrast=a["config"]+" "+a["level"]+" minus "+b["config"]+" "+b["level"],
            paired=paired,transition=None,delta={})
        if paired:
            result["transition"]={(True,True):"preserved success",(False,False):"preserved failure",
                (True,False):"gain",(False,True):"loss"}[a["objective_success"],b["objective_success"]]
            result["delta"]={k:round(a[k]-b[k],3) if None not in (a[k],b[k]) else None for k in fields}
        return result
    return [compare(by[c,"L4"],by[c,"L0"]) for c in ("M5","M4")]+[compare(by["M5",l],by["M4",l]) for l in ("L0","L1","L2","L3","L4")]
def describe():
    episodes=load("EPISODE_SUMMARIES.json")
    requests=[json.loads(l) for l in (ROOT/"LIVE_REQUEST_RECORDS.jsonl").read_bytes().splitlines()]
    fin=load("FINANCIAL_RECONCILIATION.json")
    pairs=comparisons(episodes)
    save("CONTRASTS.json",pairs)
    coverage=Counter(e["status"] for e in episodes)
    lines=["# C1-1 | observed pilot block","",
        f"10 scheduled, {10-coverage['unlaunched']} launched, {coverage['complete']} completed, {coverage['censored']} censored, {coverage['interrupted']} interrupted and {coverage['unlaunched']} unlaunched. {10-coverage['complete']} excluded from complete episode summaries. {sum(c['paired'] for c in pairs[2:])} of five level pairs available and {sum(c['paired'] for c in pairs[:2])} of two L4 versus L0 pairs. These are one-variant pairs. Zero full four-variant scenario pairs. No principal estimate.",
        "","All measurements are from the sealed live run. Natural failures stay in the analysis. Infrastructure loss and budget censoring have unknown objective. All incurred costs remain visible. Unknown denominators and missing pairs are unavailable.","",
        "Mode | Requests | Valid parses | Truncated | Empty | Refusal flag | Native reasoning coverage | Median / p95 ms | Posted USD | Admitted USD | USD per completed | USD per success",
        "---|---|---|---|---|---|---|---|---|---|---|---"]
    for cid in ("M5","M4"):
        s=fin["configurations"][cid]
        v=[x for x in episodes if x["config"]==cid]
        times=[x["latency_ms"] for x in requests if x["cid"]==cid and "latency_ms" in x]
        n=sum(x["status"]=="complete" for x in v)
        y=sum(x["objective_success"] is True for x in v)
        per=lambda d:format(Decimal(s["posted_nano"])/10**9/d,".9f") if d else "unavailable"
        lines.append(" | ".join(map(str,[cid,s["requests"],sum(x.get("parsed",0) for x in v),s["truncated"],s["empty"],s["refusals"],
            str(s["reasoning_available"])+"/"+str(s["requests"]),str(statistics.median(times) if times else None)+" / "+str(p95(times)),usd(s["posted_nano"]),usd(s["admitted_nano"]),per(n),per(y)])))
    lines+=["","Posted cost per success includes unsuccessful spend. Latency measures transport and response only. EPISODE_SUMMARIES.json includes elapsed time with metadata, settlement and browser work. Reasoning is part of output. Missing reasoning is unknown. A zero count does not prove that thinking was disabled. Independently reported precision remains unknown when no runtime value was returned.",
        "","Contrast | Objective | Decisions | Interventions | Productive | Redundant | Recovery attempts | Resolved | Input | Completion | Reasoning | USD | Inference ms",
        "---|---|---|---|---|---|---|---|---|---|---|---|---"]
    for c in pairs:
        d=c["delta"]
        keys="steps interventions productive redundant attempts recoveries input_tokens output_tokens reasoning_tokens posted_nano inference_ms".split()
        vals=[usd(d[k]) if k=="posted_nano" and k in d else d.get(k) for k in keys]
        lines.append(" | ".join(str(x) if x is not None else "unavailable" for x in [c["contrast"],c["transition"],*vals]))
    lines+=["","The difference sign follows the displayed order. Objective gain means the first member succeeded while the second failed. Decisions include terminal actions. Productive, redundant and recovery counts use the frozen summarizer including its post hoc wait assessment. Ungrounded repetition alone is not redundant. Unexposed obstacle rates have zero denominator and are unavailable.",
        "","M5 ran first throughout and levels followed L4, L1, L2, L0, L3. Time, service conditions, order and uncontrolled generation variation may affect contrasts. This persistent-cue control cannot establish memory ability. No causal, general guardrail, architecture, equivalence or reasoning superiority claim. Pilot records are separate from screening and held-out evidence."]
    (ROOT/"ANALYSIS.md").write_bytes("\n".join(lines).encode())
    return pairs
def forecast():
    fin=load("FINANCIAL_RECONCILIATION.json")
    total=fin["total"]
    with (A/"COST_SCENARIOS.csv").open() as f:
        data=[r for r in csv.DictReader(f) if r["pair"]=="M4/M5" and int(r["unit"])>1]
    result=[]
    for sc in ("short","typical","long","stress"):
        v=[r for r in data if r["scenario"]==sc]
        billed=sum(nano(r["unit_usd"]) for r in v)
        admitted=sum(nano(r["unit_admission_proxy"]) for r in v)
        result.append(dict(scenario=sc,episodes=230,requests=sum(int(r["requests"]) for r in v),future_usd=usd(billed),
            future_admission_usd=usd(admitted),remaining_cash=usd(10**9-total["posted_nano"]-total["outstanding_nano"]-billed),
            remaining_capacity=usd(10**9-total["admitted_nano"]-admitted)))
    save("FORECAST.json",result)
    lines=["# Remaining 230 episodes | USD","",f"This unit posted {usd(total['posted_nano'])} against {usd(total['expected_nano'])} in estimates and {usd(total['admitted_nano'])} cumulatively admitted. Stage 7A expected 0.004840000 in typical charges and 0.024590700 in admissions. The untouched 23 units use the original per-task scenario model, replacing only unit one with its actual spend. No missing or censored cell is moved into those 230.",
        "","Scenario | Calls | Additional charges | Additional admissions | Cash remaining | Admission room remaining","---|---|---|---|---|---"]
    lines.extend(" | ".join(str(r[k]) for k in ("scenario","requests","future_usd","future_admission_usd","remaining_cash","remaining_capacity")) for r in result)
    lines+=["","Negative values indicate infeasible coverage, not a permitted overdraft. Short assumes two calls. Typical uses archived task medians with growing observations. Long assumes nine calls and stress twelve. Both cash and admission gates must pass, including a fresh whole-unit preflight. These projections exclude new fees or future pricing changes."]
    if total["requests"]:
        lines+=["",f"Sensitivity only: if the same ten-cell mix repeated 23 more times, additional posted cost would be {usd(23*total['posted_nano'])} and admissions {usd(23*total['admitted_nano'])}. A single C1 variant is not representative of all scenarios. Treat this illustration as invalid if this unit was incomplete."]
    (ROOT/"UPDATED_AFFORDABILITY.md").write_bytes("\n".join(lines).encode())
if __name__=="__main__":describe();forecast()

