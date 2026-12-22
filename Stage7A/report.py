from baseline import *
import csv
def render():
    rows=read(D/"PILOT_MANIFEST.json")["rows"]
    data=[{k:r[k] for k in ("order","config","task","level","dimension","seed","reasoning","cell_hash","prior_diagnostic")} for r in rows]
    costs=list(csv.DictReader((D/"COST_SCENARIOS.csv").open()))
    page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline';script-src 'unsafe-inline'">
<title>Agent Eval · Pilot planning</title>
<style>body{font:16px/1.55 system-ui;background:#f1f5f4;color:#183642;max-width:1120px;margin:4vw auto;padding:0 4vw}
h1{font-size:clamp(30px,4vw,50px);line-height:1.12;letter-spacing:-.04em}small,b{color:#07695d;font-weight:700}
section{background:white;margin:18px 0;padding:24px;border-radius:14px;overflow:auto}
select,button{padding:10px;border-radius:7px;background:white;color:inherit;border:1px solid #9bb8b3;margin:4px}
button{background:#185954;color:white}button:disabled{background:#e6ecee;color:#39515a}
table{border-collapse:collapse;width:100%;white-space:nowrap}td,th{text-align:left;border-bottom:1px solid #dce6e6;padding:9px;font-variant-numeric:tabular-nums}
.warn{color:#9e3d19}summary{cursor:pointer}code{overflow-wrap:anywhere}
</style><small>AGENT EVAL / STAGE 7A / PLANNING ONLY</small>
<h1>Review ten episodes before funding the full pilot</h1>
<p><b>Conditional go · Qwen3.5 35B A3B · DeepInfra FP8</b> &nbsp; <button disabled>Scheduling disabled</button></p>
<p>240 draft episodes · 0 launch eligible · $0 spent in Stage 7A. All scenario values are projections. No pilot outcomes or simulated results are presented as live data.</p>
<section><h2>Can the pair fit $1?</h2>
<label>Scenario <select id=sc><option>typical<option>short<option>long<option>stress<option>failed<option>interrupted</select></label>
<label>Pricing <select id=pricing><option>M4/M5<option>M2/M3</select></label>
<p id=verdict></p><div id=cost></div>
<p>Gemma is an unverified price sensitivity only. Admission uses a byte-based proxy including full output and an extra cache-read allowance. Actual admission would require refreshed fees. Failed and interrupted cases model all episodes in that state.</p></section>
<section><b>FIRST REVIEW · C1-1 · SEED 206</b><h2>M5 on, then M4 off</h2>
<p>L4 → L1 → L2 → L0 → L3 for each. One variant in dimension C. Pause after ten. The next three matched units complete the C1 quartet. Maximum $0.002 per request and $0.24 for this unit, subject to separate approval.</p>
<div id=first></div></section>
<section><h2>Conditional schedule</h2><div id=filters></div><p id=count></p><div id=jobs></div></section>
<section><h2>Evidence limits</h2>Historical Qwen data cover two synthetic actions and a two-call M4 browser episode. M5 has no observed browser trajectory. The 151 historical scripted traces inform length only. No model comparison, response-quality ranking or principal selection follows. The dashboard has no launch interface.</section>
<script>
const rows=ROWS, costs=COSTS, $=s=>document.getElementById(s)
function table(target,headers,values){target.replaceChildren();let t=document.createElement('table');target.append(t);for(let row of [headers,...values]){let tr=t.insertRow();for(let v of row)tr.insertCell().textContent=v}}
function show(){let a=costs.filter(c=>c.pair===$('pricing').value&&c.scenario===$('sc').value),z=a.at(-1)
$('verdict').textContent=z.cap_crossed==='True'?'Exceeds the cumulative admission ceiling':'Within modeled limits, subject to verification'
$('verdict').className=z.cap_crossed==='True'?'warn':''
table($('cost'),['Scope','Projected USD','Admission proxy USD'],[['First ten',a[0].unit_usd,a[0].unit_admission_proxy],['All 240',z.cumulative_usd,z.cumulative_admission_proxy]])}
$('sc').onchange=$('pricing').onchange=show;show()
table($('first'),['Order','Mode','Task','Level'],rows.slice(0,10).map(r=>[r.order,r.config+' '+r.reasoning,r.task,r.level]))
let controls={}
for(let k of ['config','level','dimension','task']){let label=document.createElement('label');label.textContent=k+' ';let s=document.createElement('select');s.id=k;label.append(s);$('filters').append(label);for(let v of new Set(['All',...rows.map(r=>r[k])]))s.add(new Option(v,v));controls[k]=s;s.onchange=filter}
function filter(){let subset=rows.filter(r=>Object.entries(controls).every(([k,v])=>v.value==='All'||v.value===r[k]))
$('count').textContent=subset.length+' draft rows';$('jobs').replaceChildren()
for(let r of subset){let d=document.createElement('details'),s=document.createElement('summary');s.textContent=[r.order,r.task,r.config,r.level].join(' · ');d.append(s);let c=document.createElement('code');c.textContent='Seed '+r.seed+' / prior diagnostic '+r.prior_diagnostic+' / '+r.cell_hash;d.append(c);$('jobs').append(d)}}
filter()
</script></html>"""
    (D/"PILOT_PLANNING_REPORT.html").write_bytes(page.replace("ROWS",json.dumps(data)).replace("COSTS",json.dumps(costs)).encode())
if __name__=="__main__":render()

