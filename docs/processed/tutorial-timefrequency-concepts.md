# Tutorial 24 — Time-Frequency

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency
**Medical Disclaimer:** This content is for research and education only. No output constitutes medical advice.
**Extraction Quality:** partial

## Steps

### Step 1: Compute time-frequency decomposition using Morlet wavelets
- **What:** Convolve EEG/MEG recordings with complex Morlet wavelets at each frequency to extract time-varying spectral power.
- **Why:** Oscillations at specific frequencies are invisible in time domain; TF analysis reveals their temporal structure.
- **Key Parameters:** Frequency definition: Linear | Logarithmic | Grouped; Compute measure: Power | Magnitude | None.
- **Mathematical Basis:** Morlet wavelet: `psi(t,f) = exp(2*pi*i*fc*t) * exp(-t^2/(2*sigma_t^2))`; TF: `TF(t,f) = ∫ x(tau) * conj(psi(t-tau,f)) dtau`; Power: `|TF|^2`.
- **Common Mistakes:** Computing TF on averaged ERP instead of individual trials loses induced (non-phase-locked) components.
- **Clinical Relevance:** TF analysis reveals high-frequency oscillations (HFOs, 80-500 Hz) that are biomarkers of epileptogenic tissue.
- **Limitations:** Fixed time-frequency resolution tradeoff: low frequencies have poor time resolution; edge effects corrupt epoch boundaries.

### Step 2: Understand and manage edge effects
- **What:** Identify and mask time points at epoch edges where wavelet coefficients are unreliable due to zero-padding.
- **Why:** Zero-padded boundaries produce attenuated and distorted coefficients near epoch edges.
- **Key Parameters:** Edge effect duration: `FWHM_tc * fc / f / 2` seconds.
- **Mathematical Basis:** `FWHM_t = FWHM_tc * fc / f / 2`; at lower frequencies, the Gaussian envelope is wider.
- **Common Mistakes:** Using baseline window overlapping with edge-affected time points corrupts normalization.
- **Clinical Relevance:** Edge effects can mask pre-ictal gamma activity if epochs are not extended sufficiently before seizure onset.

### Step 3: Normalize time-frequency maps
- **What:** Apply spectrum normalization (1/f compensation) or baseline normalization (ERS/ERD) to standardize TF maps.
- **Why:** Raw power spectra have 1/f shape making high-frequency components appear suppressed.
- **Key Parameters:** Method 1: Spectrum normalization; Method 2: Baseline normalization (ERS/ERD).
- **Mathematical Basis:** `ERS/ERD = (power_active - power_baseline) / power_baseline * 100`; `Z-score = (power_active - mean_baseline) / std_baseline`.
- **Clinical Relevance:** ERS/ERD reveals beta desynchronization before motor seizures; gamma synchronization marks seizure onset zones.

### Step 4: Compute TF using Hilbert transform
- **What:** Band-pass filter signals in defined frequency bands and extract instantaneous envelope using analytic signal.
- **Why:** Hilbert provides sharper frequency band boundaries (60 dB stop-band attenuation) than wavelets.
- **Key Parameters:** Filter type: Band-pass; Stop-band attenuation: 60 dB.
- **Mathematical Basis:** Analytic signal: `z(t) = x(t) + i * H{x(t)}`; instantaneous amplitude: `|z(t)|`; power: `|z(t)|^2`.
- **Clinical Relevance:** Hilbert used for HFO power in epilepsy: ripple (80-250 Hz) and fast ripple (250-500 Hz) bands.
- **Limitations:** Assumes narrow-band signals; wide filter bands violate the narrow-band assumption.

### Step 5: Process single trials for induced activity
- **What:** Compute TF for each trial individually, then average resulting TF maps across trials.
- **Why:** Induced (non-phase-locked) oscillations are cancelled by time-domain averaging before TF.
- **Mathematical Basis:** `Average TF power = mean_trials(|TF_trial(t,f)|^2)` ≠ `|mean_trials(TF_trial(t,f))|^2`.
- **Common Mistakes:** Computing TF on averaged ERP/ERF discards all induced activity — the most common error in spectral analysis.
- **Clinical Relevance:** Ictal and interictal gamma-band activity is largely induced (non-phase-locked); single-trial TF averaging required.

