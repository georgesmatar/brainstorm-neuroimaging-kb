# Tutorial 26: Statistics — Practical Guide

> **Difficulty level:** Intermediate
> **Estimated time:** 90–120 minutes
> **Prerequisites:** Tutorial 25 (Difference), Tutorial 22 (Source Estimation), Tutorial 24 (Time-Frequency), Tutorial 23 (Scouts), Tutorial 16 (Averaging). Basic understanding of hypothesis testing and p-values.
> **Source:** [Brainstorm Tutorial 26 — Statistics](https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics)
> **Medical note:** This guide is for research and education only. Not medical advice. Epilepsy diagnosis and all surgical decisions require qualified medical professionals.

---

## What You Will Accomplish

By the end of this tutorial you will have run the full hierarchy of statistical tests that Brainstorm offers: a parametric Student's t-test on sensor recordings, Bonferroni and FDR multiple comparisons correction, a nonparametric permutation test, cluster-based correction via the integrated FieldTrip toolbox, and statistical tests at the source level, scout level, and time-frequency level. Each test produces a Brainstorm result file containing a `tmap` (t-statistic values) and a `pmap` (p-values) across all sensors, time points, or cortical vertices. You will know how to visualize these as thresholded maps and, critically, how to choose the right test for each type of data.

## Why This Matters

Every claim about a difference between brain states — deviant versus standard stimuli, ictal versus interictal activity, patients versus controls — must be tested against the possibility that the difference arose by chance. In EEG and MEG data this is especially challenging because a single analysis can involve millions of simultaneous comparisons across sensors, time points, and frequency bins. Without rigorous statistical testing and correction, five percent of those comparisons will appear "significant" even when there is no true effect at all. This tutorial teaches the tools and the reasoning required to separate real neural differences from statistical noise — a skill that underlies every publishable finding in the field, and that is directly relevant to epilepsy research where false-positive results about seizure onset zones carry serious downstream consequences.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 22 — Source Estimation (to have source maps for source-level statistics)
- [ ] Tutorial 24 — Time-Frequency (to have single-trial TF maps)
- [ ] Tutorial 25 — Difference (to understand signed vs. rectified source maps)
- [ ] Tutorial 23 — Scouts (to have region-of-interest definitions)
- [ ] Tutorial 16 — Averaging (to understand the difference between single-trial files and averages)

