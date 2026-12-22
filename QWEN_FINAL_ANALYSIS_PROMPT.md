# Agent_Eval V2 — Final offline Qwen analysis and manuscript

Execute this work now in the Agent_Eval repository. Deliver the analysis, rendered figures, editable tables, complete research manuscript and reproducible package in one pass. Work autonomously. Prioritize a defensible paper and minimize operational reporting.

## Scope and evidence

Use Qwen3.5-35B-A3B trial 1 only. No network access, paid calls, credential access, screening, retries, new episodes, other models, changes to frozen science, commits, pushes or publication. Read the local master specification for research context. Preserve all evidence byte-for-byte. Write new work under PrincipalResults/Paper_Assets/Qwen_Trial1/ with versioned builds if prior outputs exist. Use local dependencies and offline references only.

Start with PrincipalResults/qwen3.5-35b-a3b/ and verify SHA256.json against the files it actually covers. Read RUN_MANIFEST.json, METHODS.md, FINDINGS.md and TRANSPORT.md. Distinguish executed amendments from the archived five-model proposal. Consult the frozen scoring specification, behavioral metrics 2.2.2, interpretation 1.0.0 and experimental and execution protocols. Trace each analysis to the schedule, EPISODES.jsonl, TRACE_REFERENCES.json and available event records. Cross-check all CSV and JSON summaries including MATCHED, CLUSTERS, CONTRASTS, METRICS, SCENARIO_MODES, DELIVERY and MISSINGNESS. Never modify original exports to resolve differences.

Build an independent offline analysis script. Recalculate from the lowest-level available records and identify any values only verifiable from summaries. Produce an audit of expected versus reproduced figures, source locations, denominators and discrepancies. Quarantine affected claims if evidence fails verification. Continue all unaffected work. Do not manufacture missing raw data, intervals, citations or conclusions.

## Reconciliation targets

Treat these as checks, never hardcoded findings.

- 72 tasks across six dimensions and 18 scenarios, four variants each, M4 off and M5 on, L0–L4, one trial, 2,048 combined generation tokens. Verify 480 held-out and 240 pilot-exposed scheduled assignments. Keep fresh pilot-exposed principal runs separate from historical pilot observations.
- 720 attempted, 665 scored, 55 interrupted. Check the four unsealed prefixes at 304, 305, 367 and 369. Reconcile grants, transmissions, responses, actions and 3,653 reported requests. Keep compatibility, diagnostic and financial records separate.
- Verify 3,483 scored decisions, 1,546 productive, 242 exploratory, 313 redundant operations, 218 interventions and 129 of 236 tracked obstacles resolved. Determine overlaps and unclassified categories before plotting proportions.
- Recheck held-out M5 minus M4 with 46 gains, 16 losses, 136 ties and 42 missing pairs. Recheck held-out L4 minus L0 with a reported mean change of −0.87 redundant operations, six objective gains and fourteen losses. Compute denominators directly. Verify the reported 96 M5 length stops and parser failures against all received responses.

## Research questions and analysis

1. How does increasing controller intervention relate to productive work, repetition, redundancy and termination?
2. When does reduced activity coincide with preserved progress, lost progress or recovery?
3. How do reasoning modes differ in observable behavior, resource consumption and executable action availability?
4. How do these patterns vary across tasks, structural restrictions and missing observations?

Map these questions to the frozen analysis plan. Label post hoc questions and examples explicitly. Apply all eleven metric families with their exact definitions, units, eligibility rules and denominators. Include decisions, repeats, productivity, exploration and redundancy, waiting, intervention, recovery, adaptation, adherence, stopping and outcome, and resources.

Separate model proposals, parsing failures, fallback actions, guardrail triggers, substitutions, dispatch and observed state transitions. Distinguish productive retries from redundant repetition, required waits from avoidable waits, and goal attainment from termination. Never infer private reasoning or the outcome of a prevented action.

Use held-out unconditional L4 minus L0 as primary, retaining structurally restricted cells. Show the prespecified restricted-cell sensitivity separately. Keep available-pair descriptions distinct from complete dimension-balanced estimates. Pair controllers by task, mode and trial and modes by task, level and trial. Verify unique keys and direction. Report planned, paired and missing counts, both-met and both-missed ties, gains, losses, paired differences in natural units and matched-base savings fractions. Keep zero-denominator ratios null.

Follow METHODS.md and CLUSTERS.json exactly. Require four variants per scenario and both held-out scenarios per dimension for complete estimates. Use equal dimension weights, synchronized within-dimension scenario resampling, seed 201217, 10,000 draws, prescribed percentile intervals and dimension-balanced leave-one-out ranges only when eligible. Report unavailable strata and why. No significance tests, rankings or independent-episode assumptions. Do not substitute a different estimator to obtain an interval.

Reproduce worst-case objective bounds using known endpoints. Analyze interruption patterns by split, mode, level, scenario and execution window, including the network change after position 35. Address possible selection toward shorter trajectories and confounding by task order. Keep interrupted prefixes unscored. Separate response-level truncation from episode-level failure. Report resource usage with explicit scope and distinguish operational delay from model latency.

## Publication figures

Render the following as individual files. Use a compact main-text set and supplementary panels. Combine panels where appropriate. If a proposed plot is unsupported, document why and give the closest defensible descriptive display. Never invent values.

### Main paper

