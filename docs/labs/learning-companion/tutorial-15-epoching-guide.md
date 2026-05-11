# Tutorial 15: Import Epochs — Practical Guide

> **Difficulty level:** Beginner / Intermediate
> **Estimated time:** 45–60 minutes
> **Prerequisites:** Tutorial 14 (Bad Segments), Tutorial 13 (Artifacts SSP), Tutorial 7 (Event Markers)
> **Source:** [Brainstorm Tutorial 15 — Epoching](https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching)
> **Medical note:** This guide is for research and education only. Not medical advice.

---

## What You Will Accomplish

By the end of this tutorial you will have extracted a set of short, fixed-length time segments
from a continuous MEG/EEG recording, one segment per stimulus event, and stored them as
individual trial files in your Brainstorm database. Each trial will have SSP artifact projectors
applied, a DC offset baseline correction computed from the pre-stimulus interval, and any
overlap with previously marked bad segments automatically flagged as bad. You will also have
reviewed trials individually in butterfly view, used a raster plot to inspect all trials at
once, and learned how Brainstorm stores trial data on disk — knowledge that is essential when
you begin scripting custom analyses later in the series.

## Why This Matters

Continuous EEG, MEG, and SEEG recordings are streams of voltage over time. Most of the
analyses Brainstorm offers — averaging, source estimation, time-frequency decomposition,
connectivity metrics — require fixed-length data windows rather than an unbroken stream.
Epoching is the step that creates those windows. Every methodological choice you make here
cascades through every downstream analysis: the epoch length limits which frequency bands
you can analyze reliably, the baseline interval determines the quality of your DC offset
correction, and the trial rejection decisions determine the signal-to-noise ratio of your
averaged responses. In epilepsy research, this step is the gateway to studying interictal
spike-triggered responses, auditory evoked potentials in patients, stimulation-evoked
cortico-cortical responses (CCEPs), and seizure propagation networks. Getting it right
before moving on saves substantial rework.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 7: Event Markers — stimulus trigger events must be defined in your continuous recording
- [ ] Tutorial 13: Artifacts SSP — SSP or ICA projectors for cardiac and blink artifact must be computed
- [ ] Tutorial 14: Bad Segments — bad segments must be marked so that overlapping trials are automatically flagged

