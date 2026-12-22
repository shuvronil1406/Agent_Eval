from test_unit import *
from billing import poll
from review import append
def reject(fn,*args):
    try:fn(*args)
    except Blocked:return
    raise AssertionError("unexpected acceptance")
def tests():
    for cfg in ("M4","M5"):
        for task in ("C1-2","C1-3","C1-4"):
            cells=[x for x in CELLS if x["task"]==task and x["config"]==cfg]
            check(len(cells)==5 and len({quote(x,OBS,*Fake().metadata())[0] for x in cells})==1,"labels")
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/"fixture.sqlite"
        bank=Bank(path)
        x=json.loads((PRIOR/"LIVE_REQUEST_RECORDS.jsonl").read_bytes().splitlines()[-1])
        def call(i,fetch):
            g="gen-test-"+str(i)
            return poll(Bank(path),dict(x,slot=i,generation_hash=sha(g.encode())),g,fetch)
        def ok(g,t):return 200,dict(id=g,model=x["mapping"]["canonical"],provider_name="DeepInfra",total_cost=".00028404",native_tokens_prompt=286,native_tokens_completion=244),0
        clock=[100.]
        def sleep(n):clock[0]+=n
        with patch.object(time,"time",lambda:clock[0]),patch.object(time,"sleep",sleep):
            reject(call,61,lambda *_:(404,{},0))
            check(clock[0]==265,"delays")
            reject(call,61,ok)
            reject(call,62,lambda *_:(429,{},190))
            reject(call,63,lambda *_:(403,{},0))
            reject(call,63,ok)
            def crash(*args):raise KeyboardInterrupt()
            try:call(64,crash)
            except KeyboardInterrupt:pass
            reject(call,64,ok)
            import http.client
            series=iter([http.client.RemoteDisconnected(),TimeoutError(),ConnectionError(),503,429,404,200])
            def fetch(g,t):
                n=next(series)
                if isinstance(n,Exception):raise n
                return ok(g,t) if n==200 else (n,{},0)
            import http.client
            check(call(65,fetch)["native_tokens_prompt"]==286,"lost reply")
            reject(call,66,lambda *_:(200,dict(id="bad"),0))
            reject(call,67,lambda *_:(200,{},0))
            for i,key,val in [(68,"provider_name","wrong"),(69,"total_cost",".003")]:
                def mismatch(g,t):return 200,dict(ok(g,t)[1],**{key:val}),0
                call(i,mismatch)
                with bank.tx() as db:check(db.execute("select kind from outcomes722 join windows722 using(h) where slot=?",(i,)).fetchone()[0]=="mismatch","mismatch")
        with bank.tx() as d:
            append(d,dict(id="a"),dict(cost=1));append(d,dict(id="a"),dict(cost=1))
            check(d.execute("select count(*) from settlement722").fetchone()[0]==1,"duplicate")
            reject(append,d,dict(id="a"),dict(cost=2))
    results=[]
    for mode in ("immediate","delayed","changed"):
        with TemporaryDirectory() as tmp,port.runner.Browser() as browser:
            class Adapter(Fake):
                def bill(self,g):
                    if mode=="delayed":time.sleep(.15)
                    if mode=="changed":browser.page.evaluate("document.querySelector('footer').textContent='changed'")
                    return super().bill(g)
            folder=Path(tmp)
            bank=Bank(folder/"fixture.sqlite")
            bank.start()
            bank.begin(CELLS[7])
            s=Session(bank,Adapter(),CELLS[7])
            out=port.episode(browser,port.runner.TASKS["C1-4"],"L0",s,folder/"test",lambda e:e.clear())
            e=port.recording(folder/"test")
            if mode=="changed":
                check(out==None and not any(f["event_type"]=="action_executed" for f in e),"state")
            else:
                reject(s.release,s.rows[0])
                fields="visible_state history payload_hash raw_action proposed_action parse_error parsed_action trigger decision_kind final_action executed_action dispatch_success public_delta class objective_success cause".split()
                results.append(sha(encode([out,[{k:r[k] for k in fields if k in r} for r in e]])))
                check(mode=="immediate" or all(r["billing_wait_ms"]>=140 for r in s.rows),"delay")
            bank.finish()
    check(results[0]==results[1],"science")
    print("Verified neutrality",results[0])
    return results[0]
if __name__=="__main__":
    h=tests()
    if "--record" in sys.argv:
        save("BASELINE_VERIFICATION.json",baseline())
        save("SCOPED_PLAN.json",dict(rows=CELLS[7:],prior=LAST,censored=[13,17],prior_admitted=57494540,prior_posted=10211220,prior_attempts=60,remaining=300,remaining_unit=60,live_enabled=False))
        files="control.py review.py billing.py test_unit.py validate.py session.py provider.py identity.py observer.py run.py wire.py port.py SCOPED_PLAN.json SETTLEMENT.json BASELINE_VERIFICATION.json".split()
        save("REGRESSION_RESULTS.json",dict(failed=0,synthetic=True,inherited=[11,11],continuation=11,parity=h,checks="state change, double release, interruption, permanent denial, exhaustion, lost reply, service, timeout, backoff, mismatch, duplicate settlement, label invariance, immediate vs delayed scientific parity",files={n:sha((ROOT/n).read_bytes()) for n in files}))

