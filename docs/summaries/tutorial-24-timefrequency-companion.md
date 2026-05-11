# Technical Companion: Tutorial 24 — Time-Frequency Analysis

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Fourier analysis fundamentals; complex exponentials; convolution theorem; Tutorial 22 (Source Estimation); Tutorial 23 (Scouts); Tutorial 15 (Epoching); Tutorial 16 (Averaging); basic neurophysiology of oscillatory brain signals
> **Source:** [Brainstorm Tutorial 24 — Time-Frequency](https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency)
> **Medical disclaimer:** Research and education only. Not medical advice. All claims about epilepsy biomarkers, surgical outcomes, and drug resistance classification are investigational research findings and must not be used for clinical decision-making.

---

## Overview

Tutorial 24 introduces time-frequency (TF) decomposition as the analytical bridge between the raw electrophysiological signal and the oscillatory dynamics that carry neurophysiological meaning. The tutorial covers two mathematically distinct decomposition families — complex Morlet wavelet convolution and Hilbert-transform-based analytic signal extraction — and situates both within the fundamental time-frequency uncertainty principle that constrains every spectral method. Beyond computing TF power, the tutorial establishes the correct treatment of edge effects, the neurophysiological rationale for ERS/ERD baseline normalization, the critical distinction between evoked and induced oscillatory activity, and the extension of TF analysis from sensor signals to anatomically localized cortical source estimates. For epilepsy research, this tutorial is the computational entry point to high-frequency oscillation (HFO) detection and characterization, seizure onset zone spectral mapping, and frequency-band functional connectivity — making it one of the most clinically consequential tutorials in the Brainstorm pipeline.

---

## Mathematical Foundations

### The Heisenberg-Gabor Uncertainty Principle

**The problem:** Every time-frequency representation must simultaneously characterize *when* a signal feature occurs (time resolution Delta_t) and *at what frequency* it occurs (frequency resolution Delta_f). These two quantities cannot be made arbitrarily small together.

**Mathematical formulation:**

```
Delta_t * Delta_f >= 1 / (4 * pi)
```

| Variable | Definition | Units/Range |
|---|---|---|
| Delta_t | Temporal resolution (standard deviation of the analysis window in time) | seconds |
| Delta_f | Frequency resolution (standard deviation of the spectral window) | Hz |
| 1/(4*pi) | Heisenberg lower bound | s * Hz (dimensionless product) |

**Derivation sketch:** The inequality follows directly from the Cauchy-Schwarz inequality applied to a function and its Fourier transform. The Gaussian window achieves the equality (minimum time-bandwidth product) — this is why the Morlet wavelet, which uses a Gaussian envelope, is said to be the "optimal" time-frequency atom. Any other window shape produces a product strictly greater than 1/(4*pi). See Gabor (1946) for the original formulation. [CITATION NEEDED: Gabor D. Theory of Communication. J IEE 1946.]

**Interpretation:** This is not a technological limitation but a mathematical theorem. All TF methods — Morlet wavelets, STFT, Hilbert transform on filtered bands — differ in *how* they trade Delta_t against Delta_f across the frequency axis, not in whether they are subject to the constraint. The key design choice is: at which frequencies do you want better time resolution versus better frequency resolution? This maps directly onto the neurophysiology of the signals being studied.

---

### Complex Morlet Wavelet

**The problem:** The brain simultaneously generates slow oscillations (delta, theta: 1-8 Hz) that require frequency precision to characterize, and fast transient events (gamma, HFO: 30-500 Hz) that require temporal precision to localize. A single analysis window length (as in the STFT) cannot optimally serve both regimes. A multi-resolution approach is required.

**Mathematical formulation:**

The complex Morlet wavelet at frequency f and time t:

```
psi(t, f) = exp(2*pi*i*f*t) * exp(-t^2 / (2 * sigma_t^2(f)))
```

where sigma_t(f) is the standard deviation of the Gaussian envelope at frequency f, related to the user-specified FWHM_tc and central frequency fc:

```
sigma_t(f) = FWHM_tc / (2 * sqrt(2 * ln(2))) * (fc / f)
```

The time-frequency decomposition is the continuous convolution of the signal x(tau) with the time-reversed, frequency-scaled wavelet:

```
TF(t, f) = integral[ x(tau) * conj(psi(tau - t, f)) ] dtau
```

Power at each time-frequency point:

```
P(t, f) = |TF(t, f)|^2
```

| Variable | Definition | Units/Range |
|---|---|---|
| psi(t, f) | Complex Morlet wavelet centered at frequency f and time t | dimensionless (complex-valued) |
| f | Analysis frequency | Hz |
| fc | Central (reference) frequency of wavelet parameterization | Hz |
| FWHM_tc | Full width at half maximum of Gaussian envelope at reference frequency fc | seconds |
| sigma_t(f) | Standard deviation of Gaussian temporal envelope at frequency f | seconds |
| TF(t, f) | Complex wavelet coefficient at time t and frequency f | same units as x (e.g., microvolts) |
| P(t, f) | Instantaneous power at time t and frequency f | units^2 (e.g., microvolts^2) |
| x(tau) | Input signal as a function of time | microvolts (for EEG/SEEG) |

**Derivation sketch:** The Fourier transform of a Gaussian is a Gaussian. Therefore, the Morlet wavelet, which is a complex sinusoid multiplied by a Gaussian in time, has a Gaussian frequency profile centered at f in the frequency domain. The bandwidth sigma_f of this frequency-domain Gaussian is inversely proportional to sigma_t: sigma_f = 1/(2*pi*sigma_t). This is the Fourier dual of the time-domain Gaussian and is the direct expression of the uncertainty principle. Convolving the signal with psi is equivalent to bandpass filtering with a Gaussian passband centered at f with bandwidth sigma_f. The bandwidth narrows at low f (better frequency resolution) and widens at high f (better time resolution) — this is the multi-resolution property.

**The constant-Q property:** The ratio f/sigma_f is constant across all frequencies for the Morlet wavelet (it equals fc/(sigma_tc * 2*pi), independent of f). This means the wavelet maintains a constant number of oscillation cycles at every scale. The quality factor Q = f/sigma_f describes this property: a high-Q wavelet has a narrower relative bandwidth. This is the defining property that distinguishes wavelet analysis from the STFT.

