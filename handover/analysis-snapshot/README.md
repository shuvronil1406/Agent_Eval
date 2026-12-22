# Existing offline analysis snapshot

These CSV and JSON files are unchanged copies from the fourth local draft build, under PrincipalResults/Paper_Assets/Qwen_Trial1/v4/Analysis and v4/Audit/checks.csv. The [archived analysis code](../../PrincipalResults/Paper_Assets/Qwen_Trial1/Analysis/build.py) requires withheld raw event trees. Do not run that build as a clone check. It was interrupted during paper preparation. This directory has no finished paper.

Use [episodes.csv](episodes.csv) for endpoint and prefix status, [decisions.csv](decisions.csv) for the recorded action pipeline and [requests.csv](requests.csv) for latency and usage. Keep the scored filter for behavioral endpoints. [pairs.csv](pairs.csv), [matched.csv](matched.csv), [strata.csv](strata.csv) and [clusters.json](clusters.json) are derived files. [checks.csv](checks.csv) records local comparisons. They are supplementary and do not supersede the [trial export](../../PrincipalResults/qwen3.5-35b-a3b/FINDINGS.md).

The adherence eligibility reconstruction was provisional. Do not quote it as a frozen denominator. Keep nonterminal dispatches separate from raw labels and the unnecessary-wait adjustment. In particular, parser failures can precede controller finishes. Prefixes lack terminal outcomes even when their operational cost is known.
