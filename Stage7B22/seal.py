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
    check(scope()[7:]==readj(ROOT/"SCOPED_PLAN.json")["rows"],"scope")
    check(sha((PRIOR/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==LAST,"prior")
    for n,h in readj(PRIOR/"INTEGRATION_EXTENSION_MANIFEST.json")["files"].items():check(sha((PRIOR/n).read_bytes())==h,n)
    with closing(getdb()) as db:
        check(db.execute("pragma integrity_check").fetchone()[0]=="ok","integrity")
        check(tuple(db.execute("select * from unit722").fetchone())==(PLAN,25,"closed",LAST),"cursor")
        check(len(carry(db))==60 and all(db.execute("select count(*) from settlement"+t).fetchone()[0]==1 for t in ("721","722")),"settlement")
        check([json.loads(x[0]) for x in db.execute("select detail from seals722")]==[readj(ROOT/"CHECKPOINT_20.json")],"checkpoint")
        check([tuple(x) for x in db.execute("select position,outcome from cells722 order by position")]==[(i,"false") for i in range(18,25)]+[(25,None)],"outcomes")
        for stage,folder in [(71,ROOT.parent/"Stage7B1"),(72,OLD),(721,PRIOR),(722,ROOT)]:
            traces=readj(folder/"SEALED_REPLAY.json")
            check(len(traces)==(10 if stage==71 else 3 if stage==72 else 4 if stage==721 else 7),"count")
            for item in traces:
                pos=item["position"]
                path=folder/".private"/f"ep{pos:02}"
                events=port.recording(path)
                check(item["original_seal"]==(path/"seal").read_text()==db.execute(f"select seal from cells{stage} where position=?",(pos,)).fetchone()[0] and events==item["events"] and digest(events)==item["public_hash"],"seal")
        prefix=readj(ROOT/"PREFIX_25.json")
        ev=port.runner.replay(PRIVATE/"ep25",complete=False)
        check([port.public(e) for e in ev]==prefix["events"] and len(ev)==43 and not prefix["sealed"],"prefix")
        check(sha((PRIVATE/"ep25/events.jsonl").read_bytes())==prefix["source_sha256"],"source")
        rows=list(db.execute("select * from attempts722 join provider_grants using(id) join dispatch722 using(id) order by slot"))
        public=[json.loads(s) for s in (ROOT/"LIVE_REQUEST_RECORDS.jsonl").read_bytes().splitlines()]
        check(len(public)==len(rows)==62 and sum(r["actual"] for r in rows)==15058620 and sum(r["maximum"] for r in rows)==44311200,"ledger")
        for i,(r,x) in enumerate(zip(rows,public),61):
            check(x==dict(json.loads(r["record"]),state=r["state"],actual=r["actual"]) and r["consumed"] and x["generation_hash"]==sha(r["generation"].encode()) and x["slot"]==i,"binding")
            check(r["state"]=="confirmed" and r["actual"]==x["independent_nano"]==nano(x["reported_usd"]),"cost")
            receipt=db.execute("select * from receipts722 where id=?",(r["id"],)).fetchone()
            check(receipt["generation"]==r["generation"] and json.loads(receipt["record"])["raw_action"]==x["raw_action"],"receipt")
            logs=list(db.execute("select * from windows722 join reads722 using(h) left join outcomes722 using(h,n) where slot=? order by n",(i,)))
            check(0<len(logs)<=8 and logs[-1]["kind"]=="verified" and logs[-1]["ended"]<=logs[-1]["deadline"],"window")
        combined=readj(ROOT/"COMBINED_REPLAY.json")
        check(len(combined)==25 and all(digest(x["events"])==x["public_hash"] for x in combined),"combined")
        check(sum(p["paired"] for p in readj(ROOT/"CONTRASTS.json"))==12,"contrasts")
    files={}
    for p in ROOT.iterdir():
        if not p.is_file() or p.name=="INTEGRATION_EXTENSION_MANIFEST.json":continue
        check(not p.is_symlink() and (p.name==".gitignore" or p.suffix in (".py",".md",".json",".jsonl",".html")),"unexpected")
        if p.suffix!=".py":check(not any(t in p.read_bytes() for t in [b"sk-or-v1-",b"Bearer ",b"OPENROUTER_API_KEY",b"gen-",b"limit_remaining",b"total_credits"]),p.name)
        files[p.name]=sha(p.read_bytes())
    check(all(files[k]==v for k,v in readj(ROOT/"REGRESSION_RESULTS.json")["files"].items()),"adapter")
    doc=dict(version="7B.2.2",live_enabled=False,scope=[18,40],predecessor=LAST,closed_cursor=25,base=base,files=files)
    target=ROOT/"INTEGRATION_EXTENSION_MANIFEST.json"
    if not target.exists():save(target.name,doc)
    check(readj(target)==doc,"artifact drift")
    print("Verified",len(files),sha(target.read_bytes()))
if __name__=="__main__":verify()
