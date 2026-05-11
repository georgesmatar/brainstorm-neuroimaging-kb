# Lab Notebook: Tutorial 21 — Noise and Data Covariance Matrices

> **Estimated time:** 45-60 minutes
> **Difficulty:** Intermediate
> **Dataset required:** CTF MEG sample dataset (auditory evoked fields)
> **Download:** Use the dataset from Tutorial 1: sample_introduction.zip
> **Medical disclaimer:** Research and education only. Not medical advice. Results from this pipeline are not suitable as the sole basis for clinical decisions, including SEEG electrode placement, resection planning, or surgical candidacy determination.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Compute a noise covariance matrix from a clean baseline segment and confirm that the resulting `noisecov_*.mat` file has correct dimensions and a sufficient sample count.
2. Compute a data covariance matrix from an active signal window and verify that it is numerically distinct from the noise covariance matrix.
3. Explain why a contaminated baseline (e.g., one containing an interictal spike) silently degrades source localization accuracy without producing an error message.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Tutorial 20 (Head Model Computation) is complete: a forward model exists under your subject node
- [ ] Artifact rejection and bad channel marking from Tutorials 11-14 are complete
- [ ] The sample dataset is accessible: `sample_introduction.zip` extracted and imported
- [ ] The baseline segment you plan to use has been visually reviewed for epileptiform activity, muscle artifact, and eye movements

---

## Exercises

### Exercise 21.1: Compute the Noise Covariance Matrix

**Task:** Compute the noise covariance matrix from a clean baseline or empty-room recording segment, then inspect the resulting file to verify its dimensions, sample count, and diagonal structure.

**Steps:**
1. In the Brainstorm database panel, locate your subject node.
2. Right-click the subject node and navigate to `Noise covariance > Compute from recordings`.
3. In the computation dialog, select the recording segment representing your noise baseline. For the MEG sample dataset, select the pre-stimulus baseline window (the quiet period before auditory stimulus onset).
4. Set **Baseline correction** to `Block by block` if your noise segment consists of multiple discontinuous clean epochs; set to `Global` if it is a single continuous quiet window. For the MEG sample dataset, use `Global`.
5. Click OK to run the computation.
6. After computation completes, locate the new `noisecov_*.mat` file under your subject node in the database panel.
7. Double-click the file to open it in the Brainstorm viewer.
8. Note the matrix dimensions and the diagonal values shown in the viewer.

**Expected output:**
A new file named `noisecov_*.mat` appears under the subject node. When opened in the Brainstorm viewer, the covariance matrix is displayed as a color-coded square grid. The dimensions read [Nchannels x Nchannels] — for the MEG sample dataset with 275 MEG sensors, this is 275 x 275. The diagonal entries (per-channel noise variances) vary visibly across channels rather than being uniform. The metadata pane shows a sample count that is at or above the value N*(N+1)/2 — for 275 channels, the theoretical minimum is 37,950 samples (approximately 37.9 seconds at 1,000 Hz). If you used a shorter window, you will see a warning or a rank-deficient matrix indicator.

