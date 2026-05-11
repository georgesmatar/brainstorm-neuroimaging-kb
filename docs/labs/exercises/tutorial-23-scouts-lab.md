# Lab Notebook: Tutorial 23 — Scouts

> **Estimated time:** 75–105 minutes
> **Difficulty:** Intermediate
> **Dataset required:** SPM Auditory dataset (used across Tutorials 1-28)
> **Download:** Use the dataset from Tutorial 1: `sample_introduction.zip`
> **Medical disclaimer:** Research and education only. Not medical advice. No output of this
> lab constitutes clinical guidance, diagnostic information, or surgical planning input.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Place a seed vertex on a 3D cortical source map, grow it to a specified vertex count using
   both unconstrained and amplitude-threshold-constrained growth, and assign a label and region
   code to the resulting scout.
2. Select and justify an appropriate scout aggregation function (Mean, PCA, Power, or RMS) for
   a given downstream analysis type, and explain why the wrong choice silently corrupts
   connectivity measures.
3. Define four anatomically distinct scouts (A1L, A1R, IFGL, M1L), extract their time series
   under two conditions, and verify that the peak-latency ordering (90 ms → 130 ms → 440 ms)
   is present in the overlay plot.
4. Inspect the sign-flip log output and interpret what a high flip count means for scout
   reliability.
5. Organize manually defined scouts into a named atlas, import the FreeSurfer Desikan-Killiany
   parcellation, and save both so they survive viewer closure.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists with the sample subject loaded
- [ ] Tutorial 22 (Source Estimation) is complete — you must have at least one averaged source
      results file visible in the database panel under your subject
- [ ] Tutorial 2 (Import Anatomy) is complete — FreeSurfer anatomy including annotation files
      must exist in the subject's anatomy folder so atlas import will work
- [ ] Tutorial 3 (Explore Anatomy) is complete — you are comfortable rotating and inflating
      the 3D cortical surface
- [ ] Source files available: averaged standard condition source map and averaged deviant
      condition source map (both produced in Tutorial 22)

---

## Exercises

### Exercise 23.1: Create and Grow Your First Scout

**Task:** Open a source map in the 3D viewer, activate the Scout tab, place a seed vertex on
the cortical surface at a visible activation peak, grow the scout to exactly 20 vertices using
unconstrained growth, rename it, assign a region code, and verify the result.

**Steps:**
1. In the Brainstorm database panel, right-click the averaged standard condition source file
   from Tutorial 22 and choose **Display on cortex**. The 3D viewer opens with a colormap
   overlaid on the cortical surface.
2. In the 3D viewer, click the **Scout** tab. Confirm the side panel switches to the Scout
   panel with an empty (or pre-existing) scout list.
3. Set the cortical surface smoothing to **70%** using the smoothing slider in the 3D viewer
   display options. Sulci should become more distinct.
4. Use the time slider below the 3D viewer to navigate to **90 ms**. The left and right
   superior temporal regions should show bright activation (the auditory N100 peak).
5. In the Scout panel, click the **large cross (+) button** (first toolbar position) to enter
   seed-placement mode.
6. Click on the left superior temporal plane — aim for the bright patch near Heschl's gyrus.
   A small colored marker appears marking the seed vertex.
7. Click **[>>] Grow scout in all directions** repeatedly until the vertex count in the Scout
   panel reads exactly **20 vertices**. If you overshoot, use **[<<] Shrink** to remove
   vertices one step at a time.
8. In the Scout menu (`Scout tab > Scout menu > Rename`), rename this scout **A1L_first_attempt**.
9. In the Scout menu, choose **Set region** and assign the region code for left temporal
   (`TL` or the appropriate HLxxx entry, e.g., `LT` depending on your Brainstorm version
   [UNVERIFIED: exact region code entry field — confirm in Scout menu]).

**Expected output:**
A colored patch of exactly 20 vertices appears on the left superior temporal plane of the 3D
cortical surface. The Scout panel lists one entry labeled `A1L_first_attempt` with a vertex
count of 20, a seed vertex index (any integer from the mesh, displayed in the panel), and the
region code you assigned. Clicking the scout label in the panel centers the 3D view on
Heschl's gyrus region.

