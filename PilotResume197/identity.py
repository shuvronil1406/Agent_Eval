"""Exact catalog equivalence and minimal identity projection."""
import json,hashlib,re,time
from pathlib import Path
from transport import Blocked
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent/"Stage6B3"
SNAP=ROOT.parent/"Stage6B22/snapshot.json"
def require(ok,why):
    if not ok:raise Blocked(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def mapping(mid,live):
    raw=SNAP.read_bytes()
    item=json.loads(raw)[mid]
    cat=item["catalog"]
    require(mid==cat["id"]==live["id"] and cat["canonical_slug"]==live["canonical_slug"] and bool(cat["canonical_slug"]),"catalog drift")
    return dict(requested=mid,catalog=cat["id"],canonical=cat["canonical_slug"],revision=live.get("revision"),
        snapshot_sha256=sha(raw),catalog_captured=item["utc"],verified_epoch=live["verified_epoch"])
def project(obj,source):
    def safe(value):
        if value is None:return None
        return value if isinstance(value,str) and re.fullmatch(r"[a-zA-Z0-9:/_.+ -]{1,160}",value) and "sk-or-" not in value.lower() else "[redacted]"
    return {k:safe(obj.get("provider_name" if k=="provider" and source=="generation" else k))
            for k in ("model","provider","service_tier","quantization","revision")}
def validate(m,records,plan):
    for rec in records:
        require(rec["model"] in (m["catalog"],m["canonical"]),"model substitution")
        require(rec["revision"] in (None,m["canonical"],m["revision"]),"unapproved revision")
        require(rec["provider"]==plan["provider"],"provider substitution")
        require(rec["service_tier"] in plan["standard"],"tier substitution")
        require(rec["quantization"] is None or rec["quantization"].lower()==plan["quantization"],"quantization conflict")
