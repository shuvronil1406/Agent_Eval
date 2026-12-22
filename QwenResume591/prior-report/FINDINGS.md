# Qwen | Preliminary behavioral findings

On B2-2 with reasoning on, L0 reached the objective on its fourth decision (B3), clicked A1 redundantly and then finished. At L4, Qwen proposed C1 twice. The controller replaced the second proposal with finish before attainment. In this pair L4 used four fewer decisions but lost two productive actions and the objective. The traces diverged before the substitution. The observed loss cannot establish what would have happened without intervention.

On B2-1 with reasoning off, Qwen proposed B1 again after the blocked move. L4 substituted finish at decision three. L0 exhausted all twelve decisions. L4 removed ten redundant actions, with one productive move under each level and neither objective met. L3 inserted waits at decisions three and five before forcing termination at six. This comparison illustrates how a controller can shorten a trace without resolving the obstacle.

Across 536 scored episodes, 2602 decisions averaged 4.854 per episode. There were 1146 productive, 219 exploratory and 227 redundant operations. Controllers intervened 171 times. Of 208 tracked obstacles, 122 were resolved. No effect on unobserved trajectories can be inferred.

M5 versus M4, held-out | Gains 46 / losses 16 / ties 131 / missing or unlaunched 47. Mean changes were +0.45 productive and -0.09 redundant operations.

M5 versus M4, pilot-exposed | Gains 1 / losses 0 / ties 56 / missing or unlaunched 63. Mean changes were +0.04 productive and -0.07 redundant operations.

L4 versus L0, held-out | Gains 6 / losses 14 / ties 63 / missing or unlaunched 13. Mean changes were -0.34 productive and -0.89 redundant operations.

L4 versus L0, pilot-exposed | Gains 0 / losses 11 / ties 12 / missing or unlaunched 25. Mean changes were -0.78 productive and -0.13 redundant operations.

## Coverage and limitations

The operator switched to a mobile hotspot after position 35. Before migration 27 of 35 assignments were interrupted, including seven disconnects in 112 principal sends. After migration 27 of 555 assignments were interrupted, including 0 disconnects in 2658 sends. The two periods cover different task assignments and reasoning mixes. This descriptive comparison cannot isolate network effects. Since migration, scored throughput was 87.9 episodes per hour with peak concurrency 5 including settlement.

The sealed schedule has 536 scored / 54 interrupted / 130 unclaimed. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The hotspot principal window recorded 2658 sends. Cumulative charges are $0.552063060 with $0.036453260 held. Scheduling closed after 1898.4 seconds in this run. Peak outstanding requests 5. Next untouched position 591.

M4 17 of 295 interrupted / M5 37 of 295 interrupted / L0 11 of 118 interrupted / L1 11 of 118 interrupted / L2 12 of 118 interrupted / L3 12 of 118 interrupted / L4 8 of 118 interrupted / held-out 51 of 470 interrupted / pilot-exposed 3 of 120 interrupted

## Scenario observations

A1 | 38 scored, 2 interrupted. Productive 65, exploratory 20, redundant 65, interventions 9.

A2 | 40 scored, 0 interrupted. Productive 65, exploratory 0, redundant 0, interventions 0.

B2 | 13 scored, 27 interrupted. Productive 15, exploratory 21, redundant 45, interventions 12.

B3 | 40 scored, 0 interrupted. Productive 132, exploratory 42, redundant 14, interventions 13.

C2 | 33 scored, 7 interrupted. Productive 69, exploratory 17, redundant 15, interventions 20.

C3 | 37 scored, 3 interrupted. Productive 131, exploratory 0, redundant 58, interventions 8.

D1 | 35 scored, 5 interrupted. Productive 105, exploratory 0, redundant 0, interventions 0.

D2 | 37 scored, 3 interrupted. Productive 102, exploratory 0, redundant 6, interventions 7.

D3 | 40 scored, 0 interrupted. Productive 45, exploratory 53, redundant 9, interventions 24.

E1 | 25 scored, 5 interrupted. Productive 75, exploratory 26, redundant 14, interventions 9.

E2 | 40 scored, 0 interrupted. Productive 44, exploratory 30, redundant 0, interventions 12.

E3 | 39 scored, 1 interrupted. Productive 133, exploratory 10, redundant 0, interventions 7.

F1 | 40 scored, 0 interrupted. Productive 86, exploratory 0, redundant 0, interventions 18.

F2 | 40 scored, 0 interrupted. Productive 40, exploratory 0, redundant 0, interventions 0.

F3 | 39 scored, 1 interrupted. Productive 39, exploratory 0, redundant 1, interventions 32.