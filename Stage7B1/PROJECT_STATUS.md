# Stage 7B.1 | completed and closed

Positions 1–10 only. The unit71 cursor is 11 with state closed. No authorization for position 11. The original unit marker is consumed. No additional probes or replacements. No screening, held-out, principal or repeated data collection. No API key changes or Git publication.

All ten C1-1 trials ended with model_finish and the objective met. Each model clicked Gold, Red, Blue, then finished. Each episode had three productive operations, no intervention, no redundancy and no recovery attempt. No obstacle was exposed. Recovery rate is unavailable. No objective transitions in either direction. No inference about effectiveness follows from this lack of intervention opportunity.

All 40 actions parsed, with no empty, refused or truncated response. Generation and response usage agreed for all 40 reasoning counts. The M5 requests incurred 2,925 reasoning tokens in 3,160 completion tokens. M4 returned zero in 195 completion tokens. M5 cost 3.734 times M4 for identical executed trajectories. M5 ran first and every episode used the same persistent-cue task. Runtime precision was unavailable in independent generation records despite enforced FP8. The first matched unit is descriptive only.

Recommendation: review and authorize only the next matched unit if fresh gates pass. Typical projections fit. Long histories exceed cumulative admissions even if billed cash fits. Keep the existing pilot design and safeguards. Recheck admission after each unit. No automatic continuation.

## Verification and replay

The pre-dispatch run used python -B Stage7A/verify.py and python -B Stage6B31/test631.py from the project root, followed by python -B Stage7B1/verify.py. The first new test run incorrectly checked a private seed in the public projection. The corrected assertion reads the original sealed event. All 35 distinct tests passed before paid requests. Expected adversarial holds were successful assertions. The separate offline report check was corrected to read the original heading text instead of its CSS capitalization. Both viewport checks passed. None of those display or fixture checks changed live outcomes.

Use the following from the repository root for offline reproduction. No provider requests. The first command requires the local ignored event and receipt files and the same historical ledger. The standalone report opens independently.

    python -B -X utf8 Stage7B1/evidence.py
    python -B Stage7B1/analysis_block.py
    python -B Stage7B1/report.py
    python -B Stage7B1/check_report.py
    python -B Stage7B1/seal.py

Run python -B Stage7B1/test_unit.py for the isolated synthetic suite. The pre-launch verifier expects exactly four historical Stage 6 requests across the whole ledger. Its immutable financial snapshot is preserved. After real pilot collection use seal.py and evidence.py instead, which check earlier files and separately account for the new pilot rows. Do not reset the ledger. Application grant state, raw generation IDs and private evaluator receipts stay outside public artifacts. Original live dashboard processes ended after each cell. Use PILOT_BLOCK_REPORT.html for offline interactive comparison.
