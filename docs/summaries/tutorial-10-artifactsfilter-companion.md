# Technical Companion: Tutorial 10 — Power Spectrum and Frequency Filters

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Fourier analysis and the frequency domain, basic digital signal processing (filters, convolution), MEG/EEG recording principles, familiarity with Brainstorm protocol structure (Tutorials 1–9)
> **Source:** [Brainstorm Tutorial 10 — ArtifactsFilter](https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter)
> **Medical disclaimer:** Research and education only. Not medical advice. All statements about epilepsy, high-frequency oscillations, and presurgical evaluation are for research and educational purposes only. Clinical decisions require qualified neurologists, epileptologists, and neurosurgeons.

---

## Overview

Tutorial 10 introduces two foundational signal processing operations that are prerequisite for every serious MEG and EEG analysis pipeline: quantitative spectral characterization of raw recordings using Power Spectral Density (PSD) estimation, and targeted removal of technical noise using digital filters. The tutorial demonstrates these operations on a CTF MEG dataset, but the principles apply without modification to scalp EEG and SEEG depth electrode recordings. The tutorial's five-step structure encodes a diagnostic-then-intervene philosophy: the analyst computes the PSD to determine empirically which artifact frequencies are present, selects and applies a notch filter that removes only those frequencies, verifies the result spectrally, and then cleans the database. Filters are irreversible transformations — they destroy information at the frequencies they attenuate — and the tutorial's emphasis on pre-filter inspection and post-filter verification reflects this irreversibility. For epilepsy research, where meaningful neural signals (interictal spikes, ripples, fast ripples) coexist with broadband and narrowband technical artifacts in the same frequency bands, filter design and verification are not optional quality control steps but core analytical decisions with direct consequences for downstream connectivity analysis, source estimation, and high-frequency oscillation (HFO) detection.

---

## Mathematical Foundations

### Power Spectral Density: Welch's Method

**The problem:** A single-segment periodogram (the squared magnitude of the FFT of the entire recording) provides a PSD estimate that is highly variable: at each frequency, the estimate has the same standard deviation as its mean, regardless of how long the recording is. This is because the recording is a single realization of a stochastic process. Welch's method reduces this variance by dividing the signal into overlapping segments, estimating the periodogram of each segment, and averaging.

**Mathematical formulation:**

```
P(f) = (1/K) * sum_{k=1}^{K} | FFT( w * x_k ) |^2 / ( fs * sum(w^2) )
```

| Variable | Definition | Units/Range |
|---|---|---|
| P(f) | Power spectral density estimate at frequency f | U²/Hz (physical units, e.g., T²/Hz for MEG) |
| K | Number of overlapping segments averaged | Integer ≥ 1 |
| x_k | k-th segment of the time series, length N samples | Same units as raw signal |
| w | Tapering window (Hamming in Brainstorm), length N | Dimensionless, 0–1 |
| fs | Sampling frequency | Hz |
| FFT | Discrete Fourier Transform of the windowed segment | Complex |
| sum(w²) | Window normalization factor | Dimensionless |

**Derivation sketch:** The Welch estimator is derived from the periodogram, defined for a single segment as |FFT(x)|² / (N * fs). Tapering with window w suppresses spectral leakage (see Spectral Leakage section below) but reduces amplitude by the window's coherent gain factor. The normalization fs * sum(w²) corrects for this gain reduction, ensuring that the estimated PSD integrates to the true signal variance. Averaging K independent periodograms reduces the variance by a factor of K. With 50% overlap, consecutive segments are not independent (each shares half its samples with the next), so the effective variance reduction is approximately K/1.5 rather than K for a Hamming window — see Harris (1978) for a full analysis. [CITATION NEEDED: Harris FJ (1978). On the use of windows for harmonic analysis with the discrete Fourier transform. Proceedings of the IEEE 66(1):51–83.]

**Interpretation:** The output P(f) in U²/Hz expresses how much signal power (variance) per unit frequency is present at each frequency. Integrating P(f) across a frequency band [f1, f2] gives the band-limited signal power in that band. Neural signals have a 1/f (pink noise) background, meaning P(f) decreases approximately as f^(-beta) with beta ∈ [1, 3] for cortical signals. Any deviation from this background — a sharp peak, a plateau, a broadband elevation — indicates a non-neural contributor.

**Frequency resolution:**

```
delta_f = fs / 2^nextpow2( N_window )
```

| Variable | Definition | Units/Range |
|---|---|---|
| delta_f | Frequency resolution (bin spacing) | Hz |
| fs | Sampling frequency | Hz |
| N_window | Number of samples in one Welch segment = window_duration × fs | Samples |
| nextpow2 | Next power of 2 greater than or equal to the argument | Integer |

For the tutorial parameters (4 s window, 600 Hz sampling): N_window = 4 × 600 = 2400 samples; nextpow2(2400) = 4096; delta_f = 600 / 4096 ≈ 0.1465 Hz. This resolution is sufficient to separate the 60, 120, and 180 Hz powerline harmonics and to resolve standard EEG bands, but may be too coarse for fine-grained HFO connectivity analyses requiring sub-Hz frequency precision.

**Tradeoff:** Increasing window duration (longer N_window) improves delta_f (finer resolution) but reduces K (fewer segments averaged), increasing PSD variance. Decreasing N_window reduces variance but coarsens frequency resolution. The 4 s / 50% overlap setting is a conventional balance appropriate for neural data in the 0.1–200 Hz range.

---

### The Hamming Window and Spectral Leakage

