"""Peak-memory comparison of the respondent-level derivation methods.

Memory is measured in a separate pass from timing (tracemalloc slows code
down). tracemalloc tracks allocations made by Python, pandas and NumPy;
it does not include memory used by the interpreter itself.

Usage:
    python src/memory_benchmark.py --config configs/config.yaml
"""

import argparse
import tracemalloc
from pathlib import Path

import pandas as pd
import yaml

from compare_benchmark import METHODS, make_workload, check_equivalence

ROOT = Path(__file__).resolve().parents[1]


def peak_mib(function, data, cfg):
    tracemalloc.start()
    tracemalloc.reset_peak()
    function(data, cfg)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak / (1024 ** 2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/config.yaml")
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()

    with (ROOT / args.config).open(encoding="utf-8") as file:
        cfg = yaml.safe_load(file)
    settings = cfg["comparison"]
    sample = pd.read_csv(ROOT / settings["input_path"])
    id_column = cfg["columns"]["id"]

    rows = []
    for copies in sorted(int(x) for x in settings["sample_copies"]):
        data = make_workload(sample, copies, id_column)
        check_equivalence(data, cfg)
        for method, function in METHODS.items():
            function(data, cfg)  # warm-up, outside measurement
            peaks = [peak_mib(function, data, cfg) for _ in range(args.repeats)]
            rows.append({"method": method, "input_rows": len(data),
                         "repeats": args.repeats,
                         "peak_mib_median": float(pd.Series(peaks).median()),
                         "peak_mib_min": min(peaks),
                         "peak_mib_max": max(peaks)})
    out = pd.DataFrame(rows)
    path = ROOT / "data/processed/memory_summary.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(path, index=False)
    print(out.round(3).to_string(index=False))
    print(f"\nSaved: {path}")


if __name__ == "__main__":
    main()
