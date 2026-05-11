# Lab Notebook: Tutorial 12 — Artifact Detection

> **Estimated time:** 60–75 minutes
> **Difficulty:** Intermediate
> **Dataset required:** sample_introduction (CTF MEG dataset, two runs)
> **Download:** Use the dataset from Tutorial 1: sample_introduction.zip
> **Medical disclaimer:** Research and education only. No output from this lab constitutes medical advice. Epilepsy diagnosis and all clinical decisions require qualified medical professionals.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Visually identify cardiac and ocular artifact morphology in a raw MEG recording before running any automated detection.
2. Execute the three-step artifact detection pipeline (heartbeat detection, blink detection, removal of simultaneous events) for two recording runs and verify the expected event counts.
3. Explain why the event markers produced here are the required input for SSP cleaning in Tutorial 13, and predict what happens to cleaning quality when markers are missing, contaminated, or mis-labeled.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists (or create a new one named `TutorialIntroduction`)
- [ ] Dataset is downloaded and accessible: `sample_introduction.zip`
- [ ] Tutorial 10 (ArtifactsFilter) is complete: filtered raw recordings exist for both runs
- [ ] Tutorial 11 (BadChannels) is complete: bad channels are already marked in both runs
- [ ] Both raw MEG runs (`Run#01` and `Run#02`) are visible in the Brainstorm database panel under your subject

---

## Exercises

### Exercise 12.1: Visual Ground Truth — Identifying Artifacts Before Detection

**Task:** Before running any algorithm, open run #01 and manually locate at least three clear QRS peaks and at least one clear blink waveform. Document their time positions and confirm the reference channel quality is sufficient to support automated detection.

**Steps:**
1. Double-click run #01 in the Brainstorm database panel to open it in the MEG viewer.
2. Set the page length to **3 seconds** using the time window controls at the bottom of the viewer.
3. Set the display layout to **Columns** so each channel is shown on its own row.
4. Select the **CTF LT** sensor group from the channel group selector.
5. Navigate to approximately **19.8 seconds** and locate the ECG channel. Look for the sharp, peaked QRS complex waveform.
6. Record the time position of three consecutive QRS peaks in the table below.
7. Navigate to approximately **20.8 seconds** and locate the VEOG channel. Look for the large, smooth triangular deflection of a blink.
8. Confirm that at the same time as each QRS peak, a small synchronized deflection appears across multiple MEG sensor columns.
9. Navigate to approximately **0–30 seconds** total and count how many QRS peaks you can identify by eye. Write the count in the space below.

**QRS peak time positions (fill in):**

| Peak # | Approximate time (seconds) | Does the MEG sensor column show a synchronized deflection? (Yes/No) |
|---|---|---|
| 1 | ___ | ___ |
| 2 | ___ | ___ |
| 3 | ___ | ___ |

**Estimated QRS count in first 30 seconds (by eye):** ___

**Expected output:**
You should be able to see at minimum three sharp QRS peaks in the ECG channel within the first 30 seconds of the recording. At each QRS peak, the MEG sensor columns should show a small but synchronous deflection. The VEOG channel should show at least one clear smooth large-amplitude triangle between 20–30 seconds. The ECG and VEOG channels should both look like a clean physiological signal — not a flat line, not random noise. If either channel looks like noise rather than physiology, do not proceed past this exercise.

