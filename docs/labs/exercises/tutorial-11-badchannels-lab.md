# Lab Notebook: Tutorial 11 — Bad Channels

> **Estimated time:** 45–60 minutes
> **Difficulty:** Beginner
> **Dataset required:** Sample MEG dataset (CTF 275-channel MEG)
> **Download:** Use the dataset from Tutorial 1: `sample_introduction.zip` — available via the Brainstorm tutorial page at https://neuroimage.usc.edu/brainstorm/Tutorials/AllIntroduction
> **Medical disclaimer:** Research and education only. No output from this lab constitutes medical advice. Epilepsy diagnosis, surgical planning, and SEEG electrode interpretation require qualified medical professionals.

---

## Lab Objectives

By the end of this lab you will be able to:

1. Identify channels that contain unusable signals by inspecting time series traces, PSD overlays, and topographic maps — and articulate a specific hardware reason for each candidate.
2. Select and formally mark bad channels in Brainstorm so that their `ChannelFlag` is set to `-1` and they are excluded from all downstream analyses.
3. Propagate bad channel status consistently across multiple files in the database explorer using batch operations, and verify that the propagation is correct.
4. Explain how bad channel flags transfer to epoch files and how averaging handles channels that are bad in a subset of trials.

---

## Setup Checklist

Before starting:

