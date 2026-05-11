# Tutorial 5: Review Continuous Recordings — Practical Guide

> **Difficulty level:** Beginner
> **Estimated time:** 45–60 minutes
> **Prerequisites:** Tutorial 1 (Create Protocol), Tutorial 2 (Import Anatomy), Tutorial 3 (Explore Anatomy), Tutorial 4 (Channel File)
> **Source:** [Brainstorm Tutorial 5 — Review Raw](https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw)
> **Medical note:** This guide is for research and education only. Not medical advice. Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## What You Will Accomplish

By the end of this tutorial you will be able to open a raw MEG (or EEG/SEEG) recording in
Brainstorm, navigate through it in time, switch it from epoched to continuous display, select
channel subsets using montages, adjust amplitude and axis scales, and apply on-the-fly
visualization filters. The recording will not be modified in any way — you are learning to
read data, not process it. When you finish, you will have a time-series viewer showing the
auditory evoked field (AEF) dataset displayed as a continuous recording in column mode, with
appropriate amplitude calibration.

## Why This Matters

Every automated analysis in neuroimaging starts with a human judgment: does this recording
contain usable data? Before Brainstorm can localize sources, compute connectivity, or detect
events, a trained observer must inspect the raw signal and form an assessment of its quality.
This tutorial teaches you the instruments for that inspection. The skills you develop here —
reading signal morphology, identifying artifacts, choosing the right amplitude scale — are
the same skills used in hospital epilepsy monitoring units to review SEEG recordings before
surgical planning conferences. Without these skills, downstream analysis results are
untrustworthy because you would have no basis for knowing whether the input data was valid.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 1: Create a Brainstorm protocol
- [ ] Tutorial 2: Import subject anatomy (MRI)
- [ ] Tutorial 3: Explore the anatomy viewer
- [ ] Tutorial 4: Import the channel file for the AEF dataset — the subject's recording must appear in the Brainstorm database tree with a "Link to Raw File" node visible

