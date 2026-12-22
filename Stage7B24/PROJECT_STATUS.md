# C1 pilot | Closed after position 40

Both M4 and M5 proposed Reset at every first expired screen in C1-2 and C1-3. In C1-3 the next proposal separated the two modes at all five levels. M4 proposed another Reset and M5 proposed Gold. Interventions changed subsequent execution. The scored objective did not change between paired conditions.

## Evidence

All 15 new positions ran once. Checkpoints 30 and 40 passed. The cursor is 41 in the closed state and no grant or browser episode was created for position 41. The one-shot marker is consumed. The ledger retains the old closed cursors and both exactly-once settlements. No scheduling is enabled.

Across four variants there are 37 scored episodes, two censored prefixes (13, 17) and one interruption without an original seal (25). The prior disposition remains a separate record referenced by digest. COMBINED_REPLAY.json preserves execution order, including the 43-event prefix. SEALED_REPLAY.json holds the 15 new sealed episodes. FIRST_AFTER_LOSS.json separates released responses from scored endpoints. ANALYSIS.md contains the paper-ready findings and limitations. The HTML report is self-contained. Prior evidence and new observations are labeled by source. All tests are excluded.

## Operational review

Stage 7B.2.3 remains a historical preflight hold. Authenticated isolated checks and the combined preflight succeeded now. Of 588 individual pre-grant metadata reads, 588 validated without retries. The retry branches therefore have synthetic evidence only. The 296 pending post-response lookups and 140 independent confirmations belong to a different policy. No inference was retried. No liability remains. The original cause of either prior incident is unconfirmed.

Per-position grant counts verify 82 requests in C1-4 and 40 in the earlier C1-2 prefix, including 22 C1-4 and 40 C1-2 calls from Stage 7B.2.2. New usage was 48 of 58 authorized attempts in C1-2 and 92 of 120 in C1-3. No unused headroom was transferred. The pilot has 302 requests and 300 dispatched decisions. The two withheld historical actions were never released. FINANCIAL_RECONCILIATION.json contains the detailed audit.

## Recommendation

Review the C1 missing endpoints and parser truncations alongside the action-level evidence. Under separate authorization, proceed to the scheduled A3-1 matched unit at positions 41–50 with M5 first. Preserve the frozen controls and separate structural restrictions from observed failures when later A3 variants are considered. The C1 results do not support changing prompts, controllers or model selection.

## Offline reproduction

Run from the repository root with the installed benchmark environment. The original ledger, local receipts and prior manifests are required for the full integrity check. The HTML needs no provider connection or credentials. The export commands regenerate only public derivatives. The verifier checks their digests. Historical launch gates should not be reused on the later ledger.

~~~powershell
python -B -X utf8 Stage7B24/seal.py
python -B -X utf8 Stage7B24/test_unit.py
python -B -X utf8 Stage7B24/metadata_test.py
python -B -X utf8 Stage7B24/validate.py
python -B -X utf8 Stage7B24/evidence.py
python -B -X utf8 Stage7B24/report.py
python -B -X utf8 Stage7B24/check_report.py
python -B -X utf8 Stage7B24/seal.py
~~~

