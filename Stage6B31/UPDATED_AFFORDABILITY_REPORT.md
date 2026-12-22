# Preliminary feasibility | USD

Four real calls including A cost 0.000166980, mean 0.000041745 and median 0.000029990. Total 507 prompt and 96 completion tokens, including 55 reasoning. A cost 0.000025140 and B 0.000081860. The two browser calls cost 0.000028780 and 0.000031200, mean and median 0.000029990. Episode cost 0.000059980 versus expected 0.000381100 and admitted 0.020. Across all calls expected 0.000701580, conservative exposure 0.001802430 and admitted 0.040. Counting serialized bytes and routing metadata as input plus framing overstates these short prompts by roughly 6.9–9.5 times. Keep margins unchanged pending longer-history and other route evidence.

## Illustrations, not forecasts

If each M4 episode repeated the exact two-call cost, one task across L0–L4 would cost 0.000299900, 120 pilot episodes 0.007197600 and 360 full principal episodes 0.021592800. There is no M5 browser sample. Adding the observed B minus A difference to each of two calls gives an illustrative M5 episode of 0.000173420. This sensitivity treats the entire synthetic difference as transferable, which is untested.

Design | Episodes | Two-call illustration | Prior typical | Prior long
---|---:|---:|---:|---:
M4 full | 360 | 0.0215928 | 0.743040 | 3.369600
M4/M5 one task, five levels | 10 | 0.001167 | 0.024480 | 0.101600
Matched pilot | 240 | 0.028008 | 0.587520 | 2.438400
Matched principal | 720 | 0.084024 | 1.762560 | 7.315200
Eight configurations full | 2880 | unavailable | 5.673024 | 25.524288

Matched pilot two-call illustration equals 120 × 0.0002334. Prior typical uses six calls at 2,000 input and 64 visible output plus 128 reasoning for enabled. Long uses ten at 6,000 input, 96 visible and 160 reasoning. Eight-condition totals retain the original provider-specific rates from Stage6B22 and do not transfer Qwen costs to other families. The $5 principal allocation is still below the eight-condition typical scenario. Held-out coverage is nested. No cohort decision, pilot launch or statistical generalization follows from one unusually short episode.
