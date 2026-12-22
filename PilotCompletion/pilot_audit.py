from analysis_block import *
def verify():
    with closing(getdb()) as db:
        handoff(db)
        check(tuple(db.execute("select cursor,state from unitpc").fetchone())==(144,"closed"),"cursor")
        check(db.execute("select count(*) from dispatchpc").fetchone()[0]==116,"dispatch")
        out=[]
        for r in db.execute("select slot,position,record,maximum,state,actual,generation,id from attemptspc join provider_grants using(id) order by slot"):
            x=json.loads(r["record"])
            a=db.execute("select actual from resolutionpc where id=?",(r["id"],)).fetchone()
            sent=bool(db.execute("select 1 from dispatchpc where id=?",(r["id"],)).fetchone())
            if r['slot']==117:
                check(not sent and r['actual'] is None and not a and not r['generation'] and x['http']==429 and r['maximum']==957290 and x['decision']==4 and r['position']==144,"hold")
            else:check(a and a[0]==r['actual']==x['independent_nano'] and sent,"settled")
            out.append(dict(position=r["position"],slot=r["slot"],decision=x["decision"],http=x["http"],dispatched=sent,reservation=r['maximum'],actual=r["actual"],state=r["state"],cooldown_policy_seconds=x.get("retry_after_seconds")))
    check(len(out)==117 and sum(x['actual'] or 0 for x in out)==24874500,"totals")
    data=readj(ROOT/'REPLAY_INDEX.json')
    pairs=readj(ROOT/'CONTRASTS.json')
    check([x['position'] for x in data[:144] if x['objective_success'] is None]==[13,17,25,121,128,144] and all(x['status']=='unlaunched' for x in data[144:]),'coverage')
    check([p['contrast'][-2:] for p in pairs if p['task']=='B1-4' and p['paired'] and p['contrast'].startswith('M5')]==['L0','L1','L4'],'matched')
    check(sum(x['event_type']=='action_executed' for r in readj(ROOT/'COMBINED_REPLAY.json') for x in r['events'])==913,'dispatch')
    return out
if __name__=='__main__':save('SETTLEMENT_RECORDS.json',verify())
