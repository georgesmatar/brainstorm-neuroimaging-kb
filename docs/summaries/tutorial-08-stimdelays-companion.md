# Technical Companion: Tutorial 8 — Stimulation Delays

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Basic EEG/MEG signal acquisition, digital sampling theory, event-related potential (ERP) methodology, familiarity with Tutorials 1–7
> **Source:** [Brainstorm Tutorial 8 — Stimulation Delays](https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays)
> **Medical disclaimer:** Research and education only. Not medical advice. All clinical claims require qualified medical professionals.

---

## Overview

Stimulus timing accuracy is one of the least visible and most consequential factors determining the scientific validity of any event-related neuroimaging experiment. This tutorial addresses the gap between two distinct temporal concepts: the moment a stimulation computer records that a trigger was sent, and the moment the physical stimulus — a sound, a flash, an electrical pulse — actually reaches the subject's sensory system. That gap is not zero, not constant, and not the same for every trial. Tutorial 8 teaches researchers to characterize this gap, decompose it into its mechanistically distinct components (jittered production delay, constant transmission delay, hardware filter delay), and correct the dominant jitter source by replacing imprecise digital trigger timestamps with timestamps derived from a direct analog recording of the physical stimulus. The principles are demonstrated on a CTF MEG auditory oddball paradigm but generalize to any modality, any stimulation type, and any acquisition hardware. Understanding this tutorial at the level of principles — rather than as a series of menu clicks — provides the conceptual scaffolding for sound experimental design and valid ERP, connectivity, and high-frequency oscillation analyses throughout the entire analysis pipeline.

---

## Mathematical Foundations

### 1. Decomposition of Stimulus Delivery Delay

**The problem:** Between the moment stimulus delivery software writes a trigger to the parallel port and the moment the stimulus arrives at the subject's cochlea (or retina, or cortical electrode), multiple hardware and physical stages each introduce their own latency. These latencies have different statistical properties: some vary trial-to-trial (jittered), some are reproducibly constant, and some arise from signal processing in the acquisition hardware itself. Only jittered delays actively degrade the averaged ERP; constant delays merely shift latency measures but preserve ERP shape.

**Mathematical formulation:**

For an auditory MEG paradigm with audio delivery via Psychophysics Toolbox:

```
t_actual_onset(k) = t_trigger(k) + Delta_1(k) + Delta_2 + Delta_3_correction

where:
  t_trigger(k)   = timestamp of digital trigger pulse for trial k  (seconds)
  Delta_1(k)     = trial-specific software + soundcard delay       (seconds, random)
  Delta_2        = acoustic propagation delay (speaker to ear)      (seconds, constant)
  Delta_3_correction = anti-aliasing filter timing correction       (seconds, constant, negative)
```

| Variable | Definition | Units / Range |
|---|---|---|
| t_trigger(k) | Digital trigger timestamp for trial k from UPPT001 channel | s |
| Delta_1(k) | Jittered production delay: OS scheduling + sound card D/A + buffer | s; mean 12.15 ms, std 0.3 ms; range 11.5–12.8 ms |
| Delta_2 | Constant acoustic transmission delay: speed-of-sound path from speaker to ear | s; mean 4.9 ms, std 0.08 ms |
| Delta_3_correction | CTF anti-aliasing filter delay on analog channels (absent from digital) | s; exactly 4 samples / 2400 Hz = 1.67 ms constant |

**Derivation sketch of the three-component model:**

The three components arise from physically distinct mechanisms:

- **Delta_1** originates in the operating system and sound hardware. The stimulus generation software (e.g., Matlab Psychophysics Toolbox) writes a digital trigger at the moment it issues the sound play command. However, OS process scheduling introduces variable latency between command issuance and actual D/A output; additionally, sound card buffer fill states at the moment of the command produce variability in when the first sample of audio exits the hardware. This variability is irreducible without hardware-level synchronization and constitutes true jitter.

- **Delta_2** is physical acoustic propagation. Sound travels at approximately 343 m/s in air. For the MEG shielded room geometry described (subject wearing pneumatic headphones), the path length implies approximately 4.9 ms, consistent with a tube or speaker-to-ear path of approximately 1.7 m. Because the speed of sound and the path length are constant within a session, Delta_2 is constant across trials. Its small standard deviation (0.08 ms) reflects measurement reproducibility rather than genuine trial-to-trial variability.

- **Delta_3** arises from CTF hardware signal processing. The CTF MEG system applies a linear-phase anti-aliasing low-pass filter to all analog channels before sampling but does not filter digital channels. Linear-phase FIR filters introduce a group delay equal to (N-1)/2 samples, where N is the filter length. For the CTF system at 2400 Hz this corresponds to exactly 4 samples = 1.667 ms. This means analog channels (MEG sensors, EEG, audio UADC001) are delayed by 1.667 ms relative to digital channels (UPPT001 stim, UDIO001 response). Importantly, when the corrected trigger is derived from the analog audio channel, both the trigger and the MEG signal are on the same analog timeline, so Delta_3 cancels automatically.

**Interpretation:** The decomposition is not merely academic. It determines the correct remediation strategy: Delta_1 requires per-trial measurement from the analog stimulus channel (not a fixed subtraction); Delta_2 can be noted in the methods and accepted; Delta_3 is eliminated by construction when switching from digital to analog-channel triggers.

---