**Key Terms** _(defined here so you do not need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Epoch | A short, fixed-length time segment extracted from a continuous recording around a specific event marker. |
| Trial | Synonym for epoch in the context of event-related paradigms; one instance of a repeated stimulus-response observation. |
| DC offset removal | For each channel, the mean signal across a designated pre-stimulus baseline interval is subtracted from all time points in that epoch, centering the signal around zero. |
| Butterfly view | A display mode where all channels are superimposed on the same axes, enabling rapid identification of amplitude outliers across the whole recording. |
| Raster plot | A 2D image where each row is one trial, each column is one time point, and color encodes signal amplitude for a single selected sensor. |
| Leff (effective number of averages) | A field stored in every Brainstorm data file recording how many trials contributed to that file; used for correct weighted averaging across sessions. |
| ISI (inter-stimulus interval) | The time between the onset of one stimulus and the onset of the next; this constrains how long your post-stimulus epoch window can be before it risks capturing the next stimulus response. |
| Edge effect | Unreliable filter or wavelet output at the beginning and end of a finite-length signal, caused by the mathematical properties of convolution on a bounded window. |
| ChannelFlag | A per-channel indicator in Brainstorm data files: 1 = good channel, -1 = bad channel. |
| SSP projector | A spatial filter that removes a specific artifact topography (e.g., cardiac, blink) from the data by projecting it out of sensor space. |

---

## Step-by-Step Instructions

---

### Step 1: Import Epochs into the Database

**What you are doing:** Extracting fixed-length time windows around each stimulus event marker
from the continuous raw recording and saving them as individual trial files in Brainstorm,
with SSP projectors applied and DC offset removed.

**Why:** Most Brainstorm analyses require fixed-length data segments. This single import step
also applies your previously computed SSP projectors and performs baseline correction — doing
both in one pass keeps your data and your preprocessing consistent.

**Instructions:**

1. In the Brainstorm database explorer, locate your raw recording file (e.g., `Run#01`).
2. Right-click the file and select `Import in database`.
   - _In Brainstorm:_ `Right-click Run#01 > Import in database`
3. In the import dialog, set the **Epoch time** window:
   - _Parameter:_ Set **Pre-stimulus** to `-100 ms` and **Post-stimulus** to `+500 ms` — this
     gives a 600 ms epoch with 100 ms of baseline before the event and 500 ms of response window after.
4. In the **Events** section, select the event types you want to import (e.g., `standard`,
   `deviant`). The number in parentheses next to each event name tells you how many occurrences
   exist.
5. Check **Apply SSP/ICA projectors** — this applies your cardiac and blink artifact projectors
   to the continuous signal before the epoch windows are cut.
   - _Why this matters:_ SSP is applied to the continuous recording before cutting, not to each
     epoch individually. This is the mathematically correct order of operations.
6. Check **Remove DC Offset** and set the baseline range to `[-100, -1.7] ms`.
   - _Parameter:_ The -1.7 ms endpoint rather than 0 ms ensures you do not accidentally include
     the stimulus onset sample in the baseline. At 600 Hz sampling, discrete sample times do not
     land exactly on integer millisecond values.
   - _What this does:_ For each channel, the mean amplitude across the pre-stimulus baseline
     interval is computed and subtracted from every time point in that epoch:
     `channel_corrected[t] = channel[t] - mean(channel[t_baseline])`.
7. Leave **Resample recordings** unchecked unless you specifically need to change the sampling rate.
8. Leave **Create separate folder per epoch type** unchecked. Keep all epochs in a single
   folder. Checking this option when channel files differ across recording runs can create
   dimensionality mismatches in later analyses.
9. Click **Import**.

**What you should see:** A new folder appears in the Brainstorm database explorer containing a
channel file and a set of individual trial files named `data_trial001_standard.mat`,
`data_trial002_deviant.mat`, and so on. Trials whose time windows overlapped with a previously
marked bad segment appear with a red dot icon in the database explorer — these have been
automatically tagged as bad.

> **Common mistake:** Importing without checking "Apply SSP/ICA projectors". If you skip this,
> your averages will contain residual cardiac and blink artifact. The fix requires going all the
> way back to re-import from the raw file — you cannot apply projectors retroactively to already-
> imported epochs. Always confirm that your SSP panel shows active projectors before clicking Import.

> **Verify your work:** Count the red-dot (bad) trials in your new folder and confirm the total
> number of trials (good + bad) matches the total number of events you selected for import.
> For example, if you imported `standard` (200 events) and `deviant` (40 events), you should
> have 240 trial files total. Right-click any single trial and select `File > View file contents`
> to confirm the `F` matrix has dimensions `[Nchannels x Ntime]` and that `Time` runs from
> approximately -0.1 to +0.5 seconds.

---

### Step 2: Review Individual Trials

**What you are doing:** Opening each imported epoch in butterfly view and inspecting it
manually for remaining artifacts, tagging problematic trials as bad.

**Why:** Automatic bad-segment detection and SSP projectors catch many artifacts but not all.
A residual muscle burst, an electrode pop, or a cardiac spike that escaped the projector will
still contaminate your average. Manual review is the final quality gate before averaging.

**Instructions:**

1. In the database explorer, double-click the first trial in your new epoch folder to open it.
   Brainstorm opens it in butterfly view by default, with all channels superimposed on the same
   amplitude axis.
2. Inspect the waveform. You are looking for:
   - Any single channel whose amplitude is several times larger than the rest across the epoch.
   - A short burst where nearly all channels simultaneously deflect — a sign of a global artifact
     such as a muscle burst or a cardiac spike that was not fully removed.
   - A morphology that looks completely unlike the other trials — reversed polarity, or a latency
     shift larger than ~50 ms relative to what you see in other trials.
3. To move to the next trial without rejecting the current one: press **F3** or use
   `File > Next data file`.
4. To mark the current trial as bad: press **Ctrl+B** or right-click and select `Reject trial`.
   A red dot appears next to the trial in the database explorer.
5. Continue through all trials. After finishing, right-click the epoch folder and select
   `Accept bad trials` if you want to reverse any rejections.

**What you should see:** After stepping through all trials, the database explorer shows a mix
of normal (no dot) and rejected (red dot) trial icons. A rejection rate of approximately 5–20%
is typical in well-controlled EEG/MEG paradigms; higher rates are common in patient populations.

> **Common mistake:** Reviewing in column mode rather than butterfly mode. Column mode shows
> channels one at a time, which is far slower for spotting amplitude outliers that span many
> channels simultaneously. Always use butterfly view for trial rejection.

> **Verify your work:** After review, right-click the epoch folder and check the total trial
> counts. Note how many trials per condition (e.g., `standard`, `deviant`) are marked good.
> Write this down — you will need it when you assess the reliability of your averaged responses
> in Tutorial 16. If more than 50% of trials are bad, go back and check whether your bad
> segments from Tutorial 14 were marked appropriately.

---

### Step 3: Raster Plot for Trial Overview

**What you are doing:** Displaying all trials for one condition as a 2D image (trials on the
vertical axis, time on the horizontal axis, color encoding amplitude at a single selected sensor)
to get a compact overview of all trials simultaneously.

**Why:** Sequential butterfly review catches individual outlier trials, but it cannot reveal
systematic patterns: a block of bad trials all occurring at the same time in the session
(indicating a period of movement or electrode problem), a slow amplitude drift across the
session (indicating fatigue or impedance change), or an event-locked artifact visible as a
vertical band at t=0 across all trials. The raster plot makes these patterns immediately visible.

**Instructions:**

1. In the database explorer, right-click the group of trials for one condition (e.g., `deviant`).
2. Select `Display as image > MEG` (or EEG, depending on your recording type).
   - _In Brainstorm:_ `Right-click trials group > Display as image > MEG`
3. Brainstorm opens a 2D color image. Rows are individual trials (in acquisition order).
   Columns are time points. Color represents amplitude at the selected sensor.
4. Use the sensor dropdown in the Display tab to change which sensor is displayed.
5. Look for:
   - **Horizontal bright/dark bands:** a single trial with anomalously large amplitude — a
     candidate for rejection.
   - **Vertical bands:** amplitude deflections at a specific time point across all trials —
     could indicate a stimulus-locked electrical artifact.
   - **Diagonal or drifting color gradients:** amplitude that changes systematically over the
     session — a sign of non-stationarity (the signal is not stable across the recording).
   - **Structured pattern in the baseline columns (before t=0):** if the pre-stimulus period
     shows structured color patterns rather than random noise, this suggests contamination.

**What you should see:** A 2D color image with rows indexed by trial number and columns by
time. The pre-stimulus portion (roughly the first one-sixth of the image) should appear as
relatively uniform color (near-zero after DC offset removal). The post-stimulus portion should
show a consistent pattern across rows if your experimental paradigm evokes a reliable response.

> **Common mistake:** Examining only one sensor and concluding the data is clean. Artifacts
> localized to sensors far from your chosen display sensor will be completely invisible in the
> raster plot. Check raster plots for at least a few sensors representing different head regions
> (frontal, temporal, occipital) to get a more complete picture.

> **Verify your work:** Compare the raster plot to your manual trial rejection decisions from
> Step 2. Rows corresponding to trials you already marked bad should stand out visually in the
> raster plot. If they do not stand out, consider whether your rejection criteria were appropriate.

---

### Step 4: Understand Epoch Length Constraints

**What you are doing:** Learning the rules that govern how long your epochs need to be for the
analyses you plan to run downstream, so you can make an informed decision before re-importing
if needed.

**Why:** This tutorial uses [-100, +500] ms (600 ms total). That window is appropriate for
auditory evoked potential analysis. But if you plan to run time-frequency analysis at low
frequencies, or if you are studying epilepsy-related slow waves or theta oscillations, 600 ms
will be too short and the results will be dominated by edge effects rather than real signal.
Changing the epoch window requires re-importing from the raw recording — understanding this
now saves you from repeating the pipeline.

**Instructions:**

This step is conceptual rather than a GUI action. Work through the following constraints for
your own analysis before committing to an epoch length:

1. **ISI constraint:** Your epoch's post-stimulus window must end before the next stimulus
   begins. Check the minimum inter-stimulus interval (ISI) in your paradigm. Your epoch endpoint
   must be shorter than that minimum ISI. In this auditory oddball tutorial, 500 ms post-stimulus
   is safe because the ISI is longer.

2. **Filter edge effects:** If you apply a bandpass filter after importing epochs, the first
   and last portion of each filtered epoch will be unreliable (the filter's impulse response
   spills beyond the data boundaries). Add buffer time on both sides of your analysis window
   of interest. For low-frequency filters, this buffer can be several hundred milliseconds.
   The recommended approach: import with an extended window (e.g., [-700, +1200] ms), apply
   filtering, then crop back to [-100, +500] ms.

3. **Morlet wavelet edge effects:** If you plan time-frequency analysis using Morlet wavelets
   (Tutorial 24), the time-frequency estimate is unreliable within approximately T = 1/f seconds
   of each epoch edge, where f is the frequency of interest.
   - At 2 Hz (delta): discard the first and last 500 ms — a 600 ms epoch has essentially zero
     reliable content at 2 Hz.
   - At 5 Hz (theta): discard approximately 200 ms from each edge — leaving only 200 ms of
     reliable content from a 600 ms epoch.
   - At 30 Hz (gamma): discard approximately 33 ms from each edge — 600 ms is fine for gamma.

4. **Baseline duration:** A longer baseline gives a more stable DC offset estimate (more
   samples to compute the mean). However, a baseline that is too long risks including
   pre-stimulus neural activity or, in epilepsy patients, an interictal spike in the baseline
   period. The 100 ms baseline in this tutorial is short by choice: it keeps the pre-stimulus
   window narrow enough to avoid motor contamination in this auditory paradigm.

| Frequency band | Minimum epoch recommendation (buffer included) |
|---|---|
| Gamma (30–80 Hz) | 200–500 ms sufficient |
| Beta (13–30 Hz) | 500 ms – 1 s |
| Alpha (8–13 Hz) | 1–2 s |
| Theta (4–8 Hz) | 2–4 s |
| Delta (1–4 Hz) | 4–10 s (hard to reconcile with typical ISI) |

**What you should see:** No specific visual output — this is a planning step. If you realize
your current 600 ms epochs are insufficient for your planned analysis, the action is to
re-import from the raw recording with a longer time window before proceeding.

> **Common mistake:** Importing 600 ms epochs and then applying Morlet wavelet time-frequency
> analysis starting at 2 Hz. The entire epoch is within the cone of influence at 2 Hz,
> leaving no reliable time-frequency content. The results will look like a smooth gradient
> rather than a meaningful oscillatory response — and you may not immediately recognize it as
> an edge effect artifact.

> **Verify your work:** Write down the lowest frequency you plan to analyze in Tutorial 24.
> Compute T = 1/f for that frequency. Verify that your current epoch is at least 2T longer
> than your analysis window on each side. If it is not, note that you will need to re-import
> with a longer window before running time-frequency analyses.

---

### Step 5: Understand the File Structure on Disk

**What you are doing:** Learning what is stored inside the `data_*.mat` trial files and the
`brainstormstudy.mat` folder file, so you can work confidently with these files when scripting
in Tutorial 28.

**Why:** Brainstorm stores bad trial information at the folder level, not inside individual
trial files. This is a common source of confusion when writing custom MATLAB scripts. If you
read only the trial files and ignore `brainstormstudy.mat`, you will silently include rejected
trials in your analyses.

**Instructions:**

1. Right-click any trial file in the database explorer and select `File > View file contents`.
   Brainstorm displays the MATLAB structure. Identify these fields:
   - **F [Nchannels x Ntime]:** The signal data matrix, in Volts. Each row is one channel,
     each column is one time point. This is the raw epoch data after SSP projection and
     DC offset removal.
   - **Time [1 x Ntime]:** Time values in seconds for each column of F. For a [-100, +500] ms
     epoch, this runs from approximately -0.100 to +0.500.
   - **ChannelFlag [Nchannels x 1]:** Per-channel quality indicator: 1 = good, -1 = bad.
     This reflects bad channels marked before import — it does not indicate whether the trial
     itself is rejected.
   - **Leff (scalar):** Effective number of averages. For a single trial, Leff = 1. For an
     averaged file produced in Tutorial 16, Leff = number of trials included in the average.
     Leff enables correct weighted averaging across sessions with different trial counts.
2. Right-click the epoch folder and select `File > Show in file explorer`. Locate
   `brainstormstudy.mat` in that folder.
3. Right-click any trial file and select `File > View file history` to see the full processing
   log for that trial (import settings, projectors applied, DC offset removed).
4. Understand the critical architectural point: **bad trial status is stored in
   `brainstormstudy.mat` as a `BadTrials` cell array, not inside the individual `data_*.mat`
   files.** If you write a MATLAB script that loops over trial files directly without first
   loading `brainstormstudy.mat`, you will not know which trials are bad.

**What you should see:** In the file contents viewer, the `F` matrix should have dimensions
matching your channel count and time vector length. For a 600 Hz sampling rate and a 600 ms
epoch, `Ntime` = 361 (covering -100 ms to +500 ms inclusive). The `ChannelFlag` field should
be a column vector of 1s, except for any channels you had already marked bad.

> **Common mistake:** Looking inside `data_*.mat` files to determine which trials are bad.
> The `ChannelFlag` field tells you which channels are bad within that trial, not whether the
> trial itself has been rejected. Bad trial status lives only in `brainstormstudy.mat`.
> When writing custom scripts, always load `brainstormstudy.mat` first, extract the `BadTrials`
> list, and filter your trial files against that list before loading any data.

> **Verify your work:** Open `brainstormstudy.mat` in MATLAB (or via the Brainstorm file
> viewer) and confirm that the `BadTrials` cell array contains filenames matching the trials
> you marked bad in Steps 2 and 3. The count of entries in `BadTrials` should match the
> number of red-dot trials visible in the database explorer.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:

- [ ] A new database folder containing individual trial files (`data_*.mat`) for each imported
      event — one file per occurrence of each selected event type.
- [ ] A channel file inside the new epoch folder, inherited from the raw recording run.
- [ ] A subset of trials marked bad (red dot) due to overlap with bad segments from Tutorial 14.
- [ ] Additional trials manually rejected (red dot) from your butterfly view review in Step 2.
- [ ] Visual confirmation from the raster plot that your trial population shows expected
      amplitude patterns with no gross systematic artifacts (no unexplained vertical bands,
      no large blocks of uniformly bad trials, no systematic drift across all rows).
- [ ] A written note of the lowest frequency you plan to analyze, and confirmation that your
      600 ms epoch is (or is not) sufficient for that frequency band.

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching)
and compare step-by-step. The most common issue is that the new epoch folder does not appear
in the database explorer after import — this usually means the import dialog was closed without
clicking Import, or that no events were selected in the Events panel of the import dialog.

