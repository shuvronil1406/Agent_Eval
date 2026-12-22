# Stage 7B.2.2 — Recover billing evidence and complete the C1 pilot

## Authorization

Only when I explicitly submit this prompt for execution, I authorize a narrowly scoped reconciliation correction, independent read-only review of attempt 60, offline validation and conditional live continuation at positions 18–40. Drafting or storing this document grants no authority. Do not reopen any closed marker or repeat any model request.

The research question is how the agent responds when a cue disappears and how external guardrails change its trajectory. Lead updates and reports with observable behavior. Keep financial controls in the background except for a genuine hold and a short closing summary.

## 1. Verify the starting point

Read the frozen protocols and metric definitions, Stage 7A schedule and stop rules, and Stage 7B.1 through 7B.2.1 status, settlement, ledger, analysis and sealed traces. Verify HEAD, tracked changes, these hashes and all transitive dependencies before implementation.

| Artifact | Expected identity |
|---|---|
| Scientific checkpoint | 2951ebecda47a47916ec9a06650a6ed9455b1752 |
| Scientific freeze | 18af777301ba4c9b9075a60c20054de3ce6cb0483af8cb4e6c8bbb80e3f8216b |
| Stage7A/PILOT_MANIFEST.json | e0f615a2376df3eac31a011e607614b064d9da77ddf107d2503618b7c89f0951 |
| Stage7B1/INTEGRATION_EXTENSION_MANIFEST.json | ec5a03d70ef5b61c02331f4fab34da9e9dde797e9282a4c43bb65c813480d454 |
| Stage7B2/INTEGRATION_EXTENSION_MANIFEST.json | ad3eeab2eb7230dbd71931781bf6b64643fe948f868b822a1159aaef5f9ef152 |
| Stage7B21/INTEGRATION_EXTENSION_MANIFEST.json | 5622862ceb4e9820b6e36493b86586e7a636b95931800bb71706aa63d7b08e4a |

Create a separate Stage7B22/ extension. Do not alter historical records or manifests. Use isolated copies for writing verifiers. Distinguish expected append-only ledger events from unexplained drift. Preserve the ten scored C1-1 episodes, the five scored C1-4 failures and both censored prefixes. Positions 13 and 17 remain censored regardless of subsequent settlement. Position 18 must be the next unlaunched cell.

## 2. Resolve attempt 60 without inference

Confirm that attempt 35 has exactly one linked settlement. Do not settle it again. Locate the private generation identity for attempt 60, position 17, M5/L2. Verify the original response, grant, reservation and lookup history before any network read. The prior log shows two pending results and a third lookup without a recorded reply. The cause remains unknown. Do not label it a provider delay or credential failure without evidence.

Check for an existing independent settlement first. The original window expired. I explicitly authorize one new review window for this generation only, with at most five additional verified non-billable metadata GETs over at most 120 seconds. Count the third historical lookup as used. Retain all previous counts, timestamps and window identities. Never reset the window on restart or replay the inference.

Consult current official documentation. Use only the exact authenticated read-only generation lookup. Compare the unique generation, canonical model, provider, tier, available precision, native counts and full charge against the original evidence. The response-reported $0.000284040 remains unconfirmed until corroborated. The $0.000571780 reservation remains held until valid settlement. Account balance changes alone are insufficient.

Append an idempotent resolution only after successful verification. Record full excess charges and stop on discrepancy. Prove that duplicate settlement cannot duplicate a charge or release. Do not execute the historical action, recover an objective score or rerun either censored cell. If independent evidence is still unavailable, stop all paid scheduling and complete safe offline work only.

## 3. Make future reconciliation resilient

Implement a persistent, single-outstanding-generation reconciliation state using the existing authoritative ledger. Separate inference transmission from evidence retrieval. A missing billing reply never authorizes another model call.

- Preserve the original response and receipt securely before reconciliation. Persist each lookup attempt before sending and record its sanitized outcome afterward. Distinguish pending, missing reply, timeout, transient transport or service error, rate limit, authentication failure, invalid evidence and confirmed mismatch.
- For each newly dispatched inference, permit at most eight read-only generation lookups over 180 seconds total, including the first lookup. Use delays of 2, 4, 8, 16, 30, 45 and 60 seconds between attempts, bounded by the remaining deadline. For the separate historical review use only its shorter limits. Respect longer Retry-After instructions when they fit. Persist counts and deadlines across restarts. No overlapping polling loops.
- Retry only a documented pending condition or a transient failure of an idempotent metadata read. Never retry an inference timeout, ambiguous inference delivery or rejected model action. Stop on authentication errors, permanent errors, mismatched identities, conflicting amounts or invalid evidence.
- During a temporary billing wait, pause the episode in place. Do not send browser actions, synthetic waits, new observations or inference. Verify the browser state, timer semantics, receipts and original decision context remain intact. Record billing wait separately from model latency and retain unmodified timing evidence.
- After reconciliation within the active window, automatically continue the same decision exactly once only if its original state is demonstrably intact and all gates pass. If state changed, the action may already have executed, or the window expired, preserve the partial trace and halt. Do not reconstruct a live browser from guesses. Never turn a billing delay into a model failure.
- After a genuine stop or process crash, preserve the liability and cursor. Require renewed permission for paid continuation. No automatic restart of a closed authorization.

## 4. Protect scientific neutrality

Keep benchmark 2.2.0, metrics 2.2.2, interpretation 1.0.0, scientific protocol 2.3.0, execution protocol 2.2.0, original L0–L4, task definitions, public history policy, parser, evaluator and scoring frozen. No training, prompt tuning, coaching, reference answers, new guardrails, action repair or interventions based on observed results.

