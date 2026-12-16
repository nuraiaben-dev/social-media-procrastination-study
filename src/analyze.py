#!/usr/bin/env python3
"""
Main analysis pipeline for the social media / procrastination study.

Unit of analysis: the RESPONDENT. The raw file is a one-off questionnaire
(one row per respondent, ordinal answers), so there is no repeated
measurement and no day-level aggregation. The bootstrap resamples
respondents.

Pipeline
    1. validate_survey           - cleaning rules and data-quality report
    2. derive_respondent_level   - X, P, S, N, Y, C and R per respondent
    3. RQ1  descriptive estimates with bootstrap 95% CI
    4. RQ2  one-sided Spearman correlation between X and P
       (exploratory: the same correlation for S and N with P)
    5. RQ3  logistic model for frequent academic impact R
    6. guardrails: item completeness, duplicate response patterns,
       consistency of the two study-time items

Usage:
    python src/analyze.py --config configs/config.yaml \
                          --input data/raw/Social_Media_Impact_OnStudents.csv
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy import stats

from common import encode_ordinal, frequent_flag


# ----------------------------------------------------------------------
# Config and logging
# ----------------------------------------------------------------------
def load_config(path: str | Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def setup_logging(log_file: str | Path) -> logging.Logger:
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("analyze")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    fh = logging.FileHandler(log_file, mode="w", encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    logger.addHandler(sh)
    return logger


# ----------------------------------------------------------------------
# 1. Validation and cleaning (respondent level)
# ----------------------------------------------------------------------
def required_columns(cfg: dict) -> list[str]:
    """Every questionnaire item plus the categorical background columns."""
    return list(cfg["items"]) + list(cfg["categorical_columns"])


def validate_survey(df: pd.DataFrame, cfg: dict) -> tuple[pd.DataFrame, dict]:
    """Apply the predefined cleaning rules and report what was removed.

    Steps
      0. trim leading/trailing spaces in every text column (the raw file
         stores answers such as "Female " and "Rarely ")
      0b. assign respondent_id (R0001, ...) from the file row order when the
         file has no identifier column
    Rules (each row is dropped at the first rule it fails):
      1. missing value in a required column
      2. an ordinal item holds a label that is not part of its answer scale
         (e.g. a question text pasted into the answer column)
    Reported but never removed:
      * exact duplicate response patterns (the file has no identifier, so
        identical answers are plausible for ordinal items; see the
        duplicate-pattern guardrail)
    """
    col = cfg["columns"]
    required = required_columns(cfg)
    missing_cols = [c for c in required if c not in df.columns]
    if missing_cols:
        raise KeyError(f"Input is missing required columns: {missing_cols}")

    data = df.copy()
    for c in data.columns:
        if not pd.api.types.is_numeric_dtype(data[c]):
            data[c] = data[c].str.strip()
    if col["id"] not in data.columns:
        data.insert(0, col["id"],
                    [f"R{i:04d}" for i in range(1, len(data) + 1)])

    report = {"rows_input": int(len(data))}

    def drop(mask, key):
        nonlocal data
        report[key] = int(mask.sum())
        data = data[~mask]

    drop(data[required].isna().any(axis=1), "dropped_missing_values")

    bad = pd.Series(False, index=data.index)
    examples = {}
    for item, scale in cfg["items"].items():
        invalid = ~data[item].isin(list(cfg["scales"][scale]))
        if invalid.any():
            examples[item] = sorted(data.loc[invalid, item].unique().tolist())
        bad |= invalid
    drop(bad, "dropped_invalid_category")
    if examples:
        report["invalid_category_examples"] = examples

    report["rows_clean"] = int(len(data))
    dup = data.duplicated(subset=required)
    report["exact_duplicate_rows"] = int(dup.sum())
    report["unique_response_patterns"] = int((~dup).sum())
    return data.reset_index(drop=True), report


# ----------------------------------------------------------------------
# 2. Respondent-level derivation (also the timed baseline in benchmark)
# ----------------------------------------------------------------------
VARIABLE_SOURCES = (("X", "hours"), ("P", "procrastination"),
                    ("S", "study_use"), ("N", "notifications"),
                    ("Y", "academic_impact"), ("C", "checking"))


def derive_respondent_level(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Turn answer labels into ordinal codes, one row per respondent (baseline).

    One small frame is built for every variable and the frames are merged on
    the respondent id; the proposed one-pass version lives in aggregation.py
    and must give the same table.

    Columns: X (daily time, 1-3), P, S, N, Y, C (frequency 1-4) and
    R = 1 when Y is frequent (Often/Always).
    """
    col = cfg["columns"]
    scales = cfg["scales"]
    items = cfg["items"]

    frames = []
    for name, key in VARIABLE_SOURCES:
        column = col[key]
        part = df[[col["id"]]].copy()
        part[name] = encode_ordinal(df[column], scales[items[column]])
        frames.append(part)

    merged = frames[0]
    for frame in frames[1:]:
        merged = merged.merge(frame, on=col["id"])
    merged["R"] = frequent_flag(merged["Y"], cfg)
    return merged