### 2. Threshold-Crossing Trigger Detection Algorithm

**The problem:** Given a continuous analog recording of the physical stimulus (audio waveform on UADC001), how do we automatically mark the onset of each stimulus with sample-level precision? The algorithm must be robust to noise, sensitive to genuine stimulus onsets, and capable of assigning each detected onset to the correct experimental condition.

**Mathematical formulation:**

```
Trigger placed at t_i if:
  (1) A(t_i) > X * sigma_A                    [threshold crossing]
  (2) t_i - t_{i-1} > T_min                   [minimum inter-event interval]
  (3) |t_i - t_ref_j| < W_ref  for some j     [within reference event window]

where:
  A(t)    = amplitude of analog channel at time t
  sigma_A = std(A) computed over the entire recording file
  X       = threshold multiplier (user-set, dimensionless)
  T_min   = minimum allowed inter-event interval
  t_ref_j = timestamp of reference event j (from original digital triggers)
  W_ref   = half-width of search window around reference events
```

| Variable | Definition | Units / Range |
|---|---|---|
| A(t) | Analog channel amplitude time series | V or arbitrary units |
| sigma_A | Standard deviation of A over entire file | Same as A |
| X | Threshold multiplier; higher = less sensitive | Dimensionless; typically 3–5 for clean audio |
| T_min | Minimum inter-event interval refractory period | s; set between stimulus duration and minimum ISI |
| t_ref_j | Reference event timestamps (original digital triggers) | s |
| W_ref | Search window half-width around reference events | s; not specified in tutorial source [CONTENT GAP] |

**Derivation sketch:**

The global standard deviation estimator sigma_A provides adaptive noise-floor normalization: files with higher background noise produce higher absolute thresholds, protecting against false detections from noise transients. This is a form of adaptive thresholding where the noise model is estimated from the full recording rather than a local window.

Condition (2) implements a refractory period. Without it, a sinusoidal stimulus would produce multiple threshold crossings — one per oscillation cycle. T_min is set between the stimulus duration (~100 ms for the tones in this tutorial) and the minimum interstimulus interval (~700 ms), ensuring exactly one detection per stimulus onset.

Condition (3) is the reference event constraint. By providing the original (imprecise) digital trigger events, the search is restricted to the temporal neighborhood of each expected stimulus. This simultaneously prevents the detector from firing on acoustic transients unrelated to the paradigm (environmental noise, experimenter sounds) and preserves the condition label (standard vs. deviant) by associating each detected analog trigger with the reference event from which its search window was derived.

**Systematic over-detection offset:**

For a sinusoidal tone with an envelope that rises from zero to maximum over the first few cycles, the threshold crossing occurs after the true onset (the first non-zero sample). For the specific audio signal and threshold used here, the tutorial documents a systematic over-compensation of approximately 3.3 ms: the detector fires 3.3 ms later than the actual audio onset as defined by the "last flat sample." This over-compensation is constant across trials (the stimulus rise time is reproducible), so it converts the random jitter of Delta_1 into a constant offset. The jitter is eliminated; a small constant offset is introduced in its place — a favorable trade because constant offsets do not degrade ERP shape.

**Interpretation:** After analog trigger detection, the residual delay is:

```
Residual = Delta_2 - over_compensation = 4.9 ms - 3.3 ms = 1.6 ms (constant)
```

This 1.6 ms constant residual does not degrade the averaged ERP and is accepted without further correction for standard ERP analyses. Whether it requires additional correction depends on the analysis frequency band and the precision requirement of the specific research question (see Limitations section).

---

### 3. Anti-Aliasing Filter Group Delay

**The problem:** Why does the CTF system introduce a timing offset between analog and digital channels, and how is it calculated?

**Mathematical formulation:**

For a linear-phase FIR filter of length N (number of taps):

```
Group delay = (N - 1) / 2  samples
            = (N - 1) / (2 * f_s)  seconds

For CTF MEG at f_s = 2400 Hz with N = 9 (8th-order filter, so N - 1 = 8 taps):
Group delay = 8 / (2 * 2400) = 4 / 2400 = 0.001667 s = 1.667 ms = 4 samples
```

| Variable | Definition | Units |
|---|---|---|
| N | Number of filter taps (filter length) | Integer |
| f_s | Sampling rate | Hz |
| Group delay | Constant time shift introduced by filter | s or samples |

**Derivation sketch:** A linear-phase FIR filter has a symmetrical impulse response. The output is a time-shifted, filtered version of the input; the shift equals half the filter length. This is a property of linear-phase FIR design and guarantees no phase distortion across frequencies (all frequency components are delayed by the same amount). The CTF system applies this filter to analog channels to prevent aliasing before sampling. Digital channels carry integer-valued signals that do not require anti-aliasing filtering and thus do not incur the group delay.

**Interpretation:** At 2400 Hz, 4 samples = 1.667 ms. This means MEG sensor signals, EEG signals, and the audio channel (UADC001) are all 1.667 ms later in time than the corresponding digital stim channel (UPPT001). When analog trigger correction is applied, the corrected trigger is also derived from an analog channel, so both the neural signal and the trigger share the same 1.667 ms delay — it cancels perfectly. This is a key insight: the anti-aliasing delay problem is self-healing when consistent channel types are used for both trigger and signal.

