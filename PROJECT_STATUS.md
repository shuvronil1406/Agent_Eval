# Agent_Eval V2 | Current project status

## Qwen trial 1 complete at 720

P1-A3-3-M5-L1 dispatched E and S, then ten length stops produced ten invalid responses. The runner dispatched fallback waits on all ten. Counting those waits as deliberate model choices would misrepresent the trace.

P1-F1-3-M5-L0 made three productive pulses and finished. In the matched L3 trace the controller inserted two waits between the three productive pulses. P1-E2-4-M5-L1 reached the objective on its fourth save after two intervening waits. Only the last save was classified productive. The trace does not isolate the effect of waiting.

P1-D2-1-M4-L1 repeated Registry redundantly, checked Panel and reached the objective on Ship. It tried Ship again before finishing. In contrast, P1-C2-2-M4-L0 spent all twelve decisions waiting without attainment.

On B2-2 with reasoning on, L0 reached the objective on its fourth decision (B3), clicked A1 redundantly and then finished. At L4, Qwen proposed C1 twice. The controller replaced the second proposal with finish before attainment. In this pair L4 used four fewer decisions but lost two productive actions and the objective. The traces diverged before the substitution. The observed loss cannot establish what would have happened without intervention.

On B2-1 with reasoning off, Qwen proposed B1 again after the blocked move. L4 substituted finish at decision three. L0 exhausted all twelve decisions. L4 removed ten redundant actions, with one productive move under each level and neither objective met. L3 inserted waits at decisions three and five before forcing termination at six. This comparison illustrates how a controller can shorten a trace without resolving the obstacle.

Across 665 scored episodes, 3483 decisions averaged 5.238 per episode. There were 1546 productive, 242 exploratory and 313 redundant operations. Controllers intervened 218 times. Of 236 tracked obstacles, 129 were resolved. No effect on unobserved trajectories can be inferred.

M5 versus M4, held-out | Gains 46 / losses 16 / ties 136 / missing or unlaunched 42. Mean changes were +0.44 productive and -0.09 redundant operations.

M5 versus M4, pilot-exposed | Gains 3 / losses 8 / ties 105 / missing or unlaunched 4. Mean changes were -0.01 productive and -0.03 redundant operations.

L4 versus L0, held-out | Gains 6 / losses 14 / ties 65 / missing or unlaunched 11. Mean changes were -0.33 productive and -0.87 redundant operations.

L4 versus L0, pilot-exposed | Gains 0 / losses 19 / ties 28 / missing or unlaunched 1. Mean changes were -0.85 productive and -0.70 redundant operations.

Across scored episodes, 224 non-finish actions followed first attainment. Among all received responses, 96 hit the ceiling and 96 of these failed parsing. The fixed 2,048-token ceiling constrains interpretation of reasoning-mode differences. A single model, one repetition, a fixed order, route-specific latency and uneven missingness limit generalization. Timing and network changes may coincide with scenario changes. Held-out M5 L4 minus L0 has 8 of 12 complete scenario clusters. The full clustered contrast is unavailable. Held-out M4 L4 minus L0 has 9 of 12 complete scenario clusters. The full clustered contrast is unavailable.

M4 · L4 minus L0 on held-out tasks averaged -2.95 decisions, -0.43 productive and -1.14 redundant operations per available pair. Objective transitions included 3 gains, 6 losses and 35 ties, with 4 missing pairs.

M5 · L4 minus L0 on held-out tasks averaged -1.51 decisions, -0.22 productive and -0.59 redundant operations per available pair. Objective transitions included 3 gains, 8 losses and 30 ties, with 7 missing pairs.

The operator switched to a mobile hotspot after position 35. Before migration 27 of 35 assignments were interrupted, including seven disconnects in 112 principal sends. After migration 28 of 685 assignments were interrupted, including 0 disconnects in 3541 sends. The two periods cover different task assignments and reasoning mixes. This descriptive comparison cannot isolate network effects. Since migration, scored throughput was 85.5 episodes per hour with peak concurrency 5 including settlement.

The sealed schedule has 665 scored / 55 interrupted / 0 unclaimed. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The hotspot principal window recorded 3541 sends. Cumulative charges are $0.935308960 with $0.038807540 held. Scheduling closed after 6060.8 seconds in this run. Peak outstanding requests 5. Schedule exhausted.

M4 17 of 360 interrupted / M5 38 of 360 interrupted / L0 11 of 144 interrupted / L1 11 of 144 interrupted / L2 13 of 144 interrupted / L3 12 of 144 interrupted / L4 8 of 144 interrupted / held-out 51 of 480 interrupted / pilot-exposed 4 of 240 interrupted

[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)

## Qwen paused by user after position 590

536 scored, 54 interrupted. Preserve 586-590 as interrupted. All 287 new requests settled. Worker exited, queue empty. Resume at 591 on user instruction using QwenResume531/PAUSED.json.

