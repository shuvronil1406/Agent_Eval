# C1 pilot | Entry held before position 26

M5 proposed Reset at all five levels on the first screen after late cue loss. The controller allowed all five proposals. Both retained frames still showed Gold Red Blue. The four scored episodes missed the objective. Position 25 contributes to the first-response count but has no objective score. C1-2 M4 and both C1-3 modes remain unobserved.

## Scope and status

The required account.key_checked confirmation was missing at the initial metadata preflight. No launch marker was created. No scheduler table, grant, inference, browser action, new liability or new live episode followed. The old cursor remains closed at 25. The next unlaunched position is 26. There was no further metadata probe or automatic retry. This is a mandatory hold. The adapter does not establish whether a transport problem, authentication rejection or parsing failure caused that missing confirmation. Do not infer an invalid key or change credentials on this evidence.

The original 62 Stage 7B.2.2 attempts comprised 22 C1-4 and 40 C1-2 requests. Across positions 11–25 the ledger contains 82 C1-4 and 40 C1-2 grants. Historical totals match the authorization. The proposed continuation enforces at most 58 additional C1-2 grants and 120 C1-3 grants without moving capacity. Both old settlements remain single entries. The pilot has 162 total requests including the first 40. All prior liabilities have cleared.

Checkpoint 20 passed previously. Live checkpoints 30 and 40 were not reached. Synthetic tests crossed both. The new-stage JSONL files and SEALED_REPLAY.json intentionally have zero records. COMBINED_REPLAY.json preserves 24 historical sealed traces and the explicitly unsealed prefix. ENDPOINT coverage is 22 scored, two censored, one interrupted and 15 unlaunched out of 40. FIRST_AFTER_LOSS.json includes observed responses and missing slots. ANALYSIS.md contains the descriptive findings and limitations.

## Recommendation

Under separate authorization, investigate the required key metadata check with a sanitized status category before reconsidering 26–40. Preserve the missing objective at 25. Complete the C1 evidence review before the next scheduled scenario A3, beginning with A3-1 at position 41. No A3 cell was authorized or executed.

## Offline reproduction

Run from the repository root with the existing environment and original local ledger and receipts. The standalone HTML needs neither a provider account nor Python. These commands perform no inference. The export scripts regenerate only local derivatives. The private archive is excluded from the public report.

~~~powershell
python -B -X utf8 Stage7B23/seal.py
python -B -X utf8 Stage7B23/test_unit.py
python -B -X utf8 Stage7B23/validate.py
python -B -X utf8 Stage7B23/evidence.py
python -B -X utf8 Stage7B23/report.py
python -B -X utf8 Stage7B23/check_report.py
python -B -X utf8 Stage7B23/seal.py
~~~
