"""Simulation only. No live adapter or credentials."""
import sqlite3, threading
from decimal import Decimal as D
from pathlib import Path
from contextlib import closing
UNIT=D('0.000000001')
def units(x):
    if x is None:raise ValueError('unknown charge')
    n=D(str(x))/UNIT
    if not n.is_finite() or n<0 or n!=int(n):raise ValueError('invalid nano-USD')
    return int(n)
def usd(n):return format(n*UNIT,'f')
from contextlib import contextmanager
import json
import time

DEFAULT={'project':'9.410937168','reserve':'1.41','unallocated':'0.000937168',
         'stages':{'integration':'0.50','pilot':'1','principal':'5','repeats':'1.50'}}
def limits_for(p):
    return dict(**DEFAULT,stage=p['allocation'],experiment=p['budget'],model=p['budget'],
                run=p['budget'],request='0.000001',experiment_id=p['experiment_id'])

class Ledger:
    """One SQLite file per simulation project. Monetary amounts use nano-USD."""
    def __init__(self,file,limits):
        self.file=Path(file)
        self.experiment=limits.get('experiment_id')
        self.stage=limits.get('stage','test')
        self.caps={k:units(limits[k]) for k in ['project','experiment','model','run','request']}
        self.stages={k:units(v) for k,v in limits.get('stages',{'test':limits['project']}).items()}
        self.protected=units(limits.get('reserve',0))+units(limits.get('unallocated',0))
        self.spendable=self.caps['project']-self.protected
        if self.spendable<0 or self.stage not in self.stages or self.stage in ('reserve','unallocated'):
            raise ValueError('invalid stage allocation')
        self.policy=json.dumps([self.caps['project'],self.protected,self.stages],sort_keys=True)
        with self.transaction() as db:
            db.execute('create table if not exists policy(id integer primary key, body text)')
            db.execute('insert or ignore into policy values(1,?)',(self.policy,))
            if db.execute('select body from policy').fetchone()[0]!=self.policy:raise ValueError('conflicting project policy')
            db.execute('create table if not exists approvals(experiment primary key,stage,limits,simulated,created)')
            db.execute("""create table if not exists requests(id text primary key,stage,experiment,model,run,
                maximum integer,actual integer,status,failed integer,retry integer,simulated integer,created)""")
            db.execute('create table if not exists journal(request,at,kind,amount)')
            if self.experiment:self.authorize(db,self.experiment)

    @contextmanager
    def transaction(self):
        with closing(sqlite3.connect(self.file,timeout=30)) as db,db:
            db.execute('begin immediate')
            yield db

    def authorize(self,db,x):
        record=(x,self.stage,json.dumps(self.caps,sort_keys=True),1)
        db.execute('insert or ignore into approvals values(?,?,?,?,?)',(*record,time.time_ns()))
        if db.execute('select experiment,stage,limits,simulated from approvals where experiment=?',(x,)).fetchone()!=record:
            raise ValueError('immutable simulation authorization')

    def reserve(self,key,c,price='0.000001',retry=0,max_retry=0,retry_of=None):
        if not key or price is None or not 0<=retry<=max_retry<=1 or bool(retry)!=bool(retry_of):return False
        n=units(price)
        x=c['experiment_id']
        if self.experiment and x!=self.experiment:return False
        if not x or not c['config_id'] or not c['run_id'] or n>self.caps['request']:return False
        with self.transaction() as db:
            self.authorize(db,x)
            if db.execute("select 1 from requests where status in ('uncertain','excess') or id=?",(key,)).fetchone():return False
            if retry:
                origin=db.execute('select experiment,model,run,status,failed,retry from requests where id=?',(retry_of,)).fetchone()
                if origin!=(x,c['config_id'],c['run_id'],'posted',1,0):return False
                db.execute('create table if not exists retry_links(original text primary key, child text unique)')
                if db.execute('select 1 from retry_links where original=?',(retry_of,)).fetchone():return False
            for where,params,limit in [
                ('1',(),self.spendable),('stage=?',(self.stage,),self.stages[self.stage]),
                ('experiment=?',(x,),self.caps['experiment']),
                ('experiment=? and model=?',(x,c['config_id']),self.caps['model']),
                ('experiment=? and run=?',(x,c['run_id']),self.caps['run'])]:
                used=db.execute('select coalesce(sum(coalesce(actual,maximum)),0) from requests where '+where,params).fetchone()[0]
                if used+n>limit:return False
            if retry:db.execute('insert into retry_links values(?,?)',(retry_of,key))
            db.execute("insert into requests values(?,?,?,?,?,?,NULL,'reserved',0,?,1,?)",
                       (key,self.stage,x,c['config_id'],c['run_id'],n,retry,time.time_ns()))
            db.execute("insert into journal values(?,?,'reserved',?)",(key,time.time_ns(),n))
            return True

    def settle(self,key,actual,failed=False):
        with self.transaction() as db:
            row=db.execute('select maximum,status,actual,failed,experiment from requests where id=?',(key,)).fetchone()
            if not row or (self.experiment and self.experiment!=row[4]):raise ValueError('unknown request')
            n=None if actual is None else units(actual)
            if row[1]!='reserved' and row[2]==n and row[3]==int(failed):return
            if row[1] not in ('reserved','uncertain'):raise ValueError('conflicting settlement')
            status='uncertain' if n is None else 'excess' if n>row[0] else 'posted'
            db.execute('update requests set actual=?,status=?,failed=? where id=?',(n,status,int(failed),key))
            db.execute('insert into journal values(?,?,?,?)',(key,time.time_ns(),status,n))

    def snapshot(self,completed=None):
        with self.transaction() as db:
            total,stage,blocked=db.execute("""select coalesce(sum(coalesce(actual,maximum)),0),
                coalesce(sum(case when stage=? then coalesce(actual,maximum) else 0 end),0),
                count(case when status in ('uncertain','excess') then 1 end) from requests""",(self.stage,)).fetchone()
            data=db.execute('select run,maximum,actual,status,failed,retry from requests where ? is null or experiment=?',
                            (self.experiment,self.experiment)).fetchall()
        sums=dict.fromkeys(['posted','reserved','pending','uncertain','released','failed','retried','excess','comparable','excluded'],0)
        for run,maximum,actual,status,failed,retry in data:
            if actual is None:
                sums['uncertain' if status=='uncertain' else 'reserved']+=maximum
                sums['pending']+=maximum
                continue
            sums['posted']+=actual
            sums['released']+=max(0,maximum-actual)
            sums['excess']+=max(0,actual-maximum)
            if failed:sums['failed']+=actual
            if retry:sums['retried']+=actual
            if completed is not None:sums['comparable' if run in completed else 'excluded']+=actual
        if completed is None:
            sums.pop('comparable')
            sums.pop('excluded')
        cap=self.caps['experiment']
        remaining=min(cap-sums['posted']-sums['pending'],self.spendable-total,self.stages[self.stage]-stage)
        sums.update(approved=cap,remaining=max(0,remaining) if not blocked else 0,project_exposure=total,stage_exposure=stage,protected=self.protected)
        return {k+'_usd':usd(v) for k,v in sums.items()}|{'simulated_ledger':True,'blocked':bool(blocked)}

    @staticmethod
    def bound(rates,counts):
        if any(rates.get(k) is None or not isinstance(counts.get(k),int) or counts[k]<0 for k in ('input','output','extra_reasoning','fee')):return None
        return usd(sum(units(rates[k])*counts[k] for k in ('input','output','extra_reasoning','fee')))