**The problem:** When computing the FFT of a finite segment cut from a continuous signal, the signal at the segment boundaries is generally non-zero. The FFT implicitly assumes the segment repeats periodically; if the boundary values do not match, the discontinuity introduces power at all frequencies (leakage), obscuring weak narrowband peaks adjacent to strong ones.

**Mathematical formulation:**

```
w(n) = 0.54 - 0.46 * cos( 2*pi*n / (N-1) ),  n = 0, 1, ..., N-1
```

| Variable | Definition | Units/Range |
|---|---|---|
| w(n) | Hamming window value at sample n | Dimensionless, 0–1 |
| N | Segment length in samples | Integer |
| n | Sample index | 0 to N-1 |

**Interpretation:** The Hamming window tapers the segment amplitude smoothly to near-zero at both endpoints, eliminating the boundary discontinuity that causes leakage. The tradeoff is slightly reduced effective bandwidth (the taper broadens the main spectral lobe by approximately 8 / (N × dt) Hz) and a small reduction in amplitude (coherent gain ≈ 0.54). The Hamming window provides approximately 43 dB of sidelobe suppression relative to a rectangular window — adequate for most neural PSD work. For applications requiring resolution of very closely spaced spectral peaks (e.g., two powerline sources at slightly different frequencies in SEEG), multitaper methods using Slepian (DPSS) windows provide superior frequency concentration at the cost of modest spectral smoothing. [CITATION NEEDED: Thomson DJ (1982). Spectrum estimation and harmonic analysis. Proceedings of the IEEE 70(9):1055–1096.]

---

### IIR Notch Filter: Design and Zero-Phase Application

**The problem:** The AC power supply at 60 Hz (North America) or 50 Hz (Europe), together with nonlinear electrical loads (fluorescent ballasts, switching supplies), contaminates MEG/EEG recordings with a sinusoidal signal at the supply frequency and integer harmonics. This contamination must be removed without affecting adjacent frequencies.

**Mathematical formulation (second-order IIR band-stop):**

The transfer function of a second-order IIR notch filter is:

```
H(z) = ( 1 - 2*cos(omega_0)*z^{-1} + z^{-2} ) / ( 1 - 2*r*cos(omega_0)*z^{-1} + r^2*z^{-2} )
```

| Variable | Definition | Units/Range |
|---|---|---|
| H(z) | Z-domain transfer function of the notch filter | Dimensionless |
| omega_0 | Notch frequency in radians per sample = 2*pi*f_notch/fs | Radians, 0–pi |
| f_notch | Target notch frequency | Hz (60, 120, 180 Hz in tutorial) |
| r | Pole radius controlling notch bandwidth; r = 1 - pi*BW/fs | Dimensionless, 0 < r < 1 |
| BW | 3-dB notch bandwidth | Hz (2 Hz in tutorial) |
| z | Z-transform variable | Complex |

**Derivation sketch:** The numerator zeros are placed at z = exp(±j*omega_0) (exactly on the unit circle at the notch frequency), ensuring perfect attenuation at that frequency. The denominator poles are placed at z = r*exp(±j*omega_0), just inside the unit circle. The bandwidth of the notch is controlled by r: as r → 1, the poles approach the zeros and the notch narrows; r = 1 - pi*BW/fs gives the 3-dB bandwidth BW. Reference: Mitra PP and Kuo B (2006). Digital Signal Processing. McGraw-Hill.

**Zero-phase implementation (filtfilt):**

```
y_fwd = filter( H, 1, x )          % forward pass — introduces phase delay tau(f)
y_out = filter( H, 1, flip(y_fwd) ) % backward pass on reversed signal — cancels tau(f)
y_out = flip( y_out )               % re-reverse
```

The net phase response of the forward-backward combination is zero at all frequencies: the frequency-dependent group delay introduced by the forward pass is exactly cancelled by the backward pass. Brainstorm applies this using MATLAB's `filtfilt` function. The magnitude response is squared relative to a single-pass filter (effectively 4th-order), deepening the notch attenuation to approximately −40 dB for a 2 Hz bandwidth.

**Interpretation:** The output is time-aligned with the input (zero phase distortion) and has the sinusoidal component at f_notch removed to the level of numerical precision. Edge effects (a decaying oscillation at the notch frequency at the start and end of each processed segment) are created by the filter impulse response; these are marked as `transient_notch` events in Brainstorm and must be excluded from downstream analysis.

**Why not use filtfilt in real-time systems:** filtfilt is non-causal — it processes the signal backward in time, which requires access to future samples. It is therefore valid only for offline analysis of stored recordings. Real-time seizure detection systems must use causal (forward-only) IIR filters and account explicitly for their phase delay in latency measurements.

---

### FIR Bandpass Filter: Kaiser Window Design

**The problem:** Unlike the notch filter (which must attenuate a narrow frequency band), bandpass filtering must attenuate all frequencies outside a defined passband while preserving those inside it. FIR filters, unlike IIR, guarantee linear phase response across the passband — meaning all passband frequencies are delayed by the same constant amount, which can be compensated by a fixed time shift. This property is critical for preserving the temporal structure of neural events.

**Mathematical formulation:**

```
H[n] = h_ideal[n] * w_Kaiser[n],  n = 0, 1, ..., N
```

| Variable | Definition | Units/Range |
|---|---|---|
| H[n] | FIR filter coefficients (impulse response) | Dimensionless |
| h_ideal[n] | Ideal (infinite) bandpass impulse response = sinc function difference | Dimensionless |
| w_Kaiser[n] | Kaiser window at sample n | Dimensionless, 0–1 |
| N | Filter order (number of taps minus 1) | Even integer |

