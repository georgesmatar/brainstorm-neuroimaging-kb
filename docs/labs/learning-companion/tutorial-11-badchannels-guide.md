# Tutorial 11: Bad Channels — Practical Guide

> **Difficulty level:** Beginner
> **Estimated time:** 30–45 minutes
> **Prerequisites:** Tutorial 10 (ArtifactsFilter — PSD analysis for channel quality evaluation), Tutorial 5 (ReviewRaw — viewing raw recordings), Tutorial 6 (MultipleWindows — topographic display)
> **Source:** [Brainstorm Tutorial 11 — Bad Channels](https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels)
> **Medical note:** This guide is for research and education only. Not medical advice. Epilepsy diagnosis, surgical planning, and SEEG interpretation require qualified medical professionals.

---

## What You Will Accomplish

By the end of this tutorial you will have identified, selected, and formally marked bad channels in a Brainstorm dataset. The marked channels will carry a `ChannelFlag = -1` value in each affected data file, which causes Brainstorm to exclude them automatically from every subsequent operation — filtering, artifact cleaning, averaging, source estimation, and connectivity analysis. You will also understand how to manage bad channel status across multiple files using the database explorer, and how bad channel information propagates to epochs and is stored on disk.

## Why This Matters

Every downstream analysis in a MEG or EEG or SEEG pipeline inherits whatever is in the data right now. A channel recording hardware noise or a broken electrode contact is not neutral — it is actively harmful. Operations such as common average referencing, SSP/ICA artifact decomposition, noise covariance estimation, and source estimation all spread bad channel signals across the entire dataset if the channel is not first excluded. In epilepsy research, the stakes are especially high: a noisy contact near the seizure onset zone can inject spurious connectivity edges into the entire network, create false-positive hub signatures, or suppress real edges from the region of greatest clinical interest. This tutorial is the quality gate that protects every analysis that follows it.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 10: ArtifactsFilter (so you have PSD files ready for channel quality comparison)
- [ ] Tutorial 5: ReviewRaw (so you can navigate raw recordings in the time series display)
- [ ] Tutorial 6: MultipleWindows (so you can open topographic displays alongside time series)

**Key Terms** _(defined here so you do not need to stop and look them up)_

| Term | Plain-language definition |
|---|---|
| Bad channel | A sensor recording unusable data due to hardware malfunction, poor contact, or persistent noise. It is marked with ChannelFlag = -1 in Brainstorm. |
| ChannelFlag | A per-channel integer stored in each Brainstorm data file. The value 1 means good (included in all analyses); the value -1 means bad (excluded from all analyses). The raw data samples are never deleted — only the flag changes. |
| Topographic interpolation | A visual reconstruction of the electromagnetic field at a bad sensor location, estimated from the neighboring sensors' measurements. Used for display only — it does not replace the excluded channel's data for any computation. |
| Batch bad channel operation | Applying bad channel marking or restoration to multiple files at once by right-clicking a folder in the database explorer, rather than editing each file individually. |
| Variable trial count per channel | In averaging, each channel is averaged over only the trials where it was marked good. Different channels may therefore contribute different numbers of trials, and their effective sample sizes (N) differ accordingly. |
| PSD (Power Spectral Density) | A plot showing how much signal power exists at each frequency. Used here to spot channels with elevated broadband noise, missing 1/f slope, or unusual spectral peaks that indicate hardware problems. |

---

## Step-by-Step Instructions

---

### Step 1: Identifying Bad Channels

**What you are doing:** Examining each channel's time series, PSD, and topographic map to determine which channels are recording unusable signals.

**Why:** Bad channels contaminate artifact removal (SSP/ICA) and can propagate poor-quality signals across the entire dataset. Identifying them here prevents systematic errors in all downstream analyses. In SEEG epilepsy recordings specifically, an undetected bad contact near the seizure onset zone can create spurious connectivity signatures pointing to the wrong brain region.

**Instructions:**

