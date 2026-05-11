# Lab Notebook: Tutorial 24 — Time-Frequency Analysis

> **Estimated time:** 90–120 minutes
> **Difficulty:** Intermediate
> **Dataset required:** Sample MEG/EEG dataset from Tutorial 1 (subject01, epoched files from Tutorial 15)
> **Download:** Use the dataset from Tutorial 1: `sample_introduction.zip`
> **Medical disclaimer:** Research and education only. Not medical advice. No output from this lab constitutes clinical guidance.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Compute a time-frequency power map from EEG or MEG recordings using Morlet wavelet decomposition and verify the output `timefreq_*.mat` file in the Brainstorm database.
2. Calculate edge effect duration at a given frequency using the FWHM formula, and confirm that your baseline window falls entirely within the unmasked (valid) region of the TF map.
3. Apply ERS/ERD normalization to a raw TF map and explain why the baseline region should appear near-zero after normalization.
4. Compute TF decomposition using the Hilbert transform for a defined frequency band and contrast the resulting output with the Morlet wavelet output.
5. Process single-trial files to preserve induced oscillatory activity and compare the resulting averaged TF map to the TF map of the trial-averaged ERP.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on the Brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists (or create a new one named `TutorialIntroduction`)
- [ ] Dataset is downloaded and accessible: `sample_introduction.zip`
- [ ] Tutorial 15 outputs exist: individual trial files (e.g., `data_deviant_*_trial001.mat`) under your subject's folder
- [ ] Tutorial 16 outputs exist: trial-averaged ERP file (e.g., `data_deviant_average.mat`)
- [ ] Tutorial 22 outputs exist: source time-series files in the subject folder
- [ ] Tutorial 23 outputs exist: at least one set of defined scouts

---

## Exercises

### Exercise 24.1: Morlet Wavelet Decomposition on the Trial-Averaged ERP

**Task:** Compute a Morlet wavelet TF decomposition on your trial-averaged ERP file. Inspect the raw (unnormalized) output and observe the 1/f spectral profile.

**Steps:**
1. In the Brainstorm database tree, locate your subject's folder. Identify the trial-averaged ERP file (e.g., `data_deviant_average.mat`).
2. Right-click the file, select `Process files`, then navigate to `Process menu > Time-frequency > Morlet wavelets`.
3. Set **Time definition** to `Same as input file` (full time resolution).
4. Set **Frequency definition** to `Logarithmic` spacing, from **2 Hz to 150 Hz**, with approximately 60 frequency bins. This provides equal resolution per octave across the broadband range.
5. Set **Compute measure** to `Power`.
6. Leave the Morlet central frequency (fc) and FWHM_tc at their default values [UNCERTAIN: exact Brainstorm defaults not confirmed in source material — accept whatever values appear in the dialog].
7. Click `Run`. Wait for the process to complete.
8. Confirm that a new item beginning with `timefreq_` appears in your subject's database folder.
9. Right-click the new `timefreq_` file and select `Display time-frequency map`. Observe the raw TF map.

**Expected output:**
A new file named `timefreq_deviant_average_*_morlet.mat` (name will vary) appears in your subject's folder in the Brainstorm database tree. When displayed, the TF map shows a color-coded matrix with time on the horizontal axis and frequency on the vertical axis. The critical observation is that the bottom of the map (low frequencies, 2–10 Hz) is very brightly colored (high power) while the top of the map (high frequencies above 50 Hz) is very dark — this is the 1/f spectral profile. This unequal color distribution is expected at this stage and will be corrected in Exercise 24.3.

**Screenshot checkpoint:** Take a screenshot of the raw (unnormalized) TF map display and save it as `lab-24-exercise-1-{your-initials}.png`. This screenshot documents the 1/f baseline before normalization.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| No `timefreq_` file appears in the database after running | The process ran on no input (empty selection) or failed silently | Re-select the averaged ERP file, confirm it is highlighted in the database tree before opening the Process menu, then re-run |
| TF map opens but displays a completely flat, uniform color across all time points and frequencies | You may have selected a noise covariance file or a non-EEG/MEG file as input | Close the display, delete the erroneous timefreq file, confirm you selected the ERP data file, and re-run |
| Process dialog does not appear after selecting `Morlet wavelets` | Brainstorm may need a file selected in the Process1 or Process2 tab before the menu becomes active | Drag the averaged file into the Process1 tab first, then access the menu |
| TF map axis labels are missing or garbled | Display rendering issue | Close and reopen the TF display by right-clicking the timefreq file again |

