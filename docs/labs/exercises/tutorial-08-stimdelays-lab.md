# Lab Notebook: Tutorial 8 — Stimulation Delays

> **Estimated time:** 60-75 minutes
> **Difficulty:** Intermediate
> **Dataset required:** AEF (Auditory Evoked Fields) sample dataset
> **Download:** Use the dataset from Tutorial 1: sample_introduction.zip
> **Medical disclaimer:** Research and education only. Not medical advice.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Identify and classify the three sources of stimulation delay in a CTF MEG auditory experiment, and explain which one requires per-trial correction and why.
2. Run the Brainstorm "Detect analog triggers" function on UADC001 to produce corrected "standard" (200 events) and "deviant" (40 events) event groups for both AEF#01 and AEF#02.
3. Parse button press events from the UDIO001 digital response channel and reject bounce artifacts to produce a clean "64" event group with exactly 40 events.
4. Calculate and document the residual constant delay (1.6 ms) remaining after correction and state whether it requires further action.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists, or a new protocol has been created
- [ ] AEF#01 and AEF#02 raw files are linked to the Brainstorm database
- [ ] Both raw files already have event groups from Tutorial 7: `standard` (200 events), `deviant` (40 events), `button` (40 events)
- [ ] You can open the raw viewer for AEF#01 and see the existing event markers

---

## Exercises

### Exercise 8.1: Visualize the Stimulation Delay

**Task:** Display the digital stim channel (UPPT001) and the analog audio channel (UADC001) side by side, zoom to a 200 ms window, and measure the offset between them with your own eyes. Then write down what you observe before running any automated correction.

**Steps:**
1. In the Brainstorm database panel, locate the AEF#01 raw link.
2. Right-click the raw link and select `Stim > Display time series` to open the UPPT001 channel in the signal viewer.
3. Right-click the raw link again and select `ADC V > Display time series` to open the UADC001 channel in a second panel. Arrange the two panels so both are visible simultaneously.
4. Click on any "standard" event marker in the timeline to navigate to that event.
5. Set the display time window to exactly **0.200 s** (200 milliseconds) using the time window control at the top of the signal viewer.
6. Zoom in until the time axis spans only that 200 ms window.
7. Visually locate: (a) the left edge of the rectangular UPPT001 pulse, and (b) the first oscillation of the UADC001 audio waveform.
8. Estimate the horizontal distance between these two points in milliseconds using the time axis ticks.
9. Write your measured estimate in the space below.

_Your measured offset between UPPT001 trigger and UADC001 audio onset:_
> ___ ms

**Expected output:**
A visible horizontal gap of approximately **13 ms** between the sharp rising edge of the UPPT001 rectangular pulse and the first oscillation of the UADC001 audio waveform. The UPPT001 channel should appear as a flat baseline with a sudden step up (digital pulse). The UADC001 channel should appear as a jagged oscillating tone (jagged because 2400 Hz sampling produces approximately 5.5 samples per 440 Hz cycle — this is expected). No Brainstorm files are modified in this exercise.

