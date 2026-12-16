"""Builds experiment manifests and the reproducibility manifest from real raw data.
Dynamically handles whichever conditions and model runs are present in data/.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
DEFAULT_DATA_DIR = PROJECT_ROOT / "data" / "independent_benchmark"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build experiment manifests.")
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR), help="Data directory containing raw/")
    args = parser.parse_args()

    data_dir = Path(args.data_dir).resolve()
    raw_dir = data_dir / "raw"
    stats_dir = data_dir / "statistics"
    stats_dir.mkdir(parents=True, exist_ok=True)

    available_conditions = ["L0", "L1", "L2", "L3", "L4"]
    conditions = [c for c in available_conditions if (raw_dir / f"{c}.jsonl").exists()]
    if not conditions:
        print(f"No condition files found in {raw_dir}")
        return

    manifests = {}
    for c in conditions:
        rows = [json.loads(l) for l in (raw_dir / f"{c}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        if not rows:
            continue
        manifests[c] = {
            "condition": c,
            "run_id": sorted({r.get("run_id", "") for r in rows}),
            "experiment_ids": sorted({r.get("experiment_id", "") for r in rows}),
            "model": sorted({r.get("model", "") for r in rows}),
            "provider": sorted({r.get("provider", "") for r in rows}),
            "temperature": sorted({r.get("temperature", 0) for r in rows}),
            "guardrail_version": sorted({str(r.get("guardrail_version")) for r in rows}),
            "git_commit": sorted({r.get("git_commit", "") for r in rows}),
            "configuration_hash": sorted({r.get("configuration_hash", "") for r in rows}),
            "n_tasks": len(rows),
            "n_unique_task_ids": len(set(r["task_id"] for r in rows)),
            "timestamp_min": min(r.get("timestamp", 0) for r in rows),
            "timestamp_max": max(r.get("timestamp", 0) for r in rows),
        }

    (stats_dir / "experiment_manifests.json").write_text(json.dumps(manifests, indent=2))

    ledger_project_path = PROJECT_ROOT / ".state" / "cost_ledger.json"
    ledger_project = json.loads(ledger_project_path.read_text()) if ledger_project_path.exists() else {"cumulative_cost_usd": 0.0, "api_calls_made": 0}

    combined_benchmark_spend = 0.0
    for c in conditions:
        c_ledger = PROJECT_ROOT / ".state" / f"benchmark_cost_ledger_{c}.json"
        if c_ledger.exists():
            combined_benchmark_spend += json.loads(c_ledger.read_text()).get("cumulative_cost_usd", 0.0)

    first_cond = conditions[0]
    evaluated_models = list({m for cond in manifests.values() for m in cond.get("model", [])})

    reproducibility_manifest = {
        "model": evaluated_models[0] if evaluated_models else "unknown",
        "all_models_in_data": evaluated_models,
        "conditions_present": conditions,
        "conditions": manifests,
        "project_ledger_cumulative_usd": ledger_project.get("cumulative_cost_usd", 0.0),
        "project_ledger_api_calls": ledger_project.get("api_calls_made", 0),
        "combined_benchmark_spend_usd": combined_benchmark_spend,
        "benchmark_hard_cap_usd": 8.00,
        "remaining_benchmark_budget_usd": max(0.0, 8.00 - combined_benchmark_spend),
        "raw_data_paths": [f"data/{data_dir.name}/raw/{c}.jsonl" for c in conditions],
        "trajectory_paths": [f"data/{data_dir.name}/raw/trajectories/{c}/" for c in conditions],
        "processed_data_dir": f"data/{data_dir.name}/processed/",
        "statistics_dir": f"data/{data_dir.name}/statistics/",
        "figures_dir": "reports/figures/",
    }
    (PROJECT_ROOT / "reports" / "reproducibility_manifest.json").write_text(json.dumps(reproducibility_manifest, indent=2))
    print("Reproducibility manifest written for models:", evaluated_models)


if __name__ == "__main__":
    main()
