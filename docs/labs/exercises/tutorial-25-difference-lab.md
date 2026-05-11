# Lab Notebook: Tutorial 25 — Difference

> **Estimated time:** 75–105 minutes
> **Difficulty:** Intermediate
> **Dataset required:** Sample MEG/EEG auditory oddball dataset (deviant and standard conditions)
> **Download:** Use the dataset from Tutorial 1: `sample_introduction.zip` — the same dataset used in Tutorials 15–24
> **Medical disclaimer:** This lab is for research and education only. No output constitutes medical advice. Do not use any result for clinical decision-making.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Choose the correct difference measure (A-B, |A|-|B|, Norm(X-Y), or Norm(X)-Norm(Y)) for each type of neuroimaging data and state the reason for that choice in one sentence.
2. Execute a three-stage Process2 pipeline in Brainstorm that computes a source-level difference, applies a band-pass filter, and produces a Z-scored output map.
3. Identify a specific time point where A-B and |A|-|B| produce opposite results, and explain why using the concept of signal zero-crossings.
4. Compute a difference of means from unequal single-trial file lists using uniform file sampling, and verify the trial counts before and after sampling.
5. Compute a time-frequency power difference and explain why the sign ambiguity problem that affects time-domain sources does not apply to power values.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on the Brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists (or create a new one named `TutorialIntroduction`)
- [ ] Dataset is downloaded and accessible: `sample_introduction.zip`
- [ ] Tutorial 15 outputs exist: single-trial epoch files for the deviant and standard conditions
- [ ] Tutorial 16 outputs exist: condition averages for deviant and standard in the Brainstorm database
- [ ] Tutorial 22 outputs exist: constrained source maps for deviant and standard condition averages
- [ ] Tutorial 24 outputs exist: time-frequency decomposition maps for at least one condition
- [ ] You have read Step 1 of the learning companion guide before opening any pipeline

---

## Pre-Lab Decision Record

Before running any pipeline, complete this table. Do not proceed to Exercise 25.1 until all cells are filled in.

| Data type | Measure you will use | Reason in one sentence |
|---|---|---|
| MEG sensor recordings | | |
| Constrained source maps (polarity question) | | |
| Constrained source maps (magnitude question) | | |
| Unconstrained source maps (orientation-sensitive) | | |
| Unconstrained source maps (signed magnitude) | | |
| Time-frequency power maps | | |

**Model answers** are at the end of this lab. Do not look ahead — complete the table from memory or from the learning companion guide.

---

## Exercises

### Exercise 25.1: Sensor-Level Difference — A-B vs. |A|-|B|

**Task:** Compute both A-B and |A|-|B| on the deviant and standard MEG sensor averages using the Process2 tab. Display both results and identify the latency where they diverge most.

**Steps:**
1. In the Brainstorm Process2 tab, drag the deviant condition average file into the **FilesA** list and the standard condition average file into the **FilesB** list.
2. Open the pipeline editor (`Run > Open pipeline`).
3. Add the process `Difference > Difference A-B`.
4. Confirm the **Use absolute values** checkbox is **unchecked**. Run the pipeline. This produces the A-B result. Note the output file name in your lab notebook.
5. Add the same process again but this time **check** the **Use absolute values** checkbox. Run the pipeline. This produces the |A|-|B| result. Note the output file name.
6. Right-click each result file and select **Display**. Place the two waveform windows side by side.
7. In both displays, navigate to the time cursor at **175 ms** post-stimulus using the time slider.
8. Read off the amplitude value at 175 ms for each result from the channel that shows the largest response over left temporal sensors. Record both values below.

_A-B amplitude at 175 ms (left temporal sensor):_ _______________

_|A|-|B| amplitude at 175 ms (same sensor):_ _______________

**Expected output:**
The A-B result contains a new `.mat` file in the Brainstorm database with "Diff" in its label. When displayed, the A-B waveform shows a clear peak over left temporal sensors at approximately 175 ms (the MMN component). The |A|-|B| waveform at that same latency shows a value near zero — the amplitude will be substantially smaller than the A-B peak, ideally within a few femtotesla of zero for MEG data. The two files should have different names that distinguish them (e.g., one labeled with "abs" or similar). If both waveforms show a peak at 175 ms, verify that the **Use absolute values** checkbox was toggled between runs.

