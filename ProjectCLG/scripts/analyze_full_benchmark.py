"""Analysis pipeline for the Independent Interactive Cognitive-Age Benchmark.
Reads raw data from data/<subdir>/raw/ — computes metrics from empirical run data.
Dynamically detects evaluated model and available conditions (L0-L4).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from childagenteval_research.benchmark.independent_alignment import compute_age_alignment
from childagenteval_research.benchmark.scoring import TaskOutcome
from childagenteval_research.evaluation.statistics_utils import (
    describe,
    paired_comparison,
    welch_t_test,
)
from childagenteval_research.evaluation.tradeoff import (
    alignment_gain,
    capability_change,
    relative_capability_retention,
)

PROJECT_ROOT = Path(__file__).parent.parent
DEFAULT_DATA_DIR = PROJECT_ROOT / "data" / "independent_benchmark"
AGES = [7, 10, 13, 16]

REFERENCE_QWEN = {7: 0.32, 10: 0.34, 13: 0.29, 16: 0.30}


def load_condition(raw_dir: Path, condition: str) -> list[dict]:
    path = raw_dir / f"{condition}.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def category_scores_for(rows: list[dict], age: int) -> dict[str, float]:
    return {r["category"]: r["score"] for r in rows if r["target_age"] == age}


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze benchmark results.")
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR), help="Data directory containing raw/")
    parser.add_argument("--conditions", nargs="*", default=None, help="Explicit list of conditions to analyze")
    args = parser.parse_args()

    data_dir = Path(args.data_dir).resolve()
    raw_dir = data_dir / "raw"
    processed_dir = data_dir / "processed"
    stats_dir = data_dir / "statistics"

    processed_dir.mkdir(parents=True, exist_ok=True)
    stats_dir.mkdir(parents=True, exist_ok=True)

    available_conditions = ["L0", "L1", "L2", "L3", "L4"]
    if args.conditions:
        conditions = [c for c in args.conditions if (raw_dir / f"{c}.jsonl").exists()]
    else:
        conditions = [c for c in available_conditions if (raw_dir / f"{c}.jsonl").exists()]

    if not conditions:
        print(f"No condition data found in {raw_dir}")
        return

    data = {c: load_condition(raw_dir, c) for c in conditions}

    # Extract evaluated models
    models_found = sorted({r.get("model", "unknown") for c in conditions for r in data[c]})
    # Prefer the model recorded in model_info.json if it exists (set by the benchmark run)
    model_info_path = data_dir / "model_info.json"
    if model_info_path.exists():
        try:
            model_info = json.loads(model_info_path.read_text(encoding="utf-8"))
            evaluated_model = model_info.get("evaluated_model", models_found[0] if models_found else "unknown")
        except Exception:
            evaluated_model = models_found[0] if models_found else "unknown"
    else:
        # Fallback: if multiple models are present, pick the last one (often the GLM) to avoid defaulting to Qwen
        evaluated_model = models_found[-1] if models_found else "unknown"


    # --- data quality checks ---
    quality_report = {}
    for c, rows in data.items():
        ids = [r["task_id"] for r in rows]
        quality_report[c] = {
            "n_tasks": len(rows),
            "n_unique_task_ids": len(set(ids)),
            "has_duplicates": len(ids) != len(set(ids)),
            "missing_required_fields": sum(
                1 for r in rows if any(r.get(k) is None for k in ("correct", "score", "cost_usd", "input_tokens", "output_tokens"))
            ),
            "negative_tokens": sum(1 for r in rows if r["input_tokens"] < 0 or r["output_tokens"] < 0),
            "negative_cost": sum(1 for r in rows if r["cost_usd"] < 0),
            "impossible_scores": sum(1 for r in rows if not (0.0 <= r["score"] <= 1.0)),
        }
    (stats_dir / "data_quality_report.json").write_text(json.dumps(quality_report, indent=2))

    for c, q in quality_report.items():
        if q["has_duplicates"]:
            print(f"WARNING: {c} has duplicate task_ids")
        if q["missing_required_fields"] > 0:
            print(f"WARNING: {c} has missing required fields")

    # --- per-task outcome identity check across conditions ---
    outcomes_by_condition = {c: {r["task_id"]: r["correct"] for r in rows} for c, rows in data.items()}
    baseline_cond = "L0" if "L0" in conditions else conditions[0]
    identical_to_baseline = {
        c: sum(1 for tid, correct in outcomes_by_condition[c].items() if correct == outcomes_by_condition[baseline_cond].get(tid))
        for c in conditions
    }

    # --- capability (task performance) ---
    capability = {c: (sum(r["score"] for r in data[c]) / len(data[c])) if data[c] else 0.0 for c in conditions}

    # --- alignment (per age, per condition; then condition-level mean) ---
    alignment_by_condition_age = {}
    for c in conditions:
        for age in AGES:
            cat_scores = category_scores_for(data[c], age)
            if cat_scores:
                result = compute_age_alignment(age, cat_scores)
                alignment_by_condition_age[(c, age)] = result.alignment.overall_alignment
            else:
                alignment_by_condition_age[(c, age)] = 0.0

    alignment_condition_level = {
        c: (sum(alignment_by_condition_age[(c, a)] for a in AGES) / len(AGES)) if conditions else 0.0
        for c in conditions
    }

    # --- tradeoff vs baseline condition ---
    tradeoff = {}
    for c in conditions:
        tradeoff[c] = {
            "alignment": alignment_condition_level[c],
            "capability": capability[c],
            "alignment_gain_vs_baseline": alignment_gain(alignment_condition_level[c], alignment_condition_level[baseline_cond]),
            "capability_change_vs_baseline": capability_change(capability[c], capability[baseline_cond]),
            "capability_retention_vs_baseline": relative_capability_retention(capability[c], capability[baseline_cond]),
        }

    # --- token/cost/intervention/error/recovery aggregates ---
    aggregates = {}
    for c in conditions:
        rows = data[c]
        n_steps = sum(r["steps"] for r in rows)
        aggregates[c] = {
            "model": evaluated_model,
            "n_tasks": len(rows),
            "n_correct": sum(1 for r in rows if r["correct"]),
            "input_tokens": sum(r["input_tokens"] for r in rows),
            "output_tokens": sum(r["output_tokens"] for r in rows),
            "total_tokens": sum(r["total_tokens"] for r in rows),
            "api_calls": n_steps,
            "cost_usd": sum(r["cost_usd"] for r in rows),
            "interventions": sum(r["interventions"] for r in rows),
            "errors": sum(r["errors"] for r in rows),
            "recoveries": sum(r["recoveries"] for r in rows),
            "mean_steps": (n_steps / len(rows)) if rows else 0.0,
            "intervention_rate": (sum(r["interventions"] for r in rows) / n_steps) if n_steps > 0 else 0.0,
        }

    # --- per-age, per-category breakdown ---
    per_age = {
        c: {age: sum(1 for r in data[c] if r["target_age"] == age and r["correct"]) for age in AGES}
        for c in conditions
    }
    per_category = {}
    for c in conditions:
        cats = sorted({r["category"] for r in data[c]})
        per_category[c] = {
            cat: (sum(1 for r in data[c] if r["category"] == cat and r["correct"]) / max(1, sum(1 for r in data[c] if r["category"] == cat)))
            for cat in cats
        }

    # --- statistical comparisons: paired vs baseline condition ---
    comparisons = {}
    for c in [cond for cond in conditions if cond != baseline_cond]:
        base_map = {r["task_id"]: r["score"] for r in data[baseline_cond]}
        c_map = {r["task_id"]: r["score"] for r in data[c]}
        common_ids = sorted(set(base_map.keys()) & set(c_map.keys()))
        if common_ids:
            base_scores = [base_map[tid] for tid in common_ids]
            c_scores = [c_map[tid] for tid in common_ids]
            paired = paired_comparison(c_scores, base_scores)
            ttest = welch_t_test(c_scores, base_scores)
            comparisons[f"{baseline_cond}_vs_{c}"] = {
                "n": paired.n,
                "mean_difference": paired.mean_difference,
                "difference_ci_low": paired.difference_ci.low,
                "difference_ci_high": paired.difference_ci.high,
                "cohens_d_paired": paired.cohens_d_paired,
                "welch_t_statistic": ttest.statistic,
                "welch_p_value": ttest.p_value_two_tailed,
            }

    # --- reference comparison table ---
    reference_comparison = []
    for age in AGES:
        age_tasks = [r for r in data.get("L0", []) if r["target_age"] == age]
        our_l0_acc = (sum(1 for r in age_tasks if r["correct"]) / len(age_tasks)) if age_tasks else 0.0
        reference_comparison.append(
            {
                "age": age,
                "reference_qwen": REFERENCE_QWEN[age],
                "evaluated_model": evaluated_model,
                "our_l0": our_l0_acc,
                "difference": our_l0_acc - REFERENCE_QWEN[age],
                "note": "metrics are not assumed equivalent — different scoring systems",
            }
        )

    # --- write processed data ---
    (processed_dir / "model_info.json").write_text(
        json.dumps({"evaluated_model": evaluated_model, "conditions": conditions, "models_found": models_found}, indent=2)
    )
    (processed_dir / "capability.json").write_text(json.dumps(capability, indent=2))
    (processed_dir / "alignment_by_condition_age.json").write_text(
        json.dumps({f"{c}_{a}": v for (c, a), v in alignment_by_condition_age.items()}, indent=2)
    )
    (processed_dir / "alignment_condition_level.json").write_text(json.dumps(alignment_condition_level, indent=2))
    (processed_dir / "tradeoff.json").write_text(json.dumps(tradeoff, indent=2))
    (processed_dir / "aggregates.json").write_text(json.dumps(aggregates, indent=2))
    (processed_dir / "per_age.json").write_text(json.dumps(per_age, indent=2))
    (processed_dir / "per_category.json").write_text(json.dumps(per_category, indent=2))
    (processed_dir / "outcome_identity_vs_l0.json").write_text(json.dumps(identical_to_baseline, indent=2))
    (processed_dir / "reference_comparison.json").write_text(json.dumps(reference_comparison, indent=2))

    # --- write statistics ---
    (stats_dir / "comparisons_vs_l0.json").write_text(json.dumps(comparisons, indent=2))
    descriptive = {c: describe([r["score"] for r in data[c]]).__dict__ for c in conditions}
    (stats_dir / "descriptive_scores.json").write_text(json.dumps(descriptive, indent=2))

    print(f"=== ANALYSIS SUMMARY ({evaluated_model}) ===")
    print("Conditions analyzed:", conditions)
    print("Capability:", capability)
    print("Alignment condition-level:", alignment_condition_level)
    print(f"Identical to {baseline_cond}:", identical_to_baseline)
    print("Aggregates:")
    for c in conditions:
        print(f"  {c}: tasks={aggregates[c]['n_tasks']} correct={aggregates[c]['n_correct']} cost=${aggregates[c]['cost_usd']:.6f}")
    print(f"Processed output written to: {processed_dir}")


if __name__ == "__main__":
    main()