### Step 6: Apply TF analysis to scouts and full cortical maps
- **What:** Extend TF computation from sensor-level to scout-based ROI time series or full cortical source space.
- **Why:** Source-level TF analysis localizes oscillatory activity to specific brain regions.
- **Key Parameters:** Unconstrained source TF power: Sum across three orientations (`Px + Py + Pz`).
- **Clinical Relevance:** Cortical TF maps of HFOs enable spatial mapping of epileptogenic zones across entire cortex.

## Key Concepts

| Term | Definition |
|---|---|
| Complex Morlet wavelet | Sinusoid modulated by Gaussian kernel for TF decomposition |
| Edge effects | Artifacts at epoch edges due to zero-padding in convolution |
| FWHM | Full Width at Half Maximum of Gaussian envelope; controls time-frequency tradeoff |
| Induced activity | Oscillatory activity NOT phase-locked to stimulus; invisible in time-domain averages |
| Evoked activity | Activity phase-locked to stimulus; preserved in both time-domain and TF averages |
| ERS | Event-Related Synchronization: power increase following an event |
| ERD | Event-Related Desynchronization: power decrease following an event |
| Hilbert transform | Produces analytic signal for instantaneous amplitude extraction |
| HFOs | High-frequency oscillations (80-500 Hz): biomarkers of epileptogenic tissue |
| TFmask | Binary mask flagging edge-effect-contaminated time points in timefreq files |

## Parameters

| Parameter | Value | Notes |
|---|---|---|
| Edge effect duration | FWHM_tc * fc / f / 2 | Duration in seconds at frequency f |
| Hilbert stop-band attenuation | 60 dB | Sharp frequency band boundary |
| Morlet fc | [CONTENT GAP] | Central frequency of wavelet |
| Morlet FWHM_tc | [CONTENT GAP] | Temporal width of Gaussian envelope |
| Unconstrained source TF power | Sum Px + Py + Pz | Total power across three orientation components |

## Menu Paths

- Process menu > Time-frequency > Morlet wavelets
- Process menu > Time-frequency > Hilbert transform
- Right-click TF file > Display time-frequency map
- TF viewer > frequency slider for navigation

## Clinical Connections

- HFOs at 80-500 Hz are markers of epileptogenic tissue; TF analysis is the primary detection method
- Beta-band (13-30 Hz) desynchronization marks motor cortex activation relevant to seizure semiology
- Gamma-band (30-100 Hz) synchronization marks seizure onset zones in iEEG
- Single-trial TF averaging essential for detecting non-phase-locked ictal activity
- ERS/ERD normalization enables cross-patient comparison in drug-resistant epilepsy cohorts

## Mathematical Concepts

- Morlet wavelet: `psi(t,f) = exp(2*pi*i*fc*t) * exp(-t^2/(2*sigma_t^2))`
- TF decomposition: `TF(t,f) = ∫ x(tau) * conj(psi(t-tau,f)) dtau`
- Power: `P(t,f) = |TF(t,f)|^2`
- Edge effect duration: `FWHM_t = FWHM_tc * fc / f / 2`
- Hilbert analytic signal: `z(t) = x(t) + i*H{x(t)}`
- Instantaneous power: `P(t) = |z(t)|^2`
- ERS/ERD: `(P_active - P_baseline) / P_baseline * 100`
- Average induced TF power: `mean_trials(|TF_trial(t,f)|^2)`
- Unconstrained source power: `|TF_x|^2 + |TF_y|^2 + |TF_z|^2`

## Content Gaps

- [CONTENT GAP: Morlet wavelet default parameter values (fc, FWHM_tc) not specified]
- [CONTENT GAP: Single-trial MEG processing details not extractable]
- [CONTENT GAP: Full cortical maps storage optimization details not extractable]
- [CONTENT GAP: Default frequency band definitions for Hilbert method not specified]