**Key Terms** _(defined here so you do not need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Link to Raw File | A small database entry (.mat) that stores only the header information from a raw recording — channel names, sampling rate, duration, event times. The actual signal samples stay in the original file on disk; Brainstorm reads them on demand. Your original data is never copied or modified. |
| Epoched file | A recording file organized internally as fixed-length blocks (e.g., 1 second each). The blocks may be stored back-to-back with no gaps, but the software displays them as separate pages unless you tell it otherwise. |
| Continuous file | A recording viewed as a single uninterrupted time series from start to finish. Some recordings are continuous by nature; others are stored as contiguous epochs but can be displayed continuously (see Step 3). |
| Butterfly display | A visualization mode in which every channel trace is drawn on the same vertical axis, all overlaid together. Useful for spotting one channel that is far noisier or larger than all the others. Not useful for reading individual channel labels. |
| Column display | A visualization mode in which each channel trace occupies its own horizontal row, stacked from top to bottom. This is how clinical EEG is read — one channel per row with its label beside it. |
| Montage | A named selection of channels (e.g., "Left Temporal sensors only"). Switching montages reduces the display from 274 MEG sensors down to a manageable regional subset. At this tutorial's stage, montages do not re-reference the signal; they simply choose which channels to show. |
| DC offset removal | Subtraction of the average signal value (computed across the current time window) from each channel's trace. This removes slow baseline drifts so that faster signals are visible. It is a display-only operation — it does not change the file on disk. |
| MEG axial gradiometer | The type of sensor used in CTF MEG systems. It measures the spatial gradient of the magnetic field rather than its absolute value, which makes it less sensitive to distant environmental noise sources. |
| CTF compensation | A noise-reduction algorithm built into CTF MEG systems. Reference sensors placed away from the head measure environmental magnetic noise, and that noise estimate is subtracted from the brain-channel recordings. The result is a much cleaner signal. |
| Auto-scale amplitude | A display option that automatically sets the vertical scale to fit whatever the largest signal amplitude is in the currently visible window. It adjusts continuously as you scroll, which makes comparisons across time unreliable. |
| Axis resolution | An explicit setting specifying how many milliseconds of time per pixel (horizontal) and how many signal units per pixel (vertical) the display uses. Setting this to match clinical EEG standards makes waveform shapes directly comparable to published clinical recordings. |
| Absolute time | Display of the recording's x-axis as real-world clock timestamps (e.g., 14:23:07) when the file contains an embedded recording start time. |
| Relative time | Display of the recording's x-axis starting from 0 seconds at the beginning of the file. |
| Visualization filter | A filter (high-pass, low-pass, or notch) applied to the signal only for display purposes. The original data on disk is untouched. The filter is reapplied fresh every time the display window moves. |
| FitErr | A channel in CTF MEG recordings that reports the error in localizing the three head-position coils (at the nose and ears). A high FitErr value means head position cannot be reliably tracked. |
| HLU (Head Localizing Unit) | CTF MEG channels that report the x, y, z displacement of each head-position coil relative to the MEG sensor array. Used to detect head movement during recording. |

---

## Step-by-Step Instructions

### Step 1: Open the Recordings

**What you are doing:** Right-clicking the Link to Raw File node in the database tree and selecting a channel type to open the time-series viewer.

**Why:** You cannot inspect or navigate the signal until you open a viewer window. Brainstorm uses a "link" rather than loading the full file into memory — this is deliberate. A long MEG recording can be many gigabytes. Loading it entirely would exhaust your computer's RAM. By reading only the portions you are currently viewing from disk, Brainstorm can handle recordings of any length.

**Instructions:**
1. In the Brainstorm database tree (left panel), locate your subject's folder and expand it until you see the node labeled **Link to Raw File**.
2. Right-click that node.
3. From the menu that appears, go to **MEG > Display time series**.
   - _In Brainstorm:_ `Right-click Link to Raw File > MEG > Display time series`
   - This opens a time-series figure showing only the MEG channel type. Other channel types (EOG, ECG, Stim, HLU) can be opened separately from the same menu.
4. Do **not** maximize the Brainstorm main window. Brainstorm positions figure windows automatically, and maximizing the main window causes them to be forced into a very small tile, making waveform reading impractical. Keep the main window in a non-maximized state and let the figure windows float freely.

**What you should see:** A new figure window opens displaying multiple overlapping or stacked signal traces. The window title indicates the file name and the channel type (MEG). The horizontal axis shows time in seconds and the vertical axis shows signal amplitude.

> **Common mistake:** Double-clicking the Link to Raw File node instead of right-clicking it. If the file is stored as epochs, double-clicking opens only the first epoch rather than a navigation-ready viewer. You will see only 1 second of data and no way to scroll forward. Always use right-click to open a continuous or epoch-aware viewer.

> **Verify your work:** A separate figure window (not embedded in the Brainstorm main panel) is open and shows multiple signal traces. The Brainstorm Record toolbar (containing playback and navigation controls) is visible.

---

### Step 2: Navigate in Time

**What you are doing:** Scrolling through the recording using keyboard shortcuts, mouse interactions, and the time panel controls to move to different points in time.

**Why:** A raw recording is not useful if you can only see the first few seconds. Systematic navigation through the full recording is how you assess data quality, locate artifacts, identify interesting patterns, and decide which segments are worth analyzing. Without efficient navigation, long recordings (hours of overnight EEG, days of SEEG monitoring) would be impractical to review.

**Instructions:**
1. Use the following keyboard shortcuts to navigate (the figure window must be the active window):
   - **Right arrow key**: advance forward by one page
   - **Left arrow key**: go back one page
   - **Page Up / Page Down**: jump by larger intervals
   - The tutorial recommends reviewing with a **3-second display window** for a comfortable overview pace, similar to how clinical EEG paper strips were laid out (a 3-second window at 30 mm/s produces about 90 mm of trace, matching traditional paper strip width).
2. To change the display duration (the length of the time window shown):
   - Find the **Duration** field in the Record toolbar or time panel.
   - _Parameter:_ Set **Duration** to `3 s` — this controls how much time is shown across the full width of the figure. The default for this CTF dataset is 1 second per epoch, which is too narrow for comfortable review.
3. To jump directly to a specific time:
   - Click in the **Start time** field in the time panel and type the time in seconds.
4. To use the Epoch selector (when the file is still in epoched mode):
   - A numbered epoch drop-down appears in the toolbar. Clicking it lets you jump directly to a specific epoch number.
5. Click in **blank space** (between traces, or in the margins of the figure) to reposition the time cursor. Do not click directly on a signal trace, which selects the channel instead of moving the cursor.

**What you should see:** As you press the right arrow, the display advances to show a new time segment. The time values on the horizontal axis update. The traces repopulate with the signal from the new time window.

> **Common mistake:** Clicking directly on a signal trace when you intend to reposition the time cursor. In Brainstorm's viewer, clicking a trace selects (highlights) that channel rather than moving the cursor. This is different from many clinical EEG software packages. If a channel becomes highlighted unexpectedly, click in blank space to deselect it.

> **Verify your work:** Pressing the right arrow key advances the display to a new time segment with different signal content. The start time value displayed in the toolbar updates with each page advance.

---

### Step 3: Switch Epoched/Continuous Mode

**What you are doing:** Converting the file's display mode from epoched (fixed 1-second blocks) to continuous (a single uninterrupted time series) by right-clicking the Link to Raw File node and selecting the switch option.

**Why:** The CTF MEG system stores its recordings internally as fixed-length 1-second epochs, not because the recording was actually stopped and restarted every second, but because its hardware architecture was originally designed for event-related experiments. When you record a continuous resting-state session or an ictal monitoring session on a CTF system, the data is still saved in these 1-second blocks. If you review it in epoch mode, navigation stops at each block boundary — you see 1 second, then must manually advance, then see the next second. More critically, if a seizure or other event of interest straddles a 1-second boundary, it will appear as two separate truncated fragments rather than one continuous event. Switching to continuous mode removes these artificial boundaries and treats the whole recording as the single continuous stream it actually is.

**Important:** This operation changes only a metadata flag in Brainstorm's database link file. It does not modify the original .ds file on disk in any way.

**Instructions:**
1. Close the current figure window (or leave it open — you will re-open it after switching).
2. In the database tree, right-click the **Link to Raw File** node.
3. Select **Switch epoched/continuous**.
   - _In Brainstorm:_ `Right-click Link to Raw File > Switch epoched/continuous`
4. Re-open the recording viewer by right-clicking and selecting **MEG > Display time series** again.
5. **Repeat this for every file in the study** — the tutorial dataset contains AEF#01, AEF#02, and a Noise recording. All three must be switched to continuous mode.

**What you should see:** After switching and reopening, the Epoch selector drop-down in the toolbar is grayed out or no longer shows individual epoch numbers. The display can scroll smoothly forward through the entire recording without stopping at 1-second boundaries. Events that span what were formerly epoch boundaries now appear as continuous waveforms.

> **Common mistake:** Applying the switch to only the first file in the study (AEF#01) and forgetting to switch AEF#02 and the Noise recording. When you later navigate or process those files, they will still show epoch boundaries and inconsistent navigation behavior. Always apply this switch to every file that was acquired as a contiguous continuous recording on the CTF system.

> **Verify your work:** Open the switched file, set the duration to 3 seconds, and press the right arrow key repeatedly. The display should advance smoothly without stopping. The Epoch selector should be inactive. If the selector is still active and counting epochs, the switch was not applied or did not take effect — return to the database tree and repeat the right-click operation.

---

### Step 4: Select Display Mode (Butterfly / Column)

**What you are doing:** Toggling between Butterfly mode (all traces overlaid on one axis) and Column mode (each trace in its own row) using the Display mode button in the Record toolbar.

**Why:** Each mode serves a different inspection purpose. Butterfly mode is a quality-control screen: when 274 MEG traces are all overlaid, any single channel with much higher amplitude than the rest immediately stands out as a tall outlier — this is how you rapidly detect a channel with an electrode artifact or an equipment malfunction. Column mode is the reading mode: each channel occupies its own row with a label, allowing you to assess individual waveforms, compare adjacent channels, and identify the location of a signal. Clinical EEG has always been read in column mode for exactly this reason.

**Instructions:**
1. Locate the **Display mode button** in the Record toolbar (the toolbar attached to the figure window or to the main Brainstorm toolbar).
   - _In Brainstorm:_ `Record toolbar > Display mode button`
2. Click it to toggle between Butterfly and Column mode.
3. Start with **Butterfly mode** to scan for any channels with grossly abnormal amplitudes. Look for traces that extend far above or below all others.
4. Switch to **Column mode** for detailed channel-by-channel inspection.

**What you should see:** In Butterfly mode, all traces overlap on the same Y axis in one dense visual mass. In Column mode, each channel is on its own row and the figure shows them stacked vertically. With 274 MEG channels in column mode, the individual traces will be very compressed — this is expected. The next step (montage selection) will reduce the channel count to a readable number.

> **Common mistake:** Attempting to read individual channel labels in Butterfly mode with 274 sensors active. The visual mass of 274 overlapping traces does not allow individual channel identification. Butterfly mode with a full 274-sensor MEG array is useful only for detecting gross outliers (a trace that extends far beyond the overall envelope), not for reading individual channels. To read individual channels, switch to Column mode and then apply a montage (Step 5).

> **Verify your work:** Clicking the display mode button changes the figure layout. Butterfly mode shows dense overlapping traces sharing one Y axis. Column mode shows each trace in its own horizontal lane. Both modes are showing the same underlying signal data.

---

### Step 5: Montage Selection

**What you are doing:** Selecting a predefined channel group from the Montage drop-down menu to display only a relevant subset of sensors.

**Why:** Viewing 274 MEG channels simultaneously in column mode produces text so small and traces so compressed that meaningful visual review is impossible. A montage reduces this to a manageable regional subset — for example, "CTF LT" shows only the left temporal sensors. This is not just a display convenience: it is how clinicians actually read EEG and SEEG. A neurophysiologist reviewing a SEEG recording will display one electrode shaft (16 contacts) at a time in the bipolar montage, systematically working through each shaft. The montage organizes the review so that attention is focused on a spatially coherent set of channels.

**Instructions:**
1. Locate the **Montage drop-down menu** in the Record toolbar or right-click on the figure.
   - _In Brainstorm:_ `Record toolbar > Montage drop-down menu` or `Right-click figure > Montage`
2. From the drop-down, select a predefined montage such as **CTF LT** (Left Temporal sensors).
   - _Parameter:_ Set **Montage** to `CTF LT` to display only left temporal MEG sensors — this reduces the display to a manageable number of channels showing the left temporal region.
3. The figure immediately updates to show only the channels in that montage.
4. Use the keyboard shortcut **Shift+A** to quickly return to "All channels" mode.
5. Try switching between several regional montages (e.g., CTF LT, CTF RF for Right Frontal) to practice navigating regions.

**What you should see:** After selecting a montage, the number of displayed channels drops dramatically (from 274 to a small regional subset). The remaining traces are larger and easier to read. Channel labels become legible. This is the display mode appropriate for systematic review.

> **Common mistake:** Confusing Brainstorm's "display montage" (a channel grouping for display purposes) with an EEG "re-referencing montage" (such as bipolar or average reference, which mathematically transforms the signal). The montages available at this stage of the tutorial perform no signal transformation — they only select which channels to show. A bipolar SEEG montage (which subtracts adjacent contact pairs) requires the Montage Editor, which is covered in a separate tutorial. Reviewing SEEG data in a referential montage when a bipolar montage is needed will make the data appear noisier and will not represent the standard clinical interpretation format.

> **Verify your work:** After selecting a named montage (e.g., CTF LT), the figure shows a reduced set of channels with readable labels. The title or label in the Montage control shows the active montage name. Pressing Shift+A returns the display to all 274 channels.

---

### Step 6: Amplitude Scale Adjustment

**What you are doing:** Adjusting the vertical (amplitude) scale of the display using the gain controls, auto-scale toggle, DC offset removal toggle, and the flip Y-axis option.

**Why:** Amplitude scaling determines whether you can see the signals of interest. If the scale is too large (zoomed out), small neural signals appear as a flat line and only large artifacts are visible. If the scale is too small (zoomed in), normal background activity fills the entire vertical space and any artifact or large event extends off the top and bottom of the screen. Correct scaling is especially critical for epilepsy work: clinical standards for EEG amplitude display (7 microvolts per millimeter) were established specifically so that epileptic spikes are visually prominent enough to detect but small enough that adjacent traces do not overlap.

**Instructions:**
1. Use the **gain buttons** (labeled + and − in the toolbar) to increase or decrease the vertical scale.
2. Toggle **Auto-scale (AS)** on or off. Auto-scale automatically adjusts the scale to fit the largest signal in the current window.
   - _Recommendation:_ **Disable Auto-scale** for systematic review. When it is enabled and you scroll to a window containing a large artifact (eye blink, electrode movement), Auto-scale will rescale the entire display to fit that artifact, making all other channels appear flat. You will then mistake normal brain activity for "signal dropout" when it is actually just extreme scale compression around the artifact.
3. Toggle **DC offset removal** on.
   - _Parameter:_ Set **DC offset removal** to `Enabled (recommended)` — this subtracts the mean signal value of each channel computed across the currently displayed time window. For unfiltered MEG data, amplifier drift and very slow signal components can shift the entire trace up or down by a large amount, consuming the vertical display range and hiding faster neural signals. DC offset removal corrects this for display only; the file on disk is not changed.
   - Note: DC offset removal is not the same as high-pass filtering. It removes only the mean of the current window, not all slow-frequency content. If you later apply a high-pass filter permanently (in processing steps from later tutorials), you should disable DC offset removal to avoid double-correcting.
4. The **Flip Y axis** option inverts all traces vertically. Use this only if you have a specific reason to match a different polarity convention. If you enable it, note it carefully — an inverted display can lead to incorrect polarity judgments about spike direction.

**What you should see:** After disabling Auto-scale and enabling DC offset removal, the traces should show stable baselines and clearly visible fluctuations. Gain adjustments change the height of all traces uniformly. The vertical axis labels update to reflect the current amplitude range.

> **Common mistake:** Leaving Auto-scale enabled while scrolling. When the display window moves over a segment with a large artifact (eye blink, electrode pop), the auto-scaling compresses everything else to near-flat. This creates the false appearance of "all channels going quiet," which can be mistaken for a loss of signal or a very unusual neurophysiological event. Always disable Auto-scale before systematic review and use a fixed, manually set gain.

> **Verify your work:** Disable Auto-scale, set a gain that makes background MEG activity fill roughly one-quarter to one-third of the vertical space in each channel row, and scroll through several pages. The scale should remain constant across pages, even when moving to segments with more or less activity.

---

### Step 7: Set Axis Resolution

**What you are doing:** Explicitly specifying the time-per-pixel and amplitude-per-pixel display resolution using the axis resolution dialog (shortcut CTRL+O or via the Display menu).

**Why:** When you set the amplitude gain in Step 6, you are adjusting the scale interactively. But the absolute calibration of the display — how many microvolts per millimeter, how many milliseconds per centimeter — depends on both the gain setting and the pixel dimensions of the figure window. If someone resizes the window, the calibration changes even though the gain did not. Setting the axis resolution explicitly decouples the calibration from the window size. This matters for epilepsy research because waveform shape recognition is scale-dependent: a spike that looks sharp at the correct scale looks like a slow wave at a compressed scale, and vice versa. The international clinical EEG standard (30 mm/s time scale, 7 µV/mm amplitude scale) was established so that trained readers always see spike morphology under the same conditions. Reproducing those conditions in Brainstorm makes your visual review directly comparable to clinical EEG reading.

**Instructions:**
1. With the time-series figure window active, press **CTRL+O** to open the Set axis resolution dialog.
   - _In Brainstorm:_ `Display menu (right side of figure) > Amplitude > Set axis resolution` or use the keyboard shortcut `CTRL+O`
2. Enter the desired time resolution (time per pixel, in ms or s) and amplitude resolution (amplitude unit per pixel).
3. Click OK. Brainstorm will resize or rescale the figure to achieve the specified resolution.
4. You can also switch the x-axis between **absolute time** (real-world clock, e.g., 14:23:07) and **relative time** (seconds from file start) via:
   - _In Brainstorm:_ `Display menu > Time > Display time as absolute time` or `Display time as relative time`
   - Use absolute time when you need to correlate specific moments in the recording with a clinical log or seizure diary that uses wall-clock timestamps.

**What you should see:** After applying axis resolution settings, the figure may resize or the signal traces may expand or compress to match the specified calibration. At standard clinical EEG settings, individual background oscillations (such as the MEG alpha rhythm at 8–12 Hz) should be visually resolvable as distinct cycles.

> **Common mistake:** Resizing the figure window after setting axis resolution. Dragging the corner of the figure to make it larger or smaller immediately destroys the calibrated resolution because the same number of pixels now spans a different physical area on screen. The resolution must be re-applied using CTRL+O after any window resize. Enabling Auto-scale (AS) after setting resolution also overrides the calibration.

> **Verify your work:** Open the axis resolution dialog (CTRL+O), note the values, close it, resize the figure window slightly, reopen the dialog, and confirm that the values have changed (this confirms that resizing breaks the calibration). Then re-enter your target values and click OK to restore the calibration.

---

### Step 8: Visualization Filters

**What you are doing:** Applying a high-pass, low-pass, or notch filter to the currently displayed time window using the Filter tab in the Brainstorm interface.

**Why:** Raw, unfiltered MEG or EEG data contains signals at all frequencies simultaneously: very slow drifts below 0.5 Hz (amplifier drift, movement), brain signals from 1 to 150 Hz, muscle artifact from 10 Hz upward, and powerline interference at exactly 50 or 60 Hz. Viewing the full unfiltered signal makes it difficult to assess specific frequency bands. By applying a visualization filter, you can temporarily suppress the frequency ranges that are not relevant to what you are currently examining. For epilepsy spike review, a high-pass at 1 Hz and a notch at 50/60 Hz are standard (matching clinical EEG filter conventions). For high-frequency oscillation detection, a high-pass at 80 Hz reveals ripple-band activity invisible at standard settings. These filters are strictly for on-screen viewing — the original data remains unmodified.

**Instructions:**
1. Locate the **Filter tab** in the Brainstorm interface (it appears as a tab or panel associated with the time-series viewer).
   - _In Brainstorm:_ `Filter tab > High-pass / Low-pass / Notch`
2. To apply standard clinical EEG filters for spike review:
   - Enable **High-pass** cutoff at `1 Hz` — removes slow drifts below 1 Hz
   - Enable **Low-pass** cutoff at `70 Hz` — removes muscle artifact above 70 Hz
   - Enable **Notch** at `50 Hz` (Europe) or `60 Hz` (North America) — removes powerline interference
3. To review high-frequency oscillations (HFOs, advanced use — investigational; see Epilepsy Connection section):
   - Enable **High-pass** at `80 Hz`
   - Reduce the amplitude scale significantly (increase gain) to see the smaller-amplitude HFO waveforms
   - Use a shorter display window (0.5–1 second) to resolve individual oscillation cycles
4. After finishing any filtered inspection session, **explicitly uncheck all filters** before continuing general review.
   - _Parameter:_ Confirm **Filter all results** is set to `off` (this is an advanced option not needed at this stage).

**What you should see:** When high-pass and notch filters are applied, slow drifts disappear from the baseline and any visible 50/60 Hz sinusoidal oscillation (powerline artifact) vanishes or is strongly reduced. The remaining traces show brain signal more clearly. When filters are removed, the original unfiltered appearance returns because the data file was never changed.

> **Common mistake:** Forgetting to uncheck filters after a targeted inspection session. If you applied a high-pass at 80 Hz to look for HFOs and then close the filter panel without unchecking it, the filter stays active. As you continue scrolling through the recording, all activity below 80 Hz — including epileptic spikes, alpha rhythm, slow waves, and essentially all conventional clinical EEG patterns — is invisible. You can navigate through substantial ictal activity without recognizing it. Make disabling visualization filters part of your routine at the end of every targeted filter session. Also be aware that filters applied to very short windows (less than 2–3 seconds) can produce distorted waveforms at the edges of the window due to filter initialization effects; always use a display window that is meaningfully longer than the lowest frequency you are filtering.

> **Verify your work:** Apply a high-pass filter at 1 Hz, observe that very slow baseline drifts (if any) disappear. Then remove the filter and confirm that the original unfiltered appearance returns. If the display looks identical with and without the filter, either the data was already free of slow drift, or the filter toggle did not take effect — check the filter tab to confirm the checkbox state.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:
- [ ] An open time-series figure showing the AEF dataset in **continuous mode** (not epoched — the Epoch selector is inactive)
- [ ] The recording displayed in **Column mode** with a regional montage selected (e.g., CTF LT), showing a readable number of channels with visible labels
- [ ] **Auto-scale disabled**, a fixed gain applied that makes background activity fill approximately one-quarter to one-third of each channel row
- [ ] **DC offset removal enabled**, so baselines are stable and not drifting
- [ ] The axis resolution set to a known value using CTRL+O
- [ ] **All visualization filters disabled** (filter checkboxes unchecked after any targeted filter exploration)
- [ ] The switch to continuous mode applied to **all three files** in the study (AEF#01, AEF#02, Noise)

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw) and compare step-by-step. The most common issue is that the file was not successfully switched from epoched to continuous mode — the Epoch selector in the toolbar will still be active if the switch did not take effect. Return to the database tree, right-click the Link to Raw File node, and confirm that "Switch epoched/continuous" is available and apply it.

---

## How This Connects to Epilepsy Research

Every technique introduced in this tutorial has a direct equivalent in clinical epilepsy practice. When a neurology team reviews a patient's SEEG recording before a surgical planning conference, they use exactly these operations: they open the recording in continuous mode to avoid page-break artifacts, select a bipolar montage showing one electrode shaft at a time, set the amplitude scale to clinical standard (approximately 300–500 µV full-scale for SEEG interictal review), and apply visualization filters at 1 Hz high-pass and 50/60 Hz notch to suppress drift and powerline noise. For high-frequency oscillation research — which investigates ripples (80–250 Hz) and fast ripples (250–500 Hz) as potential biomarkers of the epileptogenic zone — the visualization filter in Step 8, combined with the axis resolution setting in Step 7, is the mechanism by which analysts first identify HFO-generating contacts before applying automated detection algorithms. The skills in this tutorial are therefore not preliminary to epilepsy research — they are part of it. Incorrect amplitude calibration causes missed spikes; persistent visualization filters cause missed seizure patterns; failure to switch to continuous mode causes fragmented seizure onset morphology. Each error in this tutorial propagates directly into errors in downstream source localization and connectivity analysis.

---

## What Comes Next

Tutorial 6 — **Multiple Windows** — builds on the display skills you developed here by showing how to open and arrange multiple recording views simultaneously, which is essential when comparing signal from different channel types or different time periods side by side.

Tutorial 7 — **Event Markers** — builds on your ability to navigate the recording by teaching you to mark specific moments in time (such as epileptic spikes or seizure onsets) as named events. Everything you reviewed visually in this tutorial becomes the input for event marking in Tutorial 7.

---

_Research and education only. Not medical advice. Epilepsy diagnosis and surgical decisions require qualified medical professionals. Source: [Brainstorm Tutorial 5 — Review Raw](https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw)_