1. Open your raw recording in Brainstorm (from the database explorer, double-click the data file to open it in the time series view).

2. Open the PSD display produced in Tutorial 10 alongside the time series. You will compare the two.

3. In the time series view, look for channels showing any of these patterns — each indicates a different type of hardware failure:
   - **Flat line:** the channel is completely dead (open circuit, broken wire, or disconnected contact).
   - **Rail-to-rail noise:** the signal hits the amplifier's maximum and minimum limits — the channel is saturated.
   - **Very high broadband noise:** dramatically elevated noise across all frequencies, typically from a high-impedance contact or broken cable.
   - **Persistent 50 or 60 Hz peaks:** the lead is poorly shielded and picking up mains electrical noise.

4. In the PSD view, look for channels where:
   - The noise floor is dramatically elevated compared to all neighboring channels.
   - The normal 1/f slope (where low frequencies have more power than high frequencies) is missing or inverted.
   - A narrow peak appears at 50 or 60 Hz and harmonics, much stronger than in neighboring channels.

5. Open the 2D topographic map (right-click the time series figure, then select **View topography (Ctrl+T)**). Look for a channel whose amplitude is dramatically different from all its spatial neighbors — this spatial outlier pattern strongly suggests hardware noise rather than biology.

6. Keep a mental or written note of every channel you suspect is bad. You will formally mark them in Step 3.

**What you should see:** Each view reveals different failure modes. After inspection you should have a short list of candidate bad channels — channels that look wrong in at least one of the three views (time series, PSD, topography).

> **Common mistake:** Confusing a channel recording genuine pathological activity with a broken channel. In scalp EEG, temporal electrodes (T3/T7, T4/T8) often show elevated muscle artifact in awake recordings — this does not make them bad channels. In SEEG, a contact at or near the seizure onset zone will show high-amplitude ictal bursts that can look like a saturated amplifier — but the signal is real brain activity and must be retained. The key distinction: a truly bad channel is bad throughout the entire recording (bad during quiet periods, during sleep, during all conditions). A channel recording genuine pathological activity looks normal between events. Always check the channel across the full recording, not just during one segment.

> **Verify your work:** After visual inspection, you should be able to name at least one specific reason (flat line, noise floor elevation, topographic outlier, 50/60 Hz peak) for each channel you have flagged as a candidate. If you cannot name the reason, do not flag the channel — inspect it further.

---

### Step 2: Selecting Sensors in the Display

**What you are doing:** Clicking to select the candidate bad channels in either the time series figure or the topographic figure so they are highlighted and ready for marking.

**Why:** Brainstorm requires you to select channels before you can act on them. Accurate selection is the prerequisite to accurate marking — selecting the wrong channel marks the wrong channel as bad.

**Instructions:**

1. To select a **single channel** in the time series view: single-click on the channel trace label.

2. To select **multiple channels** at once: right-click and drag across a region of the topographic figure to select a group of neighboring channels. This method is especially useful when a cluster of adjacent sensors are all bad.

3. To verify your selection: the selected channels should be visually highlighted in both the time series and topographic figures (the two are linked when they are synchronized and viewing the same time range).

4. For SEEG data (depth electrodes): the topographic cap display is designed for scalp EEG and is less informative for depth electrodes. In SEEG workflows, select channels from the time series view organized by anatomical trajectory (all contacts of one electrode shaft grouped together), rather than relying on the 2D scalp projection.

**What you should see:** The selected channels are highlighted in the display. Their names or labels are visually distinguished from the unselected channels.

> **Common mistake:** Selecting channels based on the 2D topographic view without recognizing that it is a flattened projection of the 3D scalp surface. Channels that appear spatially isolated in the 2D view may have close neighbors in 3D — particularly near the temporal and occipital regions, where distortion is greatest in the standard azimuthal projection. Use the topography for spatial context, but verify channel identity against the channel name labels.

> **Verify your work:** Confirm that the channel name shown in your selection matches the channel you intended to select. If you are unsure, hover over the trace or sensor marker to read the channel label before proceeding.