[EXPERT NOTE: The filter length N = 9 is inferred from the CTF-documented 4-sample delay; the exact implementation may vary by firmware version. Researchers using CTF hardware should verify the anti-aliasing delay empirically by injecting a simultaneous square pulse on both a digital and an analog channel and measuring the sample-level offset.]

---

### 4. Phase Jitter Effects on Connectivity Measures

**The problem:** Timing jitter in trial alignment corrupts phase-sensitive connectivity measures in a frequency-dependent manner. Quantifying this effect informs which analyses are safe to perform without correction and which require sub-millisecond precision.

**Mathematical formulation:**

For a sinusoidal oscillation at frequency f, a timing jitter with standard deviation sigma_t introduces a phase jitter:

```
sigma_phi = 2 * pi * f * sigma_t
```

For Phase-Locking Value (PLV), jitter attenuates the observed PLV relative to the true PLV:

```
PLV_observed ≈ PLV_true * exp(-sigma_phi^2 / 2)
             = PLV_true * exp(-2 * pi^2 * f^2 * sigma_t^2)
```

| Variable | Definition | Units |
|---|---|---|
| f | Oscillation frequency of interest | Hz |
| sigma_t | Standard deviation of timing jitter | s |
| sigma_phi | Standard deviation of induced phase jitter | radians |
| PLV_true | True phase-locking value in the absence of jitter | Dimensionless, 0–1 |
| PLV_observed | Measured PLV attenuated by jitter | Dimensionless, 0–1 |

**Numerical examples for Tutorial 8 jitter (sigma_t = 0.3 ms = 0.0003 s before correction):**

| Frequency | sigma_phi (radians) | sigma_phi (degrees) | PLV attenuation factor |
|---|---|---|---|
| 10 Hz (alpha) | 0.019 | 1.1 | 0.9998 — negligible |
| 40 Hz (gamma) | 0.075 | 4.3 | 0.997 — negligible |
| 100 Hz (HFO ripple) | 0.188 | 10.8 | 0.982 — small |
| 250 Hz (fast ripple) | 0.471 | 27.0 | 0.895 — substantial |

**Interpretation:** The PLV attenuation formula is an approximation valid for small, approximately Gaussian phase jitter. It quantifies the systematic bias introduced by jitter — not random noise but a predictable underestimation of true phase synchrony. After analog trigger correction (reducing jitter to approximately 0.42 ms from sampling precision), the residual attenuation at 100 Hz is approximately 3.4%, generally acceptable for research purposes.

For the mean 13 ms timing offset (before any correction), the phase error at 40 Hz is:
```
phi_error = 2 * pi * 40 * 0.013 = 3.27 rad ≈ 187 degrees
```
This is essentially a random phase reference for gamma-band connectivity analyses — the uncorrected delay completely invalidates stimulus-locked high-frequency connectivity computation.

**Residual constant delay and phase offset:**

A constant residual delay delta_t (1.6 ms after correction) introduces a deterministic phase offset at each frequency:

```
phi_residual(f) = 2 * pi * f * delta_t
```

At 10 Hz: 0.10 rad (5.7°); at 40 Hz: 0.40 rad (23°); at 100 Hz: 1.01 rad (57°); at 250 Hz: 2.51 rad (144°). Unlike jitter, this does not degrade PLV but does bias inter-condition phase comparisons and high-frequency response timing.

---

### 5. Digital Channel Bit-Field Parsing

**The problem:** The UDIO001 response channel carries integer values encoding multiple simultaneous button states. How are individual button press events extracted, and what artifacts must be mitigated?

**Mathematical formulation:**

```
Button k is pressed at time t if:
  UDIO001(t) AND 2^k != 0   AND   UDIO001(t-1) AND 2^k == 0

Event accepted if:
  t_release - t_press > T_min_duration

where:
  AND  = bitwise AND operator
  2^k  = bit mask for button k (e.g., k=6 gives 2^6 = 64)
  T_min_duration = minimum valid event duration (samples)
```

| Variable | Definition | Units |
|---|---|---|
| UDIO001(t) | Integer value of digital channel at sample t | Integer |
| 2^k | Bit mask for button at bit position k | Integer |
| T_min_duration | Minimum duration for event acceptance | samples; ~10–50 samples at 2400 Hz |

**Button bouncing:** Mechanical switch contacts oscillate for 1–20 ms during closure, producing a burst of rapid transitions. The minimum-duration gate rejects these because bounce transitions persist for only 1–2 samples before the contact re-opens. Genuine button presses sustain the closed state for the full response time (typically >100 ms).

**Downsampling artifact:** When CTF data are online-downsampled from hardware rate, interpolation of integer-valued channels can produce transient intermediate values (e.g., 64 + 32 = 96) at transition boundaries that represent neither pure state. These phantom values persist for typically 1–2 samples and are also eliminated by the minimum-duration gate.

---

## Signal Processing Concepts

### Trigger Jitter vs. Constant Delay

**What it is:** Jitter is trial-to-trial variability in the delay between a trigger timestamp and the physical event it references. A constant delay is a reproducible, fixed offset between the two. These are fundamentally different in their effects on averaged data.

**Why the distinction matters:** Averaging N trials of a neural response aligned to trigger timestamps collapses trial-specific jitter into a smearing function applied to the true ERP. If the jitter standard deviation is sigma_t, the smearing of the averaged ERP peak is approximately proportional to sigma_t. A constant delay, by contrast, shifts the averaged ERP in time without changing its shape — it biases latency estimates but does not degrade amplitude or peak width.

