from findings import *
def report():
    data=project()
    pairs=contrasts(data)
    check(len(data)==240 and len(pairs)==168 and [r['position'] for r in data]==list(range(1,241)),"schedule")
    save('REPLAY_INDEX.json',data)
    save("COMBINED_REPLAY.json",readj(R197/"COMBINED_REPLAY.json")+readj(ROOT/"SEALED_REPLAY.json"))
    fin=readj(ROOT/"FINANCIAL_RECONCILIATION.json")
    prior=readj(R197/"FINANCIAL_AUDIT.json")["pilot_posted"]
    check(prior==256546940 and fin["previous_posted"]==prior and readj(R197/"FINANCIAL_AUDIT.json")["authorization_reserve_nano"]==40,"prior reserve")
    fin.update(previous_posted=prior,authorization_reserve_nano=40,ledger_remaining_nano=10**9-prior-HELD-fin["total"]["posted_nano"]-fin["total"]["outstanding_nano"])
    fin["reserve_origin"]="At 164 the supplied $0.198878540 exceeded the prior ledger $0.198878500 by $0.000000040. The difference still reduces authority and is excluded from confirmed charges."
    tot=fin["total"]
    check(sum(r['posted_nano'] for r in data)==256546940+tot['posted_nano'] and sum(r['admitted_nano'] for r in data)==1029185370+tot['admitted_nano'],'accounting')
    fin.update(total_outstanding_nano=HELD+tot["outstanding_nano"],pilot_posted=256546940+tot['posted_nano'],pilot_admitted=1029185370+tot['admitted_nano'],requests=1314+tot['requests'],per_position=[{k:r.get(k) for k in ('position','requests','posted_nano','admitted_nano','outstanding_nano')} for r in data])
    fin.update(holds=[dict(position=r["position"],nano=r["outstanding_nano"]) for r in data if r["outstanding_nano"]],dispatched=sum(e["event_type"]=="action_executed" for tr in readj(ROOT/"COMBINED_REPLAY.json") for e in tr["events"]))
    check(sum(r['outstanding_nano'] for r in data)==fin['total_outstanding_nano'] ,"holds")
    fin["operator_stop_148"]="After seven reconciled dispatches, the prior operator installed stop_pf to prevent further grants. The generic pregrant_malformed diagnostic records this local rejection, with no eighth grant or inference. The original sealed censored prefix and trigger are unchanged."
    fin["supervision_163"]="Challenge publication stopped before grant eight. Seven confirmed, no new hold."
    fin["supervision_196"]="Challenge 243 lacked a fresh acknowledgement before decision two. One dispatch settled, no second grant. Sealed without score. TargetClosedError recorded at exit."
    fin["metadata_210"]="Four settled dispatches. No fifth grant. No additional exposure. See INTERRUPTION.json and ENDPOINT_CHECKS.jsonl."
    save('FINANCIAL_AUDIT.json',fin)
    g=group(data)
    from supplement import analyze
    analyze(data)
    notes=findings(data,pairs)
    lead=(ROOT/'OBSERVATIONS.md').read_text(encoding='utf-8-sig').strip()
    first=dict(base=222,comparison=224)
    src=(ROOT/'template.html').read_text(encoding='utf-8-sig')
    for k,v in dict(COUNTS=f"{g['attempted']} attempted  ·  {g['scored']} scored  ·  {240-g['attempted']} unlaunched  ·  {sum(p['paired'] for p in pairs)} of 168 contrasts available  |  Confirmed pilot USD {fin['pilot_posted']/1e9:.9f}",LEAD=lead,NOTES=notes,START=[first['base'],first['comparison']],PAIRS=pairs,DATA=data).items():
        src=src.replace('__'+k+'__',json.dumps(v,allow_nan=False).replace('<',r'\u003c'))
    (ROOT/'PILOT_REPORT.html').write_bytes(src.encode())
    print(g)
if __name__=='__main__':report()
