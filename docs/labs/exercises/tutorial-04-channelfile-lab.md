# Lab Notebook: Tutorial 4 — Channel File / MEG-MRI Coregistration

> **Estimated time:** 75–100 minutes
> **Difficulty:** Beginner
> **Dataset required:** sample_introduction
> **Download:** Use the dataset from Tutorial 1: `sample_introduction.zip`
> **Medical disclaimer:** Research and education only. No output from this lab constitutes medical advice. Epilepsy surgical planning and all clinical decisions require qualified epileptologists, neurosurgeons, and neuroimaging specialists.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Link all three CTF raw MEG files to your Brainstorm database using "Review raw file" and confirm that three recording folders appear, each containing a channel file.
2. Assess MEG-MRI coregistration quality by inspecting the 3D relationship between the CTF helmet (yellow) and the MRI head surface (grey) from four distinct viewing angles, and by reading the head-point distance color map.
3. Identify and correct channel type errors using the Edit Channel File interface, and explain why misclassified channels corrupt downstream analysis.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on the Brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists: your subject folder is visible in the Protocol Explorer
- [ ] Tutorial 2 is complete: subject MRI is imported and fiducials (Nasion, LPA, RPA) are marked
- [ ] Tutorial 3 is complete: MRI display verified
- [ ] Dataset is downloaded and accessible — confirm all three folders exist on disk:
  - `sample_introduction/data/S01_AEF_20131218_01_600Hz.ds`
  - `sample_introduction/data/S01_AEF_20131218_02_600Hz.ds`
  - `sample_introduction/data/S01_Noise_20131218_02_600Hz.ds`
- [ ] Each `.ds` item above is a **folder**, not a single file — do not attempt to import individual files inside it

---

## Exercises

### Exercise 4.1: Link All Three Raw Files and Verify Database Entries

**Task:** Use the "Review raw file" workflow to link each of the three CTF `.ds` datasets to
your Brainstorm database. For each file you must accept head shape refinement (ICP) when
prompted. At the end, verify that exactly three recording folders have been created.

**Steps:**
1. In the Protocol Explorer, right-click your subject folder and select **Review raw file**.
2. In the file browser, navigate to `sample_introduction/data/` and select
   `S01_AEF_20131218_01_600Hz.ds`. Click **Open**.
3. In the format dialog, choose **MEG/EEG: CTF (*.ds...)** and click **OK**.
4. When the dialog asks **Refine registration using head points?**, click **Yes**.
5. In the subsequent dialog, set **Percentage of head points to ignore** to `0`. Click **OK**.
6. Wait for Brainstorm to complete the fiducial alignment and ICP fitting. A 3D figure
   showing the head surface and MEG helmet will appear briefly.
7. Repeat steps 1–6 for `S01_AEF_20131218_02_600Hz.ds`.
8. Repeat steps 1–6 for `S01_Noise_20131218_02_600Hz.ds`.
9. In the Protocol Explorer, expand your subject folder and count the recording folders.

**Expected output:**
Exactly three recording folders appear under your subject in the Protocol Explorer, named
(or containing) `S01_AEF_20131218_01_600Hz`, `S01_AEF_20131218_02_600Hz`, and
`S01_Noise_20131218_02_600Hz`. Each folder contains two items: a channel file (named
`channel_*.mat` or displayed as "Channel file") and a link to the raw `.ds` file
(displayed with a small arrow icon). The total count of items visible under the subject
folder is at minimum six (three channel files + three raw links). No error dialog appears
after any of the three imports.