---

### Exercise 24.2: Edge Effect Calculation and Baseline Window Validation

**Task:** Using the edge effect formula, calculate how far from each epoch boundary you must stay at your lowest frequency of interest. Then verify that your intended baseline window does not fall within this contaminated zone.

**Steps:**
1. Identify the wavelet parameters you used in Exercise 24.1. Note the values of FWHM_tc (temporal full width at half maximum, in seconds) and fc (central frequency, in Hz) from the process dialog. Write them down:
   - FWHM_tc = _______
   - fc = _______
2. Identify your lowest frequency of interest. If you used 2 Hz as the bottom of your range, use f = 2 Hz for this calculation.
3. Apply the edge effect duration formula:
   ```
   FWHM_t = FWHM_tc × fc / f / 2   (result in seconds)
   ```
   Example: if FWHM_tc = 3 s, fc = 1 Hz, and f = 2 Hz, then FWHM_t = 3 × 1 / 2 / 2 = 0.75 seconds.
   Your calculation: FWHM_t(2 Hz) = _______ seconds.
4. Identify the total duration of your epoch. Open one of your single-trial files, right-click it, and select `Display time series`. Note the time axis start and end values (e.g., −200 ms pre-stimulus to +800 ms post-stimulus = 1000 ms total).
   - Epoch start: _______ ms
   - Epoch end: _______ ms
5. Define a candidate baseline window: for example, −150 ms to −50 ms pre-stimulus.
6. Check whether this baseline window is at least FWHM_t seconds away from the epoch start. Convert FWHM_t to milliseconds for comparison.
   - Edge-free zone begins at: epoch start + FWHM_t × 1000 ms = _______
   - Your baseline window start: _______
   - Is the baseline window start after the edge-free zone boundary? Yes / No
7. If the answer is No, shift your baseline window inward (later in time) until it clears the edge zone. Record the adjusted safe baseline window: _______ ms to _______ ms.
8. Reopen the TF map from Exercise 24.1. Visually inspect whether the region near the epoch edges at low frequencies (bottom of the TF map) appears different in color intensity compared to the central region — this fringe is the edge artifact.

**Expected output:**
A written calculation showing FWHM_t at your lowest frequency of interest, a defined safe baseline window that does not overlap with the edge-contaminated zone, and a description of the visual appearance of the edge-affected fringe in the TF map. Concretely: if your epoch runs from −200 ms to +800 ms and your FWHM_t at 2 Hz is 0.75 s (750 ms), then neither a −200 ms to −100 ms baseline window nor any window within 750 ms of the epoch end is safe for 2 Hz analysis.