**Screenshot checkpoint:** Take a screenshot of the dual-channel viewer showing both UPPT001 and UADC001 at the 200 ms window scale, with the 13 ms gap visible. Save it as `lab-08-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The two channels appear to start at the same time — no visible gap | Display window is too wide (e.g., 1 second), compressing the time axis | Reduce the display window to 0.200 s using the time window control; the 13 ms gap becomes invisible at scales larger than ~300 ms |
| UADC001 is flat — shows no audio signal | The auxiliary audio channel was not recorded, or you are looking at the wrong channel | Confirm you selected "ADC V > Display time series" and not another menu option; also verify AEF#01 is a CTF .ds dataset with UADC001 present |
| UPPT001 shows no pulses | You are browsing a portion of the recording with no events | Click directly on a "standard" event marker in the event list to jump to that moment |
| The audio waveform appears very jagged or noisy | Expected at 2400 Hz sampling for a 440 Hz tone | Not a problem — the signal is above the Nyquist minimum; the jagged appearance does not affect detection accuracy |

---

### Exercise 8.2: Detect Corrected Analog Triggers for Both Conditions

**Task:** Run the "Detect analog triggers" function twice on AEF#01 — once for standard tones and once for deviant tones — producing two new corrected event groups: `standard_fix` (200 events) and `deviant_fix` (40 events). Then clean up the event list by deleting the originals and renaming the corrected groups. Repeat the entire process for AEF#02.

**Steps — Part A: Standard tones (AEF#01)**
1. Right-click the AEF#01 raw link in the database panel.
2. Select `File > Detect analog triggers`.
3. In the dialog, configure the following parameters:
   - **Event name:** `standard_fix`
   - **Channel name:** `UADC001`
   - **Amplitude threshold:** Start with `3` (meaning 3 times the signal standard deviation). You will verify whether this is correct in the expected output check below.
   - **Min duration between events:** `200` ms (between the 100 ms tone duration and the >700 ms inter-stimulus interval — this prevents the detector from firing on every oscillation cycle).
   - **Apply band-pass filter:** unchecked (No)
   - **Reference events:** `standard`
   - **Detect falling edge:** unchecked (No)
   - **Remove DC offset:** unchecked (No)
   - **Enable classification:** unchecked (No)
4. Click OK. Wait for the process to complete.
5. Verify the output (see Expected output below). If the count is wrong, see the Troubleshooting table before continuing.

**Steps — Part B: Deviant tones (AEF#01)**
1. Right-click the AEF#01 raw link again.
2. Select `File > Detect analog triggers`.
3. Use the same settings as Part A with these changes only:
   - **Event name:** `deviant_fix`
   - **Reference events:** `deviant`
4. Click OK and wait.

**Steps — Part C: Clean up and save (AEF#01)**
1. In the AEF#01 event list, select the original `standard` group (200 events, uncorrected) and delete it.
2. Select the original `deviant` group (40 events, uncorrected) and delete it.
3. Select `standard_fix` and rename it to `standard`.
4. Select `deviant_fix` and rename it to `deviant`.
5. Save. When Brainstorm prompts you to save changes to the event structure, click **Yes**.
6. After saving, close and re-open the event list to confirm the saved state.

**Steps — Part D: Repeat for AEF#02**
1. Repeat Parts A, B, and C identically for the AEF#02 raw link.

**Expected output:**
After Part B and before Part C, the AEF#01 event list contains four groups: `standard` (200, original), `deviant` (40, original), `standard_fix` (200, corrected), `deviant_fix` (40, corrected).

After Part C is saved, the AEF#01 event list contains exactly three groups:
- `standard` — **200 events** (corrected timing from UADC001)
- `deviant` — **40 events** (corrected timing from UADC001)
- `button` — **40 events** (unchanged from Tutorial 7)

Visually inspect 3-5 events in the corrected `standard` group overlaid on the UADC001 channel. Each corrected marker should sit on the **rising portion** of the audio waveform, approximately 2 samples after the last flat (silent) sample — not in the middle of the oscillation and not on the falling edge.

The same three-group state must exist for AEF#02 after Part D.

**Screenshot checkpoint:** Take a screenshot of the final event list for AEF#01 showing three groups with correct counts. Save it as `lab-08-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| `standard_fix` has more than 200 events (e.g., 250+) | Amplitude threshold is too low — noise transients are being detected | Increase the threshold multiplier (e.g., from 3 to 5) and rerun; delete the incorrect `standard_fix` group first |
| `standard_fix` has fewer than 200 events (e.g., 180) | Amplitude threshold is too high — some real tone onsets are being missed | Decrease the threshold multiplier (e.g., from 3 to 2) and rerun |
| `standard_fix` has 240 events (the total of standard + deviant) | The Reference events field was left blank or set incorrectly | Delete `standard_fix` and rerun with `standard` explicitly entered in the Reference events field |
| After renaming and saving, re-opening still shows four groups | The save dialog was answered No, or the file was not saved before closing | Repeat Part C; when the save prompt appears, always click Yes |
| `deviant_fix` shows markers sitting mid-waveform rather than at onset | Falling edge detection may have been accidentally checked, or threshold is too low | Rerun with "Detect falling edge" unchecked; also increase the threshold if noise is triggering mid-cycle |

---

### Exercise 8.3: Parse Button Press Events from the Digital Response Channel

**Task:** Use the "Read events from channel" function on UDIO001 to extract button press events directly from channel value transitions, producing a new event category labeled "64" with exactly 40 occurrences. Configure the minimum duration filter to reject button bounce artifacts.

**Steps:**
1. Right-click the AEF#01 raw link.
2. Select `File > Read events from channel`.
3. In the dialog, configure:
   - **Channel:** `UDIO001`
   - **Reject events shorter than X samples:** Enter `24` (corresponding to approximately 10 ms at 2400 Hz: 10 ms x 2400 samples/s = 24 samples). This rejects bounce artifacts without eliminating genuine presses.
4. Click OK.
5. Check the event list for the new "64" event category.
6. Verify the count is exactly 40.
7. If the count is wrong, see the Troubleshooting table and adjust the rejection threshold, then rerun.

**Expected output:**
A new event category labeled **"64"** appears in the AEF#01 event list with exactly **40 occurrences**. The number 64 is the decimal value of the bit that fired (2^6 = 64), corresponding to the sixth bit of the UDIO001 integer channel — meaning the subject pressed the sixth button on the response box. No audio channel is involved in this step; timing is read directly from integer value transitions in UDIO001.

