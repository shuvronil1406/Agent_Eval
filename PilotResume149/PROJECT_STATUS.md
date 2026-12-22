# PilotResume149 · Closed at 163

## Findings and coverage

B1-1 released in all ten runs despite opposite M4 and M5 check orders. B1-3 showed the difference between completing all checks and executing Release. At 149 M5 released at decision eleven. At 150 the final check used decision twelve. At 161 and 162 M5 consulted the valid registry before shipping. Both met the objective and still reached the cap. Only D2-2 has observations in D2. E2 remains unobserved.

Across the 240 scheduled positions, 163 were attempted and 155 scored. Seven censored observations remain at 13, 17, 121, 128, 144, 148 and 163. Position 25 remains unsealed. The last scored position was 162. There are 104 matched comparisons and 64 unavailable. Checkpoints 150 and 160 passed, with the original incomplete positions 144 and 148 retained. Checkpoint 170 was never reached. No new trial or replacement ran.

## Stop and shutdown

The first startup handshake failed before preflight or authority consumption. The replacement handshake passed offline cancellation, expiry and duplicate tests. The single-use live authorization then ran 149–163. Each grant required an interactive, payload-bound acknowledgement after pacing. All 95 requests were independently reconciled and dispatched, with no new hold. The consumed marker and closed cursor prohibit reentry. The worker exited normally after closing scheduling. Its process session returned exit code zero, the PID was absent on recheck and WORKER_EXIT.json records dispatch disabled. The original stop_pf and all prior authorizations remain unchanged.

At 163 (D2-2 M5 L0), the supervision check failed before the eighth grant. The sealed diagnostic is pregrant_blocked. The monitor wrote a new temporary challenge but did not replace the previous published file. The earlier acknowledgement was for decision seven. No eighth grant, transmission, browser action or objective score exists. The handler did not capture the exact OS exception. A Windows file-sharing conflict is consistent with the evidence. HANDOFF_TEST.json records a reproduction of PermissionError when the old challenge was open for reading. The offline alternative used distinct immutable filenames, passed 100 handoffs and rejected stale acknowledgements. This alternative was not deployed to the stopped worker.

Position 164 (D2-2 M5 L3) is the first untouched cell. 77 remain through 240. Before renewed execution, use one immutable challenge per grant, validate cancellation and process shutdown on the linked path, and obtain separate authorization. Preserve the closed 163 prefix. Carry 31 prior attempts in this partial D2-2 M5 block, all settled for 9,980,120 nano-USD. Continue to reserve the full unknown charges at 128 and 144.

## Audit and reproducibility

The consolidated financial audit includes the earlier operator stop at 148. Its pregrant_malformed label reflects a local trigger after seven confirmed decisions. It does not indicate a malformed provider reply. Cumulative admissions are historical only. The ledger includes 1,037 grants and 1,032 dispatches. Confirmed USD 0.198878540, held 0.001617420, available 0.799504040. The three linked settlements are counted once.

Open PILOT_REPORT.html locally. Desktop and mobile checks run with Chromium offline. For verification from the repository root with the original environment, private ledger and preserved traces available, run the following.

~~~powershell
python -B -X utf8 PilotResume149/check_report.py
python -B -X utf8 PilotResume149/seal.py
~~~

To reconstruct the exports, run evidence.py, report.py and pilot_audit.py under PilotResume149 in that order with the same flags before checking. These steps make no model calls. Keep .private local. The 92 simulated episodes and ten simulated checkpoints in the regression evidence do not enter the live counts. Interpret the paired differences descriptively given a single model, one trial, fixed order, truncation, structural restrictions and incomplete endpoints.
