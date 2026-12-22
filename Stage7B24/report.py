from analysis_block import *
from findings import lead,notes
def build():
    data=project()
    pairs=contrasts(data)
    check(len(data)==40 and len(pairs)==28,"pairs")
    audit(data,pairs)
    fin=readj(ROOT/"FINANCIAL_RECONCILIATION.json")
    with closing(getdb()) as db:
        carry(db)
        check(not db.execute("select 1 from sqlite_master where name='unit723'").fetchone(),"unexpected launch")
        logs=[dict(r) for r in db.execute("select slot,opened,deadline,cap,n,started,ended,kind,delay from windows724 join reads724 using(h) left join outcomes724 using(h,n) order by slot,n")] if db.execute("select 1 from sqlite_master where name='windows724'").fetchone() else []
    first=[]
    for x in data:
        if x["task"] not in ("C1-2","C1-3","C1-4"):continue
        i=next((i for i,f in enumerate(x["frames"]) if "expired" in f["visible_state"]),None)
        f=x["frames"][i] if i!=None else {}
        first.append(dict(task=x["task"],mode=x["config"],level=x["level"],position=x["position"],decision=i+1 if i!=None else None,observed="raw_action" in f,visible=f.get("visible_state"),retained=[h["visible_state"] for h in f.get("history",[])],proposal=f.get("raw_action"),controller=f.get("decision_kind"),executed=f.get("executed_action"),effect=f.get("public_delta"),objective=x["objective_success"],status=x["status"]))
    save("FIRST_AFTER_LOSS.json",first)
    fin.update(polling=logs,prior_admissions=[23695800,19815270,13983470,44311200],prior_charges=[5124600,1703720,51600,3047260,284040,15058620])
    save("FINANCIAL_RECONCILIATION.json",fin)
    units=[]
    for i in range(0,40,10):
        group=data[i:i+10]
        units.append(dict(task=group[0]["task"],positions=[i+1,i+10],counts=dict(Counter(x["status"] for x in group)),attempts=sum(x["requests"] for x in group),decisions=sum(x.get("steps",0) for x in group),met=sum(x["objective_success"] is True for x in group),missed=sum(x["objective_success"] is False for x in group),interventions=sum(x.get("interventions",0) for x in group)))
    save("UNIT_SUMMARIES.json",units)
    replay=[]
    for root in [ROOT.parent/"Stage7B1",OLD,PRIOR,PRE,ROOT]:
        replay.extend(dict(x,origin=root.name) for x in readj(root/"SEALED_REPLAY.json"))
    replay.append(dict(readj(PRE/"PREFIX_25.json"),origin=PRE.name))
    replay.sort(key=lambda x:x["position"])
    save("COMBINED_REPLAY.json",replay)
    origin=dict(previous_manifests=[PREV,PREVIOUS,LAST,PREHASH,HOLD],replay_sha256=sha((ROOT/"COMBINED_REPLAY.json").read_bytes()),pilot=PLAN)
    payload=dict(data=[{k:v for k,v in r.items() if not k.endswith("_nano")} for r in data],pairs=pairs,resources=resources(data),lead=lead,notes=notes,first=first,origin=origin)
    html=(ROOT/"template.html").read_text(encoding="utf-8-sig").replace("PAYLOAD",json.dumps(payload,ensure_ascii=False).replace("<",r"\u003c"))
    (ROOT/"C1_BEHAVIORAL_REPORT.html").write_bytes(html.encode())
    (ROOT/"ANALYSIS.md").write_bytes(("# C1 | Sequence behavior\n\n"+"\n\n".join([lead]+notes)+"\n").encode())
if __name__=="__main__":build()

