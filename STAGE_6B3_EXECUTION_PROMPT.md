# Stage 6B.3 — Controlled live model verification and cost calibration

## Authorization

When I explicitly submit this prompt for execution, I authorize implementation, offline verification and up to ten diagnostic inference attempts, including any retry under the conditions below. Storing or reviewing this draft grants no execution authority. This authorization applies to one diagnostic sequence across all restarts. For this sequence only, these terms supersede prior model, route, spending, request-count, retry and dedicated-key restrictions. The goal is one reconciled end-to-end Chromium episode. Stop once the diagnostic sequence ends, even if budget remains.

Proceed automatically once all prerequisites pass. If any mandatory gate fails, stop paid scheduling, preserve evidence, finish safe offline checks and report the specific blocker. Do not ask for routine decisions. Do not create, change or revoke keys, raise provider limits or exceed the ceilings below, download model assets, commit, push, publish, or begin Stage 7, screening, pilot, principal or repeated experiments.

## 1. Verify the baseline first

Verify HEAD, tracked changes, each manifest digest and its listed files. Run the existing historical, scientific, archive and integration verifiers. Repeat the 83 reported regression tests and distinguish expected rejections from failures. Stop on an unexplained mismatch. Use the repository's actual verification commands and record them.

| Identity | Commit or SHA-256 |
|---|---|
| Scientific checkpoint | 2951ebecda47a47916ec9a06650a6ed9455b1752 |
| Scientific freeze | 18af777301ba4c9b9075a60c20054de3ce6cb0483af8cb4e6c8bbb80e3f8216b |
| 6A.1.1 | b486d944d6d061bf0a54cc1bebb06209ff0c0bff9f73994af072e6886bf3408b |
| 6B.1.0 | bdd5653071c08d9a282302315bb7c3412b8849801415879a58c42b1e751f4c41 |
| Blocked 6B.2 | 938bd9db1f012fad2801a74d5453e855a51bfede50ee3781cded49050ebe92c2 |
| 6B.2.1 | 59ac9e551cfa0c3a006e7a7a46d9d1ec3a194784de7c37327068739f005f01d4 |
| 6B.2.2 | 9c749441156a527cbc6322c3f5404018104e5e1bdf4a424c345df3fe4c69d92e |

Create a separate Stage6B3 extension. Preserve all accepted sources, snapshots, evidence, 72 tasks, initialization, subsets, L0–L4, evaluator isolation, observation policy, parser, scoring, metrics and scientific interpretation. Retain all five model entries and eight configurations. Keep model choices in configuration. No mandatory model-specific tokenizer, prompt changes, behavioral corrections or L5.

## 2. Fixed diagnostic configuration

Use Stage6B22/VERIFICATION_PLAN.json and the accepted registry, capability matrix, example payloads and financial policy as the baseline. Preserve their disabled flags. Implement the revised limits only in Stage6B3, using the same project ledger and a single-use grant for each attempt. Reuse existing infrastructure. Do not relax other stages or require a local tokenizer.

- Model `qwen/qwen3.5-35b-a3b`, provider DeepInfra, standard FP8 variant only. Verify the exact OpenRouter route slug, quantization and service tier. No Flex, Priority, alternative provider, model or quantization.
- Temperature 0, top_p 1, maximum 256 combined completion tokens, 25-second timeout. Disable provider fallback, SDK and HTTP retries, redirects and automatic parameter substitution. Only the scheduler may issue the controlled retry in section 5. Require supported parameters.
- M4 requests thinking off. M5 requests thinking on. Use the accepted capability mappings and current official documentation. Do not assume low effort means on or hiding reasoning text means off. Reject unsupported or ambiguous request mappings before dispatch. Effective behavior is a question for calibration.
- Reproduce both approved synthetic example identities before dispatch. Record how those identities relate to the final serialized payload hashes. If an example cannot be reproduced or requires a substantive change, stop. Bind each grant to the exact bytes transmitted.

## 3. Financial limits and containment

| Control | Limit |
|---|---:|
| Original project ceiling | $9.410937168 |
| Integration allocation | $0.50 |
| Stage 6B.3 diagnostic tranche | $0.10 |
| Operational reservation per request | $0.01 |
| Inference attempts including failures, retries and ambiguous deliveries | 10 |
| In-flight requests | 1 |
| Controlled retries across the entire sequence | 1 maximum |
| Provider fallbacks | 0 |

The $0.10 is part of the $0.50 integration allocation and replaces the earlier diagnostic allowance. Never stack authorizations or treat a ceiling as a spending target. Protect the $1.41 reserve, $0.000937168 remainder and all other allocations. Account for prior project spending once. Never reset a ledger or create an independent spending pool.

For preflight, consult current official documentation and use only verified non-billable metadata endpoints. Refresh route availability, rates, account credit, effective budget, key limit, key usage and remaining headroom before dispatch. The existing locally configured OpenRouter key is permitted. A dedicated restricted key is optional. Do not block solely because the provider key limit exceeds the local tranche. Verify authentication, available credit, key headroom and enforceable local controls. Stop if financial exposure remains materially unresolved. Local controls cannot guarantee the final provider invoice. Never request a key in chat. Account for settlement delays and possible overshoot.

Use the accepted operational estimation policy. Allow credible provider-native, optional local or validated generic estimation. Record the estimator, serialized bytes, estimated tokens, framing allowance, completion cap, pricing timestamp and formula for each request. Separate expected cost, conservative exposure, reservation, reported charge and reconciled expenditure. Include applicable fixed, cache, service-tier and reasoning charges. Count reasoning included in completion once. Classify omissions explicitly and justify contingencies from evidence. Do not demand an unconditional external billing guarantee. Block material unresolved exposure, arbitrary assumptions and estimates above the ceilings.

