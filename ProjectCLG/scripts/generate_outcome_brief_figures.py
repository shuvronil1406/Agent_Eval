"""Generates the lay-audience presentation figures for reports/outcome_brief.*.
Dynamically handles whichever model was evaluated (GLM 5.3 Flash or Qwen).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).parent.parent
DEFAULT_DATA_DIR = PROJECT_ROOT / "data" / "independent_benchmark"
DEFAULT_OUT_DIR = PROJECT_ROOT / "reports" / "outcome_figures"

COND_LABEL = {
    "L0": "L0\n(no guardrail)",
    "L1": "L1\n(answer checker)",
    "L2": "L2\n(action checker)",
    "L3": "L3\n(process supervisor)",
    "L4": "L4\n(adaptive)",
}
COND_COLOR = {"L0": "#8a8f98", "L1": "#4c8bf5", "L2": "#f5a623", "L3": "#2e9e6b", "L4": "#9b59b6"}

plt.rcParams.update({
    "font.size": 13,
    "axes.titlesize": 16,
    "axes.titleweight": "bold",
    "axes.labelsize": 13,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate outcome figures.")
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR), help="Data directory")
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR), help="Output directory")
    args = parser.parse_args()

    data_dir = Path(args.data_dir).resolve()
    processed_dir = data_dir / "processed"
    raw_dir = data_dir / "raw"
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    def load_json(name: str):
        p = processed_dir / name
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

    model_info = load_json("model_info.json")
    model_name = model_info.get("evaluated_model", "GLM 5.3 Flash")
    cap = load_json("capability.json")
    align = load_json("alignment_condition_level.json")
    agg = load_json("aggregates.json")
    per_age = load_json("per_age.json")
    per_cat = load_json("per_category.json")

    conditions = [c for c in ["L0", "L1", "L2", "L3", "L4"] if c in cap]
    if not conditions:
        print("No conditions available.")
        return

    def savefig(fig, name: str):
        fig.tight_layout()
        fig.savefig(out_dir / name, dpi=150, bbox_inches="tight")
        plt.close(fig)
        print("wrote", out_dir / name)

    # 1. Accuracy
    vals = [cap[c] * 100 for c in conditions]
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar([COND_LABEL.get(c, c) for c in conditions], vals, color=[COND_COLOR.get(c, "#555") for c in conditions])
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.2f}%", ha="center", fontsize=13, fontweight="bold")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Tasks answered correctly (%)")
    ax.set_title(f"Task Accuracy by Condition ({model_name})")
    savefig(fig, "fig01_accuracy.png")
    plt.setp(ax.get_xticklabels(), rotation=45, ha='right')

    # 2. Alignment
    vals = [align.get(c, 0.0) for c in conditions]
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar([COND_LABEL.get(c, c) for c in conditions], vals, color=[COND_COLOR.get(c, "#555") for c in conditions])
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.4f}", ha="center", fontsize=12, fontweight="bold")
    ax.set_ylim(0, 1)
    ax.set_ylabel("Cognitive alignment score (0-1 scale)")
    ax.set_title(f"Cognitive Alignment by Condition ({model_name})")
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
    savefig(fig, "fig02_alignment.png")

    # 3. Steps
    if "L0" in agg and "L3" in agg:
        conds = ["L0", "L3"]
        vals = [agg[c]["api_calls"] for c in conds]
        fig, ax = plt.subplots(figsize=(6, 5))
        bars = ax.bar([COND_LABEL[c] for c in conds], vals, color=[COND_COLOR[c] for c in conds])
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 1, str(v), ha="center", fontsize=13, fontweight="bold")
        pct = (vals[0] - vals[1]) / vals[0] * 100 if vals[0] > 0 else 0
        ax.set_ylabel("Total API steps")
        ax.set_title(f"Steps: L0 vs L3 ({pct:+.1f}% change)")
        savefig(fig, "fig03_steps_l0_vs_l3.png")

    # 4. Cost
    if "L0" in agg and "L3" in agg:
        conds = ["L0", "L3"]
        vals = [agg[c]["cost_usd"] for c in conds]
        fig, ax = plt.subplots(figsize=(6, 5))
        bars = ax.bar([COND_LABEL[c] for c in conds], vals, color=[COND_COLOR[c] for c in conds])
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.0005, f"${v:.4f}", ha="center", fontsize=13, fontweight="bold")
        pct = (vals[1] - vals[0]) / max(1e-9, vals[0]) * 100
        ax.set_ylabel("Total inference cost (USD)")
        ax.set_title(f"Cost: L0 vs L3 ({pct:+.1f}%)")
        savefig(fig, "fig04_cost_l0_vs_l3.png")

    # 5. Interventions
    fig, ax = plt.subplots(figsize=(9, 5))
    intervs = [agg[c].get("interventions", 0) for c in conditions]
    bars = ax.bar([COND_LABEL.get(c, c) for c in conditions], intervs, color=[COND_COLOR.get(c, "#555") for c in conditions])
    for b, v in zip(bars, intervs):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.5, str(v), ha="center", fontsize=13, fontweight="bold")
    ax.set_ylabel("Total guardrail interventions")
    ax.set_title(f"Intervention Frequency ({model_name})")
    savefig(fig, "fig05_interventions.png")

    # 6. Task outcome matrix
    first_cond = conditions[0]
    first_path = raw_dir / f"{first_cond}.jsonl"
    if first_path.exists():
        rows = [json.loads(l) for l in first_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        task_ids = [r["task_id"] for r in rows]
        matrix = []
        for c in conditions:
            c_path = raw_dir / f"{c}.jsonl"
            c_map = {r["task_id"]: r["correct"] for r in [json.loads(l) for l in c_path.read_text(encoding="utf-8").splitlines() if l.strip()]}
            matrix.append([1 if c_map.get(tid, False) else 0 for tid in task_ids])

        fig, ax = plt.subplots(figsize=(14, max(4, len(conditions) * 1.2)))
        cax = ax.imshow(matrix, aspect="auto", cmap="RdYlGn", vmin=0, vmax=1)
        ax.set_yticks(range(len(conditions)))
        ax.set_yticklabels(conditions)
        ax.set_xticks(range(len(task_ids)))
        ax.set_xticklabels([t.replace("_v1", "") for t in task_ids], rotation=90, fontsize=8)
        ax.set_title(f"Task-by-Task Outcome Matrix Across Conditions ({model_name})")
        savefig(fig, "fig06_task_outcome_matrix.png")

    # 7. Reference trajectory
    fig, ax = plt.subplots(figsize=(6, 5))
    ref_ages = [7, 10, 13, 16]
    ref_scores = [0.32, 0.34, 0.29, 0.30]
    ax.plot(ref_ages, ref_scores, "o-", color="#333", linewidth=2, markersize=8)
    for a, s in zip(ref_ages, ref_scores):
        ax.text(a, s + 0.005, f"{s:.2f}", ha="center", fontweight="bold")
    ax.set_ylim(0.2, 0.4)
    ax.set_xlabel("Target Age")
    ax.set_ylabel("Reference Composite Score")
    ax.set_title("Reference Paper Baseline (GLM 5.3 Flash)")
    savefig(fig, "fig07_reference_trajectory.png")

    # 8. Reference vs L0
    if "L0" in per_age:
        fig, ax = plt.subplots(figsize=(9, 5))
        our_l0 = [per_age["L0"].get(str(a), per_age["L0"].get(a, 0)) / 8 for a in ref_ages]
        ax.plot(ref_ages, ref_scores, "s--", color="#888", label="Reference paper (GLM 5.3 Flash)")
        ax.plot(ref_ages, our_l0, "o-", color="#2e9e6b", linewidth=2, label=f"Our L0 ({model_name})")
        for a, s in zip(ref_ages, our_l0):
            ax.text(a, s + 0.02, f"{s:.2f}", ha="center", fontweight="bold", color="#2e9e6b")
        ax.set_ylim(0, 1.0)
        ax.set_xlabel("Target Age")
        ax.set_ylabel("Accuracy / Score")
        ax.set_title(f"Reference vs Our L0 ({model_name})")
        ax.legend()
        savefig(fig, "fig08_reference_vs_l0_separate_panels.png")

    # 9. Per age
    if per_age:
        fig, ax = plt.subplots(figsize=(8, 5))
        for c in conditions:
            if c in per_age:
                scores = [per_age[c].get(str(a), per_age[c].get(a, 0)) / 8 for a in ref_ages]
                ax.plot(ref_ages, scores, "o-", label=c, color=COND_COLOR.get(c, None))
        ax.set_ylim(0, 1.0)
        ax.set_xlabel("Target Age")
        ax.set_ylabel("Accuracy")
        ax.set_title(f"Accuracy Across Ages ({model_name})")
        ax.legend()
        savefig(fig, "fig09_per_age.png")

    # 10. Per category
    if per_cat:
        cats = sorted({cat for c in conditions for cat in per_cat.get(c, {}).keys()})
        if cats:
            fig, ax = plt.subplots(figsize=(10, 5))
            x = range(len(cats))
            width = 0.8 / len(conditions)
            for i, c in enumerate(conditions):
                vals = [per_cat.get(c, {}).get(k, 0.0) * 100 for k in cats]
                ax.bar([xi + i * width for xi in x], vals, width=width, label=c, color=COND_COLOR.get(c, None))
            ax.set_xticks([xi + width * (len(conditions) - 1) / 2 for xi in x])
            ax.set_xticklabels(cats, rotation=45, ha="right")
            ax.set_ylabel("Accuracy (%)")
            ax.set_title(f"Accuracy by Cognitive Category ({model_name})")
            ax.legend()
            savefig(fig, "fig10_per_category.png")

    print(f"Generated outcome figures in {out_dir}")


if __name__ == "__main__":
    main()
