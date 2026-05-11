# Lab Notebook: Tutorial 5 — Review Continuous Recordings

> **Estimated time:** 60–75 minutes
> **Difficulty:** Beginner
> **Dataset required:** AEF (Auditory Evoked Field) dataset — CTF MEG sample dataset
> **Download:** Use the dataset from Tutorial 1: `sample_introduction.zip` (already imported if you completed Tutorials 1–4)
> **Medical disclaimer:** Research and education only. Not medical advice. Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Open a raw CTF MEG recording in Brainstorm using the correct right-click method and identify what distinguishes a link to a raw file from a loaded file in memory.
2. Switch a contiguous epoched file to continuous display mode and explain why this switch is necessary for reviewing events that span epoch boundaries.
3. Configure a clinically calibrated display (column mode, regional montage, fixed gain with DC offset removal, visualization filters) and explain the purpose of each setting independently.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on the Brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists with your subject visible in the database tree
- [ ] Dataset is downloaded and accessible: `sample_introduction.zip` (extracted)
- [ ] Previous tutorial outputs exist: the subject's anatomy folder is imported (Tutorial 2), the channel file is loaded (Tutorial 4), and a node labeled **Link to Raw File** is visible under the subject in the database tree with at least three entries: AEF#01, AEF#02, and Noise

---

## Exercises

### Exercise 5.1: Opening the Recording and Verifying the Link-Not-Load Architecture

**Task:** Open the MEG time-series viewer for the AEF#01 recording using the correct right-click method. Then open the EOG channel type in a second viewer from the same link. Verify that both viewers draw data from the same file without copying it.

**Steps:**
1. In the Brainstorm database tree (left panel), expand your subject folder until you see the node labeled **Link to Raw File** for AEF#01.
2. Right-click that node. Do NOT double-click.
3. Navigate to **MEG > Display time series** and click it.
4. A new figure window opens. Do not maximize the Brainstorm main window.
5. Without closing the MEG viewer, return to the database tree.
6. Right-click the same **Link to Raw File** node again.
7. Navigate to **EOG > Display time series** and open a second viewer.
8. Arrange both figure windows side-by-side so both are visible simultaneously.
9. In the MEG viewer, press the right arrow key three times. Observe whether the time position in the EOG viewer updates to match.
10. Note the file size reported in any properties dialog versus the size of the original `.ds` folder on disk (the `.ds` folder is the original CTF recording directory).

**Expected output:**
Two separate figure windows are open simultaneously — one titled with the file name and "MEG", one titled with the file name and "EOG". Both viewers show time traces. Pressing the right arrow key in the MEG viewer to advance time does NOT automatically update the EOG viewer (each viewer is independent). The original `.ds` folder on disk is unchanged. No copy of the data has appeared in the Brainstorm database folder. The Brainstorm Record toolbar (containing playback, time, and navigation controls) is visible and active for each figure window.

