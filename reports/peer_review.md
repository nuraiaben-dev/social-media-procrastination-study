# Peer Review Report

**Paper Title:** The Impact of Social Media Use on Student Procrastination and Perceived Academic Impact: Research Protocol and Reproducible Pipeline

**Reviewer:** Aben Nurai & Abish Akniet

**Date:** December 2026

---

### 1. Summary of the Paper
The paper presents a reproducible data-processing pipeline and the analysis of an observational questionnaire study on the relationship between social media use and student procrastination (1,492 valid respondents). The behavioural findings are reported as associations from cross-sectional, self-reported data. Separately, the authors evaluate the engineering readiness of their pipeline on synthetic data: a baseline derivation method (one frame per variable, merged) is compared with a proposed one-pass method across workloads from 10 to 10,000 rows. Results suggest the proposed method reduces median execution time by 3.10x to 4.77x with a 0% error rate. The benchmark claims no behavioral findings and validates the software as a fast and reproducible tool.

### 2. Strengths of the Paper
*   **Reproducibility:** The authors provide a fully executable Jupyter Notebook, fixed random seeds (42), and a clear `requirements` file, making the experiment highly reproducible.
*   **Rigorous Metrics:** The use of bootstrap 95% confidence intervals, p95/p99 percentiles, and warm-up filtering demonstrates a strong understanding of statistical benchmarking.
*   **Honest Limitations:** The Threats to Validity section is clearly structured (Internal, External, Construct) and appropriately hedges claims (e.g., "Results suggest..." rather than "Results prove...").

### 3. Major Comments (Actionable Critical Flaws)
*   **Clarity on Data Origin:** The behavioural analysis uses a real questionnaire file, whereas the benchmark uses a 10-row *synthetic* sample repeated to larger sizes. The text should state this explicitly wherever a number is reported, so readers do not mix the two kinds of results. I recommend adding a sentence in the Methodology clarifying this.
*   **Data Quality and Duplicates:** About 75% of the questionnaire rows are exact copies of another row and the file has no identifier or sampling description. The authors report this and repeat the main tests on unique response patterns, but the Methodology should also discuss possible causes (repeated submissions, oversampling) and what they imply for the effective sample size.
*   **Missing Baseline Literature:** The Discussion compares the proposed method to the baseline implementation but does not cite external work on efficient pandas aggregation (e.g., using `groupby().agg()` vs `merge()`). Adding 1-2 references to performance engineering literature would strengthen the context.

### 4. Minor Comments (Formatting & Style)
*   In Table 2, only the median values should be bold (the caption says "Best median per row in bold"), not the speedup.
*   Equation 4 defines speedup as a ratio of medians. Please add a brief note that speedup > 1 indicates the proposed method is faster (this is currently implied but could be explicit).
*   The bibliography currently has 3 entries. IEEE standards typically expect 10-12 peer-reviewed sources for a full paper. Please expand the Literature Review and references.

### 5. Final Verdict
**Recommendation: Major Revision**

**Justification:** The paper has a strong technical foundation and excellent reproducibility. However, the lack of clarity on data origin (simulated vs. real) and the limited bibliography (3 sources) are significant enough to require revision. Once these are addressed, the paper would be suitable for acceptance.

---

**Reviewer's Signature:** [Аноним]
