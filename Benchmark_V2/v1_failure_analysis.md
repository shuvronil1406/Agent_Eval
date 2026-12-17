# Stage 1 historical findings and corrections

## Which evidence survives?

The 640 target cells are four models × 32 tasks × five conditions. The checkout contains 256 unique full-run rows in ProjectCLG/data/independent_benchmark/raw. The audit compared all reachable full-run JSONL blobs at the baseline commit. It collapsed 96 older copies only after matching model, run, experiment, condition, task, timestamp and the entire parsed payload. Each retained row links to its blob and one-based line in v1_verified_results.json. No conflicting identities or repeated cells survived. Excluded 25 pilot/debug rows, a separate smoke run, reference-paper results and derived copies. The retry log describes interrupted L0 and L2 attempts and transport failures. Partial files and billing ledger are absent. Completed-row costs cannot establish total historical charges.

| Family | Raw coverage | Evidence gap |
|---|---:|---|
| Qwen | 160 | Frontend covers L0–L3 only. Core raw supplies L4. |
| GLM | 96 | Local L0–L2 only. Dedicated five-level report has different experiments throughout. |
| Gemma | 0 | Gema_results supplies summaries only. |
| DeepSeek | 0 | Deepseek_results supplies summaries only. |

384 cells lack any local raw row. For the four-family comparison below, **480 of 640** rows lack matching execution evidence because even the 96 local GLM rows belong to another run. No values imputed. The three dedicated manifests report task hash 31ccc0b0… versus Qwen 4e6ae675… . Equivalence of task bytes or hashing methods remains unresolved. Local GLM uses independent_benchmark_glm53_flash_v1 versus independent_benchmark_v1_glm_5_3_flash in GLM_results. The two experiment YAMLs specify temperature zero and reasoning disabled. The dedicated GLM summary instead reports lowest reasoning, 15,996 reasoning tokens at L0 and 7,226 at L4. Its note describes the other families as disabled. These are reported settings, with no matched reasoning experiment. Dedicated configuration paths in the manifests are missing locally.

## Corrections to historical claims

ProjectCLG/reports/glm_vs_qwen_comparison.md assigns the combined baseline to GLM. Its 42/64, 304 steps, 233,509 tokens and $0.051795615 are the sum of two models. Local GLM alone scored 24/32 (75%), 152 steps, 128,436 tokens, $0.02835525. Its age groups each scored 6/8. Qwen scored 5, 4, 4, 5 of eight in ascending age order. Discard the impossible percentages above 100% and derived alignment comparison.

ProjectCLG/reports/outcome_data_summary.json labels the mixture GLM. L0–L2 each combine 64 rows, while L3–L4 each contain 32 Qwen rows. Its L3 reductions of 57.56% cost and 52.96% steps compare unequal samples. Matched Qwen gives **6.23% cost and 5.92% steps**. The core reproducibility manifest also has a misleading single Qwen label but lists both models. The frontend totals match Qwen for the four covered levels.

Reductions use 100 × (1 − condition total / same-source baseline total), separately for dollars and steps. Pooled estimates use sums across four complete model blocks, selecting the dedicated GLM series throughout. Values describe recorded or reported costs. See v1_efficiency.csv for all conditions, interventions, tokens, errors and recoveries.

| L0 → L4 source | USD | Steps | Cost saved | Steps saved | Objectives met |
|---|---|---|---:|---:|---|
| Qwen raw | 0.023440365 → 0.010054785 | 152 → 66 | 57.10% | 56.58% | 18 → 18 |
| GLM summary | 0.0241185 → 0.0106201 | 152 → 67 | 55.97% | 55.92% | 24 → 23 |
| Gemma summary | 0.0088556145 → 0.004113303 | 152 → 72 | 53.55% | 52.63% | 19 → 18 |
| DeepSeek summary | 0.02982966 → 0.01299508 | 152 → 67 | 56.44% | 55.92% | 19 → 19 |
| Combined descriptive | 0.0862441395 → 0.037783268 | 608 → 272 | 56.19% | 55.26% | 80 → 78 |

The two fewer successes out of 128 represent a 1.5625 percentage point decline. Aggregate counts cannot identify offsetting flips or establish causation, statistical equivalence or noninferiority.

## Failure evidence

All 64 local sequence executions failed. The three dedicated summaries likewise give zero for both sequence categories at every level. Of the other 192 local rows, 160 succeeded. All 256 outcomes are correct or incorrect. Errors and recoveries each total 11 and cannot establish task recovery. Qwen's per-task outcomes are identical across levels. Local GLM loses visual_spatial_age13_v1 at both L1 and L2 despite zero interventions. Model variability, interface confusion and execution errors remain possible explanations.

Under ProjectCLG/src/childagenteval_research, benchmark/scoring.py extracts final click targets without checking action success. scripts/run_independent_benchmark.py strips leading # characters. A choice uses the last click only. Sequences require every click in exactly the prescribed order. Empty clicks give invalid_action. No explicit finish is required to score. A failed click can therefore count, and a later click can erase a correct selection.

In Chromium, clicking #finish_button changed status to completed on all 32 pages while environment/playwright_adapter.py returned done=False. The separate finish action returned done=True. A Finish button click adds an extraneous scored target. Tests confirmed that appending it breaks all 32 correct paths. This is a demonstrated interface hazard. Its historical incidence is unknown. On processing_age16_v1 the adapter trims a trailing space, making choice_a and choice_d labels identical despite distinct scoring. No historical outcomes were rescored.