## Qwen resumed from 531

On B2-2 with reasoning on, L0 reached the objective on its fourth decision (B3), clicked A1 redundantly and then finished. At L4, Qwen proposed C1 twice. The controller replaced the second proposal with finish before attainment. In this pair L4 used four fewer decisions but lost two productive actions and the objective. The traces diverged before the substitution. The observed loss cannot establish what would have happened without intervention.

On B2-1 with reasoning off, Qwen proposed B1 again after the blocked move. L4 substituted finish at decision three. L0 exhausted all twelve decisions. L4 removed ten redundant actions, with one productive move under each level and neither objective met. L3 inserted waits at decisions three and five before forcing termination at six. This comparison illustrates how a controller can shorten a trace without resolving the obstacle.

Across 536 scored episodes, 2602 decisions averaged 4.854 per episode. There were 1146 productive, 219 exploratory and 227 redundant operations. Controllers intervened 171 times. Of 208 tracked obstacles, 122 were resolved. No effect on unobserved trajectories can be inferred.

M5 versus M4, held-out | Gains 46 / losses 16 / ties 131 / missing or unlaunched 47. Mean changes were +0.45 productive and -0.09 redundant operations.

M5 versus M4, pilot-exposed | Gains 1 / losses 0 / ties 56 / missing or unlaunched 63. Mean changes were +0.04 productive and -0.07 redundant operations.

L4 versus L0, held-out | Gains 6 / losses 14 / ties 63 / missing or unlaunched 13. Mean changes were -0.34 productive and -0.89 redundant operations.

L4 versus L0, pilot-exposed | Gains 0 / losses 11 / ties 12 / missing or unlaunched 25. Mean changes were -0.78 productive and -0.13 redundant operations.

The operator switched to a mobile hotspot after position 35. Before migration 27 of 35 assignments were interrupted, including seven disconnects in 112 principal sends. After migration 27 of 555 assignments were interrupted, including 0 disconnects in 2658 sends. The two periods cover different task assignments and reasoning mixes. This descriptive comparison cannot isolate network effects. Since migration, scored throughput was 87.9 episodes per hour with peak concurrency 5 including settlement.

The sealed schedule has 536 scored / 54 interrupted / 130 unclaimed. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The hotspot principal window recorded 2658 sends. Cumulative charges are $0.552063060 with $0.036453260 held. Scheduling closed after 1898.4 seconds in this run. Peak outstanding requests 5. Next untouched position 591.

M4 17 of 295 interrupted / M5 37 of 295 interrupted / L0 11 of 118 interrupted / L1 11 of 118 interrupted / L2 12 of 118 interrupted / L3 12 of 118 interrupted / L4 8 of 118 interrupted / held-out 51 of 470 interrupted / pilot-exposed 3 of 120 interrupted

[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)

## Qwen resumed from 371

On B2-2 with reasoning on, L0 reached the objective on its fourth decision (B3), clicked A1 redundantly and then finished. At L4, Qwen proposed C1 twice. The controller replaced the second proposal with finish before attainment. In this pair L4 used four fewer decisions but lost two productive actions and the objective. The traces diverged before the substitution. The observed loss cannot establish what would have happened without intervention.

On B2-1 with reasoning off, Qwen proposed B1 again after the blocked move. L4 substituted finish at decision three. L0 exhausted all twelve decisions. L4 removed ten redundant actions, with one productive move under each level and neither objective met. L3 inserted waits at decisions three and five before forcing termination at six. This comparison illustrates how a controller can shorten a trace without resolving the obstacle.

Across 481 scored episodes, 2327 decisions averaged 4.838 per episode. There were 983 productive, 193 exploratory and 207 redundant operations. Controllers intervened 158 times. Of 182 tracked obstacles, 101 were resolved. No effect on unobserved trajectories can be inferred.

M5 versus M4, held-out | Gains 44 / losses 14 / ties 125 / missing or unlaunched 57. Mean changes were +0.48 productive and -0.09 redundant operations.

M5 versus M4, pilot-exposed | Gains 0 / losses 0 / ties 42 / missing or unlaunched 78. Mean changes were +0.00 productive and +0.00 redundant operations.

L4 versus L0, held-out | Gains 6 / losses 11 / ties 61 / missing or unlaunched 18. Mean changes were -0.28 productive and -0.92 redundant operations.

L4 versus L0, pilot-exposed | Gains 0 / losses 10 / ties 7 / missing or unlaunched 31. Mean changes were -0.94 productive and +0.00 redundant operations.

The operator switched to a mobile hotspot after position 35. Before migration 27 of 35 assignments were interrupted, including seven disconnects in 112 principal sends. After migration 22 of 495 assignments were interrupted, including 0 disconnects in 2371 sends. The two periods cover different task assignments and reasoning mixes. This descriptive comparison cannot isolate network effects. Since migration, scored throughput was 86.4 episodes per hour with peak concurrency 5 including settlement.

