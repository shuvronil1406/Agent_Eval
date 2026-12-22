import json,hashlib,os,sys,subprocess
from pathlib import Path
os.environ.pop("OPENROUTER_API_KEY",None)
D=Path(__file__).resolve().parent
A=D.parent/'Stage6A'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=A/'INTEGRATION_SOURCE_MANIFEST.json'
if sha(manifest)!='b486d944d6d061bf0a54cc1bebb06209ff0c0bff9f73994af072e6886bf3408b':sys.exit('remediation mismatch')
for f,h in json.loads(manifest.read_bytes())['files'].items():
    if sha(A.parent/f)!=h:sys.exit('source mismatch')
if sha(A.parent/'Benchmark_V2/BENCHMARK_FREEZE_MANIFEST.json')!='18af777301ba4c9b9075a60c20054de3ce6cb0483af8cb4e6c8bbb80e3f8216b':sys.exit('freeze mismatch')
r=subprocess.run([sys.executable,'-B','test_authority.py'],cwd=D,capture_output=True)
tests=[s.split()[0] for s in r.stderr.decode().splitlines() if s.endswith('... ok')]
if r.returncode or len(tests)!=9:sys.exit('test failure')
record=sys.argv[1:]==['--record']
if record:(D/'FINANCIAL_TESTS.json').write_text(json.dumps(dict(passed=tests,mode='fixture'),indent=2))
names="""authority.py test_authority.py monitor.py verify.py discover.py PROJECT_STATUS.md PROVIDER_DISCOVERY_REPORT.md
VERIFIED_MODEL_REGISTRY.json LIVE_FINANCIAL_ACCEPTANCE.md LIVE_REQUEST_AUTHORIZATION_SCHEMA.json
STAGE_6B2_PROPOSED_REQUESTS.json STAGE_6B2_COST_ESTIMATE.md FINANCIAL_TESTS.json .gitattributes""".split()
data=dict(version='6B.1.0',remediation=sha(manifest),files={n:sha(D/n) for n in names})
p=D/'INTEGRATION_EXTENSION_MANIFEST.json'
if record:p.write_bytes(json.dumps(data,indent=2).encode())
if json.loads(p.read_bytes())!=data:sys.exit('extension mismatch')
print(len(tests),'passed',sha(p))
