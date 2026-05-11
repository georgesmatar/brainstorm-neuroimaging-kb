# Tutorial 25: Difference — Practical Guide

> **Difficulty level:** Intermediate
> **Estimated time:** 60–90 minutes
> **Prerequisites:** Tutorial 22 (Source Estimation), Tutorial 23 (Scouts), Tutorial 24 (Time-Frequency), Tutorial 16 (Averaging), Tutorial 15 (Epoching), understanding of constrained vs. unconstrained source models, understanding of Z-score normalization
> **Source:** [Brainstorm Tutorial 25 — Difference](https://neuroimage.usc.edu/brainstorm/Tutorials/Difference)
> **Medical note:** This guide is for research and education only. Not medical advice.

---

## What You Will Accomplish

By completing this tutorial you will know how to compute meaningful numerical differences between two experimental conditions at four distinct levels of analysis: MEG/EEG sensor recordings, constrained source maps, unconstrained source maps, and time-frequency power maps. You will produce difference maps using Brainstorm's Process2 two-condition pipeline, apply band-pass filtering and Z-score normalization to those maps, and understand exactly why each choice of difference measure produces different results. You will also compute a difference of means directly across all individual trials from two unequal-sized file lists.

## Why This Matters

Every research question in epilepsy neuroscience — identifying seizure onset zones, characterizing drug effects, comparing responders and non-responders — reduces to the same fundamental operation: where and when does brain activity differ between two states? Computing that difference incorrectly, by applying an absolute value at the wrong stage or choosing the wrong measure for the source model type, can make real condition differences invisible or produce misleading maps. The techniques in this tutorial are the upstream quality gate for all condition-comparison and connectivity analyses that follow. Without understanding the sign rules taught here, source maps and connectivity contrasts downstream will be silently wrong.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 15 — Epoching (single-trial epochs for each condition must exist)
- [ ] Tutorial 16 — Averaging (condition averages must exist in the database)
- [ ] Tutorial 22 — Source Estimation (source maps for condition averages must exist)
- [ ] Tutorial 23 — Scouts (region-of-interest scouts defined for verification)
- [ ] Tutorial 24 — Time-Frequency (TF decomposition maps must exist for at least one condition)

**Key Terms** _(defined here so you do not need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Constrained sources | A source model in which each cortical vertex has exactly one allowed dipole direction, fixed perpendicular to the cortical surface. Produces one signed number per vertex per time point. |
| Unconstrained sources | A source model in which each grid point has three independent dipole components (x, y, z). Produces three numbers per location per time point; must be collapsed to a scalar before comparison. |
| Rectified signal | A signal transformed by taking its absolute value or vector norm. The result is always non-negative and loses phase and frequency information. |
| MMN (Mismatch Negativity) | An auditory ERP component peaking around 125 ms that reflects automatic detection of an unexpected (deviant) sound. Used as the example condition contrast throughout this tutorial. |
| A-B difference | Simple subtraction of condition B from condition A, sample by sample. Correct amplitude measure; preserves signal polarity. |
| \|A\|-\|B\| difference | Subtraction of the absolute value of B from the absolute value of A. Produces a meaningful sign (indicates which condition has larger magnitude) but is insensitive to polarity differences and equals zero at signal zero-crossings. |
| Norm(X-Y) | For unconstrained sources: the Euclidean distance between the two three-component source vectors. Always non-negative. Sensitive to changes in both magnitude and dipole orientation. |
| Norm(X)-Norm(Y) | For unconstrained sources: the arithmetic difference between the magnitudes of each condition's source vector. Signed (positive when condition X is larger). Insensitive to pure orientation rotation. |
| Z-score normalization | Expressing signal amplitude at each vertex as the number of standard deviations above or below the pre-stimulus baseline mean. Enables cross-subject comparison and removes depth-dependent amplitude bias. |
| Process2 tab | The Brainstorm interface panel that accepts two separate file lists — FilesA and FilesB — for two-condition processing. |
| ERS/ERD | Event-Related Synchronization / Desynchronization. A baseline normalization for time-frequency power expressed as percent change from baseline: positive values (ERS) indicate power increases; negative values (ERD) indicate power decreases. |
| dSPM | Dynamic Statistical Parametric Mapping. A normalized source estimation method that divides source amplitude by its baseline noise level, producing an F-statistic-like map. |
| sLORETA | Standardized Low-Resolution Electromagnetic Tomography. A normalized source estimation method that normalizes by the resolution matrix of the source estimate, producing maps with claimed zero localization error for a single test dipole. |

---

## Step-by-Step Instructions

---

### Step 1: Understand the Sign of Signals Before You Compute Any Difference

**What you are doing:** Deciding which signal representation — raw signed, absolute value, or vector norm — is appropriate for your data before touching any pipeline.

**Why:** This is an irreversible decision. Rectifying a signal (taking absolute value or norm) destroys phase and frequency information. A 10 Hz sinusoid after rectification produces energy at 0 Hz, 20 Hz, 40 Hz — harmonics, not the original oscillation. Any time-frequency analysis or connectivity measure computed on rectified data reflects those harmonics, not true neural oscillations. More critically, rectifying before subtraction causes the difference to be zero precisely when two conditions are most different — at the moment when one condition's signal crosses zero while the other is at its peak.

**Instructions:**

Apply the following decision tree before running any pipeline:

1. **Raw MEG/EEG sensor recordings** — always use A-B. Never apply absolute value. The sign of a sensor recording reflects the physical direction of the electromagnetic field, which is meaningful and must be preserved.

2. **Constrained source maps (one value per vertex)** — choose based on your question:
   - Use A-B when you want to detect any waveform difference, including polarity changes, with maximum sensitivity.
   - Use \|A\|-\|B\| when you want to ask which condition has greater amplitude at each location, regardless of polarity.

3. **Unconstrained source maps (three values per grid point)** — choose based on your question:
   - Use Norm(X-Y) when you want maximum sensitivity to any vectorial change, including dipole orientation rotation.
   - Use Norm(X)-Norm(Y) when you need a signed result indicating which condition has greater amplitude.

4. **Time-frequency power maps** — the sign problem disappears. Power is always non-negative (it is the squared magnitude of the signal). Any difference of power values is directly interpretable.

**What you should see:** There is no visual output from this conceptual step. The result is a confirmed analytical decision that you document before opening Brainstorm.

> **Common mistake:** Applying absolute value to EEG or MEG sensor data to "make amplitudes easier to compare." This is wrong for three distinct reasons: it destroys the polarity that distinguishes the two poles of a dipole source, it introduces spectral harmonics at multiples of the original frequency, and it produces a zero difference at exactly the moment when two conditions are maximally separated (when the signal crosses zero in one condition but has peaked in the other).

> **Verify your work:** Write down your decision before running the pipeline: which measure you will use and why. If you cannot state the reason, return to this step before proceeding.

---

### Step 2: Compute the MEG/EEG Sensor-Level Difference (A-B)

**What you are doing:** Subtracting the standard-condition average from the deviant-condition average at the sensor level.

**Why:** The sensor-level difference A-B gives you a rapid, reference-free spatial map of where on the scalp and at what latency the two conditions diverge — without any source modeling assumptions. This is the most direct and assumption-free condition contrast. At 175 ms in the auditory oddball example, the deviant and standard conditions produce near-equal absolute amplitudes but with opposite polarities, so A-B reveals a large MMN peak while \|A\|-\|B\| shows approximately zero.

**Instructions:**

1. In the Brainstorm Process2 tab, place the deviant average file in **FilesA** and the standard average file in **FilesB**.
2. Open the pipeline editor and navigate to `Difference > Difference A-B`.
   - Confirm the **Use absolute values** checkbox is **unchecked** (this computes A-B, not \|A\|-\|B\|).
3. Run the pipeline.
4. Open both the A-B result and the \|A\|-\|B\| result (if you ran both) side by side.
   - _In Brainstorm:_ Right-click the result file and select **Display**. Compare the two waveforms at 175 ms.

**What you should see:** A new averaged file titled with "Diff" or similar label appears in the Brainstorm database. At approximately 175 ms, the A-B waveform shows a clear peak over left temporal sensors (reflecting the MMN), while \|A\|-\|B\| shows near-zero amplitude at that same latency.

> **Common mistake:** Forgetting to verify which file is in FilesA and which is in FilesB. If the lists are swapped, the sign of the result is reversed — the MMN appears as a negative deflection where it should be positive. Always check the list assignment before running.

> **Verify your work:** Inspect the time series at 175 ms post-stimulus. A-B should show a clear deflection at temporal sensors; \|A\|-\|B\| at the same time point should show a value near zero. If the A-B map is flat at 175 ms and the \|A\|-\|B\| map shows a peak there, your file list assignment may be reversed or you may have accidentally applied absolute values.

---

### Step 3: Compute the Constrained Source-Level Difference

**What you are doing:** Computing either A-B or \|A\|-\|B\| on constrained cortical source maps, after choosing which measure is appropriate for your scientific question.

**Why:** Moving from sensor space to source space allows you to ask "where in the brain" rather than "where on the scalp." Constrained source maps have one signed value per vertex, but that sign reflects cortical folding geometry (specifically, the direction of the surface normal vector at that vertex), not the physiological strength of the response. Two vertices on opposite walls of a sulcus will have opposite signs for an identical neural process, simply because their surface normals point in opposite directions. This means A-B at source level correctly captures amplitude differences but its sign cannot be interpreted as "condition A is stronger here."

**Instructions:**

1. In the Process2 tab, place deviant source map files in **FilesA** and standard source map files in **FilesB**.
2. Navigate to `Difference > Difference A-B`.
3. For A-B (relative difference):
   - Confirm **Use absolute values** is **unchecked**.
   - Run the pipeline. Note the output file name.
4. For \|A\|-\|B\| (absolute difference):
   - Check **Use absolute values**.
   - Run the pipeline. Note the output file name.
5. Display both results on the cortical surface simultaneously.
   - _In Brainstorm:_ Right-click each result, select **Display on cortex**. Use the time slider to examine 125 ms and 175 ms.
6. At 175 ms, compare the two maps side by side.

**What you should see:** At 125 ms, the A-B map shows a spatial pattern reflecting MMN topography. At 175 ms, the A-B map shows a peak at left temporal cortex while the \|A\|-\|B\| map shows near-zero at that same location — confirming that the two conditions differ in polarity at this latency, not in magnitude.

> **Common mistake:** Interpreting the sign of the A-B constrained source map as indicating which condition is neurophysiologically stronger. A positive value in the A-B map at a given vertex means "the constrained source projection along the cortical normal is more positive in condition A than in condition B at this vertex." It does not mean condition A is more active in that region. The sign conflates anatomy with physiology. Adjacent gyral and sulcal vertices show opposite signs for the same underlying source due to opposite surface normals — this is called sulcal sign reversal and is a geometric artifact, not a physiological finding.

> **Verify your work:** Confirm that the A-B and \|A\|-\|B\| maps show different spatial and temporal patterns. If they appear identical, the absolute values checkbox may not have been toggled between runs. Use `File > Reload last pipeline` and verify the checkbox state explicitly.

---

### Step 4: Compute the Unconstrained Source-Level Difference

**What you are doing:** Selecting the appropriate vector-based difference measure for unconstrained source maps, where each grid point has three components (x, y, z).

**Why:** Unconstrained source models are used when the cortical normal direction cannot be reliably assumed — for example, at deep limbic structures (hippocampus, amygdala, insula) or at dysplastic cortex with abnormal folding. A single scalar difference requires collapsing the three components in a way that preserves the information relevant to your question. Norm(X-Y) and Norm(X)-Norm(Y) answer different questions: the first detects any vectorial change (including orientation rotation); the second produces a signed comparison of amplitudes only.

**Instructions:**

1. Confirm your source maps were computed with an unconstrained source model (three orientation components per grid point).
2. In the Process2 tab, place deviant unconstrained source maps in **FilesA** and standard source maps in **FilesB**.
3. For Norm(X-Y):
   - Navigate to `Difference > Difference A-B`.
   - Brainstorm applies Norm(X-Y) automatically for unconstrained sources when the norm option is selected.
   - Run the pipeline and note the output.
4. For Norm(X)-Norm(Y):
   - Navigate to `Difference > Difference A-B` with the signed norm option.
   - Run the pipeline and note the output.
5. Display both outputs on the source volume.
   - _Parameter:_ Norm(X-Y) produces maps where every value is >= 0. Norm(X)-Norm(Y) produces maps with positive and negative regions.

**What you should see:** Norm(X-Y) maps show only non-negative values everywhere — any region where conditions differ appears as a positive value. Norm(X)-Norm(Y) maps show positive regions where condition A has greater amplitude and negative regions where condition B has greater amplitude.

> **Common mistake:** Confusing Norm(X-Y) with Norm(X)-Norm(Y). These are mathematically distinct. Norm(X-Y) is always greater than or equal to the absolute value of Norm(X)-Norm(Y) by the triangle inequality. If a deep epileptogenic source shifts its dominant dipole orientation between ictal and interictal states (because different neural populations are recruited), Norm(X-Y) will detect this change but Norm(X)-Norm(Y) will not, because the amplitude may remain similar even as the orientation rotates.

> **Verify your work:** Inspect the minimum value of the Norm(X-Y) map — it must be zero or positive everywhere. If any negative values appear, the wrong difference type has been applied. Inspect the Norm(X)-Norm(Y) map and confirm it contains both positive and negative regions (unless one condition is uniformly larger everywhere, which would indicate a problem with file list assignment).

---

### Step 5: Understand Source Normalization Rules Before Applying Z-Score

**What you are doing:** Learning the strict ordering rule — normalization must be applied to non-rectified signals only — and choosing the correct normalization method.

**Why:** Normalization (Z-score, dSPM, sLORETA) brings source amplitudes from different subjects, sessions, or brain depths to a common scale, which is essential for group comparisons. But if the signal has been rectified (absolute value taken) before normalization, the normalization baseline is statistically corrupted. The absolute value of a zero-mean signal has a non-zero mean — it follows a half-normal distribution with mean equal to sigma times the square root of 2 divided by pi. Z-scoring a rectified signal therefore underestimates the true baseline and inflates Z-scores, creating false positives. This bias is largest at superficial cortical vertices, which already have the highest amplitude.

**Instructions:**

1. Confirm the source maps you are about to normalize are stored as signed values (not already rectified). In Brainstorm, the display may show absolute values as a display-only option — the stored data is still signed. Do not confuse display settings with data storage.
   - _In Brainstorm:_ Right-click the result file and check its properties. The "Absolute values" display setting does not change the stored data; processing operates on stored data regardless of display state.
2. Choose your normalization method:
   - **Z-score** — if you have a clean pre-stimulus baseline available. Expresses each vertex's activity in standard deviation units relative to its own baseline.
   - **dSPM** — if a reliable pre-stimulus baseline is not available, or if you want to use a separate noise recording as reference.
   - **sLORETA** — if you want smoother maps with reduced localization error for a single test dipole.
3. Verify that the baseline window you specify is free of epileptiform transients before running normalization (for epilepsy datasets). This verification step has no Brainstorm equivalent — it requires visual inspection of the raw data in the baseline window.
4. The valid computation orders are:
   - For constrained sources: Zscore(A) - Zscore(B) — ambiguous sign, but valid.
   - For unconstrained sources: norm(Zscore(A) - Zscore(B)) — valid.
   - **Invalid:** Zscore(abs(A)) — explicitly forbidden; inflates Z-scores.

**What you should see:** After normalization, the source map displays values in standard deviation units. The mean value during the baseline period should be near zero. If the baseline mean is substantially above zero, the data may have been rectified before normalization, or the baseline window contains artifact.

> **Common mistake:** Running Z-score normalization when Brainstorm is currently displaying the source map as "absolute values" and assuming the normalization will operate on the displayed (rectified) values. Brainstorm processes the stored signed data regardless of the display setting. The risk runs in the opposite direction: if you pre-processed the data and saved it as absolute values before this step, Z-score normalization of that stored rectified data will produce inflated Z-scores. Confirm the storage format, not the display state.

> **Verify your work:** After normalization, select the pre-stimulus baseline period in the time series display. The mean amplitude across the baseline should be near 0.0 standard deviations. If it is substantially positive, the stored data was likely rectified before normalization.

---

### Step 6: Run the Absolute Difference Pipeline (\|A\|-\|B\|) with Filtering and Z-Score

**What you are doing:** Executing a three-stage Process2 pipeline on non-normalized deviant and standard source maps: compute \|deviant\|-\|standard\|, apply a low-pass filter at 40 Hz, then Z-score normalize relative to the pre-stimulus baseline.

**Why:** This pipeline provides a first-pass visualization of condition effects before investing time in full statistical testing. If no spatial or temporal effect is visible in the resulting Z-scored map, the analysis design should be reconsidered before committing to computationally expensive permutation tests. The output answers the question: "At which cortical vertices does the deviant condition show greater absolute amplitude than the standard, measured in baseline standard deviations?"

**Instructions:**

1. In the Process2 tab:
   - Place deviant average source map files in **FilesA**.
   - Place standard average source map files in **FilesB**.
2. Open the pipeline editor and add the following processes in order:
   - **a.** `Difference > Difference A-B`
     - _Parameter:_ Set **Use absolute values** to **checked** — this computes \|A\|-\|B\|.
   - **b.** `Pre-process > Band-pass filter`
     - _Parameter:_ Set the low-pass cutoff to **40 Hz**.
     - _Note:_ The tutorial explicitly warns that short epoch segments are not ideal for filtering below 40 Hz. Edge artifacts from the filter can contaminate the result if epochs are shorter than approximately 500 ms.
   - **c.** `Standardize > Baseline normalization`
     - _Parameter:_ Set the method to **Z-score**.
     - _Parameter:_ Set the baseline window to **[-100, -1.7] ms** — this is the pre-stimulus period, ending just before time zero to avoid including the stimulus-locked response onset.
3. Run the pipeline.
4. Display the result on the cortical surface.
   - _In Brainstorm:_ Right-click the result and select **Display on cortex**.
   - _In Brainstorm:_ Right-click the colormap and select `Colormap: Stat2 > Uncheck Absolute values` to ensure negative Z-scores are also displayed.

**What you should see:** A new file appears in the database whose time series, when displayed on the cortex, shows positive (red) regions indicating vertices where the deviant condition exceeds the standard by more than the baseline standard deviation, and negative (blue) regions indicating the reverse. At approximately 125 ms, positive Z-score values should appear in left temporal cortex, reflecting the MMN.

> **Common mistake:** Applying the band-pass filter to very short epochs (shorter than 500 ms) and interpreting edge artifacts as genuine source effects. A filter at 40 Hz requires a filter length that is inversely proportional to the transition bandwidth. Short epochs produce ringing at the epoch boundaries (Gibbs artifact) that projects through the inverse operator onto specific cortical regions and can mimic real sources. If your epochs are short, raise the low-pass cutoff or omit the filter step entirely and note this as a limitation.

> **Verify your work:** The Z-scored output should display values centered near 0 during the baseline period. At 125 ms, a positive cluster should appear in left temporal cortex. If the entire map shows uniformly high or uniformly low values throughout the baseline, there is likely a problem with the baseline window definition or with rectification of the data before this pipeline.

---

### Step 7: Re-Run with Relative Difference (A-B) Using Reload Last Pipeline

**What you are doing:** Re-running the identical pipeline from Step 6, with one change: unchecking the **Use absolute values** checkbox to compute A-B instead of \|A\|-\|B\|.

**Why:** A-B shows higher contrast between conditions than \|A\|-\|B\| in cases where conditions differ in polarity. Specifically, A-B can detect a difference at signal zero-crossings — exactly where \|A\|-\|B\| shows zero. The two maps are complementary: \|A\|-\|B\| indicates which condition has greater amplitude; A-B indicates where the waveform shapes differ most, including polarity reversals. Running both with identical parameters (except the one checkbox) allows a direct comparison.

**Instructions:**

1. In Brainstorm, use `File > Reload last pipeline` to re-open the pipeline from Step 6 without rebuilding it.
2. In the Difference process, change one setting only:
   - _Parameter:_ Set **Use absolute values** to **unchecked** — this computes A-B.
3. Run the pipeline. A new result file is created.
4. Display the new A-B result alongside the \|A\|-\|B\| result from Step 6.
   - _In Brainstorm:_ Right-click the A-B colormap and select `Colormap > Uncheck Absolute values` to show both positive and negative Z-scores.
5. Navigate to the A1L scout time series.
   - Compare the peak latency in the A-B result to the location in the \|A\|-\|B\| result where that scout shows zero.

**What you should see:** The A-B Z-scored map shows more spatial and temporal contrast than the \|A\|-\|B\| map. The scout A1L time series in the A-B result should show a peak at a latency where the \|A\|-\|B\| result showed zero — demonstrating that the conditions differ in polarity at that moment.

> **Common mistake:** Generating the A-B color map and labeling red regions as "more active in condition A" and blue regions as "more active in condition B." This is the standard misinterpretation of signed source maps. The color reflects the sign of the cortical-normal projection difference, which depends on dipole orientation and cortical folding — not on which condition is physiologically stronger at that location. Never label A-B source maps with claims about activation direction without acknowledging this limitation explicitly.

> **Verify your work:** Identify a specific cortical location where the \|A\|-\|B\| map from Step 6 showed zero at 175 ms. Confirm that the A-B map from Step 7 shows a non-zero value at that same location and time. This cross-check demonstrates that A-B and \|A\|-\|B\| capture different aspects of the condition difference and are not redundant.

---

### Step 8: Compute Difference of Means Across All Individual Trials

**What you are doing:** Using Process2 to compute mean(all deviant trials) minus mean(all standard trials) simultaneously at sensor level, from all available single-trial epoch files rather than from pre-averaged files.

**Why:** Pre-averaged files (used in Steps 6 and 7) compress all trial variability into a single waveform. Operating directly on individual trials allows you to use all available data without pre-averaging and also allows Brainstorm to equalize the trial counts between two unequal-sized conditions — which matters enormously when one condition has far fewer trials than the other (approximately 80 deviant trials vs. approximately 400 standard trials in the tutorial dataset).

**Instructions:**

1. In the Process2 tab:
   - Place **all deviant single-trial epoch files (~80 files)** in **FilesA**.
   - Place **all standard single-trial epoch files (~400 files)** in **FilesB**.
2. To equalize trial counts:
   - Navigate to `File > Uniform number of files`.
   - _Parameter:_ Leave at the default — this randomly subsamples the larger list (FilesB, the standard trials) to match the size of the smaller list (FilesA, the deviant trials).
3. Add the difference process:
   - Navigate to `Test > Difference of means`.
   - _Parameter:_ Set **Average method** to **Arithmetic average**.
   - _Note:_ Weighted average is not necessary when averaging single trials; all trials receive equal weight.
4. Run the pipeline.
5. Display the result in the standard recording viewer.

**What you should see:** A new averaged difference file appears. Its waveform should show reduction of early components that are common to both conditions (P50, P100) and emphasis of components unique to the deviant condition (MMN at ~125 ms, P200, P300). The result should resemble the difference of pre-averaged files from earlier steps, confirming the two approaches converge.

> **Common mistake:** Combining files from two separate recording runs without acknowledging the between-run approximation. Any subject movement, electrode impedance change, or alertness shift between runs creates non-stationarities that can produce apparent condition differences with no neurophysiological basis. The tutorial explicitly identifies this as an approximation acceptable for exploratory analysis but not for formal statistical reporting. In epilepsy datasets, between-run non-stationarities are especially problematic because seizure probability and brain state change over the recording session.

> **Verify your work:** Confirm the number of files in each list before and after the uniform sampling step. After sampling, both lists should have the same count. If FilesA had 80 files and FilesB had 400, FilesB should be reduced to 80 before the average is computed. If the counts remain unequal, the uniform sampling step was skipped or failed.

---

### Step 9: Compute Time-Frequency Differences

**What you are doing:** Subtracting the time-frequency power map of the standard condition from that of the deviant condition, using either raw power maps or baseline-normalized (ERS/ERD or Z-score) power maps.

**Why:** Time-frequency (TF) power is always non-negative — it is the squared magnitude of the complex analytic signal. This property eliminates the sign ambiguity that complicates all of the previous steps. The difference Power(TF(deviant)) minus Power(TF(standard)) has an unambiguous interpretation: positive values indicate greater oscillatory power in the deviant condition at that time and frequency; negative values indicate the reverse. You do not need to choose between A-B and \|A\|-\|B\| because the sign problem does not apply to power.

**Instructions:**

1. In the Process2 tab:
   - Place deviant TF maps in **FilesA**.
   - Place standard TF maps in **FilesB**.
2. For raw (non-normalized) TF maps:
   - Navigate to `Difference > Difference A-B`.
   - _Parameter:_ **Use absolute values** should be **unchecked** — but the result is inherently non-negative because you are differencing power values, not amplitude values. Both conditions already have positive-only power.
   - Run the pipeline.
3. For baseline-normalized (ERS/ERD) TF maps:
   - First ensure the TF maps have been normalized by ERS/ERD or Z-score in Tutorial 24.
   - Compute the difference of the normalized maps identically to step 2.
   - _Note:_ Normalized TF difference values can be positive or negative. A positive value means condition A has a larger ERS (or larger Z-score) than condition B at that time-frequency point; a negative value means condition B has a larger ERS.
4. Display the result as a time-frequency image.
   - _In Brainstorm:_ Right-click the result and select the TF display option.

**What you should see:** For raw TF power differences, a time-frequency map where positive regions show time-frequency points where the deviant condition has greater oscillatory power. For ERS/ERD normalized differences, positive regions indicate greater event-related synchronization in the deviant condition and negative regions indicate greater desynchronization (or less synchronization).

> **Common mistake:** Applying time-domain subtraction logic (signed A-B without considering power) to the complex analytic signal rather than to the power values. Some TF analysis implementations expose the complex analytic signal rather than its squared magnitude. If you are working with complex-valued TF data, you must square the magnitude (compute power) before subtracting — differencing complex amplitudes directly produces a complex result that has no straightforward neurophysiological interpretation.

> **Verify your work:** Confirm the TF difference map contains interpretable values. For raw power maps, all values must be finite real numbers; if you see complex values or NaN entries, you have operated on complex analytic signals rather than power. For ERS/ERD normalized maps, the baseline period (pre-stimulus) should average near 0 percent change, confirming that the normalization baseline is clean.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:
- [ ] A sensor-level A-B difference file in the Brainstorm database
- [ ] A constrained source-level A-B difference file
- [ ] A constrained source-level \|A\|-\|B\| difference file
- [ ] An unconstrained source-level difference file (Norm(X-Y) and/or Norm(X)-Norm(Y))
- [ ] A Z-scored, band-pass filtered \|A\|-\|B\| source difference map (Step 6 output)
- [ ] A Z-scored, band-pass filtered A-B source difference map (Step 7 output)
- [ ] A difference-of-means file computed from all individual trials (Step 8 output)
- [ ] A time-frequency power difference map (Step 9 output)
- [ ] A written record of which difference measure you used at each level and why

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/Difference) and compare step by step. The most common global issue is the wrong state of the **Use absolute values** checkbox — this single toggle controls whether A-B or \|A\|-\|B\| is computed, and it is easy to run both steps with the same checkbox state. Verify each output file's name and properties to confirm which measure was applied.

---

## How This Connects to Epilepsy Research

The condition-difference pipelines in this tutorial are the computational foundation for epilepsy source imaging research. The auditory oddball example (deviant vs. standard, yielding the MMN) maps directly onto the most important epilepsy contrast: ictal versus interictal. The same Process2 scaffold is used to compute source-level differences between seizure epochs and baseline epochs, identify which cortical regions show greater ictal activity magnitude (\|A\|-\|B\| analog of ictal SPECT subtraction), characterize the timing of seizure propagation through the network (A-B latency analysis), and compare time-frequency power between seizure onset and rest (TF power differences in the gamma and high-frequency bands). The sign rules established in this tutorial are especially consequential in epilepsy because lateralization is clinically critical: a mislabeled polarity on a scalp EEG sensor-level difference map can make a left temporal seizure onset look right-sided or bilateral. For group-level studies — comparing drug-resistant epilepsy patients to controls, or comparing pre-surgical to post-surgical recordings — the Z-score normalization method introduced in Step 5 is mandatory to remove subject-level amplitude variability before any statistical comparison. Every technique taught in this tutorial has a direct epilepsy research application; none of these applications constitute clinical diagnostic tools, and all findings require validation by qualified epilepsy teams.

## What Comes Next

Tutorial 26 — **Statistics** builds on the difference maps you created here by applying formal statistical tests to determine which of the observed differences exceed chance. The A-B source difference files produced in Steps 6 and 7 are the primary inputs for the parametric and non-parametric tests introduced in Tutorial 26, which will establish which regions and latencies show statistically significant condition contrasts rather than exploratory visual differences.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 25 — Difference](https://neuroimage.usc.edu/brainstorm/Tutorials/Difference)_
