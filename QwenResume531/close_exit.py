from coordinator import *
from reports import summarize
b=Bank()
assert (PRIVATE/'cancel').exists()
with b.tx() as d:
 assert d.execute('select state from qrunr14').fetchone()[0]=='QP296'
 rows=d.execute("select q.meta,r.record,r.generation,o.proof from qreqr14 q join receiptsqwtrialr14 r using(id) join windowsqwtrialr14 w using(slot) join outcomesqwtrialr14 o using(h) where q.record is null and o.kind='verified'").fetchall()
 assert len(rows)==2
for m,r,g,p in rows:
 q,x,v=map(json.loads,(m,r,p))
 assert sha(g.encode())==x['generation_hash'] and v['charge']==nano(x['reported_usd'])<=q['maximum']
 assert q['slot'] in (73,74) and x['http']==200 and (x['reasoning_tokens']>0)==(q['reasoning']=='on')
 identity.validate(q['mapping'],[x['response_identity'],v['identity']],P)
with b.tx() as d:
 for pos,ep in d.execute('select pos,episode from qclaimr14 where ended is null').fetchall():
    assert pos in (316,317)
    path=PRIVATE/ep
    ev=[port.public(e) for e in port.runner.replay(path,False)]
    assert ev[-1]['event_type']=='request_started' and sum(e['event_type']=='action_executed' for e in ev)==5
    d.execute("update qclaimr14 set ended=?,seal=?,outcome='null' where pos=?",(time.time(),filehash(path/'events.jsonl'),pos))
for m,r,g,p in rows:
 q,x,v=map(json.loads,(m,r,p))
 x.update(generation_identity=v['identity'],independent_nano=v['charge'],confirmed_usd=usd(v['charge']),status='received before process exit, verified offline after exit')
 with b.tx() as d:d.execute('insert into idsqwtrialr14 values(?,?,?)',(q['slot'],'generation',json.dumps(v['identity'])))
 b.complete(q,x,g,v['charge'],None)
b.finish()
last=next(PRIVATE.glob('worker-*')).stat().st_mtime
save('EXIT.json',dict(reason='Process ended during settlement. 304 and 305 unsealed. Both receipts verified separately, no final dispatch. Elapsed estimated from heartbeat.',completed=305,elapsed=last-(PRIVATE/'consumed').stat().st_mtime,peak=3,pid=14352,live_enabled=False))
print(readj(ROOT/'EXIT.json'))