**Screenshot checkpoint:** Set the viewer to show the ECG and VEOG channels alongside three MEG channels around 19–22 seconds. Take a screenshot and save it as `lab-12-exercise-1-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| ECG channel shows a flat line across the whole recording | The ECG electrode was disconnected during acquisition or the channel was mislabeled | Inspect all available channels for any that show a cardiac waveform; if none exist, you must use manual event marking (Tutorial 7: EventMarkers) as a fallback |
| ECG channel shows random high-frequency noise rather than a clear QRS | Poor ECG electrode contact, or a movement artifact has been amplified in this channel | Note the noise character, proceed cautiously, and plan to verify your automated detection counts carefully in Exercise 12.2 |
| VEOG channel looks similar to MEG sensor channels — small amplitude, many fast fluctuations | The display amplitude scale is set too large, compressing the VEOG trace | Right-click the VEOG channel and adjust the display gain for that channel specifically, or rescale the page |
| No synchronized deflection visible in MEG channels at ECG peaks | Correct — cardiac artifact propagation to MEG is often small in amplitude and may not be visible in column view | This is normal; it will become clear after SSP cleaning in Tutorial 13 demonstrates the difference |

---

### Exercise 12.2: Automated Cardiac and Blink Detection — Run #01

**Task:** Run the full three-step artifact detection pipeline on run #01 and verify that the event counts match the expected physiological benchmarks.

**Steps:**
1. In the Brainstorm Process panel, confirm that run #01 is the active input file (Process1 tab).
2. Navigate to `Artifacts > Detect heartbeats`.
3. In the dialog, set:
   - Channel name: `ECG`
   - Time window: `All file`
   - Event name: `cardiac`
4. Click Run. Wait for the process to complete.
5. Check the Events panel — count the number of "cardiac" events now listed.
6. Without changing the input, navigate to `Artifacts > Detect eye blinks`.
7. In the dialog, set:
   - Channel name: `VEOG`
   - Time window: `All file`
   - Event name: `blink`
8. Click Run. Check the Events panel — count the number of "blink" events now listed.
9. Navigate to `Artifacts > Remove simultaneous`.
10. In the dialog, set:
    - Remove events named: `cardiac`
    - When too close to events: `blink`
    - Minimum delay: `250 ms`
11. Click Run. Record the new cardiac event count.
12. Fill in the verification table below.

**Event count verification table (fill in your values):**

| Detection step | Your event count | Expected count | Within acceptable range? (±15%) |
|---|---|---|---|
| Cardiac events (before simultaneous removal) | ___ | 464–465 | ___ |
| Blink events | ___ | 15 | ___ |
| Cardiac events (after simultaneous removal) | ___ | 456 | ___ |

**Acceptable range calculation:** For the cardiac count, the expected 77 bpm over 360 seconds gives 360 × 77 / 60 = 462 events. A ±15% range means any count between 393 and 531 is physiologically plausible. If your count falls outside this range, investigate before continuing.

**Expected output:**
After all three steps, the Events panel for run #01 should show a "cardiac" category with approximately 456 events and a "blink" category with approximately 15 events. Navigate to at least five "cardiac" markers in the viewer and confirm each lands on or within 50 ms of a visible QRS peak in the ECG channel. Navigate to at least three "blink" markers and confirm each lands at the peak of a smooth large-amplitude VEOG deflection.

**Screenshot checkpoint:** Open the Events panel showing both event categories with their counts, then take a screenshot saved as `lab-12-exercise-2-events-{your-initials}.png`. Then navigate to one cardiac marker in the viewer and take a second screenshot saved as `lab-12-exercise-2-viewer-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| Zero cardiac events detected | Channel named differently in recording (e.g., `EKG` instead of `ECG`) | Open the channel file, find the exact channel name, and re-run with the corrected name |
| Cardiac event count is below 100 or above 1000 | ECG channel quality is too poor for reliable automated detection | Visually inspect the ECG channel; if noisy, try adjusting threshold or fall back to manual marking |
| Zero blink events detected | HEOG used instead of VEOG, or VEOG channel name is different | Confirm the exact VEOG channel name from the channel list and re-run |
| Cardiac count does not decrease after "Remove simultaneous" step | Event category names were mistyped in the dialog (case-sensitive) | Check that "cardiac" and "blink" are spelled exactly as they appear in the Events panel, then re-run |
| Cardiac count decreases by more than 50 events after simultaneous removal | Minimum delay was set too high (e.g., 2500 ms instead of 250 ms) | Re-run the simultaneous removal step with the correct 250 ms delay |

---

### Exercise 12.3: Batch Pipeline — Apply Detection to Run #02

**Task:** Apply the identical three-step detection pipeline to run #02 using the Brainstorm pipeline editor for batch consistency, then compare event counts between runs.

**Steps:**
1. Switch the Process1 input to run #02.
2. Add the same three processes in the same order as Exercise 12.2:
   - `Artifacts > Detect heartbeats` (ECG, All file, event name: cardiac)
   - `Artifacts > Detect eye blinks` (VEOG, All file, event name: blink)
   - `Artifacts > Remove simultaneous` (remove: cardiac, near: blink, delay: 250 ms)
3. Run the full pipeline.
4. Record the event counts for run #02 in the table below.
5. Compare the counts to run #01 and fill in the difference column.

**Cross-run comparison table (fill in):**

| Metric | Run #01 (from Exercise 12.2) | Run #02 (your value) | Expected Run #02 | Difference (Run#02 - Run#01) |
|---|---|---|---|---|
| Cardiac events (after removal) | ___ | ___ | ~463 | ___ |
| Blink events | ___ | ___ | 19 | ___ |

**Interpretation question:** The expected blink count in run #02 is 19 compared to 15 in run #01. Write one sentence explaining why blink rate can legitimately vary between two recording sessions on the same day.

_Your answer:_
> ___

