# Pilot completion · closed at 144

After all five checks at 141 and 142, the controller replaced Release with Finish. At 143 Release succeeded. The comparison is descriptive because L3 and L4 were structurally restricted. See FINDINGS.md and PILOT_REPORT.html for matched comparisons and the full six-dimension schedule.

## Stop and handoff

The live run passed checkpoints 130 and 140. B1-4 retained eight scores, with both modes at L0, L1 and L4 only. The last scored position is 143. At B1-3 M4 L2 position 144, four browser actions preceded a rate rejection on decision five (continuation slot 117). No inference retry, generation ID, usage, charge or fifth browser action. The one-shot authority is consumed. The ledger is closed at 144. No checkpoint 150 or later scenario boundary was reached. Position 145 is next unlaunched. All 96 remaining cells are untouched.

Across the schedule, 144 attempted, 138 scored, five censored (13, 17, 121, 128, 144), one unsealed (25). Of 168 planned contrasts 92 have both endpoints. The next decision is to obtain provider-side transaction evidence for both rejected requests and determine a supported rate before authorizing further work. Neither request has an ID for a targeted [generation lookup](https://openrouter.ai/docs/api/reference/overview). [Provider error guidance](https://openrouter.ai/docs/api/reference/errors-and-debugging) identifies 429 as rate limiting but does not establish the individual charge. Do not infer settlement from balance changes or resend either request.

## Separate audit and methods

FINANCIAL_AUDIT.json retains all historical admission amounts for audit only. Confirmed pilot charges are $0.168766840. Held exposure is $0.000660130 at 128 and $0.000957290 at 144. Available $0.829615740. There were 918 grants and 913 dispatched decisions. The 116 new settlements appear in SETTLEMENT_RECORDS.json alongside one unresolved attempt. The original six B1-4 grants plus the subsequent 59 entered this continuation as 65 spent attempts, $0.013868350 charged or held. No attempt authority was recycled.

The adapter used a 15-second minimum spacing between inference starts, with context checks and fresh metadata before granting. The recorded 60-second cooldown is the effective policy minimum or longer provider delay, not proof of an exact Retry-After value. No paid work followed the rejection. Missing token counts stay unknown. Synthetic validation used 112 fixture episodes, with a separate unchanged-message and decision comparison. No sensitivity study, held-out task or principal experiment ran.

## Reproduce offline

Open PILOT_REPORT.html directly. For verification from the repository root with original evidence and private ledger available, run the following commands. No authorizing flags are required.

~~~powershell
python -B -X utf8 PilotCompletion/check_report.py
python -B -X utf8 PilotCompletion/seal.py
~~~

To rebuild before checking, run evidence.py, report.py and pilot_audit.py in that order under PilotCompletion with the same interpreter flags. Keep .private local. The inherited artifacts are hash-linked in the inventory.
