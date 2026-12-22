# Stage 7B.2 | Closed on an unresolved charge

M4/L1 and L2 both failed at the cap after using recall. M4/L0 is a censored prefix. There were zero guard changes in 34 executed decisions. The only seven scored pairs are historical. None of the three new units reached a checkpoint.

The prior record remains closed at 11. The new one-shot marker is consumed, unit72 is closed at 14, and the 35th grant is consumed and uncertain. Its response reported a charge, but independent evidence was absent when the billing adapter returned. The available record does not establish why. No further lookup or inference followed the hold. Do not reuse the grant, release the reservation on response evidence alone or repeat position 13. Resolve that generation independently and review the partial-unit hold before requesting renewed authorization for position 14 (C1-4 M4/L3). No live authority remains.

## Offline reproduction from the repository root

Use the installed benchmark Python environment. No provider key is needed. The first command checks the originals against the ledger, freeze and manifests. The test suite creates isolated temporary browser and ledger fixtures. The export commands deterministically regenerate public derivatives from the local sealed originals. The final check detects changes. The HTML itself can be opened by file without Python.

~~~powershell
python -B -X utf8 Stage7B2/seal.py
python -B -X utf8 Stage7B2/test_unit.py
python -B -X utf8 Stage7B2/evidence.py
python -B -X utf8 Stage7B2/report.py
python -B -X utf8 Stage7B2/check_report.py
python -B -X utf8 Stage7B2/seal.py
~~~

The launch-time verifier is historical and expects the pre-continuation ledger. Its signed-off inputs and results are preserved in REGRESSION_RESULTS.json. Only synthetic fixtures passed the 20, 30 and 40 gates. Independent FP8 reporting was unavailable. The exact pinned request and catalog match are preserved. The 35th response has native usage but no independent generation verification. Budget and reconciliation details are in FINANCIAL_RECONCILIATION.json. All model inputs used the frozen public observation. The local dashboard used a separate loopback page receiving detached events with no command endpoint. The public replay omits private receipts. Stage 7B.1 stays separate by hash.
