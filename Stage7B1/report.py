from analysis_block import *
def render():
    frames={}
    for trace in load("SEALED_REPLAY.json"):
        steps={}
        for e in trace["events"]:
            if e.get("decision")==None:continue
            row=steps.setdefault(e["decision"],{})
            for k in ("visible_state","feedback","raw_action","proposed_action","parsed_action","parse_error","decision_kind","trigger","executed_action",
                      "dispatch_success","event_trigger","milestone","class","current_progress","objective_met","recovery_flag","inference_ms","input_tokens","output_tokens","reasoning_tokens","billed_usd","max_usd"):
                if k in e:row[k]=e[k]
            if e["event_type"]=="usage_recorded":
                r=e.get("provider_record",{})
                row.update(finish=r.get("completion"),estimated_nano=r.get("expected_nano"),cached=r.get("cached_tokens"),cache_write=r.get("cache_write_tokens"))
        frames[trace["position"]]=list(steps.values())
    values=dict(frames=frames,episodes=load("EPISODE_SUMMARIES.json"),pairs=load("CONTRASTS.json"),finance=load("FINANCIAL_RECONCILIATION.json"),
        forecast=load("FORECAST.json"),status=load("STATUS.json"))
    code=(ROOT/"template.html").read_text(encoding="utf-8-sig")
    (ROOT/"PILOT_BLOCK_REPORT.html").write_bytes(code.replace("DATA_HERE",json.dumps(values,allow_nan=False).replace("<","\\u003c")).encode())
if __name__=="__main__":render()