**Key parameters and their effect:**
- Jitter magnitude (sigma_t): larger jitter produces more smearing; effect scales as 1/SNR_ERP at fixed N trials.
- Number of trials (N): averaging reduces random noise by sqrt(N) but does not reduce smearing from jitter — the smearing function is systematic, not random.
- ERP component duration: narrow, fast components (gamma bursts, CCEP N1) are disproportionately degraded by jitter relative to broad, slow components (P300).

**Edge cases:** When jitter standard deviation exceeds approximately 50% of the ERP component duration, the averaged response may show a flat deflection or apparent double peak where only a single clean peak exists in individual trials. This is catastrophic for component identification.

### Analog Trigger Detection

**What it is:** An algorithm that marks stimulus onset events directly from a continuous analog recording of the physical stimulus (audio channel, photodiode output, stimulator monitor), rather than from the digital trigger channel generated by the stimulus computer.

**Why Brainstorm does it this way:** The analog recording captures the moment the physical energy (photons, sound pressure waves, electrical charge) actually existed at the transducer, not the moment the computer issued the command. By thresholding the analog signal, the algorithm produces triggers that are mechanistically locked to the physical event and share the same sampling timeline as the neural recording channels.

**Key parameters and their effect:**
- Threshold multiplier X: controls sensitivity/specificity tradeoff. X = 3–5 standard deviations is typical for clean audio. Too low: false positives from noise. Too high: missed stimuli with slow rise times.
- Minimum ISI (T_min): prevents multiple detections per stimulus oscillation cycle. Must be set between stimulus duration and minimum interstimulus interval.
- Reference events: constrains detection to neighborhoods of existing events, preserving condition labels and preventing false detection of non-stimulus transients.
- Remove DC offset: necessary when the analog channel has a high DC baseline (e.g., photodiode with pull-up resistor). Subtracts file-global mean, which can be problematic if the photodiode is active for a large fraction of the recording.
- Band-pass filter option: can sharpen onset detection for narrow-band stimuli, but filter ringing may shift the detected onset relative to the true envelope onset.

**Edge cases:**
- Poorly sampled audio (only 5–6 samples per cycle as in this tutorial at 2400 Hz for a 440 Hz tone) produces jagged waveforms that complicate visual onset verification but do not necessarily prevent reliable threshold detection.
- In simultaneous EEG-fMRI, gradient artifacts dominate the analog channel standard deviation, inflating sigma_A and requiring gradient artifact removal before detection can be applied.
- SEEG stimulation artifacts on nearby contacts are not suitable as timing references because their onset depends on electrode-to-contact distance and tissue impedance.

### Anti-Aliasing Filter Group Delay

**What it is:** A constant time shift introduced by a linear-phase anti-aliasing FIR filter applied to analog channels before sampling. All frequency components are delayed by the same amount (group delay), preserving signal shape while shifting it in time.

**Why Brainstorm users need to know this:** On CTF MEG systems, the 4-sample group delay creates a systematic timing mismatch between analog channels (MEG, EEG, audio) and digital channels (stim, response). If triggers are derived from a digital channel and neural signals are from analog channels, all latency measurements are biased by 1.667 ms. This bias is eliminated when consistent channel types are used for both — as achieved by analog trigger correction.

**Key parameters:** The delay magnitude depends on the filter order and sampling rate. At lower sampling rates the same 4-sample delay corresponds to a larger time offset (e.g., 4 samples at 600 Hz = 6.67 ms — four times larger than at 2400 Hz). Researchers must verify this parameter for their specific hardware and sampling configuration.

**Edge cases:** If the user's MEG/EEG system is not CTF, the analog-digital offset may be different or absent. The principle is general; the specific 4-sample value is CTF-hardware-specific.

### Photodiode-Based Visual Trigger Correction

**What it is:** An optical sensor placed on the corner of the stimulus display screen that converts luminance changes to a voltage on an auxiliary analog channel. It records when photons actually left the display, independently of display rendering latency or operating system timer jitter.

**Why it is used:** Visual stimulation paradigms face the same jitter problem as auditory ones, compounded by display-specific issues: LCD/OLED displays have pixel response times of 5–25 ms; consumer monitors operating at 60 Hz introduce one-frame (16.7 ms) timing uncertainty from the video refresh cycle. A photodiode placed on the screen surface captures the actual photon output and enables the same analog trigger correction workflow described in this tutorial.

**Key parameters:** Display technology matters — LCD displays with slow pixel rise times will show a gradual luminance ramp rather than a sharp step, shifting the threshold crossing relative to the nominal onset. For submillisecond precision, dedicated display timing hardware is required. For 1–5 ms precision, a standard photodiode on a consumer monitor provides adequate correction.

**Edge cases:** In MRI environments, the photodiode signal may be contaminated by gradient-induced electromagnetic interference. In SEEG patients, the goggle-embedded photodiode signal must be routed through fiber-optic isolation.

---

## Brainstorm Implementation Details

**Internal data structures:**

