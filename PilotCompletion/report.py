from findings import *
def report():
    data=project()
    pairs=contrasts(data)
    check(len(data)==240 and len(pairs)==168 and [r['position'] for r in data]==list(range(1,241)),"schedule")
    save('REPLAY_INDEX.json',data)
    save("COMBINED_REPLAY.json",readj(B31/"COMBINED_REPLAY.json")+readj(ROOT/"SEALED_REPLAY.json"))
    fin=readj(ROOT/"FINANCIAL_RECONCILIATION.json")
    tot=fin["total"]
    check(sum(r['posted_nano'] for r in data)==143892340+tot['posted_nano'] and sum(r['admitted_nano'] for r in data)==605245400+tot['admitted_nano'],'accounting')
    fin.update(total_outstanding_nano=HELD+tot["outstanding_nano"],pilot_posted=143892340+tot['posted_nano'],pilot_admitted=605245400+tot['admitted_nano'],requests=801+tot['requests'],per_position=[{k:r.get(k) for k in ('position','requests','posted_nano','admitted_nano','outstanding_nano')} for r in data])
    fin.update(holds=[dict(position=128,nano=HELD),dict(position=144,nano=957290)],dispatched=913)
    check(sum(r['outstanding_nano'] for r in data)==fin['total_outstanding_nano']==1617420,"holds")
    save('FINANCIAL_AUDIT.json',fin)
    g=group(data)
    from supplement import analyze
    analyze(data)
    notes=findings(data,pairs)
    lead=(ROOT/'OBSERVATIONS.md').read_text(encoding='utf-8-sig').strip()
    first=dict(base=142,comparison=143)
    src=(ROOT/'template.html').read_text(encoding='utf-8-sig')
    for k,v in dict(COUNTS=f"{g['attempted']} attempted  ·  {g['scored']} scored  ·  {240-g['attempted']} unlaunched  ·  {sum(p['paired'] for p in pairs)} of 168 contrasts available  |  Confirmed pilot USD {fin['pilot_posted']/1e9:.9f}",LEAD=lead,NOTES=notes,START=[first['base'],first['comparison']],PAIRS=pairs,DATA=data).items():
        src=src.replace('__'+k+'__',json.dumps(v,allow_nan=False).replace('<',r'\u003c'))
    (ROOT/'PILOT_REPORT.html').write_bytes(src.encode())
    print(g)
if __name__=='__main__':report()
