# Design decisions, dependencies and acceptance gates

Stage 2 stops at specifications. The gates below are future work requiring authorization.

## Decisions and redundancy review

The approved audit found 256 unique V1 episodes, only 160 matching the selected 640-series and no per-step benchmark trajectories. Preserve the GLM runs separately, avoid unverified task equivalence and distinguish charges from episode sums. Every new batch must carry its own raw evidence. [Traceability matrix](TRACEABILITY.csv) connects findings to scenarios, components, events, views and tests.

The Stage 2 extension supersedes the earlier rounded budget and four-model planning count. Full evaluation still means 360 episodes per configuration. Screening, live observation and replay are additional modes or interfaces, never new tasks. Planning prompts omit solutions. Demonstrate supplied plans only as a scripted control. Proposed 5-point loss tolerance awaits owner approval. Early screening must not influence held-out design. Archive duration is a proposed operational default.

Reviewed all 18 mechanisms. A1 assigns by implications while B2 schedules by temporal constraints. A3 measures geometric moves while B3 requires persistent inventory. B1 isolates step depth while F1 isolates adjacency. C1 buffer matching is the objective itself, unlike universal click-order scoring. C2 retrieves unchanged data while C3 integrates evolving deltas. D2 tests evidence sufficiency while D3 tests conflicting authority. D1 is static distraction, E1 is a real outage. E2 failures consume attempts while F1 pulses commit progress and F2 polling never does. F3 varies evidence after success. Shared controls and occasional identical shortest traces are intentional. Some variants have equivalent optimal policies, especially F2 and F3. Test whether adverse behaviors actually occur and report zero exposure rather than forcing it. Distinct text signatures alone cannot establish discriminant validity.

## Accelerated combined 3–4 proposal

1. **Contract and vertical slice.** Pin manifest, define frozen imports and public projection, then implement F1-2 once in a shared Chromium shell. Demonstrate consecutive versus spaced pulses through all five levels, scripted keyless execution, independent scoring, recorded events and snapshots, an offline HTML inspection page, live read-only stream and recorded replay. Gate on repeatable reset, correct early finish and full reconstruction without transport.
2. **Reusable infrastructure.** After event and state contracts stabilize, develop shared UI primitives and private evaluator fixtures alongside mock transport, reservation ledger, checkpointing and archive. Report and dashboard work can proceed independently against the same sealed fixtures. Test malformed output, unsupported commands, index 4/5, rejected actions, retry races, missing usage and interrupted recovery before scale.
3. **Six batches.** Finish F, then B, C, A, E, D. Count the slice once. Each batch ends at 12 instances. Reuse boards, grids, tabs, meters, event triggers, evidence records and transaction controls. Require two positive paths, negative path, early finish, deterministic reset, observation leakage review and all-level replay per instance. Preserve screenshots, exact state receipts and trigger checks. Fail closed on spec deviations.
4. **Integration gate.** Exercise all 72 in real Chromium using scripts. Rebuild indexes and standalone reports from raw logs. Complete dashboard, replay and exports before optional visual polish. Run unattended offline regression on every batch. Stage 5 remains an independent QA and freeze gate. Stages 6–8 need distinct approvals and Stage 9 uses verified records only.

## Future QA matrix

| Area | Acceptance evidence |
|---|---|
| Benchmark | Independent reachability and minimum-action checks for all 72, alternate paths, invalid paths, explicit timers and 360 task-level guard cells. Investigate any disagreement with predictions. |
| Isolation | Same seed gives identical observations across runs and levels before divergence. Fresh storage and no cross-run state. Inspect DOM, scripts, network, accessibility, prompts, public history, guard inputs and screenshots for hidden material. Check normalized label uniqueness and absence of dashboard access. |
| Scoring | Mutations require receipts. No failed-click credit. Completion, finish, timeout, reversal and interrupted status independently tested. Verify hidden cues and triggers against [matrix](TASK_VALIDATION_MATRIX.csv). |
| Guards | Rehash frozen tree, compare direct versus integrated guard outcomes with malformed, illegal, repeated, alternating, retry, spaced and threshold actions. No adapter policy. |
| Ledger and storage | Mock zero, priced, uncertain, duplicate and delayed usage, concurrent reservations, retry limits, lost responses, credit below key cap and reverse. Crash at each boundary. No duplicate charge, record replacement or unauthorized resume. Restore archive on clean machine. |
| Reports | Reconcile per-request and episode totals and exports. Exercise unknown reasoning, partial runs, conflicting cohorts and new configuration IDs offline. Test responsive filters, negative outcomes, escaping and absence of prohibited charts. |
| Observer | Compare identical scripted runs with observer connected, absent, slow and reconnecting. Require equal prompts, states, actions, guard decisions and scores. Time rendering independently. Verify authenticated control, safe drain, no keys and no mutation from viewer. |
| Replay | Compare frame hashes and events forward, backward and after restart. Detect missing frames. Demonstrations and replay work with no key and transport disabled. Prove no duplicate data enters principal views. |

No runtime dependencies were installed or exercised for Stage 2. The earlier lack of pytest matters for later test setup. No engineering blocker to starting the slice after approval.
