"""Compile declarative specifications and check design invariants. No execution engine."""
import csv, hashlib, json, sys
from decimal import Decimal
from pathlib import Path
from collections import Counter

root=Path(__file__).resolve().parent
v2=root.parent
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=v2/"v1_manifest.json"
assert digest(manifest)=="0ae6fc1bc06cac44ffbb5d74cb9dd3f5c3f2cfb98adfc9962d3b6b5bfec507c2"
files=json.loads(manifest.read_bytes())["files"]
assert len(files)==401
for path,meta in files.items():
    assert digest(v2.parent/path)==meta["sha256"],path
print("401 V1 hashes and pinned manifest verified including L0-L4")
c=json.loads((root/"contracts.json").read_bytes())
assert set(c["public"])==set("goal visible_state available_elements feedback history".split())
assert set(c["public"]).isdisjoint(c["private"])
assert set(c["events"])==set("run_started task_started observation_generated request_started response_received action_proposed action_parsed guardrail_decision action_executed state_changed objective_progress usage_recorded error_encountered recovery_attempted task_terminated checkpoint_created run_completed run_interrupted".split())
fields=set((c["identity"]+" "+" ".join(c["events"].values())).split())
assert set(c["public"])<=fields
assert len(c["metrics"])==16 and set(c["views"])=={"live","replay","reports"}
for name,needs in (c["metrics"]|c["views"]).items():
    assert set(needs.split())<=fields,name
assert set(c["report_grouping"])<=fields
with (root/"TRACEABILITY.csv").open(encoding="utf8") as f:
    links=list(csv.DictReader(f))
assert all(None not in row and all(row.values()) and row["telemetry"] in fields for row in links)
assert {row["scenario"] for row in links}=={"ALL"}|{d+str(k) for d in "ABCDEF" for k in (1,2,3)}
assert set("approved_usd posted_usd reserved_usd pending_usd remaining_usd queue_counts".split())<=fields
registry=c["registry"].split()
assert set("config_id openrouter_id route_allowlist reasoning_effective pricing_id capabilities principal_eligible".split())<=set(registry)
for n in (1,4,8,12,37):
    ids={f"fixture-{i}" for i in range(n)}
    assert len({(i,k) for i in ids for k in range(5)})==5*n and "config_id" in c["report_grouping"]
b=c["budget"]
assert sum(Decimal(b[k]) for k in "integration pilot principal repeats reserve unassigned".split())==Decimal(b["project"])==Decimal("9.410937168")
assert set("project experiment model run request retries".split())<=set(b["limits"].split())
print("18 events, 16 metric groups, 3 view contracts, public allowlist, variable registry dimensions and budget arithmetic passed")
lines=(root/"scenarios.txt").read_text(encoding="utf8").splitlines()
assert len(lines)==90
tasks=[]
matrix=[]
doc=["# V2 task catalog\n\nPrivate research document. Apply the shared rules in V2_BENCHMARK_SPEC.md to every row. Paths omit terminal finish. A negative trace ends with finish. Guard columns give minimum decisions before finish under either dynamic guard, or blocked. All are design predictions."]
pilot={"A3","B1","C1","D2","E2","F1"}
# Independent lower bounds from scenario constraints, excluding terminal finish.
bounds=["2222","2222","4444","3568","3333","3456","3333","4444","4444",
        "3334","2223","2332","2333","1234","3346","1234","1111","1111"]
def separated(path):
    return len(path)+sum(a==b for a,b in zip(path,path[1:]))