**Screenshot checkpoint:** Take a screenshot showing the 3D viewer with the colored scout
patch visible on the cortical surface AND the Scout panel entry with the vertex count of 20.
Save as `lab-23-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Clicking the cortical surface rotates the view instead of placing a seed | The Scout tab is not active, or seed-placement mode was not engaged | Click the Scout tab first, then click the large cross (+) button in the Scout panel toolbar before clicking the surface |
| Scout panel shows 0 or 1 vertex after clicking grow multiple times | The scout is positioned on the edge of a mesh island or a very small gyrus with few neighboring vertices | Move the seed: delete the scout, re-enter placement mode, click a different location on the superior temporal plane |
| The colored patch is not visible on the 3D surface even though the panel shows 20 vertices | Display smoothing or the color assigned to the scout matches the background colormap | Change the scout color via Scout menu, or reduce the source amplitude colormap range so scout color is distinct |
| Rename option is grayed out in Scout menu | No scout is selected in the Scout panel list | Click the scout label in the panel to select it (highlighted row), then retry Rename |
| Region code field shows only "U" (unknown) after setting | FreeSurfer parcellation is not loaded; region codes may not resolve without an atlas | Accept "U" for now; region codes will populate correctly after importing the FreeSurfer atlas in Exercise 23.4 |

---

### Exercise 23.2: Parameter Exploration — Scout Aggregation Function

**Task:** Display the time series of your `A1L_first_attempt` scout using each of three
aggregation functions — **Mean**, **PCA**, and **Power** — at the same scout, and document
the differences in waveform shape, amplitude, and sign.

**Instructions:**
1. With the 3D viewer open and `A1L_first_attempt` selected in the Scout panel:
2. Right-click the scout and choose **Set function > Mean**. Click the **Display scouts time
   series** button in the Scout panel toolbar. A waveform plot appears. Note the peak amplitude
   (in source units or Z-score) at approximately 90 ms and whether the peak is positive or
   negative.
3. Close the time series window. Right-click the scout, choose **Set function > PCA**.
   Re-display the time series. Note the same features.
4. Close the time series window. Right-click the scout, choose **Set function > Power**.
   Re-display the time series. Note the polarity and the shape of the waveform around 90 ms.
5. Reset the function to **Mean** (or **PCA**) when done — do not leave it on Power if you
   plan to use phase-based connectivity measures later.

**Question to answer (write 2-3 sentences):** Why does the Power function produce a waveform
with no negative values and a doubled peak frequency compared to Mean or PCA, and why is this
property disqualifying for phase-sensitive connectivity measures such as PLV?

_Your answer:_
> ___

**Expected observation:**
- Mean: signed waveform with a peak around 90 ms; may show slight amplitude reduction compared
  to PCA if some vertices have antiparallel orientations (partially cancelled by sign flip).
- PCA: signed waveform with a peak around 90 ms; peak amplitude is typically equal to or
  slightly higher than Mean because PCA captures the single dominant variance direction
  without residual cancellation from minor orientation mismatches.
- Power: always non-negative (squared signal); the 90 ms auditory peak appears as a sharp
  positive transient with no negative baseline excursions. The waveform shape is entirely
  different from Mean and PCA. Phase information is destroyed.

**Explanation hint:** If the Power waveform surprised you, re-read the "Scout function"
section in `docs/labs/learning-companion/tutorial-23-scouts-guide.md` and the mathematical
definition in `docs/processed/tutorial-scouts-concepts.json` (key: `mathematical_concepts`).

---

### Exercise 23.3: Define All Four Anatomical Scouts and Verify the Temporal Sequence

**Task:** Create the complete set of four named scouts (A1L, A1R, IFGL, M1L) using the
amplitude-threshold-constrained growth mode and specified time points. Then display all four
time series simultaneously with Overlay: Scouts enabled and verify that the peak latencies
follow the expected sequence.

**Steps:**

**Preparation — delete or rename your existing trial scout:**
- If `A1L_first_attempt` exists, rename it to `A1L` via `Scout menu > Rename`. You will use
  it as A1L if it is positioned correctly on Heschl's gyrus. Alternatively, delete it and
  re-create it following the constrained growth procedure below.

**Scout A1L (Left Primary Auditory Cortex):**
1. Navigate the source map to **90 ms** in the standard condition.
2. Place a new seed on the left superior temporal plane (Heschl's gyrus — the small transverse
   gyrus visible on the superior or inflated view of the temporal lobe).
3. Before growing, look for a "Constrained growth" or "Amplitude threshold" option in the
   Scout panel and set the threshold to **50%** of the current time-point maximum.
   [UNVERIFIED: exact UI control name for amplitude threshold growth — confirm in Scout panel]
4. Grow to **20 vertices**. Label it `A1L`. Set function to **Mean**.

**Scout A1R (Right Primary Auditory Cortex):**
1. Navigate to **90 ms** in the deviant condition source file (load it if not already open).
2. Locate the symmetric activation on the right superior temporal plane.
3. Place a seed with amplitude threshold **50%**, grow to **20 vertices**, label it `A1R`.
   Set function to **Mean**.

**Scout IFGL (Left Inferior Frontal Gyrus):**
1. Navigate to **130 ms** in the deviant condition source map.
2. Locate activation in the left inferior frontal region (pars opercularis, Brodmann area 44 —
   posterior inferior frontal gyrus, just anterior to the precentral gyrus).
3. Place a seed with amplitude threshold **30%**, grow to **20 vertices**, label it `IFGL`.
   Set function to **Mean**.

**Scout M1L (Left Primary Motor Cortex):**
1. Navigate to **440 ms** in the deviant condition source map.
2. Locate activation on the left precentral gyrus (the ridge anterior to the central sulcus;
   the hand area appears as an omega or epsilon fold in the superior view).
3. Place a seed with amplitude threshold **25%**, grow to **20 vertices**, label it `M1L`.
   Set function to **Mean**.

**Verify the temporal sequence:**
1. Select all four scouts in the Scout panel (Ctrl+click or Shift+click each label).
2. Click **Display scouts time series** with **Overlay: Scouts** mode selected.
3. Enable **Uniform amplitude scale**.
4. Confirm that in the deviant condition overlay, A1R and A1L peaks appear at approximately
   90 ms, IFGL peaks at approximately 130 ms, and M1L peaks at approximately 440 ms.

**Expected output:**
Four named scouts appear in the Scout panel: A1L, A1R, IFGL, M1L — each as a distinct
colored patch on the 3D surface. The time series overlay window shows four waveforms with
visible peak-latency ordering: bilateral auditory responses first (~90 ms), frontal response
second (~130 ms), motor response last (~440 ms). The M1L waveform in the standard condition
should be visually flat or near-zero at 440 ms compared to the deviant condition.

**Screenshot checkpoint:** Take a screenshot of the four-waveform overlay display showing all
four scout time series with their peak latencies. Save as
`lab-23-exercise-3-timeseries-{your-initials}.png`. Also take a screenshot of the 3D
cortical surface showing all four colored scout patches simultaneously and save as
`lab-23-exercise-3-surface-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| IFGL scout grows to 20 vertices but the patch ends up on the precentral gyrus (motor area) instead of the frontal area | The activation at 130 ms in the standard condition is low, so the seed was placed on a noise peak in premotor cortex | Switch to the deviant condition at 130 ms and re-place the IFGL seed — IFGL activation is much stronger in the deviant condition |
| M1L shows no visible peak at 440 ms even in the deviant condition | The 25% amplitude threshold during growth was applied at a time point with low overall activation, producing a scout in the wrong location | Re-place the M1L seed: navigate to 440 ms deviant, find the largest left precentral patch, and place the seed directly there before growing |
| All four time series look nearly identical or indistinguishable | Overlay mode is set to Overlay: Files instead of Overlay: Scouts, so you are seeing the same scout across two conditions rather than four scouts in one condition | Switch the overlay mode using the overlay dropdown in the time series toolbar |
| Peak at 90 ms is missing in A1L but present in A1R | Seed may have landed on the right hemisphere instead of left, or on the planum temporale rather than Heschl's gyrus | Use the inflated surface view to confirm the seed is on the gyral crown of Heschl's gyrus; check hemisphere label in the Scout panel region code |
| Time series window shows dozens of lines rather than 4 | Scout function was set to All | Right-click each scout, set function back to Mean or PCA, then re-display |

