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
def prior(db,scope,plan,live):
    rows=db.execute("select * from provider_grants where scope=?",(scope,)).fetchall()
    require(len(rows)==1,"previous count")
    g=rows[0]
    require(g["stage"]=="6B.3" and g["state"]=="discrepancy" and g["actual"]==25140 and g["maximum"]==10000000 and g["consumed"]==1,"original charge")
    require(tuple(db.execute("select phase,retried from seq63").fetchone())==("closed",0),"prior authority")
    audit=json.loads((BASE/"GENERATION_AUDIT.json").read_bytes())
    a=json.loads((BASE/"LIVE_REQUEST_RECORDS.jsonl").read_bytes())
    orig=json.loads(db.execute("select record from slots63 where slot=1 and id=?",(g["id"],)).fetchone()[0])
    require(orig["stop"]==a["stop"]=="route substitution" and orig["step"]=="A" and g["payload"]==a["payload"]==orig["payload"],"original binding")
    require(sha(g["generation"].encode())==audit["generation_hash"] and audit["total_cost"]=="0.00002514","billing")
    for k,v in dict(input_tokens=101,output_tokens=11,total_tokens=112,reasoning_tokens=0,independent_nano=25140).items():
        require(a[k]==orig[k]==v,"native")
    require([audit[k] for k in ("native_tokens_prompt","native_tokens_completion","native_tokens_reasoning")]==[101,11,0],"independent counts")
    m=mapping(g["model"],live)
    validate(m,[project(audit,"generation")],plan)
    return dict(authorization="Stage 6B.3.1 section 4",original=orig["stop"],original_rule="literal equality",
        corrected_rule="exact catalog id or exact bound canonical slug",mapping=m,original_response_identity=None,
        generation_model=audit["model"],evidence_sha256=sha((BASE/"GENERATION_AUDIT.json").read_bytes()),
        original_record_sha256=sha(json.dumps(orig,sort_keys=True).encode()),resolved_epoch=time.time(),
        uncertainty="Original response identity unavailable. FP8 not independently reported.",
        original_nano=25140,additional_nano=0,original_state_preserved=True,decision="resolved for continuation")

