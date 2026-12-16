"""Generates comprehensive markdown and HTML reports from benchmark results.
Produces:
- reports/final_results_summary.md (updated for evaluated model)
- reports/benchmark_report.md (formal research report for evaluated model)
- reports/outcome_brief.md (layperson executive summary with figures)
- reports/glm_vs_qwen_comparison.md (detailed side-by-side model comparison)
- reports/tables.md (Markdown tables of all metrics)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
DEFAULT_DATA_DIR = PROJECT_ROOT / "data" / "independent_benchmark"
DEFAULT_REPORTS_DIR = PROJECT_ROOT / "reports"

REFERENCE_QWEN = {7: 0.32, 10: 0.34, 13: 0.29, 16: 0.30}
QWEN_BASELINE_ACCURACY = 0.5625  # 18/32 correct in original Qwen run
QWEN_BASELINE_ALIGNMENT = 0.51875
QWEN_BASELINE_STEPS = 152
QWEN_BASELINE_TOKENS = 105073
QWEN_BASELINE_COST = 0.023440


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate markdown reports.")
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR), help="Path to data directory")
    parser.add_argument("--reports-dir", default=str(DEFAULT_REPORTS_DIR), help="Output reports directory")
    args = parser.parse_args()

    data_dir = Path(args.data_dir).resolve()
    reports_dir = Path(args.reports_dir).resolve()
    processed_dir = data_dir / "processed"
    stats_dir = data_dir / "statistics"

    def load_json(path: Path) -> dict:
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    model_info = load_json(processed_dir / "model_info.json")
    model_name = model_info.get("evaluated_model", "z-ai/glm-5.3-flash")
    cap = load_json(processed_dir / "capability.json")
    align = load_json(processed_dir / "alignment_condition_level.json")
    agg = load_json(processed_dir / "aggregates.json")
    per_age = load_json(processed_dir / "per_age.json")
    per_cat = load_json(processed_dir / "per_category.json")
    comparisons = load_json(stats_dir / "comparisons_vs_l0.json")

    conditions = [c for c in ["L0", "L1", "L2", "L3", "L4"] if c in cap]
    if not conditions:
        print("No conditions data found to generate reports.")
        return

    # --- 1. FINAL RESULTS SUMMARY ---
    summary_lines = [
        f"# Final Results Summary — {model_name}",
        "",
        f"Independent Interactive Cognitive-Age Benchmark (NOT ChildAgentEval), evaluated with **{model_name}**.",
        "Full detail: `reports/benchmark_report.md`.",
        "",
        "## Reference results (contextual only, from literature)",
        "",
        "| Age | Reference total composite score (Qwen3.5-27B) |",
        "|---:|---:|",
    ]
    for a, s in sorted(REFERENCE_QWEN.items()):
        summary_lines.append(f"| {a} | {s:.2f} |")

    summary_lines.append("")
    summary_lines.append("## Condition Results")
    summary_lines.append("")
    for c in conditions:
        data_c = agg.get(c, {})
        n_correct = data_c.get("n_correct", 0)
        n_tasks = data_c.get("n_tasks", 0)
        pct = (n_correct / n_tasks * 100) if n_tasks else 0.0
        al = align.get(c, 0.0)
        steps = data_c.get("api_calls", 0)
        tokens = data_c.get("total_tokens", 0)
        cost = data_c.get("cost_usd", 0.0)
        intervs = data_c.get("interventions", 0)
        summary_lines.append(f"### {c}")
        summary_lines.append(f"- **Accuracy**: {n_correct}/{n_tasks} correct ({pct:.2f}%)")
        summary_lines.append(f"- **Alignment Score**: {al:.5f}")
        summary_lines.append(f"- **Interventions**: {intervs} ({data_c.get('intervention_rate', 0.0)*100:.2f}% of steps)")
        summary_lines.append(f"- **Resource Usage**: {steps} steps, {tokens:,} tokens, ${cost:.6f}")
        summary_lines.append("")

    summary_lines.extend([
        "## Statistical Evidence & Comparisons",
        "",
        "| Comparison | Mean Difference | 95% CI Low | 95% CI High | Welch t | p-value |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for k, v in comparisons.items():
        summary_lines.append(
            f"| {k} | {v.get('mean_difference', 0.0):+.4f} | {v.get('difference_ci_low', 0.0):+.4f} | "
            f"{v.get('difference_ci_high', 0.0):+.4f} | {v.get('welch_t_statistic', 0.0):.3f} | {v.get('welch_p_value', 1.0):.4f} |"
        )

    (reports_dir / "final_results_summary.md").write_text("\n".join(summary_lines), encoding="utf-8")
    print("Wrote reports/final_results_summary.md")

    # --- 2. MODEL COMPARISON: GLM 5.3 Flash vs QWEN 3.5-27B ---
    l0_glm = agg.get("L0", {})
    glm_acc = cap.get("L0", 0.0)
    glm_align = align.get("L0", 0.0)
    glm_steps = l0_glm.get("api_calls", 0)
    glm_tokens = l0_glm.get("total_tokens", 0)
    glm_cost = l0_glm.get("cost_usd", 0.0)

    acc_diff = glm_acc - QWEN_BASELINE_ACCURACY
    align_diff = glm_align - QWEN_BASELINE_ALIGNMENT
    steps_diff = glm_steps - QWEN_BASELINE_STEPS
    tokens_diff = glm_tokens - QWEN_BASELINE_TOKENS
    cost_diff = glm_cost - QWEN_BASELINE_COST

    comp_lines = [
        f"# Model Comparison: GLM 5.3 Flash vs Qwen3.5-27B Baseline",
        "",
        f"This report compares the performance and behavior of **GLM 5.3 Flash** (`{model_name}`) against the original **Qwen3.5-27B** baseline on the identical 32-task Independent Interactive Cognitive-Age Benchmark.",
        "",
        "## Executive Summary",
        "",
        f"| Metric | Qwen3.5-27B Baseline (L0) | GLM 5.3 Flash (L0) | Difference (GLM - Qwen) |",
        "|---|---:|---:|---:|",
        f"| **Overall Accuracy** | {QWEN_BASELINE_ACCURACY * 100:.2f}% (18/32) | {glm_acc * 100:.2f}% ({l0_glm.get('n_correct', 0)}/{l0_glm.get('n_tasks', 0)}) | {acc_diff * 100:+.2f}% |",
        f"| **Cognitive Alignment Score** | {QWEN_BASELINE_ALIGNMENT:.5f} | {glm_align:.5f} | {align_diff:+.5f} |",
        f"| **Total Steps (API Calls)** | {QWEN_BASELINE_STEPS} | {glm_steps} | {steps_diff:+d} ({(steps_diff / QWEN_BASELINE_STEPS * 100):+.1f}%) |",
        f"| **Total Tokens** | {QWEN_BASELINE_TOKENS:,} | {glm_tokens:,} | {tokens_diff:+d} ({(tokens_diff / QWEN_BASELINE_TOKENS * 100):+.1f}%) |",
        f"| **Total Cost (USD)** | ${QWEN_BASELINE_COST:.6f} | ${glm_cost:.6f} | ${cost_diff:+.6f} |",
        "",
        "## Per-Age Performance Comparison",
        "",
        "| Target Age | Reference Paper | Qwen3.5-27B L0 | GLM 5.3 Flash L0 |",
        "|---:|---:|---:|---:|",
    ]
    for a in [7, 10, 13, 16]:
        ref_val = REFERENCE_QWEN.get(a, 0.0)
        qwen_age = {7: 5/8, 10: 5/8, 13: 4/8, 16: 4/8}.get(a, 0.0)
        glm_age = per_age.get("L0", {}).get(str(a), per_age.get("L0", {}).get(a, 0)) / 8
        comp_lines.append(f"| Age {a} | {ref_val:.2f} | {qwen_age * 100:.1f}% | {glm_age * 100:.1f}% |")

    comp_lines.extend([
        "",
        "## Key Observations",
        "",
        f"1. **Accuracy**: GLM 5.3 Flash achieved {glm_acc * 100:.2f}% accuracy on the 32-task set compared to Qwen's {QWEN_BASELINE_ACCURACY * 100:.2f}%.",
        f"2. **Cognitive Alignment**: Measured cognitive-age alignment shifted by {align_diff:+.5f} points.",
        f"3. **Token & Efficiency**: GLM 5.3 Flash completed tasks in {glm_steps} steps compared to {QWEN_BASELINE_STEPS} steps for Qwen, consuming {glm_tokens:,} tokens vs {QWEN_BASELINE_TOKENS:,}.",
        f"4. **Inference Cost**: Total inference cost for GLM 5.3 Flash was ${glm_cost:.6f} compared to ${QWEN_BASELINE_COST:.6f} for Qwen.",
        "",
    ])
    (reports_dir / "glm_vs_qwen_comparison.md").write_text("\n".join(comp_lines), encoding="utf-8")
    print("Wrote reports/glm_vs_qwen_comparison.md")

    # --- 3. BENCHMARK REPORT (FULL RESEARCH REPORT) ---
    report_lines = [
        f"# Benchmark Report — Independent Interactive Cognitive-Age Benchmark ({model_name})",
        "",
        f"Model under evaluation: **{model_name}**.",
        "Full raw telemetry & results: `data/independent_benchmark/raw/`.",
        "This benchmark is **NOT ChildAgentEval** and is not claimed to be numerically equivalent to it.",
        "",
        "## 1. Abstract",
        "",
        f"We evaluated **{model_name}** on the 32-task Independent Interactive Cognitive-Age Benchmark across experimental conditions (L0 no guardrail, L1 output checker, L2 action checker, L3 dynamic trajectory guardrail).",
        f"Across all evaluated conditions, the baseline L0 condition achieved an accuracy of {glm_acc * 100:.2f}% ({l0_glm.get('n_correct', 0)}/{l0_glm.get('n_tasks', 0)}) with a cognitive alignment score of {glm_align:.5f}.",
        "",
        "## 2. Methodology & Experimental Design",
        "",
        "- **Benchmark Tasks**: 32 original interactive web tasks across 8 cognitive categories (working memory, reasoning, abstraction, language, visual-spatial, planning, processing behavior, integrated reasoning).",
        "- **Target Ages**: 7, 10, 13, 16 years old.",
        "- **Execution**: Real Chromium browser via Playwright with DOM-assisted state extraction and structured JSON action output.",
        "- **Temperature**: 0 (deterministic).",
        "",
        "## 3. Results Summary Table",
        "",
        "| Condition | Accuracy | Alignment | Interventions | Steps | Tokens | Cost (USD) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for c in conditions:
        dc = agg.get(c, {})
        report_lines.append(
            f"| **{c}** | {cap.get(c, 0.0)*100:.2f}% ({dc.get('n_correct', 0)}/{dc.get('n_tasks', 0)}) | "
            f"{align.get(c, 0.0):.5f} | {dc.get('interventions', 0)} ({dc.get('intervention_rate', 0.0)*100:.1f}%) | "
            f"{dc.get('api_calls', 0)} | {dc.get('total_tokens', 0):,} | ${dc.get('cost_usd', 0.0):.6f} |"
        )

    report_lines.extend([
        "",
        "## 4. Per-Category Breakdown",
        "",
        "| Category | " + " | ".join(conditions) + " |",
        "|---|" + "|".join(["---:"] * len(conditions)) + "|",
    ])
    all_cats = sorted({cat for c in conditions for cat in per_cat.get(c, {}).keys()})
    for cat in all_cats:
        cat_vals = [f"{per_cat.get(c, {}).get(cat, 0.0)*100:.1f}%" for c in conditions]
        report_lines.append(f"| {cat} | " + " | ".join(cat_vals) + " |")

    (reports_dir / "benchmark_report.md").write_text("\n".join(report_lines), encoding="utf-8")
    print("Wrote reports/benchmark_report.md")

    # --- 4. OUTCOME BRIEF ---
    brief_lines = [
        f"# Can Cognitive Guardrails Change AI Behavior?",
        "",
        f"### An Experimental Study with {model_name}",
        "",
        "*This is an independent, original benchmark inspired by the publicly described research direction of the ChildAgentEval paper. It is **not** a reproduction of ChildAgentEval.*",
        "",
        "---",
        "",
        "## Key Findings at a Glance",
        "",
        f"- **Model**: `{model_name}`",
        f"- **Baseline Capability (L0)**: {glm_acc * 100:.2f}% ({l0_glm.get('n_correct', 0)} of {l0_glm.get('n_tasks', 0)} tasks correct)",
        f"- **Cognitive Alignment Score**: {glm_align:.5f}",
        f"- **Total Operational Cost**: ${sum(agg[c].get('cost_usd', 0.0) for c in conditions):.6f} across {sum(agg[c].get('api_calls', 0) for c in conditions)} steps",
        "",
        "## Visualizations & Figures",
        "",
        "- Accuracy: `reports/outcome_figures/fig01_accuracy.png`",
        "- Alignment: `reports/outcome_figures/fig02_alignment.png`",
        "- Intervention Distribution: `reports/outcome_figures/fig05_interventions.png`",
        "- Age Trajectory: `reports/outcome_figures/fig09_per_age.png`",
        "- Category Breakdown: `reports/outcome_figures/fig10_per_category.png`",
    ]
    (reports_dir / "outcome_brief.md").write_text("\n".join(brief_lines), encoding="utf-8")
    print("Wrote reports/outcome_brief.md")

    # --- 5. TABLES.MD ---
    tables_lines = [
        f"# Benchmark Tables — {model_name}",
        "",
        "## Table 1: Overall Performance by Condition",
        "",
        "| Condition | Accuracy (%) | Alignment | Interventions | Total Steps | Tokens | Cost (USD) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for c in conditions:
        dc = agg.get(c, {})
        tables_lines.append(
            f"| {c} | {cap.get(c, 0.0)*100:.2f}% | {align.get(c, 0.0):.5f} | {dc.get('interventions', 0)} | "
            f"{dc.get('api_calls', 0)} | {dc.get('total_tokens', 0):,} | ${dc.get('cost_usd', 0.0):.6f} |"
        )
    (reports_dir / "tables.md").write_text("\n".join(tables_lines), encoding="utf-8")
    print("Wrote reports/tables.md")


if __name__ == "__main__":
    main()