**Interpretation:** The modulus |TF(t, f)| gives the instantaneous amplitude of the oscillation at frequency f at time t. The squared modulus P(t, f) gives instantaneous power. The angle of TF(t, f) gives the instantaneous phase — required for phase-based connectivity measures. The full complex value should be stored (Brainstorm "Measure = None") whenever phase-based analysis is anticipated downstream.

---

### Edge Effects and the FWHM Formula

**The problem:** Wavelet convolution of a finite-length signal requires padding the signal beyond its recorded boundaries. Zero-padding (the most common approach) introduces a systematic artifact: near the epoch boundaries, the wavelet "sees" zeros instead of actual neural signal, causing the estimated power to be attenuated relative to its true value.

**Mathematical formulation:**

The duration of the edge-effect contamination zone at frequency f:

```
FWHM_t(f) = FWHM_tc * fc / f / 2    [seconds]
```

A time point t is considered reliable (uncontaminated) only if:

```
t > FWHM_t(f)     from the epoch start
t < T - FWHM_t(f) from the epoch end
```

where T is the total epoch duration.

| Variable | Definition | Units/Range |
|---|---|---|
| FWHM_t(f) | Edge-effect contamination half-width at frequency f | seconds |
| FWHM_tc | User-specified FWHM of Gaussian envelope at central frequency fc | seconds |
| fc | Central (reference) frequency of the wavelet parameterization | Hz |
| f | Frequency of interest | Hz |
| T | Total epoch duration | seconds |

**Derivation sketch:** The Gaussian envelope of the wavelet has half-power points at ±FWHM_tc/2 seconds from its center when the wavelet is applied at fc. When applied at a different frequency f, the envelope is stretched or compressed by the factor fc/f (the scaling of wavelet analysis). The edge effect extends inward by approximately half the Gaussian envelope width, hence the factor of 2 in the denominator.

**Interpretation:** At low frequencies (e.g., 1 Hz), the edge contamination zone is long — potentially seconds. At high frequencies (e.g., 100 Hz), it is short — typically tens of milliseconds. This means HFO analysis is not practically limited by edge effects (a few ms), but theta-band analysis of events near epoch boundaries requires careful epoch extension.

**Brainstorm implementation:** The TFmask field in every timefreq_*.mat file is a binary matrix flagging contaminated time-frequency points. Downstream normalization and connectivity computation must respect this mask.

---

### Short-Time Fourier Transform (STFT): Contextual Reference

**What it is:** The STFT divides the signal into overlapping fixed-length windows and computes the Discrete Fourier Transform (DFT) within each window. The squared STFT modulus is the spectrogram.

**Mathematical formulation:**

```
STFT(t, f) = integral[ x(tau) * w(tau - t) * exp(-2*pi*i*f*tau) ] dtau
```

| Variable | Definition | Units/Range |
|---|---|---|
| w(tau - t) | Fixed-length analysis window centered at t (e.g., Hann, Hamming) | dimensionless |
| x(tau) | Input signal | microvolts |

**Key difference from Morlet wavelets:** The window duration is fixed regardless of frequency. This means Delta_t and Delta_f are constant across all frequencies. The STFT operates at a single point on the time-frequency tradeoff curve, whereas the Morlet wavelet adaptively adjusts the tradeoff across scales. For neural signals spanning delta through gamma, the STFT's uniform resolution is suboptimal: either time resolution is insufficient at high frequencies, or frequency resolution is insufficient at low frequencies. The Morlet wavelet is strictly superior for broadband neural analysis.

---

### Hilbert Transform and Analytic Signal

**The problem:** Given a bandpass-filtered neural signal in a specific frequency band, extract the instantaneous amplitude (envelope) and instantaneous phase without returning to the frequency domain.

**Mathematical formulation:**

The Hilbert transform of a real signal x(t):

```
H{x(t)} = (1/pi) * P.V. integral[ x(tau) / (t - tau) ] dtau
```

where P.V. denotes the Cauchy principal value.

The analytic signal:

```
z(t) = x(t) + i * H{x(t)}
```

Instantaneous amplitude (envelope):

```
A(t) = |z(t)| = sqrt(x(t)^2 + H{x(t)}^2)
```

Instantaneous phase:

```
phi(t) = angle(z(t)) = arctan(H{x(t)} / x(t))
```

Instantaneous power:

```
P(t) = |z(t)|^2 = x(t)^2 + H{x(t)}^2
```

| Variable | Definition | Units/Range |
|---|---|---|
| H{x(t)} | Hilbert transform of x(t): 90-degree phase-shifted version of x(t) | same units as x |
| z(t) | Analytic signal: complex-valued, no negative-frequency components | complex (same units as x) |
| A(t) | Instantaneous amplitude (envelope of the oscillation) | same units as x |
| phi(t) | Instantaneous phase | radians: [-pi, pi] |
| P(t) | Instantaneous power | units^2 |

**Derivation sketch:** The Hilbert transform can be interpreted as a convolution with 1/(pi*t), or equivalently as multiplying the Fourier transform by -i*sign(f). This sets all negative-frequency components to zero and doubles the positive-frequency components, producing the analytic signal. For a narrowband real signal x(t) = A(t)*cos(phi(t)), H{x(t)} = A(t)*sin(phi(t)), so z(t) = A(t)*exp(i*phi(t)), making the envelope and phase extraction exact. This exactness breaks down for broadband signals where the narrow-band assumption fails.

**Critical prerequisite:** The signal x(t) must be bandpass-filtered before applying the Hilbert transform. The filter's bandwidth relative to its center frequency must be narrow (a common heuristic: bandwidth < center_frequency/2). Wide-band filtering violates the narrow-band assumption, producing unstable and uninterpretable instantaneous frequency estimates.

