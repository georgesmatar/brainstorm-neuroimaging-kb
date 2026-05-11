# Technical Companion: Tutorial 15 — Import Epochs

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Continuous EEG/MEG/SEEG recording concepts; event markers (Tutorial 7); artifact removal via SSP/ICA (Tutorial 13); bad segment marking (Tutorial 14); basic digital signal processing (sampling theorem, convolution, FIR filters)
> **Source:** [Brainstorm Tutorial 15 — Epoching](https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching)
> **Medical disclaimer:** Research and education only. Not medical advice. Epilepsy diagnosis, surgical planning, and treatment decisions require evaluation by qualified clinical teams.

---

## Overview

Tutorial 15 occupies a pivotal position in the Brainstorm analysis pipeline: it transforms a continuous electrophysiological recording into a structured collection of fixed-length, event-locked time segments (epochs or trials) that serve as the elementary unit for all subsequent trial-based analyses — averaging, source estimation, time-frequency decomposition, and functional connectivity estimation. The operation is more than a mechanical slice-and-save step. It is a compound transformation that simultaneously applies artifact projectors, estimates and removes per-channel DC offsets, propagates bad-segment information into trial-quality labels, and fixes the temporal parameters that determine frequency resolution, wavelet edge-effect extent, and noise covariance quality for all downstream analyses. Every design choice made at this stage — epoch duration, baseline interval, which projectors to apply, how to handle borderline trials — has cascading consequences that cannot be reversed without reimporting from the continuous raw file. This companion document explains the signal processing theory, mathematical foundations, and clinical implications behind those choices, with particular emphasis on how the principles change when the data come from SEEG recordings in epilepsy patients rather than the healthy-subject MEG auditory-oddball paradigm used in the tutorial itself.

---

## Mathematical Foundations

### DC Offset Removal (Baseline Correction)

**The problem:** Raw electrode recordings contain a slow, non-zero mean potential that reflects electrode offset potentials, amplifier drift, and reference-electrode asymmetries. This DC component inflates the zero-frequency spectral bin and introduces a stimulus-irrelevant mean shift that varies across epochs, distorting trial averages and biasing cross-channel coherence estimates at low frequencies.

**Mathematical formulation:**

For each channel independently:

```
F_corrected[ch, t] = F[ch, t] - mu_baseline[ch]

where:
  mu_baseline[ch] = (1 / N_baseline) * sum_{t = t_start}^{t_end} F[ch, t]
  N_baseline = number of samples in the baseline interval
```

| Variable | Definition | Units/Range |
|---|---|---|
| F[ch, t] | Raw signal amplitude at channel ch, time point t | Volts |
| F_corrected[ch, t] | Baseline-corrected amplitude | Volts |
| mu_baseline[ch] | Mean amplitude of channel ch across the baseline interval | Volts |
| t_start, t_end | Start and end sample indices of the baseline interval | Samples (e.g., -100 ms to -1.7 ms) |
| N_baseline | Number of time samples in the baseline interval | Integer |

**Derivation sketch:** The subtraction of a scalar mean is the first moment of the sample distribution. In the frequency domain, subtracting the temporal mean is equivalent to setting the DC (zero-frequency) Fourier coefficient to zero. This is a per-epoch, per-channel operation — the estimated mean differs for each epoch, making it a non-linear (data-dependent) transformation of the original signal. Unlike a high-pass filter (which uses a global frequency-domain kernel), baseline subtraction adapts to the local mean of each epoch. The operation is equivalent to fitting a constant (order-zero polynomial) to the baseline interval and subtracting the fitted value from the entire epoch.

**Interpretation:** After baseline correction, the pre-stimulus mean for every channel in every epoch is zero by construction. Deviations from zero in the post-stimulus period represent event-related amplitude changes relative to the pre-stimulus level. The validity of the baseline-as-reference assumption — that the pre-stimulus period reflects an undisturbed resting state — is the key assumption being made and the main point of failure in epilepsy data (see Limitations).

---

### SSP Projection Applied at Epoch Import

**The problem:** Continuous recordings contain large-amplitude artifact components (cardiac field artifact, blink artifact) whose spatial topographies are stable across the recording session. SSP (Signal Space Projection) removes these by orthogonal projection. Applying the projector at epoch import, rather than after, ensures that both the epoch data and the noise covariance matrix computed from that same data live in the same projected subspace — a requirement for mathematically consistent source estimation.

**Mathematical formulation:**

```
F_projected = P * F_raw

where:
  P = I - V * V^T   (orthogonal projector onto artifact-free subspace)
  V = [v_1, v_2, ..., v_k]  (matrix of k artifact topography vectors, each normalized)
  I = identity matrix [Nchannels x Nchannels]
```

| Variable | Definition | Units/Range |
|---|---|---|
| F_raw | Raw signal matrix [Nchannels x Ntime] | Volts |
| F_projected | Projected (artifact-removed) signal matrix | Volts |
| P | Orthogonal projection matrix [Nchannels x Nchannels] | Dimensionless |
| V | Matrix of artifact spatial topographies [Nchannels x k] | Dimensionless (unit vectors) |
| k | Number of artifact components removed | Integer (typically 1-5) |
| I | Identity matrix | Dimensionless |

