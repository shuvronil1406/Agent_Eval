from billing import *
PRIOR=ROOT.parent/"Stage7B21"
HASH="5622862ceb4e9820b6e36493b86586e7a636b95931800bb71706aa63d7b08e4a"
def verify_prior(d):
    check(sha((PRIOR/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==HASH,"identity")
    check(tuple(d.execute("select state,cursor from unit721").fetchone())==("closed",18),"cursor")
    check(d.execute("select count(*) from settlement721 join attempts72 using(id) where slot=35").fetchone()[0]==d.execute("select count(*) from settlement721").fetchone()[0]==1,"previous")
    rows=list(d.execute("select * from attempts721 join provider_grants using(id) order by slot"))
    check(len(rows)==25 and sum(q["maximum"] for q in rows)+43511070==57494540 and sum(q["actual"] or 0 for q in rows)+6879920==9927180,"carry")
    r=rows[-1];x=json.loads(r["record"])
    check(r["consumed"] and r["slot"]==60 and r["state"]=="uncertain" and r["actual"]==None and r["maximum"]==571780 and digest(json.loads(r["meta"]))==r["binding"],"attempt")
    check(x["cell"]==CELLS[6]["cell_hash"] and x["position"]==17 and x["cid"]=="M5" and x["level"]=="L2" and nano(x["reported_usd"])==284040,"cell")
    check(dict(x,state="uncertain",actual=None)==json.loads((PRIOR/"LIVE_REQUEST_RECORDS.jsonl").read_bytes().splitlines()[-1]),"response")
    h=x["generation_hash"]
    check(h==sha(r["generation"].encode()) and d.execute("select count(*) from provider_grants where generation=?",(r["generation"],)).fetchone()[0]==1,"id")
    logs=list(d.execute("select n,state,stamp from polls721 left join replies721 using(h,n) where h=? order by n",(h,)))
    check([(q[0],q[1]) for q in logs]==[(1,"pending"),(2,"pending"),(3,None)] and time.time()>logs[0][2]+60,"history")
    return r,x,[tuple(q) for q in logs]
def append(d,r,obj):
    d.execute("create table if not exists settlement722(id text primary key,detail text)")
    raw=encode(obj).decode()
    d.execute("insert or ignore into settlement722 values(?,?)",(r["id"],raw))
    check(d.execute("select detail from settlement722 where id=?",(r["id"],)).fetchone()[0]==raw,"conflict")
def main():
    bank=Bank()
    with bank.tx() as d:
        r,x,logs=verify_prior(d)
        if d.execute("select 1 from sqlite_master where name='settlement722'").fetchone() and d.execute("select 1 from settlement722").fetchone():return
    g=r["generation"]
    b=poll(bank,x,g)
    validate(x,g,b)
    with bank.tx() as d:
        a=d.execute("select * from outcomes722 where h=? order by n desc",(x["generation_hash"],)).fetchone()
        check(a["kind"]=="verified","invalid")
        obj=dict(slot=60,position=17,original="uncertain",reserved=571780,prior=HASH,history=logs,review_reads=a["n"],state="confirmed",**json.loads(a["proof"]))
        append(d,r,obj);append(d,r,obj)
        check(d.execute("select count(*) from settlement722").fetchone()[0]==1,"duplicate")
    save("SETTLEMENT.json",obj)
    print(obj)
if __name__=="__main__":main()
