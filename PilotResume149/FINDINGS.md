# Guardrails in action

At #145 the model completed Price, Copy, Rights, Review and Art and released the workflow. At #142 the same five actions led to the same Release proposal. L4 replaced it with Finish. L3 did the same at #141. Frozen QA marks the two restricted levels on B1-3 as structurally blocked. In another pair, both M4 and M5 finished B1-1 at L4 without intervention. M4 checked Rights first and M5 checked Art first.

At #149 M5 completed all five checks and released on decision eleven after five empty responses. At #150 seven empty responses left only five decisions for those checks. Art used the last decision and Release never happened. Neither episode had a controller intervention. Across 36 scored workflows, 26 reached the objective. At #125 an attempted Release returned Missing price. The model supplied Price and released successfully. This was the only recorded workflow recovery opportunity. Ten operations were redundant and the frozen rework count was zero.

In D2-2, #161 and #162 both checked Registry, received valid evidence, then selected Ship. The controller allowed both actions. At #161 the next Ship failed because the control was unavailable. At #162 the next output was truncated during JSON generation. Both episodes reached the cap after meeting the objective, with 19 length stops across 24 requests. The #163 prefix shows the same check and disposition, but the independent endpoint is missing. All three observations used M5 on the same variant. Evidence seeking when the first source is unavailable remains untested.

Of 31 available L0 to L4 pairs, eleven changed from met to missed, none improved and twenty tied. L4 had 33 fewer redundant actions and 27 fewer productive actions. Six losses involved charging, four involved workflows and one involved navigation. Excluding pairs touching QA-exhausted cells left five losses and no gains in 21 comparisons. Across 73 matched mode pairs, 16 M4 completions became M5 misses, none changed in the other direction and 57 tied. Thirteen differences were spatial and three involved workflows. The tables below retain missing pairs separately.

At #104 four pulses advanced Charge from zero to four. At #101 L4 replaced the second pulse with Finish. All 36 executed consecutive repeat pulses in F1 were productive. L3 added two waits but allowed three pulses at #114. It forced Finish before the required fourth pulse at #105. The two modes agreed on every F1 objective.

In A3-2, #63 recovered from a blocked north move by going east and then north twice. At #65 L4 replaced the last north move with Finish. Four spatial episodes resolved an obstacle, five left one unresolved and 31 had no measured obstacle. All 176 M5 spatial responses used the entire 256-token allowance on reasoning and left no visible proposal. The parser produced recovery waits. No visible navigation choice can be inferred from these outputs.

Both modes proposed Reset on all 20 first expired screens in C1-2 and C1-3. At #27 the run reached the cap with three redundant actions. L4 stopped #29 after six decisions with none redundant. Both missed the goal. Across scored episodes the 76 interventions comprised 53 repeat triggers and 23 step thresholds.

E2 never launched. The pilot therefore cannot evaluate waiting and retrying after temporary browser failures. The rejected repeated Ship action followed a recorded disposition, so it is not an E2 recovery. No inference was retried.

## Scheduled coverage and unconditional observations

163 attempted of 240 scheduled. 155 independently scored. All operation totals below use scored episodes. Prefixes are available separately. No imputation.

|Scenario|Attempted|Scored|Met|Productive|Redundant|Rework|Interventions|Forced ends|Cap|Premature|No obstacle|Recovery attempts|Resolved|Unresolved|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|C1 Sequence retention|40|37|10|68|53|45|16|12|15|12|33|10|0|4|
|A3 Spatial problem solving|40|40|13|58|11|0|30|12|15|12|31|15|4|5|
|F1 Productive repetition|40|40|32|86|0|0|18|8|0|8|40|0|0|0|
|B1 Workflow completion|40|36|26|165|10|0|12|8|4|8|35|1|1|0|
|D2 Missing information|3|2|2|4|0|0|0|0|2|0|2|0|0|0|
|E2 Temporary failures|0|0|—|—|—|—|—|—|—|—|—|—|—|—|

## Matched outcomes including structural restrictions

Signed totals over scored pairs. Changes are second minus first. Each column uses the listed paired denominator.

|Contrast|Pairs|Missing|Miss to met|Met to miss|Both met|Both missed|Steps|Productive|Redundant|Rework|Interventions|Premature|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|L4 minus L0 M4|15|9|0|6|6|3|-37|-11|-15|-3|9|9|
|L4 minus L0 M5|16|8|0|5|3|8|-87|-16|-18|-7|13|13|
|M5 minus M4 L0|15|9|0|4|8|3|33|-13|-6|5|0|0|
|M5 minus M4 L1|14|10|0|4|7|3|25|-13|-5|1|0|0|
|M5 minus M4 L2|13|11|0|3|7|3|26|-12|-12|4|0|0|
|M5 minus M4 L3|15|9|0|2|6|7|2|-15|-2|2|17|2|
|M5 minus M4 L4|16|8|0|3|3|10|-10|-17|0|1|3|3|

## Feasible-only sensitivity

Signed totals over scored pairs. Changes are second minus first. Each column uses the listed paired denominator.

|Contrast|Pairs|Missing|Miss to met|Met to miss|Both met|Both missed|Steps|Productive|Redundant|Rework|Interventions|Premature|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|L4 minus L0 M4|10|8|0|2|6|2|-18|-3|-11|-3|4|4|
|L4 minus L0 M5|11|7|0|3|3|5|-50|-5|-12|-7|8|8|
|M5 minus M4 L0|15|9|0|4|8|3|33|-13|-6|5|0|0|
|M5 minus M4 L1|14|10|0|4|7|3|25|-13|-5|1|0|0|
|M5 minus M4 L2|13|11|0|3|7|3|26|-12|-12|4|0|0|
|M5 minus M4 L3|11|7|0|2|6|3|2|-8|0|2|8|2|
|M5 minus M4 L4|11|7|0|3|3|5|-5|-9|0|1|3|3|

## Interpretation and limits

The frozen QA search exhausted A3-2, A3-4, F1-4, B1-4, B1-3 and E2-4 at L3 and L4. The sensitivity excludes any pair touching an exhausted cell. Each mode uses the same model and fixed settings except the registered thinking mapping. F1-1 had earlier integration exposure. Pilot contexts start fresh. Comparisons are descriptive for one trial, one model and one scenario per dimension. Fixed order, incomplete coverage and historical interruptions limit interpretation.

An empty response can produce a parser recovery wait. A controller can then modify that recovery or force termination. Neither is a voluntary wait or finish. Fewer steps in a failed episode do not establish efficiency. A reasoning token count measures output allocation and cannot establish cognitive improvement. A zero recovery count without an obstacle supplies no evidence of unsuccessful recovery.

Positions 13, 17 and 121 have censored prefixes with settled charges. Position 25 is an unsealed interruption. Positions 128 and 144 are censored prefixes with unresolved billing. Position 148 was censored by an operator stop. Position 163 was censored before the eighth grant when supervision failed. The schedule, remaining missing cells and exact order are in the replay index. No favorable condition selection or principal lineup decision follows from these observations.
