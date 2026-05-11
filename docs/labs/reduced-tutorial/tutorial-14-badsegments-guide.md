# Tutorial 14: Additional Bad Segments — Practical Guide

> **Difficulty level:** Beginner / Intermediate
> **Estimated time:** 45-90 minutes (depending on recording length)
> **Prerequisites:** Tutorial 13 (Artifacts SSP — cardiac and eye blink cleaning), Tutorial 12 (Artifacts Detect), Tutorial 11 (Bad Channels), Tutorial 10 (Artifacts Filter)
> **Source:** [Brainstorm Tutorial 14 — Bad Segments](https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments)
> **Medical note:** This guide is for research and education only. Not medical advice. Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## What You Will Accomplish

By the end of this tutorial you will have reviewed your MEG or EEG recording systematically — both by eye and with automated tools — and marked every time window that contains non-neural artifact as a bad segment. Those bad segment markers will be stored inside your recording file. Every downstream analysis step in Brainstorm (epoching, averaging, source localization, connectivity) will automatically skip any trial that overlaps with a bad segment, so the results you compute later will be based on clean data.

## Why This Matters

Every quantitative measure you will calculate in later tutorials — connectivity between brain regions, localization of a spike source, frequency-band power — rests on a single critical assumption: that the data you feed into the computation reflects brain activity rather than equipment noise, head movement, or muscle tension. A single missed artifact epoch of one to two seconds can inflate power estimates, create spurious coupling between channels that were never truly interacting, or shift a dipole source solution by centimeters. Bad segment marking is the final quality gate before the data becomes input to those calculations. Without it, all subsequent results are unreliable regardless of how sophisticated the analysis methods are. In epilepsy research specifically, this step also determines which periods enter connectivity analyses and which are set aside for dedicated seizure or interictal spike analysis — a decision with direct consequences for research validity.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 13: Artifacts SSP — cardiac artifact and eye blink SSP projectors must already be applied to your recording before this tutorial begins. The automatic artifact detector in Tutorial 14 assumes cardiac and blink contamination has already been removed.

**Key Terms** _(defined here so you do not need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Bad segment | A time interval in a continuous recording marked as containing unacceptable noise or artifact, causing any overlapping trial to be automatically excluded from all analyses. |
| SQUID jump | A sharp, instantaneous step-change in the output of an MEG superconducting sensor (SQUID), caused by instability in the sensor electronics. Produces large, broadband contamination on the affected sensor. |
| SSP (Signal Space Projection) | A spatial filtering method that identifies the dominant pattern of an artifact across all sensors and removes that pattern from the data mathematically, preserving the remaining brain signal. |
| MaxFilter / SSS | Elekta-Neuromag's algorithm (Signal Space Separation) that separates MEG signals originating inside the sensor helmet from those outside it. It depends on all sensors being clean; a SQUID jump on one sensor corrupts the output for all sensors. |
| Eye saccade | A rapid horizontal eye movement that produces a characteristic large-amplitude artifact in MEG and frontal EEG channels, concentrated in the 1-7 Hz frequency range. |
| Sensitivity parameter | A setting from 1 to 5 that controls how aggressively the automatic artifact detector flags epochs. Level 1 flags the most (with many false alarms); level 5 flags the fewest (with more misses). Level 3 is the recommended starting point. |

---

## Step-by-Step Instructions

---

### Step 1: Manual Inspection of Recordings

**What you are doing:** Scrolling through your entire MEG or EEG recording in the Brainstorm viewer to spot and mark noisy time windows by eye.

**Why:** Automated tools cannot recognize every artifact type. Human visual inspection detects amplitude outliers, morphologically strange waveforms, and spatial patterns inconsistent with brain activity. It is also the only way to distinguish a genuine ictal or epileptiform event from an artifact — a distinction that no algorithm can make reliably in epilepsy recordings. Missing a bad segment at this step means that contamination propagates silently through all subsequent analyses.

**Instructions:**

1. Open your raw recording in the Brainstorm viewer by double-clicking the file in the database explorer.

2. Set the display to column mode so all sensors are visible simultaneously. This gives you the broadest overview of signal quality across the recording.

3. Set the time window to display **5 to 20 seconds** at once. A 15-20 second window lets you scan the recording efficiently and detect slow artifacts such as head movement. Narrow windows slow the review process significantly.

4. **Disable autoscale.** This is critical. When autoscale is on, a large artifact compresses all other channels into the baseline, making moderate-amplitude contamination invisible. With autoscale off, your amplitude reference stays constant across the entire recording and you can reliably judge whether a deflection is abnormally large.
   - _In Brainstorm:_ right-click the time-series display and confirm autoscale is off.

5. Use the keyboard shortcuts **F3** (scroll forward) and **Shift+F3** (scroll backward) and **F4** to navigate efficiently. Read the display screen by screen, looking for:
   - Abrupt sharp steps or spikes on one or many channels
   - Broad, slow swells across many channels simultaneously (head movement)
   - Bursts of high-frequency noise (muscle artifact)
   - Any sudden change in signal character

6. To mark a bad segment: click and drag across the noisy time window in the viewer. The selected region will be marked as a bad event with the event type **BAD**.

7. For epilepsy recordings — do not mark interictal spikes (sharp wave + slow wave with consistent topography) or seizure onset activity as bad segments. These are the data of scientific interest. If you are unsure whether a large-amplitude event is an artifact or an epileptiform discharge, consult the waveform morphology: interictal discharges have a characteristic sharp component followed by a slow wave and a consistent scalp or depth distribution. Artifacts tend to look rectangular, broadband, or inconsistent across channels.

**What you should see:** After marking, colored bands appear over the time-axis at the positions you marked, and a new event group called **BAD** appears in the Events panel on the right side of the viewer.

> **Common mistake:** Leaving autoscale enabled. When autoscale is on, a 10-second artifact that dominates the window compresses all surrounding brain signals to nearly zero amplitude, making the adjacent "clean" regions look flat and healthy when they may still contain moderate contamination. Always disable autoscale before beginning visual review.

> **Also important for epilepsy recordings:** Over-marking is as costly as under-marking. Large-amplitude interictal epileptiform discharges may visually resemble muscle bursts. Marking them as bad segments discards the primary data of clinical and scientific interest. Confirm morphology before marking anything as bad in an epilepsy dataset.

> **Verify your work:** After completing your scroll through the recording, confirm that the Events panel contains at least one BAD event group, and that the marked regions appear as clearly distinct colored bands in the timeline. Spot-check two or three marked segments by zooming in to confirm they contain obvious artifact rather than accidental annotation of clean signal.

---

### Step 2: Automatic Artifact Detection

**What you are doing:** Running Brainstorm's built-in automatic detector to systematically flag time epochs with elevated power in two specific frequency bands — one targeting movement and eye artifacts, one targeting muscle and sensor noise.

**Why:** Long recordings cannot be exhaustively reviewed by hand without missing some artifact episodes. The automatic detector supplements your manual review by scanning every second of data and flagging any window where signal power exceeds the threshold in either detection band. It is faster and more consistent than human review for catching brief or subtle contamination that the eye might skip during scrolling.

**Instructions:**

1. Confirm that Tutorial 13 SSP cleaning has been applied. The automatic detector is calibrated against post-SSP data. If residual cardiac or blink artifacts are still present, they will dominate both detection bands and generate hundreds of false positive flags, making the output useless.

2. Access the detector:
   - _In Brainstorm:_ right-click your recording in the database explorer, then navigate to `Artifacts > Detect other artifacts`.

3. In the detection dialog, set the **Sensitivity** to **3**. This is the recommended default — a reasonable balance between catching real artifacts and avoiding false alarms. If you know your recording is very noisy, you might increase to 4 or 5 to be more conservative. If you want to cast a wide net for initial exploration, use 1 or 2, but plan to review everything before accepting it.

4. The detector will run two passes:
   - **1-7 Hz band:** flags movement artifacts, eye movements (saccades), and dental or metallic implant artifacts. The alpha band (8-12 Hz) is deliberately skipped to avoid flagging genuine occipital alpha oscillations as artifact.
   - **40-240 Hz band:** flags muscle (EMG) activity and sensor-level noise.

5. Click OK and wait for the detector to finish. For a 60-minute recording, this may take one to several minutes.

6. When detection is complete, two new event groups will appear in the Events panel — one for each frequency band. **Do not mark these as bad yet.** First review a sample of the flagged segments to confirm they are genuine artifacts.

7. For epilepsy datasets specifically: every epoch flagged by the 40-240 Hz detector must be reviewed before being accepted as a bad segment. High-frequency oscillations (HFOs) — ripples in the 80-250 Hz range — overlap directly with this detection band. Flagging and discarding an HFO event as though it were a muscle artifact removes a potentially clinically informative signal. [EXPERT NOTE: HFO detection and analysis is investigational. Research and education only. Not medical advice.]

**What you should see:** Two new event groups appear in the Events panel (named something like **1-7Hz** and **40-240Hz**), each containing a set of short extended event markers scattered across the timeline.

> **Common mistake:** Running automatic detection before completing cardiac and eye blink SSP cleaning from Tutorial 13. Residual cardiac QRS complexes are large, broadband, and periodic — the detector will flag them throughout the recording, producing far more false positive segments than real ones. The Tutorial 13 SSP step is a prerequisite specifically because of this sequencing dependency.

> **Common mistake for epilepsy datasets:** Accepting all detected 40-240 Hz segments as artifact without review. High-frequency oscillations in the 80-250 Hz band are among the most actively studied epilepsy biomarkers. Indiscriminate rejection of all high-frequency epochs may silently discard the most scientifically valuable data in the recording.

> **Verify your work:** Review at least 5-10 randomly sampled flagged segments from each detection band by clicking on them in the Events panel and inspecting the time-series display. Confirm that the flagged time windows contain visually obvious artifact — not quiet brain signal, not epileptiform spikes, and not HFO candidates. The tutorial authors explicitly state that detected markers are "suggestions, not actual reality."

---

### Step 3: Marking Detected Events as Bad Segments

**What you are doing:** Converting the automatically detected event groups into official Brainstorm bad segments that will be automatically excluded from all downstream analyses.

**Why:** Brainstorm's epoching and averaging engines recognize bad segments only when events are either designated through the menu or named with the prefix **bad_**. An event group named "1-7Hz" is just a neutral annotation — it will not cause any exclusion unless it is explicitly marked as bad. This step is what transforms the detector's suggestions into actual data exclusions.

**Instructions:**

1. After reviewing the automatically detected events and confirming which segments you want to reject, select the event group in the Events panel.

2. To mark a group as bad, use one of two methods:
   - _Method A (menu):_ right-click the event group name in the Events panel and select `Events > Mark group as bad`. Brainstorm will rename the event type with the **bad_** prefix automatically.
   - _Method B (manual rename):_ double-click the event group name and rename it to begin with **bad_** — for example, rename "1-7Hz" to "bad_movement" or rename "40-240Hz" to "bad_muscle". Any event name beginning with **bad_** is treated as a bad segment by Brainstorm.

3. If after manual review you want to delete some flagged epochs that were false positives before marking the group as bad, select those individual events in the Events panel and use `Events > Delete group` (or delete individual events) before marking the remaining ones as bad.

4. After marking, confirm in the Events panel that the event group names now appear with the bad_ prefix or are otherwise displayed in the bad-segment color.

5. **Important naming note:** The bad_ prefix is case-sensitive in Brainstorm. [UNCERTAIN: Whether "Bad_" with a capital B is treated as a bad segment is not confirmed in the tutorial source.] Use lowercase "bad_" to be safe.

**What you should see:** The event groups in the Events panel now display with the bad_ prefix (e.g., bad_movement, bad_muscle). In the timeline view, the marked windows will appear with the bad segment highlight color. Any trial that overlaps these windows will be rejected automatically when you run epoching in Tutorial 15.

> **Common mistake:** Skipping this step entirely and leaving the automatically detected events as neutral annotations. If you do not mark or rename the event groups, they will not function as bad segments. The epoching step in Tutorial 15 will then silently include contaminated trials with no warning.

> **Common mistake for epilepsy datasets:** Marking a group as bad that contains a mix of genuine artifacts and epileptiform events (such as interictal spikes whose slow-wave component fell in the 1-7 Hz detection band). Always segregate the events before marking — delete the epileptiform events from the bad group and preserve them under a separate, non-bad event name.

> **Verify your work:** In the Events panel, confirm each of your intended bad segment groups starts with **bad_**. Then in the timeline view, verify that the bad-marked windows are highlighted. As a final check, note the approximate proportion of the total recording that is now marked as bad. If more than 40-50% of your recording is marked bad, pause and reconsider whether your detection settings or manual marking were too aggressive — this proportion of rejection may leave insufficient clean data for reliable downstream analyses.

---

### Step 4: Advanced Saccade SSP Projector Application

**What you are doing:** When many saccade (horizontal eye movement) events are present, creating an SSP projector that removes the saccade artifact pattern from the entire recording instead of rejecting individual contaminated epochs.

**Why:** Rejecting every 1-second window that contains a saccade removes a substantial amount of data, particularly in awake participants who move their eyes frequently. An SSP projector removes the saccade artifact mathematically by projecting it out of the data across all time points, recovering data that would otherwise be discarded. This is especially valuable in epilepsy research where recording sessions are limited and every minute of clean data matters for reliable spike counts and connectivity estimation.

**Instructions:**

1. Before computing the SSP projector, review the events flagged by the 1-7 Hz detector. Identify which of them correspond to genuine horizontal saccades by confirming that each event coincides with a clear step-function deflection in the HEOG (horizontal electro-oculogram) channel.
   - _In Brainstorm:_ right-click the recording file and use the EOG channel display path (`Right-click file > EOG > Display time series`) to view the HEOG channel alongside the flagged events.

2. Rename the event group to **saccade** (not bad_saccade) to distinguish these from the events you will reject outright. Remove any flagged events that do not show a clear HEOG step — they are not true saccades and including them in the SSP training set will contaminate the projector.

3. Compute the SSP projector:
   - _In Brainstorm:_ `Artifacts > SSP: Generic`, selecting the saccade event group as the training data.

4. Apply only the **first component**. The first principal component of the saccade artifact captures the dominant spatial pattern of horizontal eye movement. Using more components removes additional variance, including genuine brain signals.

5. Re-run the automatic artifact detector (Step 2) on the SSP-corrected data. The number of flagged events in the 1-7 Hz band should decrease noticeably. If it does not, the projector may not have been estimated correctly — return to step 2 and verify the HEOG correspondence of your training events.

**What you should see:** After applying the SSP projector, an entry for the saccade projector appears in your recording's properties. On re-running the automatic detector, fewer events are flagged in the 1-7 Hz band than in the first detection pass.

> **Common mistake:** Including events in the SSP training set that do not correspond to actual saccades — for example, muscle bursts, blinks, or SQUID jumps that were also flagged by the 1-7 Hz detector. The projector is then estimated from a mixed set of artifact types and will not cleanly remove any of them. Every training event must show a clear HEOG channel step before being included.

> **Common mistake:** Applying more than the first SSP component. Each additional component removes more variance from the data, increasingly encroaching on genuine neural signals. For saccade correction, one component is sufficient. Over-application irreversibly removes brain signal that cannot be recovered.

> **Verify your work:** After applying the saccade SSP projector, re-run the artifact detector with the same sensitivity setting. Count the number of events flagged in the 1-7 Hz band and compare to the count from the first detection pass. A meaningful reduction confirms the projector is working. If the count is the same, the projector was not applied correctly or the training events were not pure saccades.

---

### Step 5: Handling Elekta-Neuromag SQUID Jumps

**What you are doing:** Identifying any SQUID jump artifacts in your MEG recording and removing them by marking the affected channel as bad or the affected time window as a bad segment — critically, before running MaxFilter (SSS) on your data.

**Why:** A SQUID jump is an instantaneous, large-amplitude step on a single MEG sensor caused by a quantum jump in the SQUID electronics. On its own, this affects only one sensor. However, when MaxFilter/SSS processes the data, it models the magnetic field as a sum of smooth mathematical basis functions (spherical harmonics). A sharp step on one sensor cannot be represented efficiently in this smooth basis, so the algorithm distributes the artifact across all sensors. A SQUID jump that was isolated to one channel before MaxFilter contaminates every channel after MaxFilter — and this propagation cannot be reversed. This is why SQUID jump screening must happen before MaxFilter, not after.

**Instructions:**

1. Before running MaxFilter on any Elekta-Neuromag MEG recording, inspect the raw sensor traces for SQUID jumps. They appear as sudden, rectangular baseline step-changes on individual sensors. The automatic 1-7 Hz artifact detector usually catches them, but direct visual inspection is more reliable for brief or low-amplitude jumps near the noise floor.

2. For each identified SQUID jump, choose one of the following approaches:
   - **Mark the time window as a bad segment** using the bad_ naming convention described in Step 3. This discards that time window but retains the channel.
   - **Mark the affected sensor as a bad channel** (Tutorial 11 procedure). This removes the channel from all analyses but retains the time window.
   - The choice depends on how many sensors are affected and whether the jump is isolated to a short time window.

3. After handling all SQUID jumps, then run MaxFilter. The cleaned data will not propagate any jump-related contamination.

4. Note that SSP-based correction for SQUID jumps was available in MNE-Python but was not available in Brainstorm at the time this tutorial was written. [VERSION - VERIFY CURRENT RELEASE] Check whether current Brainstorm versions have added this capability before assuming it is available.

**What you should see:** After marking the SQUID jump regions as bad or the affected sensors as bad channels, the time windows (or channels) are excluded. When MaxFilter processes the cleaned recording, the output should not show the widespread, multi-channel correlated distortion that would result from an unresolved SQUID jump.

> **Common mistake:** Running MaxFilter on the raw recording without first screening for and handling SQUID jumps. This is the most consequential sequencing error in Elekta-Neuromag MEG preprocessing. Once a SQUID jump has been propagated by MaxFilter to all channels, there is no reliable way to remove it from the MaxFilter output. The correct workflow is: screen for SQUID jumps first, mark them, then run MaxFilter.

> **Verify your work:** After handling SQUID jumps and running MaxFilter, inspect the MaxFilter output in the Brainstorm viewer for any remaining step-function changes visible across multiple channels simultaneously. A single-sensor step in the raw data that appears as a correlated multi-channel step in the MaxFilter output is a sign that a SQUID jump was not caught before MaxFilter processing.

---

## Checkpoint: You Have Completed This Tutorial

After completing all steps you should have:
- [ ] A continuous recording file with one or more bad segment event groups, each named with the **bad_** prefix (e.g., bad_movement, bad_muscle)
- [ ] All manually identified noisy time windows marked as BAD or similarly prefixed events
- [ ] Automatically detected events from the 1-7 Hz and 40-240 Hz bands reviewed, edited where needed, and marked as bad (or deleted if false positives)
- [ ] (If saccades were frequent) an SSP saccade projector applied to the recording and confirmed to reduce flagged events on re-detection
- [ ] (For Elekta-Neuromag MEG only) all SQUID jumps identified and handled before MaxFilter processing
- [ ] A rough estimate of the proportion of total recording time marked as bad — this should be documented for any research reporting

**If something is missing:** Return to the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments) and compare step-by-step. The most common global issue is that automatic detection was run before Tutorial 13 SSP cleaning, which floods the output with cardiac and blink false positives. If your Events panel shows an unexpectedly large number of flagged events, confirm that your recording already has cardiac and blink SSP projectors applied from Tutorial 13.

