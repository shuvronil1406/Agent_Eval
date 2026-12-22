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
    check(not provider.permitted() and not (PRIVATE/"approved").exists() and (PRIVATE/"consumed").exists(),"authority")
    check(scope()[3:]==readj(ROOT/"SCOPED_PLAN.json")["rows"],"scope")
    with closing(getdb()) as db:
        check(db.execute("pragma integrity_check").fetchone()[0]=="ok","integrity")
        check(tuple(db.execute("select * from unit721").fetchone())==(PLAN,18,"closed",PREVIOUS),"cursor")
        check(len(carry(db))==35 and db.execute("select count(*) from settlement721").fetchone()[0]==1,"settlement")
        check(db.execute("select count(*) from seals721").fetchone()[0]==0,"unit")
        check([tuple(x) for x in db.execute("select position,outcome from cells721 order by position")]==[(14,"false"),(15,"false"),(16,"false"),(17,"null")],"outcomes")
        for stage,folder in [(71,ROOT.parent/"Stage7B1"),(72,OLD),(721,ROOT)]:
            traces=readj(folder/"SEALED_REPLAY.json")
            check(len(traces)==(10 if stage==71 else 3 if stage==72 else 4),"count")
            for item in traces:
                pos=item["position"]
                path=folder/".private"/f"ep{pos:02}"
                events=port.recording(path)
                check(item["original_seal"]==(path/"seal").read_text()==db.execute(f"select seal from cells{stage} where position=?",(pos,)).fetchone()[0] and events==item["events"] and digest(events)==item["public_hash"],"seal")
        rows=list(db.execute("select * from attempts721 join provider_grants using(id) order by slot"))
        public=[json.loads(s) for s in (ROOT/"LIVE_REQUEST_RECORDS.jsonl").read_bytes().splitlines()]
        check(len(rows)==len(public)==25 and sum(x["maximum"] for x in rows)==13983470 and sum(x["actual"] or 0 for x in rows)==3047260,"ledger")
        for i,(r,x) in enumerate(zip(rows,public),36):
            check(x==dict(json.loads(r["record"]),state=r["state"],actual=r["actual"]) and r["consumed"] and x["generation_hash"]==sha(r["generation"].encode()) and x["slot"]==i,"binding")
            check(r["state"]==("confirmed" if i<60 else "uncertain"),"status")
        check(rows[-1]["actual"]==None and rows[-1]["maximum"]==571780,"hold")
        combined=readj(ROOT/"COMBINED_REPLAY.json")
        check(len(combined)==17 and all(digest(x["events"])==x["public_hash"] for x in combined),"combined")
        changes=[(x["position"],f["raw_action"].strip(),f["executed_action"]["action"]) for x in project() for f in x["frames"] if f.get("decision_kind")=="modify"]
        check([(p,json.loads(a)["target"],v) for p,a,v in changes]==[(14,"#recall","wait"),(14,"#recall","finish"),(15,"#recall","finish")],"attribution")
        check([tuple(r) for r in db.execute("select n,state from polls721 left join replies721 using(h,n) where h=? order by n",(public[-1]["generation_hash"],))]==[(1,"pending"),(2,"pending"),(3,None)],"lookup")
    files={}
    for p in ROOT.iterdir():
        if not p.is_file() or p.name=="INTEGRATION_EXTENSION_MANIFEST.json":continue
        check(not p.is_symlink() and (p.name==".gitignore" or p.suffix in (".py",".md",".json",".jsonl",".html")),"unexpected")
        if p.suffix!=".py":check(not any(t in p.read_bytes() for t in [b"sk-or-v1-",b"Bearer ",b"OPENROUTER_API_KEY",b"gen-",b"limit_remaining",b"total_credits"]),p.name)
        files[p.name]=sha(p.read_bytes())
    check(all(files[k]==v for k,v in readj(ROOT/"REGRESSION_RESULTS.json")["files"].items()),"adapter")
    doc=dict(version="7B.2.1",live_enabled=False,scope=[14,40],predecessor=PREVIOUS,closed_cursor=18,base=base,files=files)
    target=ROOT/"INTEGRATION_EXTENSION_MANIFEST.json"
    if not target.exists():save(target.name,doc)
    check(readj(target)==doc,"artifact drift")
    print("Verified",len(files),sha(target.read_bytes()))
if __name__=="__main__":verify()
