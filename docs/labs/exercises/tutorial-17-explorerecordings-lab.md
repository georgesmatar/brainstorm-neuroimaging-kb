# Lab Notebook: Tutorial 17 — Visual Exploration of Brainstorm Recordings

> **Estimated time:** 60–75 minutes
> **Difficulty:** Beginner
> **Dataset required:** Averaged EEG or MEG recording from Tutorial 16 (sample auditory evoked response dataset)
> **Download:** Use the dataset from Tutorial 1: sample_introduction.zip — see https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
> **Medical disclaimer:** Research and education only. Not medical advice.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Open an averaged EEG or MEG recording and display it as a spatially organized color-coded topographic map in three different display modes, identifying the dipolar field pattern of a neural event.
2. Use the 2D Layout view to simultaneously inspect waveform morphology and spatial distribution across all sensors, and locate the electrode showing the earliest and largest deflection.
3. Select a precise time window around a neural event peak, export it to the Brainstorm database, and capture publication-ready snapshots and contact sheet images of the temporal evolution.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists (or create a new one)
- [ ] Tutorial 15 (Epoching) is complete — epoched trial files exist in the database
- [ ] Tutorial 16 (Averaging) is complete — at least one averaged recording file exists under your subject
- [ ] Dataset is downloaded and accessible: `sample_introduction.zip` (MEG + EEG auditory evoked response data)
- [ ] The Brainstorm database panel shows your subject with at least one file labeled something like `Average: deviant` or similar averaged condition

---

## Exercises

### Exercise 17.1: Sensor Topography in Three Display Modes

**Task:** Open the averaged recording and display it as a sensor topography map. Switch between all three display modes (3D sensor cap, 2D sensor cap, 2D disc) and add contour lines. Document the differences you observe.

**Steps:**
1. In the Brainstorm database panel, locate your averaged recording file (the output from Tutorial 16 — it will be labeled with the condition name, e.g., `Average: deviant`).
2. Right-click on the file and select `MEG > 3D sensor cap` (or `EEG > 3D sensor cap` if using EEG data).
3. A topographic color map figure opens. Note the warm (positive amplitude) and cool (negative amplitude) regions.
4. Click somewhere on any linked time-series figure to position the time cursor at the peak of the main neural response (for the auditory evoked sample data, this is approximately 100 ms post-stimulus).
5. With the topography figure active, right-click on it and select `Contour lines > 5`. Observe the concentric lines that appear around the field extrema.
6. Right-click on the figure again and select `MEG > 2D sensor cap`. Note how the sensor positions change.
7. Right-click again and select `MEG > 2D disc`. Observe the geometric distortion, particularly at temporal and occipital sensor positions.
8. Switch back to `MEG > 3D sensor cap` for your final working view.
9. Press `Ctrl+E` to toggle sensor labels on and off.

**Expected output:**
Three display modes have been viewed. The 3D sensor cap figure shows a spatially structured dipolar color map at 100 ms: one warm-colored region (positive or field-out) at frontal/central sensors and one cool-colored region (negative or field-in) at contralateral sensors, with 5 concentric contour lines encircling each extremum. The 2D disc mode shows temporal sensors compressed toward the outer edge of the disc compared to the 3D cap. When you return to 3D sensor cap and click at a pre-stimulus baseline time point (e.g., -100 ms), the color intensities drop substantially and the pattern loses spatial structure.

