# Lab Notebook: Tutorial 26 — Statistics

> **Estimated time:** 120–150 minutes
> **Difficulty:** Intermediate
> **Dataset required:** Sample MEG dataset (auditory oddball paradigm)
> **Download:** Use the dataset from Tutorial 1: `sample_introduction.zip` — the same protocol you have been building since Tutorial 1
> **Prerequisites:** Tutorials 16, 22, 23, 24, and 25 must be completed before starting. You need individual trial files, source maps, scout definitions, and single-trial time-frequency decompositions.
> **Medical disclaimer:** Research and education only. Not medical advice. Epilepsy diagnosis, surgical planning, and all clinical decisions require qualified medical professionals. Statistical significance on any map or metric is not a validated clinical biomarker.

---

## Lab Objectives

By the end of this lab you will be able to:

1. Assess whether sensor-level and source-level data meet the normality assumption, and choose between parametric and nonparametric tests accordingly.
2. Run a parametric Student's t-test and apply FDR multiple comparisons correction to produce a corrected sensor-time significance map.
3. Run a nonparametric permutation test, compare its output to the parametric result, and explain when and why the two diverge.
4. Apply FieldTrip cluster-based correction and interpret the output as spatiotemporal clusters rather than individual significant points.
5. Select the correct test type for source-level data based on whether source maps are rectified or non-rectified, and explain the reasoning.

---

## Setup Checklist

Before starting:

- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Your protocol from Tutorial 1 exists and is loaded in Brainstorm
- [ ] Individual trial files for the deviant and standard conditions exist under your subject's recordings folder (required for all statistical tests — not condition averages)
- [ ] Source estimation results from Tutorial 22 exist in the protocol database, including both non-rectified and rectified source maps
- [ ] Scout definitions from Tutorial 23 exist (at minimum one anatomical scout such as a temporal lobe region)
- [ ] Single-trial time-frequency decompositions from Tutorial 24 exist for both conditions
- [ ] FieldTrip toolbox is installed and accessible from MATLAB (required for Exercise 26.4)
- [ ] Dataset file accessible: the same `sample_introduction.zip` data used in previous tutorials

---

## Exercises

### Exercise 26.1: Normality Assessment — Choosing Your Test Before Running It

**Task:** Assess the distribution of sensor-level amplitude values at sensor MLP57 at 160 ms across all deviant trials. Use the results of this assessment to justify which statistical test (parametric or nonparametric) is appropriate for this data.

**Steps:**

1. In Brainstorm, identify the individual trial files for the deviant condition. Count how many trials you have — this number must match what you expect from Tutorial 15 (epoching).
2. Extract the amplitude value at sensor **MLP57** at time **160 ms** from each individual deviant trial. You will have one number per trial.
   - Important: do not use the condition average file for this step. Averages always look more Gaussian than individual trials due to the Central Limit Theorem. You are assessing the distribution of the actual values that the statistical test will use.
3. In MATLAB, create a vector of these values and plot a histogram (`hist` or `histogram`).
4. Create a Q-Q plot using MATLAB's `qqplot` function. The diagonal reference line represents perfect normality.
5. Run the Shapiro-Wilk test using MATLAB's `swtest` function (or equivalent). Record the p-value.
6. Decision rule:
   - If Shapiro-Wilk p > 0.05: data are consistent with normality. Proceed to Exercise 26.2 using a parametric t-test.
   - If Shapiro-Wilk p < 0.05: data show significant non-normality. Use the nonparametric permutation test (Exercise 26.3) as the primary analysis.
7. Now repeat steps 2–5 for a **rectified source map** at a cortical vertex of your choice (any vertex in your source estimation output). Note how the distribution and Shapiro-Wilk result differ.

**Expected output:**

- A histogram for sensor MLP57 at 160 ms that is approximately bell-shaped (mildly asymmetric is acceptable). The Q-Q plot shows points close to the diagonal line, with possible small deviations at the tails.
- A Shapiro-Wilk p-value printed in the MATLAB command window. For the sample auditory dataset with approximately 80 deviant trials, you should expect a result consistent with normality (p > 0.05) for the signed sensor-level values.
- A second histogram and Q-Q plot for the rectified source values showing a distinctly right-skewed distribution (values all positive, long right tail). The Shapiro-Wilk p-value for this distribution should be well below 0.05, indicating clear non-normality.
- A written decision (one sentence) for each data type: "I will use [parametric t-test / nonparametric permutation test] for this data because [Shapiro-Wilk result + distribution shape]."

