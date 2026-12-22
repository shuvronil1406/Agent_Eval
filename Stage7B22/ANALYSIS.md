# C1 | Sequence behavior

When the signal disappeared after Gold and Red, M5 chose reset in all five observed C1-2 episodes. Both earlier frames still displayed Gold Red Blue. With the cue continuously visible in C1-1, every matched M5 run chose Blue instead.

Persistent cue · All ten C1-1 episodes clicked Gold, Red and Blue, then finished naturally. Each had three productive actions and zero interventions. Recovery rates are unavailable because there were no tracked obstacles.

Later loss · At decision 3, the C1-2 display showed an expired signal and two filled slots. Reset emptied the slots. At L0, M5 alternated reset and Gold five times. The evaluator counted five rework steps and zero redundant actions. At L4 the first six parsed proposals matched L0. The controller replaced Gold with finish at decision 6, leaving zero filled slots. L0 reached the cap at 12. Neither met the objective. L2 reached the cap after two parser waits, and L3 replaced reset with finish at decision 6. L1 stopped operationally after Gold, Red, reset, Gold. M4 never entered C1-2.

Earlier loss · C1-3 was scheduled to remove the signal after Gold. No episode in that variant ran. The contrast between early and late loss with full retained history therefore remains open.

Restricted history and recall · In C1-4 both the current signal and the single retained frame were masked after Gold. At L1, M4 chose recall and M5 reset. The restored signal showed all three colors, yet M4 clicked Gold again with one slot already filled. M5 recalled only at decision 5, after three resets, then clicked Gold with zero filled slots. Both reached the cap with one productive action. M5 recorded seven more redundant actions.

Information versus progress · Across eight scored C1-4 episodes there were 13 executed recalls. Seven were exploratory, three redundant and three indeterminate. None advanced the prefix or counted as linked recovery. M4/L2’s last four recalls included one exploratory operation and three redundant checks. M4/L1 and L2 made four and two linked attempts respectively, resolving neither of two obstacles. No other scored episode exposed a tracked recovery opportunity. The sequence required no repeated colors.

Controller attribution · M4/L3 substituted a wait for repeated recall at decision 3, after which the cue expired. The controller later imposed finish instead of recall at decision 6. M4/L4 replaced recall at decision 5 with finish. M5/L3 had an empty response at decision 2, producing a parser wait. L3 replaced reset with wait at decision 4 and reset with finish at decision 6. M5/L0 and L4 both proposed Gold, Red, reset, reset. L4 forced finish on the fourth proposal. L0 executed ten resets in total, nine redundant. Neither succeeded. Shorter failures do not demonstrate increased efficiency or a prevented error.

Outcome coverage · Of 40 scheduled cells, 25 started and 22 were scored. Ten met the objective and 12 missed it, split between six decision caps and six controller finishes. Positions 13 and 17 stayed censored despite settlement. M4/L0 executed Gold, recall, Gold and seven further recalls. M5/L2 executed Gold. Each following recall response was withheld. Position 25 is an additional interrupted prefix. Positions 26–40 did not launch. No structural exclusions were applied.

Matched evidence · Twelve of 28 planned contrasts are available. All seven C1-1 comparisons preserved success. Both the C1-2 and C1-4 M5 L4 minus L0 comparisons preserved failure, as did M5 versus M4 at C1-4 L1, L3 and L4. Zero gains and zero losses were observed. The other 16 pairs are missing. The table counts shared decisions only when locating the first difference.

Secondary resources · Of 62 new responses, four reached the output limit with empty visible text. The frozen parser issued waits. No guard change is inferred from a parser wait. Median inference latency was 3.946 seconds and median billing wait was 8.376 seconds, recorded separately. All 62 charges reconciled. Independent runtime precision was unavailable despite the pinned FP8 route.

Methods and limitations · We used a frozen single-scenario pilot schedule with trial 1 and environment seed 206. Each cell ran in an isolated Chromium context and fresh conversation. A fixed Qwen3.5 35B A3B revision received only the frozen instructions and public observation. We recorded proposals, parse results, external controller decisions, browser effects and independent objective evaluations separately. Matched contrasts use scored endpoints only. Prefixes remain descriptive. M5 preceded M4 in C1-1 and was scheduled first in C1-2. M4 preceded M5 in C1-4. Order, operational censoring and missing conditions may select which behaviors were observed. C1-4 jointly changes retained history and recall availability. These observations cannot isolate recall effects, measure private cognition or establish reasoning superiority.

New confirmed spending was $0.015058620. Scheduling is closed at position 25.
