import json,hashlib,sys
from pathlib import Path
D=Path(__file__).resolve().parent
def check(ok):
    if not ok:sys.exit("verification failed")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((D/'INTEGRATION_EXTENSION_MANIFEST.json').read_bytes())
for f,h in m['files'].items():check(sha(D/f)==h)
for f,h in m['baseline'].items():check(sha(D.parent/f)==h)
x=json.loads((D/'endpoint.json').read_bytes())['endpoint']
from decimal import Decimal as N
p=x['pricing']
check(x['tag']=='chutes/fp8' and x['max_prompt_tokens'] is None)
check((x['context_length']-256)*N(p['prompt'])+256*N(p['completion'])==N('0.047523840')>N('0.005'))
check((N('0.005')-256*N(p['completion']))//(N(p['prompt'])+N(p['input_cache_read']))==20515)
for name in ['LIVE_REQUEST_RECORDS','NATIVE_USAGE_RECORDS']:check((D/(name+'.jsonl')).read_bytes()==b'')
print('Blocked preflight verified',sha(D/'INTEGRATION_EXTENSION_MANIFEST.json'))
