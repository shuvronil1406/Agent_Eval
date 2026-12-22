import json,hashlib,urllib.request as web
from pathlib import Path
ROOT=Path(__file__).resolve().parent
folder=ROOT/'.assets'
folder.mkdir(exist_ok=True)
model="Qwen/Qwen3.5-27B"
pin=ROOT/'assets.json'
rev=json.loads(pin.read_bytes())['revision'] if pin.exists() else json.load(web.urlopen("https://huggingface.co/api/models/"+model,timeout=30))['sha']
print(rev,flush=True)
data=dict(model=model,revision=rev,files={})
for name in ('chat_template.jinja','tokenizer.json'):
    b=web.urlopen(f"https://huggingface.co/{model}/resolve/{rev}/{name}",timeout=60).read()
    data['files'][name]=hashlib.sha256(b).hexdigest()
    if pin.exists() and data['files'][name]!=json.loads(pin.read_bytes())['files'][name]:raise SystemExit("asset mismatch")
    (folder/name).write_bytes(b)
if not pin.exists():pin.write_bytes(json.dumps(data,indent=2).encode())
