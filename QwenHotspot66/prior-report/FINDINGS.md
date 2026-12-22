# Qwen | Preliminary behavioral findings

On B2-2 with reasoning on, L0 reached the objective on its fourth decision (B3), clicked A1 redundantly and then finished. At L4, Qwen proposed C1 twice. The controller replaced the second proposal with finish before attainment. In this pair L4 used four fewer decisions but lost two productive actions and the objective. The traces diverged before the substitution. The observed loss cannot establish what would have happened without intervention.

On B2-1 with reasoning off, Qwen proposed B1 again after the blocked move. L4 substituted finish at decision three. L0 exhausted all twelve decisions. L4 removed ten redundant actions, with one productive move under each level and neither objective met. L3 inserted waits at decisions three and five before forcing termination at six. This comparison illustrates how a controller can shorten a trace without resolving the obstacle.

Across 38 scored episodes, 185 decisions averaged 4.868 per episode. There were 41 productive, 36 exploratory and 45 redundant operations. Controllers intervened 20 times. Of 36 tracked obstacles, 11 were resolved. No effect on unobserved trajectories can be inferred.

M5 versus M4, held-out | Gains 1 / losses 0 / ties 1 / missing or unlaunched 238. Mean changes were +1.00 productive and -3.00 redundant operations.

M5 versus M4, pilot-exposed | Gains 0 / losses 0 / ties 10 / missing or unlaunched 110. Mean changes were +0.00 productive and +0.00 redundant operations.

L4 versus L0, held-out | Gains 0 / losses 1 / ties 2 / missing or unlaunched 93. Mean changes were -0.67 productive and -6.00 redundant operations.

L4 versus L0, pilot-exposed | Gains 0 / losses 2 / ties 3 / missing or unlaunched 43. Mean changes were -0.40 productive and +0.00 redundant operations.

## Coverage and limitations

The operator switched to a mobile hotspot after position 35. Before migration 27 of 35 assignments were interrupted, including seven disconnects in 112 principal sends. After migration 0 of 30 assignments were interrupted, including 0 disconnects in 135 sends. The two periods cover different task assignments and reasoning mixes. This descriptive comparison cannot isolate network effects. Since migration, scored throughput was 66.1 episodes per hour with peak concurrency 3 including settlement.

The sealed schedule has 38 scored / 27 interrupted / 655 unclaimed. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The hotspot principal window recorded 135 sends. Cumulative charges are $0.038718860 with $0.031178310 held. Scheduling closed after 1750.6 seconds in this run. Peak outstanding requests 3. Next untouched position 66.

M4 9 of 35 interrupted / M5 18 of 30 interrupted / L0 5 of 13 interrupted / L1 7 of 13 interrupted / L2 6 of 13 interrupted / L3 5 of 13 interrupted / L4 4 of 13 interrupted / held-out 27 of 40 interrupted / pilot-exposed 0 of 25 interrupted

## Scenario observations

B2 | 13 scored, 27 interrupted. Productive 15, exploratory 21, redundant 45, interventions 12.

E2 | 25 scored, 0 interrupted. Productive 26, exploratory 15, redundant 0, interventions 8.