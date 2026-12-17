import random,re,threading,sqlite3
from finance import Ledger,units,limits_for,DEFAULT,usd
from runner import *
ARCHIVE=ROOT/'results'
PREVIOUS=ROOT/'results_5a'
RESULTS=ROOT/'results_5b'
PROJECT=RESULTS/'project.sqlite'
def check_models(snapshot):
    for key,c in snapshot.items():
        validate_model(c)
        if not re.fullmatch('[a-zA-Z0-9_-]+',key) or key!=c['config_id'] or c.get('hash')!=digest({k:v for k,v in c.items() if k!='hash'}):
            raise ValueError('configuration identity')
def sources():
    return {p.name:digest(p.read_bytes()) for p in [*sorted(ROOT.glob('*.py')),ROOT/'spec/tasks.json',ROOT/'spec/contracts.json',ROOT/'report.html',ROOT/'dashboard.html']}
def validate_model(c):
    if (set(c)-set(CONTRACT['registry'].split())-{'policy'} or set(CONTRACT['registry'].split())-{'hash'}-set(c)
        or c.get('verification') is not None or c.get('temperature') is not None
        or any(not isinstance(c.get(k),str) or not c[k] for k in ('family','display_name','version','config_id'))
        or c.get('route_allowlist')!=['offline'] or c.get('fallback') is not False or
        c.get('policy') not in ('direct','alternate') or c.get('capabilities')!={'scripted':True}
        or c.get('reasoning_support')!='unknown' or c.get('reasoning_requested') is not None
        or c.get('reasoning_effective') is not None or c.get('openrouter_id') is not None
        or c.get('pricing_id')!='mock-v1' or c.get('principal_eligible') is not False
        or c.get('screening_eligible') is not False or c.get('max_output')!=256
        or c.get('max_reasoning') is not None or c.get('context_limit') is not None):
        raise ValueError('only declared offline capabilities allowed')

DEMO={'B1-1':None,'F1-3':None,'F2-2':['poll']*5+['resolve'],'F2-3':['poll','mirror']*3+['resolve'],'E2-2':None,'F3-1':None}
def models(file=ROOT/'models.json'):
    result={}
    for c in json.loads(file.read_bytes()):
        key=c['config_id']
        if not re.fullmatch('[a-zA-Z0-9_-]+',key) or key in result or set(CONTRACT['registry'].split())-{'hash'}-set(c):raise ValueError('model schema')
        if set(c)-set(CONTRACT['registry'].split())-{'policy'}:raise ValueError('unrecognized configuration fields')
        if re.search(r'(?i)authorization|bearer |api[_-]?key|sk-or-|password|secret',encode(c)):raise ValueError('credential-like configuration')
        validate_model(c)
        result[key]=dict(c,hash=digest(c))
    return result
def selection(mode,ids=None):
    if mode in ['custom','repeated']:return [k for k in TASKS if k in (ids or [])]
    if mode=='demo':return list(DEMO)
    if mode=='full':return list(TASKS)
    if mode=='screening':return [k for k,t in TASKS.items() if t['screen']]
    if mode in ('pilot','held-out'):return [k for k,t in TASKS.items() if t['split']==mode]
    raise ValueError(mode)
def plan(mode='demo',configs=('reference',),ids=None,levels=None,trials=1,budget='0.1',registry=None,seed=None):
    verify()
    reg=registry or models()
    configs=list(dict.fromkeys(configs))
    levels=list(dict.fromkeys(levels or GUARDS))
    if mode not in ('demo','custom','repeated') and set(levels)!=set(GUARDS):raise ValueError('complete blocks required')
    keys=selection(mode,ids)
    if not keys or not configs or not 1<=trials<=100 or not set(levels)<=set(GUARDS):raise ValueError('selection')
    snapshot={k:reg[k] for k in configs}
    check_models(snapshot)
    if any(c['route_allowlist']!=['offline'] or c['policy'] not in ('direct','alternate') for c in snapshot.values()):raise ValueError('live disabled')
    jobs=[]
    for trial in range(1,trials+1):
        rng=random.Random(20261217+trial)
        order=levels[:]
        rng.shuffle(order)
        dims={d:sorted({k[:2] for k in keys if k[0]==d}) for d in 'ABCDEF'}
        for arr in dims.values():rng.shuffle(arr)
        block=0
        while any(dims.values()):
            for d in rng.sample(list(dims),6):
                if not dims[d]:continue
                s=dims[d].pop()
                variants=[k for k in keys if k.startswith(s)]
                rng.shuffle(variants)
                for k in variants:
                    for model in rng.sample(configs,len(configs)):
                        for l in order[block:]+order[:block]:jobs.append([trial,k,model,l])
                    block=(block+1)%len(levels)
    units(budget)
    allocation={'pilot':'pilot','repeated':'repeats','full':'principal','held-out':'principal'}.get(mode,'integration')
    return dict(version=VERSION,metric_version='2.2.2',observation_version='2.2.0',protocol_version='2.2.0',allocation=allocation,stage_limits=DEFAULT,seed=seed,
                reference='909dabbd8c86f60273f9073f164f5453ab2364e3',experiment_id=uid(),mode=mode,simulated=True,created=now(),jobs=jobs,models=snapshot,budget=budget,
                benchmark_hash=digest(list(TASKS.values())),guard_hash=digest(manifest.read_bytes()),
                source_hash=digest(sources()))
def prepare(p,base=RESULTS):
    folder=base/p['experiment_id']
    folder.mkdir(parents=True,exist_ok=False)
    if p['source_hash']!=digest(sources()):raise ValueError('source changed')
    for name in sources():
        source=ROOT/name if name not in ('tasks.json','contracts.json') else ROOT/'spec'/name
        publish(folder/'source'/name,source.read_bytes())
    publish(folder/'manifest.json',encode(p))
    publish(folder/'manifest.sha256',digest(p))
    return folder
def load(folder):
    p=json.loads((folder/'manifest.json').read_bytes())
    if digest(p)!=(folder/'manifest.sha256').read_text():raise ValueError('manifest integrity')
    if folder.parent!=ARCHIVE and p.get('version') not in ('2.0.0','2.1.0',VERSION):raise ValueError('version')
    if p.get('version') in ('2.1.0',VERSION):
        check_models(p['models'])
        if p['experiment_id']!=folder.name:raise ValueError('folder identity mismatch')
        if digest({q.name:digest(q.read_bytes()) for q in (folder/'source').iterdir()})!=p['source_hash']:raise ValueError('source archive mismatch')
    return p
def validate_binding(p,events):
    h=events[0]
    config={k:v for k,v in h.items() if k not in ('event_type','event_id','utc','monotonic_ns','sequence','previous_hash','manifest_hash','episode_config_hash','plan_hash','authorization_id')}
    t=realize(BASE[h['task_id']],p['seed'],h['trial_id'],p['version'])
    model=p['models'][h['config_id']]
    tape=t['paths'][int(model['policy']=='alternate')]
    if p['mode']=='demo' and model['policy']=='direct':tape=DEMO[t['id']] or tape
    expected=dict(manifest_hash=digest(p),episode_config_hash=digest(config),config_hash=model['hash'],
        task_hash=digest(t),plan_hash=digest(tape),source_hash=p['source_hash'],benchmark_hash=p['benchmark_hash'],
        experiment_id=p['experiment_id'],task_version=p['version'],schema_version=p['version'])
    if p['version']==VERSION:expected['metric_version']=p['metric_version']
    if any(h[k]!=v for k,v in expected.items()) or events[1]['seed']!=t['seed'] or events[1]['guard_hash']!=p['guard_hash']:
        raise ValueError('episode binding')
def saved(folder):
    seen=set()
    for i,cp in enumerate(sorted(folder.glob('done/*.json'))):
        d=json.loads(cp.read_bytes())
        path=(folder/d['path']).resolve()
        if not path.is_relative_to((folder/'runs').resolve()) or path in seen or i!=int(cp.stem):raise ValueError('invalid checkpoint order')
        seen.add(path)
        if (path/'seal').read_text()!=d['seal'] or d['cursor']!=i:raise ValueError('checkpoint')
        yield path
