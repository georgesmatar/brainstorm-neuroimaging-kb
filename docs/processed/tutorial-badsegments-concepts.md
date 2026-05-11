# Tutorial 14: Additional Bad Segments — Structured Concepts

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments
**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet
**Extracted:** 2026-05-04

---

## Overview

Tutorial 14 covers identification and marking of bad time segments in MEG/EEG recordings. The tutorial addresses both manual visual inspection and automatic frequency-band-based detection. It also covers advanced topics including saccade SSP projectors and Elekta-Neuromag SQUID jump artifacts.

**Core principle:** "It is very important to mark bad segments (noisy sections) of the recordings before running any fancy analysis. It may save you hours of repeated work later."

---

## Prerequisites

- Tutorial 10: Artifacts Filter
- Tutorial 11: Bad Channels
- Tutorial 12: Artifacts Detect
- Tutorial 13: Artifacts SSP (cardiac and eye blink cleaning must be completed first)

---

## Steps with Ten Dimensions

### Step 1: Manual Inspection of Recordings

| Dimension | Content |
|---|---|
| **What** | Visually review MEG/EEG recordings to identify and mark noisy time segments for exclusion. |
| **Why** | Manual screening is the gold standard; no automatic method reliably identifies all artifact types, and uncaught artifacts propagate errors through all downstream analyses. |
| **Input** | Continuous raw MEG/EEG recording file in Brainstorm viewer. |
| **Output** | Bad segment markers (event type 'BAD') at noisy time windows. |
| **Key Parameters** | Display mode: columns; Time window: 5-20 s; Autoscale: disabled; Shortcuts: F3, Shift+F3, F4. |
| **Common Mistakes** | Leaving autoscale enabled (masks amplitude changes); using too-small time windows. |
| **Clinical Relevance** | In epilepsy recordings, bad segments may include ictal/peri-ictal periods requiring separate analysis rather than simple rejection. |
| **Mathematical Basis** | N/A — UI inspection step; human visual recognition of amplitude outliers and morphological anomalies. |
| **Limitations** | Time-consuming; subject to inter-rater variability; not scalable to large datasets without automation. |
| **Related Concepts** | Automatic artifact detection, SSP projectors, SQUID jumps, event markers. |

---

### Step 2: Automatic Artifact Detection

| Dimension | Content |
|---|---|
| **What** | Run Artifacts > Detect other artifacts to flag artifact epochs using signal power in two frequency bands. |
| **Why** | Supplements manual review; efficient for long recordings; catches systematic artifact patterns. |
| **Input** | Continuous recording after cardiac and eye blink SSP cleaning. |
| **Output** | Two new event categories: 1-7 Hz (movement/eye) and 40-240 Hz (muscle/sensor). Time resolution: 1 second. |
| **Key Parameters** | Sensitivity: 3 (range 1-5); Low band: 1-7 Hz; High band: 40-240 Hz. |
| **Common Mistakes** | Running before SSP cleaning; accepting all detections as bad without manual review. |
| **Clinical Relevance** | In epilepsy, the 40-240 Hz band overlaps with HFOs — manual verification required before rejecting. |
| **Mathematical Basis** | Bandpass filtering into frequency bands; power/envelope thresholding per epoch. [UNCERTAIN: exact threshold formula not specified in source] |
| **Limitations** | Under testing per tutorial authors; alpha band (8-12 Hz) deliberately excluded; results are "suggestions, not actual reality." |
| **Related Concepts** | Band-pass filtering, SSP projectors, eye saccades, SQUID jumps. |

---

### Step 3: Marking Detected Events as Bad Segments

| Dimension | Content |
|---|---|
| **What** | Convert artifact event groups to official bad segments via Events > Mark group as bad, or by renaming with 'bad_' prefix. |
| **Why** | Brainstorm recognizes 'bad_*' event names as bad segments, automatically excluding overlapping epochs during analysis. |
| **Input** | Event groups created by automatic detection ('1-7Hz', '40-240Hz'). |
| **Output** | Bad segment markers integrated into the recording. |
| **Key Parameters** | Naming convention: any event type starting with 'bad_' is treated as a bad segment. |
| **Common Mistakes** | Forgetting to mark/rename event groups; not reviewing detections before marking. |
| **Clinical Relevance** | Indirect — ensures clean data enters downstream connectivity and source localization analyses. |
| **Mathematical Basis** | N/A — UI configuration step. |
| **Limitations** | 1-second time resolution means slightly more data than necessary may be rejected. |
| **Related Concepts** | Event markers, bad trials, epoching, trial rejection. |

---

### Step 4: Advanced Saccade SSP Projector Application

