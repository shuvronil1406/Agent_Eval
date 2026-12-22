# Conditional estimate only

Proposed route chutes/fp8. For each of four possible calls require a provider-inclusive input bound of 4096 and a combined completion cap of 256. Reject prompts exceeding the bound or lacking verified tokenizer and framing evidence. These are admission requirements, not observed counts.

At the endpoint snapshot, 4096 × $0.00000018 plus 256 × $0.0000015 gives $0.001121280. Conservatively adding 4096 cache reads at $0.000000045 gives $0.001305600 per call and $0.005222400 over four. This overestimates read charges when discounted cache pricing replaces the regular rate. Reasoning already within completion is counted once.

No fixed fee, write rate or separate reasoning surcharge was quoted. Their absence cannot certify zero. Consequently an unconditional worst case is unknown. Do not dispatch until all applicable fees, reasoning inclusion and bounds are resolved. Proposed hard ceilings remain $0.005 per call and $0.020 total with zero retries. Stage 6B.1 authority remains $0.
