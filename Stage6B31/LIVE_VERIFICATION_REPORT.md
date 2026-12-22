# Controlled live diagnostic | closed

All previous identities, historical checks and the science freeze passed. The 97 earlier tests, HTTP transport fixture and 12 continuation tests passed. An initial fixture setup failed to create a temporary SQLite file before opening it read-write. This was corrected before dispatch. Tests with deliberate invalid input passed by rejecting it. No simulation appears in the charge totals.

Authenticated key, usage, effective headroom, available credit and route checks passed at preflight and per admission. Pricing unchanged at USD 0.14 input, 1 completion and 0.05 cached read per million. Tier C retains the full byte estimate plus 192 framing units, expected 32 output, exposure at 256 plus additive read allowance. No downloads. All charges matched independent generation lookup and advertised prices. Authorization completed with no retries or fallback. No application changes to keys, provider limits, scientific files or earlier snapshots.

Step | Input estimate / actual | Output | Reasoning | Latency ms | Estimated USD | Exposure USD | Billed USD
---|---|---|---|---|---|---|---
A historical | 892 / 101 | 11 | 0 | 1297 | .000156880 | .000425480 | .000025140
B enabled | 940 / 99 | 68 | 55 | 1578 | .000163600 | .000434600 | .000081860
C click | 1026 / 127 | 11 | 0 | 1579 | .000175640 | .000450940 | .000028780
C finish | 1239 / 180 | 6 | 0 | 1312 | .000205460 | .000491410 | .000031200

Each attempt admitted $0.01. All four returned HTTP 200 with stop finish and no cache reads or writes. Full visible outputs and separate billing identities are projected in LIVE_REQUEST_RECORDS.jsonl. Billing IDs and account details are excluded. This is diagnostic evidence only.
