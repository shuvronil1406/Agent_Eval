from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent
names=[p for p in D.iterdir() if p.is_file() and p.name!='SHA256.json']+list(D.glob('*/SHA256.json'))
digests={p.relative_to(D).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(names)}
target=D/'SHA256.json'
if not target.exists():target.write_text(json.dumps(digests,indent=2)+'\n',encoding='utf8')
if json.loads(target.read_bytes())!=digests:raise ValueError('inventory drift')
for sub in D.glob('*/SHA256.json'):
 for name,h in json.loads(sub.read_bytes())['files'].items():
  if hashlib.sha256((sub.parent/name).read_bytes()).hexdigest()!=h:raise ValueError(name)
print(len(names),hashlib.sha256(target.read_bytes()).hexdigest())
