# Tutorial 10: Power Spectrum and Frequency Filters — Concepts

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter
**Tutorial number:** 10
**Extraction quality:** full
**Extracted:** 2026-05-04
**Authors:** Hossein Shahabi, Francois Tadel, Elizabeth Bock, John C Mosher, Richard Leahy, Sylvain Baillet

---

## Overview

This tutorial covers evaluation of MEG/EEG signal quality through power spectral density (PSD) analysis and the application of frequency filters (notch, band-pass, high-pass, low-pass) to remove artifacts. It establishes when and why to filter, provides detailed filter implementation specifications, and documents edge effects.

**Prerequisites:**
- Tutorial 9: PipelineEditor
- Tutorial 5: ReviewRaw
- Basic understanding of Fourier analysis and frequency domain concepts
- MEG/EEG data loaded in Brainstorm protocol

---

## Steps with Ten Dimensions

### Step 1: Evaluate Noise Level Using Power Spectrum Density (Welch)

| Dimension | Detail |
|---|---|
| **What** | Run Frequency > Power spectrum density (Welch) on all three datasets to estimate signal power across frequencies. |
| **Why** | Identifying dominant noise frequencies before filtering prevents blind filtering decisions; essential for quality assessment. |
| **Input** | Three 'link to raw file' nodes or folders in Process1; continuous MEG/EEG recordings. |
| **Output** | One PSD file per input recording (timefreq_psd_*.mat), or one averaged PSD file. |
| **Key Parameters** | Window length: 4s; Overlap: 50%; Units: Physical U²/Hz; Sensors: MEG; Output: Individual files |
| **Common Mistakes** | Out of memory errors — fix with shorter time window [0, 100s]. Not running PSD on noise recordings. |
| **Clinical Relevance** | Reveals frequency-specific artifacts (power line, muscle) that must be removed before connectivity or source analysis in epilepsy. |
| **Mathematical Basis** | Welch's method: average windowed FFT periodograms. Frequency resolution = fs / 2^nextpow2(N_window). For 4s at 600Hz ≈ 0.1465 Hz. |
| **Limitations** | Memory-limited for long files. Fewer averaged windows (longer window, shorter file) degrades estimator stability. |
| **Related Concepts** | FFT, Hamming window, Frequency resolution, timefreq_psd_*.mat |

**Parameters:**

| Parameter | Value | Range | Notes |
|---|---|---|---|
| Time window | All file | [t_start, t_end] | Reduce to [0,100s] if memory error |
| Window length | 4 seconds | Positive duration | Longer = finer resolution, fewer windows |
| Overlap | 50% | 0–99% | Standard Welch configuration |
| Units | Physical: U^2/Hz | Physical / Normalized / Before Nov 2020 | Physical recommended |
| Sensor types | MEG | Channel type string | Apply to experimental and noise recordings |
| Output | Save individual | Individual / Average | Individual saves one file per input |

**Implementation:** `brainstorm3/toolbox/timefreq/bst_psd.m` — function signature: `bst_psd(F, sfreq, WinLength, WinOverlap)`

---

### Step 2: Interpret the PSD — Identify Artifact Frequencies

| Dimension | Detail |
|---|---|
| **What** | Display PSD files in the spectrum viewer and identify peaks corresponding to physiological rhythms and technical noise. |
| **Why** | Visual inspection determines which artifacts are present and whether filtering is warranted; blind filtering distorts data. |
| **Input** | PSD output files from Step 1. |
| **Output** | Identification of artifact frequencies (60/120/180 Hz powerline, ~10 Hz alpha) and noise floor characterization. |
| **Key Parameters** | Display measure: Power / dB; X axis: Linear / Log scale |
| **Common Mistakes** | Confusing physiological alpha (~10 Hz) with artifact peaks. Missing harmonic structure of powerline noise. |
| **Clinical Relevance** | Broadband high-frequency power in occipital channels may indicate muscle artifact — must be distinguished from genuine neural HFOs in epilepsy research. |
| **Mathematical Basis** | Power spectrum Y axis in U²/Hz. Log X-scale linearizes 1/f neural background. |
| **Limitations** | Different MEG sensor types have incomparable amplitude ranges; topographic PSD views are sensor-type specific. |
| **Related Concepts** | Alpha rhythm, Power line artifact, Muscle artifact, 1/f noise, 2D sensor cap topography |