**Screenshot checkpoint:** Take a screenshot of the AEF#01 event list showing the "64" group with 40 events alongside the corrected "standard", "deviant", and "button" groups. Save it as `lab-08-exercise-3-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| "64" group has significantly more than 40 events (e.g., 80-120) | Button bounce artifacts are not being rejected — minimum sample threshold is too short | Increase the rejection threshold (e.g., from 24 to 48 samples = ~20 ms) and rerun |
| "64" group has fewer than 40 events (e.g., 35) | The rejection threshold is so long it is eliminating genuine brief presses | Decrease the rejection threshold; 24 samples (10 ms) is a reasonable starting point |
| "64" group does not appear at all | The UDIO001 channel may have a different integer value pattern, or all transitions were filtered | Check the UDIO001 channel visually in the raw viewer; look for transitions and note the integer values present |
| A different group number appears instead of "64" (e.g., "128") | A different button bit was used — the subject pressed a different button than expected | Verify which button the subject used and compare to the bit pattern; "64" = 2^6 (bit 6) |

---

### Exercise 8.4: Parameter Exploration — Amplitude Threshold Sensitivity

**Task:** Change the amplitude threshold in the "Detect analog triggers" dialog from your working value to a very low value (`1` standard deviation) and then to a very high value (`10` standard deviations). Run each separately on AEF#01 for the standard tones only, saving the results under different event names. Compare the event counts you obtain.

**Instructions:**
1. Run "Detect analog triggers" with these settings and note the count:
   - Event name: `test_thresh1`
   - Amplitude threshold: `1`
   - Reference events: `standard`
   - All other settings as in Exercise 8.2
2. Run again with:
   - Event name: `test_thresh10`
   - Amplitude threshold: `10`
   - Reference events: `standard`
   - All other settings as in Exercise 8.2
3. Open the event list and record the count for `test_thresh1` and `test_thresh10`.
4. Compare both counts to the expected 200.
5. Delete `test_thresh1` and `test_thresh10` when you have recorded your observations (do not save them as permanent events).

**Question to answer:** Why does a very low threshold produce too many events, and why does a very high threshold produce too few? In your answer, explain what the detector is actually "seeing" in each case.

_Your answer:_
> ___

**Expected observation:**
- `test_thresh1` will have **more than 200** events. With a threshold of only 1 standard deviation, small noise peaks within the silent intervals — and potentially additional threshold crossings within each tone waveform — are detected as separate trigger events.
- `test_thresh10` will have **fewer than 200** events, possibly substantially fewer. With a threshold of 10 standard deviations, only the largest amplitude oscillation peaks in the highest-amplitude trials cross the threshold; lower-amplitude trials (where the tone was slightly quieter or more distant) are missed entirely.

**Explanation hint:** If the effect was not what you expected, re-read Steps 3 and 4 in `docs/labs/learning-companion/tutorial-08-stimdelays-guide.md`, specifically the sections on amplitude threshold and why per-trial variability in audio level matters.

---

### Exercise 8.5: Epilepsy Context — SPES and Stimulation Delay Correction

**Task:** Imagine you are analyzing Single Pulse Electrical Stimulation (SPES) data recorded with SEEG electrodes in a presurgical epilepsy patient. The stimulator sends a digital pulse to trigger a brief 1 ms current delivery to one SEEG contact pair. You want to measure the N1 component of the cortico-cortical evoked potential (CCEP), which peaks between 15 and 50 ms after stimulus delivery. The stimulator has a jitter of approximately 2 ms (trial-to-trial variability in when the current actually flows after the trigger is sent). Answer the following:

1. Would this 2 ms jitter be acceptable if you are averaging 50 CCEP trials to detect an N1 at 20 ms? Justify your answer using what you learned about jitter and ERP smearing.
2. Unlike the audio experiment in this tutorial, there is no audio channel (UADC001) to record the physical stimulus. What equivalent signal could you record alongside the SEEG data to give you a ground-truth trigger aligned to the actual current delivery?
3. The N1 latency difference between two brain regions is used to estimate signal propagation time in the epileptic network. If the 2 ms jitter is not corrected, what is the maximum error you might introduce into a propagation time estimate between two channels?

**Your answer:**
> ___