**Expected output:**
Run #02 should show approximately 472 cardiac events before simultaneous removal and approximately 19 blink events. The difference in cardiac events between runs should be less than 15% of either run's count — a larger difference indicates a recording quality problem in one of the runs. After processing, open run #02 in the viewer and navigate to at least three cardiac markers and two blink markers. Confirm each marker is correctly placed on a visible ECG or VEOG feature.

**Screenshot checkpoint:** Show the database panel with both run #01 and run #02 expanded to display their event categories and counts. Save as `lab-12-exercise-3-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| Run #02 cardiac count is less than half that of run #01 | ECG electrode had poor contact during run #02 specifically, or the channel was disconnected | Visually inspect the ECG channel in run #02; if it looks degraded, note this limitation and plan for reduced cleaning quality in run #02 |
| The pipeline editor does not recall the steps from run #01 processing | Processes were not saved as a pipeline after run #01 | Manually re-add all three processes in the correct order; consider saving them as a named pipeline for future use |
| Run #02 shows no blink events despite run #01 having 15 | Subject may have had eyes closed during run #02, or VEOG recording was compromised | Visually inspect the VEOG channel in run #02 and document your finding in the space below the table |

---

### Exercise 12.4: Parameter Exploration — Shape Classification Threshold

**Task:** Run the shape correlation classification process on the blink events in run #01 using the default threshold of 0.8, then attempt to run it again at a threshold of 0.95 and observe what changes.

**Steps:**
1. Select run #01 in the database panel.
2. Navigate to `Events > Classify by shape`.
3. Set:
   - Shape correlation threshold: `0.8`
   - Minimum events per category: `5`
   - Event category to classify: `blink`
4. Run the process. Record how many blink subcategories appear in the Events panel and how many total blink events survive across all subcategories.
5. Undo or re-run heartbeat and blink detection on run #01 to restore the original unclassified blink events (or work on a copy).
6. Re-run `Events > Classify by shape` with:
   - Shape correlation threshold: `0.95`
   - Minimum events per category: `5`
   - Event category to classify: `blink`
7. Record how many blink subcategories appear and how many total events survive.

**Results table (fill in):**

| Threshold | Subcategories created | Total blink events surviving | Any subcategories deleted for having fewer than 5 events? |
|---|---|---|---|
| 0.8 (default) | ___ | ___ | ___ |
| 0.95 (strict) | ___ | ___ | ___ |

**Question to answer:** Why does raising the correlation threshold from 0.8 to 0.95 risk deleting all blink events entirely when the total blink count is small (15 events)? Write your answer in 2–3 sentences.

_Your answer:_
> ___

**Expected observation:** At threshold 0.8, you should see one or a small number of blink subcategories, each with at least 5 events surviving. At threshold 0.95, the 15 blink events may fragment into many small groups of 2–3 events each, all of which fall below the minimum-5-event cutoff and are automatically deleted — leaving zero blink events. This demonstrates the interaction between event count, morphological variability, and the minimum category size filter.

**Explanation hint:** If the effect was not what you expected, re-read the "Artifacts classification by shape correlation" section (Step 6) in `docs/labs/learning-companion/tutorial-12-artifactsdetect-guide.md`, paying attention to the relationship between threshold, fragmentation, and the minimum events per category cutoff.

---

### Exercise 12.5: Epilepsy Context — Artifact Detection in High-IED-Rate Recordings

**Task:** Consider a scenario where you are processing a 10-minute interictal MEG session from a patient with drug-resistant frontal lobe epilepsy. The patient has a high rate of interictal epileptic discharges (IEDs) in frontal channels, blinks frequently due to anxiety, and the ECG electrode had suboptimal contact. Answer the questions below.

**Part A:** You run `Artifacts > Detect heartbeats` and obtain 912 cardiac events for the 600-second recording (the expected count for 77 bpm is approximately 770 events). You suspect false detections. List two channel inspection steps you would take before adjusting the threshold.

_Your answer:_
> ___

**Part B:** You run `Artifacts > Detect eye blinks` and obtain 180 blink events for the 10-minute session (one blink every 3.3 seconds). This is a much higher rate than the tutorial dataset. Explain what effect this high blink rate might have on the "Remove simultaneous events" step, and whether you would change the minimum delay parameter.

_Your answer:_
> ___

**Part C:** The patient has frequent IEDs in frontal channels. After running `Artifacts > Detect bad channels: Peak-to-peak`, several frontal channels are flagged as "bad." Should you accept this flag? What would you do instead?

_Your answer:_
> ___