**Derivation sketch:** V*V^T is the projection onto the k-dimensional subspace spanned by the artifact topographies. Subtracting this from the identity gives the projection onto the orthogonal complement — the subspace orthogonal to the artifacts. This is a rank-k reduction of the data's effective dimensionality. The key property is that V is computed from the continuous recording (capturing the full statistical structure of the artifact), but then applied to each epoch. Because projection is a linear operation, its result does not depend on whether it is applied before or after slicing the signal into epochs — but applying before epoching (to the continuous signal) ensures that the projector captures the full-recording statistics correctly.

**Interpretation:** After SSP projection, signal variance along the artifact topography directions is zeroed out. The sensor data effectively lives in an (Nchannels - k)-dimensional subspace. Any source estimation or connectivity measure applied after this step must account for the reduced dimensionality — in practice, Brainstorm's pipeline handles this automatically when the same projectors are consistently applied.

---

### Frequency Resolution as a Function of Epoch Length

**The problem:** Any spectral analysis (coherence, PLV, power spectrum, PDC) applied to epoched data is limited in frequency resolution by the epoch duration. This is a fundamental consequence of the Fourier uncertainty principle and determines whether low-frequency connectivity analyses are feasible.

**Mathematical formulation:**

```
delta_f = 1 / T_epoch

Minimum reliably estimated frequency ~ 2 to 3 * delta_f
```

| Variable | Definition | Units/Range |
|---|---|---|
| delta_f | Frequency resolution (bin width) of the DFT | Hz |
| T_epoch | Duration of the epoch in seconds | Seconds |

**Examples:**
- T = 0.6 s (this tutorial): delta_f = 1.67 Hz; minimum reliable frequency approximately 3-5 Hz (theta band and above only; delta band is inaccessible)
- T = 2.0 s: delta_f = 0.5 Hz; reliable from approximately 1-1.5 Hz upward
- T = 4.0 s: delta_f = 0.25 Hz; delta band accessible

**Derivation sketch:** The Discrete Fourier Transform of a signal of length N samples (duration T = N/fs) produces N/2 unique frequency bins spaced at 1/T Hz. The lowest non-DC frequency bin is 1/T. Spectral estimates at the lowest 2-3 bins are dominated by leakage and windowing effects; the practical lower bound is therefore approximately 2-3 times the bin width.

**Interpretation:** Epoch length is the single most important parameter controlling which frequency bands are accessible for spectral and connectivity analyses. The tutorial's 600 ms epoch is appropriate for auditory ERP analysis (which requires only time-domain resolution) but is inadequate for any connectivity or time-frequency analysis targeting frequencies below approximately 5 Hz.

---

### Morlet Wavelet Cone of Influence (Edge Effects)

**The problem:** Time-frequency analysis using Morlet wavelets produces unreliable estimates near the temporal boundaries of any finite signal. The region of unreliability (the cone of influence) must be identified and discarded before interpreting time-frequency maps.

**Mathematical formulation:**

```
T_edge = n_c / (2 * pi * f)

Approximate formula for tutorial context (n_c near 2*pi):
T_edge ≈ 1 / f
```

| Variable | Definition | Units/Range |
|---|---|---|
| T_edge | Duration of unreliable region from each signal edge | Seconds |
| n_c | Number of wavelet cycles (quality factor) | Dimensionless (Brainstorm default approximately 5-7) [UNCERTAIN: exact default not confirmed in Tutorial 15 source] |
| f | Center frequency of the Morlet wavelet | Hz |
| pi | Mathematical constant | Dimensionless |

**Examples by frequency:**
- f = 2 Hz, n_c = 7: T_edge ≈ 7/(2*pi*2) ≈ 0.56 s; a 600 ms epoch has zero reliable content at 2 Hz
- f = 5 Hz, n_c = 7: T_edge ≈ 7/(2*pi*5) ≈ 0.22 s; usable window in 600 ms epoch = 600 - 2*220 = 160 ms
- f = 80 Hz, n_c = 7: T_edge ≈ 14 ms; negligible for most epoch designs

**Derivation sketch:** The Morlet wavelet is a complex sinusoid multiplied by a Gaussian envelope of width sigma = n_c / (2*pi*f). The wavelet has non-negligible amplitude for approximately plus or minus 2-3 sigma from its center. When the wavelet is centered near the signal boundary, part of its support extends outside the available data, producing unreliable estimates. The cone of influence defines the region where the wavelet extends to the signal edge.

**Interpretation:** For any time-frequency analysis, discard the first and last T_edge seconds of the output at each frequency f before interpretation. For low-frequency analyses (< 10 Hz) with the tutorial's 600 ms epochs, almost the entire time-frequency map falls within the cone of influence and is unreliable. The practical solution is to import extended epochs (several times 1/f_min longer than the analysis window) and restrict analysis to the central portion after discarding edges.

---

### FIR Filter Edge Transients

**The problem:** FIR bandpass filters applied to finite-length signals produce output transients at both boundaries whose duration is proportional to the filter order. Epochs that are too short relative to the filter order will have their usable analysis window substantially shortened or eliminated.

