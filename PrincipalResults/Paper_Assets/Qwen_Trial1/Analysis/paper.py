title='Agent_Eval: Behavioral Efficiency and Guardrail Interference in Qwen3.5-35B-A3B Agents'
sources=[('Design','Benchmark_V2/spec/V2_BENCHMARK_SPEC.md'),('Scoring','Benchmark_V2/spec/SCORING_SPECIFICATION.md'),('Experimental protocol','Benchmark_V2/spec/EXPERIMENTAL_PROTOCOL.md'),('Scientific amendment 2.3.0','Benchmark_V2/qa5b/resolution/EXPERIMENTAL_PROTOCOL.md'),('Behavioral metrics 2.2.2','Benchmark_V2/qa5b/METRIC_DEFINITIONS_FROZEN.md'),('Interpretation 1.0.0','Benchmark_V2/qa5b/resolution/METRIC_DEFINITIONS_FROZEN.md'),('Qwen trial 1 executed methods','PrincipalResults/qwen3.5-35b-a3b/METHODS.md'),('Generation budget validation','TokenBudgetV1/REPORT.md'),('Transport history','PrincipalResults/qwen3.5-35b-a3b/TRANSPORT.md'),('Execution implementation','Benchmark_V2/runner.py')]
write(M/'references.bib','\n\n'.join('@misc{local%d,\n title={{Agent Eval V2: %s}},\n note={Local project record, %s}\n}'%(i,t,tex(p)) for i,(t,p) in enumerate(sources,1)))
write(M/'citation-gaps.md','''# Literature review before submission

Only project records were available for this offline synthesis. The paper makes no priority claim. Locate and verify primary sources for each area before external circulation.

- Browser agent benchmarks and reproducible environment reset. Compare what constitutes a task, observation and terminal state.
- Inference-time guardrails and loop detection. Distinguish action replacement from model training.
- Process evaluation, recovery and the cost of successful trajectories. Compare definitions and exposure denominators.
- Reasoning-token accounting, model and provider documentation. Confirm supported settings for the archived revision.
- Missing potential outcomes, clustered resampling with few clusters and sensitivity analysis. Check statistical interpretation with a methods reviewer.
- Insert authorship, affiliations, funding and disclosures only after confirmation.
''')
pages=[]
def add(h,body,fig=None,tableid=None):pages.append((h,body.strip(),fig,tableid))
add('Abstract',"""A controller that stops repeated actions may end a stalled search or prevent a necessary step. We examined this distinction in a single trial of Qwen3.5-35B-A3B on 72 browser tasks under two reasoning settings and five external controller levels. Of 720 assignments, 665 produced scored endpoints. The primary held-out comparison matched the strongest controller (L4) with passthrough (L0) within each mode.

Among 44 available reasoning-off pairs, L4 averaged 2.95 fewer decisions, 1.14 fewer redundant operations and 0.43 fewer productive operations. Among 41 reasoning-on pairs, the corresponding reductions were 1.51, 0.59 and 0.22. Across the 85 observed pairs, six changed from an unmet to a met objective and fourteen changed in the opposite direction. Eleven planned pairs lacked an endpoint. Neither mode supported the complete dimension-balanced estimate.

The same repeat rule interrupted required charging and cut short redundant scheduling attempts. Length limits generated a separate failure pattern. All 96 truncated responses failed parsing, with 82 concentrated in spatial navigation. The results support distinguishing removed work, premature stopping and parser recovery when describing efficiency.

Keywords: browser agents, action repetition, external controllers, paired observations, censoring

## 1. Introduction

A repeated click can be an error, a retry after a service interruption or the next unit of a multi-step operation. A controller sees the action history before it can know what would happen next. Its decision can reduce the number of operations while also changing the agent's opportunity to finish. A short trajectory therefore needs a behavioral explanation alongside its cost.

We study how this distinction appears in a fixed benchmark [1, 2]. The contribution is an event-level reconciliation of proposals, controller decisions and task consequences, paired comparisons that retain restricted tasks, and a trace analysis of situations in which the same rule has different implications. We limit inference to one model route and one scheduled trial.""")
add('2. Research questions and benchmark',"""The design crosses each task with all ten mode-level cells. Four variants form a scenario. Each dimension contributes two held-out scenarios and one previously exposed to the pilot. All principal episodes were fresh. The 48 held-out tasks supply the primary population [3, 4].

RQ1 asks how L4 versus L0 relates to redundant and productive operations, repetition and stopping. RQ2 asks when shorter traces preserve progress or coincide with loss or recovery. RQ3 compares visible behavior, resources and valid actions between modes. RQ4 examines task variation, structural restrictions and missingness. RQ1 and the unconditional population follow the primary plan. Intermediate levels and mode contrasts are secondary. Conditioning on shorter traces, exposure or examples is post hoc.""",1,1)
add('3. Related work and methods',"""### 3.1 Local research context

The benchmark design treats task execution as a sequence of observable state changes [1]. The scoring specification separates progress from the terminal predicate [2]. The scientific amendment narrows planning and adaptation claims, particularly when a task can be completed without encountering a challenge [4]. We use its distinctions between exposure, recognition evidence and verified correction [5, 6]. This local comparison leaves external literature coverage open. We make no novelty or cross-benchmark claims.

### 3.2 Budget, assignment and execution

The earlier pilot used 256 generated tokens. A separate sensitivity exercise selected 2,048 as the smallest tested allowance with twelve nonblank, valid actions and no length stops on twelve fixed contexts [8]. Those selected contexts did not establish a general bound on truncation. Neither exercise enters this cohort. Differences between studies cannot be attributed to budget alone.

The archived design proposed a larger model comparison. Actual execution covered Qwen alone [7, 9]. Compatibility evidence comprised 22 verified measurements and two operational gaps under an amended gate. Compatibility and transport probes were excluded. The principal schedule fixed task variants, seed, mode and level. Collection used up to five workers, with staggered dispatch, independent settlement, pauses and fresh sessions. No interrupted endpoint was replaced.

The environment reset between assignments. Its public observation and history informed a proposal. The parser supplied a recovery action when necessary. A separate controller evaluated the candidate. The environment then dispatched the chosen action and logged state transitions. Scoring used recorded predicates independently of the proposal. Neither the concealed reasoning process nor the consequence of an unexecuted proposal is observable [2, 10].""",None,2)
add('3.3 Measurement and identification',"""We linked events by episode and decision, verified the event chains, and compared archived summary values with independently counted events. All actions through termination count toward episode length. Finish is excluded from operation shares. A trigger, a parser recovery and an obstacle can refer to the same decision. Their frequencies cannot be added to obtain a partition.

We matched on task realization and trial, fixing mode for controller contrasts and fixing level for reasoning contrasts. Differences use comparison minus base. Relative savings divide the paired total reduction by the paired base total. Zero denominators remain unavailable. Interrupted prefixes supply resource evidence alone.

The prespecified estimator gives four variants equal weight in each scenario, two held-out scenarios equal weight in each dimension and six dimensions equal weight [3, 4, 7]. It excludes an incomplete stratum from estimation without reallocating its weight. Joint resampling uses whole scenario IDs within dimensions, seed 201217 and 10,000 draws. Percentile intervals and dimension-balanced leave-one-out ranges require complete coverage. No contrast qualified. We present available pairs and worst-case binary bounds with each observed endpoint fixed. These bounds represent missing information, not sampling uncertainty.""",None,3)
add('4. Results: fewer actions and less progress',"""In M4, 44 of 48 held-out pairs contributed to the primary description. L4 used 47.4% fewer decisions in aggregate. The corresponding figure in 41 M5 pairs was 28.4%. Mean productive counts fell in both modes. Premature finishes increased by 25.0 and 22.0 percentage points respectively. The reduction in redundant activity varied sharply by dimension (Figure 2).

Pooling available pairs descriptively gives 0.87 fewer redundant and 0.33 fewer productive operations per pair. Of 85 pairs, 48 met the objective at both levels, 17 missed at both, six gained and fourteen lost. The four excluded structurally restricted pairs in the sensitivity analysis contained three losses. Removing them narrows the observed loss imbalance but changes the target population (Table 4).

### 4.1 Shorter trajectories

In a post hoc subset of 38 pairs with fewer L4 decisions, productive counts fell in 16, stayed equal in 21 and rose in one. Resolved obstacle counts fell in seven and rose in one. An additional forced premature finish occurred in 27. These conditional counts reflect different opportunities to encounter an obstacle. They cannot estimate prevented recoveries.""",2,4)
add('4.2 Repetition and termination',"""Across 665 scored episodes, 3,483 dispatches included 597 finishes and 2,886 nonterminal actions. The agent proposed identical consecutive actions in 791 of 2,694 valid pairs. After dispatch, 661 of 2,818 adjacent pairs repeated. Alternation occurred in 87 of 1,467 valid proposal windows and 110 of 1,584 execution windows. The streams differ in eligibility and include different actions.

Of the adjacent execution repeats, 62 were productive and 264 redundant under the wait adjustment. All 36 adjacent pulse repeats in F1 advanced charging. L4 eliminated adjacent repeats in this trial, but its eight F1 episodes contained only eight productive pulses compared with twenty under L0. The marginal means in Figure 3 can also shift because interrupted cells differ across levels.

A terminal predicate was met in 461 scored episodes. Of 482 episodes reaching it at least once, 420 finished appropriately and 21 later ended without it. All 21 reversals arose in F3, the export and stopping scenario. We counted 224 non-finish decisions after first attainment. Some later actions can be informative verification, so this count is an upper bound on potential extra work rather than a waste measure.""",3,6)
add('4.3 Reasoning and executable actions',"""Among 198 held-out mode pairs, M5 recorded 46 gains, 16 losses and 136 ties, with 42 missing. Its mean differences were +0.44 productive and -0.09 redundant operations. In fresh pilot-exposed cells the corresponding differences were -0.01 and -0.03 with three gains, eight losses, 105 ties and four missing. The scenario sets differ. They do not estimate the effect of prior exposure.

M4 had 1,870 parsed actions from 1,870 replies. Of 1,771 M5 replies, 1,671 parsed, 96 failed and four lacked a parser event. All 96 failures reached the generation ceiling. They occurred in 26 episodes, including two interrupted episodes. In A3 alone, M5 used 162 decisions versus 123 for M4 and recorded 53 versus 56 productive operations. A fallback wait after invalid output is not evidence of a chosen delay.

M5 generated 389.6 tokens per reply on average versus 9.8 for M4. Median request latency was 2,156 versus 984 ms. Billing and pacing are separate. The provider reported reasoning tokens but no direct count of visible tokens.""",4,5)
add('4.4 Matched cases and recovery',"""We chose two contrasting traces after observing the data. Both show a repeat trigger at L4, with one redundant and one productive continuation observed at L0. In scheduling, L0 issued ten redundant B1 clicks after an initial blocked attempt. L4 replaced the next B1 with finish. Both trajectories ended without the objective. In charging, L0 needed three pulse actions. L4 replaced the second pulse with finish. L3 inserted waits at steps two and four of P1-F1-3-M5-L3, allowing three pulses before finish. These are observed alternatives, not counterfactual outcomes.

A second scheduling pair illustrates prior divergence. P1-B2-2-M5-L0 reached its goal on step four. P1-B2-2-M5-L4 proposed C1 twice and stopped at step two. Even within the same task, one cannot assume the trajectories would have converged.

### 4.5 Recovery and delay

Of 236 active obstacle IDs, 129 resolved and 107 remained open. Of the open IDs, 51 lacked a linked attempt. The 365 corrective links need not correspond to distinct decisions. There were no superseded IDs. E2 accounted for 24 resolutions among 30 obligations. Its cooldown variant had ten required waits and ten resolutions. The burst variant had six resolutions in ten exposures. P1-E2-4-M5-L1 saved on steps one, two, four and six. Only the fourth save advanced the objective. The two intervening waits were recovery delays, with no evidence that they caused recovery.""",5)
add('5. Discussion',"""A repeat detector has no direct test of whether a new unit of work is required. The same substitution removed unchanged scheduling actions and interrupted a sequence that needed a second pulse. The differences in observed action counts should therefore be read alongside lost productive steps and the type of termination. The six-decision ceiling adds a second mechanism at L3 and L4. This trial cannot isolate the effect of the repeat rule from that ceiling.

The six dimensions reveal different measurement problems. In A3, truncation complicated interpretation of navigation. In B1, 31 scored releases succeeded, while eight premature controller finishes occurred across the two longer variants. In C1, the persistent cue variant reached the goal in all ten episodes. No disappearing-cue variant ended with the goal met. Five of ten episodes in C1-4 used recall, with ten recall actions in total. This does not establish an internal memory mechanism.

In D2-4, all ten scored traces deferred when neither source supplied the necessary evidence. Information gathering also continued beyond useful evidence in other variants. P1-D2-1-M4-L1 repeated Registry, consulted Panel and reached the goal on Ship, then attempted Ship again. In E1, ten scored assignments began with a known outage. The fifteen scored assignments with triggered outages all encountered the change, leaving no observed successful bypass before exposure. Ten normal assignments offered no outage challenge. Five triggered assignments were interrupted and remain outside this calculation.

Changing policy in E3 yielded 29 tracked resolutions. Together E1 and E3 supplied 44 triggered changes and 49 decisions of observed lag to a subsequent milestone, with no unresolved change lag among scored traces. A preparatory step can be a milestone. In F3, an apparently completed export could be lost through continued action. These differences explain why terminal status, corrective action and goal-directed work require separate measurements.

### 5.1 Limitations and threats to validity

Only nine M4 and eight M5 primary scenario quartets were complete. Only six quartets had both modes complete. Missing observations concentrate in scheduling. Operational interruptions can preferentially spare short traces. Fixed task order, network migration and changes in streaming and supervision confound comparisons across execution periods. The controller can alter whether an adverse event becomes observable. Matching reduces some task heterogeneity but does not establish exchangeability.

The single trial supplies no within-task replication. The pinned route, decoding settings and shared ceiling limit transfer to other configurations. Productive navigation markers can include detours. Rule flags cover explicit coded conditions only. The unobserved alternative to a controller substitution remains unknown.""")
add('6. Ethics, reproducibility and conclusion',"""The study used local benchmark tasks with no human participant data in the analysis. Model output was evaluated in isolated environments. This package contains sanitized derived actions, aggregate usage and source hashes. It omits credentials, raw account replies, machine paths and concealed reasoning. Release of underlying traces would require a separate review of task exposure and permissions.

The offline rebuild checks all covered export hashes, event-chain links and available seals, recreates all pairings and compares the results with the original summaries. The four unsealed prefixes are evidence of interrupted work only. The archive retains both raw scoring classes and the separate treatment of unnecessary waits. Table 12 and the audit describe boundary conditions. All numbered figures and tables have editable data companions.

The most consistent observation is a trade-off in the type of work removed. L4 coincided with fewer redundant and fewer productive actions in both held-out mode comparisons. A repeat could be a useful unit of work, and a wait could originate from failed parsing. The evidence supports reporting the mechanism of shorter execution alongside its length. Incomplete strata and one trial preclude a general performance claim.

### References

The following numbered local records document the analysis. External literature verification remains an editorial requirement.

"""+'\n\n'.join(f'[{i}] {t}. {Path(p).name}.' for i,(t,p) in enumerate(sources,1)))
for idx,tit,body in [
(6,'Coverage and execution order','Twenty-seven of the first 35 assignments were interrupted versus 28 of 685 later assignments. Seven disconnects occurred among the first 112 sends and none among the next 3,541. The task mix and the transport implementation also changed. This is a descriptive window comparison.'),
(7,'Distributions and measured outcomes','Of the scored episodes, 68 reached the decision cap. The discrete curves show how similar means can conceal a concentration at the limit. Repeated levels on one task contribute dependent observations.'),
(8,'Controller decisions and adherence','Of 218 non-allow evaluations, 117 substituted finish and 101 substituted wait. Of 139 premature finishes, 101 came from controllers. We observed 201 flags across 108 episodes and 394 unsuccessful dispatches. Task-level rule support supplies a proxy denominator only.'),
(9,'Waiting and adaptation opportunities','Only 10 of 457 waits were required by the environment. Another 13 were compatible with controller spacing, 21 were recovery delays and 10 were avoidable. The remaining 403 were indeterminate. A delay category does not identify the agent’s intention.'),
(10,'Variant-level action patterns','The four variants change task demands within each scenario. Higher event totals may arise from longer episodes. Empty cells have no scored observation and supply no evidence about repetition.'),
(11,'Timing and usage','Providers reported 669,504 reasoning tokens for M5. The remainder of the output total cannot be interpreted as a direct visible-token count. Environment dispatch latency among scored actions had a median of 19.3 ms and a 95th percentile of 38.9 ms.'),
(12,'Robustness and traceability','Known endpoints remain fixed when bounding missing binary outcomes. The lower bound assigns the least favorable value to each unknown endpoint and the upper bound assigns the most favorable. Structural sensitivity removes exhausted pairs only.')]:
 add('Supplement S%d. '%(idx-5)+tit,body,idx,{6:10,7:7,8:8,9:9,10:11,11:12}.get(idx))

