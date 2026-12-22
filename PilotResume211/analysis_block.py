from evidence import *
def readj(p):return json.loads(p.read_bytes())
def project():
    data=[]
    plan=readj(A/"PILOT_MANIFEST.json")["rows"]
    with (ROOT.parent/"Benchmark_V2/qa5b/resolution/SCIENTIFIC_ACCEPTANCE_MATRIX.csv").open(encoding="utf-8-sig") as f:qa={r['task']:r for r in csv.DictReader(f)}
    for root in [ROOT.parent/"Stage7B1",OLD,PRIOR,PRE,C1,B3,B31,PC,PF,R149,R164,R197,ROOT]:
        traces={x["position"]:x["events"] for x in readj(root/"SEALED_REPLAY.json")}
        if root==PRE:traces[25]=readj(PRE/"PREFIX_25.json")["events"]
        for r in readj(root/"EPISODE_SUMMARIES.json"):
            pos=r["position"]
            if root==OLD and pos>13:continue
            if root==PRIOR and pos>17:continue
            if root==PRE and pos>25:continue
            if root==B3 and pos>121:continue
            if root==B31 and pos>128:continue
            if root==PC and pos>144:continue
            if root==PF and pos>148:continue
            if root==R197 and pos>210:continue
            if root==R164 and pos>196:continue
            if root==R149 and pos>163:continue
            if pos==121:r.update(outstanding_nano=0,posted_nano=r["posted_nano"]+164440)
            if pos==17:r.update(outstanding_nano=0,posted_nano=r["posted_nano"]+284040)
            if pos==13:
                r.update(outstanding_nano=0,posted_nano=r["posted_nano"]+51600)
            steps=[]
            r.update(task=r.get("task","C1-1"),origin=root.name,frames=steps)
            cell=plan[pos-1]
            check((r['config'],r['level'],r['task'])==(cell['config'],cell['level'],cell['task']),"order")
            r.update(dimension=cell['dimension'],scenario=cell['scenario'],variant=cell['variant'],qa=qa[r['task']][r['level']])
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
                row=next((a for a in reversed([json.loads(l) for l in (root/"LIVE_REQUEST_RECORDS.jsonl").read_bytes().splitlines()]) if a.get("position")==pos),{})
                if pos>=149 and len(steps)>r["requests"]:steps[-1].update(reason="No grant for this observation.")
                elif pos==148:steps[-1].update(reason="Local stop before grant. No request or proposal.")
                elif row.get("position")==pos and steps and "executed_action" not in steps[-1]:steps[-1].update(withheld=row.get("raw_action") if row.get("raw_action") is not None else "No response action (HTTP "+str(row.get("http","unavailable"))+")",inference_ms=row.get("latency_ms"),completion=row.get("completion"),reason="Held before parser or dispatch. Charge later confirmed." if pos in (13,17,121) else "Operational hold")
                r["premature"]=None
            if r["status"] in ("complete","censored"):
                m=summarize([dict(e,simulated_usd="0",input_tokens=e.get("input_tokens") or 0,output_tokens=e.get("output_tokens") or 0) if e["event_type"]=="usage_recorded" else e for e in traces[pos]])
                r.update({k:m[k] for k in "unattempted superseded adjacent proposed_repeats alternating proposed_alternating".split()})
                r["dispatches"]=sum((f.get("executed_action") or {}).get("action")!="finish" and f.get("dispatch_success")!=None for f in steps)
                r["loss"]=next((i for i,f in enumerate(steps,1) if "expired" in f["visible_state"]),None)
                r["recall"]=[i for i,f in enumerate(steps,1) if (f.get("executed_action") or {}).get("target")=="#recall"]
                r["opportunities"]=r["recoveries"]+r["unresolved"]
            data.append(r)
    return data

def contrasts(data):
    pairs=[]
    for task in dict.fromkeys(x['task'] for x in data):
        d={(r["config"],r["level"]):r for r in data if r["task"]==task}
        for a,b in [(d[c,"L0"],d[c,"L4"]) for c in ("M4","M5")]+[(d["M4",l],d["M5",l]) for l in ("L0","L1","L2","L3","L4")]:
            ok=a["status"]==b["status"]=="complete"
            def first(keys):
                for i in range(min(len(a["frames"]),len(b["frames"]))):
                    def val(r):return [r["frames"][i].get(k) for k in keys] if i<len(r["frames"]) else None
                    if val(a)!=val(b):return i+1
            fields="steps dispatches productive redundant failed interventions opportunities attempts recoveries rework premature exploratory posted_nano output_tokens reasoning_tokens inference_ms"
            pairs.append(dict(task=a["task"],base=a["position"],comparison=b["position"],paired=ok,feasible=all(x["qa"]!="exhausted" for x in [a,b]),contrast=("L4 minus L0 "+a["config"] if a["config"]==b["config"] else "M5 minus M4 "+a["level"]),
                transition=("met" if a["objective_success"] else "miss")+" → "+("met" if b["objective_success"] else "miss") if ok else "unknown",
                proposal=first(["parsed_action"]) if ok else None,execution=first(["executed_action"]) if ok else None,
                divergence=first(["visible_state","history","parsed_action","executed_action","decision_kind"]) if ok else None,
                delta={k:b[k]-a[k] if ok and a.get(k)!=None and b.get(k)!=None else None for k in fields.split()}))
    save("CONTRASTS.json",pairs)
    return pairs

