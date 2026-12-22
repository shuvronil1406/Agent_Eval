# Qwen trial 1 | Repetition and controller stopping

Qwen repeatedly proposed B1 after a blocked move in both held-out navigation variants. At L4 the controller changed the third proposal to finish in both variants. At L3 it inserted two waits and then forced finish in each. Neither sequence resolved the obstacle. No model-proposed finish caused these four early stops.

Only B2-1 with reasoning off supplies a complete L4 versus L0 pair. L4 used three decisions versus twelve at L0, with ten fewer redundant actions and one productive move in each. Both ended with the objective unmet. The apparent efficiency gain reflects earlier termination. L0 and L2 on B2-1 reached the decision cap. The L0 prefix on B2-3 is censored, so it cannot support a second paired estimate.

Across the six completed traces, 42 decisions averaged 7 per episode. There were 8 substitutions and 22 redundant actions. No qualifying adaptation change was observed. No scored M5 episode supports a reasoning comparison. Of 144 scheduled L4 versus L0 pairs, one tied with both unmet, none gained or lost and 143 lack endpoints. All 360 mode pairs lack endpoints. Seven exploratory and primary level pairs are observable in total. One scenario, dependent variants, fixed order and selective interruption preclude useful confidence intervals or generalization.

## Operational limits

Thirty held-out assignments were claimed. Six scored and 24 were interrupted. All 15 reasoning-on assignments and 9 of 15 reasoning-off assignments are incomplete. Missing counts from L0 through L4 are 5, 6, 5, 4 and 4 of six each. These imbalances reflect clustered shutdowns and fixed ordering. The data cannot distinguish a reasoning effect from timing or task exposure. Only navigation B2 has observations. All 240 pilot-exposed assignments and 450 held-out assignments are unclaimed.

Positions 21 and 27 received HTTP 429. The first cooldown was observed. Position 26 returned a productive C1 click before shutdown with 396 generated tokens including 382 reasoning tokens. Seven other workers in these two waves sent no request. All ten prefixes are censored. There were no new completed episodes. Peak principal concurrency was one. The first checkpoint was not reached and no completion time is supportable. Position 31 (P1-B2-2-M5-L0) is the first untouched assignment.

Confirmed cumulative charges are $0.016608960 with $0.021304810 reserved. The two rejections retain full exposure. Scheduling is closed.