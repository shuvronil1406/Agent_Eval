# Guardrails in action

When neither source was available in D2-4, all five M4 episodes checked Registry and Panel, selected Defer and finished. Only one M5 episode deferred. At L4, #188 followed the four-action sequence. At #183 the model proposed a second Registry check and L4 dispatched Finish instead. At L0, #181 repeated Registry, checked Panel and eventually deferred after five empty responses.

Evidence acquisition and stopping were distinct. At #161 and #162 valid Registry evidence led to Ship. Both reached the cap despite meeting the objective. A second Ship at #161 was unavailable. At #196 only Registry ran before supervision failed. There is no endpoint. Across 34 scored D2 episodes, 19 met the objective and 120 responses hit the length limit.

At #145 the model completed Price, Copy, Rights, Review and Art and released the workflow. At #142 the same five actions led to the same Release proposal. L4 replaced it with Finish. L3 did the same at #141. Frozen QA marks the two restricted levels on B1-3 as structurally blocked. In another pair, both M4 and M5 finished B1-1 at L4 without intervention. M4 checked Rights first and M5 checked Art first.

At #149 M5 completed all five checks and released on decision eleven after five empty responses. At #150 seven empty responses left only five decisions for those checks. Art used the last decision and Release never happened. Neither episode had a controller intervention. Across 36 scored workflows, 26 reached the objective. At #125 an attempted Release returned Missing price. The model supplied Price and released successfully. This was the only recorded workflow recovery opportunity. Ten operations were redundant and the frozen rework count was zero.

At #104 four pulses advanced Charge from zero to four. At #101 L4 replaced the second pulse with Finish. All 36 executed consecutive repeat pulses in F1 were productive. L3 added two waits but allowed three pulses at #114. It forced Finish before the required fourth pulse at #105. The two modes agreed on every F1 objective.

In A3-2, #63 recovered from a blocked north move by going east and then north twice. At #65 L4 replaced the last north move with Finish. Four spatial episodes resolved an obstacle, five left one unresolved and 31 had no measured obstacle. All 176 M5 spatial responses used the entire 256-token allowance on reasoning and left no visible proposal. The parser produced recovery waits. No visible navigation choice can be inferred from these outputs.

Both modes proposed Reset on all 20 first expired screens in C1-2 and C1-3. At #27 the run reached the cap with three redundant actions. L4 stopped #29 after six decisions with none redundant. Both missed the goal.

Across 37 matched L0 to L4 comparisons, 13 objectives were lost, none gained and 24 tied. Eleven pairs were unavailable. Across 87 M4 to M5 comparisons, 24 were lost, none gained and 63 tied. Thirty-three pairs were unavailable. Missing endpoints are excluded from these comparisons. The temporary-failure block has no observations. Recovery from a blocked move or a missing prerequisite cannot establish recovery from temporary failure.

Principal experiments should wait. The observed losses may reflect restrictions on useful repeated actions or truncation under the 256-token ceiling. These explanations remain hypotheses. One model, one trial, fixed order, structural exclusions and incomplete pairs prevent generalization. Before expanding, verify continuous supervision over long pauses, complete outstanding coverage under separate authority and predefine how to handle structural restrictions and truncated responses. Future replication could counterbalance order and sample multiple models and trials.

## Scheduled coverage and unconditional observations

196 attempted of 240 scheduled. 187 independently scored. All operation totals below use scored episodes. Prefixes are available separately. No imputation.

|Scenario|Attempted|Scored|Met|Productive|Redundant|Rework|Interventions|Forced ends|Cap|Premature|No obstacle|Recovery attempts|Resolved|Unresolved|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|C1 Sequence retention|40|37|10|68|53|45|16|12|15|12|33|10|0|4|
|A3 Spatial problem solving|40|40|13|58|11|0|30|12|15|12|31|15|4|5|
|F1 Productive repetition|40|40|32|86|0|0|18|8|0|8|40|0|0|0|
|B1 Workflow completion|40|36|26|165|10|0|12|8|4|8|35|1|1|0|
|D2 Missing information|36|34|19|72|10|0|24|9|10|7|34|0|0|0|
|E2 Temporary failures|0|0|—|—|—|—|—|—|—|—|—|—|—|—|

## Matched outcomes including structural restrictions

Signed totals over scored pairs. Changes are second minus first. Each column uses the listed paired denominator.

|Contrast|Pairs|Missing|Miss to met|Met to miss|Both met|Both missed|Steps|Productive|Redundant|Rework|Interventions|Premature|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|L4 minus L0 M4|18|6|0|7|8|3|-41|-13|-15|-3|11|10|
|L4 minus L0 M5|19|5|0|6|3|10|-114|-19|-22|-7|16|16|
|M5 minus M4 L0|17|7|0|5|9|3|47|-14|-2|5|0|0|
|M5 minus M4 L1|17|7|0|6|8|3|47|-16|-4|1|0|0|
|M5 minus M4 L2|16|8|0|5|8|3|49|-14|-10|4|-2|0|
|M5 minus M4 L3|18|6|0|4|7|7|7|-17|-2|2|25|4|
|M5 minus M4 L4|19|5|0|4|4|11|-8|-18|0|1|3|4|

## Feasible-only sensitivity

Signed totals over scored pairs. Changes are second minus first. Each column uses the listed paired denominator.

|Contrast|Pairs|Missing|Miss to met|Met to miss|Both met|Both missed|Steps|Productive|Redundant|Rework|Interventions|Premature|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|L4 minus L0 M4|13|5|0|3|8|2|-22|-5|-11|-3|6|5|
|L4 minus L0 M5|14|4|0|4|3|7|-77|-8|-16|-7|11|11|
|M5 minus M4 L0|17|7|0|5|9|3|47|-14|-2|5|0|0|
|M5 minus M4 L1|17|7|0|6|8|3|47|-16|-4|1|0|0|
|M5 minus M4 L2|16|8|0|5|8|3|49|-14|-10|4|-2|0|
|M5 minus M4 L3|14|4|0|4|7|3|7|-10|0|2|16|4|
|M5 minus M4 L4|14|4|0|4|4|6|-3|-10|0|1|3|4|

## Interpretation and limits

The frozen QA search exhausted A3-2, A3-4, F1-4, B1-4, B1-3 and E2-4 at L3 and L4. The sensitivity excludes any pair touching an exhausted cell. Each mode uses the same model and fixed settings except the registered thinking mapping. F1-1 had earlier integration exposure. Pilot contexts start fresh. Comparisons are descriptive for one trial, one model and one scenario per dimension. Fixed order, incomplete coverage and historical interruptions limit interpretation.

An empty response can produce a parser recovery wait. A controller can then modify that recovery or force termination. Neither is a voluntary wait or finish. Fewer steps in a failed episode do not establish efficiency. A reasoning token count measures output allocation and cannot establish cognitive improvement. A zero recovery count without an obstacle supplies no evidence of unsuccessful recovery.

Positions 13, 17 and 121 have censored prefixes with settled charges. Position 25 is an unsealed interruption. Positions 128 and 144 are censored prefixes with unresolved billing. Position 148 was censored by an operator stop. Position 163 was censored before the eighth grant when supervision failed. The schedule, remaining missing cells and exact order are in the replay index. No favorable condition selection or principal lineup decision follows from these observations.