Use the lowest remaining applicable account, key, project, allocation, experiment, model, run and tranche headroom. Enforce both cumulative admitted exposure and actual expenditure including outstanding liabilities. Do not recycle unused reservation headroom to increase the authorized sequence.

## 4. Implement and verify before spending

Complete the production bridge from the model-independent engine through the authoritative project ledger, provider adapter, frozen runner, recorder, dashboard and replay. Check the installation anchor and existing records before initializing production tables. Separate simulations from actual transactions.

Persist the sequence and slot identities across processes and restarts. Atomically reserve before dispatch. Consume a short-lived grant exactly once before network transmission. Bind stage, experiment, run, slot, model configuration, route, reasoning, payload digest, exposure and expiry. Preserve uncertain liability on crash or ambiguous delivery. Never reuse a consumed grant or automatically replay an interrupted attempt.

Only the provider adapter may access authentication material. Keep credentials out of child environments, browser state, prompts, dashboard objects, logs, snapshots, exceptions and exports. Never store private reasoning text. Keep account data and billing identifiers in restricted local evidence, with sanitized public records.

Use simulated HTTP and independent billing fixtures to test the same production path with real network access denied. Cover authorization bypass, tampering, expired and duplicate grants, concurrency, restart, stale prices, wrong route, reasoning downgrade, missing usage, ambiguous delivery, disputed and excess charges, credential echoes, interruption, dashboard independence and replay. Verify a valid key alone cannot authorize dispatch. Before spending, simulate early completion, ten-attempt exhaustion, cumulative exposure cutoff, a permitted retry, rejected second retry, ambiguous delivery and restart with prior attempts. Verify a retry consumes a fresh grant and counts toward both ceilings.

## 5. Execute sequentially only after every prerequisite passes

| Step | Configuration | Action |
|---|---|---|
| A | M4 off | Send the approved synthetic blue-button request. Verify identity, action parsing, native usage and billing. |
| B | M5 on | Repeat the same synthetic observation and generation settings. Change only the approved reasoning control. |
| C | M4 off | Start one fresh F1-1 episode under L0 in Chromium. Use each actual public observation until the runner terminates or a limit or stop condition is reached. |

Complete and reconcile A before B and B before C. With two successful first attempts, up to eight attempts remain for the browser. Every retry reduces the remaining allowance. Never extend frozen episode limits, restart the episode to obtain a better outcome or start another task to use spare budget.

Allow at most one scheduler-controlled retry across the entire sequence, only for a confirmed transient rejection such as HTTP 429 or 503. Require evidence that no generation occurred, final billing is known, and no financial liability remains. A status code alone is insufficient. Honor Retry-After, recheck every gate and bind a fresh attempt ID, grant and reservation to the same payload and logical step. Link it to the original attempt and retain both records. Stop if the retry fails. Never retry a timeout, ambiguous delivery, malformed model action, reasoning mismatch, authentication failure or unresolved charge.

For every attempt, recalculate exposure, verify headroom, reserve, dispatch once and reconcile before admitting another. Compare native counts to estimates. Investigate material discrepancies immediately. A single calibration does not establish a universal bound. Preserve visible assistant output and malformed actions without repair. Apply frozen parsing, guardrail decisions, action execution and objective evaluation.

Record requested and effective model, provider and reasoning separately. Record generation identity, input, completion, total, reasoning and cache tokens, latency, finish state, reserved exposure, reported charge and independent reconciliation evidence. Missing optional counts remain unknown. Parameter acceptance alone does not verify reasoning. If the requested contrast cannot be established, label it unverified. Stop on demonstrated substitution or downgrade.

Use verified non-billable billing records where available. Never infer a free request from a missing charge. Preserve full excess charges, including those on failed attempts. Stop on unresolved required usage or billing, unexpected routing, unsafe estimates, insufficient headroom, exposure overrun, credential exposure, integrity failure, timeout, ambiguous delivery, cancellation or exhausted limits. The single confirmed rejection exception above cannot override a stop condition.

If an integration limit interrupts an active episode, record an integration-budget interruption with unknown objective outcome. Preserve natural terminations, including scientific failures, exactly as the frozen runner classifies them. For other interruptions record the actual reason. Keep all diagnostics outside research datasets. Never infer guardrail effectiveness or reasoning superiority from these probes.

## 6. Dashboard, evidence and completion

Verify the read-only dashboard during Chromium execution. Show actual versus simulated mode, model, provider, reasoning request, task, guardrail, public browser state, actions, interventions, progress, token usage, latency, reservations, confirmed charges, liabilities, remaining attempts and stop reason. Replay without network access or further expenditure. Preserve negative findings and detailed objective outcomes. No accuracy leaderboard or standalone accuracy-improvement chart.

Create a versioned source manifest, updated project status, financial preflight, per-step plan and per-attempt records including any linked retry, native usage log, reconciliation report, reasoning findings, browser diagnostic, dashboard validation, sanitized standalone HTML report, regression evidence and reproducible offline commands. If blocked, preserve accurate empty records and distinguish skipped checks from passed checks.

In the final report show each gate, requests actually sent, per-request estimates versus native measurements, cost and reconciliation, total spend, remaining budgets, unresolved liabilities, scientific integrity, extension digest and Stage 7 readiness. Update the affordability assessment only to the extent supported by real measurements. Do not finalize the principal lineup.

Disable further live scheduling on every exit. Stop and await separate authorization. Do not proceed to Stage 7.