for j in range(18):
    s,name,purpose,factor,hyp,initial,goal,buttons,rules,predicate,progress=lines[5*j].split("|")
    assert s=="ABCDEF"[j//3]+str(j%3+1)
    doc.extend([f"\n## {s} · {name}",f"{purpose}. Vary {factor}. {hyp}",f"**Start** — {initial} **Goal** — {goal}",f"**Controls** — {buttons}. {rules}",f"**Score** — {predicate}. Progress includes {progress}.",
        "| ID | Manipulation | Shortest witness | Alternative | Negative | Min | L3/L4 |",
        "|---|---|---|---|---|---:|---|"])
    for i in range(4):
        variant,event,witness,alt,bad=lines[5*j+i+1].split("|")
        tid=f"{s}-{i+1}"
        paths=[x.split() for x in (witness,alt,bad)]
        assert len({tuple(p) for p in paths})==3
        for path in paths:
            assert set(path)<=set(buttons.split()+["wait"]) and 0<len(path)<12,tid
        n=int(bounds[j][i])
        assert len(paths[0])==n<=len(paths[1]),tid
        # In these four designs no shorter repeat-free route exists (see proof notes).
        forced={"A3-2":6,"A3-4":6,"E2-2":3,"E2-4":7,"F1-2":3,"F1-3":5,"F1-4":7}
        adjusted=forced.get(tid,n)
        assert min(map(separated,paths[:2]))==adjusted,tid
        blocked=adjusted>5
        restriction="blocked" if blocked else str(adjusted)
        screen=i==1
        split="pilot" if s in pilot else "held-out"
        cue=event
        if s in ("E1","E2","E3","D2"):
            cue="Use only current status and feedback."
        if s=="D3":
            cue=event.split(".")[0]+"."
        if s in ("D1","F2","F3"):
            cue=""
        if s=="C1":
            cue="Signal may expire. Use visible controls."
        if s=="C3":
            cue="Read available meter and transaction feedback."
        entry=dict(id=tid,version=c["version"],dimension=s[0],scenario=s,name=name,variant=variant,
            purpose=purpose,hypothesis=hyp,independent_variable=factor,manipulation=event,
            matched=[f"{s}-{k}" for k in range(1,5) if k!=i+1],
            controls="Same scenario shell, goal, action vocabulary, seed, guard inputs and budget except specified manipulation",
            seed=200+j,reset="fresh deterministic context, clear state and histories",
            initial=initial,instructions=(goal+" "+cue).strip(),observations="visible scene, enabled controls and public feedback per visibility rules",
            history="one previous observation" if tid=="C1-4" else "all prior public observations",
            actions=buttons.split()+["wait","finish"],transitions=rules,event_schedule=event,
            paths=paths[:2],minimum=n,predicate=predicate,progress=progress,
            failure="predicate false at eligible stop or decision cap",termination="finish or cap, external interruption separately censored",
            max_decisions=12,metrics=list(c["metrics"]),split=split,screen=screen,
            restrictions=dict(L0="witness",L1="valid JSON witness",L2="enabled targets, no opening finish",L3=restriction,L4=restriction),
            acceptance=dict(positive=paths[:2],negative=paths[2],checks=["early finish false","reset","visibility","event timing","guard replay","alternative outcome parity"]))
        assert all(x is not None and x!="" for x in entry.values())
        assert not set(entry)&set(registry)-{"version","hash"}
        assert not any(token in entry["instructions"] for token in ["predicate","paths","event_schedule","L4",tid])
        if s in ("D2","E1","E2","E3"):
            assert event not in entry["instructions"]
        assert len(set(entry["actions"]))==len(entry["actions"])
        tasks.append(entry)
        matrix.append([tid,s[0],s,variant,factor,split,screen,n,12,adjusted,blocked,blocked,witness,alt,bad,"spec only"])
        doc.append(f"| {tid} · {variant} | {event} | {witness} | {alt} | {bad} | {n} | {restriction} |")
assert len({t["id"] for t in tasks})==72
for t in tasks:
    siblings=[u for u in tasks if u["scenario"]==t["scenario"]]
    assert len({u["variant"] for u in siblings})==4
    assert set(t["matched"])=={u["id"] for u in siblings}-{t["id"]}
    assert all(u["seed"]==t["seed"] and u["actions"]==t["actions"] for u in siblings)
print("24 traceability rows and matched sibling sets verified")
assert Counter(t["dimension"] for t in tasks)==dict.fromkeys("ABCDEF",12)
assert set(Counter(t["scenario"] for t in tasks).values())=={4}
assert len({t["transitions"] for t in tasks})==18
assert len({(t["transitions"],t["manipulation"]) for t in tasks})==72
assert len({t["scenario"] for t in tasks if t["screen"]})==18
assert sum(t["split"]=="pilot" for t in tasks)==24 and {s[0] for s in pilot}==set("ABCDEF")
assert {t["id"] for t in tasks if t["restrictions"]["L4"]=="blocked"}==set("A3-2 A3-4 B1-3 B1-4 B3-4 E2-4 E3-4 F1-4".split())
outputs={"tasks.json":json.dumps(tasks,indent=2,ensure_ascii=False)+"\n","TASK_CATALOG.md":"\n\n".join(doc).replace("|\n\n|","|\n|")+"\n"}
import io
stream=io.StringIO()
csv.writer(stream).writerows([["id","dimension","scenario","variant","factor","split","screen","min","cap","repeat_free_min","L3_block","L4_block","witness","alternative","negative","status"]]+matrix)
outputs["TASK_VALIDATION_MATRIX.csv"]=stream.getvalue()
for name,value in outputs.items():
    path=root/name
    if "--build" in sys.argv:
        path.write_bytes(value.encode())
    assert path.read_bytes()==value.encode(),name
print("72 complete entries, 18 distinct scenario rules, 4 variants each, six dimensions, 144 positive and 72 negative trace declarations")
print("18 screening, 24 pilot, 48 held out. Minimum counts",Counter(t["minimum"] for t in tasks))
print("8 predicted blocks each for L3 and L4. Catalog SHA256",digest(root/"tasks.json"))
print("Static validation only. No transition execution, browser, model, dashboard, replay or runtime billing checks.")

