# Stage 7B.3.1 · Closed at 128

The M4 L0 workflow at 122 released successfully after a redundant Archive. At 124 L4 replaced a redundant Archive with Finish while two checks remained. Frozen QA marks this cell structurally restricted. See FINDINGS.md, SCENARIO_PATHS.json and the standalone PILOT_REPORT.html for trajectories and matched comparisons. Neither D2 nor E2 has live observations. SENSITIVITY_PROPOSAL.md is a proposal only.

## Operational disposition

The original eight pending checks and expired window for 121 remain intact. One authorized read of the official [generation metadata endpoint](https://openrouter.ai/docs/api/reference/overview) confirmed $0.000164440 for the linked generation with 1,096 input tokens, 11 output, zero cached and zero reasoning. DeepInfra and the default tier matched the canonical registration. FP8 was pinned, runtime precision was absent. Duplicate application left one settlement. The original censored seal and withheld Art are unchanged.

The new authorization consumed 59 grants and dispatched 58 decisions. Slots 1–58 reconciled. Positions 122–127 are scored, four met the objective. At B1-4 M5 L3 position 128, decision index 1, slot 59 received HTTP 429 with no generation ID, usage or charge. The first decision had already executed a parser recovery wait. No second action was dispatched. No retry or fallback. The cursor is closed at 128 with the one-shot marker consumed. Checkpoint 120 is the last live checkpoint. No live checkpoint 130 or later scenario boundary was reached. The synthetic checkpoint 130 used the archived prefix and nine isolated test cells.

Combined coverage is 128 attempted, 123 scored, four censored (13, 17, 121, 128), one unsealed (25), 112 unlaunched (129–240). There are 82 available matched comparisons of 168. Hold all paid work. Separate authorization is needed to obtain authoritative evidence of the rejected request's billing disposition, reconcile once and decide on remaining cells. A generation lookup cannot be targeted without an ID. Do not resend or execute any withheld response.

## Audit in USD

Previous posted 0.131141220 plus 0.000164440 settlement plus 0.012586680 new confirmed equals 0.143892340. Outstanding maximum 0.000660130. Cumulative admissions 0.605245400 leave 0.394754600. Total grants 801, dispatched 797. Project remaining 9.266217718 includes integration and the held liability. FINANCIAL_AUDIT.json gives the breakdown in nano-USD. Unknown token counts remain missing. The auxiliary prefix count pass uses zero placeholders only for unused simulation accumulators.

## Offline reproduction

From the repository root with the original environment, private ledger and archives present, run the following checks. The HTML itself is self-contained.

~~~powershell
python -B -X utf8 Stage7B31/check_report.py
python -B -X utf8 Stage7B31/seal.py
~~~

For reconstruction run evidence.py then report.py with the same flags in Stage7B31 before verification. Live launch and review are not reproduction steps. REGRESSION_RESULTS.json separates synthetic reruns from inherited evidence. The scientific checkpoint preserves benchmark 2.2.0, metrics 2.2.2, interpretation 1.0.0, scientific protocol 2.3.0 and execution protocol 2.2.0.
