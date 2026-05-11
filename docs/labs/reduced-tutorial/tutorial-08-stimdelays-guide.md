# Tutorial 8: Stimulation Delays — Practical Guide

> **Difficulty level:** Intermediate
> **Estimated time:** 45-60 minutes
> **Prerequisites:** Tutorials 1-7 completed; raw files AEF#01 and AEF#02 linked to the Brainstorm database with event markers from Tutorial 7
> **Source:** [Brainstorm Tutorial 8 — StimDelays](https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays)
> **Medical note:** This guide is for research and education only. Not medical advice.

---

## What You Will Accomplish

By the end of this tutorial you will have replaced imprecise digital trigger timestamps in two raw MEG recordings (AEF#01 and AEF#02) with corrected event markers derived from the actual recorded audio signal. You will produce a cleaned event list for each recording containing corrected "standard" (200 events) and "deviant" (40 events) triggers aligned to true stimulus onset, along with parsed button press events from the digital response channel. You will also understand exactly how much residual timing error remains and whether it matters for your analysis.

## Why This Matters

When a stimulus computer sends a trigger, a clock starts. But the trigger fires at the moment the computer's software writes a pulse — not at the moment the sound enters the subject's ear or the light reaches their eyes. In a typical MEG auditory experiment, that gap is not zero and, critically, it is not constant: it varies from trial to trial by fractions of a millisecond. This trial-to-trial variability is called jitter. Jitter cannot be fixed by subtracting a single number from all timestamps; each trial must be individually corrected using a direct recording of the physical stimulus. Without this correction, averaged event-related potentials (ERPs) are smeared and flattened, phase-based connectivity measures are systematically underestimated, and any latency measurement you report contains hidden uncertainty. In epilepsy research specifically, cortico-cortical evoked potential (CCEP) analyses using SEEG stimulation depend on sub-millisecond trigger precision to produce valid latency estimates of the N1 component — the earliest indicator of inter-regional connectivity. The workflow in this tutorial teaches the universal skill of characterizing and correcting these delays regardless of your recording system.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 1: Create Protocol
- [ ] Tutorial 2: Import Anatomy
- [ ] Tutorial 3: Display the Anatomy
- [ ] Tutorial 4: Channel File
- [ ] Tutorial 5: Review Raw
- [ ] Tutorial 6: Multiple Windows
- [ ] Tutorial 7: Event Markers (AEF#01 and AEF#02 must have "standard", "deviant", and "button" event groups)

**Key Terms** _(defined here so you do not need to stop and look them up)_

| Term | Plain-language definition |
|---|---|
| Stimulation delay | The time lag between the moment the stimulus computer records a trigger and when the stimulus actually arrives at the subject's sensory system. |
| Jitter | Trial-to-trial variability in stimulation delay. Because it changes on every trial, jitter cannot be corrected with a single fixed subtraction — it smears the averaged ERP. |
| Analog trigger detection | Finding trigger times by inspecting a continuous voltage recording of the actual stimulus (e.g., an audio waveform) rather than relying on the digital stim channel. |
| Amplitude threshold | The detection criterion: a trigger is placed at the first moment the signal amplitude exceeds X times the signal's standard deviation. |
| Rising edge | The positive-going transition in a signal — the beginning of a sound or light flash. This is the moment you want your trigger to mark. |
| Falling edge | The negative-going transition — the end of a stimulus. Marking this instead of the onset is a common detection error. |
| Anti-aliasing filter delay | A constant 4-sample delay (1.67 ms at 2400 Hz) that CTF MEG systems introduce in all analog channels (MEG, EEG, audio) but not in digital channels (stim, response). |
| Digital channel | A channel carrying integer-valued signals (e.g., UPPT001 stim channel, UDIO001 button channel). Not subject to anti-aliasing filtering. |
| Analog channel | A channel carrying continuous voltage signals (e.g., MEG sensors, UADC001 audio). Subject to anti-aliasing filtering, introducing the 1.67 ms constant delay. |
| UPPT001 | The CTF stim channel name. It records the digital pulse the stimulus computer sends at the moment it commands the stimulus — before the sound is produced. |
| UADC001 | The CTF auxiliary analog channel recording a copy of the actual audio signal played to the subject. This is your ground-truth timing reference. |
| UDIO001 | The CTF digital response channel recording button presses from the subject's response box. |
| Button bouncing | A button press causes the contacts to bounce — rapidly making and breaking connection — for the first 1-20 ms. This can look like several presses to the recording system. |
| DC offset removal | Subtracting the signal mean to center it around zero before detection. Needed when the signal rests at a high constant voltage (common with photodiode signals). |
| Photodiode | An optical sensor placed on the stimulus display screen to measure exactly when light changes occur. The audio channel (UADC001) serves an equivalent role in this tutorial. |

---

## Step-by-Step Instructions

### Step 1: Understand the Three Sources of Delay

**What you are doing:** Learning the taxonomy of delays in your recording system before touching any data.

**Why:** Some delays are jittered (dangerous — must be corrected per trial), and some are constant (safe — can be noted or corrected post-hoc). Treating them identically is the single most common mistake in ERP research.

**Instructions:**

The recording system in this tutorial produces three distinct delays between the digital trigger and the moment sound enters the subject's ear:

**Delay 1 — Sound production delay (11.5 to 12.8 ms, std = 0.3 ms)**
This is caused by the Matlab Psychophysics Toolbox, the operating system scheduler, and the sound card hardware. The key fact: it is *jittered*. On every trial it is a slightly different value. When you average 200 trials with different individual delays, the ERP peak smears across approximately 1.3 ms of time. This is the delay you must correct.

**Delay 2 — Sound transmission delay (4.8 to 5.0 ms, std = 0.08 ms)**
This is the time for sound to travel from the speaker to the subject's ear at the speed of sound (~343 m/s). At 5 ms, the speaker is approximately 1.7 m away. This delay is nearly constant (std = 0.08 ms is negligible). It shifts every trial equally, so it does not smear the ERP — it only biases the absolute latency reading. This tutorial does not correct it.

**Delay 3 — CTF anti-aliasing filter delay (4 samples = 1.67 ms at 2400 Hz)**
The CTF MEG system applies a low-pass anti-aliasing filter to all analog channels before they are digitized. This filter introduces a constant 4-sample delay in analog channels that is absent from digital channels. This means that if you epoch the MEG data (analog) using the stim channel (digital) as your time zero, your MEG signal is already 1.67 ms late relative to the trigger. This delay is eliminated later in the tutorial when you switch from the digital stim channel to the analog audio channel as your trigger source — because both the trigger and the MEG signal will then be on the same "analog timeline."

**What you should see:** No change in Brainstorm yet. This is a conceptual step. After reading this, you should be able to explain why Delay 1 is the only one that requires per-trial correction.

> **Common mistake:** Researchers sometimes apply a single fixed time correction equal to the mean of Delay 1 (e.g., subtracting 12 ms from all trigger timestamps). This shifts all events but leaves the jitter intact. The averaged ERP will have its zero centered correctly but will still be smeared by the 1.3 ms range of variability. The result looks slightly better but the fundamental problem remains.

> **Verify your work:** You can verify your conceptual understanding with a simple question: "If I subtract 12 ms from every trigger timestamp, does that fix the jitter?" The answer is no. Jitter means each trial has a *different* delay; only measuring each trial individually can fix it.

---

### Step 2: Visually Confirm the Delay

**What you are doing:** Displaying the digital stim channel (UPPT001) and the analog audio channel (UADC001) side by side to see the ~13 ms offset with your own eyes.

**Why:** Before running any automated process, you need to confirm that the audio channel actually recorded the sound clearly, that the offset is real, and that the signal quality is sufficient for automated detection. This is your sanity check.

**Instructions:**

1. In the Brainstorm database panel, find the AEF#01 raw link.
2. Right-click the raw link and select `Stim > Display time series` to open the UPPT001 (digital stim) channel.
3. Right-click the raw link again and select `ADC V > Display time series` to open the UADC001 (audio) channel.
4. Navigate to any "standard" trigger event in the recording.
5. Set the display window to **0.200 s** (200 milliseconds). This short window is necessary to see millisecond-scale delays — a longer window would compress the time axis and make the delay invisible.
6. Look at the two signals aligned on the time axis. You will see the UPPT001 stim channel produce a sharp rectangular pulse. Approximately 13 ms later, the UADC001 channel will show the onset of the audio waveform.

**What you should see:** A clear horizontal offset between the sharp rectangular pulse in UPPT001 and the beginning of the oscillating audio waveform in UADC001. The offset should be approximately 13 ms. You will also notice that the 440 Hz tone appears "jagged" rather than a smooth sine wave, because 2400 Hz sampling produces only about 5.5 samples per cycle — this is expected and is not a problem for detection.

> **Common mistake:** Using a display window that is too wide (e.g., 1 second or more) will compress the time axis so that a 13 ms offset looks like zero. You must zoom in to the 200 ms scale to see this delay clearly. Similarly, do not be alarmed by the jagged appearance of the 440 Hz tone — the sampling rate is above the Nyquist minimum and the tone is still detectable.

> **Verify your work:** You should be able to measure an approximately 13 ms gap between the left edge of the UPPT001 pulse and the first oscillation of the UADC001 waveform. If the two channels appear to start at the same time, either you are not zoomed in far enough or there is a display configuration issue.

---

### Step 3: Detect Corrected Triggers for Standard Tones

**What you are doing:** Running the "Detect analog triggers" function on the UADC001 audio channel to create a new event group called "standard_fix" whose timestamps are aligned to the actual moment each standard tone began playing.

**Why:** This is the core correction step. By detecting the onset of the audio signal itself — rather than trusting the digital stim channel — you measure Delay 1 independently on every single trial and anchor your trigger to the true stimulus onset. After this step, Delay 1 has been eliminated. Delay 3 is also eliminated because your trigger is now on the analog timeline.

**Instructions:**

1. Right-click the AEF#01 raw link in the Brainstorm database panel.
2. Navigate to `File > Detect analog triggers`.
3. In the dialog that appears, configure the following parameters:

   - **Event name:** `standard_fix`
     This is the name for the new corrected event group. Choose it to distinguish the corrected triggers from the original ones.

   - **Channel name:** `UADC001`
     This is the audio channel where detection will be performed.

   - **Amplitude threshold:** Set to a value of X times the signal's standard deviation.
     _How to choose:_ The threshold is expressed as a multiplier of the standard deviation computed over the entire file. A value around 3 to 5 standard deviations is appropriate for a clean audio recording with high signal-to-noise ratio. If your threshold is too low, random noise transients will generate false detections and you will end up with more events than you started with. If it is too high, some real onsets will be missed. You will verify this in the check below.
     _[CONTENT GAP: The exact numerical value used in the tutorial source is not specified. Start with 3 and adjust based on the verification check.]_

   - **Min duration between events:** Set to a value between 100 ms and 700 ms.
     The standard tone lasts 100 ms. The inter-stimulus interval is greater than 700 ms. Setting the minimum between events somewhere in this range prevents the detector from firing on every oscillation cycle of the tone (which would produce hundreds of false events per stimulus) while still allowing detection of closely spaced stimuli.
     _[CONTENT GAP: The exact value used in the tutorial source is not specified.]_

   - **Apply band-pass filter:** No (leave unchecked).
     The audio onset is clearly visible in the broadband recording. Filtering could introduce phase distortions that shift the detected onset time.

   - **Reference events:** `standard`
     This is the most important parameter. By providing the existing (uncorrected) "standard" event group as a reference, the detector will only search for audio onsets in the neighborhood of each existing standard trigger. This ensures that the 200 standard tone onsets are detected separately from the 40 deviant tone onsets. Without this parameter, all audio transients would be pooled into a single undifferentiated event group.

   - **Detect falling edge:** No (leave unchecked).
     You want the onset (rising edge) of the sound, not the offset.

   - **Remove DC offset:** No (leave unchecked).
     The audio signal oscillates around zero. DC offset removal would only be needed for signals that rest at a high baseline voltage, such as a photodiode connected through a pull-up resistor.

   - **Enable classification:** No (leave unchecked or as default).
     Classification attempts to auto-sort events by waveform morphology. It is not needed here because reference events already separate the conditions.

4. Click OK and wait for the process to complete.

**What you should see:** A new event group named "standard_fix" appears in the event list for AEF#01. Expand it and confirm it contains exactly **200 events** — the same count as the original "standard" group. If you have more than 200, your threshold is too low (false positives). If you have fewer, your threshold is too high (missed detections).

> **Common mistake:** Forgetting to set the reference events field. Without it, the detector scans the entire file for audio transients above the threshold and lumps standard and deviant tone onsets together into one event group. You would end up with 240 events instead of 200, and there would be no way to distinguish the two conditions downstream.

> **Verify your work:** Click on the "standard_fix" event group and visually inspect several events overlaid on the UADC001 channel. Each corrected marker should appear on the rising portion of the audio waveform — specifically approximately 2 samples after the last flat (silent) sample. The marker should NOT be sitting in the middle of the oscillation or on the falling edge. If markers appear at random positions within the tone, the threshold is set incorrectly.

---

### Step 4: Detect Corrected Triggers for Deviant Tones

**What you are doing:** Repeating the analog trigger detection for the deviant tones, creating a "deviant_fix" event group.

**Why:** Both stimulus conditions require independently corrected triggers. The deviant tones have a different audio waveform than the standard tones, and they occurred at different moments in the recording. Using the "deviant" reference event group constrains the detector to search only near those 40 moments.

**Instructions:**

1. Right-click the AEF#01 raw link again.
2. Navigate to `File > Detect analog triggers`.
3. Use identical settings to Step 3 with one critical change:

   - **Event name:** `deviant_fix`
   - **Reference events:** `deviant` (change from "standard" to "deviant")
   - All other parameters remain the same.

4. Click OK.

**What you should see:** A new event group named "deviant_fix" appears in the event list with exactly **40 events** — matching the original "deviant" group count.

> **Common mistake:** Using "standard" as the reference events when running the deviant detection. This would assign all detections to the neighborhoods of standard trials, meaning the deviant_fix group would contain detections near standard events — completely wrong. Every condition in a multi-condition paradigm needs its own detection run with its own reference group.

> **Verify your work:** Confirm the count is exactly 40 events. Inspect several "deviant_fix" markers overlaid on the UADC001 channel to confirm they sit on the rising edge of deviant tone onsets, not in the middle of the waveform or near standard tone positions.

---

### Step 5: Clean Up and Rename the Corrected Triggers

**What you are doing:** Deleting the original (uncorrected) "standard" and "deviant" event groups, renaming "standard_fix" to "standard" and "deviant_fix" to "deviant", and saving.

**Why:** Keeping both the original and corrected groups with similar names is an invitation for error. All downstream steps — epoching, averaging, source analysis, connectivity analysis — select events by name. If uncorrected groups survive in the file, a future analysis step might accidentally use them.

**Instructions:**

1. In the event list for AEF#01, select the original "standard" event group (the one with uncorrected triggers).
2. Delete it.
3. Select the original "deviant" event group.
4. Delete it.
5. Select "standard_fix" and rename it to `standard`.
6. Select "deviant_fix" and rename it to `deviant`.
7. Save the file. Brainstorm will prompt you to save changes to the event structure. Answer **Yes**.
8. Confirm the final event list shows:
   - `standard` — 200 events (corrected)
   - `deviant` — 40 events (corrected)
   - `button` — 40 events (unchanged)

9. **Repeat Steps 3, 4, and 5 for AEF#02.** Both raw files must be corrected.

**What you should see:** After saving, the event list for AEF#01 (and later AEF#02) contains only "standard" (200), "deviant" (40), and "button" (40). No "_fix" groups remain, and no original uncorrected groups remain.

> **Common mistake:** Forgetting to save after renaming. Brainstorm stores event modifications in a companion .mat file that is separate from the raw recording data. If the session closes without saving, all corrections since the last save are permanently lost and you will need to repeat Steps 3 through 5 from the beginning. When Brainstorm prompts you to save, always answer Yes at this step.

> **Verify your work:** After saving and closing the event editor, re-open the event list for AEF#01. Confirm the three event groups are present with the correct counts. If you see four groups (two original plus two fix), the rename or delete step was not saved.

---

### Step 6: Read Button Press Events from the Digital Response Channel

**What you are doing:** Parsing the UDIO001 digital response channel to extract button press events directly from transitions in the channel's integer values, producing a new "64" event category.

**Why:** The subject pressed a button every time they heard a deviant tone. The timing of those button presses is recorded in UDIO001 as transitions between integer values. Rather than relying on events manually marked in Tutorial 7, you can extract button press times directly from the raw channel data for maximum timing accuracy.

**Instructions:**

1. Right-click the AEF#01 raw link.
2. Navigate to `File > Read events from channel`.
3. In the dialog, configure:

   - **Channel:** `UDIO001`
     This is the digital integer-valued channel where button presses are encoded. Each physical button corresponds to one bit position in the integer. A button press causes a transition from 0 to a power of 2 (e.g., 64 = 2^6 for the sixth button bit).

   - **Reject events shorter than X samples:** Set a minimum duration to reject button bounce artifacts.
     _Why this matters:_ When a button is physically pressed, the mechanical contacts bounce — rapidly making and breaking connection — for up to 20 ms before settling. This produces a burst of fast transitions that look like multiple presses. Setting a minimum event duration (for example, the equivalent of 10-20 ms in samples) allows the detector to skip these spurious transitions and keep only genuine sustained presses.
     _Additionally,_ if your data was downsampled from the hardware acquisition rate, the downsampling process can create intermediate integer values at transition boundaries (for example, a value of 96 appearing briefly where only 64 was expected). These artifacts also last only 1-2 samples and are eliminated by the same minimum-duration gate.
     _[CONTENT GAP: The exact minimum sample count used in the tutorial source is not specified.]_

4. Click OK.

**What you should see:** A new event category labeled **"64"** (the decimal value of the bit that fired) appears in the event list with **40 occurrences**. This matches the expected number of deviant-triggered button presses.

> **Common mistake:** Setting the rejection duration too long. This will eliminate legitimate button presses that happened to be brief. For most standard response boxes, button bounce settles within 5 ms. A minimum duration corresponding to 10-20 ms provides adequate protection without missing real responses. Setting it too short (e.g., 1 sample) fails to reject bounce artifacts.

> **Verify your work:** The "64" event group should contain exactly 40 events. If you see significantly more (e.g., 80 or 120), button bounce artifacts are being detected and your rejection duration is too short. If you see fewer than 40, the rejection duration is too long.

---

### Step 7: Assess the Remaining Delay

**What you are doing:** Calculating how much timing error remains after correction and deciding whether it requires further action.

**Why:** No correction is perfect. The analog trigger detector fires not at the precise first sample of audio onset but at the first sample where the signal exceeds the detection threshold. For a gradually rising waveform, this is slightly *after* the true onset. Understanding the residual error tells you whether your latency measurements are trustworthy for your specific analysis.

**Instructions:**

This is an analytical reasoning step. No new Brainstorm operations are required.

After correction, here is the accounting of what remains:

- **Delay 1 (jittered sound production, 11.5-12.8 ms):** Eliminated. Your triggers now come from the audio channel, measured trial by trial.

- **Delay 3 (CTF anti-aliasing, 1.67 ms):** Eliminated. Because both your corrected trigger (from UADC001) and your MEG signals are now analog channels, they share the same 4-sample delay. The offset between them is zero.

- **Delay 2 (sound transmission, 4.9 ms):** Partially present. The audio channel records the sound at the microphone, not at the subject's ear. However, the detection threshold crosses slightly after the true onset, introducing an **over-compensation of approximately 3.3 ms** (the threshold-crossing occurs 3.3 ms after the first audio sample, because the tone rises gradually). This over-compensation partially cancels Delay 2.

The net residual constant delay is:

  Delay 2 minus over-compensation = 4.9 ms minus 3.3 ms = **1.6 ms constant**

This 1.6 ms is constant (the same on every trial), not jittered. It does not smear the ERP. It shifts every latency measurement by 1.6 ms in the same direction.

**Is 1.6 ms acceptable?**
- For standard ERP components (N1 at ~100 ms, P300 at ~300 ms): yes, 1.6 ms is negligible.
- For multi-site studies comparing absolute latencies across sites with different hardware: document it.
- For high-frequency oscillation analyses (>80 Hz) where cycle lengths are 12 ms or less: consider correcting it, because 1.6 ms represents 13% or more of one oscillation cycle.

**What you should see:** No visual change in Brainstorm. Document the 1.6 ms residual constant delay in your analysis notes with the explanation above.

> **Common mistake:** Assuming that because you ran the correction, all timing error is gone. The correction eliminates jitter (Delay 1) and the analog-digital offset (Delay 3), but a small constant residual (Delay 2 minus over-compensation = 1.6 ms) remains. For most ERP analyses this is acceptable, but it should always be documented and considered when interpreting absolute latency values.

> **Verify your work:** Write down the following in your analysis notes: "Analog trigger correction performed on UADC001. Residual constant delay: 1.6 ms (Delay 2 of 4.9 ms minus 3.3 ms over-compensation from threshold crossing). Accepted without further correction for standard ERP analysis."

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:

- [ ] AEF#01: Event group "standard" — 200 events with corrected timing from audio channel
- [ ] AEF#01: Event group "deviant" — 40 events with corrected timing from audio channel
- [ ] AEF#01: Event group "button" — 40 events (from Tutorial 7, unchanged)
- [ ] AEF#01: Event group "64" — 40 events parsed from UDIO001 digital response channel
- [ ] AEF#02: Same corrections applied (repeat of Steps 3-5 for the second run)
- [ ] All "_fix" temporary event groups deleted and renamed
- [ ] Files saved (Brainstorm prompted to save; you answered Yes)
- [ ] Analysis notes documenting 1.6 ms residual constant delay

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays) and compare step-by-step. The most common global issue is forgetting to save after renaming the event groups, leaving the corrected events only in memory. The second most common issue is completing the correction on AEF#01 but not repeating it on AEF#02.

---

## How This Connects to Epilepsy Research

Stimulus timing correction is not a technicality that only matters in MEG auditory research — it is a foundational requirement for any epilepsy paradigm that records brain responses to delivered stimuli. In SEEG presurgical evaluation, Single Pulse Electrical Stimulation (SPES) is used to probe cortico-cortical connectivity by measuring the N1 component of cortico-cortical evoked potentials (CCEPs). The N1 typically peaks between 15 and 50 ms after stimulus delivery. A 2 ms jitter in the trigger — entirely plausible if stimulator hardware latency is not characterized — would degrade N1 latency estimates by 4-13% across this latency range, introducing systematic error into connectivity inference. Auditory mismatch negativity (MMN) paradigms are used in epilepsy Phase I evaluation to assess automatic auditory processing in temporal lobe epilepsy patients, and their N1 and MMN amplitudes depend on precise trigger alignment for valid averaging. Visual evoked potential paradigms used for occipital lobe mapping require photodiode-based correction equivalent to what this tutorial demonstrates for audio, because LCD display refresh introduces per-frame jitter of 8-17 ms. The principles you have learned in this tutorial — characterize jitter versus constant delay, use the physical stimulus recording as your trigger source, verify detection before proceeding, document residual offset — apply verbatim to all of these clinical research contexts. Research and education only; not medical advice.

---

## What Comes Next

Tutorial 9 — **Pipeline Editor** builds on the corrected event structure you created here by introducing batch processing tools that allow you to apply systematic operations across multiple files. The corrected "standard" and "deviant" event groups you produced are the event references that all subsequent processing steps — artifact rejection, epoching, averaging, source analysis — will use.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 8 — StimDelays](https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays)_
