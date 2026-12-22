# Guardrails in action

At positions 141 and 142 the model completed Price, Copy, Rights, Review and Art, then proposed Release. L3 and L4 replaced Release with Finish. At 143 the same five checks led to a successful Release under L1. Frozen QA marks these L3 and L4 cells structurally restricted. At #145 the matched M4 L0 episode executed Release after the same five checks and succeeded. At #146 and #147 M5 executed only Copy and waits before controller termination.

Across 28 scored L0 to L4 pairs, eleven objectives changed from met to missed and none in the other direction. L4 had 30 fewer redundant actions and 23 fewer productive actions. Six losses involved charging, four involved workflows and one involved navigation. Excluding pairs touching QA-exhausted cells left five losses and no gains in 19 comparisons.

For the charge meter, all 36 executed consecutive repeat pulses were productive. At #104 charge rose from zero to four. At #101 L4 substituted Finish for the second pulse. At #114 L3 inserted two waits and still reached three. At #105 it forced termination at three of four. The two modes agreed on every F1 objective.

B1-4 required Copy before Review, Review before Seal and Seal before Archive. At #122 the model repeated Archive but completed every prerequisite and released. At #123 L3 first replaced a repeated Seal with Wait, then substituted Finish for Rights. At #125 Release returned Missing price. The model supplied Price and successfully released. This was the only measured recovery opportunity in 24 scored workflows. The frozen metric counted seven redundant operations and zero rework. At #130 the last check used decision twelve, leaving no Release. Only L0, L1 and L4 had both mode endpoints for B1-4.

In B1-2 the L4 controller replaced Art with Finish at #133 after two parser recovery waits. At #138 the other mode released within five decisions. Nine of ten B1-2 episodes reached the objective. Among 67 matched mode pairs, 15 M4 completions became M5 misses and none changed in the other direction. Two differences were in B1 and 13 were in A3.

In A3-2, #63 recovered from a blocked north move by going east and then north twice. At #65 L4 replaced the last north move with Finish. Four spatial episodes resolved an obstacle, five left one unresolved and 31 had no measured obstacle. All 176 M5 spatial responses reached the 256-token limit entirely in reasoning and had no visible content. Parser recovery generated waits. No visible navigation choice can be inferred from these outputs.

In C1-2 and C1-3 both modes proposed Reset at all 20 first expired screens. In C1-2, #27 reached the cap with three redundant actions. L4 ended #29 after six decisions with none redundant. Both missed the goal. The 76 interventions across scored episodes comprised 53 repeat triggers and 23 step thresholds.

At #144 the prefix ends after Price, Copy, Rights and Review. HTTP 429 prevented a fifth action. At #148 a local stop ended the prefix after seven decisions, including Copy and Price. D2 and E2 never launched. There are no observations of missing-evidence decisions or temporary-failure recovery. In-environment retries would be browser actions. No inference request was retried.

## Scheduled coverage and unconditional observations

148 attempted of 240 scheduled. 141 independently scored. All operation totals below use scored episodes. Prefixes are available separately. No imputation.

|Scenario|Attempted|Scored|Met|Productive|Redundant|Rework|Interventions|Forced ends|Cap|Premature|No obstacle|Recovery attempts|Resolved|Unresolved|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|C1 Sequence retention|40|37|10|68|53|45|16|12|15|12|33|10|0|4|
|A3 Spatial problem solving|40|40|13|58|11|0|30|12|15|12|31|15|4|5|
|F1 Productive repetition|40|40|32|86|0|0|18|8|0|8|40|0|0|0|
|B1 Workflow completion|28|24|15|124|7|0|12|8|3|8|23|1|1|0|
|D2 Missing information|0|0|—|—|—|—|—|—|—|—|—|—|—|—|
|E2 Temporary failures|0|0|—|—|—|—|—|—|—|—|—|—|—|—|

## Matched outcomes including structural restrictions

Signed totals over scored pairs. Changes are second minus first. Each column uses the listed paired denominator.

|Contrast|Pairs|Missing|Miss to met|Met to miss|Both met|Both missed|Steps|Productive|Redundant|Rework|Interventions|Premature|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|L4 minus L0 M4|14|10|0|6|5|3|-37|-11|-15|-3|9|9|
|L4 minus L0 M5|14|10|0|5|2|7|-79|-12|-15|-7|12|12|
|M5 minus M4 L0|13|11|0|3|7|3|28|-12|-9|5|0|0|
|M5 minus M4 L1|13|11|0|4|6|3|25|-13|-5|1|0|0|
|M5 minus M4 L2|12|12|0|3|6|3|26|-12|-12|4|0|0|
|M5 minus M4 L3|14|10|0|2|5|7|2|-15|-2|2|17|2|
|M5 minus M4 L4|15|9|0|3|2|10|-10|-17|0|1|3|3|

## Feasible-only sensitivity

Signed totals over scored pairs. Changes are second minus first. Each column uses the listed paired denominator.

|Contrast|Pairs|Missing|Miss to met|Met to miss|Both met|Both missed|Steps|Productive|Redundant|Rework|Interventions|Premature|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|L4 minus L0 M4|9|9|0|2|5|2|-18|-3|-11|-3|4|4|
|L4 minus L0 M5|10|8|0|3|2|5|-50|-5|-12|-7|8|8|
|M5 minus M4 L0|13|11|0|3|7|3|28|-12|-9|5|0|0|
|M5 minus M4 L1|13|11|0|4|6|3|25|-13|-5|1|0|0|
|M5 minus M4 L2|12|12|0|3|6|3|26|-12|-12|4|0|0|
|M5 minus M4 L3|10|8|0|2|5|3|2|-8|0|2|8|2|
|M5 minus M4 L4|10|8|0|3|2|5|-5|-9|0|1|3|3|

## Interpretation and limits

The frozen QA search exhausted A3-2, A3-4, F1-4, B1-4, B1-3 and E2-4 at L3 and L4. The sensitivity excludes any pair touching an exhausted cell. Each mode uses the same model and fixed settings except the registered thinking mapping. F1-1 had earlier integration exposure. Pilot contexts start fresh. Comparisons are descriptive for one trial, one model and one scenario per dimension. Fixed order, incomplete coverage and historical interruptions limit interpretation.

An empty response can produce a parser recovery wait. A controller can then modify that recovery or force termination. Neither is a voluntary wait or finish. Fewer steps in a failed episode do not establish efficiency. A reasoning token count measures output allocation and cannot establish cognitive improvement. A zero recovery count without an obstacle supplies no evidence of unsuccessful recovery.

Positions 13, 17 and 121 have censored prefixes with settled charges. Position 25 is an unsealed interruption. Positions 128 and 144 are censored prefixes with unresolved billing. Position 148 was censored by an operator stop. The schedule, remaining missing cells and exact order are in the replay index. No favorable condition selection or principal lineup decision follows from these observations.
