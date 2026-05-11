# Lab Notebook: Tutorial 22 — Source Estimation

> **Estimated time:** 120–150 minutes
> **Difficulty:** Intermediate
> **Dataset required:** Sample auditory MEG/EEG dataset (CTF MEG 275-channel)
> **Download:** Use the dataset from Tutorial 1: `sample_introduction.zip`
> **Medical disclaimer:** Research and education only. No output from this lab constitutes medical advice. Source localization results must not be used for individual clinical decision-making.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Compute a minimum norm imaging kernel (dSPM, constrained orientation) for an averaged response and confirm the output file contains `ImagingKernel`, not `ImageGridAmp`.
2. Display time-varying source amplitude as a color overlay on the 3D cortical surface, interpret the spatial pattern at the expected evoked response peak, and produce a time contact-sheet screenshot.
3. Apply Z-score baseline normalization to source maps and verify that the pre-stimulus baseline period returns values near zero.
4. Compare minimum norm and LCMV beamformer source maps and articulate the conceptual difference in what each algorithm uses to compute its inverse operator.
5. Evaluate source model goodness of fit using simulated recordings and quantify the residual at the evoked response peak.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists (or create a new one named `TutorialCTF`)
- [ ] Dataset is downloaded and accessible: `sample_introduction.zip`
- [ ] Tutorial 20 output exists: head model file visible under your subject in the Brainstorm database panel
- [ ] Tutorial 21 output exists: noise covariance file (`noisecov_*.mat`) and data covariance file (`ndatacov_*.mat`) visible under your subject
- [ ] Tutorial 16 output exists: averaged response file (e.g., `Avg: deviant` or `Avg: standard`) visible in the database
- [ ] Tutorial 15 output exists: single-trial epoch files visible in the database

> If any of these prerequisites are missing, stop here and complete the listed tutorial before continuing. Source estimation will fail without a valid head model and noise covariance.

---

## Exercises

---

### Exercise 22.1: Compute a Minimum Norm Source Map and Verify the Imaging Kernel

**Task:** Run the minimum norm inverse algorithm on the averaged response file using dSPM measure and constrained orientation. Confirm the output is stored as a kernel (not full results), then display the source map on the cortical surface.

**Steps:**
1. In the Brainstorm database panel, right-click your averaged response file (e.g., `Avg: deviant`).
2. Select `Compute sources [2018]` from the context menu.
3. In the source estimation dialog, confirm that the correct head model and noise covariance file appear in the associated file fields. If either is empty, close the dialog and verify Tutorial 20 and 21 were completed.
4. Select the **Minimum norm imaging** tab.
5. Set **Measure** to `dSPM`.
6. Set **Orientation** to `Constrained: Normal to cortex`.
7. Set **Output mode** to `Kernel only`.
8. Click **Run** and wait for computation to complete.
9. Right-click the newly created source file and select `File > View file contents`.
10. Confirm that the file contains a field named `ImagingKernel`. Note its dimensions.
11. Right-click the source file and select `Cortical activations > Display on cortex`.
12. Use the time slider to navigate to approximately 100 ms post-stimulus.
13. Set the **Amplitude threshold** to 40% of maximum.
14. Observe the location of the peak activation on the cortical surface.

**Expected output:**
A new file labelled `MN: dSPM(avg)` (or similar) appears in the database under your averaged response. File contents inspection shows an `ImagingKernel` field with dimensions [Nvertices x Nchannels] — for a typical CTF MEG dataset, Nvertices is approximately 15,000 and Nchannels is 275. The 3D cortical surface display at ~100 ms shows a focal color patch in the superior temporal region (bilateral or contralateral to the stimulated ear), consistent with the auditory N100 generator in Heschl's gyrus and the superior temporal plane.

