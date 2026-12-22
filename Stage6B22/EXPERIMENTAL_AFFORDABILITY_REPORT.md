# Affordability | 6B.2.2

Scenario inputs are assumptions, without live calibration. Values in USD use preferred route prices at capture. Each request uses input plus visible and reasoning output. Reasoning is a subset of completion. No separate reasoning term is added to the subtotal. Omitted cache, tier, routing, request and other fees are unresolved. The resulting figures are conditional token subtotals and cannot authorize spending.

Scenario | Requests per episode | Input each | Visible each | Reasoning each for low/on
---|---:|---:|---:|---:
Short | 2 | 600 | 32 | 32
Typical | 6 | 2000 | 64 | 128
Long | 10 | 6000 | 96 | 160
Stress | 12 | 16000 | 128 | 128
Failure | 1 | 2000 | 0 | 0
Interrupted | 4 | 2000 | 64 | 128

Failure assumes prompt billing only. Interrupted assumes four charged calls. A lost response can consume the full reservation. For an episode mix of 90% typical, 5% failed and 5% interrupted, the mix column weights those three cases once without replacement. No retries. Stress uses the frozen 12-decision ceiling. The final column illustrates 12 × $0.005 per episode if a future research cap matched the diagnostic cap. It is neither a guaranteed bound nor a research approval.