def run(folder,listener=lambda e:None,control=lambda:None):
    verify()
    p=load(folder)
    if p['benchmark_hash']!=digest(list(TASKS.values())):raise ValueError('catalog drift')
    if p.get('version')!=VERSION or p.get('stage_limits')!=DEFAULT:raise ValueError('unapproved allocation')
    if p['allocation']!={'pilot':'pilot','repeated':'repeats','full':'principal','held-out':'principal'}.get(p['mode'],'integration'):raise ValueError('allocation')
    if len(set(map(tuple,p['jobs'])))!=len(p['jobs']):raise ValueError('duplicate cell')
    PROJECT.parent.mkdir(exist_ok=True,parents=True)
    if not PROJECT.exists() and (any(PROJECT.parent.glob('*/runs/*')) or (folder/'runs').exists()):
        raise ValueError('missing ledger: restore before resuming')
    ledger=Ledger(PROJECT,limits_for(p))
    # SQLite releases this exclusive lease when the process exits, even on crash.
    lock=sqlite3.connect(folder/'lease.sqlite',timeout=0)
    lock.execute('begin exclusive')
    try:
        previous=list(saved(folder))
        for i,path in enumerate(previous):
            events=replay(path)
            if events[-1]['event_type']!='run_completed':raise ValueError('interrupted checkpoint')
            h=events[0]
            validate_binding(p,events)
            if h['experiment_id']!=p['experiment_id'] or [h[k] for k in ['trial_id','task_id','config_id','condition']]!=p['jobs'][i]:raise ValueError('mismatched checkpoint')
        if (folder/'complete').exists():
            if len(previous)!=len(p['jobs']) or (folder/'complete').read_text()!=digest(p):raise ValueError('incomplete archive')
            return
        if p['source_hash']!=digest(sources()):raise ValueError('source drift, start a fresh experiment')
        exposure=ledger.snapshot()
        if exposure['blocked'] or units(exposure['pending_usd']):raise ValueError('unsettled reservation')
        known=set(previous)
        for cp in folder.glob('interrupted/*.json'):
            partial=folder/json.loads(cp.read_bytes())['path']
            events=replay(partial)
            validate_binding(p,events)
            if events[-1]['event_type']!='run_interrupted':raise ValueError('incorrect interruption')
            known.add(partial.resolve())
        if any(path.parent.resolve() not in known for path in folder.glob('runs/**/events.jsonl')):
            raise ValueError('unindexed attempt requires reconciliation')
        with Browser() as b:
            for cursor,(trial,k,model,l) in enumerate(p['jobs']):
                if cursor<len(previous):continue
                if control()=='stop':
                    publish(folder/('interrupted-'+uid()+'.json'),encode(dict(event_type='run_interrupted',reason='operator',cursor=cursor,pending_requests=[])))
                    return
                c=p['models'][model]
                t=realize(BASE[k],p['seed'],trial)
                path=t['paths'][int(c['policy']=='alternate')]
                if p['mode']=='demo' and c['policy']=='direct':path=DEMO[k] or path
                aid=uid()
                rid=uid()
                dest=folder/'runs'/model/'offline'/rid/str(trial)/(k+'@'+t['version'])/l/aid
                meta=dict(experiment_manifest_hash=digest(p),source_hash=p['source_hash'],approval='simulation-'+p['experiment_id'],experiment_id=p['experiment_id'],mode=p['mode'],run_id=rid,attempt_id=aid,trial_id=trial,config_id=model,config_hash=c['hash'],
                    reasoning=c['reasoning_effective'] or 'unknown',queue={'completed':cursor,'pending':len(p['jobs'])-cursor})
                result=episode(b,t,l,path,dest,listener,meta,ledger,control)
                cp=dict(cursor=cursor,path=dest.relative_to(folder).as_posix(),seal=(dest/'seal').read_text())
                if result is None:
                    publish(folder/'interrupted'/f'{aid}.json',encode(cp))
                    return
                publish(folder/'done'/f'{cursor:06}.json',encode(cp))
            if b.requests:raise RuntimeError("unexpected browser traffic")
        publish(folder/'complete',digest(p))
    finally:lock.close()

def financials(folder,p=None):
    p=p or load(folder)
    complete={x.parents[3].name for x in saved(folder)}
    if p.get('version') in ('2.1.0',VERSION):
        file=PROJECT if p['version']==VERSION else folder.parent/'project.sqlite'
        if not file.exists():raise ValueError('missing project ledger')
        ledger=Ledger(file,limits_for(p))
        stats=ledger.snapshot(complete)
        with ledger.transaction() as db:
            charges=dict(db.execute('select run,sum(actual) from requests where experiment=? group by run',(p['experiment_id'],)))
    else:
        db=sqlite3.connect('file:'+str((folder/'mock.sqlite').resolve().as_posix())+'?mode=ro',uri=True)
        try:charges=dict(db.execute("select run,sum(amount) from charges where status='posted' group by run"))
        finally:db.close()
        total=sum(charges.values())
        comparable=sum(charges[k] for k in complete)
        stats=dict(posted_usd=usd(total),comparable_usd=usd(comparable),excluded_usd=usd(total-comparable),simulated_ledger=True)
    interrupted=0
    for cp in folder.glob('interrupted/*.json'):
        path=folder/json.loads(cp.read_bytes())['path']
        interrupted+=charges.get(path.parents[3].name) or 0
    stats['interrupted_usd']=usd(interrupted)
    return stats