**Screenshot checkpoint:** Expand all three recording folders in the Protocol Explorer so
all six sub-items are visible. Take a screenshot and save it as
`lab-04-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Format dialog does not show CTF as an option, or import fails immediately | You selected a file inside the `.ds` folder (e.g., `.meg4` or `.res4`) rather than the `.ds` folder itself | Cancel and re-run "Review raw file"; in the file browser, select the entire `.ds` folder, not any file inside it |
| No dialog about head points appears; registration completes without ICP | You clicked "No" on the head shape refinement prompt for this run | Right-click the channel file that was created, select **MRI Registration > Refine using head points**, set percentage to `0`, and click OK to run ICP now |
| Only one or two recording folders appear after all three imports | One import silently failed (e.g., dataset folder was corrupt or incomplete) | Check that the missing `.ds` folder has a non-zero size on disk, then re-run "Review raw file" for that dataset only |
| Brainstorm shows a warning about fiducial mismatch or very large initial error | Fiducials (Nasion, LPA, RPA) were placed incorrectly on the MRI in Tutorial 2 | Return to Tutorial 2, open the MRI viewer, correct the fiducial positions, save, then delete the channel files and re-link all three `.ds` files |

---

### Exercise 4.2: Coregistration Quality Assessment

**Task:** Perform a complete visual quality check of the MEG-MRI coregistration for Run 1
(`S01_AEF_20131218_01_600Hz`). You will inspect the 3D sensor-head relationship from four
angles and then examine the head-point distance color map to confirm ICP converged correctly.

**Steps:**
1. In the Protocol Explorer, right-click the **channel file** inside the
   `S01_AEF_20131218_01_600Hz` recording folder.
2. Select **Display > CTF Helmet**. A 3D figure opens showing the yellow CTF helmet and the
   grey head surface.
3. Rotate the figure and examine the sensor-head relationship from each of four orientations:
   - **Anterior (front):** is the helmet symmetrically placed over the face?
   - **Left lateral:** does the left side of the helmet enclose the left scalp surface?
   - **Right lateral:** same check on the right side.
   - **Superior (top-down):** does the top of the helmet sit above the vertex?
4. For each orientation, confirm that the grey head surface does not protrude through
   the yellow helmet surface anywhere.
5. Right-click inside the 3D figure and select **Channels > Color head points by distance**.
   Digitized head points now appear as colored dots on the scalp surface.
6. Record, in the space below, what colors you observe and where any non-green or non-blue
   points appear.

**Question to answer:** A colleague tells you the 3D figure looks fine from the front but
they only checked from that one angle. Explain in 2–3 sentences why a single-angle check is
insufficient and which anatomical region is most likely to show a coregistration failure
that is invisible from the front.

_Your answer:_
> ___

**Expected output:**
From all four angles the grey head surface is completely enclosed within the yellow CTF helmet
with a visible air gap at all locations — the helmet does not intersect the scalp surface
anywhere. After applying the distance color map, the majority of digitized head points appear
green (close fit, within approximately 1–2 mm) or blue (very close). A small number of
isolated yellow points on the nose or ears may appear and are acceptable. No large red cluster
covering an entire scalp region (frontal, temporal, occipital) should be present for a
successful registration.

**Screenshot checkpoint:** With the distance color map active, take a screenshot of the left
lateral view (or whichever view shows the most head points clearly) and save it as
`lab-04-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Grey head surface visibly pokes through the yellow helmet in the inferior temporal region | LPA or RPA fiducial was placed imprecisely on the MRI (this is the most common fiducial error site) | Return to Tutorial 2, correct the pre-auricular fiducials, save, then right-click the channel file and select **MRI Registration > Refine using head points** with 0% to re-run alignment |
| Large cluster of red head points concentrated over the forehead and nose | MRI was defaced (facial features removed), but all head points including face points were included in ICP | Right-click the channel file, select **MRI Registration > Refine using head points**, and set **Percentage of head points to ignore** to 20–40% to exclude facial points from the fit |
| The 3D figure opens but no head surface (grey mesh) is visible | The MRI head surface was not computed in Tutorial 2, or the anatomy folder is missing | Return to Tutorial 2 and verify that "Generate head model" was completed; re-import anatomy if necessary |
| Head points appear but are all clustered in one spot rather than distributed across the scalp | The Polhemus digitization session captured very few points or the .ds file is incomplete | Use manual registration (**MRI Registration > Edit**) instead of ICP; note reduced accuracy |

---

### Exercise 4.3: Edit and Verify Channel Types

**Task:** Open the channel file editor for Run 1 and inspect channel type assignments for
all 340 channels. Identify one channel whose type you would change if it were misclassified
(using the provided scenario), make the change, save, and verify it persisted.

**Steps:**
1. Right-click the **channel file** inside `S01_AEF_20131218_01_600Hz` and select
   **Edit channel file**.
2. A table opens with one row per channel. Scroll through the **Type** column and locate
   channels of each of the following types: MEG, MEGRef, EOG, ECG, Stim.
3. Note the total count of MEG-type channels displayed in the table. Write this number below.
4. **Scenario for steps 5–7:** Suppose you discover that the channel named `EEG057` is
   currently typed as `EEG` but it is actually an EOG (eye movement monitoring) electrode
   placed near the eye. Simulate fixing this error:
5. Find `EEG057` in the table (scroll or use the search if available). Click its **Type**
   cell and change the value from `EEG` to `EOG`.
6. Click **Save** (or the equivalent close-and-save button in the editor).
7. To verify the change persisted: right-click the channel file again and select
   **File > View file contents**. In the MATLAB structure browser, locate the `Channel`
   array entry for `EEG057` and confirm that its `Type` field now reads `EOG`.

_Number of MEG-type channels found in step 3:_ ___

**Question to answer:** The tutorial warns explicitly against editing the **Loc** and
**Orient** columns for MEG sensor channels. Explain in 2–3 sentences what physical
quantities those columns represent and what would break if you changed one of those values.

_Your answer:_
> ___

