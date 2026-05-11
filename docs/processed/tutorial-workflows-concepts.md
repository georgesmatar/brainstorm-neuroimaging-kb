# Tutorial 27: Workflows — Structured Concept Summary

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows
**Tutorial number:** 27
**Authors:** Francois Tadel, Elizabeth Bock, Dimitrios Pantazis, John Mosher, Richard Leahy, Sylvain Baillet
**Last edited:** 2023-06-05
**Extracted:** 2026-05-04

---

## Overview

This tutorial provides general recommendations for event-related MEG/EEG analysis pipelines. It covers: how to define a research question, the common preprocessing pipeline, averaging and statistics for EEG sensor level, MEG sensor level, constrained cortical sources, unconstrained cortical sources, region-of-interest (scout) analysis, and time-frequency maps. It does not cover resting-state or steady-state analyses.

---

## Prerequisites

- Tutorials 1-26 (complete Brainstorm tutorial series)
- Tutorials 22 (Source Estimation), 23 (Scouts), 24 (Time-Frequency), 25 (Difference), 26 (Statistics) especially required

---

## Major Steps with Ten-Dimensions Analysis

### Step 1: Define the Research Question

| Dimension | Detail |
|---|---|
| **What** | Determines analysis pipeline by specifying data dimension, experiment type, precision level, and statistical test |
| **Why** | Wrong pipeline produces misleading results even from correct data |
| **Input** | Experimental design documentation |
| **Output** | Analysis plan: dimension, design type, hypothesis, correction method |
| **Parameters** | statistical_test (A=B or Power), multiple_comparisons (FDR) |
| **Common Mistakes** | Applying between-subject statistics to single-subject designs; choosing wrong Power test |
| **Clinical Relevance** | Correct statistical design critical for patient vs. control epilepsy studies |
| **Mathematical Basis** | H0: A=B vs H1: A≠B; Power(x) = |x|^2; FDR for multiple comparisons |
| **Limitations** | Event-related only; resting-state not yet covered |
| **Related Concepts** | Null hypothesis, FDR, within-subject design, sign ambiguity |

**Design decision guide:**

| Design | Description | First-level | Second-level |
|---|---|---|---|
| Single subject | Contrast two conditions, one subject | Individual trials | Independent t-test |
| Group within-subject | Each subject has conditions A and B | Subject-level averages | Paired t-test |
| Group between-subjects | Two groups, one condition | Subject-level averages | Independent t-test |

---

### Step 2: Common Preprocessing Pipeline

| Dimension | Detail |
|---|---|
| **What** | Imports anatomy, links recordings, prepares channel file, edits events, filters, marks bad data, corrects artifacts, epochs |
| **Why** | Preprocessing quality propagates through entire pipeline |
| **Input** | Raw recordings, anatomy, event markers |
| **Output** | Cleaned, epoched data |
| **Parameters** | All good trials (single subject); similar trial counts (group) |
| **Common Mistakes** | Including subjects with very few trials; skipping PSD quality check |
| **Clinical Relevance** | Preprocessing quality determines epilepsy biomarker reliability |
| **Mathematical Basis** | N/A — pipeline coordination step |
| **Limitations** | Event-related only |
| **Related Concepts** | PSD, frequency filters, bad channels, SSP/ICA, epoching |

---

### Step 3: EEG Recordings — Averaging and Statistics

| Dimension | Detail |
|---|---|
| **What** | Defines correct averaging (across runs and subjects OK) and statistics (independent or paired t-test) for EEG sensor data |
| **Why** | EEG electrodes are in standard positions — same electrode covers same brain region across subjects |
| **Input** | Epoched EEG data; standard electrode positions |
| **Output** | EEG sensor averages or statistical maps |
| **Parameters** | Never use absolute value for averaging; paired t-test for within-subject; independent t-test for between-subjects |
| **Common Mistakes** | Using absolute values for sensor averaging; applying MEG restrictions to EEG |
| **Clinical Relevance** | Standardized EEG positions enable cross-site multicenter epilepsy studies |
| **Mathematical Basis** | t-test comparing condition means across sensors |
| **Limitations** | Requires standard electrode positions; non-standard montages may not generalize |
| **Related Concepts** | 10-20 system, paired t-test, independent t-test |

