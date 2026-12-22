from coordinator import *
from playwright.sync_api import sync_playwright
out=R/'qwen3.5-35b-a3b'
base=ROOT/'template-baseline'
def write(p,s):p.write_bytes(s.encode())
def put(p,d):write(p,json.dumps(d,indent=2)+'\n')
def get(p):return p.read_text(encoding='utf8')
rows=schedule()
pending,ctx,old=matrix()
with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as db:
    assert db.execute('select * from qrun').fetchall()==[(filehash(ROOT/'RUN_MANIFEST.json'),'closed')]
    assert db.execute('select pos,stage,ended from qclaim').fetchall()==[(1,'QC1',None)]
    assert all(db.execute('select count(*) from '+t).fetchone()==(0,) for t in ['qreq','dispatchqwtrial'])
    assert db.execute("select count(*),sum(actual),sum(state='uncertain') from provider_grants").fetchone()==(1444,280232320,5)
    assert db.execute("select count(*) from provider_grants where stage in ('QC1','QP1')").fetchone()==(0,)
for f,h in readj(ROOT/'RUN_MANIFEST.json')['files'].items():assert filehash(W/f)==h
assert not (out/'EPISODES.jsonl').stat().st_size
checks=[json.loads(x) for x in get(ROOT/'ENDPOINT_CHECKS.jsonl').splitlines()]
assert checks[0]['category']=='os_error' and all(x['http']==200 for x in checks[1:]) and len(checks)==8
msg="""The coordinator closed during the first compatibility claim, before any inference grant. The combined key lookup recorded an OS error with no HTTP status. Credits, catalog and route passed. All four isolated read-only checks later returned HTTP 200. The original cause remains unknown. The isolated reads cannot qualify a model response or reopen the authorization.

Twelve prior measurements qualified. Twelve planned calls remain unmeasured. The live coordinator ran for 26.06 seconds with zero paid requests, $0 spent and $0 new liability. No principal episodes started. All held-out tasks remain sealed. All 360 M5 versus M4 and 144 L4 versus L0 pairs lack both endpoints. No throughput, recovery, intervention, truncation or behavioral effect can be estimated. A single Qwen trial would still leave model and repetition generalization open.

A fresh linked authorization is required. Keep the first claim archived and check combined metadata before activating the next paid session. The other four models remain pending."""
write(out/'FINDINGS.md','# Qwen trial 1 | Stopped before collection\n\n'+msg+'\n\n'+get(base/'FINDINGS.md'))
write(out/'README.md','# Qwen trial 1\n\n'+msg+'\n\nFrom the project root run `python -B QwenPrincipal/verify_close.py` for offline reconciliation and rendering. This rebuilds the closure report from the preserved baseline. Live replay is unavailable. Fixture traces are excluded.\n')
note='Authorization closed before inference. 12 of 24 compatibility measurements verified from earlier evidence. The key lookup failed during launch and passed separately. All 720 episodes remain unlaunched. New spend $0.'
write(out/'REPORT.html',get(base/'REPORT.html').replace('Planning only. No principal observations.',note))
write(R/'index.html',get(base/'index.html').replace('<h1>Principal study reports</h1>','<h1>Principal study reports</h1><p>Qwen closed before inference. All other models pending.</p>').replace('Qwen3.5-35B-A3B</h2>DeepInfra · FP8<span>720 planned episodes','Qwen3.5-35B-A3B</h2>DeepInfra · FP8<span>0 of 720 launched').replace('No funding has been activated.','Qwen authorization closed with no spend.'))
p=W/'PROJECT_STATUS.md'
s=get(p)
if '## Qwen trial 1 | Closed' not in s:write(p,s.replace('\n\n','\n\n## Qwen trial 1 | Closed before inference\n\n'+msg+'\n\nSee [closure report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html) and QwenPrincipal/EXIT.json.\n\n',1))
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width in (390,1366):
        page=browser.new_page(viewport=dict(width=width,height=820),offline=True)
        errors=[]
        page.on('pageerror',lambda e:errors.append(type(e).__name__))
        page.goto((out/'REPORT.html').as_uri())
        assert not errors and page.locator('h1').inner_text() and page.locator('select').count()>=4 and page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.close()
    browser.close()
put(out/'RUN_MANIFEST.json',dict(state='closed',prior_verified=len(old),pending=len(pending),attempts=0,principal=0,liability_nano=0,paid_nano=0,exit=readj(ROOT/'EXIT.json'),desktop_mobile=True,files={str(p.relative_to(W)):filehash(p) for p in ROOT.iterdir() if p.is_file() and p.suffix in ('.py','.json','.jsonl','.csv')}))
inv=readj(base/'SHA256.json')
inv['files']={p.name:filehash(p) for p in sorted(out.iterdir()) if p.is_file() and p.name!='SHA256.json'}
put(out/'SHA256.json',inv)
prior=base/'parent-inventory.json'
if not prior.exists():prior.write_bytes((R/'SHA256.json').read_bytes())
parent=readj(prior)
for f in parent:
    if f=='index.html' or f.startswith(out.name+'/'):parent[f]=filehash(R/f)
    else:assert parent[f]==filehash(R/f),f
put(R/'SHA256.json',parent)
for folder,files in [(R,parent),(out,inv['files'])]:
    for f,h in files.items():assert filehash(folder/f)==h
print('Closed, ledger, desktop/mobile, hashes verified')
