"""Verify the accepted chain and seal the finished public artifacts once."""
from run import baseline
from analysis_block import *
def seal_block():
    import subprocess
    base=load("BASELINE_VERIFICATION.json")
    check(scope()==CELLS and not subprocess.call(["git","diff","--quiet",base["head"]],cwd=ROOT.parent),"tracked")
    check(subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT).decode().strip()==base["head"],"head")
    for name,h in base["base"].items():
        path=ROOT.parent/name
        check(sha(path.read_bytes())==h,name)
        for file,d in json.loads(path.read_bytes()).get("files",{}).items():
            item=(ROOT.parent if name.startswith("Stage6A/") else path.parent)/file
            check(sha(item.read_bytes())==d,file)
    for file,h in json.loads((A/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())["files"].items():
        check(sha((A/file).read_bytes())==h,file)
    subprocess.run([sys.executable,"-B","-O","Benchmark_V2/qa5b/resolution/freeze.py"],cwd=ROOT.parent,check=True)
    with closing(getdb()) as db:
        check(tuple(db.execute("select state,cursor from unit71").fetchone())==("closed",11),"cursor")
        check(tuple(db.execute("select count(*),sum(actual),sum(maximum) from provider_grants where stage='7B.1' and scope='actual' and state='confirmed'").fetchone())==(40,5124600,23695800),"new rows")
        check(db.execute("select count(*) from provider_grants where scope='actual'").fetchone()[0]==44,"unexpected liability")
    check(not provider.permitted() and not (PRIVATE/"approved").exists() and not load("STATUS.json")["live_enabled"],"live gate")
    names=""".gitignore control.py provider.py wire.py observer.py identity.py port.py session.py run.py test_unit.py verify.py
        evidence.py analysis_block.py report.py template.html check_report.py seal.py BASELINE_VERIFICATION.json REGRESSION_RESULTS.json
        SCOPED_PLAN.json STATUS.json PREFLIGHT.json DASHBOARD_VALIDATION.json LIVE_REQUEST_RECORDS.jsonl NATIVE_USAGE_RECORDS.jsonl
        EPISODE_SUMMARIES.json SEALED_REPLAY.json FINANCIAL_RECONCILIATION.json CONTRASTS.json FORECAST.json ANALYSIS.md
        UPDATED_AFFORDABILITY.md ADMISSION_AND_METHOD.md PROJECT_STATUS.md PILOT_BLOCK_REPORT.html""".split()
    files={}
    for n in names:
        path=ROOT/n
        check(not path.is_symlink(),"symlink")
        if path.suffix in (".md",".html",".json",".jsonl"):
            raw=path.read_bytes()
            check(not any(s in raw for s in (b"sk-or-v1-",b"Bearer ",b"OPENROUTER_API_KEY",b"gen-",b"limit_remaining",b"total_credits")),"restricted export "+n)
        files[n]=sha(path.read_bytes())
    check(all(files[k]==v for k,v in load("REGRESSION_RESULTS.json")["files"].items()),"adapter changed")
    m=dict(version="7B.1",live_enabled=False,scope="positions 1-10",base=load("BASELINE_VERIFICATION.json"),files=files)
    path=ROOT/"INTEGRATION_EXTENSION_MANIFEST.json"
    if not path.exists():save(path.name,m)
    check(load(path.name)==m,"changed")
    print(sha(path.read_bytes()))
if __name__=="__main__":seal_block()

