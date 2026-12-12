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
p_k = x_{(\lceil k \cdot n / 100 \rceil)}
$$

**Bootstrap 95% confidence interval for the median.** We draw $B = 5000$ bootstrap resamples with replacement from the sample using a fixed random seed (seed = 42) to ensure reproducibility. For each resample we compute the bootstrap median. The 95% confidence interval is:

$$
CI_{95} = [ \theta_{0.025},\ \theta_{0.975} ]
$$

**Speedup ratio.** The speedup of the proposed method over the baseline is defined as the ratio of their median execution times:

$$
S = \frac{median(x_{baseline})}{median(x_{proposed})}
$$

A value $S > 1$ indicates that the proposed method is faster than the baseline; e.g., $S = 4.77$ means the proposed method is 4.77 times faster.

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
**Table 1.** Median execution time (ms) with interquartile range (p25–p75) and speedup for baseline and proposed derivation methods across four input sizes. Best median per row in **bold**; the speedup is not bold.

| Input rows | Baseline median (ms) | Proposed median (ms) | Speedup $S$ |
|---:|---:|---:|---:|
| 10 | 5.255 (5.151–5.456) | **1.694** (1.644–1.748) | 3.10× |
| 100 | 5.565 (5.458–5.831) | **1.712** (1.663–1.759) | 3.25× |
| 1,000 | 6.867 (6.526–7.514) | **1.883** (1.827–2.011) | 3.65× |
| 10,000 | 13.499 (13.428–13.645) | **2.833** (2.792–2.879) | 4.77× |

*Note.* Speedup is defined as $S = median(x_{baseline}) / median(x_{proposed})$. A value $S > 1$ indicates that the proposed method is faster. Both methods produced matching outputs on every tested workload; all 800 measured runs completed without errors (error rate = 0%).


### 4.4 Visual Comparison

The quantitative results from [Table 1](#table1) are visualized in the figures below. Figure 1 shows the median execution time as a function of input size. Figure 2 shows the full execution-time distributions for each method.

<a id="figure1"></a>
![Figure 1](figures/fig1_latency_vs_load.png)

**Figure 1.** Median execution time (ms) versus input size (logarithmic scale) for the baseline and proposed derivation methods. Vertical bars represent bootstrap 95% confidence intervals for the median ($B = 5000$ resamples, seed = 42). The proposed method has a lower median at every tested input size; the gap widens with input size, reaching a 4.77× speedup at 10,000 rows. The shaded bars indicate that the median is estimated precisely within each session, but they do not capture variation across machines or sessions.

<a id="figure2"></a>
![Figure 2](figures/fig2_distribution_boxplot.png)

**Figure 2.** Distribution of execution time (ms) for the baseline and proposed methods across four input sizes. Each box represents the interquartile range (p25–p75); whiskers extend to the most extreme observations within 1.5×IQR of the box; points beyond the whiskers are retained as outliers. Offset markers and bars show medians and their bootstrap 95% confidence intervals. Each panel uses its own vertical scale to accommodate the growth in execution time with input size. The baseline exhibits a longer upper tail at 10,000 rows (p99 ≈ 18.9 ms), whereas the proposed method remains tightly concentrated (p99 ≈ 3.1 ms).

### 4.5 Discussion and Limitations

As shown in [Table 1](#table1), the proposed derivation method consistently reduced median execution time relative to the baseline across all tested input sizes. At 10,000 rows, the median dropped from 13.499 ms to 2.833 ms, corresponding to a 4.77× speedup. [Figure 2](#figure2) further suggests that the proposed method is more stable: the baseline's 99th percentile reached approximately 19 ms, whereas the proposed method remained near 3 ms. A plausible explanation is that the baseline builds one frame per variable and merges them on the respondent ID, so it pays a fixed merge cost for every variable in addition to a cost that grows with row count, whereas the proposed method builds the table in a single pass without merges. Within the tested workload range, these results suggest that one-pass derivation is preferable for the respondent-level coding step at 10,000+ rows.

These results concern computational performance on synthetic data within a single session on one machine. They do not establish a behavioral association between social media use and student procrastination; the behavioural results are reported separately in the README and the notebook. The pipeline is validated only as a fast and reproducible tool for the analysis of questionnaire data.

#### 4.5.1 Threats to Validity

**Internal validity.** All measurements were collected on a single machine in a single session. The bootstrap confidence intervals ($B = 5000$, seed = 42) describe within-session uncertainty under an independent-run assumption; they do not capture variation across machines, operating systems, or separate sessions. With $n = 100$ measurements per condition, p99 estimates are approximate, and should be interpreted as indicative rather than precise. Warm-up runs ($n_{warmup} = 10$) were discarded to reduce cold-start effects, but residual order effects cannot be excluded.

**External validity.** Both methods were evaluated on synthetic rows derived from the committed 10-row sample, using a single Python/pandas implementation stack, in a Linux x86-64 cloud container (2 CPU cores, Python 3.13, pandas 3.0.5). The results therefore may not generalize to real questionnaire data with missing or invalid answers, to alternative implementations (e.g., SQL-based coding), or to other hardware configurations. In addition, the experimental workload increased row count and the number of distinct respondent IDs together; their separate effects were not isolated, so the observed speedup cannot be attributed to either factor alone.

**Construct validity.** Execution time was measured only for the `derive_respondent_level` function; CSV reading, file writing, and console output were outside the timed section. The reported timings therefore reflect the derivation step in isolation, not end-to-end pipeline latency. Speedup $S$ is a ratio of medians and does not by itself characterize tail behavior, which is why percentile-based summaries are reported alongside it.

**Scope of claims.** Within the tested envelope (10–10,000 synthetic rows, one machine, one session, pandas implementation), the results suggest that one-pass derivation reduces median execution time by a factor of 3.10× to 4.77×. These findings evaluate software performance only and should not be read as evidence for or against any behavioral hypothesis about social media use and academic procrastination.