**Screenshot checkpoint:** Take a screenshot of the covariance matrix viewer showing the full [Nchannels x Nchannels] grid and the metadata panel with sample count. Save it as `lab-21-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| `noisecov_*.mat` does not appear in the database panel after computation | The computation dialog was closed before running, or the wrong menu path was used | Re-open via `Right-click subject node > Noise covariance > Compute from recordings`; verify the dialog appeared and you clicked OK, not Cancel |
| All diagonal values in the covariance matrix are identical (e.g., all 1.0) | The identity matrix fallback was applied, meaning "No noise modeling" was selected instead of "Compute from recordings" | Delete the current noise covariance file, return to Step 2, and select `Compute from recordings` explicitly |
| Warning message stating the matrix is rank-deficient | The baseline segment is too short: sample count is below N*(N+1)/2 | Select a longer clean baseline window; for a 275-channel MEG array, at least 38 seconds at 1,000 Hz is needed; if no longer clean window exists, apply regularization in Tutorial 22 |
| Computation dialog shows no available recordings to select | The dataset has not been imported into the subject node, or the baseline segment was not defined | Verify that the raw recording appears under the subject node; check that baseline events or time boundaries are defined in the data |

---

### Exercise 21.2: Compute the Data Covariance Matrix and Compare to Noise Covariance

**Task:** Compute the data covariance matrix from the active signal window (post-stimulus period for evoked MEG data), then quantitatively compare it to the noise covariance matrix to confirm they encode different information.

**Steps:**
1. Right-click the subject node and navigate to `Data covariance > Compute from recordings`.
2. Select the active signal window: for the MEG sample dataset, this is the post-stimulus period containing the auditory evoked response. Use the full epoch window from stimulus onset to the end of the epoch.
3. Verify that the selected window is at least 500 ms long (the minimum for evoked data covariance). For the MEG sample dataset, using concatenated epochs is preferable — select all clean auditory epochs to maximize the effective sample count.
4. Click OK to run the computation.
5. Locate the new `ndatacov_*.mat` file under the subject node.
6. Open the `ndatacov_*.mat` file in the Brainstorm viewer.
7. Open the `noisecov_*.mat` file in a second viewer panel.
8. Compare the two matrices visually: look at the magnitude of off-diagonal values and the range of diagonal values.

**Question to answer:** The noise covariance and data covariance are computed using the same mathematical formula (F * F' / Nsamples) but applied to different data windows. What does each matrix actually encode, and why would using the same window for both produce incorrect beamformer results? Write your answer in 2-3 sentences.

_Your answer:_
> ___

**Expected observation:** The `ndatacov_*.mat` matrix has the same dimensions as `noisecov_*.mat` but different numerical values. Specifically, the data covariance matrix will show stronger off-diagonal structure reflecting the spatial correlations of the auditory evoked field across MEG sensors — channels that are co-activated by the auditory response show correlated values. The noise covariance matrix will have a more diagonal-dominant structure reflecting sensor-level noise with weaker between-channel correlations. If the two matrices look identical in the viewer, you have accidentally selected the same time window for both computations.

**Screenshot checkpoint:** Take a side-by-side screenshot of both matrix viewers open simultaneously. Save it as `lab-21-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The data covariance matrix looks identical to the noise covariance matrix | The same time window was accidentally selected for both computations | Delete `ndatacov_*.mat`, return to Step 1, and explicitly select a different time window (post-stimulus, not pre-stimulus) |
| Warning that the data covariance window is too short | The selected epoch window is less than 500 ms, or too few clean epochs are available after artifact rejection | Concatenate all available clean auditory epochs to increase the effective sample count; alternatively, accept a shorter window and plan to apply extra regularization in Tutorial 22 |
| `Data covariance` option is greyed out in the subject context menu | The subject node is not correctly selected, or the database panel focus is on a different item | Click directly on the subject node name to ensure it is highlighted before right-clicking |
| Off-diagonal values in data covariance are near zero across all channel pairs | The active window selected does not contain meaningful correlated brain signal (e.g., a resting period was selected by mistake) | Verify that the selected window aligns with the auditory evoked response by first viewing the raw data and confirming the evoked field is visible in the selected interval |

---

### Exercise 21.3: Evaluate the Effect of Baseline Correction Mode

**Task:** Change the **Baseline correction** parameter from `Global` to `Block by block` when recomputing the noise covariance, then compare the diagonal structure of the two resulting matrices to observe how DC offset removal strategy affects the covariance estimate.

