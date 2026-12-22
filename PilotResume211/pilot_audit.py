from analysis_block import *
def verify():
    with closing(getdb()) as db:
        handoff(db)
        cursor,state=db.execute("select cursor,state from unitr211").fetchone()
        check(state=="closed","cursor")
        out=[]
        prior=[]
        for r in db.execute("select * from attemptsr211 join provider_grants using(id) order by slot"):
            x=json.loads(r["record"] or r["meta"])
            a=db.execute("select actual from resolutionr211 where id=?",(r["id"],)).fetchone()
            sent=bool(db.execute("select 1 from dispatchr211 where id=?",(r["id"],)).fetchone())
            if r['actual'] is None:
                check(not sent and not a and r["state"] in ("uncertain","pending"),"hold")
                if x.get("bounded_rate"):
                    check(x["http"]==429 and not r["generation"] and x["accepted"] is False,"bounded rejection")
                    if len(prior)>=2 or (prior and x['position']-prior[-1]<10):check(cursor==x["position"],"rate threshold")
                    prior.append(x["position"])
            else:check(a and a[0]==r['actual']==x['independent_nano'],"settled")
            out.append(dict(position=r["position"],slot=r["slot"],decision=x["decision"],http=x.get("http"),dispatched=sent,reservation=r['maximum'],actual=r["actual"],state=r["state"],cooldown_policy_seconds=x.get("retry_after_seconds"),minimum_spacing=x.get("pacing_seconds"),pacing_wait_ms=x.get("pacing_wait_ms"),latency_ms=x.get("latency_ms")))
    data=readj(ROOT/'REPLAY_INDEX.json')
    fin=readj(ROOT/'FINANCIAL_AUDIT.json')
    check([x['position'] for x in data[:210] if x['objective_success'] is None]==[13,17,25,121,128,144,148,163,196,210],"history")
    check(sum(x['dispatched'] for x in out)+1309==fin['dispatched'] and len(out)+1314==fin['requests'],'dispatch')
    check(sum(x["reservation"] for x in out if x["actual"] is None)+HELD==fin["total_outstanding_nano"],"holds")
    check(10**9-fin["total_outstanding_nano"]-fin["pilot_posted"]-fin["authorization_reserve_nano"]==nano(fin["pilot_remaining_usd"]),"capacity")
    for n in range(220,cursor,10):
        group=data[n-10:n]
        rec=readj(ROOT/f"CHECKPOINT_{n}.json")
        check([x['position'] for x in rec["cells"]]==[x['position'] for x in group] and sum(x["attempts"] for x in rec["cells"])==sum(x["requests"] for x in group)<=120,"unit")
    ops=readj(ROOT/"OPERATIONS.json")
    check(sum(r['interventions'] for r in data if r['status']=='complete')==sum(x['controller']!='allow' and data[x['position']-1]['status']=='complete' for x in ops),'interventions')
    return out
if __name__=='__main__':save('SETTLEMENT_RECORDS.json',verify())