**Screenshot checkpoint:** Take a screenshot of the 3D cortical surface display at ~100 ms with threshold set to 40%. Save it as `lab-22-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Source estimation dialog shows empty field for head model or noise covariance | Tutorial 20 or 21 was not completed for this subject, or files are under a different subject entry | Verify database panel; if missing, return to Tutorial 20/21 and run for the correct subject |
| File contents show `ImageGridAmp` instead of `ImagingKernel` | Output mode was set to `Full results` instead of `Kernel only` | Delete the file, reopen the dialog, set Output mode to `Kernel only`, and rerun |
| Source map shows diffuse activation across the entire cortex at all time points | Amplitude threshold is set too low (near 0%) | Increase threshold to 30–50%; if still diffuse, check that dSPM was selected (not plain current density map) |
| Peak activation appears in occipital cortex, not temporal | Head model or channel co-registration is incorrect | Review co-registration from Tutorial 4 and head model from Tutorial 20 |
| Compute sources option is greyed out or missing | No head model is linked to the subject | Complete Tutorial 20 to generate a head model |

---

### Exercise 22.2: Baseline Normalization and Z-Score Verification

**Task:** Apply Z-score baseline normalization to the minimum norm source file from Exercise 22.1. Verify that the pre-stimulus baseline values are near zero and that the evoked response peak increases in apparent amplitude relative to the non-normalized map.

**Steps:**
1. In the Brainstorm database panel, select the source file you computed in Exercise 22.1 (`MN: dSPM(avg)`).
2. Drag it to the Process panel (or right-click and select `Process files`).
3. Navigate to `Process > Standardize > Baseline normalization`.
4. Set **Baseline interval** to `[-100, -1.7]` ms.
5. Set **Normalization type** to `Z-score`.
6. Leave **Use absolute values** unchecked.
7. Click **Run**.
8. When the new file appears (labelled with `| Z-score` appended), right-click it and select `Cortical activations > Display on cortex`.
9. Move the time slider to the baseline interval (e.g., -80 ms).
10. Record the approximate z-score values shown on the cortex during the baseline period.
11. Move the time slider to the evoked response peak (~100 ms).
12. Record the peak z-score value.

**Expected output:**
A new source file appears in the database labelled `MN: dSPM(avg) | Z-score`. When displayed on the cortex during the pre-stimulus baseline window (−100 to 0 ms), vertex values fluctuate near zero (no systematic color patches above threshold). At the evoked response peak (~100 ms), a focal region in the superior temporal cortex shows z-scores above the threshold. The color scale is now in z-score units rather than pA-m. Baseline vertex values should remain below |z| = 2 across most of the cortex; if widespread areas show |z| > 2 during baseline, the baseline window contains pathological or artifactual activity.

**Screenshot checkpoint:** Take a screenshot of the Z-score normalized source map at (a) a baseline time point and (b) the evoked response peak. Save as `lab-22-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Baseline normalization process does not appear in the Process menu | Wrong process category selected, or Brainstorm version difference | Look under `Process > Standardize`; if absent, try `Process > Sources > Normalize` [UNVERIFIED: exact menu path may vary by version] |
| Baseline period shows large z-scores (|z| > 4) across widespread cortex | Baseline window contains interictal spikes, motion artifact, or the baseline interval is set incorrectly | Inspect the raw data during the baseline window; narrow or shift the baseline interval to exclude contaminated samples |
| Z-score file shows identical spatial pattern to pre-normalization file but different color scale | Expected behavior — normalization changes units but not spatial pattern | Confirm by noting that the color bar now reads z-score units; the relative spatial pattern should be the same |
| New file does not appear after running the process | Process failed silently or was applied to the wrong file | Check the Brainstorm command window for error messages; reselect the correct source file before running the process |

---

### Exercise 22.3: Parameter Exploration — Regularization SNR

**Task:** Compute two minimum norm source maps for the same averaged response, one with the default SNR amplitude of `3` and one with a lower SNR amplitude of `1`. Display both on the cortex at the evoked response peak and describe the spatial difference.

**Instructions:**
1. Right-click your averaged response file and select `Compute sources [2018]`.
2. Select `Minimum norm imaging`, `dSPM`, `Constrained`, `Kernel only`.
3. Locate the advanced options and set **SNR (amplitude)** to `3` (the default). Click **Run**. Rename the resulting file in the database comments to `MN-SNR3` to keep track.
4. Repeat the same steps, but this time set **SNR (amplitude)** to `1`. Rename the result `MN-SNR1`.
5. Display both source files on the cortex simultaneously (tile the two 3D figure windows).
6. Navigate both to the same time point at the evoked response peak (~100 ms).
7. Set the same amplitude threshold (40%) on both displays.
8. Observe: which map appears more spatially focal? Which appears more spatially diffuse?

**Question to answer:** Why does reducing the SNR parameter from 3 to 1 produce a more spatially diffuse source map? Write your answer in 2–3 sentences in the space below.