---

### Exercise 23.4: Atlas Management, Sign-Flip Inspection, and FreeSurfer Import

**Task:** Move your four scouts into a named atlas, inspect the sign-flip log for each scout,
import the FreeSurfer Desikan-Killiany parcellation, and save all changes so they persist
after viewer closure.

**Steps:**

**Part A — Create a named atlas:**
1. In the Scout panel, open the **Atlas menu** and choose **New atlas > Empty atlas**.
2. Name it `AuditoryMotorNetwork`. Do not use the reserved names `User scouts`, `Structures`,
   or `Source model`.
3. Move all four scouts (A1L, A1R, IFGL, M1L) into this atlas using the Scout menu options.
   [UNVERIFIED: exact menu item name for moving a scout between atlases — may be drag-and-drop
   or a "Move to atlas" menu entry; confirm in Scout panel]

**Part B — Inspect sign-flip counts:**
1. Select A1L in the Scout panel.
2. Click **Display scouts time series**. Immediately switch focus to the **Brainstorm console
   window** (the MATLAB command window or Brainstorm output log).
3. Look for a log message referencing sign-flipped sources. It will resemble:
   `BST> Flipping the sign of X sources out of 20`.
4. Record the flip count for A1L in the table below. Repeat for IFGL and M1L.

| Scout | Flip count (out of 20) | Interpretation |
|---|---|---|
| A1L | ___ | |
| IFGL | ___ | |
| M1L | ___ | |

