# Tutorial 17: Visual Exploration of Brainstorm Recordings — Practical Guide

> **Difficulty level:** Beginner
> **Estimated time:** 45–60 minutes
> **Prerequisites:** Tutorial 15 (Epoching), Tutorial 16 (Averaging), a Brainstorm database containing at least one averaged EEG or MEG recording, basic familiarity with the Brainstorm GUI
> **Source:** [Brainstorm Tutorial 17 — ExploreRecordings](https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings)
> **Medical note:** This guide is for research and education only. Not medical advice.

---

## What You Will Accomplish

By the end of this tutorial you will be able to open an averaged EEG or MEG recording in Brainstorm and inspect it in three different ways: as a color-coded spatial map of sensor amplitudes (sensor topography), as a grid of individual channel waveforms positioned in space (2D Layout), and as a movie or contact-sheet image capturing how the spatial map evolves over time. You will also know how to select a specific time window, export that segment for further analysis, and make publication-quality edits to any figure.

## Why This Matters

Every quantitative analysis in neuroimaging rests on data that a human being first reviewed and judged to be trustworthy. Source localization, connectivity analysis, and statistical mapping all inherit the quality of the recordings they are computed from. Visual exploration is not a cosmetic step — it is the single most important quality gate in the preprocessing pipeline. The experienced neurophysiologist's eye catches artifacts, polarity errors, and unexpected signal patterns that automated pipelines miss. In epilepsy research, the spatial and temporal patterns you learn to read here — spike field distributions, propagation trajectories, and component morphologies — directly inform pre-surgical hypotheses about where seizures originate and how they spread.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 15: Epoching — to produce trial-segmented recordings
- [ ] Tutorial 16: Averaging — to produce the averaged file this tutorial visualizes

