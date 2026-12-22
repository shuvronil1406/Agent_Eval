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
    assert db.execute("select * from qrunr3").fetchall()==[(filehash(ROOT/'RUN_MANIFEST.json'),'closed')]
    assert not db.execute("select 1 from provider_grants where stage='QP1'").fetchone()
    rec=[]
    for suffix in ['r2','r3']:
        assert not db.execute(f'select 1 from dispatchqwtrial{suffix}').fetchone()
        for pos,state,actual,m,record,g in db.execute(f"select pos,state,actual,maximum,record,generation from qreq{suffix} join provider_grants using(id) order by pos"):
            x=json.loads(record)
            assert x['payload']==pending[pos-1]['expected'] and x['sent_at'] and x['cid']=='M4'
            if pos in (2,10):
                assert state=='uncertain' and actual is None and g is None and not x.get('http') and 'raw_action' not in x
                assert not db.execute(f'select 1 from receiptsqwtrial{suffix} where id=?',(x['id'],)).fetchone()
                assert not db.execute(f'select 1 from idsqwtrial{suffix} where slot=?',(x['slot'],)).fetchone()
                if pos==10:assert x['exception_type']=='RemoteDisconnected'
            else:
                valid(x)
                assert state=='confirmed' and actual==x['independent_nano']==db.execute(f'select actual from resolutionqwtrial{suffix} where id=?',(x['id'],)).fetchone()[0]
            rec.append(dict(position=pos,state=state,actual=actual,maximum=m,payload=x['payload'],sent=x['sent_at'],config=x['cid'],exception=x.get('exception_type'),source=pending[pos-1]['source_pilot']))
    assert [r['position'] for r in rec]==list(range(1,12))
    assert sum(r['actual'] or 0 for r in rec)==668520 and sum(r['maximum'] for r in rec if r['actual'] is None)==4520080
    assert Counter(r['config_id'] for r in csvrows(R/'COMPATIBILITY.csv') if r['request_sha256'] in old)=={'M4':1,'M5':11}
for f,h in readj(ROOT/'RUN_MANIFEST.json')['files'].items():assert filehash(W/f)==h
assert not (out/'EPISODES.jsonl').stat().st_size
checks=[json.loads(x) for x in get(ROOT/'ENDPOINT_CHECKS.jsonl').splitlines()]
assert all(any(x['endpoint']==k and x['http']==200 for x in checks) for k in provider.paths)
msg="""The amended gate requires 23 verified responses with at most one operational gap. Of 24 planned contexts, 21 qualify (10 M4 off, 11 M5 on). All available actions passed the frozen schema, reasoning, length and settlement checks. No principal episode started. Nine new calls were planned, eight sent, seven validated. The runner recorded three in completed batches. Four additional verified receipts belong to the interrupted batch. Peak concurrent requests including settlement reached three over 74.83 seconds of coordinator time.

Two M4 first decisions are missing. Slot 2 (pilot 41, A3-1) lacks a response and generation ID. The read-only activity endpoint returned HTTP 403. Slot 10 (pilot 91, F1-1) recorded RemoteDisconnected about 15 seconds after send, without an HTTP status or generation ID. Neither has a recoverable receipt. No inference was repeated. These gaps prevent checking the off-mode action and truncation on those contexts. Missingness cannot be assumed random.

Slot 12 (M5, pilot 61) remains untouched. Even a valid response would yield only 22. Recovery requires original response and billing evidence for at least one gap to meet the current gate with a qualifying final call. Investigate the transport disconnect before any renewed launch. Cumulative confirmed charges are $0.000668520 with $0.004520080 reserved for both uncertain sends. Prior obligations remain protected.

All 480 held-out and 240 pilot-exposed assignments remain unlaunched. No principal behavior, throughput, intervention, truncation or ETA can be estimated. All 360 mode and 144 level contrasts lack both endpoints. Other models remain pending."""
write(out/'FINDINGS.md','# Qwen trial 1 | Stopped before collection\n\n'+msg+'\n\n'+get(base/'FINDINGS.md'))
write(out/'README.md','# Qwen trial 1\n\n'+msg+'\n\nFrom the project root run `python -B QwenAmend/verify_close.py` for offline reconciliation and rendering. This rebuilds the closure report from the preserved baseline. Live replay is unavailable. Fixture traces are excluded.\n')
note='Compatibility stopped. 21 of 24 verified (10 M4 and 11 M5), two M4 responses missing, one M5 untouched. Minimum 23 unreachable. No principal launches.'
write(out/'REPORT.html',get(base/'REPORT.html').replace('Planning only. No principal observations.',note))
write(R/'index.html',get(base/'index.html').replace('<h1>Principal study reports</h1>','<h1>Principal study reports</h1><p>Qwen stopped during compatibility. All other models pending.</p>').replace('Qwen3.5-35B-A3B</h2>DeepInfra · FP8<span>720 planned episodes','Qwen3.5-35B-A3B</h2>DeepInfra · FP8<span>0 of 720 launched').replace('No funding has been activated.','Qwen compatibility interrupted. Principal spend $0.'))
p=W/'PROJECT_STATUS.md'
s=get(p)
if '## Amended Qwen trial 1 | Closed' not in s:write(p,s.replace('\n\n','\n\n## Amended Qwen trial 1 | Closed during compatibility\n\n'+msg+'\n\nSee [closure report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html) and QwenAmend/EXIT.json.\n\n',1))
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
put(out/'RUN_MANIFEST.json',dict(state='closed',prior_verified=len(old),verified=21,untouched=1,attempts=11,requests=rec,principal=0,liability_nano=4520080,paid_nano=668520,exit=readj(ROOT/'EXIT.json'),desktop_mobile=True,files={str(p.relative_to(W)):filehash(p) for p in ROOT.iterdir() if p.is_file() and p.suffix in ('.py','.json','.jsonl','.csv')}))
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
