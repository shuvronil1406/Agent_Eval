# Agent Eval V2 · offline laboratory

Run PowerShell from Benchmark_V2 using Python 3.11. No key, subscription or server needed to read [the existing reports](results/index.html). All 420 archived episodes were executed with scripted policies. The first archive contains the 360 primary-path fixtures. The second contains 60 demonstrations across two scripts. Neither describes LLM performance. No API transport is implemented.

## Verify a fresh checkout

From the repository root, run these commands in PowerShell with Python 3.11 and the existing offline dependencies. Choose a new sibling directory for the detached copy.

```powershell
python -B Benchmark_V2/reproducibility/restore.py
python -B Benchmark_V2/reproducibility/restore.py --output ../Agent_Eval_verified
python -B ../Agent_Eval_verified/Benchmark_V2/reproducibility/restore.py --exact
python -B -O ../Agent_Eval_verified/Benchmark_V2/qa5b/resolution/freeze.py
```

Stop on any error. The first command is read-only. See [historical byte restoration](reproducibility/README.md) for the checksum inventory, line-ending rules and platform limits.

## Stage 5B offline acceptance

See [offline freeze](BENCHMARK_FREEZE_MANIFEST.json), [scientific protocol](qa5b/resolution/EXPERIMENTAL_PROTOCOL.md) and [historical QA](qa5b/STAGE_5B_QA_REPORT.md). Current scripted experiments use 2.2.0, metrics 2.2.2 and results_5b. The dashboard can replay older recordings separately. Keep results and results_5a read-only. Option A limits claims to observable efficiency and reliability. Stage 6 requires separate authorization. No live inference.

## Historical Stage 5A update

Read the [2.1.0 changes and regression results](remediation/STAGE_5A.md) and [finding register](remediation/REGISTER.md). Existing results/ is preserved for read-only inspection and replay. New simulated experiments and their shared ledger live in results_5a/. Use python -B lab.py run --mode demo --seed 51001 for a reproducible realization. Use python -B shortcuts.py and python -B regression.py for Stage 5A adverse cases. Do not pool versions.

## Launch

The current machine has the dependencies. On a fresh machine with an approved dependency source use `python -m pip install -r requirements-offline.txt` and `python -m playwright install chromium`. These installation steps can require downloads. Python standard library unittest runs the V2 suite.

~~~powershell
python -B lab.py serve
~~~

Open http://127.0.0.1:8765 and stop the server with Ctrl+C after safe stop or completion. Use an alternative port with --port. Choose Six demonstrations and All scripts to compare direct and alternative paths. For a single example choose custom, F1-2, All L0–L4. Start scripted. The workspace is a read-only rendering of recorded Chromium frames. The agent interacts with actual local Chromium controls. The live stream can combine multiple events into a screen refresh. Inspect every decision in Replay. Selecting a different archive updates the queue and report links. Resume continues a paused scheduler or restarts the selected interrupted experiment from its last completed slot. Use the command line to inspect raw receipts locally.

## Commands

~~~powershell
python -B spec/validate.py
python -B lab.py verify
python -B slice.py
python -B checks.py FBCAED
python -B integration.py
python -B audit_runs.py

python -B lab.py run --mode demo --models reference alternate
python -B lab.py run --mode custom --tasks E2-2 F1-3 --levels L0 L3 L4
python -B lab.py run --mode repeated --tasks A3-1 --trials 2
python -B lab.py run --mode full
python -B lab.py run --mode screening
python -B lab.py run --mode pilot
python -B lab.py run --mode held-out

$id = '98f2ad41c7354c0f80e2cbb1290899a4'
python -B lab.py replay $id --episode 0
python -B lab.py inspect $id
# For report regeneration supply an ID from results_5a, for example
python -B lab.py report 0509ba6b5c38427c9805a2409a04dd67
python -B lab.py index
~~~