- [ ] Brainstorm is installed and open [UNVERIFIED: check the installation guide at https://neuroimage.usc.edu/brainstorm/Installation]
- [ ] You have completed Tutorial 10 (ArtifactsFilter) — PSD files must already exist in your protocol
- [ ] You have completed Tutorial 5 (ReviewRaw) — you can open and navigate raw recordings
- [ ] You have completed Tutorial 6 (MultipleWindows) — you can arrange the time series and topography side by side
- [ ] The sample MEG dataset is loaded in your Brainstorm protocol and visible in the database explorer
- [ ] The PSD file produced in Tutorial 10 is visible in the database explorer under the same subject

---

## Exercises

### Exercise 11.1: Identify Bad Channels Using Three Independent Views

**Task:** For your raw MEG recording, open the time series display, the PSD overlay from Tutorial 10, and the topographic map simultaneously. Identify at least one channel that shows clear evidence of being bad, and document the specific evidence you found in each view.

**Steps:**

1. In the Brainstorm database explorer, double-click your raw MEG recording to open it in the time series viewer.
2. Arrange the window so the time series is visible. If the PSD file from Tutorial 10 is not already open, double-click it in the database explorer to open it alongside.
3. In the time series view, scroll through the recording and look for any of these specific failure signatures:
   - A channel trace that is completely flat across the entire recording (dead channel / open circuit).
   - A trace that oscillates between the maximum and minimum of the display range without any variation (amplifier saturation / rail-to-rail noise).
   - A trace dramatically noisier than all surrounding channels across all time segments (high-impedance or broken cable).
   - A trace showing a persistent, very regular sinusoidal oscillation at 50 Hz or 60 Hz that is absent or much weaker in neighboring channels (mains electrical interference).
4. In the PSD view, identify the same candidate channels. Look for:
   - A noise floor that is dramatically elevated (e.g., 10 dB or more) relative to neighboring channels across a broad frequency range.
   - An absent or inverted 1/f slope — for a normal MEG channel, power should decrease smoothly as frequency increases; for a bad channel it may be flat or rise.
   - A sharp, isolated peak at 50 Hz or 60 Hz that is absent in neighboring channels.
5. Open the topographic map: right-click the time series figure, then select **View topography (Ctrl+T)**. Look for a sensor location whose color is dramatically different from all its spatial neighbors — a hot-spot or cold-spot surrounded by sensors of similar amplitude is a spatial outlier that suggests hardware failure, not biology.
6. Write down each candidate channel by name, and beside each name write the specific evidence in each view that supports flagging it as bad.

**Expected output:**

A written list (in the space below) with at least one channel name and, for each channel, one piece of evidence from the time series view, one from the PSD, and one from the topographic map. The three lines of evidence should all point to the same channel. If the evidence is contradictory between views, do not yet flag the channel — investigate further.

_Your channel inspection log:_

| Channel name | Time series evidence | PSD evidence | Topography evidence |
|---|---|---|---|
| _e.g., MLF31_ | _Flat line throughout entire recording_ | _Noise floor 15 dB above neighbors_ | _Isolated dark spot surrounded by high-amplitude neighbors_ |
| | | | |
| | | | |

**Screenshot checkpoint:** With the time series, PSD, and topography arranged side by side (use the Window Layout > Tiled option if available), take a screenshot showing all three views simultaneously with your candidate channel identifiable in each. Save it as `lab-11-exercise-1-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| The PSD file from Tutorial 10 does not appear in the database explorer | Tutorial 10 was not completed, or the PSD was computed for a different condition or subject | Re-run Tutorial 10's PSD computation step on the same raw file you are currently working with, or navigate to the correct subject folder |
| All channels look roughly the same amplitude in the time series — no obvious outlier | The display gain is set too high or too low, compressing the scale so that outliers are hidden | Right-click the time series figure and adjust the display gain. Alternatively, click a single channel to expand it and examine its absolute amplitude range |
| The topographic map shows no sensors or is blank | The channel file was not associated with this recording, or the 3D/2D sensor positions are missing | Right-click the data file in the database explorer and select **Channel file > Link to existing channel file** to reconnect the sensor positions |
| You cannot identify any clearly bad channel in the sample dataset | The sample dataset has very clean data by design | This is acceptable — note in your log that all channels appear within normal range, and proceed to Exercise 11.2 where you will mark a channel intentionally for practice |

---

### Exercise 11.2: Select and Mark a Bad Channel — Then Verify the Flag

**Task:** Select a candidate bad channel identified in Exercise 11.1 (or choose one channel for practice if none were identified), formally mark it as bad using the Brainstorm GUI, and then verify that the `ChannelFlag` was set to `-1` by using the database explorer's "View all bad channels" function.

**Steps:**

1. In the time series display, single-click the trace label of the channel you want to mark. The trace should become highlighted (its color or background changes to indicate selection). Confirm the name in the label matches the channel you intend to select.
2. Right-click on the time series figure. Navigate to **Channels > Mark selected as bad**. Alternatively, with the channel selected, press the **Delete** key.
3. Observe the display immediately after marking:
   - The bad channel's trace should disappear from the time series display.
   - In the topographic map (if open), the bad sensor location should now show an interpolated value derived from neighboring sensors — the color at that location should be similar to its neighbors rather than the outlier value it had before. Note: this interpolated value is for visualization only; no data has been reconstructed for analysis.
4. To verify the flag was stored correctly: in the Brainstorm database explorer, right-click the data file you are working with and select **View all bad channels**. A list should appear. Confirm that the channel you just marked appears in this list. If the channel is absent from the list, the marking did not save — repeat steps 1–3.
5. To practice the reverse operation: right-click the time series figure and select **Channels > Mark all channels as good**. Confirm in the "View all bad channels" panel that the list is now empty. Then re-mark your bad channel using steps 1–3 above.

**Expected output:**

After completing this exercise, two concrete results exist:
- The marked channel no longer appears in the active time series trace display.
- The **View all bad channels** dialog (accessed by right-clicking the data file) shows the channel name with `ChannelFlag = -1`. If any channels appear that you did not intend to mark, use **Channels > Edit good/bad channels** to remove them from the bad list.

**Screenshot checkpoint:** Take a screenshot of the **View all bad channels** dialog showing your marked channel. Save it as `lab-11-exercise-2-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| After pressing Delete, nothing happens — the channel trace remains visible | The channel label was not actually selected (clicking outside the label area selects nothing) | Click directly on the text label of the channel trace. The label background should change color. Then try the right-click menu path instead of the Delete shortcut |
| "View all bad channels" shows no channels even after marking | The marking was applied to the display only and not saved, possibly because the file is locked or read-only | Ensure the Brainstorm process has write access to the protocol folder. Check that you are not in a read-only demo mode. Try closing and reopening the file and repeating the marking |
| The topographic map does not show an interpolated value at the bad sensor location — the location appears as a gap or dot | The sensor positions are not loaded, so Brainstorm cannot estimate a spatial interpolation for the removed sensor | Relink the channel file (right-click data file > Channel file) and reopen the topography. The interpolation requires valid sensor coordinates |
| The channel you intended to mark is still visible in the time series after marking | A different channel was selected before the right-click, overriding your intended selection | Click directly on the trace label of the intended channel, verify the selection highlight, then use the right-click menu to mark it |

---

### Exercise 11.3: Batch Management — Propagate Bad Channels Across Multiple Files

**Task:** Use the database explorer's folder-level right-click operations to (a) view a summary of all bad channels across an entire condition folder, and (b) apply bad channel status from one file across all files in the same folder. Verify that the batch operation applied consistently.

**Steps:**

1. In the Brainstorm database explorer, locate the condition folder that contains your MEG recording (e.g., the folder named for your recording condition, under your subject node).
2. Right-click the condition folder — not an individual file, but the folder itself. Select **View all bad channels** from the context menu. A summary panel should appear listing every channel that is marked bad in any file within this folder, along with which file(s) it is bad in.
3. Inspect the summary: are the bad channels consistent across all files? If one file has a channel marked bad but another file from the same session does not, this inconsistency will cause that channel to be processed in some analyses but not others — a silent error.
4. To apply the same bad channel list from your currently edited file across all files in the folder: right-click the folder and look for the batch bad channel option. Apply it to all files in the folder.
5. After the batch operation completes, right-click the folder again and select **View all bad channels**. Verify that the same channels are now marked bad in every file in the folder. The channel names and their file assignments should be consistent.
6. As a final check, right-click one individual file in the folder (not the folder itself) and select **View all bad channels** for that single file. Confirm the channel appears there as well.

**Expected output:**

After the batch operation, the folder-level **View all bad channels** summary shows the same channel(s) marked bad in every file within the folder. The per-file check (step 6) confirms the flag is present at the individual file level. If any file still shows the channel as good, the batch operation did not apply to that file — check whether that file is in a subfolder not covered by the batch operation scope.

**Screenshot checkpoint:** Take a screenshot of the folder-level **View all bad channels** summary panel showing consistent bad channel status across files. Save it as `lab-11-exercise-3-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| Right-clicking the folder does not show a "View all bad channels" option | You right-clicked an individual file rather than the folder node, or your Brainstorm version does not support this option at the folder level | Ensure you right-click the folder icon (the node that contains multiple files, not a leaf file node). If the option is absent, right-click each individual file separately |
| After the batch operation, some files still show the channel as good | Those files are in a subfolder nested below the target folder and were not included in the batch scope, or the files are linked raw recordings that require an additional step | Navigate into the subfolder and repeat the batch operation at that folder level |
| The batch operation marks too many channels as bad — channels that were good in some files are now bad everywhere | The source file used for the batch had accumulated bad channel markings from multiple exploratory sessions | Before running a batch, verify the source file's bad channel list using the per-file **View all bad channels** check. Restore channels to good and re-mark only the confirmed bad channels, then re-run the batch |
| "Restore all the good channels" folder operation reverses bad channel markings that should have stayed bad | This operation removes all bad channel flags for all files in the folder without confirmation | There is no undo for this operation. Re-mark the confirmed bad channels manually or by repeating the batch operation from a correctly configured source file |

---

### Exercise 11.4: Epoching and Averaging Behavior — Conceptual Verification

**Task:** Using either a dataset that already has epochs or by conceptually working through the mathematics, answer the question: if channel A is marked bad in 20 out of 80 trials, what is its effective N in the average, and how does this differ from a channel that is bad in 0 trials?

**Steps:**

1. If your dataset has epoch files (from Tutorial 15 onward in the sequence, or if you have pre-existing epochs): right-click one epoch file in the database explorer and select **View all bad channels**. Verify that the bad channels you marked in the continuous recording are present in this epoch file. If they are absent, the bad channels were marked after epoching — a known workflow error.

2. In the space below, work through the averaging formula explicitly. Brainstorm computes each channel's average as:

   ```
   avg(ch) = sum of signal across all trials where ChannelFlag(ch) = 1
             / count of trials where ChannelFlag(ch) = 1
   ```

   Given:
   - Total trials: 80
   - Channel A bad in 20 trials, good in 60 trials → N_effective(A) = 60
   - Channel B bad in 0 trials, good in 80 trials → N_effective(B) = 80

   Answer these questions in the space provided:

   a. What fraction of the full dataset contributes to channel A's average?

   b. A third channel C is bad in 70 of 80 trials (N_effective = 10). Its averaged trace shows a large, complex waveform. Should you trust this waveform? Why or why not?

   c. Does a trial containing a bad channel get excluded entirely from the average? What actually happens to the other channels in that trial?

**Your answers:**

> a. ___
>
> b. ___
>
> c. ___

**Expected answers (check your own work):**

a. 60/80 = 75% of trials contribute to channel A's average. Its effective N is 25% lower than a channel that was good in all trials.

b. No — with N_effective = 10, the average is computed from only 10 trials. This is far too few for a reliable evoked response estimate; the apparent waveform complexity is most likely noise, not signal. Any channel with N_effective below approximately 30 trials should be excluded from final analysis or treated with extreme caution.

c. No. Only the bad channel is excluded from that trial's contribution to its own average. Every other channel in that trial is included normally in its own average. This is the correct behavior — it maximizes data retention — but it means you cannot report a single N for the entire averaged dataset.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| Epoch files do not show the bad channels that were marked in the continuous file | Bad channels were marked after epoching rather than before — the flag does not retroactively propagate to already-extracted epochs | Mark bad channels in the continuous file, then re-import the epochs. The bad channel flags will be inherited by each epoch at import time |
| You do not have epoch files at this stage of the tutorial sequence | Tutorial 15 (Epoching) has not yet been completed | Work through part (b) and (c) as written exercises. The mathematical verification does not require epoch files to be present |

---

## Reflection Questions

Answer each in 2–5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. **Contamination propagation:** A colleague argues that leaving a bad channel in the dataset is acceptable because "averaging will wash out the noise." Explain specifically why this reasoning fails for at least two downstream operations that occur before averaging (e.g., SSP artifact decomposition, common average reference, or noise covariance estimation). What is the mechanism by which the bad channel damages each of those operations?

   _Your answer:_
   > ___

2. **Epilepsy research stakes:** You are analyzing a 10-day SEEG monitoring dataset from a drug-resistant epilepsy patient. One contact is located in the suspected seizure onset zone. During ictal recordings it shows very high amplitude, and during interictal periods it shows normal amplitude and morphology. A junior colleague proposes marking it as bad because it "looks saturated during seizures." What is the correct decision and why? What information distinguishes a saturated amplifier from genuine high-amplitude ictal activity?

   _Your answer:_
   > ___

3. **Batch operations and session variability:** You have 14 days of continuous SEEG recordings from one patient. A contact malfunctioned on days 3–7 but recovered on day 8. Describe the correct bad channel management strategy. Why would applying a single batch operation across the entire 14-day dataset be incorrect, and what specific error would it introduce?

   _Your answer:_
   > ___

4. **Next step preparation:** Tutorial 12 introduces automated artifact detection using amplitude thresholds. Given what you now know about the difference between bad channels (hardware failure throughout the recording) and bad segments (transient events such as muscle artifacts or blinks), why is it essential to complete Tutorial 11 before Tutorial 12? What would happen if you ran automated amplitude-threshold detection without first excluding bad channels?

   _Your answer:_
   > ___

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what a bad channel is and why it must be excluded before any downstream analysis: ___/5
- [ ] I understand why each step (identify, select, mark, propagate) is necessary, not just what to click: ___/5
- [ ] I could reproduce the bad channel identification and marking workflow on a new dataset from scratch: ___/5
- [ ] I understand how bad channel flags affect averaging — specifically the variable N_effective concept: ___/5
- [ ] I understand the SEEG-specific risks of incorrect bad channel decisions in epilepsy research: ___/5
- [ ] I know what can go wrong with batch operations and how to detect inconsistency: ___/5

**If any rating is below 3, review:**

- The learning companion guide: `docs/labs/learning-companion/tutorial-11-badchannels-guide.md`
- The technical companion: `docs/summaries/tutorial-11-badchannels-companion.md`
- Specifically the sections:
  - For identification errors: "Step 1 — Identifying Bad Channels" (common mistake: pathological signal vs. hardware failure)
  - For batch operation errors: "Step 4 — Managing Bad Channels from the Database Explorer"
  - For averaging behavior: "Step 5 — Bad Channels During Epoching and Averaging"
  - For the scripting/storage distinction: "Step 6 — Bad Channel Storage on the Hard Drive"

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| Bad channel flag(s) in raw MEG file | Brainstorm database explorer, under your subject > raw recording | One or more channels with `ChannelFlag = -1`, excluding them from all future analyses |
| Consistent bad channel list across condition folder | All files within the condition folder, verified via folder-level "View all bad channels" | Ensures no file in the session silently includes a channel that is hardware-faulty |
| Channel inspection log | Written in Exercise 11.1 (this notebook) | Documents the specific evidence (time series, PSD, topography) for each flagged channel — essential for reproducible reporting |
| Screenshot: three-view inspection | `lab-11-exercise-1-{your-initials}.png` | Shows simultaneous time series, PSD, and topographic evidence for bad channel identification |
| Screenshot: bad channel verification | `lab-11-exercise-2-{your-initials}.png` | Shows "View all bad channels" dialog confirming `ChannelFlag = -1` |
| Screenshot: batch consistency | `lab-11-exercise-3-{your-initials}.png` | Shows folder-level bad channel summary confirming consistent propagation |

These outputs will be used in **Tutorial 12 — ArtifactsDetect** as the baseline clean channel set. Automated amplitude-threshold detection in Tutorial 12 will operate only on channels where `ChannelFlag = 1` — if bad channels are not excluded here, the threshold detector will absorb their noise into the artifact detection statistics and produce incorrect results.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 11 — Bad Channels](https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels)_