A flip count of 0-4 (0-20%) suggests the scout sits on a single gyral surface with consistent
orientation. A count of 6 or more (30%+) indicates the scout spans opposing sulcal walls and
the Mean aggregation assumption is weakened — consider switching to PCA.

**Part C — Import FreeSurfer Desikan-Killiany atlas:**
1. In the Scout panel, open the **Atlas menu** and choose **From subject anatomy**.
2. Brainstorm reads FreeSurfer annotation files from the subject's anatomy folder and imports
   the Desikan-Killiany (34 parcels per hemisphere, 68 total) and Destrieux (74 parcels per
   hemisphere, 148 total) parcellations.
3. From the Atlas dropdown in the Scout panel, select **Desikan-Killiany**.
4. Locate the `transversetemporal` parcel. Confirm it overlaps with your manually placed A1L
   and A1R scouts on Heschl's gyrus on both hemispheres.

**Part D — Save all changes:**
1. From the Atlas menu, choose **Save modifications**.
   This is mandatory — Brainstorm does not autosave scout or atlas edits.
2. Close the 3D viewer.
3. Reopen the source file in the 3D viewer (right-click source file > Display on cortex).
4. Switch to the Scout tab and confirm that `AuditoryMotorNetwork` atlas with all four scouts
   is present, and that the Desikan-Killiany atlas is available in the Atlas dropdown.

**Expected output:**
After reopening: the Atlas dropdown shows at least two entries — `AuditoryMotorNetwork` and
`Desikan-Killiany`. Selecting `Desikan-Killiany` displays approximately 68 distinct colored
parcels covering the entire cortical surface. Selecting `AuditoryMotorNetwork` displays
exactly 4 colored patches at the locations you defined. The Brainstorm console showed sign-flip
log messages with flip counts appropriate to each scout's anatomical location.

