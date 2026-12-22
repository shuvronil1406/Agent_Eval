from control import *
def prefix():
    folder=PRE/".private"/"ep25"
    ev=port.runner.replay(folder,complete=False)
    proof=json.loads((PRE/"PREFIX_25.json").read_bytes())
    check(len(ev)==43 and ev[-1]["event_type"]=="observation_generated" and not (folder/"seal").exists() and not (folder/"private/receipts.json").exists(),"unsealed")
    check(proof["events"]==[port.public(e) for e in ev] and digest(proof["events"])==proof["public_hash"] and sha((folder/"events.jsonl").read_bytes())==proof["source_sha256"],"digest")
    check(all(sum(e["event_type"]==k for e in ev)==4 for k in ["request_started","response_received","action_executed","state_changed"]),"prefix")
    return dict(position=25,cursor=25,closed=True,objective=None,sealed=False,events=43,dispatched=4,next_unlaunched=26,source=proof["source_sha256"],public=proof["public_hash"],previous=PREHASH,classification="operational interruption before fifth grant")
def verify():
    check(sha((PRE/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==PREHASH,"prior")
    doc=prefix()
    with Bank().tx() as db:
        history(db);carry(db)
        check(tuple(db.execute("select count(*),count(actual),count(distinct generation) from attempts722 join provider_grants using(id) join dispatch722 using(id) where position=25").fetchone())==(4,4,4),"grant")
        check(db.execute("select max(position) from cells722").fetchone()[0]==25 and [r[0] for r in db.execute("select pos from seals722")]==[20],"cursor")
        for t in ("settlement721","settlement722"):check(db.execute("select count(*) from "+t).fetchone()[0]==1,"settled")
        check([json.loads(r[0]) for r in db.execute("select detail from disposition723")]==[doc],"disposition")
    check(json.loads((BLOCKED/"INTERRUPTION_25.json").read_bytes())==doc,"disposition")
    check(not (BLOCKED/".private").exists() and sha((BLOCKED/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==HOLD,"blocked")
    with closing(sqlite3.connect(PROJECT.as_uri()+"?mode=ro",uri=True)) as db:
        check(not db.execute("select 1 from sqlite_master where name='unit723'").fetchone(),"prior authority")
        db.row_factory=sqlite3.Row
        rows=carry(db)
        totals=[sum(r["position"]==i for r in rows) for i in range(11,26)]
        check(sum(totals[:10])==82 and sum(totals[10:])==40 and totals[-1]==4,"position totals")
    return dict(previous_manifest=HOLD,disposition=sha((BLOCKED/"INTERRUPTION_25.json").read_bytes()),prefix=doc,positions_11_25=totals)
if __name__=="__main__":save("PRIOR_REFERENCE.json",verify())
