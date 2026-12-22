from control import *
import http.client,re
from email.utils import parsedate_to_datetime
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
        with bank.tx() as db:db.execute("insert into replies721 values(?,?,?,?)",(h,n,state,max(delay,2**n)+time.time()-now))
        if state=="available":return data
        check(state=="pending","lookup rejected")

