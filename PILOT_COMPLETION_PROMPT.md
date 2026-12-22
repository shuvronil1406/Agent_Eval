# Consolidated authorization — Complete the Agent_Eval V2 pilot

## Decision and scope

When I explicitly submit this prompt for execution, I authorize the minimum operational corrections described below, read-only billing investigation and conditional live execution of the remaining 112 scheduled pilot episodes at positions 129–240. Drafting or saving this document grants no authority. This is one continuing authorization across checkpoints. It does not reopen earlier grants or add funds.

Finish the pilot if it can be done safely. Reuse the existing runner, ledger, replay and reporting. Do not create a new development stage for every recoverable error. Make routine operational decisions autonomously. Keep financial controls in the background. Lead progress updates with what agents did and what guardrails changed. Report at scenario boundaries or when a material blocker needs attention.

## 1. Verify the handoff once

Read Stage7B31/PROJECT_STATUS.md, the financial audit, the frozen protocol and the existing pilot plan. Verify the following hashes and the source and configuration dependencies used by this continuation. Check the active cursor, prior settlements, ledger integrity and relevant seals. Avoid regenerating accepted historical evidence or rerunning unrelated suites at every checkpoint.

| Artifact | SHA-256 |
|---|---|
| Benchmark_V2/BENCHMARK_FREEZE_MANIFEST.json | 18af777301ba4c9b9075a60c20054de3ce6cb0483af8cb4e6c8bbb80e3f8216b |
| Stage7A/PILOT_MANIFEST.json | e0f615a2376df3eac31a011e607614b064d9da77ddf107d2503618b7c89f0951 |
| Stage7B31/INTEGRATION_EXTENSION_MANIFEST.json | bf37d97f2936e9a8b7f4d46ff174e3415acbb0d4f0bedf25661a01d490ffcbfc |

Confirm 128 attempted, 123 scored and five without objective scores. Preserve censored or interrupted positions 13, 17, 25, 121 and 128 with their original classifications and evidence. Verify 801 grants, 797 dispatches and the exactly-once settlement of 121. Position 128 received HTTP 429 on the second decision after an earlier parser recovery wait. There is no generation ID, usage or charge for that rejected request. Never guess an ID, repeat the request, replay a withheld action or replace the cell. The next unlaunched position is 129.

## 2. Revise operational accounting without changing the scientific protocol

For this pilot only, I explicitly supersede the earlier cumulative, non-recycling reservation rule and the blanket stop for an isolated, bounded 429 liability under the conditions below. Keep cumulative admission history for audit. Use the following rule for new admission at each applicable budget scope.

    Available = approved allocation - confirmed charges - outstanding exposure
    Admit only if the new conservative reservation fits in available capacity.

Use exact nano-USD arithmetic. Count each transaction once. After independent settlement, atomically replace the reservation with the full actual charge. Release a rejected request's reservation only after authoritative evidence confirms zero charge. Unknown never means free. Keep settlement append-only and idempotent. If a charge exceeds its reservation, record the full amount and stop. Never recycle attempt counts or reuse a grant.

Verify the starting pilot figures of $0.143892340 confirmed and $0.000660130 outstanding. That leaves $0.855447530 available before any new settlement or charge. The $0.605245400 historical cumulative admission total remains visible for audit. Do not subtract it again. Do not reset the ledger or borrow from other allocations. Keep the original $9.410937168 project ceiling, $1 pilot cap and protected reserve intact.

Inspect the original rejection and authoritative provider evidence through verified non-billable reads only. If a charge or zero charge can be established, append the disposition once. An aggregate balance change alone cannot identify this transaction. If direct confirmation remains unavailable, I authorize carrying the entire $0.000660130 reservation forward as a separately tracked unresolved liability, provided all of the following hold.

- The original evidence confirms an explicit HTTP 429 rejection with no generation ID or evidence of delivery, rather than an ambiguous timeout or interrupted response.
- There is no conflicting evidence of generation, extra usage or a larger charge. Fresh account and key headroom can be established independently.
- The full reservation remains deducted from every applicable scope, and the system can distinguish this historical hold from a new active request.
- The original cell stays censored. The unresolved amount remains visible in the final audit and can be reconciled later without double counting.

If any condition fails, stop before paid dispatch. Do not call the transaction settled merely to clear a scheduling flag.

## 3. Handle routine failures automatically

Use the existing bounded read-only recovery for metadata and billing checks. Respect provider rate limits and Retry-After. Pace requests proactively using observed rate-limit signals. Keep operational delays outside the model's observation and scientific decision count. Do not wait inside a browser task if that would change its frozen timing or state.

For an explicit future 429 rejection, preserve the original response category, exact position, attempt and any rate-limit metadata safely. Never resend inference. If the rejection prevented completion, preserve the prefix and censor that episode. If independently confirmed as unbilled or fully reconciled, cool down, refresh eligibility and continue with the next unlaunched cell. Stop if the rate limit persists after cooldown, a second unresolved rejection would accumulate, or safe recovery is impossible. The unresolved-liability exception above applies only to position 128.

For a transient pre-grant read failure, retry only the non-billable metadata read within the existing bounds. For a successful generation with temporarily pending billing, pause paid scheduling and use the approved generation lookup window. Resume only after independent reconciliation and proof that the original decision context is intact. Never retry ambiguous inference delivery. Preserve failed attempts, charges and partial traces.