---

## How This Connects to Epilepsy Research

Bad segment marking is the single preprocessing decision that most directly shapes the scientific validity of any epilepsy connectivity or source localization study. In epilepsy research using MEG or scalp EEG, the challenge is that the periods of greatest clinical interest — seizure onset, the seconds surrounding an interictal spike, high-frequency oscillations — overlap in time and frequency with the periods most likely to be contaminated by artifact. A researcher must decide explicitly and in advance how to handle ictal versus interictal versus HFO-containing segments, because each of these requires a different treatment: ictal periods should be routed to a dedicated ictal analysis pipeline rather than simply rejected, HFO-containing segments flagged by the 40-240 Hz detector must be verified before rejection, and interictal spikes should be segregated from resting-state connectivity analyses rather than discarded as noise. For SEEG depth recordings, which capture tissue-contact signals rather than surface potentials, the same logical framework applies — but the artifact classes are different from MEG (no SQUID jumps, no scalp eye artifacts, and the presence of unique SEEG concerns such as electrode short-circuits between adjacent contacts that create artifactual apparent connectivity). In pre-surgical MEG epilepsy evaluation, poor bad-segment practice cascades into unreliable spike source localization, which cascades into surgical planning recommendations that rest on a compromised data foundation. The inverse is also true: careful, documented, reproducible bad-segment annotation is a prerequisite for any MEG or EEG result that will be presented as evidence to inform a patient's care, even in a research context. [RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.]

## What Comes Next

Tutorial 15 — **Epoching** — uses the bad segment markers you created here. When Brainstorm extracts trials around your event markers, it will automatically reject any trial whose time window overlaps with a bad segment by even one sample. The bad segments you marked in this tutorial are therefore consumed by the epoching step — they are the mechanism by which data quality in Tutorial 14 is enforced throughout all subsequent analyses.

---

_Research and education only. Not medical advice. Epilepsy diagnosis and surgical decisions require qualified medical professionals. HFO analysis for epileptogenic zone identification is investigational and not validated for clinical use. Source: [Brainstorm Tutorial 14 — Bad Segments](https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments)_