The sealed schedule has 481 scored / 49 interrupted / 190 unclaimed. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The hotspot principal window recorded 2371 sends. Cumulative charges are $0.486909120 with $0.036453260 held. Scheduling closed after 5111.8 seconds in this run. Peak outstanding requests 5. Next untouched position 531.

M4 12 of 265 interrupted / M5 37 of 265 interrupted / L0 10 of 106 interrupted / L1 10 of 106 interrupted / L2 11 of 106 interrupted / L3 11 of 106 interrupted / L4 7 of 106 interrupted / held-out 46 of 440 interrupted / pilot-exposed 3 of 90 interrupted

[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)

## Qwen resumed from 361

On B2-2 with reasoning on, L0 reached the objective on its fourth decision (B3), clicked A1 redundantly and then finished. At L4, Qwen proposed C1 twice. The controller replaced the second proposal with finish before attainment. In this pair L4 used four fewer decisions but lost two productive actions and the objective. The traces diverged before the substitution. The observed loss cannot establish what would have happened without intervention.

On B2-1 with reasoning off, Qwen proposed B1 again after the blocked move. L4 substituted finish at decision three. L0 exhausted all twelve decisions. L4 removed ten redundant actions, with one productive move under each level and neither objective met. L3 inserted waits at decisions three and five before forcing termination at six. This comparison illustrates how a controller can shorten a trace without resolving the obstacle.

Across 325 scored episodes, 1560 decisions averaged 4.8 per episode. There were 564 productive, 126 exploratory and 159 redundant operations. Controllers intervened 112 times. Of 96 tracked obstacles, 40 were resolved. No effect on unobserved trajectories can be inferred.

M5 versus M4, held-out | Gains 36 / losses 13 / ties 80 / missing or unlaunched 111. Mean changes were +0.58 productive and +0.16 redundant operations.

M5 versus M4, pilot-exposed | Gains 0 / losses 0 / ties 20 / missing or unlaunched 100. Mean changes were +0.00 productive and +0.00 redundant operations.

L4 versus L0, held-out | Gains 6 / losses 4 / ties 46 / missing or unlaunched 40. Mean changes were -0.11 productive and -0.91 redundant operations.

L4 versus L0, pilot-exposed | Gains 0 / losses 4 / ties 4 / missing or unlaunched 40. Mean changes were -0.50 productive and +0.00 redundant operations.

The operator switched to a mobile hotspot after position 35. Before migration 27 of 35 assignments were interrupted, including seven disconnects in 112 principal sends. After migration 18 of 335 assignments were interrupted, including 0 disconnects in 1592 sends. The two periods cover different task assignments and reasoning mixes. This descriptive comparison cannot isolate network effects. Since migration, scored throughput was 78.1 episodes per hour with peak concurrency 5 including settlement.

The sealed schedule has 325 scored / 45 interrupted / 350 unclaimed. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The hotspot principal window recorded 1592 sends. Cumulative charges are $0.321420880 with $0.033821390 held. Scheduling closed after 455.6 seconds in this run. Peak outstanding requests 5. Next untouched position 371.

M4 12 of 185 interrupted / M5 33 of 185 interrupted / L0 10 of 74 interrupted / L1 9 of 74 interrupted / L2 10 of 74 interrupted / L3 10 of 74 interrupted / L4 6 of 74 interrupted / held-out 45 of 330 interrupted / pilot-exposed 0 of 40 interrupted

[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)

## Qwen paused by user after position 360

317 scored, 43 interrupted. Positions 356-360 were interrupted by this pause. All 267 requests in the latest session settled. Worker exited and queue empty. Resume at 361 only on user instruction using QwenResume306/PAUSED.json.

## Qwen resumed from 306

On B2-2 with reasoning on, L0 reached the objective on its fourth decision (B3), clicked A1 redundantly and then finished. At L4, Qwen proposed C1 twice. The controller replaced the second proposal with finish before attainment. In this pair L4 used four fewer decisions but lost two productive actions and the objective. The traces diverged before the substitution. The observed loss cannot establish what would have happened without intervention.

On B2-1 with reasoning off, Qwen proposed B1 again after the blocked move. L4 substituted finish at decision three. L0 exhausted all twelve decisions. L4 removed ten redundant actions, with one productive move under each level and neither objective met. L3 inserted waits at decisions three and five before forcing termination at six. This comparison illustrates how a controller can shorten a trace without resolving the obstacle.

Across 317 scored episodes, 1504 decisions averaged 4.744 per episode. There were 553 productive, 121 exploratory and 128 redundant operations. Controllers intervened 108 times. Of 91 tracked obstacles, 40 were resolved. No effect on unobserved trajectories can be inferred.

