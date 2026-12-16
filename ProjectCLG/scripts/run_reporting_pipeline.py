"""End-to-end reporting pipeline script.
Runs all analysis, data summary, figure generation, and report writing in sequence:
1. scripts/analyze_full_benchmark.py
2. scripts/build_manifests.py
3. scripts/generate_final_figures.py
4. scripts/build_outcome_data_summary.py
5. scripts/generate_outcome_brief_figures.py
6. scripts/generate_reports.py

Usage:
    python scripts/run_reporting_pipeline.py
    python scripts/run_reporting_pipeline.py --data-dir data/independent_benchmark
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
DEFAULT_DATA_DIR = PROJECT_ROOT / "data" / "independent_benchmark"


def run_step(script_name: str, args: list[str]) -> None:
    cmd = [sys.executable, str(PROJECT_ROOT / "scripts" / script_name)] + args
    print(f"\n>>> Running: {' '.join(cmd)}")
    res = subprocess.run(cmd, check=True)
    if res.returncode != 0:
        raise RuntimeError(f"Step {script_name} failed with code {res.returncode}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run complete reporting pipeline.")
    parser.add_argument("--data-dir", default=str(DEFAULT_DATA_DIR), help="Data directory")
    args = parser.parse_args()

    data_dir_arg = ["--data-dir", str(Path(args.data_dir).resolve())]

    print("==================================================")
    print("STARTING COMPLETE BENCHMARK REPORTING PIPELINE")
    print("==================================================")

    run_step("analyze_full_benchmark.py", data_dir_arg)
    run_step("build_manifests.py", data_dir_arg)
    run_step("generate_final_figures.py", data_dir_arg)
    run_step("build_outcome_data_summary.py", data_dir_arg)
    run_step("generate_outcome_brief_figures.py", data_dir_arg)
    run_step("generate_reports.py", data_dir_arg)

    print("\n==================================================")
    print("REPORTING PIPELINE COMPLETE!")
    print(f"All reports, figures, manifests and summaries updated in {PROJECT_ROOT / 'reports'}")
    print("==================================================")


if __name__ == "__main__":
    main()
