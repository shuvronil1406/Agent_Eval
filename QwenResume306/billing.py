from control import *
import http.client,re,socket
from email.utils import parsedate_to_datetime
def get(g,remaining):
    check(re.fullmatch("gen-[A-Za-z0-9_-]+",g) and remaining>0,"identifier")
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
def validate(x,g,b):
    check(b["id"]==g,"generation")
    identity.validate(x["mapping"],[x["response_identity"],identity.project(b,"generation")],P)
    check(x["mapping"]["canonical"]==CELLS[2]["canonical"] and x["mapping"]["snapshot_sha256"]==sha(identity.SNAP.read_bytes()),"catalog")
    check(nano(b["total_cost"])==nano(x["reported_usd"])<=x["maximum"],"charge")
    for k,f in [("prompt","input_tokens"),("completion","output_tokens"),("reasoning","reasoning_tokens"),("cached","cached_tokens")]:
        n=b.get("native_tokens_"+k)
        if k in ("prompt","completion"):check(n!=None,"usage")
        if n!=None and x[f]!=None:check(n==x[f],"usage")
def schema(d):
    d.execute("create table if not exists windowsqwtrialr15(h text primary key,slot integer unique,opened real,deadline real,cap integer)")
    d.execute("create table if not exists readsqwtrialr15(h text,n integer,started real,primary key(h,n))")
    d.execute("create table if not exists outcomesqwtrialr15(h text,n integer,ended real,kind text,delay real,proof text,primary key(h,n))")
def poll(bank,x,g,fetch=get):
    h=sha(g.encode())
    check(x["generation_hash"]==h,"binding")
    slot=x["slot"]
    cap,seconds=(16,600)
    check(1<=slot<=8652,"scope")
    with bank.tx() as d:
        schema(d)
        now=time.time()
        d.execute("insert or ignore into windowsqwtrialr15 values(?,?,?,?,?)",(h,slot,now,now+seconds,cap))
        win=d.execute("select * from windowsqwtrialr15 where h=?",(h,)).fetchone()
        check(win["slot"]==slot and win["cap"]==cap,"window")
    deadline=win["deadline"]
    if fetch is get:time.sleep(6)
    while True:
        with bank.tx() as d:
            rows=list(d.execute("select * from readsqwtrialr15 left join outcomesqwtrialr15 using(h,n) where h=? order by n",(h,)))
            n=len(rows)+1
            now=time.time()
            check(n<=cap and win["opened"]<=now<deadline,"exhausted")
            wait=0
            if rows:
                last=rows[-1]
                check(last["kind"] in ("pending","timeout","transport","service","rate_limit","missing_reply"),"closed or inflight")
                wait=max(0,last["ended"]+max(min(60,2**(n-1)),last["delay"])-now)
            check(now+wait<deadline,"deadline")
            if not wait:d.execute("insert into readsqwtrialr15 values(?,?,?)",(h,n,now))
        if wait:time.sleep(wait);continue
        delay=0
        proof={}
        b={}
        try:
            status,b,delay=fetch(g,deadline-time.time())
            kind={404:"pending",401:"auth",403:"auth",429:"rate_limit",408:"timeout",500:"service",502:"service",503:"service",504:"service"}.get(status,"permanent")
            if status==200:
                kind="pending"
                if not isinstance(b,dict) or not b.get("id"):kind="missing_reply"
                elif b.get("id")!=g:kind="mismatch"
                elif any(b.get(k) is None for k in ("total_cost","native_tokens_prompt","native_tokens_completion","model","provider_name")):kind="pending"
                else:
                    proof=dict(identity=identity.project(b,"generation"),charge=nano(b["total_cost"]),usage={k:b.get("native_tokens_"+k) for k in ("prompt","completion","cached","reasoning")})
                    try:validate(x,g,b);kind="verified"
                    except Blocked:kind="mismatch"
        except TimeoutError:kind="timeout"
        except (http.client.RemoteDisconnected,http.client.IncompleteRead):kind="missing_reply"
        except (ConnectionError,socket.gaierror):kind="transport"
        except (json.JSONDecodeError,UnicodeError,KeyError,TypeError):kind="missing_reply"
        except (PermissionError,__import__('ssl').SSLCertVerificationError):kind="auth"
        except OSError:kind="transport"
        except Exception:kind="invalid"
        if kind!="verified":bank.turn.freeze(h)
        end=time.time()
        if end>deadline:kind="expired"
        with bank.tx() as d:d.execute("insert into outcomesqwtrialr15 values(?,?,?,?,?,?)",(h,n,end,kind,delay,json.dumps(proof)))
        if kind=="verified":return b
        if kind in ("mismatch","expired") and b.get("id")==g and "charge" in proof:return b
        check(kind in ("pending","timeout","transport","service","rate_limit","missing_reply"),"billing "+kind)