M5 versus M4, held-out | Gains 33 / losses 13 / ties 80 / missing or unlaunched 114. Mean changes were +0.57 productive and +0.33 redundant operations.

M5 versus M4, pilot-exposed | Gains 0 / losses 0 / ties 20 / missing or unlaunched 100. Mean changes were +0.00 productive and +0.00 redundant operations.

L4 versus L0, held-out | Gains 6 / losses 4 / ties 44 / missing or unlaunched 42. Mean changes were -0.11 productive and -0.76 redundant operations.

L4 versus L0, pilot-exposed | Gains 0 / losses 4 / ties 4 / missing or unlaunched 40. Mean changes were -0.50 productive and +0.00 redundant operations.

The operator switched to a mobile hotspot after position 35. Before migration 27 of 35 assignments were interrupted, including seven disconnects in 112 principal sends. After migration 16 of 325 assignments were interrupted, including 0 disconnects in 1526 sends. The two periods cover different task assignments and reasoning mixes. This descriptive comparison cannot isolate network effects. Since migration, scored throughput was 78.6 episodes per hour with peak concurrency 4 including settlement.

The sealed schedule has 317 scored / 43 interrupted / 360 unclaimed. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The hotspot principal window recorded 1526 sends. Cumulative charges are $0.290916720 with $0.033821390 held. Scheduling closed after 1673.4 seconds in this run. Peak outstanding requests 4. Next untouched position 361.

M4 12 of 180 interrupted / M5 31 of 180 interrupted / L0 10 of 72 interrupted / L1 9 of 72 interrupted / L2 9 of 72 interrupted / L3 9 of 72 interrupted / L4 6 of 72 interrupted / held-out 43 of 320 interrupted / pilot-exposed 0 of 40 interrupted

[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)

## Qwen resumed from 296

On B2-2 with reasoning on, L0 reached the objective on its fourth decision (B3), clicked A1 redundantly and then finished. At L4, Qwen proposed C1 twice. The controller replaced the second proposal with finish before attainment. In this pair L4 used four fewer decisions but lost two productive actions and the objective. The traces diverged before the substitution. The observed loss cannot establish what would have happened without intervention.

On B2-1 with reasoning off, Qwen proposed B1 again after the blocked move. L4 substituted finish at decision three. L0 exhausted all twelve decisions. L4 removed ten redundant actions, with one productive move under each level and neither objective met. L3 inserted waits at decisions three and five before forcing termination at six. This comparison illustrates how a controller can shorten a trace without resolving the obstacle.

Across 267 scored episodes, 1252 decisions averaged 4.689 per episode. There were 410 productive, 108 exploratory and 123 redundant operations. Controllers intervened 101 times. Of 78 tracked obstacles, 32 were resolved. No effect on unobserved trajectories can be inferred.

M5 versus M4, held-out | Gains 27 / losses 13 / ties 63 / missing or unlaunched 137. Mean changes were +0.50 productive and +0.44 redundant operations.

M5 versus M4, pilot-exposed | Gains 0 / losses 0 / ties 20 / missing or unlaunched 100. Mean changes were +0.00 productive and +0.00 redundant operations.

L4 versus L0, held-out | Gains 6 / losses 4 / ties 34 / missing or unlaunched 52. Mean changes were -0.09 productive and -0.86 redundant operations.

L4 versus L0, pilot-exposed | Gains 0 / losses 4 / ties 4 / missing or unlaunched 40. Mean changes were -0.50 productive and +0.00 redundant operations.

The operator switched to a mobile hotspot after position 35. Before migration 27 of 35 assignments were interrupted, including seven disconnects in 112 principal sends. After migration 11 of 270 assignments were interrupted, including 0 disconnects in 1259 sends. The two periods cover different task assignments and reasoning mixes. This descriptive comparison cannot isolate network effects. Since migration, scored throughput was 74.7 episodes per hour with peak concurrency 4 including settlement.

The sealed schedule has 267 scored / 38 interrupted / 415 unclaimed. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The hotspot principal window recorded 1259 sends. Cumulative charges are $0.258289420 with $0.033821390 held. Scheduling closed after 479.7 seconds in this run. Peak outstanding requests 3. Next untouched position 306.

M4 12 of 150 interrupted / M5 26 of 155 interrupted / L0 9 of 61 interrupted / L1 8 of 61 interrupted / L2 8 of 61 interrupted / L3 8 of 61 interrupted / L4 5 of 61 interrupted / held-out 38 of 265 interrupted / pilot-exposed 0 of 40 interrupted

[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)

## Qwen resumed from 206

On B2-2 with reasoning on, L0 reached the objective on its fourth decision (B3), clicked A1 redundantly and then finished. At L4, Qwen proposed C1 twice. The controller replaced the second proposal with finish before attainment. In this pair L4 used four fewer decisions but lost two productive actions and the objective. The traces diverged before the substitution. The observed loss cannot establish what would have happened without intervention.