**Kaiser window:**

```
w_Kaiser[n] = I_0( beta * sqrt(1 - ((n - N/2)/(N/2))^2) ) / I_0(beta)
```

| Variable | Definition | Units/Range |
|---|---|---|
| I_0 | Modified Bessel function of the first kind, order 0 | Dimensionless |
| beta | Kaiser window shape parameter (controls sidelobe attenuation) | Dimensionless, > 0 |
| N | Filter order | Even integer |

Brainstorm uses MATLAB's `kaiserord` function to select N and beta from the desired stopband attenuation (60 dB default) and transition bandwidth (15% of passband edges, or 50% for high-pass cutoffs ≤ 5 Hz). The filter is then computed with MATLAB's `fir1`. Delay compensation shifts the output backward by M = N/2 samples to achieve zero-phase alignment.

**Edge effect duration:**

```
T_edge = M / fs = (N/2) / fs   seconds
```

For a 0.1 Hz high-pass at 600 Hz sampling, with transition width = 50% × 0.1 Hz = 0.05 Hz:
N ≈ 600 / 0.05 × (60 dB factor) ≈ several thousand samples; T_edge = several seconds.
This is the reason Brainstorm widens the transition band for very low high-pass cutoffs: to keep the filter order and edge duration practical.

**Interpretation:** The FIR bandpass output is a version of the input that retains only the frequency content within the passband. All higher and lower frequencies are attenuated to the stopband level (≈ −60 dB). The edge effect at each end of the filtered segment must be marked as a bad segment (automatically done for notch filters in Brainstorm; must be handled manually for bandpass).

---

## Signal Processing / Neuroimaging Concepts

### 1/f (Pink Noise) Background of Neural Signals

**What it is:** The power spectral density of cortical local field potentials and scalp EEG decreases approximately as 1/f^beta with beta typically between 1 and 3. This produces a characteristic downward slope in the PSD that is visible as a nearly linear decline on a log-log plot. The spectral exponent beta is physiologically meaningful: it reflects the excitation/inhibition balance of cortical circuits and changes with brain state, development, and certain neurological conditions.

**Why it matters for filtering:** Any filter that modifies the low-frequency content of the signal — particularly high-pass filters with cutoffs above ~1 Hz — will artificially shift the apparent spectral exponent. Analysis methods that rely on the aperiodic slope (e.g., FOOOF/specparam decomposition) will produce incorrect results if applied to data that has been high-pass filtered above 1 Hz. The filter choices made in this tutorial therefore have consequences not only for artifact removal but for any downstream spectral characterization.

**Key parameters and their effect:**
- High-pass cutoff at 1 Hz: standard clinical EEG practice; attenuates slow waves of interictal spikes; alters spectral exponent estimate
- High-pass cutoff at 0.1 Hz: recommended for spike morphology preservation; accepts more drift artifact
- High-pass cutoff at 0.3 Hz: ACNS clinical EEG standard; distorts spike slow-wave component [UNCERTAIN: verify current ACNS guideline version]

**Edge cases:** In very long SEEG recordings (multi-day), electrode drift creates genuinely non-stationary low-frequency noise that a 0.1 Hz high-pass will not remove effectively. Epoch-level detrending (subtracting a polynomial fit from each epoch) may be preferable for long recordings.

---

### Zero-Phase Filtering and Its Relevance to Epilepsy Analysis

**What it is:** A filtering technique in which the digital filter is applied forward and backward in time (the MATLAB `filtfilt` approach), so that the net phase delay of the filter is zero at all frequencies. The output waveform is perfectly time-aligned with the input.

**Why Brainstorm does it this way:** Phase preservation is critical for epilepsy analysis. The exact timing of interictal spikes, the latency of ictal discharge onset, and the measurement of propagation delays between brain regions all depend on the time-alignment of filtered signals. A single-pass IIR filter would introduce a frequency-dependent group delay — effectively time-warping the signal differently at each frequency — that would corrupt latency measurements, source localization accuracy, and phase-based connectivity metrics.

**Key parameters and their effect:**
- Forward-only IIR: introduces frequency-dependent group delay; NOT zero-phase; produces apparent "past predicts future" directionality that inflates Granger causality estimates
- filtfilt IIR: zero net phase delay; edge effects at segment boundaries; non-causal (cannot be used in real-time)
- Linear-phase FIR with delay compensation: zero-phase after sample-shift correction; edge effects scale with filter order; preferred for bandpass

**Edge cases:** filtfilt fails on very short signals (fewer than 3 × filter order samples) because the backward pass cannot initialize properly. For very short epochs (< 500 ms), single-pass FIR filtering may be more stable than filtfilt IIR.

---

### Filter-Before-Epoch Rule

**What it is:** Digital filters must be applied to continuous recordings before the data is divided into analysis epochs. This ensures that edge effects (the unreliable signal at the start and end of any filtered segment) are confined to the very beginning and end of the recording, far from the neural events of interest.

**Why it matters:** If filtering is applied after epoching, each individual epoch gets its own set of edge effects — potentially corrupting the first and last hundreds of milliseconds of every single epoch. For short epochs (< 2 seconds) with low-frequency filters, edge effects can corrupt the entire usable time window. The filter-before-epoch rule is not optional; it is fundamental to correct preprocessing practice.

**Edge cases:** When the recording begins immediately after an event of interest (e.g., a seizure just before recording starts), the edge effect at the start of the filtered file may overlap with the event. In this case, either the event must be excluded from analysis or the recording must be extended to provide a clean pre-event baseline for the filter to initialize.

---