**Screenshot checkpoint:** Take a screenshot showing both Q-Q plots side-by-side (sensor-level vs. rectified source-level) and save as `lab-26-exercise-1-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| Number of values in the histogram does not match the number of deviant trials | You extracted from the condition average file (which has 1 value), or from all time points rather than a single time point | Confirm you are reading from individual trial `.mat` files, indexing to the single time sample at 160 ms and the single channel MLP57 |
| `swtest` function not found in MATLAB | The `swtest` function is not on your MATLAB path | Download `swtest.m` from MATLAB File Exchange or use the `lillietest` function as an alternative; note that the two tests have different sensitivity characteristics |
| Q-Q plot shows points far off the diagonal at both tails but Shapiro-Wilk p > 0.05 | Small sample size reduces the power of the Shapiro-Wilk test to detect non-normality | With fewer than 30 trials, trust your visual Q-Q inspection. If the deviation appears substantial, use the permutation test to be safe |
| Rectified source values look the same as sensor values | You may not have a rectified (absolute-value) source map — you may have the signed current density | In Brainstorm, check whether the source map was computed as "absolute value" or "power"; if not, apply the absolute value operation manually before re-extracting values |

---

### Exercise 26.2: Parametric t-Test with FDR Correction

**Task:** Run an independent two-sample t-test comparing deviant versus standard individual trials across all sensors and time points. Apply FDR correction. Compare the corrected and uncorrected maps to understand the practical effect of correction.

**Steps:**

1. In Brainstorm, right-click on your individual trial files for the deviant condition in the database explorer. Select all trials for the deviant condition. Then select all trials for the standard condition while holding Ctrl/Cmd to multi-select.
2. Open the process pipeline (Process 1 or Process 2 as appropriate for comparing two file lists). Navigate to the statistics process options.
3. Configure the t-test:
   - Test type: `Independent two-sample t-test` (not paired — your deviant and standard trials are not matched one-to-one)
   - Tail: `Two-tailed`
   - Significance level (alpha): `0.05`
4. Run the test. A new result file will appear in the database. It will be named something like `t-test_deviant_standard` with the date.
5. Double-click the result file to open it. Verify that the file properties panel shows both a `tmap` and a `pmap` field. Count the number of trials used for each condition and confirm it matches your expected trial count.
6. View the uncorrected significance map at p < 0.05. Note approximately how many sensor-time points appear significant. This is your baseline for comparison. Take note of the number or take a screenshot.
7. In the display controls, locate the correction method dropdown. Change it from `None` to `FDR`. Observe how the significance map changes.
8. Then change the correction to `Bonferroni`. Observe again.
9. Record: (a) approximate number of significant sensor-time points with no correction, (b) with FDR, (c) with Bonferroni.

**Expected output:**

- A statistical result file in the Brainstorm database containing `tmap` and `pmap` fields. The file properties should list the number of deviant trials and standard trials separately.
- Uncorrected map at p < 0.05: many scattered significant points across sensors and time, likely covering a large proportion of the sensor-time space. This is expected and does not represent the final result — it illustrates the multiple comparisons problem directly.
- FDR-corrected map: substantially fewer significant points, concentrated in the time windows and sensor clusters where the auditory response is strongest (approximately 100–200 ms post-stimulus over the central and bilateral temporal sensors).
- Bonferroni-corrected map: fewer significant points than FDR, possibly eliminating some real effects. If Bonferroni eliminates all significant points, that is a demonstration of overcorrection, not an indication that there is no effect.
- A table (in your notes) with the three counts: uncorrected, FDR, Bonferroni.

**Screenshot checkpoint:** Take a screenshot showing the FDR-corrected significance map in Brainstorm and save as `lab-26-exercise-2-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| "Statistical test requires individual trial files" error or the test produces a result with only 1 degree of freedom per condition | You selected the pre-averaged condition files instead of individual trial files | In the database explorer, look for files labeled as individual epochs (typically many files with the same condition label). Do not select the file labeled "Average" or "Grand average" |
| FDR-corrected map shows the same number of significant points as the uncorrected map | The correction was not actually applied — the display may still show the uncorrected result | Check the result file title in Brainstorm: it should include "FDR" or a correction indicator. If not, re-apply the correction from the process menu rather than the display threshold slider |
| Bonferroni map shows zero significant points | This is expected behavior with a large number of sensor-time comparisons (thousands) | Bonferroni divides alpha by the total number of tests. With 64 sensors x 500 time points = 32,000 tests, the threshold becomes p < 0.0000016. This demonstration illustrates exactly why FDR is preferred for EEG data |
| The t-test runs but the result file is empty or shows no values | A mismatch in the epoch time windows between conditions — the files have different time axes | Open both condition trial files and compare their time axis (start time, end time, sampling rate) in the file properties. They must match exactly for the test to execute correctly |

