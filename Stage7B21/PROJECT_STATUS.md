# Stage 7B.2.1 | Closed at cursor 18

All five scored C1-4 episodes missed the objective. Three ran to the decision limit and two were ended by the controller. Positions 13 and 17 remain operationally censored. Positions 18–40 are unlaunched. No matched unit reached the next checkpoint. The earlier ten C1-1 episodes remain sealed separately.

## Settlement and new hold

The original attempt 35 retains its uncertain row. A single settlement721 entry linked by the private grant key records 51,600 nano-USD independently confirmed. The response and stored generation matched for charge, provider, catalog-backed revision, default tier and native counts. Runtime precision was independently unavailable. The original hold cause is unknown. The old adapter allowed up to four lookups without keeping a count. We conservatively allocated all four, then made one authorized read-only lookup. Reapplying identical evidence in the ledger transaction produced exactly one row. The cumulative reservation was counted once. The earlier censored action was never dispatched.

OpenRouter documents its authenticated [generation lookup](https://openrouter.ai/blog/tutorials/llm-cost-per-customer/) for stored request costs. Only metadata was requested for the historical generation. The current adapter records each lookup before the GET. A pending result permits another read after 2, 4, 8 or 16 seconds, with longer provider instructions respected within 60 seconds. A missing reply stops the loop. No inference retries.

Attempt 60 at position 17 received a successful response, but the independent lookup log contains two pending results and no reply recorded for lookup three. The adapter retained a generic transport or evidence error. The exact cause is undetermined. The response amount of $0.000284040 is unconfirmed. The full reservation of $0.000571780 remains held. No resubmission or additional lookup followed. The marker is consumed and the authority closed. Resolve the liability through separately authorized review before considering position 18 (M5/L0). The original polling window has expired. Do not reset lookup counts or repeat positions 13 or 17.

## Reproduction

Use the repository root and installed benchmark environment. These commands require no provider key. The standalone HTML contains the public observations and can be opened directly. The full integrity check also requires the existing local ledger and private receipt archives. Historical baseline gates expect their original ledger state. The extension checks the old seals and current ledger together.

~~~powershell
python -B -X utf8 Stage7B21/seal.py
python -B -X utf8 Stage7B2/test_unit.py
python -B -X utf8 Stage7B21/test_unit.py
python -B -X utf8 Stage7B21/verify.py
python -B -X utf8 Stage7B21/evidence.py
python -B -X utf8 Stage7B21/report.py
python -B -X utf8 Stage7B21/check_report.py
python -B -X utf8 Stage7B21/seal.py
~~~

The inherited and continuation suites passed 11 tests each. Only synthetic fixtures reached positions 20, 30 and 40 in this extension. A first synthetic checkpoint identified a report index offset and the corrected 27-cell run passed. The neutrality fixture compares frozen observations, request hashes, responses, parse and controller decisions, dispatch, feedback, scoring and terminal outcomes across versions while mutating detached observer records. Label invariance was checked for each remaining variant and both configurations across five levels. No paid records enter these synthetic comparisons. ANALYSIS.md includes the paper methods paragraph. COMBINED_REPLAY.json labels each live source. SEALED_REPLAY.json contains just the four continuation records.