1. Experimental design and data flow. Show observations, Qwen proposal, parser and fallback, guardrail controller, environment, independent scoring and logging. Include both splits and cohort counts.
2. Held-out guardrail effects. Paired L4–L0 differences in redundant and productive operations across dimensions, with zero references, pair counts and eligible uncertainty. Clearly distinguish fewer actions from improved efficiency.
3. L0–L4 behavioral profiles. Small multiples for decisions, productive operations, redundancy, intervention and early termination by reasoning mode. Show denominators and avoid misleading comparisons across changing cohorts.
4. Reasoning and executable actions. Compare token use, length stops, invalid actions and fallback behavior across dimensions and modes. Label units and response populations.
5. Matched trajectory examples. Show one case of reduced redundancy and one of interrupted productive behavior or recovery. Mark proposal, substitution, actual action and objective state by decision. Cite exact episode IDs and explain case selection.

### Supplement

6. Missingness heatmap across all 18 scenarios and ten mode-level combinations, grouped by split. Annotate counts and distinguish unavailable values from zero.
7. Distributions of episode decisions, productive operations and redundant operations by level and mode using discrete distributions or empirical cumulative plots.
8. Intervention trigger and replacement patterns, with forced finish, substituted wait and parser fallback distinguished.
9. Recovery, adaptation and waiting behavior across eligible scenarios, with obstacle denominators.
10. Repeat behavior and exploratory activity across task variants, distinguishing productive repetition from avoidable repetition.
11. Resource distributions by reasoning mode and level, including observed token categories and latency where available. Flag unavailable breakdowns.
12. Sensitivity display comparing unconditional and structurally unrestricted estimates, eligible leave-one-out ranges and missing-outcome bounds. Label bounds separately from confidence intervals.

Avoid accuracy dashboards, accuracy-improvement graphs, model leaderboards and composite scores. Preserve objective outcomes in tables. Use accessible colors, redundant marker shapes, readable labels, consistent scales and a grayscale check. Export vector PDF and SVG plus at least 300 dpi PNG at intended print size. Save plotted data as CSV, captions and alt text for every figure. Check single-column and double-column readability, clipping, legends and font embedding.

## Publication tables

Produce numbered tables with captions, units, denominators, exclusions and source notes. Export each as CSV, Markdown and LaTeX booktabs. Include main tables in the manuscript and remaining tables in its supplement.

1. Benchmark design, dimensions, scenarios, variants, controller rules and actual inference settings.
2. Scheduled, attempted, scored, sealed interrupted and unsealed counts by split and mode.
3. All eleven metric families, definitions, units and eligibility criteria.
4. Primary held-out L4–L0 estimates, coverage, eligible intervals and sensitivity bounds.
5. Matched M5–M4 comparisons by level and split, including gains, losses, tie categories and missing pairs.
6. Behavioral measures by L0–L4 and mode with event totals and episode means kept separate.
7. Full scenario-level results for all 18 scenarios, including objective outcomes and missingness.
8. Intervention, adherence, stopping, adaptation and recovery details with conditional denominators.
9. Token consumption, length stops, parser failures, fallbacks and latency by mode and dimension.
10. Missingness and structural sensitivity, cluster eligibility and leave-one-out results.
11. Trace case register with episode IDs, decision indices, proposals, substitutions and observed consequences.
12. Reproducibility and execution record with versions, hashes, amendments, concurrency, network windows and a brief scoped expenditure summary. Keep unresolved reservations distinct from spending.

## Manuscript and delivery

Use the working title “Agent_Eval: Behavioral Efficiency and Guardrail Interference in Qwen3.5-35B-A3B Agents”. Write a complete editable manuscript in Markdown and LaTeX, plus a rendered PDF and a standalone offline HTML reading copy. Use a neutral academic format unless an existing venue template is available. Include abstract, keywords, introduction, contributions, related work, questions, benchmark design, methods, results, discussion, limitations, threats to validity, ethics, reproducibility, conclusion, references and supplementary material.

Use only locally verifiable literature. Provide BibTeX and a separate citation-gap list for claims requiring external review. Do not invent authors, affiliations, novelty claims or references. Clearly flag any related-work limitations. Distinguish the 256-token pilot, selected token-validation contexts and 2,048-token principal trial. Do not pool them or attribute between-study differences solely to budget. Limit empirical conclusions to this model, route, trial and evaluated tasks.

Write concise results paragraphs with exact estimates, denominators and figure/table references. Include counterexamples and null or mixed observations. Explain when shorter trajectories reflect forced termination. Distinguish association from causation. Address one trial, missing observations, truncation, structural restrictions, operational changes and limits on generalization.

Organize outputs under Manuscript/, Figures/, Tables/, Analysis/, Audit/ and Reproducibility/. Supply a top-level README, linked index, one-page team summary, machine-readable results and claim-to-source map. Include a single offline rebuild command, dependency versions, input hashes, analysis code and output SHA-256 inventory. Keep credentials, sensitive logs and private paths out of paper assets. Update persistent project status without altering hash-linked evidence.

Run the rebuild in a fresh output directory. Verify numerical agreement, all references, figure and table counts, file hashes and offline rendering. Inspect rendered pages for layout problems. If LaTeX is unavailable, use a local fallback to render PDF and identify how it was generated. Report any genuinely unavailable deliverable.

Finish with clickable local links to the manuscript PDF, editable sources, figure and table indexes, team summary, audit and reproduction instructions. Summarize verified findings, unresolved discrepancies, missing evidence and remaining editorial work. State actual new API expenditure. Stop without starting experiments or publishing.
