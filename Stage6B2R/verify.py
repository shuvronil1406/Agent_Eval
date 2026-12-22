import hashlib,json,sys,subprocess,os
from pathlib import Path
os.environ.pop('OPENROUTER_API_KEY',None)
D=Path(__file__).resolve().parent
def require(x):
    if not x:sys.exit('verification failed')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
m=json.loads((D/'INTEGRATION_EXTENSION_MANIFEST.json').read_bytes())
for n,h in m['files'].items():require(sha(D/n)==h)
for n,h in m['base'].items():require(sha(D.parent/n)==h)
r=json.loads((D/'SIMULATED_REPLAY.json').read_bytes())
require(len(r['requests'])==4 and r['events'][-1]['reason']=='integration_budget')
require(all(x['mode']=='simulated_diagnostic' and x['confirmed_usd'] is None for x in r['requests']))
require(len({x['request_id'] for x in r['requests']})==4)
subprocess.run([sys.executable,'-B','test_bridge.py'],cwd=D,check=True,env={k:v for k,v in os.environ.items() if k!='RECORD_FIXTURE'})
print('Verified',sha(D/'INTEGRATION_EXTENSION_MANIFEST.json'))
