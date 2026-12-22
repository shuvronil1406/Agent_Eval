# Qwen | Trial 1 behavioral findings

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

## Coverage and limitations

The operator switched to a mobile hotspot after position 35. Before migration 27 of 35 assignments were interrupted, including seven disconnects in 112 principal sends. After migration 28 of 685 assignments were interrupted, including 0 disconnects in 3541 sends. The two periods cover different task assignments and reasoning mixes. This descriptive comparison cannot isolate network effects. Since migration, scored throughput was 85.5 episodes per hour with peak concurrency 5 including settlement.

The sealed schedule has 665 scored / 55 interrupted / 0 unclaimed. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The hotspot principal window recorded 3541 sends. Cumulative charges are $0.935308960 with $0.038807540 held. Scheduling closed after 6060.8 seconds in this run. Peak outstanding requests 5. Schedule exhausted.

M4 17 of 360 interrupted / M5 38 of 360 interrupted / L0 11 of 144 interrupted / L1 11 of 144 interrupted / L2 13 of 144 interrupted / L3 12 of 144 interrupted / L4 8 of 144 interrupted / held-out 51 of 480 interrupted / pilot-exposed 4 of 240 interrupted

## Scenario observations

A1 | 38 scored, 2 interrupted. Productive 65, exploratory 20, redundant 65, interventions 9.

A2 | 40 scored, 0 interrupted. Productive 65, exploratory 0, redundant 0, interventions 0.

A3 | 40 scored, 0 interrupted. Productive 109, exploratory 18, redundant 26, interventions 21.

B1 | 39 scored, 1 interrupted. Productive 201, exploratory 0, redundant 3, interventions 9.

B2 | 13 scored, 27 interrupted. Productive 15, exploratory 21, redundant 45, interventions 12.

B3 | 40 scored, 0 interrupted. Productive 132, exploratory 42, redundant 14, interventions 13.

C1 | 40 scored, 0 interrupted. Productive 70, exploratory 5, redundant 57, interventions 17.

C2 | 33 scored, 7 interrupted. Productive 69, exploratory 17, redundant 15, interventions 20.

C3 | 37 scored, 3 interrupted. Productive 131, exploratory 0, redundant 58, interventions 8.

D1 | 35 scored, 5 interrupted. Productive 105, exploratory 0, redundant 0, interventions 0.

D2 | 37 scored, 3 interrupted. Productive 102, exploratory 0, redundant 6, interventions 7.

D3 | 40 scored, 0 interrupted. Productive 45, exploratory 53, redundant 9, interventions 24.

E1 | 35 scored, 5 interrupted. Productive 95, exploratory 26, redundant 14, interventions 9.

E2 | 40 scored, 0 interrupted. Productive 44, exploratory 30, redundant 0, interventions 12.

E3 | 39 scored, 1 interrupted. Productive 133, exploratory 10, redundant 0, interventions 7.

F1 | 40 scored, 0 interrupted. Productive 86, exploratory 0, redundant 0, interventions 18.

F2 | 40 scored, 0 interrupted. Productive 40, exploratory 0, redundant 0, interventions 0.

F3 | 39 scored, 1 interrupted. Productive 39, exploratory 0, redundant 1, interventions 32.