_Your answer:_
> ___

**Expected observation:** The SNR=1 map (stronger regularization, because lower SNR means the algorithm trusts the data less) produces a more spatially smooth and diffuse activation pattern. The SNR=3 map produces a more focal peak. The peak anatomical location should remain in the same general region for both (superior temporal cortex for auditory stimuli), but the SNR=3 map shows a sharper, more concentrated color patch.

**Explanation hint:** A lower SNR setting increases the effective regularization parameter lambda in the Tikhonov term `(L'·C_n^-1·L + lambda·I)^-1`. A larger lambda suppresses components of the noise covariance eigenspectrum more aggressively, constraining the source solution to be smoother. If the spatial difference between your two maps is negligible, re-read the "Configure Advanced Minimum Norm Options" section in the learning companion guide and verify that the noise covariance file is correctly assigned to the computation.

---

### Exercise 22.4: LCMV Beamformer and Algorithm Comparison

**Task:** Compute an LCMV beamformer PNAI source map using unconstrained orientation, then compare its spatial pattern with the minimum norm dSPM map from Exercise 22.1 at the same time point.

**Steps:**
1. Right-click your averaged response file and select `Compute sources [2018]`.
2. Select the **LCMV beamformer** tab.
3. Verify that the data covariance file (`ndatacov_*.mat`) from Tutorial 21 appears in the associated file field. If it is missing, stop and complete Tutorial 21 before proceeding.
4. Set **Measure** to `PNAI`.
5. Set **Orientation** to `Unconstrained`.
6. Set **Data covariance regularization** to `Median eigenvalue (recommended)`.
7. Set **Output mode** to `Kernel only`.
8. Click **Run**.
9. When the LCMV file appears, display it on the cortex (`Cortical activations > Display on cortex`).
10. Tile this window beside the minimum norm dSPM display from Exercise 22.1.
11. Navigate both to the evoked response peak (~100 ms).
12. Compare the spatial extent, focal sharpness, and anatomical location of the two maps.

**Expected output:**
A new source file appears labelled `LCMV: PNAI(avg)` (or similar). When displayed on the cortex, the PNAI map shows source power in the same general auditory cortex region as the dSPM map, but the LCMV map typically shows a more focal, sharper peak because the beamformer uses the actual spatial statistics of the data (data covariance) rather than only the noise covariance. The LCMV map should not show uniform coloring across all cortex — if it does, the data covariance is poorly conditioned (see troubleshooting below). The dSPM and LCMV maps will not be identical; moderate spatial disagreement between them is normal and reflects their different mathematical assumptions.