**EEG statistics summary:**
| Design | Test |
|---|---|
| Single subject | Independent t-test, two-tailed |
| Group within-subject | Paired t-test, two-tailed |
| Group between-subjects | Independent t-test, two-tailed |

---

### Step 4: MEG Recordings — Averaging and Statistics

| Dimension | Detail |
|---|---|
| **What** | Defines strict restrictions: no cross-run averaging, no cross-subject averaging, no group sensor-level statistics for MEG |
| **Why** | MEG sensors are fixed in device space; different head shapes mean same sensor covers different brain regions across subjects |
| **Input** | Epoched MEG data; per-run head position data |
| **Output** | Per-run MEG averages; single-subject statistics only |
| **Parameters** | Cross-run: not advised; cross-subject: strongly discouraged; group stats: do in source space |
| **Common Mistakes** | Averaging MEG data across subjects at sensor level; group statistics at MEG sensor level |
| **Clinical Relevance** | MEG group epilepsy studies must use source space analysis |
| **Mathematical Basis** | N/A — sensor-level MEG cross-subject comparison is physiologically invalid |
| **Limitations** | Elekta/MaxFilter alignment allows within-subject cross-run comparison but not across subjects |
| **Related Concepts** | Head position, MaxFilter, Elekta, source space |

---

### Step 5: Constrained Cortical Sources — Single Subject Average

| Dimension | Detail |
|---|---|
| **What** | Compute source maps per run, average at source level (weighted by trial count), optional low-pass filter, Z-score normalize wrt baseline |
| **Why** | Source-level averaging accounts for run-to-run head position variability |
| **Input** | Sensor-level averages per run; head model per run; noise covariance |
| **Output** | Z-scored source map per subject per condition: Z(A_subject) |
| **Parameters** | Normalization = Z-score (no absolute value); weighted average across runs |
| **Common Mistakes** | Filtering before normalization with short baseline (< 200 timepoints) overestimates Z-scores; rectifying single-subject maps |
| **Clinical Relevance** | Single-subject source maps are basis for epilepsy evoked response localization research |
| **Mathematical Basis** | Z(t) = (x(t) - mean_baseline) / std_baseline; weighted run average |
| **Limitations** | Sign meaningful within subject but ambiguous across subjects |
| **Related Concepts** | Z-score normalization, source averaging, baseline, edge effects |

**Filtering warning:** Filtering before normalizing with a baseline shorter than ~200 timepoints underestimates baseline variance and overestimates Z-scores due to increased autocorrelation.

---

### Step 6: Constrained Cortical Sources — Group Analysis

| Dimension | Detail |
|---|---|
| **What** | Rectify single-subject maps (absolute value), project to template (if individual anatomy), compute grand average with equal weights, optionally smooth spatially |
| **Why** | Cortical maps have subject-specific sign ambiguity due to cortical folding; rectification removes sign before cross-subject averaging |
| **Input** | Normalized single-subject source maps |
| **Output** | Group-level average: avg(|Z(A_i)|) |
| **Parameters** | Rectify = required; equal weights = required; project to template when using individual anatomy |
| **Common Mistakes** | Weighted group average (wrong — should be equal weights); not rectifying before group averaging |
| **Clinical Relevance** | Group cortical maps identify population-level epilepsy network patterns |
| **Mathematical Basis** | Group average: avg(|Z(Ai)|) for i=1..Nsubjects |
| **Limitations** | Rectification prevents detection of opposite-sign effects between conditions |
| **Related Concepts** | Rectification, sign ambiguity, template anatomy, spatial smoothing |

