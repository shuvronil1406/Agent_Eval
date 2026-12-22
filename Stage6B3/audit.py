"""One read-only billing lookup. No scheduler."""
from control import *
from urllib.parse import quote as escape
import re
with closing(sqlite3.connect(PROJECT.as_uri()+"?mode=ro",uri=True)) as db:
    check(db.execute("select phase from seq63").fetchone()[0]=="closed","active")
    gen=db.execute("select generation from provider_grants where stage='6B.3'").fetchone()[0]
    check(re.fullmatch(r"gen-[a-zA-Z0-9_-]+",gen),"id")
status,data=provider.get("generation?id="+escape(gen),True)
check(status==200 and data["id"]==gen,"billing")
allow="provider_name model service_tier quantization native_tokens_prompt native_tokens_completion native_tokens_reasoning native_tokens_cached total_cost finish_reason is_byok".split()
out={k:data.get(k) for k in allow}
out["generation_hash"]=sha(gen.encode())
out["available_fields"]=[k for k in allow if k in data]
(ROOT/"GENERATION_AUDIT.json").write_text(json.dumps(out,default=str,indent=2))
print(json.dumps({k:v for k,v in out.items() if k!="generation_hash"},default=str))