**Observations from the tutorial dataset:**
- AEF#01: Alpha peaks at 10 Hz and 20 Hz; power line peaks at 60, 120, 180 Hz
- AEF#02: Similar pattern plus broadband 30–100 Hz excess on occipital sensors (possible neck muscle tension)
- Noise recordings: Instrumental noise floor; bad MEG sensors would appear as outlier traces

---

### Step 3: Apply Notch Filter to Remove Power Line Harmonics

| Dimension | Detail |
|---|---|
| **What** | Run Pre-process > Notch filter on all three datasets to remove 60, 120, and 180 Hz power line contamination. |
| **Why** | Power line noise is a persistent sinusoidal artifact; targeted notch filtering removes it without affecting adjacent frequencies. |
| **Input** | All three continuous datasets (experimental + noise recordings) in Process1. |
| **Output** | Three filtered .bst files with 'notch' tags; 'transient_notch' event markers added. |
| **Key Parameters** | Frequencies: 60, 120, 180 Hz; Bandwidth: 2 Hz; Process at once: NO; Sensors: MEG |
| **Common Mistakes** | Filtering only subject data, not noise recordings. Applying notch above a low-pass cutoff frequency (redundant). Too-narrow bandwidth causing instability. |
| **Clinical Relevance** | Unremoved 60/120 Hz peaks can mask or mimic high-frequency oscillations (HFOs) critical for epileptic zone localization. |
| **Mathematical Basis** | 2nd order IIR notch filter, zero-phase lag via filtfilt. Reference: Mitra & Kuo 2006. Edge effects from 99% energy of impulse response. |
| **Limitations** | Notch filtering is unnecessary in ERP analyses where averaging cancels non-phase-locked noise. Edge effects mark unreliable segments at recording start. |
| **Related Concepts** | IIR filter, filtfilt, zero-phase filtering, transient events, band-stop filter |

**Parameters:**

| Parameter | Value | Range | Notes |
|---|---|---|---|
| Process entire file at once | NO | YES / NO | NO reduces memory use |
| Sensor types | MEG | Channel type string | Must match experimental and noise recordings |
| Frequencies to remove | 60, 120, 180 Hz | Any Hz list | 50/100/150 Hz for European recordings |
| 3-dB notch bandwidth | 2 Hz | > 0 Hz | Smaller = sharper; risk of instability if too small |

**Implementation:** `brainstorm3/toolbox/process/functions/process_notch.m` — function: `[x, FiltSpec, Messages] = Compute(x, sfreq, FreqList, Method, bandWidth)`

---

### Step 4: Evaluate the Filter Effect by Re-running PSD on Filtered Data

| Dimension | Detail |
|---|---|
| **What** | Re-run PSD on notch-filtered datasets and compare spectra to pre-filter spectra, especially around 60 Hz. |
| **Why** | Verification confirms filter success and absence of unexpected spectral distortion. |
| **Input** | Filtered dataset files (tagged 'notch') in Process1; same PSD parameters as Step 1. |
| **Output** | New PSD files for filtered data showing absence of 60/120/180 Hz peaks. |
| **Key Parameters** | Same as Step 1 PSD parameters |
| **Common Mistakes** | Not verifying filter effect. Not examining time-domain edge effects (reference sensor BR2 prominently shows 60 Hz). |
| **Clinical Relevance** | Indirect — validation of preprocessing is required in any publishable neuroimaging pipeline. |
| **Mathematical Basis** | Visual spectral comparison; edge effect duration approximately 500 ms for 60 Hz notch filter in this dataset. |
| **Limitations** | PSD comparison reveals spectral effects only; time-domain edge effects require separate inspection. |
| **Related Concepts** | PSD comparison, transient_notch events, Filter evaluation |

