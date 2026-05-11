# Lab Notebook: Tutorial 10 — Power Spectrum and Frequency Filters

> **Estimated time:** 75–100 minutes
> **Difficulty:** Intermediate
> **Dataset required:** Sample MEG dataset (CTF format, `.ds` folders) from the Brainstorm introduction series
> **Download:** Use the dataset from Tutorial 1: `sample_introduction.zip` (available at https://neuroimage.usc.edu/brainstorm/Tutorials/AllIntroduction)
> **Medical disclaimer:** Research and education only. Not medical advice. No output from this lab constitutes clinical guidance. All references to epilepsy research are investigational and must not be used to guide clinical or surgical decisions.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Compute a Power Spectral Density (PSD) estimate using Welch's method in Brainstorm and interpret the resulting spectrum to distinguish physiological oscillations from technical artifacts.
2. Apply a notch filter at 60, 120, and 180 Hz across all datasets (including the noise recording) and verify the result by comparing pre- and post-filter spectra.
3. Explain why the notch bandwidth, the inclusion of all recordings, and the handling of edge effect transients each matter for downstream analyses — including epilepsy-related high-frequency oscillation research.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide at https://neuroimage.usc.edu/brainstorm/Installation]
- [ ] Protocol from Tutorial 1 exists, or create a new protocol named `TutorialIntro`
- [ ] Dataset is downloaded and accessible: the three CTF `.ds` folders for the sample subject
- [ ] Tutorial 5 is complete: the three raw recordings are visible as "link to raw file" nodes in the Brainstorm database explorer
- [ ] Tutorial 9 is complete: you are comfortable dragging files into the Process1 input panel and running processes

---

## Exercises

### Exercise 10.1: Compute the Pre-Filter Power Spectral Density

**Task:** Run the Welch PSD process on all three datasets (experimental recordings plus the empty-room noise recording) and produce one PSD file per dataset. Then open a PSD in the spectrum viewer and annotate the peaks you observe.

**Steps:**
1. In the Brainstorm database explorer, select all three "link to raw file" nodes. Hold `Ctrl` to select multiple items.
2. Drag the selection into the **Process1** input panel on the left side of the pipeline editor. The panel should list all three files.
3. Click **Run** to open the process selection dialog. Navigate to `Frequency > Power spectrum density (Welch)`.
4. Set parameters exactly as follows:
   - **Time window:** `All file`
   - **Window length (estimator):** `4 seconds`
   - **Overlap:** `50%`
   - **Units:** `Physical: U^2/Hz`
   - **Sensor types or names:** `MEG`
   - **Output:** `Save individual PSD value`
5. Click **Run** to execute. Watch the Brainstorm console for confirmation messages.
6. In the database explorer, right-click one of the three new PSD files and select `Power spectrum` to open the spectrum viewer.
7. In the spectrum viewer, switch the Y axis to dB via `Display Tab > Measure > dB`.
8. Identify and note the frequency (in Hz) of each sharp peak that stands above the smooth background slope.

**Expected output:**
Three new files named `timefreq_psd_*.mat` appear in the database explorer, one nested under each of the three input datasets. The Brainstorm console prints a green confirmation line for each file. In the spectrum viewer, the background signal slopes smoothly downward from left to right (the 1/f background). Sharp, narrow vertical peaks are visible at or near 60 Hz, 120 Hz, and 180 Hz. A broader, lower peak near 10 Hz may be visible in sensors over the occipital region — this is the alpha rhythm. The noise recording's PSD shows the same powerline peaks but no 10 Hz alpha peak.

**Screenshot checkpoint:** Open the spectrum viewer for the experimental recording PSD. Arrange the viewer so all three peaks (60, 120, 180 Hz) are visible. Take a screenshot and save it as `lab-10-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| "Out of memory" error during PSD computation | The full-file time window is too long for available RAM at this sampling rate | Change the **Time window** parameter from `All file` to `[0, 100]` seconds and re-run |
| Only one or two PSD files appear instead of three | Not all three datasets were in the Process1 input panel when Run was clicked | Clear the Process1 panel, re-select all three dataset nodes, drag them in again, and re-run |
| Spectrum viewer shows a flat line with no visible peaks | The PSD was computed with an extremely short window length (e.g., 0.1 s), making frequency resolution too coarse to resolve narrow peaks | Delete the output file, re-run with **Window length** set to `4 seconds` |
| The 60 Hz peak is present but very small in amplitude | The Y axis is displayed in linear (not dB) units, which compresses the dynamic range | Switch to dB via `Display Tab > Measure > dB` |

---

### Exercise 10.2: Interpret the Spectrum — Artifact vs. Physiology

**Task:** Without applying any filter yet, use the spectrum viewer to answer four diagnostic questions about the data. Write your answers in the spaces provided.

**Steps:**
1. Open the PSD spectrum viewer for the experimental recording (right-click the `timefreq_psd_*.mat` file under the experimental dataset, select `Power spectrum`).
2. Open the PSD spectrum viewer for the noise (empty-room) recording in a second window.
3. For each question below, examine both spectra before answering.

**Diagnostic questions — write your answers here:**

**Q1.** List every frequency (in Hz) where you observe a sharp peak in the experimental recording spectrum. For each peak, state whether it also appears in the noise recording. Use the table:

| Peak frequency (Hz) | Present in experimental recording? | Present in noise recording? | Your interpretation: artifact or physiology? |
|---|---|---|---|
| | | | |
| | | | |
| | | | |

**Q2.** The background spectrum has an overall downward slope from low to high frequencies. What is this slope called, and is it expected or unexpected in a healthy MEG recording?

_Your answer:_
> ___

**Q3.** You observe a peak near 10 Hz in the experimental recording but NOT in the noise recording. Should you add 10 Hz to the list of notch filter frequencies? Justify your answer in one sentence.

_Your answer:_
> ___

**Q4.** Right-click the experimental spectrum figure and select `2D Sensor cap`. Click on the 60 Hz peak. Describe the spatial distribution of 60 Hz power across the sensor array. Is it focal or diffuse?

_Your answer:_
> ___

**Expected observations:**
Sharp peaks appear at 60, 120, and 180 Hz in both the experimental and noise recordings (confirming they are instrument/environmental artifacts, not brain signals). The 10 Hz peak appears only in the experimental recording and only in posterior sensors (occipital MEG channels) — this confirms it is the alpha rhythm. The 2D sensor cap at 60 Hz shows diffuse power across most or all sensors, which is characteristic of a global electrical interference artifact (compared to focal neural generators, which appear as localized blobs).

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The `2D Sensor cap` option is greyed out in the right-click menu | The spectrum viewer does not have a channel file linked to this result | Confirm the channel file is associated with the dataset by right-clicking the dataset in the database explorer and selecting `Channel file`; if missing, re-run Tutorial 4 |
| The noise recording PSD file cannot be found | The noise recording was not included in the Process1 input panel during Exercise 10.1 | Re-select only the noise dataset node, drag it into Process1, and re-run `Frequency > Power spectrum density (Welch)` for that file only |

---

### Exercise 10.3: Apply the Notch Filter and Verify the Result

**Task:** Apply a notch filter at 60, 120, and 180 Hz to all three datasets. Then re-run the PSD on the filtered data and produce a side-by-side comparison confirming that the powerline peaks have been suppressed.

**Steps:**
1. Clear the Process1 input panel (right-click inside the panel and select `Clear list`).
2. Drag all three original (unfiltered) datasets back into the Process1 input panel.
3. Click **Run** and navigate to `Pre-process > Notch filter`.
4. Set parameters exactly as follows:
   - **Frequencies to remove:** `60, 120, 180`
   - **3-dB notch bandwidth:** `2 Hz`
   - **Process entire file at once:** `NO`
   - **Sensor types:** `MEG`
5. Click **Run**. The process will take 1–3 minutes per file.
6. When complete, confirm that three new dataset files appear in the database explorer. The names should contain the word `notch`.
7. Double-click one of the filtered dataset files to open it in the raw data viewer. Look at the event list. Confirm that a new event category named `transient_notch` is present.
8. Now clear the Process1 panel again. Drag the three **notch-filtered** datasets into Process1.
9. Re-run `Frequency > Power spectrum density (Welch)` with exactly the same parameters as Exercise 10.1.
10. Open the post-filter PSD in the spectrum viewer. Open the pre-filter PSD in a second window. Place both windows side by side.
11. Confirm the result by answering the verification questions below.

**Verification questions:**

**V1.** In the post-filter spectrum, are the peaks at 60, 120, and 180 Hz (a) completely absent, (b) reduced to the noise floor level, or (c) still clearly present? If the answer is (c), the filter was not applied correctly — see the troubleshooting table.

_Your answer:_
> ___

**V2.** In the post-filter spectrum, does the shape of the 1/f background slope look similar to the pre-filter spectrum (aside from the removed peaks)? If yes, what does this confirm about the notch filter's effect on non-target frequencies?

_Your answer:_
> ___

**V3.** In the post-filter spectrum, is the ~10 Hz alpha peak still present? What would it mean if it were absent?

_Your answer:_
> ___

**Expected output:**
Three new dataset files with `notch` in their names appear in the database explorer. Each filtered dataset has a `transient_notch` event category marking approximately the first 500 ms of the recording. In the post-filter PSD, the peaks at 60, 120, and 180 Hz are absent or reduced to the background noise floor level. The 1/f slope is visually identical to the pre-filter spectrum across all other frequencies. The ~10 Hz alpha peak is unchanged.

**Screenshot checkpoint:** Arrange the pre-filter and post-filter PSD spectrum viewers side by side. Both should show the 0–200 Hz range. Take a screenshot of both windows together and save it as `lab-10-exercise-3-{your-initials}.png`. This is the verification artifact for this lab.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The 60 Hz peak is still visible in the post-filter PSD at the same amplitude as before | The notch filter was applied to the wrong files (the pre-filter datasets were processed instead of being placed as input, or the post-filter PSD was run on the pre-filter datasets) | Check which files are in the Process1 panel; ensure they are the `notch`-tagged files, not the originals |
| The `transient_notch` event does not appear in the filtered dataset | The filter was run with `Process entire file at once` set to `YES`, which avoids block boundaries but still produces an edge transient that may not be automatically tagged | Re-run the notch filter with `Process entire file at once` set to `NO` |
| Filtering completes for two datasets but produces an error on the third | One of the three dataset files may have a different sampling rate or channel count incompatible with the filter settings | Check the Brainstorm console error message; verify all three datasets were recorded with the same acquisition parameters |
| The post-filter PSD shows a notch that is much wider than expected (e.g., 10–15 Hz wide instead of ~2 Hz) | The bandwidth parameter was entered as `20` (Hz) instead of `2` (Hz), or the filter was applied at the wrong center frequency | Delete the filtered files, re-open the notch filter dialog, carefully enter `2` as the bandwidth, and re-run |

---

### Exercise 10.4: Parameter Exploration — Notch Bandwidth

**Task:** Change the **3-dB notch bandwidth** from the standard `2 Hz` to `10 Hz`. Apply this wider-bandwidth filter to the experimental recording only. Compute a PSD on the result and compare it to the standard 2 Hz filter result.

**Instructions:**
1. Place only the original (pre-filter) experimental recording in the Process1 input panel.
2. Open `Pre-process > Notch filter`. Set all parameters as in Exercise 10.3, but change **3-dB notch bandwidth** to `10`.
3. Click **Run**. A new filtered dataset appears — note its name includes the bandwidth setting so you can distinguish it.
4. Run the PSD on this wider-bandwidth filtered dataset using the same Welch parameters as before.
5. Open this PSD and the standard 2 Hz filter PSD side by side in the spectrum viewer.
6. Zoom into the region around 115–125 Hz. Observe the width of the suppressed zone.

**Question to answer:** If a patient's SEEG recording contained genuine neural high-frequency oscillations (ripples) at 118 Hz and you had applied a 10 Hz wide notch filter centered at 120 Hz, what would happen to those signals? Would this be detectable in the PSD? Write your answer in 3–4 sentences.

_Your answer:_
> ___

**Expected observation:** With the 10 Hz bandwidth, the PSD shows a suppressed zone that is visibly wider around each notch frequency — the trough at 120 Hz extends from approximately 115 Hz to 125 Hz, compared to a nearly invisible trough with the 2 Hz bandwidth. This means any neural signals in the 115–125 Hz range are attenuated by the filter, even though they are not powerline artifacts. With the 2 Hz bandwidth, the trough is so narrow (approximately 119–121 Hz) that it is barely distinguishable from the surrounding spectrum.

**Explanation hint:** If the effect was not what you expected, re-read the "Notch filter" and "3-dB notch bandwidth" entries in `docs/labs/learning-companion/tutorial-10-artifactsfilter-guide.md`, and the `clinical_connections` field in `docs/processed/tutorial-artifactsfilter-concepts.json`.

---

### Exercise 10.5: Epilepsy Context

**Task:** You are now working with a SEEG dataset from a patient with drug-resistant focal epilepsy. The recording was acquired in Europe (50 Hz power grid). The research team wants to detect high-frequency oscillations (HFOs) in the ripple band (80–250 Hz) and fast ripple band (250–500 Hz) as candidate markers of the seizure onset zone.

Answer the following three questions before applying any filter:

**Q1.** What frequencies would you include in the notch filter for this European SEEG dataset? List all three harmonics you would target.

_Your answer:_
> ___

**Q2.** The team's automated HFO detector is tuned to find oscillatory bursts between 80 and 250 Hz. Explain in 2–3 sentences why you would choose a notch bandwidth of 2 Hz (not 10 Hz) when targeting the 100 Hz and 150 Hz harmonics in this dataset.

_Your answer:_
> ___

**Q3.** An interictal spike occurs in the first 400 ms of the recording — exactly within the `transient_notch` edge effect window. Can this spike be reliably included in spike-triggered connectivity analysis? Explain your reasoning.

_Your answer:_
> ___

**Model answer:**
Q1: The European power grid fundamental is 50 Hz. The three harmonics to remove are 50, 100, and 150 Hz. Q2: A 2 Hz bandwidth centered at 100 Hz attenuates only the 99–101 Hz range, preserving genuine ripple activity at 80–99 Hz and 101–150 Hz. A 10 Hz bandwidth would suppress the 95–105 Hz range, eliminating ripple-band activity that could represent genuine pathological oscillations and producing false negatives in HFO detection. Q3: No. The transient_notch event marks a segment where the filter's impulse response has not yet stabilized. Any signal — including the interictal spike — in that window is contaminated by filter artifact and cannot be reliably distinguished from genuine neural activity. The spike must be excluded or flagged as occurring within a bad segment before spike-triggered analysis.

---

## Reflection Questions

Answer each in 2–5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. You ran the PSD before filtering, not after. Suppose a colleague argues that this step is unnecessary overhead: "Just apply the notch filter by default to every recording at 60 Hz — it's always there." What is wrong with this reasoning, and what could go wrong in a practical analysis pipeline if this advice were followed?

2. The notch filter is an IIR filter applied using zero-phase (`filtfilt`) processing. Zero-phase filtering is described as essential for preserving the timing of neural events. Explain in your own words why a filter that shifts the phase of a signal by even a few milliseconds would be problematic specifically for epilepsy research. Think about what the timing of an event tells us.

3. You applied the same notch filter to the empty-room noise recording as to the subject's experimental recording. Tutorial 21 (Noise Covariance) will use the noise recording to compute a noise covariance matrix for source reconstruction. If the noise recording had been left unfiltered while the subject data was filtered, what would you predict would happen to the source reconstruction output near 60, 120, and 180 Hz? Why?

4. Welch's method divides the signal into overlapping windows and averages their power spectra. If you changed the window length from 4 seconds to 1 second, how would this affect (a) the frequency resolution of the PSD and (b) the number of windows averaged? Which of these two effects matters more for detecting a narrow artifact peak like 60 Hz powerline noise, and why?

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why each step is necessary, not just what it does: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch: ___/5
- [ ] I understand how this analysis fits into epilepsy research: ___/5
- [ ] I know what can go wrong and how to detect it: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-10-artifactsfilter-guide.md`
- The technical companion: `docs/summaries/tutorial-10-artifactsfilter-companion.md`
- Specifically the section: **Why This Matters** (for ratings below 3 on epilepsy relevance) and **Step 3: Apply the Notch Filter** (for ratings below 3 on reproducibility)

---

## What You Produced in This Lab

Summary of outputs to keep:
| Output | Location | What it represents |
|---|---|---|
| Pre-filter PSD files (x3) | Brainstorm database, nested under each original dataset | Baseline frequency content of each recording before any filtering; used to justify filter choices |
| Post-filter PSD files (x3) | Brainstorm database, nested under each notch-filtered dataset | Verification that powerline peaks were successfully removed |
| Notch-filtered dataset files (x3) | Brainstorm database, subject folder | Cleaned continuous recordings with powerline artifact removed; primary inputs for all subsequent tutorials |
| `transient_notch` event markers | Within each filtered dataset's event list | Mark unreliable edge-effect segments (~500 ms) at the start of each filtered recording |
| Screenshot: pre-filter PSD with peaks annotated | `lab-10-exercise-1-{your-initials}.png` | Documents identified artifact frequencies before filtering |
| Screenshot: pre/post filter PSD comparison | `lab-10-exercise-3-{your-initials}.png` | Verification artifact showing successful powerline peak removal |

These outputs will be used in **Tutorial 11 — Bad Channels** as inputs for identifying and marking individual channels that are too noisy to include in downstream source reconstruction and connectivity analyses. The notch-filtered datasets are the required starting point for bad channel detection.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 10 — ArtifactsFilter](https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter)_
