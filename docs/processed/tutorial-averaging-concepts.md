# Tutorial 16: Average Response — Structured Concepts

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging
**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet
**Extracted:** 2026-05-04

---

## Overview

Tutorial 16 covers computing, visualizing, and interpreting averaged evoked responses (ERP/ERF) from imported epoch files. The tutorial explains grouping strategies for averaging, Global Field Power, ERP component identification, bad channel handling in averages, cross-run averaging, standard error computation, and balanced trial selection.

**Key concept:** Averaging across repeated trials of the same stimulus cancels random noise, revealing the time-locked brain response. SNR improves as sqrt(N) with number of trials.

---

## Prerequisites

- Tutorial 15: Epoching (imported epoch files required)
- Tutorial 14: Bad Segments (bad segment marking required)
- Tutorial 13: Artifacts SSP (projectors applied during import)

---

## Steps with Ten Dimensions

### Step 1: Computing the Evoked Average

| Dimension | Content |
|---|---|
| **What** | Average all good trials per condition per run using Average > Average files; bad trials are automatically excluded. |
| **Why** | Averaging cancels random noise (averages to zero), leaving only the time-locked brain response; SNR improves as sqrt(N). |
| **Input** | All good imported epoch files; bad trials tagged with red dots are automatically ignored. |
| **Output** | One average file per condition per run; parenthetical count of good trials used. |
| **Key Parameters** | Grouping: By trial group (folder); Function: Arithmetic average; Keep all event markers: checked. |
| **Common Mistakes** | Averaging MEG sensor data across runs with different head positions; not using weighted average when averaging sessions with different trial counts. |
| **Clinical Relevance** | Spike-triggered averaging in SEEG reveals interictal discharge spatial network; ERP averaging characterizes evoked responses in epilepsy patients. |
| **Mathematical Basis** | ERP[t] = (1/N) * sum(trial_i[t]); SNR improves as sqrt(N); Weighted: mean = sum(Leff_i * x_i) / sum(Leff_i) |
| **Limitations** | Assumes strict time-locking to stimulus; non-phase-locked oscillatory responses are cancelled; head movement invalidates MEG cross-run sensor-space averages. |
| **Related Concepts** | Evoked response, SNR, trial rejection, Leff, weighted average, ERF, ERP. |

---

### Step 2: Grouping Options for Averaging

| Dimension | Content |
|---|---|
| **What** | Select the grouping strategy defining which trial sets are pooled into a single average. |
| **Why** | Different grouping levels serve different scientific questions: within-run, subject-level, or cross-subject grand averages. |
| **Input** | Selected trial files in Process1 box. |
| **Output** | One or more average files depending on grouping level. |
| **Key Parameters** | 7 options from Everything to By trial group (grand average); see parameters table below. |
| **Common Mistakes** | Using 'By folder' when 'By trial group' is needed, causing different conditions to be averaged together. |
| **Clinical Relevance** | Indirect — grouping choice determines the scientific question; patient vs. control grand averages require matched condition grouping. |
| **Mathematical Basis** | N/A — UI configuration specifying the partition of the trial set. |
| **Limitations** | Grand averaging across subjects requires matched conditions; unweighted mixing of different trial counts introduces bias. |
| **Related Concepts** | Averaging, subject-level analysis, grand average, intra-subject folder. |

---

### Step 3: Visual Exploration of Averaged Response