---

### Step 3: Marking Bad Channels

**What you are doing:** Right-clicking the selected channels and choosing "Mark selected as bad" to formally set their ChannelFlag to -1.

**Why:** Formally marking a channel bad is a non-destructive operation that excludes the channel from every subsequent analysis without deleting any raw data. The flag is read by every Brainstorm function that follows — filtering, SSP/ICA decomposition, common average reference calculation, noise covariance estimation, source estimation, and connectivity analysis — and each of those functions will automatically skip the flagged channel.

**Instructions:**

1. With your candidate bad channels selected (from Step 2), right-click on the time series figure.

2. Navigate to **Channels > Mark selected as bad**.
   - Alternatively, press the **Delete** key after selecting the channels.
   - To mark everything except your selection as bad (useful when only a few channels are good): **Channels > Mark non-selected as bad**.

3. Observe the display: marked-bad channels disappear from the active time series display. In the topographic map, Brainstorm replaces the bad channel's location with an interpolated value estimated from neighboring sensors — this interpolated value is for visualization only. No data on disk is modified by the interpolation.

4. To undo a bad channel marking (restore a channel to good): right-click, then **Channels > Mark all channels as good**. To edit the good/bad list manually: **Channels > Edit good/bad channels**.

5. To check the full current state of good/bad assignments: **Record tab montage > Bad channels**.

**What you should see:** The channels you marked disappear from the time series traces and are replaced by interpolated values in the topographic display. A `ChannelFlag` value of -1 is now stored in the data file for each marked channel.

> **Common mistake:** Marking a channel bad in only the currently displayed file. If the same electrode contact has a broken wire or high impedance, it will be bad in every file from that recording session — not just the one you are looking at. Brainstorm's batch operations (Step 4) exist precisely to address this. A second critical mistake: marking a SEEG contact bad because it shows epileptiform spikes or ictal bursts. Spikes and ictal discharges are signal, not noise. Mark a contact bad only when you can identify a hardware reason (flat line, saturation, cable noise) — not because the signal is clinically unusual.

> **Verify your work:** After marking, right-click the data file in the database explorer and select **View all bad channels**. Confirm that the list matches the channels you intended to mark. Each marked channel should show ChannelFlag = -1 internally.

---

### Step 4: Managing Bad Channels from the Database Explorer

**What you are doing:** Using folder-level right-click operations in the database explorer to view and apply bad channel status consistently across multiple files.

**Why:** In clinical EEG and SEEG, a recording session typically consists of many continuous files — one per day of monitoring, or one per event of interest. Hardware faults (broken wires, high-impedance contacts) are usually persistent throughout a session. If you mark a channel bad in only one file and leave it marked good in the others, every subsequent processing step will treat the channel inconsistently, producing silent errors in group-level analyses. Consistency across files is not optional.

**Instructions:**

1. In the Brainstorm database explorer (left panel), locate the subject or condition folder containing your recording files.

2. To view a summary of all bad channels across all files in a folder: right-click the folder, then select **View all bad channels**. Review this list before running any group analysis.

3. To apply the same bad channel list to all files in a folder: right-click the folder and use the batch bad channel options. This applies the marking recursively to all files within the folder.

4. To restore all channels to good across an entire folder: right-click the folder, then select **Restore all the good channels**. Use this with caution — it removes all bad channel flags for all files in the folder.

5. For multi-session SEEG datasets (monitoring over 7–14 days), be careful with blanket batch operations. A contact may be functional during some sessions and fail during others. The recommended practice is to document bad channel status per session (not per subject) and review each session before applying batch operations.

**What you should see:** After a batch operation, right-clicking any individual file in the folder and viewing its bad channel list should show the same channels flagged as bad across all files where the batch was applied.

