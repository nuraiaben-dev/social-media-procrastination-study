"""Survey figures of the paper (Fig. 1 and Fig. 2), drawn from the collected data.

    python src/survey_figures.py

Figures are sized for one IEEE column, so their text stays readable in print.
The notebook imports the same functions, so there is one source for each figure.
"""
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import analyze as A

ROOT = Path(__file__).resolve().parents[1]
STYLE = {"font.size": 10, "axes.grid": True, "grid.alpha": 0.3,
         "axes.spines.top": False, "axes.spines.right": False}
SHADES = ["#C6DBEF", "#6BAED6", "#2171B5", "#08306B"]     # sequential blue
COLOURS = {"S": "#0072B2", "N": "#E69F00", "X": "#009E73"}  # Okabe-Ito
MARKERS = {"S": "o", "N": "s", "X": "^"}


def save(fig, folder, name):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    fig.savefig(folder / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(folder / f"{name}.png", dpi=300, bbox_inches="tight")


def plot_usage_vs_procrastination(part, cfg):
    """Share of each procrastination answer within each daily-time group."""
    x_labels = list(cfg["scales"]["hours"])
    p_labels = list(cfg["scales"]["frequency"])
    shares = pd.crosstab(part["X"], part["P"], normalize="index") * 100
    counts = part["X"].value_counts().sort_index()
    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(4.6, 2.9))
        left = np.zeros(len(x_labels))
        for j, name in enumerate(p_labels, start=1):
            vals = shares[j].reindex([1, 2, 3]).fillna(0).to_numpy()
            ax.barh(range(len(x_labels)), vals, left=left, color=SHADES[j - 1],
                    edgecolor="white", label=name)
            for i, v in enumerate(vals):
                if v >= 5.5:
                    ax.text(left[i] + v / 2, i, f"{v:.0f}%", ha="center", va="center",
                            color="white" if j >= 3 else "black")
            left += vals
        ax.set_yticks(range(len(x_labels)),
                      [f"{lab}\n(n = {counts[i + 1]})" for i, lab in enumerate(x_labels)])
        ax.invert_yaxis()
        ax.set_xlim(0, 100)
        ax.set_xlabel("Share of respondents (%)")
        ax.grid(axis="y", visible=False)
        ax.legend(title="Procrastination, P", ncol=4, loc="lower center",
                  bbox_to_anchor=(0.38, 1.0), frameon=False,
                  columnspacing=1.0, handlelength=1.2)
    return fig


def plot_or_forest(rq3):
    """Odds ratios with 95% CI on a log scale."""
    labels = {"S": "Use during\nstudy, S", "N": "Notification\ndisruption, N",
              "X": "Daily time, X"}
    table = rq3.set_index("Term")
    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(4.6, 2.5))
        for y, term in zip((2, 1, 0), labels):
            r = table.loc[term]
            ax.errorbar(r["OR"], y, xerr=[[r["OR"] - r["CI95_Lower"]], [r["CI95_Upper"] - r["OR"]]],
                        fmt=MARKERS[term], color=COLOURS[term], capsize=4, markersize=7, linewidth=2)
            ax.text(r["OR"], y + 0.2, f"{r['OR']:.2f} [{r['CI95_Lower']:.2f}, {r['CI95_Upper']:.2f}]",
                    ha="center", va="bottom")
        ax.axvline(1, color="black", linestyle="--", linewidth=1)
        ax.set_xscale("log")
        ax.set_xlim(0.9, 4)
        ax.set_ylim(-0.4, 2.7)
        ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        ax.set_xticks([1, 1.5, 2, 3, 4], ["1", "1.5", "2", "3", "4"])
        ax.set_yticks((2, 1, 0), list(labels.values()))
        ax.set_xlabel("Odds ratio per answer category (log scale)")
    return fig


def main():
    matplotlib.use("Agg")
    cfg = A.load_config(ROOT / "configs/config.yaml")
    clean, _ = A.validate_survey(pd.read_csv(ROOT / cfg["data"]["real_path"]), cfg)
    part = A.derive_respondent_level(clean, cfg)
    folder = ROOT / cfg["data"]["figures_dir"]
    save(plot_usage_vs_procrastination(part, cfg), folder, "real_fig1_usage_vs_procrastination")
    save(plot_or_forest(A.run_rq3(part, cfg)), folder, "real_fig2_or_forest")
    print("Survey figures saved to", folder)


if __name__ == "__main__":
    main()