**Screenshot checkpoint:** Take a screenshot showing both the MEG and EOG viewer windows open simultaneously with the Brainstorm database tree visible in the background. Save it as `lab-05-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Double-clicking the Link to Raw File node opens only 1 second of data with no way to scroll | The file is epoch-mode and double-click opened a single epoch, not the full viewer | Close that window, right-click the Link to Raw File node, and select MEG > Display time series from the context menu |
| The context menu does not show an MEG option | The channel file was not successfully imported in Tutorial 4, so Brainstorm does not know the channel types | Return to Tutorial 4, verify the channel file is attached to this recording, then retry right-click |
| A second figure window does not open when selecting EOG | A single display window may be reused in some Brainstorm configurations | Check Brainstorm Edit > Preferences > Interface settings for "Reuse figure" options; alternatively, note which channels appear in the current window |
| The Brainstorm main window maximizes and figure windows become tiny tiles | Brainstorm figure auto-positioning is disrupted by a maximized main window | Restore the main window to a non-maximized state and reopen the figure by right-clicking the link node again |

---

### Exercise 5.2: Switching to Continuous Mode and Configuring the Display

**Task:** Switch all three files (AEF#01, AEF#02, Noise) from epoched to continuous mode. Then configure the AEF#01 MEG viewer with the following exact settings: 3-second display window, Column mode, CTF LT montage, Auto-scale disabled, DC offset removal enabled.

**Steps:**
1. Close any open figure windows.
2. In the database tree, right-click the **Link to Raw File** node for AEF#01 and select **Switch epoched/continuous**. Confirm the operation if prompted.
3. Repeat step 2 for AEF#02.
4. Repeat step 2 for the Noise recording.
5. Right-click the AEF#01 Link to Raw File node and select **MEG > Display time series** to re-open the viewer.
6. Locate the **Duration** field in the Record toolbar. Set it to `3` seconds. Press Enter to confirm.
7. Locate the **Display mode button** in the Record toolbar. Click it until the figure switches to **Column mode** (each channel in its own row).
8. Locate the **Montage drop-down menu** in the Record toolbar or right-click on the figure and select Montage. Choose **CTF LT** (Left Temporal sensors).
9. Locate the **Auto-scale (AS)** button in the toolbar and ensure it is toggled OFF (not highlighted or pressed).
10. Locate the **DC offset removal** toggle and ensure it is ON.
11. Press the right arrow key five times to advance through the recording. Observe that the display advances without stopping at 1-second epoch boundaries.

**Expected output:**
The AEF#01 MEG viewer shows a 3-second window. The Epoch selector drop-down in the toolbar is grayed out or inactive (confirms continuous mode). The display is in Column mode with readable per-channel rows. The Montage control shows "CTF LT" as the active montage, and the number of displayed channels has dropped substantially from 274 to the left-temporal subset. Pressing the right arrow key five times advances the display smoothly through 15 seconds of recording with no page-boundary interruptions. The vertical scale does not jump or rescale when advancing to different segments (confirms Auto-scale is off). Baselines are relatively flat (confirms DC offset removal is on).

**Screenshot checkpoint:** Take a screenshot of the configured AEF#01 viewer showing the CTF LT montage in Column mode with the 3-second window and flat baselines. Save it as `lab-05-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| After pressing the right arrow key, the display stops after exactly 1 second and the Epoch selector is still active | The Switch epoched/continuous operation was not applied, or did not take effect on this file | Close the viewer, right-click the Link to Raw File node, select Switch epoched/continuous again, then reopen |
| The Montage drop-down does not show CTF LT as an option | The channel file does not include predefined CTF regional montages, or the channel file type was not recognized as CTF | Confirm the channel file imported in Tutorial 4 is the CTF .ds system channel file; if the montage is missing, select "All channels" for now and note this gap |
| After selecting CTF LT montage, the figure still shows a very large number of channels | The montage selection may not have been applied — the drop-down may need a click or Enter to confirm | Click directly on the montage name in the drop-down and confirm the figure immediately redraws with fewer channels |
| Baselines are drifting strongly even with DC offset removal enabled | DC offset removal subtracts only the mean of the current window; very slow frequency content below the window's inverse duration remains | This is expected for very slow drifts with a 3-second window; the guide notes that DC offset removal is not equivalent to high-pass filtering |

---

### Exercise 5.3: Visualization Filters — Targeted Inspection and Cleanup Protocol

**Task:** Apply a standard clinical visualization filter set for epileptic spike review. Then apply a high-frequency oscillation (HFO) filter set. Confirm that removing all filters restores the original unfiltered appearance. Practice the complete filter-on, inspect, filter-off workflow.

