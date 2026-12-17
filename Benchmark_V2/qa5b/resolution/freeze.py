"""Verify offline artifacts and publish once. Subsequent calls verify exact bytes."""
import sys,json,csv,ast
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent
Q=D.parent
R=Q.parent
sys.path.insert(0,str(Q))
from baseline import inventory,verify,digest,BASE,TASKS,VERSION,sources,models,plan,selection,realize
from finance import DEFAULT

def check(ok,detail):
    if not ok:raise ValueError(detail)
def sha(p):return digest(p.read_bytes())
def read(p):return p.read_text(encoding='utf8')
def rows(p):return list(csv.DictReader(read(p).splitlines()))
h=json.loads(read(Q/'integrity.json'))
verify()
orig=json.loads(read(Q/'original.json'))
check(inventory()==orig and len(orig)==1840,'historical drift')
for line in read(Q/'FILES.sha256').splitlines():
    value,name=line.split('  ',1)
    check(sha(Q/name)==value,name)
check(sources()==h['production_sources'] and digest(sources())==h['production_source_digest'],'source drift')
for name,value in h['guard_dependencies'].items():check(sha(R.parent/name)==value,name)
check(VERSION==h['benchmark_version']=='2.2.0','version')
check(digest(models())==h['model_registry'],'models')
p=plan('full')
check(p['metric_version']==h['metric_version']=='2.2.2' and p['simulated'] and p['protocol_version']=='2.2.0','protocol')
check(p['benchmark_hash']==h['realized_default'] and {k:digest(t) for k,t in TASKS.items()}==h['default_task_hashes'],'tasks')
check([len(selection(m)) for m in ['screening','pilot','held-out','full']]==[18,24,48,72],'splits')
check(len(BASE)==len(TASKS)==72 and Counter(k[:2] for k in BASE)==Counter({d+str(i):4 for d in 'ABCDEF' for i in (1,2,3)}),'quartets')
for name in ['matrix','signal','reach']:
    filename='confirmation-'+name+'.csv'
    check(sha(D/filename)==sha(Q/filename),filename)
matrix=rows(D/'SCIENTIFIC_ACCEPTANCE_MATRIX.csv')
prior=rows(Q/'SCIENTIFIC_ACCEPTANCE_MATRIX.csv')
check(len(matrix)==len(prior)==72 and {r['task'] for r in matrix}==set(BASE),'coverage')
for r,old in zip(matrix,prior):
    k=r['task']
    check(all(r[a]==v for a,v in old.items()) and all(r[a] for a in ['purpose','observables','procedure','supported','unsupported','limitation','annotations']),k)
    check(r['oracle']=='pass' and digest(realize(BASE[k],842001))==r['instance_sha256'],k)
reach=rows(D/'confirmation-reach.csv')
check(len(reach)==720 and {(int(r['seed']),r['task'],r['guard']) for r in reach}=={(s,k,l) for s in [842001,842002] for k in BASE for l in ('L0','L1','L2','L3','L4')},'reachability')
check(Counter(r['status'] for r in reach)==dict(direct=676,alternative=12,exhausted=32),'reach results')
check('288' in read(D/'science.log') and '704 traces' in read(Q/'final_metric.log'),'QA')
check('Ran 9 tests' in read(D/'operations.log') and read(D/'operations.log').strip().endswith('OK'),'operations')
ui=read(D/'browser.log')
ids=ast.literal_eval(ui.split('observer hashes ')[1].split(' replay events')[0])
check(len(ids)==3 and len(set(ids))==1 and 'scorer process distinct True' in ui and 'browser external requests []' in ui,'isolation')
check(all(x in read(D/'archives.log') for x in h['archive']),'reconciliation')
files=[Q/'FILES.sha256',Q/'integrity.json',Q/'open-loop.csv',Q/'final_metric.log',Q/'STAGE_5B_QA_REPORT.md',R/'models.json',R/'spec/EXPERIMENTAL_PROTOCOL.md',R/'spec/SCORING_SPECIFICATION.md',R/'v1_manifest.json',R/'remediation/git_hashes.json',*sorted(D.glob('*.md')),*sorted(D.glob('*.py')),*sorted(D.glob('*.csv')),*sorted(D.glob('*.log'))]
freeze=dict(title=read(D/'EXPERIMENTAL_PROTOCOL.md').splitlines()[0][2:],decision='accepted offline only',stage='5B Option A',date='2026-12-17',
    authorization=dict(stage6=False,paid_inference=False,principal=False,approved_usd='0.00',success_tolerance='5 percentage points provisional only'),
    interpretation='1.0.0',scientific_protocol='2.3.0',execution_protocol=p['protocol_version'],observation_policy=p['observation_version'],
    annotations='qa5b/resolution/SCIENTIFIC_ACCEPTANCE_MATRIX.csv',historical_finding='Strong planning and adaptation requirement failed and remains rejected',
    hash_scheme='SHA-256 on file bytes. Structured digests use bridge.encode. Production filenames tasks.json and contracts.json resolve under spec/.',
    financial_enforcement=dict(simulated_only=True,limits=DEFAULT,implementation_sha256=sha(R/'finance.py'),verification='operations.log'),
    registry_schema=json.loads(read(R/'spec/contracts.json'))['registry'],chromium=ui.split()[1],
    limitations=['Fixed procedures and public history can suffice','Exposure selected by guard condition','Shared transition code in trusted local evaluator','Legacy source lineage incomplete','Physical media restore untested','Limited scenario clusters and no equivalence inference'],
    deferred=['OpenRouter identity, pricing, balance and route','Native reasoning and usage','Prompt compatibility','Actual billing and retries'],
    evidence_sha256={x.relative_to(R).as_posix():sha(x) for x in files},**{k:v for k,v in h.items() if k!='stage5b_changed'})
target=R/'BENCHMARK_FREEZE_MANIFEST.json'
data=(json.dumps(freeze,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()
if not target.exists():
    with target.open('xb') as f:f.write(data)
check(data==target.read_bytes(),'manifest mismatch')
print('Verified offline freeze',sha(target),len(files),'direct artifacts')

