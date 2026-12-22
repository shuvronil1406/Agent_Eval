import hashlib, subprocess, re
from engine import *

HEAD="2951ebecda47a47916ec9a06650a6ed9455b1752"
previous="Stage6B2R/INTEGRATION_EXTENSION_MANIFEST.json"
base=read("../"+previous)["base"]
base[previous]="59ac9e551cfa0c3a006e7a7a46d9d1ec3a194784de7c37327068739f005f01d4"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def anchors():
    need(subprocess.check_output(["git","rev-parse","HEAD"],cwd=D).decode().strip()==HEAD)
    for path,h in base.items():need(sha(D.parent/path)==h)
    need(not subprocess.call(["git","diff","--quiet",HEAD],cwd=D.parent))

def run():
    evidence=[]
    for path,n,marker in [("Stage6A/validate.py",28,"integration passed"),("Stage6B1/verify.py",9,"9 passed"),
        ("Stage6B2/verify.py",0,"Blocked preflight verified"),("Stage6B2R/verify.py",11,"Ran 11 tests"),
        ("Stage6B22/test_extension.py",35,"Ran 35 tests")]:
        log=subprocess.check_output([sys.executable,"-B","-X","utf8",path],cwd=D.parent,stderr=subprocess.STDOUT).decode("utf8","replace")
        need(marker in log)
        tests=re.findall(r"^(test_\w+) .*?\.\.\. ok",log,re.M)
        if n in (11,35):need(len(tests)==n)
        if n==28: tests=read("../Stage6A/VALIDATION_EVIDENCE.json")["tests"]
        if n==9: tests=read("../Stage6B1/FINANCIAL_TESTS.json")["passed"]
        need(len(tests)==n)
        evidence.append(dict(command="python -B -X utf8 "+path,passed=n,tests=tests,marker=marker))
        print(path,"passed",flush=True)
    return dict(version="6B.2.2",total=sum(x["passed"] for x in evidence),failed=0,
        interpretation="Expected holds and rejected substitutions are passing assertions. Fixture charges have no monetary value.",
        inference_requests=0,actual_usd="0.00",checks=evidence)

def manifest():
    names=""".gitignore admission.py build.py cohort.json costs.py DASHBOARD.html discover.py engine.py episode_port.py
    EXPERIMENTAL_AFFORDABILITY_REPORT.md GENERIC_ESTIMATOR_VALIDATION.json MODEL_CAPABILITY_MATRIX.md
    MOE_MODEL_REGISTRY.json MULTI_MODEL_REPORT.html page.html PROVIDER_PRICING_MATRIX.json render.py
    REPORT_FIXTURES.json simulate.py SIMULATED_REPLAY.json snapshot.json test_extension.py plan.py
    REQUEST_EXAMPLES.json VERIFICATION_PLAN.json MODEL_AGNOSTIC_ARCHITECTURE.md MODEL_ELIGIBILITY_REPORT.md
    REASONING_CONTROL_SPEC.md TOKEN_ESTIMATION_POLICY.md FINANCIAL_ADMISSION_POLICY_V3.md
    MULTI_MODEL_DASHBOARD_SPEC.md PROJECT_STATUS.md REGRESSION_RESULTS.json verify.py""".split()
    files={}
    for n in names:
        need(not (D/n).is_symlink() and (b"sk-or-"+b"v1-") not in (D/n).read_bytes())
        files[n]=sha(D/n)
    return dict(version="6B.2.2",head=HEAD,base=base,files=files)

if __name__=="__main__":
    anchors()
    target="INTEGRATION_EXTENSION_MANIFEST.json"
    if sys.argv[1:]==["--record"]:
        save("REGRESSION_RESULTS.json",run())
        anchors()
        save(target,manifest())
    elif sys.argv[1:]!=["--hashes"]:
        need(run()==read("REGRESSION_RESULTS.json"))
    anchors()
    need(read(target)==manifest())
    print("Verified",sha(D/target))


