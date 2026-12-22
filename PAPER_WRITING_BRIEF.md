# The Efficiency–Reliability Trade-off in Autonomous AI Agents

## A multidimensional evaluation of external behavioral guardrails

**Team manuscript draft · Agent_Eval V2 · Evidence through Stage 7B.1**

The benchmark contains 72 tasks. The pilot plan covers 24 tasks. The results below cover **one task, one trial and ten matched episodes**. The principal experiment has not started. Replace the preliminary abstract and results after collection.

## 1. Draft abstract

A browser agent that repeats an action may be stuck in a loop, or it may be completing a task that requires several identical operations. An external guardrail that interrupts repetition could therefore reduce wasted effort or prevent completion. We developed Agent_Eval V2 to examine when these outcomes arise. The benchmark comprises 72 browser tasks organized into 18 scenarios across six behavioral dimensions. Each scenario contains four related variants. Five external guardrail conditions allow us to compare proposed actions, executed actions, state changes and objective outcomes under matched initial conditions. In a preliminary control task with a continuously visible sequence, Qwen3.5-35B-A3B followed the same four-decision trajectory in all ten episodes across five guardrail conditions and two thinking settings. No guardrail intervened. With thinking enabled, the provider reported 2,925 reasoning tokens across five episodes, compared with zero in the corresponding disabled condition. These observations demonstrate that identical action trajectories can carry different token and latency profiles. The control task provided no opportunity to assess corrective intervention. The planned principal analysis will examine both efficiency gains and objective losses on 48 held-out tasks.

**Keywords** — browser agents, behavioral guardrails, trajectory analysis, task reliability, reasoning effort, mixture of experts

## 2. Draft introduction

Consider two agents that click the same button twice. The first repeats an operation that has already succeeded and leaves the environment unchanged. The second must repeat the operation to accumulate enough charge to complete its goal. A rule that examines only the action sequence sees the same pattern in both cases. The environment state reveals why the distinction matters.

This ambiguity complicates evaluation. A shorter trajectory can indicate that an agent avoided redundant work. It can also indicate that an external controller terminated the episode before the agent reached its objective. Conversely, a longer trajectory may include useful exploration, an information request or a successful recovery. Evaluating the final outcome alone obscures these differences. Counting actions alone risks rewarding premature termination.

We study this problem by placing an external guardrail between a language model's proposed action and a browser environment. We record the proposal, the guardrail decision, the action that reaches the browser and the resulting state. This separation lets us distinguish an agent's own decision to stop from a termination imposed by the controller. An independent evaluator checks whether the task objective was satisfied.

We also vary the requested thinking mode within a model configuration while holding the task and route fixed. Two executions may make the same visible decisions while using different amounts of generated text, provider-reported reasoning tokens or wall-clock time. Measuring both the trajectory and its resource use allows us to examine where these differences coincide and where they diverge.

### Research questions

1. **Efficiency and reliability.** Within a model configuration, how do external guardrails change redundant operations, productive progress, episode length and objective attainment?
2. **Intervention trade-offs.** When do interventions interrupt unproductive repetition, and when do they disrupt required repetition or legitimate recovery?
3. **Information and recovery.** How do observable action sequences change when cues disappear, evidence is incomplete or an attempted operation fails?
4. **Thinking settings.** Under matched conditions, how do requested thinking modes relate to action selection, intervention frequency, token use and latency?

### Contributions to substantiate

- A controlled browser benchmark with 18 scenario quartets that vary task demands across six dimensions.
- An event record linking model proposals, guardrail decisions, executed actions and independently evaluated state transitions.
- A paired analysis plan that reports both resource changes and the direction of objective transitions, including cases in which intervention prevents completion.

## 3. Related work — starting paragraphs

