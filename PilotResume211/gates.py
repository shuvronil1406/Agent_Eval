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
    for j in range(0,30,5):
        data=[quote(c,OBS,*Fake().metadata())[0] for c in CELLS[j:j+5]]
        check(len(set(data))==1,"guardrail")
    remaining=AVAILABLE-needed(211)
    coverage([dict(maximum=remaining,actual=None)],211,0,0)
    reject(coverage,[dict(maximum=remaining+1,actual=None)],211,0,0)
    coverage([dict(maximum=10**9,actual=remaining)],211,0,0)
    r=dict(maximum=120000000,actual=None,run='unit-22',config=C['M5']['hash'])
    capacity([r],'M5',0,'unit-22')
    reject(capacity,[r],'M5',1,'unit-22')
    reject(capacity,[dict(r,actual=0)]*60,'M5',1,'unit-22')
    check(cooldown("90")==90 and cooldown(None)>=60,"cooldown")
    r=dict(position=212,bounded_rate=True)
    check(can_continue(r,[]) and not can_continue(r,[203]) and can_continue(r,[202]) and not can_continue(r,[211,202]) and not can_continue({},[]),"thresholds")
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
            check(tuple(d.execute("select count(*),sum(actual) from resolutionr211").fetchone())==(1,0),"duplicate")
            check(exposure([dict(actual=None,maximum=HELD)])==HELD and exposure([dict(actual=0,maximum=HELD)])==0,"release")
            check(safe(b.rows(d)[0]),"hold retained")
            for _ in range(2):append_once(d,"later",1200,"synthetic")
            check(tuple(d.execute("select count(*),sum(actual) from resolutionr211").fetchone())==(2,1200),"late")
        b.checkpoint(211,"synthetic",None,True)
        b.begin(CELLS[1])
        s=Session(b,Fake("timeout"),CELLS[1])
        reject(s.call,OBS)
        check(not can_continue(s.rows[-1],[211]),"timeout")
        b.finish()
    with Bank().tx() as d:
        handoff(d)
        check(tuple(d.execute("select count(*),sum(maximum),sum(actual) from provider_grants where stage like '7B.%' or stage in ('PilotCompletion','PilotFinal','PilotResume149','PilotResume164','PilotResume197')").fetchone())==(1314,1029185370,256046860),"grants")
        for n in (200,):check(json.loads(d.execute("select detail from sealsr197 where pos=?",(n,)).fetchone()[0])==json.loads((R197/f"CHECKPOINT_{n}.json").read_bytes()),"checkpoint")
        check(sum(e["event_type"]=="action_executed" for tr in json.loads((R197/"COMBINED_REPLAY.json").read_bytes()) for e in tr["events"])==1309,"dispatch")
    old=json.loads((R197/"REPLAY_INDEX.json").read_bytes())[:210]
    check([x['position'] for x in old if x['objective_success'] is None]==[13,17,25,121,128,144,148,163,196,210] and [x['position'] for x in old if x['status']=='censored']==[13,17,121,128,144,148,163,196,210],"prefix")
    audit=json.loads((R197/"FINANCIAL_AUDIT.json").read_bytes())
    check((audit["pilot_posted"],audit["total_outstanding_nano"],audit["authorization_reserve_nano"])==(256546940,HELD,40),"balances")
    check(sum(r["posted_nano"] for r in old)==audit["pilot_posted"] and 10**9-audit["pilot_posted"]-HELD-40==AVAILABLE,"funding")
    settlements=json.loads((R197/"SETTLEMENT_RECORDS.json").read_bytes())
    check(len(settlements)==70 and sum(r["actual"] for r in settlements)==7549540 and all(r["dispatched"] for r in settlements),"prior receipts")
    from retrospective import review
    save("CHECKPOINT_210.json",review())
    save("CARRY.json",dict(parent=LINK,holds=[dict(position=128,slot=59,maximum=660130),dict(position=144,slot=117,maximum=957290)],http=429,charge=None,held=HELD,posted=256546940,available=AVAILABLE,admitted_history=1029185370,reserve=40,unit_attempts=0,unit_exposure=0,m4=0,m5=0,reason="Explicit rejections. No generation ID or attributable billing record. Hold full maxima. No balance inference."))
    return dict(parity_groups=6,carry=True,exact_cutoffs=True,duplicate=True,cooldown=True,thresholds=True,restart_disabled=True,partial_prefix=True,late=True,ambiguous=True)