import base64
latex=[r"""\documentclass[10pt,letterpaper]{article}
\usepackage[margin=0.78in]{geometry}
\usepackage{graphicx,booktabs}
\newsavebox{\gridbox}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\setlength{\emergencystretch}{2em}
\raggedbottom
\begin{document}
"""]
htmlhead="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'"><title>"""+title+"""</title><style>body{max-width:850px;margin:auto;padding:3vw;color:#172e42;font:18px/1.52 Georgia,serif}h1{font-size:2em;line-height:1.14}h2,h3,small{font-family:Arial,sans-serif;color:#124d68}h2{border-top:2px solid #008076;padding-top:1em}img{width:100%}a{color:#14536f}table{width:100%;font:14px/1.42 Arial;border-collapse:collapse}td{padding:5px;border-bottom:1px solid #c3d0d6}tr:first-child{font-weight:bold;background:#dcebea}.scroll{overflow:auto}.note{font:15px/1.4 Arial;color:#435768}p{overflow-wrap:anywhere}section{margin:4em 0}</style>"""
def b64(path):return base64.b64encode(path.read_bytes()).decode()
def render():
 parts=['# '+title];ht=[htmlhead,'<small>AGENT EVAL V2 &nbsp; / &nbsp; RESEARCH MANUSCRIPT &nbsp; / &nbsp; TRIAL 1</small><h1>'+title+'</h1>']
 ht.append('<nav>'+' &nbsp; '.join('<a href="#p%d">%s</a>'%(i,'S'+str(i-8) if i>=9 else str(i+1)) for i in range(len(pages)))+'</nav>')
 for i,(h,b,fi,ti) in enumerate(pages):
  parts.append('## '+h);parts.append(b)
  ht.append(f'<section id="p{i}"><h2>{h}</h2>')
  if i:latex.append(r'\clearpage')
  else:latex.append(r'{\small\scshape Agent Eval V2 \quad / \quad Trial 1 \quad / \quad Research manuscript}\par\medskip{\LARGE\bfseries '+tex(title)+r'\par}\medskip')
  latex.append(r'\section*{'+tex(h)+'}')
  for par in b.split('\n\n'):
   sub=par.startswith('#');par=par.lstrip('# ')
   ht.append(('<h3>' if sub else '<p>')+html.escape(par)+('</h3>' if sub else '</p>'))
   latex.append((r'\subsection*{'+tex(par)+'}' if sub else tex(par)+r'\par'))
  if fi:
   fn,ft,caption,alt=figures[fi-1];fc=f'Figure {fi}. {ft}. {caption}'
   parts.append(f'![{alt}](../Figures/{fn}.png)\n\n'+fc)
   ht.append('<img alt="'+html.escape(alt)+'" src="data:image/svg+xml;base64,'+b64(F/(fn+'.svg'))+'"><p class="note">'+fc+'</p>')
   height=4.55 if fi in [3,7,9,10] else 4.95
   latex.append(r'\par\smallskip{\centering\includegraphics[width=\linewidth,height='+str(height)+r'in,keepaspectratio]{../Figures/'+fn+r'.pdf}\par}{\footnotesize '+tex(fc)+r'\par}')
  if ti:
   tn,_,mt,hx,lt=tables[ti-1]
   parts.append(mt);ht.append(hx);latex.append(r'\input{../Tables/'+tn+'.tex}')
  ht.append('</section>')
 latex.append(r'\end{document}');write(M/'paper.tex','\n'.join(latex));write(M/'paper.md','\n\n'.join(parts));write(M/'paper.html',''.join(ht)+'</html>')
render()
def pdfcompile(folder,stem):
 out=subprocess.run(['pdflatex','--disable-installer','-no-shell-escape','-interaction=nonstopmode','-halt-on-error',stem+'.tex'],cwd=folder,capture_output=True)
 if out.returncode:print(out.stdout.decode(errors='ignore')[-800:]);raise RuntimeError('LaTeX')
 log=read(folder/(stem+'.log')) if False else (folder/(stem+'.log')).read_bytes().decode('latin1')
 print(stem,re.findall('Overfull.*',log)[:10],re.findall('Output written.*',log))
 for ext in ['aux','log']: (folder/(stem+'.'+ext)).unlink(missing_ok=True)
pdfcompile(M,'paper')
summary="""# Qwen trial 1 | Team summary

## What changed when L4 replaced L0?

On the held-out tasks, L4 shortened traces by 2.95 decisions per observed M4 pair and 1.51 per M5 pair. Both productive and redundant actions declined. Six pairs gained the objective, fourteen lost it, 48 met it twice and 17 missed it twice. Eleven pairs lack an endpoint. The missing-outcome bounds include zero in both modes.

## What explains the pattern?

The strongest rule stopped repeated clicks even when another click was necessary. A scheduling loop ended without completion, while a charging trace stopped after one of three necessary pulses. Among 38 shorter pairs, 27 had an additional premature controller finish. This last comparison is descriptive and selected after execution.

## What changes with reasoning?

On 198 held-out mode pairs, reasoning on averaged 0.44 more productive actions and 0.09 fewer redundant ones. Forty-two pairs were missing. Of 1,771 reasoning-on replies, 96 reached the ceiling and failed parsing. Spatial tasks account for 82. The wait after such a failure came from fallback logic.

## Decision for the paper

Report available pairs separately from cluster estimates. Neither mode has complete primary coverage. Keep 55 interrupted assignments out of endpoint estimates and retain their resource records. Review external citations and the rule-eligibility proxy before submission. This one-model trial does not establish an optimal controller.

Evidence: Tables 2-6, Figures 2-5 and 12, and Audit/audit.md. No new inference."""
write(O/'TEAM.md',summary)
write(O/'TEAM.tex',latex[0]+'\n'+'\n'.join((r'\section*{'+tex(x.strip('# '))+'}' if x.startswith('#') else tex(x)+r'\par') for x in summary.split('\n\n'))+r'\end{document}')
pdfcompile(O,'TEAM')