**Screenshot checkpoint:** Display both waveform windows simultaneously. Capture a screenshot showing both windows with the time cursor at 175 ms. Save as `lab-25-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Both A-B and |A|-|B| show the same waveform shape and amplitude | The **Use absolute values** checkbox was in the same state for both runs | Use `File > Reload last pipeline`, toggle the checkbox explicitly, re-run, and verify the output file names differ |
| The A-B waveform shows a downward deflection at 175 ms instead of an upward peak | FilesA and FilesB are swapped — deviant is in FilesB and standard is in FilesA | Remove all files from both lists, re-drag deviant to FilesA and standard to FilesB, and re-run |
| No new file appears in the database after running | The pipeline editor was closed without running, or the run button was not clicked | Re-open the pipeline editor with `Run > Open pipeline`, confirm the process is listed, and click Run |
| The waveform display is flat (near-zero everywhere) | The result file may be empty or the display colormap is scaled incorrectly | Right-click the result, select `Display`, then right-click the colormap and select `Reset colormap` |

---

### Exercise 25.2: Constrained Source Difference — Three-Stage Pipeline

**Task:** Build and run a three-stage Process2 pipeline on constrained source maps: (1) |A|-|B| difference, (2) 40 Hz low-pass filter, (3) Z-score normalization with a pre-stimulus baseline of [-100, -1.7] ms. Then re-run the identical pipeline with one change — A-B instead of |A|-|B| — and compare the two outputs on the cortical surface at 125 ms.

**Steps:**
1. In the Process2 tab, clear both file lists. Drag the deviant constrained source map (from Tutorial 22) into **FilesA** and the standard constrained source map into **FilesB**.
2. Open the pipeline editor and add three processes in this exact order:
   - `Difference > Difference A-B` — check **Use absolute values** (|A|-|B|)
   - `Pre-process > Band-pass filter` — set the high-cutoff (low-pass) to **40 Hz**, leave the low-cutoff at 0 Hz
   - `Standardize > Baseline normalization` — select **Z-score**, set baseline to **[-100, -1.7] ms**
3. Run the pipeline. Record the output file name: _______________
4. Right-click the result and select **Display on cortex**. Navigate to **125 ms** using the time slider.
5. Right-click the colormap and select `Colormap: Stat2 > Uncheck Absolute values` so that negative Z-scores (blue) are also visible.
6. Observe the spatial pattern. Note which hemisphere shows the strongest positive (red) Z-score cluster.
7. Use `File > Reload last pipeline`. In the Difference process, **uncheck Use absolute values** (A-B). Leave all other settings identical. Run the pipeline. Record the output file name: _______________
8. Display both results on the cortex simultaneously. Navigate to **125 ms**. Compare the spatial patterns.

_At 125 ms, which hemisphere shows the strongest response in the |A|-|B| map?_ _______________

_Does the A-B map show a different spatial pattern or a more extended one at 125 ms?_ _______________

**Expected output:**
Two new `.mat` result files appear in the database. When displayed on the cortex at 125 ms, the |A|-|B| Z-scored map shows a positive (red) cluster in left temporal cortex corresponding to the MMN generator, with values expressed in standard deviations from the pre-stimulus baseline. The A-B Z-scored map shows a similar or spatially more extended cluster at 125 ms, and additionally shows non-zero values at 175 ms where the |A|-|B| map is near zero — demonstrating the zero-crossing effect. During the baseline period (before 0 ms), both maps should display values scattered near 0 standard deviations, not systematically positive or negative.

**Screenshot checkpoint:** Take a screenshot of the cortical surface display at 125 ms with both maps visible (side by side if possible, or the A-B map alone if only one window fits). Save as `lab-25-exercise-2-cortex-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The baseline period shows strongly positive Z-scores (values well above 0) | The source maps were stored as absolute values (rectified) before normalization — this inflates Z-scores | Check the source map properties by right-clicking and selecting `File > Properties`. If the data is rectified, return to Tutorial 22 and recompute non-rectified source maps |
| The Z-scored map shows identical values everywhere (uniform color) | The baseline window was set incorrectly or the baseline is outside the epoch time range | Verify the epoch time range. The baseline [-100, -1.7] ms must fall within your epoch. If your epoch starts at 0 ms, change the baseline to a later window or use a separate noise recording |
| The cortex display appears blank after Display on cortex | The result file lacks cortical surface information, or the wrong result type was selected | Confirm you are displaying a source result (results_.mat), not a recording file. Right-click the result file and verify its type in the tooltip |
| The band-pass filter produces edge ringing visible as oscillations at the start and end of the epoch | Epoch duration is shorter than approximately 500 ms — too short for a 40 Hz filter | Note this as a limitation in your lab notebook. Either raise the low-pass cutoff to 80 Hz or document that filter edge effects may contaminate the first and last 50–100 ms of the result |

