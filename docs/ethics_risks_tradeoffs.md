# Ethics, risks, trade-offs and scope

This note records the professional judgments behind the project (ABET PI 4.3).

## Data and ethics
- The survey file `Social_Media_Impact_OnStudents.csv` is a public, anonymous file published on Mendeley Data under CC BY 4.0 (Ahmmed, J., & Ahmed, F. (2025). *Dataset on Social Media Usage, Academic Performance, and Productivity Behaviors among Students*. Mendeley Data, V1. https://doi.org/10.17632/zv45t3hx2r.1 (CC BY 4.0)). We did not collect it; it is an online survey of students in Dhaka, Bangladesh. It has no names or contact data; no re-identification was attempted.
- How respondents were recruited, whether consent was given and what the sample size target was are **not documented** in the file or on its data page. Results therefore describe this file only and are not generalized to all students.
- Only the original file and derived tables are stored. No personal data was added.

## Risks and how they are handled
| Risk | Handling in the project |
|---|---|
| 75.3% of rows are exact duplicates (1,123 of 1,492) | Reported, never silently removed; all models are re-run on the 369 unique patterns |
| Self-reported ordinal answers; one source for all variables | Wording is "association", not "impact"; no causal claim |
| Reverse causality (procrastinators may use social media more) | Stated as a limitation; cross-sectional data cannot separate the direction |
| Pasted question text or missing answers (9 rows) | Excluded by a documented rule and counted in the validation report |
| Several tests on one outcome | Holm correction across the usage-during-study and notification predictors |
| Benchmark gain may not generalize | Two sessions, tuned baseline, CIs, memory; synthetic data only |

## Trade-offs
- **Speed vs. memory.** The one-pass method is fastest but at 10,000 rows uses slightly more peak memory (1.011 MiB) than the tuned baseline (0.909 MiB). This ranking depends on the pandas version: with pandas 2.2.2 (Python 3.11) the peaks at 10,000 rows were 1.084 (one-pass), 4.584 (tuned) and 2.716 MiB (baseline); see `data/processed/memory_summary_pandas222.csv`.
- **Simplicity vs. speed.** The tuned baseline keeps the simple join logic and already gives S = 2.46–3.93.
- **Own logistic regression vs. library.** The IRLS code was checked against a closed-form odds ratio in `tests/`; a library would be the first choice if the pipeline grows.
- **Spearman vs. Pearson.** Answers are ordinal with ties, so rank correlation is used.
- **Odds ratios per answer step.** Easy to read, but assume equal spacing between categories. `src/spacing_check.py` tests this: the assumption is rejected (likelihood-ratio chi2 = 42.6, 4 df, p < 0.001); the step odds ratios are 1.25 / 2.66 / 1.42 for S and 0.73 / 4.66 / 2.49 for N. The per-category OR is an average and should not be read as a constant step. An ordinal (proportional-odds) model would be the next step.
- **Single-item procrastination measure.** A validated multi-item scale and objective measures (grades, logged screen time) are not available in the file.

## Scope
The benchmark covers the `derive_respondent_level` step on synthetic rows (10 to 10,000), one machine, two sessions. It is *benchmarked and checked for equal output*, not "validated". The questionnaire analysis covers one survey file and reports associations only.
