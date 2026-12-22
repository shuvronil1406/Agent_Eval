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
    check(scope()==readj(ROOT/"SCOPED_PLAN.json")["rows"],"schedule")
    with closing(getdb()) as db:
        check(db.execute("pragma integrity_check").fetchone()[0]=="ok","integrity")
        check(tuple(db.execute("select * from unit724").fetchone())==(PLAN,41,"closed",HOLD),"cursor")
        check(len(carry(db))==122,"carry")
        check([json.loads(x[0]) for x in db.execute("select detail from seals724 order by pos")]==[readj(C1/f"CHECKPOINT_{i}.json") for i in (30,40)],"checkpoints")
        check(list(range(26,41))==[r[0] for r in db.execute("select position from cells724 order by position")],"cells")
        for stage,folder in [(71,ROOT.parent/"Stage7B1"),(72,OLD),(721,PRIOR),(722,PRE),(724,C1),(73,B3),(731,B31),("pc",PC),("pf",PF),("r149",R149),("r164",R164),("r197",R197),("r211",ROOT)]:
            traces=readj(folder/"SEALED_REPLAY.json")
            check(len(traces)==(10 if stage==71 else 3 if stage==72 else 4 if stage==721 else 7 if stage==722 else 15 if stage==724 else 81 if stage==73 else 7 if stage==731 else 16 if stage=="pc" else 4 if stage=="pf" else 15 if stage=="r149" else 33 if stage=="r164" else 14 if stage=="r197" else db.execute("select count(seal) from cellsr211").fetchone()[0]),"count")
            for item in traces:
                pos=item["position"]
                path=folder/".private"/f"ep{pos:02}"
                events=port.recording(path)
                check(item["original_seal"]==(path/"seal").read_text()==db.execute(f"select seal from cells{stage} where position=?",(pos,)).fetchone()[0] and events==item["events"] and digest(events)==item["public_hash"],"seal")
        handoff(db)
        from review import prior as original
        original(db)
        check(db.execute("select count(*) from settlement731").fetchone()[0]==1 and json.loads(db.execute("select proof from outcomes731review where kind='verified'").fetchone()[0])["charge"]==164440,"settlement")
        cursor,state,parent=db.execute('select cursor,state,predecessor from unitr211').fetchone()
        check(state=='closed' and parent==LINK,"closed")
        cells=list(db.execute("select position,seal,outcome from cellsr211 order by position"))
        check([c[0] for c in cells]==list(range(211,211+len(cells))) and cursor==211+len(cells)-int(bool(cells and cells[-1][2] not in ("true","false") and cursor!=241)),"position")
        for t in db.execute('select pos,detail from sealsr211 order by pos'):
            check(json.loads(t[1])==readj(ROOT/f'CHECKPOINT_{t[0]}.json'),"checkpoint")
        rows=list(db.execute("select * from attemptsr211 join provider_grants using(id) order by slot"))
        public=[json.loads(s) for s in (ROOT/"LIVE_REQUEST_RECORDS.jsonl").read_bytes().splitlines()]
        check(len(rows)==len(public)<=360,"ledger")
        for i,(r,x) in enumerate(zip(rows,public),1):
            check(x==dict(json.loads(r["record"] or r["meta"]),state=r["state"],actual=r["actual"]) and x["slot"]==i and digest(json.loads(r["meta"]))==r["binding"],"binding")
            if r["state"]!="confirmed":
                check(i==len(rows) or safe(r),"stop")
                continue
            check(r["consumed"] and x["generation_hash"]==sha(r["generation"].encode()) and r["actual"]==x["independent_nano"]==nano(x["reported_usd"])<=r["maximum"]<=2000000,"charge")
            check(db.execute("select actual from resolutionr211 where id=?",(r["id"],)).fetchone()[0]==r["actual"],"resolution")
            receipt=db.execute("select * from receiptsr211 where id=?",(r["id"],)).fetchone()
            check(receipt["generation"]==r["generation"] and json.loads(receipt["record"])["raw_action"]==x["raw_action"],"receipt")
            logs=list(db.execute("select * from windowsr211 join readsr211 using(h) left join outcomesr211 using(h,n) where slot=? order by n",(i,)))
            check(0<len(logs)<=8 and logs[-1]["kind"]=="verified" and logs[-1]["ended"]<=logs[-1]["deadline"],"window")
        fin=readj(ROOT/'FINANCIAL_AUDIT.json')
        check(sum(r["actual"] or 0 for r in rows)+256546940==fin["pilot_posted"] and sum(r["maximum"] for r in rows)+1029185370==fin["pilot_admitted"],"audit")
    for folder,h in [(R197,LINK),(R164,LINK164),(R149,LINK149),(PF,PFSHA),(PC,PCSHA),(B31,HANDOFF),(B3,PARENT),(C1,C1HASH),(PRIOR,LAST)]:
        m=folder/'INTEGRATION_EXTENSION_MANIFEST.json'
        check(sha(m.read_bytes())==h,"archive")
        for n,v in readj(m)["files"].items():check(sha((folder/n).read_bytes())==v,n)
    check(readj(ROOT/"COMBINED_REPLAY.json")==readj(R197/"COMBINED_REPLAY.json")+readj(ROOT/"SEALED_REPLAY.json"),"combined")
    check(project()==readj(ROOT/"REPLAY_INDEX.json") and len(readj(ROOT/"CONTRASTS.json"))==168,"projection")
    import pilot_audit as audit
    check(audit.verify()==readj(ROOT/"SETTLEMENT_RECORDS.json"),"audit")
    from supervision import binding
    from exchange import ack,request_path,response_path,pack
    docs=[readj(f) for f in sorted(PRIVATE.glob("request-*.json"))]
    check([x["seq"] for x in docs]==list(range(1,len(docs)+1)) and len({x["nonce"] for x in docs})==len(docs) and len({x["run"] for x in docs})==1,"sequence")
    bygrant={x['grant']:x for x in docs if x["phase"]=="supervision"}
    for r in rows:
        q=json.loads(r["meta"])
        doc=bygrant[binding(q)]
        check(request_path(PRIVATE,doc).read_bytes()==pack(doc) and response_path(PRIVATE,doc).read_bytes()==pack(ack(doc)) and doc["position"]==q["position"] and doc["payload"]==q["payload"],"supervision")
    check(not readj(ROOT/"WORKER_EXIT.json")["dispatch"] and (PRIVATE/"done").exists(),"shutdown")
    from retrospective import review
    check(review()==readj(ROOT/"CHECKPOINT_210.json"),"retrospective")
    check(cursor==241 and len(cells)==30 and len(rows)==90 and len(docs)==122 and all(response_path(PRIVATE,x).read_bytes()==pack(ack(x)) for x in docs),"complete")
    check(fin["requests"]==1404 and fin["dispatched"]==1399 and fin["pilot_posted"]==266073780 and fin["total_outstanding_nano"]==1617420 and fin["authorization_reserve_nano"]==40,"totals")
    files={}
    for p in ROOT.iterdir():
        if not p.is_file() or p.name=="INTEGRATION_EXTENSION_MANIFEST.json":continue
        check(not p.is_symlink() and (p.name==".gitignore" or p.suffix in (".py",".md",".json",".jsonl",".html",".log")),"unexpected")
        if p.suffix!=".py":check(not any(t in p.read_bytes() for t in [b"sk-or-v1-",b"Bearer ",b"OPENROUTER_API_KEY",b"gen-",b"total_credits"]),p.name)
        files[p.name]=sha(p.read_bytes())
    check(all(files[k]==v for k,v in readj(ROOT/"REGRESSION_RESULTS.json")["files"].items()),"adapter")
    doc=dict(version="PilotResume211",live_enabled=False,scope=[211,240],predecessor=LINK,prior_cursor=210,launched=len(cells),cursor=cursor,base=base,files=files)
    target=ROOT/"INTEGRATION_EXTENSION_MANIFEST.json"
    if not target.exists():save(target.name,doc)
    check(readj(target)==doc,"artifact drift")
    print("Verified",len(files),sha(target.read_bytes()))
if __name__=="__main__":verify()