---

### Exercise 25.3: Parameter Exploration — Baseline Window Effect on Z-Score

**Task:** Change the Z-score baseline window from `[-100, -1.7] ms` (the default) to `[-50, -1.7] ms` (half as long). Re-run only the normalization stage. Observe and explain the effect on the Z-score values.

**Instructions:**
1. From the pipeline in Exercise 25.2, use `File > Reload last pipeline`.
2. Remove the Difference and Band-pass filter stages from the pipeline, leaving only the `Standardize > Baseline normalization` stage.
3. In FilesA, place the |A|-|B| difference result from Exercise 25.2 (the unfiltered or filtered version — pick one and note which).
4. Run with the original baseline: **[-100, -1.7] ms**. Record the peak Z-score at 125 ms in left temporal cortex: _______________
5. Change the baseline to **[-50, -1.7] ms** (half the duration). Run again. Record the peak Z-score at 125 ms in left temporal cortex: _______________
6. Compare the two peak values.

**Question to answer:** Why does shortening the baseline window change the Z-score values, and in which direction does the change go — higher or lower Z-scores? Write your answer in 2-3 sentences in the space below.

_Your answer:_
> ___

**Expected observation:** Shortening the baseline window from 100 ms to 50 ms reduces the number of time samples used to estimate the baseline mean and standard deviation. With fewer samples, the baseline standard deviation estimate is less stable (higher variance). In most cases this produces slightly higher Z-score peaks because a noisier standard deviation estimate tends to be smaller (underestimated), dividing by a smaller denominator inflates the Z-score. The magnitude of this effect depends on the signal-to-noise ratio of your baseline.

**Explanation hint:** If the direction of the effect was not what you expected, re-read the "Source Normalization Rules" section in `docs/labs/learning-companion/tutorial-25-difference-guide.md` (Step 5) and focus on what happens to the denominator of the Z-score formula when fewer samples are used.

---

### Exercise 25.4: Difference of Means from Individual Trials

**Task:** Compute the difference of means across all individual deviant trials (~80) and all individual standard trials (~400) in the Process2 tab, using the uniform file sampling option to equalize the two lists. Verify the trial counts before and after sampling.

**Steps:**
1. In the Process2 tab, clear both file lists.
2. Select all deviant single-trial epoch files and drag them into **FilesA**. Count the files: _______________
3. Select all standard single-trial epoch files and drag them into **FilesB**. Count the files: _______________
4. Navigate to `File > Uniform number of files`. Accept the default (match smaller list size). After sampling, count the files in FilesB again: _______________
5. Confirm FilesA count equals the new FilesB count. If they match, proceed.
6. Open the pipeline editor and add `Test > Difference of means`.
   - Set **Average method** to **Arithmetic average**.
7. Run the pipeline.
8. Display the result in the standard recording viewer (right-click the output file, select Display).
9. Identify the latency of the largest peak in the waveform. Record it: _______________
10. Compare the waveform shape to the A-B result from Exercise 25.1. Are the early components (P50, P100) reduced relative to the later MMN component? Record your observation: _______________

**Expected output:**
A new averaged difference file appears in the database. Before uniform sampling, FilesA has approximately 80 files and FilesB has approximately 400 files. After `File > Uniform number of files`, FilesB is reduced to match FilesA (approximately 80 files each). The resulting waveform, when displayed, shows attenuated P50 and P100 components (which are common to both conditions and cancel during subtraction) and an emphasized MMN component at approximately 125–175 ms. The overall waveform shape should be similar to the A-B difference of averages from Exercise 25.1, confirming that both approaches converge on the same result.