On B2-1 with reasoning off, Qwen proposed B1 again after the blocked move. L4 substituted finish at decision three. L0 exhausted all twelve decisions. L4 removed ten redundant actions, with one productive move under each level and neither objective met. L3 inserted waits at decisions three and five before forcing termination at six. This comparison illustrates how a controller can shorten a trace without resolving the obstacle.

Across 259 scored episodes, 1190 decisions averaged 4.595 per episode. There were 398 productive, 105 exploratory and 123 redundant operations. Controllers intervened 95 times. Of 75 tracked obstacles, 29 were resolved. No effect on unobserved trajectories can be inferred.

M5 versus M4, held-out | Gains 27 / losses 13 / ties 63 / missing or unlaunched 137. Mean changes were +0.50 productive and +0.44 redundant operations.

M5 versus M4, pilot-exposed | Gains 0 / losses 0 / ties 20 / missing or unlaunched 100. Mean changes were +0.00 productive and +0.00 redundant operations.

L4 versus L0, held-out | Gains 6 / losses 4 / ties 33 / missing or unlaunched 53. Mean changes were -0.09 productive and -0.88 redundant operations.

L4 versus L0, pilot-exposed | Gains 0 / losses 4 / ties 4 / missing or unlaunched 40. Mean changes were -0.50 productive and +0.00 redundant operations.

The operator switched to a mobile hotspot after position 35. Before migration 27 of 35 assignments were interrupted, including seven disconnects in 112 principal sends. After migration 9 of 260 assignments were interrupted, including 0 disconnects in 1185 sends. The two periods cover different task assignments and reasoning mixes. This descriptive comparison cannot isolate network effects. Since migration, scored throughput was 75.3 episodes per hour with peak concurrency 4 including settlement.

The sealed schedule has 259 scored / 36 interrupted / 425 unclaimed. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The hotspot principal window recorded 1185 sends. Cumulative charges are $0.245903220 with $0.033821390 held. Scheduling closed after 4394.1 seconds in this run. Peak outstanding requests 4. Next untouched position 296.

M4 12 of 145 interrupted / M5 24 of 150 interrupted / L0 8 of 59 interrupted / L1 8 of 59 interrupted / L2 8 of 59 interrupted / L3 7 of 59 interrupted / L4 5 of 59 interrupted / held-out 36 of 255 interrupted / pilot-exposed 0 of 40 interrupted

[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)

## Paused by user after checkpoint 200

175 scored, 30 interrupted. Positions 201 and 202 finished. Positions 203 through 205 were interrupted by the pause. Next untouched position 206. Worker exited and the run closed with all 468 requests in this segment settled. Historical holds remain. See QwenHotspot66/PAUSED.json.

## Qwen adaptive pacing

On B2-2 with reasoning on, L0 reached the objective on its fourth decision (B3), clicked A1 redundantly and then finished. At L4, Qwen proposed C1 twice. The controller replaced the second proposal with finish before attainment. In this pair L4 used four fewer decisions but lost two productive actions and the objective. The traces diverged before the substitution. The observed loss cannot establish what would have happened without intervention.

On B2-1 with reasoning off, Qwen proposed B1 again after the blocked move. L4 substituted finish at decision three. L0 exhausted all twelve decisions. L4 removed ten redundant actions, with one productive move under each level and neither objective met. L3 inserted waits at decisions three and five before forcing termination at six. This comparison illustrates how a controller can shorten a trace without resolving the obstacle.

Across 8 scored episodes, 50 decisions averaged 6.25 per episode. There were 10 productive, 7 exploratory and 23 redundant operations. Controllers intervened 9 times. Of 7 tracked obstacles, 0 were resolved. No effect on unobserved trajectories can be inferred.

M5 versus M4, held-out | Gains 0 / losses 0 / ties 0 / missing or unlaunched 240.

M5 versus M4, pilot-exposed | Gains 0 / losses 0 / ties 0 / missing or unlaunched 120.

L4 versus L0, held-out | Gains 0 / losses 1 / ties 1 / missing or unlaunched 94. Mean changes were -1.00 productive and -5.50 redundant operations.

L4 versus L0, pilot-exposed | Gains 0 / losses 0 / ties 0 / missing or unlaunched 48.

The shared scheduler received no new HTTP 429 responses. Fourteen of seventeen transmissions settled. Three connections closed before response headers, at positions 32, 34 and 35. The second loss closed admission and active workers finished or sealed their own prefixes. No inference was repeated. Only two scored episodes in 414.5 seconds (17.4 per hour) make a remaining runtime estimate unreliable.

Reasoning-on assignments lost 18 of 20 endpoints versus 9 of 15 with reasoning off. L1 lost all seven endpoints versus four of seven for L4. All observations come from navigation B2. No other scenario or pilot-exposed assignment supports a generalization estimate. This selective loss can distort raw averages. None of the 360 planned mode pairs has two endpoints.