**Mathematical formulation:**

```
T_transient ≈ N_taps / (2 * fs)

For a filter designed with the standard rule N_taps ≈ 3 * fs / f_low:
T_transient ≈ 3 / (2 * f_low) = 1.5 / f_low
```

| Variable | Definition | Units/Range |
|---|---|---|
| T_transient | Duration of edge transient from each boundary | Seconds |
| N_taps | Number of FIR filter coefficients (filter order + 1) | Integer |
| fs | Sampling rate | Hz |
| f_low | Low-frequency cutoff of the bandpass filter | Hz |

**Example:** A 4 Hz low-cutoff bandpass filter at fs = 600 Hz with N_taps = 3*600/4 = 450 taps has T_transient = 450/(2*600) = 0.375 s. For a 600 ms epoch, the usable window is 600 - 2*375 = -150 ms — negative, meaning there is NO usable signal after filtering. The epoch must be extended to at least 2*375 ms + analysis duration = 750 ms + analysis duration on each side.

**Interpretation:** For theta (4 Hz low cutoff) and lower bandpass filters applied post-import, the tutorial's 600 ms epochs are insufficient by more than the full epoch duration. Either import longer epochs with buffer, or apply filtering before epoching in the continuous recording pipeline.

---

### Leff (Effective Number of Averages) and Weighted Grand-Averaging

**The problem:** When combining averaged files across sessions or subjects, a naive mean-of-means gives equal weight to a file averaging 10 trials and a file averaging 200 trials. Leff tracks trial count to enable correct sample-size-weighted averaging.

**Mathematical formulation:**

```
Grand_average[ch, t] = sum_s(Leff_s * F_avg_s[ch, t]) / sum_s(Leff_s)

SEM_avg[ch, t] = SD_across_trials[ch, t] / sqrt(Leff)
```

| Variable | Definition | Units/Range |
|---|---|---|
| Grand_average[ch, t] | Weighted average across sessions s | Volts |
| F_avg_s[ch, t] | Averaged waveform for session s | Volts |
| Leff_s | Effective number of trials in session s | Integer (>= 1) |
| SEM_avg | Standard error of the mean of the average | Volts |
| SD_across_trials | Standard deviation across trials | Volts |

**Interpretation:** For a single-trial epoch, Leff = 1. For an averaged file from 80 good trials, Leff = 80. In grand-averaging across sessions, each session's contribution is weighted by its Leff relative to the total. This is mathematically equivalent to pooling all individual trials from all sessions and averaging. Leff also enables computing the SEM and confidence intervals of averaged waveforms without retaining all individual trials.

---

## Signal Processing Concepts

### Epoch Design Trade-offs

The epoch duration is constrained simultaneously by multiple competing requirements that cannot all be satisfied by the same length. A researcher must explicitly prioritize:

| Constraint | Implication for epoch length | Notes |
|---|---|---|
| ISI (inter-stimulus interval) | Maximum length bounded by min(ISI) | Prevents contamination from adjacent stimuli |
| DC offset estimation stability | Longer baseline preferred | At 600 Hz, 100 ms gives 60 samples; 200 ms gives 120 |
| Low-frequency spectral resolution | Longer epochs required | delta_f = 1/T; theta needs >2 s, delta needs >4 s |
| Morlet wavelet edge avoidance | Buffer = 1/f_min on each side | 4 Hz: add 250 ms each side; 2 Hz: add 500 ms each side |
| FIR filter transient avoidance | Buffer = 1.5/f_low on each side | 4 Hz low cutoff: add 375 ms each side |
| Noise covariance conditioning | Sufficient baseline samples per trial | 5*Nchannels samples minimum [UNCERTAIN: heuristic, not universal] |
| File storage and memory | Shorter preferred | Long SEEG epochs with 200 contacts are large |
| Interictal spike avoidance in baseline | Shorter baseline preferred | High-rate IED patients: longer baseline risks contamination |

**Practical approach for most ERP analyses:** import with a buffer (e.g., 500 ms) on each side beyond the analysis window; apply filtering in the continuous pipeline; analyze only the central window. Brainstorm supports this pattern.

---

### Bad Trial Architecture in Brainstorm

Brainstorm's two-level quality labeling system separates channel quality (ChannelFlag inside each data_*.mat file) from trial quality (BadTrials list in brainstormstudy.mat at the folder level). This distinction has practical and principled motivations.

**Channel level (ChannelFlag):** Indicates whether a specific channel is good (1) or bad (-1) in a given epoch. This allows per-epoch, per-channel marking without modifying the signal data. A channel may be good in most trials but bad in trials where it experienced a transient pop or noise burst.

**Trial level (BadTrials in brainstormstudy.mat):** Indicates whether an entire trial should be excluded from analyses. This is a metadata operation — the original data_*.mat file is never modified. Marking a trial bad or re-accepting it is simply updating the cell array in brainstormstudy.mat. This design enables non-destructive trial rejection, supports multi-rater reliability studies, and allows different rejection criteria to be applied for different analysis purposes without reimporting data.

