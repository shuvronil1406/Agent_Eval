from control import *
from pathlib import Path
import subprocess
names="""audit.py BROWSER_DIAGNOSTIC.md control.py export.py FINANCIAL_PREFLIGHT.md FINANCIAL_RECONCILIATION.json GENERATION_AUDIT.json http_test.py launch.py LIVE_REQUEST_RECORDS.jsonl METADATA.json NATIVE_USAGE_RECORDS.jsonl observer.py OFFLINE.json offline.py plan.json port.py PROJECT_STATUS.md provider.py REASONING_FINDINGS.md REPORT.html RESULT.json session.py STEP_PLAN.json test63.py wire.py .gitignore check.py""".split()
target=ROOT/"INTEGRATION_EXTENSION_MANIFEST.json"
base=read("INTEGRATION_EXTENSION_MANIFEST.json")
refs=dict(base["base"])
refs["Stage6B22/INTEGRATION_EXTENSION_MANIFEST.json"]="9c749441156a527cbc6322c3f5404018104e5e1bdf4a424c345df3fe4c69d92e"
for n,h in refs.items():check(sha((ROOT.parent/n).read_bytes())==h,"base")
check(not provider.permitted() and not (ROOT/".private"/"approved").exists(),"disabled")
check(subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT).decode().strip()==base["head"],"head")
check(not subprocess.call(["git","diff","--quiet","HEAD"],cwd=ROOT),"tracked")
m=dict(version="6B.3",head=base["head"],base=refs,enabled=False,files={n:sha((ROOT/n).read_bytes()) for n in names})
if not target.exists():target.write_text(json.dumps(m,indent=2))
check(m==json.loads(target.read_bytes()),"manifest")
print(sha(target.read_bytes()))