**Screenshot checkpoint:** Display the difference-of-means waveform and take a screenshot. Save as `lab-25-exercise-4-diffmeans-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| FilesB still has ~400 files after `File > Uniform number of files` | The menu action was not applied or was applied to the wrong list | Repeat: with the Process2 tab active, go to `File > Uniform number of files`. Confirm the dialog appears and the smaller list size is shown. Click OK and recount |
| The difference-of-means waveform looks nothing like the A-B result from Exercise 25.1 | Individual trial files from two recording runs are being mixed, introducing between-run non-stationarities | This is documented as an approximation in the tutorial. Note it as a limitation. Verify you are using trial files from the same session if possible |
| The pipeline produces an error about mismatched channel counts | Some single-trial epoch files have different bad-channel configurations | Remove trial files with non-standard channel sets from the file lists. Alternatively, re-run bad channel marking (Tutorial 11) to ensure consistency |
| The result file shows only noise with no visible ERP components | The uniform sampling step included too few trials to average cleanly | Check that the sampling did not reduce the list to fewer than 30 files per condition. Fewer trials produce noisier averages |

---

### Exercise 25.5: Time-Frequency Power Difference and Epilepsy Context

**Task — Part A (TF power difference):** Compute the time-frequency power difference between the deviant and standard conditions using the TF maps from Tutorial 24. Confirm that the resulting map contains only interpretable real values and that the baseline period averages near zero.

**Steps (Part A):**
1. In the Process2 tab, place the deviant condition TF power map in **FilesA** and the standard TF power map in **FilesB**.
2. Add the process `Difference > Difference A-B`. Confirm **Use absolute values** is **unchecked**.
3. Run the pipeline.
4. Right-click the result and select the TF display option.
5. Inspect the pre-stimulus period (before 0 ms). Record the approximate average value in that region: _______________
6. Identify the time-frequency region (time window in ms, frequency band in Hz) showing the strongest positive difference: _______________

**Expected output (Part A):**
A time-frequency image appears showing the power difference between conditions across time and frequency. Positive values (red) indicate time-frequency points where the deviant condition has greater oscillatory power. The pre-stimulus baseline period should display values near zero (no systematic power difference before the stimulus). The result file must contain only real-valued finite numbers — if you see complex values or NaN entries in the data properties, you have operated on complex analytic signals rather than power values.

**Task — Part B (Epilepsy context):** Imagine you are analyzing interictal SEEG data from a patient with drug-resistant temporal lobe epilepsy. You have two epochs: one recorded during an interictal spike (condition A) and one recorded during a spike-free baseline period (condition B). You want to identify which cortical locations show greater high-frequency oscillatory activity during the spike.

**Question:** Which analysis approach from this tutorial would you apply — sensor-level A-B, constrained source |A|-|B|, unconstrained source Norm(X-Y), or TF power difference — and which specific parameters from this tutorial would you modify for SEEG data? Write your answer in 3-5 sentences.

_Your answer:_
> ___

**Model answer:** For SEEG data with interictal spikes, a TF power difference (Power(TF(spike)) - Power(TF(baseline))) in the high-frequency band (80–500 Hz) is the most appropriate starting point because TF power is always non-negative, eliminating the sign ambiguity problem, and high-frequency oscillations (HFOs) in the 80–500 Hz range are among the most studied interictal biomarkers of the seizure onset zone. The baseline window for Z-score normalization (default [-100, -1.7] ms) would need to be verified as artifact-free in each epoch, because interictal spikes in deep temporal structures can contaminate the pre-spike period with propagated activity up to 200 ms before the visible spike. For source localization with SEEG electrodes, unconstrained source models (Norm(X-Y)) are preferred over constrained models because the cortical normal direction is unreliable at dysplastic cortex — which is common in temporal lobe epilepsy — and at deep limbic structures that SEEG uniquely samples. This is for research purposes only and does not constitute a clinical tool.

**Screenshot checkpoint:** Take a screenshot of the TF power difference map. Save as `lab-25-exercise-5-tfdiff-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The TF difference map contains complex-valued or NaN entries | You are differencing complex analytic signals rather than power values | Return to Tutorial 24 and verify that the TF files stored are power maps (magnitude squared), not complex amplitude maps. The TF file properties should list the measure as "Power" |
| The TF difference map shows non-zero values throughout the entire baseline period | The ERS/ERD normalization from Tutorial 24 used a different baseline window than the current analysis | Recheck the Tutorial 24 normalization baseline. Both conditions must use the same baseline window for their difference to be interpretable. Re-run Tutorial 24 normalization with identical parameters for both conditions |

---

## Reflection Questions

Answer each in 2-5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. At signal zero-crossings, A-B produces a non-zero result while |A|-|B| produces zero. How is this relevant to the MMN auditory oddball example, and why does it matter that this zero occurs precisely when the two conditions are maximally separated in amplitude?

2. A colleague argues that taking absolute values of MEG sensor data before computing the difference is fine because "negative values are just a convention anyway." Construct a specific counter-argument grounded in one of the three distinct failure modes described in Step 1 of the learning companion guide (spectral harmonics, destroyed polarity, or zero-crossing cancellation).

3. In epilepsy source imaging, lateralization of the seizure onset zone is clinically critical. How could incorrectly applying the constrained source sign rule — specifically, interpreting the sign of an A-B source map as indicating which condition is stronger — lead to a lateralization error in a research context? What assumption would be violated?

