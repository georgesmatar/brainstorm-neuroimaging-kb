# Lab Notebook: Tutorial 15 — Import Epochs

> **Estimated time:** 60–80 minutes
> **Difficulty:** Beginner / Intermediate
> **Dataset required:** sample_introduction (auditory oddball MEG dataset)
> **Download:** Use the dataset from Tutorial 1: sample_introduction.zip
> **Medical disclaimer:** Research and education only. Not medical advice.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Import a complete set of event-locked epochs from a continuous MEG recording with SSP
   projectors applied and DC offset removed, producing a correctly structured database folder.
2. Identify and reject artifact-contaminated trials using butterfly view inspection and raster
   plot pattern analysis, and state the rejection rate as a percentage.
3. Explain the relationship between epoch length, planned analysis frequency band, and Morlet
   wavelet edge effects — and determine whether your 600 ms epochs are sufficient for a given
   target frequency.
4. Locate and interpret the key fields (`F`, `ChannelFlag`, `Leff`, `BadTrials`) in the
   Brainstorm file structure, and explain why bad trial status is not stored in individual
   trial files.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Tutorial 7 completed: event markers `standard` and `deviant` are defined in your raw recording
- [ ] Tutorial 13 completed: SSP projectors for cardiac and blink artifact are computed and active
- [ ] Tutorial 14 completed: bad segments are marked in the continuous recording
- [ ] Raw recording file (e.g., `Run#01`) is visible in the Brainstorm database explorer
- [ ] Dataset file accessible: `sample_introduction` protocol in your Brainstorm database

---

## Exercises

### Exercise 15.1: Import Epochs with SSP and Baseline Correction

**Task:** Import all `standard` and `deviant` event epochs from your continuous raw recording
into the Brainstorm database, with SSP projectors applied and DC offset removed using the
pre-stimulus baseline interval.

**Steps:**
1. In the Brainstorm database explorer, locate your raw recording file (`Run#01`) under your
   subject.
2. Right-click `Run#01` and select `Import in database`.
3. In the import dialog, set **Epoch time**:
   - Pre-stimulus (left field): `-100` ms
   - Post-stimulus (right field): `+500` ms
4. In the **Events** section of the dialog, select both `standard` and `deviant` event types.
   Note the occurrence count shown in parentheses next to each event name — write these numbers
   down before proceeding.
5. Check the box labeled **Apply SSP/ICA projectors**. Confirm that the projectors panel
   shows your cardiac and blink projectors as active. If no projectors appear, stop and
   complete Tutorial 13 before continuing.
6. Check **Remove DC Offset** and set the baseline time range to `[-100, -1.7] ms`.
7. Confirm **Resample recordings** is unchecked.
8. Confirm **Create separate folder per epoch type** is unchecked.
9. Click **Import** and wait for the progress bar to complete.
10. In the database explorer, expand the newly created folder. Count the total trial files
    and count how many display a red dot icon.

**Expected output:**
A new folder appears in the database explorer containing:
- One channel file (`.mat`, no data icon) inherited from the raw recording.
- Individual trial files named `data_trial001_standard.mat`, `data_trial002_deviant.mat`,
  and so on. The total number of trial files equals the sum of `standard` + `deviant` event
  occurrences you noted in step 4. For the sample dataset this is typically 200 standard +
  40 deviant = 240 trial files.
- A subset of trials showing a red dot icon — these are the trials whose time windows
  overlapped with bad segments you marked in Tutorial 14. The red-dot count should be
  greater than zero if your bad segments were set correctly.

**Screenshot checkpoint:** Take a screenshot of the Brainstorm database explorer showing the
expanded epoch folder with trial files and red-dot bad trials visible. Save it as
`lab-15-exercise-1-{your-initials}.png`.

**Verify your numbers:** Right-click any single trial file, select `File > View file contents`,
and confirm:
- The `F` matrix dimensions are `[Nchannels x 361]` (for 600 Hz sampling, -100 to +500 ms
  = 361 time points).
