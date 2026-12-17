from science import *
from importlib.metadata import version
from collections import Counter
from platform import platform
from zipfile import ZipFile
a=json.loads((Q/'original.json').read_bytes())
b=inventory()
changes=[k for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k)]
require(not changes,changes)
v1=json.loads((R/'v1_manifest.json').read_bytes())['files']
require(len(v1)==401)
verify()
exact=sum(digest((R.parent/name).read_bytes())==entry['sha256'] for name,entry in v1.items())
snapshot={p:digest((R.parent/p).read_bytes()) for p in v1 if '/guardrails/' in p or p.endswith(('/agent.py','/actions.py'))}
archive={}
for parent in (ARCHIVE,PREVIOUS):
    for mf in parent.glob('*/manifest.json'):
        folder=mf.parent
        p=load(folder)
        runs=list(saved(folder))
        partial=list(folder.glob('interrupted/*.json'))
        for cp in partial:
            ev=replay(folder/json.loads(cp.read_bytes())['path'])
            validate_binding(p,ev)
            require(ev[-1]['event_type']=='run_interrupted')
        archive[folder.name]=dict(version=p.get('version','2.0.0'),completed=len(runs),interrupted=len(partial),plan=digest(p))
require(sum(x['completed'] for x in archive.values() if x['version']=='2.0.0')==420)
with ZipFile(Q/'source-2.1.0.zip') as old:
    changes=[name for name in old.namelist() if old.read(name)!=(R/name).read_bytes()]
    old_sources={name:digest(old.read(name)) for name in old.namelist() if name.endswith(('.py','.html'))}
    for name in ('tasks.json','contracts.json'):old_sources[name]=digest((R/'spec'/name).read_bytes())
    require(digest(old_sources)=='bfc49fd009537f3d35463b0b5f0bff58768b7c2b8ab424cc62ceaa19f1d66592')
summary=dict(v1_working_hashes_exact=exact,v1_verified=len(v1),original_files=dict(Counter(k.split('/')[0] for k in b)),
             original_digest=digest(b),guard_dependencies=snapshot,archive=archive,
             stage5b_changed=changes,production_source_digest=digest(sources()),production_sources=sources(),
             python=sys.version,playwright=version('playwright'),platform=platform(),benchmark_version=VERSION,
             metric_version='2.2.2',realized_default=digest(list(TASKS.values())),
             model_registry=digest(models()),default_task_hashes={k:digest(t) for k,t in TASKS.items()})
(Q/'integrity.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
print(exact,len(b),changes,summary['production_source_digest'],summary['playwright'])

