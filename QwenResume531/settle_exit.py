from coordinator import *
import billing
from contextlib import contextmanager
class Recovery:
    @contextmanager
    def tx(self):
        with closing(sqlite3.connect(PROJECT)) as d:
            d.row_factory=sqlite3.Row
            with d:
                d.execute('begin immediate')
                yield d
    def freeze(self,h):pass
b=Recovery()
b.turn=b
assert (ROOT/'.private/cancel').exists()
with b.tx() as d:
    for h,n in d.execute("select h,n from readsqwtrialr14 join windowsqwtrialr14 using(h) left join outcomesqwtrialr14 using(h,n) where slot in (73,74) and kind is null and started<?",(time.time()-60,)).fetchall():
        d.execute("insert into outcomesqwtrialr14 values(?,?,?,'missing_reply',0,'{}')",(h,n,time.time()))
    rows=d.execute('select slot,r.generation,r.record from qreqr14 q join receiptsqwtrialr14 r using(id) where slot in (73,74) and q.record is null').fetchall()
for slot,g,r in rows:
    try:
        x=json.loads(r)
        bill=billing.poll(b,x,g)
        billing.validate(x,g,bill)
        print(slot,'verified',nano(bill['total_cost']))
    except Exception as e:print(slot,type(e).__name__,str(e) if isinstance(e,Blocked) else '')