**Scripting implication:** Custom MATLAB scripts that directly load data_*.mat files and process them bypass the bad trial list. The correct scripting workflow is: (1) load brainstormstudy.mat to retrieve BadTrials; (2) filter the trial file list to exclude bad trials; (3) load and process only the good trials. Brainstorm's own API functions (bst_process) handle this automatically.

---

### Raster Plot as a Stationarity Diagnostic

The raster plot (Display as image) renders all trials for one channel as a 2D color image with trials on the vertical axis and time on the horizontal axis. Beyond its role as a visual QC tool, the raster plot is a direct diagnostic for the stationarity assumption required by most connectivity measures.

**Patterns and their interpretations:**

| Raster pattern | Signal interpretation | Action |
|---|---|---|
| Horizontal bright/dark band | Single-trial amplitude outlier | Reject that trial |
| Vertical band at t=0 | Event-locked electrical artifact (stimulus artifact) | Check trigger isolation |
| Vertical band in baseline | Stimulus-unrelated electrical interference | Identify source; notch filter |
| Diagonal trend / amplitude drift | Non-stationarity across session | Split into early/late blocks |
| Random speckle in baseline | Gaussian noise — expected | No action |
| Structured pattern in baseline | Baseline contamination | Inspect individual trials |

For connectivity analyses using PLV or coherence, systematic trial-to-trial amplitude variation (visible as diagonal gradients in the raster) indicates that the phase and amplitude statistics change across trials, violating the stationarity assumption. Aggregating such trials into a single connectivity estimate mixes different network states.

---

## Brainstorm Implementation Details

**Internal data structure for imported epochs (`data_*.mat`):**

| Field | Type | Description |
|---|---|---|
| F | [Nchannels x Ntime] double | Signal amplitudes in Volts (channel-major order) |
| Time | [1 x Ntime] double | Time vector in seconds (e.g., -0.1 to 0.5 at 1/fs spacing) |
| ChannelFlag | [Nchannels x 1] int8 | Per-channel quality: 1 = good, -1 = bad |
| Events | struct array | Event markers occurring within this epoch's time window |
| Leff | scalar double | Effective number of averages (1 for single trial) |
| DataType | string | 'recordings' for sensor-level data |
| History | cell array | Audit log of all operations applied to this file |

**brainstormstudy.mat** (one per epoch folder): Contains a `BadTrials` cell array of relative filenames of all trials marked bad. This file also contains study-level metadata including creation date and protocol information.

**Application order within epoch import (Brainstorm-specific):**
1. Read continuous recording into memory
2. Apply active SSP/ICA projectors (F_projected = P * F_raw)
3. Slice into epoch windows at each event marker
4. Apply DC offset removal (subtract baseline mean per channel per epoch)
5. Mark epochs overlapping with bad segments as bad in brainstormstudy.mat

This order is significant: SSP projection is applied before epoching, meaning projectors see the full continuous signal statistics (correct). DC offset is applied after epoching, meaning the baseline mean is epoch-specific (also correct — a global baseline subtraction would not serve the same purpose).

**Unit conventions:** All EEG/SEEG data in F are stored in Volts. For display, multiply by 1e6 for microvolts. Typical amplitude ranges in the F matrix: scalp EEG (10-100 microvolts = 1e-5 to 1e-4 V); bipolar SEEG (50-3000 microvolts = 5e-5 to 3e-3 V); MEG (10-500 fT = 1e-14 to 5e-13 T).

**Pipeline scripting note (Tutorial 28):** When scripting epoch import, the `bst_process('CallProcess', 'process_import_data_event', ...)` call accepts epoch time window, event names, SSP application flag, and DC offset parameters as named arguments. The resulting epoch files are automatically registered in the database. Custom loops that call `load()` directly on raw `.mat` files bypass Brainstorm's database integrity checks and should be used only for read operations, never for modifying or creating files.

---

## Limitations and Assumptions

### DC Offset Removal

| Assumption | What it means | When it breaks |
|---|---|---|
| Baseline is pre-event | The period before the event marker contains no event-related activity | Fails for IED-triggered epochs where pre-spike activity may reflect epileptic build-up |
| Baseline is stationary | The mean during the baseline interval reflects the true resting-state mean | Fails when a spike or artifact occurs within the baseline window |
| Baseline is sufficiently long | Enough samples to estimate a stable mean | Short baselines (< 50 ms) at low sampling rates yield noisy estimates |
| Baseline mean applies to full epoch | Subtracting one constant corrects the entire epoch | Fails when there is a slow drift (non-stationary mean); high-pass filtering is a better solution for slow drifts |

**What to do when assumptions break:** For IED-triggered epochs, use a baseline period remote from the spike (e.g., -500 to -200 ms) or use no baseline subtraction and compare conditions without DC correction. For high-rate-IED patients, inspect each baseline visually or use automated detection to flag baseline-contaminated trials.

### SSP Projectors

| Assumption | What it means | When it breaks |
|---|---|---|
| Artifact topography is stable | The same spatial pattern represents the artifact in all epochs | Breaks when artifact source changes location (e.g., different head position for cardiac artifact) |
| Artifact topography does not overlap neural signals of interest | The projection removes only artifact, not signal | Breaks when frontal IEDs have similar topography to blink artifact on scalp EEG |
| k projector components are sufficient | All artifact variance is captured by k topographies | Breaks when artifact has multiple topographic components |