**Instructions:**
1. In the Brainstorm database panel, note the current `noisecov_*.mat` file (computed in Exercise 21.1 with `Global` baseline correction). Right-click it and select `Delete` to remove it.
2. Right-click the subject node and navigate to `Noise covariance > Compute from recordings`.
3. In the computation dialog, select the same noise baseline window used in Exercise 21.1.
4. This time, set **Baseline correction** to `Block by block`.
5. Click OK and allow the computation to finish.
6. Open the new `noisecov_*.mat` file in the viewer and compare its diagonal values to those you recorded from Exercise 21.1.

**Question to answer:** Why does the choice between `Global` and `Block by block` baseline correction matter for epilepsy recordings that consist of multiple discontinuous clean segments? Write your answer in 2-3 sentences.

_Your answer:_
> ___

**Expected observation:** For a single continuous quiet baseline window (as in the MEG sample dataset), the two correction modes produce nearly identical results because there is only one segment mean to subtract. A visible difference between the two matrices indicates that the noise segment contained multiple discontinuous pieces with different DC offsets — which is the normal situation for epilepsy recordings where baseline segments are extracted by excluding IED-contaminated intervals. The `Block by block` matrix will generally show lower diagonal values for channels with slow drift (because the within-block mean is more local and better captures the actual baseline).

**Explanation hint:** If the effect was not what you expected, re-read the "Step 2: Compute the Noise Covariance from Recordings" section in `docs/labs/learning-companion/tutorial-21-noisecovariance-guide.md`, specifically the explanation of how DC offset interacts with the covariance estimator F * F' / Nsamples.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The two matrices (Global vs. Block by block) are identical for the MEG sample dataset | The MEG sample baseline is a single continuous window with no discontinuities, so both modes compute the same result — this is expected | The exercise result is correct; the difference would appear with a multi-segment epilepsy baseline; document the finding as expected behavior |
| After deleting the original `noisecov_*.mat`, it reappears automatically | Brainstorm's pipeline editor may have a cached process that re-runs automatically | Disable automatic pipeline re-execution in the pipeline editor settings before deleting; or rename the file rather than deleting it |

---

### Exercise 21.4: Epilepsy Context — Baseline Selection Under High IED Burden

**Task:** Consider the following scenario and write a structured response: You are preprocessing intracranial EEG (iEEG/SEEG) data from a patient with drug-resistant temporal lobe epilepsy. The patient has a high interictal epileptiform discharge (IED) burden — approximately one spike every 8 seconds across channels near the hippocampus. You have a 5-minute (300-second) resting-state recording. Your goal is to compute a noise covariance matrix for 128-channel SEEG data using monopolar referencing. Address the following:

(a) What is the minimum number of clean samples you need for a full-rank covariance matrix for this 128-channel array?

(b) After excluding every 150 ms window around each IED event from the 5-minute recording, calculate approximately how many seconds of data remain clean. Does this meet the minimum sample requirement at a sampling rate of 2,048 Hz?

(c) Which baseline correction mode would you choose for the remaining clean segments, and why?

(d) What would happen to source localization accuracy if you failed to exclude IEDs from the baseline and instead used the entire 5-minute recording?

**Your answer:**
> ___

**Model answer:**
(a) For 128 channels, the minimum sample count is N*(N+1)/2 = 128 * 129 / 2 = 8,256 samples. At 2,048 Hz, this corresponds to approximately 4.03 seconds of data — a low absolute floor, but stable estimation in practice requires substantially more.

(b) At one IED every 8 seconds across 300 seconds, there are approximately 37-38 IED events. Excluding 150 ms around each event removes approximately 37 * 0.15 = 5.6 seconds, leaving roughly 294 seconds of clean data. At 2,048 Hz, this provides approximately 601,000 samples — far above the 8,256-sample minimum. The requirement is met comfortably, though automated IED detection may miss events and manual review may identify additional contaminated segments.

(c) `Block by block` baseline correction is appropriate because the clean segments are discontinuous (each IED exclusion creates a gap), and each segment may have a different DC offset due to electrode drift. Global baseline correction would subtract a single grand mean computed across all segments, which inadequately removes within-segment drift and can introduce artificial covariance structure between segments recorded at different times.