> **Common mistake:** Applying batch "mark all bad" across an entire multi-session dataset when the bad channel status differs across sessions. For example, a contact may be bad during an ictal session (signal saturation from high-amplitude discharges) but fully functional during the pre-ictal and post-ictal sessions. Applying batch marking from the ictal session to all sessions incorrectly removes valid data from the other sessions, reducing spatial coverage precisely when it is most needed for connectivity analysis.

> **Verify your work:** After batch operations, use **View all bad channels** on the folder to inspect the result. Confirm that the same channels appear as bad across all intended files, and that no unintended files were affected.

---

### Step 5: Bad Channels During Epoching and Averaging

**What you are doing:** Understanding — and verifying — how bad channel flags transfer from continuous recordings to extracted epochs, and how the averaging process handles channels that are bad in some but not all trials.

**Why:** If you mark a channel bad after epoching rather than before, the bad channel flag is NOT automatically propagated to the already-extracted epochs. Additionally, Brainstorm's averaging engine uses a per-channel effective trial count, not a single N for the whole dataset — so channels with bad trials contribute fewer measurements to the average. Misunderstanding this behavior can produce silent errors in averaged evoked responses.

**Instructions:**

1. When importing epochs from a continuous recording, bad channel flags from the continuous file at the time of epoching are inherited by each epoch. Mark bad channels in the continuous file before epoching, not after.

2. During averaging, Brainstorm computes each channel's average using only the trials where that channel was marked good. The formula is:

   ```
   avg(ch) = sum of signal across all good trials for this channel
             divided by the count of good trials for this channel
   ```

   This means: if channel A is bad in 10 out of 100 trials, its average is computed from 90 trials. If channel B is bad in 40 out of 100 trials, its average is computed from 60 trials. The two channels have different effective sample sizes (N_effective).

3. A trial is NOT excluded entirely because one of its channels is bad. Only the bad channel is excluded from that trial's contribution to the channel-specific average. All other channels in that trial contribute normally to their own averages.

4. Check the effective trial count per channel in your averaged result. Channels where N_effective is very low (for example, below 30 trials) produce noisy averages that can show apparent waveform complexity that is actually noise — treat those channels with caution or exclude them from final analysis.

**What you should see:** In the averaged result, each channel has been computed from the maximum number of available good trials for that specific channel. Channels that were bad in many trials will have a lower N_effective than channels that were consistently good.

> **Common mistake:** Assuming that a trial containing a bad channel is thrown out entirely from the average. It is not. Only the bad channel's contribution to its own average is removed. All other channels in that trial are included normally. This is the correct behavior — it maximizes data retention — but it means you cannot report a single N for the entire averaged dataset. You must report the distribution of N_effective per channel if any channels had intermittent bad status.

> **Verify your work:** After epoching, open one or more epoch files in the database explorer and check their bad channel list (right-click > View all bad channels). Confirm that the bad channels from the continuous recording are present in the epoch files. If they are missing, re-epoch after marking bad channels in the continuous file.

---

### Step 6: Bad Channel Storage on the Hard Drive

**What you are doing:** Learning the internal data structure so you can audit, script, and reliably maintain bad channel status in your dataset.

**Why:** Brainstorm stores bad channel flags in the `.mat` data file for each recording. For scripted pipelines — essential for large epilepsy datasets with hundreds of files — you must read and write these flags correctly. There is a critical difference between raw continuous files and imported epoch files: raw files require updating two separate fields; epoch files require only one. Getting this wrong causes bad channel flags to appear saved in the GUI but silently reset the next time the file is accessed.

**Instructions:**

1. Every Brainstorm data file is a MATLAB `.mat` file. The bad channel flag is stored in a field called `ChannelFlag`. Each channel has one entry:
   - `ChannelFlag = 1` means the channel is good.
   - `ChannelFlag = -1` means the channel is bad and will be excluded from all analyses.

2. For **imported epoch files**: updating `mat.ChannelFlag` is sufficient. This is the simpler case.

