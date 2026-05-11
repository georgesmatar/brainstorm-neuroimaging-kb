# Tutorial 6: Multiple Windows — Practical Guide

> **Difficulty level:** Beginner
> **Estimated time:** 30–45 minutes
> **Prerequisites:** Tutorial 1 (Create Protocol), Tutorial 4 (Channel File), Tutorial 5 (Review Continuous Recordings)
> **Source:** [Brainstorm Tutorial 6 — Multiple Windows](https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows)
> **Medical note:** This guide is for research and education only. Not medical advice. All references to epilepsy, seizure onset zones, or pre-surgical evaluation are in a research and educational context exclusively. Consult qualified epileptologists for any clinical decisions.

---

## What You Will Accomplish

By the end of this tutorial you will know how to open multiple data views simultaneously in
Brainstorm, arrange them on screen using automatic layout modes, assign different montages to
different windows showing the same recording, save a named workspace configuration for reuse,
and force all open time-series figures to share the same amplitude scale for valid visual
comparison. You will also know how to recognize and correct rendering artifacts that can
masquerade as data problems.

## Why This Matters

Every meaningful analysis session in Brainstorm eventually requires looking at more than one
thing at a time — a time-series trace alongside a topographic map, two montage views of the
same SEEG recording, or a pre-ictal window next to an ictal window. Without disciplined window
management, figures stack on top of each other, scale settings mislead, and findings can be
missed or misread. The skills in this tutorial are the ergonomic foundation on which all later
analysis rests. In epilepsy research specifically, the ability to display bilateral montages
simultaneously in synchronized windows is a prerequisite for the lateralization and propagation
analysis that supports seizure onset zone localization.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 1: Create Protocol — your subject data must exist in the Brainstorm database
- [ ] Tutorial 4: Channel File — channel positions must be defined
- [ ] Tutorial 5: Review Continuous Recordings — you must have a raw file open or linked in the database

