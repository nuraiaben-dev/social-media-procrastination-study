#!/usr/bin/env bash
# One-command reproduction: tests -> analysis -> survey figures (Fig. 1-2) -> benchmark post-processing -> memory -> benchmark figures (Fig. 3-4) -> tables.
# Usage:  bash run_all.sh            (re-uses the saved benchmark logs)
#         bash run_all.sh --rerun    (also repeats the timing runs; takes a few minutes, timings will differ)
set -euo pipefail
cd "$(dirname "$0")"
RAW=data/raw/Social_Media_Impact_OnStudents.csv

python -m pytest -q tests
python src/analyze.py --config configs/config.yaml --input "$RAW" --save

if [ "${1:-}" = "--rerun" ]; then
  python src/compare_benchmark.py --seed 42
  python src/compare_benchmark.py --seed 43 --output data/raw/comparison_run_session2.jsonl
fi

python src/survey_figures.py
python src/spacing_check.py
python src/process_data.py
python src/process_data.py --input data/raw/comparison_run_session2.jsonl --output data/processed/metrics_summary_session2.csv
python src/memory_benchmark.py
python src/visualize.py
python src/benchmark_tables.py > data/processed/benchmark_tables.md
echo "Done. Tables: data/processed/benchmark_tables.md, figures: reports/figures/"
