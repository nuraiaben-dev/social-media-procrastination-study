"""Correctness tests for the respondent-level derivation and the pipeline.

Run from the project root:  pytest -q
Expected values are worked out by hand from the answer scales in
configs/config.yaml (Rarely=1 ... Always=4; <1 h=1, 1-3 h=2, >3 h=3).
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import analyze as A                                    # noqa: E402
from aggregation import (derive_respondent_level_proposed,   # noqa: E402
                         derive_respondent_level_tuned)

CFG = A.load_config(ROOT / "configs/config.yaml")
ID = CFG["columns"]["id"]
METHODS = [A.derive_respondent_level, derive_respondent_level_tuned,
           derive_respondent_level_proposed]


def make_row(rid="R1", hours="1–3 hours", study="Sometimes", proc="Often",
             notif="Rarely", impact="Always", check="Sometimes", **extra):
    row = {c: ("Sometimes" if CFG["scales"][s] is CFG["scales"]["frequency"]
               else "Slightly")
           for c, s in CFG["items"].items() if s != "hours"}
    row.update({"SocialMediaHours": hours, "UsageDuringStudy": study,
                "Procrastination": proc, "NotificationDisruption": notif,
                "AcademicImpact": impact, "CheckingDuringStudy": check,
                "AgeGroup": "18–24", "Gender": "Female",
                "MostUsedPlatform": "Facebook", ID: rid})
    row.update(extra)
    return row


def frame(*rows):
    return pd.DataFrame(rows)


@pytest.mark.parametrize("method", METHODS)
def test_hand_calculated_codes(method):
    data = frame(make_row("R1"),
                 make_row("R2", hours="More than 3 hours", study="Always",
                          proc="Rarely", notif="Always", impact="Rarely",
                          check="Often"))
    out = method(data, CFG).set_index(ID)
    assert out.loc["R1", ["X", "P", "S", "N", "Y", "C", "R"]].tolist() == [2, 3, 2, 1, 4, 2, 1]
    assert out.loc["R2", ["X", "P", "S", "N", "Y", "C", "R"]].tolist() == [3, 1, 4, 4, 1, 3, 0]


@pytest.mark.parametrize("method", METHODS)
def test_frequent_flag_boundary(method):
    """R is 1 for Often (3) and Always (4) only."""
    data = frame(*[make_row(f"R{i}", impact=label) for i, label in
                   enumerate(["Rarely", "Sometimes", "Often", "Always"])])
    out = method(data, CFG).sort_values(ID)
    assert out["R"].tolist() == [0, 0, 1, 1]


def test_all_methods_equal_with_unequal_order_and_ties():
    rng = np.random.default_rng(0)
    labels = list(CFG["scales"]["frequency"])
    rows = [make_row(f"R{i:03d}", study=rng.choice(labels), proc=rng.choice(labels),
                     notif=rng.choice(labels), impact=rng.choice(labels))
            for i in range(60)]
    data = frame(*rows).sample(frac=1, random_state=1)    # shuffled input order
    ref = A.derive_respondent_level(data, CFG).sort_values(ID).reset_index(drop=True)
    for method in METHODS[1:]:
        other = method(data, CFG).sort_values(ID).reset_index(drop=True)[ref.columns]
        pd.testing.assert_frame_equal(ref, other)


def test_validation_drops_missing_and_invalid_and_keeps_duplicates():
    raw = frame(make_row("R1"), make_row("R2"),                  # exact duplicate pattern
                make_row("R3", study=None),                       # missing value
                make_row("R4", proc="Q15: How often ...?"),       # pasted question text
                make_row("R5", gender=" Male ", impact="Often "))   # stray spaces are trimmed
    raw["Gender"] = raw["Gender"].where(raw[ID] != "R5", " Male ")
    clean, report = A.validate_survey(raw, CFG)
    assert report["rows_input"] == 5
    assert report["dropped_missing_values"] == 1
    assert report["dropped_invalid_category"] == 1
    assert report["rows_clean"] == 3
    assert report["exact_duplicate_rows"] == 1          # reported, not removed
    assert set(clean[ID]) == {"R1", "R2", "R5"}
    assert clean.loc[clean[ID] == "R5", "Gender"].iloc[0] == "Male"
    assert clean.loc[clean[ID] == "R5", "AcademicImpact"].iloc[0] == "Often"


def test_validation_assigns_ids_when_missing():
    raw = frame(make_row("x"), make_row("y")).drop(columns=[ID])
    clean, _ = A.validate_survey(raw, CFG)
    assert clean[ID].tolist() == ["R0001", "R0002"]


def test_missing_column_raises():
    raw = frame(make_row("R1")).drop(columns=["Procrastination"])
    with pytest.raises(KeyError):
        A.validate_survey(raw, CFG)


def test_logistic_glm_matches_closed_form_for_binary_predictor():
    """With one binary predictor the MLE odds ratio is the 2x2 cross-product."""
    x = np.r_[np.zeros(100), np.ones(100)]
    y = np.r_[np.ones(20), np.zeros(80), np.ones(50), np.zeros(50)]
    fit = A.logistic_glm(np.column_stack([np.ones(200), x]), y)
    assert np.exp(fit["beta"][1]) == pytest.approx((50 / 50) / (20 / 80), rel=1e-6)


def test_holm_adjust():
    assert A.holm_adjust([0.01, 0.04, 0.03]).tolist() == pytest.approx([0.03, 0.06, 0.06])


def test_end_to_end_on_synthetic_sample():
    raw = pd.read_csv(ROOT / "data/sample/sample_data.csv")
    out = A.run_pipeline(raw, CFG)
    assert out["completeness"]["passed"]
    assert len(out["respondents"]) == 10
    assert {"RQ1", "RQ2", "Guardrail"} <= set(out["results"]["Question"])


def test_spacing_check_runs_on_real_derived_table():
    import spacing_check as sc
    d = pd.read_csv(ROOT / "data/processed/survey_respondent_level.csv")
    X0, _ = sc.design(d, False)
    X1, names = sc.design(d, True)
    assert X1.shape[1] - X0.shape[1] == 4 and len(names) == X1.shape[1]


def test_exploratory_spearman_uses_the_requested_predictor():
    """S rises with P (rho = 1) and N falls with P (rho = -1)."""
    part = pd.DataFrame({"X": [1, 2, 2, 3], "S": [1, 2, 3, 4],
                         "N": [4, 3, 2, 1], "P": [1, 2, 3, 4]})
    assert A.run_rq2(part, CFG, predictor="S")["rho"] == pytest.approx(1)
    assert A.run_rq2(part, CFG, predictor="N")["rho"] == pytest.approx(-1)


def test_survey_figures_are_written(tmp_path):
    import matplotlib
    matplotlib.use("Agg")
    import survey_figures as F
    d = pd.read_csv(ROOT / "data/processed/survey_respondent_level.csv")
    F.save(F.plot_usage_vs_procrastination(d, CFG), tmp_path, "a")
    F.save(F.plot_or_forest(A.run_rq3(d, CFG)), tmp_path, "b")
    assert sorted(f.name for f in tmp_path.iterdir()) == ["a.pdf", "a.png", "b.pdf", "b.png"]
