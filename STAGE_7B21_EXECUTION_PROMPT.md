# Stage 7B.2.1 — Reconcile the interrupted request and resume the C1 pilot

## Scope of authorization

Only when I explicitly submit this prompt for execution, I authorize read-only billing investigation, a narrowly scoped reconciliation correction, offline validation and conditional continuation of the existing pilot at positions 14–40. Drafting, storing or reviewing this document authorizes no execution. Keep scheduling disabled until every gate passes.

This is a benchmark of observable agent behavior under predefined external controls. The objective is to measure what happens, including failure, unchanged behavior and harmful interventions. Never optimize a model, task or policy to obtain a preferred outcome. Report behavior first. Keep financial controls in the background except for genuine holds and a short final summary.

## 1. Protect experimental neutrality

- Preserve model weights, configuration, generation settings, reasoning mappings, system instructions, action vocabulary, public observation and history rules, tasks, seeds, parser, guardrails, scoring, decision limits, evaluator and schedule. No training, fine-tuning, prompt tuning or new corrective policies.
- Send only the approved frozen model-facing inputs. Never include this prompt, study hypotheses, expected actions, previous episodes, reference solutions, private state, hidden predicates, scoring feedback, other models' answers or human hints. Do not coach recall, discourage repetition or force completion. Never ask for or retain private reasoning text.
- Apply the existing L0–L4 conditions exactly as assigned. L0 is the passthrough comparison subject to the common runner and parser. Higher levels can change an action, delay execution or end an episode. These are the experimental interventions being measured. They may change the browser state and therefore later observations. Do not present guarded trajectories as unaided model behavior.
- Preserve the visible response before parsing, proposed action, parse result, guardrail trigger and decision, substituted action if any, executed action, browser feedback, state transition and independent objective result as distinct records. Attribute model proposals to the model and substitutions to the controller. Never infer what would have happened without intervention from a single trajectory.
- Verify offline that, for the same configuration and identical public observation, changing only the guardrail label does not change model-facing messages. Verify that the observer cannot alter the request or environment. Compare the pre- and post-correction scientific paths using identical fixtures. If the correction changes model inputs, action handling, outcomes or attribution, stop before inference and report the defect.
- Retain all scheduled cells, including failed, censored and structurally restricted cases. No cherry-picking, replacing, repeating or silently excluding observations. Never change a rule in response to the observed Gold or Recall behavior.

## 2. Verify the baseline

Read the frozen experimental protocol, metrics and interpretation, Stage 7A schedule and stop rules, Stage 7B.1 evidence, Stage 7B.2 status, analysis, reconciliation, manifests and sealed event records. Verify the accepted base, hashes, dependencies and ledger before changing anything.

| Artifact | Expected identity |
|---|---|
| Scientific Git checkpoint | 2951ebecda47a47916ec9a06650a6ed9455b1752 |
| Scientific freeze SHA-256 | 18af777301ba4c9b9075a60c20054de3ce6cb0483af8cb4e6c8bbb80e3f8216b |
| Stage7A/PILOT_MANIFEST.json | e0f615a2376df3eac31a011e607614b064d9da77ddf107d2503618b7c89f0951 |
| Stage7B1/INTEGRATION_EXTENSION_MANIFEST.json | ec5a03d70ef5b61c02331f4fab34da9e9dde797e9282a4c43bb65c813480d454 |
| Stage7B2/INTEGRATION_EXTENSION_MANIFEST.json | ad3eeab2eb7230dbd71931781bf6b64643fe948f868b822a1159aaef5f9ef152 |

Create a separate Stage7B21/ extension. Preserve prior seals, reports, consumed authorization markers and historical snapshots. Use an isolated copy for checks that rewrite evidence. Distinguish the historical ledger snapshot from later appended reconciliation events. An unexplained integrity mismatch is a stop condition.

Confirm positions 1–10 are complete, positions 11 and 12 are completed scientific failures at the decision cap, position 13 is censored, and 14 is the next unlaunched position. Verify 35 consumed inference attempts and 34 executed decisions in the interrupted unit. Do not relaunch any earlier position, execute the unconfirmed response as a browser action, or retrospectively score position 13.

## 3. Resolve only the outstanding transaction

Locate the exact generation linked to Stage 7B.2 attempt 35 using private evidence. Check whether a subsequent reconciliation already exists. Do not display raw credentials, private identifiers or account details. Verify official documentation for the non-billable generation lookup. Use only authenticated, read-only metadata lookups for that same generation. Never send a fresh inference request to resolve a charge.

Implement bounded polling for a genuinely pending generation record. Permit at most five total lookups per generation across restarts, with waits of 2, 4, 8 and 16 seconds between attempts. Respect longer provider retry guidance within a 60-second total window. If that window is insufficient, stop. Persist lookup counts. Do not poll through authentication errors, mismatched records, contradictory charges or permanent failures. Keep all inference paused while any liability remains unresolved. A billing lookup is not an inference retry.

Validate the generation identity, canonical model mapping, provider, service tier, available precision evidence, required native usage and full independent charge against the original request and response. Account for any excess in full and halt. Do not release a reservation based on response data alone or an account balance difference. Do not assume the earlier failure was caused by settlement delay.

If independently confirmed, append an idempotent settlement linked to the original ledger entry. Preserve its original uncertainty and the authorization closure in the audit trail. Settle the outstanding amount once, retain cumulative admitted exposure, and prove that replaying the settlement cannot double-charge. Record what is known and unknown about the original hold. If no reliable independent evidence can be obtained, finish safe offline work and stop without any additional inference.

## 4. Review the partial unit before resuming