4. The Z-score normalization rule states that you must normalize non-rectified signals. If a researcher accidentally saves their source maps as absolute values (rectified) before running Z-score normalization, the resulting Z-score map will have a biased baseline. In which direction is the bias — higher or lower Z-scores — and why does the bias scale with source amplitude (making superficial sources more affected than deep sources)?

5. What information produced by Tutorial 25 do you now need to carry into Tutorial 26 — Statistics? Specifically, which output files from this lab are the primary inputs for the permutation tests introduced in Tutorial 26, and why is it those files rather than the intermediate outputs?

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what A-B, |A|-|B|, Norm(X-Y), and Norm(X)-Norm(Y) each measure and when to use each: ___/5
- [ ] I understand why absolute value must never be applied to MEG/EEG sensor data before differencing: ___/5
- [ ] I can build a three-stage Process2 pipeline in Brainstorm from memory (difference → filter → Z-score): ___/5
- [ ] I can explain why the Z-score baseline must not be computed from rectified data: ___/5
- [ ] I understand why TF power differences do not suffer from sign ambiguity: ___/5
- [ ] I could reproduce this analysis on a new epilepsy dataset (e.g., ictal vs. interictal SEEG): ___/5
- [ ] I know at least two things that can go wrong and how to detect each: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-25-difference-guide.md`
- The technical companion: `docs/summaries/tutorial-25-difference-companion.md`
- Specifically the sections: "Step 1: Understand the Sign of Signals" (for sign/measure choice) and "Step 5: Source Normalization Rules" (for Z-score ordering)

---

## Pre-Lab Decision Record — Model Answers

| Data type | Measure | Reason |
|---|---|---|
| MEG sensor recordings | A-B | The sign of sensor recordings reflects the physical direction of the electromagnetic field and must be preserved |
| Constrained source maps (polarity question) | A-B | Detects waveform differences including zero-crossing effects with maximum sensitivity |
| Constrained source maps (magnitude question) | \|A\|-\|B\| | Indicates which condition has greater amplitude at each location regardless of polarity |
| Unconstrained source maps (orientation-sensitive) | Norm(X-Y) | Captures changes in both amplitude and dipole orientation direction |
| Unconstrained source maps (signed magnitude) | Norm(X)-Norm(Y) | Produces a signed result indicating which condition has greater amplitude; insensitive to pure orientation rotation |
| Time-frequency power maps | A-B (power is already non-negative) | Power values are always non-negative so sign ambiguity does not apply; any difference is directly interpretable |

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location in Brainstorm | What it represents |
|---|---|---|
| A-B sensor difference file | Database, under the condition averages folder | Sample-by-sample subtraction of the standard average from the deviant average at the MEG sensor level |
| \|A\|-\|B\| sensor difference file | Database, under the condition averages folder | Difference of absolute values at the sensor level; near-zero at signal zero-crossings |
| \|A\|-\|B\| source difference (Z-scored, 40 Hz) | Database, under the source results folder | Three-stage pipeline output: absolute difference, band-pass filtered, Z-score normalized relative to [-100, -1.7] ms |
| A-B source difference (Z-scored, 40 Hz) | Database, under the source results folder | Identical pipeline but relative difference; shows greater spatial and temporal contrast than |A|-|B| |
| Difference of means (individual trials) | Database, under the condition averages folder | Mean(deviant trials) - Mean(standard trials) computed from equalized single-trial file lists |
| TF power difference map | Database, under the time-frequency folder | Power(TF(deviant)) - Power(TF(standard)); positive values indicate greater deviant oscillatory power |
| `lab-25-exercise-1-{initials}.png` | Your local screenshots folder | Sensor waveforms at 175 ms showing A-B peak and |A|-|B| near-zero |
| `lab-25-exercise-2-cortex-{initials}.png` | Your local screenshots folder | Cortical surface display at 125 ms showing Z-scored source difference |
| `lab-25-exercise-4-diffmeans-{initials}.png` | Your local screenshots folder | Difference-of-means waveform from equalized single-trial lists |
| `lab-25-exercise-5-tfdiff-{initials}.png` | Your local screenshots folder | TF power difference map between deviant and standard conditions |

These outputs will be used in **Tutorial 26 — Statistics** as inputs for parametric and non-parametric statistical tests. Specifically, the Z-scored A-B and |A|-|B| source difference files from Exercise 25.2 are the primary inputs: Tutorial 26 applies permutation testing to determine which spatial clusters and time points in those maps exceed chance-level variation, converting the exploratory difference maps produced here into statistically thresholded findings.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 25 — Difference](https://neuroimage.usc.edu/brainstorm/Tutorials/Difference)_
