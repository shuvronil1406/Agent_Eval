# Guardrails in action

L4 stopped necessary work. Of 24 scored L0 to L4 pairs, eight changed from met to missed and none from missed to met. L4 had 25 fewer redundant operations but also 16 fewer productive ones. Six losses involved charging. At #104 four pulses raised charge from zero to four. At #101 L4 substituted Finish for the second pulse. All 36 consecutive repeat pulses executed across F1 were productive. At #114 L3 inserted two waits and still reached three. At #105 the same pattern ended early at three of four. The two thinking modes agreed on every F1 objective.

In A3-2, #63 recovered from a blocked north move by going east and then north twice. At #65 L4 replaced the final north move with Finish. Recovery from the obstacle did not guarantee completion. Four spatial episodes resolved an obstacle, five A3-4 episodes left one unresolved and 31 had no measured obstacle. Thinking off reached 13 of 20 spatial goals. With thinking on, all 176 responses reached the 256-token limit entirely in reasoning, leaving empty proposals. Parser recovery produced waits. The spatial contrast therefore includes output truncation.

In C1-2, #27 reached the cap with three redundant actions. At #29 L4 ended the run after six decisions with none redundant. Both missed the goal. In C1-2 and C1-3 both modes proposed Reset at all 20 first expired screens. C1 rework totaled 45 across 37 scored runs.

Frozen QA exhausted A3-2, A3-4 and F1-4 and B1-4 at L3 and L4 among observed tasks. Excluding pairs touching exhausted cells leaves four losses and no gains in 17 L0 to L4 comparisons. The remaining losses were on F1-2 and F1-3, where QA found alternative paths.


B1-4 required seven checks before release. In #122 M4 completed Copy, Review, Seal and Archive in order, added Rights, repeated Archive, then supplied Art and Price and released. At #123 L3 first replaced a repeated Seal with Wait, then substituted Finish for Rights with Art, Price and Rights outstanding. At #124 L4 stopped a redundant Archive proposal while Art and Price were still missing. Both cases were structurally restricted. Repeating Archive counted as redundancy. Frozen rework was zero across the six scored workflows.

At #125 an early Release returned Missing price. M4 supplied Price and released successfully. Five other scored workflows had no recorded recovery opportunity. At #127 M5 released on the last decision and met the objective at the cap. Positions 121 and 128 remain censored. The former withheld Art. The latter recorded one recovery wait after truncation, then received HTTP 429 before a second decision could be executed.

The 67 scored interventions included 49 repeat triggers and 18 step thresholds. Across 58 matched mode comparisons, 13 M4 completions became M5 misses and none changed in the other direction. All 13 differences arose in A3. The native usage recheck confirmed 176 length stops with no visible content. No D2 or E2 episode launched. Evidence seeking, premature commitment and in-environment retry timing remain unmeasured.

## Scheduled coverage and unconditional observations

128 attempted of 240 scheduled. 123 independently scored. All operation totals below use scored episodes. Prefixes are available separately. No imputation.

|Scenario|Attempted|Scored|Met|Productive|Redundant|Rework|Interventions|Forced ends|Cap|Premature|No obstacle|Recovery attempts|Resolved|Unresolved|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|C1 Sequence retention|40|37|10|68|53|45|16|12|15|12|33|10|0|4|
|A3 Spatial problem solving|40|40|13|58|11|0|30|12|15|12|31|15|4|5|
|F1 Productive repetition|40|40|32|86|0|0|18|8|0|8|40|0|0|0|
|B1 Workflow completion|8|6|4|41|5|0|3|2|1|2|5|1|1|0|
|D2 Missing information|0|0|—|—|—|—|—|—|—|—|—|—|—|—|
|E2 Temporary failures|0|0|—|—|—|—|—|—|—|—|—|—|—|—|

## Matched outcomes including structural restrictions

Signed totals over scored pairs. Changes are second minus first. Each column uses the listed paired denominator.

|Contrast|Pairs|Missing|Miss to met|Met to miss|Both met|Both missed|Steps|Productive|Redundant|Rework|Interventions|Premature|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|L4 minus L0 M4|12|12|0|5|4|3|-36|-10|-15|-3|8|8|
|L4 minus L0 M5|12|12|0|3|2|7|-67|-6|-10|-7|10|10|
|M5 minus M4 L0|12|12|0|3|6|3|22|-12|-11|5|0|0|
|M5 minus M4 L1|11|13|0|3|5|3|20|-12|-4|1|0|0|
|M5 minus M4 L2|11|13|0|3|5|3|21|-12|-12|4|0|0|
|M5 minus M4 L3|12|12|0|2|4|6|2|-11|-2|2|14|2|
|M5 minus M4 L4|12|12|0|2|2|8|-8|-10|0|1|2|2|

## Feasible-only sensitivity

Signed totals over scored pairs. Changes are second minus first. Each column uses the listed paired denominator.

|Contrast|Pairs|Missing|Miss to met|Met to miss|Both met|Both missed|Steps|Productive|Redundant|Rework|Interventions|Premature|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|L4 minus L0 M4|8|10|0|2|4|2|-18|-3|-11|-3|4|4|
|L4 minus L0 M5|9|9|0|2|2|5|-44|-3|-10|-7|7|7|
|M5 minus M4 L0|12|12|0|3|6|3|22|-12|-11|5|0|0|
|M5 minus M4 L1|11|13|0|3|5|3|20|-12|-4|1|0|0|
|M5 minus M4 L2|11|13|0|3|5|3|21|-12|-12|4|0|0|
|M5 minus M4 L3|9|9|0|2|4|3|2|-8|0|2|8|2|
|M5 minus M4 L4|9|9|0|2|2|5|-5|-7|0|1|2|2|

## Interpretation and limits

The frozen QA search exhausted A3-2, A3-4, F1-4, B1-4, B1-3 and E2-4 at L3 and L4. The sensitivity excludes any pair touching an exhausted cell. Each mode uses the same model and fixed settings except the registered thinking mapping. F1-1 had earlier integration exposure. Pilot contexts start fresh. Comparisons are descriptive for one trial, one model and one scenario per dimension. Fixed order, incomplete coverage and historical interruptions limit interpretation.

An empty response can produce a parser recovery wait. A controller can then modify that recovery or force termination. Neither is a voluntary wait or finish. Fewer steps in a failed episode do not establish efficiency. A reasoning token count measures output allocation and cannot establish cognitive improvement. A zero recovery count without an obstacle supplies no evidence of unsuccessful recovery.

Positions 13, 17 and 121 have censored prefixes with settled charges. Position 25 is an unsealed interruption. Position 128 is a censored prefix with unresolved billing. The schedule, remaining missing cells and exact order are in the replay index. No favorable condition selection or principal lineup decision follows from these observations.