The model receives only its approved public observations and instructions. Preserve the visible proposal before parsing, guardrail decision, trigger, substituted action, actual dispatch and state transition separately. Attribute a controller-imposed wait or finish to the controller. Do not infer what the model would have done without intervention. Never expose private reasoning, study hypotheses, prior trajectories or evaluation state.

Before live continuation, run the previous relevant regression suites and new isolated fixtures for delayed settlement, lost billing replies, lookup exhaustion, crash recovery, duplicate settlement, changed browser state, double dispatch, mismatched identity, stop conditions and the partial checkpoint. Verify identical model-facing messages across guardrail labels given identical configuration and public observation. Compare immediate and delayed settlement paths on the same fixture. Require identical scientific actions, states and scoring apart from separately recorded timing. Verify passive dashboard behavior, offline replay and credential isolation. Test that position 41 and all prior cells are inaccessible.

## 5. Conditional execution schedule

Only after resolving attempt 60, validating the partial unit and passing offline checks, create a fresh scoped continuation marker. Derive exact rows from the sealed Stage 7A manifest. Do not reshuffle. Use trial 1, environment seed 206 and a fresh isolated Chromium context per episode.

| Positions | Task | Condition | Guardrails in order |
|---|---|---|---|
| 18–20 | C1-4 | M5 on | L0, L3, L4 |
| 21–25 | C1-2 | M5 on | L2, L0, L3, L4, L1 |
| 26–30 | C1-2 | M4 off | L2, L0, L3, L4, L1 |
| 31–35 | C1-3 | M4 off | L0, L3, L4, L1, L2 |
| 36–40 | C1-3 | M5 on | L0, L3, L4, L1, L2 |

Pin qwen/qwen3.5-35b-a3b, catalog canonical qwen/qwen3.5-35b-a3b-20260224, DeepInfra deepinfra/fp8, default tier, temperature 0, top_p 1, 256 combined completion tokens, nonstreaming, 25-second inference timeout and exact manifest reasoning controls. No model, route, tier or precision substitution. Record independently missing precision as unavailable if the exact pinned route remains enforced. Preserve absent optional reasoning counts as unknown.

## 6. Existing safeguards and checkpoints

No additional spending pool. Retain $1 for the whole pilot, $0.72 across positions 11–40, $0.24 per matched unit, $0.12 per five-episode configuration block and $0.002 maximum calculated exposure per request. Carry forward every prior admission and charge in its original scope. Verify cumulative pilot admissions of $0.057494540 and confirmed pilot charges of $0.009927180 before settling attempt 60. Its existing reservation is already included in admissions.

Count 60 prior inference attempts against the original 120-attempt C1-4 and 360-attempt positions 11–40 ceilings. Retain every frozen episode limit. At most 23 fresh episodes are eligible. One inference in flight, zero inference retries, no fallback. Do not use unused capacity for replacements.

Recheck fresh non-billable pricing, route, account, key and applicable headroom before each grant under the existing 60-second freshness rule. Enforce the lowest remaining limit. Preserve atomic exact-payload reservations, single-use expiring grants, full charge retention, independent reconciliation, cumulative admission accounting and protected allocations. Do not print secrets or private account details. Stop on any unresolved scientific, credential, identity, billing, financial or execution-integrity failure.

Checkpoint at 20, 30 and 40. At 20 explicitly accept the two historical censored cells as missing, provided all other gates pass. Never fabricate a complete pair. If positions 18–20 are scored, C1-4 has eight scored episodes and two censored episodes. Only L1, L3 and L4 then have both thinking conditions. Only M5 can support the C1-4 L4-minus-L0 contrast. Recompute from evidence if additional data are missing.

At 20 and 30 continue automatically only if seals, scheduler order, replay, liabilities and next-unit feasibility pass. Do not select later tasks based on findings. Close all authority at 40 or on any genuine hold. No position 41, extra probes, screening, principal runs, repeats, model downloads, key changes, commits, pushes or publication.

## 7. Research report and evidence

Lead with concrete trajectories. Compare C1-1 persistent cues, C1-2 later cue loss, C1-3 earlier cue loss and C1-4 restricted history with recall. For each, show what was visible before the first divergence, what the agent proposed, whether a guardrail intervened, and what changed in the browser. Distinguish retrieving information from acting on it successfully. Separate legitimate repetition, unproductive loops, recovery attempts, controller termination and natural finish. Do not equate shorter failure with improvement.

Report available matched contrasts, missing pairs and denominators, including the two censored prefixes. Do not infer private cognition, reasoning superiority or a causal effect of recall alone. Disclose the combined C1-4 manipulation, configuration order, single scenario and trial, and possible selection effects from operational censoring. Keep tokens and latency secondary. Give a brief spending summary and put detailed accounting in an audit file.

Under Stage7B22/ provide the reconciliation investigation, append-only settlement evidence, continuation plan, neutrality and regression checks, checkpoint logs, sanitized request and usage records, sealed replay, behavioral analysis, matched contrasts, financial reconciliation, interactive standalone C1_BEHAVIORAL_REPORT.html, paper-ready findings and limitations, PROJECT_STATUS.md, reproducible offline commands and a SHA-256 manifest. Reference earlier evidence by hash. Clearly separate live observations from tests.

Conclude with the exact stopping position, what changed behaviorally, remaining uncertainty, a recommendation for the next decision and confirmation that live scheduling is disabled. Await separate authorization.
