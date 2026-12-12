# Domain Model

This document has three parts: the **study domain** (what is measured and
how the entities relate), the **analysis pipeline** (which components turn
the questionnaire data into results) and the **performance benchmark** of the
respondent-level derivation step, which is a separate synthetic-data experiment.

## 1. Study domain

### Entities

```mermaid
erDiagram
    RESPONDENT ||--|| SURVEY_ANSWERS : "gives"
    RESPONDENT ||--|| RESPONDENT_SUMMARY : "is coded into"
    RESPONDENT_SUMMARY ||--o{ RESULT : "feeds"

    RESPONDENT {
        string respondent_id PK "assigned from file row order"
        string age_group "Below 18, 18-24, 25-34"
        string gender "Female, Male, Other"
        string most_used_platform "Facebook, YouTube, Instagram, ..."
    }
    SURVEY_ANSWERS {
        string SocialMediaHours "3 categories"
        string UsageDuringStudy "Rarely to Always"
        string Procrastination "Rarely to Always"
        string CheckingDuringStudy "Rarely to Always"
        string NotificationDisruption "Rarely to Always"
        string AcademicImpact "Rarely to Always"
        string other_items "10 further ordinal items"
    }
    RESPONDENT_SUMMARY {
        int X "daily time, code 1-3"
        int P "procrastination, code 1-4"
        int S "use during study, code 1-4"
        int N "notification disruption, code 1-4"
        int Y "academic impact, code 1-4"
        int C "checking during study, code 1-4"
        int R "1 if Y is Often or Always"
    }
    RESULT {
        string question "RQ1, RQ2, RQ3, guardrail"
        float estimate
        float ci_lower
        float ci_upper
    }
```

* **Respondent** is the unit of analysis. The survey is a one-off
  questionnaire, so there are no repeated measurements and no aggregation
  across days. The raw file has no identifier; `respondent_id` is assigned
  from the file row order.
* **Survey answers** are the raw ordinal labels (stored with stray spaces such
  as `"Rarely "`, which the validation step trims).
* **Respondent summary** is the analysis table: one row per respondent with
  ordinal codes. All inference (Spearman, logistic model, bootstrap) uses this
  table, and the bootstrap resamples respondents.

### Derived variables

| Variable | Definition | Source column |
|---|---|---|
| X | Code of daily time: *Less than 1 hour* = 1, *1–3 hours* = 2, *More than 3 hours* = 3 | SocialMediaHours |
| P | Frequency code: *Rarely* = 1, *Sometimes* = 2, *Often* = 3, *Always* = 4 | Procrastination |
| S | Frequency code (same scale) | UsageDuringStudy |
| N | Frequency code (same scale) | NotificationDisruption |
| Y | Frequency code (same scale) | AcademicImpact |
| C | Frequency code (same scale); used only for the consistency check | CheckingDuringStudy |
| R | 1 if Y ≥ 3 (*Often* or *Always*), otherwise 0 | derived |

### Business rules

1. A row is valid when every questionnaire item is present and each ordinal
   item holds a label of its own answer scale (the original file has 3 rows
   with a missing answer and 6 rows with a pasted question text in
   `UsageLimitation`).
2. The completeness guardrail requires at least 95% of the file rows to be
   valid (99.4% reached).
3. H1 is directional: Spearman ρ > 0 (RQ2) and OR > 1 for S and N (RQ3),
   with Holm correction across S and N.
4. Exact duplicate rows are **reported, not removed**: the file has no
   identifier, so duplicates cannot be told apart from different respondents
   with identical answers. RQ2 and RQ3 are repeated on unique response
   patterns as a robustness check.

## 2. Analysis pipeline

