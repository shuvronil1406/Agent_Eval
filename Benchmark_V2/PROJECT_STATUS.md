# Agent_Eval V2 project status

## Archived Stage 2 handoff · 2026-12-17

Stage 1 accepted with evidence limitations. Stage 2 experimental and architecture specifications complete. Awaiting owner authorization for combined Stages 3 and 4. No browser engine, dashboard, live integration or V2 experiments executed. No commit or push.

All Stage 2 additions are under [spec](spec/). This status file is the only existing document updated. Start with [benchmark rules](spec/V2_BENCHMARK_SPEC.md), [human catalog](spec/TASK_CATALOG.md), [tasks.json](spec/tasks.json), [validation matrix](spec/TASK_VALIDATION_MATRIX.csv) and [traceability](spec/TRACEABILITY.csv). Source rows are in spec/scenarios.txt. [Protocol and statistics](spec/EXPERIMENTAL_PROTOCOL.md), [scoring and metrics](spec/SCORING_SPECIFICATION.md), [architecture, registry, budget and storage](spec/ARCHITECTURE_SPECIFICATION.md), [field contracts](spec/contracts.json), [reports, dashboard and replay](spec/REPORTING_DASHBOARD_REPLAY.md) and [decisions, roadmap and QA](spec/IMPLEMENTATION_ROADMAP.md) form the handoff.

From Benchmark_V2 run python -B spec/validate.py to verify derived files against the declarations. The original build used python -B spec/validate.py --build. [Validation output](spec/validation.txt) records 72 tasks, six dimensions, 18 quartets, 144 positive and 72 negative declarations, 18 screening, 24 pilot, 48 held out, 18 event types, 16 metric groups and 24 trace links. All 401 V1 hashes and pinned manifest verified. git diff --exit-code HEAD passed. Catalog SHA-256 is 3cb6dbbd6e4029d423093969de98e4d7f96a98cf649c331b24a6f13464f7e88d.

Static checks only. Eight predicted blocks per dynamic level require runtime confirmation. No V1 experiments rerun. No Stage 2 dependencies missing. Confirm later pytest availability. Owner review needed for proposed five percentage point loss margin before principal evaluation. Preserve held-out status by deferring additional-model screening. Supplied plans restricted to scripted demonstrations under revised instructions. First proposed implementation gate is F1-2 through all five conditions with offline reporting, observation and replay.

Stage 2 API calls zero, expenditure $0.00. Updated configurable ceiling $9.410937168 includes the prior allocations and $0.000937168 unallocated. No account verification or paid authorization. No engineering blocker identified.

## Archived Stage 1 handoff

2026-12-17 · Historical audit and preservation complete with evidence gaps. Paused before Stage 2. Next gate is explicit user authorization for experimental specification only. No V2 tasks, engine, dashboards or new guardrails implemented.

## Baseline and preservation

Started on clean main tracking origin/main at 263d742308c6ac99b01f99595315b60d50007495. No repository AGENTS.md found. Ignored .github runtime files left alone. No existing V2 workspace. Read the complete external Codex_V2_Master_Prompts.md including appended reporting rules. All changes are new under Benchmark_V2/. No commits, remote operations or dependency installs.

v1_manifest.json records all 401 tracked baseline paths, Git blob IDs, working-file SHA-256 and reachable commit history including subtree imports. It covers 32 task pages, 32 definitions, eight report HTML files, a fixture, source, scripts, tests, configs, dependencies declared on disk and result directories. The freeze covers L0 in guardrails/interface.py and L1–L4 in guardrails/l*.py, agent, prompts, parser, adapter, runner and scorer. Git blobs distinguish canonical bytes from Windows CRLF checkout hashes. Installed runtimes and historical provider environments are outside the snapshot.

Manifest SHA-256 is 0ae6fc1bc06cac44ffbb5d74cb9dd3f5c3f2cfb98adfc9962d3b6b5bfec507c2. L4 file SHA-256 is 0f30b8b5ff2c83ff52243fda8d4b7ed0621721091edb1efaa5d1beda1c177cb0. Repeat manifest comparison passed and git diff --exit-code HEAD returned zero.

## Outputs and decisions

- audit.py and browser_check.py reproduce offline checks from the repository root. validation.txt captures audit output.
- v1_verified_results.json retains full records, blob and line provenance, missing cells and separate published aggregates. v1_records.csv carries objective results. v1_task_audit.csv has 32 task rows with blank unavailable cells. v1_efficiency.csv reports level totals and separate cost and step reductions.
- v1_failure_analysis.md corrects mixed claims and documents comparable cohorts. v1_redundancy_report.md distinguishes behavior evidence from hypotheses. v2_design_implications.md carries forward constraints only.
- 256 unique executions after removing 96 duplicate copies. No step logs. 384 missing model-level task cells, 480 missing exact rows for the selected four-series comparison. Recover matching run archives, hash recipes and ledgers before stronger historical claims. Do not combine the two GLM runs. These gaps limit V1 inference but do not block a new specification.

## Reproduction and gate evidence

Run with Python 3.11.0, local Playwright and Chromium, with assertions enabled.

~~~powershell
git status --short --branch
git rev-list --objects --all
python -B Benchmark_V2/audit.py
python -B Benchmark_V2/browser_check.py
Get-FileHash Benchmark_V2/v1_manifest.json
git diff --exit-code HEAD
~~~

All 29 directly invoked existing tests passed (10 scorer, 18 guardrails, one prompt). Pytest unavailable, so no full-suite result. All task renderer, key, scoring, L4 boundary, deduplication and core/frontend reconciliation checks passed. Actual Chromium passed all 32 local page status and finish probes, four persistent memory cues and one ambiguous trimmed label check. Repeat audit output hashes matched. These probes establish current code behavior only.

Stage 1 made zero API calls and spent $0.00. The specified $9.41 allocation remains untouched, including $1.41 reserve. No external balance check. Future caps are $0.50 integration, $1 pilot, $5 principal and $1.50 separately approved repeats. No paid activity authorized.

## Combined Stages 3 and 4 · implementation log

Authorized offline implementation only. Gate 1 passed python -B slice.py on F1-2 before expansion. Fifteen actual Chromium episodes, five levels, identical reset hashes, positive, spaced and invalid probes, live frame, replay and report checks. Direct L3 substituted wait and L4 forced finish. All spaced paths succeeded. No browser requests. V1 hashes intact.