def add_respondent_covariates(part: pd.DataFrame, clean: pd.DataFrame,
                              cfg: dict) -> pd.DataFrame:
    """Attach age group, gender and most-used platform to the respondent table."""
    col = cfg["columns"]
    keep = [col["id"], col["age_group"], col["gender"], col["platform"]]
    return part.merge(clean[keep], on=col["id"], how="left")


def completeness_guardrail(report: dict, cfg: dict) -> dict:
    """Item-completeness guardrail (replaces the diary-completeness rule).

    Passed when at least `min_complete_share` of the file rows have every
    questionnaire item present and valid.
    """
    share = report["rows_clean"] / report["rows_input"]
    threshold = cfg["observation"]["min_complete_share"]
    return {
        "min_complete_share": float(threshold),
        "rows_input": report["rows_input"],
        "rows_excluded": report["rows_input"] - report["rows_clean"],
        "rows_analysed": report["rows_clean"],
        "complete_share_pct": float(100 * share),
        "passed": bool(share >= threshold),
    }


# ----------------------------------------------------------------------
# Statistical helpers
# ----------------------------------------------------------------------
def bootstrap_ci(values: np.ndarray, stat=np.mean, n_boot: int = 2000,
                 seed: int = 42, level: float = 95.0):
    """Percentile bootstrap CI; `values` must be one value per respondent."""
    values = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(values), size=(n_boot, len(values)))
    boot = np.array([stat(values[i]) for i in idx])
    lo, hi = np.percentile(boot, [(100 - level) / 2, 100 - (100 - level) / 2])
    return float(lo), float(hi)