- The `Time` vector runs from approximately `-0.100` to `+0.500` seconds.
- The `Leff` field equals `1`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| No new folder appears after clicking Import | The dialog was closed with the X button instead of clicking Import, or no events were selected in the Events panel | Re-open the dialog via `Right-click Run#01 > Import in database`, verify events are checked, and click Import |
| Zero trials have red dots | Bad segments from Tutorial 14 were not saved, or the bad segment times do not overlap any epoch windows | Open the raw recording, verify bad segments are visible as red bands, then re-import |
| SSP projectors panel is empty in the import dialog | SSP projectors were not computed or not associated with this run | Complete Tutorial 13 and recompute SSP projectors for cardiac and blink artifacts before returning |
| The `F` matrix has unexpected dimensions (e.g., 362 instead of 361 columns) | Sampling rate differs from 600 Hz in your recording | Verify the sampling rate in the raw file properties; expected Ntime = (total_ms / 1000) * Fs + 1 |

---

### Exercise 15.2: Manual Trial Review and Raster Plot Inspection

**Task:** Systematically review all imported epochs in butterfly view, reject artifact-
contaminated trials, then produce a raster plot for the `deviant` condition and identify any
systematic patterns.

**Steps — Butterfly Review:**
1. In the database explorer, double-click the first trial file in your epoch folder to open it.
   It opens in butterfly view with all channels superimposed.
2. Scan the waveform for any of the following rejection criteria:
   - A single channel with amplitude more than three times larger than the majority of channels
     across the whole epoch.
   - A brief simultaneous deflection across nearly all channels (global artifact: residual
     cardiac spike or muscle burst).
   - A waveform with reversed polarity or a peak latency more than ~50 ms away from typical.
3. If the trial is artifact-free: press **F3** to advance to the next trial without rejecting.
4. If the trial contains an artifact: press **Ctrl+B** to reject it (red dot appears in the
   database explorer), then press **F3** to advance.
5. Continue through all trials. When done, note: total trials reviewed, number rejected
   manually, number previously auto-rejected (red dot on import), and the combined rejection
   rate as a percentage.

**Steps — Raster Plot:**
1. In the database explorer, select all `deviant` trials (click the first, Shift-click the
   last, or right-click the group).
2. Right-click the selection and choose `Display as image > MEG`.
3. In the raster plot that opens, examine:
   - Are any rows (trials) substantially brighter or darker than the surrounding rows?
     These are amplitude outlier trials — candidates for rejection if not already rejected.
   - Are there any vertical bright or dark bands running through all rows at a specific
     time point? This indicates a time-locked electrical artifact at a consistent latency.
   - Is there a gradual color drift from top to bottom across all rows? This indicates
     non-stationarity — the signal amplitude is changing systematically over the session.
   - Does the pre-stimulus region (left portion of the image, before the vertical line at t=0)
     appear as uniform near-zero color? If it shows strong structure, DC offset removal may
     not have worked correctly or the baseline is contaminated.
4. Change the displayed sensor using the dropdown in the Display tab. Check at least one
   frontal, one temporal, and one occipital sensor.
5. Compare the raster rows for trials you already rejected. They should visually stand out.

**Expected output:**
- A rejection rate between 5% and 20% is typical for well-controlled MEG in healthy subjects.
  Higher rates (20–50%) are common in clinical populations including epilepsy patients.
- The raster plot for `deviant` trials shows relatively uniform pre-stimulus color (near zero),
  followed by a consistent response pattern in the post-stimulus columns that is similar across
  the majority of rows.
- Previously rejected trials (red dot) should correspond to rows with visibly anomalous color
  in the raster plot, confirming your manual review decisions were consistent.

**Screenshot checkpoint:** Take a screenshot of the raster plot for the `deviant` condition
showing at least 20 trial rows, with the time axis visible. Save it as
`lab-15-exercise-2-raster-{your-initials}.png`.

**Record your rejection statistics:**
| Category | Count |
|---|---|
| Total trials imported | ___ |
| Auto-rejected on import (overlapping bad segments) | ___ |
| Manually rejected during butterfly review | ___ |
| Total rejected (good + bad) | ___ |
| Rejection rate (%) | ___ |

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The raster plot opens but all rows appear identical and featureless (uniform gray) | DC offset removal failed or the color scale is set to a range too large for the data | Right-click the raster figure and choose `Colormap > Reset to data range`; also verify DC offset was applied during import |
| Pressing F3 does not advance to the next trial | Focus is not on the data viewer window | Click once inside the data viewer figure to set focus, then press F3 |
| More than 50% of trials are rejected | Bad segments from Tutorial 14 were marked too aggressively, or SSP projectors did not adequately remove cardiac artifact | Review the bad segment marks in the continuous recording; also confirm SSP projectors were active during import by checking the file history: `Right-click trial > File > View file history` |
| The raster plot shows a strong vertical band at exactly t=0 | Stimulus onset artifact (electrical artifact from the trigger signal leaking into the recording) | This is a real artifact; check with your recording system documentation; the epoch window cannot be shortened past t=0, but the stimulus onset sample can be excluded from analysis |

---

### Exercise 15.3: Parameter Exploration — Epoch Length and Edge Effects

**Task:** Calculate whether your 600 ms epoch ([-100, +500] ms) is sufficient for three
different planned analyses, and determine what epoch window you would need to import if you
wanted to run Morlet wavelet time-frequency analysis at 5 Hz.

**Instructions:**

This exercise does not require running a new import — it is a quantitative planning exercise
that uses the mathematical relationship between epoch length and frequency resolution.

**Part A — Edge effect calculations:**

For a Morlet wavelet time-frequency analysis, the unreliable region at the edges of each
epoch has duration T = 1/f seconds (where f is the frequency of interest in Hz).

Fill in the table:

| Frequency | T = 1/f (ms) | Edge buffer needed each side | Usable window from a 600 ms epoch |
|---|---|---|---|
| 2 Hz (delta) | 500 ms | 500 ms | ___ ms (calculate: 600 - 2×500) |
| 5 Hz (theta) | 200 ms | 200 ms | ___ ms (calculate: 600 - 2×200) |
| 13 Hz (alpha lower bound) | 77 ms | 77 ms | ___ ms (calculate: 600 - 2×77) |
| 30 Hz (gamma lower bound) | 33 ms | 33 ms | ___ ms (calculate: 600 - 2×33) |

**Part B — Required import window:**

You want to analyze theta oscillations (5 Hz) in a post-stimulus window of 0 to +400 ms.
You need 200 ms of buffer on each side to discard edge effects after wavelet computation.

Calculate the minimum import window you would need:
- Pre-stimulus: your desired analysis start (0 ms) minus buffer (200 ms) = ___ ms
  (i.e., import starting at -200 ms)
- Post-stimulus: your desired analysis end (+400 ms) plus buffer (200 ms) = ___ ms
  (i.e., import ending at +600 ms)
- Total epoch length required: ___ ms

**Part C — ISI constraint check:**

Before importing with a longer window, you must verify the minimum ISI in your paradigm
is longer than your post-stimulus endpoint. In the sample dataset, the minimum ISI is
approximately 600–900 ms. State whether your required post-stimulus endpoint from Part B
(+600 ms) is safe given this ISI, and why.

_Your answer:_
> ___

**Question to answer — Part D:** You currently have 600 ms epochs imported. A colleague
suggests that the 2 Hz delta analysis you are about to run is valid because "the epoch
contains enough data points at 600 Hz sampling." Explain in 2–3 sentences why this reasoning
is incorrect and what the correct criterion is.

_Your answer:_
> ___

**Expected observation:**
- At 2 Hz: the usable window is 600 - 2×500 = -400 ms, meaning the 600 ms epoch provides
  zero valid time-frequency content at 2 Hz. The entire epoch falls within the cone of
  influence.
- At 5 Hz: 600 - 2×200 = 200 ms of usable window — barely adequate but marginal.
- At 30 Hz: 600 - 2×33 = 534 ms of usable window — the 600 ms epoch is fully adequate
  for gamma analysis.
- The required import window for 5 Hz theta analysis of 0-to-+400 ms would be [-200, +600] ms
  (800 ms total).

**Explanation hint:** If the calculations produced unexpected results, re-read the "Epoch
Length Considerations" section in
`docs/labs/learning-companion/tutorial-15-epoching-guide.md` and the Morlet wavelet edge
effect table.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The usable window calculation produces a negative number | The frequency is too low relative to the epoch length — the cone of influence spans the entire epoch | The correct action is to import a longer epoch; a negative usable window means this frequency cannot be analyzed from the current epoch |
| You are unsure what ISI to use for the constraint check | The ISI is not visible in the import dialog | Open the continuous raw recording and use the event marker display (Tutorial 7) to measure the time between successive `standard` events; the minimum gap is your binding constraint |

---

### Exercise 15.4: File Structure Inspection and Bad Trial Architecture

**Task:** Use the Brainstorm file viewer to inspect the internal structure of an epoch file
and locate the `BadTrials` list in `brainstormstudy.mat`. Explain the architectural reason
why bad trial status is not stored inside individual trial files.

**Steps:**
1. In the database explorer, right-click any single trial file (good or bad) and select
   `File > View file contents`. The Brainstorm structure viewer opens.
2. Identify and record the following fields:
   - The dimensions of the `F` matrix: `[___ channels x ___ time points]`
   - The range of the `Time` vector: from `___` to `___` seconds
   - The value of `Leff`: ___
   - The `ChannelFlag` vector: how many entries equal 1 (good), how many equal -1 (bad)
3. Close the file viewer.
4. Right-click the epoch folder in the database explorer and select
   `File > Show in file explorer`. A Windows Explorer window opens.
5. Locate the file `brainstormstudy.mat` in that folder.
6. Right-click a trial you previously marked bad and select `File > View file contents`.
   Look at the `ChannelFlag` field. Confirm it shows the per-channel quality indicator,
   not any indication that the trial itself is rejected.
7. Right-click any trial and select `File > View file history`. Confirm that the history
   log records: the import date and time, the epoch window used, whether SSP projectors
   were applied, and whether DC offset was removed.

**Expected output:**
- `F` dimensions: approximately `[275 x 361]` for a 275-channel MEG recording at 600 Hz
  over a 600 ms epoch (actual channel count depends on your dataset).
- `Time`: `-0.1000` to `+0.5000` seconds (values are in seconds, not milliseconds).
- `Leff`: `1` for all single-trial files.
- `ChannelFlag`: a column vector of 1s (mostly), with -1 for any channels already marked
  bad before import.
- `brainstormstudy.mat` exists in the folder directory alongside the trial `.mat` files.
- The file history shows SSP applied and DC offset removed — if either is absent, your
  epochs were imported without those steps and must be re-imported.

**Screenshot checkpoint:** Take a screenshot of the Brainstorm file contents viewer showing
the `F` matrix dimensions and the `Leff` field. Save it as
`lab-15-exercise-4-filestructure-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| `brainstormstudy.mat` does not appear in the file explorer window | You opened the wrong folder (e.g., the raw data folder rather than the epoch folder) | In the database explorer, right-click the epoch folder specifically (not the subject folder or raw run), then choose `File > Show in file explorer` |
| The `Leff` field shows a value greater than 1 in a single trial file | You accidentally opened an averaged file from a previous Tutorial 16 run rather than a single trial | Verify the file name begins with `data_trial` not `data_average` or `data_grand_average` |
| The file history does not mention SSP projectors | Epochs were imported without applying SSP | The epochs must be re-imported from the raw file with `Apply SSP/ICA projectors` checked; there is no way to apply SSP retroactively to already-imported epochs |

---

### Exercise 15.5: Epilepsy Research Context

**Task:** You are a researcher setting up an interictal epileptiform discharge (IED) spike-
triggered epoching pipeline for a drug-resistant epilepsy patient who underwent one week of
SEEG monitoring. Your IED detector has automatically marked 2,847 spike events across the
recording. You plan to average these epochs to study spike propagation networks.

Answer the following questions. There is no single right answer — the goal is to apply the
principles from this lab to a clinically realistic scenario.

**Question A:** The tutorial baseline used [-100, -1.7] ms to avoid including the stimulus
onset in the baseline. For IED spike-triggered epochs, the event marker is placed at the peak
of the spike. Explain in 2–3 sentences why a [-100, -1.7] ms baseline might be problematic
for IED epochs, and what you would consider instead.

_Your answer:_
> ___

**Question B:** With 2,847 IED events in a 7-day recording, what systematic pattern in the
raster plot would concern you most from an analysis validity standpoint, and why?

_Your answer:_
> ___

**Question C:** The `brainstormstudy.mat` bad trial architecture stores rejected trials at
the folder level. In a SEEG dataset with 2,847 IED events across 168 hours of recording,
explain one practical problem this architecture would create when writing a custom MATLAB
analysis script, and how you would work around it.

_Your answer:_
> ___

**Model answers:**

A. The pre-spike period in IED epochs is not a quiet baseline — epileptic network activity
begins building 50–200 ms before the spike peak, meaning the [-100, -1.7] ms window likely
captures the onset of the spike complex rather than a true resting baseline. A more defensible
approach is to use a baseline from a period well before the spike (e.g., [-500, -200] ms),
or to normalize to a background epoch recorded during a non-spike period. The choice of IED
baseline is genuinely contested in the research literature.
[CITATION NEEDED: IED baseline normalization methods in spike-triggered averaging]

B. A block of systematically elevated amplitude occurring in a consecutive cluster of rows
(e.g., trials 1400–1600 all showing larger amplitude) would indicate that a seizure or
post-ictal period occurred during that block of the recording. Averaging across ictal and
interictal epochs without separating them would obscure the true interictal spike morphology
and likely inflate amplitude estimates. The raster plot's trial-by-acquisition-order layout
makes this temporal clustering visible at a glance.

C. With nearly 3,000 trial files, loading `brainstormstudy.mat` first and filtering the
file list against the `BadTrials` cell array is a mandatory step — omitting it means silently
including seizure-contaminated or noisy epochs in every analysis. A practical workaround is
to write a helper function that wraps this filter operation: load `brainstormstudy.mat`,
extract `BadTrials`, then construct the good-trial file list by set-difference before any
data loading loop. This logic must be rerun whenever the bad trial list is updated.

---

## Reflection Questions

Answer each question in 2–5 sentences. These questions require genuine conceptual
understanding — correct answers cannot be produced by re-reading the tutorial without
thinking.

1. **Conceptual — order of operations:** SSP projectors are applied to the continuous
   recording before epoch windows are cut, not applied to each epoch individually after
   cutting. Explain why this order matters mathematically. Would the result be identical
   if you applied SSP to each epoch individually after import? Why or why not?

2. **Epilepsy research:** A colleague argues that it is acceptable to import 600 ms epochs
   now and extend them later if needed, because "we can always zero-pad the edges." Explain
   in 3–5 sentences why zero-padding imported epochs is not an equivalent substitute for
   importing with a longer window from the raw recording. What information is irretrievably
   lost after import?

3. **Limitations:** The raster plot shows only one sensor at a time. Describe a specific
   type of artifact that would be completely invisible in a raster plot of a frontal sensor
   but would clearly stand out in a butterfly view of the same trial. Why does the raster
   plot miss it?

4. **Connecting to the next step:** The number of good trials per condition you counted
   after review directly determines the signal-to-noise ratio of the averaged response you
   will compute in Tutorial 16. Write the relationship between trial count N and the
   theoretical SNR improvement from averaging (assume uncorrelated Gaussian noise). If your
   `deviant` condition has only 25 good trials after rejection, how does this compare to 200
   good `standard` trials in terms of expected SNR?

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what epoching accomplishes and why continuous recordings cannot be
      directly averaged: ___/5
- [ ] I understand why SSP must be applied before cutting epochs, not after: ___/5
- [ ] I can calculate whether a given epoch length is sufficient for a target frequency
      band using the Morlet edge effect formula T = 1/f: ___/5
- [ ] I can locate the `F` matrix, `ChannelFlag`, `Leff`, and `BadTrials` fields and
      explain what each represents: ___/5
- [ ] I understand how this analysis pipeline would change for IED spike-triggered epoching
      in SEEG data: ___/5
- [ ] I know what can go wrong during import and how to detect it from file history: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-15-epoching-guide.md`
- Specifically the sections: "Step 1 — Import Epochs" (for SSP and DC offset), "Step 4 —
  Epoch Length Considerations" (for frequency constraints), and "Step 5 — File Structure
  on Hard Drive" (for the bad trial architecture).

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| Epoch folder with trial `.mat` files | Brainstorm database explorer, under your subject | One file per event occurrence (standard + deviant), with SSP applied and DC offset removed |
| Bad trial labels | `brainstormstudy.mat` in the epoch folder on disk | The combined list of auto-rejected (bad segment overlap) and manually rejected trials |
| Raster plot screenshot | `lab-15-exercise-2-raster-{initials}.png` | Visual record of trial-level amplitude patterns for the deviant condition |
| File structure screenshot | `lab-15-exercise-4-filestructure-{initials}.png` | Confirmation of F matrix dimensions and Leff=1 in a single trial |
| Rejection rate record | Your lab notebook table in Exercise 15.2 | Documents data quality for this recording session |
| Epoch length calculation table | Exercise 15.3 Part A | Documents which frequency bands your current 600 ms epochs support |

These outputs will be used in **Tutorial 16 — Averaging** as inputs for computing the
event-related average response. The number of good trials per condition you recorded in
Exercise 15.2 determines the signal-to-noise ratio achievable in Tutorial 16. The Leff
field set to 1 in each trial file will be summed and normalized by Tutorial 16 to produce
the correct weighted average.

---
_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 15 — Epoching](https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching)_