| Dimension | Content |
|---|---|
| **What** | Display averaged MEG response in butterfly view with 40 Hz low-pass filter; simultaneously view 2D topographic map evolving over time. |
| **Why** | Visual inspection verifies clean evoked response, identifies known ERP components, and reveals remaining artifacts in the average. |
| **Input** | Average file for one condition and run (e.g., deviant, Run#01). |
| **Output** | Butterfly time-series with GFP curve; 2D sensor topography movie. |
| **Key Parameters** | Low-pass filter: 40 Hz (Filter tab); Expected auditory peak: ~90 ms; GFP: toggle via Extra > Show GFP. |
| **Common Mistakes** | Not applying low-pass filter before inspection; not checking event markers in average for artifact indicators. |
| **Clinical Relevance** | ERP components (N100, MMN, P300) characterize auditory processing; N100 amplitude and latency are biomarkers in temporal lobe epilepsy research. |
| **Mathematical Basis** | GFP[t] = sqrt(mean_i((V_i[t] - mean_j(V_j[t]))^2)) — standard deviation across sensors at each time point. |
| **Limitations** | 40 Hz low-pass removes gamma-band components; GFP is sensor-geometry dependent for MEG. |
| **Related Concepts** | GFP, butterfly view, 2D topography, ERP components, auditory evoked potential, low-pass filter. |

---

### Step 4: Interpreting ERP Components

| Dimension | Content |
|---|---|
| **What** | Identify canonical ERP components (P50, N100, MMN, P200, P300) in standard and deviant condition averages displayed simultaneously. |
| **Why** | Validates preprocessing pipeline quality and confirms expected neural responses are present. |
| **Input** | Averaged files for standard and deviant conditions with matched amplitude scale ([=] button). |
| **Output** | Qualitative component identification with latency labels; quality check via event markers. |
| **Key Parameters** | P50: ~50 ms both; N100: ~95 ms both; P200: ~170 ms; MMN: ~230 ms deviant only; P300: ~300 ms deviant only. |
| **Common Mistakes** | Comparing conditions without common amplitude scale; ignoring event markers in averages that flag contaminated trials. |
| **Clinical Relevance** | MMN amplitude reduced in schizophrenia and some epilepsy syndromes; P300 latency is cognitive processing speed biomarker; N100 reflects auditory cortex integrity. |
| **Mathematical Basis** | N/A — component identification based on domain knowledge conventions. |
| **Limitations** | ERP labels from EEG literature; MEG equivalents may not correspond directly (e.g., P300 in EEG but not consistently in MEG). |
| **Related Concepts** | ERP, ERF, mismatch negativity, P300, N100, auditory oddball paradigm. |

---

### Step 5: Handling Bad Channels in Averages

| Dimension | Content |
|---|---|
| **What** | Understand how Brainstorm treats channels bad in some but not all trials: good if good in at least one trial, bad only if bad in all. |
| **Why** | Bad channel definitions vary per trial; different effective N per channel can bias spatial comparisons. |
| **Input** | Trial files with per-trial ChannelFlag definitions. |
| **Output** | Average file where each channel uses its maximum available good-trial data; Leff = max(Ni) across channels. |
| **Key Parameters** | Nmax = max(Ni) across all trials; Leff reflects the maximum good-trial count. |
| **Common Mistakes** | Not being aware that different channels may have different effective N, appearing as spatial amplitude effects. |
| **Clinical Relevance** | Indirect — important for SEEG studies where individual contacts have variable noise levels across trials. |
| **Mathematical Basis** | Average[channel] = sum(good_trials[channel]) / N_good[channel]; Leff = max(N_good[channel]) across channels. |
| **Limitations** | SNR may differ across channels; noted as a known limitation in the tutorial. |
| **Related Concepts** | ChannelFlag, bad channels, SNR, Leff, trial rejection. |

---

### Step 6: Selecting Equal Numbers of Trials

| Dimension | Content |
|---|---|
| **What** | Use Files > Select uniform number of trials to choose equal-count trial subsets before averaging. |
| **Why** | Unequal trial counts can artificially inflate variance differences; some amplitude comparisons require matched sample sizes. |
| **Input** | All trial files loaded into Process1. |
| **Output** | A trial subset selection (not averaging); a subsequent averaging step then uses selected files. |
| **Key Parameters** | Grouping: By trial group (folder); N per group: 0 (auto minimum) or user-defined; Example found: 39 trials; Methods: Random / First / Last / Uniformly distributed. |
| **Common Mistakes** | Running selection without adding an averaging step afterward in the pipeline. |
| **Clinical Relevance** | Essential for comparing epilepsy patient groups with different numbers of clean trials. |
| **Mathematical Basis** | Uniformly distributed: round(linspace(1, Nf, Ns)); Random: randperm(Nf, Ns). |
| **Limitations** | Discards trials, reducing statistical power; minimum-count group determines all groups' count. |
| **Related Concepts** | Trial balancing, statistical power, averaging, pipeline editor. |

---

### Step 7: Standard Error Computation and Display

| Dimension | Content |
|---|---|
| **What** | Compute and display standard error across trials as shaded region around each channel's time series. |
| **Why** | Quantifies trial-to-trial variability; provides visual measure of response reliability for assessing component significance. |
| **Input** | Trial files; select 'Arithmetic average + Standard error' during averaging. |
| **Output** | Average file with non-empty Std field [Nchannels x Ntime]; displayed as shaded band around mean trace. |
| **Key Parameters** | Function: Arithmetic average + Standard error; Display: grey band = max SE across sensors. |
| **Common Mistakes** | Confusing standard deviation with standard error; SE is typically more appropriate for group comparisons. |
| **Clinical Relevance** | SE bands allow visual assessment of whether ERP differences exceed trial-to-trial noise — prerequisite for clinical interpretation. |
| **Mathematical Basis** | SE[channel, t] = std(trials[channel, t]) / sqrt(N_good_trials) |
| **Limitations** | Assumes independent trials and Gaussian noise; violations (e.g., learning effects) invalidate the estimate. |
| **Related Concepts** | Standard deviation, standard error, SNR, statistical inference, Std field. |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Evoked response | The average neural signal time-locked to a stimulus, computed across repeated trials. | signal |
| ERP (event-related potential) | EEG-measured evoked response; series of positive/negative deflections labeled by polarity and latency. | signal |
| ERF (event-related field) | MEG equivalent of ERP. | signal |
| GFP (Global Field Power) | Standard deviation of all sensor values at each time point; reference-independent measure of evoked response strength. | statistics |
| MMN (Mismatch Negativity) | ERP component ~200-250 ms after deviant stimulus; reflects automatic deviance detection. | signal |
| P300 | Positive ERP component ~300 ms after target stimulus; reflects cognitive processes. | signal |
| N100 | Negative ERP component ~95-100 ms after auditory stimulus; reflects primary auditory cortex activation. | signal |
| Weighted average | Average where each file contributes proportionally to its Leff value. | algorithm |
| Intra-subject folder | Brainstorm folder for results from processes involving multiple runs within one subject. | software |
| Leff | Number of good trials used to compute an averaged file; used as weight in subsequent averaging. | statistics |

---

## Menu Paths

- `Process1 > Average > Average files`
- `Process1 > Files > Select uniform number of trials`
- `File > Reload last pipeline`
- `Right-click average > MEG > Display time series`
- `Right-click average > MISC > Display time series`
- `Right-click average > MEG > 2D Sensor cap`
- `Right-click figure > View topography`
- `Extra > Show GFP`
- `File > Report viewer`

---

## Parameters Table

| Parameter | Value | Range | Notes |
|---|---|---|---|
| Grouping option | By trial group (folder) | 7 options | Recommended for within-run, within-condition averaging |
| Function | Arithmetic average | multiple | Simple mean in most cases |
| Low-pass filter (visual) | 40 Hz | user-defined | Filter tab; visualization only |
| Trials per group | 0 (auto) or user-defined | 0 to N | 0 uses minimum across groups automatically |
| Weighted average | on (within-subject) | boolean | Based on Leff field |

---

## ERP Components Reference

| Component | Latency | Conditions | MEG Correspondence |
|---|---|---|---|
| P50 | ~50 ms | Both standard and deviant | [UNCERTAIN] |
| N100 | ~95 ms | Both conditions | Strong |
| P200 | ~170 ms | Both; stronger in standard | [UNCERTAIN] |
| MMN | ~230 ms | Deviant only | Present |
| P300 | ~300 ms | Deviant only | Poor |

---

## Concept Connections

| From | To | Relationship |
|---|---|---|
| Epochs (Tutorial 15) | Averaging | prerequisite |
| Averaging | Source estimation (Tutorial 22) | enables |
| Averaging | Time-frequency analysis (Tutorial 24) | enables |
| GFP | ERP component identification | enables |
| Trial count balancing | Statistical comparisons (Tutorial 26) | prerequisite |
| Weighted average | Grand average across subjects | enables |
| Standard error | Statistical inference | enables |

---

## Clinical Connections

- MMN amplitude reduction is observed in schizophrenia, temporal lobe epilepsy, and other conditions affecting auditory cortex function.
- P300 latency prolongation is a marker of cognitive slowing in epilepsy patients with frequent subclinical seizures.
- Spike-triggered averaging in SEEG reveals spatial networks of interictal discharge propagation — directly relevant to epileptogenic zone delineation.
- N100 amplitude can be reduced ipsilateral to the seizure onset zone in temporal lobe epilepsy.

---

## External References

- Luck SJ (2010). Comparing conditions with different numbers of trials. https://erpinfo.org/blog/2018/6/26/different-ntrials
- Thomas DG, Grice JW, Najm-Briscoe RG, Miller JW (2004). The influence of unequal numbers of trials on comparisons of average event-related potentials. PMID: 15525568

---

## Uncertainty Flags and Content Gaps

- [UNCERTAIN: exact MEG-specific GFP formula — interpretation depends on reference choice for EEG; MEG is reference-free]
- [CONTENT GAP: No guidance on minimum trial count for stable averages in epilepsy research]
- [CONTENT GAP: No description of spike-triggered averaging workflow specifically]

---

_Research and education only. Not medical advice._
