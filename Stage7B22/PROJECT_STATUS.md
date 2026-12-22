# C1 pilot | Closed at position 25

M5 chose reset on the first expired screen in all five late-loss episodes. Both retained frames showed the signal. Four missed the objective and one ended without a score. ANALYSIS.md contains the paper-ready findings and limitations. UNIT_SUMMARIES.json distinguishes 22 scored episodes, two censored prefixes, one unsealed interruption and 15 unlaunched positions. The report separates model and controller behavior. Synthetic tests are excluded.

## Investigation

OpenRouter documents the [generation metadata GET](https://openrouter.ai/docs/api/api-reference/generations/get-generation) and [temporary 404 results after inference](https://openrouter.ai/blog/tutorials/choose-best-ai-model/). The historical cause of the missing third reply is unknown. The three previous lookups and their timestamps remain unchanged. One separate review read independently verified attempt 60. The dated revision, provider, tier, native token counts and charge agreed. Independent precision was unavailable. The old uncertain grant remains immutable. A single linked settlement was inserted twice idempotently, leaving one adjustment. The prior adjustment for attempt 35 was read only. Neither withheld response was dispatched.

The extension recorded sanitized response evidence before reading generation metadata. The ledger persisted lookup starts and outcomes separately, with deadlines and capped backoff. No inference retry occurred. During settlement the synchronous runner produced no new observation or browser dispatch. It compared the world, rendered document, click state, history, observation, decision identity and evaluator liveness before releasing the action once. C1 changes state on actions, not elapsed wall time. The first decision at position 19 had three pending replies and a transport failure before the fifth GET verified the charge. The same decision then executed once. Timing evidence remains in the request records and original events. All 62 new requests reconcile.

Checkpoint 20 passed with the two missing endpoints. No checkpoint was reached at 30 or 40. The live runner stopped on KeyError after the fifth observation at position 25, before any fifth grant or request. No later cell started. The four confirmed decisions were Gold, Red, reset, Gold. The 43-event prefix passes chain and observation checks but has no terminal event, original receipt archive or final seal. PREFIX_25.json records that distinction. No objective was assigned. The generic exception handler retained no field or traceback. Offline serialization of the last observation passed. Synthetic omissions of routes, reasoning or catalog each reproduced KeyError without calling the provider. This does not identify the live cause.

Scheduling is disabled. The one-shot marker is consumed and the cursor is closed at 25. Preserve the interruption without replacement. Before authorizing 26–40, validate metadata completeness with explicit sanitized error codes and test sealing a pre-grant interruption without assigning an objective. Never resume from a guessed browser state. No position beyond 40 is in scope.

## Offline reproduction

Use the repository root, installed Python environment and local receipt store. The standalone HTML needs no provider access or key. The export commands recreate only derivatives in this extension. The inherited launch-time baseline gates expect an earlier ledger snapshot, so use seal.py for current integrity checks.

~~~powershell
python -B -X utf8 Stage7B22/seal.py
python -B -X utf8 Stage7B22/test_unit.py
python -B -X utf8 Stage7B22/validate.py
python -B -X utf8 Stage7B22/diagnose.py
python -B -X utf8 Stage7B22/evidence.py
python -B -X utf8 Stage7B22/report.py
python -B -X utf8 Stage7B22/check_report.py
python -B -X utf8 Stage7B22/seal.py
~~~

The two inherited 11-test suites and the prior parity check were rerun before entry. The new suite ran 23 synthetic cells through lockout. Targeted fixtures tested persistent lookup limits, missing replies, crash holds, identity and amount conflicts, duplicate settlement, changed browser state, double release, observer isolation and label invariance. Immediate and delayed fixture paths had identical scientific trace digests. Only synthetic evidence reached checkpoints 30 and 40.
