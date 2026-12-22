from coordinator import *
v=readj(ROOT/'LOOKUP65.json')
assert v['verified'] and (PRIVATE/'cancel').exists()
b=Bank()
with b.tx() as d:
 m,r,g=d.execute('select q.meta,r.record,r.generation from qreqr16 q join receiptsqwtrialr16 r using(id) where slot=65 and q.record is null').fetchone()
 q,x=map(json.loads,(m,r))
 assert v['generation_hash']==sha(g.encode())==x['generation_hash'] and v['charge']==nano(x['reported_usd'])<=q['maximum']
 identity.validate(q['mapping'],[x['response_identity'],v['identity']],P)
 for pos,ep in d.execute('select pos,episode from qclaimr16 where ended is null').fetchall():
    assert pos in (379,381)
    h=filehash(PRIVATE/ep/'events.jsonl')
    assert h==readj(ROOT/'RECOVERY_CHECK.json')['prefix'][pos-373]['events_sha256']
    d.execute("update qclaimr16 set ended=?,seal=?,outcome='null' where pos=?",(time.time(),h,pos))
 d.execute('insert into idsqwtrialr16 values(?,?,?)',(65,'generation',json.dumps(v['identity'])))
x.update(generation_identity=v['identity'],independent_nano=v['charge'],confirmed_usd=usd(v['charge']),status='received before interruption, independently verified after exit, never dispatched')
b.complete(q,x,g,v['charge'],None)
b.finish()
last=next(PRIVATE.glob('worker-*')).stat().st_mtime
with b.tx() as d:
 peak=d.execute("select max(json_extract(record,'$.in_flight')) from qreqr16").fetchone()[0]
 print(d.execute("select count(*),sum(actual),sum(state='uncertain') from provider_grants").fetchone()[:])
save('EXIT.json',dict(reason='Local process exit, 367 and 369 unsealed. Slot 65 verified by one separately authorized read. Elapsed estimated from heartbeat.',completed=370,elapsed=last-(PRIVATE/'consumed').stat().st_mtime,peak=peak,live_enabled=False))
print(readj(ROOT/'EXIT.json'),readj(ROOT/'QUEUE.json')['pace'])