---

### Step 5: Delete Original Unfiltered Files

| Dimension | Detail |
|---|---|
| **What** | Delete the original unfiltered dataset folders from the Brainstorm database. |
| **Why** | Removes confusion between filtered and unfiltered data; prevents accidental use of uncorrected data. |
| **Input** | Original unfiltered dataset folders in database explorer. |
| **Output** | Cleaned database containing only notch-filtered datasets. Original raw .ds files on disk preserved. |
| **Key Parameters** | N/A |
| **Common Mistakes** | Confusing database folder deletion (removes .bst only) with deletion of original raw .ds files (not affected). |
| **Clinical Relevance** | Indirect — database hygiene prevents accidental use of uncorrected data downstream. |
| **Mathematical Basis** | N/A — UI configuration step |
| **Limitations** | Filtered .bst files are permanently lost if their database folders are deleted. |
| **Related Concepts** | File management, .bst format, .ds format |

---

## Advanced Filter Guidance (from tutorial source)

### When to Apply Filters

| Context | Recommendation |
|---|---|
| Continuous files | Preferred location for all preprocessing filters — apply before epoching |
| Before SSP/ICA | Apply filters first; SSP/ICA cleaning loads all channels and may cause memory issues with projectors |
| Imported epochs | Possible but requires longer epochs to handle edge effects |
| After averaging | Low-pass only, for display or statistics; beware edge effects |
| Empty room / noise recordings | Apply identical filters as applied to subject data |

### High-pass Filter Warnings
- Can cause severe edge effects; not suitable for epoched data
- Avoid for sustained cognitive processes (e.g., n-back) at low frequencies
- Recommended alternative for DC removal: detrending first

### Notch Filter Alternatives
- **Band-stop filter:** 4th order Butterworth IIR; more aggressive, for spread spectral peaks
- **Sinusoid removal:** Time-domain subtraction; works best on short epoch segments

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Power Spectral Density (PSD) | Frequency-domain representation of signal power per unit frequency, estimated via Welch's method. | signal |
| Welch's method | PSD estimation averaging FFT power across overlapping windowed signal segments. | algorithm |
| Hamming window | Tapering function applied before FFT to reduce spectral leakage. | algorithm |
| Frequency resolution | Distance between adjacent PSD frequency bins = fs / 2^nextpow2(N_window). | signal |
| Notch filter | Narrow-band IIR filter removing a specific frequency while preserving adjacent frequencies. | algorithm |
| Band-pass filter | FIR filter passing frequencies between two cutoffs; attenuates all others. | algorithm |
| FIR filter | Even-order linear phase filter based on Kaiser window design; used for band-pass in Brainstorm. | algorithm |
| IIR filter | Filter with infinite impulse response; used for notch (2nd order) and band-stop (4th order). | algorithm |
| Zero-phase filtering | Forward-backward (filtfilt) filtering eliminating phase delay. | algorithm |
| Edge effect (transient) | Unreliable signal segment at filtered data boundaries caused by filter impulse response. | signal |
| Kaiser window | Window function used in Brainstorm FIR filter design to control ripple and attenuation. | algorithm |
| Alpha rhythm | ~10 Hz neural oscillation in occipital sensors during relaxed wakefulness. | signal |
| Power line artifact | 50/60 Hz sinusoidal contamination and harmonics from AC power infrastructure. | signal |
| timefreq_psd_*.mat | Brainstorm file format for PSD/time-frequency results; TF matrix [Nsignals x Ntime x Nfreq]. | format |
| Band-stop filter | 4th order Butterworth IIR removing a wider frequency band than a notch filter. | algorithm |
| Sinusoid removal | Time-domain process identifying and subtracting sinusoidal components; best for short epochs. | algorithm |