---

### Step 7: Constrained Cortical Sources — Statistics

| Dimension | Detail |
|---|---|
| **What** | Applies t-tests (single subject), Chi2 tests (group within-subject), and F-tests (group between-subjects) to source maps |
| **Why** | Distinguishes true condition differences from noise at source level |
| **Input** | Per-trial source maps (single subject) or subject-level averages (group) |
| **Output** | Statistical maps: p-values, t/Chi2/F statistics at each source vertex |
| **Parameters** | Single subject: independent t-test; group within: Chi2(Nsubj); group between: F(N1,N2) |
| **Common Mistakes** | Ignoring the very high sensitivity (false positive risk) of the Chi2 test for group within-subject analysis |
| **Clinical Relevance** | Source-level statistics identify which cortical regions show significant responses in epilepsy research |
| **Mathematical Basis** | Chi2: sum(|Ai-Bi|^2) ~ Chi2(Nsubj). F: (PowerG1/N1)/(PowerG2/N2) |
| **Limitations** | Chi2 is very sensitive — whole brain can appear significant |
| **Related Concepts** | Chi2 test, F-test, false positive, source statistics |

---

### Step 8: Unconstrained Cortical Sources

| Dimension | Detail |
|---|---|
| **What** | Replaces 'Rectify' with 'Flatten' (|A| = sqrt(Ax^2+Ay^2+Az^2)); adjusts Chi2 and F-test degrees of freedom by factor of 3 |
| **Why** | Three orientation values per grid point require norm reduction to one scalar for statistics |
| **Input** | Unconstrained source maps |
| **Output** | Flattened maps; Chi2(3*Nsubj) or F(3*N1,3*N2) statistics |
| **Parameters** | Flatten: sqrt(Ax^2+Ay^2+Az^2); Chi2 df = 3*Nsubj; F df = (3*N1, 3*N2) |
| **Common Mistakes** | Using constrained df (Nsubj) for unconstrained sources — must use 3*Nsubj |
| **Clinical Relevance** | Useful when individual anatomy unavailable; reduces orientation bias |
| **Mathematical Basis** | |A| = sqrt(Ax^2+Ay^2+Az^2); Chi2(3*Nsubj); F(3*N1, 3*N2) |
| **Limitations** | Flattening loses dipole orientation information |
| **Related Concepts** | Flatten, norm, unconstrained sources, degrees of freedom |

---

### Step 9: Regions of Interest (Scouts) — Statistics

| Dimension | Detail |
|---|---|
| **What** | Perform subject-wise contrast before computing scout time series; optionally use PCA across all files instead of mean averaging |
| **Why** | Sign ambiguity within scouts causes signal cancellation if averaged naively |
| **Input** | Source maps for individual trials or averages; scout definitions |
| **Output** | Scout time series with mitigated sign ambiguity |
| **Parameters** | averaging_strategy = subject-wise contrast first, or PCA across all files |
| **Common Mistakes** | Averaging scout time series across conditions before contrasting within subjects |
| **Clinical Relevance** | Scout analysis enables region-specific epilepsy network research |
| **Mathematical Basis** | Brainstorm polarity algorithms applied before averaging; PCA for optimal component consistency |
| **Limitations** | No clear recommendations for cross-subject scout comparison; rectification before comparison may or may not be appropriate |
| **Related Concepts** | Scouts, PCA, sign ambiguity, region of interest |

---

### Step 10: Time-Frequency Maps — Averaging and Statistics

