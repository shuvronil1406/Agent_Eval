from test_unit import *
def reject(fn,*a):
    try:fn(*a)
    except Blocked:return
    raise AssertionError("expected hold")
class Rate(Fake):
    def send(self,b,raw,q,t):
        b.take(raw,q,t)
        return 429,{},'90'
def gates():
    from disposition import verify
    save("PRIOR_REFERENCE.json",verify())
    for j in [0,*range(2,112,5)]:
        data=[quote(c,OBS,*Fake().metadata())[0] for c in CELLS[j:j+5 if j else 2]]
        check(len(set(data))==1,"guardrail")
    remaining=AVAILABLE-needed(129)
    coverage([dict(maximum=remaining,actual=None)],129,0,0)
    reject(coverage,[dict(maximum=remaining+1,actual=None)],129,0,0)
    coverage([dict(maximum=10**9,actual=remaining)],129,0,0)
    r=dict(maximum=120000000-9452630,actual=None,run='unit-13',config=C['M5']['hash'])
    capacity([r],'M5',0,'unit-13')
    reject(capacity,[r],'M5',1,'unit-13')
    reject(capacity,[dict(r,actual=0)]*55,'M5',1,'unit-13')
    check(cooldown("90")==90 and cooldown(None)>=60,"cooldown")
    resolved=dict(http=429,billing_status="confirmed",status="reconciled_rejection",independent_nano=0)
    check(can_continue(resolved,False) and not can_continue(resolved,True) and not can_continue(dict(resolved,independent_nano=None),False),"429")
    with TemporaryDirectory() as t:
        path=Path(t)/'fixture.sqlite'
        b=Bank(path);b.start();b.begin(CELLS[0])
        s=Session(b,Rate(),CELLS[0])
        reject(s.call,OBS)
        check(len(s.rows)==1 and s.rows[0]["retry_after_seconds"]==90 and s.rows[0]["billing_status"]=="uncertain","new hold")
        reject(Bank(path).start)
        with b.tx() as d:
            for _ in range(2):append_once(d,"prior",0,"independent fixture")
            reject(append_once,d,"prior",1,"other")
            check(tuple(d.execute("select count(*),sum(actual) from resolutionpc").fetchone())==(1,0),"duplicate")
            check(exposure([dict(actual=None,maximum=HELD)])==HELD and exposure([dict(actual=0,maximum=HELD)])==0,"release")
        b.finish()
    with Bank().tx() as d:
        handoff(d)
        check(tuple(d.execute("select count(*),sum(maximum) from provider_grants where stage like '7B.%'").fetchone())==(801,605245400),"prior")
        check(tuple(d.execute("select count(*),sum(actual) from provider_grants where stage like '7B.%' and actual is not null").fetchone())==(797,143392260),"posted")
        check(sum(e["event_type"]=="action_executed" for tr in json.loads((B31/"COMBINED_REPLAY.json").read_bytes()) for e in tr["events"])==797,"dispatch")
    old=json.loads((B31/"REPLAY_INDEX.json").read_bytes())[:128]
    check([x['position'] for x in old if x['objective_success'] is None]==[13,17,25,121,128] and old[-1]['frames'][0]['executed_action']['source']=='malformed_recovery',"prefix")
    save("CARRY.json",dict(parent=HANDOFF,position=128,slot=59,http=429,original_status='censored',charge=None,held=HELD,posted=143892340,available=AVAILABLE,admitted_history=605245400,unit_attempts=65,unit_exposure=13868350,m5_exposure=9452630,reason="No generation ID or attributable billing record. Carry full maximum without a settlement. No balance inference."))
    return dict(parity_groups=23,carry=True,exact_cutoffs=True,duplicate=True,cooldown=True,second_rejection_stops=True,restart_disabled=True,partial_prefix=True)
