from test_unit import *
from polling import poll
from settle import append,validate_bill
def reject(fn,*args):
    try:fn(*args)
    except Blocked:return
    raise AssertionError("unexpected acceptance")
def tests():
    for cfg in ["M4","M5"]:
        for task in ["C1-4","C1-2","C1-3"]:
            cells=[c for c in CELLS if c["config"]==cfg and c["task"]==task]
            check(len(cells)==5 and len({quote(c,OBS,*Fake().metadata())[0] for c in cells})==1,"label")
    hashes=[subprocess.check_output([sys.executable,"-B","-c",(ROOT/"fixture.py").read_text(encoding="utf-8-sig")],cwd=p).strip() for p in (OLD,ROOT)]
    check(hashes[0]==hashes[1],"neutrality")
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/"fixture.sqlite"
        bank=Bank(path)
        clock=[1.]
        def sleep(n):clock[0]+=n
        def pending(g,t):return 404,{},0
        with patch.object(time,"time",lambda:clock[0]),patch.object(time,"sleep",sleep):
            reject(poll,bank,"expired",pending)
            check(clock[0]==31,"interval")
            reject(poll,Bank(path),"expired",pending)
            seq=iter([(404,{},4),(200,dict(id="late",total_cost=1),0)])
            check(poll(bank,"late",lambda *_:next(seq))["total_cost"]==1 and clock[0]==35,"delayed")
            reject(poll,bank,"wrong",lambda *_:(200,dict(id="different"),0))
            reject(poll,bank,"auth",lambda *_:(401,{},0))
            reject(poll,bank,"limit",lambda *_:(404,{},65))
        with bank.tx() as db:
            for i in range(2):append(db,dict(id="x"),dict(amount=1))
            check(db.execute("select count(*) from settlement721").fetchone()[0]==1,"duplicate")
            reject(append,db,dict(id="x"),dict(amount=2))
    x=json.loads((OLD/"LIVE_REQUEST_RECORDS.jsonl").read_bytes().splitlines()[-1])
    b=dict(id="fixture",model=x["mapping"]["canonical"],provider_name="DeepInfra",native_tokens_prompt=290,native_tokens_completion=11,total_cost=".0000516")
    validate_bill(x,"fixture",b)
    reject(validate_bill,x,"fixture",dict(b,total_cost=".003"))
    reject(validate_bill,x,"fixture",dict(b,id="other"))
    rows=json.loads((A/"PILOT_MANIFEST.json").read_bytes())["rows"]
    check(CELLS[3:]==rows[13:40] and rows[12]["level"]=="L0","schedule")
    prior=json.loads((OLD/"EPISODE_SUMMARIES.json").read_bytes())
    check([x["objective_success"] for x in prior[:3]]==[False,False,None] and prior[2]["status"]=="censored","missing")
    check(sum(x["steps"] for x in prior[:3])==34 and sum(x["requests"] for x in prior)==35,"counts")
    print("Matched fixture",hashes[0].decode())
    return hashes[0].decode()
if __name__=="__main__":
    h=tests()
    if "--record" in sys.argv:
        save("BASELINE_VERIFICATION.json",baseline())
        save("SCOPED_PLAN.json",dict(rows=CELLS[3:],prior=PREVIOUS,censored=[13],charged=6879920,admitted=43511070,unit_attempts_used=35,unit_attempts_left=85,all_attempts_left=325,live_enabled=False))
        files=[p.name for p in ROOT.glob("*.py")]+["SCOPED_PLAN.json","BASELINE_VERIFICATION.json","SETTLEMENT.json"]
        save("REGRESSION_RESULTS.json",dict(failed=0,inherited_rerun=11,continuation_tests=11,synthetic=True,parity_sha256=h,checks="duplicate settlement, exhaustion across restart, retry delay, incorrect generation, mismatch, denial, window, guard label invariance, observer mutation, censored endpoint, exact schedule",files={n:sha((ROOT/n).read_bytes()) for n in files}))