(d) IEDs are large-amplitude, spatially structured events concentrated over the epileptogenic zone. Including them in the covariance estimate inflates the apparent noise variance in hippocampal-region channels. The inverse solver then treats those channels as noisier than they truly are and suppresses them during source reconstruction — precisely at the location of greatest clinical interest. The resulting source map will systematically underestimate hippocampal activity and may shift the reconstructed source to an incorrect brain region, all without generating any warning or error message.

---

## Reflection Questions

Answer each in 2-5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. The noise covariance formula is NoiseCov = F * F' / Nsamples. This is identical to the formula for a sample covariance matrix. What property of the resulting matrix guarantees that it can be used for whitening, and what condition must the baseline data satisfy for that property to hold?

2. In the MEG sample dataset, you computed the noise covariance from a pre-stimulus baseline. If instead you used a post-ictal suppression period from an epilepsy recording as your baseline — a period that appears clean because it follows a seizure — what specific mathematical consequence would this have on the noise model, and how would it affect the source map produced in Tutorial 22?

3. The LCMV beamformer requires both the noise covariance (C_n) and the data covariance (C_d). The spatial filter formula is W = (C_d^-1 * L) / (L' * C_d^-1 * L). If C_d is computed from a window that contains both genuine brain signal and eye movement artifacts, in what direction would the beamformer's spatial filter be biased, and what would that look like in a source map?

4. Tutorial 22 (Source Estimation) will use the `noisecov_*.mat` file you produced in this lab. If you had to use the identity matrix fallback because no clean baseline was available, what specific property of your source maps in Tutorial 22 would be degraded, and how would you detect that degradation without access to the ground-truth source location?

---

## Self-Assessment

Rate your confidence (1 = not at all, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why each step is necessary, not just what it does: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch: ___/5
- [ ] I understand how this analysis fits into epilepsy research: ___/5
- [ ] I know what can go wrong and how to detect it: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-21-noisecovariance-guide.md`
- The technical companion: `docs/summaries/tutorial-21-noisecovariance-companion.md`
- Specifically the section: "Why This Matters" (for ratings below 3 on conceptual understanding) or "Epilepsy-Specific Pitfall Summary" (for ratings below 3 on detecting failures)

---

## What You Produced in This Lab

Summary of outputs to keep:
| Output | Location | What it represents |
|---|---|---|
| `noisecov_*.mat` | Under subject node in Brainstorm database panel | Estimated noise covariance matrix from the pre-stimulus or empty-room baseline; encodes per-channel noise levels and inter-channel noise correlations used to whiten data during source estimation |
| `ndatacov_*.mat` | Under subject node in Brainstorm database panel | Estimated data covariance matrix from the active signal window; required by LCMV and DICS beamformer methods in Tutorial 22 |
| `lab-21-exercise-1-{your-initials}.png` | Your screenshots folder | Covariance matrix viewer showing the [Nchannels x Nchannels] grid and sample count metadata |
| `lab-21-exercise-2-{your-initials}.png` | Your screenshots folder | Side-by-side comparison of noise covariance and data covariance matrices confirming they are numerically distinct |

These outputs will be used in **Tutorial 22 — Source Estimation** as inputs for the inverse solver (minimum norm, sLORETA, dSPM, or LCMV beamformer). The regularization parameter in Tutorial 22 interacts directly with the noise covariance computed here: a well-estimated, full-rank noise covariance allows less aggressive regularization and produces more spatially precise source maps.

---

_Research and education only. Not medical advice. Source imaging results from this pipeline are not suitable as the sole basis for clinical decision-making, including SEEG electrode placement, resection planning, or determination of surgical candidacy. All clinical decisions require full multidisciplinary evaluation by qualified neurologists, neurosurgeons, and neuropsychologists._

_Source: [Brainstorm Tutorial 21 — Noise and Data Covariance Matrices](https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance)_