**Screenshot checkpoint:** Take a screenshot of the TF map annotated (in any image editor) with a rectangle indicating your calculated safe baseline window and arrows pointing to the edge-contaminated fringe at low frequencies. Save as `lab-24-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| You cannot find the FWHM_tc and fc values you used | You did not note them during Exercise 24.1 | Re-open `Process menu > Time-frequency > Morlet wavelets` and read the parameter values from the dialog without running — note them, then cancel |
| Your calculated edge zone covers the entire epoch at your lowest frequency | Your epoch is too short relative to your lowest frequency of interest | Exclude 2 Hz from your analysis; set your lowest frequency to a value where FWHM_t < (epoch_duration / 2) |
| The TF map does not visually show any obvious edge fringe | The edge zone may be narrow relative to your display scale, or your wavelet parameters produce very tight edge zones at the lowest frequency shown | Zoom into the TF map at very low frequencies using the mouse wheel on the frequency axis |

---

### Exercise 24.3: ERS/ERD Normalization and Spectral Flattening

**Task:** Apply ERS/ERD (percent change) normalization to the TF map from Exercise 24.1, using the safe baseline window you calculated in Exercise 24.2. Then compare the normalized map to the raw map.

**Steps:**
1. In the Brainstorm database, select the `timefreq_` file you created in Exercise 24.1.
2. Open the Process menu. Navigate to the normalization option for TF files.
   - _In Brainstorm:_ `Process menu > Standardize > Event-related perturbation (ERS/ERD)` [UNVERIFIED: exact menu path — check the Brainstorm wiki if this path does not appear]
3. Enter your safe baseline window from Exercise 24.2 (e.g., −150 ms to −50 ms).
4. Select **Percent change** as the normalization method.
   - Formula: ERS/ERD(t,f) = (P_active(t,f) − P_baseline(f)) / P_baseline(f) × 100
5. Run the normalization. A new `timefreq_` file appears in the database, typically with `_prc` or `_ersd` appended to its name.
6. Right-click the normalized file and select `Display time-frequency map`.
7. Observe: (a) the baseline region should appear as a near-zero (neutral-colored) zone throughout all frequencies; (b) power increases after the event should appear as warm positive colors; (c) power decreases should appear as cool negative colors; (d) the low-frequency dominance visible in Exercise 24.1 should be visually eliminated.
8. Also apply **Spectrum normalization** to the same original TF file as a comparison:
   - Select the original `timefreq_` file from Exercise 24.1.
   - Navigate to `Process menu > Standardize > Spectrum normalization` [UNVERIFIED: exact path].
   - Run. Display the result.
9. Side by side, compare all three maps: (a) raw, (b) ERS/ERD normalized, (c) spectrum normalized. Note one key difference in what each map reveals.

**Expected output:**
Two new `timefreq_` files in the database — one ERS/ERD normalized and one spectrum normalized. The ERS/ERD normalized TF map shows a flat, near-zero baseline region (values close to 0%), with positive percent change values (ERS) in frequency bands that became more active after the stimulus, and negative percent change values (ERD) in bands that became less active. After ERS/ERD normalization, the previously dominant low-frequency colors are no longer overwhelming; all frequency bands are visible on a shared color scale.

**Screenshot checkpoint:** Take a side-by-side screenshot (or two adjacent screenshots) of the raw TF map and the ERS/ERD normalized TF map. Save as `lab-24-exercise-3-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| After ERS/ERD normalization, the baseline region shows large non-zero values (e.g., ±50%) throughout | The baseline window overlaps with an edge-affected region, or the epoch contains activity during the baseline | Re-check your edge zone calculation from Exercise 24.2; if correct, inspect the raw time-series during the baseline window for spike contamination |
| The normalization process produces a file but the display appears completely black or featureless | The baseline window may be outside the time range of the epoch | Re-check that the baseline window start and end values fall within the actual epoch time axis (not outside its range) |
| ERS/ERD option is not visible in the Process menu | You may need to select the TF file in the Process1 or Process2 tab first before the relevant menu sections appear | Drag the timefreq file into the Process1 tab, then check the menu |
| Spectrum normalized and ERS/ERD normalized maps look identical | This may indicate you inadvertently used spectrum normalization twice | Check the History field of each file by right-clicking and inspecting properties to confirm which normalization was applied |

---

### Exercise 24.4: Hilbert Transform — HFO Band Analysis

**Task:** Compute a Hilbert transform TF decomposition for the ripple (80–250 Hz) and fast ripple (250–500 Hz) frequency bands. Confirm that your recording's sampling rate is sufficient for these bands. Compare the output structure to the Morlet wavelet output from Exercise 24.1.

**Steps:**
1. Before running, check the sampling rate of your recording. Right-click any EEG/MEG data file in the database and select `File > View file contents` or examine the `Display time series` header. Note the sampling rate in Hz.
   - Recorded sampling rate: _______ Hz
   - Minimum required for ripple analysis (80–250 Hz): 500 Hz (Nyquist)
   - Minimum required for fast ripple analysis (250–500 Hz): 1000 Hz (Nyquist)
   - Is your sampling rate sufficient for ripple analysis? Yes / No
   - Is your sampling rate sufficient for fast ripple analysis? Yes / No
2. If the sampling rate is below 500 Hz: restrict your Hilbert analysis to bands below Nyquist/2. For example, if your sampling rate is 600 Hz, you can safely analyze up to approximately 250 Hz. Note this limitation before proceeding.
3. Select your averaged ERP file (same file used in Exercise 24.1) in the database.
4. Navigate to `Process menu > Time-frequency > Hilbert transform` [UNVERIFIED: exact path — check the Brainstorm wiki if this does not appear].
5. Define at least two frequency bands:
   - Band 1: 13–30 Hz (beta band)
   - Band 2: 30–80 Hz (gamma band)
   - Band 3 (if sampling rate permits): 80–250 Hz (ripple band)
