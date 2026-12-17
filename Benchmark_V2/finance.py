"""Simulation only. No live adapter or credentials."""
import sqlite3, threading
from decimal import Decimal as D
from pathlib import Path
from contextlib import closing
UNIT=D('0.000000001')
def units(x):
    n=D(str(x))/UNIT
    if not n.is_finite() or n<0 or n!=int(n):raise ValueError('invalid nano-USD')
    return int(n)
def usd(n):return format(n*UNIT,'f')
class Ledger:
    def __init__(self,file,limits):
        self.file=file
        self.limits={k:units(v) for k,v in limits.items()}
        self.lock=threading.Lock()
        with closing(sqlite3.connect(file)) as db:
            db.execute('create table if not exists charges(id primary key,experiment,model,run,amount integer,status, simulated integer default 1)')
    def reserve(self,key,c,price='0.000001',retry=0,max_retry=0):
        if price is None or not 0<=retry<=max_retry:return False
        n=units(price)
        with self.lock,closing(sqlite3.connect(self.file)) as db,db:
            db.execute('begin immediate')
            if db.execute("select count(*) from charges where status in ('uncertain','excess')").fetchone()[0]:return False
            args=(c['experiment_id'],c['config_id'],c['run_id'])
            if n>self.limits['request']:return False
            for k,val in [('project',None),*zip(('experiment','model','run'),args)]:
                total=db.execute('select coalesce(sum(amount),0) from charges'+(' where '+k+'=?' if val else ''),(val,) if val else ()).fetchone()[0]
                if total+n>self.limits[k]:return False
            db.execute("insert into charges values(?,?,?,?,?,'reserved',1)",(key,*args,n))
            return True
    def settle(self,key,actual):
        with self.lock,closing(sqlite3.connect(self.file)) as db,db:
            db.execute('begin immediate')
            row=db.execute('select amount,status from charges where id=?',(key,)).fetchone()
            if not row or row[1] not in ('reserved','uncertain'):raise ValueError('duplicate or unknown settlement')
            n=row[0] if actual is None else units(actual)
            status='uncertain' if actual is None else 'excess' if n>row[0] else 'posted'
            db.execute('update charges set amount=?,status=? where id=?',(n,status,key))
    def snapshot(self):
        with closing(sqlite3.connect(self.file)) as db:
            sums=dict(db.execute('select status,sum(amount) from charges group by status'))
        cap=self.limits['experiment']
        return dict(approved_usd=usd(cap),posted_usd=usd(sums.get('posted',0)+sums.get('excess',0)),
                    pending_usd=usd(sums.get('uncertain',0)),reserved_usd=usd(sums.get('reserved',0)),remaining_usd=usd(cap-sum(sums.values())))
    @staticmethod
    def bound(rates,counts):
        if any(rates.get(k) is None or not isinstance(counts.get(k),int) or counts[k]<0 for k in ('input','output','extra_reasoning','fee')):return None
        return usd(sum(units(rates[k])*counts[k] for k in ('input','output','extra_reasoning','fee')))