Stop on genuine security or integrity failures, invalid credentials, insufficient capacity, unresolved new liabilities, uncertain delivery, route or configuration drift, invalid grants, unsafe recovery, cancellation or exhausted authority. Preserve the cursor and explain the smallest action needed. Natural scientific failures, unfavorable results and empty model actions handled by the frozen runner are not operational stop conditions.

## 4. Test the correction and execute the sealed schedule

Implement the change in a separate PilotCompletion/ directory without editing accepted snapshots. Before spending, test the actual continuation path with network-disabled fixtures. Cover partial position 128, settlement and duplicate settlement, retained liability, later reconciliation, exact budget cutoffs, 429 cooldown, repeated rejection, restart without duplicate inference, grant tampering, ledger races, observer independence and position 241 rejection. Verify identical model-facing messages and scientific decisions for unaffected fixtures. Record focused regression results. Reuse existing checks wherever possible.

After all gates pass, issue a fresh scoped authorization for the exact remaining rows of Stage7A/PILOT_MANIFEST.json. Continue without another approval between safe checkpoints. Bind each row's queue position, task, configuration, level, trial, seed, observation policy, generation settings, route and prompt hashes. Do not reshuffle.

| Positions | Scenario | Episodes |
|---|---|---:|
| 129–130 | B1-4, M5, L4 then L1 | 2 |
| 131–160 | B1-2, B1-3, B1-1 | 30 |
| 161–200 | D2-2, D2-1, D2-4, D2-3 | 40 |
| 201–240 | E2-4, E2-1, E2-2, E2-3 | 40 |

Preserve 12 decisions maximum per episode or the tighter frozen task cap. At most 1,344 additional inference attempts, subject to the original 120-attempt matched-unit limit, prior usage and every tighter limit. Carry the earlier B1-4 attempts and expenses into that unit. Keep $0.002 maximum exposure per request, $0.12 per five-cell configuration block and $0.24 per matched unit. Use one in-flight inference, zero inference retries and no fallback.

Preflight each complete remaining unit, including the two remaining B1-4 cells. Refresh verified metadata and external headroom under the accepted freshness rules. Check the lowest applicable local and external capacity. Persist atomic single-use reservations bound to exact payload bytes before transmission. Keep all credentials, raw account records and private reasoning out of research artifacts. Use only the existing authorized adapter.

## 5. Preserve experimental neutrality

Keep Qwen3.5-35B-A3B, canonical qwen/qwen3.5-35b-a3b-20260224, DeepInfra deepinfra/fp8 default tier, M4 off and M5 on, temperature 0, top_p 1, 256 combined completion tokens, nonstreaming and the 25-second inference timeout. Do not increase the token limit during this pilot. Never substitute a route, model or reasoning condition.

Preserve the original benchmark, tasks, L0–L4, prompts, legal actions, parser, history, evaluator and scoring. Use a fresh browser context and conversation per cell. No coaching, retries for better answers, prompt changes, task modifications or outcome-driven selection. Record the original proposal separately from the controller's decision, substitution, executed action and resulting state. Keep objective outcomes and operational censoring distinct.

At checkpoint 130 preserve both missing endpoints, position 121 M4/L2 and position 128 M5/L3. If the remaining two cells are scored, B1-4 has eight scored episodes with matched M4/M5 endpoints at L0, L1 and L4 only. Never fabricate complete pairs. Recompute coverage from the records.

Persist progress after each decision and episode. Automatically verify seals, ledger, missingness, order, replay and next-unit feasibility at 130 and every ten positions thereafter. Summarize each scenario at 160, 200 and 240. Generate reports from sealed evidence without blocking valid collection for cosmetic issues. Never skip an unaffordable unit to reach a cheaper one.

## 6. Deliver one consolidated research report

Lead with the most informative behavioral comparisons across all six dimensions. Analyze workflow dependencies and rework, missing evidence and information seeking, and recovery from temporary failures. Distinguish legitimate browser retries from inference retries. Revisit productive repetition, cue loss and the spatial generation-limit finding using the original evidence. Do not equate empty truncated responses with inferior reasoning ability or early termination with improved efficiency.

Compare L4 minus L0 within configuration and M5 versus M4 within level only where matched data exist. Report gains and losses, productive and redundant operations, interventions, premature termination, recovery opportunities, missing pairs and denominators. Preserve negative findings. State limitations from one model, one trial, order effects, token limits and censoring. Do not infer model cognition or general superiority.

Deliver a standalone six-dimensional HTML report, sanitized replay, checkpoint evidence, paper-ready findings, scoped authorization and settlement records, separate financial audit, regression evidence, updated project status, reproducible offline commands and a SHA-256 inventory. Reuse existing dashboards. Keep financial reporting to a brief closing line unless a material issue arises.

If every remaining cell is scored, expected coverage is 240 attempted and 235 scored. Verify actual counts. Report the exact last position, remaining liabilities, principal research limitations and recommended next decision. Do not run the sensitivity proposal or select the final cohort.

Disable live scheduling on every exit. Stop at position 240 at the latest. No additional probes, replacements, screening, Stage 7C execution, principal runs, repeated trials, model downloads, key changes, commits, pushes or publication. Await separate authorization.