**Model answers:**
- Part A: (1) Open the ECG channel in the viewer and look for large non-QRS transients, flat segments, or saturated sections that may be triggering the detector. (2) Navigate to several of the 912 detected markers and check whether each marker lands on a genuine QRS peak or on noise. If many markers land on noise features, the threshold needs to be raised.
- Part B: With 180 blink events and approximately 770 cardiac events, the probability of temporal overlap at 250 ms is higher than in the tutorial dataset. A disproportionate number of cardiac events may be removed, potentially leaving fewer than the 200 clean cardiac events typically recommended for robust SSP computation. You would check the cardiac count after simultaneous removal and consider reducing the minimum delay to 150 ms if too many cardiac events are being lost.
- Part C: Do not accept the peak-to-peak flag for frontal channels without visual inspection. A frontal channel with frequent high-amplitude IEDs will score as high peak-to-peak even though it contains scientifically critical signal. Visually inspect the flagged channels, compare their power spectral density to neighboring channels, and mark a channel bad only if it shows genuine recording artifact (noise, drift, saturation) rather than epileptic brain activity.

---

## Reflection Questions

Answer each in 2–5 sentences. These questions require genuine conceptual understanding — rephrasing text from the guide is not a complete answer.

1. **Cascade effect:** Suppose you skip Step 4 (Remove simultaneous) and include all 465 cardiac events in the SSP training set for run #01. The resulting SSP spatial filter is trained on a mixture of pure cardiac events and nine composite cardiac-plus-blink events. Describe in your own words why a filter trained on mixed training data produces worse artifact cleaning than one trained on pure cardiac events only — think about what the filter is mathematically trying to do.

2. **Cross-run consistency:** You have two MEG runs from the same subject recorded 15 minutes apart. Run #01 yields 456 clean cardiac events and run #02 yields 463. A colleague suggests that because the counts differ slightly, you should re-run detection with a stricter threshold on run #02 to force them to match. Is this good scientific practice? What principle does it violate?

3. **Limitation and failure mode:** Automated heartbeat detection uses the ECG channel as a reference. Identify one scenario — other than ECG electrode disconnection — where this detection would systematically fail or produce highly inaccurate event counts, and explain the physiological or technical reason.

4. **Forward thinking:** The "cardiac" and "blink" event markers you created are described as the "training data" for SSP cleaning in Tutorial 13. What specific property of these event markers determines the accuracy of the SSP spatial filter, and what would happen to the filter quality if you provided markers that were systematically 200 ms late relative to the true heartbeat peaks?

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why each step is necessary, not just what it does: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch: ___/5
- [ ] I understand how this analysis fits into epilepsy research: ___/5
- [ ] I know what can go wrong and how to detect it: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-12-artifactsdetect-guide.md`
- The technical companion: `docs/summaries/tutorial-12-artifactsdetect-companion.md`
- Specifically the sections: "Step 1: Visual Identification" (for visualization skills), "Step 4: Remove Simultaneous" (for understanding training set purity), and "How This Connects to Epilepsy Research" (for clinical context)

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| "cardiac" event category, run #01 | Events panel in run #01 within Brainstorm database | ~456 clean heartbeat timestamps after simultaneous event removal; primary SSP training data for cardiac artifact cleaning |
| "blink" event category, run #01 | Events panel in run #01 within Brainstorm database | ~15 eye blink timestamps; primary SSP training data for ocular artifact cleaning |
| "cardiac" event category, run #02 | Events panel in run #02 within Brainstorm database | ~463 clean heartbeat timestamps for run #02 |
| "blink" event category, run #02 | Events panel in run #02 within Brainstorm database | ~19 eye blink timestamps for run #02 |
| Screenshot: viewer at 19–22 seconds | `lab-12-exercise-1-{your-initials}.png` | Visual ground truth showing ECG and VEOG artifact morphology before automated detection |
| Screenshot: Events panel with counts | `lab-12-exercise-2-events-{your-initials}.png` | Record of detected event counts after all three pipeline steps on run #01 |
| Screenshot: viewer at detected cardiac marker | `lab-12-exercise-2-viewer-{your-initials}.png` | Verification that detected events align with visible ECG peaks |
| Screenshot: both runs with event categories | `lab-12-exercise-3-{your-initials}.png` | Cross-run comparison of event counts and pipeline consistency |

These outputs will be used in **Tutorial 13 — Artifacts: SSP and ICA** as inputs to compute spatial filters. The SSP process will read the "cardiac" and "blink" event markers by name, extract short epochs around each event, and compute a principal component that captures the artifact topography. Without the markers produced in this lab, Tutorial 13 cannot proceed.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 12 — Artifact Detection](https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect)_