**Screenshot checkpoint:** Take a screenshot of the Scout panel with the Atlas dropdown open
showing both atlas names. Save as `lab-23-exercise-4-atlas-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| "From subject anatomy" is grayed out or produces no atlases | FreeSurfer annotation files (.annot) are not present in the subject anatomy folder | Confirm Tutorial 2 was completed with FreeSurfer output; the `surf/` folder should contain `lh.aparc.annot` and `rh.aparc.annot` [UNVERIFIED: exact filenames — confirm with FreeSurfer documentation] |
| After reopening the viewer, the AuditoryMotorNetwork atlas is gone | Save modifications was not clicked before closing, or was clicked but a different atlas was active | Repeat all scout definitions and save again; develop the habit of saving before any viewer closure |
| Sign-flip log message does not appear in the console | MATLAB output is suppressed or Brainstorm is running in a mode that omits verbose logging | Check the Brainstorm preferences for output verbosity; alternatively, examine the scout's vertex normals by exporting the scout to MATLAB via `Scout menu > Export to Matlab` and computing the dot products manually |
| Desikan-Killiany shows only one hemisphere of parcels | Only one annotation file was found or imported | Return to Tutorial 2 and re-import anatomy ensuring both lh and rh FreeSurfer outputs are present |

---

### Exercise 23.5: Epilepsy Context

**Task:** You are analyzing resting-state MEG data from a patient with drug-resistant left
temporal lobe epilepsy caused by a suspected focal cortical dysplasia (FCD) in the left
inferior temporal sulcus (ITS). You plan to use scout-based connectivity to characterize the
seizure onset network. Answer the following:

**(a)** Your colleague proposes placing a single 20-vertex scout centered on the suspected FCD
location in the ITS and using the Mean aggregation function. What specific problem — rooted in
the anatomy of a sulcal-fundus lesion — makes this proposal risky, and what two modifications
would you recommend?

**(b)** For computing phase-based connectivity (PLV) between the FCD scout and the ipsilateral
hippocampus scout, which aggregation function is permissible and which is not? Justify your
choice in one sentence.

**(c)** Your group study compares 15 patients to 15 controls. Your manually defined FCD scout
exists only for patients (controls have no lesion). What alternative parcellation strategy
allows you to define a corresponding "left inferior temporal" node for all 30 subjects in a
reproducible way?

**Your answers:**
> (a): ___
>
> (b): ___
>
> (c): ___

**Model answers:**
(a) A sulcal-fundus lesion at the ITS sits at the bottom of a sulcus where the cortical
surface folds toward itself. A 20-vertex scout centered there will necessarily include vertices
on both opposing sulcal walls whose normals are antiparallel. The Mean function with sign flip
will correct for this partially, but if the flip fraction exceeds approximately 30%, the
single-dominant-orientation assumption breaks down and the aggregated amplitude is unreliable.
Recommended modifications: (1) switch to PCA, which is more robust to multimodal orientation
distributions within the scout; and (2) inspect the flip count — if it exceeds 6 of 20
vertices, split the scout into two sub-scouts, one per sulcal wall, and analyze them
separately.

(b) Mean (after sign flip) or PCA are permissible for PLV because they preserve the sign and
phase of the signal. Power and RMS are not permissible because they square the signal,
destroying phase information, making PLV mathematically undefined on those outputs.

(c) Import the FreeSurfer Desikan-Killiany atlas for all subjects and use the
`inferiortemporal` parcel as the left inferior temporal node. This parcellation exists for
every subject regardless of lesion status, is defined by FreeSurfer from individual anatomy,
and provides a reproducible, operator-independent node definition suitable for group-level
connectivity comparisons.

---

## Reflection Questions

Answer each in 2-5 sentences. These are for your own understanding — there are no wrong
answers, only incomplete ones.

1. **Conceptual:** You defined A1L and IFGL scouts using amplitude-threshold-constrained
   growth with thresholds of 50% and 30% respectively. Explain why using the same threshold
   for both scouts would be problematic, and what principle should guide your choice of
   threshold for a given region. Would you prefer a uniform threshold or a uniform vertex
   count for a group study — and why?

2. **Sign flip:** A colleague argues that sign flip is unnecessary because "MEG source
   estimates are already normalized." Construct a concrete counter-argument that explains why
   sign flip is necessary even after Z-score normalization (dSPM), referencing the geometric
   property that creates the problem.

3. **Limitations:** You have four scouts covering A1L, A1R, IFGL, and M1L. You observe that
   the IFGL scout time series in the deviant condition has a larger Z-score peak than the A1L
   scout, and you conclude that the frontal region responds more strongly than auditory cortex.
   What is wrong with this conclusion, and what confound — specific to dSPM normalization —
   could explain the amplitude difference without any biological difference in neural activity?

4. **Forward thinking:** The Tutorial 24 (Time-Frequency Analysis) input is a scout time
   series. You now have four scouts each producing one time series. What specific property of
   the PCA scout function makes it more suitable than Mean as input to a wavelet-based
   time-frequency decomposition in a region that spans a sulcus, and what would go wrong if
   you used the Power function as input instead?

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what a scout is and why it is necessary after source estimation, without
      looking at any notes: ___/5
- [ ] I understand why the scout aggregation function choice matters for different downstream
      analyses (connectivity type, statistical test): ___/5
- [ ] I could place, grow, label, and save a scout on any cortical region given a source map,
      from scratch on a new dataset: ___/5
- [ ] I understand sign flip geometrically — I can predict which scout locations will have
      high flip counts before placing a scout: ___/5
- [ ] I understand the difference between a manually defined scout and an atlas-based parcel,
      and when each is appropriate: ___/5
- [ ] I understand how this analysis fits into an epilepsy network characterization workflow:
      ___/5
- [ ] I know what can go wrong (wrong location, wrong function, unsaved atlases, sign
      cancellation) and how to detect each failure: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-23-scouts-guide.md`
  - Specifically the section: **Step 3 (Scout aggregation function)** for function choice,
    **Step 6 (Sign flip)** for orientation geometry, **Step 7 (Atlas management)** for
    saving and importing atlases.