---

### Exercise 26.3: Nonparametric Permutation Test — Validation and Comparison

**Task:** Run a nonparametric permutation test on the same deviant vs. standard individual trial files used in Exercise 26.2. Compare the permutation result to the parametric result. Explain what a large divergence between the two would indicate.

**Steps:**

1. Using the same two sets of individual trial files from Exercise 26.2, open the statistics process pipeline again.
2. Select the nonparametric permutation test option (not the parametric t-test). Set the number of permutations to **1,000** (minimum recommended for p-values reliable at alpha = 0.05).
3. Run the test. Note that it will take longer than the parametric test — this is expected because the analysis is repeated 1,000 times with shuffled labels.
4. Open the result file. Apply FDR correction.
5. Place the FDR-corrected parametric map (from Exercise 26.2) and the FDR-corrected permutation map side by side in Brainstorm using the multiple-window display. Visually compare them:
   - Are the regions of significance in roughly the same locations?
   - Are the sizes of significant regions similar?
   - If they diverge substantially (e.g., the permutation test shows far fewer or more significant points), what would this indicate?
6. Now run the permutation test on a **rectified source map** instead of sensor recordings (same two conditions, but select your rectified source map trial files). Apply FDR correction and view the cortical significance map.

**Expected output:**

- A nonparametric permutation result file in the Brainstorm database, distinct from the parametric result file. Both files must be present simultaneously for comparison.
- When sensor-level signed amplitude data are approximately normal (as established in Exercise 26.1), the FDR-corrected permutation map and the FDR-corrected parametric map should be visually very similar — similar regions, similar extents of significance, similar time windows highlighted.
- A small but acceptable difference in exact boundaries is normal due to the Monte Carlo sampling. Large divergences (different regions of significance entirely, or one map showing no significance where the other shows clear significance) would indicate a normality violation and mean the permutation result should be trusted over the parametric one.
- For the rectified source map, the permutation result should show a cortical significance map with colored significant patches on the brain surface. This result is valid; the equivalent parametric t-test on the same rectified data would be invalid (as established by the normality assessment in Exercise 26.1).

