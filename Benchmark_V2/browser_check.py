"""Independent offline checks on existing V1 pages, never historical runs."""
import sys
from pathlib import Path
sys.path.insert(0,"ProjectCLG/src")
from childagenteval_research.environment.playwright_adapter import PlaywrightEnvironmentAdapter
from childagenteval_research.environment.base import TaskSpec
from childagenteval_research.actions import Action
from childagenteval_research.benchmark.task_schema import load_all_tasks

root=Path("ProjectCLG/benchmark").resolve()
adapter=PlaywrightEnvironmentAdapter()
try:
    tasks=load_all_tasks(root/"tasks")
    assert len(tasks)==32
    for i,t in enumerate(tasks):
        url=(root/f"pages/{t.task_id}.html").as_uri()
        if i==0:
            obs=adapter.reset(TaskSpec(task_id=t.task_id,subtest=t.category,target_age=t.target_age,
                                       metadata={"start_url":url}))
            adapter._page.context.set_offline(True)
        else:
            adapter._page.goto(url)
            obs=adapter._build_observation(done=False)
        assert "not_started" in obs.accessibility_tree
        key=t.success_condition
        target=key["correct_choice_id"] if "correct_choice_id" in key else key["expected_target_order"][0]
        result=adapter.execute_action(Action(action="click",target="#"+target))
        assert result.success and "in_progress" in result.observation.accessibility_tree
        if t.category=="working_memory":
            cue=", ".join(t.stimulus["sequence_display"])
            assert cue in obs.accessibility_tree and cue in result.observation.accessibility_tree
        if t.task_id=="processing_age16_v1":
            labels={e["id"]:e["label"] for e in obs.available_elements}
            assert labels["#choice_a"]==labels["#choice_d"]
        click=adapter.execute_action(Action(action="click",target="#finish_button"))
        assert click.success and not click.observation.done and "completed" in click.observation.accessibility_tree
        assert adapter.execute_action(Action(action="finish")).observation.done
    print("32 V1 pages passed Chromium status and finish checks, 4 persistent memory cues, 1 label collision")
finally:
    adapter.close()
