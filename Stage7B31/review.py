from window import *
B3=ROOT.parent/"Stage7B3"
HASH="eadd2a808487c28e17bf3b112b721732f6999defb8cea8102acaf34d174a9bf1"
def prior(d):
    previous(d)
    check(sha((B3/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==HASH,"drift")
    check(tuple(d.execute("select cursor,state from unit73").fetchone())==(121,"closed"),"cursor")
    check(tuple(d.execute("select max(position),count(*) from cells73").fetchone())==(121,81),"prior")
    check(json.loads(d.execute("select detail from seals73 where pos=120").fetchone()[0])==json.loads((B3/"CHECKPOINT_120.json").read_bytes()),"checkpoint")
    rows=list(d.execute("select * from attempts73 join provider_grants using(id) order by slot"))
    check(len(rows)==440 and sum(q["maximum"] for q in rows)==319594840 and sum(q["actual"] or 0 for q in rows)==84793260 and all(q["state"]=="confirmed" for q in rows[:-1]),"audit")
    check(d.execute("select count(*) from dispatch73").fetchone()[0]==439 and sum(q['position']==121 for q in rows)==6,"dispatch")
    r=rows[-1];x=json.loads(r["record"])
    check(r["consumed"] and r["slot"]==440 and r["state"]=="uncertain" and r["actual"]==None and r["maximum"]==1191940 and digest(json.loads(r["meta"]))==r["binding"],"attempt")
    check(x["position"]==121 and x["cid"]=="M4" and x["level"]=="L2" and nano(x["reported_usd"])==164440 and json.loads(x["raw_action"])["target"]=="#art","cell")
    receipt=d.execute("select generation,record from receipts73 where id=?",(r['id'],)).fetchone()
    check(receipt[0]==r["generation"] and json.loads(receipt[1])['raw_action']==x['raw_action'] and not d.execute("select 1 from dispatch73 where id=?",(r['id'],)).fetchone(),"receipt")
    h=x["generation_hash"]
    check(h==sha(r["generation"].encode()) and d.execute("select count(*) from provider_grants where generation=?",(r["generation"],)).fetchone()[0]==1,"id")
    logs=list(d.execute("select n,kind,ended,deadline from windows73 join outcomes73 using(h) where h=? order by n",(h,)))
    check([(q[0],q[1]) for q in logs]==[(i,"pending") for i in range(1,9)] and time.time()>logs[0][3],"history")
    return r,x,[tuple(q) for q in logs]
def append(d,r,obj):
    d.execute("create table if not exists settlement731(id text primary key,detail text)")
    raw=encode(obj).decode()
    d.execute("insert or ignore into settlement731 values(?,?)",(r["id"],raw))
    check(d.execute("select detail from settlement731 where id=?",(r["id"],)).fetchone()[0]==raw,"conflict")
def main():
    bank=Bank()
    with bank.tx() as d:
        r,x,logs=prior(d)
        if d.execute("select 1 from sqlite_master where name='settlement731'").fetchone() and d.execute("select 1 from settlement731").fetchone():return
        check(not d.execute("select 1 from sqlite_master where name='unit731'").fetchone(),"authority")
    g=r["generation"]
    try:
        b=poll(bank,x,g)
        validate(x,g,b)
    finally:
        with bank.tx() as d:
            audit=[dict(q) for q in d.execute("select opened,deadline,n,started,ended,kind,proof from windows731review join reads731review using(h) left join outcomes731review using(h,n) order by n")]
        save("REVIEW.json",dict(original=logs,additional=audit,position=121,slot=440,prior=HASH,live_enabled=False))
    with bank.tx() as d:
        a=audit[-1]
        check(a["kind"]=="verified","invalid")
        obj=dict(slot=440,position=121,original="uncertain",reserved=1191940,prior=HASH,review_reads=a["n"],state="confirmed",**json.loads(a["proof"]))
        append(d,r,obj);append(d,r,obj)
        check(d.execute("select count(*) from settlement731").fetchone()[0]==1,"duplicate")
    save("SETTLEMENT.json",obj)
    print(obj)
if __name__=="__main__":main()
