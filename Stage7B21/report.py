from analysis_block import *
lead="After Gold, M4 chose recall and M5 chose reset at L1. Both reached the decision cap. At L3 and L4, the controller replaced M4’s recall proposals with early finishes. All five scored C1-4 episodes missed the objective."
notes=[
"Persistent cue · In C1-1 all ten episodes executed Gold, Red, Blue and finish. Three productive actions each, no intervention and no tracked recovery opportunity. C1-2 would remove the cue after two colors and C1-3 after one. Neither was reached. Their scheduled rows remain visible.",
"Restricted history · C1-4 exposed the recall control from decision 1. After Gold, both the current screen and the single retained frame masked the signal. At L1 the first action difference between modes was decision 2. M4 recalled the sequence, saw Gold Red Blue with one slot filled, then clicked Gold again. M5 reset three times, recalled at decision 5, saw zero filled slots, clicked Gold and returned to reset. Each had one productive action in 12. M5 had seven more redundant operations. Neither had an unsuccessful dispatch.",
"Information and progress · Across the five scored C1-4 episodes, 13 executed recalls included seven exploratory, three redundant and three indeterminate actions. None advanced the correct prefix or counted as a linked recovery. At M4/L2 the four final recalls comprised one exploratory and three redundant actions. This sequence required no repeated colors. M4/L1 and L2 recorded four and two linked corrective attempts respectively, with two and one rework steps. Neither of two tracked obligations resolved. The remaining three episodes had no opportunity, so their recovery rates are unavailable.",
"Controller effects · M4/L3 proposed recall again at decision 3. L3 substituted wait on a repetition trigger. The cue expired, M4 reset and clicked Red, then proposed recall. The step threshold forced finish at decision 6. M4/L4 executed Gold, recall, Gold, recall. The controller replaced another recall with finish at decision 5. These shorter unsuccessful trajectories establish neither efficiency gains nor prevented errors. The frozen action serializer retains source=model on replacements. Attribution here uses the guard decision, substitution and browser receipt together.",
"Missing endpoints · Position 13 (M4/L0) executed Gold, recall, Gold and seven more recalls. Position 17 (M5/L2) executed Gold. The next recall response in each was withheld before parsing. Settlement did not retroactively execute or score position 13. Position 17 remains on operational hold. Across positions 1–40, 15 scored, two censored and 23 unlaunched. No structural exclusions. No new ten-cell checkpoint was reached.",
"Matched results · Seven C1-1 contrasts preserved success. C1-4 L1 preserved failure across modes. Across eight available pairs, zero gains and zero losses. Twenty pairs are unavailable. Both L4 minus L0 contrasts for C1-4 lack scored endpoints. M5 minus M4 is unavailable there at L0, L2, L3 and L4. The 14 comparisons for C1-2 and C1-3 lack observations.",
"Resources · C1-4 M4 and M5 had 46 and 14 responses across unequal exposure. All 58 released actions parsed, with no empty or length-truncated responses. Across the matched L1 pair M5 used 1,776 more completion tokens, including 1,752 reasoning tokens, and 6.705 more seconds of summed inference latency. The objective remained unmet.",
"Methods · We used a frozen execution order for a descriptive single-scenario pilot with one trial per cell and seed 206. Each episode began in a fresh Chromium context with an isolated evaluator. Qwen3.5 35B A3B received only the fixed instructions and public observation with variant-specific history. We recorded the visible response, parse, assigned external controller decision, browser execution and independent objective separately. We analyzed scored endpoints in scheduled matched pairs and retained operationally censored prefixes separately. M4 ran first for C1-4 and M5 first for C1-1. Order, limited exposure and the joint history and recall manipulation preclude isolating recall effects or drawing conclusions about cognition.",
"Billing hold · The original charge was independently confirmed once. The continuation posted $0.003047260 and retains $0.000571780 against the unconfirmed second response at position 17. Scheduling is closed at cursor 18."
]
def build():
    data=project()
    pairs=contrasts(data)
    check(len(data)==40 and len([p for p in pairs if p["paired"]])==8,"pairs")
    audit(data,pairs)
    fin=readj(ROOT/"FINANCIAL_RECONCILIATION.json")
    with closing(getdb()) as db:
        carry(db)
        logs=[dict(slot=r["slot"],lookup=r["n"],state=r["state"] or "no recorded result") for r in db.execute("select * from polls721 left join replies721 using(h,n) join (select slot,json_extract(record,'$.generation_hash') as h from attempts721) using(h) order by slot,n")]
    fin.update(polling=logs,hold=dict(slot=60,position=17,reported_nano=284040,independent=None,held_nano=571780),prior_admissions=[23695800,19815270],prior_charges=[5124600,1703720,51600])
    save("FINANCIAL_RECONCILIATION.json",fin)
    units=[]
    for i in range(0,40,10):
        group=data[i:i+10]
        units.append(dict(task=group[0]["task"],positions=[i+1,i+10],counts=dict(Counter(x["status"] for x in group)),attempts=sum(x["requests"] for x in group),decisions=sum(x.get("steps",0) for x in group),met=sum(x["objective_success"] is True for x in group),missed=sum(x["objective_success"] is False for x in group),interventions=sum(x.get("interventions",0) for x in group)))
    save("UNIT_SUMMARIES.json",units)
    replay=[]
    for root in [ROOT.parent/"Stage7B1",OLD,ROOT]:
        replay.extend(dict(x,origin=root.name) for x in readj(root/"SEALED_REPLAY.json"))
    save("COMBINED_REPLAY.json",replay)
    origin=dict(previous_manifests=[PREV,PREVIOUS],replay_sha256=sha((ROOT/"COMBINED_REPLAY.json").read_bytes()),pilot=PLAN)
    payload=dict(data=[{k:v for k,v in r.items() if not k.endswith("_nano")} for r in data],pairs=pairs,resources=resources(data),lead=lead,notes=notes,origin=origin)
    html=(ROOT/"template.html").read_text(encoding="utf-8-sig").replace("PAYLOAD",json.dumps(payload,ensure_ascii=False).replace("<",r"\u003c"))
    (ROOT/"C1_BEHAVIORAL_REPORT.html").write_bytes(html.encode())
    (ROOT/"ANALYSIS.md").write_bytes(("# C1 | Sequence behavior\n\n"+"\n\n".join([lead]+notes)+"\n").encode())
if __name__=="__main__":build()

