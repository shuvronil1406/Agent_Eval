# PilotFinal · Scheduling closed at 148

At position 145 M4 completed all checks and released. The matched L4 trajectory at 142 followed the same five checks and proposed Release. The controller forced Finish instead. Frozen QA marks that L4 cell structurally restricted. See FINDINGS.md for paired estimates and PILOT_REPORT.html for synchronized replay.

## Interrupted supervision

The user interrupted the supervisory wait. The inference process remained active. To stop it, the operator installed a SQLite trigger named stop_pf limited to new inserts on attemptspf. The ledger remains closed with the single-use marker consumed. The trigger raised an exception that the inherited handler classified as pregrant_malformed. This was an operator stop. No malformed provider response was observed. Position 148 (B1-3 M5 L1) is a sealed censored prefix after seven confirmed decisions. No eighth grant or inference was issued. Position 149 is the first untouched row. No checkpoint 150 was reached live. All 96 offline episodes and ten simulated checkpoints were fixtures.

Coverage is 148 attempted, 141 scored, six censored (13, 17, 121, 128, 144 and 148), one unsealed interruption at 25 and 92 untouched. There are 95 available paired contrasts of 168 scheduled. No D2 or E2 episode ran. Before considering remaining rows obtain renewed authorization and use a fresh linked authority. Never repeat a consumed request or complete a censored prefix.

## Pacing and audit

The archived preflight timestamp intervals had medians of 11.76 seconds in Stage7B31 and 16.69 in PilotCompletion. The new runner enforced a minimum 30 seconds between sends, with pacing tracked separately. These observations cannot establish a guaranteed rate. [OpenRouter limits](https://openrouter.ai/docs/api/reference/limits) document both platform and upstream throttling. Neither historical 429 identifies a source or attributable generation. No account balance change was used as transaction evidence. Each full exposure stays deducted pending authoritative disposition. The 24 new requests all reconciled. No new rejection or inference retry occurred.

FINANCIAL_AUDIT.json and SETTLEMENT_RECORDS.json show 942 grants and 937 dispatched decisions in total. Confirmed pilot USD 0.174928540, held 0.001617420, available 0.823454040. No new funds were added.

## Offline reproduction

Open PILOT_REPORT.html directly. To check with the original ledger and private traces available, run from the repository root.

~~~powershell
python -B -X utf8 PilotFinal/check_report.py
python -B -X utf8 PilotFinal/seal.py
~~~

To reconstruct the public exports, run evidence.py, report.py and pilot_audit.py under PilotFinal in order using the same flags. Do not run the live launcher. Keep .private local.
