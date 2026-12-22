# Paper guide for the Qwen trial

A defensible question is when a controller suppresses waste and when it removes useful work. Separate shorter execution from preserved progress, and observed outcomes from the unobserved consequences of blocked proposals. No completed paper is included.

## Evidence map

| Question | Local source and extraction |
|---|---|
| How was the study designed? | [Design](Benchmark_V2/spec/V2_BENCHMARK_SPEC.md), [scoring](Benchmark_V2/spec/SCORING_SPECIFICATION.md), [experiment](Benchmark_V2/spec/EXPERIMENTAL_PROTOCOL.md), [scientific amendment](Benchmark_V2/qa5b/resolution/EXPERIMENTAL_PROTOCOL.md), [executed methods](PrincipalResults/qwen3.5-35b-a3b/METHODS.md). Treat the five-model proposal at the end as historical. |
| Which cells are missing? | [COVERAGE.csv](PrincipalResults/qwen3.5-35b-a3b/COVERAGE.csv), [MISSINGNESS.csv](PrincipalResults/qwen3.5-35b-a3b/MISSINGNESS.csv), [TABLES.csv](PrincipalResults/qwen3.5-35b-a3b/TABLES.csv). Count non-null objectives once per episode. |
| What changed under intervention? | [MATCHED.csv](PrincipalResults/qwen3.5-35b-a3b/MATCHED.csv) filtered to held-out, unconditional and L4 minus L0 by mode. [CONTRASTS.json](PrincipalResults/qwen3.5-35b-a3b/CONTRASTS.json) links task pairs. |
| When is repetition useful? | [EPISODES.jsonl](PrincipalResults/qwen3.5-35b-a3b/EPISODES.jsonl), [trace references](PrincipalResults/qwen3.5-35b-a3b/TRACE_REFERENCES.json) and [replay](PrincipalResults/qwen3.5-35b-a3b/REPORT.html). Compare P1-F1-3-M5-L0 with L3 and L4, then P1-B2-1-M4-L0 with L4. These are post hoc illustrations. |
| When does reasoning change observed execution? | [SCENARIO_MODES.csv](PrincipalResults/qwen3.5-35b-a3b/SCENARIO_MODES.csv), [METRICS.json](PrincipalResults/qwen3.5-35b-a3b/METRICS.json) resources and [receipt index](PrincipalResults/qwen3.5-35b-a3b/RUN_MANIFEST.json). Separate latency from pacing and settlement. |
| What uncertainty is estimable? | [CLUSTERS.json](PrincipalResults/qwen3.5-35b-a3b/CLUSTERS.json), missing lists and dimension entries. The [findings](PrincipalResults/qwen3.5-35b-a3b/FINDINGS.md) and [hash inventory](PrincipalResults/qwen3.5-35b-a3b/SHA256.json) belong to this same export. |

## Analysis order

The primary comparison is held-out L4 minus L0 on identical tasks within each mode and trial, retaining structurally restricted cells. Show the unrestricted sensitivity separately. M4 contributes 44 of 48 pairs, with three gains and six losses. M5 contributes 41 of 48, with three gains and eight losses. The pooled available-pair mean changes are -0.87 redundant and -0.33 productive operations. The 85 pairs include 48 both met and 17 both missed. Eleven missing pairs prevent a full paired description. Report matched savings against base totals, keeping undefined ratios null.

Compare M5 minus M4 within level and task. On held-out tasks 198 of 240 pairs were observed, with 46 gains, 16 losses and 136 ties. Forty-two remain missing. Accounting for each repeated task matters. The full estimator requires all four variants per scenario and two held-out scenarios in each of six equally weighted dimensions. Only nine M4 and eight M5 primary quartets are complete. Do not report an overall clustered interval or substitute episode-level tests. Worst-case missing-outcome bounds are not confidence intervals.

## Metric checklist

Follow [2.2.2](Benchmark_V2/qa5b/METRIC_DEFINITIONS_FROZEN.md) with [interpretation 1.0.0](Benchmark_V2/qa5b/resolution/METRIC_DEFINITIONS_FROZEN.md). The [behavior export](PrincipalResults/qwen3.5-35b-a3b/BEHAVIOR.csv) reports event totals and episode means.

1. Decisions include substitutions, rejected dispatches and finish per scored episode.
2. Repeats use eligible adjacent pairs in parsed and executed streams separately. ABAB uses four valid consecutive entries.
3. Productivity counts credited dispatches over nonterminal actions. A new marker need not imply a globally optimal path.
4. Exploration, redundancy, invalid and indeterminate operations use nonterminal dispatches. Keep raw labels separate from the avoidable-wait adjustment.
5. Waiting classifies dispatched waits by requirement, spacing, recovery, avoidability or uncertainty.
6. Interventions count non-allow decisions over guard evaluations. Parser recovery precedes this stage.
7. Recovery divides resolved IDs by resolved plus open IDs. Links, superseded obligations and distinct obstacles differ.
8. Adaptation uses lag from observed change to the next milestone, retaining censoring. Exposure is conditional on the trajectory.
9. Adherence requires evaluable constraints. Report explicit flags and failed dispatches separately. Eligibility reconstructed in the analysis draft is provisional.
10. Stopping distinguishes premature model finishes, forced finishes, caps, attainment, reversals and appropriate stopping. Interrupted outcomes stay null.
11. Resources include failed and incomplete attempt costs. Use recorded input, output, reasoning and timing fields. Output minus reasoning does not establish visible tokens.

## Suggested sections and unresolved work

Explain the research question, verified prior work, benchmark and split, interventions, outcome and process definitions, prespecified analysis, results, trace cases, limitations and reproducibility. Discuss 218 interventions among 3,483 scored decisions and 129 resolved of 236 tracked obstacles. Explain why 82 of 96 length stops in A3 complicate navigation comparisons. Flag three invalid-labeled finishes and overlapping invalid and avoidable-wait labels before computing shares. Discuss missingness concentrated in B2, order, network changes after position 35, single model, single trial and shared token ceiling. The small validation screen does not guarantee truncation-free execution. Verify literature, authorship and disclosures independently before circulation.