The CTF MEG dataset is stored as a `.ds` directory containing binary signal data (`.meg4` or `.res4` files). Brainstorm represents this dataset via a companion `.mat` metadata file (pattern: `data_0raw_*.mat`) stored in the Brainstorm protocol folder. The `.mat` file contains the event structure as a MATLAB struct array with fields including event type labels, timestamps, and duration. This architecture preserves raw data integrity: the binary `.ds` data is never modified; all event corrections are written only to the `.mat` companion file.

**Implications for data archiving:** Brainstorm's event corrections are lost if the `.mat` companion file is not included in data archives. Researchers sharing CTF data must include both the `.ds` directory and all associated `.mat` event files. The raw binary `.ds` data alone, without the `.mat` companion, contains only the original uncorrected events.

**Brainstorm-specific naming conventions:**
- `UPPT001`: CTF stim channel (digital) — carries parallel port trigger pulses from stimulus computer
- `UADC001`: CTF auxiliary analog channel — records a copy of the audio signal
- `UDIO001`: CTF digital response channel — carries integer-encoded button press states
- `standard_fix`, `deviant_fix`: naming convention for corrected event groups before final renaming

**Pipeline scripting implications (Tutorial 28):**
The analog trigger detection steps can be automated via Brainstorm scripting using `process_evt_detect_analog`. The reference event parameter, threshold multiplier, and minimum ISI must be passed as script arguments. For multi-run datasets, the detection should be looped over all raw files before proceeding to epoching. Event renaming and deletion are accessible via `process_evt_rename` and `process_evt_delete`. All changes require explicit saving of the raw file metadata to persist across sessions.

**Detect analog triggers — Brainstorm process:** Available at `File > Detect analog triggers` in the raw review window right-click context menu. The detection operates on the entire continuous file, which is correct behavior: the global sigma_A estimate requires the full file for a stable noise floor estimate. Applying it to pre-epoched data would recalculate sigma_A on short windows, destabilizing the threshold.

**Read events from digital channel:** Available at `File > Read events from channel`. Parses integer transitions in the selected digital channel and creates event groups named by decimal value of the triggering bit mask (e.g., "64" for bit 6). These event names should be renamed to semantically meaningful labels before downstream analysis.

---

## Limitations and Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| Global sigma_A is a stable noise floor estimate | The entire-file standard deviation of the analog channel represents background noise level | Breaks in simultaneous EEG-fMRI where gradient artifacts dominate sigma_A; breaks when the stimulus occupies a large fraction of recording time |
| Reference event windows contain the true audio onset | The original digital trigger is imprecise but not so wrong that the audio onset falls outside the search window | Breaks for systems with very large or highly variable production delays (e.g., >50 ms) where the search window may be missed |
| Stimulus rise time is reproducible across trials | The over-compensation (3.3 ms) from threshold detection is constant, converting jitter to a constant offset | Breaks if stimulus waveform morphology varies across trials (amplitude fluctuations, acoustic reflections) |
| CTF 4-sample anti-aliasing delay is constant | The hardware group delay is fixed at 4 samples regardless of signal content | Could break if firmware is updated or system is reconfigured; must be re-verified after hardware changes |
| Audio channel accurately represents acoustic onset | The UADC001 recording reflects true sound output timing without its own significant delay | Breaks if audio transducer has its own variable latency; breaks if audio pickup involves physical propagation (microphone in room rather than direct electrical tap) |
| Minimum ISI parameter is correctly set | T_min separates individual stimuli without merging pairs | Breaks for paradigms with very short ISIs (e.g., rapid stimulation sequences at >5 Hz) or very short stimuli |
| Digital channels have no anti-aliasing delay | Only analog channels have the 4-sample delay | Specific to CTF hardware; other systems may have different or no analog-digital offset |
| Button bounce duration < T_min_duration | The minimum-duration gate eliminates all bounce artifacts | Breaks for buttons with unusually long bounce time (some industrial buttons can bounce for 20–50 ms) |

**What to do when assumptions break:**

- **Gradient artifact contamination (EEG-fMRI):** Apply gradient artifact subtraction (Allen method [CITATION NEEDED: Allen PJ et al., 2000, NeuroImage]) before analog trigger detection. Use artifact-free windows to estimate sigma_A separately.
- **Search window misses:** Increase the reference event search window width, or pre-shift reference events by the approximate mean delay before detection.
- **Variable stimulus morphology:** Use a more sophisticated onset detector (e.g., envelope-based with local baseline correction) rather than global threshold crossing.
- **Non-CTF hardware:** Characterize the analog-digital offset empirically using a simultaneous calibration pulse on both channel types.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Analog threshold crossing (this tutorial) | Simple, generalizable, no additional hardware required, preserves condition labels via reference events | Introduces systematic over-detection offset (~3.3 ms); affected by sampling rate; requires clean analog channel | Standard choice for audio or visual paradigms where a direct analog recording of the stimulus exists |
| Fixed timestamp correction (subtract mean delay) | Trivial to implement; no additional channel required | Corrects constant delay only; jitter is preserved; does not improve ERP quality | Acceptable only when jitter is known to be negligible (e.g., precision hardware-synced stimulators) |
| Hardware trigger synchronization (dedicated sync box) | Eliminates software jitter at the source; sub-microsecond precision possible | Requires additional hardware investment; system-specific installation | Best practice for new lab setups; avoids the need for post-hoc correction |
| Cross-correlation-based alignment | Can align epochs without a direct stimulus recording by maximizing response consistency | Requires sufficient SNR per trial; computationally intensive; circular if the ERP shape is unknown | Useful when no analog channel is available and jitter is moderate; not suitable for first-response detection |
| Optical trigger via photodiode | Same principle as audio channel detection; captures true visual onset | Requires physical setup (sensor placement, analog channel routing); does not eliminate display pixel rise time | Standard for visual evoked potential paradigms; directly analogous to audio channel correction |
| Stimulator monitor channel | Captures true electrical pulse delivery time; not subject to acoustic propagation | Requires stimulator to have a monitor output; not available on all clinical stimulators | Best practice for SEEG/ECoG electrical stimulation paradigms |