### Sinusoid Removal as an Alternative to Notch Filtering

**What it is:** A time-domain method that estimates and subtracts the amplitude and phase of a sinusoidal component directly from the signal, rather than filtering in the frequency domain.

**Why it may be preferred in some contexts:** Unlike a notch filter, sinusoid removal does not introduce ringing artifacts (decaying oscillations) following sharp transients. This is particularly important when filtering data containing epileptic spikes: a narrow-band notch filter applied near the harmonic frequency of a spike can produce ringing that mimics a genuine high-frequency oscillation (see clinical section below).

**Key parameters and their effect:** Sinusoid removal works best on stationary sinusoids over short segments (epoch length). It is less effective when the powerline amplitude or phase varies within the segment.

**Edge cases:** [CONTENT GAP: Brainstorm documentation does not specify whether sinusoid removal is available for continuous raw files or only for imported epochs. If available only post-epoching, the filter-before-epoch rule prevents its use as a continuous preprocessing step.] The tutorial notes this limitation.

---

### Powerline Harmonics: Origin and Spectral Structure

**What it is:** The AC power supply generates a sinusoidal electromagnetic field at the supply frequency (60 Hz in North America; 50 Hz in Europe). Nonlinear electrical loads (fluorescent lights, switching power supplies, medical equipment motors) distort this sinusoid, generating distortion products at integer multiples of the fundamental. These are the powerline harmonics.

**Why all harmonics must be addressed:** The fundamental and harmonics fall in different neural frequency bands:

| Harmonic | North America (60 Hz) | Europe (50 Hz) | Overlapping neural band |
|---|---|---|---|
| Fundamental | 60 Hz | 50 Hz | Low gamma |
| 2nd | 120 Hz | 100 Hz | Ripple band (80–250 Hz) |
| 3rd | 180 Hz | 150 Hz | Ripple band |
| 4th | 240 Hz | 200 Hz | Ripple/fast-ripple boundary |
| 5th | 300 Hz | 250 Hz | Fast ripple band (250–500 Hz) |

For HFO research in epilepsy, the 2nd and 3rd harmonics fall precisely in the ripple band of greatest clinical research interest. In some recording environments (older buildings, three-phase power, fluorescent ballast resonances), the 3rd harmonic can exceed the 2nd in amplitude. The tutorial notches 60, 120, and 180 Hz; for HFO analysis requiring clean spectra above 200 Hz, additional harmonics should be inspected and notched as needed.

---

## Brainstorm Implementation Details

**IIR notch via filtfilt:** Brainstorm's notch filter is implemented as a 2nd-order IIR band-stop applied with MATLAB's `filtfilt`. Reference: Mitra PP and Kuo B (2006). Digital Signal Processing. McGraw-Hill. The effective filter magnitude response is 4th-order (filtfilt doubles the order), providing approximately −40 dB notch depth at 2 Hz bandwidth — sufficient to suppress typical powerline peaks that are 20–40 dB above the neural noise floor.

**FIR bandpass via Kaiser window:** MATLAB's `kaiserord` computes the required filter order and beta parameter from the specified stopband attenuation (60 dB default) and transition bandwidth. For high-pass cutoffs ≤ 5 Hz, Brainstorm automatically widens the transition band to 50% of the cutoff frequency to limit filter order and edge effect duration. [UNCERTAIN: Whether Brainstorm automatically applies this transition width adjustment for very low cutoffs at high sampling rates (e.g., 0.1 Hz at 2048 Hz SEEG sampling rate) is not explicitly documented in the tutorial source.]

**Block processing vs. full-file processing:** The recommended "process in blocks" mode for notch filtering reduces memory usage by processing the file in chunks. Each block boundary introduces a brief edge effect (transient_notch event). For SEEG recordings where ictal events can occur at any time, block boundaries may occasionally fall during a seizure. The `transient_notch` event markers should be inspected and added as bad segments if they overlap with analysis windows.

**Internal data structures:**
- Raw filtered data: stored as `.bst` binary files in the Brainstorm protocol folder; these are derivative files, not overwriting the original acquisition data
- PSD results: stored as `timefreq_psd_*.mat` files with TF matrix dimensioned [Nsignals × Ntime × Nfreq] where Ntime = 1 for standard PSD; the `Freqs` vector and channel labels are included, enabling export to MATLAB for custom analysis via `File > Export to Matlab`
- Original raw data: `.ds` folders (CTF MEG), `.edf` (EEG), `.TRC` (Micromed SEEG) — never modified by Brainstorm; preserved on disk even when the Brainstorm database folder is deleted
- Event markers: `transient_notch` events automatically added at file boundaries to flag edge effects for subsequent bad-segment exclusion

**Pipeline scripting implications:** In scripted pipelines (Tutorial 28), the notch filter process is called as `bst_process('CallProcess', 'process_notch', sFiles, [], 'freqlist', [60 120 180], 'cutoffW', 2, ...)`. PSD computation is called via `process_psd`. Both processes support multi-file input and return output file handles that can be chained directly to subsequent processes.

---

## Limitations and Assumptions

### Welch PSD Estimation

| Assumption | What it means | When it breaks |
|---|---|---|
| Stationarity within each segment | The signal's statistical properties (mean, variance) do not change within each 4 s window | Ictal recordings: seizure onset mid-segment causes non-stationarity; PSD estimate will mix ictal and interictal spectra |
| Segments are approximately independent | The 50% overlap creates correlated adjacent segments but still improves variance | Very short recordings (few segments): variance remains high; should increase window length |
| Neural signal approximates a stationary stochastic process | The 1/f background is stable over the analysis window | Behavioral state changes, drowsiness, medication changes during recording affect the background |
| Hamming window adequately suppresses leakage | Narrowband artifacts such as powerline peaks are fully captured within single frequency bins | Powerline frequency instability (rare): peak may spread across multiple bins, appearing smaller than it is |

