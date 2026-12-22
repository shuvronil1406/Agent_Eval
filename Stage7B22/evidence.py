"""No network. Verify original seals, financial joins and public projections."""
from control import *
from collections import Counter
import statistics,math
from reports import summarize
def getdb():
    db=sqlite3.connect(PROJECT.as_uri()+"?mode=ro",uri=True)
    db.row_factory=sqlite3.Row
    db.execute("pragma query_only=1")
    history(db)
    return db
def summary_events(events):
    # Isolate simulation-only cost accumulator. Scientific counts from frozen function.
    series=[dict(e,simulated_usd="0",input_tokens=e.get("input_tokens") or 0,output_tokens=e.get("output_tokens") or 0)
        if e["event_type"]=="usage_recorded" else e for e in events]
    m=summarize(series)
    return {k:m[k] for k in "steps productive unique redundant exploratory invalid indeterminate failed interventions attempts recoveries unresolved rework violations premature appropriate_stop cause objective_success first_met_step timeline inference_ms execution_ms".split()}
def totals(rows):
    def add(key):
        return sum(r[key] for r in rows) if all(r.get(key)!=None for r in rows) else None
    return dict(requests=len(rows),admitted_nano=add("maximum"),posted_nano=sum(r.get("actual") or 0 for r in rows),
        expected_nano=add("expected_nano"),outstanding_nano=sum(r["maximum"] for r in rows if r["state"] in ("pending","uncertain")),
        reasoning_available=sum(r.get("reasoning_tokens")!=None for r in rows),
        truncated=sum(r.get("completion")=="length" for r in rows),refusals=sum(bool(r.get("refused")) for r in rows),
        empty=sum(not r["raw_action"].strip() for r in rows if "raw_action" in r),
        **{k:add(k) for k in ("input_tokens","output_tokens","total_tokens","reasoning_tokens","cached_tokens","cache_write_tokens")})
def lines(name,rows):
    (ROOT/name).write_bytes(b"".join(encode(r)+b"\n" for r in rows))
def export():
    check(not provider.permitted() and not (PRIVATE/"approved").exists(),"disabled")
    with closing(getdb()) as db:
        active=db.execute("select 1 from sqlite_master where name='unit722'").fetchone()
        if active:check(db.execute("select state from unit722").fetchone()[0]=="closed","active")
        grants=db.execute("select * from provider_grants join attempts722 using(id) where stage='7B.2.2' order by slot").fetchall() if active else []
        cells=db.execute("select * from cells722 order by position").fetchall() if active else []
        rows=[]
        for i,g in enumerate(grants,61):
            req=json.loads(g["meta"])
            check(g["slot"]==i and digest(req)==g["binding"] and g["maximum"]==req["maximum"]<=2000000,"request binding")
            r=json.loads(g["record"] or g["meta"])
            check(req["cell"]==CELLS[g["position"]-11]["cell_hash"],"cell")
            if g["state"]=="confirmed":
                check(g["actual"]==nano(r["reported_usd"])==r["independent_nano"]<=g["maximum"] and g["consumed"]==1,"charge")
                check(sha(g["generation"].encode())==r["generation_hash"],"generation")
                identity.validate(r["mapping"],[r["response_identity"],r["generation_identity"]],P)
            rows.append(dict(r,state=g["state"],actual=g["actual"]))
    lines("LIVE_REQUEST_RECORDS.jsonl",rows)
    lines("NATIVE_USAGE_RECORDS.jsonl",[{k:r.get(k) for k in "position slot decision cid level input_tokens output_tokens total_tokens reasoning_tokens cached_tokens cache_write_tokens latency_ms billing_wait_ms reported_usd independent_nano completion".split()} for r in rows])
    episodes=[]
    replay=[]
    for plan in CELLS[7:]:
        pos=plan["order"]
        current=[r for r in rows if r["position"]==pos]
        rec=dict(position=pos,task=plan["task"],config=plan["config"],level=plan["level"],status="unlaunched",objective_success=None,**totals(current))
        if pos-17<=len(cells):
            rec["status"]="interrupted"
            path=PRIVATE/f"ep{pos:02}"
            if cells[pos-18]["seal"]:
                original=port.runner.replay(path)
                check((path/"seal").read_text()==cells[pos-18]["seal"],"seal")
                h=original[0]
                check(h["mode"]=="live_pilot" and not h["simulated"] and h["cell_hash"]==plan["cell_hash"] and h["task_hash"]==plan["realization"] and h["condition"]==plan["level"] and original[1]["seed"]==206,"episode")
                check([x["payload_hash"] for x in original if x["event_type"]=="request_started"]==[x["payload"] for x in current],"requests")
                check(json.loads(cells[pos-18]["outcome"])==original[-3]["objective_success"],"objective")
                events=port.recording(path)
                replay.append(dict(position=pos,original_seal=cells[pos-18]["seal"],public_hash=digest(events),events=events))
                rec.update(summary_events(events))
                rec["status"]="complete" if rec["objective_success"] is not None else "censored"
                rec["parsed"]=sum(e["event_type"]=="action_parsed" and e["parse_error"] is None for e in events)
                rec["elapsed_s"]=round((events[-1]["monotonic_ns"]-h["monotonic_ns"])/1e9,3)
        if pos==25 and rec["status"]=="interrupted":
            raw=port.runner.replay(path,complete=False)
            check(len(raw)==43 and raw[-1]["event_type"]=="observation_generated" and raw[0]["cell_hash"]==plan["cell_hash"],"prefix")
            check([e["payload_hash"] for e in raw if e["event_type"]=="request_started"]==[r["payload"] for r in current],"prefix binding")
            ev=[port.public(e) for e in raw]
            save("PREFIX_25.json",dict(position=pos,sealed=False,source_sha256=sha((path/"events.jsonl").read_bytes()),public_hash=digest(ev),events=ev))
            rec.update(cause="KeyError before grant",steps=4,parsed=4,interventions=0,timeline=" -> ".join(e["target"] for e in ev if e["event_type"]=="action_executed"))
        if not current:
            for key in "input_tokens output_tokens total_tokens reasoning_tokens cached_tokens cache_write_tokens".split():rec[key]=None
        if rec["status"]=="censored":rec["premature"]=None
        episodes.append(rec)
    save("SEALED_REPLAY.json",replay)
    save("EPISODE_SUMMARIES.json",episodes)
    sums=totals(rows)
    left=sums["posted_nano"]+sums["outstanding_nano"]
    fin=dict(previous_admitted=57494540,previous_posted=10211220,total=sums,configurations={cid:totals([r for r in rows if r["cid"]==cid]) for cid in ("M5","M4")},
        integration_posted_usd="0.000166980",project_remaining_usd=usd(9400558968-left),pilot_remaining_usd=usd(989788780-left),
        pilot_admission_remaining_usd=usd(942505460-sums["admitted_nano"]),live_enabled=False)
    save("FINANCIAL_RECONCILIATION.json",fin)
    for r in episodes:print(r["position"],r["status"],r["objective_success"],r.get("timeline"),r.get("cause"),r.get("interventions"))
    print(fin)
if __name__=="__main__":export()


