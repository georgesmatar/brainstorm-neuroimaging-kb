# Tutorial 26 — Statistics

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
**Medical Disclaimer:** This content is for research and education only. No output constitutes medical advice.
**Extraction Quality:** partial

## Steps

### Step 1: Assess data distribution
- **What:** Test whether data satisfies normality using histograms, Q-Q plots, and Shapiro-Wilk test.
- **Why:** Parametric tests (t-test) require approximately normal data; non-normal data requires nonparametric alternatives.
- **Mathematical Basis:** Shapiro-Wilk W tests normality. Q-Q plot compares sample quantiles to theoretical normal quantiles.
- **Common Mistakes:** Assuming normality without testing leads to inflated false-positive rates for skewed data (e.g., power values).
- **Clinical Relevance:** Spike amplitude and HFO power distributions are typically non-normal; determines whether parametric or permutation tests are appropriate.

### Step 2: Parametric t-test on recordings
- **What:** Apply Student's t-test to sensor-level data comparing deviant vs. standard conditions across trials.
- **Key Parameters:** Test type: Independent two-sample t-test; Tail: two-tailed; Test sensor: MLP57; Test time: 160 ms.
- **Mathematical Basis:** `t = (mean_A - mean_B) / sqrt(var_A/N_A + var_B/N_B)`.
- **Common Mistakes:** Applying parametric t-test to rectified source maps or TF power violates normality assumptions.
- **Verify:** Statistical result file contains tmap and pmap fields; visualize as thresholded maps.

### Step 3: Multiple comparisons correction
- **What:** Apply Bonferroni or FDR correction when testing across many sensors, time points, or frequency bins.
- **Why:** Testing thousands of data points at alpha=0.05 produces ~5% false positives by chance.
- **Key Parameters:** Correction method: FDR (recommended); alpha: 0.05.
- **Mathematical Basis:** Bonferroni: `reject at p < alpha/Ntest`. FDR (Benjamini-Hochberg): `reject p(i) < i*alpha/Ntest`.
- **Common Mistakes:** Bonferroni overcorrects for spatially correlated data; FDR is more appropriate for neuroimaging.
- **Clinical Relevance:** Without correction, epileptogenic zone localization would have unacceptably high false-positive rates.

### Step 4: Nonparametric permutation test
- **What:** Build null distribution by randomly shuffling condition labels; compare observed statistic to this distribution.
- **Why:** Provides valid inference without distributional assumptions; essential for non-normal data.
- **Mathematical Basis:** Under H0 (exchangeability), condition labels are randomly permuted. `p-value = proportion of permuted statistics exceeding observed`.
- **Common Mistakes:** Requires more RAM and computation time. Not suitable when exchangeability assumption is violated.
- **Clinical Relevance:** Preferred for interictal spike analysis where amplitude distributions are highly skewed.

### Step 5: Cluster-based correction (FieldTrip)
- **What:** Apply FieldTrip's cluster-based permutation test, grouping neighboring significant points into spatiotemporal clusters.
- **Why:** Leverages spatial/temporal contiguity to improve sensitivity over point-wise corrections.
- **Mathematical Basis:** Cluster statistic = sum of t-values within cluster. Null distribution built by permuting labels.
- **Limitations:** Provides less spatial-temporal specificity: "allows us to report that the two conditions are different, without specifying where or when."
- **Clinical Relevance:** Useful for detecting distributed epileptic networks where activity is spatially contiguous.

### Step 6: Source-level statistics
- **What:** Extend statistical testing to source-reconstructed current density maps.
- **Why:** Source-level statistics enable cortical localization of significant condition differences.
- **Mathematical Basis:** Non-rectified maps follow approximately normal distributions (parametric valid). Rectified maps are chi-squared distributed (require nonparametric).
- **Common Mistakes:** Applying parametric t-test to rectified source maps is explicitly stated as inappropriate.
- **Clinical Relevance:** Core method for localizing epileptogenic zones via source-level statistics.

### Step 7: Scout-based statistics
- **What:** Perform statistical tests on time series extracted from predefined regions of interest.
- **Why:** Testing only regions of interest reduces multiple comparisons burden, improving statistical power.
- **Mathematical Basis:** Extract mean or PCA component within scout; apply t-test or permutation to resulting time series.
- **Clinical Relevance:** Applicable for testing specific epileptogenic zones (hippocampus, temporal lobe).

### Step 8: Time-frequency statistics
- **What:** Apply permutation tests to single-trial TF decompositions to identify significant frequency-specific condition differences.
- **Why:** TF power values are non-normally distributed (chi-squared), making permutation tests appropriate.
- **Mathematical Basis:** Power values follow chi-squared distributions; permutation builds null distribution without distributional assumptions.
- **Clinical Relevance:** Essential for HFO and gamma biomarker discovery in drug-resistant epilepsy.

## Key Concepts

| Term | Definition |
|---|---|
| Null hypothesis (H0) | Statistical assumption that two conditions are equal (H0: A = B) |
| p-value | Probability of observed result under null hypothesis |
| Student's t-test | Parametric test comparing means of two groups, assuming normality |
| Shapiro-Wilk test | Test for normality of data distribution |
| Bonferroni correction | Divides significance threshold by number of tests; very conservative |
| FDR | Benjamini-Hochberg: controls expected proportion of false positives |
| Permutation test | Builds null distribution by randomly permuting condition labels |
| Cluster-based correction | Groups neighboring significant points; tests cluster extent via FieldTrip |
| pmap | Brainstorm output field storing p-values for all data points |
| tmap | Brainstorm output field storing t-statistic values |
| FieldTrip | MATLAB toolbox providing cluster-based permutation testing integrated in Brainstorm |

## Parameters

| Parameter | Value | Notes |
|---|---|---|
| Significance level (alpha) | 0.05 | Standard threshold for rejecting H0 |
| Correction method | FDR | Recommended as good balance between sensitivity and specificity |
| Test sensor | MLP57 | Example sensor for t-test demonstration |
| Test time point | 160 ms | Example time point |

## Menu Paths

- [CONTENT GAP: Full menu paths not captured due to WebFetch summarization]

## Clinical Connections

- Source-level statistics localize epileptogenic zones via contrasts between ictal and interictal source maps (research only)
- Time-frequency permutation tests identify HFO and gamma biomarkers appropriate for non-normal power distributions
- Without multiple comparisons correction, epileptogenic zone localization has unacceptably high false-positive rates
- **CRITICAL:** Statistical significance does not imply clinical suitability for surgical resection decisions

## Mathematical Concepts

- Student's t-statistic: `t = (mean_A - mean_B) / sqrt(var_A/N_A + var_B/N_B)`
- Bonferroni correction: `alpha_corrected = alpha / N_tests`
- Benjamini-Hochberg FDR: `Reject H0(i) if p(i) <= (i/m) * alpha`
- Shapiro-Wilk W statistic for normality assessment

## Uncertainty Flags

- [UNCERTAIN: Exact menu paths for all implementation examples not captured due to WebFetch summarization]

## Content Gaps

- [CONTENT GAP: Full step-by-step process instructions with exact menu paths not captured]
- [CONTENT GAP: Exact number of permutations recommended not specified]