**Key Terms** _(defined here so you do not need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Tiled layout | A window arrangement mode in which all open figures receive equal screen space, like tiles on a floor. |
| Weighted layout | A window arrangement mode in which figures containing more information (e.g., more channels) receive proportionally more screen space. |
| Full area layout | A window arrangement mode in which each newly opened figure expands to fill all available desktop space, effectively hiding figures behind it. |
| User setup | A saved desktop configuration in Brainstorm that stores the combination and arrangement of open figures so you can restore the same workspace with a single click on a different dataset. |
| Uniform amplitude scale | A display option that forces all open time-series figures sharing the same signal units to use the same y-axis range, making direct amplitude comparison valid. |
| OpenGL | The graphics rendering system that MATLAB uses to draw Brainstorm figures. Hardware acceleration issues in OpenGL can produce visual artifacts that look like data problems but are not. |
| 2D sensor cap | A topographic display that projects sensor positions onto a flat 2D head outline, giving immediate spatial context for which channels are active. |
| Montage | A channel grouping and re-referencing scheme applied at the display level. Different montages can be assigned to different windows showing the same underlying data. |

---

## Step-by-Step Instructions

---

### Step 1: Understand General Window Organization

**What you are doing:** Learning the spatial logic of the Brainstorm desktop before opening any figures.

**Why:** Brainstorm is designed to occupy one side of your screen, with all data figures opening in the remaining desktop space. If you maximize the Brainstorm window, it absorbs the space that figures need, and automatic figure placement breaks. Understanding this model prevents the most common workspace confusion that new users encounter.

**Instructions:**
1. Launch Brainstorm. The main Brainstorm panel should be visible — do not maximize it.
2. Manually resize the Brainstorm panel so it occupies roughly one-third to one-quarter of your screen width, positioned to one side (left or right).
3. Leave the remainder of your screen empty — this is the space Brainstorm will populate with data figures.
4. Keep the Brainstorm control panel visible at all times. It must remain accessible to navigate the data hierarchy.

**What you should see:** The Brainstorm main panel is visible on one side of the screen with a large open area on the remaining portion of the desktop, ready to receive figure windows.

> **Common mistake:** Maximizing the Brainstorm window is the single most frequent setup error for new users. On a standard 1080p laptop screen, a maximized Brainstorm panel leaves no room for figures, causing them to stack invisibly behind the panel. This creates the false impression that opening a file has failed. Keep the Brainstorm window deliberately small and to one side.

> ✓ **Verify your work:** You can see the Brainstorm panel clearly on one side of your screen AND there is visible empty desktop space on the other side. The Brainstorm window does not fill the full screen.

---

### Step 2: Explore Automatic Figure Positioning Layouts

**What you are doing:** Opening several figures and cycling through Brainstorm's four automatic layout modes to see how each arranges your windows.

**Why:** Different tasks call for different layouts. Weighted layout is best for continuous recording review where one primary window needs the most space. Tiled layout is best when you are comparing two equally important views. Understanding the modes prevents you from getting stuck in one that does not suit your task.

**Instructions:**
1. In the Brainstorm database panel, right-click on your raw linked file.
2. From the right-click menu, select **MEG > Display time series** to open a MEG time-series figure.
3. Right-click the same file again and select **EOG > Display time series** to open a second figure showing eye channels.
4. Right-click the same file again and select **MEG > 2D sensor cap** to open a topographic cap view. You now have three figures open.
5. Access the layout menu: in Brainstorm, locate **Window layout options** (this is accessible from the top area of the Brainstorm panel).
6. Select **Tiled** — observe that all three figures are given equal screen space.
7. Select **Weighted** — observe that the MEG figure (with more channels) receives more screen space than the EOG figure.
8. Select **Full area** — observe that only one figure is visible at a time; each figure fills the available space.
9. Select **None** — automatic arrangement is disabled; figures remain wherever they last were.
10. Return to **Weighted** as your working default before continuing.

**What you should see:** With Weighted layout active, the MEG time-series window occupies the largest portion of the available desktop, while the EOG and 2D sensor cap figures are visible but smaller. All three figures are simultaneously visible without overlap.

> **Common mistake:** Selecting None layout and forgetting to change it back. The None setting persists, and the next time you open a figure it will appear at an arbitrary position and size, stacking on top of existing figures. If your windows start overlapping unexpectedly in a later session, check whether the layout is set to None. Return to Weighted or Tiled to restore automatic placement.

> ✓ **Verify your work:** With Weighted layout active, you can see at least two figures simultaneously on screen without them overlapping. The figure with more channels appears larger than the figure with fewer channels.

---

### Step 3: Open Multiple Views of the Same Data

**What you are doing:** Creating two or more independent time-series windows from the same raw file, then assigning a different montage to each window.

**Why:** Two windows showing the same recording with different channel groupings — for example, left hemisphere contacts in one window and right hemisphere contacts in the other — allows you to compare bilateral activity in real time, with the time cursor synchronized across both views. This is the computerized equivalent of the multi-panel simultaneous display used in clinical SEEG review rooms.

**Instructions:**
1. If you already have a MEG time-series figure open from Step 2, that is your first view.
2. To open a second independent view of the same file, right-click the raw file in the database panel and select **MEG > Display time series** again.
   - _Important:_ Do NOT double-click the file. Double-clicking when a figure already exists only brings the existing figure to the foreground — it does not create a new one.
3. Confirm that a second, separate figure window has appeared. You should now have two MEG time-series windows open, both showing the same data.
4. Click inside (not on the title bar, but inside the content area of) one of the figures to select it.
5. Using the Brainstorm montage controls, assign one channel group or montage to that figure (e.g., CTF LT — left temporal channels).
6. Click inside the second figure to select it.
7. Assign a different montage to this figure (e.g., CTF RF — right frontal channels).
8. Scroll either figure's time axis. Observe that the time cursor moves in both windows simultaneously — the two windows are time-synchronized.

**What you should see:** Two separate MEG time-series figure windows are open, each titled independently, each showing a different subset of channels or a different montage. Moving the time cursor in one window advances the time position in both windows.

> **Common mistake:** Double-clicking the file when a figure is already open. The visual result looks the same — a figure appears on screen — but what actually happened is that the existing figure was simply brought to the foreground rather than a new one being created. Check how many figure windows are open (count the separate windows, or check their title bars for distinct identifiers) to confirm a new view was genuinely created. Always use right-click to force a new independent figure.

> **Second common mistake:** Clicking the title bar of a figure rather than inside the figure content area when trying to select a specific window for montage assignment. Many Brainstorm operations apply to the figure that is currently "selected," and the title bar click may not register the correct selection in all window managers. Click inside the figure's signal display area.

> ✓ **Verify your work:** You have two separate figure windows open for the same raw file. Each window displays a different channel group or montage. Scrolling the time axis in one window moves the time marker in the other. The two figures have independent display properties (channel selection, scale) but a shared time position.

---

### Step 4: Save and Restore User Setups

**What you are doing:** Saving the current combination and arrangement of open figures as a named User Setup, then demonstrating how to restore it with a single menu action.

**Why:** If you review many files daily using the same layout — for example, a left temporal window, a right temporal window, and a 2D cap — recreating that arrangement from scratch each time is inefficient and introduces variability. A saved User Setup restores your entire workspace configuration with one click, which also supports reproducibility across reviewers in a research lab.

**Instructions:**
1. Arrange your figures on screen in the configuration you want to save (e.g., two time-series windows with different montages plus the 2D sensor cap, all visible and positioned).
2. Navigate to **Window layout options > User setups > New setup** in Brainstorm.
3. When prompted, type a descriptive name for your setup (e.g., `bilateral_review` or `SEEG_standard`). Click OK.
4. Your setup is now saved in Brainstorm preferences.
5. Close all open figures using **Window layout options > Close all figures**.
6. Open a different file (or the same file again) in the database panel.
7. Navigate to **Window layout options > User setups > [your setup name]**.
8. Brainstorm will recreate the same combination of figure types and positions for the newly selected file.

**What you should see:** After applying your saved setup, the same types of figures that were open when you saved the setup reappear, arranged in the same positions, now displaying data from the file that is currently selected in the database.

> **Common mistake:** Expecting automatic layout (Tiled or Weighted) to remain active after applying a User Setup. Applying a User Setup automatically switches the layout mode to None, disabling automatic arrangement. If you subsequently open an additional figure, it will not be automatically positioned — it will appear at a default position and may overlap your saved layout. Be aware that User Setups and automatic layout are mutually exclusive; if you need to add figures after applying a setup, you will need to position them manually or re-save the updated configuration as a new setup.

> ✓ **Verify your work:** After closing all figures and applying your saved setup to a new file, the same types of figure windows appear in the same screen positions as when you saved the setup. The layout mode indicator should now show None.

---

### Step 5: Apply Uniform Amplitude Scales

**What you are doing:** Enabling the Uniform amplitude scale option to force all open time-series figures with the same signal units to share an identical y-axis range.

**Why:** By default, each Brainstorm figure independently auto-scales its y-axis to whatever range the signals in that figure happen to span. This maximizes visible detail per figure but makes cross-figure amplitude comparison meaningless — a 50 µV spike and a 200 µV spike can appear identical in height if their figures happen to auto-scale to different ranges. Uniform amplitude scale fixes the y-axis across all matching figures so that larger signals genuinely look larger.

**Instructions:**
1. Open two or more time-series figures in Butterfly mode — figures showing signals of the same type and unit (e.g., two MEG figures, both in femtotesla, or two EEG figures, both in microvolts).
2. In the Brainstorm Record tab, locate the **Uniform amplitude scale** button and click it to enable it.
3. Observe that all open figures with matching signal units now share the same y-axis range. A figure whose signals happen to have a lower amplitude range will appear appropriately smaller relative to a figure with larger-amplitude signals.
4. To disable, click the Uniform amplitude scale button again. Each figure returns to independent auto-scaling.

**What you should see:** After enabling Uniform amplitude scale, the y-axis labels on all matching open figures display the same numerical range. A signal that spans less of that range visually appears smaller — as it should if it genuinely has lower amplitude.

> **Common mistake:** Enabling Uniform amplitude scale when the open figures contain signals with different physical units — for example, one MEG figure in femtotesla and one EEG figure in microvolts. These units are not comparable, so the shared y-axis is numerically meaningless. One modality will likely appear pathologically silent (near-zero on the shared scale) or pathologically large, depending on which file's range sets the shared axis. Uniform amplitude scale is only valid when all figures display signals measured in identical units. Always check signal types before enabling this option.

> ✓ **Verify your work:** With Uniform amplitude scale enabled and two MEG figures open, both figures show the same minimum and maximum values on their y-axes. If you then open a figure with a clearly larger-amplitude signal (for example, an ictal epoch compared to a baseline), the baseline signals appear compressed toward the center of the shared axis rather than filling their individual window — confirming the scale is genuinely shared.

---

### Step 6: Troubleshoot Graphic Bugs

**What you are doing:** Learning to recognize OpenGL rendering artifacts, understanding why they occur, and applying the correct fix rather than misinterpreting them as data problems.

**Why:** Graphic rendering artifacts can make a perfectly clean channel look clipped, flat, duplicated, or spiked. If you act on a false appearance — marking a healthy channel as bad, flagging a rendering artifact as an epileptiform discharge, or excluding a clean segment — the error propagates through all downstream analyses. Recognizing the difference between a rendering problem and a data problem protects the integrity of your analysis pipeline.

**Instructions:**
1. If you observe a figure display that seems geometrically inconsistent — for example, a channel trace that appears perfectly flat but only in one window while appearing normal in another window displaying the same data — suspect a rendering artifact rather than a data problem.
2. Before taking any action on the apparent anomaly, first attempt to resolve the rendering issue using one or more of the following approaches, in order of invasiveness:
   - **Update GPU drivers:** Out-of-date GPU drivers are the most common cause of OpenGL bugs in MATLAB-based software.
   - **Upgrade MATLAB:** Newer MATLAB versions contain OpenGL compatibility fixes.
   - **Use the compiled Brainstorm version:** The compiled (non-MATLAB) Brainstorm version uses a pre-packaged MATLAB runtime that may render more reliably than an independently managed MATLAB installation.
   - **Disable hardware OpenGL acceleration:** Navigate to `File > Edit preferences` in Brainstorm and set the OpenGL mode to software or disabled. This eliminates GPU driver bugs but slows rendering.
3. After applying a fix, reopen the figure and check whether the anomaly persists.
4. If the anomaly disappears after switching to software OpenGL, it was a rendering artifact — treat the underlying data as clean. If the anomaly persists, it may be a genuine data feature that warrants further investigation.

- _Parameter:_ Set **OpenGL mode** — default is `hardware`; alternatives are `software` or `disabled`. Hardware uses the GPU (faster but driver-dependent); software uses the CPU (slower but rendering-faithful to the data matrix).

**What you should see:** After disabling hardware OpenGL, the figures redraw using software rendering. The anomaly that was present under hardware rendering either disappears (confirming it was an artifact) or remains (confirming it reflects actual data).

> **Common mistake:** Attributing graphic bugs to data quality rather than to the rendering pipeline. A hardware-accelerated OpenGL bug can produce sharp transients that look like electrode pops, clipped traces that look like saturated channels, or missing segments that look like recording dropouts. The key diagnostic clue is spatial inconsistency: if the apparent anomaly is visible in only one figure window but not in a second window displaying the exact same raw data, it is almost certainly a rendering artifact. Always verify by switching to software OpenGL before concluding that a data problem exists.

> ✓ **Verify your work:** If you encountered an apparent rendering anomaly, confirm that after switching to software OpenGL mode (via `File > Edit preferences`) the anomaly is no longer present. If no rendering anomaly was present during your session, confirm you know the location of the OpenGL preference setting and could access it if needed.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced or demonstrated:
- [ ] A working Brainstorm desktop with the main panel to one side and visible figure space remaining
- [ ] At least two simultaneously open figures arranged automatically using Weighted or Tiled layout
- [ ] Two independent time-series windows from the same raw file, each displaying a different montage, with synchronized time cursors confirmed
- [ ] A named User Setup saved in Brainstorm preferences, verified by closing all figures and restoring them via the setup menu
- [ ] Uniform amplitude scale applied across two or more figures with matching signal units, with the shared y-axis range confirmed visually
- [ ] Familiarity with the OpenGL preference setting and the diagnostic procedure for distinguishing rendering artifacts from data features

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows) and compare step by step. The most common global issue is that the Brainstorm main window was maximized at some point during the tutorial, which disrupts automatic figure placement and causes figures to stack invisibly. If your figures are not appearing where expected, resize the Brainstorm panel to be smaller and non-maximized, then try reopening figures.

