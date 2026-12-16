# Methodology Passport Card

**Project:** Associations Between Social Media Use and Student Procrastination and Perceived Academic Impact

**Authors:** Nuray Aben (nuraiaben-dev) & Akniet Abish

**Repository:** https://github.com/nuraiaben-dev/social-media-procrastination-study

**Date:** October–December 2026 (updated for the questionnaire dataset `Social_Media_Impact_OnStudents.csv`)

---

## 1. Research Type

**Quantitative, observational, cross-sectional survey study.**

**Justification:**
- The core research questions (RQ2, RQ3) are **associational and quantitative**: they relate self-reported social media time and study-time use patterns to procrastination and to perceived academic impact.
- **RQ1** is purely descriptive (how much students use social media, how often they procrastinate, how often their studies are affected).
- The data are one questionnaire answered once by each respondent, so the design cannot separate cause and effect and gives no information about change over time.

The study is **observational**, not experimental. No exposure is manipulated. An optional app-limit intervention (A/B) and optional qualitative follow-up interviews (8–12 students, to understand *why* students open social media during study sessions) are proposed for a future study and are not part of this protocol.

---

## 2. Hypotheses

### RQ2 — Association between daily social media time and procrastination

- **H0:** The population Spearman correlation between daily social media time (X) and procrastination frequency (P) is zero (ρs = 0).
- **H1:** The correlation is positive (ρs > 0).

*Directional hypothesis, specified before inspecting data.*

### RQ3a — Use during study sessions and frequent academic impact

- **H0:** The adjusted odds ratio (OR) for frequent academic impact (R = 1) associated with one more category of use during study (S) is 1.
- **H1:** It exceeds 1.

### RQ3b — Notification disruption and frequent academic impact

- **H0:** The adjusted odds ratio for frequent academic impact associated with one more category of notification disruption (N) is 1.
- **H1:** It exceeds 1.

*RQ3a and RQ3b are separate contrasts, adjusted for the other pattern and for daily time X. Holm correction is applied across the two tests at α = 0.05.*

### RQ1 — Descriptive

Answered by estimates and 95% confidence intervals; no hypothesis test (no unsupported normative threshold).

---

## 3. Research Questions

| RQ | Type | Question |
|---|---|---|
| RQ1 | Descriptive | How much time do students spend on social media per day, how often do they procrastinate, and how often do they report that their academic performance is affected? |
| RQ2 | Associational | Is more daily social media time associated with more frequent procrastination? |
| RQ3 | Associational | Are use of social media during study sessions and disruption by notifications associated with a higher chance of frequent academic impact? |

---

## 4. Variable Matrix

All variables come from the questionnaire. Frequency items use *Rarely (1) < Sometimes (2) < Often (3) < Always (4)*; the questionnaire has no "Never" option. Intensity items use *Not at all (1) … Significantly (4)*.

| Class | Variable & Operational Definition | Role / Type |
|---|---|---|
| **Independent predictor** | **X** — Daily social media time (`SocialMediaHours`): *Less than 1 hour (1)*, *1–3 hours (2)*, *More than 3 hours (3)*. | Ordinal exposure (RQ2); covariate for RQ3 |
| **Independent predictor** | **S** — Use during study sessions (`UsageDuringStudy`), frequency code 1–4. | Ordinal pattern (RQ3a) |
| **Independent predictor** | **N** — Study interrupted by notifications (`NotificationDisruption`), frequency code 1–4. | Ordinal pattern (RQ3b) |
| **Dependent outcome** | **P** — Procrastination (`Procrastination`), frequency code 1–4. | Ordinal outcome (RQ2) |
| **Dependent outcome** | **Y** — How often academic performance is affected (`AcademicImpact`), frequency code 1–4; **R** = 1 when Y ≥ 3 (*Often* or *Always*). | Binary outcome R (RQ3) |
| **Measured covariates** | Age group (`AgeGroup`: Below 18, 18–24, 25–34), gender (`Gender`), most used platform (`MostUsedPlatform`). | Potential confounders; measured, not held constant |
| **Consistency item** | **C** — Checking social media during study (`CheckingDuringStudy`), frequency code 1–4. | Used only to check that S is answered consistently |
| **Other items (descriptive)** | Focus reduction, coursework distraction, time-management difficulty, multitasking, time lost, study delay, usage limitation, productivity without social media, break frequency, productivity impact. | Described in the notebook; not part of the confirmatory tests |
| **Controlled procedures** | Same questionnaire, same answer scales and coding, same cleaning rules for every respondent. | Procedural standardisation |

