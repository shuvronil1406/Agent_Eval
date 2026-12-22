from pathlib import Path
import json,csv,hashlib
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def check(ok,msg):
 if not ok:raise RuntimeError(msg)
plan=read(D/'PLAN.json')
for f,h in plan['files'].items():check(sha(D/f)==h,f)
for f,h in plan['inputs'].items():check(sha(D.parent/f)==h,f)
paths=sorted(D.glob('*/REPORT.html'))
check(len(paths)==6,'report count')
results=[]
with sync_playwright() as pw:
 b=pw.chromium.launch()
 try:
  for path in paths:
   folder=path.parent;inv=read(folder/'SHA256.json')
   for name,h in inv['files'].items():check(sha(folder/name)==h,name)
   for name,h in inv['model_inventories'].items():check(sha(D/name/'SHA256.json')==h,name)
   coverage=list(csv.DictReader((folder/'COVERAGE.csv').open(encoding='utf8')))
   check(len(read(folder/'METRICS.json')['metrics'])==11 and not (folder/'EPISODES.jsonl').stat().st_size,'empty')
   for w in [390,1366]:
    page=b.new_page(viewport={'width':w,'height':850},offline=True)
    errors=[];remote=[]
    page.on('pageerror',lambda x:errors.append(str(x)))
    page.on('request',lambda req:remote.append(req.url) if not req.url.startswith(('file:','blob:')) else None)
    page.goto(path.as_uri())
    check(page.locator('#schedule tbody tr').count()==len(coverage),'row count')
    check(page.locator('#measures tbody tr').count()==11,'metrics')
    check(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'overflow')
    for k,v in [('config_id',coverage[0]['config_id']),('scenario','A3'),('level','L4'),('repetition','1')]:
     page.select_option('#filter-'+k,v)
    check(page.locator('#schedule tbody tr').count()==4,'filter')
    page.locator('#schedule button').first.click()
    check(page.locator('#seek').is_disabled(),'empty trace')
    with page.expect_download() as dl:page.click('#json')
    check(len(json.loads(dl.value.path().read_bytes()))==4,'download')
    page.click('#reset')
    check(page.locator('#schedule tbody tr').count()==len(coverage),'reset')
    # Browser-memory-only test. No synthetic trace is written to any export.
    page.evaluate("""() => { for (let k of ['left','right']) traces.set($(k).value,{termination:'fixture end',frames:Array.from({length:k==='left'?2:3},(_,i)=>({raw_action:'fixture '+k+' '+i,parse_error:null,dispatched:'synthetic'}))});replay()}""")
    page.click('#next')
    check('left 1' in page.inner_text('#a') and 'right 1' in page.inner_text('#b'),'sync')
    page.click('#next')
    check('End of trace' in page.inner_text('#a') and 'right 2' in page.inner_text('#b'),'end')
    page.click('#prev');check('left 1' in page.inner_text('#a'),'back')
    check(not errors and not remote,'network or JS')
    page.close()
    results.append(dict(report=folder.name,width=w,planned=len(coverage),offline=True,synthetic_replay_only=True,filters=True,hashes=True))
    print(folder.name,w,flush=True)
 finally:b.close()
(D/'RENDER_CHECKS.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf8')
