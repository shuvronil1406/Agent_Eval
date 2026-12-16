"""Builds reports/outcome_data_summary.json for the outcome brief and reports.
Dynamically resolves model name and available conditions.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
DEFAULT_DATA_DIR = PROJECT_ROOT / "data" / "independent_benchmark"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build outcome data summary.")
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR), help="Data directory containing processed/")
    args = parser.parse_args()

    data_dir = Path(args.data_dir).resolve()
    processed_dir = data_dir / "processed"

    cap_file = processed_dir / "capability.json"
    align_file = processed_dir / "alignment_condition_level.json"
    agg_file = processed_dir / "aggregates.json"
    per_age_file = processed_dir / "per_age.json"
    per_cat_file = processed_dir / "per_category.json"
    model_info_file = processed_dir / "model_info.json"

    if not (cap_file.exists() and agg_file.exists()):
        print(f"Missing processed data in {processed_dir}. Run analyze_full_benchmark.py first.")
        return

    cap = json.loads(cap_file.read_text(encoding="utf-8"))
    align = json.loads(align_file.read_text(encoding="utf-8"))
    agg = json.loads(agg_file.read_text(encoding="utf-8"))
    per_age = json.loads(per_age_file.read_text(encoding="utf-8")) if per_age_file.exists() else {}
    per_cat = json.loads(per_cat_file.read_text(encoding="utf-8")) if per_cat_file.exists() else {}

    model_info = json.loads(model_info_file.read_text(encoding="utf-8")) if model_info_file.exists() else {}
    model_name = model_info.get("evaluated_model", agg[next(iter(agg))].get("model", "unknown"))

    conditions = list(cap.keys())

    ref_file = PROJECT_ROOT / "reference" / "reference_results.json"
    reference_qwen_baseline = []
    if ref_file.exists():
        ref_records = json.loads(ref_file.read_text(encoding="utf-8"))
        reference_qwen_baseline = sorted(
            (r["target_age"], r["value"]) for r in ref_records
            if r.get("model") == "qwen3.5-27b" and r.get("condition") == "baseline"
            and r.get("metric") == "total_composite_score" and "target_age" in r
        )

    ledger_project_path = PROJECT_ROOT / ".state" / "cost_ledger.json"
    ledger_project = json.loads(ledger_project_path.read_text()) if ledger_project_path.exists() else {"cumulative_cost_usd": 0.0, "api_calls_made": 0}

    combined_benchmark_spend = sum(
        json.loads((PROJECT_ROOT / ".state" / f"benchmark_cost_ledger_{c}.json").read_text()).get("cumulative_cost_usd", 0.0)
        for c in conditions if (PROJECT_ROOT / ".state" / f"benchmark_cost_ledger_{c}.json").exists()
    )

    efficiency = {}
    if "L0" in agg and "L3" in agg and agg["L0"]["api_calls"] > 0:
        efficiency = {
            "steps_l0": agg["L0"]["api_calls"],
            "steps_l3": agg["L3"]["api_calls"],
            "steps_pct_change": round((agg["L3"]["api_calls"] - agg["L0"]["api_calls"]) / agg["L0"]["api_calls"] * 100, 2),
            "cost_l0_usd": agg["L0"]["cost_usd"],
            "cost_l3_usd": agg["L3"]["cost_usd"],
            "cost_pct_change": round((agg["L3"]["cost_usd"] - agg["L0"]["cost_usd"]) / max(1e-9, agg["L0"]["cost_usd"]) * 100, 2),
        }

    total_tasks = sum(agg[c]["n_tasks"] for c in conditions)

    summary = {
        "result_kind_note": "OUR_RESULT unless explicitly marked REFERENCE_RESULT",
        "benchmark_name": "Independent Interactive Cognitive-Age Benchmark",
        "model": model_name,
        "conditions_evaluated": conditions,
        "n_conditions": len(conditions),
        "n_total_task_runs": total_tasks,
        "by_condition": {
            c: {
                "accuracy": cap.get(c, 0.0),
                "n_correct": agg[c]["n_correct"],
                "n_tasks": agg[c]["n_tasks"],
                "alignment": align.get(c, 0.0),
                "interventions": agg[c]["interventions"],
                "api_calls_total_steps": agg[c]["api_calls"],
                "cost_usd": agg[c]["cost_usd"],
                "errors": agg[c]["errors"],
                "recoveries": agg[c]["recoveries"],
            }
            for c in conditions
        },
        "per_age_correct": per_age,
        "per_category_accuracy": per_cat,
        "efficiency_comparison": efficiency,
        "reference_paper_result_qwen_baseline": {
            "source": "arXiv:2605.17894, Section 5/5.1 Table 2, confidence=medium",
            "scores_by_age": {str(age): score for age, score in reference_qwen_baseline},
            "note": "Context only from published literature (Qwen3.5-27B).",
        },
        "cost_summary_usd": {
            "combined_benchmark_spend": combined_benchmark_spend,
            "benchmark_hard_cap": 8.00,
            "project_lifetime_cumulative_spend": ledger_project.get("cumulative_cost_usd", 0.0),
            "project_lifetime_api_calls": ledger_project.get("api_calls_made", 0),
            "benchmark_inference_calls": sum(agg[c]["api_calls"] for c in conditions),
        },
        "provenance": {
            "data_directory": str(data_dir),
            "reproducibility_manifest": "reports/reproducibility_manifest.json",
        },
    }

    out_path = PROJECT_ROOT / "reports" / "outcome_data_summary.json"
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("Wrote outcome summary to", out_path)


if __name__ == "__main__":
    main()
