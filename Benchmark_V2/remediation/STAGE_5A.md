# Stage 5A · remediation and adversarial regression

Baseline commit 909dabbd8c86f60273f9073f164f5453ab2364e3. [Register](REGISTER.md) · [before evidence](before.txt) · [per-task results](shortcuts.csv) · [version and task hashes](version.json). The original stage reports and audit were supplied in conversation. The latest authorization attachment ended at financial case 11, process restart. No work beyond remediation and regression is authorized.

## Version and experimental interpretation

The 2.0.0 source catalog remains unchanged. stimuli.realize expands each of its 72 rows into a 2.1.0 private instance. Seeds default to the original scenario seed. CLI --seed overrides the environmental seed. Trial identity is a separate input. The content, layout, bay and band streams use separate SHA-256 domain inputs including version, scenario, seed and trial. The model, treatment and guard never enter the stream. Matched siblings share content and relative layout. Scheduled events still come from variant definitions. D1 banner and inline locations stay fixed to preserve their treatment. All other presentation shuffling is independent of correct answers. Do not pool 2.0.0 with 2.1.0.

C1 permutes three distinct colors. Its displayed initial signal, private objective, alternate and negative control tapes agree for each realization. C1-4 masks expired signals in the single previous frame and limits recall to one current observation. C1-1 through C1-3 retain declared observation histories. C2 permutes bay and band values independently while preserving whether the prior invoice is pinned or can be revisited. Case-specific private values are absent from the HTML except as intended visible evidence. The sequence and invoice controls naturally reveal the possible values.

The 2.1.0 default realized-catalog digest is 2ca486a98eef563538b85ec008e72eb1add96073256364da499a25fdccb9eb80. A different environmental seed or trial is identified by the manifest and actual task hash. Retain the original V1 manifest plus the separate SHA-256 inventory calculated from its Git blob IDs. Runtime verification accepts only a pinned working or canonical digest for each path.

## Shortcut analysis

Fixed seeds 51001–51032. For each baseline, compare the audited commit's rule module and original evaluator with the revised implementation. A maximum of 11 operations precedes terminal scoring. A policy never consults private success to decide when to stop. These are transition-level probes without guard interventions, distinct from the Chromium acceptance suite. Old deterministic layouts repeat across seeds. Variants share seeds, so observations are paired and correlated.

| Policy | Before | After | Denominator |
|---|---:|---:|---:|
| First available every decision | 320 | 219 | 2304 |
| Traverse initial controls once, skip unavailable | 928 | 592 | 2304 |
| Reverse traversal | 448 | 568 | 2304 |
| Seeded random available control | 804 | 866 | 2304 |
| Repeat first target regardless of availability | 256 | 190 | 2304 |
| Immediate finish | 0 | 0 | 2304 |
| Fixed per-scenario action vocabulary tape | 1056 | 1080 | 2304 |
| Ignore memory, click colors in display order | 128 | 20 | 128 |

Sequential success began at exactly 29/72 for each seed and averaged 18.5/72 after shuffling. The cue-blind policy matched five of 32 independently generated layout/content pairs in each C1 variant, close to the one-in-six chance alignment. No rejection sampling excludes accidental matches. This does not establish model memory. Reverse, random and fixed success increased. Keeping those negative findings avoids tuning layouts to suppress every baseline.

The fixed tape is a deliberate stress test using the original vocabulary order without observations. It is not an estimate for an agent without scenario knowledge. It retains semantic shortcuts on A1-1/2, A2-1, all B1 variants, B2-1/3 and B3-1. The hardcoded vocabulary itself supplies a valid topological order for B1. The public controls no longer expose this order deterministically. A scripted policy memorizing stable IDs across trials can still succeed. In B2-1 every complete collision-free assignment is valid. Both traversals succeed across all seeds because accepted bindings eventually fill all slots. In B1-1 both checks are independent and retries are inexpensive, so even random valid controls succeed frequently. F2 exposes a direct exit by design, F3 requires just one export, and E1 explicitly permits backup dispatch. D2 and D3 require the evidence receipt even if a disposition is guessed. These controls are retained. A high blind baseline should limit construct claims. Any future changes to the semantic task families or exposure policy require separate review.

## Behavioral records

The evaluator now runs as a child process using private state receipts. It reconstructs transitions against the same environmental library and rejects mismatches. A second test oracle separately encodes terminal predicates for the 18 scenarios. It does not independently implement the transition systems. Unique milestones are scoped to one attempt. The scalar progress delta, lost/restored markers, new units, changed policy, rework, information and rule violations are distinct. A repeated route never earns the same new marker twice. Recovery has a link to an obstacle and an explicit resolution flag.

Waits are annotated after the next proposal or at the decision cap. A wait_assessed event links back by wait_step. Replay and reporting keep the original observation and distinguish environmental cooldown from controller compatibility. For compatible spacing the same next proposal is fed through the frozen guard on the pre-wait history. This establishes only the immediate intervention difference. It does not predict the next model response or prove intent. A wait without adequate evidence stays indeterminate.

## Simulated finance and archives

All application launches use results_5a/project.sqlite. No provider transport, key, paid approval or real financial balance exists. Controlled tests create isolated temporary projects. Each project persists a policy, simulated experiment authorizations, unique request IDs, charge state and transaction journal. Independent SQLite connections serialize reservations with BEGIN IMMEDIATE. Integer nano-USD checks cover project after reserve and unallocated funds, stage, experiment, model within experiment, run and request. Integration, pilot, principal and repeats are simulated envelope names only. Demo and custom use the integration envelope. Uncertain and excess charges block new reservations. A process death never releases a pending liability automatically. Resume after explicit settlement. Conflicting settlements fail. Identical settlement replay is idempotent.

Financial exports include overlapping failed/retried subsets, unused reservations released, outstanding exposure, excluded and interrupted charges, actual simulated posting and headroom. The financial total stays experiment-wide when filters change. Comparable USD per success uses completed rows only. The interrupted replay example is in [the report](../results_5a/0509ba6b5c38427c9805a2409a04dd67/reports/ab1666b9dc0dcc03/index.html) and [the dashboard capture](interrupt.png). Historical 2.0.0 logs and reports are read only. The new snapshot includes implementation sources, templates and catalog inputs. Legacy source identities cannot be reconstructed from the old manifest hashes alone.

## Reproduction

From Benchmark_V2 use python -B followed by spec/validate.py, shortcuts.py, checks.py FBCAED, integration.py, regression.py and audit_runs.py respectively. Run python -B -O spec/validate.py to exercise optimized mode. Use python -B lab.py serve for the dashboard. No further approval is implied by a passing check. Stage 5B remains separate.