---

## Epilepsy Research Applications

**RESEARCH AND EDUCATION ONLY. All applications described below are investigational research contexts. Clinical decision-making requires qualified medical professionals.**

### Auditory Mismatch Negativity (MMN) Paradigms in Temporal Lobe Epilepsy

The auditory oddball paradigm demonstrated in Tutorial 8 (standard/deviant tone pairs) is one of the most widely used cognitive paradigms in epilepsy research. The mismatch negativity (MMN) component (approximately 100–250 ms) is generated in superior temporal gyrus and prefrontal cortex and can be elicited passively without behavioral responses, making it suitable for patients with impaired attention or cooperation. Research has investigated whether MMN amplitude or latency is altered in temporal lobe epilepsy with hippocampal sclerosis, frontal lobe epilepsy, and generalized epilepsies. [CITATION NEEDED: Alain et al. or equivalent MMN-epilepsy review]

Uncorrected 13 ms jitter in auditory triggers would not obliterate the N1 (100 ms) or MMN (150–200 ms) components, but it would degrade amplitude estimation and artificially broaden latency distributions. For research comparing MMN between patient groups or between hemispheres, trigger correction is a prerequisite for valid conclusions.

### Cortico-Cortical Evoked Potentials (CCEPs) and SEEG Stimulation

Single Pulse Electrical Stimulation (SPES) delivered through SEEG electrode contacts generates CCEPs recorded from remote contacts. The N1 component (15–50 ms post-stimulus) reflects monosynaptic or oligosynaptic cortico-cortical conduction and is used in research to infer white matter pathway connectivity. [CITATION NEEDED: Matsumoto et al. SPES methodology; Keller et al. CCEP methodology]

The timing chain in SPES is analogous to the audio chain in Tutorial 8: stimulator software command → stimulator hardware pulse delivery (delay 1–5 ms, device-dependent, not well characterized [UNCERTAIN]) → cortical response. Analog trigger correction using the stimulator monitor output channel (if available) is directly applicable to SPES paradigms and is recommended for latency-based CCEP connectivity analyses.

CCEP-based connectivity networks derived from SPES are being investigated as research tools for characterizing epileptic network structure and potentially identifying the seizure onset zone. [CITATION NEEDED: Arnulfo et al. 2020 or similar CCEP-SOZ correlation paper] This is investigational research; no CCEP metric is validated for clinical surgical decision-making.

A 2 ms trigger jitter in SPES would produce 4 ms of N1 latency uncertainty in the averaged CCEP, representing 8–27% of the total N1 latency range — a scientifically meaningful imprecision for connectivity inference based on latency.

### High-Frequency Oscillation (HFO) Research

HFOs (ripples: 80–250 Hz; fast ripples: 250–500 Hz) are markers of epileptogenic tissue that may be time-locked to stimulation in SPES paradigms. For stimulus-locked HFO analyses:

- Jitter of sigma_t = 0.3 ms at 250 Hz introduces sigma_phi = 0.471 rad (~27°) of phase jitter, producing approximately 10.5% PLV attenuation — an acceptable degradation for most HFO detection purposes, but systematic.
- The uncorrected mean 13 ms delay at 250 Hz introduces phi_error = 2*pi*250*0.013 = 20.4 rad — completely destroying phase alignment for any high-frequency stimulus-locked analysis.
- After analog trigger correction, a 1.6 ms constant residual at 250 Hz introduces phi_residual = 2.51 rad (144°). This does not degrade HFO detection per se (it is constant, not jitter) but affects interpretation of high-frequency phase relationships between stimulus and response.

**[EXPERT NOTE: HFO analysis in the context of SPES/CCEP is entirely investigational research. Clinical interpretation regarding epileptogenic zone localization from stimulus-evoked HFOs requires specialized expertise and is NOT suitable for direct clinical application without a qualified epilepsy surgery multidisciplinary team.]**

### Visual Evoked Potentials in Occipital Lobe Epilepsy

The visual P100 component (pattern reversal VEP) and its latency are used to assess visual pathway integrity. Photodiode-based trigger correction (mentioned in Tutorial 8) is essential for accurate P100 latency measurement because consumer displays at 60 Hz introduce up to 16.7 ms of frame-refresh jitter. In occipital lobe epilepsy, where VEP findings complement MRI, this level of timing imprecision would corrupt latency comparisons between affected and unaffected hemispheres.

### Brainstem Auditory Evoked Responses (BAEPs)

For research involving BAEPs (latencies 1–10 ms), the 1.6 ms residual constant delay after Tutorial 8's correction represents 16–160% of the component latency range — clearly unacceptable. Sub-millisecond trigger precision is required for BAEP research, necessitating either hardware synchronization or a more precise analog detection method. Tutorial 8's approach alone is insufficient for BAEP work.