**Screenshot checkpoint:** With the 3D sensor cap open and the time cursor at the 100 ms peak (or the peak of your main neural response), press `Ctrl+I` to save the figure. Name the file `lab-17-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Right-click on the averaged file shows no `MEG` or `EEG` submenu | The file may not be correctly recognized as an MEG or EEG recording, or no channel file is associated | Verify in the database that the subject has a channel file (from Tutorial 4); if missing, re-run Tutorial 4 before proceeding |
| The topographic figure opens but shows a uniform gray or blank map | The time cursor may be outside the file's time range, or the amplitude scale is set too narrowly | Check the time cursor position on any linked time-series window; right-click the topography figure and select `Colormap > Reset colormap` to auto-scale |
| Contour lines do not appear after selecting a number | The amplitude at the current time point may be too small relative to the colormap range to generate visible iso-amplitude lines | Move the time cursor to the neural response peak where amplitudes are largest, then re-apply contour lines |
| 2D disc appears identical to 2D sensor cap | The sensor array has low density and the projection makes little visible difference | This is expected for some lower-density arrays; proceed with the 3D sensor cap for all subsequent work |

---

### Exercise 17.2: 2D Layout Inspection and Propagation Identification

**Task:** Open the 2D Layout view of the same averaged recording. Use zoom controls to make individual traces readable. Identify the sensor group showing the earliest and largest deflection at the main neural response peak.

**Steps:**
1. Right-click on the same averaged recording file in the database panel.
2. Select `MEG > 2D Layout` (or `EEG > 2D Layout`).
3. A figure opens with small waveform traces at their sensor positions. At the default zoom, traces may be too small to read.
4. Hold `Ctrl` and scroll the mouse wheel upward to zoom in — this enlarges both time and amplitude axes together. Apply enough zoom so that individual traces are clearly distinguishable.
5. If traces are clipping (deflections hit the top or bottom of their trace boxes), hold `Shift` and scroll the mouse wheel downward to reduce amplitude zoom without changing the time scale.
6. Locate the horizontal gray zero line in each trace. Identify which group of sensors shows the largest upward or downward deflection at approximately 100 ms (for the auditory evoked data).
7. Identify whether adjacent sensors show opposite polarity deflections — one trace going up while its neighbor goes down. This polarity reversal marks the boundary of a dipolar generator.
8. Click at the time point of the largest deflection in the 2D layout. Confirm that the linked topographic map (if still open from Exercise 17.1) updates to show the field distribution at that moment.
9. Note the name or position label of the sensor showing the earliest visible deflection. For the auditory sample data, this should be in the superior temporal or frontocentral region.

**Expected output:**
The 2D layout figure is open and individual traces are readable without substantial overlap. You can identify at least one cluster of sensors where the trace deflects visibly at the neural response peak, and at least one pair of adjacent or nearby sensors showing opposite-polarity deflections. When you click at the peak in the 2D layout, the topographic map (from Exercise 17.1, if still open) jumps to that time and displays a dipolar field pattern centered in the region where the layout deflections are largest.

**Screenshot checkpoint:** Zoom the 2D layout to the level where traces are clearly readable. Take a screenshot with `Ctrl+I` and save it as `lab-17-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| After zooming with `Ctrl+mouse wheel`, all traces become overloaded and fill the entire trace box with no visible waveform shape | Amplitude zoom is too high | Use `Shift+mouse wheel` to reduce amplitude zoom; alternate between `Ctrl` (time+amplitude) and `Shift` (amplitude only) until traces are readable |
| Clicking in the 2D layout does not update the linked topographic map | The two figures may not be linked, or the topographic figure was closed | Open the topographic figure again (right-click on the file > `MEG > 3D sensor cap`); Brainstorm links all open figures automatically by time cursor |
| Traces at temporal sensor positions are completely missing or displaced | Channel locations may not be registered correctly | Verify that the channel file includes 3D sensor positions (Tutorial 4); without 3D positions, the 2D layout cannot place traces correctly |
| The figure opens but shows only a few traces instead of the full sensor array | Some sensors may be marked as bad | Check the bad channel list (Tutorial 11); bad channels are excluded from the layout by default — this is expected behavior |

---

### Exercise 17.3: Time Window Selection, Export, and Contact Sheet

**Task:** Select a precise 60 ms time window centered on the main neural event peak. Export it to the Brainstorm database. Then capture a contact sheet showing the topographic map at 10 consecutive time frames spanning the event.

**Steps:**

**Part A — Time window selection and export:**
1. Open the averaged recording in any time-series view (the 2D layout from Exercise 17.2 works well).
2. For the auditory evoked sample data, the main response peak (N100/M100) is near 100 ms. Your selection window will be **70 ms to 130 ms** — a 60 ms window centered on the peak.
3. Click and drag across the time axis from 70 ms to 130 ms to highlight the region. A colored band covers the selection.
4. If you need more precision, right-click within the selected region and enter exact start and end times in milliseconds using the manual entry option.
5. Right-click on the highlighted selection and choose `Export to database`. A new file appears in the Brainstorm database tree under the same subject and condition. Its filename will reference the time range.
6. Click on the new exported file in the database panel to confirm its properties. Its time range should read approximately 70 ms to 130 ms (60 ms duration).