**Interpretation:** The Hilbert method provides instantaneous (sample-by-sample) amplitude and phase estimates within a precisely defined frequency band. The band boundaries are set by the bandpass filter, which in Brainstorm achieves 60 dB stop-band attenuation — meaning out-of-band signals are suppressed by a factor of 1000 in amplitude. This sharp spectral boundary is advantageous over Morlet wavelets when strict band separation is needed (e.g., separating ripple 80-250 Hz from fast ripple 250-500 Hz in HFO analysis).

---

### ERS/ERD Normalization

**The problem:** Raw neural power spectra follow a 1/f^alpha distribution (alpha typically 1-3 for EEG/SEEG), making high-frequency components appear negligible on an unscaled TF map. Additionally, researchers need to express spectral changes relative to a pre-event baseline to quantify event-related dynamics.

**Mathematical formulation:**

Percent change (ERS/ERD):

```
ERS_ERD(t, f) = [ P(t, f) - P_baseline(f) ] / P_baseline(f) * 100
```

Z-score normalization:

```
Z(t, f) = [ P(t, f) - mu_baseline(f) ] / sigma_baseline(f)
```

Spectrum normalization (1/f compensation):

```
P_norm(t, f) = P(t, f) / mean_t[ P(t, f) ]
```

| Variable | Definition | Units/Range |
|---|---|---|
| P(t, f) | Instantaneous power at time t and frequency f | units^2 |
| P_baseline(f) | Mean power in the baseline window at frequency f | units^2 |
| mu_baseline(f) | Mean of baseline power at frequency f | units^2 |
| sigma_baseline(f) | Standard deviation of baseline power at frequency f | units^2 |
| ERS_ERD(t, f) | Event-related spectral change in percent | percent (%) |
| Z(t, f) | Z-scored power change | dimensionless |

**Interpretation:**
- ERS (positive percent change): power increase above baseline, interpreted as increased oscillatory synchrony in that frequency band at that time.
- ERD (negative percent change): power decrease below baseline, interpreted as decreased oscillatory synchrony (desynchronization).
- Z-score normalization accounts for baseline variability and is preferred when parametric statistical tests are applied to TF maps, as it produces approximately normally distributed values.
- Spectrum normalization is a visualization tool only; it does not express changes relative to an event-locked baseline.

**The 1/f spectral exponent:** The power law P(f) ~ 1/f^alpha reflects the self-similar, scale-free dynamics of cortical networks. The exponent alpha is biologically informative: steeper slopes (larger alpha) are associated with more inhibition-dominated states; flatter slopes suggest hyperexcitability. Changes in alpha between conditions may produce apparent broadband ERS/ERD effects that are not frequency-specific — researchers should verify that observed ERS/ERD is confined to a specific frequency band before claiming a band-specific effect.

---

### Evoked versus Induced Activity: The TF Averaging Identity

**The problem:** Stimulus-related neural responses contain two fundamentally different components that are confounded in the trial-averaged time-domain signal but separable in the TF domain.

**Mathematical formulation:**

Total single-trial TF power (averaged across N trials):

```
P_total(t, f) = (1/N) * sum_n[ |TF_n(t, f)|^2 ]
```

Evoked TF power (TF of the trial average):

```
P_evoked(t, f) = | (1/N) * sum_n[ TF_n(t, f) ] |^2
```

Induced TF power (non-phase-locked component):

```
P_induced(t, f) = P_total(t, f) - P_evoked(t, f)
```

| Variable | Definition | Units/Range |
|---|---|---|
| TF_n(t, f) | Complex wavelet coefficient on trial n at (t, f) | units of signal |
| N | Number of trials | integer >= 1 |
| P_total(t, f) | Trial-averaged power: retains both evoked and induced components | units^2 |
| P_evoked(t, f) | Power of the trial-averaged TF: retains only phase-locked components | units^2 |
| P_induced(t, f) | Induced (non-phase-locked) power only | units^2 |