| Dimension | Content |
|---|---|
| **What** | Create and apply an SSP projector targeting eye saccade artifacts (1-7 Hz), then re-run detection to verify reduction. |
| **Why** | SSP removes artifact from all data rather than rejecting epochs, preserving more usable data when saccades are frequent. |
| **Input** | MEG recording with saccade events in 1-7 Hz band; EOG channel for verification. |
| **Output** | SSP projector file suppressing saccade-related variance; reduced flagged events on re-detection. |
| **Key Parameters** | Rename '1-7Hz' to 'saccade'; keep only events with clear HEOG step; first SSP component used. |
| **Common Mistakes** | Retaining non-saccade events in the SSP computation set, polluting the projector with non-artifact signal. |
| **Clinical Relevance** | Indirect — maximizes data retention; relevant when trial counts are already limited in epilepsy studies. |
| **Mathematical Basis** | Signal Space Projection: projects data onto a subspace orthogonal to the principal artifact covariance direction. Equivalent to spatial filtering removing the dominant artifact component. |
| **Limitations** | May remove brain signal if saccade topography overlaps with neural sources. |
| **Related Concepts** | SSP, eye saccades, EOG, PCA, spatial filtering. |

---

### Step 5: Handling Elekta-Neuromag SQUID Jumps

| Dimension | Content |
|---|---|
| **What** | Identify and mitigate SQUID jump artifacts — sharp baseline steps caused by SQUID electronics instability. |
| **Why** | SQUID jumps cause severe analysis errors; after MaxFilter/SSS, a single affected sensor's artifact propagates to all sensors. |
| **Input** | Raw Elekta-Neuromag MEG recordings, before or after MaxFilter processing. |
| **Output** | Recording with SQUID jump epochs rejected or affected channels marked bad. |
| **Key Parameters** | 1-7 Hz detection usually catches SQUID jumps; MaxFilter interaction is critical warning. |
| **Common Mistakes** | Running MaxFilter/SSS with unresolved SQUID jumps — causes full-array artifact contamination. |
| **Clinical Relevance** | Indirect — data quality prerequisite for all analyses, especially multi-modal epilepsy MEG studies. |
| **Mathematical Basis** | SSS models field inside/outside sensor helmet; a jump on one sensor contaminates the internal subspace used to describe all sensors. |
| **Limitations** | SSP-based SQUID correction was in MNE/MNE-Python only at time of writing. [VERSION - VERIFY CURRENT RELEASE] |
| **Related Concepts** | SQUID electronics, MaxFilter, SSS, MNE-Python, MEG sensor artifacts. |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Bad segment | A time interval marked as containing unacceptable noise; overlapping epochs are excluded from analysis. | signal |
| SQUID jump | A sharp baseline step artifact in MEG sensors caused by SQUID electronics instability. | signal |
| SSP (Signal Space Projection) | A spatial filter that projects data onto a subspace orthogonal to identified artifact directions. | algorithm |
| MaxFilter/SSS | Elekta's Signal Space Separation algorithm separating MEG signals from inside vs. outside the sensor array. | algorithm |
| Eye saccade | A rapid eye movement artifact in MEG/EEG recordings, typically appearing in the 1-7 Hz band. | signal |
| Sensitivity parameter | A 1-5 scale controlling automatic artifact detection threshold. | algorithm |

---

## Menu Paths

- `Artifacts > Detect other artifacts`
- `Events > Mark group as bad`
- `Events > Delete group`
- `Artifacts > SSP: Generic`
- `Right-click file > EOG > Display time series`

---

## Parameters Table

| Parameter | Value | Range | Notes |
|---|---|---|---|
| Sensitivity | 3 | 1-5 | 3 is recommended default |
| Low-frequency band | 1-7 Hz | fixed | Avoids 8-12 Hz alpha band |
| High-frequency band | 40-240 Hz | fixed | Muscle and sensor artifacts |
| Manual display window | 5-20 s | user-defined | Recommended for manual inspection |
| Detection time resolution | 1 second | fixed | Minimum bad segment length |

---

## Concept Connections

| From | To | Relationship |
|---|---|---|
| Bad segments | Epoching | prerequisite |
| SSP projectors (Tutorial 13) | Automatic artifact detection | prerequisite |
| SQUID jumps | MaxFilter/SSS | enables |
| Automatic detection | Manual review | contrasts |
| Bad segments | Connectivity analysis | prerequisite |

---

## Clinical Connections

- In epilepsy MEG studies, the 40-240 Hz detection band overlaps with high-frequency oscillations (HFOs); manual verification prevents discarding true clinical markers.
- SQUID jumps are particularly problematic in long-term MEG monitoring for presurgical epilepsy evaluation.
- Manual bad segment marking is essential before connectivity analysis to prevent artifact-driven false connectivity estimates.

---

## Uncertainty Flags and Content Gaps

- [UNCERTAIN: exact threshold computation formula for automatic detection not specified in source]
- [VERSION - VERIFY CURRENT RELEASE] SSP-based SQUID jump correction in current Brainstorm
- [CONTENT GAP: No quantitative guidance on acceptable percentage of data to reject as bad segments]
- [CONTENT GAP: No description of how bad segments interact with source-space analyses downstream]

---

_Research and education only. Not medical advice._