**Steps:**
1. With the AEF#01 MEG viewer open in Column mode with the CTF LT montage from Exercise 5.2, locate the **Filter tab** in the Brainstorm interface.
2. Enable **High-pass** filter with cutoff at `1 Hz`.
3. Enable **Notch** filter at `60 Hz` (if you are in North America) or `50 Hz` (if you are in Europe).
4. Enable **Low-pass** filter at `70 Hz`.
5. Scroll through three pages of the recording. Note any visible change in the trace morphology compared to the unfiltered state.
6. Now change the filter settings for HFO inspection:
   - Disable Low-pass.
   - Change High-pass cutoff to `80 Hz`.
   - Keep Notch enabled.
7. Increase the gain using the **+** button in the toolbar approximately 3–4 times to compensate for the smaller amplitude of HFO-band signals.
8. Shorten the display window duration to `1` second using the Duration field.
9. Scroll through 5 seconds of recording. Note what you see in the 80 Hz high-pass filtered view compared to the standard filtered view.
10. Now execute the cleanup protocol: uncheck High-pass, uncheck Low-pass, uncheck Notch. Confirm all filter checkboxes are cleared.
11. Reset the Duration back to `3` seconds and adjust the gain back to a reasonable level using the − button.
12. Scroll through three pages and confirm the display returns to its pre-filter appearance.

**Expected output:**
Step 5: With clinical filters active (1 Hz HP, 70 Hz LP, 60/50 Hz notch), the baselines are clean and stable. Any powerline interference visible in the unfiltered view at 50 or 60 Hz is reduced or absent. Step 9: With the 80 Hz HP filter active, the signal amplitude is dramatically smaller than in the standard filtered view. The waveforms appear as very small, fast oscillations rather than the slower brain rhythms visible in the standard band. The 1-second window allows individual fast cycles to be resolved. Step 12: After clearing all filters, the display returns to the unfiltered appearance — slow baseline drifts reappear if the DC offset removal was also disabled, and any previously suppressed powerline interference returns. The filter checkboxes in the Filter tab are all unchecked.

**Screenshot checkpoint:** Take two screenshots: one showing the clinical filter set active (step 5), and one confirming all filters are cleared (step 12). Save them as `lab-05-exercise-3a-{your-initials}.png` and `lab-05-exercise-3b-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Applying the 80 Hz high-pass filter produces no visible signal — the display appears flat | MEG signals in the HFO band (80 Hz+) have very small amplitude; at the default gain they are invisible | Increase the gain substantially using the + button (4–6 presses) before concluding no signal is present |
| After clearing all filters, the display still looks different from the original unfiltered state | Another display setting was changed during the filter exploration (e.g., gain was changed and not reset, or duration was not restored) | Systematically check and reset: Duration to 3 s, gain to initial level, DC offset removal status, and verify all filter checkboxes are unchecked |
| The Filter tab is not visible or accessible | The Filter tab may be a separate panel; in some Brainstorm layouts it appears at the bottom of the screen or as a separate docked panel | Look for a tab labeled "Filter" near the bottom of the Brainstorm main panel; if not found, check View > Panels in the Brainstorm menu |
| After applying the notch filter at 60 Hz, the powerline artifact is still visible | The powerline frequency for your location may be 50 Hz (Europe) not 60 Hz (North America), or vice versa | Check your region's powerline frequency and apply the correct notch; some environments have harmonics at 120 Hz or 100 Hz that require an additional notch |

---

### Exercise 5.4: Axis Resolution — Calibrating to Clinical Standards

**Task:** Use the CTRL+O axis resolution dialog to set a specific display calibration. Then deliberately break the calibration by resizing the window and confirm it is lost. Finally, restore it.

**Steps:**
1. With the AEF#01 MEG viewer open, ensure it is in Column mode with the CTF LT montage, all filters cleared, and Auto-scale disabled.
2. Press **CTRL+O** to open the Set axis resolution dialog.
3. Record the current values for time resolution and amplitude resolution in the space below before changing anything:
   - Current time resolution: ___
   - Current amplitude resolution: ___
4. Enter a new time resolution value that corresponds to a comfortable review pace (the guide notes that 3 seconds per window at typical screen widths produces a per-pixel time resolution in the range of a few milliseconds per pixel; enter a value that makes sense for your screen width and 3-second window).
5. Click OK and observe the figure change.
6. Now deliberately resize the figure window by dragging one of its corners to make it approximately 20% larger.
7. Press CTRL+O again and read the current values. Record them:
   - Time resolution after resize: ___
   - Amplitude resolution after resize: ___
8. Confirm the values have changed from step 3, which demonstrates that resizing breaks the calibration.
9. Re-enter your target values from step 4 in the dialog and click OK to restore the calibration.
10. Switch the x-axis to **absolute time** display via the Display menu or right-click: `Display menu > Time > Display time as absolute time`.
11. Switch it back to **relative time** via the same menu.

**Expected output:**
Step 5: The figure may resize or rescale to achieve the requested resolution. Step 7: The values read from the dialog after resizing are different from the values entered in step 4, confirming the resolution was not preserved through the resize. Step 9: Re-entering the values and clicking OK restores the calibrated display. Step 10: The x-axis labels change from decimal seconds (e.g., 0.000, 0.5, 1.0) to clock format (e.g., HH:MM:SS) when absolute time is selected — this is only visible if the recording file contains an embedded timestamp in its metadata.

**Screenshot checkpoint:** Take a screenshot of the CTRL+O dialog with your target values entered. Save it as `lab-05-exercise-4-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| CTRL+O does not open any dialog | The figure window may not be the active window when you press the keyboard shortcut | Click once inside the figure window to make it active, then press CTRL+O |
| Absolute time display shows the same values as relative time (no clock format) | The AEF recording file may not contain an embedded recording timestamp in the file metadata | This is a data-file limitation, not a Brainstorm error; simply note the observation and continue with relative time |
| After clicking OK in the axis resolution dialog the figure does not visibly change | The entered values may already match the current display resolution, or the change is too small to notice | Enter a value that is clearly very different (e.g., double or half your initial value) to produce a visible change that confirms the dialog is working |

