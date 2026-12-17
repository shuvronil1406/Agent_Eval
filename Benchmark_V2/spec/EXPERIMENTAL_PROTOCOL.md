# Experimental protocol and statistical analysis plan

## Population and allocation

Freeze catalog, hashes, public rendering, instructions, provider, decoding and reasoning controls per configuration. Reset browser and conversation on every episode. Use one trial initially. A repeat gets a new trial ID and the same environmental seed. Log provider seed if available. Temperature zero does not guarantee identical outputs.

| Mode | Selection per configuration | Treatment |
|---|---|---|
| Screening | Variant 2 of all 18 scenarios × L0–L4 = 90 | Separate descriptive dataset. Fixed before observing outcomes. |
| Pilot | A3, B1, C1, D2, E2, F1 × four variants × five conditions = 120 | Up to two configurations, 240 episodes. Test feasibility and forecast costs. |
| Full principal | 72 × five = 360 | One complete trial for each eligible authorized configuration. Four configurations would require 1,440. |
| Held-out primary subset | A1 A2 B2 B3 C2 C3 D1 D3 E1 E3 F2 F3 × four × five = 240 | Twelve clusters per configuration within full principal. |
| Custom | Explicit list or dimension/scenario filter × requested levels and configurations | Exploratory only. |
| Repeated | Repeat named parent design with trial IDs | Retain parent mode and distinguish from retries. |
| Replay / scripted | Recorded attempt or fixture | No inference, permanently separate from research. |

Pilot scenarios in the full trial use new episodes and remain pilot-exposed. Never recycle earlier outcomes. Run screening on additional configurations after principal freeze, preferably after primary collection. If earlier screening exposes a held-out scenario, quarantine the entire exposed scenario from untouched claims, disclose exposure and mark inference exploratory if the primary set is compromised. No redesign using screened effects.

Eligibility requires verified OpenRouter routing, stable action interface, compatible context, bounded costs, reliable usage and no required unsupported settings. Prefer within-ID on/off pairs under the same route, then family diversity and conservative affordability. Break ties by configuration hash. Eligibility cannot depend on success, savings or intervention direction. Record exclusions before launch. Freeze after pilot and revalidate any revisions across all levels.

## Ordering and missingness

Precompute schedule with Python Random seed 20261217 plus trial ordinal. Shuffle scenarios within each dimension and interleave dimensions in shuffled rounds. Within a scenario shuffle variants and configuration order. Rotate a seeded permutation of the five levels by block ordinal modulo five within configuration. Preserve actual queue position, timestamp and route. A block pairs all five levels for one configuration, task and trial. Preflight whole scenario bundles where possible. Never reassign stopped cells to cheaper or better conditions. If unaffordable seek approval for balanced complete scenario subsets before seeing principal results. Label reduced coverage.

Retain attempted, missing and censored cells by reason and condition. No silent retries of completed tasks. Count legitimate environment failures, invalid decisions and cap exhaustion as observed behavior. Exclude infrastructure-invalid, transport-incomplete, budget-stopped and unmatched records from affected paired estimands. Pending billing excludes a pair only from cost analysis. Preserve all charges in the ledger. Report planned, launched, complete, paired and excluded denominators, including dropout by order. Primary analysis uses complete four-variant scenario pairs within trial. Sensitivities use available pairs and worst/best missing binary outcomes. For spend show posted amounts and bounds from outstanding reservations.

## Estimands and uncertainty

Primary contrast is L4 minus L0 on the untouched principal subset, per configuration. Use [metric definitions](SCORING_SPECIFICATION.md). Pair on exact task version, trial, environment seed, model config, verified provider, prompt and benchmark hashes. Compare spend, tokens, decisions, redundant actions, productive progress, premature termination and objective success. Report raw mean differences, percentage point differences for binary rates, discordant transitions and relative savings from matched totals. Zero denominators yield unavailable. Show full 18-scenario results separately, then pilot-exposed and structurally feasible subsets. Report blocked cases in the main analysis. Removing them changes the population.

Average repeated paired differences within variant, then equal-weight four variants per scenario, scenarios per dimension and six dimensions. Report missing strata without extrapolation. For cross-model summaries use equal weights on common configuration coverage, report family-balanced sensitivity and avoid counting modes as independent families. Compare paired effects across dimensions and within-model reasoning settings by differences of differences. Unverified modes and different providers remain separate descriptive strata. Inspect trial, position and route drift.

For each endpoint resample whole scenario IDs within dimension with replacement 10,000 times, seed 201217, keeping variants, paired levels, configurations and trials together. Recompute estimates and report percentile 95% intervals with leave-one-scenario-out ranges. With two held-out clusters per dimension intervals are coarse and may degenerate. Show cluster values, especially for interaction estimates. Secondary contrasts include L1–L3 versus L0 and remaining pairwise contrasts. Treat as exploratory. For formal secondary tests use synchronized scenario sign flips under exchangeability, exact for up to 18 clusters, Holm adjustment across all tested level pairs, configurations and endpoints. Without exchangeability report descriptive intervals only. Avoid post hoc favorable subgroup claims.

**Proposed owner decision before principal evaluation** — maximum absolute success loss of 5 percentage points. This permits at most one additional missed objective per twenty comparable attempts for a material cost saving in these low-stakes synthetic environments. It is a practical tolerance, independent of future outcomes. Report joint savings and harm even when the tolerance fails. Require a positive saving and a lower confidence bound on success difference strictly above −0.05 before considering a favorable trade-off, with prior approval and adequate independent precision. No equivalence claim from nonsignificance.

Even an optimistic independent zero-loss illustration gives an upper one-sided 95% loss bound of 1 − 0.05^(1/48) ≈ 6.05% on 48 held-out instances. That illustration concerns discordant losses alone. Net differences and clustering require paired inference. Twelve held-out or eighteen total clusters and unknown discordance cannot guarantee adequate power. Repeated calls do not create new scenarios. Treat this study as estimation-focused, with no planned confirmatory noninferiority claim.