### Reaction Time and Cognitive Processing Speed

Digital channel parsing (Step 6 of this tutorial) enables accurate reaction time measurement in cognitive paradigms. In epilepsy research, prolonged reaction times may reflect post-ictal slowing, antiseizure medication effects, or underlying frontal/temporal network dysfunction. In frontal lobe epilepsy (FLE) and nocturnal frontal lobe epilepsy (NFLE), where ongoing frontal network dysfunction may increase intra-individual reaction time variability, millisecond-scale accuracy in response event extraction is necessary for reliable cognitive phenotyping.

---

## Connectivity Analysis Integration

Stimulus timing correction is an upstream prerequisite for all event-locked connectivity analyses. The quality of downstream connectivity measures depends directly on the precision achieved in this tutorial's workflow:

**Phase-Locking Value (PLV) and Phase-Lag Index (PLI):** Jitter attenuates observed PLV following PLV_obs = PLV_true * exp(-2*pi^2*f^2*sigma_t^2). After correction (sigma_t ≈ 0.42 ms), the attenuation at 100 Hz is ~3.4%. The 1.6 ms constant residual does not degrade PLV but introduces a systematic phase offset that grows with frequency — detectable by PLI at 40 Hz (phi = 0.40 rad = 23°).

**Granger Causality and MVAR Models:** Jitter-induced epoch misalignment increases non-stationarity of concatenated epoch data, violating MVAR stationarity assumptions. For event-related Granger analyses, corrected triggers from this workflow are required. Including the stimulus timestamp as an exogenous variable in an MVAR model is affected by any constant residual delay (it will appear as a spurious latency shift in the causal chain from stimulus to brain), though this is an uncommon analysis configuration.

**Phase-Amplitude Coupling (PAC):** Event-related PAC (e.g., stimulus-locked theta/gamma coupling) is degraded by phase jitter in the low-frequency reference. Analog trigger correction is necessary for stimulus-locked PAC analyses; intrinsic PAC unrelated to stimulus timing is unaffected.

**Source-Space Connectivity (Beamforming):** Beamformer cross-spectral density matrices (used in LCMV, DICS) are computed from epoched data. Epoch misalignment from jitter corrupts the cross-spectral density matrix in the same frequency-dependent manner as PLV. Corrected triggers therefore improve all source-space connectivity analyses downstream.

**CCEP Connectivity Networks (SEEG):** CCEP-based functional connectivity matrices (nodes = SEEG contacts, edge weights = N1 amplitude or latency) depend on trigger precision for reliable edge weight estimation. When combined with structural connectivity from DTI tractography in multimodal network analyses, artifactual degradation of functional edge weights from trigger jitter produces spurious structure-function discordance. Distinguishing true biological discordance from methodological artifact requires the trigger correction quality demonstrated in this tutorial.

**Connectivity analysis checklist derived from this tutorial:**

1. Characterize all delay sources before epoching; distinguish jittered from constant delays.
2. Correct jittered delays using analog signal-derived triggers following this tutorial's workflow.
3. Compute phi_residual(f) = 2*pi*f*delta_t_residual for the highest analysis frequency f.
4. If phi_residual > 0.2 rad, consider additional constant-delay correction.
5. For HFO-range analyses (>80 Hz), target sub-0.5 ms trigger precision; the 0.3 ms jitter in this tutorial is at the margin — correction is strongly recommended.
6. Verify that corrected (not original) event labels are used in all connectivity pipelines.
7. Report trigger correction methodology alongside connectivity methods in publications.

---

## Learning Path

**To understand this more deeply:**