def bootstrap_ratio_ci(num: np.ndarray, den: np.ndarray, n_boot: int = 2000,
                       seed: int = 42, scale: float = 100.0):
    """Bootstrap CI for a pooled rate scale * sum(num) / sum(den).

    For a share of respondents use den = 1 for everybody.
    """
    num = np.asarray(num, dtype=float)
    den = np.asarray(den, dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(num), size=(n_boot, len(num)))
    boot = scale * num[idx].sum(axis=1) / den[idx].sum(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return float(scale * num.sum() / den.sum()), float(lo), float(hi)


def holm_adjust(pvalues):
    """Holm step-down adjusted p-values (same order as input)."""
    p = np.asarray(pvalues, dtype=float)
    order = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def logistic_glm(X: np.ndarray, y: np.ndarray,
                 max_iter: int = 100, tol: float = 1e-10) -> dict:
    """Logistic regression (logit link) fitted by IRLS, with robust SEs.

    Standard errors are the HC1 sandwich estimator, which stays valid when
    the logit specification is only approximately right. Raises RuntimeError
    when IRLS does not converge or a coefficient diverges (separation).
    """
    n, k = X.shape
    beta = np.zeros(k)
    p0 = y.mean()
    beta[0] = np.log(p0 / (1 - p0))  # intercept start
    for _ in range(max_iter):
        eta = X @ beta
        mu = 1.0 / (1.0 + np.exp(-eta))
        w = np.clip(mu * (1 - mu), 1e-10, None)
        z = eta + (y - mu) / w
        new = np.linalg.solve(X.T @ (w[:, None] * X), X.T @ (w * z))
        done = np.max(np.abs(new - beta)) < tol
        beta = new
        if done:
            break
    else:
        raise RuntimeError("Logistic IRLS did not converge")
    if np.max(np.abs(beta)) > 30:
        raise RuntimeError("Coefficient diverged (complete separation)")

    mu = 1.0 / (1.0 + np.exp(-(X @ beta)))
    w = mu * (1 - mu)
    bread = np.linalg.inv(X.T @ (w[:, None] * X))
    resid = y - mu
    meat = X.T @ ((resid ** 2)[:, None] * X)
    cov = (n / (n - k)) * bread @ meat @ bread
    return {"beta": beta, "se": np.sqrt(np.diag(cov)),
            "n": int(n), "events": int(y.sum())}


# ----------------------------------------------------------------------
# RQ1 - descriptive
# ----------------------------------------------------------------------
def run_rq1(part: pd.DataFrame, cfg: dict, logger=None) -> pd.DataFrame:
    n_boot = cfg["reproducibility"]["n_bootstrap"]
    seed = cfg["reproducibility"]["random_seed"]
    thr = cfg["analysis"]["frequent_threshold"]
    ones = np.ones(len(part))
    rows = []
    for name, series, unit in (
        ("X: daily social media time (code 1-3)", part["X"], "code 1-3"),
        ("P: procrastination frequency (code 1-4)", part["P"], "code 1-4"),
        ("S: use during study (code 1-4)", part["S"], "code 1-4"),
        ("N: notification disruption (code 1-4)", part["N"], "code 1-4"),
    ):
        lo, hi = bootstrap_ci(series.to_numpy(), np.mean, n_boot, seed)
        rows.append({
            "Variable": name, "Unit": unit, "N": len(series),
            "Mean": series.mean(), "SD": series.std(ddof=1),
            "Median": series.median(), "CI95_Lower": lo, "CI95_Upper": hi,
        })
    shares = (
        ("X: more than 3 hours per day", (part["X"] == 3).astype(float)),
        ("P: procrastinates often/always", (part["P"] >= thr).astype(float)),
        ("R: frequent academic impact (Often/Always)", part["R"].astype(float)),
    )
    for name, flag in shares:
        r, lo, hi = bootstrap_ratio_ci(flag.to_numpy(), ones, n_boot, seed)
        rows.append({
            "Variable": name, "Unit": "% of respondents", "N": len(part),
            "Mean": r, "SD": np.nan, "Median": np.nan,
            "CI95_Lower": lo, "CI95_Upper": hi,
        })
    out = pd.DataFrame(rows)
    if logger:
        logger.info("RQ1 descriptive estimates (respondent level, "
                    "bootstrap of respondents):\n%s",
                    out.round(2).to_string(index=False))
    return out


# ----------------------------------------------------------------------
# RQ2 - Spearman
# ----------------------------------------------------------------------
def run_rq2(part: pd.DataFrame, cfg: dict, logger=None,
            predictor: str = "X", label: str = "RQ2") -> dict:
    """One-sided Spearman correlation between a predictor (X by default) and P
    (tie-corrected), with a respondent-level bootstrap CI."""
    alt = cfg["analysis"]["spearman"].get("alternative", "greater")
    n_boot = cfg["reproducibility"]["n_bootstrap"]
    seed = cfg["reproducibility"]["random_seed"]
    x, p = part[predictor].to_numpy(), part["P"].to_numpy()
    if len(x) < 3:
        return {"rho": np.nan, "p_value": np.nan, "n": len(x),
                "ci_lower": np.nan, "ci_upper": np.nan}

    rho, pval = stats.spearmanr(x, p, alternative=alt)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n_boot, len(x)))
    boot = np.array([stats.spearmanr(x[i], p[i])[0] for i in idx])
    lo, hi = np.nanpercentile(boot, [2.5, 97.5])

    res = {"rho": float(rho), "p_value": float(pval), "n": int(len(x)),
           "ci_lower": float(lo), "ci_upper": float(hi),
           "alternative": alt}
    if logger:
        logger.info("%s: Spearman rho (%s vs P) = %.3f, 95%% bootstrap CI [%.3f, %.3f], "
                    "p = %.3g (alternative: %s), n = %d respondents",
                    label, predictor, rho, lo, hi, pval, alt, len(x))
        if label == "RQ2":
            if pval < cfg["analysis"]["alpha"]:
                logger.info("RQ2 -> reject H0 at alpha=%.2f", cfg["analysis"]["alpha"])
            else:
                logger.info("RQ2 -> fail to reject H0")
    return res


def run_exploratory(part: pd.DataFrame, unique: pd.DataFrame, cfg: dict,
                    logger=None) -> dict:
    """Exploratory (no hypothesis was stated in advance): Spearman correlation
    of S and N with P, on all respondents and on the unique response patterns."""
    out = {}
    for v in ("S", "N"):
        out[v] = run_rq2(part, cfg, logger, predictor=v, label="Exploratory")
        out[v + "_unique"] = run_rq2(unique, cfg, logger, predictor=v,
                                     label="Exploratory, unique patterns")
    return out


