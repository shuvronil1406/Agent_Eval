# Pilot paused after 210

Immediate Save retries were appropriate in E2-4. Six episodes recovered and obtained receipts. In two runs L4 replaced the second proposed Save with Finish. In one run L3 forced Finish after substituting two waits. The interrupted run has no score. See FINDINGS.md and the offline PILOT_REPORT.html for the six scenarios.

## Handoff and blocker

210 attempted of 240, 200 scored. Nine sealed censored prefixes at 13, 17, 121, 128, 144, 148, 163, 196 and 210. Position 25 remains unsealed. No replacement or imputation. Checkpoint 200 passed with positions 191-196 carried forward. The scheduled 210 checkpoint did not run because of the stop. Keep 201-210 for a separate checkpoint review. Positions 211-240 remain untouched. First untouched is 211.

After four settled requests at 210 the next metadata batch logged network failures for key and catalog. Credits and endpoint returned HTTP 200. The bounded key recheck ended in the internal adapter exception category with no HTTP status. The sanitized record cannot identify the underlying exception or establish invalid credentials. The pregrant_adapter stop sealed the prefix without a fifth grant, inference or browser action. See ENDPOINT_CHECKS.jsonl, INTERRUPTION.json and STATUS.json. The worker exited, PID 23708 was absent, dispatch and supervision are disabled, and the authorization was consumed. No active request. Do not resume this worker or reopen 210.

Before any separately authorized continuation, diagnose the non-billable metadata failure using sanitized exception categories and verify fresh readiness. Preserve both historical holds. See SUPERVISION_AUDIT.md for the separate investigation at 196.

## Accounting

All 70 new requests settled and dispatched for $0.007549540. Cumulative 1314 grants and 1309 dispatches. Confirmed $0.256546940, held $0.001617420 at 128 and 144, plus the separate $0.000000040 conservative reserve inherited from the discrepancy at 164. Available $0.741835600 under the $1 pilot cap. Cumulative reservation maxima of $1.029185370 are history, not spending. FINANCIAL_AUDIT.json consolidates the pilot. SETTLEMENT_RECORDS.json covers this continuation.

## Offline reproduction

Open PILOT_REPORT.html directly. CONTRASTS.json contains each scheduled comparison and PAIRED_SUMMARY.json contains grouped changes. For regeneration use a working copy of the same workspace with the original local ledger, private records, Python and Playwright Chromium. Run from the repository root. For verification alone use the last two commands. No paid calls are needed.

    python -B -X utf8 PilotResume197/evidence.py
    python -B -X utf8 PilotResume197/report.py
    python -B -X utf8 PilotResume197/pilot_audit.py
    python -B -X utf8 PilotResume197/check_report.py
    python -B -X utf8 PilotResume197/seal.py

The report passed offline Chromium checks at 390 and 1280 pixels, including filters, all 168 comparison entries, synchronized replay and final steps. The inventory covers public files in this folder except itself. Keep private state local. Synthetic checks are separate from live observations.