**Part B — Contact sheet:**
1. Open the full averaged recording's topographic map (right-click on the original averaged file > `MEG > 3D sensor cap`).
2. Set the colormap to a fixed range covering the full amplitude of the event. Right-click on the topographic figure and explore the colormap options to find a consistent scale. [UNVERIFIED: exact menu path for fixing colormap scale — see Tutorial 18 for colormap details]
3. Right-click on the topographic figure and select `Snapshot > Contact sheet and movies`.
4. In the dialog that appears, set the time range to 40 ms – 160 ms (to capture the build-up and decay of the M100/N100 response), and set the time step between frames to **10 ms**. This produces approximately 12 frames.
5. Click OK. A single large image appears containing all frames arranged in a grid. Confirm that the earliest frames show lower-amplitude colors and the peak frame (near 100 ms) shows the highest saturation.

**Expected output:**
Part A: A new file appears in the Brainstorm database under the same subject. Its reported time range is 70–130 ms. If you open this file as a time-series, it shows only the 60 ms segment, not the full epoch.

Part B: A contact sheet image opens (or is saved to disk). It contains approximately 12 topographic map frames arranged in a grid, one per 10 ms step from 40 to 160 ms. The frame at 100 ms shows the strongest color saturation. Earlier and later frames show progressively weaker coloring, consistent with the build-up and decay of the auditory response. All frames share the same colorbar scale.

