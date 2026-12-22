from test_unit import *
from boundary import *
from disposition import verify
from contextlib import nullcontext
def exercise():
    verify()
    c=CELLS[0]
    obs={k:json.loads((PRE/"PREFIX_25.json").read_bytes())["events"][-1][k] for k in port.runner.CONTRACT["public"]}
    observation(obs)
    cases=[]
    for key in ["routes","reasoning","catalog","catalog.id","catalog.canonical_slug","reasoning.mandatory","route.tag","route.pricing","route.pricing.prompt","route.pricing.input_cache_read","route.context_length","route.quantization","route.supported_parameters","route.service_tier","key_checked","utc_epoch"]:
        for mode in ("missing","null","malformed"):
            if mode=="null" and key=="route.service_tier":continue
            m,r=Fake().metadata()
            obj=m
            for part in key.split(".")[:-1]:
                obj=next(v for v in m["routes"] if v["tag"]==c["route"]) if part=="route" else obj[part]
            f=key.split(".")[-1]
            if mode=="missing":obj.pop(f)
            else:obj[f]=None if mode=="null" else object()
            try:refresh(Simple(m,r),c)
            except Fault as e:
                assert e.category==mode,(key,mode,e.category)
                cases.append([key,mode])
            else:raise AssertionError(key)
    m,r=Fake().metadata()
    for row in m["routes"]:row.pop("uptime_last_30m",None)
    refresh(Simple(m,r),c)
    for k,v in [("utc_epoch",time.time()-70),("reasoning",dict(mandatory=True)),("catalog",dict(m["catalog"],id="wrong"))]:
        try:refresh(Simple(dict(m,**{k:v}),r),c)
        except Fault as e:cases.append([k,e.category])
        else:raise AssertionError(k)
    for task in {a["task"] for a in CELLS}:
        for cfg in {r["config"] for r in CELLS if r["task"]==task}:
            check(len({quote(a,obs,*Fake().metadata())[0] for a in CELLS if a["task"]==task and a["config"]==cfg})==1,"labels")
    for fail in (False,True):
        with TemporaryDirectory() as tmp,port.runner.Browser() as b:
            path=Path(tmp)
            bank=Bank(path/"fixture.sqlite")
            bank.start();bank.begin(c)
            m,r=Fake().metadata();del m["catalog"]
            s=Session(bank,Simple(m,r),c)
            with patch.object(port.runner.Stream,"seal",side_effect=OSError()) if fail else nullcontext():
                try:check(protected(b,s,path/"ep211",lambda e:None)==None,"outcome")
                except OSError:check(fail,"seal")
            note=json.loads((path/"ep211.interruption.json").read_bytes())
            ev=port.runner.replay(path/"ep211",not fail)
            check(note["category"]=="missing" and note["field"]=="catalog" and note["sealed"]!=fail,"diagnostic")
            check(not any(x["event_type"] in ("action_executed","request_started") for x in ev) and not s.rows and ev[-3]["objective_success"]==None,"mutation")
            with bank.tx() as d:
                check(not bank.rows(d) and d.execute("select count(*) from faultsr211").fetchone()[0]==1,"ledger")
            bank.finish()
    h=[subprocess.check_output([sys.executable,"-B","-c",(ROOT/"fixture.py").read_text(encoding="utf-8-sig"),*flags],cwd=folder).strip().decode() for folder,flags in [(R197,[]),(ROOT,[]),(ROOT,["dashboard"])]]
    check(len(set(h))==1,"parity")
    print("Boundary cases",len(cases),"parity",h[0])
    return dict(cases=cases,pre_and_post_dashboard=h,seal_failure=True,zero_grants=True)
class Simple:
    def __init__(self,m,r):self.m=m;self.r=r
    def metadata(self):return self.m,self.r
if __name__=="__main__":
    from gates import gates
    tests=dict(extended=gates(),boundary=exercise())
    if "--record" in sys.argv:
        check(json.loads((ROOT/"METADATA_TESTS.json").read_bytes())["passed"],"metadata")
        log=(ROOT/"verified.log").read_text(encoding="utf-16")
        check(log.strip().endswith("OK") and "240 False 2" in log and "Ran 11 tests" in log,"fixtures")
        save("BASELINE_VERIFICATION.json",baseline())
        save("SCOPED_PLAN.json",dict(rows=CELLS,plan=PLAN,previous=LINK,unscored=[13,17,25,121,128,144,148,163,196,210],previous_admitted=1029185370,previous_paid=256546940,held=HELD,attempts_used=1314,additional_limit=360,unit_limit=120,live_enabled=False))
        names="boundary.py disposition.py validate.py fixture.py session.py port.py control.py provider.py identity.py run.py wire.py observer.py billing.py test_unit.py SCOPED_PLAN.json BASELINE_VERIFICATION.json PRIOR_REFERENCE.json metadata_test.py METADATA_TESTS.json gates.py scenario.py evidence.py verified.log CARRY.json retrospective.py CHECKPOINT_210.json rate_test.py RATE_TEST.json supervision.py health.py test_health.py HEALTH_TESTS.json watch.py exchange.py cancellation.py CANCELLATION.json".split()
        save("REGRESSION_RESULTS.json",dict(failed=0,tests=tests,rerun="Predecessor seal, fixture parity with prior adapter, 30 isolated simulated episodes, 3 checkpoints, metadata, boundary, rate rejection, carry and accounting.",inherited="Earlier historical suites and observations",files={n:sha((ROOT/n).read_bytes()) for n in names}))
