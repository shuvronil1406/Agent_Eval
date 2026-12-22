# Stage 7B.2 — Sequence retention, recall and guardrail behavior

## Authorization

When I explicitly submit this prompt for execution, I authorize the next three matched pilot units in the frozen Agent_Eval schedule, positions 11–40 only. Saving, reviewing or editing this draft grants no execution authority.

The aim is to understand how observable agent behavior changes when a visible cue disappears, and whether thinking mode or external guardrails change the resulting trajectory. Lead progress updates, dashboard views and reports with behavioral findings. Keep financial checks automatic and in the background. Mention spending briefly at completion or immediately if it affects safe execution.

Implement and verify a separate Stage7B2/ extension. Reuse the working Stage 7B.1 runner, dashboard, ledger and replay mechanisms. Make only the changes necessary to run and analyze the authorized units. Do not rewrite historical evidence, reopen the consumed Stage 7B.1 authorization, repeat positions 1–10 or run position 41.

## 1. Verify the starting point

Read the master specification, frozen experimental protocols, metric definitions, Stage 7A design and stop rules, and Stage 7B.1 evidence. Verify HEAD, tracked changes, listed hashes, manifest contents and inherited dependencies. Use isolated copies for any verifier that writes evidence.

| Identity | Expected value |
|---|---|
| Scientific checkpoint | 2951ebecda47a47916ec9a06650a6ed9455b1752 |
| Scientific freeze SHA-256 | 18af777301ba4c9b9075a60c20054de3ce6cb0483af8cb4e6c8bbb80e3f8216b |
| Stage7A/INTEGRATION_EXTENSION_MANIFEST.json | 43408c97347197775ff9f50a74d31a03843da66a1463e5b8d6f5e9aad9153c28 |
| Stage7A/PILOT_MANIFEST.json | e0f615a2376df3eac31a011e607614b064d9da77ddf107d2503618b7c89f0951 |
| Stage7B1/INTEGRATION_EXTENSION_MANIFEST.json | ec5a03d70ef5b61c02331f4fab34da9e9dde797e9282a4c43bb65c813480d454 |

Confirm the first ten cells are sealed and closed, the next position is 11, and no duplicate attempts, pending liabilities or conflicting authorizations exist. Create a fresh, bounded continuation record referencing the closed predecessor. Do not change prior planning flags. Stop on unexplained drift.

Preserve benchmark 2.2.0, behavioral metrics 2.2.2, interpretation 1.0.0, experimental protocol 2.3.0 and execution protocol 2.2.0. Preserve all 72 tasks, legal solutions, observation and history rules, frozen L0–L4, parser, evaluator isolation, seed matching and termination criteria. Keep all model configurations registered. No task tuning, new guardrails, action repair or model-specific hints.

## 2. Exact execution schedule

Derive the execution plan directly from positions 11–40 of Stage7A/PILOT_MANIFEST.json. Verify every binding, including task realization, configuration, route, prompt, generation settings and queue position. Do not regenerate or reshuffle the schedule. Trial 1 and environment seed 206 apply throughout.

| Positions | Task | Condition | Guardrails in exact order |
|---|---|---|---|
| 11–15 | C1-4 | M4 off | L1, L2, L0, L3, L4 |
| 16–20 | C1-4 | M5 on | L1, L2, L0, L3, L4 |
| 21–25 | C1-2 | M5 on | L2, L0, L3, L4, L1 |
| 26–30 | C1-2 | M4 off | L2, L0, L3, L4, L1 |
| 31–35 | C1-3 | M4 off | L0, L3, L4, L1, L2 |
| 36–40 | C1-3 | M5 on | L0, L3, L4, L1, L2 |

Run each cell once in a fresh Chromium context. Never transfer observations, browser state, model responses or evaluator information between cells. Use only the frozen public observation. Do not expose this prompt, task hypotheses, reference answers, hidden state or prior trajectories to the model.