# ----------------------------------------------------------------------
# RQ3 - binary outcome model
# ----------------------------------------------------------------------
def _design(part: pd.DataFrame, covariates: list[str]):
    cols = {"Intercept": np.ones(len(part)), "S": part["S"].to_numpy(dtype=float),
            "N": part["N"].to_numpy(dtype=float),
            "X": part["X"].to_numpy(dtype=float)}
    for c in covariates:
        if c not in part.columns:
            continue
        if not pd.api.types.is_numeric_dtype(part[c]):
            dummies = pd.get_dummies(part[c], prefix=c, drop_first=True)
            for name in dummies.columns:
                cols[name] = dummies[name].astype(float).to_numpy()
        else:
            cols[c] = part[c].to_numpy(dtype=float)
    names = list(cols)
    return np.column_stack([cols[n] for n in names]), names


def run_rq3(part: pd.DataFrame, cfg: dict, logger=None,
            covariates: list[str] | None = None, label: str | None = None) -> pd.DataFrame:
    """Logistic model  logit P(R = 1) = b0 + bS*S + bN*N + bX*X (+ covariates).

    R = 1 when academic impact is frequent (Often/Always). S, N (1-4) and X
    (1-3) enter as ordinal codes, so each OR is per one-category step.
    One-sided Wald tests (H1: OR > 1) for S and N with Holm correction.
    """
    covariates = covariates or []
    d = part.reset_index(drop=True)
    X, names = _design(d, covariates)
    try:
        fit = logistic_glm(X, d["R"].to_numpy(dtype=float))
    except (np.linalg.LinAlgError, RuntimeError, ValueError) as exc:
        if logger:
            logger.warning("RQ3 model could not be fitted (%s); the data are "
                           "too small or the predictors are degenerate.", exc)
        empty = pd.DataFrame(columns=["Term", "OR", "CI95_Lower", "CI95_Upper",
                                      "p_one_sided", "p_holm"])
        empty.attrs.update(n=len(d), events=int(d["R"].sum()))
        return empty

    beta, se = fit["beta"], fit["se"]
    z = beta / se
    rows = []
    for i, name in enumerate(names):
        if name == "Intercept":
            continue
        rows.append({
            "Term": name,
            "OR": np.exp(beta[i]),
            "CI95_Lower": np.exp(beta[i] - 1.96 * se[i]),
            "CI95_Upper": np.exp(beta[i] + 1.96 * se[i]),
            "p_one_sided": float(stats.norm.sf(z[i])),
        })
    out = pd.DataFrame(rows)
    primary = out["Term"].isin(["S", "N"])
    out["p_holm"] = np.nan
    out.loc[primary, "p_holm"] = holm_adjust(out.loc[primary, "p_one_sided"])
    out.attrs["n"] = fit["n"]
    out.attrs["events"] = fit["events"]

    if logger:
        label = label or ("with covariates " + str(covariates) if covariates else "primary")
        logger.info("RQ3 logistic model (%s), n = %d, events = %d",
                    label, fit["n"], fit["events"])
        logger.info("\n%s", out.round(4).to_string(index=False))
    return out