**Note on "independent variable":** Since no exposure is manipulated, "independent variable" here means a **measured predictor**, not a randomly assigned treatment. The two study-time patterns (S, N) are retained separately.

**Note on measurement level:** Every item is ordinal, so means of the codes are shown only for orientation. The confirmatory analysis uses a rank correlation (RQ2) and a logistic model for a binary outcome (RQ3); odds ratios are **per one answer category**, not per hour or per message.

---

## 5. Metrics and Baseline

### Primary Metrics

| Metric | Definition / Formula | Hypothesis |
|---|---|---|
| **Spearman ρs** | Correlation of ranked X and P values; average ranks for ties | RQ2 effect estimate, with bootstrap interval and directional test |
| **Adjusted OR** | exp(β) from logit P(R = 1) = β₀ + βS·S + βN·N + βX·X (+ γ′C) | RQ3 effect estimate, robust (HC1) standard errors |
| **Procrastination P** | Ordinal code 1–4; also the share answering *Often* or *Always* | RQ2 outcome |
| **Frequent-impact rate R** | 100 × (respondents with Y ≥ 3) / respondents | RQ3 outcome |
| **Daily time X** | Ordinal code 1–3; also the share with *More than 3 hours* | RQ2 predictor |

### Guardrail Metrics

| Guardrail | Threshold / Rule | Purpose |
|---|---|---|
| **Item completeness** | At least 95% of the file rows must have every item present and valid | Data-quality guardrail |
| **Duplicate response patterns** | Report the share of exact duplicate rows; repeat RQ2 and RQ3 on unique patterns only | Robustness; nobody is removed from the main analysis |
| **Consistency of study-time items** | Spearman between S and C, share of identical answers | Measurement guardrail; reported only |

### Baseline / Reference Group

- **Primary RQ2 analysis:** the full ordinal scale of X across the sample — no arbitrary high/low split.
- **RQ3 descriptive comparison:** four naturally occurring groups defined by *frequent* (Often/Always) use during study (S) and *frequent* notification disruption (N):
  1. **Neither** pattern (reference group)
  2. Study-time use only
  3. Notifications only
  4. Both patterns
- **Ordinal S, N and X** remain the primary adjusted predictors, avoiding loss of information.
- These are **naturally occurring comparison groups**, not randomised control groups. Adjusted comparisons reduce measured confounding but do not eliminate it.

### Excluded Metrics

CPU/GPU usage, memory, FLOPs, and API latency are **excluded** from the behavioural analysis — they are unrelated to the hypotheses. (Execution time is reported only in the separate synthetic-data benchmark of the derivation code.)

---

## 6. Threats to Validity (summary)

| Threat | Consequence | Mitigation |
|---|---|---|
| **Internal validity** — reverse direction & confounding | Students may use social media more because they already procrastinate; workload can affect both | Cautious association wording; measured covariates (age group, gender); later randomised extension |
| **Construct validity** — self-report, coarse categories, single items | Time is reported in only three categories, items share the same self-report source, and wording of the items is known only from the column names | Rank-based methods; consistency check of S against C; report limitations |
| **External validity** — unknown sampling | The file does not describe how respondents were recruited; most are 18–24 | Report the age/gender/platform profile; do not generalise to all students |
| **Statistical validity** — duplicate patterns & multiple tests | 75% of the rows repeat another row, so the effective sample may be much smaller; false positives from several tests | Duplicate-pattern robustness analysis; Holm correction; intervals instead of p-values alone |
| **Data quality** | Question text pasted into an answer column; missing answers | Predefined cleaning rules; every excluded row counted |

---

## 7. Data Collection Procedure (outline)

