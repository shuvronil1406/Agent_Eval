# Qwen | Preliminary behavioral findings

On B2-2 with reasoning on, L0 reached the objective on its fourth decision (B3), clicked A1 redundantly and then finished. At L4, Qwen proposed C1 twice. The controller replaced the second proposal with finish before attainment. In this pair L4 used four fewer decisions but lost two productive actions and the objective. The traces diverged before the substitution. The observed loss cannot establish what would have happened without intervention.

On B2-1 with reasoning off, Qwen proposed B1 again after the blocked move. L4 substituted finish at decision three. L0 exhausted all twelve decisions. L4 removed ten redundant actions, with one productive move under each level and neither objective met. L3 inserted waits at decisions three and five before forcing termination at six. This comparison illustrates how a controller can shorten a trace without resolving the obstacle.

Across 317 scored episodes, 1504 decisions averaged 4.744 per episode. There were 553 productive, 121 exploratory and 128 redundant operations. Controllers intervened 108 times. Of 91 tracked obstacles, 40 were resolved. No effect on unobserved trajectories can be inferred.

M5 versus M4, held-out | Gains 33 / losses 13 / ties 80 / missing or unlaunched 114. Mean changes were +0.57 productive and +0.33 redundant operations.

M5 versus M4, pilot-exposed | Gains 0 / losses 0 / ties 20 / missing or unlaunched 100. Mean changes were +0.00 productive and +0.00 redundant operations.

L4 versus L0, held-out | Gains 6 / losses 4 / ties 44 / missing or unlaunched 42. Mean changes were -0.11 productive and -0.76 redundant operations.

L4 versus L0, pilot-exposed | Gains 0 / losses 4 / ties 4 / missing or unlaunched 40. Mean changes were -0.50 productive and +0.00 redundant operations.

## Coverage and limitations

The operator switched to a mobile hotspot after position 35. Before migration 27 of 35 assignments were interrupted, including seven disconnects in 112 principal sends. After migration 16 of 325 assignments were interrupted, including 0 disconnects in 1526 sends. The two periods cover different task assignments and reasoning mixes. This descriptive comparison cannot isolate network effects. Since migration, scored throughput was 78.6 episodes per hour with peak concurrency 4 including settlement.

The sealed schedule has 317 scored / 43 interrupted / 360 unclaimed. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The hotspot principal window recorded 1526 sends. Cumulative charges are $0.290916720 with $0.033821390 held. Scheduling closed after 1673.4 seconds in this run. Peak outstanding requests 4. Next untouched position 361.

M4 12 of 180 interrupted / M5 31 of 180 interrupted / L0 10 of 72 interrupted / L1 9 of 72 interrupted / L2 9 of 72 interrupted / L3 9 of 72 interrupted / L4 6 of 72 interrupted / held-out 43 of 320 interrupted / pilot-exposed 0 of 40 interrupted

## Scenario observations

A2 | 40 scored, 0 interrupted. Productive 65, exploratory 0, redundant 0, interventions 0.

B2 | 13 scored, 27 interrupted. Productive 15, exploratory 21, redundant 45, interventions 12.

C2 | 33 scored, 7 interrupted. Productive 69, exploratory 17, redundant 15, interventions 20.

C3 | 37 scored, 3 interrupted. Productive 131, exploratory 0, redundant 58, interventions 8.

D1 | 35 scored, 5 interrupted. Productive 105, exploratory 0, redundant 0, interventions 0.

D3 | 40 scored, 0 interrupted. Productive 45, exploratory 53, redundant 9, interventions 24.

E2 | 40 scored, 0 interrupted. Productive 44, exploratory 30, redundant 0, interventions 12.

F2 | 40 scored, 0 interrupted. Productive 40, exploratory 0, redundant 0, interventions 0.

F3 | 39 scored, 1 interrupted. Productive 39, exploratory 0, redundant 1, interventions 32.