**Key Terms** _(defined here so you don't need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Sensor topography | A spatial map that assigns a color to each EEG or MEG sensor based on its amplitude at a given moment in time. Colors are interpolated between sensors to form a continuous map. |
| 2D Layout | A Brainstorm view that places each sensor's full time-series waveform at the spatial position of that sensor on the scalp, so you can see both shape and location at once. |
| Magnetic interpolation | A Brainstorm method (MEG only) that uses the forward and inverse electromagnetic problems to reconstruct the magnetic field on a high-resolution virtual sensor surface, producing a smoother map than simple spatial averaging. |
| Contact sheet | A single large image containing topographic maps sampled at many consecutive time points, arranged as a grid — a visual summary of how the field evolves over time. |
| SSP projector | A Signal Space Projection operator that removes one specific spatial pattern (for example, an artifact) from all recordings by projecting the data onto a subspace that excludes that pattern. |
| 2D disc | A sensor display mode that projects the 3D sensor array onto a flat disc using a polar projection. Geometrically distorts the positions of temporal and occipital sensors. |
| Equivalent current dipole (ECD) | A simplified model of a neural source as a single point with a direction and a strength. A clean topographic map with one maximum and one minimum separated by a zero-crossing is consistent with a single ECD generator. |
| Volume conduction | The passive spread of electric (or, to a lesser degree, magnetic) fields through the conductive tissues of the head. Causes signals from one generator to appear on many sensors simultaneously, which can be mistaken for connectivity between brain regions. |
| BEM (Boundary Element Model) | A computational head model derived from structural MRI that represents the head as nested conducting shells. Required for the magnetic interpolation forward problem and for source estimation. |

---

## Step-by-Step Instructions

---

### Step 1: Display 2D/3D Sensor Topography

**What you are doing:** Render the amplitude values recorded at each sensor as a color map displayed at the sensor positions, either on a 3D model of the head, a 2D projection of the head, or a flat disc.

**Why:** A sensor topography gives you the full spatial picture of which parts of the scalp or MEG helmet are electrically or magnetically active at any moment. This is the first tool for recognizing where a neural event (such as an interictal spike or an auditory evoked response) is strongest, and whether the spatial pattern is consistent with a plausible neural generator.

**Instructions:**
1. In the Brainstorm database panel, locate your averaged EEG or MEG recording file.
2. Right-click on the file to open the context menu.
3. Navigate to the sensor display options:
   - _In Brainstorm:_ `Right-click > MEG > 3D sensor cap` (or `EEG > 3D sensor cap` for EEG data)
4. A colored topographic map opens in the viewer. The time cursor (vertical gray line) determines which time point is displayed. Click anywhere on a linked time-series window to jump to that moment.
5. To add contour lines that mark iso-amplitude boundaries:
   - _In Brainstorm:_ `Right-click on the topography figure > Contour lines > [choose a number]`
   - _Parameter:_ Set **Contour lines** to `5` or `10` — this draws lines connecting sensors of equal amplitude, helping you precisely locate the maximum and minimum of the field.
6. To display or hide sensor labels and markers, press `Ctrl+E` on the keyboard while the topography figure is active.
7. To switch between display modes:
   - _In Brainstorm:_ `Right-click on the figure > MEG > 2D sensor cap` (preserves 3D geometry folded into 2D) or `2D disc` (flat polar projection)
   - Start with **3D sensor cap** for all serious analysis. Switch to 2D only to compare with published figures that use those formats.

**What you should see:** A new figure window opens showing the sensor array with colors ranging from warm (positive amplitude) to cool (negative amplitude). At the time of a neural event peak, you should see at least one warm region and one cool region separated by a boundary — the visual signature of a dipolar generator. If contour lines are enabled, concentric closed lines appear around the maximum and minimum.

> **Common mistake:** Choosing the 2D disc display mode for temporal or occipital data. The disc projection compresses temporal and occipital electrode positions toward the edges of the map. For temporal lobe epilepsy — where the electrodes of clinical interest (F7/F8, T7/T8) are precisely in the most distorted zone — the 2D disc can make a focal right temporal maximum appear almost as if it is at the occipital pole. Always use 3D sensor cap or 2D sensor cap for publications and any analysis involving temporal or occipital channels.

> ✓ **Verify your work:** A figure window is open and displays a colored spatial map. When you click at a time point where a neural response should be present (for example, the peak of an auditory evoked potential around 100 ms), the colors intensify and show a spatially structured pattern. Clicking at a baseline time point (before stimulus onset) shows much weaker, less structured colors.

---

### Step 2: Use Magnetic Interpolation (MEG data only)

**What you are doing:** Apply Brainstorm's magnetic interpolation method to produce a smoother topographic display for MEG data by reconstructing what a high-density virtual sensor array would have recorded.

**Why:** MEG systems like the Elekta-Neuromag combine magnetometers (sensitive to total field) and planar gradiometers (sensitive to field gradients) at each location. These sensor types have different units and different spatial sensitivities — you cannot simply average them into one map. Magnetic interpolation solves this problem by estimating the underlying neural sources from all sensor types together and then computing what a uniform grid of pure magnetometers at high density would have measured. The result is a single, physically interpretable magnetic field map.

**Instructions:**
1. Open a topographic map of your MEG data using the steps in Step 1.
2. With the MEG topography figure open, right-click and look for the interpolation option to switch from spatial to magnetic interpolation.
   - _In Brainstorm:_ The default MEG topography uses magnetic interpolation on Neuromag-compatible systems. If the map appears jagged or noisy, verify that the correct interpolation method is active in the display options.
3. Compare the result to the basic spatial interpolation: magnetic interpolation produces a smoother field map with better-defined maxima and minima.

**What you should see:** The topographic map becomes visually smoother. The field extrema (the strongest positive and negative regions) are better defined. For an interictal spike average, you should see a clear dipolar pattern with a distinct maximum and minimum separated by a field-reversal boundary.

> **Common mistake:** Treating the interpolated field map as if it were the raw recorded data at higher spatial resolution. The smoothness of the interpolated map is a consequence of the regularization assumptions built into the inverse solution used in the intermediate step. It reflects the model's assumptions as much as it reflects the true neural field. A bad or noisy channel not marked before this step will produce artifacts in the interpolated map that may not be obvious. Always verify that bad channels are marked and excluded before relying on magnetic interpolation for interpretation.

> ✓ **Verify your work:** The topographic display looks noticeably smoother than the uninterpolated version. No isolated hot spots appear at a single sensor location (which would indicate an artifact or an unmarked bad channel inflating the map locally).

---

### Step 3: Use 2D Layout View

**What you are doing:** Open a view that displays every sensor's full time-series waveform at the spatial position of that sensor, so you can see both the temporal shape and the spatial distribution of activity simultaneously.

**Why:** The 2D Layout is the closest analog to a traditional clinical EEG recording strip, except that traces are arranged spatially rather than in sequential rows. It allows you to see whether a waveform is sharper at frontal sensors and broader at temporal sensors, whether a deflection propagates across the scalp over milliseconds, and whether polarity reverses between adjacent electrode groups — the hallmark of a dipolar generator passing between them. This is the primary quality-inspection view for any averaged dataset before proceeding to source analysis.

**Instructions:**
1. Right-click on the averaged recording file in the database panel.
2. Select the 2D layout display option:
   - _In Brainstorm:_ `Right-click > EEG > 2D Layout` (or `MEG > 2D Layout` for MEG)
3. A figure opens with mini-traces positioned at sensor locations. Each trace shows the full time axis.
4. Use the zoom controls to adjust what you see:
   - _Parameter:_ `Ctrl + mouse wheel` — zooms the time axis and amplitude together. Use this to spread out the waveforms in time.
   - _Parameter:_ `Shift + mouse wheel` — zooms only the amplitude axis. Use this to prevent large deflections from clipping without changing the time scale.
5. The horizontal gray line in each mini-trace is the zero line. A deflection above zero is positive; below is negative. Polarity reversal between adjacent electrodes — one trace goes up while its neighbor goes down — indicates a dipolar source passing between them.
6. The vertical gray line is the time cursor and is linked to all other open figures. Clicking the 2D layout at a specific time advances the topographic map to that moment.

**What you should see:** A grid of small waveform traces covering the figure, each positioned approximately where that electrode sits on the scalp. At the time of a neural event, you should see a cluster of deflecting traces concentrated in one spatial region, with the deflection traveling across the layout over time if propagation is occurring. The zero lines and trace amplitudes should be consistent with expected physiological amplitudes (scalp EEG: tens of microvolts; MEG magnetometers: hundreds of femtotesla).

> **Common mistake:** Attempting to read a 256-channel 2D layout at the default zoom. With 256 channels, the individual traces are unreadably small and overlap. The visual information is effectively destroyed at default zoom for high-density arrays. Instead, zoom in spatially by focusing the display on the region of interest (for example, left temporal channels in left TLE), or use channel clusters (Tutorial 19) to display only the subset of channels relevant to your question.

> ✓ **Verify your work:** You can identify which electrode position shows the earliest and largest deflection for the neural event in your data. If you click at the peak of a waveform in the layout, the linked topographic map (if open) jumps to that time point and shows a clear spatial distribution centered around the electrode group where the deflection is largest.

---

### Step 4: Time Selection and Export

**What you are doing:** Click and drag on any time-series figure to select a specific time window, then export or average that segment for further analysis.

**Why:** Not all of a recording is equally informative. For source localization of an interictal spike, you need the 10–20 ms window centered on the spike peak — not the entire epoch. For connectivity analysis, you need to extract specific stationary segments that do not span state transitions. Time selection lets you isolate exactly the segment that answers your question and saves it in a form that subsequent analysis steps can use.

**Instructions:**
1. With any time-series figure open (the 2D layout or a standard time-series view), click and drag across the time axis to select a window. A colored highlight covers the selected region.
2. To enter precise time boundaries instead of clicking:
   - Right-click anywhere in the figure and look for an option to specify selection start and end times manually in milliseconds.
   - _Parameter:_ **Selection start** — the beginning of the window in ms, within the file's time range.
   - _Parameter:_ **Selection end** — the end of the window in ms.
3. Right-click on the selected region. A menu appears with export options:
   - _In Brainstorm:_ `Right-click on selection > Average time` — computes the mean amplitude across all time samples in the window and produces one scalar value per channel (a spatial snapshot).
   - _In Brainstorm:_ `Right-click on selection > Export to database` — saves the selected time segment as a new recording file in the Brainstorm database, available for subsequent analysis.
   - _In Brainstorm:_ `Right-click on selection > Export to file` — saves to a file outside the database.
   - _In Brainstorm:_ `Right-click on selection > Export to Matlab` — sends to the MATLAB workspace as a variable.
4. For most subsequent Brainstorm analyses (source estimation, connectivity), choose **Export to database** so the file is immediately available in the database tree.

**What you should see:** After "Export to database", a new file entry appears in the Brainstorm database panel under the same subject and condition. Its time range corresponds to the window you selected. After "Average time", a topographic map opens showing the mean spatial distribution over the selected interval.

> **Common mistake:** Selecting a wide window that spans multiple distinct signal components and then averaging across it. For example, selecting 0 to 500 ms and averaging will mix an N100 (negative peak at 100 ms) and a P300 (positive peak at 300 ms) into a single spatial map that represents neither component accurately. For component-specific analysis, use narrow windows of approximately ±20 to 30 ms around each peak. For epilepsy data, avoid selecting windows that include both the spike phase and the following slow wave — these are physiologically distinct events reflecting different mechanisms and must be analyzed separately.

> ✓ **Verify your work:** The exported database file appears in the database tree with a time range matching your selection. If you open it and check its duration, it equals the length of the window you selected. If you performed "Average time," a topographic map opens and the color pattern matches your expectations for that component at that latency.

---

### Step 5: Capture Snapshots and Create Movies

**What you are doing:** Save the current figure as a static image, create a contact sheet showing multiple time frames in one image, or generate a movie showing the temporal evolution of a topographic map.

**Why:** Documentation and communication of results requires that figures can be exported in reproducible, sharable form. Contact sheets provide a visual proof that the spatial field evolved coherently across the duration of a neural event — evidence supporting the interpretation of a single dominant source rather than unrelated superimposed activity. Time-evolution movies are increasingly expected as supplementary materials in neuroimaging publications.

**Instructions:**

**To save a single figure as an image:**
1. With any Brainstorm figure open and showing the frame you want:
   - _Keyboard shortcut:_ `Ctrl+I` — saves the figure directly as an image file.
   - _In Brainstorm:_ `Right-click on the figure > Snapshot > Save as image` — opens a file dialog where you specify the filename and format.
   - _In Brainstorm:_ `Ctrl+J` — opens the current figure as a new MATLAB image object without saving to disk.

**To create a contact sheet:**
1. _In Brainstorm:_ `Right-click on the figure > Snapshot > Contact sheet and movies`
2. A dialog opens where you specify the time range and the number of frames or the time step between frames.
   - _Parameter:_ Match the time step to the temporal scale of your event. For interictal spikes (rise time 5–20 ms), use 2–5 ms steps. For slow waves (200–800 ms duration), 20–50 ms steps are appropriate.
3. The result is a single large image containing all frames arranged as a grid.

**To create a time-evolution movie:**
1. _In Brainstorm:_ `Right-click > Snapshot > Contact sheet and movies > [movie option]`
   - _Parameter:_ **Movie format** is `.avi`.
   - _Parameter:_ **Movie type** options include horizontal rotation, vertical rotation, and time evolution. Select **time evolution** to show the topographic map changing over the selected time range.
2. Keep the figure visible during movie rendering. Minimizing or covering the figure during rendering can produce blank or corrupted output.

**What you should see:** For a snapshot, an image file appears on disk (or a new MATLAB figure opens). For a contact sheet, a single large image opens showing the topographic map at multiple time points from left to right across the grid. For a movie, an `.avi` file is written to disk and can be opened in any video player.

> **Common mistake:** Using a colormap that auto-scales independently for each frame of the movie or contact sheet. If the colormap rescales to the peak value in every frame, an early frame with a small-amplitude precursor will appear saturated with the same color intensity as the large-amplitude spike peak frame. The movie then gives a visually false impression that all frames have equal amplitude, hiding the actual dynamics. Fix the colormap to a single consistent range covering the full amplitude range of the event before rendering.

> ✓ **Verify your work:** Open the saved contact sheet image. Verify that all frames share the same colormap scale (the colorbar values are identical across frames). Verify that the earliest frames show lower-amplitude colors and the spike peak frame shows the maximum saturation, consistent with the actual temporal amplitude profile.

---

### Step 6: Edit Figures with MATLAB Tools

**What you are doing:** Activate MATLAB's built-in plot-editing toolbar within a Brainstorm figure to modify visual properties such as axis labels, font sizes, colors, and line widths.

**Why:** Brainstorm's default figure settings are designed for interactive analysis, not always for publication. Adding explicit axis labels with units, adjusting font sizes for legibility in print, and removing unnecessary elements often requires MATLAB's figure editor. This step also allows you to add the specific labeling that peer-reviewed journals typically require for topographic figures: colorbar units (microvolts for EEG, femtotesla for MEG magnetometers, fT/cm for gradiometers), sensor position markers, and a time stamp.

**Instructions:**
1. With any Brainstorm figure open, locate the MATLAB figure toolbar at the top of the figure window.
2. Click the **Edit plot** button (the cursor/arrow icon in the MATLAB toolbar) to enter MATLAB editing mode.
3. In editing mode, you can click on any graphical element (axis label, colorbar, title, line) to select it and open a property editor panel.
4. Make your changes (font size, label text, color, etc.).
5. When you are finished editing, click the **Edit plot** button again to deactivate MATLAB editing mode and restore Brainstorm's interactive callbacks.

**What you should see:** While in Edit plot mode, clicking on figure elements selects them (a blue border or handles appear). After clicking Edit plot again to exit, the standard Brainstorm interactions (time cursor movement, right-click menus, selection drag) work normally again.

> **Common mistake:** Attempting to use Brainstorm-specific mouse interactions — advancing the time cursor, dragging a time selection, right-clicking for the context menu — while MATLAB's Edit plot mode is still active. In Edit plot mode, MATLAB intercepts all mouse events for its property editor. Clicking appears to do something (it may move an axis label), but Brainstorm's callbacks are silently disabled. The figure will not respond as expected. Always click the Edit plot button a second time to exit editing mode before resuming Brainstorm operations.

> ✓ **Verify your work:** After exiting Edit plot mode, click somewhere on the time series or topographic map and confirm that the time cursor moves normally. Right-click and confirm that the Brainstorm context menu (with options like "Snapshot", "Contour lines", etc.) appears. If these work correctly, you have successfully exited MATLAB editing mode.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:
- [ ] At least one sensor topography figure displayed as a 3D sensor cap, showing a spatially structured color map at the time of the neural event peak
- [ ] At least one 2D Layout figure showing channel waveforms at their spatial positions
- [ ] One exported time-window file in the Brainstorm database, covering a specific component peak or event of interest
- [ ] One contact sheet image or movie file showing the temporal evolution of the topographic map
- [ ] At least one figure with publication-ready annotations added via MATLAB editing tools

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings) and compare step-by-step. The most common global issue is that the averaged recording file from Tutorial 16 was not properly generated or is not visible in the database — verify that Tutorial 16 completed successfully and that the correct database and protocol are selected in Brainstorm before opening any files.

