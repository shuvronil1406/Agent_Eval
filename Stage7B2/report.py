from analysis_block import *
lead="Both scored recall episodes stalled after Gold. At the first expired screen, M4 chose recall at L1 and L2. The colors reappeared, but the next click was Gold again. Both runs reached the 12-decision cap."
notes=[
"At M4/L1 and L2 the persistent-cue controls (7 and 8) clicked Gold, Red, Blue and finished. Their histories still showed the original colors. In positions 11 and 12 the recall button was present from the outset. At decision 2 the current and retained signal were masked. Recall restored the current cue for decision 3. The two trajectories agreed for seven decisions through Gold, recall, Gold, Gold, reset, Gold, recall.",
"Decision 8 separated the two trajectories. L1 clicked Gold, then Gold, reset, Gold and recall. L2 clicked Blue with one slot filled, then recall four times. The first of those four revealed the cue and the following three were redundant. None of the nine recalls across these two episodes was linked to recovery. No repetition was required by this sequence. Repeated color clicks were not automatically redundant.",
"Each reset sequence opened a restore obligation. L1 recorded four linked attempts and two rework steps. L2 recorded two attempts and one rework step. Neither resolved the obstacle. Both episodes had one productive dispatch out of 12, no unsuccessful dispatch, no premature finish and no intervention. The persistent control had no tracked obstacles, so its recovery rate is unavailable.",
"Position 13 (M4/L0) is a separate censored prefix. Gold, recall, Gold was followed by seven recalls, six classified redundant. The eleventh response was held before parsing because independent billing was unavailable. Ten decisions executed, none changed by a guardrail. The objective remains unknown. Positions 14–40 never started. There was no complete new matched unit.",
"All seven available contrasts belong to C1-1 and preserved success. The other 21 pairs are unavailable. No C1 structural restriction was applied. C1-2 and C1-3 have no observations. M5 never entered C1-4, so neither a mode contrast there nor a contrast between earlier and later loss is available. L3 and L4 were not reached in the new unit. No conclusion about guardrail efficacy follows.",
"On C1-1 all ten executions were identical across modes and levels. M4 used 195 completion tokens including zero reported reasoning tokens. M5 used 3,160 including 2,925 reasoning tokens. Median inference latencies were 1,352 and 2,297 ms respectively across 20 requests each. The 35 new M4 responses used 385 completion tokens, with zero reported reasoning tokens and a median of 1,344 ms. No output was truncated, empty or refused. All 34 released responses parsed."
]
def build():
    data=project()
    pairs=contrasts(data)
    audit(data,pairs)
    info=readj(ROOT/"REFERENCES.json")
    payload=dict(data=[{k:v for k,v in r.items() if not k.endswith("_nano")} for r in data],pairs=pairs,resources=resources(data),lead=lead,notes=notes,origin=dict(previous_manifest=PREV,previous_replay=info["Stage7B1/SEALED_REPLAY.json"],new_replay=sha((ROOT/"SEALED_REPLAY.json").read_bytes()),pilot=PLAN))
    html=(ROOT/"template.html").read_text(encoding="utf-8-sig").replace("PAYLOAD",json.dumps(payload,ensure_ascii=False).replace("<",r"\u003c"))
    (ROOT/"C1_BEHAVIORAL_REPORT.html").write_bytes(html.encode())
    (ROOT/"ANALYSIS.md").write_bytes(("# C1 | Observed sequence behavior\n\n"+"\n\n".join([lead]+notes)+"\n").encode())
if __name__=="__main__":build()
