# Associations Between Social Media Use and Student Procrastination and Perceived Academic Impact

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.13](https://img.shields.io/badge/python-3.13-blue.svg)](https://www.python.org/downloads/latest/python-3.13/)
[![Status: Analysis](https://img.shields.io/badge/status-data%20analysis-orange.svg)](#)
[![Reproducible](https://img.shields.io/badge/reproducibility-100%25-brightgreen.svg)](#reproducibility)

**Authors:** Nuray Aben (nuraiaben-dev) & Akniet Abish (aknietabish-cpu)

**Course:** Research Methods — Final Exam (Paper + Pitch Defense)  

**Institution:** School of Digital Technologies, Narxoz University, Almaty  

**Date:** October–December 2026

---

## Overview & Research Aim

This repository contains the research protocol, methodology passport card, and reproducible analysis pipeline (including the analysis of the published questionnaire data) for an observational study examining whether students' social media use (daily time, use during study sessions, notification disruption) is associated with more frequent procrastination and with more frequent negative academic impact.

**Research Question(s):**

- **RQ1** (descriptive): How much time do students spend on social media per day, how often do they procrastinate, and how often do they report that their academic performance is affected?
- **RQ2** (associational): Is more daily social media time associated with more frequent procrastination?
- **RQ3** (associational): Are use of social media during study sessions and disruption of study by notifications associated with a higher chance of frequent negative academic impact?

**Core hypothesis (H1 for RQ2):** There is a positive association (Spearman ρ > 0) between daily social media time and procrastination frequency.

**Study Design:** Quantitative observational cross-sectional survey (one questionnaire, 1,501 rows in the provided file), with optional qualitative follow-up interviews proposed for a future study.

**Two kinds of results live here.** (1) The analysis of the published questionnaire data
(1,492 valid respondents), reported in [Analysis of the survey data](#analysis-of-the-survey-data).
The design is observational and cross-sectional, so the findings are associations, not causal effects.
(2) A synthetic-data benchmark of the derivation code ([Week 7 Benchmark](#week-7-benchmark)
and [Task 3 Results](#task-3-results-and-discussion)), which evaluates software performance
only and says nothing about student behaviour.

---

## System Requirements & Prerequisites

**Hardware:**

- Any modern CPU (no GPU required — this is a behavioural study, not a deep-learning workload)
- ≥ 4 GB RAM (8 GB recommended)
- ≥ 500 MB free disk space

**Operating System:**

- macOS 12+, Ubuntu 20.04+, or Windows 10+ (via WSL2 or Anaconda Prompt)

**Software:**

- [Miniconda 23.x+](https://docs.conda.io/en/latest/miniconda.html) or [Anaconda 2023.x+](https://www.anaconda.com/)
- Python 3.13 (package versions are pinned in `requirements.txt`)
- Git 2.30+
- Optional: [Docker Desktop 4.x+](https://www.docker.com/products/docker-desktop/) (see `Dockerfile`)

---

## Repository Structure

```
social-media-procrastination-study/
│
├── README.md
├── LICENSE
├── .gitignore
├── .dockerignore
├── requirements.txt                   # exact versions used for the paper
├── environment.yml                    # conda wrapper around requirements.txt
├── run_all.sh                         # one command: every table and figure
├── Dockerfile
│
├── configs/
│   └── config.yaml
│
├── data/
│   ├── sample/
│   │   └── sample_data.csv            # synthetic, 10 rows
│   ├── raw/
│   │   ├── Social_Media_Impact_OnStudents.csv   # published questionnaire data (anonymous)
│   │   ├── test_run.jsonl             # benchmark logs (synthetic)
│   │   ├── test_run_metadata.json
│   │   ├── test_run_summary.json
│   │   ├── comparison_run.jsonl
│   │   └── comparison_run_metadata.json
│   └── processed/
│       ├── metrics_summary.csv               # benchmark statistics
│       ├── survey_results_summary.csv        # aggregate results, survey data
│       └── survey_respondent_level.csv       # one row per respondent
│
├── docs/
│   ├── methodology.md
│   ├── domain_model.md
│   └── reproducibility_checklist.md
│
├── notebooks/
│   └── 01_data_analysis.ipynb         # analysis of the survey data
│
├── reports/
│   ├── figures/
│   │   ├── real_fig1_usage_vs_procrastination.{png,pdf}
│   │   ├── real_fig2_or_forest.{png,pdf}
│   │   ├── fig1_latency_vs_load.{png,pdf}        # benchmark
│   │   └── fig2_distribution_boxplot.{png,pdf}   # benchmark
│   ├── paper_section_4.md
│   └── task3_report.md                # benchmark report
│
└── src/
    ├── common.py                      # shared helpers (ordinal coding, frequent flag)
    ├── survey_figures.py              # paper Fig. 1 and Fig. 2
    ├── analyze.py                     # validation, X/P/S/N/R, RQ1-RQ3, guardrails
    ├── aggregation.py                 # one-pass derivation (benchmark)
    ├── benchmark.py
    ├── compare_benchmark.py
    ├── process_data.py                # benchmark statistics
    └── visualize.py                   # benchmark figures
```

---
## Quickstart & Reproducibility Guide

### One command

```bash
git clone https://github.com/nuraiaben-dev/social-media-procrastination-study.git
cd social-media-procrastination-study
pip install -r requirements.txt      # Python 3.13
bash run_all.sh                      # every table and figure of the paper
```

### Option A — Conda, step by step

Run the pipeline in a few commands (the survey data are in `data/raw/Social_Media_Impact_OnStudents.csv`):

```bash
# 1. Clone the repository and enter directory
git clone https://github.com/nuraiaben-dev/social-media-procrastination-study.git
cd social-media-procrastination-study

# 2. Create and activate environment
conda env create -f environment.yml
conda activate socialmedia-study
# 3. Analyse the survey data (RQ1-RQ3, guardrails) and save the tables
python src/analyze.py --config configs/config.yaml --input data/raw/Social_Media_Impact_OnStudents.csv --save

# 4. Or smoke-test the same pipeline on the synthetic sample (no real data needed)
python src/analyze.py --config configs/config.yaml --input data/sample/sample_data.csv

# 5. Derivation benchmark (synthetic sample only)
python src/benchmark.py --config configs/config.yaml
```

### Option B — Docker

```bash
docker build -t socialmedia-study .
docker run --rm -v "$PWD":/work socialmedia-study      # runs run_all.sh
```

**Expected output:** the script prints the data-quality report, descriptive estimates, the Spearman ρ with a directional p-value, the odds-ratio model, the usage-pattern groups and the guardrail checks, and writes a log file to `results/run.log`. With `--save` it also writes `data/processed/survey_results_summary.csv` and `data/processed/survey_respondent_level.csv`.

---

## Expected Results / Benchmark Table

The table below summarises the metrics defined in the protocol. Estimated values for the survey data are in [Analysis of the survey data](#analysis-of-the-survey-data).

| Metric | Role | Formula / Definition | Collection Source | Expected Direction |
|---|---|---|---|---|
| Procrastination **P** | Primary (RQ2 outcome) | Frequency code 1–4 (*Rarely* … *Always*) | Questionnaire item `Procrastination` | — |
| Daily social media time **X** | Primary (RQ2 predictor) | Category code 1–3 (< 1 h, 1–3 h, > 3 h) | Questionnaire item `SocialMediaHours` | — |
| Frequent-impact rate **R** | Primary (RQ3 outcome) | 100 × respondents with `AcademicImpact` ≥ *Often* / respondents | Questionnaire item `AcademicImpact` | — |
| Spearman **ρs** | Primary (RQ2 effect) | Rank correlation between X and P | Derived | ρs > 0 (H1) |
| Adjusted **OR** | Primary (RQ3 effect) | exp(β) from logistic regression of R on S, N, X (per answer category) | Derived | OR > 1 (H1) |
| Item completeness | Guardrail | 100 × valid rows / file rows (≥ 95% required) | Questionnaire file | ≥ 95% |
| Duplicate patterns | Guardrail | Share of rows identical to an earlier row; RQ2/RQ3 repeated on unique patterns | Questionnaire file | Report only |
| S vs C consistency | Guardrail (secondary) | Spearman between `UsageDuringStudy` and `CheckingDuringStudy` | Questionnaire file | Report only |

**Baseline / Reference group:** Students with infrequent use of social media during study *and* infrequent notification disruption (the "neither" pattern group). Ordinal predictors S, N, X are the primary adjusted predictors.

---

## Methodology Passport Card

The full **Methodology Passport Card** (Task 2 submission document) is available at:

📄 [`docs/methodology.md`](docs/methodology.md)

It contains: research type, hypotheses H0/H1, variable matrix (independent / dependent / controlled), primary and guardrail metrics, the baseline definition, and a table of how the earlier diary-based protocol was adapted to the questionnaire data.

---

## Reproducibility

- Exact dependency versions are pinned in `requirements.txt` (used by conda, pip and Docker).
- All experiment parameters live in `configs/config.yaml`.
- Random seeds for resampling are fixed in the config.
- The analysis script is deterministic given the same inputs.
- A reviewer-facing audit checklist is at [`docs/reproducibility_checklist.md`](docs/reproducibility_checklist.md).

---

## Data & Privacy

- The published questionnaire data (`data/raw/Social_Media_Impact_OnStudents.csv`, 1,501 rows, one row per respondent) are published in this repository so that the analysis can be reproduced.
- The file contains no names, contact details or identifiers: only age group, gender, most used platform and ordinal answers. The pipeline assigns `R0001`… from the row order for internal use only.
- Please do not attempt to re-identify respondents.
- A synthetic `data/sample/sample_data.csv` (10 rows) is included for pipeline testing and the derivation benchmark.
- Derived outputs (`data/processed/survey_respondent_level.csv`, `data/processed/survey_results_summary.csv`) and figures are produced by `src/analyze.py` and the notebook.

---

## Citation

If you reference this protocol, please cite:

```bibtex
@misc{aben2026socialmedia,
  author       = {Aben, Nuray and Abish, Akniet},
  title        = {Associations Between Social Media Use and Student Procrastination
                  and Perceived Academic Impact: Research Protocol and Reproducible Pipeline},
  year         = {2026},
  publisher    = {GitHub},
  howpublished = {\url{https://github.com/nuraiaben-dev/social-media-procrastination-study}},
  note         = {Research protocol and analysis of questionnaire data}
}
```

---

## License

The code is licensed under the **MIT License** — see the [LICENSE](LICENSE) file. The questionnaire data belong to their authors (Ahmmed & Ahmed, 2025) and are redistributed under **CC BY 4.0**.

---

## References

1. Tuckman, B. W. (1991). The Development and Concurrent Validity of the Procrastination Scale. *Educational and Psychological Measurement*, 51(2), 473–480. https://doi.org/10.1177/0013164491512022
2. Ahmmed, J., & Ahmed, F. (2025). *Dataset on Social Media Usage, Academic Performance, and Productivity Behaviors among Students*. Mendeley Data, V1. https://doi.org/10.17632/zv45t3hx2r.1 (CC BY 4.0)

## Analysis of the survey data

**Source.** Secondary data, not collected by us: Ahmmed, J., & Ahmed, F. (2025). *Dataset on Social Media Usage, Academic Performance, and Productivity Behaviors among Students*. Mendeley Data, V1. https://doi.org/10.17632/zv45t3hx2r.1 (CC BY 4.0). An online survey of students in Dhaka, Bangladesh.

**Data.** 1,501 questionnaire rows, 1,492 valid respondents (9 rows excluded: 3 with a missing answer and 6 where a question text had been pasted into the answer column). The unit of analysis is the **respondent**: every row is one student answering once, so there is no aggregation across days, and bootstrap intervals resample respondents. All answers are ordinal, so the tests are rank-based (Spearman) or use a binary outcome (logistic model); ORs are per one answer category.

| Question | Result (95% CI) |
|---|---|
| RQ1: respondents with more than 3 h of social media per day | 52.8 (50.3–55.4) % |
| RQ1: procrastinate often or always | 52.2 (49.5–54.6) % |
| RQ1: academic performance affected often or always (R) | 49.9 (47.2–52.3) % |
| RQ2: Spearman ρ (X vs P), one-sided | 0.40 (0.36–0.45), p < 0.001 |
| Exploratory: Spearman ρ (S vs P) | 0.59 (0.56–0.63) |
| Exploratory: Spearman ρ (N vs P) | 0.55 (0.51–0.59) |
| RQ3a: OR for use during study S (Holm p < 0.001) | 2.00 (1.70–2.35) per category |
| RQ3b: OR for notification disruption N (Holm p < 0.001) | 2.60 (2.21–3.07) per category |
| OR for daily time X (one-sided p < 0.001) | 1.51 (1.22–1.86) per category |

Daily social media time and procrastination are moderately and positively associated (H1 for RQ2 supported). Frequent use during study and frequent notification disruption are each associated with higher odds of frequent academic impact; descriptively, 15.3% of respondents with neither pattern report frequent impact versus 80.6% of those with both. Adding age group and gender hardly changes the estimates. **Robustness:** 75.3% of the 1,492 rows are exact copies of another row (369 unique response patterns). On the unique patterns the results for RQ2 (ρ = 0.38, 95% CI 0.28–0.48), S (OR 1.99) and N (OR 2.51) are almost unchanged, but the association of daily time X becomes weaker and its interval includes 1 (OR 1.31, 95% CI 0.87–1.97). The data are cross-sectional and self-reported, so these are associations, not causal effects. Limitations (unknown sampling, duplicate rows, only item names known for most questions, protocol covariates not collected) are listed in the notebook.

![Procrastination by daily social media time](reports/figures/real_fig1_usage_vs_procrastination.png)

![Odds ratios for frequent academic impact](reports/figures/real_fig2_or_forest.png)

**Reproduce:**

```bash
python src/analyze.py --config configs/config.yaml --input data/raw/Social_Media_Impact_OnStudents.csv --save
jupyter notebook notebooks/01_data_analysis.ipynb
```

Artifacts: [executed notebook](notebooks/01_data_analysis.ipynb), [aggregate results](data/processed/survey_results_summary.csv), [domain model](docs/domain_model.md), [methodology](docs/methodology.md).

## Week 7 Benchmark

The benchmark measures the execution time of
`derive_respondent_level` on the 10-row synthetic sample.
CSV reading, validation, file writing and console output are outside
the timed section.

### Run

With the project environment installed:

```bash
conda activate socialmedia-study
python src/benchmark.py --config configs/config.yaml
```

Settings are stored in `configs/config.yaml`.

### Test results

10 warm-up runs were excluded from summary statistics.
All 100 measured runs completed successfully.

| Metric | Value |
|---|---:|
| Successful runs | 100 |
| Failed runs | 0 |
| Mean | 4.939 ms |
| Median | 4.904 ms |
| p95 | 5.179 ms |
| p99 | 5.292 ms |

These timings describe one local test on synthetic data.
They are not findings about student behaviour.
Timings may differ across machines and runs.

### Output files

- `data/raw/test_run.jsonl`: individual measurements,
  labelled as warm-up or measurement.
- `data/raw/test_run_metadata.json`: environment and configuration.
- `data/raw/test_run_summary.json`: summary statistics.

Only synthetic benchmark outputs are committed.
Benchmark outputs use the synthetic sample only.

## One-command run and tests

```bash
bash run_all.sh            # tests, analysis, all four figures, benchmark processing, memory, tables
bash run_all.sh --rerun    # additionally repeats the two timing sessions (timings will differ)
python src/spacing_check.py  # equal-step check for S and N (data/processed/spacing_check.csv)
python -m pytest -q tests  # 16 correctness tests (hand-calculated cases, edge cases)
```

The numbers in the README, reports and paper tables come from
`python src/benchmark_tables.py`, which reads `data/processed/*.csv`.
Ethics, risks and trade-offs: [docs/ethics_risks_tradeoffs.md](docs/ethics_risks_tradeoffs.md).

## Task 3 Results and Discussion

*Performance benchmark of the derivation step. All data in this section are synthetic.*

### Experimental setup

Three implementations of the respondent-level derivation were compared
(answer labels to ordinal codes X, P, S, N, Y, C and the frequent-impact flag R):

- **Baseline:** one frame per variable followed by table merges on the respondent ID.
- **Tuned baseline:** one Series per variable indexed by the respondent ID and joined once.
  It was added so that the proposed method is not compared only with a weak reference.
- **Proposed:** one table built in a single pass from the coded columns.

**Benchmark input.** The workloads are the committed 10-row synthetic sample repeated
to 10, 100, 1,000 and 10,000 rows with unique respondent IDs. One row is one respondent,
so row count and number of distinct IDs grow together; their separate effects were not
isolated. The real survey (1,492 valid rows) is not used for timing.

**Percentile convention.** All percentiles (p25, p75, p95, p99) use linear interpolation between order
statistics (numpy default, "type 7"): p_q = x_(j) + g (x_(j+1) - x_(j)), with h = (n-1) q/100,
j = floor(h) and g = h - j.

Outputs of all three methods matched for every workload before timing.
Each method completed 10 warm-up and 100 measured runs per workload, in two independent
sessions (seeds 42 and 43). Method order was randomized within paired repetitions.
All measured runs succeeded (error rate 0%). Speedup S = median of the baseline divided by
median of the compared method; its 95% CI is a paired bootstrap (5,000 resamples, seed 42).
Peak memory was measured separately with `tracemalloc` (5 repeats).

**Environment.** Linux x86-64 container, 2 CPU cores, about 7 GiB RAM, Python 3.13,
pandas 3.0.5, numpy 2.5.3 (pinned in `requirements.txt`). Commands: `python src/compare_benchmark.py --seed 42`,
`python src/compare_benchmark.py --seed 43 --output data/raw/comparison_run_session2.jsonl`,
`python src/process_data.py`, `python src/memory_benchmark.py`, `python src/visualize.py`.
Metadata: `data/raw/comparison_run_metadata.json`. An older stack (Python 3.11, pandas 2.2.2) gives identical derived data (max difference about 1e-13); timings are machine dependent.

### Results

Median execution time (ms), speedup S and 95% bootstrap CI, peak memory.

| Rows | Baseline, ms | Tuned baseline, ms | Proposed, ms | S tuned | S proposed (95% CI) | S proposed, session 2 |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 5.03 | 2.04 | 1.61 | 2.46 | 3.12 (3.07–3.16) | 3.18 |
| 100 | 5.22 | 2.01 | 1.59 | 2.60 | 3.29 (3.25–3.34) | 3.36 |
| 1,000 | 6.00 | 2.16 | 1.71 | 2.77 | 3.52 (3.47–3.55) | 3.66 |
| 10,000 | 13.52 | 3.44 | 2.75 | 3.93 | 4.93 (4.88–4.96) | 5.68 |

| Rows | Peak memory baseline, MiB | tuned, MiB | proposed, MiB | S p95 | S p99 |
|---:|---:|---:|---:|---:|---:|
| 10 | 0.051 | 0.040 | 0.020 | 2.88 | 2.98 |
| 100 | 0.063 | 0.050 | 0.029 | 3.40 | 3.73 |
| 1,000 | 0.221 | 0.133 | 0.119 | 3.63 | 4.08 |
| 10,000 | 1.801 | 0.909 | 1.011 | 4.92 | 4.68 |

Medians of session 1 (ms) and speedups S relative to the baseline are shown above;
the tables are generated by `python src/benchmark_tables.py`.

The proposed method had the lowest median at every size, but the tuned baseline already
removes much of the gap (S = 2.46 to 3.93). At 10,000 rows the proposed method uses slightly
more peak memory than the tuned baseline (1.011 vs 0.909 MiB), so the gain is a speed-for-memory
trade-off, not a free improvement. This ranking depends on the pandas version: with pandas 2.2.2 (Python 3.11) the peaks at 10,000 rows were 1.084 (one-pass), 4.584 (tuned) and 2.716 MiB (baseline); see `data/processed/memory_summary_pandas222.csv`. Speedup at 10,000 rows differed between sessions
(4.93 vs 5.68), so single-session intervals understate real variability.
These results are about the derivation function on synthetic data only.

### Scientific figures

![Median execution time and bootstrap 95% confidence intervals](reports/figures/fig1_latency_vs_load.png)

![Execution-time distributions and median confidence intervals](reports/figures/fig2_distribution_boxplot.png)

Vector exports:
[Figure 1 PDF](reports/figures/fig1_latency_vs_load.pdf) |
[Figure 2 PDF](reports/figures/fig2_distribution_boxplot.pdf)

### Reproduce the analysis

After installing and activating the project environment:

```bash
python src/process_data.py
python src/visualize.py
```

To collect a new comparison log:

```bash
python src/compare_benchmark.py --config configs/config.yaml
```

This command overwrites the comparison log. Re-run processing and
visualization afterwards; numerical results may differ.

### Domain model

See the [study domain model, analysis pipeline and benchmark measurement boundaries](docs/domain_model.md).
### Limitations

The benchmark used one computer and repeated synthetic sample data.
Increasing workload size increased both row count and respondent
count. Their effects were not isolated.

Bootstrap intervals use 5,000 resamples with seed 42 and describe
within-session uncertainty under an independent-run assumption.
They do not capture differences across machines or separate sessions.
With 100 measurements per group, p99 estimates are approximate.

These benchmark results evaluate software performance. The behavioural hypotheses
are tested in [Analysis of the survey data](#analysis-of-the-survey-data).

### Analysis artifacts

- [Full statistical summary](data/processed/metrics_summary.csv)
- [Comparison measurements](data/raw/comparison_run.jsonl)
- [Experiment metadata](data/raw/comparison_run_metadata.json)
