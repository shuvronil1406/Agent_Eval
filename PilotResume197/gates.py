from test_unit import *
def reject(fn,*a):
    try:fn(*a)
    except Blocked:return
    raise AssertionError("expected hold")
class Rate(Fake):
    def send(self,b,raw,q,t):
        b.take(raw,q,t)
        return 429,dict(error=dict(code=429)),'90'
def gates():
    from disposition import verify
    save("PRIOR_REFERENCE.json",verify())
    for j in [0,*range(4,44,5)]:
        data=[quote(c,OBS,*Fake().metadata())[0] for c in CELLS[j:j+5 if j else 4]]
        check(len(set(data))==1,"guardrail")
    remaining=AVAILABLE-needed(197)
    coverage([dict(maximum=remaining,actual=None)],197,0,0)
    reject(coverage,[dict(maximum=remaining+1,actual=None)],197,0,0)
    coverage([dict(maximum=10**9,actual=remaining)],197,0,0)
    r=dict(maximum=120000000-14348040,actual=None,run='unit-20',config=C['M5']['hash'])
    capacity([r],'M5',0,'unit-20')
    reject(capacity,[r],'M5',1,'unit-20')
    reject(capacity,[dict(r,actual=0)]*16,'M5',1,'unit-20')
    check(cooldown("90")==90 and cooldown(None)>=60,"cooldown")
    r=dict(position=198,bounded_rate=True)
    check(can_continue(r,[]) and not can_continue(r,[189]) and can_continue(r,[188]) and not can_continue(r,[197,188]) and not can_continue({},[]),"thresholds")
    with TemporaryDirectory() as t:
        path=Path(t)/'fixture.sqlite'
        b=Bank(path);b.start();b.begin(CELLS[0])
        s=Session(b,Rate(),CELLS[0])
        s.intact=lambda:True
        reject(s.call,OBS)
        check(can_continue(s.rows[0],[]),'explicit')
        check(len(s.rows)==1 and s.rows[0]["retry_after_seconds"]==90 and s.rows[0]["billing_status"]=="uncertain","new hold")
        reject(Bank(path).start)
        with b.tx() as d:
            for _ in range(2):append_once(d,"prior",0,"independent fixture")
            reject(append_once,d,"prior",1,"other")
            check(tuple(d.execute("select count(*),sum(actual) from resolutionr197").fetchone())==(1,0),"duplicate")
            check(exposure([dict(actual=None,maximum=HELD)])==HELD and exposure([dict(actual=0,maximum=HELD)])==0,"release")
            check(safe(b.rows(d)[0]),"hold retained")
            for _ in range(2):append_once(d,"later",1200,"synthetic")
            check(tuple(d.execute("select count(*),sum(actual) from resolutionr197").fetchone())==(2,1200),"late")
        b.checkpoint(197,"synthetic",None,True)
        b.begin(CELLS[1])
        s=Session(b,Fake("timeout"),CELLS[1])
        reject(s.call,OBS)
        check(not can_continue(s.rows[-1],[197]),"timeout")
        b.finish()
    with Bank().tx() as d:
        handoff(d)
        check(tuple(d.execute("select count(*),sum(maximum),sum(actual) from provider_grants where stage like '7B.%' or stage in ('PilotCompletion','PilotFinal','PilotResume149','PilotResume164')").fetchone())==(1244,984588230,248497320),"grants")
        for n in (170,180,190):check(json.loads(d.execute("select detail from sealsr164 where pos=?",(n,)).fetchone()[0])==json.loads((R164/f"CHECKPOINT_{n}.json").read_bytes()),"checkpoint")
        check(sum(e["event_type"]=="action_executed" for tr in json.loads((R164/"COMBINED_REPLAY.json").read_bytes()) for e in tr["events"])==1239,"dispatch")
    old=json.loads((R164/"REPLAY_INDEX.json").read_bytes())[:196]
    check([x['position'] for x in old if x['objective_success'] is None]==[13,17,25,121,128,144,148,163,196] and [x['position'] for x in old if x['status']=='censored']==[13,17,121,128,144,148,163,196],"prefix")
    audit=json.loads((R164/"FINANCIAL_AUDIT.json").read_bytes())
    check((audit["pilot_posted"],audit["total_outstanding_nano"],audit["authorization_reserve_nano"])==(248997400,HELD,40),"balances")
    check(sum(r["posted_nano"] for r in old)==audit["pilot_posted"] and 10**9-audit["pilot_posted"]-HELD-40==AVAILABLE,"funding")
    settlements=json.loads((R164/"SETTLEMENT_RECORDS.json").read_bytes())
    check(len(settlements)==207 and sum(r["actual"] for r in settlements)==50118900 and all(r["dispatched"] for r in settlements),"prior receipts")
    check(sum(r["requests"] for r in old[190:])==45 and sum(r["posted_nano"] for r in old[190:])==14384660,"unit carry")
    check(old[-1]["requests"]==1 and "#registry" in old[-1]["frames"][0]["raw_action"],"final prefix")
    m4=dict(maximum=120000000-36620,actual=None,run="unit-20",config=C["M4"]["hash"])
    capacity([m4],"M4",0,"unit-20")
    reject(capacity,[m4],"M4",1,"unit-20")
    reject(capacity,[dict(m4,actual=0)]*59,"M4",1,"unit-20")
    save("CARRY.json",dict(parent=LINK,holds=[dict(position=128,slot=59,maximum=660130),dict(position=144,slot=117,maximum=957290)],http=429,charge=None,held=HELD,posted=248997400,available=AVAILABLE,admitted_history=984588230,reserve=40,unit_attempts=45,unit_exposure=14384660,m4=36620,m5=14348040,reason="Explicit rejections. No generation ID or attributable billing record. Hold full maxima. No balance inference."))
    return dict(parity_groups=9,carry=True,exact_cutoffs=True,duplicate=True,cooldown=True,thresholds=True,restart_disabled=True,partial_prefix=True,late=True,ambiguous=True)
