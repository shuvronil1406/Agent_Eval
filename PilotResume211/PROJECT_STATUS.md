# Agent_Eval V2 trial 1 closed at 240

In the temporary-failure scenario, retries obtained receipts when allowed. Both modes waited when the task required a delay. Repeat blocking sometimes forced termination before a valid retry. See FINDINGS.md for all six scenarios, matched comparisons, evidence and limitations.

All 240 scheduled positions were attempted. There are 230 independently scored episodes. Nine sealed censored prefixes remain at 13, 17, 121, 128, 144, 148, 163, 196 and 210. Position 25 remains an unsealed interruption. No replacement or imputation. There is no remaining pilot position. The terminal cursor 241 confers no authority.

## Execution and shutdown

The predecessor inventory verified against 5c684b5c6cda30c4f909ed8a6662c8bac8485b474f8a30fb6f8370301623a181. CHECKPOINT_210.json is a retrospective review of 201-210 against archived seals, task identities, initial states, objectives, dispatches and charges. Position 210 has four settled decisions and no fifth grant. Live checkpoints 220, 230 and 240 passed. The fresh worker issued 122 challenges including 90 inference requests, settled all 90 and exited. PID 6636 was absent after exit. Scheduling, supervision and dispatch are disabled and authorization is consumed.

## Metadata readiness

At 210 key and catalog initially had network failures. Credits and endpoint validated with HTTP 200. The bounded key recheck recorded an internal adapter exception without an HTTP status. It cannot establish an authentication rejection or identify a specific network cause. The new adapter distinguishes selected transient network OS errors, other OS errors and protocol failures. HTTP rejection, malformed data, TLS failures and unknown exceptions retain separate diagnostics. No raw error text is recorded. Only eligible read-only metadata calls may retry within the original three attempts and sixty seconds. No inference retry.

The 38 metadata tests include simultaneous key and catalog recovery without repeating successful reads, exhausted retries, authentication, invalid responses and grant isolation. The boundary tests cover stale metadata. Offline checks included 100 independent handoffs, 30 simulated episodes, three checkpoints and an input and controller comparison with the prior adapter. READINESS.json records successful non-billable checks for both modes. All 384 endpoint checks in this continuation validated. No prior outage reproduction was necessary.

## Accounting

The final 90 requests added $0.009526840. Across the pilot, 1404 grants and 1399 dispatched decisions reconcile to $0.266073780 confirmed. Holds at 128 and 144 total $0.001617420 pending independent evidence. The historical starting discrepancy remains a separate $0.000000040 reserve. Unused capacity under $1 is $0.732308760. Cumulative reservation maxima of $1.077188900 are historical and do not represent spending. No authority remains to use the unused capacity.

## Reproducing the evidence

Open PILOT_REPORT.html offline. FINDINGS.md contains the narrative and tables. CONTRASTS.json records each pair, PAIRED_SUMMARY.json groups them and OPERATIONS.json separates proposals from actions. FINANCIAL_AUDIT.json covers the full pilot. SETTLEMENT_RECORDS.json contains this continuation. The report passed offline Chromium checks at 390 and 1280 pixels, including filters, synchronized controls, final steps and 168 comparison entries.

Use the repository root with the original local workspace, private evidence, ledger, Python and installed Playwright Chromium. The last two commands verify rendering and integrity. For regeneration use a separate working copy and run the full sequence. These commands require no API calls.

    python -B -X utf8 PilotResume211/retrospective.py
    python -B -X utf8 PilotResume211/evidence.py
    python -B -X utf8 PilotResume211/report.py
    python -B -X utf8 PilotResume211/pilot_audit.py
    python -B -X utf8 PilotResume211/check_report.py
    python -B -X utf8 PilotResume211/seal.py

The SHA-256 manifest covers the public files in this directory except itself. Keep private material local. No additional trials, held-out tasks, sensitivity runs, principal experiments or publication were performed. Recommendations in FINDINGS.md are for future planning only.
