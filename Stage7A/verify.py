from baseline import *
import re
def run():
    need(verify()==read(D/"BASELINE_VERIFICATION.json"),"baseline changed")
    test=subprocess.run([sys.executable,"-B","test_plan.py"],cwd=D,capture_output=True)
    log=test.stderr.decode("utf8","replace")
    print(log)
    names=re.findall(r"^(test_\w+) .*?\.\.\. ok",log,re.M)
    need(test.returncode==0 and len(names)==13)
    result=dict(passed=names,failed=0,expected_rejections="passed assertions in synthetic fixtures",rerun="13 local tests plus four commands in BASELINE_VERIFICATION.json",
        inherited="109 prior cases and HTTP fixture recorded in Stage6B31, not rerun as part of 7A",
        skipped="writing verifiers, compatibility inference, credentials and balances, pilot, screening, principal, repeats",
        live_enabled=False,stage7a_usd="0.00")
    target=D/"REGRESSION_RESULTS.json"
    if not target.exists():save(target.name,result)
    need(read(target)==result)
    names="""baseline.py BASELINE_VERIFICATION.json refresh.py history.py HISTORICAL_FIXTURES.json plan.py report.py test_plan.py verify.py
    PROJECT_STATUS.md MODEL_ELIGIBILITY_MATRIX.md PROVIDER_PRICING_SNAPSHOT.json COMPATIBILITY_PROBE_PROPOSAL.json
    PILOT_DESIGN.md PILOT_MANIFEST.json FIRST_BLOCK.csv COST_SCENARIOS.csv PILOT_AFFORDABILITY.md ANALYSIS_AND_STOP_RULES.md
    REGRESSION_RESULTS.json PILOT_PLANNING_REPORT.html STAGE_7B_PROPOSED_AUTHORIZATION.md""".split()
    evidence=read(D/"BASELINE_VERIFICATION.json")
    m=dict(version="7A",planning_only=True,live_enabled=False,head=evidence["head"],base=evidence["identities"],files={n:sha(D/n) for n in names})
    f=D/"INTEGRATION_EXTENSION_MANIFEST.json"
    if not f.exists():save(f.name,m)
    need(read(f)==m,"manifest mismatch")
    print(sha(f))
if __name__=="__main__":run()

