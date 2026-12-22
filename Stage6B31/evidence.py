"""Offline export. No network, no ledger writes."""
from continue_live import *
import statistics
def project(x):
    hidden={"id","parent","response_id","generation_hash","request_id","reservation_id","event_id","attempt_id","run_id","grant","experiment_id"}
    if isinstance(x,dict):return {k:project(v) for k,v in x.items() if k not in hidden}
    if isinstance(x,list):return [project(v) for v in x]
    return x
def lines(n,rows):
    (ROOT/n).write_bytes(b"".join(encode(project(x))+b"\n" for x in rows))
def export():
    events=port.recording(PRIVATE/"episode")
    check(events[-1]["event_type"]=="run_completed" and events[-3]["objective_success"] is True,"result")
    check([x["decision_kind"] for x in events if x["event_type"]=="guardrail_decision"]==["allow","allow"],"guard")
    check(all(not e["simulated"] for e in events),"mode")
    with closing(sqlite3.connect(PROJECT.as_uri()+"?mode=ro",uri=True)) as db:
        db.row_factory=sqlite3.Row
        check(all(db.execute("select phase from "+name).fetchone()[0]=="closed" for name in ("seq63","seq631")),"active")
        grants=db.execute("select * from provider_grants join slots63 using(id) where scope='actual' order by slot").fetchall()
        check(len(grants)==4 and sum(g["maximum"] for g in grants)==40000000,"limits")
        resolution=json.loads(db.execute("select evidence from resolution631 where id=?",(grants[0]["id"],)).fetchone()[0])
        check(resolution==json.loads((ROOT/"LEDGER_DISCREPANCY_RESOLUTION.json").read_bytes()),"resolution")
        rows=[json.loads(g["record"]) for g in grants]
        check(sha(json.dumps(rows[0],sort_keys=True).encode())==resolution["original_record_sha256"],"changed")
        for i,(g,row) in enumerate(zip(grants,rows)):
            check(g["actual"]==nano(row["reported_usd"])==row["independent_nano"] and g["consumed"]==1,"cost")
            check(g["state"]==("confirmed" if i else "discrepancy"),"state")
            if i:
                records=[json.loads(x[0]) for x in db.execute("select data from identities631 where slot=?",(i+1,))]
                check(len(records)==2,"capture")
                identity.validate(row["mapping"],records,P)
    rows[0].update(response_identity=None,original_discrepancy_resolved=True,prior_stage=True)
    lines("LIVE_REQUEST_RECORDS.jsonl",rows)
    lines("NATIVE_USAGE_RECORDS.jsonl",[{k:r[k] for k in "slot step cid input_tokens output_tokens total_tokens reasoning_tokens cached_tokens cache_write_tokens latency_ms reported_usd".split()} for r in rows])
    save("REPLAY.json",project(events))
    amounts=[g["actual"] for g in grants]
    total=sum(amounts)
    save("CONTINUATION_AUTHORIZATION.json",dict(authorization="6B.3.1 sections 4 and 6",old_consumed=True,
        previous_attempts=1,previous_reserved_usd="0.01",maximum_additional=9,additional_attempts=3,
        retries=0,unused_slots_retired=6,stage="closed",live_enabled=False,authorized_remaining_usd="0"))
    save("FINANCIAL_RECONCILIATION.json",dict(requests=4,actual_usd=usd(total),additional_usd=usd(sum(amounts[1:])),
        episode_usd=usd(sum(amounts[2:])),mean_usd=usd(total//4),median_usd=usd(int(statistics.median(amounts))),
        estimated_usd=usd(sum(r["expected_nano"] for r in rows)),exposure_usd=usd(sum(r["exposure_nano"] for r in rows)),
        admitted_usd=usd(40000000),retired_capacity_usd="0.06",tranche_unspent_usd=usd(100000000-total),
        project_remaining_usd=usd(9410937168-total),integration_remaining_usd=usd(500000000-total),
        protected_usd="1.41",unallocated_usd="0.000937168",pilot_usd="1",principal_usd="5",repeat_usd="1.50",
        pending_usd="0",uncertain_usd="0",ledger_closed=True,resolution_adjustment_usd="0"))
    print(len(events),"events verified",usd(total))
if __name__=="__main__":export()

