# Team handover

## What to read first

Open the [Qwen findings](PrincipalResults/qwen3.5-35b-a3b/FINDINGS.md) and [offline replay](PrincipalResults/qwen3.5-35b-a3b/REPORT.html) from the clone. Inspect proposals, parser recovery, guard decisions, actual dispatch and resulting state in that order. A shorter trace can reflect forced termination. An observed wait can be a fallback. Neither reveals private reasoning.

## Chronology

1. V1 and the five historical project trees document earlier work. [Benchmark_V2](Benchmark_V2/README.md) freezes 72 tasks, six dimensions, 18 scenarios and four variants each. Scripted QA established behavior of the lab. It is excluded from model observations.
2. Stage6A, Stage6B1, Stage6B2, Stage6B2R, Stage6B22, Stage6B3 and Stage6B31 cover integration, admission policy, failed validation, identity checks and settlement. Historical budgets and transport probes stay separate from scientific samples.
3. [Stage7A](Stage7A/PILOT_MANIFEST.json) planned the 256-token pilot. Stage7B1 through Stage7B31 and PilotCompletion, PilotFinal and PilotResume folders record interruptions and corrections. [Pilot close](PilotResume211/PROJECT_STATUS.md) records 240 attempted, 230 scored, nine sealed censored and one unsealed. No pilot episode was substituted into the principal trial.
4. [Token validation](TokenBudgetV1/REPORT.md) used twelve selected contexts. The first tested tier meeting all requirements was 2,048 combined tokens. Selection used availability, valid parsing and absence of length stops. It gives no guarantee on other tasks or models.
5. The [planning document](PrincipalResults/METHODS.md) considered five models. Only Qwen trial 1 ran. The amended gate accepted 22 verified compatibility measurements with two operational gaps. The worker sequence covers QwenPrincipal, Renew, Amend, Transport, Continuous, Stable, Delivery, DeliveryResume, Paced, Hotspot, HotspotResume, Hotspot66 and numbered resumption directories. See [transport history](PrincipalResults/qwen3.5-35b-a3b/TRANSPORT.md) for adaptive pacing, streaming, network migration and pauses. No trial remains scheduled here.
6. [Final status](PROJECT_STATUS.md) summarizes the trial. Later paper work stopped before completion. The handover includes tools and selected analytical records. It makes no claim of a finished manuscript.

## Reading the evidence

The [executed schedule](QwenResume591/SCHEDULE.csv) is authoritative for order. One episode combines task, reasoning setting, level and repetition. M4 disables reasoning and M5 enables it on the same OpenRouter / DeepInfra FP8 route, temperature zero and top-p one. The combined allowance includes reasoning. A response with no executable proposal can still cause an environment action after fallback.

L0 passes actions through. L1 enforces formatting. L2 checks available targets and initial finish. L3 replaces an adjacent repeat with wait. L4 replaces it with finish. At L3 and L4 a sixth non-finish is replaced with finish before the repeat test. The environment otherwise allows twelve decisions, including finish. Use the [structural matrix](Benchmark_V2/qa5b/resolution/SCIENTIFIC_ACCEPTANCE_MATRIX.csv) to distinguish direct solutions, alternatives and exhausted conditions.

The 48 held-out tasks account for 480 assignments and 429 scored endpoints. Another 24 previously exposed tasks contribute 240 fresh assignments and 236 scored endpoints. The 55 interrupted assignments include unsealed positions 304, 305, 367 and 369. Preserve null outcomes and report coverage by condition. The eleven assignments without a recorded send remain part of the schedule. The 3,653 principal requests include 3,641 received responses. Four received responses lack action dispatch. All 96 length terminations were M5 and failed parsing. Do not count inferred visible tokens or label infrastructure loss as a model error.

[Reproduction](handover/README.md) covers the public checks and their boundaries. [Paper guide](PAPER_GUIDE.md) gives the analysis order. [Status of publication](handover/status.md) separates private settlement, published analysis and remaining work. Do not use original execution prompts as instructions for another trial.
