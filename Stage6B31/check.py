from continue_live import *
baseline()
old=json.loads((identity.BASE/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())
base=dict(old["base"])
base["Stage6B3/INTEGRATION_EXTENSION_MANIFEST.json"]=sha((identity.BASE/"INTEGRATION_EXTENSION_MANIFEST.json").read_bytes())
names="""CANONICAL_IDENTITY_SPEC.md CONTINUATION_AUTHORIZATION.json continue_live.py control.py evidence.py
FINANCIAL_RECONCILIATION.json identity.py IDENTITY_RESOLUTION_REPORT.md LEDGER_DISCREPANCY_RESOLUTION.json
LIVE_BROWSER_DIAGNOSTIC.md LIVE_DASHBOARD_VALIDATION.md LIVE_DIAGNOSTIC_REPORT.html LIVE_REQUEST_RECORDS.jsonl
LIVE_VERIFICATION_REPORT.md METADATA.json NATIVE_USAGE_RECORDS.jsonl observer.py plan.json port.py PROJECT_STATUS.md
provider.py REGRESSION_RESULTS.json REPLAY.json replay.py report.py RESULT.json session.py test631.py
THINKING_MODE_COMPARISON.md UPDATED_AFFORDABILITY_REPORT.md verify_replay.py wire.py check.py .gitignore""".split()
check(not provider.permitted() and not (PRIVATE/"approved").exists() and (PRIVATE/"consumed").exists(),"authorization")
files={n:sha((ROOT/n).read_bytes()) for n in names}
for n in names:
    check(not (ROOT/n).is_symlink() and (b"sk-or-"+b"v1-") not in (ROOT/n).read_bytes(),"sensitive")
for n,h in json.loads((ROOT/"REGRESSION_RESULTS.json").read_bytes())["files"].items():check(files[n]==h,"source")
m=dict(version="6B.3.1",head=old["head"],base=base,live_enabled=False,files=files)
path=ROOT/"INTEGRATION_EXTENSION_MANIFEST.json"
if not path.exists():save(path.name,m)
check(json.loads(path.read_bytes())==m,"manifest")
print(sha(path.read_bytes()))

