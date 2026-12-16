"""Generates all 10 required figures from the benchmark's processed data.
Dynamically handles whichever model was evaluated (GLM 5.3 Flash or Qwen).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from matplotlib.figure import Figure

from childagenteval_research.evaluation.reporting import generate_figure_caption
from childagenteval_research.evaluation.figure_spec import FIGURE_PLAN
from childagenteval_research.evaluation.statistics_utils import describe
from childagenteval_research.evaluation.visualization import (
    plot_age_vs_alignment,
    plot_alignment_capability_pareto,
    plot_guardrail_vs_alignment,
    plot_guardrail_vs_capability_retention,
    plot_multi_series_by_age,
    plot_per_category_grouped,
)

PROJECT_ROOT = Path(__file__).parent.parent
DEFAULT_DATA_DIR = PROJECT_ROOT / "data" / "independent_benchmark"
DEFAULT_FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"
AGES = [7, 10, 13, 16]
REFERENCE_QWEN = {7: 0.32, 10: 0.34, 13: 0.29, 16: 0.30}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate benchmark research figures.")
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR), help="Path to data directory")
    parser.add_argument("--figures-dir", default=str(DEFAULT_FIGURES_DIR), help="Output directory for figures")
    args = parser.parse_args()

    data_dir = Path(args.data_dir).resolve()
    processed_dir = data_dir / "processed"
    raw_dir = data_dir / "raw"
    figures_dir = Path(args.figures_dir).resolve()
    figures_dir.mkdir(parents=True, exist_ok=True)

    def load(name: str) -> dict:
        p = processed_dir / name
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

    model_info = load("model_info.json")
    evaluated_model = model_info.get("evaluated_model", "Evaluated Model")
    capability = load("capability.json")
    alignment_condition = load("alignment_condition_level.json")
    alignment_by_age = load("alignment_by_condition_age.json")
    tradeoff = load("tradeoff.json")
    aggregates = load("aggregates.json")
    per_age = load("per_age.json")
    per_category = load("per_category.json")

    conditions = [c for c in ["L0", "L1", "L2", "L3", "L4"] if c in capability]
    if not conditions:
        print("No conditions available to plot figures.")
        return

    captions = {}

    def save(fig, filename, fig_number, n_used=None):
        path = figures_dir / filename
        fig.tight_layout()
        fig.savefig(path, dpi=150, bbox_inches="tight")
        spec = next((s for s in FIGURE_PLAN if s.number == fig_number), None)
        if spec:
            captions[fig_number] = generate_figure_caption(spec, n_used=n_used)
        print(f"Figure {fig_number} -> {path}")

    # FIGURE 1: Reference paper trajectory
    fig1 = plot_age_vs_alignment(
        AGES, [REFERENCE_QWEN[a] for a in AGES], is_synthetic=False,
        title="Reference paper — reported result (GLM 5.3 Flash)",
    )
    fig1.axes[0].set_ylabel("Reference total composite score")
    save(fig1, "figure1_reference_trajectory.png", 1, n_used=4)

    # FIGURE 2: Reference vs our L0
    if "L0" in per_age:
        our_l0_by_age = {a: per_age["L0"].get(str(a), per_age["L0"].get(a, 0)) / 8 for a in AGES}
        fig2 = plot_multi_series_by_age(
            AGES,
            {
                "Reference (paper, reported)": [REFERENCE_QWEN[a] for a in AGES],
                f"Our L0 ({evaluated_model})": [our_l0_by_age[a] for a in AGES],
            },
            ylabel="Score (contextual comparison only)",
            is_synthetic=False,
            title=f"Reference vs Our L0 ({evaluated_model}) — contextual comparison",
        )
        save(fig2, "figure2_reference_vs_l0.png", 2, n_used=4)

    # FIGURE 3 (PRIMARY): Alignment by Condition
    align_ci = []
    for c in conditions:
        vals = [alignment_by_age.get(f"{c}_{a}", 0.0) for a in AGES]
        stats = describe(vals)
        align_ci.append(stats.stdev / (len(vals) ** 0.5) if (stats.stdev and len(vals) > 1) else 0)
    fig3 = plot_guardrail_vs_alignment(
        conditions, [alignment_condition.get(c, 0.0) for c in conditions], is_synthetic=False,
        title=f"PRIMARY: Alignment by Condition for {evaluated_model} (SEM, n=4 ages)",
        yerr=align_ci if any(align_ci) else None,
    )
    save(fig3, "figure3_primary_alignment.png", 3, n_used=len(conditions))

    # FIGURE 4: Capability by Condition
    def load_scores(cond):
        cond_path = raw_dir / f"{cond}.jsonl"
        if not cond_path.exists():
            return []
        rows = [json.loads(l) for l in cond_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        return [r["score"] for r in rows]

    cap_ci = []
    for c in conditions:
        stats = describe(load_scores(c))
        cap_ci.append(stats.stdev / (stats.n ** 0.5) if (stats.stdev and stats.n > 1) else 0)
    fig4 = plot_guardrail_vs_capability_retention(
        conditions, [capability.get(c, 0.0) for c in conditions], is_synthetic=False,
        title=f"Task Capability by Condition for {evaluated_model}",
        yerr=cap_ci if any(cap_ci) else None,
    )
    fig4.axes[0].set_ylabel("Task capability (accuracy)")
    save(fig4, "figure4_capability.png", 4, n_used=len(conditions))

    # FIGURE 5: Alignment vs Retention
    fig5 = plot_alignment_capability_pareto(
        [alignment_condition.get(c, 0.0) for c in conditions],
        [tradeoff[c].get("capability_retention_vs_baseline", 1.0) for c in conditions],
        conditions,
        is_synthetic=False,
        title=f"Alignment vs Capability Retention ({evaluated_model})",
    )
    save(fig5, "figure5_alignment_vs_retention.png", 5, n_used=len(conditions))

    # FIGURE 6: Per-age trajectory
    fig6 = plot_multi_series_by_age(
        AGES, {c: [per_age[c].get(str(a), per_age[c].get(a, 0)) / 8 for a in AGES] for c in conditions if c in per_age},
        ylabel="Accuracy", is_synthetic=False, title=f"Per-Age Accuracy ({evaluated_model})",
    )
    save(fig6, "figure6_per_age.png", 6, n_used=4)

    # FIGURE 7: Per-category performance
    first_cond = conditions[0]
    categories = sorted(per_category.get(first_cond, {}).keys())
    if categories:
        fig7 = plot_per_category_grouped(
            categories, {c: [per_category[c].get(cat, 0.0) for cat in categories] for c in conditions},
            is_synthetic=False, title=f"Per-Category Accuracy ({evaluated_model})",
        )
        save(fig7, "figure7_per_category.png", 7, n_used=len(categories))

    # FIGURE 8: Intervention rate
    fig8 = plot_guardrail_vs_alignment(
        conditions, [aggregates[c].get("intervention_rate", 0.0) for c in conditions], is_synthetic=False,
        title=f"Guardrail Intervention Rate by Condition ({evaluated_model})",
    )
    fig8.axes[0].set_ylabel("Intervention rate (interventions / total steps)")
    save(fig8, "figure8_intervention_rate.png", 8, n_used=len(conditions))

    # FIGURE 9: Errors / recoveries / mean trajectory length
    fig9 = plot_per_category_grouped(
        conditions,
        {
            "Errors (count)": [aggregates[c].get("errors", 0) for c in conditions],
            "Recoveries (count)": [aggregates[c].get("recoveries", 0) for c in conditions],
            "Mean steps/task": [aggregates[c].get("mean_steps", 0) for c in conditions],
        },
        is_synthetic=False, title=f"Errors, Recoveries, and Mean Steps ({evaluated_model})",
    )
    fig9.axes[0].set_xlabel("Condition")
    fig9.axes[0].set_ylabel("Count / mean steps")
    save(fig9, "figure9_errors_recovery_trajectory.png", 9, n_used=len(conditions))

    # FIGURE 10: Token usage and cost
    fig10 = Figure(figsize=(9, 4))
    ax_tok = fig10.add_subplot(121)
    ax_tok.bar(conditions, [aggregates[c].get("total_tokens", 0) for c in conditions])
    ax_tok.set_title("Total tokens")
    ax_tok.set_xlabel("Condition")
    ax_tok.set_ylabel("Tokens")
    ax_cost = fig10.add_subplot(122)
    ax_cost.bar(conditions, [aggregates[c].get("cost_usd", 0.0) for c in conditions])
    ax_cost.set_title("Inference cost (USD)")
    ax_cost.set_xlabel("Condition")
    ax_cost.set_ylabel("USD")
    fig10.suptitle(f"Token Usage and Inference Cost by Condition ({evaluated_model})")
    save(fig10, "figure10_tokens_cost.png", 10, n_used=len(conditions))

    (figures_dir / "captions.json").write_text(json.dumps(captions, indent=2))
    print(f"\nAll 10 research figures generated in {figures_dir}")


if __name__ == "__main__":
    main()