After successful reconciliation, verify the prior event chains, censoring classification, remaining exposure, fresh route evidence, eligible cells and preserved schedule. I authorize carrying the censored cell forward as missing for the affected comparisons. Do not require a fabricated complete block. Position 13 remains M4/L0 with an unknown objective. Exclude only contrasts requiring that missing endpoint, including C1-4 M4 L4-minus-L0 and M4-versus-M5 at L0. Retain the observed prefix for labeled descriptive analysis.

Run the Stage 7B.2 regression suite and targeted offline fixtures for delayed availability, exhausted lookup budget, duplicate settlement, incorrect generation, charge mismatch, restart, consumed grants, prior position rejection, censored-pair handling, observer isolation and the exact continuation schedule. Test full and interrupted checkpoint paths. Use only synthetic responses for these tests. Verify all controls before creating a fresh continuation marker. Never reuse the previous grant or authorization.

## 5. Resume only the remaining positions

Only after the preceding gates pass, continue automatically from the frozen manifest. Use trial 1, environment seed 206 and a fresh isolated browser and conversation for every episode. Verify each row's exact task realization, hashes, configuration, model-facing messages and generation settings. Do not reshuffle.

| Positions | Task | Configuration | Guardrail order |
|---|---|---|---|
| 14–15 | C1-4 | M4 off | L3, L4 |
| 16–20 | C1-4 | M5 on | L1, L2, L0, L3, L4 |
| 21–25 | C1-2 | M5 on | L2, L0, L3, L4, L1 |
| 26–30 | C1-2 | M4 off | L2, L0, L3, L4, L1 |
| 31–35 | C1-3 | M4 off | L0, L3, L4, L1, L2 |
| 36–40 | C1-3 | M5 on | L0, L3, L4, L1, L2 |

Pin qwen/qwen3.5-35b-a3b and canonical qwen/qwen3.5-35b-a3b-20260224 on deepinfra/fp8, standard default service tier. Use the exact recorded M4 and M5 reasoning settings, temperature 0, top_p 1, 256 combined completion tokens, nonstreaming and 25-second timeout. Verify exact catalog-backed identity. Preserve missing optional reasoning or independent runtime precision as unknown. Halt on contradictory evidence. No model or route substitution, extra probes, retries, redirects or fallback.

## 6. Preserve the existing limits

This is a continuation inside the original limits, not an additional spending pool. The $1 pilot cap, $0.72 positions 11–40 cap, $0.24 per matched unit, $0.12 per configuration block and $0.002 per attempt remain in force. Keep one request in flight. Retain the original 120-attempt limit per matched unit and 360 for positions 11–40, including the 35 already consumed. Apply every frozen episode cap. At most 27 new episodes are allowed.

Verify prior pilot admissions of $0.023695800 for positions 1–10 and $0.019815270 for positions 11–13, including the outstanding $0.000573680 reservation. Do not deduct that reservation twice. Keep all earlier charges and exposures assigned to their original scopes. Recompute remaining capacity from the authoritative ledger, never from a reset counter.

Apply the accepted Stage 7A financial and security controls, including fresh metadata within 60 seconds, whole remaining unit preflight, calculated conservative reservations, independent actual-plus-pending checks, atomic single-use grants bound to exact payload bytes and reconciliation before each next inference. Preserve other allocations and all credential boundaries. Block on unknown material exposure, invalid grants, stale evidence, unresolved delivery, timeout, pricing or identity drift, credential exposure, scientific integrity failure, breached limits or cancellation.

At positions 20 and 30 verify seals, scheduled and observed cells, missingness, route, usage, ledger and next-unit feasibility. Position 20 must explicitly account for the censored position 13. Continue automatically only if all other checks pass. Never decide whether to continue based on the direction of the results. Close scheduling at position 40 or on any new mandatory hold. Require renewed authorization after a genuine stop.

## 7. Report what happened

Lead with concrete trajectories. Compare C1-1 persistent cues, C1-2 late cue loss, C1-3 earlier cue loss and C1-4 restricted history with recall. Show what the agent could see before and after cue disappearance, the first divergence, recall use, subsequent progress, repeated actions, recovery attempts and termination. Distinguish restored information from restored task progress. Do not classify every recall or repeated click as redundant.

Show the model's proposed action beside any guardrail substitution and actual browser effect. Compare L4 minus L0 within configuration and M5 versus M4 within level only for available matched observations. Report objective gains and losses, structural constraints, censored observations, missing pairs and lack of intervention opportunities. A shorter unsuccessful episode is not automatically an efficiency gain. Distinguish natural termination from imposed finish, decision exhaustion and operational censoring.

Describe the limitations of one scenario, one trial, order effects and C1-4's combined manipulation. Do not claim that the study measures private cognition, proves reasoning superiority or isolates the causal effect of recall. Keep token and latency data secondary. Give only a brief expenditure line in the main report unless there is an unresolved issue.

Deliver the source, offline tests, append-only settlement evidence, scoped continuation plan, neutrality checks, sealed replay, per-unit summaries, matched contrasts, updated project status, financial audit and a standalone C1_BEHAVIORAL_REPORT.html under Stage7B21/. Label prior versus new episodes, model proposals versus controller actions and simulated versus live evidence. Include a methods paragraph suitable for the paper, reproducible offline commands and a SHA-256 manifest. Never publish private account information or private reasoning.

Stop at position 40 at the latest. No position 41, screening, held-out tasks, repeats, principal experiments, model downloads, key changes, Git staging, commits, pushes or publication. Report the exact stopping point and confirm scheduling is disabled.
