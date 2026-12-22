from baseline import *
import statistics,collections
def collect():
    pilot={x["id"] for x in read(B/"spec/tasks.json") if x["split"]=="pilot"}
    steps=collections.Counter()
    sizes=collections.defaultdict(list)
    tasks=collections.defaultdict(list)
    files={}
    for folder in ("results","results_5a"):
        for f in sorted((B/folder).rglob("events.jsonl")):
            events=[json.loads(l) for l in f.read_bytes().splitlines()]
            if not events or events[0].get("task_id") not in pilot or events[-1].get("event_type")!="run_completed":continue
            t=events[0]["task_id"]
            n=sum(e["event_type"]=="action_executed" for e in events)
            steps[n]+=1
            tasks[t].append(n)
            files[f.relative_to(B).as_posix()]=sha(f)
            for e in events:
                if e["event_type"]=="observation_generated":
                    frame={k:e[k] for k in ("goal","visible_state","available_elements","feedback","history") if k in e}
                    sizes[e["decision"]].append(len(json.dumps(frame,ensure_ascii=False,sort_keys=True).encode()))
    save("HISTORICAL_FIXTURES.json",dict(scope="Archived scripted pilot-task traces only",files=files,
        steps=steps,by_task=tasks,public_bytes={k:[len(v),min(v),statistics.median(v),max(v)] for k,v in sorted(sizes.items())}))
if __name__=="__main__":collect()

