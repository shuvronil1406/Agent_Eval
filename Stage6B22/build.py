from engine import *
import csv

snapshot=read("snapshot.json")
models=[]
configs=[]
matrix={}
table=["# Route comparison | 6B.2.2","USD per million tokens. A star marks the diagnostic preference. Uptime covers 30 minutes. Unknown values appear as None. Status is the raw gateway code. Only status 0 is considered. All routes remain unverified for execution."]
for item in read("cohort.json"):
    mid,family,total,active,experts,k,shared,tag,conditions=(item[key] for key in
        "id family total_B active_B experts top_k shared preferred configs".split())
    s=snapshot[mid]
    cat=s["catalog"]
    need(cat["id"]==mid)
    card="https://huggingface.co/"+cat["hugging_face_id"]
    cap=cat.get("reasoning")
    native=item["native_nonthinking"]
    modes=["default"]+ (["native"] if native else
          ([] if cap["mandatory"] else ["off","on"])+(cap.get("supported_efforts") or []))
    m=seal(dict(id=mid,family=family,publisher=cat["hugging_face_id"].split("/")[0],
        architecture=item["architecture"],total_B=total,active_B=active,routed_experts=experts,top_k=k,shared=shared,
        open_weight=cat["is_open_weight"],license=item["license"],
        context=cat["context_length"],top_provider_output=cat["top_provider"]["max_completion_tokens"],
        modalities=cat["architecture"],supported=cat["supported_parameters"],reasoning=cap,
        modes=modes,native_nonthinking=native,preferred=tag,routes=s["routes"],
        utc=s["utc"],sources=[card,card+"/blob/main/config.json",s["url"],"https://openrouter.ai/api/v1/models"]+item["extra_sources"]))
    models.append(m)
    table.extend(["",f"## [{family}]({card}) | {total}B / {active or 'unknown'} active B",
       f"[Architecture]({m['sources'][1]}) Â· [Endpoints]({s['url']}) Â· {s['utc']} Â· {conditions}",
       "","Provider | Route | Precision | Status | Uptime % | Context | Output | Input $ | Output $ | Cache read $ | Reasoning field",
       "---|---|---|---|---|---|---|---|---|---|---"])
    matrix[mid]=[]
    for r in s["routes"]:
        p=r["pricing"]
        fields="prompt completion internal_reasoning input_cache_read input_cache_write request service_tier other_surcharges".split()
        classification={f:("explicitly priced" if p.get(f)!=None else "materially unresolved") for f in fields}
        matrix[mid].append(dict(**r,utc=s["utc"],source=s["url"],classification=classification))
        rates=[Decimal(p[f])*1000000 if f in p else None for f in fields if f in ("prompt","completion","input_cache_read")]
        table.append(" | ".join(map(str,[r["provider_name"],r["tag"]+(" â˜…" if r["tag"]==tag else ""),
            r["quantization"],r["status"],r["uptime_last_30m"],r["context_length"],r["max_completion_tokens"],
            *rates,"reasoning" in r["supported_parameters"]])))
    primary=next(r for r in s["routes"] if r["tag"]==tag)
    for cid,mode in conditions.items():
        configs.append(seal(dict(id=cid,model=mid,model_hash=m["hash"],route=tag,mode=mode,
            quantization=primary["quantization"],output=256,verified=False)))
db=dict(version="6B.2.2",models=models,configs=configs)
index(configs)
for c in configs: resolve(db,c)
save("MOE_MODEL_REGISTRY.json",db)
save("PROVIDER_PRICING_MATRIX.json",matrix)
(D/"MODEL_CAPABILITY_MATRIX.md").write_text("\n".join(table),encoding="utf8")

obs=[{k:event[k] for k in ("goal","visible_state","history","feedback","available_elements")}
    for event in read("../Stage6B2R/SIMULATED_REPLAY.json")["events"] if event["event_type"]=="observation_generated"]
def validate():
    results=[]
    for c in configs:
        m,r,_=resolve(db,c)
        for name,x in [("public",obs[0]),("history",dict(obs[-1],history=obs[-1]["history"]*100)),
                ("unicode",dict(obs[0],feedback="é”™è¯¯ âš ï¸ à¤ªà¥à¤¨à¤ƒ à¤ªà¥à¤°à¤¯à¤¾à¤¸")),("malformed",dict(obs[0],feedback='Invalid action {"target":'))]:
            b=prepare(db,c,x)
            e=estimate(b,r)
            results.append(dict(config=c["id"],case=name,estimate=e,native=None))
        gap=r["context_length"]-e["input"]-e["output"]
        b["messages"][1]["content"]+="x"*gap
        results.append(dict(config=c["id"],case="at context",estimate=estimate(b,r),native=None))
        b["messages"][1]["content"]+="x"
        try: estimate(b,r)
        except Hold: results.append(dict(config=c["id"],case="one byte over",expected_hold=True))
        else: raise AssertionError()
    save("GENERIC_ESTIMATOR_VALIDATION.json",results)
validate()


