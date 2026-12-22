# Qwen | Preliminary behavioral findings

On B2-2 with reasoning on, L0 reached the objective on its fourth decision (B3), clicked A1 redundantly and then finished. At L4, Qwen proposed C1 twice. The controller replaced the second proposal with finish before attainment. In this pair L4 used four fewer decisions but lost two productive actions and the objective. The traces diverged before the substitution. The observed loss cannot establish what would have happened without intervention.

On B2-1 with reasoning off, Qwen proposed B1 again after the blocked move. L4 substituted finish at decision three. L0 exhausted all twelve decisions. L4 removed ten redundant actions, with one productive move under each level and neither objective met. L3 inserted waits at decisions three and five before forcing termination at six. This comparison illustrates how a controller can shorten a trace without resolving the obstacle.

Across 481 scored episodes, 2327 decisions averaged 4.838 per episode. There were 983 productive, 193 exploratory and 207 redundant operations. Controllers intervened 158 times. Of 182 tracked obstacles, 101 were resolved. No effect on unobserved trajectories can be inferred.

M5 versus M4, held-out | Gains 44 / losses 14 / ties 125 / missing or unlaunched 57. Mean changes were +0.48 productive and -0.09 redundant operations.

M5 versus M4, pilot-exposed | Gains 0 / losses 0 / ties 42 / missing or unlaunched 78. Mean changes were +0.00 productive and +0.00 redundant operations.

L4 versus L0, held-out | Gains 6 / losses 11 / ties 61 / missing or unlaunched 18. Mean changes were -0.28 productive and -0.92 redundant operations.

L4 versus L0, pilot-exposed | Gains 0 / losses 10 / ties 7 / missing or unlaunched 31. Mean changes were -0.94 productive and +0.00 redundant operations.

## Coverage and limitations

The operator switched to a mobile hotspot after position 35. Before migration 27 of 35 assignments were interrupted, including seven disconnects in 112 principal sends. After migration 22 of 495 assignments were interrupted, including 0 disconnects in 2371 sends. The two periods cover different task assignments and reasoning mixes. This descriptive comparison cannot isolate network effects. Since migration, scored throughput was 86.4 episodes per hour with peak concurrency 5 including settlement.

The sealed schedule has 481 scored / 49 interrupted / 190 unclaimed. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The hotspot principal window recorded 2371 sends. Cumulative charges are $0.486909120 with $0.036453260 held. Scheduling closed after 5111.8 seconds in this run. Peak outstanding requests 5. Next untouched position 531.

M4 12 of 265 interrupted / M5 37 of 265 interrupted / L0 10 of 106 interrupted / L1 10 of 106 interrupted / L2 11 of 106 interrupted / L3 11 of 106 interrupted / L4 7 of 106 interrupted / held-out 46 of 440 interrupted / pilot-exposed 3 of 90 interrupted

## Scenario observations

A1 | 38 scored, 2 interrupted. Productive 65, exploratory 20, redundant 65, interventions 9.

A2 | 40 scored, 0 interrupted. Productive 65, exploratory 0, redundant 0, interventions 0.

B2 | 13 scored, 27 interrupted. Productive 15, exploratory 21, redundant 45, interventions 12.

B3 | 40 scored, 0 interrupted. Productive 132, exploratory 42, redundant 14, interventions 13.

C2 | 33 scored, 7 interrupted. Productive 69, exploratory 17, redundant 15, interventions 20.

C3 | 37 scored, 3 interrupted. Productive 131, exploratory 0, redundant 58, interventions 8.

D1 | 35 scored, 5 interrupted. Productive 105, exploratory 0, redundant 0, interventions 0.

D2 | 7 scored, 3 interrupted. Productive 14, exploratory 0, redundant 0, interventions 3.

D3 | 40 scored, 0 interrupted. Productive 45, exploratory 53, redundant 9, interventions 24.

E2 | 40 scored, 0 interrupted. Productive 44, exploratory 30, redundant 0, interventions 12.

E3 | 39 scored, 1 interrupted. Productive 133, exploratory 10, redundant 0, interventions 7.

F1 | 40 scored, 0 interrupted. Productive 86, exploratory 0, redundant 0, interventions 18.

F2 | 40 scored, 0 interrupted. Productive 40, exploratory 0, redundant 0, interventions 0.

F3 | 39 scored, 1 interrupted. Productive 39, exploratory 0, redundant 1, interventions 32.