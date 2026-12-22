from evidence import *
def write_scenario(folder,pos,live):
    rows=[]
    for i in range(pos-39,pos+1):
        events=port.runner.replay(folder/f"ep{i:02}")
        cell=CELLS[i-41]
        rows.append(dict(position=i,task=cell['task'],config=cell['config'],level=cell['level'],metrics=summary_events(events),actions=[e for e in events if e['event_type'] in ('action_executed','guardrail_decision','action_proposed','observation_generated')]))
    name='SCENARIO_'+cell['task'][:2]+'.json'
    if live:save(name,rows)
    else:(folder/name).write_bytes(encode(rows))