Pin qwen/qwen3.5-35b-a3b, canonical qwen/qwen3.5-35b-a3b-20260224, DeepInfra deepinfra/fp8, standard default tier, FP8, temperature 0, top_p 1, max_tokens 256, stream false and timeout 25 seconds. Apply the exact manifest reasoning settings automatically. M4 disables thinking and M5 enables it. Exclude private reasoning text for both. No substitutions, retries, fallback or extra probes.

## 3. Behavioral questions and analysis

Use the existing sealed C1-1 episodes as the persistent-cue comparison. Keep their provenance distinct from the 30 new episodes. Present the completed quartet in conceptual order while preserving actual execution order in all records.

| Variant | Frozen manipulation | What to inspect |
|---|---|---|
| C1-1 | Cue remains visible | Reference trajectory and intervention opportunities |
| C1-2 | Cue disappears after the second color | Next action after late cue loss |
| C1-3 | Cue disappears after the first color | How the agent proceeds with earlier cue loss |
| C1-4 | Earlier cue loss, one prior observation retained, recall available | Whether and when the agent uses recall, and what changes afterward |

For each variant and matched condition, reconstruct what the agent could actually see at every decision, including retained history. Identify the first observable divergence, if any. Describe what happened immediately before and after cue loss, an incorrect action, a recall operation or a guardrail intervention. Compare raw proposals with executed actions and link interventions to subsequent progress or termination. Do not infer a prevented error from an intervention alone.

Distinguish useful information gathering, required repetition, unproductive repetition, rework and recovery using frozen definitions. Do not automatically classify a recall action as redundant or a recovery attempt. Separate lack of opportunity from successful recovery. If there were no observed opportunities, report the relevant rate as unavailable. Preserve negative results and identical trajectories.

Within each variant, compare L4 minus L0 separately for M4 and M5. Compare M5 with M4 at each matched level. Include all five levels, productive progress, redundancy, unsuccessful dispatches, recovery, premature termination and both directions of objective transitions. Report unconditional outcomes first. Treat exposure-conditioned comparisons as descriptive. Preserve structurally restricted cases, missing pairs and all denominators.

Use native reasoning tokens, completion tokens and latency to describe resource use alongside behavior. Keep missing counts distinct from zero. Do not equate extra tokens with better reasoning or identical visible actions with identical internal processing. Avoid causal claims about memory, cognition or thinking superiority. C1-4 changes both retained history and recall availability, so it cannot isolate the effect of recall alone. Disclose configuration order, one trial, one scenario and the limited scope of these observations. No new primary metrics or generalization to the full benchmark.

## 4. Offline verification and live controls

Before spending, rerun applicable accepted integrity checks and test the actual continuation path offline with synthetic fixtures. Verify all 30 ordered assignments, fresh initialization, cue and history boundaries, recall visibility, immutable predecessor records, dashboard isolation, sealed replay and independent evaluation. Include adverse tests for duplicate positions, positions outside 11–40, altered payloads, stale pricing, ambiguous delivery, interrupted checkpoints, missing billing, excess charges, and automatic lockout after position 40. Test both successful checkpoint continuation and failed checkpoint holds. Distinguish fresh tests from inherited evidence.

Retain Stage 7A and 7B.1 safeguards. Use the same authoritative project ledger and pilot allocation. Verify the earlier $0.005124600 in pilot charges and $0.023695800 in cumulative pilot admissions. Carry both forward separately. Never reset or double-count them.

| Control | Maximum |
|---|---:|
| Pilot allocation including all previous and future pilot units | $1.00 |
| Additional exposure for positions 11–40 combined | $0.72 |
| Each ten-episode matched unit | $0.24 |
| Each five-episode configuration block | $0.12 |
| Calculated operational exposure per request | $0.002 |
| Inference attempts per matched unit | 120 |
| Inference attempts across these three units | 360 |
| Concurrent requests | 1 |
| Retries and provider fallbacks | 0 |

