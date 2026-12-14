"""Check the equal-spacing assumption of the logistic model.

The main model enters S and N (answers 1-4) as numbers, so each odds ratio is
the same for every step (Rarely->Sometimes, Sometimes->Often, Often->Always).
Here S and N are instead entered as separate category indicators (reference =
Rarely). We report the odds ratio of each adjacent step and a likelihood-ratio
test of the linear (equal-step) model against the category model.

    python src/spacing_check.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import analyze as A

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed" / "spacing_check.csv"


def loglik(X, y, beta):
    eta = X @ beta
    return float(np.sum(y * eta - np.log1p(np.exp(eta))))


def design(d, categorical):
    cols = [np.ones(len(d))]
    names = ["Intercept"]
    for v in ("S", "N"):
        if categorical:
            for k in (2, 3, 4):
                cols.append((d[v] == k).astype(float).to_numpy())
                names.append(f"{v}={k}")
        else:
            cols.append(d[v].to_numpy(dtype=float))
            names.append(v)
    cols.append(d["X"].to_numpy(dtype=float))
    names.append("X")
    return np.column_stack(cols), names


def main():
    d = pd.read_csv(ROOT / "data" / "processed" / "survey_respondent_level.csv")
    y = d["R"].to_numpy(dtype=float)
    X0, _ = design(d, False)
    X1, n1 = design(d, True)
    f0 = A.logistic_glm(X0, y)
    f1 = A.logistic_glm(X1, y)
    lr = 2 * (loglik(X1, y, f1["beta"]) - loglik(X0, y, f0["beta"]))
    df = X1.shape[1] - X0.shape[1]
    p = float(stats.chi2.sf(lr, df))
    b = dict(zip(n1, f1["beta"]))
    rows = []
    for v in ("S", "N"):
        prev = 0.0
        for k in (2, 3, 4):
            cur = b[f"{v}={k}"]
            rows.append({"Predictor": v, "Step": f"{k-1}->{k}",
                         "OR_vs_previous_category": float(np.exp(cur - prev)),
                         "OR_vs_Rarely": float(np.exp(cur))})
            prev = cur
    out = pd.DataFrame(rows)
    out["LR_stat"] = lr
    out["LR_df"] = df
    out["LR_p"] = p
    out.to_csv(OUT, index=False)
    print(out.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
