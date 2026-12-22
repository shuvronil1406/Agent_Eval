from evidence import *
def readj(p):return json.loads(p.read_bytes())
def project():
    data=[]
    for root in [ROOT.parent/"Stage7B1",OLD,PRIOR,PRE,ROOT]:
        traces={x["position"]:x["events"] for x in readj(root/"SEALED_REPLAY.json")}
        if root==PRE:traces[25]=readj(PRE/"PREFIX_25.json")["events"]
        for r in readj(root/"EPISODE_SUMMARIES.json"):
            pos=r["position"]
            if root==OLD and pos>13:continue
            if root==PRIOR and pos>17:continue
            if root==PRE and pos>25:continue
            if pos==17:r.update(outstanding_nano=0,posted_nano=r["posted_nano"]+284040)
            if pos==13:
                r.update(outstanding_nano=0,posted_nano=r["posted_nano"]+51600)
            steps=[]
            r.update(task=r.get("task","C1-1"),origin=root.name,frames=steps)
            for e in traces.get(pos,[]):
                kind=e["event_type"]
                if kind=="observation_generated":
                    f={k:e[k] for k in ("visible_state","feedback","goal","history","available_elements")}
                    steps.append(f)
                if kind in ("response_received","action_proposed","guardrail_decision","action_executed","objective_progress","action_parsed","state_changed"):
                    f.update({k:e[k] for k in "proposed_action recovery_action raw_action inference_ms completion decision_kind reason trigger substituted_action final_action executed_action dispatch_success failure_code class information_gain milestone progress_delta current_progress recovery_links obstacle recovery_resolved open_obstacles rework parse_error parsed_action public_delta objective_met".split() if k in e})
                if kind=="usage_recorded":
                    f.update({k:e[k] for k in ("input_tokens","output_tokens","reasoning_tokens")})
            if r["status"]=="unlaunched":
                for k in "input_tokens output_tokens reasoning_tokens total_tokens".split():r[k]=None
            if r["status"]=="censored":
                row=json.loads((root/"LIVE_REQUEST_RECORDS.jsonl").read_bytes().splitlines()[-1])
                if steps and "executed_action" not in steps[-1]:steps[-1].update(withheld=row.get("raw_action","Unavailable"),inference_ms=row.get("latency_ms"),completion=row.get("completion"),reason="Held before parser or dispatch. Charge later confirmed." if pos in (13,17) else "Operational hold")
                r["premature"]=None
            if r["status"] in ("complete","censored"):
                m=summarize([dict(e,simulated_usd="0") if e["event_type"]=="usage_recorded" else e for e in traces[pos]])
                r.update({k:m[k] for k in "unattempted superseded adjacent proposed_repeats alternating proposed_alternating".split()})
                r["dispatches"]=sum((f.get("executed_action") or {}).get("action")!="finish" and f.get("dispatch_success")!=None for f in steps)
                r["loss"]=next((i for i,f in enumerate(steps,1) if "expired" in f["visible_state"]),None)
                r["recall"]=[i for i,f in enumerate(steps,1) if (f.get("executed_action") or {}).get("target")=="#recall"]
                r["opportunities"]=r["recoveries"]+r["unresolved"]
            data.append(r)
    return data

def contrasts(data):
    pairs=[]
    for v in range(1,5):
        d={(r["config"],r["level"]):r for r in data if r["task"]=="C1-"+str(v)}
        for a,b in [(d[c,"L0"],d[c,"L4"]) for c in ("M4","M5")]+[(d["M4",l],d["M5",l]) for l in ("L0","L1","L2","L3","L4")]:
            ok=a["status"]==b["status"]=="complete"
            def first(keys):
                for i in range(min(len(a["frames"]),len(b["frames"]))):
                    def val(r):return [r["frames"][i].get(k) for k in keys] if i<len(r["frames"]) else None
                    if val(a)!=val(b):return i+1
            fields="steps dispatches productive redundant failed interventions opportunities attempts recoveries rework premature exploratory output_tokens reasoning_tokens inference_ms"
            pairs.append(dict(task=a["task"],base=a["position"],comparison=b["position"],paired=ok,
                transition=("met" if a["objective_success"] else "miss")+" → "+("met" if b["objective_success"] else "miss") if ok else "unknown",
                proposal=first(["parsed_action"]) if ok else None,execution=first(["executed_action"]) if ok else None,
                divergence=first(["visible_state","history","parsed_action","executed_action","decision_kind"]) if ok else None,
                delta={k:b[k]-a[k] if ok and a.get(k)!=None and b.get(k)!=None else None for k in fields.split()}))
    save("CONTRASTS.json",pairs)
    return pairs

def audit(data,pairs):
    fin=readj(ROOT/"FINANCIAL_RECONCILIATION.json")
    fin["per_position"]=[{k:r[k] for k in ("position","requests","expected_nano","posted_nano","admitted_nano","outstanding_nano")} for r in data[10:]]
    fin["pair_delta_nano"]=[dict(base=p["base"],comparison=p["comparison"],difference=data[p["comparison"]-1]["posted_nano"]-data[p["base"]-1]["posted_nano"] if p["paired"] else None) for p in pairs]
    fin["units"]=[]
    for i in (10,20,30):
        group=data[i:i+10]
        for c in ("both","M4","M5"):
            selected=[r for r in group if c=="both" or r["config"]==c]
            n=sum(r["status"]=="complete" for r in selected)
            s=sum(r["objective_success"] is True for r in selected)
            total=sum(r["posted_nano"] for r in selected)
            admitted=sum(r["admitted_nano"] for r in selected)
            limit=240000000 if c=="both" else 120000000
            check(total<=limit and admitted<=limit,"unit")
            fin["units"].append(dict(task=group[0]["task"],config=c,posted=total,admitted=admitted,limit=limit,per_success=total/s if s else None,per_complete=total/n if n and not sum(r["outstanding_nano"] for r in selected) else None))
    fin.update(denomination="nano-USD except fields ending in _usd",pilot_admitted=101805740+fin["total"]["admitted_nano"],pilot_posted=25269840+fin["total"]["posted_nano"],settlement=readj(PRE/"SETTLEMENT.json"),note="Posted amounts exclude uncertain charges. Pair differences require both complete. Additional admission is cumulative.")
    save("FINANCIAL_RECONCILIATION.json",fin)
def resources(data):
    rows=[]
    for v in range(1,5):
        for c in ("M4","M5"):
            cohort=[r for r in data if r["config"]==c and r["task"]=="C1-"+str(v)]
            observed=[r for r in cohort if r["requests"]]
            ms=[f["inference_ms"] for r in cohort for f in r["frames"] if f.get("inference_ms")!=None]
            rows.append(dict(task=cohort[0]["task"],config=c,scheduled=5,launched=sum(r["status"]!="unlaunched" for r in cohort),complete=sum(r["status"]=="complete" for r in cohort),requests=sum(r["requests"] for r in cohort),latencies=len(ms),median_ms=statistics.median(ms) if ms else None,p95_ms=sorted(ms)[math.ceil(len(ms)*.95)-1] if ms else None,**{k:sum(r[k] for r in observed) if observed and all(r.get(k)!=None for r in observed) else None for k in "parsed empty truncated refusals reasoning_available input_tokens reasoning_tokens output_tokens".split()}))
    save("RESOURCES.json",rows)
    return rows

