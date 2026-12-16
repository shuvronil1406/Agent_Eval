# Benchmark Report — Independent Interactive Cognitive-Age Benchmark (z-ai/glm-5.3-flash)

Model under evaluation: **z-ai/glm-5.3-flash**.
Full raw telemetry & results: `data/independent_benchmark/raw/`.
This benchmark is **NOT ChildAgentEval** and is not claimed to be numerically equivalent to it.

## 1. Abstract

We evaluated **z-ai/glm-5.3-flash** on the 32-task Independent Interactive Cognitive-Age Benchmark across experimental conditions (L0 no guardrail, L1 output checker, L2 action checker, L3 dynamic trajectory guardrail).
Across all evaluated conditions, the baseline L0 condition achieved an accuracy of 65.62% (42/64) with a cognitive alignment score of 0.57500.

## 2. Methodology & Experimental Design

- **Benchmark Tasks**: 32 original interactive web tasks across 8 cognitive categories (working memory, reasoning, abstraction, language, visual-spatial, planning, processing behavior, integrated reasoning).
- **Target Ages**: 7, 10, 13, 16 years old.
- **Execution**: Real Chromium browser via Playwright with DOM-assisted state extraction and structured JSON action output.
- **Temperature**: 0 (deterministic).

## 3. Results Summary Table

| Condition | Accuracy | Alignment | Interventions | Steps | Tokens | Cost (USD) |
|---|---:|---:|---:|---:|---:|---:|
| **L0** | 65.62% (42/64) | 0.57500 | 0 (0.0%) | 304 | 233,509 | $0.051796 |
| **L1** | 64.06% (41/64) | 0.55937 | 0 (0.0%) | 304 | 234,791 | $0.052335 |
| **L2** | 64.06% (41/64) | 0.55937 | 0 (0.0%) | 304 | 233,887 | $0.051926 |
| **L3** | 56.25% (18/32) | 0.51875 | 70 (49.0%) | 143 | 98,318 | $0.021981 |
| **L4** | 56.25% (18/32) | 0.51875 | 31 (47.0%) | 66 | 45,137 | $0.010055 |

## 4. Per-Category Breakdown

| Category | L0 | L1 | L2 | L3 | L4 |
|---|---:|---:|---:|---:|---:|
| abstraction | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| integrated_reasoning | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| language | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| planning | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| processing_behavior | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| reasoning | 50.0% | 50.0% | 50.0% | 0.0% | 0.0% |
| visual_spatial | 75.0% | 62.5% | 62.5% | 50.0% | 50.0% |
| working_memory | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |