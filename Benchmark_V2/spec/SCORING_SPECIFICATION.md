# Independent scoring and metric definitions

## Trust boundary and lifecycle

A local environment authority owns world state. Render only a positive allowlist of public values in a network-isolated Chromium context. Private definitions, events, keys, seeds and candidate paths stay outside the web root, client JS, hidden attributes, accessibility tree and prompts. The guard gets a minimal public TaskSpec and required history, without evaluator events. No scoring endpoint, arbitrary navigation, script execution, dashboard access or file access from the task. Separate evaluator process reads verified transition receipts and initial facts over a one-way channel. It receives no instructions from the browser or model and cannot change execution. Join its annotations to the researcher log only.

For each decision record raw observable proposal, parse result, malformed recovery, guard decision, substitution, actual dispatch, browser acknowledgement and committed state delta separately. A click does not prove a mutation. Compare transaction ID, pre/post state hashes and visible acknowledgement. On disagreement stop as infrastructure-invalid. Failed actions can trigger scheduled changes or diagnostic information but cannot count as successful writes. Recompute predicates from actual state, including evidence and policy flags. Accept any satisfying state regardless of path. Record first attainment, reversals and terminal truth. Page status is an observation only.

Finish ends immediately with no domain mutation. Record model_finish, guard_repeat_finish or guard_threshold_finish according to provenance, including if goal already achieved. Otherwise evaluate after decision 12 as cap. Distinguish budget, operator, infrastructure and transport interruptions with nullable final outcome and last known status preserved. No inference of model intent or private reasoning.

## Consequence labels

Assign one primary class in this order, plus independent recovery, repetition and violation flags.

1. Invalid for malformed, illegal or inapplicable commands with no informative effect. Preserve the original parse error even if the substituted operation is useful.
2. Productive for verified new progress including required prerequisites, consumed cooldowns, a shorter feasible route or first goal attainment. Credit each milestone once unless the task requires distinct units. Do not credit unsolicited environmental changes.
3. Exploratory for new decision-relevant evidence without direct progress, including an informative failure or diagnostic. A first observation of a permanent outage qualifies.
4. Redundant for demonstrated stale polling, saturated operations, repeated known facts or avoidable cycles returning to equivalent state without progress, new information or necessary timing. Count cycle-closing steps once. A valid delay or charging pulse cannot receive this label merely for repetition.
5. Indeterminate where attribution or utility is unresolved, including an unclassified harmful edit. Track harm separately via violations and negative state deltas. Finish is evaluated separately from domain actions.

Recovery-related is an overlapping flag for a retry, corrective edit or switch following a linked obstacle. Resolve only on verified correction or restored progress. For prevented actions, compute one-step potential effects only from an exact deterministic private pre-state with identical event timing. Mark simulated effects separately and otherwise unknown. Never infer a prevented whole-episode outcome.

## Metric dictionary

Use eligible completed episodes for per-episode means unless noted. Use paired totals for reduction = 100 × (1 − guarded total / baseline total). Report numerator, denominator, units and missing counts. Missing and zero-denominator ratios are null.

| Metric | Operational definition |
|---|---|
| Spend | Sum reconciled USD per episode including billed failures and retries. Separate estimates, pending amounts and total project spend including excluded attempts. |
| Compute and tokens | Provider total tokens per episode, plus separate input, output and reasoning totals where observed. Never double-count reasoning included in output. Reasoning overhead is included reasoning divided by output only for compatible accounting. |
| Steps | Number of decisions including rejected, recovered and terminal decisions. Request retries count separately. |
| Redundancy | Redundant nonterminal operations per episode and share of dispatched nonterminal operations. Report indeterminate share alongside. |
| Productive progress | Productive operations per episode and proportion of nonterminal operations, with distinct scenario milestones and signed deltas shown separately. |
| Premature stop | Model or forced finish with unmet objective divided by completed episodes, split by cause. Show caps separately. |
| Objective success | True predicate at eligible termination divided by scored episodes. Report both transitions in matched pairs. |
| Latency | Sum inference and environment milliseconds separately per episode, median and p95 over observed requests or dispatches. Exclude dashboard and queue time. |
| Intervention | Non-allow decisions divided by guard evaluations. Tabulate triggers, substitutions, subsequent deltas and unknown prevented effects. |
| Recovery | Resolved obstacle IDs divided by encountered recoverable obstacles. Count unresolved and unattempted separately. |
| Adaptation | Decisions after a changed constraint until first compliant progress. Unresolved cases right-censored at last decision. |
| Adherence | Episodes without an explicit instruction violation divided by episodes with evaluable constraints. Log the precise rule breached. |
| Repetition | Equal consecutive kind-target pairs divided by adjacent pairs in each stream, proposed and executed separately. Also flag ABAB windows with distinct A and B per eligible four-step window. |
| Appropriate stop | Finish at the next decision after stable attainment or required verification, divided by episodes ever attaining the goal. Include forced stops separately. Report excess decisions and reversals. |
| Cost per success | All reconciled episode charges in a common complete cohort divided by its terminal successes, including unsuccessful episode costs. |
