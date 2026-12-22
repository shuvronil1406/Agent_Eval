from coordinator import *
from playwright.sync_api import sync_playwright
out=R/'qwen3.5-35b-a3b'
base=W/'QwenPrincipal/template-baseline'
def write(p,s):p.write_bytes(s.encode())
def put(p,d):write(p,json.dumps(d,indent=2)+'\n')
def get(p):return p.read_text(encoding='utf8')
rows=schedule()
pending,ctx,old=matrix()
with closing(sqlite3.connect(PROJECT.as_uri()+'?mode=ro',uri=True)) as db:
    assert db.execute('select * from qrunr2').fetchall()==[(filehash(ROOT/'RUN_MANIFEST.json'),'closed')]
    assert db.execute('select pos,ended is null from qclaimr2 order by pos').fetchall()==[(1,0),(2,1),(3,0)]
    assert db.execute('select count(*) from dispatchqwtrialr2').fetchone()==(0,)
    assert db.execute("select count(*),sum(actual),sum(state='uncertain') from provider_grants").fetchone()==(1447,280356240,6)
    assert db.execute("select count(*) from provider_grants where stage='QP1'").fetchone()==(0,)
    rec=[]
    for pos,state,actual,m,record in db.execute("select pos,state,actual,maximum,record from qreqr2 join provider_grants using(id) order by pos"):
        x=json.loads(record)
        assert x['payload']==pending[pos-1]['expected'] and x['sent_at']
        if pos==2:assert state=='uncertain' and actual is None and m==2276950 and not x.get('response_id')
        else:
            valid(x)
            assert state=='confirmed' and actual==x['independent_nano']==db.execute('select actual from resolutionqwtrialr2 where id=?',(x['id'],)).fetchone()[0]
        rec.append(dict(position=pos,state=state,actual=actual,maximum=m,payload=x['payload'],sent=x['sent_at'],config=x['cid']))
    assert len(rec)==3 and sum(r['actual'] or 0 for r in rec)==123920
for f,h in readj(ROOT/'RUN_MANIFEST.json')['files'].items():assert filehash(W/f)==h
assert not (out/'EPISODES.jsonl').stat().st_size
checks=[json.loads(x) for x in get(ROOT/'ENDPOINT_CHECKS.jsonl').splitlines()]
assert len(checks)==8 and all(x['http']==200 for x in checks)
msg="""All four provider checks passed before activation and again on refresh. Three compatibility calls were sent. M4 calls 1 and 3 produced valid actions with zero reported reasoning tokens and independently verified charges. Call 2 has a send timestamp but no recorded HTTP status, generation ID, usage or action. The transport or response-processing cause remains unknown. The completed-wave counter shows one because call 3 settled during shutdown. The ledger verifies two.

Fourteen of 24 measurements qualify including twelve reused. One is unresolved and nine remain untouched, starting with call 4. No retries or replacements. The runner closed after 59.77 seconds including preflight with peak concurrency two including settlement. Confirmed spend was $0.000123920 with $0.002276950 held separately. Prior obligations remain unchanged.

No principal episodes started. The 480 held-out and 240 pilot-exposed assignments remain unlaunched. All 360 mode pairs and 144 level contrasts lack both endpoints. No behavioral findings, principal throughput or ETA can be estimated. A single model and trial would also limit generalization.

Recovery requires the original second response and independent billing evidence or an explicit protocol amendment addressing the missing measurement. A billing record alone cannot establish a valid action. The run is closed and other models remain pending."""
write(out/'FINDINGS.md','# Qwen trial 1 | Stopped before collection\n\n'+msg+'\n\n'+get(base/'FINDINGS.md'))
write(out/'README.md','# Qwen trial 1\n\n'+msg+'\n\nFrom the project root run `python -B QwenRenew/verify_close.py` for offline reconciliation and rendering. This rebuilds the closure report from the preserved baseline. Live replay is unavailable. Fixture traces are excluded.\n')
note='Closed during compatibility. 14 of 24 verified, one unresolved send and nine untouched. No principal launches. Confirmed $0.000123920 plus $0.002276950 held.'
write(out/'REPORT.html',get(base/'REPORT.html').replace('Planning only. No principal observations.',note))
write(R/'index.html',get(base/'index.html').replace('<h1>Principal study reports</h1>','<h1>Principal study reports</h1><p>Qwen stopped during compatibility. All other models pending.</p>').replace('Qwen3.5-35B-A3B</h2>DeepInfra · FP8<span>720 planned episodes','Qwen3.5-35B-A3B</h2>DeepInfra · FP8<span>0 of 720 launched').replace('No funding has been activated.','Qwen compatibility interrupted. Principal spend $0.'))
p=W/'PROJECT_STATUS.md'
s=get(p)
if '## Renewed Qwen trial 1 | Closed' not in s:write(p,s.replace('\n\n','\n\n## Renewed Qwen trial 1 | Closed during compatibility\n\n'+msg+'\n\nSee [closure report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html) and QwenRenew/EXIT.json.\n\n',1))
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
put(out/'RUN_MANIFEST.json',dict(state='closed',prior_verified=len(old),verified=14,untouched=9,attempts=3,requests=rec,principal=0,liability_nano=2276950,paid_nano=123920,exit=readj(ROOT/'EXIT.json'),desktop_mobile=True,files={str(p.relative_to(W)):filehash(p) for p in ROOT.iterdir() if p.is_file() and p.suffix in ('.py','.json','.jsonl','.csv')}))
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