**What to do when assumptions break:** For non-stationary recordings (ictal events), compute the PSD separately on interictal and ictal segments. For very short recordings, use longer Welch windows or accept higher variance. For powerline frequency instability, inspect PSDs from multiple time windows to confirm the artifact amplitude and spectral location.

### IIR Notch Filter

| Assumption | What it means | When it breaks |
|---|---|---|
| Powerline frequency is exactly at the notch center | The 2 Hz bandwidth notch removes 60 ± 1 Hz | Power grid frequency fluctuations (rare but documented): residual artifact remains; widen bandwidth or use adaptive notching |
| IIR filter is numerically stable | The 2nd order filter coefficients are representable without quantization errors | Notch bandwidth below ~0.5 Hz at typical sampling rates: pole radius approaches unit circle, numerical instability possible |
| Edge effects are short relative to analysis epochs | The transient at each segment start/end does not overlap with events | Short recordings starting immediately after events: edge effects may dominate the available signal |
| filtfilt is applicable (offline analysis) | The entire recording is available before filtering starts | Real-time applications: causal filtering required; zero-phase not achievable |

### FIR Bandpass Filter

| Assumption | What it means | When it breaks |
|---|---|---|
| Recording is much longer than the edge effect duration | Edge effects (M = N/2 samples) are a small fraction of total recording length | Low-frequency high-pass filter on short epochs: edge effects can consume the entire epoch |
| The passband contains the signal of interest | Filtering to [f_low, f_high] Hz is appropriate for the analysis goal | Wrong cutoff choice: may suppress genuine neural activity (e.g., spike slow waves if high-pass is too high) |
| Linear phase within the passband | Delay compensation shifts all passband frequencies by the same M samples | Transition band frequencies: phase is not linear at band edges; connectivity estimates at edge frequencies are unreliable |

**What to do when assumptions break:** For low-frequency filtering on short epochs, either use higher cutoffs (accepting distortion of slow components) or filter continuous data and extract epochs afterward. For transition-band connectivity estimates, always ensure the analysis frequency is at least one transition width inside the passband.

---

## Comparison with Alternatives

### PSD Estimation Methods

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Welch (Brainstorm default) | Low variance; widely used; intuitive parameters | Frequency resolution limited by window length; spectral leakage unless windowed | Standard neural PSD analysis; routine artifact inspection |
| Multitaper (Slepian windows) | Near-optimal frequency concentration; minimal leakage; explicit control of resolution-variance tradeoff | More complex; requires choosing number of tapers; less intuitive | Closely spaced spectral peaks; narrow-band spectral analysis; short recordings |
| Autoregressive (AR) model | Parametric; can achieve very high frequency resolution; extrapolates spectrum | Model order selection is non-trivial; assumes specific spectral structure; sensitive to non-stationarity | Short recordings; resonant narrowband phenomena; exploratory fine-structure analysis |
| Short-time Fourier Transform (STFT) | Tracks spectral changes over time; same mathematics as Welch | Trades frequency resolution against time resolution; no variance reduction from averaging | Non-stationary signals; ictal recordings where spectral content changes |

### Powerline Artifact Removal Methods

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| IIR notch filter (Brainstorm default) | Low computational cost; minimal distortion outside notch; stable at 2 Hz bandwidth | Non-linear phase (corrected by filtfilt offline); edge effects; cannot be applied in real-time without phase distortion | Standard offline preprocessing; continuous recordings |
| FIR notch filter | Guaranteed linear phase; unconditionally stable | Much higher filter order → longer edge effects (0.5–1 s at 600 Hz for 2 Hz bandwidth) | When guaranteed linear phase is required; post-epoching use |
| Band-stop filter (4th order Butterworth) | Removes wider band; useful when powerline frequency drifts | Sacrifices more spectral content; wider gap in coverage | Recording environments with unstable power frequency |
| Sinusoid removal | No ringing after spikes; preserves surrounding spectral content | Best for short stationary epochs; availability for continuous files uncertain in Brainstorm; requires stationarity | Spike-dense epilepsy recordings where notch ringing would mimic HFOs |
| Average Artifact Subtraction (AAS) | Required for simultaneous EEG-fMRI; removes gradient artifact template | Only applicable to EEG-fMRI; requires accurate trigger alignment | Any simultaneous EEG-fMRI acquisition |

---

## Epilepsy Research Applications

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. All statements below are investigational research contexts, not clinical guidance.**

### HFO Detection Prerequisite

Power line harmonics at 120 Hz (North America) and 100/150 Hz (Europe) fall directly within the ripple band (80–250 Hz). An unnotched 120 Hz peak can produce false positive detections with any amplitude-threshold, wavelet-based, or line-length HFO detector. Conversely, an overly wide notch (e.g., 10 Hz bandwidth at 120 Hz) removes genuine ripples in the 115–125 Hz range, producing false negatives. The 2 Hz bandwidth default in Brainstorm represents a reasonable trade-off for standard research use. Analysts planning HFO studies should verify that the notch transition band does not encroach on their target HFO detection range. [CITATION NEEDED: Benar CG et al. on filter artifact in HFO detection; Fedele T et al. on methodology for HFO research pipelines]

### Filter-Induced False HFOs: A Critical Pitfall

