# Technical Companion: Tutorial 26 — Statistics

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Hypothesis testing and p-values; signal averaging (Tutorial 16); source estimation (Tutorial 22); time-frequency analysis (Tutorial 24); scouts (Tutorial 23); difference maps (Tutorial 25); basic linear algebra
> **Source:** [Brainstorm Tutorial 26 — Statistics](https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics)
> **Medical disclaimer:** Research and education only. Not medical advice. All references to epileptogenic zone localization, HFO biomarkers, drug resistance classification, and surgical planning are strictly in the context of research methodology. No statistical finding described here constitutes a clinical recommendation.

---

## Overview

Tutorial 26 addresses the fundamental inferential problem in neuroimaging EEG and SEEG analysis: how to determine whether an observed difference in neural signals reflects a genuine biological effect rather than a chance fluctuation in high-dimensional, spatiotemporally correlated, and often non-normally distributed data. The tutorial teaches a hierarchical toolkit — from the parametric Student's t-test to the False Discovery Rate, nonparametric permutation testing, and cluster-based correction via FieldTrip — and, critically, specifies which approach is appropriate for which data type. This specificity is what separates principled neuroimaging analysis from exploratory data mining. The distributional properties of the measurement (raw voltage versus power versus rectified source current density) govern test selection; failing to respect this mapping is the single most common methodological error in the EEG/SEEG literature. The tutorial also covers the full pipeline from sensor-level to source-level to scout-level to time-frequency statistical testing, demonstrating how correction strategy must scale with the number of simultaneous comparisons at each level.

---

## Mathematical Foundations

### The Multiple Comparisons Problem

**The problem:** When a statistical test is applied simultaneously to K independent hypotheses, the probability that at least one test yields a false positive at significance level alpha is 1 - (1 - alpha)^K. For K = 32,000 (a 64-channel EEG at 500 time points) and alpha = 0.05, this probability approaches 1. The expected number of false positives is K * alpha = 1,600. No single correction strategy is optimal in all scenarios; the choice depends on the dependence structure of the tests, the target error rate, and the nature of the scientific question.

---

### Student's t-Test (Two-Sample Independent Form)

**The problem:** Determine whether the means of two condition distributions differ by more than would be expected from sampling variability under the null hypothesis of equal means.

**Mathematical formulation:**

```
t = (mean_A - mean_B) / sqrt(var_A/N_A + var_B/N_B)

Degrees of freedom (Welch-Satterthwaite):
nu = (var_A/N_A + var_B/N_B)^2
     / [(var_A/N_A)^2/(N_A-1) + (var_B/N_B)^2/(N_B-1)]

p-value: p = 2 * P(T_nu >= |t|)   [two-tailed]
```

| Variable | Definition | Units/Range |
|---|---|---|
| mean_A, mean_B | Sample means of conditions A and B | Same as data units (e.g., microvolts, A/m^2) |
| var_A, var_B | Sample variances of conditions A and B | (data units)^2 |
| N_A, N_B | Number of trials (observations) per condition | Integer >= 2 |
| nu | Welch-Satterthwaite effective degrees of freedom | Positive real |
| T_nu | Student's t-distribution with nu degrees of freedom | — |
| t | Observed t-statistic | Dimensionless |
| p | Two-tailed p-value | [0, 1] |

**Derivation sketch:** Under H0 (equal population means and Gaussian data), the numerator (mean_A - mean_B) is normally distributed with mean 0 and variance (sigma^2_A/N_A + sigma^2_B/N_B). The Welch modification uses sample estimates of potentially unequal variances and adjusts the degrees of freedom accordingly, producing a more conservative and more robust test than the classical pooled-variance t-test. The test statistic follows a t-distribution under H0, enabling exact computation of p-values.

**Interpretation:** The t-statistic measures the signal-to-noise ratio of the condition difference. Brainstorm computes this independently at every sensor-time combination, producing a `tmap` (spatiotemporal matrix of t-values) and a `pmap` (spatiotemporal matrix of uncorrected p-values). These are stored as fields in the output `.mat` result file and can be thresholded post-hoc without rerunning the test.

**Key assumption:** Data at each sensor-time point are approximately normally distributed across trials. This holds for raw voltage amplitudes but fails for power (chi-squared distributed), absolute source values (folded-normal or chi-distributed), and most connectivity metrics (bounded distributions). Brainstorm tracks whether source maps have been rectified and can warn the analyst when parametric tests are inappropriate.

---

### Bonferroni Correction

**The problem:** Control the familywise error rate (FWER) — the probability that the entire family of K tests contains at least one false positive.

**Mathematical formulation:**

```
Reject H0_i if p_i < alpha / K

where:
  alpha_corrected = alpha / K
```

| Variable | Definition | Units/Range |
|---|---|---|
| alpha | Target familywise error rate | (0, 1), typically 0.05 |
| K | Total number of simultaneous tests | Integer >= 1 |
| p_i | Uncorrected p-value for test i | [0, 1] |
| alpha_corrected | Corrected significance threshold per individual test | [0, 1] |

