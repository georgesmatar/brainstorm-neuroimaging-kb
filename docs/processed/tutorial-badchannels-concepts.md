# Tutorial 11: Bad Channels — Concepts

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels
**Tutorial number:** 11
**Extraction quality:** partial
**Extracted:** 2026-05-04
**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet
**Note:** Some finer procedural detail (exact figure screenshots, full Edit good/bad channels dialog) not captured in source extraction.

---

## Overview

This tutorial covers identification, marking, and management of bad channels in MEG/EEG recordings within Brainstorm. It explains the ChannelFlag data structure, how bad channel status propagates to imported epochs, and how averaging handles channels with variable good/bad status across trials.

**Prerequisites:**
- Tutorial 10: ArtifactsFilter (PSD analysis for channel quality evaluation)
- Tutorial 5: ReviewRaw (viewing raw recordings)
- Tutorial 6: MultipleWindows (topographic display)

---

## Steps with Ten Dimensions

### Step 1: Identifying Bad Channels

| Dimension | Detail |
|---|---|
| **What** | Use PSD analysis, visual inspection of time series, and 2D topography comparison to identify channels recording unusable signals. |
| **Why** | Bad channels contaminate artifact removal (SSP/ICA) and propagate noise to downstream analyses; early identification prevents systematic errors. |
| **Input** | Loaded MEG/EEG recordings; PSD files; time series and topography displays. |
| **Output** | Candidate bad channel list identified before formal marking. |
| **Key Parameters** | None — visual inspection step |
| **Common Mistakes** | Missing intermittently noisy channels. Over-marking channels showing physiological variation. |
| **Clinical Relevance** | In epilepsy SEEG, a bad contact near the seizure onset zone could produce spurious connectivity signatures, misdirecting surgical planning. |
| **Mathematical Basis** | N/A — visual inspection and spectral comparison step |
| **Limitations** | Visual identification is subjective; automated peak-to-peak detection available but noted as imperfect quality marker. |
| **Related Concepts** | Power spectrum density, Topographic map, SSP cleaning |

---

### Step 2: Selecting Sensors in the Display

| Dimension | Detail |
|---|---|
| **What** | Single-click (one channel) or right-click-drag (multiple) in topographic or time series figures to select candidate bad channels. |
| **Why** | Accurate channel selection is required before marking; incorrect selection marks wrong channels as bad. |
| **Input** | Recordings in time series view; topography figure with sensor labels. |
| **Output** | Highlighted channel selection ready for marking. |
| **Key Parameters** | None |
| **Common Mistakes** | Selecting in the wrong figure type for multi-select. |
| **Clinical Relevance** | Indirect — correct selection is prerequisite to all artifact exclusion steps. |
| **Mathematical Basis** | N/A — UI configuration step |
| **Limitations** | [CONTENT GAP: exact multi-select mechanics for time series vs. topography not fully described in source] |
| **Related Concepts** | 2D sensor cap, Channel selection, Time series display |

---

### Step 3: Marking Bad Channels

| Dimension | Detail |
|---|---|
| **What** | Right-click selected channels > Channels > Mark selected as bad (or press Delete) to exclude them from the dataset. |
| **Why** | Formally marking channels ensures exclusion from all subsequent processes without deleting data from disk. |
| **Input** | Selected candidate bad channels in a figure display. |
| **Output** | Channels disappear from active views; topography interpolated; ChannelFlag updated to -1. |
| **Key Parameters** | ChannelFlag: 1 (good), -1 (bad) |
| **Common Mistakes** | Marking channel bad in only one file when it is bad across all files. Forgetting to restore before certain operations. |
| **Clinical Relevance** | Retained bad SEEG contacts propagate noise into functional connectivity matrices, creating spurious network edges that could mislead surgical planning. |
| **Mathematical Basis** | N/A — flag assignment. Topographic interpolation for display [interpolation method UNCERTAIN]. |
| **Limitations** | Per-file marking; must propagate to all relevant files manually or via batch. Topographic interpolation is visual only — data not reconstructed for analysis. |
| **Related Concepts** | ChannelFlag, Interpolation, SSP cleaning, Averaging |

**ChannelFlag values:**

| Value | Meaning |
|---|---|
| 1 | Good channel — included in all analyses |
| -1 | Bad channel — excluded from all analyses |

---

### Step 4: Managing Bad Channels from the Database Explorer

| Dimension | Detail |
|---|---|
| **What** | Right-click on individual files or folders in the database explorer to view and apply bad channel status across multiple files. |
| **Why** | Batch management ensures consistent bad channel status across all sessions in a study. |
| **Input** | Files or folders in the database explorer. |
| **Output** | Consistent ChannelFlag status across selected files; summary of all bad channels visible via 'View all bad channels'. |
| **Key Parameters** | None |
| **Common Mistakes** | Using single-file operations when batch is needed. Not auditing before processing with 'View all bad channels'. |
| **Clinical Relevance** | Indirect — consistent marking across sessions is prerequisite for group-level epilepsy connectivity studies. |
| **Mathematical Basis** | N/A — UI configuration step |
| **Limitations** | Recursive folder operations apply to all files without per-file preview. |
| **Related Concepts** | Database explorer, Batch operations |