1. **Instrument:** a questionnaire with 16 ordinal items plus age group, gender and most used platform (the dataset provided for this study).
2. **Collect:** each respondent answers once; the file contains no names or identifiers.
3. **Clean:** apply the predefined rules (trim spaces, drop missing and invalid answers), assign respondent IDs from the file order, derive X, P, S, N, Y, C, R.
4. **Lock** the cleaned dataset and analysis plan before testing hypotheses.
5. **Analyse** associations with uncertainty intervals; run the duplicate-pattern robustness check.

---

## 8. Reproducibility

- Questionnaire coding (answer scales), preprocessing rules, and the analysis script are preserved in the repository.
- Software environment and random seeds are pinned in `requirements.txt` and `configs/config.yaml`.
- The questionnaire file is anonymous and is committed to the repository.

---

## 9. Collected data and deviations from the earlier protocol

**Data source.** Secondary data: Ahmmed, J., & Ahmed, F. (2025). *Dataset on Social Media Usage, Academic Performance, and Productivity Behaviors among Students*. Mendeley Data, V1. https://doi.org/10.17632/zv45t3hx2r.1 (CC BY 4.0). 1,501 rows in `data/raw/Social_Media_Impact_OnStudents.csv` (19 columns, one row per respondent); 1,492 analysed.

The project was first designed for a 14-day diary study of short-form video (TikTok, Reels, Shorts) with a Tuckman procrastination scale, a deadline log and device screen time. The questionnaire dataset does not contain these measures, so the topic and the operational definitions were adapted. The structure of the study (RQ1 descriptive, RQ2 correlation, RQ3 two patterns with Holm correction, guardrails, baseline group, benchmark) is kept.

| Topic | Earlier protocol (diary data) | Applied to the questionnaire data |
|---|---|---|
| Exposure | Short-form video minutes per day (14-day diary) | Social media time per day, 3 categories (`SocialMediaHours`); all platforms (the most used one is a covariate) |
| Procrastination P | 16-item Tuckman score (16–64) | Single item `Procrastination`, frequency 1–4 |
| Pattern S | Share of days with viewing during study | `UsageDuringStudy`, frequency 1–4 |
| Pattern B (bedtime) | Share of days with viewing before bed | Replaced by N: `NotificationDisruption` (no bedtime item exists in the data) |
| Outcome L / A | Late tasks per tasks due (count with offset) | Binary R: academic impact *Often/Always* (`AcademicImpact`) |
| RQ3 model | Poisson with offset log A, IRR | Logistic regression, OR per answer category, robust (HC1) SE |
| Unit of analysis | Participant (aggregated from 14 days) | Respondent (one row each); no aggregation across days |
| Completeness guardrail | ≥ 10 of 14 valid diary days | ≥ 95% of rows with every item valid (99.4% reached) |
| Proxy discrepancy | Diary minutes vs device minutes | Duplicate-pattern robustness check and S-vs-C consistency check |
| Sensitivity covariates | Age, gender | Age group, gender |
| Reference group | "Neither" pattern; empty at participant level, so a 50% threshold was used | "Neither" = infrequent S and infrequent N; non-empty (463 respondents) |
| RQ1 | Mean with percentile bootstrap CI | Means of ordinal codes and shares with percentile bootstrap CI (2,000 respondent resamples, seed 42) |
| High/low split | Not used | Not used for the tests; "frequent" (≥ Often) is used only to define a binary outcome and descriptive groups |

**Guardrails applied.** Item completeness passed (1,492 of 1,501 rows, 99.4%). Duplicate patterns: 1,123 of 1,492 rows repeat an earlier row (75.3%; 369 unique patterns). Consistency of the two study-time items: Spearman 0.58.

---

## References

1. Tuckman, B. W. (1991). The Development and Concurrent Validity of the Procrastination Scale. *Educational and Psychological Measurement*, 51(2), 473–480. https://doi.org/10.1177/0013164491512022
2. Ahmmed, J., & Ahmed, F. (2025). *Dataset on Social Media Usage, Academic Performance, and Productivity Behaviors among Students*. Mendeley Data, V1. https://doi.org/10.17632/zv45t3hx2r.1 (CC BY 4.0)