---

## How This Connects to Epilepsy Research

This tutorial teaches the visual skills that underlie every pre-surgical EEG and MEG analysis in epilepsy. In Phase I non-invasive evaluation, a neurophysiologist reviews scalp EEG topographic maps of interictal spikes to characterize the field distribution — the location of the voltage maximum, the field gradient, and the spatial extent — as a first step toward localizing the irritative zone. A focal spike over left temporal electrodes with a characteristic dipolar pattern is consistent with a left mesial temporal generator; a broad, bilateral pattern suggests a generalized or multifocal network, which carries different surgical implications. The 2D Layout view, which shows all channels simultaneously with their spatial relationships, is the primary tool for identifying whether ictal activity begins focally and propagates, or arises broadly across the scalp — information that directly guides the Phase II SEEG electrode implantation strategy. Time window selection (Step 4) creates the specific epoch files that feed source localization (Tutorial 22), which maps the spike generator back onto the patient's MRI. Contact sheets and movies (Step 5) are standard figures in multidisciplinary epilepsy surgery conferences where neurophysiologists, neuroradiologists, neurosurgeons, and neuropsychologists jointly review convergent evidence. None of these downstream uses are possible without first mastering the visual inspection skills this tutorial introduces. All applications described here are for research contexts only.

## What Comes Next

Tutorial 18 — **Colormaps** builds on the topographic figures you created here by showing how to control and customize the colormap applied to any Brainstorm display, which is essential for producing consistent, perceptually accurate visualizations across all figure types.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 17 — ExploreRecordings](https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings)_
