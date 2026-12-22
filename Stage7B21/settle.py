from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/"Stage7B2"
sys.path.insert(0,str(OLD))
from evidence import *
import http.client,re
from email.utils import parsedate_to_datetime
BASE="ad3eeab2eb7230dbd71931781bf6b64643fe948f868b822a1159aaef5f9ef152"
def put(n,obj):
    p=HERE/n
    raw=json.dumps(obj,indent=2,sort_keys=True).encode()
    if not p.exists():p.write_bytes(raw)
    check(p.read_bytes()==raw,"immutable")
def original(db):
    history(db)
    check(sha((OLD/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==BASE,"base")
    check(tuple(db.execute("select state,cursor from unit72").fetchone())==("closed",14),"closed")
    r=db.execute("select * from attempts72 join provider_grants using(id) where slot=35").fetchone()
    x=json.loads(r["record"])
    check(r["state"]=="uncertain" and r["consumed"] and r["position"]==13 and r["actual"]==None and r["maximum"]==573680,"pending")
    check(sha(r["generation"].encode())==x["generation_hash"] and x["generation_hash"]=="b4c08e35f9c952eed618050f70e1c48bae5646475b726166f924304cb9e71d82","generation")
    check(json.loads((OLD/"LIVE_REQUEST_RECORDS.jsonl").read_bytes().splitlines()[-1])==dict(x,state="uncertain",actual=None),"snapshot")
    return r,x
def get(g,remaining):
    check(re.fullmatch("gen-[A-Za-z0-9_-]+",g),"identifier")
    key=provider.key()
    check(key,"auth")
    conn=http.client.HTTPSConnection("openrouter.ai",timeout=min(25,remaining))
    try:
        conn.request("GET","/api/v1/generation?id="+g,headers={"Authorization":"Bearer "+key})
        res=conn.getresponse()
        raw=res.read(1000000)
        check(key.encode() not in raw,"echo")
        retry=res.getheader("Retry-After")
        delay=0 if not retry else int(retry) if retry.isdigit() else max(0,parsedate_to_datetime(retry).timestamp()-time.time())
        return res.status,json.loads(raw,parse_float=Decimal)["data"] if res.status==200 else {},delay
    finally:conn.close()
def poll(bank,g,fetch=get,prior=0):
    h=sha(g.encode())
    while True:
        with bank.tx() as db:
            db.execute("create table if not exists polls721(h text,n integer,stamp real,primary key(h,n))")
            db.execute("create table if not exists replies721(h text,n integer,state text,delay real,primary key(h,n))")
            logs=list(db.execute("select * from polls721 left join replies721 using(h,n) where h=? order by n",(h,)))
            n=prior+len(logs)+1
            check(n<=5,"lookup limit")
            now=time.time()
            start=logs[0]["stamp"] if logs else now
            if logs:
                last=logs[-1]
                check(last["state"]=="pending","lookup closed")
                wait=max(0,last["stamp"]+max(2**(n-1),last["delay"])-now)
                check(now+wait<start+60,"window")
            else:wait=0
            check(now>=start and now<start+60,"window")
            if not wait:db.execute("insert into polls721 values(?,?,?)",(h,n,now))
        if wait:time.sleep(wait);continue
        status,data,delay=fetch(g,60+start-time.time())
        check(time.time()-start<=60,"window")
        if status==200:check(data.get("id")==g,"wrong generation")
        state="available" if status==200 and data.get("total_cost")!=None else "pending" if status in (200,404) else "permanent"
        with bank.tx() as db:db.execute("insert into replies721 values(?,?,?,?)",(h,n,state,delay+time.time()-now))
        if state=="available":return data
        check(state=="pending","lookup rejected")
def validate_bill(x,g,b):
    check(b.get("id")==g,"generation")
    rec=identity.project(b,"generation")
    identity.validate(x["mapping"],[x["response_identity"],rec],P)
    check(x["mapping"]["canonical"]==CELLS[2]["canonical"] and x["mapping"]["snapshot_sha256"]==sha(identity.SNAP.read_bytes()),"catalog")
    check(nano(b["total_cost"])==nano(x["reported_usd"])<=x["maximum"],"charge mismatch")
    for key,f in [("prompt","input_tokens"),("completion","output_tokens"),("reasoning","reasoning_tokens"),("cached","cached_tokens")]:
        count=b.get("native_tokens_"+key)
        if key in ("prompt","completion"):check(count!=None,"usage missing")
        if count!=None and x[f]!=None:check(count==x[f],"usage mismatch")
def append(db,r,obj):
    db.execute("create table if not exists settlement721(id text primary key,detail text)")
    raw=encode(obj).decode()
    db.execute("insert or ignore into settlement721 values(?,?)",(r["id"],raw))
    check(db.execute("select detail from settlement721 where id=?",(r["id"],)).fetchone()[0]==raw,"conflict")
def main():
    bank=Bank()
    with bank.tx() as db:
        r,x=original(db)
        if db.execute("select 1 from sqlite_master where name='settlement721'").fetchone() and db.execute("select 1 from settlement721").fetchone():return
    g=r["generation"]
    b=poll(bank,g,prior=4)
    obj=dict(slot=35,position=13,previous=BASE,original="uncertain",reserved=573680,independent_nano=nano(b["total_cost"]),identity=identity.project(b,"generation"),usage={k:b.get("native_tokens_"+k) for k in ("prompt","completion","reasoning","cached")},prior_lookup_upper_bound=4,new_lookups=1,original_cause="unknown")
    try:validate_bill(x,g,b);obj["state"]="confirmed"
    except Blocked as e:obj.update(state="hold",reason=str(e))
    with bank.tx() as db:
        append(db,r,obj);append(db,r,obj)
        check(db.execute("select count(*) from settlement721").fetchone()[0]==1,"duplicate")
    put("SETTLEMENT.json",obj)
    print(obj)
if __name__=="__main__":
    try:main()
    except Exception as e:print(str(e) if isinstance(e,Blocked) else type(e).__name__);sys.exit(1)
