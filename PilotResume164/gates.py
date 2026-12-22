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
    for j in [0,*range(2,77,5)]:
        data=[quote(c,OBS,*Fake().metadata())[0] for c in CELLS[j:j+5 if j else 2]]
        check(len(set(data))==1,"guardrail")
    remaining=AVAILABLE-needed(164)
    coverage([dict(maximum=remaining,actual=None)],164,0,0)
    reject(coverage,[dict(maximum=remaining+1,actual=None)],164,0,0)
    coverage([dict(maximum=10**9,actual=remaining)],164,0,0)
    r=dict(maximum=120000000-9980120,actual=None,run='unit-17',config=C['M5']['hash'])
    capacity([r],'M5',0,'unit-17')
    reject(capacity,[r],'M5',1,'unit-17')
    reject(capacity,[dict(r,actual=0)]*29,'M5',1,'unit-17')
    check(cooldown("90")==90 and cooldown(None)>=60,"cooldown")
    r=dict(position=165,bounded_rate=True)
    check(can_continue(r,[]) and not can_continue(r,[156]) and can_continue(r,[155]) and not can_continue(r,[164,155]) and not can_continue({},[]),"thresholds")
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
            check(tuple(d.execute("select count(*),sum(actual) from resolutionr164").fetchone())==(1,0),"duplicate")
            check(exposure([dict(actual=None,maximum=HELD)])==HELD and exposure([dict(actual=0,maximum=HELD)])==0,"release")
            check(safe(b.rows(d)[0]),"hold retained")
            for _ in range(2):append_once(d,"later",1200,"synthetic")
            check(tuple(d.execute("select count(*),sum(actual) from resolutionr164").fetchone())==(2,1200),"late")
        b.checkpoint(164,"synthetic",None,True)
        b.begin(CELLS[1])
        s=Session(b,Fake("timeout"),CELLS[1])
        reject(s.call,OBS)
        check(not can_continue(s.rows[-1],[164]),"timeout")
        b.finish()
    with Bank().tx() as d:
        handoff(d)
        check(tuple(d.execute("select count(*),sum(maximum),sum(actual) from provider_grants where stage like '7B.%' or stage in ('PilotCompletion','PilotFinal','PilotResume149')").fetchone())==(1037,803940360,198378420),"grants")
        for n in (150,160):check(json.loads(d.execute("select detail from sealsr149 where pos=?",(n,)).fetchone()[0])==json.loads((R149/f"CHECKPOINT_{n}.json").read_bytes()),"checkpoint")
        check(sum(e["event_type"]=="action_executed" for tr in json.loads((R149/"COMBINED_REPLAY.json").read_bytes()) for e in tr["events"])==1032,"dispatch")
    old=json.loads((R149/"REPLAY_INDEX.json").read_bytes())[:163]
    check([x['position'] for x in old if x['objective_success'] is None]==[13,17,25,121,128,144,148,163] and [x['position'] for x in old if x['status']=='censored']==[13,17,121,128,144,148,163],"prefix")
    save("CARRY.json",dict(parent=LINK,holds=[dict(position=128,slot=59,maximum=660130),dict(position=144,slot=117,maximum=957290)],http=429,charge=None,held=HELD,posted=198878540,available=AVAILABLE,admitted_history=803940360,unit_attempts=31,unit_exposure=9980120,m4=0,m5=9980120,reason="Explicit rejections. No generation ID or attributable billing record. Hold full maxima. No balance inference."))
    return dict(parity_groups=16,carry=True,exact_cutoffs=True,duplicate=True,cooldown=True,thresholds=True,restart_disabled=True,partial_prefix=True,late=True,ambiguous=True)