**Screenshot checkpoint:** Save the contact sheet image using `Ctrl+I` or by right-clicking and selecting save, and name it `lab-17-exercise-3-contact-{your-initials}.png`. Also take a screenshot of the Brainstorm database panel showing the newly exported time-window file and save it as `lab-17-exercise-3-db-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| After clicking Export to database, no new file appears in the database panel | The time selection was not recognized (selection drag may not have registered) | Close the figure and reopen the recording; try again, dragging more slowly and deliberately across the time axis — a colored highlight must be visible before right-clicking |
| The contact sheet frames all appear to have the same color intensity regardless of time | The colormap is auto-scaling independently per frame | Before creating the contact sheet, manually fix the colormap range in the topographic figure; see Tutorial 18 for colormap control — this is a known common error documented in the guide |
| The contact sheet dialog does not appear when selecting `Snapshot > Contact sheet and movies` | The figure window may be too small or there is a display driver issue | Resize the Brainstorm figure to a larger size before attempting the snapshot; if the problem persists, check the Brainstorm wiki for OpenGL troubleshooting |
| The exported database file shows a time range that does not match the selection | Selection boundaries were entered imprecisely | Delete the incorrect file, re-select using manual time entry (right-click > enter exact ms values), and re-export |

---

### Exercise 17.4: Parameter Exploration — Contour Lines and Display Mode

**Task:** Change the number of contour lines from `5` to `15`, then to `0`. Then switch the display from 3D sensor cap to 2D disc. Observe how each change affects the interpretability of the topographic map.

**Instructions:**
1. Open the 3D sensor cap topographic map of your averaged recording (or use the one from Exercise 17.1 if still open).
2. Position the time cursor at the neural event peak (approximately 100 ms for the auditory data).
3. Right-click on the topographic figure and select `Contour lines > 5`. Note the appearance.
4. Right-click again and select `Contour lines > 15`. Note how the map changes.
5. Right-click again and select `Contour lines > 0`. Note the appearance without contour lines.
6. Now right-click and switch to `MEG > 2D disc`. Look at the positions of temporal sensors (T7, T8, F7, F8 for EEG; corresponding MEG sensors over temporal regions) relative to where they appear in the 3D sensor cap view.

**Question to answer:** Why does using too many contour lines (15) make the map harder to interpret, and why does the 2D disc mode introduce a specific risk for temporal lobe epilepsy analysis? Write your answer in 2-3 sentences in the space below.

_Your answer:_
> ___

**Expected observation:** At 5 contour lines, the iso-amplitude boundaries cleanly outline the field maximum and minimum, making it easy to locate the generator. At 15 contour lines, the map becomes cluttered with closely spaced lines that compete visually with the color gradient, making it harder to identify the primary extrema quickly. At 0 contour lines, the gradient is cleaner but the precise location of the maximum requires careful color judgment. In the 2D disc mode, temporal sensors are pushed toward the outer perimeter of the disc, which compresses the apparent spatial distance between them and distorts the apparent location of any activity maximum in the temporal region.

**Explanation hint:** If the relationship between contour line density and interpretability was not clear, re-read the "Step 1: Display 2D/3D Sensor Topography" section in `docs/labs/learning-companion/tutorial-17-explorerecordings-guide.md`, particularly the common mistake note about the 2D disc.

---

### Exercise 17.5: Epilepsy Context — Interictal Spike Topology

**Task:** Imagine you are a neurophysiology researcher reviewing scalp MEG data from a patient with drug-resistant left temporal lobe epilepsy (TLE). An averaged interictal spike file has been created from 200 manually marked spike events. Describe in writing — without performing any new Brainstorm operations — which steps from this tutorial you would apply and in what order to characterize the spatial distribution of the spike, and which specific features you would look for in each view.

Your answer should address:
- Which display mode you would open first and why
- What feature in the topographic map would confirm (or argue against) a focal left temporal generator
- How you would use the 2D Layout to gather additional evidence
- What time window you would select for export and why

**Your answer:**
> ___

**Model answer:** For a suspected left temporal interictal spike, the first step is to open the 3D sensor cap topographic map at the spike peak latency (typically 5–15 ms before the surface negative peak for MEG). A focal left temporal generator would produce a dipolar pattern with the field maximum (field-out) over the left temporal region and the field minimum (field-in) over the right temporal or frontal region, with a clear spatial gradient between them — a pattern consistent with a single equivalent current dipole. A broad, bilateral, or multifocal distribution without a clear dipole pattern would argue against a single focal generator. In the 2D Layout, the evidence would be a large deflection concentrated at left temporal channel positions (e.g., MLT sensors in MEG notation) with polarity reversal to adjacent channels on the other side of the estimated source. For export, a window of approximately 20 ms before to 20 ms after the spike peak (40 ms total) would isolate the spike phase cleanly, avoiding contamination from the following slow wave, which reflects a different physiological mechanism and would distort source estimation if included. All applications described here are for research contexts only.

---

## Reflection Questions

Answer each in 2-5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. The 2D Layout shows every sensor's full time series simultaneously. This gives you more information than a single topographic snapshot at one time point. Why, then, is a topographic map still necessary — what does it show that the 2D Layout does not?

2. In Step 4 of the tutorial, the guide warns against selecting a wide time window that spans multiple distinct signal components before averaging. Explain why this is a problem using the auditory evoked response as a concrete example. What would the averaged topography look like if you averaged from 0 to 500 ms, and what would that image fail to tell you?

3. Magnetic interpolation (Step 2, MEG only) produces a smoother topographic map. Does a smoother map mean a more accurate map? Under what conditions would the smooth interpolated map actually mislead you about the underlying neural activity?

4. You have now produced a topographic map, a 2D layout, an exported time-window file, and a contact sheet. What specific information does each of these outputs contribute that the others do not, and which one would you present first at a multidisciplinary epilepsy surgery conference and why?

---

## Self-Assessment

Rate your confidence (1 = not at all, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why each step is necessary, not just what it does: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch: ___/5
- [ ] I understand how this analysis fits into epilepsy research: ___/5
- [ ] I know what can go wrong and how to detect it: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-17-explorerecordings-guide.md`
- The technical companion: `docs/summaries/tutorial-17-explorerecordings-companion.md`
- Specifically the section: "Why This Matters" and "How This Connects to Epilepsy Research" — these sections explain the purpose of each view in the context of pre-surgical evaluation, which is the foundation for understanding why the steps are performed in this order.

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| 3D sensor cap topographic map (screenshot) | `lab-17-exercise-1-{initials}.png` | The dipolar field distribution of the main neural response at peak latency, with 5 contour lines |
| 2D Layout view (screenshot) | `lab-17-exercise-2-{initials}.png` | Spatial arrangement of all sensor time series showing earliest and largest deflection locations |
| Exported time-window file | Brainstorm database, same subject/condition, labeled with time range 70–130 ms | A 60 ms segment centered on the neural event peak, ready for source estimation in Tutorial 22 |
| Contact sheet image | `lab-17-exercise-3-contact-{initials}.png` | Temporal evolution of the topographic map from 40–160 ms at 10 ms intervals, showing field build-up and decay |
| Database panel screenshot | `lab-17-exercise-3-db-{initials}.png` | Confirmation that the exported file appears correctly in the Brainstorm database tree |

These outputs will be used in **Tutorial 18 — Colormaps** as the topographic figures you created here serve as the starting point for learning to control colormap scaling, which directly affects how the contact sheet and topographic maps from this lab are interpreted and published.

---
_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 17 — ExploreRecordings](https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings)_