- Study: FIR filter design and group delay theory — any digital signal processing textbook (e.g., Proakis & Manolakis, *Digital Signal Processing*)
- Study: Event-related potential averaging and signal-to-noise theory — Luck SJ (2014). *An Introduction to the Event-Related Potential Technique.* MIT Press.
- Study: Phase synchrony measures and jitter effects — Tallon-Baudry C, Bertrand O (1999). Oscillatory gamma activity in humans and its role in object representation. *Trends in Cognitive Sciences.* [CITATION NEEDED: verify specific jitter-PLV derivation source]
- Study: MVAR models and Granger causality — Bressler SL, Seth AK (2011). Wiener–Granger causality: a well established methodology. *NeuroImage.* 58(2):323–329.
- Study: SPES and CCEP methodology — Matsumoto R et al. (2004). Functional connectivity in the human language system. *Brain.* [CITATION NEEDED: verify full citation]; Keller CJ et al. cortico-cortical evoked potential literature [CITATION NEEDED]
- Study: MMN and its epilepsy applications — [CITATION NEEDED: MMN review in epilepsy]
- Read: Allen PJ et al. (2000). A method for removing imaging artifact from continuous EEG recorded during functional MRI. *NeuroImage.* [CITATION NEEDED: verify year and volume for gradient artifact removal reference]
- Practice: Repeat the trigger correction workflow on a dataset from a different modality (visual paradigm with photodiode, or SEEG with stimulator monitor output) and compare ERP quality before and after correction.
- Practice: Compute PLV at multiple frequencies on the same data with original vs. corrected triggers; verify that the attenuation matches the theoretical prediction from the jitter formula.

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Stimulation delay | signal | The time lag between the moment a stimulation computer records a trigger and when the stimulus physically reaches the subject's sensory system; composed of production delay, transmission delay, and hardware filter delay | Jitter, constant delay, anti-aliasing filter delay | beginner |
| Jitter (timing) | signal | Trial-to-trial variability in stimulation delay; because it varies across trials, it cannot be corrected by a fixed subtraction and instead smears the time-locked ERP in proportion to the standard deviation of the delay | Stimulation delay, constant delay, ERP averaging | intermediate |
| Constant delay | signal | A fixed, reproducible offset between a trigger timestamp and the corresponding physical event; does not degrade the shape of the averaged ERP but biases all absolute latency measurements; can be subtracted or documented in methods | Jitter, stimulation delay, latency bias | beginner |
| Anti-aliasing filter group delay | signal | The constant time shift introduced by a linear-phase FIR anti-aliasing filter applied to analog channels before sampling; equal to (N-1)/(2*fs) seconds where N is filter length; in CTF MEG systems this is exactly 4 samples on all analog channels | CTF MEG, group delay, analog channel, digital channel | intermediate |
| Analog trigger detection | algorithm | Detection of stimulus onset events directly from a continuous analog recording of the physical stimulus (audio, photodiode, stimulator monitor) rather than from the digital trigger channel; produces per-trial timestamps locked to the true physical event | Threshold crossing, reference events, photodiode correction | intermediate |
| Amplitude threshold (trigger detection) | algorithm | The detection criterion for analog trigger detection expressed as X standard deviations of the full-file signal amplitude; higher X reduces false positive rate but may miss stimuli with gradual onset ramps | Analog trigger detection, signal-to-noise ratio | intermediate |
| Rising edge detection | algorithm | Detection of the positive-going transition in an analog signal indicating stimulus onset; contrast with falling edge (stimulus offset) detection | Falling edge, analog trigger detection, stimulus onset | beginner |
| Photodiode trigger | signal | An analog signal derived from an optical sensor placed on the stimulus display screen; records actual photon emission timing, eliminating display rendering latency and software timer jitter from the trigger timing chain | Visual evoked potential, photodiode, analog trigger detection | intermediate |
| Button bouncing | signal | Mechanical oscillation of electrical switch contacts producing a burst of rapid open-close transitions in the first 1–20 ms after a genuine button press; generates spurious events on digital response channels that must be rejected by a minimum-duration gate | Digital channel, UDIO001, event rejection | intermediate |
| DC offset removal | algorithm | Subtraction of the file-global mean from an analog signal before threshold-based trigger detection; necessary when the baseline is elevated (e.g., photodiode with pull-up resistor) so that threshold is set relative to the true baseline; can bias threshold if stimulus occupies a large fraction of recording time | Analog trigger detection, baseline correction | intermediate |
| UPPT001 | software | The CTF MEG parallel port trigger channel name; carries digital integer-valued pulses from the stimulus computer; a digital channel not subject to anti-aliasing filtering | CTF MEG, digital channel, stimulus trigger | beginner |
| UADC001 | software | The CTF MEG auxiliary analog channel name used to record a copy of the audio stimulus signal; subject to anti-aliasing filtering and the associated 4-sample group delay | CTF MEG, analog channel, audio trigger | beginner |
| UDIO001 | software | The CTF MEG digital response channel name; carries integer-valued signals encoding button press states via bit-field encoding; not subject to anti-aliasing filtering | CTF MEG, digital channel, button press, button bouncing | beginner |
| Phase-locking value (PLV) | connectivity | A measure of the consistency of the phase relationship between two signals across trials or time; defined as the magnitude of the mean complex exponential of the phase difference; ranges from 0 (no synchrony) to 1 (perfect synchrony); attenuated by trigger timing jitter following PLV_obs ≈ PLV_true * exp(-sigma_phi^2/2) | Phase synchrony, trigger jitter, connectivity | advanced |
| Cortico-cortical evoked potential (CCEP) | clinical | The electrophysiological response recorded at a remote SEEG electrode contact following single-pulse electrical stimulation (SPES) at a source contact; the N1 component (15–50 ms) reflects cortico-cortical conduction velocity and is used in research to characterize epileptic network structure | SPES, SEEG, N1, CCEP connectivity, epileptic network | advanced |
| Mismatch negativity (MMN) | clinical | An ERP component approximately 100–250 ms post-stimulus generated in superior temporal gyrus and prefrontal cortex in response to an infrequent "deviant" stimulus embedded in a stream of standard stimuli; can be elicited passively without behavioral response; investigated as a marker of auditory network dysfunction in temporal lobe epilepsy | Auditory oddball, deviant, standard, temporal lobe epilepsy | intermediate |
| Over-detection offset | algorithm | The systematic delay between the true stimulus onset and the threshold-crossing time in analog trigger detection; arises because threshold crossing occurs after the first non-zero sample when the stimulus has a gradual rise time; constant across trials for reproducible stimuli, converting random jitter into a constant residual offset | Analog trigger detection, threshold crossing, residual delay | advanced |
| Residual delay | signal | The constant timing offset remaining after analog trigger correction; in Tutorial 8 this is 1.6 ms (Delay #2 minus over-detection offset); does not degrade ERP shape but introduces a frequency-dependent phase bias phi = 2*pi*f*delta_t for high-frequency connectivity analyses | Constant delay, over-detection offset, phase bias | intermediate |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 8 — Stimulation Delays](https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays)_
