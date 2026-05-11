# Tutorial 4: Channel File / MEG-MRI Coregistration — Structured Concepts

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile
**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet
**Extracted:** 2026-05-04
**Prerequisites:** Tutorials 1-3 completed; MRI fiducials marked; raw dataset files on disk

---

## Overview

This tutorial covers linking MEG/EEG recordings to the Brainstorm database, performing automatic and manual MEG-MRI coregistration, visualizing sensor positions, handling multi-run head movement, and editing channel properties. The dataset is an auditory oddball MEG experiment using a CTF 275 system.

---

## Experiment Summary

| Property | Value |
|---|---|
| System | CTF 275 MEG |
| Sampling rate | 600 Hz (downsampled from 2400 Hz) |
| Runs | 2 × 6 minutes |
| Total channels | 340 |
| MEG channels | 274 axial gradiometers + 26 reference sensors |
| Standard beeps | 200 per run (440 Hz) |
| Deviant beeps | 40 per run (554.4 Hz, +4 semitones) |
| Reaction time run 1 | 515 ms ± 108 ms |
| Reaction time run 2 | 596 ms ± 134 ms |
| Anti-aliasing filter | 600 Hz low-pass |
| CTF gradient order | 3rd order |

---

## Steps — Ten Dimensions Framework

### Step 1: Presentation of the Experiment

| Dimension | Detail |
|---|---|
| **What** | Review experimental design: auditory oddball paradigm with 200 standard and 40 deviant beeps across two MEG runs. |
| **Why** | Paradigm knowledge required to interpret event markers, epoching choices, and expected neural responses. |
| **Data** | Two 6-minute runs; 340 channels at 600 Hz. |
| **Formats** | `.ds` (CTF dataset folder) |
| **Math** | N/A — experimental design description |
| **Failures** | Misunderstanding stimulus structure leads to incorrect epoching and wrong condition comparisons. |
| **Verify** | Dataset files S01_AEF_20131218_01_600Hz.ds and _02_600Hz.ds and noise .ds exist in sample_introduction/data. |
| **Epilepsy** | Indirect — data management workflow applies to epilepsy recordings. |
| **Connectivity** | Indirect — foundational dataset understanding. |
| **Pipeline** | Prerequisite for all analysis steps. |

---

### Step 2: Link Raw Files to Database

