"""Offline read-only replay and evidence projection for the closed original sequence."""
from control import *
import html
def save(name,data):
    (ROOT/name).write_bytes((json.dumps(data,indent=2)+"\n").encode())
def lines(name,data):
    (ROOT/name).write_bytes((json.dumps(data)+"\n").encode())
identities()
with closing(sqlite3.connect(PROJECT.as_uri()+"?mode=ro",uri=True)) as db:
    check(db.execute("select phase from seq63").fetchone()[0]=="closed","active")
    rows=db.execute("select record from slots63").fetchall()
    check(len(rows)==1,"count")
    row=json.loads(rows[0][0])
    state,paid,gen=db.execute("select state,actual,generation from provider_grants where stage='6B.3'").fetchone()
    check(db.execute("pragma integrity_check").fetchone()[0]=="ok","ledger")
audit=json.loads((ROOT/"GENERATION_AUDIT.json").read_bytes())
check(audit["generation_hash"]==sha(gen.encode())==row["generation_hash"],"identity")
canonical=read("snapshot.json")[row["model"]]["catalog"]["canonical_slug"]
check(audit["model"]==canonical and audit["provider_name"]==P["provider"] and audit["service_tier"]=="default","canonical")
check(nano(audit["total_cost"])==paid==nano(row["reported_usd"])==101*140+11*1000,"amount")
for k,v in [("prompt","input_tokens"),("completion","output_tokens"),("cached","cached_tokens"),("reasoning","reasoning_tokens")]:
    check(audit["native_tokens_"+k]==row[v],"usage")
action,err,_,_=port.runner.decide("L0",row["raw_action"],OBS,[])
check(not err and action.action=="click" and action.target=="#blue","action")
for key in ["id","request_id","response_id","generation_hash"]:row.pop(key,None)
row.update(audited_model=canonical,audited_provider=audit["provider_name"],audited_tier=audit["service_tier"],
           audited_quantization=None,offline_parse="click #blue",remaining_attempts_at_stop=row.pop("remaining_attempts"),live_enabled=False)
lines("LIVE_REQUEST_RECORDS.jsonl",row)
lines("NATIVE_USAGE_RECORDS.jsonl",{k:row[k] for k in ("slot","step","cid","input_tokens","output_tokens","total_tokens","reasoning_tokens","cached_tokens","cache_write_tokens","latency_ms","completion","reported_usd")})
save("FINANCIAL_RECONCILIATION.json",dict(actual_usd=usd(paid),independent_usd=audit["total_cost"],money_agrees=True,ledger_state=state,
    identity_review="canonical matches accepted snapshot, quantization absent, original stop retained",
    pending_usd="0",uncertain_usd="0",attempts=1,retries=0,admitted_usd="0.01",remaining_admission_at_stop="0.09",
    live_enabled=False,available_authorization_usd="0",project_remaining=usd(9410937168-paid),integration_remaining=usd(500000000-paid),
    tranche_unspent=usd(100000000-paid),pilot="1",principal="5",repeats="1.50",protected="1.41",unallocated="0.000937168"))
save("STEP_PLAN.json",dict(enabled=False,steps=[dict(step=s,configuration=c,body_sha256=EX[c]["decision"]["payload"] if s!="C" else None,
    observation="F1-1 L0 fresh public frames" if s=="C" else "approved blue button",status="stopped after response" if s=="A" else "skipped") for s,c in P["steps"].items()]))
page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline'">
<title>Agent Eval | 6B.3</title><style>body{margin:6vw auto;max-width:840px;padding:0 22px;font:17px/1.6 system-ui;color:#173041;background:#f3f6f8}b{color:#0a6b62}section{padding:24px;background:white;border-radius:16px}h1{line-height:1.2}td,th{padding:10px;border-bottom:1px solid #ddd;text-align:left}table{width:100%}code{overflow-wrap:anywhere}strong{color:#963d11}</style>
<b>AGENT EVAL / LIVE DIAGNOSTIC / 6B.3</b>
<h1>One request completed. Sequence closed.</h1>
<strong>Stopped during identity verification · No retry</strong>
<p>Qwen3.5 35B A3B · DeepInfra · Default tier · FP8 requested. Generation metadata omitted precision. The billing ID used the dated canonical name found in the accepted model catalog.</p>
<section><b>A · Blue button · M4 off requested</b><p>Visible response <code>"""+html.escape(row["raw_action"])+"""</code></p>
<table><tr><th>Measure<th>Planning value<th>Observed<tr><td>Prompt tokens<td>892<td>101<tr><td>Completion tokens<td>32 (256 cap)<td>11<tr><td>Reasoning tokens<td>Unknown<td>0<tr><td>USD<td>0.000156880<td>0.000025140</table>
<p>112 native tokens · 0 cache reads or writes · 1,297 ms · HTTP 200</p>
<p>Exposure $0.000425480 · Reserved $0.01 · Reported and independently billed $0.000025140. No pending charge.</p></section>
<h2>What remains unknown</h2><p>The frozen parser accepted the click in offline replay. Zero reported reasoning tokens do not verify disabled computation. B and C were skipped. No Chromium objective, guardrail effect, reasoning contrast or representative episode cost was measured.</p></html>"""
(ROOT/"REPORT.html").write_bytes(page.encode())
print("Closed sequence replay and charge verified")