```mermaid
flowchart TD
    Researcher["Researcher"]
    Config["configs/config.yaml"]
    Raw["data/raw/Social_Media_Impact_OnStudents.csv (anonymous)"]

    subgraph App["Python analysis application (src/)"]
        Validate["validate_survey: trim labels, cleaning rules, quality report"]
        Derive["derive_respondent_level: X, P, S, N, Y, C, R"]
        Guard["completeness guardrail (>= 95% valid rows)"]
        RQ1["RQ1: descriptive estimates, respondent bootstrap"]
        RQ2["RQ2: one-sided Spearman X vs P"]
        RQ3["RQ3: logistic model for R, robust SE, Holm"]
        Dup["duplicate-pattern check and consistency of S vs C"]
    end

    Notebook["notebooks/01_data_analysis.ipynb"]
    Results["data/processed/survey_results_summary.csv"]
    Respondents["data/processed/survey_respondent_level.csv"]
    Figures["reports/figures/real_fig*.png / .pdf"]

    Researcher -->|"runs"| Notebook
    Config --> Validate
    Raw --> Validate
    Validate --> Guard
    Validate --> Derive
    Derive --> RQ1
    Derive --> RQ2
    Derive --> RQ3
    Derive --> Dup
    Guard --> Results
    RQ1 --> Results
    RQ2 --> Results
    RQ3 --> Results
    Dup --> Results
    Derive --> Respondents
    RQ2 --> Figures
    RQ3 --> Figures
    Notebook -.->|"calls the functions above"| App
```

### Component responsibilities

| Component | Implementation | Responsibility |
|---|---|---|
| Validation | `analyze.validate_survey` | Trim labels, assign IDs, apply cleaning rules, report removed rows and duplicate patterns |
| Derivation | `analyze.derive_respondent_level`, `common.encode_ordinal`, `common.frequent_flag` | One row per respondent with X, P, S, N, Y, C, R |
| Statistics | `analyze.run_rq1`, `run_rq2`, `run_rq3`, `usage_pattern_groups` | Estimates, bootstrap CIs, Spearman test, logistic model with robust SEs, Holm correction |
| Guardrails | `analyze.completeness_guardrail`, `duplicate_pattern_check`, `consistency_checks` | Item completeness, robustness on unique patterns, agreement of S and C |
| Entry point | `src/analyze.py` | Command-line run of the whole pipeline, log in `results/run.log` |
| Notebook | `notebooks/01_data_analysis.ipynb` | Executes the pipeline step by step, draws the figures, states conclusions |
| Configuration | `configs/config.yaml` | Column names, answer scales, thresholds, seed, bootstrap size, output paths |

## 3. Performance benchmark (synthetic data only)

A separate experiment compares two implementations of the respondent-level
derivation in step 2. It uses the synthetic sample
`data/sample/sample_data.csv`, not the collected data, and describes software
performance only, not student behaviour.

```mermaid
flowchart TD
    Sample["Synthetic survey CSV"]
    Runner["compare_benchmark.py"]
    Baseline["Baseline: one frame per variable, merged on respondent_id (analyze.py)"]
    Proposed["Proposed: one pass, one table built from coded columns (aggregation.py)"]
    Logs["JSONL timing records"]
    Processing["process_data.py: statistics and bootstrap"]
    Figures["fig1_latency_vs_load, fig2_distribution_boxplot"]

    Sample -->|"loaded before timing"| Runner
    Runner -->|"timed call"| Baseline
    Runner -->|"timed call"| Proposed
    Runner --> Logs --> Processing --> Figures
```

The runner uses `time.perf_counter_ns()` immediately before and after each
derivation call. CSV reading, workload generation, equivalence checks and
log writing are outside the timed section. Each method has 10 warm-up and 100
measured runs per input size (10, 100, 1,000, 10,000 rows), with random
method order. The timing logs in `data/raw/` were recorded in this repository
version on a Linux x86-64 cloud container (see
`data/raw/comparison_run_metadata.json`), so timings will differ on other machines.

Both implementations return identical tables (checked before timing for every
workload). The benchmark and the analysis share the same
`derive_respondent_level` code path, which is why the benchmark stays in the repository.