**Expected output:**
The Edit Channel File table contains 340 rows (one per channel). The MEG type count is
exactly 275 (the CTF 275 system). After saving, viewing file contents shows that the
`Channel` struct entry for `EEG057` has `Type = 'EOG'`, not `'EEG'`. No error is thrown
when saving the file. If you reopen the editor, `EEG057` still shows type `EOG`.

**Screenshot checkpoint:** With the Edit Channel File table open and `EEG057` visible and
showing type `EOG`, take a screenshot and save it as
`lab-04-exercise-3-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The Type dropdown for a channel does not offer `EOG` as an option | You are not in an editable cell — you may have single-clicked rather than double-clicked | Double-click the Type cell to activate the dropdown editor |
| After saving and reopening, the channel type has reverted to the original value | The save did not complete correctly, or you closed the window without confirming save | Re-open the editor and make the change again; look for a "Save" or "Apply" button rather than the window X button |
| "View file contents" shows the channel structure but `EEG057` is not findable | The channel list in file contents is not sorted by name — it uses numeric index order | Scroll through the entire `Channel` array, or use MATLAB's "Find" if Export to Matlab is available; alternatively, reopen the editor and search by channel name |
| The total MEG channel count is not 275 | One or more MEG channels may already be marked as `Delete` from a previous session, or the channel file was partially edited | Scroll the Type column carefully; channels typed as `Delete` are still present in the table but are excluded from analysis |

---

### Exercise 4.4: Inter-Run Head Displacement Assessment

**Task:** Display the sensor arrays from Run 1 and Run 2 simultaneously and assess whether
the subject's head position was consistent between the two auditory recording runs.

**Steps:**
1. In the Protocol Explorer, hold `Ctrl` and click the **channel file** inside
   `S01_AEF_20131218_01_600Hz` to select it.
2. While still holding `Ctrl`, click the **channel file** inside
   `S01_AEF_20131218_02_600Hz` to add it to the selection. Both channel files should
   now be highlighted.
3. Right-click the selection (while both are highlighted) and choose **Display > MEG**.
4. A single 3D figure opens showing both sensor arrays overlaid. Rotate the figure and
   compare the two arrays.
5. Assess visually: do the two sensor arrays appear to perfectly overlap, or is there a
   visible offset between them?
6. Based on what you see, choose the appropriate analysis strategy from the table in
   Step 7 of the tutorial guide and write your choice and reasoning below.

**Question to answer:** You observe that the two sensor arrays in the 3D view appear nearly
perfectly overlapping — you cannot see two separate helmet outlines. Which strategy (Method 1,
2, or 3) would you choose for the tutorial dataset and why? What displacement magnitude is
the threshold between Method 2 and Method 3?

_Your answer:_
> ___

**Expected output:**
The 3D figure shows two overlapping MEG sensor arrays. For the tutorial dataset, the two
arrays should appear nearly coincident — no clearly separate pair of helmet outlines is
visible when the figure is rotated. This indicates that head displacement between runs was
small (less than approximately 1 cm), making Method 2 (use Run 1's channel file for both
runs) an acceptable choice for a tutorial workflow. If two clearly separated outlines are
visible, displacement is large and Method 1 (analyze runs separately) is required.

**Screenshot checkpoint:** With both sensor arrays visible in the 3D figure, take a
screenshot from the superior (top-down) angle and save it as
`lab-04-exercise-4-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Right-clicking after multi-selecting does not show a "Display" option | The two channel files were not both selected when you right-clicked — one may have deselected | Hold `Ctrl` while clicking both items before right-clicking; the right-click must land on one of the highlighted items |
| Only one sensor array is visible in the 3D figure instead of two | Only one channel file was selected before right-clicking | Close the figure, return to the Protocol Explorer, and carefully repeat the multi-select with `Ctrl`-click on both channel files |
| The two sensor arrays appear clearly separated by several centimeters | Large inter-run head displacement — subject moved significantly between runs | Use Method 1 (analyze runs separately); do not use a single shared channel file across both runs |

---

### Exercise 4.5: Epilepsy Context — SEEG Channel File Configuration

**Task:** Read the following scenario and write a response explaining how the skills from
this tutorial apply to a real SEEG epilepsy dataset.

**Scenario:** You are preparing to analyze a dataset from a patient with drug-resistant
temporal lobe epilepsy who underwent SEEG recording with 12 depth electrodes (for example
electrodes named A through L). Each electrode has 10–15 contacts. The raw SEEG data has
been imported into Brainstorm. You open the Edit Channel File interface and see that all
contacts from all 12 electrodes are typed as `EEG`, and none of them have been assigned
to a **Group**.

**Questions to answer:**
1. Why does it matter which **Group** each SEEG contact is assigned to? What specific
   downstream analysis operation depends on correct group assignments?
2. What would happen if contacts from electrode A and electrode B were placed in the same
   group by mistake?
