from run import *
def verify():
    base=baseline()
    inputs="""../Codex_V2_Master_Prompts.md Benchmark_V2/spec/EXPERIMENTAL_PROTOCOL.md Benchmark_V2/qa5b/resolution/EXPERIMENTAL_PROTOCOL.md Benchmark_V2/qa5b/METRIC_DEFINITIONS_FROZEN.md Benchmark_V2/qa5b/resolution/METRIC_DEFINITIONS_FROZEN.md Stage7A/PILOT_DESIGN.md Stage7A/ANALYSIS_AND_STOP_RULES.md Stage7B1/SEALED_REPLAY.json Stage7B1/EPISODE_SUMMARIES.json""".split()
    save("REFERENCES.json",{n:sha((ROOT.parent/n).read_bytes()) for n in inputs})
    log=(ROOT/"second.log").read_text(encoding="utf-16")
    tests=re.findall(r"(test_\w+) \(__main__",log)
    check(log.strip().endswith("OK") and len(set(tests))==11 and [int(i) for i in re.findall(r"^(\d+) (?:True|False) ",log,re.M)]==list(range(11,41)),"offline")
    save("BASELINE_VERIFICATION.json",base)
    save("SCOPED_PLAN.json",dict(plan=PLAN,predecessor=PREV,positions=[11,40],rows=CELLS,one_shot=True,prior_admitted=23695800,prior_paid=5124600,additional=720000000,unit_nano=240000000,config_nano=120000000,request_nano=2000000,attempts=360,retries=0,live_enabled=False))
    files="control.py identity.py port.py run.py session.py provider.py wire.py observer.py test_unit.py verify.py REFERENCES.json SCOPED_PLAN.json BASELINE_VERIFICATION.json".split()
    save("REGRESSION_RESULTS.json",dict(fresh=tests,failed=0,accepted_rerun=["Stage7B1/seal.py","Stage7B1/check_report.py"],inherited="Earlier provider fixtures and Stage 7A design tests",fixture="30 fresh Chromium episodes with synthetic responses and isolated SQLite. Repeated-color fixture reached L4 termination before recall so the boundary test uses distinct targets.",log=log[log.index("test_faults"):],files={n:sha((ROOT/n).read_bytes()) for n in files}))
if __name__=="__main__":verify()
