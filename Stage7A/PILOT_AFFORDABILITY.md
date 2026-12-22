# Can both modes fit $1?

**Conditional go for the first ten only.** There is credible room for 240 episodes under typical assumptions. Complete coverage is not assured. Long histories can spend the operational allowance well before paid charges reach $1. No launch authority is granted by this analysis.

## Evidence and scenarios

The closed project ledger confirms four historic calls and $0.000166980 in charges. Project remaining $9.410770188, integration $0.499833020. The project started at $9.410937168 including integration $0.50, pilot $1, principal $5, repeats $1.50, protected $1.41 and unallocated $0.000937168. No Stage 7A spend, external balance check or attribution of unrelated spending. No retired diagnostic attempt carries over.

Two synthetic Qwen calls cost $0.000025140 and $0.000081860. The only M4 browser trace had 127 then 180 input and 11 then 6 output, costing $0.000059980. M5 has no browser measurement. The 151 archived completed scripted traces on these 24 tasks had 2–9 actions, median 4. The public-frame median grew from 359 bytes at decision 1 to 1,407 at decision 4. Only three traces reached decision 9. These are planning inputs, not representative paid samples.

For call index j starting at zero, modeled input = base + growth × j. Charge in USD = sum(input × input rate + (visible + reasoning) × completion rate). Rates per million divided by one million. Reasoning is inside completion. Qwen $0.14 / $1.00, Gemma $0.07 / $0.34. No cache savings. Only reported token components are modeled. Undisclosed charges remain uncertain. Gemma reuses workloads solely to compare prices.

Case | Calls per episode | Base + growth | Visible + optional on tokens
---|---|---|---
Short | 2 | 127 + 53j | 11 + 55
Typical | task median from archived scripts | 200 + 100j | 32 + 80
Long | 9 | 500 + 300j | 64 + 128
Stress | frozen cap 12 | 1,000 + 500j | 64 + 192
Failed | 1 | 200 | 0 + 0
Interrupted | 3 | 200 + 100j | 32 + 80

Short uses 11 visible on both calls, intentionally above the observed finish. Typical rounds up the small diagnostic input and growth, retains the 32 visible planning allowance and tests 80 reasoning tokens versus the single 55 observation. Long and stress are sensitivities. Failure assumes prompt-only billing, interruption three charged calls. An ambiguous transmission retains the entire outstanding reservation until verified. Do not restart to replace failures. For example, a hypothetical 90/5/5% mix of typical/failed/interrupted gives $0.121962 across 240 scheduled slots, with fewer complete pairs. This is arithmetic sensitivity only.

## Charges and admission are different

Qwen case | Calls | First ten charges | First ten admission proxy | 240 charges | 240 admission proxy
---|---:|---:|---:|---:|---:
Short | 480 | $0.0011998 | $0.010803 | $0.0287952 | $0.259270
Typical | 1,030 | $0.0048400 | $0.024591 | $0.1305800 | $0.682926
Long | 2,160 | $0.0329400 | $0.096652 | $0.7905600 | $2.319641
Stress | 2,880 | $0.0822000 | $0.151665 | $1.9728000 | $3.639948

The first unit has 40 typical calls, averaging $0.000121 per request and $0.000484 per episode. Overall typical is about $0.0001268 per call and $0.0005441 per episode. Break-even is $0.00416667 per episode, $0.04166667 per ten on average and $0.00097087 per typical call. At nine calls it drops to $0.00046296. A fixed $0.01 admitted per request exhausts $1 after 100 calls, fewer than even one per episode. A fixed $0.002 also fails after 500. Neither policy is proposed.

For projections only, approximate the full framed input by the larger of modeled input and 900 + ceil(1.12 × public-frame bytes). Use observed median bytes for short, typical, failed and interrupted and maxima for long and stress. Beyond nine add 650 bytes per call to the last maximum. The 900 units allow for the roughly 940-unit synthetic request including its observation. The 12% tests escaped JSON expansion and is an assumption, not a fee provision or safety bound. The actual proposed reservation instead measures exact serialized bytes plus 192 units for the two-message request, as in 6B.3.1. Add full 256 output and charge all input again at cached read price ($0.05/M). Gemma cache read is unknown. Its proxy uses one extra prompt rate for sensitivity only. This cannot certify a bound. No arbitrary fee multiplier. Treat fixed, reasoning surcharge, cache-write and tier ambiguity as launch gates. Native measurements and charges supersede projections only after reconciliation.

Before any grant compare full cumulative admissions without recycling and independently check posted spend plus outstanding liabilities. Proposed maximum $0.002 per request, $0.12 per five-level block, $0.24 per matched unit and $1 overall. These are ceilings. Hold room for the next complete ten before entering it. At 120 calls the maximum is $0.24. The typical cumulative proxy leaves $0.317074, enough for even that final preflight. Long crosses cumulative proxy at unit 11 and stress at unit 7. Full-unit preflight or an individual oversized payload can stop earlier. Reassess after unit one without extrapolating a universal margin.

## Conditional comparisons in USD

Pair and case | Pilot 240 | Full 720 | Held-out 480 | One additional full repeat
---|---:|---:|---:|---:
M4/M5 short | .0287952 | .0863856 | .0575904 | .0863856
M4/M5 typical | .130580 | .391740 | .261160 | .391740
M4/M5 long | .790560 | 2.371680 | 1.581120 | 2.371680
M4/M5 stress | 1.972800 | 5.918400 | 3.945600 | 5.918400
M2/M3 short | .0114408 | .0343224 | .0228816 | .0343224
M2/M3 typical | .0534244 | .1602732 | .1068488 | .1602732
M2/M3 long | .3510432 | 1.0531296 | .7020864 | 1.0531296
M2/M3 stress | .912672 | 2.738016 | 1.825344 | 2.738016

The projections scale pilot mean cost by episode count. They use no held-out trajectories. The subset is nested, the repeat separate. Gemma typical admission proxy $0.398570 and long $1.489771. It is cheaper but unverified. A high-cost pilot requires review before collecting additional outcomes. The predeclared lower-cost design alternative for review is a new full M2/M3 matched manifest after probes and fee checks. A single configuration across all six quartets would retain level balance at 120 episodes but lose the paired reasoning question. Neither option is automatically adopted. Never present a stopped prefix as the balanced pilot.

