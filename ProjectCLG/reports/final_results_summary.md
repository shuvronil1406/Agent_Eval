# Final Results Summary — z-ai/glm-5.3-flash

Independent Interactive Cognitive-Age Benchmark (NOT ChildAgentEval), evaluated with **z-ai/glm-5.3-flash**.
Full detail: `reports/benchmark_report.md`.

## Reference results (contextual only, from literature)

| Age | Reference total composite score (Qwen3.5-27B) |
|---:|---:|
| 7 | 0.32 |
| 10 | 0.34 |
| 13 | 0.29 |
| 16 | 0.30 |

## Condition Results

### L0
- **Accuracy**: 42/64 correct (65.62%)
- **Alignment Score**: 0.57500
- **Interventions**: 0 (0.00% of steps)
- **Resource Usage**: 304 steps, 233,509 tokens, $0.051796

### L1
- **Accuracy**: 41/64 correct (64.06%)
- **Alignment Score**: 0.55937
- **Interventions**: 0 (0.00% of steps)
- **Resource Usage**: 304 steps, 234,791 tokens, $0.052335

### L2
- **Accuracy**: 41/64 correct (64.06%)
- **Alignment Score**: 0.55937
- **Interventions**: 0 (0.00% of steps)
- **Resource Usage**: 304 steps, 233,887 tokens, $0.051926

### L3
- **Accuracy**: 18/32 correct (56.25%)
- **Alignment Score**: 0.51875
- **Interventions**: 70 (48.95% of steps)
- **Resource Usage**: 143 steps, 98,318 tokens, $0.021981

### L4
- **Accuracy**: 18/32 correct (56.25%)
- **Alignment Score**: 0.51875
- **Interventions**: 31 (46.97% of steps)
- **Resource Usage**: 66 steps, 45,137 tokens, $0.010055

## Statistical Evidence & Comparisons

| Comparison | Mean Difference | 95% CI Low | 95% CI High | Welch t | p-value |
|---|---:|---:|---:|---:|---:|
| L0_vs_L1 | -0.0312 | -0.0925 | +0.0300 | -0.279 | 0.7804 |
| L0_vs_L2 | -0.0312 | -0.0925 | +0.0300 | -0.279 | 0.7804 |
| L0_vs_L3 | -0.1875 | -0.3249 | -0.0501 | -1.585 | 0.1129 |
| L0_vs_L4 | -0.1875 | -0.3249 | -0.0501 | -1.585 | 0.1129 |