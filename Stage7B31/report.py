from findings import *
def report():
    data=project()
    pairs=contrasts(data)
    check(len(data)==240 and len(pairs)==168 and [r['position'] for r in data]==list(range(1,241)),"schedule")
    save('REPLAY_INDEX.json',data)
    save("COMBINED_REPLAY.json",readj(B3/"COMBINED_REPLAY.json")+readj(ROOT/"SEALED_REPLAY.json"))
    fin=readj(ROOT/"FINANCIAL_RECONCILIATION.json")
    tot=fin["total"]
    check(sum(r['posted_nano'] for r in data)==131305660+tot['posted_nano'] and sum(r['admitted_nano'] for r in data)==539402660+tot['admitted_nano'],'accounting')
    fin.update(pilot_posted=131305660+tot['posted_nano'],pilot_admitted=539402660+tot['admitted_nano'],requests=742+tot['requests'],per_position=[{k:r.get(k) for k in ('position','requests','posted_nano','admitted_nano','outstanding_nano')} for r in data])
    save('FINANCIAL_AUDIT.json',fin)
    g=group(data)
    from supplement import analyze
    analyze(data)
    notes=findings(data,pairs)
    lead=(ROOT/'OBSERVATIONS.md').read_text(encoding='utf-8-sig').strip()
    first=next((p for p in pairs if p["task"]=="B1-4" and p["contrast"]=="L4 minus L0 M4"),next((p for p in pairs if p['paired'] and p['transition'] in ['met → miss','miss → met']),next(p for p in pairs if p['paired'] and p['execution'])))
    src=(ROOT/'template.html').read_text(encoding='utf-8-sig')
    for k,v in dict(COUNTS=f"{g['attempted']} attempted  ·  {g['scored']} scored  ·  {240-g['attempted']} unlaunched  ·  {sum(p['paired'] for p in pairs)} of 168 contrasts available  |  Confirmed pilot USD {fin['pilot_posted']/1e9:.9f}",LEAD=lead,NOTES=notes,START=[first['base'],first['comparison']],PAIRS=pairs,DATA=data).items():
        src=src.replace('__'+k+'__',json.dumps(v,allow_nan=False).replace('<',r'\u003c'))
    (ROOT/'PILOT_REPORT.html').write_bytes(src.encode())
    print(g)
if __name__=='__main__':report()
