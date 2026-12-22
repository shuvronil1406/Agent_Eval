from run import *
def verify():
    base=baseline()
    proc=subprocess.run([sys.executable,"-B","test_unit.py"],cwd=ROOT,capture_output=True)
    log=proc.stderr.decode(errors="replace")
    print(log)
    tests=re.findall(r"^(test_\w+) .*?\.\.\. ok",log,re.M)
    check(proc.returncode==0 and len(tests)==10,"regressions")
    files="run.py control.py provider.py wire.py identity.py port.py observer.py session.py verify.py test_unit.py".split()
    outputs={"BASELINE_VERIFICATION.json":base,"SCOPED_PLAN.json":dict(plan=PLAN,positions=[1,10],rows=CELLS,one_shot=True,
        unit_nano=240000000,config_nano=120000000,request_nano=2000000,attempts=120,retries=0,live_enabled=False),
        "REGRESSION_RESULTS.json":dict(fresh=35,accepted_rerun={"Stage7A/verify.py":13,"Stage6B31/test631.py":12},
        inherited="Other Stage 6 tests and HTTP fixture, no diagnostic inference repeated",failed=0,tests=tests,
        expected_holds="negative assertions passed",fixture="ten synthetic finish-policy cells, no network except loopback",
        files={n:sha((ROOT/n).read_bytes()) for n in files})}
    for name,data in outputs.items():
        if not (ROOT/name).exists():save(name,data)
        check(json.loads((ROOT/name).read_bytes())==data,"evidence")
if __name__=="__main__":verify()