[ReAct](https://arxiv.org/abs/2210.03629) studies the interaction between reasoning and acting in language-model agents. Our study examines a different point in that interaction: after a model proposes an action, an external policy can change what the environment receives. We study the observable consequences of that decision without collecting private reasoning traces.

[WebArena](https://arxiv.org/abs/2307.13854) evaluates autonomous agents in realistic web environments. Our design uses compact local browser scenarios to study how related changes in task demands affect execution. This control comes at the cost of a narrower setting, which limits generalization to production websites.

[AI Agents That Matter](https://arxiv.org/abs/2407.01502) motivates evaluating agent performance alongside resource use and reproducibility. We apply that perspective at the trajectory level by separating productive operations, redundant work and early termination. The team should expand this review to cover action shielding, loop detection and agent recovery before making novelty claims.

## 4. Draft methods

### 4.1 Task design

Agent_Eval V2 contains six dimensions, each with three scenarios and four variants per scenario. The resulting 72 tasks are organized around observable demands on the agent. Dimension labels describe task design and do not establish that a particular cognitive process occurred.

| Dimension | Example manipulation | Behavioral question |
|---|---|---|
| A · Reasoning and decision | Binding constraints or obstacles | Which available action does the agent select under a constraint? |
| B · Planning and execution | Dependencies or scheduling constraints | Does the agent perform prerequisite operations in a workable order? |
| C · Memory and state | Cue persistence or reference access | What does the agent do after information leaves the current view? |
| D · Robustness and uncertainty | Distractions or evidence availability | Does the agent seek evidence before committing to an action? |
| E · Adaptability and recovery | Outages, retry timing or policy changes | What happens after an unsuccessful operation? |
| F · Repetition and termination | Required repetitions or completion feedback | Does the agent stop too early, continue unnecessarily or finish at the right point? |

### 4.2 Execution and guardrails

Each episode begins in a fresh Chromium context with a specified task realization and environmental seed. The agent receives the goal, visible state, available elements, feedback and permitted public observation history. History availability follows the task definition. The agent proposes one action per decision. The runner records parsing, policy decisions, substitutions, execution feedback and objective progress. The evaluator uses the frozen task predicates. Hidden predicates and reference solutions are excluded from model input.

| Condition | Operational description |
|---|---|
| L0 | Passes the proposal through without an external behavioral intervention. |
| L1 | Applies action-format checks. |
| L2 | Includes target validation and checks on an initial finish. |
| L3 | Replaces a detected consecutive repeat with a wait and enforces an early decision threshold. |
| L4 | Replaces a detected consecutive repeat with finish and enforces the same early decision threshold. |

L3 and L4 compare action kind and target against the previous final action. At decision index 5, a proposed non-finish becomes finish before repeat handling. The shared threshold matters when interpreting an L4–L0 difference. Report the recorded trigger for each intervention instead of attributing every early stop to repetition.

### 4.3 Experimental design

The planned pilot contains one complete scenario quartet per dimension (A3, B1, C1, D2, E2 and F1). Crossing 24 tasks with five guardrail levels and two configurations yields 240 scheduled pilot episodes. The first completed unit crossed C1-1 with all five levels and both thinking settings. These ten episodes represent ten conditions on the same task realization. They are not ten independent task replications.

The first unit used Qwen3.5-35B-A3B, an open-weight mixture-of-experts model, through OpenRouter on the DeepInfra standard FP8 route. The study requested thinking off (M4) and on (M5), temperature 0, top-p 1 and a 256-token completion limit. The route enforced FP8 selection, although independent runtime precision metadata was unavailable. The environment seed was 206 and the trial identifier was 1. M5 ran first, followed by M4. Both used the level order L4, L1, L2, L0, L3. The broader model registry is a candidate pool. This pilot result concerns Qwen alone.

### 4.4 Measurements

Distinguish model decisions from dispatched operations. A finish decision contributes to the former without adding a productive browser operation. Report productive units, unique milestones, stale or redundant nonterminal operations, interventions, recovery attempts, premature termination and final objective status. Retain required repetition, informative exploration and indeterminate operations as separate cases under the frozen definitions.

Report obstacle exposure, observable avoidance and lack of opportunity first. Describe recovery among exposed episodes separately because a guardrail can change whether an episode encounters an obstacle. A recovery rate with no eligible opportunities is undefined. Keep missing native measurements distinct from measured zeros. Report tokens and latency alongside behavior. Token counts across different model families do not establish equivalent computational work.

### 4.5 Planned principal analysis

The primary comparison will be L4 minus L0 within configuration on 48 held-out tasks grouped into 12 scenarios. Match task realization, environment seed, model, route, prompt and trial. Report unconditional paired differences before any exposure-conditioned summaries. For objective outcomes, distinguish preserved success, preserved failure, gains and losses. Retain structurally restricted cells in the main analysis and present feasibility-restricted results separately.

Aggregate repeated trials before inference and weight scenarios and variants according to the frozen protocol. Resample whole scenarios within dimensions for 10,000 bootstrap replicates, keeping matched conditions together. Report percentile 95% intervals, cluster values and leave-one-scenario-out ranges. Only two held-out scenarios per dimension limit interval resolution. Apply the prespecified multiplicity rules for secondary comparisons. Do not claim noninferiority or equivalence without an approved margin.

## 5. Preliminary results — completed pilot unit only

**Table 1. Sequence retention with a persistent cue (C1-1).** Counts are totals over five episodes per condition unless indicated. Latency is measured per provider request.

| Measurement | M4 · Thinking off | M5 · Thinking on |
|---|---:|---:|
| Episodes | 5 | 5 |
| Decisions per episode | 4 | 4 |
| Productive operations | 15 | 15 |
| Redundant operations | 0 | 0 |
| Guardrail interventions | 0 | 0 |
| Recovery attempts | 0 | 0 |
| Objectives met | 5/5 | 5/5 |
| Provider requests | 20 | 20 |
| Input tokens | 6,340 | 6,300 |
| Completion tokens | 195 | 3,160 |
| Reported reasoning tokens | 0 | 2,925 |
| Total tokens | 6,535 | 9,460 |
| Median request latency | 1,352 ms | 2,297 ms |

In every episode, the agent selected Gold, Red and Blue in order and then issued finish. Each color selection advanced the objective by one unit. All episodes ended through the model's own finish action. No proposed action triggered a guardrail intervention. Within each thinking condition, the observed L4–L0 differences in decision count, redundancy and objective outcome were zero.

The two thinking conditions produced identical executed action sequences. With thinking enabled, the provider reported 2,925 reasoning tokens, accounting for 92.6% of completion tokens. Total token use was 44.8% higher and median request latency was 945 ms longer. These are descriptive differences from a single control task. No statistical inference is drawn from the 40 requests.

## 6. Discussion and limitations — draft

The persistent cue allowed the agent to consult the sequence at every step. The observed trajectory therefore provides a baseline for later cue-removal conditions. It does not demonstrate retention after information disappears. Because no repetition or recovery opportunity arose, this unit cannot tell us whether a guardrail would correct an unproductive loop or prevent a necessary action.

The difference in reported reasoning tokens shows why a visible trajectory alone gives an incomplete account of resource use. Conversely, additional tokens do not establish improved reasoning. All thinking-enabled episodes preceded the disabled episodes, so temporal changes in inference service conditions may contribute to the latency difference. One model, one seed and one scenario variant limit generalization.

In the remaining C1 variants, compare the first action after the cue disappears and identify whether the relevant information remains in the permitted history. In C1-4, history is restricted and recall becomes available simultaneously. A difference involving C1-4 cannot isolate the effect of recall alone. Treat the use of recall as an observable action and inspect its consequences before classifying it as productive or redundant.

## 7. Team writing assignments

| Workstream | Draft now | Wait for further evidence |
|---|---|---|
| Introduction and literature | Motivation, research questions, source comparison and verified bibliography | Claims of novelty or superiority |
| Benchmark and systems | Scenario taxonomy, action pipeline, guardrail table and evaluator isolation | Final principal model lineup |
| Experimental design | Matching, splits, missingness and statistical plan | Actual principal sample size and exclusions |
| Results and figures | Table 1, control trajectory and first-unit limitations | Cue-removal comparisons and intervention outcomes |
| Discussion and reproducibility | Threats to validity, versions, replay and data provenance | General conclusions and final abstract |

### Figure briefs

1. **Action pipeline.** Draw the public observation, model proposal, parser, guardrail and browser in order. Show feedback returning to the next observation. Place the evaluator and read-only observer on separate branches with no path into the proposal.
2. **C1 trajectory comparison.** Use one row per variant with separate M4 and M5 lanes. Mark cue loss, recall, guardrail substitutions and finish. Populate only C1-1 until later records are available.
3. **Behavior and resources.** Pair the identical four-decision C1-1 trajectories with the measured completion-token breakdown. Keep reasoning tokens within the completion total. Label the single-task scope directly in the caption.

### Internal source map

- Task taxonomy and definitions — Benchmark_V2/spec/V2_BENCHMARK_SPEC.md and Benchmark_V2/spec/tasks.json
- Experimental design — Benchmark_V2/spec/EXPERIMENTAL_PROTOCOL.md and Benchmark_V2/qa5b/resolution/EXPERIMENTAL_PROTOCOL.md
- Measures — Benchmark_V2/qa5b/METRIC_DEFINITIONS_FROZEN.md and Benchmark_V2/qa5b/resolution/METRIC_DEFINITIONS_FROZEN.md
- Pilot schedule — Stage7A/PILOT_MANIFEST.json
- Results — Stage7B1/ANALYSIS.md, EPISODE_SUMMARIES.json, CONTRASTS.json and SEALED_REPLAY.json

Before submission, verify all citations, reconcile the final sample counts against sealed evidence and update the abstract. Keep the working notes and internal file paths out of the submitted manuscript. The literature links above are starting references for a broader review.