**Derivation sketch:** For a phase-locked signal at constant amplitude A and phase phi, TF_n(t, f) = A*exp(i*phi) for all n, so the average equals the trial value and P_evoked = P_total. For a signal with random phase across trials, the complex vectors cancel when averaged: (1/N)*sum_n[TF_n] → 0 as N → infinity, so P_evoked → 0 even if P_total is large. The inequality P_total >= P_evoked always holds (it is a consequence of Jensen's inequality), with equality only for perfectly phase-locked responses.

**Interpretation:** Computing TF on the trial-averaged ERP and calling the result "gamma-band activity" is the single most common methodological error in event-related spectral analysis. The ERP-based TF map contains only phase-locked (evoked) oscillations. Stimulus-induced gamma (typically 30-80 Hz, 100-300 ms post-stimulus) is almost entirely non-phase-locked and is completely absent in TF maps of the ERP. For epilepsy research, ictal and interictal gamma and HFO activity is predominantly induced and requires single-trial TF averaging.

---

### Unconstrained Source Power Summation

**The problem:** In unconstrained source models (where each cortical vertex has three orientation components), the power at each vertex is distributed across three orthogonal directions. A single scalar power value that is invariant to the arbitrary orientation of source dipoles is required.

**Mathematical formulation:**

```
P_total(t, f) = |TF_x(t, f)|^2 + |TF_y(t, f)|^2 + |TF_z(t, f)|^2
```

| Variable | Definition | Units/Range |
|---|---|---|
| TF_x, TF_y, TF_z | Complex wavelet coefficients for x, y, z orientation components | units |
| P_total(t, f) | Orientation-invariant total power at the vertex | units^2 |

**Derivation sketch:** This is the Frobenius norm squared of the three-component source vector at each time-frequency point. It equals the squared Euclidean length of the complex source vector [TF_x, TF_y, TF_z] and is invariant under rotation of the coordinate system — the desired orientation-independence.

**Important note:** This is not equivalent to computing the TF of the source vector norm (i.e., applying TF to sqrt(x^2+y^2+z^2) before squaring). The correct formula sums TF powers computed independently on each orientation channel. Brainstorm implements this correctly.

---

## Signal Processing / Neuroimaging Concepts

### Multi-Resolution Analysis and the Constant-Q Property

**What it is:** Morlet wavelet analysis is a constant-Q (constant quality-factor) transform. The ratio of center frequency to bandwidth (Q = f/Delta_f) is the same at every scale. At 4 Hz (theta), the analysis window spans ~0.25 s and the bandwidth is ~1.6 Hz. At 80 Hz (gamma/HFO), the window spans ~12.5 ms and the bandwidth is ~32 Hz. These values scale together because Q is constant.

**Why Brainstorm does it this way:** Constant-Q analysis matches the approximate frequency organization of neural oscillatory processes, which span four decades of frequency (0.5-500 Hz) and whose relevant dynamics are roughly proportional in duration to their oscillatory period. Slow delta rhythms evolve over seconds; HFOs burst and terminate in tens of milliseconds.

**Key parameters and their effect:**
- FWHM_tc (larger): better frequency resolution at all scales, larger edge effects, more smoothing in time, better SNR for low-amplitude oscillations.
- FWHM_tc (smaller): better time resolution at all scales, smaller edge effects, noisier spectral estimates, may fail to resolve closely-spaced spectral peaks.
- fc (central frequency): sets the reference scale; does not change the Q of the wavelet family, only the parameterization used to specify FWHM_tc. [CONTENT GAP: exact default values not specified in the tutorial source.]

**Edge cases:** At very low frequencies (< 1 Hz), the wavelet becomes so wide temporally that it may span the entire epoch. Verify that the epoch length exceeds 2 * FWHM_t(f_min) at the lowest frequency of interest.

---

### Frequency Axis Parameterization

**What it is:** The choice of frequency spacing (linear, logarithmic, grouped into bands) affects both the information captured and the file size.

**Why Brainstorm does it this way:** Three options serve different scientific purposes:
- Linear spacing: uniform Hz spacing. Appropriate for narrow-band analysis (e.g., a 10-30 Hz beta analysis at 1 Hz resolution). Wastes resolution at high frequencies, undersamples low frequencies.
- Logarithmic spacing: equal octave resolution. Matches the constant-Q property of Morlet wavelets and the approximate frequency organization of neural oscillations. Strongly preferred for broadband analysis (delta through gamma).
- Grouped bands: single power value per canonical band (delta, theta, alpha, beta, gamma, HFO). Appropriate for summary statistics and storage-constrained workflows. Loses within-band temporal dynamics.

**Key parameters and their effect:**
- Frequency range (f_min, f_max): must match the scientific question. f_min should not go below what the epoch length can support; f_max must not exceed Nyquist/2 with margin.
- Number of frequency bins: more bins = finer spectral resolution = larger output files. Memory-limited for full cortical TF maps.

---

### The TFmask Field

**What it is:** A binary matrix stored in every Brainstorm timefreq_*.mat file, with dimensions [frequencies x time_points]. A value of 1 indicates a reliable (edge-effect-free) time-frequency point; 0 indicates contamination.

**Why Brainstorm does it this way:** Rather than silently cropping the output, Brainstorm preserves the full TF matrix and marks which points are usable. This allows users to see the edge-contaminated regions (important for understanding artifact extent) while identifying clean analysis windows.

**Key parameters and their effect:** The mask is fully determined by the wavelet parameters (FWHM_tc, fc) and the epoch boundaries. It changes with the wavelet parameters — increasing FWHM_tc widens the masked zone at every frequency.

**Edge cases:** If the entire TF matrix is masked at a given frequency (the epoch is shorter than twice the edge-effect duration at that frequency), that frequency row cannot be reliably analyzed. The researcher should either extend the epoch or exclude that frequency.

---

### Hilbert Filter Design and 60 dB Stop-Band Attenuation

**What it is:** The bandpass filter applied before the Hilbert transform in Brainstorm achieves 60 dB stop-band attenuation, meaning out-of-band signals are suppressed by a factor of 1000 in amplitude (20*log10(1000) = 60 dB).

**Why Brainstorm does it this way:** Sharp band boundaries are essential for HFO analysis where adjacent sub-bands (ripple 80-250 Hz and fast ripple 250-500 Hz) must be analyzed separately. A shallow-roll-off filter would allow high-amplitude ripple energy to bleed into the fast ripple band, producing spurious fast ripple detections.

**Key parameters and their effect:**
- Filter order: higher order = sharper roll-off = 60 dB achievable with fewer Hz of transition band. Trade-off: longer impulse response = more edge contamination for finite epochs.
- Zero-phase implementation: Brainstorm (and most scientific toolboxes) applies the filter forward and backward (filtfilt), eliminating phase distortion. This requires the entire epoch to be available before filtering — not applicable to real-time processing.
- Filter bandwidth: narrower bands give more frequency specificity but require longer signal segments to contain sufficient oscillation cycles for stable Hilbert estimates.

---

## Brainstorm Implementation Details

**Data structures:** Morlet wavelet and Hilbert TF outputs are stored as `timefreq_*.mat` files in the Brainstorm protocol folder under the subject's data directory. Each file contains:
- `TF`: the main TF matrix, dimensions [channels/sources x time_points x frequencies]. Type: real (Power, Magnitude) or complex (None).
- `TFmask`: binary reliability mask, dimensions [frequencies x time_points].
- `Time`: time vector in seconds.
- `Freqs`: frequency vector in Hz.
- `RowNames`: channel or source labels.
- `Measure`: string field indicating 'power', 'magnitude', or 'none' (complex).
- `Method`: string field indicating 'morlet' or 'hilbert'.
- `History`: provenance record of all operations applied to the file.
- `Std`: standard deviation across trials (if computed from multiple files).

**Measure field implications:** Once TF is stored as Power (squared magnitude), the complex phase information is irretrievably lost. Phase-based connectivity measures (PLV, coherence, imaginary coherence) require the complex coefficients (Measure = 'none'). The storage cost doubles for complex data. If downstream phase-based connectivity analysis is anticipated, store complex coefficients and compute power from them on demand.

**Frequency axis for HFO analysis — recommended parameterization:**
- Delta through gamma (1-100 Hz): logarithmic spacing, FWHM_tc adjusted for the desired Q.
- Ripple band (80-250 Hz): linear spacing in the Hilbert method for uniform detection sensitivity.
- Fast ripple band (250-500 Hz): linear spacing in the Hilbert method; requires sampling rate >= 1000 Hz (Nyquist for 500 Hz).

**Pipeline scripting implications:** When running single-trial TF analysis through the Brainstorm pipeline editor, the correct pipeline order is:
1. Apply TF process (Morlet or Hilbert) to each individual trial file.
2. Average the resulting timefreq files across trials (Process > Average > Average files).

Reversing this order — averaging the time-domain trials first, then applying TF — produces the evoked-only TF map, discarding all induced activity. This is the most consequential pipeline ordering error in spectral analysis.

**Storage for full cortical TF maps:** Full cortical TF maps at 15,000 vertices, 1000 time points, and 100 frequency bins contain 1.5 billion values. At 4 bytes per float (single precision), this is approximately 6 GB per file. For full cortical HFO analysis, use frequency-band averages (ripple, fast ripple) and downsampled time axes unless sub-second temporal resolution is required for the specific scientific question.

---

## Limitations and Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| Stationarity within the wavelet window | The signal's spectral properties are approximately constant over the temporal extent of the wavelet at each scale | Rapid ictal transitions where the dominant frequency changes within the wavelet window; drug effects causing rapid state changes |
| Narrow-band signal (Hilbert method) | The bandpass-filtered signal contains one dominant oscillatory component | Wide filter bandwidths; signals containing multiple oscillatory components within the passband; artifacts with broadband energy |
| Clean baseline period (ERS/ERD normalization) | The pre-event baseline represents a genuine resting state free of pathological activity | Patients with continuous interictal discharges; post-ictal suppression; drug-effect periods |
| Epoch length sufficient for edge-free analysis | The epoch extends FWHM_t(f_min) seconds beyond the analysis window on each side | Short epochs without pre-/post-event buffer; epochs trimmed to the exact event of interest |
| Static tissue conductivity (BEM head model) | Skull and tissue conductivity is frequency-independent | At HFO frequencies (>100 Hz), capacitive tissue properties may become relevant; this is an unquantified error source [UNCERTAIN: magnitude not well established in literature] |
| Sufficient trial count for stable TF estimates | Averaging across N trials reduces TF map noise as 1/sqrt(N) | Fewer than 20-30 trials for induced activity estimation; single-seizure analyses where N=1 |
| Zero-padding does not distort the signal content | Padding with zeros is equivalent to assuming the signal was zero before/after the epoch | Signals with strong low-frequency energy that is not actually near zero at the epoch boundaries; improper epoch cutting |

**What to do when assumptions break:**
- Rapid ictal transitions: reduce FWHM_tc to improve temporal resolution at the cost of spectral resolution; accept that some frequency blurring is unavoidable during fast onset patterns.
- Narrow-band assumption violated: use Morlet wavelets instead of Hilbert; wavelets handle multi-component signals more gracefully.
- Contaminated baseline: use a reference region's power as the baseline estimate; report absolute power when no clean baseline exists; identify and exclude IED-containing segments from baseline windows.
- Insufficient epoch length: extend acquisition window before cutting epochs; never trim epochs to the exact analysis period of interest.
- Few trials: report error bars or confidence intervals on TF maps; use jackknife or bootstrap resampling; state trial count prominently in methods.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Complex Morlet wavelet | Multi-resolution (constant-Q); optimal time-bandwidth product; handles broadband signals efficiently; well-validated in neuroscience | Gaussian spectral profile (gradual roll-off); adjacent frequencies overlap; edge effects scale with 1/f | Broadband analysis (delta through gamma); exploratory TF visualization; when phase-based connectivity will be computed downstream |
| Hilbert transform (bandpass + analytic signal) | Sharp frequency boundaries (60 dB stop-band attenuation); computationally efficient for long recordings; exact band separation | Requires pre-specified band boundaries; narrow-band assumption must hold; high-order filters add edge effects | HFO detection requiring strict ripple/fast-ripple band separation; amplitude envelope correlation (AEC) connectivity; when band boundaries are scientifically motivated |
| Short-Time Fourier Transform (STFT) / Spectrogram | Computationally simple; fixed time and frequency resolution easy to interpret; well-understood | Uniform resolution suboptimal for neural broadband signals; window shape determines frequency leakage; no multi-resolution capability | When uniform resolution across all frequencies is desired; when comparing with earlier literature that used STFT |
| Empirical Mode Decomposition (EMD) / Hilbert-Huang Transform | No pre-specified frequency basis; adaptive to non-stationary signals | Computationally expensive; mode mixing problem; no mathematical guarantee of physiological correspondence to oscillatory bands; difficult to interpret | Non-stationary signals where oscillatory modes are not pre-specifiable; exploratory analysis; [UNCERTAIN: limited validation in epilepsy research context] |
| Superlet Transform | Better time-frequency resolution than Morlet at individual scales by combining multiple wavelets | More complex parameterization; less established in neuroscience toolboxes | When maximum TF resolution is required and Morlet resolution is insufficient; [CONTENT GAP: not implemented in Brainstorm as of knowledge cutoff] |
| Multi-taper spectral estimation (DPSS) | Reduced spectral leakage through multiple orthogonal tapers; reliable for stationary segments | Fixed time window; not a time-frequency method in the Morlet sense; loses non-stationarity tracking | Stationary segments requiring precise power spectral density estimation; connectivity analysis of sustained oscillations |

---

## Epilepsy Research Applications

**RESEARCH AND EDUCATION ONLY. Not medical advice. All clinical and biomarker claims below are from published research and are investigational. They must not influence clinical surgical planning or prescribing decisions outside of appropriately reviewed research protocols.**

### High-Frequency Oscillations as Epileptogenic Biomarkers

High-frequency oscillations (HFOs) in the 80-500 Hz range, recorded by intracranial electrodes, are the most intensively studied spectral biomarker of epileptogenic tissue. The research taxonomy divides HFOs into:

- Ripples (80-250 Hz): occur in both normal (hippocampal sharp-wave ripples during sleep memory consolidation) and pathological tissue. Context-dependent interpretation is required.
- Fast ripples (250-500 Hz): largely considered pathological when occurring outside the hippocampal-entorhinal system; strongly associated with epileptogenic cortex in published SEEG and ECoG series.

[CITATION NEEDED: Staba RJ et al. (2002). Quantitative analysis of high-frequency oscillations (80-500 Hz) recorded in human epileptic hippocampus and entorhinal cortex. Journal of Neurophysiology.]

Research suggests that interictal HFO rates are significantly higher at SEEG contacts within the seizure onset zone than at contacts outside it. Retrospective studies report that patients in whom the resected cortex contained the highest HFO-rate contacts have better surgical outcomes than those in whom high-HFO cortex was preserved.

[CITATION NEEDED: Jacobs J et al. (2012). High-frequency oscillations (HFOs) in clinical epilepsy. Progress in Neurobiology. / Zijlmans M et al. (2012). High-frequency oscillations as a new biomarker in epilepsy. Annals of Neurology.]

The Hilbert transform approach in Brainstorm — bandpass filtering to ripple or fast ripple band followed by envelope extraction — is the standard computational method for HFO rate quantification. Critical requirements:

1. Sampling rate >= 1000 Hz for ripple analysis; >= 2000-4000 Hz for fast ripple analysis.
2. Explicit artifact rejection to distinguish true HFOs from muscle EMG artifact (which is broadband, spatially diffuse, and most prominent near skull base contacts).
3. Automated detection validated against expert visual inspection.
4. Impedance verification to exclude contacts with abnormal electrical characteristics.

### Seizure Onset Zone Characterization

The stereotyped electrographic progression of focal seizures — low-amplitude fast activity (often 60-120 Hz gamma) at onset, evolving through theta/delta rhythms, to post-ictal suppression — is visible primarily in the TF representation, not in the raw trace. Morlet wavelet TF analysis quantifies this progression.

Research on the temporal sequence of spectral changes across SEEG contacts at seizure onset has led to the Epileptogenicity Index (EI) framework, which quantifies how early a region transitions from the interictal to ictal spectral signature.

[CITATION NEEDED: Bartolomei F et al. (2008). Epileptogenicity of brain structures in human temporal lobe epilepsy: a quantified study from intracerebral EEG. Brain.]

Single-trial TF averaging across multiple recorded seizures from the same patient produces more stable and reproducible ictal spectral maps than single-seizure analysis. This approach is essential because ictal gamma activity is largely non-phase-locked to the seizure onset marker — it is an induced response that requires single-trial power averaging to visualize correctly.

### ERS/ERD in Pre-Surgical Motor Mapping

Beta-band (13-30 Hz) event-related desynchronization (ERD) during voluntary movement is generated by the primary motor cortex and is a robust non-invasive marker of motor cortex activation. When TF maps are displayed on the FreeSurfer cortical surface reconstruction, beta ERD should localize to the precentral gyrus (Brodmann area 4).

Loss of beta ERD at an anatomically expected motor cortex location may indicate: (a) seizure onset zone involvement of motor cortex, (b) structural displacement by a nearby lesion, or (c) source reconstruction error. This can supplement functional MRI for motor cortex mapping in pre-surgical evaluation.

[CITATION NEEDED: Crone NE et al. Functional mapping of human sensorimotor cortex with electrocorticographic spectral analysis. Brain. / relevant review of beta ERD in epilepsy pre-surgical evaluation]

### Cross-Frequency Coupling as an Epileptogenicity Marker

Phase-amplitude coupling (PAC) — the modulation of high-frequency amplitude by the phase of a low-frequency oscillation — has been proposed as a marker of epileptogenicity in SEEG recordings. Research suggests that theta-phase/gamma-amplitude PAC and delta-phase/HFO-amplitude PAC are elevated in epileptogenic tissue compared to non-epileptogenic regions.

[CITATION NEEDED: Weiss SA et al. (2016). Ictal high frequency oscillations distinguish two types of seizure territories in humans. Brain. / Frauscher B et al. (2018). High-frequency oscillations in the normal human brain. Annals of Neurology.]

PAC computation requires the complex TF coefficients from Brainstorm (Measure = 'none'): the phase of the low-frequency component is extracted from the angle of the Morlet coefficient, and the amplitude of the high-frequency component is extracted from the modulus. Critical caveat: interictal epileptiform discharges generate broadband spectral splatter that can produce spurious PAC across all frequency pairs. IED detection and exclusion, followed by surrogate testing (minimum 200 time-shifted surrogates), is mandatory before interpreting PAC values.

### Syndrome-Specific TF Signatures

**Temporal Lobe Epilepsy (TLE) with hippocampal sclerosis:**
- Ictal onset: theta rhythm (4-8 Hz) in hippocampus followed by gamma spread to temporal neocortex.
- Pre-ictal: HFO rate increases in hippocampus and entorhinal cortex in some series (investigational).
- TF pitfall: hippocampal sclerosis disrupts normal theta generation; absence of theta may indicate severe sclerosis rather than absence of seizure onset in that region.

**Frontal Lobe Epilepsy (FLE):**
- Ictal onset: rapid high-frequency (gamma/HFO, 60-120 Hz) onset with minimal low-frequency buildup; onset pattern may be invisible in the raw trace without TF decomposition.
- TF is particularly valuable here because the electrographic onset can be brief (seconds) and spectrally narrow.

**Focal Cortical Dysplasia (FCD):**
- FCD type IIb generates the highest interictal HFO rates reported in the literature.
- Research suggests HFO extent may exceed the MRI-visible lesion, defining a broader epileptogenic zone.
- The transmantle sign on MRI (FLAIR hyperintensity extending from sulcal cortex to ventricle) colocalizes with pathological HFO on TF maps.

**MRI-negative focal epilepsy:**
- TF analysis is most clinically impactful in this group: spectral biomarkers from MEG source-level TF maps or SEEG may be the only positive localizing evidence.
- Full cortical TF maps of gamma and HFO power from MEG source estimates can suggest a candidate region for SEEG electrode implantation.

---

## Connectivity Analysis Integration

Time-frequency decomposition is the spectral substrate from which all frequency-domain connectivity measures are computed. The output of Tutorial 24 feeds directly into connectivity analysis as follows:

**Phase-based connectivity (requires complex TF coefficients, Measure = 'none'):**

- Coherence: `Cxy(f) = |<TF_x(t,f) * TF_y*(t,f)>_t|^2 / (<|TF_x(t,f)|^2>_t * <|TF_y(t,f)|^2>_t)`. Range [0,1]. Sensitive to volume conduction.
- Imaginary coherence: `IC(f) = Im(Sxy(f)) / sqrt(Sxx(f) * Syy(f))`. Immune to zero-lag coupling from volume conduction.
- Phase-Locking Value: `PLV(t,f) = |<exp(i*(phi_x(t,f) - phi_y(t,f)))>_trials|`. Range [0,1]. Volume conduction inflates PLV.
- Weighted Phase-Lag Index (wPLI): weighted by imaginary part of cross-spectrum; immune to zero-lag coupling; preferred for scalp EEG.
- Inter-Trial Coherence (ITC): single-electrode phase consistency across trials — NOT a between-electrode connectivity measure; quantifies the evoked component.

**Amplitude-based connectivity (requires power or magnitude, or Hilbert analytic signal):**

- Amplitude Envelope Correlation (AEC): `Pearson(|z_x(t)|, |z_y(t)|)` for Hilbert envelopes in a defined band. Less sensitive to volume conduction than PLV. Leakage correction (orthogonalization of envelopes) recommended for source-level analysis. [CITATION NEEDED: Hipp JF et al. (2012). Large-scale cortical correlation structure of spontaneous oscillatory activity. Nature Neuroscience.]

**Cross-frequency connectivity:**

- Phase-Amplitude Coupling (PAC): requires phase of low-frequency component (from Morlet angle or Hilbert phase) and amplitude of high-frequency component (from Morlet magnitude or Hilbert envelope). Modulation Index formula: `MI = KL_divergence(A_high_distribution, uniform) / log(N_bins)`. Mandatory: surrogate testing, IED rejection.

**Graph theory integration:**

Scout-level TF analysis (Tutorial 24, Step 6) produces an N x T x F tensor of complex coefficients (N scouts, T time points, F frequencies). From this tensor, an N x N functional connectivity matrix is assembled at each frequency bin. Graph-theoretic analysis (degree, betweenness centrality, clustering coefficient, characteristic path length) characterizes the topology of frequency-specific brain networks. In epilepsy network research, hub nodes identified by high betweenness centrality in gamma-band graphs have been investigated as potential seizure onset zone markers — this remains investigational.

**Volume conduction and source leakage:** Sensor-level TF analysis does not remove volume conduction. Source-level TF analysis (from source reconstruction) partially mitigates volume conduction but introduces source leakage between adjacent parcels. Imaginary coherence, wPLI, and AEC with orthogonalization are preferred methods for both sensor- and source-level connectivity when volume conduction cannot be fully excluded.

**Pipeline summary:**

```
Measure = None (complex)   -->  PLV, Coherence, IC, PAC, ITC
Measure = Power or Hilbert -->  AEC, power-envelope correlation
Source scout TF (Step 6)   -->  N x N connectivity matrix
                           -->  Functional connectivity graph
                           -->  Graph theory: degree, betweenness, clustering
HFO power maps             -->  Node-level epileptogenicity features
                           -->  SOZ prediction (research only, investigational)
```

---

## Learning Path

**To understand this more deeply:**

- Study: Fourier analysis and the convolution theorem (prerequisite for understanding wavelet convolution as bandpass filtering).
- Study: Complex analysis — modulus and argument of complex numbers — to understand how instantaneous amplitude and phase are extracted from TF coefficients.
- Study: The Heisenberg uncertainty principle in quantum mechanics for the mathematical analogy to the time-frequency case.
- Read: Mallat S. (1999). A Wavelet Tour of Signal Processing. Academic Press. [Standard reference for wavelet theory; CITATION VERIFIED - widely cited.]
- Read: Cohen MX. (2014). Analyzing Neural Time Series Data: Theory and Practice. MIT Press. [Accessible neuroimaging-focused treatment of TF analysis; CITATION VERIFIED.]
- Read: Percival DB, Walden AT. (1993). Spectral Analysis for Physical Applications. Cambridge University Press. [Comprehensive treatment of STFT, multi-taper, and related methods; CITATION VERIFIED.]
- Read: Staba RJ et al. (2002). Quantitative analysis of high-frequency oscillations (80-500 Hz) recorded in human epileptic hippocampus and entorhinal cortex. J Neurophysiology. [Foundational HFO paper; CITATION NEEDED - verify exact year and journal details.]
- Read: Jacobs J et al. (2012). High-frequency oscillations (HFOs) in clinical epilepsy. Progress in Neurobiology. [Clinical HFO review; CITATION NEEDED - verify details.]
- Read: Donoghue T et al. (2020). Parameterizing neural power spectra into periodic and aperiodic components. Nature Neuroscience. [FOOOF/specparam: principled separation of oscillatory peaks from 1/f background; CITATION NEEDED - verify.]
- Read: Hipp JF et al. (2012). Large-scale cortical correlation structure of spontaneous oscillatory activity. Nature Neuroscience. [AEC method and leakage correction; CITATION NEEDED - verify.]
- Practice: Apply Morlet TF to a synthetic signal containing known oscillations at specified times and frequencies; verify that edge effects appear at the predicted time-frequency locations and that P_total - P_evoked matches the induced component for a simulated non-phase-locked response.
- Practice: Compare Morlet and Hilbert TF maps on the same HFO-containing SEEG segment; observe the difference in band boundary sharpness.

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Complex Morlet wavelet | algorithm | A complex sinusoid multiplied by a Gaussian temporal envelope, used for time-frequency decomposition. Its Fourier transform is also Gaussian, making it the optimal (minimum time-bandwidth product) time-frequency atom. Achieves constant-Q (constant quality-factor) across scales. | FWHM_tc, constant-Q, time-frequency uncertainty, wavelet convolution | intermediate |
| Heisenberg-Gabor uncertainty principle | algorithm | The mathematical constraint Delta_t * Delta_f >= 1/(4*pi) governing any time-frequency representation. Time resolution and frequency resolution cannot simultaneously be made arbitrarily small. The Gaussian window (Morlet wavelet) achieves the theoretical minimum. | time-frequency analysis, Morlet wavelet, STFT | intermediate |
| Short-Time Fourier Transform (STFT) | algorithm | A time-frequency method that applies a fixed-duration window function and computes the Fourier Transform within each window as it slides across time. Unlike the Morlet wavelet, the window length is constant across all frequencies, giving uniform (not multi-resolution) time-frequency tradeoff. | Morlet wavelet, spectrogram, time-frequency uncertainty | intermediate |
| Hilbert transform | algorithm | A mathematical operation producing the analytic signal by adding a 90-degree phase-shifted (quadrature) component to the original signal. Applied after bandpass filtering to extract instantaneous amplitude (envelope) and phase. Valid only for narrowband signals. | analytic signal, instantaneous amplitude, phase-amplitude coupling, HFO detection | intermediate |
| Analytic signal | algorithm | The complex-valued signal z(t) = x(t) + i*H{x(t)} where H denotes the Hilbert transform. Its modulus |z(t)| gives instantaneous amplitude; its argument gives instantaneous phase. Requires narrowband input for meaningful decomposition. | Hilbert transform, instantaneous phase, amplitude envelope correlation | intermediate |
| Edge effects | algorithm | Artifacts at epoch boundaries in wavelet-convolved data caused by zero-padding. The contamination zone extends FWHM_t(f) = FWHM_tc*fc/f/2 seconds from each boundary at frequency f. Flagged by the TFmask field in Brainstorm timefreq files. | TFmask, FWHM_tc, epoch extension, zero-padding | intermediate |
| FWHM_tc | algorithm | Full width at half maximum of the Gaussian temporal envelope of the Morlet wavelet, specified at the central reference frequency fc. Controls the time-frequency resolution tradeoff globally: larger FWHM_tc yields better frequency resolution but worse time resolution and longer edge effects. | Morlet wavelet, sigma_t, time-frequency uncertainty, edge effects | intermediate |
| TFmask | software | A binary matrix field in Brainstorm timefreq_*.mat files flagging unreliable (edge-effect-contaminated) time-frequency points. Rows index frequencies; columns index time. Must be respected in all downstream normalization and connectivity computation. | edge effects, timefreq file, Brainstorm data structure | beginner |
| Induced activity | signal | Oscillatory neural activity that is reliably modulated in power by a stimulus or event but whose phase varies randomly across trials. Invisible in time-domain trial averages; preserved in trial-averaged TF power maps (single-trial TF averaging). Distinguished from evoked (phase-locked) activity. | evoked activity, single-trial TF averaging, inter-trial coherence, gamma band | intermediate |
| Evoked activity | signal | Neural activity that is phase-locked to a stimulus or event, producing a consistent waveform (ERP/ERF) when trials are averaged in the time domain. Retained in both time-domain averages and TF maps of the trial average. | induced activity, event-related potential, inter-trial coherence | beginner |
| ERS (Event-Related Synchronization) | signal | An increase in oscillatory power in a frequency band following an event, expressed as positive percent change relative to a pre-event baseline. Interpreted as increased neural synchrony in that band. | ERD, ERS/ERD normalization, baseline normalization, oscillatory power | beginner |
| ERD (Event-Related Desynchronization) | signal | A decrease in oscillatory power in a frequency band following an event, expressed as negative percent change relative to a pre-event baseline. Interpreted as decreased neural synchrony (desynchronization). | ERS, motor cortex, beta band, baseline normalization | beginner |
| 1/f noise (pink noise) | signal | The natural spectral scaling of neural signals where power decreases approximately as 1/f^alpha (alpha typically 1-3 for EEG/SEEG). Reflects the scale-free dynamics of cortical networks. Requires normalization before cross-frequency comparison or TF map visualization. | spectral exponent, 1/f compensation, baseline normalization | intermediate |
| High-frequency oscillations (HFOs) | clinical | Oscillatory brain activity in the 80-500 Hz range recorded by intracranial electrodes. Sub-classified as ripples (80-250 Hz, partially physiological) and fast ripples (250-500 Hz, predominantly pathological). Research biomarker of epileptogenic tissue. [RESEARCH AND EDUCATION ONLY; investigational status.] | ripples, fast ripples, SEEG, epileptogenic zone, Hilbert transform | intermediate |
| Phase-Amplitude Coupling (PAC) | connectivity | A cross-frequency coupling measure quantifying the modulation of high-frequency amplitude by the phase of a low-frequency oscillation. Modulation Index (MI) is the KL divergence between the amplitude distribution over phase bins and the uniform distribution. Proposed epileptogenicity marker; requires strict artifact rejection and surrogate testing. | cross-frequency coupling, Hilbert transform, Morlet wavelet, epileptogenic zone | advanced |
| Amplitude Envelope Correlation (AEC) | connectivity | A functional connectivity measure computing the Pearson correlation between Hilbert amplitude envelopes of two brain regions in a defined frequency band. Less sensitive to volume conduction than PLV. Leakage correction (orthogonal AEC) recommended for source-level analysis. | Hilbert transform, functional connectivity, volume conduction, leakage correction | intermediate |
| Constant-Q transform | algorithm | A time-frequency representation where the ratio of center frequency to bandwidth (Q = f/Delta_f) is constant across all scales. The Morlet wavelet family is a constant-Q transform. This property gives multi-resolution analysis: better frequency resolution at low frequencies, better time resolution at high frequencies. | Morlet wavelet, FWHM_tc, multi-resolution analysis | advanced |
| Inter-Trial Coherence (ITC) | connectivity | A measure of phase consistency at a single electrode across repeated trials: ITC(t,f) = |<TF_trial(t,f)/|TF_trial(t,f)|>_N|. Range [0,1]. Quantifies evoked (phase-locked) activity at that time-frequency point. NOT a between-electrode connectivity measure. | evoked activity, induced activity, PLV, phase-locking factor | intermediate |

---
_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 24 — Time-Frequency](https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency)_