# ----------------------------------------------------------------------
# Descriptive usage-pattern groups (RQ3 descriptive comparison)
# ----------------------------------------------------------------------
def usage_pattern_groups(part: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Four groups by frequent study-time use (S) and frequent notification
    disruption (N); frequent = Often or Always.

    The reference group is "Neither": respondents with infrequent use during
    study and infrequent notification disruption. Descriptive only.
    """
    thr = cfg["analysis"]["descriptive_groups"]["threshold"]
    n_boot = cfg["reproducibility"]["n_bootstrap"]
    seed = cfg["reproducibility"]["random_seed"]
    study = part["S"] >= thr
    notif = part["N"] >= thr
    labels = np.select(
        [~study & ~notif, study & ~notif, ~study & notif, study & notif],
        ["Neither (reference)", "Study-use only", "Notifications only", "Both"],
        default="",
    )
    rows = []
    for g in ["Neither (reference)", "Study-use only", "Notifications only", "Both"]:
        sub = part[labels == g]
        if len(sub) == 0:
            continue
        r, lo, hi = bootstrap_ratio_ci(sub["R"], np.ones(len(sub)), n_boot, seed)
        rows.append({"Group": g, "N": len(sub),
                     "Mean_X": sub["X"].mean(), "Mean_P": sub["P"].mean(),
                     "Frequent_impact_%": r, "CI95_Lower": lo, "CI95_Upper": hi})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------
# Guardrails: duplicate patterns and item consistency
# ----------------------------------------------------------------------
def duplicate_pattern_check(clean: pd.DataFrame, part: pd.DataFrame,
                            cfg: dict, logger=None) -> dict:
    """Report exact duplicate response patterns and re-run RQ2 / RQ3 on the
    unique patterns only (robustness check; nobody is removed from the
    main analysis).

    The file has no identifier, so identical rows cannot be told apart from
    repeated submissions. A large duplicate share means the effective sample
    may be smaller than the row count.
    """
    col = cfg["columns"]
    key = required_columns(cfg)
    dup = clean.duplicated(subset=key)
    unique_ids = clean.loc[~dup, col["id"]]
    uniq = part[part[col["id"]].isin(unique_ids)].reset_index(drop=True)

    res = {
        "rows": int(len(clean)),
        "unique_patterns": int((~dup).sum()),
        "duplicate_rows": int(dup.sum()),
        "duplicate_share_pct": float(100 * dup.mean()),
        "rq2_unique": run_rq2(uniq, cfg),
        "rq3_unique": run_rq3(uniq, cfg),
        "part_unique": uniq,
    }
    if logger:
        r2 = res["rq2_unique"]
        logger.info("Duplicate patterns: %d of %d rows repeat an earlier row "
                    "(%.1f%%); %d unique patterns.",
                    res["duplicate_rows"], res["rows"],
                    res["duplicate_share_pct"], res["unique_patterns"])
        logger.info("Robustness on unique patterns (n=%d): Spearman rho = %.3f "
                    "[%.3f, %.3f]", len(uniq), r2["rho"], r2["ci_lower"], r2["ci_upper"])
        logger.info("Robustness RQ3 on unique patterns:\n%s",
                    res["rq3_unique"].round(4).to_string(index=False))
    return res


def consistency_checks(part: pd.DataFrame, cfg: dict, logger=None) -> dict:
    """Agreement of the two study-time items (UsageDuringStudy and
    CheckingDuringStudy). Both describe phone/social media use while
    studying, so they should correlate clearly. Reported, not used to exclude."""
    rho = stats.spearmanr(part["S"], part["C"])[0]
    agree = float((part["S"] == part["C"]).mean() * 100)
    within_one = float(((part["S"] - part["C"]).abs() <= 1).mean() * 100)
    res = {"spearman_S_vs_C": float(rho), "exact_agreement_pct": agree,
           "within_one_category_pct": within_one}
    if logger:
        logger.info("Consistency S vs C: Spearman = %.2f, same answer %.1f%%, "
                    "within one category %.1f%%", rho, agree, within_one)
    return res


# ----------------------------------------------------------------------
# Assemble flat results table
# ----------------------------------------------------------------------
def results_table(rq1, rq2, rq3, rq3_cov, groups, dup, consistency,
                  completeness, exploratory=None) -> pd.DataFrame:
    rows = []
    for _, r in rq1.iterrows():
        rows.append(("RQ1", r["Variable"], r["Mean"], r["CI95_Lower"], r["CI95_Upper"], np.nan, r["Unit"]))
    rows.append(("RQ2", "Spearman rho (X vs P)", rq2["rho"], rq2["ci_lower"],
                 rq2["ci_upper"], rq2["p_value"], f"n={rq2['n']}"))
    for key, r in (exploratory or {}).items():
        var, _, uniq = key.partition("_")
        rows.append(("Exploratory",
                     f"Spearman rho ({var} vs P)" + (" on unique patterns" if uniq else ""),
                     r["rho"], r["ci_lower"], r["ci_upper"], r["p_value"], f"n={r['n']}"))
    for _, r in rq3.iterrows():
        rows.append(("RQ3", f"OR {r['Term']}", r["OR"], r["CI95_Lower"],
                     r["CI95_Upper"], r["p_holm"] if not np.isnan(r["p_holm"]) else r["p_one_sided"],
                     "Holm p" if not np.isnan(r["p_holm"]) else "one-sided p"))
    for _, r in rq3_cov.iterrows():
        rows.append(("RQ3 sensitivity", f"OR {r['Term']}", r["OR"], r["CI95_Lower"],
                     r["CI95_Upper"], r["p_one_sided"], "adjusted for age group, gender"))
    for _, r in groups.iterrows():
        rows.append(("RQ3 descriptive", f"Frequent impact: {r['Group']}", r["Frequent_impact_%"],
                     r["CI95_Lower"], r["CI95_Upper"], np.nan, f"n={int(r['N'])}, %"))
    if dup:
        r2 = dup["rq2_unique"]
        rows.append(("Guardrail", "Spearman rho on unique patterns", r2["rho"],
                     r2["ci_lower"], r2["ci_upper"], r2["p_value"], f"n={r2['n']}"))
        for _, r in dup["rq3_unique"].iterrows():
            if r["Term"] in ("S", "N", "X"):
                rows.append(("Guardrail", f"OR {r['Term']} on unique patterns", r["OR"],
                             r["CI95_Lower"], r["CI95_Upper"], r["p_one_sided"],
                             f"n={r2['n']}"))
        rows.append(("Guardrail", "Duplicate response patterns (%)", dup["duplicate_share_pct"],
                     np.nan, np.nan, np.nan, f"{dup['unique_patterns']} unique of {dup['rows']}"))
    if consistency:
        rows.append(("Guardrail", "Spearman S vs C (study-time items)",
                     consistency["spearman_S_vs_C"], np.nan, np.nan, np.nan,
                     "consistency check"))
    rows.append(("Guardrail", "Respondents analysed", completeness["rows_analysed"],
                 np.nan, np.nan, np.nan, f"excluded: {completeness['rows_excluded']}"))
    return pd.DataFrame(rows, columns=["Question", "Quantity", "Estimate",
                                       "CI95_Lower", "CI95_Upper", "p", "Note"])


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------
def run_pipeline(survey_raw: pd.DataFrame, cfg: dict, logger=None) -> dict:
    """Run every step and return all intermediate and final tables."""
    clean, report = validate_survey(survey_raw, cfg)
    completeness = completeness_guardrail(report, cfg)
    if len(clean) < 10:
        raise ValueError(
            f"Only {len(clean)} valid respondent(s); too few to fit the models.")
    part = derive_respondent_level(clean, cfg)
    part = add_respondent_covariates(part, clean, cfg)

    if logger:
        logger.info("Validation report: %s", report)
        logger.info("Completeness guardrail: %s", completeness)
        if not completeness["passed"]:
            logger.warning("Completeness guardrail failed: only %.1f%% of rows "
                           "are complete.", completeness["complete_share_pct"])
        logger.info("Respondent-level table: %d respondents", len(part))

    rq1 = run_rq1(part, cfg, logger)
    rq2 = run_rq2(part, cfg, logger)
    rq3 = run_rq3(part, cfg, logger)
    rq3_cov = run_rq3(part, cfg, logger,
                      cfg["analysis"]["rq3_model"]["sensitivity_covariates"])
    groups = usage_pattern_groups(part, cfg)
    dup = duplicate_pattern_check(clean, part, cfg, logger)
    exploratory = run_exploratory(part, dup["part_unique"], cfg, logger)
    consistency = consistency_checks(part, cfg, logger)
    if logger:
        logger.info("Descriptive usage-pattern groups:\n%s",
                    groups.round(2).to_string(index=False))
    table = results_table(rq1, rq2, rq3, rq3_cov, groups, dup, consistency,
                          completeness, exploratory)
    return {"survey": clean, "validation": report, "respondents": part,
            "completeness": completeness, "rq1": rq1, "rq2": rq2,
            "exploratory": exploratory,
            "rq3": rq3, "rq3_cov": rq3_cov, "groups": groups,
            "duplicates": dup, "consistency": consistency, "results": table}


def main() -> int:
    parser = argparse.ArgumentParser(description="Analysis pipeline for the social media / procrastination study.")
    parser.add_argument("--config", required=True, help="Path to config.yaml")
    parser.add_argument("--input", required=True, help="Path to survey CSV")
    parser.add_argument("--save", action="store_true",
                        help="Write respondent-level and results tables to data/processed/")
    args = parser.parse_args()

    cfg = load_config(args.config)
    root = Path(args.config).resolve().parent.parent
    logger = setup_logging(root / cfg["reproducibility"].get("log_file", "results/run.log"))
    logger.info("Config: %s | input: %s", args.config, args.input)

    survey_raw = pd.read_csv(args.input)
    out = run_pipeline(survey_raw, cfg, logger)

    if args.save:
        for key, name in (("respondents", "participant_table"),
                          ("results", "results_table")):
            path = root / cfg["output"][name]
            path.parent.mkdir(parents=True, exist_ok=True)
            out[key].to_csv(path, index=False)
            logger.info("Saved %s", path)
    logger.info("Analysis complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