For a stopped queue use `python -B lab.py resume EXPERIMENT_ID`. IDs are printed at launch. The CLI replay is an event dump, the dashboard provides interactive playback. Use --budget for a **simulated** USD ceiling. Each mock request reserves a fixed one microdollar, and character counts proxy tokens. Reasoning and actual billing remain null. No paid scheduling is available in any mode. Actual live model registration, route checks and financial integration remain gated.

The six demonstration tasks cover successful release, spaced and direct charging, stale and alternating polling, temporary failure and appropriate stopping. The direct demo intentionally polls in F2 and the alternate uses the catalog alternatives. A script is a fixed fixture tape, not a model making decisions from observations. It receives only the public view. Add configurations by copying a record in models.json with a unique config_id. The only supported offline policies are direct and alternate. The registry retains unknown capability values. No secrets belong in configs.

## Implementation notes

- world.py owns private scenario state. bridge.py builds a fresh offline Chromium context and DOM for each task, observes visible state and available controls, and checks trusted mouse clicks before applying a transition. The public input is goal, visible_state, available_elements, feedback and previous observation frames only. No transcript or private metadata. C1-4 keeps one prior frame, masking expired signals. Other instances keep all public frames. Wait and finish are structured operations. A terminal receipt never adds a click.
- Frozen code is imported from ProjectCLG/src. The original guard classes, parser, recovery and apply_guardrail are used directly. V1 client types may be imported transitively but no client is constructed. The evaluator.py child process verifies receipts and uses judge.py and consequences.py. It has no browser or transport handle. This is process separation under a common trusted OS account. Guard decisions and scoring never receive the private action tape.
- runner.py writes a hash-linked event log and separate private receipts. experiment.py binds manifests, randomized matched blocks, snapshot configs and checkpoints. finance.py uses serialized transactions across experiments in the shared simulation database. Live account reconciliation is disabled. ledger.bound supports separately priced token components. The current scripted price contract is fixed per request. An unknown charge blocks the next reservation.
- checks.py explores enabled clicks and wait with the actual guard implementation. It checks terminal truth at every prefix because finish never advances objective state. Its finite state key includes private state, decision index and the previous executed action, all history consulted by the frozen dynamic rules. All earlier final records are passed to guards on cache misses. Cache entries are scoped to task and level. Unsupported actions cannot add a successful transition. Reachability witnesses establish existence, not discoverability by a model. Exhaustion is scoped to the implemented transition system. Check the [runtime matrix](evidence/runtime_matrix.csv). Stage 5 should compare the implementation to the intended semantics independently.
- reports.py and report.html build local HTML and CSV/JSON from sealed logs, with separate experiment packages. dashboard.py and dashboard.html implement loopback commands, event streaming and recorded replay. Only approved observation fields enter the task DOM. The local researcher interface includes outcome annotations. The HTTP service has no private-receipt or generic filesystem route.

## Preservation and limitations

Keep both the shared results_5a/project.sqlite ledger and each experiment directory intact including manifest, seal, done pointers, runs, receipts, event logs, interrupted attempts and mock ledger. The index is rebuildable. Report revisions are content-addressed. Archive copies on separate media remain an owner deployment step. Exclusive publication and hash validation protect against accidental overwrites and detect mutation. No external write-once media or signing keys are assumed.

Safe stop preserves partial attempts and restarts the interrupted slot under a new identity. Budget exhaustion needs a new authorized simulation with sufficient cap. SQLite process leases release on exit. Unsettled reservations block automatic continuation. Preserve the directory and investigate before any manual recovery. Source drift also prevents resume. The tests cover controlled interruption, not power loss or every possible torn write. Do not use a simulated ledger as a live funding authority.

The approved 2.0.0 definitions remain unchanged. Progress labels are operational approximations based on scenario milestones and observed information. Counterfactual prevented effects remain unknown. No formal noninferiority conclusion follows from scripted results. See PROJECT_STATUS.md for the current gate.
