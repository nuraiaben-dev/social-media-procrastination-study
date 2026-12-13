"""Build the benchmark tables used in the README, reports and paper.

Reads the processed CSVs and prints Markdown (default) or LaTeX tables, so the
numbers in the text are copied from files, never typed by hand.

    python src/benchmark_tables.py            # Markdown
    python src/benchmark_tables.py --latex    # LaTeX
"""
import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "data" / "processed"
ORDER = ["baseline", "tuned_baseline", "proposed"]
SIZES = [10, 100, 1000, 10000]


def load():
    m = pd.read_csv(P / "metrics_summary.csv").set_index(["method", "input_rows"])
    s = pd.read_csv(P / "metrics_summary_speedup.csv").set_index(["method", "input_rows"])
    s2 = pd.read_csv(P / "metrics_summary_session2_speedup.csv").set_index(["method", "input_rows"])
    mem = pd.read_csv(P / "memory_summary.csv").set_index(["method", "input_rows"])
    return m, s, s2, mem


def rows(latex):
    m, s, s2, mem = load()
    t = []
    for n in SIZES:
        med = [f"{m.loc[(k, n), 'median_ms']:.2f}" for k in ORDER]
        sp = lambda d, k: d.loc[(k, n), "speedup_median"]
        ci = s.loc[("proposed", n)]
        t.append(dict(
            n=n, med=med,
            s_tuned=sp(s, "tuned_baseline"),
            s_prop=f"{ci.speedup_median:.2f} ({ci.speedup_median_ci_low:.2f}–{ci.speedup_median_ci_high:.2f})",
            s_prop2=f"{sp(s2, 'proposed'):.2f}",
            p95=f"{s.loc[('proposed', n), 'speedup_p95']:.2f}",
            p99=f"{s.loc[('proposed', n), 'speedup_p99']:.2f}",
            mem=[f"{mem.loc[(k, n), 'peak_mib_median']:.3f}" for k in ORDER]))
    return t


def markdown():
    t = rows(False)
    out = ["| Rows | Baseline, ms | Tuned baseline, ms | Proposed, ms | S tuned | S proposed (95% CI) | S proposed, session 2 |",
           "|---:|---:|---:|---:|---:|---:|---:|"]
    for r in t:
        out.append(f"| {r['n']:,} | " + " | ".join(r["med"]) +
                   f" | {r['s_tuned']:.2f} | {r['s_prop']} | {r['s_prop2']} |")
    out += ["", "| Rows | Peak memory baseline, MiB | tuned, MiB | proposed, MiB | S p95 | S p99 |",
            "|---:|---:|---:|---:|---:|---:|"]
    for r in t:
        out.append(f"| {r['n']:,} | " + " | ".join(r["mem"]) + f" | {r['p95']} | {r['p99']} |")
    return "\n".join(out)


def latex():
    t = rows(True)
    out = []
    for r in t:
        n = f"{r['n']:,}".replace(",", "{,}")
        out.append(f"{n} & " + " & ".join(r["med"]) +
                   f" & {r['s_tuned']:.2f} & {r['s_prop'].replace('–', '--')} \\\\")
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--latex", action="store_true")
    a = ap.parse_args()
    print(latex() if a.latex else markdown())