Sharp transients in the EEG signal — including epileptic spikes themselves — produce ringing when passed through narrow-band filters. A notch filter at 120 Hz applied to data containing spikes will produce a decaying oscillation at 120 Hz following each spike, which can be mistaken for genuine ripple-band HFOs by automated detectors that do not distinguish filter ringing from biological oscillations. Distinguishing filter-induced from genuine HFOs requires:
1. Visual inspection of filtered traces around spikes for stereotyped ringing morphology
2. Comparison of oscillation amplitude against the pre-spike baseline
3. Sinusoid removal as an alternative preprocessing approach for spike-dense segments [CITATION NEEDED: Benar CG et al.; Fedele T et al.]

### Interictal Spike Morphology and Filter Cutoffs

Interictal spikes in epilepsy include a fast component (main spike, up to ~70 Hz) followed by a slow wave component (0.3–2 Hz). Clinical EEG uses a standard 1 Hz high-pass filter (ACNS convention [UNCERTAIN: verify current ACNS guideline version]) that attenuates the slow wave component significantly. For research pipelines relying on spike morphology for automated detection, source localization, or connectivity timing, a high-pass cutoff of 0.1 Hz is preferable. The low-pass should not be below 70–100 Hz for spike analysis. [CITATION NEEDED: comparative study of high-pass cutoff effects on spike detector performance in SEEG]

### HFO Research Filter Settings Reference

These are research conventions from published literature, not clinical standards. Individual protocols should be designed and validated for the specific recording hardware and patient population.

| Purpose | High-pass | Low-pass | Notch | Notes |
|---|---|---|---|---|
| Spike detection and review | 1–5 Hz | 70–100 Hz | 60/50 Hz | Lower high-pass preserves slow wave |
| Ripple band HFO analysis | 80 Hz | 250 Hz | 120, 180 Hz if needed | Verify no ringing after spikes |
| Fast ripple band HFO analysis | 250 Hz | 500 Hz | 300 Hz if needed | Requires sampling rate ≥ 1000 Hz |
| Combined HFO analysis | 80 Hz | 500 Hz | Multiple harmonics | Must validate filter artifact vs. genuine HFO per spike |
| Connectivity / source analysis | 1–2 Hz | 45–70 Hz | 60/50 Hz | Depends on connectivity measure frequency band |
| Sleep slow oscillation | 0.1–0.5 Hz | 30 Hz | 60/50 Hz | Very low high-pass; susceptible to movement artifact |

### Drug-Resistant Epilepsy (DRE) Research Context

Research suggests that HFO rate and distribution may differ between patients with drug-sensitive and drug-resistant epilepsy, and that HFOs may serve as biomarkers of epileptogenic network extent in DRE. The ILAE 2010 definition of DRE — "failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules to achieve sustained seizure freedom" — is a clinical criterion applied by qualified neurologists. [CITATION NEEDED: Kwan P et al. (2010). Definition of drug resistant epilepsy: consensus proposal by the ad hoc Task Force of the ILAE Commission on Therapeutic Strategies. Epilepsia 51(6):1069–1077.] No HFO metric has received regulatory clearance as a clinical biomarker of drug resistance. The filtering pipeline in this tutorial is foundational for valid HFO research in DRE, but improperly filtered signals can produce artifactual HFOs that mimic true pathological oscillations, leading to incorrect conclusions about network extent.

### Seizure Outcome Research

Multiple research groups have investigated whether the spatial distribution of HFOs predicts surgical outcome. Studies have reported that patients in whom resected tissue included the highest-rate HFO regions had better seizure outcomes than those in whom HFO tissue was spared. These are research findings, not established clinical practice guidelines. [CITATION NEEDED: Jacobs J et al. (2010). Interictal high-frequency oscillations (80-500 Hz) are an indicator of seizure onset areas independent of spikes in the human epileptic brain. Epilepsia 51(8):1402–1409.; Zijlmans M et al. (2012). High-frequency oscillations as a new biomarker in epilepsy. Ann Neurol 71(2):169–178.] Outcome statistics vary by center, syndrome, surgical approach, and patient selection. The Engel and ILAE outcome scales are used to report outcomes in published research; individual outcome must be interpreted within a multidisciplinary clinical framework.

### MRI-Negative Epilepsy and Signal Quality

In MRI-negative epilepsy (no visible lesion on clinical MRI), SEEG source localization quality is especially critical because the electroclinical evidence may be the primary data guiding surgical planning hypotheses. Any degradation introduced by inconsistent filtering (subject data versus noise recordings), unremoved environmental artifacts, or inadequate spectral cleanup propagates directly into source localization results. Extra care in the filtering and noise covariance pipeline is warranted. [UNCERTAIN: quantitative relationship between filtering consistency errors and source localization accuracy has not been systematically benchmarked for MRI-negative epilepsy datasets as of 2026.]

---

## Connectivity Analysis Integration

The filter choices made in Tutorial 10 define and constrain every downstream connectivity metric. This is not a downstream consequence — it is a direct dependency.

**Coherence denominator:** The Welch PSD computed in Step 1 is the auto-spectrum that forms the denominator of the coherence function:

```
Cxy(f) = |Sxy(f)|^2 / ( Sxx(f) * Syy(f) )
```

The frequency resolution of the PSD (delta_f ≈ 0.1465 Hz for the tutorial parameters) determines the finest frequency band at which coherence can be discriminated. Coarser PSD resolution results in band-averaging of coherence estimates.

**Phase-based connectivity (PLV, coherence phase):** Zero-phase filtering (filtfilt IIR notch; FIR bandpass with delay compensation) is required before computing any phase-coupling metric. Forward-only IIR filtering introduces frequency-dependent group delay:

```
tau(f) = -d(phi(f)) / df
```

Applied uniformly to all channels, this delay cancels in cross-channel PLV or coherence magnitude. But for directed connectivity metrics (Granger causality, PDC, DTF), causal filter delay creates artifactual "past predicts future" structure in the filtered signal, inflating apparent directionality. Always use zero-phase filtering before Granger or PDC analysis.

**Filter edge effects and connectivity windows:** The `transient_notch` markers at segment boundaries must be excluded from all connectivity estimation windows. For short epochs (1–2 s), a 500 ms edge effect consumes 25–50% of the available epoch length, substantially reducing the number of usable time points and increasing connectivity estimate variance.

**Bandpass filter order and short-epoch connectivity:** For low-frequency FIR bandpass filters (e.g., targeting delta band, 0.5–4 Hz), the edge effect duration can exceed several seconds per end (see FIR filter order derivation above). This makes it computationally infeasible to compute connectivity on short epochs after low-frequency bandpass filtering. Either (a) use epochs longer than 2 × edge effect duration, (b) increase the high-pass cutoff to reduce filter order, or (c) fit a broadband MVAR model and evaluate frequency-domain connectivity (PDC, DTF) from the model rather than from filtered data.

**HFO-band connectivity:** Narrow-band FIR filtering in the 80–250 Hz (ripple) or 250–500 Hz (fast ripple) range for phase-based HFO connectivity introduces edge effects that may span entire individual HFO events (typical HFO duration: 30–100 ms). Wavelet-based or Hilbert-based instantaneous frequency estimation may be more appropriate than FIR-filtered PLV for HFO connectivity in epilepsy research.

**Noise covariance matrix spectral consistency:** Source-level connectivity (Tutorial 22–23) requires that the noise covariance matrix be estimated from noise recordings that have been filtered identically to subject data. If the noise recording is filtered differently (e.g., not notch-filtered), the regularization in the inverse solution will be tuned to an incorrect noise level, suppressing source activity in frequency bands where the noise estimate is too high, or amplifying noise where the estimate is too low. The tutorial's instruction to apply the same notch filter to all recordings — including empty-room noise — reflects this downstream dependency.

---

## Learning Path

**To understand this more deeply:**