**Screenshot checkpoint:** Take a side-by-side screenshot of the dSPM and LCMV PNAI maps at the same time point. Save as `lab-22-exercise-4-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| LCMV beamformer tab shows empty data covariance field | Data covariance was not computed in Tutorial 21, or is stored under a different condition | Complete Tutorial 21 for the same condition; ensure the covariance file appears under the correct subject/condition |
| LCMV PNAI map shows nearly uniform color across the entire cortex | Data covariance is poorly conditioned (too few samples relative to number of channels); regularization failure | Check that the data covariance was computed from a sufficient data segment (approximately 10–20 times the number of channels in samples); try a different regularization option |
| Compute sources dialog does not show a LCMV tab | Brainstorm version may not support this option, or dialog opened from wrong context | Ensure you right-clicked the correct file type (averaged response, not a raw file); update Brainstorm if needed [UNVERIFIED: version dependency] |
| LCMV result looks identical to minimum norm result | Both maps may be thresholded at very low values, washing out differences | Increase amplitude threshold to 50–60% to reveal focal differences; ensure PNAI not current density was selected for LCMV |

---

### Exercise 22.5: Source Model Evaluation and Goodness of Fit

**Task:** Simulate scalp recordings from the minimum norm source estimates, compute the residual, and assess how well the source model reproduces the original data at the evoked response peak.

**Steps:**
1. Right-click the minimum norm source file from Exercise 22.1 (`MN: dSPM(avg)`).
2. Select `Model evaluation > Simulate recordings`.
3. Wait for the simulated recording file to appear in the database.
4. Open both the original averaged response and the simulated recording in the sensor waveform viewer (tile the two windows).
5. Navigate to the peak latency of the largest MEG sensor response (~100 ms).
6. Identify the sensor showing the largest amplitude in the original recording. Note its amplitude value.
7. Examine the same sensor in the residual (or in the simulated vs. original comparison) at the same latency. Estimate the residual amplitude as: residual = original amplitude − simulated amplitude.
8. Calculate a rough goodness of fit: `GoF ≈ 1 − (residual amplitude / original amplitude)`. A GoF above 0.80 (80%) is generally acceptable [EXPERT NOTE: No universally validated cutoff exists; use as a relative diagnostic tool].
9. Record your GoF estimate in the space provided below.

_My GoF estimate:_
> ___

_The residual at the peak sensor and peak latency:_
> ___

**Expected output:**
A simulated recording file appears in the database. When displayed alongside the original, the simulated waveform closely matches the original at the evoked response peak (~100 ms), particularly at the sensors closest to the auditory cortex generators. The residual at the peak latency and peak sensor should be less than 20% of the original amplitude for a high-SNR average. If the residual shows a clear peak at the same latency as the original response, the source model is systematically failing to capture that generator.

**Screenshot checkpoint:** Take a screenshot showing the original and simulated recordings overlaid (or tiled) at the evoked response peak. Save as `lab-22-exercise-5-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| `Simulate recordings` option does not appear in the right-click menu | Source file type does not support this operation, or wrong file was right-clicked | Ensure you right-clicked the source file (not the averaged recording itself); check that the source file was computed from the averaged response |
| Simulated recording looks completely flat (all zeros) | Source file may be in kernel-only mode without a linked data file; kernel must be applied to data to simulate | The simulation should still work in kernel mode — if flat, check Brainstorm console for errors; try on a full-results source file as a diagnostic step |
| Residual is larger than the original response | Head model is incorrect, noise covariance is mismatched, or very low SNR data | Review the head model computation (Tutorial 20), verify noise covariance was computed from the same recording session, and check for channel selection errors |
| GoF appears unreasonably high (>99%) | This can indicate overfitting — the source model has too many degrees of freedom relative to data constraints | Verify regularization was applied (not `No covariance regularization`); this is expected to be unusual with proper regularization |

---

### Exercise 22.6: Epilepsy Context

**Task:** You are preparing to analyze interictal epileptiform discharge (IED) waveforms from a drug-resistant temporal lobe epilepsy patient. The patient has frequent hippocampal-onset spikes captured on scalp EEG. You have computed a standard cortical surface head model and noise covariance from a spike-free resting segment. Answer the following questions.

**Part A:** Which of the three inverse algorithms (minimum norm dSPM, sLORETA, LCMV beamformer) would you apply to the averaged IED waveform, and why? Would you use constrained or unconstrained orientation?

_Your answer:_
> ___

**Part B:** The patient has very frequent IEDs (one every 3–5 seconds), making it difficult to find a 60-second spike-free baseline for noise covariance estimation. What is the specific risk this creates for the source maps, and what would you do to mitigate it?

_Your answer:_
> ___

**Part C:** After computing source maps, you find that the peak activation in the dSPM map is in the lateral temporal cortex rather than the mesial temporal / hippocampal region, despite SEEG recordings confirming hippocampal onset. What property of minimum norm imaging explains this discrepancy, and which algorithm or normalization approach might give a less biased result?

_Your answer:_
> ___

**Model answer:**
*Part A:* For averaged IED waveforms, minimum norm dSPM or sLORETA is appropriate because IEDs represent distributed cortical generators (irritative zone) rather than a single oscillatory focus. Constrained orientation is generally preferred for cortical surface models as it reduces the problem dimensionality and is computationally faster; unconstrained is more appropriate for LCMV. sLORETA has a theoretical advantage of zero localization error for single point sources in noise-free conditions, which may be beneficial for focal IED generators.

*Part B:* A noise covariance estimated from contaminated data (containing IED activity) will have inflated variance estimates. The Z-score normalization (and dSPM) divides source amplitude by the noise standard deviation — if the noise standard deviation is inflated by IED activity, genuine activation z-scores will be suppressed, making real epileptic generators appear weaker. Mitigation: mark all IED-contaminated samples as bad segments (Tutorial 14), use only the remaining clean samples for covariance estimation, and verify that the resulting covariance matrix is full rank.

