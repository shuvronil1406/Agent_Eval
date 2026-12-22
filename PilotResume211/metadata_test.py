from test_unit import *
from boundary import refresh,Fault
from copy import deepcopy
import ssl
m,_=Fake().metadata()
valid=dict(key=dict(limit=None,limit_remaining=None,usage=0,effective_budget=None,budgets=[]),credits=dict(total_credits=2,total_usage=0),catalog=[dict(m["catalog"],reasoning=m["reasoning"])],endpoint=dict(endpoints=m["routes"]))
def reply(data,code=200,delay=0):return code,encode({"data":data}),delay
def exercise():
    tests=[]
    def case(label,seq,expected=None,name="key"):
        clock=[100.]
        records=[]
        def fake(n,t):
            if n!=name:return reply(valid[n])
            item=seq.pop(0)
            if isinstance(item,Exception):raise item
            if type(item)==int:return item,b"",0
            return item
        def snooze(n):clock[0]+=n
        with patch.object(time,"time",lambda:clock[0]),patch.object(time,"sleep",snooze):
            try:
                result=provider.acquire(tuple(valid),fake,records.append)
                assert expected==None,label
            except provider.Failure as exc:
                assert exc.category==expected,(label,exc.category)
                result=None
        assert not seq and "PRIVATE_TEST" not in str(records),label
        tests.append(dict(case=label,outcome=expected or "ok",attempts=[r["category"] for r in records if r["endpoint"]==name]))
        return result
    key=valid["key"]
    good=reply(key)
    case("explicit unlimited",[good])
    case("finite limit",[reply(dict(key,limit=2,limit_remaining=1))])
    for field in ("limit","limit_remaining","usage","effective_budget"):
        case("absent "+field,[reply({k:v for k,v in key.items() if k!=field})],"missing")
    for k,v,outcome in [("usage",None,"null"),("usage",False,"type"),("usage",-1,"invalid_amount"),("limit",1,"contradiction"),("effective_budget",{},"missing"),("effective_budget",dict(remaining_usd=0),"insufficient")]:
        case(k+" "+outcome,[reply(dict(key,**{k:v}))],outcome)
    case("zero",[reply(dict(key,limit=0,limit_remaining=0))],"insufficient")
    case("partial concurrent credits failure",[reply(dict(total_usage=0))],"missing","credits")
    import errno,http.client
    case("transient unreachable",[OSError(errno.ENETUNREACH,"PRIVATE_TEST"),good])
    case("non-network OS error",[OSError(errno.EIO,"PRIVATE_TEST")],"os_error")
    case("protocol failure",[http.client.BadStatusLine("PRIVATE_TEST")],"protocol")
    case("auth",[401],"authentication")
    case("scope",[403],"authorization_scope")
    case("permanent",[400],"http")
    case("certificate",[ssl.SSLError("PRIVATE_TEST")],"tls")
    case("internal",[RuntimeError("PRIVATE_TEST")],"adapter")
    case("invalid JSON",[(200,b"PRIVATE_TEST",0)],"invalid_json")
    case("missing model",[reply([])],"unsupported","catalog")
    case("malformed route",[reply(dict(endpoints=None))],"null","endpoint")
    case("expiry during backoff",[(429,b"",57),503],"service")
    case("retry after too long",[(429,b"",65)],"rate_limit")
    case("network exhaustion",[ConnectionError("PRIVATE_TEST")]*3,"network")
    case("service exhaustion",[503]*3,"service")
    case("transient recovery",[TimeoutError(),408,good])
    case("429 recovery",[(429,b"",6),good])
    case("partial then recovered",[503,reply(valid["credits"])],None,"credits")
    case("timeout exhaustion",[TimeoutError()]*3,"timeout")
    case("empty balance",[reply(dict(total_usage=2,total_credits=2))],"insufficient","credits")
    records=[]
    counts={n:0 for n in valid}
    def batch(n,t):
        counts[n]+=1
        if n in ("key","catalog") and counts[n]==1:raise ConnectionError("PRIVATE_TEST")
        return reply(valid[n])
    provider.acquire(tuple(valid),batch,records.append)
    assert counts==dict(key=2,catalog=2,credits=1,endpoint=1) and "PRIVATE_TEST" not in str(records)
    tests.append(dict(case="key and catalog recovered independently",attempts=counts))
    for mode in ("recovered","failed","changed"):
        with TemporaryDirectory() as tmp:
            b=Bank(Path(tmp)/"fixture.sqlite")
            b.start();b.begin(CELLS[0])
            logs=[];calls=[]
            def fetch(n,left):
                if n=="key":
                    calls.append(n)
                    if mode=="failed":return 401,b"PRIVATE_TEST",0
                    if len(calls)==1:return 502,b"",0
                return reply(valid[n])
            class A(Fake):
                def metadata(self):return provider.acquire(tuple(valid),fetch,logs.append)
            s=Session(b,A(),CELLS[0])
            s.intact=lambda:mode!="changed"
            try:s.call(OBS);assert mode=="recovered"
            except Blocked:
                assert mode!="recovered"
                if mode=="failed":assert s.fault["category"]=="authentication" and s.fault["stage"]=="http"
            with b.tx() as d:assert len(b.rows(d))==int(mode=="recovered")
            assert "PRIVATE_TEST" not in str(logs)
            tests.append(dict(case=mode,grants=len(s.rows),outcome="ok"))
            b.finish()
    return tests
if __name__=="__main__":
    results=exercise()
    print(len(results),"targeted cases passed")
    if "--record" in sys.argv:save("METADATA_TESTS.json",dict(passed=True,synthetic=True,count=len(results),cases=results))