- Study: Fourier analysis, the discrete Fourier transform, and the periodogram — foundational prerequisites for everything in this tutorial
- Study: Digital filter design — IIR (Butterworth, biquad sections) and FIR (windowed sinc, Parks-McClellan, Kaiser) design methods
- Study: The concept of group delay and why zero-phase filtering matters for time-series analysis
- Read: Oppenheim AV and Schafer RW. Discrete-Time Signal Processing (3rd ed.). Prentice Hall. [CITATION NEEDED: full reference] — the standard graduate textbook covering all filter design concepts in this tutorial
- Read: Harris FJ (1978). On the use of windows for harmonic analysis with the discrete Fourier transform. Proceedings of the IEEE 66(1):51–83. — canonical reference for window functions including Hamming
- Read: Mitra PP and Kuo B (2006). Digital Signal Processing. McGraw-Hill. — cited by Brainstorm for the IIR notch implementation
- Read: Zijlmans M et al. (2012). High-frequency oscillations as a new biomarker in epilepsy. Annals of Neurology 71(2):169–178. [CITATION NEEDED: verify DOI and page numbers] — review of HFO detection and filter requirements
- Read: Benar CG et al. [CITATION NEEDED: paper on filter artifact in HFO detection] — directly relevant to filter-induced false HFOs
- Practice: Compute the PSD of a noise recording before and after notch filtering using MATLAB's `pwelch` independently, then compare with Brainstorm's output to confirm the implementation
- Practice: Design a Kaiser window FIR bandpass filter using MATLAB's `kaiserord` and `fir1` for the ripple band (80–250 Hz) at 2000 Hz sampling rate; measure the edge effect duration; compare with Brainstorm's output

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Power Spectral Density (PSD) | signal | A frequency-domain function expressing signal power per unit frequency (U²/Hz). Estimated using Welch's method in Brainstorm by averaging windowed periodograms. Reveals the 1/f neural background, physiological rhythms, and technical artifacts simultaneously. | Welch's method, Hamming window, frequency resolution, coherence | beginner |
| Welch's method | algorithm | A PSD estimation technique that divides the signal into overlapping windows, applies a tapering function, computes the FFT of each window, squares it, and averages power across windows to reduce variance. Frequency resolution = fs / 2^nextpow2(N_window). | PSD, Hamming window, FFT, variance reduction | intermediate |
| Hamming window | algorithm | A tapering function w(n) = 0.54 − 0.46 cos(2πn/(N−1)) applied to each segment before FFT computation to suppress spectral leakage from boundary discontinuities. Provides approximately 43 dB sidelobe attenuation at the cost of slight main-lobe broadening. | Welch's method, spectral leakage, Kaiser window | intermediate |
| Spectral leakage | signal | The artifactual spreading of power from one frequency bin into adjacent bins when computing the FFT of a finite-duration segment with non-zero boundary values. Reduced by tapering windows at the cost of slightly reduced frequency resolution. | Hamming window, FFT, frequency resolution | intermediate |
| IIR notch filter | algorithm | A second-order Infinite Impulse Response band-stop filter used in Brainstorm to remove powerline harmonics. Transfer function zeros on the unit circle at the notch frequency; poles inside at radius r = 1 − π×BW/fs control bandwidth. Applied zero-phase using MATLAB's filtfilt. | filtfilt, zero-phase filtering, band-stop filter, edge effect | intermediate |
| Zero-phase filtering | algorithm | A non-causal offline filtering technique where the filter is applied forward and backward in time (filtfilt), yielding zero net phase delay at all frequencies. The output waveform is perfectly time-aligned with the input. Essential for preserving spike latency and phase-based connectivity. Cannot be applied in real-time. | filtfilt, group delay, FIR filter, IIR notch filter | intermediate |
| FIR bandpass filter | algorithm | A Finite Impulse Response filter designed via Kaiser window and MATLAB's kaiserord/fir1, used for bandpass filtering in Brainstorm. Guarantees linear phase (constant group delay across passband) and unconditional stability. Edge effect duration = N/2 samples per end (M = N/2 samples). | Kaiser window, edge effect, zero-phase filtering, filter order | intermediate |
| Kaiser window | algorithm | A window function w(n) = I_0(β√(1−((n−N/2)/(N/2))²)) / I_0(β) used in Brainstorm's FIR filter design. The β parameter controls the trade-off between transition band width (sharpness) and stopband attenuation. Brainstorm uses 60 dB stopband attenuation by default. | FIR bandpass filter, Hamming window, filter order | advanced |
| Edge effect (transient artifact) | signal | The unreliable signal segment at the beginning and end of a filtered time series caused by the filter's impulse response extending beyond available data. For FIR filters: M = N/2 samples per end. Marked as transient_notch events in Brainstorm. Must be excluded from downstream analysis. | FIR filter, IIR filter, filtfilt, transient_notch | intermediate |
| Powerline artifact | signal | Sinusoidal contamination at 50 Hz (Europe) or 60 Hz (North America) and harmonics, originating from AC power supply coupling into electrode leads. Harmonics at 120/180 Hz (North America) and 100/150 Hz (Europe) fall within the ripple band (80–250 Hz) and must be removed before HFO analysis. | Notch filter, harmonic, ripple band, HFO | beginner |
| High-frequency oscillation (HFO) | clinical | Transient neural oscillations above 80 Hz recorded from brain tissue; divided into ripples (80–250 Hz) and fast ripples (250–500 Hz). Investigated as candidate biomarkers of the seizure onset zone in drug-resistant epilepsy. Investigational only — not validated for clinical use. Filter choices critically affect HFO detection sensitivity and specificity. | Ripple band, fast ripple band, seizure onset zone, drug-resistant epilepsy | advanced |
| Filter-induced false HFO | clinical | An artifactual oscillation at the filter frequency created when a narrow-band notch or bandpass filter applied to data containing sharp spikes produces ringing of the filter's impulse response. Mimics genuine HFOs in automated detectors. Distinguished by stereotyped post-spike temporal structure. | HFO, notch filter, ringing, spike | advanced |
| Band-stop filter | algorithm | A 4th-order Butterworth IIR filter in Brainstorm that removes a wider frequency band than the notch filter. Useful when powerline peaks are broad or unstable. Sacrifices more spectral content than the narrow notch. | Notch filter, Butterworth filter, IIR | intermediate |
| Sinusoid removal | algorithm | A time-domain method that estimates and subtracts the amplitude and phase of a sinusoidal component from the signal without frequency-domain filtering. Does not introduce ringing after sharp transients. Best suited to short epoch-length segments. Availability for continuous files in Brainstorm is not confirmed in the tutorial documentation. | Notch filter, HFO, edge effect | intermediate |
| 1/f (pink noise) background | signal | The characteristic power spectrum of cortical neural signals, in which power decreases as approximately 1/f^β with β ∈ [1, 3]. The spectral exponent β reflects excitation/inhibition balance. Aggressive high-pass filtering above ~1 Hz distorts the apparent spectral exponent. | PSD, spectral exponent, high-pass filter, FOOOF | intermediate |
| timefreq_psd_*.mat | format | Brainstorm internal file format for PSD and time-frequency results. TF matrix dimensioned [Nsignals × Ntime × Nfreq] with Ntime = 1 for standard PSD. Contains the Freqs vector and channel labels. Exportable to MATLAB for custom analysis. | PSD, Brainstorm database, .bst format | beginner |
| Noise covariance matrix spectral consistency | algorithm | The requirement that empty-room noise recordings used for noise covariance estimation be filtered identically to subject data. Spectral mismatch biases inverse solution regularization: overestimated noise in a band → suppressed source activity; underestimated noise → spurious activity. | Noise covariance, inverse solution, regularization, source estimation | advanced |
| Average Artifact Subtraction (AAS) | algorithm | The standard algorithm for removing MRI gradient artifacts from EEG recorded simultaneously with fMRI. Creates an artifact template by averaging EEG epochs time-locked to gradient triggers, then subtracts the template from each epoch. Required before standard frequency filtering can be applied to EEG-fMRI data. Reference: Allen PJ et al. (2000). NeuroImage 12:230–239. | EEG-fMRI, gradient artifact, template subtraction | advanced |
| Drug-resistant epilepsy (DRE) | clinical | Epilepsy in which seizure freedom is not achieved after adequate trials of two or more tolerated, appropriately chosen antiseizure medications. ILAE 2010 definition. Affects approximately 30% of people with epilepsy. Presurgical evaluation with SEEG and advanced signal processing is the primary pathway to surgical treatment. Research only — clinical diagnosis requires qualified neurologists. | Seizure onset zone, SEEG, HFO, presurgical evaluation | beginner |

---
_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 10 — ArtifactsFilter](https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter)_