**What to do when assumptions break:** For epilepsy data with frontal IEDs, inspect the SSP topographies against known IED topographies before applying. Consider ICA with careful component inspection as an alternative that allows component-by-component assessment.

### Epoch Length and Frequency Analysis

| Assumption | What it means | When it breaks |
|---|---|---|
| Epoch is long enough for analysis bandwidth | The epoch duration supports spectral estimation at the target frequencies | Breaks when analyzing delta/theta with 600 ms epochs |
| Buffer regions account for edge effects | Enough extra time is included to discard the cone of influence | Breaks when epoch length equals or is less than 2 * T_edge at the target frequency |
| ISI is known and sufficient | Epoch does not overlap with adjacent stimulus response | Breaks for jittered ISI designs with short minimum ISI |

**What to do when assumptions break:** Extend epoch window with buffer time before and after the analysis window. If ISI is too short, the analysis frequency range must be restricted to bands compatible with the available epoch length.

### Trial Count and Statistical Power

| Assumption | What it means | When it breaks |
|---|---|---|
| Sufficient trials for reliable average | ERP estimate converges with N trials | Average from < 20-30 trials has high variance and poor SNR |
| Sufficient trials for reliable connectivity | PLV, coherence estimates are stable | PLV has positive bias ~ 1/sqrt(N); coherence variance ~ 1/N_trials |
| Trials are homogeneous | All accepted trials represent the same brain state | Breaks when trials span different vigilance states, medication levels, or pre/post-ictal periods |

**What to do when assumptions break:** Report trial counts per condition. Apply statistical thresholding (permutation tests) for connectivity measures at small N. Stratify trials by relevant state variables (vigilance, medication, time from last seizure).

---

## Comparison with Alternatives

### Epoch Import vs. Continuous Segment Analysis

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Event-locked epoching (this tutorial) | Fixed temporal reference; enables ERP averaging; standard for evoked paradigms | Requires discrete events; epoch length fixed at import; poor for non-stationary phenomena | Evoked potential studies; IED-triggered analysis; CCEP analysis |
| Continuous segment analysis | Captures full signal dynamics; no event required; supports resting-state connectivity | No temporal reference; no single-trial averaging; harder to reject epochs systematically | Resting-state connectivity; ictal analysis; background activity characterization |
| Sliding-window epochs | Provides temporal resolution of connectivity changes; no event required | Window length/overlap choice is arbitrary; multiple comparisons; stationarity issues | Dynamic functional connectivity; tracking connectivity changes during seizure evolution |
| Overlapping epochs with Welch averaging | Reduces spectral estimate variance | Introduces between-window correlations; no single-trial structure | Power spectral analysis over long recordings |

### DC Offset Removal vs. High-Pass Filtering

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Baseline subtraction (this tutorial) | Epoch-specific; removes epoch-level mean without distorting within-epoch dynamics | Does not remove slow drifts; baseline contamination introduces errors; non-linear (data-dependent) | Standard ERP analysis with well-defined pre-stimulus baseline |
| High-pass filtering (e.g., > 0.1 Hz) | Removes all slow drifts globally; linear operation; no baseline assumption | Applied to continuous data (before epoching); distorts low-frequency signal; increases edge effects | Connectivity analyses; resting-state data; data without a defined baseline period |
| Both combined | Best of both: filter removes slow drifts; subtraction removes residual per-epoch offset | Extra processing step; over-filtering if both are aggressive | Recommended for most ERP+connectivity pipelines |

### Manual Trial Rejection vs. Automated Rejection

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Manual review (this tutorial) | Catches morphologically unusual artifacts; context-sensitive; sensitive to pathological signals | Does not scale to thousands of trials; inter-rater variability; time-consuming | Small datasets; clinical research where every trial matters |
| Amplitude threshold rejection | Fast; reproducible; scriptable | Rejects trials based on amplitude alone; pathological high-amplitude signals (IEDs) get rejected incorrectly | Large datasets; healthy subjects; when IED contamination is not the issue |
| Variance-based / z-score rejection | Identifies statistical outliers across the trial distribution | Assumes Gaussian distribution of trial variances | Intermediate datasets; supplement to manual review |
| FASTER / muscle artifact detection | Targeted at specific artifact types | Requires validation on each dataset type | MEG/EEG with muscle artifact; high trial counts |

---

## Epilepsy Research Applications

All content in this section is for research and education only. Not medical advice. Clinical decisions require qualified epileptologists and neurosurgeons.

### Interictal Epileptiform Discharge (IED) Triggered Epoching

IEDs serve as endogenous events around which epochs are centered, replacing the external stimulus of cognitive paradigms. The event marker is placed at the spike peak (or rise phase onset) of the discharge on the channel showing the earliest involvement. Key methodological differences from stimulus-triggered epoching:

- **Baseline logic is inverted**: there is no stimulus-free pre-event baseline. The period before an IED may contain the electrographic build-up of the discharge. A baseline window of -500 to -200 ms (well before the spike) is more appropriate than the 100 ms immediately before the spike.
- **Rejection criteria differ**: IED-triggered epochs should NOT be rejected because they contain epileptiform activity — that is the signal of interest. Rejection applies to muscle artifact, cardiac artifact, and electrode noise contaminating the epoch, not to the IED itself.
- **Epoch windows for different goals**: spike morphology (-200 to +500 ms); slow-wave analysis (-200 to +1500 ms or longer); network propagation (-200 to +300 ms, with focus on inter-contact latency differences); HFO co-occurrence analysis (short epoch, high sampling rate, centered on spike).

Electric Source Imaging (ESI) of IED-triggered averages localizes the irritative zone and provides concordant localization with the clinical SOZ in approximately 70-90% of TLE cases and 50-70% of neocortical focal epilepsy cases in published research series. [CITATION NEEDED: comprehensive ESI meta-analysis; see Michel & Brunet reviews for overview]. These statistics reflect expert centers and research populations; individual results vary substantially with data quality and IED selection.

### Seizure-Locked (Ictal) Epoching

Ictal data presents fundamental challenges for standard epoching frameworks:

- **Non-stationarity**: seizures are state transitions, not stationary signals. Spectral and connectivity analyses that assume stationarity are violated. Sliding-window approaches with short windows (and explicit acknowledgment of non-stationarity) are more appropriate.
- **Variable duration**: seizures range from seconds to minutes. Fixed-length epochs must accommodate the full seizure within the window, or the analysis must accept that many epochs are truncated. This is often managed as continuous segment analysis rather than trial averaging.
- **Onset marker subjectivity**: SEEG seizure onset is defined by the reviewing epileptologist and may be the first electrographic change, the first sustained rhythmic discharge, or the first low-voltage fast activity. Inter-rater variability in seizure onset marking is an active methodological challenge in the field. [EXPERT NOTE: this variability directly propagates to uncertainty in any seizure-onset-triggered connectivity estimate]

### Cortico-Cortical Evoked Potential (CCEP) Epoching (SEEG Phase II)

Single-pulse electrical stimulation (SPES) delivered through SEEG electrode pairs evokes cortico-cortical evoked potentials (CCEPs) at remote contacts. The epoching design mirrors the tutorial's auditory oddball setup:

- Epoch window: typically -100 to +500 ms (N1 response: 10-50 ms; N2 response: 100-300 ms; delayed propagation: up to +1000 ms)
- Key difference: the stimulation artifact saturates the amplifier for 5-50 ms post-pulse. This saturated window must be excised or interpolated before analysis. [CONTENT GAP: Brainstorm does not provide a dedicated stimulation artifact removal tool as of this tutorial's documentation; external approaches are required]
- [CITATION NEEDED: Valentin et al., CCEP methodology; Keller et al., SPES/CCEP and seizure onset zone concordance]

### High-Frequency Oscillation (HFO) Analysis

HFOs (ripples 80-250 Hz; fast ripples 250-500 Hz) require epoch designs that differ from ERP paradigms:

- Sampling rate: minimum 1000 Hz for ripples; minimum 2000 Hz for fast ripples
- Epoch length: relatively short epochs (200-1000 ms) are adequate because edge effects at 80-500 Hz are negligible (< 15 ms)
- Filtering: hardware anti-aliasing filters must preserve bandwidth to at least 500 Hz; verify hardware specifications before planning HFO analysis
- IED-triggered HFO analysis: epochs centered on IED peaks with high-frequency bandpass filtering (80-250 Hz for ripples) applied after import

Research suggests HFO rate and spatial distribution in interictal SEEG may correlate with the seizure onset zone and with post-surgical outcome in some series. [CITATION NEEDED: Zijlmans et al., HFO review; Frauscher et al., HFO clinical validation; van 't Klooster et al., HFO resection outcome]. HFO analysis remains investigational and is not a validated clinical standard.

### Transient Cognitive Impairment (TCI) Studies

IEDs briefly suppress cognitive performance — a well-established phenomenon studied by aligning IED markers with behavioral response data from cognitive tasks. The epoching design requires precise IED timestamps aligned to behavioral event timestamps. For Brainstorm-based TCI studies, the IED event markers are imported alongside the behavioral task events, and both are used to define epochs around the cognitive trial with and without concurrent IED. [CITATION NEEDED: Binnie et al., TCI methodology and clinical relevance]

---

## Connectivity Analysis Integration

Epoching is the entry point for all trial-based functional connectivity analyses. The choices made at this stage propagate directly to connectivity quality:

**Frequency resolution (delta_f = 1/T_epoch):** The epoch duration defines the lowest accessible frequency for Fourier-based connectivity measures (coherence, PLV, PDC, DTF). Connectivity analyses targeting delta or theta bands require epochs substantially longer than the 600 ms tutorial example.

**PLV positive bias:** Phase Locking Value under the null hypothesis has expected value approximately 1/sqrt(N_trials). For N = 20 trials, spurious PLV ~ 0.22. For N = 100, ~ 0.10. Statistical thresholding via permutation testing (or at minimum comparison to the theoretical null distribution) is mandatory. Trial count determined at the epoching stage directly governs this bias.

**Connectivity matrix construction:** Each epoch's F matrix [Nchannels x Ntime] is the input to pairwise connectivity computation. For N channels, there are N*(N-1)/2 unique channel pairs, producing a symmetric connectivity matrix C [N x N] whose elements C(i,j) are the connectivity measure values. This matrix is the adjacency matrix of the functional brain network graph. Nodes are channels (or source-level parcels after source estimation); edges are connectivity weights. Graph-theoretic metrics (degree, betweenness centrality, clustering coefficient, path length) are derived from this matrix after thresholding. The quality of the graph metrics depends entirely on the quality of the connectivity matrix, which in turn depends on the epoch design, trial count, and artifact rejection decisions made in this tutorial.

**Trial averaging vs. connectivity averaging:** ERP averaging (Tutorial 16) takes the mean of F[ch, t] across trials to produce a phase-locked response estimate. Connectivity estimation takes pairwise phase or amplitude relationships within each trial and averages those relationships across trials. These are complementary, not equivalent. Averaging F first and then computing connectivity from the average is incorrect for phase-based connectivity measures (it would compute connectivity between scalp-average waveforms, not between brain regions). Connectivity must be estimated at the single-trial or trial-window level and then averaged.

**MVAR model estimation (Granger causality, PDC):** Multivariate autoregressive models require sufficient time samples for reliable coefficient estimation. For N_trials epochs of length T at sampling rate fs, the total sample count for model fitting is N_trials * T * fs (if epochs are concatenated, with stationarity across trials assumed). For the tutorial's 600 ms epochs at 600 Hz: 200 trials provides 200 * 0.6 * 600 = 72,000 samples, which supports MVAR model fitting for systems with up to approximately 50-100 channels at typical model orders (5-20 lags). For SEEG with 200 contacts, this may be marginal.

---

## Learning Path

**To understand this more deeply:**

- Study: Convolution theorem and its implications for finite-length signals (any digital signal processing textbook)
- Study: The sampling theorem, aliasing, and Nyquist frequency as prerequisites for understanding sampling rate constraints in HFO analysis
- Read: Makeig S, Debener S, Onton J, Delorme A (2004). Mining event-related brain dynamics. Trends in Cognitive Sciences. — For the conceptual framework of trial-based EEG analysis
- Read: Cohen MX (2014). Analyzing Neural Time Series Data. MIT Press. — Comprehensive coverage of DC offset, filtering, Morlet wavelets, and PLV with worked examples
- Read: Nunez PL, Srinivasan R (2006). Electric Fields of the Brain. Oxford University Press. — For the physics of volume conduction and reference electrode effects on connectivity
- Read: Bartolomei F, Chauvel P, Wendling F (2008). Epileptogenicity of brain structures in human temporal lobe epilepsy: a quantified study from intracerebral EEG. Brain. — For clinical context of SEEG epoching in epilepsy [CITATION NEEDED: verify full reference]
- Read: Michel CM, Brunet D (2019). EEG Source Imaging: A Practical Review of the Analysis Steps. Frontiers in Neurology. — For the pathway from epoched data to source estimation
- Practice: Implement DC offset removal manually in MATLAB on a single data_*.mat file and verify it matches the Brainstorm GUI output
- Practice: Vary epoch length from 200 ms to 4000 ms on the same dataset and plot frequency resolution and Morlet edge effect extent as functions of epoch length

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Epoch | signal | A fixed-length time segment extracted from a continuous electrophysiological recording, centered on a specific event marker. Epochs are the fundamental unit of trial-based EEG/MEG/SEEG analysis. The three defining parameters are event time, pre-event offset (negative), and post-event offset (positive). | Trial, ISI, DC offset removal, event marker | beginner |
| Trial | signal | Synonym for epoch in the context of event-related paradigms; one instance of a repeated stimulus-response observation extracted from a continuous recording. | Epoch, averaging, trial rejection | beginner |
| DC offset removal | algorithm | Per-epoch, per-channel subtraction of the mean signal amplitude across a designated baseline interval from all time points in that epoch. Removes electrode offset potentials and slow drifts that produce non-zero pre-stimulus signal. Mathematically equivalent to zeroing the DC Fourier coefficient within the epoch. | Baseline correction, high-pass filtering, epoch | beginner |
| Baseline interval | signal | The pre-event time window used to estimate the mean signal level for DC offset removal. Typically a short pre-stimulus period (e.g., -100 to 0 ms). The key assumption is that this interval contains no event-related neural activity — an assumption that is frequently violated in epilepsy data. | DC offset removal, baseline contamination, IED | beginner |
| Leff (effective number of averages) | statistics | A scalar field in every Brainstorm epoch and average file recording how many trials contributed to the waveform. Single-trial epochs have Leff = 1; averaged files have Leff = N_trials. Enables correct sample-size-weighted grand averaging across sessions and subjects, and supports standard error computation as SEM = SD / sqrt(Leff). | Averaging, grand average, weighted average | intermediate |
| ISI (inter-stimulus interval) | signal | The elapsed time between the onset of successive stimuli in an experimental paradigm. Constrains the maximum useful post-stimulus epoch duration: epochs longer than the minimum ISI risk contamination by activity evoked by the next stimulus. In epilepsy research, interictal spike ISI is biologically determined by discharge rate rather than experimental design. | Epoch, event marker, trial design | beginner |
| Edge effect | algorithm | Unreliable output produced by a filter, wavelet, or transform at the temporal boundaries of a finite-length signal, arising because the filter's impulse response extends beyond the available data. For FIR filters, extent is approximately N_taps/(2*fs) seconds from each boundary. For Morlet wavelets, extent is n_c/(2*pi*f) seconds at frequency f. Must be accounted for by including buffer time around the analysis window. | Morlet wavelet, FIR filter, cone of influence, epoch length | intermediate |
| Morlet wavelet cone of influence | algorithm | The time-frequency region in which a Morlet wavelet estimate is unreliable due to proximity to signal boundaries. At center frequency f with n_c cycles, extends approximately n_c/(2*pi*f) seconds from each signal edge. All time-frequency estimates within this region must be excluded from analysis. Critical for low-frequency analyses (< 10 Hz) where the cone is large relative to typical epoch lengths. | Edge effect, Morlet wavelet, time-frequency analysis, epoch length | intermediate |
| ChannelFlag | format | A per-channel indicator vector [Nchannels x 1] stored in each Brainstorm data_*.mat file. Values: 1 = good channel, -1 = bad channel. Reflects channel quality at the time of import or as modified by bad channel marking. Distinct from bad trial status, which is stored separately in brainstormstudy.mat. | BadTrials, data_*.mat, channel quality | beginner |
| BadTrials | format | A cell array stored in brainstormstudy.mat (one per epoch folder in Brainstorm) listing the filenames of all trials marked bad. Stored at the folder level, not within individual trial files, enabling non-destructive trial rejection and restoration. Custom MATLAB scripts must explicitly load brainstormstudy.mat to identify and exclude bad trials. | ChannelFlag, trial rejection, brainstormstudy.mat, Leff | intermediate |
| Butterfly view | visualization | A display mode in Brainstorm (and other EEG/MEG tools) where all channel waveforms are superimposed on the same amplitude axis. Enables rapid visual identification of amplitude outliers, temporal artifacts, and channels with anomalous morphology across the full sensor array. The primary mode for manual trial rejection. | Trial rejection, raster plot, artifact review | beginner |
| Raster plot | visualization | A 2D color image representing all trials for a single sensor, with trials on the vertical axis and time on the horizontal axis. Each pixel encodes instantaneous signal amplitude for one trial at one time point. Reveals patterns of trial-to-trial variability, systematic artifacts, non-stationarity, and habituation effects that are invisible in individual trial inspection or trial averages. | Butterfly view, trial stationarity, PLV, connectivity | intermediate |
| SSP (Signal Space Projection) | algorithm | A linear spatial filter that removes specified artifact components from sensor data by orthogonal projection. Defined by artifact topography vectors V; the projection operator is P = I - V*V^T, which zeros out signal variance along the artifact directions. Applied to the continuous recording before epoching in Brainstorm to ensure consistency between projected epoch data and noise covariance estimation. | ICA, artifact removal, epoch import, noise covariance | intermediate |
| Interictal epileptiform discharge (IED) | clinical | A transient, paroxysmal electrographic event between seizures, typically appearing as a sharp wave or spike followed by a slow wave. IEDs are used as event markers for triggered epoching in epilepsy research. The spike-triggered average of SEEG/EEG across many IEDs reveals the spatial distribution of the irritative zone. Clinically identified by qualified neurophysiologists. | Irritative zone, spike-triggered averaging, SEEG, ESI | intermediate |
| Cortico-cortical evoked potential (CCEP) | clinical | The electrophysiological response at remote cortical sites following single-pulse electrical stimulation (SPES) through SEEG electrode pairs. CCEPs are studied to map cortico-cortical connectivity during Phase II pre-surgical evaluation. Epoch design for CCEPs mirrors standard ERP paradigms but requires stimulation artifact management. Research and education only. | SEEG, SPES, Phase II evaluation, epoch, connectivity | advanced |
| Frequency resolution | signal | The width of each frequency bin in the discrete Fourier transform, equal to delta_f = 1/T_epoch where T_epoch is the epoch duration in seconds. Determines the minimum frequency that can be reliably estimated from epoched data. A 600 ms epoch provides approximately 1.67 Hz resolution and cannot support reliable delta-band analyses. | Epoch length, DFT, connectivity, coherence | intermediate |
| IED-triggered epoching | clinical | A variant of event-related epoching in which interictal epileptiform discharges serve as the event markers rather than external experimental stimuli. Requires different baseline logic (pre-spike period may contain epileptic build-up), different trial rejection criteria (high amplitude is signal not artifact), and different epoch length constraints (must capture spike, wave, and post-discharge period). Research and education only. | IED, spike-triggered averaging, SEEG, irritative zone | advanced |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 15 — Import Epochs](https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching)_
