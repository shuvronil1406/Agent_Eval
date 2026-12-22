"""Build data only. The frozen offline scheduler returns job labels, never executed."""
from baseline import *
import csv,statistics,math
from decimal import Decimal
sys.path[:0]=[str(B),str(R/"Stage6A")]
import experiment as E
from transport import SYSTEM
freeze=read(B/"BENCHMARK_FREEZE_MANIFEST.json")
snap=read(D/"PROVIDER_PRICING_SNAPSHOT.json")
reg=read(R/"Stage6B22/MOE_MODEL_REGISTRY.json")
models={m["id"]:m for m in reg["models"]}
configs={c["id"]:c for c in reg["configs"]}
examples={e["id"]:e["body"] for e in read(R/"Stage6B22/REQUEST_EXAMPLES.json")}
hist=read(D/"HISTORICAL_FIXTURES.json")
pair=["M4","M5"]
def dump(name,rows):
    with (D/name).open("w",encoding="utf8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        for r in rows:w.writerow({k:json.dumps(v,sort_keys=True) if isinstance(v,dict) else v for k,v in r.items()})
def request(cid):
    b=json.loads(json.dumps(examples[cid]))
    b["provider"]["quantizations"]=[configs[cid]["quantization"]]
    b["service_tier"]="default"
    need(b["messages"][0]["content"]==SYSTEM)
    return b
def make():
    proof=read(D/"BASELINE_VERIFICATION.json")
    for file,h in proof["identities"].items():need(sha(R/file)==h)
    # Non-executing placeholders provide exactly the accepted two-column permutation.
    labels={"reference":pair[0],"alternate":pair[1]}
    schedule=E.plan("pilot",list(labels),budget="1")
    binds=dict(benchmark_version="2.2.0",metric_version="2.2.2",interpretation="1.0.0",scientific="2.3.0",execution="2.2.0",
        freeze=sha(B/"BENCHMARK_FREEZE_MANIFEST.json"),benchmark=schedule["benchmark_hash"],guards=schedule["guard_hash"],
        sources=schedule["source_hash"],guard_dependencies=freeze["guard_dependencies"],
        protocol=sha(B/"qa5b/resolution/EXPERIMENTAL_PROTOCOL.md"),execution_protocol=sha(B/"spec/EXPERIMENTAL_PROTOCOL.md"),
        interpretation_sha=sha(B/"qa5b/resolution/METRIC_DEFINITIONS_FROZEN.md"),metrics_sha=sha(B/"qa5b/METRIC_DEFINITIONS_FROZEN.md"),
        acceptance=sha(B/"qa5b/resolution/SCIENTIFIC_ACCEPTANCE_MATRIX.csv"),observation=sha(B/"spec/contracts.json"),
        prompt=hashlib.sha256(SYSTEM.encode()).hexdigest(),pricing=sha(D/"PROVIDER_PRICING_SNAPSHOT.json"))
    rows=[]
    for i,(trial,k,label,level) in enumerate(schedule["jobs"]):
        cid=labels[label]
        c=configs[cid]
        task=E.realize(E.BASE[k],None,trial)
        need(E.digest(task)==freeze["default_task_hashes"][k])
        b=request(cid)
        b.pop("messages")
        row=dict(order=i+1,block=i//5+1,matched_unit=i//10+1,task=k,dimension=k[0],scenario=k[:2],variant=int(k[-1]),
            trial=trial,seed=task["seed"],task_version=task["version"],source_task_hash=E.digest(E.BASE[k]),realization=E.digest(task),
            level=level,config=cid,model=c["model"],canonical=snap[c["model"]]["catalog"]["canonical_slug"],
            config_hash=c["hash"],route=c["route"],tier="default",precision=c["quantization"],reasoning=c["mode"],
            generation=b,benchmark=binds["benchmark"],prompt=binds["prompt"],protocol=binds["protocol"],
            bindings_hash=E.digest(binds),prior_diagnostic=k=="F1-1",fresh=True,launch_eligible=False)
        rows.append(dict(row,cell_hash=E.digest(row)))
    return dict(planning_only=True,live_enabled=False,seed=20261218,bindings=binds,rows=rows,launch_eligible_rows=[])
def rates(cid):
    p=snap[configs[cid]["model"]]["route"]["pricing"]
    return [int(Decimal(p[k])*10**9) if k in p else None for k in ("prompt","completion","input_cache_read")]
def usd(n):return format(Decimal(str(n))/10**9,".9f")
def costs(cid,task,scenario):
    med=int(statistics.median(hist["by_task"][task]))
    n,base,growth,visible,thinking={"short":(2,127,53,11,55),"typical":(med,200,100,32,80),
        "long":(max(9,med),500,300,64,128),"stress":(12,1000,500,64,192),
        "failed":(1,200,0,0,0),"interrupted":(3,200,100,32,80)}[scenario]
    a,b,d=rates(cid)
    q=thinking if configs[cid]["mode"]=="on" else 0
    inp=sum(base+growth*j for j in range(n))
    out=n*(visible+q)
    # Operational planning proxy based on serialized historical frames, rounded up for wrapping.
    windows=[]
    for j in range(n):
        sample=hist["public_bytes"].get(str(j))
        width=(sample[2 if scenario in ("short","typical","failed","interrupted") else 3] if sample else 5310+650*(j-8))
        windows.append(max(base+growth*j,900+math.ceil(width*1.12)))
    envelopes=[v*(a+(d if d is not None else a))+256*b for v in windows]
    return n,inp,out,n*q,a*inp+b*out,sum(envelopes),max(envelopes)
def forecast(plan):
    out=[]
    for names in [pair,["M2","M3"]]:
        for sc in ("short","typical","long","stress","failed","interrupted"):
            total=total_r=0
            for j in range(24):
                t=plan["rows"][10*j]["task"]
                vals=[costs(c,t,sc) for c in names]
                n,inp,comp,rs,cost,res=[sum(x)*5 for x in list(zip(*vals))[:6]]
                total+=cost
                total_r+=res
                out.append(dict(pair="/".join(names),scenario=sc,unit=j+1,task=t,episodes=10,requests=n,
                    prompt=inp,completion=comp,reasoning_in_completion=rs,mean_request_usd=usd(Decimal(cost)/n),
                    mean_episode_usd=usd(cost//10),unit_usd=usd(cost),cumulative_usd=usd(total),
                    unit_admission_proxy=usd(res),cumulative_admission_proxy=usd(total_r),
                    peak_request_proxy=usd(max(v[-1] for v in vals)),cap_crossed=total_r>10**9 or total>10**9,
                    cache_read_rate_known=rates(names[0])[2]!=None,unit_limit_usd="0.240000000"))
    return out
def matrix():
    rows=["# Compatibility review | planning only","",
        "Each row links to the publisher and current OpenRouter endpoint metadata. Rates in USD per million input / output / cache read. Status 0 at capture. Uptime describes the previous day only. No account-specific availability guarantee.",
        "","Condition | Model & canonical ID | Architecture / license | Route / tier | Context / output | API reasoning | Rates | 1d uptime | Live evidence","---|---|---|---|---|---|---|---|---"]
    for cid,c in configs.items():
        mid=c["model"]; m=models[mid]; s=snap[mid];r=s["route"];cat=s["catalog"]
        need(cat["id"]==mid==r["model_id"] and cat["canonical_slug"]==read(R/"Stage6B22/snapshot.json")[mid]["catalog"]["canonical_slug"])
        need(r["tag"]==c["route"] and r["status"]==0 and r["quantization"]==c["quantization"] and r["service_tier"] is None)
        need(cat["reasoning"]==m["reasoning"] and cat["is_open_weight"] and set(request(cid))-{"model","provider","service_tier","stream","messages"}<=set(r["supported_parameters"]))
        label="synthetic + one F1-1 L0 episode" if cid=="M4" else "synthetic only" if cid=="M5" else "unknown"
        price=" / ".join("unknown" if x is None else str(x/1000) for x in rates(cid))
        rows.append(f"{cid} {c['mode']} | [{mid}]({m['sources'][0]}) → {cat['canonical_slug']} | [MoE]({m['sources'][1]}) / {m['license']} | [{r['tag']}]({s['source']}) {r['quantization']} default | {r['context_length']} / {r['max_completion_tokens']} | {json.dumps(request(cid).get('reasoning'))} | {price} | {r['uptime_last_1d']:.2f}% | {label}")
    rows+=["","Captured "+min(s["utc"] for s in snap.values())+" through "+max(s["utc"] for s in snap.values())+". The [catalog](https://openrouter.ai/api/v1/models) reports open weights for all entries. Model structure and licensing use Stage6B22 publisher evidence. Snapshot JSON preserves full parameter lists and raw null standard tier. Runtime quantization is independently unknown for all eight.",
    "","The [routing controls](https://openrouter.ai/docs/guides/routing/provider-selection) restrict only/order to the full slug, quantizations to the displayed precision and fallback to false. Require supported parameters and [default service](https://openrouter.ai/docs/guides/features/service-tiers). Only M4/M5 have direct DeepInfra default-tier generation evidence. M4 historical A lacks response identity. Its later browser records and M5 synthetic record confirm provider, tier and canonical mapping. No cross-route substitution.",
    "","[Reasoning controls](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens) follow the accepted mapping. GPT-OSS is mandatory effort, M6 omits the field for native non-thinking. Exclusion suppresses text. Only M4/M5 have observed action parsing and numeric usage. The 55 vs zero reasoning tokens support a metering difference only. M5 browser feasibility remains unknown. Stage6B22 replay has waits in all eight fixtures, which tests transport structure only. No other family has demonstrated actions, reasoning or native usage here.",
    "","M4/M5 take precedence through same-ID matching, documented controls and the strongest prior integration evidence. M2/M3 are a cheaper conditional alternative pending separate probes, cache and fee review. M7/M8 have no live evidence. M1/M6 lack an opposite condition within ID. Retain all entries. Apply route stability, compatible context, native usage and bounded price gates before within-ID preference, then diversity, conservative affordability and lexicographic configuration digest for ties. No outcome-based selection. No substitution or principal selection.",
    "","Request fees, extra reasoning, cache write and ancillary rates are absent and remain unknown across all five tags. No paid media, tools, cache creation or tier upgrade is proposed. Qwen charges matched token-only rates on four calls. Revalidate omissions against [pricing terms](https://openrouter.ai/docs/faq) and the exact endpoint before launch. Mark material uncertainty blocking. Gemma lacks a read quote too."]
    (D/"MODEL_ELIGIBILITY_MATRIX.md").write_bytes("\n".join(rows).encode())
def probes():
    items=[]
    for cid in ("M2","M3"):
        b=request(cid)
        raw=json.dumps(b,sort_keys=True,separators=(",",":")).encode()
        a,o,_=rates(cid)
        items.append(dict(id=cid,config_hash=configs[cid]["hash"],canonical=snap[b["model"]]["catalog"]["canonical_slug"],
            payload=b,wire_sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),tier_C_input=len(raw)+192,
            token_only_usd=usd((len(raw)+192)*a+256*o),exposure_cap_usd="0.002",attempts=1))
    save("COMPATIBILITY_PROBE_PROPOSAL.json",dict(live_enabled=False,planning_only=True,optional_alternative_only=True,
        allocation="integration",ceiling_usd="0.004",timeout_seconds=25,concurrency=1,retries=0,
        encoding="sorted compact ASCII JSON",requests=items,gate="Separate approval and credible bound on omitted fees before any call. Stop on route, identity, pricing, usage, charge, action, truncation, exposure or delivery discrepancy. Reconcile before second call. No held-out observations."))
if __name__=="__main__":
    matrix()
    probes()
    plan=make()
    save("PILOT_MANIFEST.json",plan)
    dump("FIRST_BLOCK.csv",plan["rows"][:10])
    dump("COST_SCENARIOS.csv",forecast(plan))
    print([r["task"] for r in plan["rows"][::10]])