---

## How This Connects to Epilepsy Research

The multi-window visualization framework in this tutorial directly mirrors the display environments used in clinical epilepsy monitoring units and SEEG reading rooms. In pre-surgical evaluation for drug-resistant focal epilepsy, a reviewing neurologist simultaneously monitors the hypothesized seizure onset zone (for example, mesial temporal contacts in suspected temporal lobe epilepsy), contralateral homologous regions to assess lateralization, frontal or parietal contacts to track propagation, and contacts adjacent to eloquent cortex for safety margin assessment. Displaying these distinct channel groups in separate synchronized windows — precisely what Step 3 of this tutorial teaches — is the computational research equivalent of that multi-panel clinical review. The Weighted layout (Step 2) matches the clinical convention where the primary scrolling SEEG trace occupies the majority of screen space while anatomical reference panels remain visible but smaller. Saving User Setups (Step 4) supports the standardized display protocols that are a methodological requirement for multi-subject SEEG research, reducing the risk of systematic reviewer bias introduced by inconsistent visualization environments across patients. Uniform amplitude scaling (Step 5) enables the cross-file amplitude comparisons needed for pre- versus post-medication assessment, inter-hemispheric symmetry evaluation, and identification of amplitude signatures at seizure onset — all active research areas in SEEG-based epilepsy network analysis.

**Research and education only. Not medical advice. Ictal onset localization, seizure onset zone identification, and pre-surgical evaluation require interpretation by qualified epileptologists and a multidisciplinary surgical team. No Brainstorm visualization output constitutes a surgical or clinical recommendation.**

---

## What Comes Next

Tutorial 7 — **Event Markers** builds on the raw file review workspace you configured here by teaching you how to annotate specific time points and segments — seizure onsets, interictal discharges, artifacts — directly within the multi-window display environment you have now set up.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 6 — Multiple Windows](https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows)_
