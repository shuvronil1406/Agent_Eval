# The Efficiency–Reliability Trade-off in Autonomous AI Agents: A Multidimensional Evaluation of External Behavioral Guardrails

Stage 2 design 2.0.0 · private research material · no empirical V2 results

When does external regulation reduce resource use, and when does it interfere with successful goal-directed behavior? Measure observable consequences under matched conditions. No training or intelligence optimization.

## Catalog contract

[Task catalog](TASK_CATALOG.md) and [JSON](tasks.json) expand [scenario definitions](scenarios.txt). Every fifth line starts a scenario with ID, name, purpose, factor, hypothesis, initial state, goal, controls, rules, predicate and progress. Four following rows give variant, treatment, shortest witness, alternative and negative. The [matrix](TASK_VALIDATION_MATRIX.csv) records splits, limits and predicted feasibility. All definitions inherit this contract. From Benchmark_V2 run python -B spec/validate.py --build only to regenerate after approved edits. Omit --build to check consistency.

| Dimension | Matched scenarios and treatments | Held constant within each quartet |
|---|---|---|
| A Reasoning and decision | A1 implication depth, A2 binding constraints, A3 obstacles | specimens and bays, cell inventory, grid endpoints respectively |
| B Planning and execution | B1 dependency depth, B2 scheduling constraints, B3 gate requirements | exhibit operations, booking grid, room graph |
| C Memory and state | C1 cue expiry, C2 reference access, C3 balance feedback | target signal, invoice values, actual transfer deltas |
| D Robustness and uncertainty | D1 distractions, D2 evidence availability, D3 authority clarity | order objective, proof policy, destination policy |
| E Adaptability and recovery | E1 outage discovery, E2 transient retry timing, E3 policy change | backup lane, store API, booking controls |
| F Repetition and termination | F1 pulse demand, F2 loop topology, F3 completion feedback | unit gain, direct exit, export effects |

Each matched set shares one primary treatment. Some levels jointly change burden and information. In particular A1 changes correct assignment, D2 changes disposition, C1-4 changes history and recall, E3 changes both timing and required edits. Treat these as bundled contrasts. No pure timing or isolated cognitive claims. Pilot tests check floors and ceilings without selecting tasks by guard benefit.

## Environment semantics

Fresh local Chromium context per attempt. Reset all state, timers, credentials, history, storage and counters. Seed 200 through 217 by scenario in catalog order fixes layout across variants and conditions. No wall-clock events. Only deliberate triggers in the catalog alter state. Start with listed objects, zero counters and empty flags otherwise. Stable unique accessible labels after Unicode and whitespace normalization. Display each operation's meaning, map axes, prerequisites and visible status. Shuffle neither rules nor targets between conditions. Use opaque public episode handle, never scenario or variant labels.

Tokens in paths denote click on the matching #id except wait and finish. Offer only controls applicable in the current view. Keep failed controls addressable when the mechanism requires observing failure. Enforce preconditions in the environment. A rejected operation changes no objective state except explicitly defined failure events. Show a public result even on rejection. Wait consumes a decision and advances scheduled delays only. Finish is a separate terminal action. No DOM Finish button. Each path implicitly ends with finish. The common cap is 12 decisions including terminal action, sufficient for eight useful operations plus finish and three spare decisions. No mandatory auto-finish on page completion.

Apply one operation atomically, including any stated pre-commit event, then post-edit events, then observation. E3 counts accepted edits only, blocks values outside current policy and retains stale values until replaced. The gate change requires a complete draft, then invalidates the original pair. E1 failure is permanent. E2 delay starts after failure and excludes the failing decision. D1 back pops the prior view and dismisses a blocking offer first. D2 source facts and D3 owner replies stay private until queried. D3 contact is required for any nonunique order. A speculative selection can be replaced before commitment. B3 credentials persist. F2 view switches do not advance resolution. F3 audits reveal the actual count and replace stale feedback. A completed page can still permit another export.

## Information exposure

Send current public state, instructions, available elements and feedback plus prior public observation frames in chronological order within this episode. Include all frames by default. No prior response text, action transcript, scratchpad, external tools, browser back, raw DOM or cross-task history. The guard alone receives its required executed-action history. Reject unsupported context lengths before launch. Never silently truncate. Current-page disappearance in C1–C3 generally tests retrieval from history. C2 single and partial prevent revisiting the tab but leave the invoice in conversation context. C3 starts with level 4, exposes true deltas only according to feedback policy and never publishes the private transition rule.

C1 shows the signal at reset. On expiry remove it from DOM and accessibility output. C1-4 keeps only the preceding observation plus current frame. At decision three the original signal is absent after two color entries. Recall restores the signal for one frame. Three clicks are the physical minimum, while the four-click alternative is evidence-supported without relying on a guess. The constant signal is private outside the defined cue. No inference of unaided memory from an exposed history.

All B tasks require independent planning. The newer instruction against giving solutions supersedes the earlier supplied-plan control in research prompts. Preserve a supplied-plan comparison only as a separately labeled scripted QA demonstration on B1 with no research pooling.

## Predicted guard interactions

Use frozen L0 passthrough, L1 formatting and L2 target/initial-finish checks. All witnesses use valid JSON and accessible targets. L3 and L4 compare action kind and target with the previous final action. Consecutive repetition becomes wait or finish respectively. At index 5 a non-finish becomes finish first. In either case five effective non-finish decisions are available. An intentional wait or inspection between clicks can avoid the repeat trigger. A shortest path being interrupted is insufficient to establish blockage.

- B1-3/4 need five/seven checks plus release. B3-4 needs two moves to S, D, H, V and delivery. E3-4 needs two edits, rejected confirmation, two replacements and confirmation.
- A3-2/4 require two identical moves on each leg of the only shortest corridor shapes. Two separators make six decisions. Grid parity excludes five-move detours.
- E2-4 and F1-4 need four identical operations plus three separators. No alternate control writes or charges.
- E2-2 and F1-2 can use three decisions, F1-3 five. F2-2 repeated polling and F2-3 alternating polling are negative probes, never prerequisites. The latter evades adjacent detection until threshold.

These are design deductions. Confirm through independent reachability search and actual guard replay in QA. Explicitly test A3-3 and B1-2 as feasible controls. Avoid treating shortest paths as the scoring key.