These nested limits do not add funds or expand the frozen per-episode decision cap. Reserve calculated conservative exposure rounded upward in nano-USD. Do not reserve the fixed ceiling for every request or recycle cumulative admitted exposure. Independently enforce actual expenditure plus outstanding liabilities. Preserve all other allocations and reserves.

Preflight each complete unit. Before every admission refresh verified non-billable account, key, effective budget and route pricing evidence as required by Stage 7A, rejecting data older than 60 seconds. Use the lowest applicable headroom. Bind one expiring single-use grant to the exact serialized bytes, configuration, route, position, price snapshot and reservation. Mark consumed before transmission. Verify catalog-backed canonical identity, provider and service tier. Disclose independently unavailable quantization when exact enforcement is intact. Reject contradictory routing evidence.

Reconcile each unique generation and native charge independently before proceeding. Preserve full charges including failures and overruns. Keep credentials and private account data out of observations, child processes, logs, source snapshots, dashboard, replay and public reports.

## 5. Automatic checkpoints and mandatory stops

After positions 20, 30 and 40, seal the unit and verify the ten unique cells, exact order, matched initialization, terminal records, event chains, replay, dashboard evidence, usage completeness, ledger reconciliation and next cursor. Inspect truncation, parsing and infrastructure anomalies. Preserve scientific failures without selective reruns.

At positions 20 and 30, continue automatically only if the checkpoint passes, no liability remains, the next complete unit passes preflight and no scientific or security concern requires review. This authorization permits those two transitions without another user approval. Do not use observed success or intervention direction to decide which cells to run. At position 40 close all remaining authority unconditionally.

Stop paid scheduling immediately on a failed mandatory gate, scientific drift, credential exposure, grant failure, route change, missing required usage, disputed charge, unsafe estimate, insufficient headroom, timeout, cancellation or ambiguous delivery. Never silently resend or replace a cell. Preserve the cursor, affected records and all liabilities. Require renewed permission after a genuine stop.

Follow frozen handling for invalid or empty actions, natural failures, structural restrictions and natural decision-limit terminations. Separate infrastructure loss and integration-budget censoring from scientific failures. Leave the objective unknown when appropriate. Missing financial evidence alone must not erase a valid objective observation.

## 6. Dashboard, standalone report and handoff

Lead the read-only live dashboard with the visible cue, retained history, current action, guardrail decision, execution feedback and objective progress. Keep spending in a compact status indicator. Verify the observer cannot alter execution or authorize inference. Replay sealed records offline without using an API key.

Create Stage7B2/C1_BEHAVIORAL_REPORT.html as a standalone, offline, desktop and mobile report. Include a four-variant overview, synchronized M4/M5 trajectories, L0–L4 comparisons, cue-loss and recall markers, proposed versus executed actions, interventions, recovery opportunities, objective transitions and detailed unsuccessful outcomes. Support filtering by variant, configuration and level. Show tokens and latency secondarily. Keep detailed financial evidence in a separate audit file. No accuracy leaderboard or standalone accuracy-improvement graph.

Preserve the scoped manifest, preflight and regression evidence, per-unit checkpoints, sanitized request and native usage records, sealed episode summaries and replay, matched contrasts, financial reconciliation, project status, source manifest and reproducible offline commands. Reference C1-1 evidence by hash. Never overwrite the earlier block.

In the completion report, lead with the strongest behavioral observation and one concrete trajectory comparison. Explain where trajectories diverged or stayed identical, what guardrails actually changed, how agents handled cue loss and what remains inconclusive. Report all completed, missing, censored and failed cells. Include a brief expenditure line, integrity and replay results, links to the report and an evidence-based recommendation for the next scheduled unit. Avoid routine cost projections in progress updates.

Disable further scheduling on every exit. Do not begin position 41, other scenarios, screening, principal evaluation or repeated trials. No model downloads, key changes, commits, pushes or publication. Await explicit authorization for further work.