Design | Episodes | Short | Typical | Long | Stress | Failure | Interrupted | Mix | Cap sensitivity
---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
M1 one task L0–L4 | 5 | 0.000270 | 0.002606 | 0.010792 | 0.030950 | 0.000300 | 0.001738 | 0.002448 | 0.300000
M1 full | 360 | 0.019411 | 0.187661 | 0.777024 | 2.228429 | 0.021600 | 0.125107 | 0.176230 | 21.600000
M1 screen | 90 | 0.004853 | 0.046915 | 0.194256 | 0.557107 | 0.005400 | 0.031277 | 0.044058 | 5.400000
M1 pilot unit | 120 | 0.006470 | 0.062554 | 0.259008 | 0.742810 | 0.007200 | 0.041702 | 0.058743 | 7.200000
M1 held out | 240 | 0.012941 | 0.125107 | 0.518016 | 1.485619 | 0.014400 | 0.083405 | 0.117487 | 14.400000
M2 one task L0–L4 | 5 | 0.000529 | 0.004853 | 0.022632 | 0.069811 | 0.000700 | 0.003235 | 0.004564 | 0.300000
M2 full | 360 | 0.038074 | 0.349402 | 1.629504 | 5.026406 | 0.050400 | 0.232934 | 0.328628 | 21.600000
M2 screen | 90 | 0.009518 | 0.087350 | 0.407376 | 1.256602 | 0.012600 | 0.058234 | 0.082157 | 5.400000
M2 pilot unit | 120 | 0.012691 | 0.116467 | 0.543168 | 1.675469 | 0.016800 | 0.077645 | 0.109543 | 7.200000
M2 held out | 240 | 0.025382 | 0.232934 | 1.086336 | 3.350938 | 0.033600 | 0.155290 | 0.219085 | 14.400000
M3 one task L0–L4 | 5 | 0.000638 | 0.006158 | 0.025352 | 0.072422 | 0.000700 | 0.004106 | 0.005783 | 0.300000
M3 full | 360 | 0.045907 | 0.443405 | 1.825344 | 5.214413 | 0.050400 | 0.295603 | 0.416364 | 21.600000
M3 screen | 90 | 0.011477 | 0.110851 | 0.456336 | 1.303603 | 0.012600 | 0.073901 | 0.104091 | 5.400000
M3 pilot unit | 120 | 0.015302 | 0.147802 | 0.608448 | 1.738138 | 0.016800 | 0.098534 | 0.138788 | 7.200000
M3 held out | 240 | 0.030605 | 0.295603 | 1.216896 | 3.476275 | 0.033600 | 0.197069 | 0.277576 | 14.400000
M4 one task L0–L4 | 5 | 0.001160 | 0.010320 | 0.046800 | 0.142080 | 0.001400 | 0.006880 | 0.009702 | 0.300000
M4 full | 360 | 0.083520 | 0.743040 | 3.369600 | 10.229760 | 0.100800 | 0.495360 | 0.698544 | 21.600000
M4 screen | 90 | 0.020880 | 0.185760 | 0.842400 | 2.557440 | 0.025200 | 0.123840 | 0.174636 | 5.400000
M4 pilot unit | 120 | 0.027840 | 0.247680 | 1.123200 | 3.409920 | 0.033600 | 0.165120 | 0.232848 | 7.200000
M4 held out | 240 | 0.055680 | 0.495360 | 2.246400 | 6.819840 | 0.067200 | 0.330240 | 0.465696 | 14.400000
M5 one task L0–L4 | 5 | 0.001480 | 0.014160 | 0.054800 | 0.149760 | 0.001400 | 0.009440 | 0.013286 | 0.300000
M5 full | 360 | 0.106560 | 1.019520 | 3.945600 | 10.782720 | 0.100800 | 0.679680 | 0.956592 | 21.600000
M5 screen | 90 | 0.026640 | 0.254880 | 0.986400 | 2.695680 | 0.025200 | 0.169920 | 0.239148 | 5.400000
M5 pilot unit | 120 | 0.035520 | 0.339840 | 1.315200 | 3.594240 | 0.033600 | 0.226560 | 0.318864 | 7.200000
M5 held out | 240 | 0.071040 | 0.679680 | 2.630400 | 7.188480 | 0.067200 | 0.453120 | 0.637728 | 14.400000
M6 one task L0–L4 | 5 | 0.000696 | 0.006576 | 0.031440 | 0.098304 | 0.001000 | 0.004384 | 0.006188 | 0.300000
M6 full | 360 | 0.050112 | 0.473472 | 2.263680 | 7.077888 | 0.072000 | 0.315648 | 0.445507 | 21.600000
M6 screen | 90 | 0.012528 | 0.118368 | 0.565920 | 1.769472 | 0.018000 | 0.078912 | 0.111377 | 5.400000
M6 pilot unit | 120 | 0.016704 | 0.157824 | 0.754560 | 2.359296 | 0.024000 | 0.105216 | 0.148502 | 7.200000
M6 held out | 240 | 0.033408 | 0.315648 | 1.509120 | 4.718592 | 0.048000 | 0.210432 | 0.297005 | 14.400000
M7 one task L0–L4 | 5 | 0.001682 | 0.016330 | 0.079824 | 0.252518 | 0.002600 | 0.010886 | 0.015371 | 0.300000
M7 full | 360 | 0.121075 | 1.175731 | 5.747328 | 18.181325 | 0.187200 | 0.783821 | 1.106709 | 21.600000
M7 screen | 90 | 0.030269 | 0.293933 | 1.436832 | 4.545331 | 0.046800 | 0.195955 | 0.276677 | 5.400000
M7 pilot unit | 120 | 0.040358 | 0.391910 | 1.915776 | 6.060442 | 0.062400 | 0.261274 | 0.368903 | 7.200000
M7 held out | 240 | 0.080717 | 0.783821 | 3.831552 | 12.120883 | 0.124800 | 0.522547 | 0.737806 | 14.400000
M8 one task L0–L4 | 5 | 0.001803 | 0.017789 | 0.082864 | 0.255437 | 0.002600 | 0.011859 | 0.016733 | 0.300000
M8 full | 360 | 0.129830 | 1.280794 | 5.966208 | 18.391450 | 0.187200 | 0.853862 | 1.204767 | 21.600000
M8 screen | 90 | 0.032458 | 0.320198 | 1.491552 | 4.597862 | 0.046800 | 0.213466 | 0.301192 | 5.400000
M8 pilot unit | 120 | 0.043277 | 0.426931 | 1.988736 | 6.130483 | 0.062400 | 0.284621 | 0.401589 | 7.200000
M8 held out | 240 | 0.086554 | 0.853862 | 3.977472 | 12.260966 | 0.124800 | 0.569242 | 0.803178 | 14.400000
Five model lines screen | 450 | 0.078048 | 0.732326 | 3.446784 | 10.685952 | 0.108000 | 0.488218 | 0.688905 | 27.000000
Five model lines principal | 1800 | 0.312192 | 2.929306 | 13.787136 | 42.743808 | 0.432000 | 1.952870 | 2.755619 | 108.000000
Five model lines held out | 1200 | 0.208128 | 1.952870 | 9.191424 | 28.495872 | 0.288000 | 1.301914 | 1.837079 | 72.000000
Five model lines repeat full once | 1800 | 0.312192 | 2.929306 | 13.787136 | 42.743808 | 0.432000 | 1.952870 | 2.755619 | 108.000000
Five model lines parent plus repeat | 3600 | 0.624384 | 5.858611 | 27.574272 | 85.487616 | 0.864000 | 3.905741 | 5.511237 | 216.000000
Eight conditions screen | 720 | 0.148622 | 1.418256 | 6.381072 | 19.283098 | 0.192600 | 0.945504 | 1.333336 | 43.200000
Eight conditions principal | 2880 | 0.594490 | 5.673024 | 25.524288 | 77.132390 | 0.770400 | 3.782016 | 5.333342 | 172.800000
Eight conditions held out | 1920 | 0.396326 | 3.782016 | 17.016192 | 51.421594 | 0.513600 | 2.521344 | 3.555562 | 115.200000
Eight conditions repeat full once | 2880 | 0.594490 | 5.673024 | 25.524288 | 77.132390 | 0.770400 | 3.782016 | 5.333342 | 172.800000
Eight conditions parent plus repeat | 5760 | 1.188979 | 11.346048 | 51.048576 | 154.264781 | 1.540800 | 7.564032 | 10.666685 | 345.600000
Qwen pair pilot | 240 | 0.063360 | 0.587520 | 2.438400 | 7.004160 | 0.067200 | 0.391680 | 0.551712 | 14.400000
Qwen pair screen | 180 | 0.047520 | 0.440640 | 1.828800 | 5.253120 | 0.050400 | 0.293760 | 0.413784 | 10.800000
Qwen pair principal | 720 | 0.190080 | 1.762560 | 7.315200 | 21.012480 | 0.201600 | 1.175040 | 1.655136 | 43.200000
Qwen pair held out | 480 | 0.126720 | 1.175040 | 4.876800 | 14.008320 | 0.134400 | 0.783360 | 1.103424 | 28.800000
Qwen pair repeat full once | 720 | 0.190080 | 1.762560 | 7.315200 | 21.012480 | 0.201600 | 1.175040 | 1.655136 | 43.200000
Qwen pair parent plus repeat | 1440 | 0.380160 | 3.525120 | 14.630400 | 42.024960 | 0.403200 | 2.350080 | 3.310272 | 86.400000
Gemma pair pilot | 240 | 0.027994 | 0.264269 | 1.151616 | 3.413606 | 0.033600 | 0.176179 | 0.248331 | 14.400000
Gemma pair screen | 180 | 0.020995 | 0.198202 | 0.863712 | 2.560205 | 0.025200 | 0.132134 | 0.186248 | 10.800000
Gemma pair principal | 720 | 0.083981 | 0.792806 | 3.454848 | 10.240819 | 0.100800 | 0.528538 | 0.744993 | 43.200000
Gemma pair held out | 480 | 0.055987 | 0.528538 | 2.303232 | 6.827213 | 0.067200 | 0.352358 | 0.496662 | 28.800000
Gemma pair repeat full once | 720 | 0.083981 | 0.792806 | 3.454848 | 10.240819 | 0.100800 | 0.528538 | 0.744993 | 43.200000
Gemma pair parent plus repeat | 1440 | 0.167962 | 1.585613 | 6.909696 | 20.481638 | 0.201600 | 1.057075 | 1.489985 | 86.400000

## Design decision
Screening uses variant two in each of 18 scenarios. Pilot uses all variants in A3 B1 C1 D2 E2 F1 and at most two configurations. Held-out 48 tasks are nested in the 72-task principal trial. Never add those costs together. Screening is a separate descriptive dataset, preferably after collection. Quarantine exposed clusters. Pilot-exposed tasks require new episodes. Repeats use new trial IDs and the same environmental seed. Each model line counts once in the five-line illustration. The two Qwen releases share a publisher.

The diagnostic candidate remains M4 then M5. Consider the matched Qwen pair for pilot only after route verification and updated tail forecasts. For a lower-cost matched comparison consider M2/M3. Preserve every level and task in a selected design. Restrict configuration count before reducing paired coverage. Freeze only after pilot, using route stability, usage completeness, price and precision rather than outcomes. Neither the $5 principal nor the $1.50 repeat envelope covers every stress case. The $1 pilot budget is separate. Screening has no dedicated spending approval. Diagnostics never enter any scientific dataset.