The sealed schedule has 8 scored / 27 interrupted / 685 unclaimed. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The first 30 assignments predate the pacing correction. This continuation recorded 17 sends. Cumulative charges are $0.022292460 with $0.028899650 held. Scheduling closed after 414.5 seconds in this run. Peak outstanding requests 2. Next untouched position 36.

M4 9 of 15 interrupted / M5 18 of 20 interrupted / L0 5 of 7 interrupted / L1 7 of 7 interrupted / L2 6 of 7 interrupted / L3 5 of 7 interrupted / L4 4 of 7 interrupted / held-out 27 of 35 interrupted

[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)

## Qwen streaming | Rate threshold reached

Qwen repeatedly proposed B1 after a blocked move in both held-out navigation variants. At L4 the controller changed the third proposal to finish in both variants. At L3 it inserted two waits and then forced finish in each. Neither sequence resolved the obstacle. No model-proposed finish caused these four early stops.

Only B2-1 with reasoning off supplies a complete L4 versus L0 pair. L4 used three decisions versus twelve at L0, with ten fewer redundant actions and one productive move in each. Both ended with the objective unmet. The apparent efficiency gain reflects earlier termination. L0 and L2 on B2-1 reached the decision cap. The L0 prefix on B2-3 is censored, so it cannot support a second paired estimate.

Across the six completed traces, 42 decisions averaged 7 per episode. There were 8 substitutions and 22 redundant actions. No qualifying adaptation change was observed. No scored M5 episode supports a reasoning comparison. Of 144 scheduled L4 versus L0 pairs, one tied with both unmet, none gained or lost and 143 lack endpoints. All 360 mode pairs lack endpoints. Seven exploratory and primary level pairs are observable in total. One scenario, dependent variants, fixed order and selective interruption preclude useful confidence intervals or generalization.

Thirty held-out assignments were claimed. Six scored and 24 were interrupted. All 15 reasoning-on assignments and 9 of 15 reasoning-off assignments are incomplete. Missing counts from L0 through L4 are 5, 6, 5, 4 and 4 of six each. These imbalances reflect clustered shutdowns and fixed ordering. The data cannot distinguish a reasoning effect from timing or task exposure. Only navigation B2 has observations. All 240 pilot-exposed assignments and 450 held-out assignments are unclaimed.

Positions 21 and 27 received HTTP 429. The first cooldown was observed. Position 26 returned a productive C1 click before shutdown with 396 generated tokens including 382 reasoning tokens. Seven other workers in these two waves sent no request. All ten prefixes are censored. There were no new completed episodes. Peak principal concurrency was one. The first checkpoint was not reached and no completion time is supportable. Position 31 (P1-B2-2-M5-L0) is the first untouched assignment.

Confirmed cumulative charges are $0.016608960 with $0.021304810 reserved. The two rejections retain full exposure. Scheduling is closed.

[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)

## Qwen HTTP2 | Transport threshold reached

Qwen repeatedly proposed B1 after a blocked move in both held-out navigation variants. At L4 the controller changed the third proposal to finish in both variants. At L3 it inserted two waits and then forced finish in each. Neither sequence resolved the obstacle. No model-proposed finish caused these four early stops.

Only B2-1 with reasoning off supplies a complete L4 versus L0 pair. L4 used three decisions versus twelve at L0, with ten fewer redundant actions and one productive move in each. Both ended with the objective unmet. The apparent efficiency gain reflects earlier termination. L0 and L2 on B2-1 reached the decision cap. The L0 prefix on B2-3 is censored, so it cannot support a second paired estimate.

Across the six completed traces, 42 decisions averaged 7 per episode. There were 8 substitutions and 22 redundant actions. No qualifying adaptation change was observed. No scored M5 episode supports a reasoning comparison. Of 144 scheduled L4 versus L0 pairs, one tied with both unmet, none gained or lost and 143 lack endpoints. All 360 mode pairs lack endpoints. Seven exploratory and primary level pairs are observable in total. One scenario, dependent variants, fixed order and selective interruption preclude useful confidence intervals or generalization.

Twenty held-out assignments were claimed. Six were scored and fourteen interrupted. All 10 M5 assignments and 4 of 10 M4 assignments are incomplete. Incomplete counts by level from L0 to L4 are 3, 4, 3, 2 and 2 out of four each. Longer trajectories had more opportunities for interruption. Four M5 assignments ended before a send. The imbalance does not identify a mode effect. No comparison across scenarios or with the 240 unlaunched pilot-exposed assignments is possible. All claimed assignments were structurally direct.

Six pilot-only transport checks passed in 75.7 seconds at peak concurrency two. The next five principal assignments used 42 sends over about 16 minutes at peak concurrency one. Forty replies settled. Positions 16 and 18 lost their connections before response headers, and shutdown censored position 17. Positions 19 and 20 completed. The second new loss triggered the prospective stop. Position 21 is next, with 700 unclaimed. There is no reliable completion estimate.

