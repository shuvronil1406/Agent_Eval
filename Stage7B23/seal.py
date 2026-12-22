from analysis_block import *
import subprocess
def verify():
    base=readj(ROOT/"BASELINE_VERIFICATION.json")
    check(subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT).decode().strip()==base["head"]=="2951ebecda47a47916ec9a06650a6ed9455b1752","head")
    subprocess.run(["git","diff","--quiet","HEAD"],cwd=ROOT.parent,check=True)
    for n,h in {**base["base"],"Stage7A/INTEGRATION_EXTENSION_MANIFEST.json":base["stage7a"],"Stage7B1/INTEGRATION_EXTENSION_MANIFEST.json":PREV}.items():
        p=ROOT.parent/n
        check(sha(p.read_bytes())==h,n)
        for f,v in readj(p).get("files",{}).items():
            check(sha(((ROOT.parent if n.startswith("Stage6A/") else p.parent)/f).read_bytes())==v,f)
    check(sha((OLD/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==PREVIOUS,"previous")
    for n,h in readj(OLD/"INTEGRATION_EXTENSION_MANIFEST.json")["files"].items():check(sha((OLD/n).read_bytes())==h,n)
    for n,h in readj(OLD/"REFERENCES.json").items():check(sha((ROOT.parent/n).read_bytes())==h,n)
    subprocess.run([sys.executable,"-B","-O","Benchmark_V2/qa5b/resolution/freeze.py"],cwd=ROOT.parent,check=True)
    check(not provider.permitted() and not PRIVATE.exists(),"authority")
    check(sha((PRE/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==PREHASH,"base")
    for n,h in readj(PRE/"INTEGRATION_EXTENSION_MANIFEST.json")["files"].items():check(sha((PRE/n).read_bytes())==h,n)
    subprocess.run([sys.executable,"-B","seal.py"],cwd=PRE,check=True)
    from disposition import verify as prior
    prior()
    check(scope()[15:]==readj(ROOT/"SCOPED_PLAN.json")["rows"],"schedule")
    with closing(getdb()) as db:
        check(not db.execute("select 1 from sqlite_master where name='unit723'").fetchone(),"entry")
        check(db.execute("select count(*) from provider_grants where scope='actual'").fetchone()[0]==166,"ledger")
    check(readj(ROOT/"COMBINED_REPLAY.json")==readj(PRE/"COMBINED_REPLAY.json"),"history")
    check(readj(ROOT/"CONTRASTS.json")==readj(PRE/"CONTRASTS.json"),"pairs")
    for r in readj(ROOT/"FIRST_AFTER_LOSS.json"):
        if r["task"]=="C1-2":
            if r["mode"]=="M4":check(not r["observed"],"missing")
            else:check(json.loads(r["proposal"])["target"]=="#reset" and r["controller"]=="allow" and r["executed"]["target"]=="#reset" and len(r["retained"])==2 and all("Gold Red Blue" in f for f in r["retained"]) and "0 / 3" in r["effect"]["visible_state"],"first response")
    files={}
    for p in ROOT.iterdir():
        if not p.is_file() or p.name=="INTEGRATION_EXTENSION_MANIFEST.json":continue
        check(not p.is_symlink() and (p.name==".gitignore" or p.suffix in (".py",".md",".json",".jsonl",".html")),"unexpected")
        if p.suffix!=".py":check(not any(t in p.read_bytes() for t in [b"sk-or-v1-",b"Bearer ",b"OPENROUTER_API_KEY",b"gen-",b"limit_remaining",b"total_credits"]),p.name)
        files[p.name]=sha(p.read_bytes())
    check(all(files[k]==v for k,v in readj(ROOT/"REGRESSION_RESULTS.json")["files"].items()),"adapter")
    doc=dict(version="7B.2.3",live_enabled=False,scope=[26,40],predecessor=PREHASH,prior_cursor=25,launched=0,base=base,files=files)
    target=ROOT/"INTEGRATION_EXTENSION_MANIFEST.json"
    if not target.exists():save(target.name,doc)
    check(readj(target)==doc,"artifact drift")
    print("Verified",len(files),sha(target.read_bytes()))
if __name__=="__main__":verify()
