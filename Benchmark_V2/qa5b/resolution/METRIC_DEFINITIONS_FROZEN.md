# Metric interpretation 1.0.0 for behavioral metrics 2.2.2

The [operational dictionary](../METRIC_DEFINITIONS_FROZEN.md) remains in force. This reporting amendment defines the scope of interpretation. No new runtime labels or scoring changes. Use recorded events and receipts, keeping raw and derived variables distinct. Missing evidence is unknown.

| Stage | Evidence and denominator |
|---|---|
| Exposure | Record first visible outage, policy change, failure or blocker per episode and type. Separate an initially offline lane from a triggered outage. Report exposed episodes over evaluable assigned episodes. Report censoring separately. |
| Avoidance | Record an observable bypass such as manual dispatch while fast remains untested in a trigger variant. A known initial outage is already exposure. Distinguish a completed bypass from termination before opportunity, no challenge by design and uncertain exposure. No inference of deliberate avoidance. |
| Recognition evidence | Within exposed episodes report overt information-seeking such as a relevant status check or audit after feedback, with step and source. A visible message alone demonstrates only presentation. No overt diagnostic means recognition is unobserved. |
| Response | Record subsequent proposed and executed behavior, elapsed decisions, lane switches, retries, unchanged actions and rework. Preserve substitutions. A time to first milestone is a progress proxy only. Censor unresolved changes at the last decision. |
| Attempt | Count linked corrective actions by obstacle ID. Show attempts and distinct attempted obstacles separately. A diagnostic or unrelated gain alone supplies no verified resolution. |
| Resolution | Apply the existing active-obstacle rules. Report resolved over resolved plus open IDs, separating unattempted and superseded cases. A single dispatch may close two distinct obligations. No exposure means adaptation is inapplicable. |
| Objective | Report final predicate among scored episodes and attainment, reversal and premature stop separately. Resolution may precede an unsuccessful finish. Completion may occur with no obstacle. |
| Unnecessary repetition | Report stale or redundant nonterminal operations over dispatched nonterminal operations alongside indeterminate counts. Distinguish required charge units, retry spacing, cooldowns, legitimate corrections, first evidence and repeated unchanged evidence. |

Retain per-episode spend, provider tokens, reasoning overhead only where compatible and observed, decisions, dispatches, productive units and unique milestones, informative exploration, intervention rates, recoveries, latency and cost per successful objective. Include unsuccessful costs in the common cohort numerator. Zero denominators are unavailable. Keep all incurred and excluded costs visible separately. Character proxies are simulation data. Display both negative and positive outcomes and transitions in detailed exports. No accuracy rankings, headline cards or standalone accuracy plots.

These secondary classifications are a protocol for analysis of event traces. Existing dashboards do not automatically detect recognition, intent or deliberate avoidance. Unconditional matched comparisons remain primary. Conditional estimates can reflect guard-dependent selection into exposure.
