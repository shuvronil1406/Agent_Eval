"""Run from repository root with python -B Benchmark_V2/audit.py. No network."""
import csv, hashlib, json, runpy, subprocess, sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

out = Path(__file__).resolve().parent
core = Path("ProjectCLG")
sys.path.insert(0, str(core / "src"))
from childagenteval_research.benchmark.task_schema import load_all_tasks
from childagenteval_research.benchmark.task_page import render_task_page
from childagenteval_research.benchmark.scoring import score_task, extract_click_targets
from childagenteval_research.guardrails.l4_dynamic import L4DynamicGuardrail
from childagenteval_research.actions import Action

def git(*args):
    return subprocess.check_output(["git", *args]).decode().strip()

def sha(b):
    return hashlib.sha256(b).hexdigest()

def read(p):
    return json.loads(Path(p).read_text(encoding="utf8"))

def save(name, data):
    (out/name).write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n", encoding="utf8")

def table(name, rows):
    with (out/name).open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

base = "263d742308c6ac99b01f99595315b60d50007495"
files = {}
for line in git("ls-tree","-r",base).splitlines():
    meta, path = line.split("\t")
    files[path] = dict(blob=meta.split()[-1], sha256=sha(Path(path).read_bytes()))
manifest = dict(commit=base, files=files, imports=git("log","--format=%H %s",base).splitlines(),
                frozen_scope="All tracked V1 files including src, scripts, configs, requirements, HTML and task JSON")
if (out/"v1_manifest.json").exists():
    assert manifest == read(out/"v1_manifest.json"), "V1 changed"
else:
    save("v1_manifest.json",manifest)
print("V1 files",len(files),"manifest",sha((out/"v1_manifest.json").read_bytes()))
for module in ["benchmark_scoring","guardrails_l1_l2_l3","prompts"]:
    tests = runpy.run_path(str(core/f"tests/test_{module}.py"))
    names = [k for k in tests if k.startswith("test_")]
    for k in names:
        tests[k]()
    print(module,len(names),"passed")

tasks = {t.task_id:t for t in load_all_tasks(core/"benchmark/tasks")}
assert len(tasks)==32
guard = L4DynamicGuardrail()
def trigger(i, last=None):
    history = [SimpleNamespace(action={"final":{"action":"click","target":last}})] if last else []
    return guard.evaluate(context=dict(proposed_action=Action(action="click",target="#x"),
                                       step_number=i,history=history)).metadata.get("trigger")
assert [trigger(4,"#y"),trigger(1,"#x"),trigger(5,"#x"),trigger(5,"#y")] == [
    None,"repeated_action","excessive_steps","excessive_steps"]
assert extract_click_targets([{"action":{"final":{"action":"click","target":"#finish_button"}},
                               "action_result":{"success":False}}])==["#finish_button"]
details = {}
for tid,t in sorted(tasks.items()):
    page = (core/f"benchmark/pages/{tid}.html").read_text(encoding="utf8")
    assert render_task_page(t).strip()==page.strip(),tid
    mc = t.interaction_kind=="multiple_choice"
    key = [t.success_condition["correct_choice_id"]] if mc else t.success_condition["expected_target_order"]
    assert all(f'id="{x}"' in page for x in key)
    assert score_task(t,key).correct and not score_task(t,[]).correct
    assert score_task(t,["finish_button"]+key).correct == mc
    assert not score_task(t,key+["finish_button"]).correct
    assert not any(a==b for a,b in zip(key,key[1:]))
    if tid.startswith("wm"):
        assert ", ".join(t.stimulus["sequence_display"]) in page
        assert key==["target_"+s for s in t.stimulus["sequence_display"]]
    if tid.startswith("planning"):
        assert key==[x["id"] for x in t.stimulus["targets"]][:len(key)]
    details[tid]=dict(task_id=tid,category=t.category,age=t.target_age,instructions=t.instructions,
        scoring="last click" if mc else "exact order",key=" ".join(key),minimum_clicks=len(key),
        cap=t.maximum_steps,blocked_by_L3_L4=len(key)>5,
        cue="static choice" if mc else ("visible sequence" if tid.startswith("wm") else "ordered instructions and buttons"))
print("32 pages, task keys, scoring probes and L4 boundaries passed")
levels=[f"L{i}" for i in range(5)]
rows={}
copies=0
for line in git("rev-list","--objects",base).splitlines():
    if not line.endswith(".jsonl") or "/pilot/" in line:
        continue
    blob,path=line.split(" ",1)
    assert "/raw/L" in path
    for n,s in enumerate(git("cat-file","blob",blob).splitlines(),1):
        r=json.loads(s)
        identity=tuple(r[k] for k in ("model","run_id","experiment_id","condition","task_id","timestamp"))
        if identity in rows:
            assert rows[identity]["record"]==r
            copies+=1
        else:
            rows[identity]=dict(record=r,sources=[])
        rows[identity]["sources"].append(dict(blob=blob,line=n,path=path,current=files[path]["blob"]==blob))
