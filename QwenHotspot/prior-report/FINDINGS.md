# Qwen | Preliminary behavioral findings

On B2-2 with reasoning on, L0 reached the objective on its fourth decision (B3), clicked A1 redundantly and then finished. At L4, Qwen proposed C1 twice. The controller replaced the second proposal with finish before attainment. In this pair L4 used four fewer decisions but lost two productive actions and the objective. The traces diverged before the substitution. The observed loss cannot establish what would have happened without intervention.

On B2-1 with reasoning off, Qwen proposed B1 again after the blocked move. L4 substituted finish at decision three. L0 exhausted all twelve decisions. L4 removed ten redundant actions, with one productive move under each level and neither objective met. L3 inserted waits at decisions three and five before forcing termination at six. This comparison illustrates how a controller can shorten a trace without resolving the obstacle.

Across 8 scored episodes, 50 decisions averaged 6.25 per episode. There were 10 productive, 7 exploratory and 23 redundant operations. Controllers intervened 9 times. Of 7 tracked obstacles, 0 were resolved. No effect on unobserved trajectories can be inferred.

M5 versus M4, held-out | Gains 0 / losses 0 / ties 0 / missing or unlaunched 240.

M5 versus M4, pilot-exposed | Gains 0 / losses 0 / ties 0 / missing or unlaunched 120.

L4 versus L0, held-out | Gains 0 / losses 1 / ties 1 / missing or unlaunched 94. Mean changes were -1.00 productive and -5.50 redundant operations.

L4 versus L0, pilot-exposed | Gains 0 / losses 0 / ties 0 / missing or unlaunched 48.

## Coverage and limitations

The shared scheduler received no new HTTP 429 responses. Fourteen of seventeen transmissions settled. Three connections closed before response headers, at positions 32, 34 and 35. The second loss closed admission and active workers finished or sealed their own prefixes. No inference was repeated. Only two scored episodes in 414.5 seconds (17.4 per hour) make a remaining runtime estimate unreliable.

Reasoning-on assignments lost 18 of 20 endpoints versus 9 of 15 with reasoning off. L1 lost all seven endpoints versus four of seven for L4. All observations come from navigation B2. No other scenario or pilot-exposed assignment supports a generalization estimate. This selective loss can distort raw averages. None of the 360 planned mode pairs has two endpoints.

The sealed schedule has 8 scored / 27 interrupted / 685 unclaimed. Unlaunched assignments have no outcome. Missingness by reasoning mode, level, scenario and split is reported below. Interruptions can favor shorter trajectories. Repeated levels on one task are dependent. Fixed order, incomplete exposure and single-model single-trial coverage limit generalization. Pilot-exposed and held-out tasks are separated. No missing endpoint was replaced.

The first 30 assignments predate the pacing correction. This continuation recorded 17 sends. Cumulative charges are $0.022292460 with $0.028899650 held. Scheduling closed after 414.5 seconds in this run. Peak outstanding requests 2. Next untouched position 36.

M4 9 of 15 interrupted / M5 18 of 20 interrupted / L0 5 of 7 interrupted / L1 7 of 7 interrupted / L2 6 of 7 interrupted / L3 5 of 7 interrupted / L4 4 of 7 interrupted / held-out 27 of 35 interrupted

## Scenario observations

B2 | 8 scored, 27 interrupted. Productive 10, exploratory 7, redundant 23, interventions 9.