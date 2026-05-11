# Tutorial 15: Import Epochs — Structured Concepts

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching
**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet
**Extracted:** 2026-05-04

---

## Overview

Tutorial 15 covers importing short time segments (epochs/trials) around event markers from continuous MEG/EEG recordings into the Brainstorm database. The workflow includes applying SSP projectors, DC offset removal, trial review, raster plotting, and understanding the on-disk data structure. Epoch length selection considerations are addressed in depth.

---

## Prerequisites

- Tutorial 7: Event Markers (stimulus trigger events must be defined)
- Tutorial 13: Artifacts SSP (SSP/ICA projectors must be computed)
- Tutorial 14: Bad Segments (bad segments must be marked)

---

## Steps with Ten Dimensions

### Step 1: Import Epochs into Database

| Dimension | Content |
|---|---|
| **What** | Extract fixed-length time windows around event markers from continuous recordings and save as individual trial files. |
| **Why** | Many Brainstorm operations require fixed-length segments; importing also applies SSP projectors and DC offset removal in one step. |
| **Input** | Continuous raw MEG/EEG recording with event markers; computed SSP/ICA projectors. |
| **Output** | Database folder with channel file and individual data_*.mat trial files; overlapping bad-segment trials tagged as bad (red dots). |
| **Key Parameters** | Epoch time: [-100, +500] ms; Apply SSP: checked; Remove DC Offset: checked; DC baseline: [-100, -1.7] ms; Separate folder per type: unchecked. |
| **Common Mistakes** | Forgetting SSP projectors during import; too-short baseline for DC offset; creating separate folders when channel files differ across runs. |
| **Clinical Relevance** | Used in epilepsy research for spike-triggered responses, evoked potentials in patients, and stimulus-response timing comparisons. |
| **Mathematical Basis** | DC offset removal: channel_corrected[t] = channel[t] - mean(channel[t_baseline_start : t_baseline_end]) |
| **Limitations** | Short epochs insufficient for low-frequency time-frequency analysis; edge effects consume portions of the epoch. |
| **Related Concepts** | Event markers, SSP projectors, DC offset, baseline correction, bad segments, inter-stimulus interval. |

---

### Step 2: Review Individual Trials

| Dimension | Content |
|---|---|
| **What** | Display each imported epoch in butterfly view and manually inspect for artifacts, tagging problematic trials as bad. |
| **Why** | Automatic detection and SSP projectors do not catch all artifacts; manual review provides final quality check. |
| **Input** | Imported epoch files in the database. |
| **Output** | Individual trials tagged as bad (red dot in database explorer), excluded from subsequent averaging. |
| **Key Parameters** | Display mode: butterfly; Navigation: F3; Reject shortcut: Ctrl+B. |
| **Common Mistakes** | Reviewing in columns mode rather than butterfly mode, which is slower for multi-channel artifact detection. |
| **Clinical Relevance** | Indirect — quality control step for all event-related analyses. |
| **Mathematical Basis** | N/A — UI inspection step. |
| **Limitations** | Does not scale to large trial counts; inter-rater reliability not guaranteed. |
| **Related Concepts** | Bad trials, butterfly view, averaging, trial rejection. |

---

### Step 3: Raster Plot for Trial Overview

| Dimension | Content |
|---|---|
| **What** | Display all trials as a 2D image (trials x time) colored by amplitude at a selected sensor. |
| **Why** | Compact overview of all trials simultaneously; identifies systematic artifacts and outlier trials. |
| **Input** | Trial group (e.g., 'deviant') in the database. |
| **Output** | 2D image display; already-rejected trials shown as marked. |
| **Key Parameters** | Sensor selection: dropdown in Display tab. |
| **Common Mistakes** | Reviewing only a single sensor; important artifacts may be visible only on specific sensor subsets. |
| **Clinical Relevance** | Indirect; in epilepsy, raster plots of spike-triggered epochs can reveal trial-to-trial propagation variability. |
| **Mathematical Basis** | N/A — visualization step; each cell = F[channel, time] for one trial. |
| **Limitations** | Shows only one sensor at a time; does not replace individual trial inspection. |
| **Related Concepts** | Trial inspection, butterfly view, averaging, event-related responses. |

---

### Step 4: Epoch Length Considerations

| Dimension | Content |
|---|---|
| **What** | Select appropriate epoch length balancing ISI constraints, filter edge effects, wavelet requirements, and baseline duration. |
| **Why** | Too-short epochs cause edge effects to contaminate the analysis window; too-long epochs risk capturing responses from adjacent stimuli. |
| **Input** | Knowledge of experimental design and planned analysis pipeline. |
| **Output** | A chosen epoch time window applied during import. |
| **Key Parameters** | Baseline: 100 ms; Post-stimulus: 500 ms; Morlet edge discard at 2 Hz: 500 ms; Buffer for filtering: several hundred ms. |
| **Common Mistakes** | Using 600 ms epochs for low-frequency time-frequency analysis; not accounting for Morlet wavelet edge effects at low frequencies. |
| **Clinical Relevance** | In epilepsy ERP studies, long epochs capture slow waves following interictal discharges; edge effects are problematic for slow seizure propagation analyses. |
| **Mathematical Basis** | Morlet wavelet edge effects: unreliable region = T = 1/f seconds from signal edges. Low-pass filter edge transients depend on filter order and transition bandwidth. |
| **Limitations** | Epoch length is always a trade-off; no single optimal length exists for all analyses. |
| **Related Concepts** | Morlet wavelets, low-pass filtering, Hilbert transform, baseline normalization, inter-stimulus interval. |