**Key Terms** _(defined here so you do not need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Null hypothesis (H0) | The assumption being tested — typically that two conditions are equal. You reject it when the data are sufficiently unlikely under H0. |
| p-value | The probability of observing your result, or something more extreme, if H0 were true. You reject H0 when p is below your significance threshold (alpha). |
| Student's t-test | A parametric test that compares the means of two groups. It requires the data to be approximately normally distributed. |
| Shapiro-Wilk test | A formal test for normality. H0 is "the data are normal." If p > 0.05, the data are consistent with normality. |
| Q-Q plot | A graph that compares your data's quantiles to those of a perfect normal distribution. Points falling on the diagonal line indicate normality; curves away from the line reveal skew or heavy tails. |
| Bonferroni correction | Divides the significance threshold by the number of tests performed (alpha / N_tests). Very conservative because it assumes all tests are independent. |
| FDR (False Discovery Rate) | The Benjamini-Hochberg procedure. Controls the expected proportion of false positives among all rejected tests. Less conservative than Bonferroni and better suited to correlated neuroimaging data. |
| Nonparametric permutation test | Builds a null distribution by randomly shuffling condition labels many times. Valid for any data distribution, as long as labels are exchangeable under H0. |
| Monte Carlo sampling | The random-sampling strategy used to build permutation null distributions without enumerating every possible permutation. |
| Cluster-based correction | Groups neighboring significant time-sensor or source points into clusters and tests the total size of each cluster rather than each individual point. Provided via FieldTrip integration. |
| Exchangeability | The assumption that under H0, swapping condition labels does not change the data distribution. Required for permutation tests to be valid. |
| Central Limit Theorem | As sample size grows, the distribution of group means approaches normality even if individual observations are not normal. Justifies parametric tests for large group-level analyses. |
| tmap | The Brainstorm result file field that stores t-statistic values at every data point. |
| pmap | The Brainstorm result file field that stores p-values at every data point. |
| FieldTrip | An open-source MATLAB toolbox for EEG/MEG analysis. Brainstorm integrates its cluster-based permutation testing in Step 5. |
| Rectified source map | A source map where all values have been converted to absolute values (or power). Values are always positive, not normally distributed, and require nonparametric tests. |

---

## Step-by-Step Instructions

### Step 1: Assess Data Distribution

**What you are doing:** Examining whether your trial-level data follow a normal distribution before choosing which statistical test to use.

**Why:** Parametric tests such as the t-test assume data are approximately normally distributed. If this assumption is violated — for example, when analyzing power values, HFO rates, or rectified source maps — the p-values produced by parametric tests cannot be trusted. Getting this assessment right determines whether everything downstream is valid.

**Instructions:**
1. Identify the specific sensor and time point you want to assess. The tutorial example uses sensor **MLP57** at **160 ms**.
2. Extract the single-trial amplitude values at that sensor-time location across all trials. These are the raw values that will be fed into the statistical test.
   - _Important:_ Always assess the individual trial values, not the condition average. Averaging pushes data toward normality by the Central Limit Theorem regardless of the true trial distribution, which hides non-normality.
3. Visualize the distribution using a histogram and a Q-Q plot. On the Q-Q plot, data points that follow the diagonal reference line are consistent with normality. Curves away from the line reveal skew or heavy tails.
4. Run the **Shapiro-Wilk test** on the same values.
   - If p > 0.05 from Shapiro-Wilk: the data are consistent with normality — a parametric t-test is appropriate.
   - If p < 0.05 from Shapiro-Wilk: the data show significant non-normality — use a nonparametric permutation test (Step 4).

**What you should see:** A histogram and Q-Q plot for your selected sensor-time values. If data are normal, the histogram is roughly bell-shaped and the Q-Q plot points fall near the diagonal line. The Shapiro-Wilk result appears as a p-value in the MATLAB command window.

> **Common mistake:** Assessing normality on the condition average rather than on single-trial values. The average of many trials is always more Gaussian than the individual trials, so this mistake causes you to incorrectly conclude that your data are normal when the trials that will actually be tested are not. Always check the raw trial values. A second common mistake is running t-tests on power values or rectified source maps without any normality check — power values follow a chi-squared distribution, not a Gaussian, making the t-test results unreliable.

> **Verify your work:** You can confirm the assessment was done on the right data by checking that the number of values in your histogram equals the number of trials in the condition being tested (not the number of time points or sensors).

---

### Step 2: Parametric t-Test on Recordings

**What you are doing:** Running a Student's t-test across all sensors and time points to produce a significance map comparing two conditions (for example, deviant versus standard stimuli).

**Why:** When normality holds, the t-test is computationally efficient, statistically optimal, and produces a full sensor-by-time map of t-statistics and p-values that reveals where and when conditions differ.

**Instructions:**
1. In the Brainstorm process menu, select the statistical test option for sensor-level recordings.
2. Select the two sets of individual trial files to compare — one set per condition. Do not use pre-averaged files; the t-test requires individual trials to compute variance.
3. Configure the test parameters:
   - _Parameter:_ Set **Test type** to `Independent two-sample t-test` — use this when the two conditions come from separate sets of trials. Use a paired test only when trials are matched one-to-one across conditions.
   - _Parameter:_ Set **Tail** to `Two-tailed` — this is the conservative and recommended default for exploratory analyses. One-tailed tests are only justifiable with a pre-registered directional hypothesis.
   - _Parameter:_ Set **Significance level (alpha)** to `0.05`
4. Run the test. Brainstorm computes t = (mean_A - mean_B) / sqrt(var_A/N_A + var_B/N_B) independently at every sensor-time point.
5. The result file is saved in your protocol database. Open it to view the tmap and pmap.

**What you should see:** A new statistical result file in the Brainstorm database. When you open it, the sensor-level display shows a thresholded topographic or butterfly-plot view. At p < 0.05 uncorrected you will see many significant points scattered across the map — this is expected at this stage and does not represent the final result. Correction is applied in Step 3.

> **Common mistake:** Running the t-test on the pre-averaged condition files rather than on individual trial files. Once you average across trials, the trial-to-trial variance is lost and the test has nothing meaningful to compare. A second common mistake is treating the uncorrected pmap from this step as a final reportable result. At alpha = 0.05, roughly five percent of all sensor-time points will appear "significant" by chance alone even when there is no real effect.

> **Verify your work:** Open the result file and confirm that it contains both a `tmap` and a `pmap` field. Check that the number of trials used in the test matches your experiment design (visible in the file properties panel).

---

### Step 3: Multiple Comparisons Correction

**What you are doing:** Applying Bonferroni or FDR correction to the p-value map produced in Step 2, to control the false-positive rate when testing thousands of sensor-time points simultaneously.

**Why:** A 64-channel EEG recorded at 1000 Hz gives 64,000 sensor-by-sample tests per second of data analyzed. At alpha = 0.05 with no correction, you expect 3,200 false positives in every second of analysis. Correction is not optional — it is required for any result to be meaningful.

**Instructions:**
1. In the statistical result display, locate the correction method option.
2. Choose your correction method:
   - **Bonferroni:** Applies the threshold alpha / N_tests. For 32,000 simultaneous tests at alpha = 0.05, each test must reach p < 0.0000016. This is extremely conservative because it assumes all tests are independent, which is false for EEG data where neighboring channels and consecutive time points are correlated. Use Bonferroni only when you have very few pre-specified hypotheses.
   - **FDR (recommended):** The Benjamini-Hochberg procedure controls the expected proportion of false positives among all rejected tests. For each p-value ranked in ascending order as p(1), p(2), ..., p(m), reject if p(i) <= (i / m) * alpha. This is less conservative than Bonferroni and better matched to the exploratory nature of EEG analysis. The tutorial source explicitly states that FDR "is a good choice for correcting p-values for multiple comparisons."
   - _Parameter:_ Set **Correction method** to `FDR`
   - _Parameter:_ Keep **Significance level (alpha)** at `0.05`
3. Apply the correction and view the updated significance map.

**What you should see:** After FDR correction, substantially fewer sensor-time points are marked as significant compared to the uncorrected map. After Bonferroni correction, even fewer survive — sometimes none. The correction method used is stored in the result file's `Correction` field.

> **Common mistake:** Using Bonferroni correction on EEG data out of familiarity from textbooks. Because neighboring channels and time points are correlated, the effective number of independent tests is far smaller than the total count of sensor-time pairs. Bonferroni's assumption of independence means it massively overcorrects, eliminating genuine effects — this is particularly consequential in epilepsy research where you need enough sensitivity to detect focal changes. FDR is almost always the more appropriate choice. A second mistake is applying no correction at all and reporting uncorrected p-maps as final results.

> **Verify your work:** Confirm that the correction method name appears in the displayed result title or file properties. Compare the FDR-corrected map against the uncorrected map visually — you should see noticeably fewer significant points in the corrected version, concentrated in the time windows and sensor regions where the effect is strongest.

---

### Step 4: Nonparametric Permutation Test

**What you are doing:** Running a permutation-based statistical test that does not assume any particular data distribution, by building a null distribution from randomly shuffled condition labels.

**Why:** Many signal types in EEG and SEEG — power values, HFO rates, rectified source maps, connectivity metrics — are not normally distributed. Applying the parametric t-test to these data produces p-values that are systematically too small (anti-conservative), meaning you report more significant findings than the data actually support. The permutation test is valid for any distribution, as long as trial labels are exchangeable under the null hypothesis.

**Instructions:**
1. Select the nonparametric test option in Brainstorm's process menu for the same two sets of individual trial files used in Step 2.
2. Understand what the test does: under H0 (no difference between conditions), randomly relabeling which trials belong to condition A and which to condition B should produce statistics with the same distribution as the original labeling. The test repeats this relabeling many times (Monte Carlo sampling), computes a test statistic each time, and builds a reference null distribution.
3. Set the number of permutations. More permutations give more stable p-value estimates:
   - Minimum 1,000 permutations for p-values reliable at alpha = 0.05.
   - 5,000–10,000 permutations for reliable estimates across the full p-value range.
   - _Note:_ The tutorial source does not specify an exact recommended count [CONTENT GAP: exact permutation count not specified in source]. Use at least 1,000 as a practical minimum.
4. Run the test. Brainstorm uses Monte Carlo sampling rather than enumerating all possible permutations, which would be computationally prohibitive.
5. Apply FDR correction to the resulting pmap (same procedure as Step 3).

**What you should see:** A result file containing a tmap and pmap, structurally identical to the parametric result. When data are normally distributed, permutation and parametric test results should be very similar. A large divergence between them indicates that the normality assumption was violated — confirming that the permutation test was the correct choice.

> **Common mistake:** Using too few permutations, which produces unstable p-values. With only 100 permutations, the p-value resolution is limited to multiples of 0.01, and estimates for p < 0.01 are unreliable. A second mistake is running the permutation test on pre-averaged data instead of individual trial files — averaging destroys the trial-level variability that the permutation relies on. A third mistake is applying permutation tests when the exchangeability assumption is violated: if all condition A trials were recorded in the morning and all condition B trials in the afternoon, relabeling trials also swaps a time-of-day confound, making the permutation invalid.

> **Verify your work:** Compare the permutation pmap to the parametric pmap from Step 2. If the data are approximately normal, the two maps should look very similar. If they diverge substantially (the permutation test shows fewer significant points), this is evidence that the data were not normal and the parametric test's results should be discarded.

---

### Step 5: Cluster-Based Correction (FieldTrip)

**What you are doing:** Applying FieldTrip's cluster-based permutation test, which groups neighboring significant sensor-time points into spatiotemporal clusters and tests whether each cluster is larger than expected by chance.

**Why:** FDR and Bonferroni treat each sensor-time point as independent. They do not exploit the fact that EEG signals are spatially smooth (adjacent electrodes are correlated) and temporally continuous (consecutive time points are correlated). Cluster-based correction uses this structure to improve sensitivity: a cluster spanning many channels and many time points is far less likely to arise by chance than scattered individual significant points, so the correction needed is less aggressive.

**Instructions:**
1. Confirm that FieldTrip is installed and accessible in your MATLAB path. The cluster-based step calls FieldTrip's permutation functions internally. If FieldTrip is missing, this step will produce an error.
2. Verify that the channel neighborhood structure for your specific sensor array has been loaded in Brainstorm. The neighborhood defines which channels are adjacent for cluster formation. The layout for a 64-channel BrainProducts cap requires a different neighbor file than a 128-channel BioSemi cap — using the wrong layout produces invalid cluster definitions.
3. Select the cluster-based test option in Brainstorm's process menu and apply it to the same individual trial files.
4. Understand the two-level procedure:
   - _Level 1:_ An uncorrected t-test is run at every sensor-time point. Points exceeding a threshold (typically the t-value corresponding to uncorrected p < 0.05) are identified. Neighboring suprathreshold points are grouped into clusters. The cluster statistic is the sum of t-values within the cluster.
   - _Level 2:_ Condition labels are permuted many times. The entire Level 1 procedure is repeated for each permutation, retaining only the largest cluster statistic each time. This builds a null distribution of maximum cluster statistics. Each observed cluster's p-value is the proportion of permuted maximum cluster statistics that exceed the observed cluster statistic.
5. Run the test and examine the output.

**What you should see:** Significant results are displayed as blobs — contiguous regions of neighboring sensors and time points — rather than as individual significant points. The reported p-value is for the cluster as a whole.

> **Common mistake:** The most consequential mistake is interpreting the boundary of a significant cluster as the exact boundary of the neural effect. Cluster-based statistics tell you that a significant cluster exists somewhere in a region — they cannot specify exactly which channel at which time point drives the effect. The tutorial source states explicitly that cluster-based correction "allows us to report that the two conditions are different, without specifying where or when." A second mistake is using an incorrect or missing channel neighborhood definition, which causes the clustering step to group channels that are not physically adjacent, producing meaningless results.

> **Verify your work:** The output should display clusters (contiguous blobs) rather than isolated individual significant points. If you see the same scattered individual-point pattern as the uncorrected map, the neighborhood definition may not be applied correctly. Confirm that FieldTrip is properly integrated by checking that no FieldTrip-related error messages appear in the MATLAB command window during the run.

---

### Step 6: Source-Level Statistics

**What you are doing:** Extending statistical testing to source-reconstructed cortical current density maps, to localize where on the cortex two conditions differ.

**Why:** Sensor-level statistics show that conditions differ at a particular electrode and time, but cannot localize the cortical generator. Source-level statistics move the comparison to the cortical surface, producing a significance map on the brain itself — which regions showed a statistically reliable difference between conditions.

**Instructions:**
1. Determine whether your source maps are rectified or non-rectified. This is the single most important decision in source-level statistics:
   - **Non-rectified maps** (signed current density): values can be positive or negative; they are approximately normally distributed across trials. The parametric t-test is valid. Use this for evoked response analyses where the sign of the current carries meaning about dipole orientation.
   - **Rectified maps** (absolute values or power): all values are positive; they follow a chi-squared-like distribution and are strongly non-normal. The parametric t-test is explicitly inappropriate here. Use the nonparametric permutation test (Step 4).
   - _Rule to remember:_ Whenever a signal has been squared, taken as an absolute value, or had any other operation that removes negative values, the result is non-normal and requires permutation testing.
2. Select the appropriate test for your map type:
   - Non-rectified maps: parametric t-test (Step 2 procedure applied to source files).
   - Rectified maps: nonparametric permutation test (Step 4 procedure applied to source files).
3. Apply FDR correction to the source-level pmap.
4. Set the display threshold in Brainstorm (e.g., p < 0.05 FDR) and view the cortical map.

**What you should see:** A cortical surface map with color-coded significance. Significant regions appear as colored patches on the brain surface at the threshold you have set. The location and extent of significant patches should be interpretable in terms of the expected neural generators for the experimental paradigm.

> **Common mistake:** Running a parametric t-test on rectified source maps. This is described as explicitly inappropriate in the source material. Rectified values follow a chi-squared distribution, not a Gaussian, so the t-test's p-values are systematically too small. The result is that you will identify more source regions as significant than the data truly support. A second mistake related to this step is the directionality problem: for non-rectified maps, the sign of the t-statistic at a source vertex depends on the arbitrary sign convention of the source model; comparing t-map values directly across vertices without accounting for dipole polarity can produce misleading patterns. The tutorial recommends combining the t-test result with the difference-of-means map using absolute values to identify the direction of effects.

> **Verify your work:** Examine the source map at your statistical threshold. Significant regions should be anatomically plausible for the paradigm. Check the Brainstorm result file properties to confirm whether the rectification flag is set and that the test type matches what the flag indicates is appropriate.

---

### Step 7: Scout-Based Statistics

**What you are doing:** Running statistical tests on time series extracted from predefined cortical regions of interest (scouts) rather than from every individual vertex, to reduce the number of simultaneous comparisons.

**Why:** Whole-brain source statistics test tens of thousands of vertices simultaneously, requiring aggressive multiple comparisons correction that reduces sensitivity. If you have an a-priori hypothesis about which brain region is involved, testing only that region dramatically reduces the number of comparisons, allowing a less severe correction and preserving statistical power — particularly important in small epilepsy cohorts.

**Instructions:**
1. Define your scouts a priori, before running the statistics, using one of these approaches:
   - Anatomical atlas parcels (e.g., Desikan-Killiany or Destrieux parcellations in Brainstorm).
   - Regions specified by an electroclinical hypothesis (e.g., "the left hippocampus, based on seizure semiology and MRI findings").
   - Regions defined from an independent dataset, not from the same data you will test.
   - _Critical:_ Do not define scouts by first visually inspecting the uncorrected statistical map and then selecting regions that "look significant." This is circular reasoning and produces invalid inference.
2. Extract the scout time series for each condition. Brainstorm can use the mean across vertices within the scout or the first PCA component.
3. Run the statistical test (parametric or nonparametric, depending on the distribution assessed in Step 1) on the scout time series.
4. Apply FDR correction across the number of scouts tested, not across all vertices. With 10 scouts tested, you correct for 10 comparisons — a far lighter burden than correcting for 15,000 vertices.

**What you should see:** A statistical result showing significant time windows within the selected scout's time series. The result will display a time course with a significance threshold, showing when (in milliseconds) the conditions differ within the region of interest.

> **Common mistake:** Selecting scouts after looking at the uncorrected statistical map. This is a form of circular analysis sometimes called "double dipping" — you used the data to identify the region, then used the same data to test significance in that region. The result appears highly significant but is statistically invalid. Define scouts from external sources (anatomy, clinical hypothesis, independent data) before running the test. A second mistake is testing all available atlas scouts without correction, which reintroduces the full multiple comparisons problem that scout-based analysis was designed to reduce.

> **Verify your work:** Confirm that the number of comparisons you are correcting for equals the number of scouts tested — not the number of cortical vertices. Check that your scout definitions were established in your analysis notes before the statistical test was run.

---

### Step 8: Time-Frequency Statistics

**What you are doing:** Applying permutation tests to single-trial time-frequency decompositions to identify which frequency bands and time windows show statistically significant differences between conditions.

**Why:** Time-frequency power values are not normally distributed — they follow a chi-squared distribution because power is the square of amplitude. Applying a parametric t-test to TF power produces systematically anticonservative p-values. Permutation tests are the correct and required approach for TF statistics.

**Instructions:**
1. Confirm that you have single-trial TF decompositions for both conditions. Do not use condition-averaged TF maps for statistics — averaging removes the trial-to-trial variance needed to build the test.
2. Select the nonparametric permutation test option in Brainstorm and point it to the single-trial TF files.
3. The test statistic is computed at every time-frequency bin for every trial in both conditions. Condition labels are permuted many times to build the null distribution.
4. Apply FDR correction to the resulting time-frequency pmap. Cluster-based correction in the time-frequency plane (grouping neighboring time-frequency bins into clusters) is also available via FieldTrip and exploits the autocorrelation structure of TF maps for improved sensitivity.
5. Display the thresholded spectrogram — only frequency-time bins that survive correction are shown as significant.

**What you should see:** A thresholded time-frequency spectrogram where significant regions appear in color and non-significant regions are masked. Significant regions should correspond to frequency bands and time windows where the experimental manipulation is known to have an effect — for example, event-related desynchronization in the alpha band after stimulus onset.

> **Common mistake:** Running a parametric t-test directly on TF power values. This is explicitly identified as inappropriate in the source material and is probably the most common statistical error in EEG time-frequency analysis. It produces p-values that are too small, leading to over-reporting of significant frequency bands. A second common mistake is computing TF maps on condition-averaged data before running statistics: the averaged TF map has far smaller variance than individual trial maps, producing p-values that are too small even when the correct permutation test is used. Statistics must always be computed from single-trial TF maps.

> **Verify your work:** Compare the number of trials used in the TF test to the number of trials in your epoch database — they should match. Check that the result files are labeled as coming from single-trial TF files, not from a single averaged file. If your result file references only one file per condition, single-trial data were not used.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:
- [ ] A normality assessment (histogram, Q-Q plot, and Shapiro-Wilk result) for the data type you analyzed.
- [ ] A parametric t-test result file with `tmap` and `pmap` fields, applied to sensor-level recordings on individual trial files.
- [ ] An FDR-corrected version of the sensor-level pmap showing fewer significant points than the uncorrected version.
- [ ] A nonparametric permutation test result file on the same sensor-level data, with results that can be compared to the parametric output.
- [ ] A cluster-based permutation result from FieldTrip showing significant spatiotemporal clusters rather than individual points.
- [ ] A source-level statistical result using the test type appropriate for your map type (parametric for non-rectified, permutation for rectified).
- [ ] A scout-based statistical result showing significance within a pre-specified region of interest across time.
- [ ] A time-frequency permutation result showing a thresholded spectrogram of significant frequency-time bins.

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics) and compare step-by-step. The most common global issue is having used pre-averaged files rather than single-trial files — both the permutation test and cluster-based correction require individual trial files to function correctly. If FieldTrip-related steps fail, verify that FieldTrip is installed and that the correct channel neighborhood file for your sensor array has been loaded.