6. Set **Compute measure** to `Power`.
7. Run the process. One `timefreq_` file per defined band appears in the database.
8. Open the TF display for the beta band output. Observe its structure: it shows a single horizontal band at 13–30 Hz with a smooth power envelope varying in time, rather than the continuous multi-frequency matrix from Exercise 24.1.
9. Open the Morlet wavelet output from Exercise 24.1 and the Hilbert beta band output side by side. Identify one visual difference in how the two methods represent the same frequency range.

**Expected output:**
Two or three `timefreq_` files appear in the database, one per defined frequency band (e.g., `timefreq_deviant_average_*_hilbert_beta.mat`). Each file, when displayed, shows a TF map with a single horizontal stripe at the defined band — not a continuous multi-frequency matrix. The beta band Hilbert output (13–30 Hz) shows a sharp horizontal boundary at exactly 13 Hz and 30 Hz, whereas the Morlet output shows gradual transitions between frequency bins. If the sampling rate of the sample dataset is below 500 Hz, no ripple band file will be produced and a sampling rate warning should be noted.

**Screenshot checkpoint:** Take a screenshot of the Hilbert beta band TF display and save it as `lab-24-exercise-4-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Only one output file appears instead of one per band | The process may have merged all bands into one file, or only one band definition was accepted | Re-open the Hilbert dialog and verify that each band appears as a separate row in the band definition list before running |
| The Hilbert output display looks identical to the Morlet output | You may have opened the same Morlet file twice | Check the file names in the database; the Hilbert files should have a different naming convention or suffix than the Morlet file |
| Process fails with an error referencing sampling rate or anti-aliasing | The requested frequency band exceeds what is supported at the current sampling rate | Lower your highest frequency band to stay below half the recorded sampling rate |
| Fast ripple band produces a file but the display is flat/featureless | The sample dataset may genuinely contain no fast ripple activity (expected — HFOs are pathological signals seen in epileptic tissue, not in normal MEG responses) | This is a correct and expected result; the exercise demonstrates the method, not the presence of HFOs |

---

### Exercise 24.5: Single-Trial TF Averaging to Preserve Induced Activity

**Task:** Compute Morlet wavelet TF decomposition on each individual trial separately, average the resulting TF power maps, and compare the result to the TF map of the trial average from Exercise 24.1.

**Steps:**
1. In the Brainstorm database tree, navigate to your subject's folder and identify the individual trial files (e.g., `data_deviant_*_trial001.mat`, `data_deviant_*_trial002.mat`, etc., from Tutorial 15 epoching).
2. Select all individual trial files simultaneously (hold Ctrl or Shift to multi-select in the database tree).
3. Navigate to `Process menu > Time-frequency > Morlet wavelets`.
4. Use **exactly the same parameters** as in Exercise 24.1 (same frequency range, same fc, same FWHM_tc, same measure = Power). This is important for a valid comparison.
5. Run. Brainstorm produces one `timefreq_` file per trial. This may take several minutes depending on the number of trials.
6. After all per-trial TF files are computed, select all of them simultaneously.
7. Navigate to `Process menu > Average > Average files` [UNVERIFIED: exact path].
8. Run the average. One averaged TF file appears, representing the mean power across all trials at every time-frequency point.
9. Open this averaged single-trial TF map. Open the TF map from Exercise 24.1 (TF of the trial-averaged ERP) alongside it.
10. Examine the gamma band (30–80 Hz) in both maps. Note whether this band is more prominent in the single-trial average or in the TF of the trial average.

**Expected output:**
One averaged `timefreq_` file that represents mean(|TF_trial(t,f)|²) across all trials. When compared to the TF map of the trial-averaged ERP from Exercise 24.1, the single-trial average should show equal or greater power in the gamma band (30–80 Hz) because induced oscillatory responses — those with variable phase across trials — are preserved in the single-trial average but cancelled in the ERP-based TF map. If the two maps appear nearly identical, this may indicate the gamma response in this dataset is largely phase-locked (evoked), which is also a valid scientific finding.

**Screenshot checkpoint:** Take a side-by-side screenshot of (a) the TF map of the trial-averaged ERP (from Exercise 24.1) and (b) the averaged single-trial TF map. Save as `lab-24-exercise-5-{your-initials}.png`. Add a label indicating which is which.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| No individual trial files are visible in the database | Tutorial 15 (Epoching) has not been completed for this dataset | Complete Tutorial 15 to extract single trials before continuing this exercise |
| The averaging step produces an error stating that TF files have incompatible dimensions | Not all per-trial TF files covered the same time or frequency range (e.g., one trial was shorter) | Verify that all trial files have identical epoch durations before computing TF; delete any trials with non-standard lengths |
| The single-trial averaged TF map looks identical to the ERP TF map | Either both were computed on the same file, or the dataset's oscillatory responses happen to be strongly phase-locked | Open each file's History field to confirm they were computed from different inputs; if confirmed, the result is scientifically valid — record this observation |
| Computing TF on all trials takes an excessively long time (>20 minutes) | Large number of trials combined with high frequency resolution creates a very large computation | Reduce the frequency range (e.g., 2–80 Hz instead of 2–150 Hz) or use grouped time bands to reduce computation time |

---

### Exercise 24.6: Epilepsy Context — Interictal HFO Detection Workflow

**Task:** You are now planning an HFO analysis pipeline for a patient with drug-resistant focal epilepsy who has undergone SEEG implantation. The SEEG recording is sampled at 2048 Hz and epochs are 10 seconds long, centered on visually identified interictal discharges. Consider each of the following design decisions and write your answer in the space provided.

**Part A — Method choice:**
The lead neurophysiologist asks you to detect and quantify ripple (80–250 Hz) and fast ripple (250–500 Hz) HFOs in the peri-discharge window. Would you use Morlet wavelets or the Hilbert transform for this task? Justify your choice in 2–3 sentences with reference to a specific property of each method that is relevant to this frequency range.

_Your answer:_
> ___

**Part B — Edge effect management:**
Given a 10-second epoch and the Hilbert method with a bandpass filter for the ripple band (80–250 Hz): the edge effect concern for Hilbert is determined by the filter's transition band rather than the FWHM formula. However, you also plan to run Morlet wavelet analysis at 4 Hz (theta band) for the same epochs. Calculate the edge effect duration at 4 Hz using FWHM_tc = 3 s and fc = 1 Hz. Is a baseline window from −4 s to −2 s (relative to the discharge) safe for theta-band analysis?

Your calculation:
FWHM_t(4 Hz) = 3 × 1 / 4 / 2 = _______ seconds

Is the baseline window (−4 s to −2 s) safe? The edge zone extends _______ s from the epoch start (at t = −5 s in a 10-second epoch). The baseline window starts at t = −4 s, which is _______ s into the epoch from the start — is this beyond the edge zone? Yes / No.

_Your written answer:_
> ___

**Part C — Induced vs. evoked:**
The SEEG recordings contain 40 identified interictal discharges (IEDs). A colleague suggests averaging all 40 epochs in the time domain to get a clean "average IED" and then running the Morlet wavelet decomposition on that average. You disagree. Explain in 2–3 sentences why time-domain averaging before TF decomposition would be an error for the analysis of ictal or peri-ictal gamma and HFO activity.

_Your answer:_
> ___

**Model answers:**
- Part A: The Hilbert transform is preferable for HFO analysis because it provides sharper frequency band boundaries (60 dB stop-band attenuation versus the gradual Gaussian roll-off of Morlet wavelets), which prevents power from the 80–250 Hz ripple band from leaking into the adjacent 250–500 Hz fast ripple band. Morlet wavelets are better suited to continuous broadband analysis where the full time-frequency plane is needed rather than strict separation of adjacent narrow bands.
- Part B: FWHM_t(4 Hz) = 3 × 1 / 4 / 2 = 0.375 seconds. If the epoch runs from −5 s to +5 s, the edge zone extends from −5 s to −5 s + 0.375 s = −4.625 s. The baseline window starts at −4 s, which is 1 s past the end of the edge zone (−4.625 s), so it is safe for theta-band analysis.
- Part C: Ictal and peri-ictal gamma bursts and HFOs are largely induced (non-phase-locked relative to the discharge time-stamp), meaning their power reliably increases near the discharge but their exact instantaneous phase varies across events. Averaging 40 IED epochs in the time domain causes the induced gamma and HFO components to cancel, leaving only the sharply phase-locked slow spike-wave component in the average. Running Morlet wavelet TF on this average would then produce a map that is missing precisely the high-frequency components of greatest clinical interest for epileptogenic zone localization.

---

## Reflection Questions

Answer each in 2–5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. **The resolution tradeoff:** You analyzed a 4 Hz theta oscillation and a 100 Hz gamma oscillation using the same Morlet wavelet parameters. The wavelet gives you approximately 10 cycles of the oscillation to detect each frequency. At 4 Hz, 10 cycles occupy 2.5 seconds; at 100 Hz, 10 cycles occupy 100 ms. What does this tell you about the fundamental relationship between frequency and temporal precision in wavelet analysis — and what is the consequence for detecting brief gamma bursts at seizure onset?

2. **Normalization choice:** A colleague argues that spectrum normalization and ERS/ERD normalization are interchangeable and both "flatten" the 1/f effect equally well. Construct a specific scenario (involving a baseline period, a stimulus, and a post-stimulus response) in which using spectrum normalization instead of ERS/ERD normalization would lead to a scientifically incorrect conclusion about whether neural synchrony changed after the event.

3. **What can go wrong:** The TFmask in your Brainstorm timefreq file marks a large fraction of the TF map as edge-contaminated at low frequencies. You observe that this mask covers not only the first and last few hundred milliseconds, but extends more than 2 seconds into the epoch from each edge at frequencies below 5 Hz. What does this tell you about your epoch design relative to your analysis goals, and what would you change in a future recording to fix this problem?

4. **Preparing for Tutorial 25:** You now have two TF power maps: one computed from the trial-averaged ERP, and one computed by averaging per-trial TF power maps. Tutorial 25 will show you how to compute the difference between two TF maps. In your own words, what neuroscientific question would the difference between these two specific maps answer, and why is that question relevant to epilepsy research?

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why each step is necessary, not just what it does: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch: ___/5
- [ ] I understand how this analysis fits into epilepsy research: ___/5
- [ ] I know what can go wrong and how to detect it: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-24-timefrequency-guide.md`
- The technical companion: `docs/summaries/tutorial-24-timefrequency-companion.md`
- Specifically the sections: "Why This Matters" (for motivation), "Step 2: Understand and Manage Edge Effects" (for the edge zone calculation), and "Step 5: Process Single Trials to Preserve Induced Activity" (for the induced vs. evoked distinction)

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| `timefreq_deviant_average_*_morlet.mat` | Subject folder in Brainstorm database | Raw Morlet wavelet TF power map of the trial-averaged ERP; shows 1/f spectral profile |
| `timefreq_deviant_average_*_ersd.mat` (or `_prc.mat`) | Subject folder in Brainstorm database | ERS/ERD normalized TF map; shows event-related power changes relative to pre-stimulus baseline |
| `timefreq_deviant_average_*_hilbert_beta.mat` (and other bands) | Subject folder in Brainstorm database | Hilbert transform band-limited power envelopes for defined frequency bands |
| Averaged single-trial TF power map | Subject folder in Brainstorm database | Mean of per-trial TF power; preserves both evoked and induced oscillatory activity |
| `lab-24-exercise-1-{initials}.png` | Your local screenshots folder | Raw TF map showing 1/f spectral dominance before normalization |
| `lab-24-exercise-2-{initials}.png` | Your local screenshots folder | Annotated TF map showing safe baseline window and edge-contaminated fringe |
| `lab-24-exercise-3-{initials}.png` | Your local screenshots folder | Side-by-side comparison of raw vs. ERS/ERD normalized TF maps |
| `lab-24-exercise-4-{initials}.png` | Your local screenshots folder | Hilbert beta band TF display showing single-band envelope structure |
| `lab-24-exercise-5-{initials}.png` | Your local screenshots folder | Side-by-side comparison of trial-average TF map vs. single-trial averaged TF map |
| Written edge effect calculations | Your lab notebook or notes document | Numerical record of FWHM_t at your lowest frequency; defines safe analysis windows |

These outputs will be used in **Tutorial 25 — Difference** as inputs for computing the difference between TF maps (e.g., single-trial average minus ERP-based TF map, isolating the induced component), and in **Tutorial 26 — Statistics** for group-level comparison of ERS/ERD maps between conditions.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 24 — Time-Frequency](https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency)_