---

### Exercise 5.5: Epilepsy Context — Adapting This Workflow to SEEG Data

**Task:** You are now reviewing interictal SEEG recordings from a patient with drug-resistant focal epilepsy. The SEEG was recorded on a system that stores data as contiguous 5-second epochs. The recording is 4 hours long. Your task is to answer the following questions using the knowledge from this tutorial — not by doing any new analysis, but by reasoning through the workflow adaptations.

**Question 1:** The SEEG recording contains an epileptic spike that occurs at the boundary between epoch 127 and epoch 128. If you review the file without performing the Switch epoched/continuous operation, what will you see at that boundary, and why could this cause a misinterpretation?

_Your answer:_
> ___

**Question 2:** A colleague sets up the SEEG display with Auto-scale (AS) enabled and then scrolls to a 5-second segment containing a large interictal spike. Describe exactly what happens to the display during that page, and explain the specific clinical error that could result from this behavior.

_Your answer:_
> ___

**Question 3:** You want to look for high-frequency oscillations (HFOs) in the SEEG recording at contacts that are in the suspected epileptogenic zone. Which two specific settings from this tutorial would you change, and in which direction (increase/decrease/enable/disable)?

_Your answer:_
> ___

**Model answers:**

Question 1: Without switching to continuous mode, the epoch boundary between epoch 127 and 128 acts as a hard stop in navigation. The spike, which begins at the last 200 ms of epoch 127 and its after-discharge continues into epoch 128, is displayed as two separate truncated waveforms — the rising phase and the peak in one page, and the slow-wave component in the next. The reviewer may interpret these as two separate events rather than one spike-and-slow-wave complex, potentially inflating the interictal burden count or misclassifying the morphology as atypical.

