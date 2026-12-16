## 4. Experimental Results & Discussion

### 4.1 Formal Definitions of Metrics

All timing measurements are reported in milliseconds (ms). For each experimental condition, we collect $n = 100$ measured runs after discarding $n_{warmup} = 10$ warm-up runs. Let $x_1, \dots, x_n$ denote the execution times of the measured runs. The formal definition of the median and aggregated metrics (percentiles, confidence intervals, and speedup) are provided in the equations below.

**Median execution time.** The median is the 50th percentile of the measured execution times:

$$
median(x) =
\begin{cases}
x_{((n+1)/2)}, & n \text{ odd} \\
(x_{(n/2)} + x_{((n/2)+1)}) / 2, & n \text{ even}
\end{cases}
$$

where $x_{(1)} \le x_{(2)} \le \dots \le x_{(n)}$ is the ordered sample.

**Percentile.** The k-th percentile is defined as:

$$
p_q = x_{(j)} + g\,(x_{(j+1)} - x_{(j)}),\quad h = \frac{(n-1)\,q}{100},\ j = \lfloor h \rfloor,\ g = h - j
$$

This is linear interpolation between order statistics (numpy default), the same rule as in the code.

**Bootstrap 95% confidence interval for the median.** We draw $B = 5000$ bootstrap resamples with replacement from the sample using a fixed random seed (seed = 42) to ensure reproducibility. For each resample we compute the bootstrap median. The 95% confidence interval is:

$$
CI_{95} = [ \theta_{0.025},\ \theta_{0.975} ]
$$

**Speedup ratio.** The speedup of the proposed method over the baseline is defined as the ratio of their median execution times:

$$
S = \frac{median(x_{baseline})}{median(x_{proposed})}
$$

A value $S > 1$ indicates that the proposed method is faster than the baseline; e.g., $S = 4.93$ means the proposed method is 4.93 times faster.

### 4.2 Notation Table

Table 1 summarizes the symbols used in the formal definitions above.

| Symbol | Description | Type |
|---|---|---|
| $n$ | Number of measured runs per condition | scalar (integer) |
| $n_{warmup}$ | Number of discarded warm-up runs | scalar (integer) |
| $x_i$ | Execution time of the i-th measured run (ms) | scalar |
| $x_{(i)}$ | i-th order statistic of the sample | scalar |
| $k$ | Percentile level (25, 75, 95, 99) | scalar |
| $p_k$ | k-th percentile of execution time (ms) | scalar |
| $B$ | Number of bootstrap resamples | scalar (integer) |
| $CI_{95}$ | Bootstrap 95% confidence interval for the median | interval |
| $S$ | Speedup ratio (baseline / proposed) | scalar (dimensionless) |

### 4.3 Baseline vs. Proposed: Execution-Time Comparison

<a id="table1"></a>
**Table 1.** Median execution time (ms), speedup $S$ relative to the baseline with 95% bootstrap CI, and peak memory for three derivation methods across four input sizes (session 1 unless stated).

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

*Note.* $S = median(x_{baseline}) / median(x_{method})$; $S > 1$ means the method is faster than the baseline. All three methods produced matching outputs; all measured runs succeeded (error rate 0%). Intervals are paired bootstrap CIs (5,000 resamples, seed 42).


### 4.4 Visual Comparison

The quantitative results from [Table 1](#table1) are visualized in the figures below. Figure 1 shows the median execution time as a function of input size. Figure 2 shows the full execution-time distributions for each method.

<a id="figure1"></a>
![Figure 1](figures/fig1_latency_vs_load.png)

**Figure 1.** Median execution time (ms) versus input size (logarithmic scale) for the baseline, tuned baseline and proposed derivation methods. Vertical bars represent bootstrap 95% confidence intervals for the median ($B = 5000$ resamples, seed = 42). The proposed method has a lower median at every tested input size; the gap widens with input size, reaching 4.93× at 10,000 rows. The shaded bars indicate that the median is estimated precisely within each session, but they do not capture variation across machines or sessions.

<a id="figure2"></a>
![Figure 2](figures/fig2_distribution_boxplot.png)

**Figure 2.** Distribution of execution time (ms) for the baseline and proposed methods across four input sizes. Each box represents the interquartile range (p25–p75); whiskers extend to the most extreme observations within 1.5×IQR of the box; points beyond the whiskers are retained as outliers. Offset markers and bars show medians and their bootstrap 95% confidence intervals. Each panel uses its own vertical scale to accommodate the growth in execution time with input size. The baseline exhibits a longer upper tail at 10,000 rows (p99 of the baseline relative to the proposed method: S = 4.68).

### 4.5 Discussion and Limitations

As shown in [Table 1](#table1), the proposed method had the lowest median at every size; at 10,000 rows the median fell from 13.52 ms to 2.75 ms (S = 4.93, 95% CI 4.88–4.96). The tuned baseline already reaches S = 2.46–3.93, so a large part of the gain comes from avoiding repeated merges. The proposed method is not better on every criterion: at 10,000 rows its peak memory (1.011 MiB) is slightly above that of the tuned baseline (0.909 MiB). This ranking depends on the pandas version: with pandas 2.2.2 (Python 3.11) the peaks at 10,000 rows were 1.084 (one-pass), 4.584 (tuned) and 2.716 MiB (baseline); see `data/processed/memory_summary_pandas222.csv`. A second session gave S = 5.68 at 10,000 rows, so session-to-session variation is larger than the within-session interval.

These results concern computational performance on synthetic data within two sessions on one machine. They do not establish a behavioral association between social media use and student procrastination; the behavioural results are reported separately in the README and the notebook. The derivation function was only benchmarked and checked for output equality against the baselines on the tested workloads.

#### 4.5.1 Threats to Validity

**Internal validity.** All measurements were collected on a single machine in two sessions (seeds 42 and 43). The bootstrap confidence intervals ($B = 5000$, seed = 42) describe within-session uncertainty under an independent-run assumption; they do not capture variation across machines, operating systems, or separate sessions. With $n = 100$ measurements per condition, p99 estimates are approximate, and should be interpreted as indicative rather than precise. Warm-up runs ($n_{warmup} = 10$) were discarded to reduce cold-start effects, but residual order effects cannot be excluded.

**External validity.** All three methods were evaluated on synthetic rows derived from the committed 10-row sample, using a single Python/pandas implementation stack, in a Linux x86-64 cloud container (2 CPU cores, Python 3.13, pandas 3.0.5). The results therefore may not generalize to real questionnaire data with missing or invalid answers, to alternative implementations (e.g., SQL-based coding), or to other hardware configurations. In addition, the experimental workload increased row count and the number of distinct respondent IDs together; their separate effects were not isolated, so the observed speedup cannot be attributed to either factor alone.

**Construct validity.** Execution time was measured only for the `derive_respondent_level` function; CSV reading, file writing, and console output were outside the timed section. The reported timings therefore reflect the derivation step in isolation, not end-to-end pipeline latency. Speedup $S$ is a ratio of medians and does not by itself characterize tail behavior, which is why percentile-based summaries are reported alongside it.

**Scope of claims.** Within the tested envelope (10–10,000 synthetic rows, one machine, two sessions, pandas implementation), the results suggest that one-pass derivation reduces median execution time by a factor of 3.12× to 4.93× relative to the baseline. These findings evaluate software performance only and should not be read as evidence for or against any behavioral hypothesis about social media use and academic procrastination.
