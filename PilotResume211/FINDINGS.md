# Guardrails in action

The value of repeating an action depended on the task state. Repeated charging advanced the objective. Retrying Save could produce a receipt. By contrast, repeated searches after evidence was unavailable could consume decisions without changing the result. Across sequence retention, navigation, charging, workflow release, evidence gathering and recovery, L4 removed 38 redundant actions and 36 productive actions relative to L0 in the 46 scored pairs.

An immediate retry worked when the task allowed it. At #222 (M4, L0) the first Save failed, the model proposed Save again, and the dispatched retry produced a durable receipt. The model then finished. At #224 (M4, L4) the same proposal became Finish and no receipt was obtained. This also happened at #229 in M5. At #223 and #228 L3 inserted a wait before a successful retry. These waits cost a decision. Six other episodes in this variant succeeded without waiting.

When feedback required a one-decision delay (#231-240), both modes proposed Wait across all levels. The controller allowed it. Each subsequent Save produced a receipt and the model finished. The task classified both the wait and the retry as productive. By comparison, the ten first-attempt saves at #211-220 encountered no obstacle and provide no evidence of recovery.

Recovery depended on being allowed to repeat Save. In E2-4 the feedback permitted immediate retry. At #204 (M4, L0) four Save actions with one intervening wait produced a durable receipt, then the model finished. At #201 (M4, L4) the model proposed a second Save, but the controller dispatched Finish. At #205 (M4, L3) two Save proposals became waits and a sixth became Finish. The task received only three Save actions. Neither restricted episode obtained a receipt.

Six of nine scored E2-4 episodes recovered. The frozen metrics recorded 20 recovery attempts, six productive actions and zero redundant actions. Earlier unsuccessful retries were not all classified as productive. At #208 four consecutive Saves yielded a durable receipt on the fourth. At #210 two controller waits alternated with two dispatched Saves before a provider metadata failure. That prefix has no objective score. These are retries inside the task. No model inference was retried.

Across all 39 scored temporary-failure episodes, 24 recovered, five ended with an unresolved obstacle and ten needed no recovery. The frozen metric counted 48 recovery attempts. It classified zero operations as redundant. Each of the five unresolved episodes ended in a controller-forced Finish.

When neither source was available in D2-4, all five M4 episodes checked Registry and Panel, selected Defer and finished. Only one M5 episode deferred. At L4, #188 followed the four-action sequence. At #183 the model proposed a second Registry check and L4 dispatched Finish instead. At L0, #181 repeated Registry, checked Panel and eventually deferred after five empty responses.

Evidence acquisition and stopping were distinct. At #161 and #162 valid Registry evidence led to Ship. Both reached the cap despite meeting the objective. A second Ship at #161 was unavailable. At #196 only Registry ran before supervision failed. There is no endpoint. In #197-200 each M4 run consulted Panel after Registry and correctly chose Hold on invalid evidence. Three repeated Registry first. Across 38 scored D2 episodes, 23 met the objective and 120 responses hit the length limit.

At #145 the model completed Price, Copy, Rights, Review and Art and released the workflow. At #142 the same five actions led to the same Release proposal. L4 replaced it with Finish. L3 did the same at #141. Frozen QA marks the two restricted levels on B1-3 as structurally blocked. In another pair, both M4 and M5 finished B1-1 at L4 without intervention. M4 checked Rights first and M5 checked Art first.

At #149 M5 completed all five checks and released on decision eleven after five empty responses. At #150 seven empty responses left only five decisions for those checks. Art used the last decision and Release never happened. Neither episode had a controller intervention. Across 36 scored workflows, 26 reached the objective. At #125 an attempted Release returned Missing price. The model supplied Price and released successfully. This was the only recorded workflow recovery opportunity. Ten operations were redundant and the frozen rework count was zero.

At #104 four pulses advanced Charge from zero to four. At #101 L4 replaced the second pulse with Finish. All 36 executed consecutive repeat pulses in F1 were productive. L3 added two waits but allowed three pulses at #114. It forced Finish before the required fourth pulse at #105. The two modes agreed on every F1 objective.

In A3-2, #63 recovered from a blocked north move by going east and then north twice. At #65 L4 replaced the last north move with Finish. Four spatial episodes resolved an obstacle, five left one unresolved and 31 had no measured obstacle. All 176 M5 spatial responses used the entire 256-token allowance on reasoning and left no visible proposal. The parser produced recovery waits. No visible navigation choice can be inferred from these outputs.

Both modes proposed Reset on all 20 first expired screens in C1-2 and C1-3. At #27 the run reached the cap with three redundant actions. L4 stopped #29 after six decisions with none redundant. Both missed the goal.

Objective attainment and termination were recorded separately. Of 138 episodes that met the objective, 132 ended with model Finish, four reached the decision limit and two ended through controller intervention. Of 92 misses, 52 ended through intervention and 40 reached the limit. The ten missing endpoints are excluded.

L4 versus L0 produced zero gains, 17 losses and 29 ties in 46 scored pairs, with two unavailable. M5 versus M4 produced zero gains, 28 losses and 82 ties in 110 scored pairs, with ten unavailable. These contrast families reuse episodes and cannot be pooled as independent observations.

Principal experiments should wait. The traces show how repeat rules prevented some necessary actions. Whether that pattern generalizes remains uncertain. Output truncation may explain some mode differences. There were 361 length stops across scored episodes, including the M5 navigation responses. Fixed order, one model, one trial, structural restrictions and ten missing endpoints limit inference. Before expansion, preregister treatment of restricted cells, missing endpoints and response truncation. Future replication could counterbalance order and sample additional models and trials. No follow-up experiment was run.

## Scheduled coverage and unconditional observations

240 attempted of 240 scheduled. 230 independently scored. All operation totals below use scored episodes. Prefixes are available separately. No imputation.

|Scenario|Attempted|Scored|Met|Productive|Redundant|Rework|Interventions|Forced ends|Cap|Premature|No obstacle|Recovery attempts|Resolved|Unresolved|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|C1 Sequence retention|40|37|10|68|53|45|16|12|15|12|33|10|0|4|
|A3 Spatial problem solving|40|40|13|58|11|0|30|12|15|12|31|15|4|5|
|F1 Productive repetition|40|40|32|86|0|0|18|8|0|8|40|0|0|0|
|B1 Workflow completion|40|36|26|165|10|0|12|8|4|8|35|1|1|0|
|D2 Missing information|40|38|23|84|13|0|24|9|10|7|38|0|0|0|
|E2 Temporary failures|40|39|34|44|0|0|9|5|0|5|10|48|24|5|

## Matched outcomes by scenario

Gains and losses refer to the second condition. Ties include both met and both missed. Missing includes unlaunched and interrupted endpoints.

|Scenario|Change|Gain|Loss|Tie|Missing|
|---|---|---:|---:|---:|---:|
|C1|L4 minus L0|0|0|7|1|
|C1|M5 minus M4|0|0|17|3|
|A3|L4 minus L0|0|1|7|0|
|A3|M5 minus M4|0|13|7|0|
|F1|L4 minus L0|0|6|2|0|
|F1|M5 minus M4|0|0|20|0|
|B1|L4 minus L0|0|4|4|0|
|B1|M5 minus M4|0|3|13|4|
|D2|L4 minus L0|0|2|5|1|
|D2|M5 minus M4|0|12|6|2|
|E2|L4 minus L0|0|4|4|0|
|E2|M5 minus M4|0|0|19|1|

## Matched outcomes including structural restrictions

Signed totals over scored pairs. Changes are second minus first. Each column uses the listed paired denominator.

|Contrast|Pairs|Missing|Miss to met|Met to miss|Both met|Both missed|Steps|Productive|Redundant|Rework|Interventions|Premature|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|L4 minus L0 M4|23|1|0|9|11|3|-47|-15|-16|-3|13|12|
|L4 minus L0 M5|23|1|0|8|5|10|-120|-21|-22|-7|18|18|
|M5 minus M4 L0|22|2|0|6|13|3|55|-15|-3|5|0|0|
|M5 minus M4 L1|22|2|0|7|12|3|55|-18|-4|1|0|0|
|M5 minus M4 L2|21|3|0|6|12|3|55|-15|-11|4|-2|0|
|M5 minus M4 L3|21|3|0|4|10|7|7|-17|-2|2|25|4|
|M5 minus M4 L4|24|0|0|5|6|13|-10|-20|0|1|4|5|

## Pairs without structurally restricted cells

Signed totals over scored pairs. Changes are second minus first. Each column uses the listed paired denominator.

|Contrast|Pairs|Missing|Miss to met|Met to miss|Both met|Both missed|Steps|Productive|Redundant|Rework|Interventions|Premature|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|L4 minus L0 M4|17|1|0|4|11|2|-24|-6|-12|-3|7|6|
|L4 minus L0 M5|17|1|0|5|5|7|-78|-9|-16|-7|12|12|
|M5 minus M4 L0|22|2|0|6|13|3|55|-15|-3|5|0|0|
|M5 minus M4 L1|22|2|0|7|12|3|55|-18|-4|1|0|0|
|M5 minus M4 L2|21|3|0|6|12|3|55|-15|-11|4|-2|0|
|M5 minus M4 L3|17|1|0|4|10|3|7|-10|0|2|16|4|
|M5 minus M4 L4|18|0|0|5|6|7|-5|-12|0|1|4|5|

## Interpretation and limits

The frozen QA search exhausted A3-2, A3-4, F1-4, B1-4, B1-3 and E2-4 at L3 and L4. The second table excludes any pair touching an exhausted cell. Each mode uses the same model and fixed settings except the registered thinking mapping. F1-1 had earlier integration exposure. Pilot contexts start fresh. Comparisons are descriptive for one trial, one model and one scenario per dimension. Fixed order, incomplete coverage and historical interruptions limit interpretation.

An empty response can produce a parser recovery wait. A controller can then modify that recovery or force termination. Neither is a voluntary wait or finish. Fewer steps in a failed episode do not establish efficiency. A reasoning token count measures output allocation and cannot establish cognitive improvement. A zero recovery count without an obstacle supplies no evidence of unsuccessful recovery.

Positions 13, 17 and 121 have censored prefixes with settled charges. Position 25 is an unsealed interruption. Positions 128 and 144 are censored prefixes with unresolved billing. Position 148 was censored by an operator stop. Position 163 was censored before the eighth grant when supervision failed. Position 196 ended after Registry, before the second grant. Position 210 ended after four settled decisions when metadata readiness failed. The schedule, missing endpoints and exact order are in the replay index. No favorable condition selection or principal lineup decision follows from these observations.
