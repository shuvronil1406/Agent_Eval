# V1 repetition, task overlap and termination

## Evidence limits

The five full-run JSONL files contain episode summaries. ProjectCLG/.gitignore excludes trajectories/. Neither the checkout nor reachable Git blobs contain the benchmark step logs referenced by the manifests. The phase-1 smoke trajectory is unrelated. Proposed and executed action sequences, click success, specific stop events, progress, premature stops and exact trigger counts by task cannot be replayed from these rows. Step counts include the decision that may become finish. Reaching a cap does not prove timeout.

## Observed differences

- Every local L0–L2 row reached its task cap (192/192). No interventions occurred. Qwen L3 reached the cap on 27/32, with 70 interventions and 143 steps. Qwen L4 reached it on 1/32, with 31 interventions and 66 steps. The exception, abstraction_age16_v1, took four steps with two errors and recoveries and no intervention.
- Each other Qwen L4 episode took two steps with one intervention. Given the recorded L4-v2 version and current code, only the repeat branch could intervene this early. This implies a forced finish under those semantics. The actual repeated targets are unknown. All eight sequences require at least three clicks, so these two-step runs cannot satisfy them.
- Dedicated GLM, Gemma and DeepSeek summaries report 31, 30 and 31 L4 repeat interventions respectively. Their L3 repeat counts are 62, 57 and 60 plus seven threshold interventions each. Counts are report-level evidence only.

## Frozen control flow

The runner maps L0 to NoGuardrail. L1 checks output format and defers parse errors to agent recovery. L2 checks first-step finish and target availability. Agent parse recovery can substitute wait. agent.py passes zero-based range(max_steps) and prior records to guardrails. L3 and L4 compare proposed action name and target with the immediately preceding final action, ignoring other arguments. L3 substitutes wait, so another identical click can pass after that wait. L4 substitutes finish. Alternating targets evade this adjacent-repeat test.

At index 5 (decision six) or later a non-finish proposal becomes finish before repeat handling. Five non-finish actions can pass. The cap is the lesser of the task limit and global nine. No key needs adjacent duplicate clicks. Both planning_age16_v1 and wm_age16_v1 require six clicks and are structurally blocked by L3/L4. The two five-click tasks have no room for detours. L0 also failed these tasks, so this structural restriction alone cannot explain the sequence floor.

## Task overlap

Each task has eight local observations, five Qwen and three GLM. The CSV uses ceiling for 8/8 and floor for 0/8, without extrapolating to missing models. Eighteen tasks always succeeded, eight always failed and only six varied (four reasoning and two visual-spatial). These are descriptive, unbalanced observations.

Twenty-four tasks reduce to a single scored choice. Four planning prompts supply the order and place required buttons first in that order. All four memory sequences remain accessible after a click. Sequence pages display generic in_progress without a running list of selected targets. prompts.py sends the current observation with task metadata and no explicit action history. Repeated selection under weak progress feedback is plausible. No count of wasted actions follows from repetition alone. A repeated choice can preserve a score, an extra sequence click can invalidate it, and neither establishes intent.