Question 2: When the display window containing the large interictal spike is shown, Auto-scale compresses the vertical range to accommodate the spike's full amplitude. All background brain activity in that window is then displayed at near-zero amplitude relative to the spike — it appears as a flat line. The specific clinical error is that the reviewer may interpret the flat background as an electrodecremental response (brief loss of background activity) that clinicians associate with seizure onset, when in fact the background activity is still present at normal amplitude but is invisible due to scale compression.

Question 3: (1) High-pass filter cutoff: change from 1 Hz (standard clinical) to 80 Hz, to suppress all activity below the HFO band so ripple-band oscillations are visible. (2) Gain (amplitude scale): increase substantially using the + button (4–6 presses), because HFO amplitudes are far smaller than conventional spike amplitudes and would be invisible at standard gain settings. Additionally, reducing the display window duration to 0.5–1 second allows individual HFO cycles (which occur at 80–250 Hz) to be temporally resolved.

---

## Reflection Questions

Answer each in 2–5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. **The link-not-load principle:** Brainstorm does not copy raw data into its database; instead it stores a link and reads only what is currently displayed. Why would loading the full file into memory be a practical problem for epilepsy monitoring recordings specifically? What property of epilepsy monitoring recordings makes this memory management strategy essential?

2. **DC offset removal versus high-pass filtering:** Both DC offset removal and a high-pass filter at 1 Hz remove slow signal components. They are not the same operation. Describe a situation during epilepsy SEEG review where using DC offset removal instead of a permanent high-pass filter would give you an advantage, and a situation where it would mislead you.

3. **The cost of scale errors:** A clinical EEG standard specifies 7 µV/mm for amplitude display because scale determines whether spike morphology is recognizable. Describe how the same epileptic spike waveform would appear differently at a scale that is 10 times too large (compressed) versus 10 times too small (expanded), and what diagnostic error could result from each.

4. **What you still do not know:** After completing this tutorial, you can review raw recordings but you cannot mark the events you found. What specific information would you need to capture for each epileptic spike you visually identify, so that it becomes a usable input for the source localization analysis that will come in later tutorials?

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why each step is necessary, not just what it does: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch: ___/5
- [ ] I understand how this analysis fits into epilepsy research: ___/5
- [ ] I know what can go wrong and how to detect it: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-05-reviewraw-guide.md`
- The technical companion: `docs/summaries/tutorial-05-reviewraw-companion.md`
- Specifically the sections: "Why This Matters" (for the conceptual rationale) and "How This Connects to Epilepsy Research" (for the clinical translation of each step)

---

## What You Produced in This Lab

Summary of outputs to keep:
| Output | Location | What it represents |
|---|---|---|
| All three Link to Raw File nodes switched to continuous mode | Brainstorm database tree, under your subject — AEF#01, AEF#02, Noise | Metadata flag change enabling uninterrupted navigation through the full recordings |
| `lab-05-exercise-1-{initials}.png` | Your local screenshots folder | Both MEG and EOG viewers open simultaneously, confirming the link-not-load architecture |
| `lab-05-exercise-2-{initials}.png` | Your local screenshots folder | AEF#01 MEG viewer configured with CTF LT montage, Column mode, 3-second window, DC offset removal on |
| `lab-05-exercise-3a-{initials}.png` | Your local screenshots folder | Clinical filter set active (1 Hz HP, 70 LP, notch) for epileptic spike review |
| `lab-05-exercise-3b-{initials}.png` | Your local screenshots folder | All filters cleared — confirming the cleanup protocol was completed |
| `lab-05-exercise-4-{initials}.png` | Your local screenshots folder | CTRL+O axis resolution dialog with target calibration values entered |

These outputs will be used in **Tutorial 6 — Multiple Windows** as the starting point for opening and arranging multiple simultaneous recording views. The continuous-mode links and your configured display settings will be reused directly as inputs for the multi-window layout exercises.

---
_Research and education only. Not medical advice. Epilepsy diagnosis and surgical decisions require qualified medical professionals. Source: [Brainstorm Tutorial 5 — Review Raw](https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw)_
