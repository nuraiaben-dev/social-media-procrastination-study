# Response to Reviewers (Paper P548)

We thank both reviewers. Our project changed its data source after the first submission: the 14-day diary design was replaced by an anonymous questionnaire of 1,492 valid student responses, and the benchmark now times the respondent-level derivation step. Comments tied only to the old design are marked **N/A (design changed)**, with the reason. Section and table numbers refer to the revised IEEE paper (`paper/main.tex`, 4 pages).

## Reviewer 1 — major

| # | Comment | Response | Where |
|---|---|---|---|
| 1 | Benchmark input unclear (2,400 rows / 200 participants vs 10-row sample) | Input is now defined: the committed 10-row synthetic sample repeated to 10, 100, 1,000, 10,000 rows with unique IDs; one row = one respondent. The old "200 participants" setup no longer exists. | Sec. II-C "Input"; README |
| 2 | Late-submission outcome not defined | **N/A (design changed).** No late-task variable exists. The outcome is now defined: R = 1 if academic impact is Often/Always (answer ≥ 3 of 4). | Sec. II-A |
| 3 | Study variables not defined; RQs not aligned | Variables X, P, S, N, Y, C, R defined with scales; RQ1–RQ4 each map to one analysis. | Sec. I, II-A, II-B |
| 4 | Baseline unjustified; no tuned comparison; "validated" too strong | Added a tuned baseline (one Series per variable, single join) and compare all three. "Validated" replaced by "benchmarked and checked for equal output"; claim limited to the derivation function. | Sec. II-C, Table II, Sec. IV |

## Reviewer 1 — minor

| Comment | Response | Where |
|---|---|---|
| Percentile convention | Stated: linear interpolation (numpy default, type 7) with Eq. (1), cited; the old floor-based formula was wrong for the code and was removed. | Eq. (1) |
| Pre-registration / device evidence inconsistent | **N/A (design changed).** No pre-registration or device log is claimed; the sampling and consent limits are stated instead. | Sec. II-A, IV |
| Remove [8] from pandas/NumPy group; cite Sandve; complete ref [10] authors; "10,000+" | Citations separated (pandas [10], NumPy [11]); Sandve et al. cited [5]; repository reference now has full author names and release v1.1; "10,000+" replaced by "up to 10,000 rows". | Refs; Sec. I, V |
| Fig. 2 CIs hard to see | Redrawn with larger fonts and markers; full-width figure. | Fig. 4 |

## Reviewer 2 — major

| # | Comment | Response | Where |
|---|---|---|---|
| M1 | Outcomes, inference, eligibility, recruitment, sample size, consent/privacy | Outcomes and tests specified (one-sided Spearman, logistic IRLS with HC1 SE, Holm). The source is now cited: secondary data from Mendeley Data (Ahmmed and Ahmed, 2025, CC BY 4.0), an online survey in Dhaka. Recruitment, consent and target size are **not documented on the data page**; we say so, treat the file as anonymous convenience data and do not generalise. | Sec. II-A, II-B, IV; `docs/ethics_risks_tradeoffs.md` |
| M2 | Synthetic workload unclear; vary row count and group count independently | Workload described. Row count and ID count still grow together; we state this as a limitation rather than claim a separation. | Sec. II-C, IV |
| M3 | Aggregation correctness tests | 16 tests: hand-calculated codes, boundary of R, equal output of all methods on shuffled data, missing/invalid/duplicate/space cases, missing column, closed-form odds ratio, Holm. | `tests/`; Sec. II-C |
| M4 | Reproducibility: machine, versions, archive, CI for speedup and tail latency, repeated sessions, memory | Environment table in README and Sec. II-C; paired bootstrap CIs for S (median) and S at p95/p99 in CSV; two sessions (seeds 42, 43); tracemalloc peak memory on two pandas versions; exact versions pinned in `requirements.txt`; release v1.1; `bash run_all.sh`. | Sec. II-C, III-B, III-C; README |
| M5 | Limit validation claims; "mixed-methods" needs a qualitative part | "Mixed-methods" and "validated" removed. Speedup differed between sessions (4.93 vs 5.68) and the memory ranking against the tuned baseline depends on the pandas version (1.011 vs 0.909 MiB with 3.0.5; 1.084 vs 4.584 MiB with 2.2.2); both are reported. | Abstract, Sec. III-B, IV |

## Reviewer 2 — minor

| Comment | Response |
|---|---|
| m1 percentile convention | See Reviewer 1 minor; Eq. (1). |
| m2 "up to 10,000 rows" | Fixed everywhere (paper, README, reports). |
| m3 Fig. 3 readability | Distribution figure now full width with larger text (Fig. 4). |
| m4 Title "The Impact of" | Now "Associations Between Social Media Use and Student Procrastination…". |
| m5 Float placement | Floats are placed after their first reference in the IEEE layout. |
| m6 10–12 peer-reviewed sources | 12 peer-reviewed references plus the dataset and the repository. |

## Not changed
- The questionnaire cannot support causal claims; we kept this as a stated limitation and did not collect new data.
- 75.3% of rows are exact duplicates. We could not verify their cause and report results on all rows and on 369 unique patterns.

## Additional improvements made in the final revision
- **Research gap and contribution** are now stated in the Introduction (modest, empirical: use during study and notifications beside daily time, plus sensitivity to repeated patterns).
- **Robustness:** the text now says plainly that the daily-time odds ratio is not robust to removing repeated patterns (OR 1.31, CI 0.87–1.97, one-sided p = 0.099), while the correlation and the odds ratios for S and N are.
- **Equal-step assumption** of the logistic model is tested (`src/spacing_check.py`): rejected (chi2 = 42.6, 4 df, p < 0.001); step odds ratios are reported and an ordinal model is listed as future work.
- **Wording:** claims that when/how students use social media "matters more" than duration were weakened, because odds ratios of predictors on different scales do not rank importance; the correlation is described as moderate.
- **Measurement limits** (single-item procrastination, self-reported impact, no objective data) are stated as threats to validity.
- **Exploratory correlations** of use during study and notifications with procrastination were added (0.59 and 0.55; 0.57 and 0.54 on unique patterns), so the Conclusion states only what was tested.
- **All four figures** are now drawn by `bash run_all.sh` (`src/survey_figures.py` added); Fig. 1 and 2 have larger text.
- Test warnings removed; 16 tests now.
