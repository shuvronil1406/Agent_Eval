# Stage 7B.3 · Closed at 121

The strongest observed intervention cut off progress on a charge meter. See FINDINGS.md and open PILOT_REPORT.html directly for paired replay. Offline Chromium tests passed at 390 and 1280 pixels. The schedule ran once through checkpoint 120, with eight verified new units. Earlier F1-1 integration did not supply a pilot observation. No held-out cells, replacements or later stages ran.

The frozen 240 slots include 117 scored, three censored (13, 17, 121), one unsealed (25) and 119 unlaunched (122–240). The cursor is closed at B1-4 M4 L2 position 121. Six requests were consumed there, five dispatched. The final HTTP 200 response proposed Art. All eight generation reads yielded pending. The read window is exhausted. No inference retry, settlement, replacement or reopening is authorized. Preserve the withheld proposal and original seal. Next decision requires separate authorization to reconcile that exact generation independently, post once and review the interrupted cell before considering any unlaunched position.

## Financial audit

Amounts in FINANCIAL_AUDIT.json are nano-USD unless indicated. Stage 7B.3 consumed 440 grants, with 439 independently confirmed and dispatched. New posted charges were $0.084793260. Combined with 302 earlier grants and 300 earlier dispatches this gives 742 grants and 739 dispatches. The pilot has $0.131141220 confirmed, $0.001191940 outstanding at full exposure and $0.539402660 cumulative admissions, leaving $0.460597340 for admissions. The response claim of $0.000164440 is unconfirmed. No admission credit was recycled. Project headroom after reserving the liability and counting integration once is $9.278437028. FP8 was pinned in requests. Missing optional runtime precision is not a measurement of precision.

## Offline verification

Run from the repository root in the existing environment with the private ledger and original evidence present. The seal check includes original replay. The standalone report requires no ledger.

~~~powershell
python -B -X utf8 Stage7B3/check_report.py
python -B -X utf8 Stage7B3/seal.py
~~~

For deterministic reconstruction use evidence.py then report.py with the same interpreter flags before checking. The original prelaunch validator intentionally rejects a consumed authority. The immutable baseline used benchmark 2.2.0, metrics 2.2.2, interpretation 1.0.0, scientific protocol 2.3.0 and execution protocol 2.2.0. Keep .private local.
