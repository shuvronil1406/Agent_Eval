from control import *
def prefix():
    folder=PRE/".private"/"ep25"
    ev=port.runner.replay(folder,complete=False)
    proof=json.loads((PRE/"PREFIX_25.json").read_bytes())
    check(len(ev)==43 and ev[-1]["event_type"]=="observation_generated" and not (folder/"seal").exists() and not (folder/"private/receipts.json").exists(),"unsealed")
    check(proof["events"]==[port.public(e) for e in ev] and digest(proof["events"])==proof["public_hash"] and sha((folder/"events.jsonl").read_bytes())==proof["source_sha256"],"digest")
    check(all(sum(e["event_type"]==k for e in ev)==4 for k in ["request_started","response_received","action_executed","state_changed"]),"prefix")
    return dict(position=25,cursor=25,closed=True,objective=None,sealed=False,events=43,dispatched=4,next_unlaunched=26,source=proof["source_sha256"],public=proof["public_hash"],previous=PREHASH,classification="operational interruption before fifth grant")
def verify(create=False):
    check(sha((PRE/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==PREHASH,"prior")
    doc=prefix()
    with Bank().tx() as db:
        history(db);carry(db)
        check(tuple(db.execute("select count(*),count(actual),count(distinct generation) from attempts722 join provider_grants using(id) join dispatch722 using(id) where position=25").fetchone())==(4,4,4),"grant")
        check(db.execute("select max(position) from cells722").fetchone()[0]==25 and [r[0] for r in db.execute("select pos from seals722")]==[20],"cursor")
        for t in ("settlement721","settlement722"):check(db.execute("select count(*) from "+t).fetchone()[0]==1,"settled")
        if create:
            db.execute("create table if not exists disposition723(position integer primary key,detail text)")
            db.execute("insert or ignore into disposition723 values(25,?)",(encode(doc).decode(),))
        check([json.loads(r[0]) for r in db.execute("select detail from disposition723")]==[doc],"disposition")
    if create and not (ROOT/"INTERRUPTION_25.json").exists():save("INTERRUPTION_25.json",doc)
    check(json.loads((ROOT/"INTERRUPTION_25.json").read_bytes())==doc,"disposition")
if __name__=="__main__":verify(True)