---

### Step 5: File Structure on Hard Drive

| Dimension | Content |
|---|---|
| **What** | Understand the MATLAB .mat structure of data_*.mat files and brainstormstudy.mat, which stores the bad trial list. |
| **Why** | File structure knowledge enables scripting, custom analysis, and debugging; bad trial info is at folder level, not in individual files. |
| **Input** | Imported epoch database folder. |
| **Output** | Knowledge of data_*.mat fields: F, Time, ChannelFlag, Events, Leff, DataType, History. |
| **Key Parameters** | F: [Nchannels x Ntime] in Volts; ChannelFlag: 1 = good, -1 = bad; BadTrials: cell array in brainstormstudy.mat. |
| **Common Mistakes** | Looking for bad trial status inside individual data_*.mat files — it is in brainstormstudy.mat at the folder level. |
| **Clinical Relevance** | Indirect — enables custom scripting for research pipelines including epilepsy-specific analyses. |
| **Mathematical Basis** | N/A — file format documentation. |
| **Limitations** | MATLAB-specific format; requires Brainstorm functions or schema knowledge for external access. |
| **Related Concepts** | MATLAB .mat format, database structure, scripting, bad trials, Leff. |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Epoch | A short, fixed-length time segment extracted from a continuous recording around an event marker. | signal |
| Trial | Synonym for epoch in event-related paradigms. | signal |
| DC offset removal | Subtraction of the mean pre-stimulus baseline signal from all time points in an epoch. | algorithm |
| Butterfly view | Display mode where all channels are superimposed on the same axes. | visualization |
| Raster plot | A 2D image where rows are trials and columns are time points, colored by amplitude. | visualization |
| Leff | Effective number of averages; records how many trials were used to compute a file. | statistics |
| ISI | Inter-stimulus interval; constrains maximum useful epoch duration. | signal |
| Edge effect | Unreliable filter or wavelet output at the beginning and end of a signal. | algorithm |
| ChannelFlag | Per-channel indicator in Brainstorm files: 1 = good, -1 = bad. | format |

---

## Menu Paths

- `Right-click Run#01 > Import in database`
- `Right-click trial > Reject trial`
- `Right-click trials group > Accept bad trials`
- `Right-click group > Display as image > MEG`
- `Right-click epoch > File > View file contents`
- `Right-click epoch > File > View file history`
- `Right-click folder > File > Show in file explorer`

---

## Parameters Table

| Parameter | Value | Range | Notes |
|---|---|---|---|
| Epoch time window | [-100, +500] ms | user-defined | Standard for auditory oddball study |
| DC offset baseline range | [-100, -1.7] ms | user-defined | Pre-stimulus baseline interval |
| Morlet edge at 2 Hz | 500 ms | T=1/f | Discard first/last 500 ms of TF map at 2 Hz |
| Apply SSP projectors | checked | boolean | Applies cardiac + blink projectors |

---

## Data File Structure (data_*.mat)

| Field | Dimensions | Description |
|---|---|---|
| F | [Nchannels x Ntime] | Recording time series in Volts |
| Std | [Nchannels x Ntime] | Standard deviation or standard error (when available) |
| Time | [1 x Ntime] | Time values in seconds |
| ChannelFlag | [Nchannels x 1] | 1 = good, -1 = bad |
| Leff | scalar | Effective number of averages |
| DataType | string | Type of information in F matrix |
| Device | string | Acquisition system name |
| Events | struct | Event markers with label, color, times, channels, notes, hedTags |
| T0 | scalar | Timestamp of time 0 in the recording |
| History | cell array | Operations performed since import |

---

## Concept Connections

| From | To | Relationship |
|---|---|---|
| Bad segments (Tutorial 14) | Bad trials | enables |
| SSP projectors (Tutorial 13) | Epoch import | prerequisite |
| Epochs | Averaging (Tutorial 16) | prerequisite |
| Epoch length | Time-frequency analysis (Tutorial 24) | enables |
| Leff | Weighted averaging | enables |

---

## Clinical Connections

- Epoch length selection is critical in epilepsy ERP studies: ictal and post-ictal slow waves require extended post-stimulus windows.
- ChannelFlag (-1 for bad) is essential for SEEG studies where individual electrode contacts frequently have variable noise levels.
- Butterfly view review catches seizure contamination of single epochs even after bad segment marking.

---

## Uncertainty Flags and Content Gaps

- [UNCERTAIN: exact behavior of 'Create separate folder per epoch type' when channel files differ across runs]
- [CONTENT GAP: No guidance on minimum number of trials for reliable averaging in different analysis contexts]
- [CONTENT GAP: No description of how SEEG or LFP epoching differs from MEG/EEG epoching in Brainstorm]

---

_Research and education only. Not medical advice._