*Part C:* Minimum norm preferentially assigns activation to superficial cortical sources because they require less total source energy (L2 norm) to explain the same sensor data. Hippocampal generators are deep and produce weak scalp topographies; minimum norm redistributes this activity toward the neocortical surface. dSPM partially corrects for depth bias by normalizing by noise, but does not fully eliminate it. LCMV beamforming can theoretically provide better depth sensitivity for focal sources, and sLORETA's spatial smoothness normalization also partially corrects depth bias. Depth weighting (if available in Brainstorm) or using SEEG-informed priors are research-level alternatives.

---

## Reflection Questions

Answer each in 2–5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. **The imaging kernel is stored as [Nvertices x Nchannels] for constrained orientation.** Explain in your own words why this compact representation is mathematically sufficient to reconstruct source time series for any epoch, and why the kernel does not need to be recomputed for each new trial.

2. **You observe that your dSPM and LCMV source maps disagree substantially about the location of the auditory response.** Rather than concluding that one map is "right" and one is "wrong," what does this disagreement tell you about the assumptions each algorithm is making, and how would you use both results together to draw a more reliable conclusion?

3. **A colleague proposes computing functional connectivity (coherence) between brain regions using the averaged source map.** Explain why this approach would produce a fundamentally misleading result, even if the averaged source map itself is accurate.

4. **Consider the goodness-of-fit metric you computed in Exercise 22.5.** If your GoF was high (>85%) for auditory cortex generators but you then applied the same head model to an ictal recording from a patient with a frontal lobe seizure onset, what aspects of the head model and source model assumptions could cause the GoF to drop substantially?

---

## Self-Assessment

Rate your confidence (1 = not at all, 5 = completely confident):

- [ ] I can explain what source estimation accomplishes without looking at any notes: ___/5
- [ ] I understand why the imaging kernel is stored separately from source amplitudes and how it is applied to data: ___/5
- [ ] I understand the fundamental difference between minimum norm and LCMV beamformer assumptions: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch, including setting regularization parameters: ___/5
- [ ] I understand how depth bias affects the localization of deep epileptic sources and which measures partially compensate for it: ___/5
- [ ] I know what can go wrong (poor covariance conditioning, baseline contamination, incorrect orientation) and how to detect it: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-22-sourceestimation-guide.md`
- The technical companion: `docs/summaries/tutorial-22-sourceestimation-companion.md`
- Specifically the sections: "Step 7: Configure Advanced Minimum Norm Options" (for regularization) and "Step 6: Evaluate Source Model Quality" (for goodness of fit)
- For epilepsy context: "How This Connects to Epilepsy Research" in the learning companion guide

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| `MN: dSPM(avg)` source file (kernel-only) | Brainstorm database, under averaged response | Linear inverse operator mapping sensor data to cortical source amplitudes using minimum norm dSPM |
| `MN: dSPM(avg) \| Z-score` source file | Brainstorm database, under averaged response | Z-score normalized source map enabling cross-subject amplitude comparison |
| `MN-SNR3` and `MN-SNR1` source files | Brainstorm database, under averaged response | Pair of source files demonstrating regularization parameter effect on spatial specificity |
| `LCMV: PNAI(avg)` source file | Brainstorm database, under averaged response | LCMV beamformer PNAI map using data covariance for data-adaptive spatial filtering |
| Simulated recording file | Brainstorm database, under averaged response | Forward-projected source estimate used to quantify goodness of fit |
| `lab-22-exercise-1-{initials}.png` | Local screenshots folder | 3D cortical source map at ~100 ms with 40% amplitude threshold |
| `lab-22-exercise-2-{initials}.png` | Local screenshots folder | Z-score normalized source maps at baseline and evoked peak |
| `lab-22-exercise-4-{initials}.png` | Local screenshots folder | Side-by-side comparison of dSPM and LCMV PNAI maps |
| `lab-22-exercise-5-{initials}.png` | Local screenshots folder | Original vs. simulated recordings at evoked response peak |

These outputs will be used in **Tutorial 23 — Scouts** as inputs for defining anatomical regions of interest on the cortical surface, extracting representative source time series per region, and applying sign-flip correction before connectivity analysis. The imaging kernel computed here is the direct prerequisite for all region-level source time series extraction in Tutorial 23.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 22 — Source Estimation](https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation)_