**Derivation sketch:** By the union bound (Boole's inequality), P(at least one false positive) <= sum_i P(false positive for test i) = K * alpha. Setting each individual test threshold to alpha/K guarantees the union bound is alpha. The inequality becomes tight only when all K tests are independent. For positively correlated tests (as in EEG where neighboring channels and time points are correlated), the actual FWER is substantially less than alpha — meaning Bonferroni overcorrects and discards genuinely significant findings.

**Interpretation:** Bonferroni is the most conservative correction. It is appropriate only when tests are truly independent and every individual false positive has serious consequences. For EEG/SEEG data with intrinsic spatial and temporal autocorrelation, Bonferroni suppresses genuine findings, particularly focal epileptic activity that spans a small cortical region.

---

### Benjamini-Hochberg False Discovery Rate (FDR)

**The problem:** Control the expected proportion of false positives among all rejected hypotheses (the false discovery rate), rather than the probability that any single false positive exists.

**Mathematical formulation:**

```
Sort uncorrected p-values in ascending order: p_(1) <= p_(2) <= ... <= p_(m)

Find the largest index k such that:
  p_(k) <= (k / m) * alpha

Reject all H0_(i) for i = 1, 2, ..., k
```

| Variable | Definition | Units/Range |
|---|---|---|
| p_(i) | i-th smallest uncorrected p-value in the sorted list | [0, 1] |
| m | Total number of tests | Integer >= 1 |
| k | Rejection threshold index (largest index satisfying the condition) | Integer in [0, m] |
| alpha | Target FDR level | (0, 1), typically 0.05 |

**Derivation sketch:** Benjamini and Hochberg (1995) proved that this step-up procedure controls the expected FDR at level alpha * (m_0/m), where m_0 is the number of true null hypotheses. Since m_0 <= m, the procedure controls FDR at level <= alpha regardless of the true null proportion. The key mathematical insight is that controlling the ratio of false discoveries to total discoveries (FDR) rather than the probability of any false discovery (FWER) produces a much less conservative threshold, especially when many true effects exist — as is typically the case in neuroimaging where hundreds of sensor-time points genuinely differ between conditions.

**Interpretation:** FDR at alpha = 0.05 means that among all sensor-time points declared significant, at most 5% are expected to be false positives. This is the appropriate error-rate criterion for exploratory neuroimaging maps where the findings are interpreted collectively as a pattern rather than acted upon individually. Brainstorm implements the Benjamini-Hochberg procedure and stores the correction type in the result file metadata field `Correction`.

---

### Nonparametric Permutation Test

**The problem:** Test whether the difference in a statistic between two conditions exceeds what would be observed by chance, without making any assumption about the shape of the data distribution.

**Mathematical formulation:**

```
Observed statistic: T_obs = f(X_A, X_B)   [e.g., t-statistic or mean difference]

For permutation b = 1, ..., B:
  Shuffle condition labels randomly across trials
  Compute permuted statistic: T_b = f(X_A^(b), X_B^(b))

Empirical null distribution: {T_1, T_2, ..., T_B}

Two-tailed p-value:
  p = (1 + #{b : |T_b| >= |T_obs|}) / (B + 1)
```

| Variable | Definition | Units/Range |
|---|---|---|
| T_obs | Observed test statistic (e.g., t-value, mean difference) | Same as chosen statistic |
| X_A, X_B | Single-trial data for conditions A and B | Sensor x time matrices per trial |
| B | Number of permutations | Integer, typically 1,000–10,000 |
| T_b | Test statistic for permutation b | Same as T_obs |
| p | Permutation p-value (proportion of permuted statistics exceeding observed) | [0, 1] |

**Derivation sketch:** The permutation test is valid under the exchangeability assumption: if H0 is true, condition labels carry no information, so relabeling which trials belong to which condition should produce test statistics drawn from the same distribution as the original labeling. The p-value is computed as the proportion of the B permuted statistics that equal or exceed the observed statistic, which is an unbiased estimator of the true p-value under exchangeability. This makes no assumptions about normality, homoscedasticity, or the form of the null distribution — making it the correct choice for any data type that violates parametric assumptions.

**Monte Carlo sampling:** Exhaustive enumeration of all possible permutations is feasible only when N_trials is very small. For N_A = N_B = 30, the number of possible permutations is C(60,30) = 1.18 x 10^17. In practice, a random sample of B = 1,000–10,000 permutations (Monte Carlo sampling) is used. The minimum B for stable p-value estimation at level alpha is approximately 10 / alpha: for alpha = 0.05, B >= 200; for alpha = 0.01, B >= 1,000; for alpha = 0.001, B >= 10,000.

**Interpretation:** The permutation p-value quantifies how extreme the observed statistic is relative to the distribution expected by chance under H0. Divergence between permutation test and parametric t-test results on the same data is a diagnostic signal: large divergence indicates that the normality assumption of the t-test is violated, and the permutation result should be trusted.

---

### Cluster-Based Permutation Correction (Maris-Oostenveld Framework)

**The problem:** Correct for multiple comparisons across sensors and time points while exploiting the known spatial and temporal autocorrelation of neural signals, improving sensitivity compared to point-wise corrections.

**Mathematical formulation:**

```
Step 1 — First-level threshold:
  Apply uncorrected threshold t_threshold (e.g., t corresponding to p < 0.05)
  to the observed t-statistic map to obtain suprathreshold binary mask M_obs

Step 2 — Cluster formation:
  Group spatiotemporally adjacent suprathreshold points into clusters C_1, ..., C_J
  using the channel adjacency matrix A (from FieldTrip neighborhood definition)
  and temporal contiguity

Step 3 — Cluster statistics:
  S_j = sum_{(s,t) in C_j} t(s, t)   [sum of t-values within cluster j]

Step 4 — Null distribution via permutation:
  For permutation b = 1, ..., B:
    Permute condition labels
    Recompute t-map, apply threshold, form clusters
    Record maximum cluster statistic: S_max^(b) = max_j S_j^(b)

Step 5 — Cluster p-values:
  p_j = #{b : S_max^(b) >= S_j} / B
```

| Variable | Definition | Units/Range |
|---|---|---|
| t(s, t) | t-statistic at sensor s, time point t | Dimensionless |
| t_threshold | First-level threshold for cluster entry (e.g., t corresponding to p < 0.05 uncorrected) | t-value > 0 |
| M_obs | Binary suprathreshold mask over sensor x time space | {0, 1} |
| A | Channel adjacency matrix (neighbor structure for cluster formation) | Binary matrix, N_sensors x N_sensors |
| C_j | j-th spatiotemporal cluster (set of (sensor, time) index pairs) | Set |
| S_j | Observed cluster statistic for cluster j (sum of t-values within cluster) | Dimensionless |
| S_max^(b) | Maximum cluster statistic across all clusters in permutation b | Dimensionless |
| B | Number of permutations | Integer, typically 1,000–5,000 |
| p_j | Cluster-level p-value for cluster j | [0, 1] |

**Derivation sketch:** By using the maximum cluster statistic across permutations as the reference distribution, the procedure implicitly controls the familywise error rate at the cluster level. The key theoretical insight (Maris & Oostenveld, 2007) is that the probability of any cluster statistic under H0 being as large as or larger than the observed maximum, by chance, is controlled at alpha. The spatial adjacency matrix A encodes the known correlation structure of the EEG/MEG sensor array: only physically neighboring sensors are allowed to form clusters, preventing artifactual long-range clusters from noise.

**Interpretation:** The output is a set of significant clusters rather than significant individual points. Each cluster carries a single p-value that answers: "What is the probability that a cluster this large would arise by chance?" This inference level is fundamental to the method — it does not support claims about specific sensor-time points within the cluster. As explicitly stated in the source tutorial: this approach "allows us to report that the two conditions are different, without specifying where or when."

---

### Chi-Squared Distribution of Rectified Source Maps

**The problem:** Understand why rectified source current density maps require nonparametric tests.

**Mathematical formulation:**

```
For a constrained source dipole with current density J ~ N(mu, sigma^2):

  Non-rectified map: J has distribution N(mu, sigma^2)
  Rectified map: |J| follows a folded-normal distribution
  Source power: J^2 / sigma^2 ~ noncentral chi-squared (df=1)

For unconstrained source model combining three Cartesian components:
  Source power = J_x^2 + J_y^2 + J_z^2
  Under H0 (zero signal): J_x, J_y, J_z ~ N(0, sigma^2) independently
  Source power / sigma^2 ~ chi-squared (df=3)

Properties of chi-squared distribution:
  Mean = df * sigma^2
  Variance = 2 * df * sigma^4
  Skewness = sqrt(8/df)  [always positive; larger for fewer df]
```

| Variable | Definition | Units/Range |
|---|---|---|
| J | Current density at a cortical vertex (signed, constrained model) | A/m^2 |
| mu | True mean current density (0 under H0) | A/m^2 |
| sigma^2 | Variance of J across trials | (A/m^2)^2 |
| |J| | Absolute value of current density (rectified map) | A/m^2, non-negative |
| J_x, J_y, J_z | Three Cartesian components of source current (unconstrained model) | A/m^2 |
| df | Degrees of freedom of the chi-squared distribution | 1 (constrained power), 3 (unconstrained power) |

**Interpretation:** The t-test assumes approximately symmetric data around the mean. A chi-squared distribution with df = 1 or df = 3 is right-skewed (skewness = 2.83 for df=1, 1.63 for df=3) and bounded below by zero. Applying a t-test to chi-squared-distributed source power produces systematically anti-conservative p-values: the t-test's equal-mean assumption, when applied to skewed data, produces p-values that are systematically too small, leading to overconfidence in "significant" findings. The permutation test avoids this by building the null distribution empirically from the actual data distribution rather than assuming a specific parametric form.

---

## Signal Processing and Neuroimaging Concepts

### Distributional Assessment: Shapiro-Wilk Test and Q-Q Plot

**What it is:** A two-component normality assessment used before choosing between parametric and nonparametric tests. The Shapiro-Wilk statistic W tests whether a sample is consistent with a normal distribution (H0: data are normal; reject when p < 0.05). The Q-Q (quantile-quantile) plot compares the ranked empirical quantiles of the data against the theoretical quantiles of the standard normal distribution — points lying on the diagonal line indicate normality; systematic deviations indicate skew or heavy tails.

**Why Brainstorm does it this way:** The Shapiro-Wilk test is the most powerful normality test for small to moderate sample sizes (N < 2000), which corresponds well to typical trial counts in EEG experiments. For large N, the test becomes overly sensitive and may reject normality for trivial practical deviations; in such cases the Q-Q plot provides more actionable information.

**Key parameters and their effect:**
- Sample N: Shapiro-Wilk has low power for N < 20 (may miss genuine non-normality); very high power for N > 200 (may reject normality for negligible deviations). Q-Q plot examination should always accompany the formal test.
- Level of test: Conventionally alpha = 0.05 for the normality test; this is a methodological choice with real consequences for the downstream analysis decision.

**Edge cases:** The test must be run on the single-trial values that will be fed into the statistical comparison — not on the condition average. Averaging pushes distributions toward normality via the Central Limit Theorem, masking genuine non-normality of the trial-level data. For epilepsy datasets, interictal spike amplitudes across trials are a mixture distribution (Gaussian baseline plus heavy-tailed spike component) that reliably fails normality testing, correctly directing the analyst toward permutation tests.

---

### Exchangeability and Its Violations

**What it is:** Exchangeability is the key assumption of permutation testing: under H0, the joint distribution of the data is unchanged by any permutation of the condition labels. If condition A and condition B trials are truly equivalent under H0, relabeling does not change what the data looks like statistically.

**Why Brainstorm does it this way:** Permutation tests built on exchangeability require no distributional assumptions about the data, which is why they are the appropriate choice for non-Gaussian measures. The exchangeability assumption is weaker and more defensible than normality for most epilepsy research designs.

**Key parameters and their effect:**
- Block structure: Exchangeability is violated when condition labels co-vary with time — for example, all condition A trials in the first session and condition B in the second. Stratified permutation within matched blocks is required.
- Autocorrelation: Consecutive trials in a continuous recording may be non-independent (e.g., due to slow fluctuations in vigilance or medication effects), weakening exchangeability. Trial-level independence should be verified before applying naive label permutation.
- Between-subject confounds: In group-level analyses, subjects with different recording durations or channel counts violate the exchangeability assumption if those structural differences co-vary with group labels.

**Edge cases:** Phase-scrambling (randomly shuffling the phase spectrum of one signal while preserving its power spectrum) is an alternative null-model approach when label permutation is invalid — commonly used for PAC (Phase-Amplitude Coupling) significance testing where condition labels cannot be permuted because both phase and amplitude are computed from the same continuous recording.

---

### Familywise Error Rate vs. False Discovery Rate

**What it is:** Two distinct targets for error control in multiple testing. The familywise error rate (FWER) is the probability that the entire family of tests contains at least one false positive. The false discovery rate (FDR) is the expected proportion of rejected hypotheses that are false positives.

**Why Brainstorm does it this way:** FDR is the appropriate target for neuroimaging exploratory maps where findings are interpreted as a collective spatial pattern, not as independent clinical decisions. Bonferroni (FWER control) is appropriate when each individual significant finding will drive an independent action — a scenario that rarely applies to EEG sensor or source maps. Brainstorm recommends FDR as the default: "FDR is a good choice for correcting p-values for multiple comparisons."

**Key parameters and their effect:**
- Alpha for FDR: 0.05 means at most 5% of declared significant findings are expected to be false positives on average. More stringent alpha (0.01) reduces false discoveries at the cost of missing real effects; more liberal alpha (0.10) increases sensitivity at the cost of more false discoveries.
- Number of tests (m): FDR is less sensitive than Bonferroni to the total number of tests because the denominator of the FDR fraction includes only declared positives. When many true effects exist (as in a brain-state comparison with real neural differences at many locations), FDR maintains power while Bonferroni power approaches zero.

**Edge cases:** FDR control assumes that p-values are uniformly distributed under H0. If the statistical test itself is mis-specified (e.g., parametric t-test applied to chi-squared-distributed source power), the p-values under H0 are no longer uniform, and FDR correction does not control the declared FDR. Correct test selection is prerequisite to meaningful FDR control.

---

### Source-Level Statistics: The Rectification Problem

**What it is:** The statistical properties of source current density maps depend on whether the map has been rectified (absolute value taken) or not. Non-rectified maps retain the sign of the current (inward vs. outward relative to the cortical surface); rectified maps are non-negative. This seemingly minor preprocessing step has major consequences for the validity of downstream statistical tests.

**Why Brainstorm does it this way:** Brainstorm tracks the rectification state of source map files in the metadata. Non-rectified constrained source maps are approximately normally distributed across trials (the inverse solution is a linear transform of approximately normal sensor data), justifying parametric tests. Rectified maps violate normality and require permutation tests. Brainstorm uses this metadata to warn when the test choice is inappropriate.

**Key parameters and their effect:**
- Constrained vs. unconstrained source model: Constrained (dipole orientation fixed normal to cortex) produces signed values; absolute value creates a folded-normal (half-normal) distribution. Unconstrained (three free Cartesian components) typically reports source power (sum of squared components) — always chi-squared distributed and never appropriate for parametric tests.
- Dipole orientation arbitrariness: The sign of a constrained source estimate depends on the sign convention for the normal vector at each vertex, which varies across subjects. For group-level analyses on non-rectified maps, sign must be made consistent across subjects — either by using a common atlas-based normal direction or by flipping based on the sign of the dominant component.

**Edge cases:** The "directionality problem" in source statistics: even for non-rectified maps, comparing t-values across vertices without accounting for orientation convention can produce spatially inconsistent patterns. The tutorial recommends combining the t-test result with the difference-of-means map, using absolute values only to identify the direction of effects — not to define the input to the statistical test.

---

### Scout-Based Statistics: ROI-Driven Inference

**What it is:** Statistical testing on time series extracted from predefined regions of interest (scouts) rather than from individual vertices. A scout time series is the mean or first PCA component of source values across all vertices within the anatomically defined region.

**Why Brainstorm does it this way:** The multiple comparisons burden scales with the number of simultaneous tests. Testing 15,000 cortical vertices requires a very stringent correction; testing 10–50 anatomically motivated scouts requires a much lighter correction, preserving statistical power in small epilepsy cohorts. Scout-based statistics operationalize the hypothesis-driven phase of epilepsy research, where the electroclinical hypothesis from Phase I evaluation narrows the candidate epileptogenic zone to a small number of candidate regions.

**Key parameters and their effect:**
- Scout extraction method (mean vs. PCA): For non-rectified maps, the mean across vertices may partially cancel if some vertices have opposite polarity (dipole orientation ambiguity). PCA captures the dominant variance direction and is more robust. For rectified power maps, mean is generally appropriate because all values are positive.
- Scout definition source: Scouts must be defined a priori based on anatomical knowledge (atlas parcels), independent structural MRI data (FreeSurfer parcellation), or pre-registered electroclinical hypotheses. Post-hoc definition based on the same data used for testing is circular and produces invalid inference.

**Edge cases:** Testing all available atlas scouts without additional correction for the number of scouts reintroduces the multiple comparisons problem that scouts were meant to reduce. FDR or Bonferroni correction across scouts is required when all atlas regions are tested.

---

## Brainstorm Implementation Details

**tmap and pmap fields:** Every statistical result file produced by Brainstorm stores the t-statistic and p-value as separate fields (`tmap`, `pmap`) within a MATLAB `.mat` file in the Brainstorm protocol's data directory. This design separates computation from thresholding: the analyst can apply different visualization thresholds or post-hoc corrections without rerunning the test. The `Correction` field records which correction method was applied at run time (None, Bonferroni, FDR, or Cluster-based). When examining result files outside the GUI, these fields can be accessed directly in MATLAB.

**Brainstorm protocol folder structure:** Statistical result files are stored alongside the condition data files. The file naming convention encodes the conditions compared, the test type, and the correction method. Dependent-sample tests (paired t-test) and independent-sample tests produce differently named output files, enabling the analyst to verify the correct test was applied from the file system alone.

**FieldTrip integration for cluster-based correction:** Brainstorm calls FieldTrip's `ft_timelockstatistics` (or equivalent) function internally to perform cluster-based permutation testing. FieldTrip must be installed and correctly added to the MATLAB path before this step can run. The channel neighborhood structure (defining which sensors are spatial neighbors) must match the specific sensor array layout used — a BrainProducts 64-channel cap requires a different neighborhood file than a BioSemi 128-channel cap. Errors at the cluster-based correction step should first be diagnosed by verifying FieldTrip installation and the neighborhood file.

**Single-trial files requirement:** Both the permutation test and the cluster-based correction require access to individual trial epoch files, not pre-averaged condition files. In Brainstorm, statistics must be run from the imported single-trial files. If only averaged files are available, within-condition trial variability is lost and only between-subject (group-level) statistics can be computed.

**SPM export:** Brainstorm supports exporting data to SPM format for alternative statistical analysis using Gaussian Random Field Theory corrections — the dominant MRI correction approach. SPM's RFT framework assumes specific spatial smoothness of the statistic field and is historically associated with fMRI/PET; its assumptions may be less well-matched to EEG/SEEG source maps than nonparametric permutation approaches. When comparisons between Brainstorm and SPM analyses are needed, awareness of this methodological difference is essential.

**Rectification metadata flag:** Brainstorm source result files carry a metadata flag indicating whether the map was rectified. When this flag is set, the software warns the analyst that parametric tests are inappropriate. The analyst can override this warning, but doing so is methodologically incorrect for the reasons described above. The warning should be trusted.

**Scripting implications:** In Brainstorm's pipeline scripting (Tutorial 28), statistical tests can be scripted using `bst_process('CallProcess', 'process_test_parametric2', ...)` for parametric tests and the corresponding nonparametric process name for permutation tests. The correction method is specified as a process option. All scripted statistical analyses inherit the same constraints on single-trial input files and rectification flags as GUI-driven analyses.

---

## Limitations and Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| Normality (parametric t-test) | Trial-level data at each sensor-time point follow a Gaussian distribution | Whenever power (squared amplitude), absolute values, HFO rates, coherence, or PLV are analyzed; ictal recordings with large-amplitude discharges |
| Exchangeability (permutation test) | Under H0, randomly relabeling trials between conditions does not change the data distribution | When condition labels co-vary with time (blocked designs, longitudinal within-session condition sequences); when trials have serial autocorrelation; when conditions have structural differences (different recording duration, medication changes) |
| Spatial independence (Bonferroni) | Each individual test contributes independently to the familywise error | Always violated in EEG/SEEG data where adjacent sensors, time points, and frequency bins are correlated; Bonferroni overcorrects whenever this assumption is violated |
| Cluster-level inference only | Cluster-based correction identifies that a spatiotemporal cluster of differences exists but cannot specify which individual points within the cluster are truly significant | Whenever precise spatiotemporal localization of the effect is required (e.g., identifying the exact sensor and time point of peak activity) |
| Neighborhood structure correctness (cluster) | The channel adjacency matrix accurately reflects the physical proximity of sensors | When an incorrect neighborhood file is loaded (wrong sensor array) or when SEEG contact adjacency is ambiguous across different electrode shafts |
| Trial independence | Individual trial observations are independent draws from the same population | When seizure clustering occurs within trials; when long-term drug effects produce slow drift; when recording artifacts are clustered in time |
| Sign consistency (non-rectified source maps) | Dipole orientation signs are consistent across subjects or trials for the parametric t-test to produce interpretable results | In group-level analyses where subjects have different sign conventions for source orientations; when unconstrained inverse solutions are used without combining components |
| Large-enough B (permutation test) | The permutation null distribution is well-sampled with B permutations | When B < 10/alpha (approximately 200 for alpha=0.05, 1,000 for alpha=0.01); large B is especially important for extreme tails of the distribution (small p-values) |

**What to do when assumptions break:**
- Non-normal data: Use permutation tests. Apply log, square root, or Fisher-z transformation when the transformed quantity is closer to normal and has meaningful interpretation.
- Violated exchangeability: Use stratified permutation (permuting within matched blocks); apply phase-scrambling for PAC analyses; use mixed-effects models when appropriate.
- Very small sample (N < 15 per condition): Bootstrap confidence intervals rather than permutation p-values; acknowledge power limitations explicitly; consider Bayesian approaches that can incorporate prior information.
- Loss of cluster-level specificity: Supplement cluster-based correction with FDR-corrected point-wise maps to narrow the significant region; use TFCE (FSL `randomise`) when available as it provides better spatial specificity while retaining nonparametric validity.
- Source sign inconsistency: Use rectified maps with permutation tests; apply sign-flipping based on atlas-consistent dipole orientation vectors before group-level parametric testing on non-rectified maps.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Parametric t-test (Brainstorm) | Fast, computationally inexpensive; produces exact p-values under normality; well-understood statistical properties | Requires normality assumption; invalid for power, HFO rates, connectivity metrics; anti-conservative when applied to chi-squared distributed source maps | Raw voltage amplitudes across trials; large-N group EEG studies where CLT justifies normality of group means; cognitive ERP paradigms with verified normal distributions |
| Permutation test (Brainstorm) | Valid for any data distribution; requires only exchangeability; gold standard for non-normal data | Computationally expensive (1,000–10,000 iterations); unstable with too few permutations; does not account for spatial structure of EEG data by itself | HFO power, TF power, rectified source maps, connectivity metrics (PLV, coherence, PAC); any analysis where normality cannot be verified |
| FDR (Benjamini-Hochberg, Brainstorm) | Less conservative than Bonferroni; controls an interpretable error rate (proportion of false discoveries); works with correlated tests | Does not guarantee FWER control; individual false positives can occur; requires p-values to be valid under H0 (correct test must be chosen first) | Exploratory neuroimaging maps at sensor, source, or connectivity level; discovery-oriented research |
| Bonferroni (Brainstorm) | Simplest interpretation; guarantees FWER control; no assumption about test dependence | Severely overcorrects for correlated EEG/SEEG tests; very low power for high-dimensional neuroimaging data | Situations with very few pre-specified hypotheses (fewer than 10 tests); confirmatory analyses where every individual false positive has serious consequences |
| Cluster-based correction via FieldTrip (Brainstorm) | Exploits EEG spatial-temporal autocorrelation; best sensitivity for spatially and temporally extended effects; controls FWER at cluster level | Inference only at cluster level (no point-level specificity); requires FieldTrip installation and correct neighborhood definition; computationally intensive | Detection of distributed neural dynamics with spatial-temporal continuity; epileptic network discharge detection; connectivity analysis in sensor space |
| Gaussian Random Field Theory (SPM) | Analytical (no permutation required); well-validated for large smooth MRI fields; standard in fMRI/PET literature | Requires sufficient spatial smoothness (FWHM > 3 voxels/sources); parametric assumptions about the statistic field; may be invalid for small samples or non-smooth EEG source maps | Large-N MRI studies; fMRI group analyses; analysts with SPM expertise who require SPM outputs; export from Brainstorm to SPM for MRI-equivalent source analyses |
| Network-Based Statistics (Zalesky et al., 2010) | Designed specifically for connectivity matrices; detects network-level group differences; better sensitivity than edge-wise FDR for topologically clustered changes | First-level threshold T is a free parameter affecting results; no edge-level specificity within significant components; validation primarily in structural connectivity; less tested in high-density iEEG contexts | Group comparison of functional or structural connectivity networks; identifying distributed subnetworks differing between patient groups; complement to edge-wise FDR for connectivity matrix analyses |
| TFCE (Threshold-Free Cluster Enhancement, FSL) | Avoids arbitrary primary threshold; better spatial specificity than conventional cluster inference; still nonparametric | Not natively available in Brainstorm [UNCERTAIN: verify in current release]; requires FSL `randomise` | Situations requiring both sensitivity of cluster-based approaches and spatial specificity; DTI TBSS analyses; available via Brainstorm SPM export workflow |

---

## Epilepsy Research Applications

**RESEARCH AND EDUCATION ONLY. All applications described below are investigational. Statistical findings do not constitute clinical recommendations. Epilepsy surgical decisions require qualified multidisciplinary clinical teams.**

### Seizure Onset Zone Localization via Source-Level Statistics

Source-level statistical contrasts between ictal and interictal epochs (using permutation tests on rectified source power maps, with FDR or cluster-based correction) produce cortical maps of statistically significant condition differences. These maps provide a quantitative, spatially registered estimate of candidate epileptogenic regions. Studies report that MEG source imaging localizes the epileptogenic zone in 50–70% of MRI-negative cases [CITATION NEEDED: MEG source imaging in MRI-negative epilepsy meta-analysis]. Source-level p-maps must be interpreted as research findings conditional on the source model, noise covariance estimate, and statistical test — not as anatomical boundaries of the seizure onset zone. Registration errors between the source surface model and the anatomical MRI propagate directly into anatomical misattribution of significant clusters.

### HFO Analysis in SEEG

High-frequency oscillations (ripples: 80–250 Hz; fast ripples: 250–500 Hz) are candidate biomarkers for the seizure onset zone in SEEG research. HFO power distributions are severely non-normal: the vast majority of epochs contain near-zero HFO power with rare epochs showing large HFO-related bursts, producing an extremely right-skewed distribution. Permutation testing is mandatory for HFO power comparisons; parametric t-tests applied to HFO power produce systematically anti-conservative results with inflated false-positive rates. Studies report HFO-based SOZ localization achieves 60–80% concordance with clinical onset in selected SEEG series [CITATION NEEDED: Zijlmans M et al., HFO review, Epilepsia]; these findings are investigational.

The statistical analysis of HFOs must also account for the detection algorithm. HFO detectors (automated or semi-automated) have variable sensitivity and specificity; ground-truth labels are never fully known in clinical recordings. Statistical comparisons of HFO rates between contacts therefore inherit the detection uncertainty. This source of variability is rarely addressed in published analyses.

### Interictal Spike Amplitude Analysis

Interictal spike amplitude distributions across epochs are right-skewed (rare, large-amplitude spikes in a background of approximately normal lower-amplitude activity). Permutation tests are appropriate for comparing spike amplitude or spike rate between conditions, medication states, or recording locations. The trial epoch definition must carefully exclude epochs from one condition that actually contain spike events classified in the other condition — a labeling error that invalidates the comparison.

### Drug-Resistant Epilepsy Biomarker Research

Group-level comparisons between DRE patients (ILAE definition: failure of two adequately trialed antiseizure medications [CITATION NEEDED: Kwan P et al. (2010). Definition of drug resistant epilepsy. Epilepsia 51(6):1069-1077]) and drug-responsive patients face a critical power problem. Typical cohort sizes of 10–30 per group, combined with high-dimensional EEG data, produce severely underpowered analyses. A study with N = 20 per group testing 10,000 source vertices has per-test power of approximately 19% at alpha = 0.05 after Bonferroni correction. FDR correction improves power substantially, but the positive predictive value of individual significant findings remains low when prior probability is small. Researchers must report power analyses, acknowledge underpowering, and pre-specify hypotheses and regions of interest wherever possible [CITATION NEEDED: Button KS et al. (2013). Power failure. Nature Reviews Neuroscience].

### Connectivity Network Statistics in Epilepsy

Statistical testing of interictal or ictal connectivity matrices (coherence, PLV, wPLI, Granger causality) between SEEG contacts or scalp EEG sensors follows the same framework. Key points: (1) All connectivity metrics are non-normally distributed — permutation tests are required unless Fisher-z transformation restores approximate normality for AEC; (2) FDR correction should be applied independently within each frequency band to avoid correction across the full spectral-spatial matrix; (3) Network-Based Statistics (Zalesky et al., 2010. NeuroImage 53(4):1197–1207) provides better sensitivity than FDR for detecting network-level group differences in connectivity matrices. Research suggests nodes with significant outflow during seizure onset (measured by directed connectivity, such as Granger causality or PDC) are candidate SOZ nodes [CITATION NEEDED: Coito et al. or Wilke et al., directed connectivity in seizure onset]. These findings are not validated for clinical use.

### Temporal-Lobe vs. Frontal-Lobe Epilepsy Statistical Signatures

TLE with hippocampal sclerosis: ictal-interictal source differences are expected to be spatially focal (hippocampus, parahippocampal gyrus, temporal pole). FDR or cluster-based correction with scouts restricted to mesial temporal regions provides the most powerful design; Bonferroni correction on whole-brain maps will suppress genuine focal hippocampal findings.

FLE: rapidly propagating frontal seizures produce distributed source maps where cluster-based correction is better powered than point-wise FDR for detecting the full extent of the seizure network. The temporally brief but spatially extended nature of FLE discharges is well-matched to the cluster-based approach.

MRI-negative epilepsy: statistical analysis — particularly source-level and TF permutation statistics — is often the primary tool for zone localization when structural imaging is non-contributory. The statistical power problem is most consequential here, and conservative correction (Bonferroni) should be avoided in favor of FDR or cluster-based methods.

---

## Connectivity Analysis Integration

The statistical framework in Tutorial 26 is the inferential backbone for all connectivity analyses in the pipeline. The mathematical machinery (permutation tests, FDR, cluster-based correction) does not change when applied to connectivity metrics versus raw EEG amplitudes; what changes is (1) the data fed into the test (connectivity matrices instead of time series), (2) the null model (label permutation for between-condition or between-subject comparisons; phase-scrambling surrogates for PAC), and (3) the neighborhood structure for cluster formation (sensor-pair adjacency in connectivity space instead of sensor adjacency in spatial space).

**Connectivity metrics and their distributional constraints:**
- Coherence: bounded [0,1], beta-distributed under H0; permutation tests required.
- PLV: bounded [0,1], non-Gaussian; permutation tests required; Fisher-z inapplicable.
- wPLI: bounded [0,1]; permutation tests required; volume-conduction robust; preferred over PLV for scalp EEG.
- AEC (Amplitude Envelope Correlation): Fisher-z transform yields approximate normality for large N; parametric t-tests justifiable for N > 30 group studies.
- PAC (Modulation Index): non-negative, non-normal; time-surrogate permutation required (phase-scrambling null, not condition-label permutation).
- Granger causality / PDC / DTF: non-negative; permutation tests required; directionality comparisons (GC_A->B vs. GC_B->A) may benefit from signed difference permutation tests.
- Graph-theoretic metrics: derived non-normally distributed quantities; permutation tests required; two distinct null models apply (condition-label permutation for group differences; configuration-model random graphs for departure-from-random structure).

**Network-Based Statistics extension:** NBS (Zalesky et al., 2010) adapts cluster-based correction specifically to connectivity matrices by defining clusters as connected subgraphs of the suprathreshold edge set. NBS is the recommended statistical method whenever the scientific question is about network-level differences (which subnetwork of connections differs between groups) rather than edge-level differences (which specific connection differs). The first-level threshold T remains a free parameter without a principled optimal value; sensitivity analyses across multiple T values are recommended.

**Structure-function correspondence testing:** When testing whether structural connectivity (DTI tractography FA or streamline count) predicts functional connectivity (MEG coherence or PLV), Mantel permutation tests (randomly permuting rows and columns of one matrix while preserving its internal structure) are the appropriate method. This approach simultaneously preserves the spatial correlation structure of both matrices while building the null distribution for their cross-matrix correlation [CITATION NEEDED: Mantel test application to structure-function correspondence].

---

## Learning Path

**To understand this more deeply:**

- Study: The Benjamini-Hochberg FDR procedure original paper — Benjamini Y & Hochberg Y (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. Journal of the Royal Statistical Society Series B 57(1):289-300.
- Study: Maris E & Oostenveld R (2007). Nonparametric statistical testing of EEG- and MEG-data by means of permutation tests. Journal of Neuroscience Methods 164(1):177–190. [This is the foundational citation for cluster-based permutation testing in EEG/MEG and must be cited in any publication using this method.]
- Study: Zalesky A, Fornito A, & Bullmore ET (2010). Network-based statistic: identifying differences in brain networks. NeuroImage 53(4):1197–1207. [The NBS method for connectivity matrix statistics.]
- Study: Nichols TE & Holmes AP (2002). Nonparametric permutation tests for functional neuroimaging: a primer with examples. Human Brain Mapping 15(1):1–25. [Foundational for MRI permutation testing; applies directly to Brainstorm EEG source statistics.]
- Read: Eklund A, Nichols TE, & Knutsson H (2016). Cluster failure: why fMRI inferences for spatial extent have inflated false-positive rates. PNAS 113(28):7900–7905. [Demonstrates the importance of correct cluster-based correction.]
- Read: Ioannidis JPA (2005). Why most published research findings are false. PLoS Medicine 2(8):e124. [Essential context for interpreting biomarker research from small epilepsy cohorts.]
- Read: Button KS et al. (2013). Power failure: why small sample size undermines the reliability of neuroscience. Nature Reviews Neuroscience 14(5):365–376.
- Practice: Run both a parametric t-test and a permutation test on the same EEG dataset; compare p-maps; introduce artificially skewed data to observe the divergence.
- Practice: Apply Bonferroni, FDR, and cluster-based corrections to the same sensor-space p-map; observe the different numbers of surviving significant points and reason about which is most appropriate for the data structure.
- Practice: Examine the FieldTrip neighborhood definition for a common sensor array; verify that the adjacency structure matches the physical sensor layout before running cluster-based correction.

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Familywise Error Rate (FWER) | statistics | The probability that the complete family of simultaneous hypothesis tests contains at least one false positive. Controlled by Bonferroni correction and by cluster-based permutation testing. Appropriate when each individual significant finding drives an independent consequential decision. | Bonferroni correction, multiple comparisons, p-value | intermediate |
| False Discovery Rate (FDR) | statistics | The expected proportion of rejected hypotheses (declared significant findings) that are false positives. Controlled by the Benjamini-Hochberg procedure. The appropriate error-rate criterion for exploratory neuroimaging maps where findings are interpreted collectively as a spatial or temporal pattern. | Benjamini-Hochberg, multiple comparisons, familywise error rate | intermediate |
| Benjamini-Hochberg procedure | statistics | A step-up multiple comparison correction method that controls the false discovery rate at level alpha. Sorts p-values in ascending order and rejects the largest set whose ranked values satisfy p_(i) <= (i/m)*alpha. Less conservative than Bonferroni for correlated tests with many true effects. | FDR, Bonferroni, p-value, multiple comparisons | intermediate |
| Bonferroni correction | statistics | A multiple comparisons correction that divides the significance threshold by the number of tests (alpha/K), controlling the familywise error rate. Assumes test independence; severely overcorrects for spatiotemporally correlated neuroimaging data, reducing power to detect genuine but spatially focal effects. | FWER, FDR, multiple comparisons | beginner |
| Nonparametric permutation test | statistics | A distribution-free statistical test that builds an empirical null distribution by randomly permuting condition labels across trials and recomputing the test statistic. Valid for any data distribution as long as the exchangeability assumption holds under H0. The gold standard for EEG/SEEG data with non-normal distributions (power, HFO rates, connectivity metrics). | Exchangeability, Monte Carlo sampling, parametric t-test | intermediate |
| Exchangeability | statistics | The statistical assumption underlying permutation tests: under H0, condition labels can be randomly reassigned among observations without changing the joint distribution of the data. Violated by blocked experimental designs, temporal trends, serial autocorrelation, and structural differences between conditions. | Permutation test, null hypothesis, Monte Carlo sampling | intermediate |
| Cluster-based permutation correction | statistics | A nonparametric multiple-comparisons correction method (Maris & Oostenveld, 2007) that groups spatiotemporally adjacent suprathreshold test statistics into clusters and tests whether cluster extent exceeds what is expected by chance under a permutation null. Controls FWER at the cluster level; does not provide point-level spatial specificity. Integrated into Brainstorm via FieldTrip. | FieldTrip, permutation test, multiple comparisons, cluster statistic, neighborhood definition | advanced |
| Cluster statistic | statistics | The sum of t-values (or other test statistics) within a spatiotemporally contiguous cluster of suprathreshold points, used as the test statistic in cluster-based permutation correction. Larger cluster statistics indicate more extensive or stronger effects but cannot identify specific contributing points. | Cluster-based permutation correction, t-statistic, FieldTrip | advanced |
| tmap | software | A Brainstorm result file field storing the t-statistic value at every sensor-time (or source-time, or frequency-time) data point in a statistical comparison. Produced by both parametric and nonparametric tests; stored in the `.mat` result file alongside pmap. Allows post-hoc thresholding without rerunning the test. | pmap, Brainstorm, t-statistic, statistical result file | beginner |
| pmap | software | A Brainstorm result file field storing the p-value (corrected or uncorrected depending on settings) at every data point in a statistical comparison. Used for significance thresholding and visualization. The `Correction` metadata field records which correction method was applied. | tmap, Brainstorm, p-value, multiple comparisons | beginner |
| Shapiro-Wilk test | statistics | A formal hypothesis test of normality (H0: data are normally distributed). The most powerful normality test for small to moderate sample sizes (N < 2000). Rejection (p < 0.05) indicates non-normality and should prompt use of nonparametric tests. Should always be accompanied by Q-Q plot inspection. | Normality, Q-Q plot, parametric test, non-parametric test | intermediate |
| Q-Q plot | visualization | A quantile-quantile plot that visually compares the ranked empirical quantiles of a sample against the theoretical quantiles of the normal distribution. Points lying on the diagonal indicate normality; systematic curvature indicates skew; deviations in the tails indicate heavy-tailed distributions. | Shapiro-Wilk test, normality, distributional assessment | beginner |
| Monte Carlo sampling | algorithm | A computational method for approximating a quantity (here, the permutation null distribution) through repeated random sampling rather than exhaustive enumeration. Used in permutation testing when the total number of possible permutations is too large for complete enumeration. Produces estimates whose precision increases with the number of random samples (B). | Permutation test, null distribution, exchangeability | intermediate |
| Rectified source map | signal | A cortical source current density map in which absolute values (or power) have been taken, making all values non-negative. Follows a chi-squared or folded-normal distribution rather than a Gaussian distribution. Parametric t-tests are invalid for rectified maps; permutation tests are required. | Non-rectified source map, chi-squared distribution, source estimation, parametric test | intermediate |
| Network-Based Statistics (NBS) | statistics | A graph-theoretic extension of cluster-based permutation correction for connectivity matrices (Zalesky et al., 2010). Groups suprathreshold edges into connected subgraphs (network-level clusters) and tests whether connected component size exceeds a permutation null, controlling FWER at the component level. Superior sensitivity to FDR for detecting coordinated network-level changes. | Cluster-based permutation correction, FDR, functional connectivity, graph theory, permutation test | advanced |
| Welch-Satterthwaite degrees of freedom | statistics | An approximation to the effective degrees of freedom for a two-sample t-test when the two populations have unequal variances. Produces a more conservative and more robust test than the pooled-variance t-test. Brainstorm uses this as the default for its parametric t-test, appropriate for EEG conditions that may genuinely differ in variance. | T-statistic, parametric t-test, degrees of freedom | advanced |
| First-level statistics | statistics | Statistical tests run within a single subject, contrasting conditions using that subject's trials. Produce per-subject summary statistics (condition averages, t-maps, effect sizes) that are then fed into second-level (group-level) analysis. Must be completed before second-level tests to correctly separate within-subject and between-subject variance. | Second-level statistics, single trial, averaging, group analysis | intermediate |
| Second-level statistics | statistics | Group-level statistical tests applied across subjects, typically testing whether first-level summary statistics differ from zero (one-sample t-test) or between groups (two-sample t-test). The two-level framework is the standard for neuroimaging group studies and controls for inter-subject variability. | First-level statistics, group analysis, parametric t-test | intermediate |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 26 — Statistics](https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics)_
