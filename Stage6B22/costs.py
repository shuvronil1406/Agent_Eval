from engine import *
db=read("MOE_MODEL_REGISTRY.json")
cfg=index(db["configs"])
scenarios={"Short":(2,600,32,32),"Typical":(6,2000,64,128),"Long":(10,6000,96,160),
           "Stress":(12,16000,128,128),"Failure":(1,2000,0,0),"Interrupted":(4,2000,64,128)}
def episode(c,s):
    count,a,b,q=scenarios[s]
    m,r,_=resolve(db,c)
    p=r["pricing"]
    if c["mode"] in ("off","native"):q=0
    return count*(a*Decimal(p["prompt"])+(b+q)*Decimal(p["completion"]))
def costs(ids,n):
    return [sum(episode(cfg[i],s) for i in ids)*n for s in scenarios]
lines=["# Affordability | 6B.2.2","",
"Scenario inputs are assumptions, without live calibration. Values in USD use preferred route prices at capture. Each request uses input plus visible and reasoning output. Reasoning is a subset of completion. No separate reasoning term is added to the subtotal. Omitted cache, tier, routing, request and other fees are unresolved. The resulting figures are conditional token subtotals and cannot authorize spending.",
"","Scenario | Requests per episode | Input each | Visible each | Reasoning each for low/on","---|---:|---:|---:|---:"]
for s,v in scenarios.items():lines.append(s+" | "+" | ".join(map(str,v)))
lines+=["","Failure assumes prompt billing only. Interrupted assumes four charged calls. A lost response can consume the full reservation. For an episode mix of 90% typical, 5% failed and 5% interrupted, the mix column weights those three cases once without replacement. No retries. Stress uses the frozen 12-decision ceiling. The final column illustrates 12 × $0.005 per episode if a future research cap matched the diagnostic cap. It is neither a guaranteed bound nor a research approval.",
"","Design | Episodes | "+" | ".join(scenarios)+" | Mix | Cap sensitivity","---|---:|"+"---:|"*8]
def row(name,ids,n):
    vals=costs(ids,n)
    mix=sum(x*y for x,y in zip([vals[1],vals[4],vals[5]],map(Decimal,[".9",".05",".05"])))
    lines.append(f"{name} | {n*len(ids)} | "+" | ".join(f"{v:.6f}" for v in vals+[mix,Decimal(".06")*n*len(ids)]))
for i,c in cfg.items():
    row(i+" one task L0–L4",[i],5)
    row(i+" full",[i],360)
    row(i+" screen",[i],90)
    row(i+" pilot unit",[i],120)
    row(i+" held out",[i],240)
for label,ids in [("Five model lines","M1 M2 M4 M6 M7".split()),("Eight conditions",list(cfg)),("Qwen pair",["M4","M5"]),("Gemma pair",["M2","M3"])]:
    if len(ids)<=2:row(label+" pilot",ids,120)
    for name,n in [("screen",90),("principal",360),("held out",240),("repeat full once",360),("parent plus repeat",720)]:
        row(label+" "+name,ids,n)
lines+=["","## Design decision",
"Screening uses variant two in each of 18 scenarios. Pilot uses all variants in A3 B1 C1 D2 E2 F1 and at most two configurations. Held-out 48 tasks are nested in the 72-task principal trial. Never add those costs together. Screening is a separate descriptive dataset, preferably after collection. Quarantine exposed clusters. Pilot-exposed tasks require new episodes. Repeats use new trial IDs and the same environmental seed. Each model line counts once in the five-line illustration. The two Qwen releases share a publisher.",
"","The diagnostic candidate remains M4 then M5. Consider the matched Qwen pair for pilot only after route verification and updated tail forecasts. For a lower-cost matched comparison consider M2/M3. Preserve every level and task in a selected design. Restrict configuration count before reducing paired coverage. Freeze only after pilot, using route stability, usage completeness, price and precision rather than outcomes. Neither the $5 principal nor the $1.50 repeat envelope covers every stress case. The $1 pilot budget is separate. Screening has no dedicated spending approval. Diagnostics never enter any scientific dataset."]
(D/"EXPERIMENTAL_AFFORDABILITY_REPORT.md").write_bytes("\n".join(lines).encode())