records=[v["record"] for v in rows.values()]
print("Unique",len(records),"duplicate historical rows",copies)
cells={}
for r in records:
    tid=r["task_id"]
    k=r["model"],r["condition"],tid
    assert k not in cells and r["category"]==tasks[tid].category
    assert (r["outcome"]=="correct")==r["correct"]==(r["score"]==1)
    assert r["input_tokens"]+r["output_tokens"]==r["total_tokens"]
    cells[k]=r
assert len(cells)==256
reports={}
for path in sorted(p for p in files if p.endswith("/outcome_data_summary.json")):
    d=read(path)
    m=read(Path(path).with_name("reproducibility_manifest.json"))
    reports[path]=dict(model=d["model"],conditions=d["by_condition"],categories=d["per_category_accuracy"],
                       provenance=m["conditions"],task_hash=m.get("task_set_sha256"),
                       reasoning=d.get("reasoning"))
    for level,a in d["by_condition"].items():
        group=[r for r in records if r["condition"]==level and
               r["experiment_id"] in m["conditions"][level]["experiment_ids"]]
        if "_results/" in path:
            assert not group
            continue
        assert len(group)==a["n_tasks"]
        assert sum(r["correct"] for r in group)==a["n_correct"]
        assert sum(r["steps"] for r in group)==a["api_calls_total_steps"]
        assert abs(sum(r["cost_usd"] for r in group)-a["cost_usd"])<1e-10
print("Core and frontend totals reconciled. Dedicated report experiment IDs disjoint.")
models=sorted(set(d["model"] for d in reports.values()))
missing=[(m,l,t) for m in models for l in levels for t in details if (m,l,t) not in cells]
q,g=sorted(set(r["model"] for r in records))
assert q.startswith("qwen") and len(missing)==384
for tid,d in details.items():
    runs=[r for r in records if r["task_id"]==tid]
    hits=sum(r["correct"] for r in runs)
    d.update(n=len(runs),successes=hits,success_rate=hits/len(runs),
             effect="floor" if not hits else "ceiling" if hits==len(runs) else "mixed",
             steps=sum(r["steps"] for r in runs),cost_usd=round(sum(r["cost_usd"] for r in runs),12),
             interventions=sum(r["interventions"] for r in runs),errors=sum(r["errors"] for r in runs))
    for m in (q,g):
        for l in levels:
            r=cells.get((m,l,tid))
            d[m+" "+l]=int(r["correct"]) if r else ""
table("v1_task_audit.csv",list(details.values()))
table("v1_records.csv",records)
save("v1_verified_results.json",dict(raw=list(rows.values()),duplicate_copies=copies,
     unavailable_fields=["proposed actions","final actions","termination reason","reasoning tokens"],
     missing_by_model_condition_task=missing,reported_separately=reports))
print(Counter(d["effect"] for d in details.values()))
print("floors",[t for t,d in details.items() if d["effect"]=="floor"])
print("ceilings",[t for t,d in details.items() if d["effect"]=="ceiling"])
def summarize(group):
    return {k:sum(r[k] for r in group) for k in
            ["correct","steps","cost_usd","interventions","errors","recoveries","total_tokens"]}

stats=[]
def compare(source,m,groups):
    b=groups["L0"]
    for l,a in groups.items():
        stats.append(dict(source=source,model=m,level=l,**a,
            cost_reduction_pct=round(100*(1-a["cost_usd"]/b["cost_usd"]),4),
            step_reduction_pct=round(100*(1-a["steps"]/b["steps"]),4)))
for m in (q,g):
    groups={}
    for l in levels:
        group=[r for r in records if r["model"]==m and r["condition"]==l]
        if group:
            assert len(group)==32
            groups[l]=summarize(group)
            print(m,l,groups[l],"at cap",sum(r["steps"]==details[r["task_id"]]["cap"] for r in group),
                  "flips",[r["task_id"] for r in group if r["correct"]!=cells[m,"L0",r["task_id"]]["correct"]])
    compare("raw",m,groups)
    if m==q:
        pooled={l:[a] for l,a in groups.items()}
for p,d in reports.items():
    if "_results/" not in p:
        continue
    groups={}
    for l,a in d["conditions"].items():
        assert a["n_tasks"]==32
        groups[l]=dict(correct=a["n_correct"],steps=a["api_calls_total_steps"],
                       **{k:a[k] for k in ("cost_usd","interventions","errors","recoveries","total_tokens")})
        pooled[l].append(groups[l])
    compare(p,d["model"],groups)
compare("Qwen raw + three dedicated summaries","pooled",{l:summarize(v) for l,v in pooled.items()})
table("v1_efficiency.csv",stats)
print("L4",stats[-1],"baseline",stats[-5])