3. For **raw continuous files** (files linked directly from the original recording via the raw file browser): you must update **two** fields:
   - `mat.ChannelFlag` — the top-level channel status array.
   - `mat.F.channelflag` — the channel flag inside the raw file descriptor structure (`mat.F` is a Brainstorm `sFile` structure that carries raw file metadata).

   Updating only `mat.ChannelFlag` for a raw file leaves the raw file descriptor inconsistent. The next time Brainstorm opens the file from the raw browser, it may read `mat.F.channelflag` and silently overwrite your changes.

4. When writing scripts, use Brainstorm's built-in database API functions rather than directly editing `.mat` fields. The API functions handle the raw-versus-epoch distinction internally and are less likely to produce inconsistent state as the Brainstorm codebase evolves. [UNCERTAIN: exact API function names may vary across Brainstorm versions; verify against the current Brainstorm API documentation before scripting.]

5. For large multi-subject epilepsy datasets, a scripted quality control step that reads `ChannelFlag` values across all files and generates a per-subject bad channel summary table is strongly recommended before any source estimation or connectivity analysis.

**What you should see:** In a scripted audit, each data file's `ChannelFlag` array contains one integer per channel. All values should be either 1 or -1. Any value other than these two indicates a data integrity problem.

> **Common mistake:** In scripted pipelines, reading `mat.ChannelFlag` to check bad channel status without verifying whether the file is a raw-linked file that also stores flags in `mat.F.channelflag`. The symptom is that bad channel markings appear correct when you check one field but are silently reset when the file is next accessed from the raw file browser, because Brainstorm reads from `mat.F.channelflag` for raw files.

> **Verify your work:** In MATLAB, load a data file and check: `length(data.ChannelFlag)` should equal the total number of channels, and the values should contain only 1 and -1. For raw files, additionally confirm that `data.F.channelflag` matches `data.ChannelFlag` for all channels.

---

## Checkpoint: You Have Completed This Tutorial

After all steps, you should have produced:

- [ ] At least one data file with one or more channels marked bad (ChannelFlag = -1)
- [ ] A consistent bad channel list across all files in the same recording session (verified via the database explorer "View all bad channels" function)
- [ ] Epoch files (if applicable) that inherited the bad channel flags from their parent continuous recording
- [ ] An understanding of where ChannelFlag is stored and how to verify it programmatically

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels) and compare step by step. The most common global issue is marking channels bad in one file only, rather than propagating the marking across the entire session using the batch database explorer operations.

---

## How This Connects to Epilepsy Research

In SEEG-based pre-surgical evaluation research, bad channel identification sits at the very foundation of the analysis pipeline. Every SEEG contact is a potential node in the functional connectivity network. A contact recording hardware noise that is mistakenly retained will produce an entire row and column of spurious connectivity values — coherence, phase-locking value, or Granger causality — between itself and every other contact in the network. This can create false-positive hub signatures that mimic the high-outflow pattern research associates with epileptogenic drivers, or it can suppress real edges and make the seizure onset zone appear less connected than it truly is. Conversely, a contact recording genuine ictal activity or high-frequency oscillations that is mistakenly excluded as "bad" creates a hole in the network graph at the location of greatest clinical interest. Both errors compound through every downstream analysis: source estimation, connectivity matrix construction, graph theory metrics, and any research inference about which brain region drives seizure generation. Correct bad channel management at this step — with explicit documentation of every excluded contact, the anatomical location it occupied, and the reason for exclusion — is a prerequisite for reproducible and publishable SEEG connectivity research.

**Research and education only. Not medical advice. The decision to exclude SEEG contacts in clinical pre-surgical evaluation requires qualified epileptologists and is not made by automated software or signal processing criteria alone.**

---

## What Comes Next

Tutorial 12 — **ArtifactsDetect** builds on the manual bad channel identification you did here by introducing automated amplitude-threshold-based detection methods. You will learn how to apply these methods as a complement to visual inspection — and critically, you will see why automated detection alone is insufficient for SEEG epilepsy data where ictal and interictal signals can exceed amplitude thresholds without being bad channels.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 11 — Bad Channels](https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels)_