---

## Menu Paths

- `Frequency > Power spectrum density (Welch)`
- `Pre-process > Notch filter`
- `Pre-process > Band-pass filter`
- `Display Tab > Measure > Power`
- `Display Tab > Frequency > Log scale`
- `Right-click PSD file > Power spectrum`
- `Right-click spectrum figure > 2D Sensor cap` (shortcut: Ctrl+T)
- `Right-click figure > Channels > Display sensors`
- `Right-click Process1 list > Clear list`
- `Right-click file > File > Show in file explorer`
- `Right-click file > File > View file contents`
- `Right-click file > File > Export to Matlab`

---

## Parameters Table

| Parameter | Value | Range | Notes |
|---|---|---|---|
| PSD window length | 4 seconds | Positive duration | Controls frequency resolution |
| PSD overlap | 50% | 0–99% | Standard Welch overlap |
| Notch frequencies | 60, 120, 180 Hz | Any Hz list | 50/100/150 Hz for Europe |
| Notch bandwidth (3-dB) | 2 Hz | > 0 Hz | Smaller = sharper, risk instability |
| Stopband attenuation | 60 dB | Higher = longer transient | Default FIR band-pass design |
| Transition width (general) | 15% of passband edges | Auto | Default FIR band-pass |
| Transition width (high-pass ≤ 5 Hz) | 50% of lower edge | Auto | Reduced to limit edge effects |

---

## File Formats

| Format | Description |
|---|---|
| .bst | Brainstorm binary data format; output of filtered continuous recordings |
| .ds | CTF MEG raw data folder format; original recordings preserved |
| timefreq_psd_*.mat | PSD output file; TF [Nsignals x 1 x Nfreq], Freqs [1 x Nfreq] |

### timefreq_psd_*.mat Key Fields

| Field | Description |
|---|---|
| TF | [Nsignals x Ntime x Nfreq] — power spectrum data |
| Freqs | [1 x Nfreq] — frequency axis in Hz |
| RowNames | [Nsignals x 1] — channel names |
| Measure | FFT coefficient function applied (power, magnitude, log, etc.) |
| Method | Estimation method (psd, hilbert, morlet, etc.) |
| DataFile | Parent file from which PSD was computed |
| Leff | Effective number of averages |
| Options | Parameters passed to bst_timefreq |

---

## Concept Connections

| From | To | Relationship |
|---|---|---|
| Welch's method | FFT | is_a_type_of |
| Hamming window | Spectral leakage reduction | enables |
| PSD evaluation | Notch filter application | prerequisite |
| Notch filter | Power line artifact | contrasts |
| FIR filter | Zero-phase filtering | enables |
| IIR notch filter | filtfilt | is_a_type_of |
| Edge effects | Continuous file filtering | prerequisite |
| High-pass filter | DC offset removal | enables |
| Low-pass filter | Muscle artifact suppression | enables |
| Notch filter | Band-stop filter | contrasts |

---

## Epilepsy Research Connections

- Power line artifact removal is prerequisite for HFO (high-frequency oscillation) detection (>80 Hz) in epilepsy.
- Unremoved 60/120 Hz peaks can mask or mimic HFOs, leading to false localization of epileptogenic zones.
- Noise recording PSD provides the instrumental noise floor needed for noise covariance matrix computation in source estimation.
- Filter choices must not suppress pathological oscillations: interictal spikes (0.5–70 Hz), ripples (80–250 Hz), fast ripples (250–500 Hz).

---

## Uncertainty and Content Gaps

- `[UNCERTAIN: exact Brainstorm version in which notch filter was updated (2019) not specified in source]`
- `[CONTENT GAP: whether sinusoid removal is available for continuous raw files or only imported epochs not clarified]`
- `[CONTENT GAP: behavior of 'Use old filter implementation' checkbox not fully described]`

---

_Research and education only. Not medical advice._
