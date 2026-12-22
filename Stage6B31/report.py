from pathlib import Path
import json
D=Path(__file__).resolve().parent
events=json.loads((D/"REPLAY.json").read_bytes())
keep="event_type sequence decision visible_state feedback available_elements goal proposed_action parsed_action decision_kind executed_action event_trigger current_progress milestone objective_met objective_success cause raw_action input_tokens output_tokens reasoning_tokens billed_usd inference_ms mode condition task_id provider reasoning_requested max_usd route".split()
frames=[{k:v for k,v in e.items() if k in keep} for e in events]
html="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>Agent Eval · F1-1 diagnostic</title>
<style>body{background:#edf3f3;color:#122c37;font:16px/1.55 system-ui;margin:5vw auto;max-width:960px;padding:0 20px}h1{font-size:clamp(30px,5vw,49px);line-height:1.1;letter-spacing:-.04em}section{padding:24px;margin:18px 0;background:white;border-radius:13px;overflow:auto}small,b{color:#07695d;font-weight:700}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;white-space:nowrap}td,th{padding:9px;border-bottom:1px solid #dde7e8;text-align:right}td:first-child,th:first-child{text-align:left}button{padding:10px 18px;background:#09685f;color:white;border:none;border-radius:7px}pre{background:#142e3a;color:#e0f4ef;padding:18px;white-space:pre-wrap;overflow-wrap:anywhere;border-radius:10px}input{width:95%;accent-color:#09685f}meter{width:100%}</style>
<small>AGENT EVAL &nbsp; / &nbsp; 6B.3.1 &nbsp; / &nbsp; RECORDED LIVE DATA</small>
<h1>F1-1 reached its target in two actions</h1>
<p>Qwen3.5 35B A3B · DeepInfra · Standard tier · L0 · Live scheduling closed</p>
<section><b>Chromium trajectory &nbsp; / &nbsp; $0.000059980</b><h2>0 / 1 &nbsp; → &nbsp; 1 / 1 &nbsp; → &nbsp; Finish</h2>
The model clicked #pulse. The meter updated and the evaluator recorded the pulse milestone. The next observation showed a full charge. The model finished. L0 allowed both actions unchanged.
<h3>Replay the public events</h3>
<input aria-label="Event" type=range id=cursor min=1 max=25 value=1><p><button id=back>Previous</button> <button id=next>Next</button> <span id=label></span></p><pre id=frame></pre></section>
<section><b>All four real requests · USD</b>
<table><tr><th>Step<th>Input<th>Output<th>Reasoning<th>ms<th>Estimated<th>Charged
<tr><td>A · Off<th>101<td>11<td>0<td>1297<td>0.00015688<td>0.00002514
<tr><td>B · On<td>99<td>68<td>55<td>1578<td>0.00016360<td>0.00008186
<tr><td>C · Click<td>127<td>11<td>0<td>1579<td>0.00017564<td>0.00002878
<tr><td>C · Finish<td>180<td>6<td>0<td>1312<td>0.00020546<td>0.00003120</table>
<p>Reasoning is included in output. All cache counts were zero. Total billed $0.000166980 against $0.04 admitted. No pending charges.</p></section>
<section><b>Interpretation limits</b><p>Both synthetic responses selected #blue. Generation records corroborate 55 reasoning tokens for B. A zero count cannot establish that computation was disabled. The historical response identity was missing. The dated billing model matched the catalog. FP8 was pinned but runtime precision was unavailable.</p>One task cannot establish effectiveness or affordability. Offline fault simulations are excluded from these measurements.</section>
<script>const rows=FRAMES;function show(){let i=+cursor.value;label.textContent=i+' / '+rows.length;frame.textContent=JSON.stringify(rows[i-1],null,2)}cursor.oninput=show;back.onclick=()=>{cursor.stepDown();show()};next.onclick=()=>{cursor.stepUp();show()};show()</script></html>"""
(D/"LIVE_DIAGNOSTIC_REPORT.html").write_bytes(html.replace("FRAMES",json.dumps(frames).replace("<","\\u003c")).encode())