**Screenshot checkpoint:** Take a screenshot showing the parametric and permutation FDR-corrected sensor maps side by side and save as `lab-26-exercise-3-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| Permutation test runs for more than 30 minutes | 1,000 permutations on large datasets can be slow; alternatively the computer's RAM is insufficient | Reduce to 500 permutations for an initial run to verify the procedure works, then run 1,000 overnight or on a machine with more RAM. Note that 500 permutations limits p-value resolution |
| Permutation result is dramatically different from the parametric result (far fewer significant points) | The data are not normally distributed — the normality assumption of the t-test was violated, making the parametric p-values too small | This is the expected discovery when data are non-normal. Report the permutation result as the valid one and note that the parametric test was inappropriate for this data |
| Error message: "Exchangeability assumption not met" or unexpected error during permutation | Brainstorm cannot identify matching trial structures across conditions | Verify that the individual trial files for both conditions were recorded in the same session and have the same epoch parameters. Permutation tests require that trial labels are interchangeable under the null hypothesis |
| Permutation result file shows only 1 or 2 unique p-values (e.g., all p = 0.001 or all p = 1.0) | Too few permutations used (fewer than 100), producing extremely coarse p-value resolution | Increase the number of permutations to at least 1,000. With N permutations, the finest p-value resolution is 1/N |

---

### Exercise 26.4: Parameter Exploration — Correction Method and Number of Permutations

**Task:** Systematically vary the correction method (None, FDR, Bonferroni) and the number of permutations (100, 500, 1,000) to observe how each choice affects the final significance map. Record your findings in a structured table.

**Instructions:**

1. Using the parametric t-test result from Exercise 26.2, cycle through the three correction settings in the Brainstorm display: None, FDR, Bonferroni. For each setting, record:
   - Approximate number of significant sensor-time points (or note "visually dense" / "visually sparse")
   - Whether identified regions are anatomically plausible for an auditory response (sensors over temporal regions, 100–200 ms)
   - Whether you would trust this result for a publication

2. Using the nonparametric permutation test, run three separate permutation tests with permutation counts of **100**, **500**, and **1,000**. Apply FDR correction to each. For each result, record:
   - Time taken to complete (MATLAB workspace displays this after a process completes, or note start/end time)
   - Whether the significant regions are stable across the three runs (same locations and approximate sizes) or vary substantially between runs

3. Fill in the table below in your notes:

| Correction method | Significant points (approx.) | Anatomically plausible? | Trust for publication? |
|---|---|---|---|
| None (uncorrected) | | | |
| FDR | | | |
| Bonferroni | | | |

| Permutation count | Run time | Stability of result |
|---|---|---|
| 100 | | |
| 500 | | |
| 1,000 | | |

**Question to answer:** Why does the Bonferroni correction eliminate more significant points than FDR, even though both use the same alpha = 0.05? Why is this overcorrection particularly consequential for EEG data compared with, say, testing 10 pre-specified blood biomarkers?

_Your answer:_
> ___

**Expected observation:** With no correction, the significance map is dense and largely uninterpretable — too many significant points to identify a meaningful effect. FDR correction reduces this to a focused set of regions that align with the known auditory response. Bonferroni correction eliminates most or all of these regions, demonstrating that Bonferroni's assumption of independent tests (which is false for correlated EEG channels and consecutive time points) causes severe overcorrection. For permutation count: at 100 permutations, different runs of the same test may produce visibly different significance maps due to Monte Carlo sampling variability. At 1,000 permutations, results stabilize. The cost is linear computation time.

**Explanation hint:** If the Bonferroni vs. FDR distinction is not clear after this exercise, re-read the "Multiple Comparisons Correction" section in `docs/labs/learning-companion/tutorial-26-statistics-guide.md`, specifically the formula for the Benjamini-Hochberg procedure and the explanation of why neighboring EEG channels are correlated.

---

### Exercise 26.5: Epilepsy Context — Choosing the Right Test for Interictal Data

**Task:** You are analyzing SEEG recordings from a patient with drug-resistant temporal lobe epilepsy. You have 45 interictal epochs (30 seconds each) captured during slow-wave sleep, and 45 epochs from the same patient during wakefulness. For each epoch you have computed: (a) the mean amplitude of contacts in the left hippocampus, and (b) the broadband power (50–150 Hz, rectified) in the same contacts. You want to test whether these measures differ between sleep and wakefulness.

Address each of the following questions. Write 2–4 sentences per question.

**Question A:** For measure (a) — mean signed amplitude — would you use a parametric t-test or a nonparametric permutation test? What normality assessment would you perform first, and what would the result need to show to justify using the t-test?

_Your answer:_
> ___

**Question B:** For measure (b) — broadband power — would you use a parametric t-test or a nonparametric permutation test? Why does the rectification step change the answer compared to Question A?

_Your answer:_
> ___

**Question C:** After running the appropriate test for measure (b) and finding a significant difference, a colleague says "we should use Bonferroni correction because we want to be conservative and avoid false positives in patient data." Do you agree? What is the specific cost of using Bonferroni instead of FDR when the effect you are looking for is spatially focal (as epileptic activity tends to be)?

_Your answer:_
> ___

**Question D:** You want to test not just the hippocampus but also the parahippocampal gyrus, the amygdala, and the anterior temporal cortex — 4 ROIs total. Should you define these scouts before or after looking at the SEEG data? If you defined them after looking at the raw data and selecting the most "interesting-looking" channels, why would your statistical result be invalid even if the p-values are below 0.05?

_Your answer:_
> ___

**Model answers:**

A: Perform a Shapiro-Wilk test and create a Q-Q plot on the 45 single-epoch mean amplitude values. If Shapiro-Wilk p > 0.05 and the Q-Q plot is approximately linear, the parametric t-test is justified. If normality is rejected, use the permutation test. Signed amplitude values from cortical contacts often are approximately normal if outlier epochs have been removed.

B: Broadband power is computed by squaring or rectifying the signal, producing values that are always positive and follow a chi-squared-like distribution — not a Gaussian. The parametric t-test assumes Gaussian data; applying it to power produces p-values that are systematically too small (anti-conservative), inflating the apparent significance of any difference. The permutation test is required for power measures regardless of the Shapiro-Wilk result on the amplitude values.

C: Bonferroni assumes all tests are independent. SEEG contacts within and across adjacent regions are spatially correlated — the effective number of independent tests is far smaller than the number of contacts or time points. Bonferroni's overcorrection is especially harmful for focal epileptic activity: the true effect may involve only 3–5 contacts in a small region, and aggressive correction designed for independent tests will eliminate exactly these focal significant findings, the ones most relevant to localizing the epileptogenic zone. FDR controls the expected proportion of false positives without assuming independence and is the better choice.

D: Scouts must be defined a priori, before examining the data, from anatomical atlases or the electroclinical hypothesis (seizure semiology, scalp EEG, MRI). Defining scouts after visually selecting "interesting" channels constitutes circular analysis ("double dipping"): you used the data to identify the region, then used the same data to confirm significance in that region. The resulting p-values are not valid measures of evidence because the hypothesis was formed from the same data being tested.

---

## Reflection Questions

Answer each in 2–5 sentences. These questions require genuine conceptual understanding — they cannot be answered by recalling steps.

1. A neuroscience student argues: "I always run a t-test first, and only switch to a permutation test if the t-test is not significant. That way I maximize my chances of detecting the effect." Identify two statistical errors in this reasoning, and explain what the correct procedure is.

2. You have source maps from 12 patients comparing ictal and interictal activity. You want to identify which cortical regions differ. Would you correct for multiple comparisons across all cortical vertices simultaneously, or test pre-defined scouts based on each patient's clinical hypothesis? Describe the trade-offs between these two approaches in the context of a small epilepsy cohort where you have strong prior expectations from seizure semiology.

3. Cluster-based correction tells you that a significant cluster exists in a spatiotemporal region but cannot tell you exactly which channel at which time point drives the effect. In what research context would this limitation be acceptable, and in what context would it be a serious problem? Give a concrete example of each.

4. Tutorial 27 — Workflows — is next. Based on what you have done in this lab, what specific decisions made in Tutorial 26 (which test, which correction, how many permutations, which scouts) would you most want to encode into a reusable pipeline, and why would reproducibility matter for epilepsy surgical outcome research?

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why each step is necessary, not just what it does: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch: ___/5
- [ ] I understand how this analysis fits into epilepsy research: ___/5
- [ ] I know what can go wrong and how to detect it: ___/5

**If any rating is below 3, review:**

- The learning companion guide: `docs/labs/learning-companion/tutorial-26-statistics-guide.md`
- The technical companion: `docs/summaries/tutorial-26-statistics-companion.md` [CONTENT GAP: companion may not yet exist — check docs/summaries/]
- Specifically the sections: "Assess Data Distribution" (for normality and test selection), "Multiple Comparisons Correction" (for Bonferroni vs. FDR), and "Source-Level Statistics" (for the rectified vs. non-rectified decision rule)

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| Normality assessment figures | MATLAB figure window / saved as `lab-26-exercise-1-{initials}.png` | Q-Q plots and histograms justifying your test selection for sensor and source data |
| Parametric t-test result file | Brainstorm database, under your subject's statistics folder | Sensor-by-time tmap and pmap for deviant vs. standard, with FDR correction applied |
| Nonparametric permutation result file | Brainstorm database, under your subject's statistics folder | Permutation-based tmap and pmap for the same contrast, used for validation and for rectified source data |
| Source-level permutation result | Brainstorm database, source statistics folder | Cortical surface p-value map for the rectified source contrast |
| Parameter exploration table | Your lab notes or a separate text file | Comparison of correction methods and permutation counts for reference in Tutorial 27 |
| Screenshots | `lab-26-exercise-1-{initials}.png`, `lab-26-exercise-2-{initials}.png`, `lab-26-exercise-3-{initials}.png` | Visual record of key results at each exercise stage |

These outputs will be used in **Tutorial 27 — Workflows** as inputs for building a reusable, reproducible statistics pipeline. The specific decisions you made here (test type per data type, correction method, permutation count) will be encoded as a workflow that can be applied consistently across subjects or datasets.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 26 — Statistics](https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics)_
