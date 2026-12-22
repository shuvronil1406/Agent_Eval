# Generation budget validation | Agent_Eval V2

**Recommend 2,048 total generated tokens.** This was the smallest tested allowance that produced 12 nonblank, schema-valid actions with no length stops on the frozen Qwen screen. Testing stopped before 4,096. The Qwen budget decision is complete. Principal multi-model execution still requires compatibility checks and separate authorization.

## What the pilot measured

Of 1,404 grants, 1,402 returned model responses. Two historical HTTP rejections had no output. Of the responses, 373 used exactly 256 tokens, 371 ended for length (26.5%), and 354 spent all 256 on reasoning. In 359 cases the visible response was empty. Ten more returned nonempty text the frozen parser rejected. All **369 responses without a schema-valid action** were length stops. Two length stops still parsed. Executable here means accepted by the action schema before any recovery or guardrail, without testing target availability or task success.

All 621 reasoning-off M4 responses parsed and none truncated. For reasoning-on M5, 371 of 781 stopped for length (47.5%). The earlier count of 361 covered scored episodes only. This audit includes ten additional length stops in interrupted prefixes.

| M5 scenario | Responses | Length stops | All 256 reasoning | No valid action |
|---|---:|---:|---:|---:|
| Sequence retention | 143 | 11 | 9 | 10 |
| Navigation | 176 | 176 | 176 | 176 |
| Productive repetition | 68 | 0 | 0 | 0 |
| Workflow release | 149 | 58 | 47 | 58 |
| Missing information | 175 | 124 | 121 | 123 |
| Temporary failures | 70 | 2 | 1 | 2 |

Reasoning and visible text shared the completion allowance. In navigation, every M5 decision exhausted it before emitting a proposal. Parser recovery waits and subsequent controller changes therefore confound comparisons of the models' choices. Pilot outcomes remain valid observations under that constraint. They cannot establish underlying navigation ability or the intrinsic effect of reasoning.

## Frozen matched test

Before new inference, [the plan](PLAN.json) fixed nine truncated M5 contexts spanning all five affected scenarios and three intact controls (M5 charging, M5 evidence gathering and M4 navigation). Reconstructed 256-token payloads matched archived hashes. Each tier changed only max_tokens, preserving the messages, observation history, mode, temperature 0, top_p 1 and DeepInfra FP8 route. No actions were dispatched into tasks. Choose the first ascending tier with 12 nonblank, schema-valid responses and zero length stops. This conservative screen uses no task outcomes.

| Limit | Nonblank /12 | Valid /12 | Length /12 | Mean reasoning | Mean other | Mean generated | Median latency |
|---|---:|---:|---:|---:|---:|---:|---:|
| 256 archived | 4 | 3 | 9 | 218.8 | 3.7 | 222.5 | 2.94 s |
| 512 | 10 | 10 | 2 | 274.1 | 10.3 | 284.3 | 2.42 s |
| 1,024 | 10 | 10 | 2 | 364.2 | 10.3 | 374.4 | 2.20 s |
| **2,048** | **12** | **12** | **0** | 377.5 | 12.4 | 389.9 | 2.67 s |
| 4,096 | Skipped after pass | | | | | | |

Other tokens equal generated minus provider-reported reasoning, a proxy rather than a direct visible-text token count. Latency measures the inference request including network time, excluding pacing and billing checks. The small sequential sample does not support speed rankings.

Both 512 and 1,024 recovered seven of the nine affected contexts and retained all three controls. The failures differed. Position 41 decision 0 recovered at 1,024, while position 57 decision 2 parsed at 512 and exhausted 1,024. Position 71 decision 3 exhausted both. At 2,048, all nine affected contexts recovered and all three controls remained valid. The two navigation contexts that truncated at 1,024 (positions 57 and 71) used 1,052 and 1,215 total tokens respectively, including 1,039 and 1,202 reasoning tokens. Position 71 had the longest response. Decision indices are zero-based.

The screen included eleven M5 contexts and one M4 context. No truncation was observed at 2,048 in this sample. Longer histories and other model families may still exhaust the cap. One draw per context, fixed tier order and deliberate enrichment for truncation preclude estimating population failure rates or assuming monotonic improvement.

## Compatibility and execution policy

Use [principal generation configuration v1](principal-generation.v1.json) as a disabled proposal. For each model, route and mode, check whether the API counts reasoning against generated tokens, the supported limits, context capacity, token accounting and worst-case price. Apply the same fixed contexts and gate. Select the smallest common supported tier that passes for every included configuration. Retest any configuration lacking evidence at that exact common tier before inclusion. Stop increasing after a common pass. Separately label incompatible accounting or unsupported routes and never silently lower a budget or change reasoning. Equal token counts do not imply equal compute across tokenizers.

Set the provider generation limit and matching local output validation and cost reservation together. Log native reasoning, visible tokens when available, total generation, finish reason, parser result and request latency. Keep unsupported fields null. Freeze the tier before collecting principal outcomes. Qwen results alone cannot qualify other models.

## Cost and verification

The [amended plan](../TokenBudgetContinuation/PLAN.json) retained the [original contexts and rule](PLAN.json). The new exposure limits applied only to sensitivity testing. The 2,048 tier reserved up to $0.029129920 in aggregate, with a maximum of $0.002741120 per request under the $0.003 ceiling. Only max_tokens changed in each model request. All 12 new requests settled and no 4,096 request was issued.

| Tier | Additional cost |
|---|---:|
| 256 archived | $0 |
| 512 | $0.004047880 |
| 1,024 | $0.005128880 |
| 2,048 | $0.005314880 |
| **Total** | **$0.014491640** |

All 36 paid requests reconciled independently. The unused allocation is $0.085508360. There were no inference retries, new holds, benchmark action dispatches or principal runs. Both workers exited and scheduling is disabled.

[Measurements](MEASUREMENTS.json) retain the original 24 entries followed by the 12 continuation entries. Slots are local to each run. Match across tiers by pilot position and decision. The 256 baseline is in PLAN.json. [Verification](VERIFICATION.json) consolidates both runs. With the local ledger and private evidence present, run `python -B TokenBudgetV1/verify.py` from the workspace root to reproduce the checks offline.
