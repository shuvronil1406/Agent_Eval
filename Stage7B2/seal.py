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
    for n,h in readj(ROOT/"REFERENCES.json").items():check(sha((ROOT.parent/n).read_bytes())==h,n)
    subprocess.run([sys.executable,"-B","-O","Benchmark_V2/qa5b/resolution/freeze.py"],cwd=ROOT.parent,check=True)
    check(not provider.permitted() and not (PRIVATE/"approved").exists() and (PRIVATE/"consumed").exists(),"authority")
    check(scope()==readj(ROOT/"SCOPED_PLAN.json")["rows"],"scope")
    with closing(getdb()) as db:
        check(db.execute("pragma integrity_check").fetchone()[0]=="ok","integrity")
        check(tuple(db.execute("select * from unit72").fetchone())==(PLAN,14,"closed",PREV),"cursor")
        check(not db.execute("select 1 from seals72").fetchone(),"unit")
        check([tuple(x) for x in db.execute("select position,outcome from cells72 order by position")]==[(11,"false"),(12,"false"),(13,"null")],"outcomes")
        for stage,folder in [(71,ROOT.parent/"Stage7B1"),(72,ROOT)]:
            traces=readj(folder/"SEALED_REPLAY.json")
            check(len(traces)==(10 if stage==71 else 3),"count")
            for item in traces:
                pos=item["position"]
                path=folder/".private"/f"ep{pos:02}"
                events=port.recording(path)
                check(item["original_seal"]==(path/"seal").read_text()==db.execute(f"select seal from cells{stage} where position=?",(pos,)).fetchone()[0] and events==item["events"] and digest(events)==item["public_hash"],"seal")
        rows=list(db.execute("select * from attempts72 join provider_grants using(id) order by slot"))
        public=[json.loads(s) for s in (ROOT/"LIVE_REQUEST_RECORDS.jsonl").read_bytes().splitlines()]
        check(len(rows)==len(public)==35 and sum(x["maximum"] for x in rows)==19815270 and sum(x["actual"] or 0 for x in rows)==1703720,"ledger")
        for i,(r,x) in enumerate(zip(rows,public),1):
            check(x==dict(json.loads(r["record"]),state=r["state"],actual=r["actual"]) and r["consumed"] and x["generation_hash"]==sha(r["generation"].encode()) and x["slot"]==i,"binding")
            check(r["state"]==("confirmed" if i<35 else "uncertain"),"status")
        check(rows[-1]["actual"]==None and rows[-1]["maximum"]==573680,"hold")
    files={}
    for p in ROOT.iterdir():
        if not p.is_file() or p.name=="INTEGRATION_EXTENSION_MANIFEST.json":continue
        check(not p.is_symlink() and (p.name==".gitignore" or p.suffix in (".py",".md",".json",".jsonl",".html")),"unexpected")
        if p.suffix!=".py":check(not any(t in p.read_bytes() for t in [b"sk-or-v1-",b"Bearer ",b"OPENROUTER_API_KEY",b"gen-",b"limit_remaining",b"total_credits"]),p.name)
        files[p.name]=sha(p.read_bytes())
    check(all(files[k]==v for k,v in readj(ROOT/"REGRESSION_RESULTS.json")["files"].items()),"adapter")
    doc=dict(version="7B.2",live_enabled=False,scope=[11,40],predecessor=PREV,closed_cursor=14,base=base,files=files)
    target=ROOT/"INTEGRATION_EXTENSION_MANIFEST.json"
    if not target.exists():save(target.name,doc)
    check(readj(target)==doc,"artifact drift")
    print("Verified",len(files),sha(target.read_bytes()))
if __name__=="__main__":verify()