---

### Step 5: Bad Channels During Epoching and Averaging

| Dimension | Detail |
|---|---|
| **What** | Bad channel lists transfer to imported epochs; during averaging, each channel is averaged only over trials where it was marked good. |
| **Why** | Incorrect assumptions about propagation lead to silent data quality errors in averaged responses. |
| **Input** | Continuous recordings with bad channel flags; epoch import operation. |
| **Output** | Epochs with inherited bad channel lists; averages with variable effective N per channel. |
| **Key Parameters** | N/A — behavioral description |
| **Common Mistakes** | Assuming an entire trial is excluded when one channel is bad (only that channel is excluded from that trial's average). |
| **Clinical Relevance** | Indirect — understanding propagation is essential for interpreting averaged ERPs in epilepsy stimulus studies. |
| **Mathematical Basis** | avg(ch) = sum(x_k \| ChannelFlag_k(ch) = 1) / count(k \| ChannelFlag_k(ch) = 1) — effective N differs per channel. |
| **Limitations** | Trial-level re-definition of bad channels requires manual per-epoch intervention. |
| **Related Concepts** | Epoching, Averaging, Trial rejection |

---

### Step 6: Bad Channel Storage on the Hard Drive

| Dimension | Detail |
|---|---|
| **What** | ChannelFlag field in each .mat data file stores per-channel good/bad status as integer arrays (1 or -1). |
| **Why** | Understanding internal format enables scripted quality control and programmatic manipulation of channel status. |
| **Input** | Any Brainstorm data file on disk. |
| **Output** | Awareness of ChannelFlag field for scripting and auditing. |
| **Key Parameters** | mat.ChannelFlag (all files); mat.F.channelflag (raw files only, must also be updated) |
| **Common Mistakes** | Modifying only mat.ChannelFlag when working with raw files; raw data requires both fields updated. |
| **Clinical Relevance** | Indirect — scripted quality control for large epilepsy datasets must correctly read and write ChannelFlag. |
| **Mathematical Basis** | N/A — data structure documentation |
| **Limitations** | Raw data files require two-field update; imported epoch files require only one. |
| **Related Concepts** | .mat file structure, Scripting, mat.F.channelflag |

**File structure:**

| File type | Fields to update |
|---|---|
| Imported epochs | mat.ChannelFlag only |
| Raw continuous files | mat.ChannelFlag AND mat.F.channelflag |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Bad channel | A sensor with unusable data, marked ChannelFlag = -1 in Brainstorm. | signal |
| ChannelFlag | Per-channel integer field in each data file: 1 = good, -1 = bad. | format |
| Topographic interpolation | Visual reconstruction of bad sensor field by spatial interpolation from neighbors; display only. | visualization |
| Batch bad channel operation | Recursive bad channel marking/restoration across multiple files via folder right-click. | software |
| Variable trial count per channel | In averaging, effective N per channel equals only the trials where that channel was good. | statistics |

---

## Menu Paths

- `Right-click time series figure > Channels > Mark selected as bad` (or Delete key)
- `Right-click time series figure > Channels > Mark non-selected as bad`
- `Right-click time series figure > Channels > Reset selection`
- `Right-click time series figure > Channels > Mark all channels as good`
- `Right-click time series figure > Channels > Edit good/bad channels`
- `Right-click time series figure > View topography` (Ctrl+T)
- `Right-click topography figure > Channels > Display sensors` (Ctrl+E)
- `Window layout options > Tiled`
- `Record tab montage > Bad channels`
- `Right-click database file > View all bad channels`
- `Right-click database folder > Restore all the good channels`

---

## Parameters Table

| Parameter | Value | Notes |
|---|---|---|
| ChannelFlag (good) | 1 | Default; channel included in all analyses |
| ChannelFlag (bad) | -1 | Channel excluded from all analyses |

---

## Concept Connections

| From | To | Relationship |
|---|---|---|
| Bad channel identification | PSD analysis | prerequisite |
| ChannelFlag | Averaging | enables |
| Bad channel marking | SSP cleaning | prerequisite |
| Bad channel marking | Source estimation | prerequisite |
| Topographic interpolation | Bad channel visualization | enables |

---

## Epilepsy Research Connections

- Bad SEEG/EEG contacts near the seizure onset zone must be excluded to prevent spurious connectivity signatures that could misdirect surgical planning.
- Consistent bad channel marking across sessions is prerequisite for group-level epilepsy functional connectivity studies.
- Retained bad channels during SSP/ICA decomposition cause the cleaning step to absorb brain signals rather than artifact components.

---

## Uncertainty and Content Gaps

- `[UNCERTAIN: interpolation method used for bad sensor topographic display not specified in source]`
- `[CONTENT GAP: exact Edit good/bad channels dialog details not fully captured in partial extraction]`
- `[CONTENT GAP: automated bad channel detection criteria not described in this tutorial]`

---

_Research and education only. Not medical advice._