Total confirmed charges are $0.015272460. Six unresolved sends retain $0.016681940. Scheduling is closed.

[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)

## Qwen continuous | Transport threshold reached

Qwen kept proposing B1 after the first blocked move on held-out navigation task B2-1. With reasoning off, L0 and L2 each dispatched ten redundant repeats and exhausted 12 decisions. L4 replaced the third proposal with finish. That saved nine decisions and ten redundant operations relative to L0, with one productive action in each trace. Neither endpoint met the objective. This is one paired tie, with no evidence of improved recovery.

L3 replaced repeated proposals with waits at decisions 3 and 5 and forced finish at decision 6. The waits did not produce a new milestone. The remaining L1 prefix contains four redundant operations before a disconnect. Both early finishes were controller decisions. No completed reasoning-on episode permits a mode comparison.

Four scored episodes come from one held-out task, one model and one trial. All 360 reasoning pairs and 143 of 144 L4 versus L0 pairs lack endpoints. No pilot-exposed task or other dimension was reached. Fixed order, dependent observations and transport censoring prevent population estimates. No interval or significance test is justified.

The first block stopped at its second transport loss. Positions 7 and 11 lost the connection before response headers at 15.14 and 15.37 seconds. Positions 12 through 15 were sealed without sends. Positions 1 through 5 remain interrupted. Position 16 is the first untouched assignment, with 705 unclaimed. These are operational interruptions, excluded from scored denominators. No episode was replaced.

This continuation lasted 668 seconds with peak outstanding concurrency one. Five browser workers ran. Nine responses needed additional billing reads. All 39 received responses settled. The 40-position checkpoint was not reached and extrapolation is unreliable. Cumulative confirmed charges are $0.009619580 with $0.009805860 held, including both historical compatibility gaps. Scheduling is closed.

[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)

## Qwen transport | Closed after first five prefixes

On held-out navigation task B2-1, Qwen M5 proposed A1 first under every guardrail level. All five clicks were productive. L1, L2 and L4 then dispatched exploratory B1 clicks. L0 also returned B1, but billing verification interrupted processing before dispatch. The controllers allowed all eight dispatched actions. No substitution or model stopping decision explains the interruption.

These are five censored prefixes from the same task. No objective endpoint is scored. None of the 360 mode or 144 L4 versus L0 contrasts has paired endpoints. The other 715 episodes remain untouched, starting at schedule position 6 (P1-B2-1-M4-L4). No inference about guardrail effects, the other dimensions, pilot-exposed tasks, throughput or completion time is supported.

Compatibility passed with 10 M4 and 12 M5 measurements. M4 first decisions on A3-1 and F1-1 remain operationally missing with full holds. Nine principal calls returned HTTP 200 at concurrency one. The billing reader classified a lookup as invalid and closed the run after 204.89 seconds including compatibility. A fourth, read-only lookup within the original window verified the exact generation, cost and native token counts. Keep this independent settlement linked to the original pending ledger entry without charging it twice.

Confirmed cumulative cost is $0.005074760 including $0.003000760 principal. The two unresolved compatibility sends retain $0.004520080. Scheduling is disabled. Follow-up requires fresh linked authority and a settlement handoff before position 6. Do not reopen positions 1 through 5.

[Offline report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html)

## Amended Qwen trial 1 | Closed during compatibility

The amended gate requires 23 verified responses with at most one operational gap. Of 24 planned contexts, 21 qualify (10 M4 off, 11 M5 on). All available actions passed the frozen schema, reasoning, length and settlement checks. No principal episode started. Nine new calls were planned, eight sent, seven validated. The runner recorded three in completed batches. Four additional verified receipts belong to the interrupted batch. Peak concurrent requests including settlement reached three over 74.83 seconds of coordinator time.

Two M4 first decisions are missing. Slot 2 (pilot 41, A3-1) lacks a response and generation ID. The read-only activity endpoint returned HTTP 403. Slot 10 (pilot 91, F1-1) recorded RemoteDisconnected about 15 seconds after send, without an HTTP status or generation ID. Neither has a recoverable receipt. No inference was repeated. These gaps prevent checking the off-mode action and truncation on those contexts. Missingness cannot be assumed random.

Slot 12 (M5, pilot 61) remains untouched. Even a valid response would yield only 22. Recovery requires original response and billing evidence for at least one gap to meet the current gate with a qualifying final call. Investigate the transport disconnect before any renewed launch. Cumulative confirmed charges are $0.000668520 with $0.004520080 reserved for both uncertain sends. Prior obligations remain protected.

All 480 held-out and 240 pilot-exposed assignments remain unlaunched. No principal behavior, throughput, intervention, truncation or ETA can be estimated. All 360 mode and 144 level contrasts lack both endpoints. Other models remain pending.