| Dimension | Detail |
|---|---|
| **What** | Compute TF maps per trial using magnitude, average per condition, normalize (ERD/ERS or Z-score), apply t-tests for statistics |
| **Why** | TF values are strictly positive — no sign ambiguity; can directly subtract condition averages |
| **Input** | Single-trial epoched data; TF analysis parameters |
| **Output** | Normalized TF maps; statistical maps |
| **Parameters** | tf_type = magnitude; normalization = ERD/ERS or Z-score; group Chi2/F with same formulas as sources |
| **Common Mistakes** | Applying rectification to TF data (unnecessary — already positive) |
| **Clinical Relevance** | HFO and gamma analysis in epilepsy benefits from this strictly positive property |
| **Mathematical Basis** | Magnitude = sqrt(power) = |complex_tf|. All positive → direct difference interpretation |
| **Limitations** | Same MEG sensor-level cross-subject limitations apply if TF computed on MEG sensors |
| **Related Concepts** | ERD/ERS, Z-score, oscillations, HFO, magnitude |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Within-subject design | Two conditions A and B collected per subject; enables individual-level contrasts | statistics |
| Between-subject design | Two groups of subjects compared for the same condition | statistics |
| First-level statistic | Subject-level computation performed before the group-level test | statistics |
| Second-level statistic | Group-level test applied to first-level (subject-level) outputs | statistics |
| FDR correction | False Discovery Rate correction for multiple comparisons | statistics |
| Sign ambiguity | Reconstructed source maps may have opposite signs across subjects due to cortical folding | signal |
| Rectification | Applying absolute value to source maps to remove sign before group averaging | algorithm |
| Flatten | Computing vector norm of unconstrained source orientations: sqrt(Ax^2+Ay^2+Az^2) | algorithm |
| ERD/ERS | Event-Related Desynchronization/Synchronization — baseline normalization for TF maps | algorithm |
| Chi2 test | Group within-subject power test: sum(|Ai-Bi|^2) ~ Chi2(Nsubj or 3*Nsubj) | statistics |
| Power F-test | Group between-subjects: F(N1,N2) = (PowerG1/N1)/(PowerG2/N2) | statistics |
| Z-score normalization | Z(t) = (x(t) - mean_baseline) / std_baseline | algorithm |

---

## Parameters Table

| Parameter | Default/Value | Notes |
|---|---|---|
| Absolute value at sensor level | Never | Prohibited for averaging or contrasting EEG/MEG sensor data |
| MEG cross-subject averaging | Strongly discouraged | Different head shapes = different brain regions per sensor |
| MEG cross-run averaging | Not advised | Head motion invalidates direct comparison |
| Source normalization | Z-score wrt baseline | Removes amplitude variability between subjects |
| Rectification for group | Required | Removes sign ambiguity before group averaging |
| Group average weighting | Equal weights | All subjects same weight (vs. trial-weighted for runs) |
| TF computation type | Magnitude | sqrt(power) — strictly positive |
| TF normalization | ERD/ERS or Z-score | Subject-level before group averaging |
| Chi2 df (constrained) | Nsubj | One value per subject per grid point |
| Chi2 df (unconstrained) | 3*Nsubj | Three orientation values per grid point |

---

## Menu Paths

- `Process > Pre-process > Absolute value`
- `Process > Sources > Unconstrained to flat map`

---

## Concept Connections

| From | To | Relationship |
|---|---|---|
| Within-subject design | Between-subject design | contrasts |
| First-level statistic | Second-level statistic | prerequisite |
| Sign ambiguity | Rectification | enables |
| Rectification | Flatten | contrasts |
| Constrained sources | Unconstrained sources | contrasts |
| Z-score normalization | Rectification | prerequisite |
| Chi2 test | F-test | contrasts |
| FDR correction | Multiple comparisons | enables |
| ERD/ERS | Z-score normalization | contrasts |

---

## Uncertainty and Content Gaps

- [UNCERTAIN: Specific Brainstorm menu paths for 'Absolute value' and 'Unconstrained to flat map' processes not verified from this source alone]
- [CONTENT GAP: Resting-state and steady-state analysis pipelines explicitly noted as not yet covered in source]
- [CONTENT GAP: Group analysis coregistration steps referenced but detailed in a separate tutorial]

---

_Research and education only. Not medical advice._