- The Brainstorm tutorial page: https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| `A1L` scout (20 vertices, left Heschl's gyrus) | Cortical surface .mat file, `AuditoryMotorNetwork` atlas | Left primary auditory cortex node at 90 ms latency |
| `A1R` scout (20 vertices, right Heschl's gyrus) | Cortical surface .mat file, `AuditoryMotorNetwork` atlas | Right primary auditory cortex node at 90 ms latency |
| `IFGL` scout (20 vertices, left IFG) | Cortical surface .mat file, `AuditoryMotorNetwork` atlas | Left inferior frontal gyrus node at 130 ms latency, site of MMN |
| `M1L` scout (20 vertices, left precentral) | Cortical surface .mat file, `AuditoryMotorNetwork` atlas | Left primary motor cortex node at 440 ms latency |
| `AuditoryMotorNetwork` atlas | Embedded in subject cortical surface .mat file | Named container for the four manually defined network nodes |
| Desikan-Killiany atlas | Embedded in subject cortical surface .mat file | Standard 68-parcel FreeSurfer parcellation for group-level analysis |
| Sign-flip log entries | Brainstorm console at time of time series display | Diagnostic record of orientation consistency for each scout |
| `lab-23-exercise-1-{initials}.png` | Your local screenshots folder | Scout placement verification: 20-vertex patch on Heschl's gyrus |
| `lab-23-exercise-3-timeseries-{initials}.png` | Your local screenshots folder | Four-scout time series overlay confirming peak-latency ordering |
| `lab-23-exercise-3-surface-{initials}.png` | Your local screenshots folder | Four colored scout patches on 3D cortical surface simultaneously |
| `lab-23-exercise-4-atlas-{initials}.png` | Your local screenshots folder | Atlas dropdown showing both custom and FreeSurfer atlases |

These outputs will be used in **Tutorial 24 — Time-Frequency Analysis** as the input signals
for spectral power and phase connectivity computations. The four scout time series (A1L, A1R,
IFGL, M1L) become the regional signals on which wavelet decomposition and band-specific
connectivity measures will be computed.

---

_Research and education only. Not medical advice. No output of scout-based source imaging
analysis constitutes clinical guidance or can replace comprehensive presurgical evaluation by
a qualified epilepsy team._
_Source: [Brainstorm Tutorial 23: Scouts](https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts)_