3. This tutorial showed that MEG sensor Loc and Orient columns should never be edited.
   Is there an equivalent field in a SEEG channel file that should not be edited after it
   has been verified? What does it represent?

_Your answer:_
> ___

**Model answer:** Groups in SEEG channel files define which contacts belong to the same
physical electrode shaft. Bipolar re-referencing — the standard way to minimize common-mode
noise in SEEG — subtracts adjacent contacts within the same electrode. If contacts from
electrode A and electrode B share a group, Brainstorm will compute bipolar pairs that mix
signals from two anatomically distant electrode shafts, producing signals with no physical
meaning (they do not represent a gradient along any real neural structure). The equivalent
protected field in a SEEG channel file is the **Loc** (3D contact position in MRI space),
which stores the MRI-registered coordinate of each contact. These coordinates come from
post-implantation CT-MRI co-registration and localization; editing them manually destroys
the anatomical reference that links a contact's recorded signal to a specific brain region.

---

## Reflection Questions

Answer each in 2–5 sentences. These questions require genuine understanding — they cannot
be answered by quoting the tutorial directly.

1. **Fiducial vs. ICP registration:** Both fiducial-based alignment and ICP head shape
   fitting are rigid body transformations (rotation + translation only). If that is true,
   why does ICP produce a substantially better result than fiducials alone, given that both
   methods are using the same mathematical operation? What does ICP have that fiducials do not?

2. **Silent propagation of coregistration error:** The tutorial states that a 1 cm
   coregistration error can shift an estimated epileptic source by an entire cortical gyrus.
   Brainstorm does not display a warning if the coregistration is poor. What is your
   responsibility as the analyst at this stage of the pipeline, and what specific action
   provides the primary protection against an undetected error propagating to source analysis?

3. **Review raw vs. Import:** "Review raw file" links to the original `.ds` folder without
   copying signal data, while "Import MEG/EEG" copies data into the database. At this stage
   (Tutorial 4) you used Review raw. Under what circumstances would Review raw become
   insufficient and you would need to use Import instead? What type of operation requires
   the data to be inside the database?

4. **Preparing for Tutorial 5:** You have now created channel files for three recordings.
   Tutorial 5 is titled "Review Raw" and covers visual inspection of the continuous MEG
   signal. What information from the channel file — specifically which field or content —
   will Tutorial 5 depend on most directly when displaying and labeling channels in the
   raw signal viewer?

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what a channel file is and why every downstream step depends on it: ___/5
- [ ] I understand why fiducial-only registration is insufficient and what ICP adds: ___/5
- [ ] I can perform and interpret the 4-angle visual coregistration quality check: ___/5
- [ ] I can read the head-point distance color map and identify a failed registration: ___/5
- [ ] I understand why channel type errors are silent and consequential: ___/5
- [ ] I could reproduce the full workflow (link, ICP, verify, edit types) on a new dataset: ___/5
- [ ] I understand how this tutorial connects to SEEG analysis in epilepsy research: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-04-channelfile-guide.md`
  - Specifically the sections: **Step 3 (Fiducial Registration)** and **Step 4 (ICP)**
    for coregistration concepts; **Step 8 (Edit Channel File)** for channel type logic
- The Brainstorm tutorial page:
  [https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile](https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile)

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| Channel file — Run 1 | Protocol Explorer > Subject > `S01_AEF_20131218_01_600Hz` > `channel_*.mat` | Sensor positions, types, and MEG-MRI transformation for the first auditory run |
| Channel file — Run 2 | Protocol Explorer > Subject > `S01_AEF_20131218_02_600Hz` > `channel_*.mat` | Same for the second auditory run |
| Channel file — Noise | Protocol Explorer > Subject > `S01_Noise_20131218_02_600Hz` > `channel_*.mat` | Channel file for the empty-room noise recording (used later for noise covariance) |
| Raw data links (×3) | Inside each recording folder, arrow-icon items | Pointers to the original `.ds` files on disk; no signal data was copied |
| Screenshot: Protocol Explorer | `lab-04-exercise-1-{your-initials}.png` | Visual confirmation that all three recording folders and their channel files exist |
| Screenshot: Coregistration quality | `lab-04-exercise-2-{your-initials}.png` | Head-point distance color map confirming ICP result |
| Screenshot: Channel edit | `lab-04-exercise-3-{your-initials}.png` | Channel type correction in the Edit Channel File interface |
| Screenshot: Inter-run displacement | `lab-04-exercise-4-{your-initials}.png` | Dual sensor array overlay from superior view |

These outputs will be used in **Tutorial 5 — Review Raw** as inputs for visually inspecting
the continuous MEG signal: Brainstorm will read the channel file to label and color-code each
channel trace by type (MEG vs. EOG vs. ECG vs. Stim) in the raw data viewer.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 4 — Channel File](https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile)_
