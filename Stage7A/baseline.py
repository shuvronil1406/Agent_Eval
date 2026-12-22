from pathlib import Path
import json,hashlib,subprocess,sys,os,sqlite3
os.environ.pop("OPENROUTER_API_KEY",None)
D=Path(__file__).resolve().parent
R=D.parent
B=R/"Benchmark_V2"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def save(n,x):(D/n).write_bytes((json.dumps(x,indent=2,ensure_ascii=False)+"\n").encode())
def need(x,msg="verification"):
    if not x:raise ValueError(msg)
def verify():
    head="2951ebecda47a47916ec9a06650a6ed9455b1752"
    need(subprocess.check_output(["git","rev-parse","HEAD"],cwd=R).decode().strip()==head)
    need(not subprocess.call(["git","diff","--quiet",head],cwd=R))
    pinned={"Stage6B31/INTEGRATION_EXTENSION_MANIFEST.json":"a4b05335279c8f440389c489eceb5afe5587b1582dc400d3cfd131c0912d6ea4"}
    refs={}
    while pinned:
        n,h=pinned.popitem()
        need(sha(R/n)==h,n)
        if n in refs:continue
        refs[n]=h
        m=read(R/n)
        for k in ("base","baseline"):
            if isinstance(m.get(k),dict):pinned.update(m[k])
        for path,d in m.get("files",{}).items():
            file=(R if n.startswith("Stage6A/") else (R/n).parent)/path
            need(file.name!=".env" and sha(file)==d,path)
    need(refs["Stage6B3/INTEGRATION_EXTENSION_MANIFEST.json"]=="186887c0708b5875bbde2a065c245bc25e3d635241ffaac00bdf5a01435eb714")
    need(refs["Benchmark_V2/BENCHMARK_FREEZE_MANIFEST.json"]=="18af777301ba4c9b9075a60c20054de3ce6cb0483af8cb4e6c8bbb80e3f8216b")
    checks={}
    for cmd in ("-O Benchmark_V2/qa5b/resolution/freeze.py","Stage6B2/verify.py","Stage6B22/verify.py --hashes","Stage6B31/check.py"):
        checks["python -B "+cmd]=subprocess.check_output([sys.executable,"-B",*cmd.split()],cwd=R).decode().strip()
    files=[R.parent/"Codex_V2_Master_Prompts.md",*B.glob("qa5b/*.md"),*B.glob("qa5b/resolution/*.md"),*B.glob("spec/*.md"),*B.glob("qa5b/resolution/*.csv"),*R.glob("Stage6*/*.md"),R/"Stage6B22/MOE_MODEL_REGISTRY.json"]
    sources={os.path.relpath(p,R).replace(chr(92),"/"):dict(bytes=len(p.read_bytes()),lines=len(p.read_text(encoding="utf-8-sig").splitlines()),sha256=sha(p)) for p in files}
    ledger=B/"results_5b/project.sqlite"
    need(hashlib.sha256(str(ledger.resolve()).casefold().encode()).hexdigest()=="8a229f9a89018150e5fb088349bd7952caf081316af3b534d9c6d70d7e0eacde")
    db=sqlite3.connect(ledger.as_uri()+"?mode=ro",uri=True)
    db.execute("pragma query_only=1")
    need(db.execute("pragma integrity_check").fetchone()==("ok",))
    for table in ("seq63","seq631"):need(db.execute("select phase from "+table).fetchall()==[("closed",)])
    rows=db.execute("select state,maximum,actual from provider_grants where scope='actual' order by rowid").fetchall()
    need(rows==[("discrepancy" if i==0 else "confirmed",10000000,x) for i,x in enumerate([25140,81860,28780,31200])])
    need(json.loads(db.execute("select evidence from resolution631 join provider_grants using(id) where state='discrepancy'").fetchone()[0])==read(R/"Stage6B31/LEDGER_DISCREPANCY_RESOLUTION.json"))
    db.close()
    fin=read(R/"Stage6B31/FINANCIAL_RECONCILIATION.json")
    need(fin["actual_usd"]=="0.000166980" and fin["project_remaining_usd"]=="9.410770188" and fin["integration_remaining_usd"]=="0.499833020")
    print(len(refs),len(sources),checks)
    return dict(head=head,identities=refs,verified_inputs=sources,checks=checks,closed_ledger=fin,external_balance=None,live_enabled=False)
if __name__=="__main__":save("BASELINE_VERIFICATION.json",verify())