---

## How This Connects to Epilepsy Research

[RESEARCH AND EDUCATION ONLY — the following describes research analysis approaches, not
clinical diagnostic procedures.]

In epilepsy research, the epoching step is used for three qualitatively different purposes
that each impose different requirements on epoch design. First, for evoked potential studies
in epilepsy patients — such as auditory mismatch negativity or visual P300 paradigms — epoch
design follows the same principles as in this tutorial, but trials must additionally be
screened for contamination by interictal epileptiform discharges (IEDs). A single IED
occurring within the post-stimulus window will distort the average evoked response in a way
that is easy to mistake for an attenuated or augmented evoked component. Second, for
interictal spike-triggered epoching, the event markers are IED peaks rather than external
stimuli. Epoch windows are typically longer (e.g., -200 ms to +1500 ms) to capture both the
spike-and-wave complex and the subsequent slow wave, which may last up to 1500 ms. The
baseline definition is genuinely contested in this context because the pre-spike period may
itself contain the build-up of epileptic network activity rather than a quiet baseline. Third,
for cortico-cortical evoked potential (CCEP) studies during Phase II SEEG evaluation, single
electrical stimulation pulses serve as the event, and epochs of -100 ms to +500 ms or longer
are used to capture the N1 and N2 cortico-cortical responses — the same window used in this
tutorial, applied to a clinically distinct paradigm. The Leff field, the ChannelFlag mechanism,
and the `brainstormstudy.mat` bad-trial architecture all become critical when handling large
IED datasets (potentially thousands of events per recording night), multi-session SEEG
recordings, and the need to document and audit trial rejection decisions as part of a research
record.

## What Comes Next

Tutorial 16 — **Averaging** — takes the individual trial files you created here and computes
the event-related average by summing and normalizing the F matrices across all good trials.
The Leff field you saw in Step 5 is used there to correctly weight the contribution of each
trial. The number of good trials per condition that you counted during review directly
determines the signal-to-noise ratio of your averaged response.

---
_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 15 — Epoching](https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching)_
