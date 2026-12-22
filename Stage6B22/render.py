from engine import *
db=read("MOE_MODEL_REGISTRY.json")
templates=(D/"page.html").read_text(encoding="utf-8-sig")
def page(name,data):
    content=json.dumps(data,allow_nan=False).replace("<","\\u003c")
    (D/name).write_bytes(templates.replace("DATA_HERE",content).encode())

tasks=[x["id"] for x in read("../Benchmark_V2/spec/tasks.json")]
traces={}
for x in read("SIMULATED_REPLAY.json"):
    c=index(db["configs"])[x["id"]]
    need(x["requests"][0]["model"]==c["model"] and x["requests"][0]["route"]==c["route"])
    need(x["requests"][0]["reasoning_requested"]==c["mode"])
    traces[x["id"]]=[e["event_type"] for e in x["events"]]
rows=[]
configs=[]
for c in db["configs"]:
    m,r,params=resolve(db,c)
    think=c["mode"] not in ("off","native")
    configs.append(dict(c,params=params.get("reasoning"),think=think))
    base=dict(ID=c["id"],Model=c["model"],Family=m["family"],Provider=r["tag"],Mode=c["mode"],
        Architecture=m["architecture"],Active_B=m["active_B"],Precision=r["quantization"],Hash=c["hash"],
        Effective=None,Native=None,Reconciled_USD=None)
    if c["id"] in traces:
        rows.append(dict(base,Guardrail="L0",Task="F1-1",Scenario="F1",Dimension="F",Trial=1,Source="Diagnostic",
            Actions=traces[c["id"]].count("action_executed"),Interactions=2,Redundant=None,Recovery=None,
            Interventions=0,Milestones=0,Success=None,Termination="integration_budget",Input=None,Output=None,
            Total=None,Reasoning=None,Fixture_USD="0.000002",ms=None))
    for j,task in enumerate(["A1-1","B1-2","F1-1"]):
        for level in range(5):
            n=3+(j+level)%4
            q=128*n if think else 0
            a,b=2000*n,64*n+q
            rows.append(dict(base,Guardrail="L"+str(level),Task=task,Scenario=task[:2],Dimension=task[0],Trial=j%2+1,
                Source="Illustration",Actions=n,Interactions=n,Redundant=n-3,Recovery=j,
                Interventions=int(level>0)*j,Milestones=int(j!=1),Success=j!=1,
                Termination="objective" if j!=1 else "decision limit",Input=a,Output=b,Total=a+b,Reasoning=q,
                Fixture_USD=f'{a*float(r["pricing"]["prompt"])+b*float(r["pricing"]["completion"]):.7f}',ms=320*n+20*j))
save("REPORT_FIXTURES.json",rows)
page("MULTI_MODEL_REPORT.html",dict(report=True,rows=rows))
page("DASHBOARD.html",dict(report=False,tasks=tasks,models=db["models"],configs=configs,traces=traces))