**Model answer:**
1. A 2 ms jitter is meaningful for an N1 at 20 ms: the jitter represents 10% of the response latency, and the smearing will broaden and reduce the averaged N1 amplitude. This degrades latency estimates and could cause a real N1 at 20 ms to appear as a broad, flat deflection spanning 18-22 ms — making peak-picking unreliable. For a component at 300 ms, the same 2 ms jitter would be negligible (less than 1% of latency).
2. The analog equivalent of UADC001 for electrical stimulation is a **current monitor output** from the stimulator — most research-grade stimulators (e.g., Grass S88, Digitimer DS5) provide a voltage analog output proportional to the delivered current. Recording this on an auxiliary analog channel and running analog trigger detection on it provides ground-truth trigger timing aligned to actual current onset. A simpler alternative is to record one electrode adjacent to the stimulation site to detect the artifact onset directly, although artifact saturation complicates this.
3. If each trial's trigger has up to 2 ms of random jitter, the apparent propagation time between two channels could differ from the true propagation time by up to 2 ms in either direction — an error of up to 4 ms in the worst case when comparing two trials. For a network where propagation times of 5-15 ms are diagnostically meaningful, this error is unacceptable. See the guide's epilepsy section for further context; research and education only, not medical advice.

---

## Reflection Questions

Answer each in 2-5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. **Jitter versus constant delay:** This tutorial treats the 4.9 ms sound transmission delay (Delay 2) as acceptable without per-trial correction, but treats the 11.5-12.8 ms sound production delay (Delay 1) as requiring per-trial correction. Both are sources of timing imprecision. Explain the fundamental reason why these two delays receive different treatment — your answer should not rely on the word "constant" as a magic explanation but should connect the delay type to what happens to the averaged ERP waveform.

2. **Why the audio channel works:** Using UADC001 as the trigger source eliminates both Delay 1 (jitter) and Delay 3 (anti-aliasing offset) simultaneously, through different mechanisms. Explain the mechanism by which each of the two delays is eliminated — not just that they disappear, but specifically why.

3. **Threshold detection limitations:** The analog trigger detector fires at the first sample where the audio signal exceeds the threshold — not at the true physical onset of the sound. This introduces a small, systematic over-compensation of approximately 3.3 ms. Under what circumstances could this over-compensation itself become a problem? Describe a recording scenario where the threshold-based over-compensation would vary from trial to trial (introducing its own jitter), and explain what you would do differently.

4. **Looking ahead:** The corrected `standard` and `deviant` event groups you produced in this lab will be used in Tutorial 9 (Pipeline Editor) and eventually in Tutorial 15 (Epoching) and Tutorial 16 (Averaging). If you had skipped this tutorial and gone directly to epoching using the original uncorrected triggers, what specific artifact would appear in your averaged ERP and how would it affect your ability to measure peak latency?

---

## Self-Assessment

Rate your confidence (1 = not at all, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why each step is necessary, not just what it does: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch: ___/5
- [ ] I understand how this analysis fits into epilepsy research: ___/5
- [ ] I know what can go wrong and how to detect it: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-08-stimdelays-guide.md`
- The technical companion: `docs/summaries/tutorial-08-stimdelays-companion.md`
- Specifically the section: **"Why This Matters"** (for ratings below 3 on items 1, 2, or 4) or **Step 3: Detect Analog Triggers** (for ratings below 3 on items 3 or 5)

---

## What You Produced in This Lab

Summary of outputs to keep:
| Output | Location | What it represents |
|---|---|---|
| Corrected `standard` event group (200 events) | AEF#01 raw file, Brainstorm database | Trigger timestamps anchored to actual audio onset, jitter eliminated |
| Corrected `deviant` event group (40 events) | AEF#01 raw file, Brainstorm database | Trigger timestamps for deviant tones, jitter eliminated |
| Corrected `standard` and `deviant` events | AEF#02 raw file, Brainstorm database | Same correction applied to the second recording run |
| `button` event group (40 events, unchanged) | AEF#01 and AEF#02, Brainstorm database | Button presses from Tutorial 7, retained without modification |
| `64` event group (40 events) | AEF#01 raw file, Brainstorm database | Button presses parsed directly from UDIO001 digital channel |
| Screenshot: dual-channel viewer | `lab-08-exercise-1-{initials}.png` | Visual evidence of the ~13 ms stim-to-audio offset before correction |
| Screenshot: final event list AEF#01 | `lab-08-exercise-2-{initials}.png` | Three corrected event groups with verified counts |
| Screenshot: event list with "64" group | `lab-08-exercise-3-{initials}.png` | Button event parsed from digital response channel |
| Analysis note (written) | Your lab notebook or notes file | "Residual constant delay: 1.6 ms. Accepted without further correction." |

These outputs will be used in **Tutorial 9 — Pipeline Editor** as the event references for batch processing operations applied across AEF#01 and AEF#02. In **Tutorial 15 — Epoching**, the corrected `standard` and `deviant` groups will be used as the time-locking events for all trial extraction. If these events are missing or uncorrected, all subsequent analysis from epoching onward will contain residual jitter.

---
_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 8 — StimDelays](https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays)_
