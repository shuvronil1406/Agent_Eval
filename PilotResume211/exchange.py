"""Only complete files are visible to readers. No publication replaces any target."""
import os,json,time,hashlib,secrets,re
from pathlib import Path
def pack(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def fingerprint(x):return hashlib.sha256(pack(x)).hexdigest()
def publish(path,x):
    tmp=path.with_name("stage-"+secrets.token_hex(16))
    with tmp.open("xb") as f:
        f.write(pack(x))
        f.flush()
        os.fsync(f.fileno())
    # On Windows rename refuses an existing destination.
    if os.name=="nt":os.rename(tmp,path)
    else:os.link(tmp,path)
def ack(x):
    return dict(accept=True,challenge=fingerprint(x),run=x["run"],seq=x["seq"],expiry=x["expiry"])
def request_path(folder,x):
    return folder/f"request-{x['seq']:06d}-{fingerprint(x)}.json"
def response_path(folder,x):
    return folder/f"ack-{fingerprint(x)}.json"
def validate_request(folder,path):
    raw=path.read_bytes()
    x=json.loads(raw)
    if raw!=pack(x) or path!=request_path(folder,x) or x['expiry']<=time.time_ns():raise ValueError("invalid request")
    if x["phase"] not in ("start","ready","episode","supervision") or not 211<=x["position"]<=240:raise ValueError("scope")
    if (folder/"run.json").read_bytes()!=pack(dict(run=x["run"])):raise ValueError("run mismatch")
    if x['phase']=='supervision' and not all(re.fullmatch('[0-9a-f]{64}',x[k]) for k in ['payload','grant']):raise ValueError("binding")
    return x
