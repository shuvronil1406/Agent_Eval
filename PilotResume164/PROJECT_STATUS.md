# Pilot paused after 196

On D2-4 all five M4 runs checked both unavailable sources and deferred. One M5 run deferred. See FINDINGS.md for matched outcomes and limitations. Temporary failures remain untested.

196 of 240 attempted, 187 scored, eight sealed censored prefixes (13, 17, 121, 128, 144, 148, 163, 196) and one unsealed interruption (25). Checkpoints 170, 180 and 190 passed. Preserve 191-196 for checkpoint 200. Next untouched is 197. No restart under this authorization.

After the first Registry action at 196, supervision did not acknowledge challenge 243. The supervisor reported no new request within 360 seconds. File timestamps show about 3225 seconds between publications 242 and 243. The reason for the gap is unknown. INTERRUPTION.json records the pregrant block at zero-based decision 1. No second grant, inference, dispatch or endpoint. STATUS.json records TargetClosedError at exit. Scheduling and supervision disabled. Worker 29964 exited and process absence verified. All 207 new requests settled and dispatched. No new holds.

## Financial reconciliation

1244 cumulative grants and 1239 dispatches. Prior audit and episode ledger show $0.198878500. The supplied starting figure used in CARRY.json and FINANCIAL_RECONCILIATION.json was $0.198878540. The initial checks did not catch this difference. FINANCIAL_AUDIT.json separates the extra $0.000000040 as a conservative authorization reserve. New charges of $0.050118900 bring confirmed spending to $0.248997400. Holds at 128 and 144 remain $0.001617420 combined. Ledger capacity is $0.749385180 under $1, limited to $0.749385140 by the supplied ceiling. Historical admission maxima are not charges.

## Offline reproduction

From the workspace root with the original local evidence, private records and installed Python and Playwright Chromium, run the following in order. Use a working copy for regeneration. The last two commands alone check rendering and integrity. No live runner is needed.

    python -B -X utf8 PilotResume164/evidence.py
    python -B -X utf8 PilotResume164/report.py
    python -B -X utf8 PilotResume164/pilot_audit.py
    python -B -X utf8 PilotResume164/check_report.py
    python -B -X utf8 PilotResume164/seal.py

PILOT_REPORT.html opens offline. CONTRASTS.json lists individual pairs. SETTLEMENT_RECORDS.json and FINANCIAL_AUDIT.json document reconciliation. INTEGRATION_EXTENSION_MANIFEST.json inventories public files. Keep private state local. Resolve supervision continuity and reconcile the starting figure before any separately authorized continuation.
