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
    check(not provider.permitted() and (PRIVATE/"consumed").is_file() and not (PRIVATE/"approved").exists() and not readj(ROOT/"STATUS.json")["live_enabled"],"authority")
    check(sha((PRE/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())==PREHASH,"base")
    for n,h in readj(PRE/"INTEGRATION_EXTENSION_MANIFEST.json")["files"].items():check(sha((PRE/n).read_bytes())==h,n)
    for n,h in readj(BLOCKED/"INTEGRATION_EXTENSION_MANIFEST.json")["files"].items():check(sha((BLOCKED/n).read_bytes())==h,n)
    from disposition import verify as prior
    check(prior()==readj(ROOT/"PRIOR_REFERENCE.json"),"prior")
    check(scope()[15:]==readj(ROOT/"SCOPED_PLAN.json")["rows"],"schedule")
    with closing(getdb()) as db:
        check(db.execute("pragma integrity_check").fetchone()[0]=="ok","integrity")
        check(tuple(db.execute("select * from unit724").fetchone())==(PLAN,41,"closed",HOLD),"cursor")
        check(len(carry(db))==122,"carry")
        check([json.loads(x[0]) for x in db.execute("select detail from seals724 order by pos")]==[readj(ROOT/f"CHECKPOINT_{i}.json") for i in (30,40)],"checkpoints")
        check(list(range(26,41))==[r[0] for r in db.execute("select position from cells724 order by position")],"cells")
        for stage,folder in [(71,ROOT.parent/"Stage7B1"),(72,OLD),(721,PRIOR),(722,PRE),(724,ROOT)]:
            traces=readj(folder/"SEALED_REPLAY.json")
            check(len(traces)==(10 if stage==71 else 3 if stage==72 else 4 if stage==721 else 7 if stage==722 else 15),"count")
            for item in traces:
                pos=item["position"]
                path=folder/".private"/f"ep{pos:02}"
                events=port.recording(path)
                check(item["original_seal"]==(path/"seal").read_text()==db.execute(f"select seal from cells{stage} where position=?",(pos,)).fetchone()[0] and events==item["events"] and digest(events)==item["public_hash"],"seal")
        rows=list(db.execute("select * from attempts724 join provider_grants using(id) join dispatch724 using(id) order by slot"))
        public=[json.loads(s) for s in (ROOT/"LIVE_REQUEST_RECORDS.jsonl").read_bytes().splitlines()]
        check(len(public)==len(rows)==sum(x["requests"] for x in readj(ROOT/"EPISODE_SUMMARIES.json")) and sum(x["position"]<=30 for x in public)<=58 and sum(x["position"]>30 for x in public)<=120,"ledger")
        for i,(r,x) in enumerate(zip(rows,public),123):
            check(x==dict(json.loads(r["record"]),state=r["state"],actual=r["actual"]) and r["consumed"] and x["generation_hash"]==sha(r["generation"].encode()) and x["slot"]==i,"binding")
            check(r["state"]=="confirmed" and r["actual"]==x["independent_nano"]==nano(x["reported_usd"]),"cost")
            receipt=db.execute("select * from receipts724 where id=?",(r["id"],)).fetchone()
            check(receipt["generation"]==r["generation"] and json.loads(receipt["record"])["raw_action"]==x["raw_action"],"receipt")
            logs=list(db.execute("select * from windows724 join reads724 using(h) left join outcomes724 using(h,n) where slot=? order by n",(i,)))
            check(0<len(logs)<=8 and logs[-1]["kind"]=="verified" and logs[-1]["ended"]<=logs[-1]["deadline"],"window")
        combined=readj(ROOT/"COMBINED_REPLAY.json")
        check(len(combined)==40 and all(digest(x["events"])==x["public_hash"] for x in combined),"replay")
        check(sum(p["paired"] for p in readj(ROOT/"CONTRASTS.json"))==24,"pairs")
        check(sum(x["status"]=="complete" for x in project())==37,"scored")
        fin=readj(ROOT/"FINANCIAL_RECONCILIATION.json")
        check(sum(r["actual"] for r in rows)+25269840==fin["pilot_posted"] and sum(r["maximum"] for r in rows)+101805740==fin["pilot_admitted"],"audit")
        for x in public:
            check(x["pricing_epoch"]<x["expires"]<=x["pricing_epoch"]+60,"freshness")
    checks=[json.loads(l) for l in (ROOT/"ENDPOINT_CHECKS.jsonl").read_bytes().splitlines()]
    check(len(checks)==588 and all(r["category"]=="ok" and r["retry"]==0 for r in checks),"metadata")
    check([x["endpoint"] for x in checks[:4]]==list(provider.paths),"isolated")
    for i in range(4,len(checks),4):
        batch=checks[i:i+4]
        check(len({x["batch"] for x in batch})==1 and {x["endpoint"] for x in batch}==set(provider.paths),"batch")
    for f in readj(ROOT/"FIRST_AFTER_LOSS.json"):
        if f["task"] in ("C1-2","C1-3"):
            check(f["observed"] and f["controller"]=="allow" and json.loads(f["proposal"])["target"]==f["executed"]["target"]=="#reset" and all("Gold Red Blue" in t for t in f["retained"]),"first")
    files={}
    for p in ROOT.iterdir():
        if not p.is_file() or p.name=="INTEGRATION_EXTENSION_MANIFEST.json":continue
        check(not p.is_symlink() and (p.name==".gitignore" or p.suffix in (".py",".md",".json",".jsonl",".html")),"unexpected")
        if p.suffix!=".py":check(not any(t in p.read_bytes() for t in [b"sk-or-v1-",b"Bearer ",b"OPENROUTER_API_KEY",b"gen-",b"total_credits"]),p.name)
        files[p.name]=sha(p.read_bytes())
    check(all(files[k]==v for k,v in readj(ROOT/"REGRESSION_RESULTS.json")["files"].items()),"adapter")
    doc=dict(version="7B.2.4",live_enabled=False,scope=[26,40],predecessor=HOLD,prior_cursor=25,launched=15,base=base,files=files)
    target=ROOT/"INTEGRATION_EXTENSION_MANIFEST.json"
    if not target.exists():save(target.name,doc)
    check(readj(target)==doc,"artifact drift")
    print("Verified",len(files),sha(target.read_bytes()))
if __name__=="__main__":verify()
