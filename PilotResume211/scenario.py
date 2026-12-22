from evidence import *
def write_scenario(folder,pos,live):
    rows=[]
    for i in range(pos-39,pos+1):
        events=port.runner.replay((B3/".private" if i==121 else B31/".private" if i<=128 else PC/".private" if i<=144 else PF/".private" if i<=148 else R149/".private" if i<=163 else R164/".private" if i<=196 else R197/".private" if i<=210 else folder)/f"ep{i:02}")
        cell=json.loads((A/"PILOT_MANIFEST.json").read_bytes())["rows"][i-1]
        rows.append(dict(position=i,task=cell['task'],config=cell['config'],level=cell['level'],metrics=summary_events(events),actions=[e for e in events if e['event_type'] in ('action_executed','guardrail_decision','action_proposed','observation_generated')]))
    name='SCENARIO_'+cell['task'][:2]+'.json'
    if live:save(name,rows)
    else:(folder/name).write_bytes(encode(rows))