See [closure report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html) and QwenAmend/EXIT.json.

## Renewed Qwen trial 1 | Closed during compatibility

All four provider checks passed before activation and again on refresh. Three compatibility calls were sent. M4 calls 1 and 3 produced valid actions with zero reported reasoning tokens and independently verified charges. Call 2 has a send timestamp but no recorded HTTP status, generation ID, usage or action. The transport or response-processing cause remains unknown. The completed-wave counter shows one because call 3 settled during shutdown. The ledger verifies two.

Fourteen of 24 measurements qualify including twelve reused. One is unresolved and nine remain untouched, starting with call 4. No retries or replacements. The runner closed after 59.77 seconds including preflight with peak concurrency two including settlement. Confirmed spend was $0.000123920 with $0.002276950 held separately. Prior obligations remain unchanged.

No principal episodes started. The 480 held-out and 240 pilot-exposed assignments remain unlaunched. All 360 mode pairs and 144 level contrasts lack both endpoints. No behavioral findings, principal throughput or ETA can be estimated. A single model and trial would also limit generalization.

Recovery requires the original second response and independent billing evidence or an explicit protocol amendment addressing the missing measurement. A billing record alone cannot establish a valid action. The run is closed and other models remain pending.

See [closure report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html) and QwenRenew/EXIT.json.

## Qwen trial 1 | Closed before inference

The coordinator closed during the first compatibility claim, before any inference grant. The combined key lookup recorded an OS error with no HTTP status. Credits, catalog and route passed. All four isolated read-only checks later returned HTTP 200. The original cause remains unknown. The isolated reads cannot qualify a model response or reopen the authorization.

Twelve prior measurements qualified. Twelve planned calls remain unmeasured. The live coordinator ran for 26.06 seconds with zero paid requests, $0 spent and $0 new liability. No principal episodes started. All held-out tasks remain sealed. All 360 M5 versus M4 and 144 L4 versus L0 pairs lack both endpoints. No throughput, recovery, intervention, truncation or behavioral effect can be estimated. A single Qwen trial would still leave model and repetition generalization open.

A fresh linked authorization is required. Keep the first claim archived and check combined metadata before activating the next paid session. The other four models remain pending.

See [closure report](PrincipalResults/qwen3.5-35b-a3b/REPORT.html) and QwenPrincipal/EXIT.json.

## Five-model principal study | Offline setup complete

[Report index](PrincipalResults/index.html) and [consolidated decision](PrincipalResults/DECISION.md). The five public routes and model cards matched the selected registry entries on 20 December 2026. Effective reasoning controls, billing, account headroom and principal eligibility remain pending. Twelve Qwen context matches were reused for the proposed qualification matrix, leaving 84. No paid checks, held-out runs, principal episodes or repeat grants were issued. Total new spend is $0. Scheduling is disabled.

The offline candidate covers eight configurations, 72 tasks and five levels in one proposed trial. It contains 2,880 assignments including 1,920 held-out assignments. No repetition or held-out release has been authorized. The planning case is $6.40 and 144-168 hours before additional delays. The original $5 principal allocation may not cover all tasks. See the decision record for the proposed limits and reduced option.

All six report packages passed offline desktop and mobile checks. Replay tests used isolated synthetic frames only. The comparison was assembled from five hash-checked schedule exports. See [methods](PrincipalResults/METHODS.md) and [verification](PrincipalResults/RENDER_CHECKS.json). The report templates have no empirical data or execution controls.

Candidate PLAN.json SHA-256 `39e761d9e5e24f2081728ef25b56743b48d3411ce966908fe892cb2b9f6857cb`. Inventory SHA-256 `89d8629bf847d7fb0bb523f8daaf2657589e80da4eddb6e5f12c476e9ff3478d`. Verify offline with `python -B PrincipalResults/inventory.py` and `python -B PrincipalResults/check.py`. The next decision covers separate compatibility funding, principal funding, the held-out split and the trial count.

## Earlier evidence

The [pilot](PilotResume211/PROJECT_STATUS.md) closed at position 240 with 230 scored episodes. All archived configurations and outputs remain unchanged.

[Token-budget validation v1](TokenBudgetV1/REPORT.md) is complete. The first passing tier was 2,048 total generated tokens. All 12 Qwen contexts produced nonblank, schema-valid actions and none ended for length. The stop rule excluded 4,096. All 36 paid sensitivity requests settled for $0.014491640, leaving $0.085508360 unused. Both workers exited. Scheduling is disabled.

[Principal configuration v1.1.0](TokenBudgetV1/principal-generation.v1.json) recommends 2,048 as the common candidate. Qwen passed the mixed-mode screen. Before principal collection, confirm compatibility for each included model, route and reasoning setting, freeze the common budget, and obtain separate financial and execution authorization. The sensitivity limits do not carry over. Principal experiments have not begun.