---

## How This Connects to Epilepsy Research

Statistical testing is the methodological backbone of every research effort to identify epileptogenic zones and characterize drug-resistant epilepsy (DRE) networks — all of which is investigational and not validated for clinical use. In pre-surgical research, source-level statistics comparing ictal and interictal source maps are used to produce p-value maps on the cortical surface that highlight candidate epileptogenic regions. Because epilepsy data are characteristically non-normal — interictal spike amplitudes are right-skewed, HFO power distributions are chi-squared-like, ictal recordings contain extreme-amplitude outliers — the nonparametric permutation test is the methodologically correct tool for almost all epilepsy signal comparisons. The FDR correction is preferred over Bonferroni because epileptic activity is focal and spatially contiguous: Bonferroni's overcorrection for correlated tests would suppress genuine focal findings in exactly the regions most relevant to localization. Cluster-based correction is particularly well suited to detecting the spatiotemporal spread of epileptic discharges across neighboring electrodes or cortical regions. Scout-based statistics operationalize the electroclinical hypothesis — testing only the brain regions identified as candidates by seizure semiology, scalp EEG, and MRI — which is the appropriate confirmatory analysis for small surgical case series where whole-brain comparisons are underpowered. Time-frequency permutation statistics are central to research on high-frequency oscillations (ripples 80–250 Hz, fast ripples 250–500 Hz) as biomarkers of the seizure onset zone, because HFO power distributions are among the most extreme examples of non-normality in all of neurophysiology.

**RESEARCH AND EDUCATION ONLY.** Source-level statistics, HFO analysis, connectivity testing, and all other computational methods described here are investigational research tools. Statistical significance on any map or metric does not constitute a clinical recommendation, a validated biomarker, or a criterion for surgical decision-making. All patient-level interpretations require qualified multidisciplinary epilepsy teams.

## What Comes Next

Tutorial 27 — **Workflows** builds on the statistical pipeline you assembled here by showing how to package these analysis steps — including the choice of test, correction method, and display threshold — into reusable, reproducible Brainstorm pipelines that can be applied consistently across subjects or datasets.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 26 — Statistics](https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics)_