| Dimension | Detail |
|---|---|
| **What** | Create database links to raw CTF .ds files without copying recording data, using Review raw file with automatic coregistration. |
| **Why** | Linking preserves original raw file; Brainstorm stores metadata, events, artifacts separately without duplicating large data. |
| **Data** | Raw CTF .ds folders; subject anatomy with marked fiducials. |
| **Formats** | `.ds`, `.mat` (created link files) |
| **Math** | N/A — file linking and database registration |
| **Failures** | Wrong file format selection prevents import; saying NO to refine registration skips head shape fitting. |
| **Verify** | Three new folders in database (AEF#01, AEF#02, Noise), each with channel file and link to raw file. |
| **Epilepsy** | Indirect — same workflow applies to SEEG or scalp EEG raw file linking. |
| **Connectivity** | Indirect — foundational data import step. |
| **Pipeline** | First step in functional data analysis; must precede all preprocessing. |

**Parameters:**

| Parameter | Value | Notes |
|---|---|---|
| File format | MEG/EEG: CTF (*.ds...) | Must match acquisition system |
| Refine registration | YES | Enables ICP head shape fitting |
| Head points to ignore | 0% | Use all points; increase for defaced MRI |

---

### Step 3: Automatic Registration — Fiducials

| Dimension | Detail |
|---|---|
| **What** | Align MEG sensors to MRI using three fiducial points: Nasion, LPA, RPA. |
| **Why** | MEG sensors record in helmet coordinates; brain sources must be in MRI coordinates for source modeling. |
| **Data** | MRI fiducial coordinates (Tutorial 2); digitized fiducials from Polhemus .pos file in CTF dataset. |
| **Formats** | `.ds` (embedded fiducials), `.mat` (channel file with transformation) |
| **Math** | Rigid body: minimize sum_i \|\|R * f_MEG_i + T - f_MRI_i\|\|^2 over R, T. |
| **Failures** | Tracking imprecision or MRI identification difficulty can introduce >1 cm error propagating through source analysis. |
| **Verify** | Sensors in approximately correct position; yellow MEG helmet visible in 3D figure. |
| **Epilepsy** | Direct — accurate MEG-MRI coregistration required for reliable epileptic source localization. |
| **Connectivity** | Direct — coregistration accuracy affects spatial precision of source-level connectivity. |
| **Pipeline** | Required before head model computation; coregistration error directly limits source localization. |

---

### Step 4: Head Shape Refinement (ICP)

| Dimension | Detail |
|---|---|
| **What** | Improve fiducial registration by fitting ~150 digitized head points (green dots) to MRI head surface (grey) using ICP. |
| **Why** | Fiducial-only registration has ~1 cm error; head shape fitting using 150 constraints significantly improves accuracy. |
| **Data** | ~150 digitized Polhemus head points; MRI-derived head surface mesh. |
| **Formats** | `.mat` (channel file HeadPoints field), `.mat` (head surface tess_*.mat) |
| **Math** | Iterative Closest Point: minimize sum_i \|\|R * p_i + T - q_i\|\|^2, iterating point correspondences. |
| **Failures** | Soft tissue points (nose, ears) bias fit; defaced MRI requires removing points below nasion first. |
| **Verify** | Distance window shows mm distances; color-coded head points (Ctrl+H) show distance map. |
| **Epilepsy** | Direct — improved registration accuracy directly benefits epileptic source localization precision. |
| **Connectivity** | Indirect — registration accuracy affects connectivity analysis spatial precision. |
| **Pipeline** | Result stored in channel file TransfMeg field; used in all subsequent analysis. |

**Parameters:**

| Parameter | Value | Notes |
|---|---|---|
| Head points to ignore | 0% | Increase to exclude outliers iteratively |

---

### Step 5: Display Sensors

| Dimension | Detail |
|---|---|
| **What** | Visualize MEG sensor positions, helmet geometry, and coil orientations in 3D relative to the head surface. |
| **Why** | Visual verification of sensor-anatomy alignment is the primary quality check for coregistration. |
| **Data** | Channel file with sensor positions and head surface. |
| **Formats** | `.mat` (channel_*.mat) |
| **Math** | N/A — visualization step. |
| **Failures** | Grey head surface intersecting yellow helmet indicates failed registration — the key visual failure indicator. |
| **Verify** | Yellow helmet outside grey head; MEG sensors distributed over head; no helmet-head intersection. |
| **Epilepsy** | Indirect — confirms readiness for subsequent analysis. |
| **Connectivity** | Indirect — foundational verification. |
| **Pipeline** | Quality control gate after automatic registration. |

---

### Step 6: Manual Registration

| Dimension | Detail |
|---|---|
| **What** | Manually adjust MEG helmet position relative to head when automatic registration is insufficient. |
| **Why** | Some datasets have poor digitization or unusual head positions that automatic algorithms cannot correct. |
| **Data** | Channel file; head surface; MEG helmet position. |
| **Formats** | `.mat` (channel_*.mat) |
| **Math** | N/A — manual rigid body adjustment via UI. |
| **Failures** | Cannot correct actual subject positioning errors inside helmet; over-correction worsens fit. |
| **Verify** | Head surface and helmet visually aligned; head points distance distribution improved. |
| **Epilepsy** | Indirect — foundational preprocessing. |
| **Connectivity** | Indirect — foundational preprocessing. |
| **Pipeline** | Alternative to automatic registration when digitization is insufficient. |

---

### Step 7: Multiple Runs and Head Positions

| Dimension | Detail |
|---|---|
| **What** | Assess and handle head movement between acquisition runs; choose analysis strategy. |
| **Why** | Subject movement between runs means sensor positions differ relative to brain, violating combined analysis assumptions. |
| **Data** | Channel files from both runs; head localization coil positions. |
| **Formats** | `.mat` (channel_*.mat per run) |
| **Math** | Displacement measured as Euclidean distance between head coil positions across runs. |
| **Failures** | Method 3 (co-register) is not fully evaluated; fails with different SSP projectors across runs. |
| **Verify** | Selecting both run channel files and displaying MEG sensors shows visual displacement. |
| **Epilepsy** | Indirect — applies to multi-session epilepsy monitoring. |
| **Connectivity** | Indirect — run co-registration affects connectivity data quality. |
| **Pipeline** | Decision point for separate (Method 1) or combined (Methods 2-3) processing. |

**Multi-run Strategy Options:**

| Method | Condition | Notes |
|---|---|---|
| Method 1: Separate + source-level averaging | Always valid | Most accurate; more storage/computation |
| Method 2: Ignore movements | Displacement < 1 cm | Fast; acceptable for small movements |
| Method 3: Co-register MEG runs | Displacement < 2 cm | Not fully validated; incompatible with differing SSPs |

---

### Step 8: Edit Channel File

| Dimension | Detail |
|---|---|
| **What** | View and edit channel type, name, group, location, and orientation in a tabular interface. |
| **Why** | Incorrect channel type classifications affect how channels are treated in preprocessing and source modeling. |
| **Data** | Channel file with all 340 channels. |
| **Formats** | `.mat` (channel_*.mat) |
| **Math** | N/A — UI configuration step. |
| **Failures** | Editing MEG sensor Loc/Orient fields invalidates the forward model; SEEG group assignments critical for electrode labeling. |
| **Verify** | Channel table shows correct types; changes persist on save. |
| **Epilepsy** | Direct — SEEG electrode groups (one per depth electrode) configured here; critical for iEEG contact labeling. |
| **Connectivity** | Direct — channel groups define electrode-level organization in SEEG connectivity analyses. |
| **Pipeline** | Must precede bad channel marking, artifact removal, and source modeling. |

**Channel Type Options:** MEG, EEG, EOG, ECG, EMG, Stim, Other, Delete

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Channel file | `.mat` file defining channel types, names, positions, head shape for a recording session | format |
| SCS | Subject Coordinate System defined by Nasion, LPA, RPA | anatomy |
| Fiducial points | Nasion, Left Pre-Auricular, Right Pre-Auricular anatomical landmarks | anatomy |
| ICP | Iterative Closest Point algorithm for head shape fitting | algorithm |
| Polhemus FastTrak | Electromagnetic 3D digitizer for head shape digitization | software |
| CTF 275 | Whole-head MEG system with 275 axial gradiometers | software |
| Review raw file | Link to raw recording without data copy | algorithm |
| Import MEG/EEG | Extract and copy epochs into database | algorithm |
| SSP projector | Signal Space Projection operator for artifact suppression | algorithm |
| MegRefCoef | CTF noise compensation matrix stored in channel file | algorithm |
| IntraElectrodes | Channel file field for iEEG device definitions | format |
| Axial gradiometer | MEG sensor measuring magnetic field gradient perpendicular to coil | signal |

---

## Menu Paths

- `Right-click subject folder > Review raw file`
- `Right-click channel file > Display > CTF Helmet`
- `Right-click channel file > Display > CTF coils (MEG)`
- `Right-click channel file > Display > CTF coils (ALL)`
- `Right-click channel file > Display > MEG`
- `Right-click channel file > MRI Registration > Check`
- `Right-click channel file > MRI Registration > Edit`
- `Right-click channel file > MRI Registration > Refine using head points`
- `Right-click channel file > Edit channel file`
- `Right-click channel file > File > View file contents`
- `Right-click channel file > File > Export to Matlab`
- `Right-click figure > Channels > Color head points by distance` (Ctrl+H)
- `Process > Standardize > Co-register MEG runs`

---

## Channel File Structure (channel_*.mat)

| Field | Description |
|---|---|
| Channel | Array of channel definitions (name, type, group, Loc, Orient, Weight) |
| HeadPoints | Digitized head points from Polhemus tracking system |
| MegRefCoef | CTF noise compensation matrix |
| Projector | SSP/ICA projectors for artifact cleaning |
| TransfMeg / TransfMegLabel | Transformations applied to MEG sensor positions |
| TransfEeg / TransfEegLabel | Transformations applied to EEG electrode positions |
| Clusters | Channel cluster definitions (Sensors, Label, Color, Function) |
| IntraElectrodes | iEEG device definitions |
| History | Brainstorm operations performed on file |

---

## Mathematical Concepts

| Concept | Formula | Description |
|---|---|---|
| Fiducial rigid body registration | minimize \|\|R*f_MEG + T - f_MRI\|\|^2 | Rotation + translation aligning 3 fiducial pairs |
| ICP head shape fitting | minimize \|\|R*p + T - q\|\|^2, iterating | Fits ~150 digitized points to MRI head surface |
| CTF anti-aliasing delay | 4 samples / 2400 Hz = 1.67 ms | Constant lag between analog and digital channels |

---

## Concept Connections

| From | Relationship | To |
|---|---|---|
| Fiducial points | prerequisite | Head shape refinement |
| MEG-MRI coregistration | prerequisite | Head model computation |
| Channel file | prerequisite | Source estimation |
| Review raw file | contrasts | Import MEG/EEG |
| SEEG channel groups | enables | iEEG connectivity analysis |
| ICP head shape fitting | contrasts | Fiducial-only registration |

---

## Clinical Connections

- Accurate MEG-MRI coregistration required for reliable epileptic source localization in surgical planning.
- SEEG channel groups define electrode organization critical for iEEG network analysis.
- Head shape refinement reduces coregistration error, directly impacting precision of epileptic zone localization.
- Multi-run head position handling applies to extended ictal or interictal recording sessions.

## Content Gaps

- [CONTENT GAP: No quantitative accuracy benchmark for head shape fitting beyond visual inspection]
- [CONTENT GAP: CTF sensor map image referenced but not extractable from raw source]

---

_Research and education only. Not medical advice._
