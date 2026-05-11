# Technical Companion: Tutorial 12 — Artifact Detection

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Basic EEG/MEG signal concepts; Tutorial 9 (Pipeline Editor); Tutorial 10 (Artifacts Filter); Tutorial 11 (Bad Channels); familiarity with SSP/ICA conceptual principles
> **Source:** [Brainstorm Tutorial 12 — ArtifactsDetect](https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect)
> **Medical disclaimer:** Research and education only. Not medical advice. Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Overview

Tutorial 12 addresses the systematic automated detection and classification of physiological artifacts in continuous MEG and EEG recordings. At its core, artifact detection is a binary classification problem in continuous time: for every sample or epoch of a recording, a decision is made between "neural signal" and "contaminating artifact." This tutorial covers the two dominant physiological artifact sources — cardiac (ECG-referenced) and ocular (EOG-referenced) — and provides a generalizable threshold-based framework for detecting any transient signal meeting user-defined amplitude criteria. The output of this tutorial is not cleaned data; it is a structured set of event markers that serve as training data for the subsequent SSP (Signal Space Projection) cleaning step in Tutorial 13. The sensitivity/specificity tradeoff that governs every algorithmic choice here propagates directly into the quality of all downstream analyses — source localization, connectivity estimation, statistical inference — making artifact detection one of the most consequential preprocessing decisions in the entire pipeline.

---

## Mathematical Foundations

### Threshold-Based Artifact Detection

**The problem:** Physiological artifacts such as eye blinks and heartbeat-propagated fields are not constant features of the recording. They occur episodically, and their time of occurrence must be identified before they can be removed. The challenge is to distinguish these transient artifacts from the ongoing neural signal in a principled, automatable way.

**Mathematical formulation:**

```
1. Apply bandpass filter:  x_f(t) = H(f_low, f_high) * x(t)
2. Compute threshold:      T = N * sigma(x_f)
3. Detect events:          mark local maxima where |x_f(t)| > T
4. Apply refractory period: remove duplicate events where delta_t < t_min
```

Where:

| Variable | Definition | Units/Range |
|---|---|---|
| x(t) | Raw signal at reference channel | microvolts (EEG/EOG) or femtotesla (MEG) |
| H(f_low, f_high) | Zero-phase bandpass filter kernel | — |
| f_low, f_high | Bandpass filter cutoff frequencies | Hz |
| x_f(t) | Bandpass-filtered signal | same as x(t) |
| sigma(x_f) | Standard deviation of filtered signal | same as x(t) |
| N | Threshold multiplier | dimensionless; 2 for EOG, 4 for ECG |
| T | Detection threshold | same as x(t) |
| t_min | Minimum inter-event interval (refractory period) | ms; 500 ms for ECG-type |

**Derivation sketch:** The detector is a matched filter approximation. The bandpass filter H(f_low, f_high) acts as an approximate matched filter for the spectral profile of the target artifact. By concentrating signal energy in the frequency band where the artifact-to-signal ratio is largest, the filter maximizes the z-score of the artifact relative to background noise. The threshold T = N * sigma is then applied to this enhanced signal. For a zero-mean Gaussian distribution, the probability of a single sample exceeding N standard deviations is: P(|z| > N) = 2 * (1 - Phi(N)), where Phi is the standard normal CDF. At N = 2: P ≈ 0.046 (4.6% of samples by chance). At N = 4: P ≈ 0.000063 (0.006%). The higher threshold for ECG-type events (N = 4) reflects the lower expected event rate: heartbeats occur ~1.3 times per second, so a threshold with 4.6% false-positive rate would produce ~300 false detections per minute — vastly exceeding the true rate of ~77 per minute.

**Interpretation:** A detected event timestamp marks the moment when the bandpass-filtered reference channel signal most likely contains the target artifact. The event is used downstream as the time-lock for SSP epoch extraction, not as the complete artifact epoch itself.

---

### Median Absolute Deviation (MAD) as Robust Threshold Basis

**The problem:** Standard deviation is inflated by large-amplitude outliers (e.g., epileptic spikes), causing threshold T = N * sigma to be artificially high. This leads to under-detection of artifacts in recordings with frequent epileptic discharges.

**Mathematical formulation:**

```
MAD = median( |x_i - median(x)| )
sigma_equivalent = 1.4826 * MAD
```

| Variable | Definition | Units/Range |
|---|---|---|
| x_i | Signal sample i | microvolts or fT |
| median(x) | Median of all samples | same as x_i |
| MAD | Median absolute deviation | same as x_i |
| 1.4826 | Consistency factor | dimensionless (valid under Gaussian assumption) |
| sigma_equivalent | MAD-based estimate of standard deviation | same as x_i |

**Derivation sketch:** For a Gaussian distribution N(mu, sigma), the expected value of |x - mu| for a single sample is sigma * sqrt(2/pi). The median of |x - mu| is sigma * Phi^{-1}(3/4), where Phi^{-1}(3/4) ≈ 0.6745. Therefore sigma = MAD / 0.6745 = 1.4826 * MAD. The median is insensitive to outliers because moving a single extreme value does not change the central 50% of the distribution from which the median is computed.

**Interpretation:** Using MAD rather than standard deviation as the threshold basis produces a threshold anchored to the typical background noise level rather than to the distribution including artifact and spike events. For epilepsy recordings where epileptic discharges inflate sigma, MAD-based thresholds are the preferred choice.

---

### Peak-to-Peak Amplitude and Signal Gradient

**The problem:** Some artifact types — saturated channels, electrode pops — are better characterized by their extreme amplitude range or their rate of signal change than by their spectral content. Dedicated formulas address these.

**Peak-to-peak formulation:**
```
PtP(t, w) = max(x[t : t+w]) - min(x[t : t+w])
```

**Signal gradient formulation:**
```
G(t) = |x(t+1) - x(t)| / dt
```

| Variable | Definition | Units/Range |
|---|---|---|
| x[t : t+w] | Signal samples within window of width w | microvolts |
| w | Window width | samples or ms |
| G(t) | Signal gradient at time t | microvolts/ms |
| dt | Sampling interval | ms |

**Interpretation:** Peak-to-peak detects channels with consistently extreme amplitude range (dead channels near zero; saturated channels at ADC maximum). Signal gradient detects abrupt discontinuities characteristic of electrode pops, which have a step-function time-domain profile with theoretically infinite gradient at the transition. Because true neural signals change smoothly (bounded by dendritic time constants and conduction velocities), large G(t) values reliably indicate artifactual transitions.

---

### Shape Correlation Classification

**The problem:** Detected events of the same type exhibit morphological variability across occurrences. Including atypical events in SSP training contaminates the spatial filter estimate. A clustering step is needed to separate morphologically coherent events from outliers.

**Mathematical formulation:**
```
r_ij = corr(w_i, w_j)   for all pairs (i, j) of detected events

Group events into clusters C_k where:
  for all i, j in C_k: r_ij >= r_threshold (= 0.8)
Delete cluster C_k if |C_k| < n_min (= 5)
```

| Variable | Definition | Units/Range |
|---|---|---|
| w_i | Waveform of event i (multi-channel or single-channel time window) | microvolts or fT |
| r_ij | Pairwise waveform correlation between events i and j | -1 to +1 |
| r_threshold | Minimum correlation for grouping | 0–1; default 0.8 |
| C_k | Event cluster k | set of event indices |
| n_min | Minimum events per cluster for retention | positive integer; default 5 |

**Derivation sketch:** The correlation metric is [UNCERTAIN: the tutorial does not specify whether Pearson correlation, normalized cross-correlation, or another similarity measure is used. Pearson correlation of fixed-length time windows centered on detected events is the most common implementation in EEG processing pipelines]. The clustering algorithm is implicitly a threshold-based graph clustering: events are nodes; edges connect pairs with r_ij >= 0.8; connected components form clusters.

**Interpretation:** The primary cluster (largest membership) contains the dominant, stereotyped artifact morphology used for SSP training. Minority clusters are either secondary artifact variants (e.g., ectopic heartbeats) or mis-detections. Categories below n_min = 5 are deleted because they cannot support stable spatial component estimation.

---

### Remove Simultaneous Events: Temporal Proximity Test

**The problem:** A blink and a heartbeat occurring within the same short time window produce a composite waveform in the MEG/EEG signal. Including such composite events in either the cardiac or blink SSP training set introduces cross-contamination between the two artifact spatial patterns.

**Mathematical formulation:**
```
Remove event e_cardiac if there exists any e_blink such that:
|t(e_cardiac) - t(e_blink)| < delta_t_min (= 250 ms)
```

| Variable | Definition | Units/Range |
|---|---|---|
| t(e_cardiac) | Timestamp of a cardiac event | seconds |
| t(e_blink) | Timestamp of a blink event | seconds |
| delta_t_min | Minimum temporal separation threshold | ms; default 250 ms |

**Interpretation:** The 250 ms window was chosen to encompass the temporal extent of both artifact waveforms: the QRS artifact in MEG spans approximately 100–200 ms; the blink onset extends approximately 100–400 ms. Any cardiac event within 250 ms of a blink is likely to co-occur with substantial blink-related field distortion. The direction of removal (cardiac events removed, blink events preserved) is asymmetric: blink events are fewer and therefore each is more valuable, while the loss of a small fraction of the ~464 cardiac events is statistically negligible for SSP computation quality.

---

## Signal Processing and Neuroimaging Concepts

### Cardiac Artifact in MEG and EEG

**What it is:** The cardiac artifact is the electromagnetic contamination of MEG/EEG recordings by the heart's electrical activity. Two physically distinct mechanisms contribute. First, the magnetohydrodynamic (MHD) effect: blood flowing through the aorta during systole generates an electrical current in the ambient magnetic field, which in turn produces a detectable magnetic field at MEG sensors. Second, volume conduction: the QRS complex electrical field propagates through the body and reaches scalp EEG electrodes through volume-conducted currents. Both produce a waveform time-locked to the R-peak of the QRS complex.

**Why Brainstorm uses ECG-based detection:** The ECG reference channel provides a high-amplitude, high-signal-to-noise-ratio recording of the R-peak from the originating source. By detecting R-peaks on the ECG channel, the algorithm identifies the artifact's timing precisely without requiring any assumption about its appearance in MEG/EEG channels. This approach remains valid even when the cardiac artifact is small relative to neural signal in specific sensor channels, because the ECG reference is always dominated by cardiac activity.

**Key parameters and their effect:**
- Reference channel (ECG): must show clean QRS morphology; saturation or noise causes missed or false detections
- Time window (All file vs. subset): using the full file maximizes statistical power for SSP computation; restricting to a clean segment sacrifices event count for quality
- Expected event count: verification formula is N_expected = bpm * T_recording / 60; deviations >20% warrant investigation

**Edge cases:**
- Ectopic beats (PVCs, PACs): altered QRS morphology that may be missed by amplitude-threshold detectors or require a separate shape cluster
- Ictal tachycardia: inter-beat interval shortens during temporal lobe seizures; a detector assuming fixed bpm range may misclassify or miss ictal beats
- MHD T-wave enhancement at 3T: in EEG-fMRI contexts, the T-wave can exceed R-peak amplitude, causing T-wave false detections as "heartbeats"

---

### Blink Artifact (Corneoretinal Potential)

**What it is:** Eye blink artifacts arise from the corneoretinal potential — a standing electrical dipole of approximately 0.4–1.0 mV between the electrically positive cornea and the electrically negative retina. During a blink, the eyelid sweeps the cornea downward, moving this dipole and generating a large-amplitude, slow potential change at frontal EEG electrodes and a spatially distributed magnetic field at anterior MEG sensors. The VEOG waveform morphology is characteristic: a fast asymmetric onset (~100 ms for eyelid closure) followed by a slower return to baseline (~200–300 ms for eyelid opening), resulting in a triangular or bell-shaped profile. Frequency content is primarily 1–10 Hz.

**Why Brainstorm uses VEOG-based detection:** The vertical electrooculogram (VEOG) electrode pair, positioned above and below one eye, captures the maximal amplitude change from the downward-moving corneoretinal dipole. HEOG captures horizontal saccades, not blinks, because the electrode pair at the outer canthi detects lateral dipole movement rather than vertical movement. Applying the blink detection algorithm to HEOG would systematically mis-identify saccade events as blinks, corrupting the blink training set for SSP.

**Key parameters and their effect:**
- Reference channel (VEOG vs. HEOG): VEOG is mandatory; HEOG captures orthogonal eye movement type
- Frequency band for custom detection (1.5–15 Hz): captures blink energy while excluding slow drift (below 1.5 Hz) and cardiac/muscle content (above 15 Hz)
- Threshold (2 x std): lower threshold appropriate for frequent events; may require adjustment for low-blink-rate subjects

**Edge cases:**
- Very low blink rates (task-engaged subjects): few training events may under-power SSP computation; consider ICA as alternative
- Asymmetric blinks (oculomotor palsy, nystagmus): shape classification separates symmetric from asymmetric blinks, but the SSP component derived from symmetric events may not clean asymmetric ones
- Patients with dry eye or high spontaneous blink rate: excessive events inflate SSP training set without quality concern, but careful shape classification ensures only stereotyped events are retained

---

### Threshold Detection Sensitivity/Specificity Tradeoff

**What it is:** The central statistical challenge of threshold-based artifact detection. For a threshold set at N standard deviations, the false positive rate (probability of detecting an artifact when none is present) and the true positive rate (probability of detecting a genuine artifact) are both functions of N. The optimal N depends on the ratio of true artifact event rate to signal sampling rate.

For a Gaussian noise signal:
- At N = 2: ~4.6% of samples exceed threshold by chance (one-sided: 2.3%)
- At N = 3: ~0.27% of samples exceed threshold by chance
- At N = 4: ~0.006% of samples exceed threshold by chance

At a 1000 Hz sampling rate, a 360-second recording contains 360,000 samples. At N = 2, approximately 16,560 samples would exceed threshold by chance in a Gaussian signal — far exceeding the expected 15 blink events. This means the signal must be bandpass filtered to suppress non-artifact energy before thresholding; the filter is what creates the detection specificity, not the threshold alone.

**Edge cases in epilepsy recordings:** Epileptic spikes inflate the recording-wide standard deviation, causing N-sigma thresholds to be set too high. A recording with frequent 500-microvolt spikes will have a standard deviation three to five times larger than an artifact-free recording, making the effective threshold much more stringent than intended. MAD-based thresholds are the correct solution in this context.

---

### Signal Space Projection (SSP) — Conceptual Prerequisites from This Tutorial

**What it is:** SSP is a spatial filtering technique that projects the multi-channel MEG/EEG signal into a subspace orthogonal to the identified artifact spatial patterns. The artifact patterns (components) are estimated from the multi-channel signal averaged over the artifact event epochs identified in Tutorial 12. The quality of SSP cleaning in Tutorial 13 is therefore entirely dependent on the quality of the artifact event timestamps produced in Tutorial 12.

**Why detection quality determines cleaning quality:** SSP cleaning subtracts from the data the projection onto the artifact subspace: x_clean(t) = x(t) - P * x(t), where P is the projector matrix. P is estimated from the training data epochs. If the training epochs contain composite artifact events (cardiac + blink), the estimated P captures a mixed spatial pattern, leading to incomplete removal of both artifacts and potential suppression of genuine neural signal that shares spatial patterns with the contaminated SSP component.

**Brainstorm-specific connection:** The event markers named "cardiac" and "blink" produced in Tutorial 12 are read directly by the SSP computation process in Tutorial 13 ("Compute SSP projectors"). The event names must match exactly between the detection step and the SSP step.

---

### Ballistocardiogram (BCG) Artifact — EEG-fMRI Context

**What it is:** A distinct cardiac artifact type that occurs only in simultaneous EEG-fMRI recordings. When electrode leads move through the strong static magnetic field (B0, 1.5T or 3T) of the MRI scanner due to cardiac-related pulsatile mechanical motion of the head, an electromotive force (EMF) is induced in each lead according to Faraday's law: V_induced = -dPhi/dt, where Phi is the magnetic flux through the lead loop. This produces a large (50–200 microvolt at 3T) artifact in all EEG channels, time-locked to but morphologically different from the QRS complex. BCG artifact latency is approximately 200–400 ms after the R-peak. This tutorial does not cover EEG-fMRI recording, but the cardiac event detection mechanism demonstrated in Step 2 is directly reused for BCG epoch extraction in EEG-fMRI preprocessing workflows.

---

### Gradient Artifact — EEG-fMRI Context

**What it is:** Massive periodic voltage bursts induced in EEG electrode leads by the rapidly switching magnetic field gradients of the MRI scanner during slice acquisition. Amplitude is typically 1–10 millivolts, approximately 1,000 times larger than typical EEG signal. The gradient artifact is synchronized with MRI acquisition timing (TR and slice TR intervals). Unlike the cardiac and ocular artifacts targeted in Tutorial 12, gradient artifacts cannot be addressed by the threshold-based methods described here; they require Average Artifact Subtraction (AAS) synchronized to MRI slice timing triggers. This context is included because researchers extending Brainstorm workflows to EEG-fMRI must recognize that the preprocessing sequence changes fundamentally: gradient artifact removal must precede heartbeat and blink detection.

---

### Head Position Indicator (HPI) and MEG Movement Detection

**What it is:** MEG systems use small electromagnetic coils placed on anatomical fiducials (nasion, left and right preauricular points) that continuously emit sinusoidal signals at known frequencies. The MEG sensor array measures these signals in real time, allowing continuous computation of head position and orientation relative to the dewar. Brainstorm's "Detect movement" process compares instantaneous head position to the initial digitized position; segments exceeding a displacement threshold are flagged as movement artifacts.

**Why it matters for source localization:** The boundary element model (BEM) used for MEG source localization is computed from the head's position at the beginning of the recording (initial HPI digitization). If the head moves by several millimeters during the recording, the actual head-to-sensor geometry differs from the model, introducing systematic source localization errors. In epilepsy MEG where source localization guides surgical planning, HPI-detected movement exceeding the model's accuracy tolerance invalidates the source estimate for affected time segments. In pediatric epilepsy MEG, movement contamination is frequently the dominant data quality issue.

---

## Brainstorm Implementation Details

**Internal data structures:** Detected artifact events are stored in the events field of the raw recording's data structure in the Brainstorm protocol folder (`data/<subject>/<condition>/@raw*.mat`). Each event category is a struct with fields: label (string), color, epochs (timestamps in seconds), channels (cell array, empty for simple events), notes. The events field is a struct array where each element is one event category.

**Event naming convention:** The names "cardiac" and "blink" are user-defined but become the keys that SSP computation in Tutorial 13 uses to locate training epochs. Changing event names after detection without updating SSP references breaks the pipeline.

**Pipeline scripting implications:** All detection steps (Detect heartbeats, Detect eye blinks, Remove simultaneous, Detect custom events) are accessible as process functions in the Brainstorm pipeline editor and scripting API. The pipeline demonstrated in Step 5 (applying the same parameters to run #02) directly generalizes to scripted batch processing across arbitrarily large recording collections. Process function names: `process_evt_detect_ecg`, `process_evt_detect_eog`, `process_evt_remove_simult` [UNCERTAIN: exact API function names; verify against current Brainstorm API documentation].

**Brainstorm-specific parameter storage:** Saved pipeline scripts (`.bst` files) store all detection parameters, enabling exact reproduction of the same detection pipeline on new recordings. This is essential for multi-subject epilepsy studies where methodological consistency must be documented.

---

## Limitations and Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| Reference channel quality | ECG or EOG channel must cleanly record the target artifact | Saturated ECG, disconnected EOG electrode, or excessive impedance |
| Gaussian noise distribution for threshold | The threshold T = N * sigma assumes background noise is approximately Gaussian | Epilepsy recordings with frequent spikes inflate sigma; use MAD-based threshold instead |
| Artifact morphology consistency within type | All cardiac events have similar enough waveforms to be captured by a common SSP component | Frequent ectopic beats, respiratory modulation, or head position changes create morphological variability requiring shape classification or multiple SSP components |
| Stationarity of artifact | Artifact amplitude and morphology are stable throughout the recording | ECG electrode degradation over multi-day monitoring, ictal tachycardia, electrode displacement during seizures |
| Absence of overlap with genuine neural events | Detected artifact timestamps mark artifact-only, not artifact-plus-spike composite events | High IED rate (>1 spike/min) in drug-resistant epilepsy; SSP cleaning may attenuate genuine spikes that co-occur with cardiac artifacts |
| Artifact events are correctable (not saturation) | SSP cleaning can reduce artifact amplitude to negligible levels | Amplifier saturation, clipping, or > 500 microvolt cable noise — these require bad segment marking (Tutorial 14), not SSP |
| Heart rate within normal range | QRS detection assumes inter-beat interval falls within physiologically expected range | Ictal bradycardia or tachycardia during seizures; arrhythmia in patients with cardiac comorbidities |

**What to do when assumptions break:**
- Saturated/absent reference channel: use manual event marking (Tutorial 7) as fallback, or use a different reference channel if available (auxiliary ECG from recording system).
- Non-Gaussian distribution in epilepsy data: switch to MAD-based threshold; calibrate detection on confirmed interictal, artifact-free baseline segments only.
- High IED-artifact overlap: visually inspect SSP-cleaned data around known IED times to confirm spike morphology is preserved; consider ICA as alternative (allows more selective component rejection).
- Peri-ictal artifact during seizures: run artifact detection only on interictal segments; mark peri-ictal segments as bad (Tutorial 14) rather than attempting automated artifact detection during ictal periods.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Brainstorm threshold detection (this tutorial) | Simple, fast, transparent, works with single reference channel, no parameter estimation required beyond threshold | Requires clean reference channel; threshold choice is heuristic; does not adapt to signal changes over recording | Routine MEG/EEG with good ECG/EOG channels; batch processing of large datasets; first-pass detection before SSP |
| Pan-Tompkins QRS detector | Designed specifically for R-peak detection; adaptive thresholding accounts for amplitude variation; robust to moderate ECG noise | More complex implementation; requires tuning for non-standard ECG electrode configurations | When ECG signal quality is moderate and simple amplitude threshold produces unreliable detections [CITATION NEEDED: Pan and Tompkins (1985). A real-time QRS detection algorithm. IEEE Trans Biomed Eng.] |
| Template matching (cross-correlation) | Most robust to waveform variability if a clean template is available; discriminates target waveform from spectrally similar noise | Requires a representative template; fails if artifact morphology shifts substantially from template | When artifact morphology is known and consistent; useful for multi-session studies where a reference session provides the template |
| ICA (Independent Component Analysis) | Does not require dedicated reference channels (ECG/EOG optional); can separate multiple overlapping artifact types; provides interpretable spatial components | Computationally expensive; requires sufficient data (typically >10 minutes); component selection requires expertise; mixing epileptic components with artifact components is a risk in epilepsy data | When reference channel quality is insufficient for threshold detection; when multiple artifact types overlap; when SSP produces inadequate cleaning |
| Automated IED detection (purpose-built) | Incorporates morphological constraints (duration, sharpness, slow wave); designed specifically for the epileptic spike waveform | Not a Brainstorm-native tool in the standard tutorial workflow; high false-positive rates for some algorithms; population-specific calibration needed | When the goal is to detect interictal discharges rather than physiological artifacts; Tutorial 12's custom detector is not recommended for this purpose |
| Manual marking (Tutorial 7) | Perfect sensitivity and specificity when performed by expert; no algorithm assumptions | Not scalable to long recordings; operator-dependent; fatiguing; introduces inter-rater variability | When automated detection fails; when recording quality is insufficient for any algorithm; as ground truth validation for automated methods |

---

## Epilepsy Research Applications

### Cardiac Artifact as Interictal Spike Mimicker

The cardiac artifact waveform, after propagation through a common-average reference EEG montage, produces a sharp deflection with a 20–80 ms duration that is morphologically indistinguishable from an interictal spike in temporal electrodes. In SEEG recordings with deep mesial temporal contacts near major vascular structures, cardiac artifact amplitude can reach 100–500 microvolts — within the amplitude range of genuine hippocampal interictal spikes. An experienced epileptologist distinguishes these events by their strict time-locking to the ECG channel, their field distribution across contacts (which follows cardiac dipole geometry rather than local neural field topology), and the absence of after-going slow waves. Systematic cardiac event marking and SSP/ICA cleaning is therefore not a peripheral quality step — it is required for the validity of any automated or manual interictal spike analysis in temporal lobe epilepsy. [CITATION NEEDED: systematic comparison of cardiac artifact morphology and interictal discharge morphology in mesial temporal SEEG]

### Blink Artifacts and False Frontal Spike Detections

Blink artifacts are the leading cause of false positive frontal interictal discharge detections in automated scalp EEG spike detection systems. The rapid onset phase of the blink waveform in frontal channels has amplitude and duration within the range of genuine frontal interictal discharges in frontal lobe epilepsy (FLE). Studies relying on automated spike detection without pre-cleaning ocular artifacts systematically over-report frontal interictal activity. The clinical implication is that an apparent high frontal IED rate may, in part, reflect detection of unremoved blink artifacts rather than genuine epileptiform activity. [CITATION NEEDED: systematic review of false positive rates from blink artifacts in automated IED detection; see Barkmeier et al. and Jing et al. for general IED detection performance data — CITATION NEEDED for blink-specific false positive quantification]

### Artifact-Connectivity Interaction in Epilepsy Network Research

The cardiac artifact generates a spectrally broadband, quasi-periodic signal at the heart rate (~1.3 Hz at 77 bpm) and harmonics (~2.6, 3.9, 5.2 Hz). This overlaps directly with the delta (1–4 Hz) and theta (4–8 Hz) frequency bands in which interictal connectivity patterns of epileptic networks are commonly characterized. Any connectivity metric computed from uncleaned MEG/EEG — coherence, Phase-Locking Value (PLV), Amplitude Envelope Correlation (AEC) — will show artifactually elevated coupling at cardiac harmonics across all sensor pairs. Research studies reporting delta-band coherence or PLV as a measure of epileptic network synchrony without documented cardiac artifact removal are methodologically vulnerable. [CITATION NEEDED: systematic quantification of cardiac artifact impact on delta-band connectivity in epilepsy MEG/EEG]

### Threshold Calibration in Drug-Resistant Epilepsy (DRE) Datasets

Drug-resistant epilepsy patients (ILAE 2010 definition: failure of adequate trials of two tolerated, appropriately chosen antiseizure drug schedules to achieve sustained seizure freedom — Kwan et al., 2010, Epilepsia [CITATION NEEDED: Kwan P et al. Definition of drug resistant epilepsy. Epilepsia. 2010]) exhibit higher seizure frequencies, greater medication burden altering cardiac and muscle artifact characteristics, and more frequent SEEG electrode movement artifacts during hypermotor seizures. Standard artifact detection thresholds calibrated on healthy-volunteer recordings are not directly transferable to DRE datasets. MAD-based thresholds calibrated on confirmed interictal, artifact-free segments are the correct approach.

### High-Frequency Oscillations and Artifact Detection Band Overlap

High-frequency oscillations (HFOs: ripples 80–250 Hz, fast ripples 250–500 Hz) are being investigated as biomarkers of the seizure onset zone and epileptogenic tissue. [CITATION NEEDED: Jacobs J et al. High-frequency oscillations (HFOs) in clinical epilepsy. Progress in Neurobiology. 2012] Threshold-based artifact detectors operating in the HFO frequency band must be calibrated with awareness that genuine HFO events will trigger amplitude thresholds. Any preprocessing pipeline that uses amplitude or gradient thresholding in the 80–500 Hz range must treat detected events as potential HFOs requiring visual verification, not automatic artifact rejection. [RESEARCH AND EDUCATION ONLY — HFO analysis is investigational and not validated for clinical use.]

### Peri-Ictal Artifact and Seizure Onset Preservation

Seizures are frequently accompanied by vigorous movement (particularly in frontal lobe epilepsy and secondarily generalized seizures), which produces large-amplitude, broadband movement artifacts that can saturate SEEG amplifiers and completely mask seizure onset. Artifact detection algorithms calibrated on interictal segments will trigger extensively during ictal periods. The critical methodological decision is to run automated artifact detection only on interictal segments and treat peri-ictal segments separately — either by manual review or by using purpose-built seizure detection algorithms that distinguish movement artifact from ictal onset patterns. Automated artifact rejection that indiscriminately removes peri-ictal data defeats the primary purpose of epilepsy monitoring recordings.

### IED-Connectivity Interaction: A Dual-Purpose Consideration

Interictal epileptiform discharges (IEDs) are genuine brain events that pose a dual challenge for connectivity analysis. If IED-containing epochs are included in connectivity estimation, the connectivity matrix will reflect IED propagation topology (seizure onset zone to surrounding regions) rather than background functional connectivity. If they are excluded, the background connectivity estimate is cleaner but the epileptic network's propagation structure is not captured. Both approaches answer different scientific questions and both are methodologically defensible; however, mixing IED-containing and IED-free epochs produces an estimate that represents neither. The generic threshold-based detection described in Tutorial 12 can serve as a first-pass IED detection tool when applied with an appropriate broadband filter (approximately 0.5–70 Hz), though purpose-built IED detectors incorporating morphological constraints are preferred.

---

## Connectivity Analysis Integration

The artifact detection steps performed in Tutorial 12 are prerequisites for valid connectivity estimation in all downstream analyses. The specific connectivity implications by artifact type are:

**Cardiac artifact:** Inflates all bivariate connectivity metrics (coherence, PLV, AEC, Granger causality) at the cardiac fundamental frequency (~1.3 Hz) and harmonics, with effects extending across the delta band. Phase-Lag Index (PLI) and weighted PLI provide partial but not complete protection because the cardiac artifact is not strictly zero-lag at all sensor pairs. Complete SSP or ICA removal, enabled by the accurate event marking performed in Tutorial 12, is required before any delta- or theta-band connectivity analysis.

**Blink artifact:** Preferentially inflates frontal-frontal and frontal-temporal connectivity in the delta and theta bands during blink events. Phase-Amplitude Coupling (PAC) is particularly vulnerable: the slow blink waveform provides a spurious "low-frequency phase" that can appear to couple with high-frequency amplitude content in frontal channels, producing false frontal theta-gamma PAC signatures.

**Gradient (electrode pop) artifact:** Step-function and impulse-function discontinuities in the time domain have power at all frequencies in the Fourier domain. A single undetected electrode pop in a 10-minute recording inflates broadband spectral connectivity estimates for that channel pair across all frequencies. Gradient threshold detection (Step 9) directly serves connectivity analysis quality by identifying and marking such events for exclusion.

**Movement artifact:** Head movement introduces a time-varying transformation between neural sources and sensor array, violating the stationarity assumption underlying most connectivity estimation methods. Movement detection (Step 9) identifies segments where this assumption is violated.

**Graph theory impact:** Artifact-inflated connectivity matrices produce graphs with artifactually elevated degree, clustering coefficient, and betweenness centrality for artifact-contaminated channels. In epilepsy hub analysis where high betweenness centrality is used to identify putative seizure onset zone (SOZ) hubs, a single artifact-contaminated channel could produce a false hub detection that misdirects the surgical hypothesis. Artifact detection quality therefore propagates directly to the validity of graph-theoretic epileptic network characterization.

---

## Learning Path

**To understand this more deeply:**

- Study: Signal processing fundamentals — bandpass filtering (FIR vs. IIR design), z-score thresholding, matched filtering theory
- Study: ECG physiology — P-QRS-T complex generation, R-peak detection algorithms, cardiac cycle variability
- Study: Ocular electrophysiology — corneoretinal potential, VEOG vs. HEOG electrode configurations, blink biomechanics
- Read: Pan J, Tompkins WJ. A real-time QRS detection algorithm. IEEE Trans Biomed Eng. 1985;32(3):230-236. [CITATION NEEDED: verify exact citation]
- Read: Allen PJ, Josephs O, Turner R. A method for removing imaging artifact from continuous EEG recorded during functional MRI. Neuroimage. 2000;12(2):230-239. [CITATION NEEDED: verify exact citation for AAS gradient artifact removal]
- Read: Niazy RK, Beckmann CF, Iannetti GD, Brady JM, Smith SM. Removal of FMRI environment artifacts from EEG data using optimal basis sets. Neuroimage. 2005;28(3):720-737. [CITATION NEEDED: verify exact citation for OBS BCG removal]
- Read: Uriguen JA, Garcia-Zapirain B. EEG artifact removal — state-of-the-art and guidelines. J Neural Eng. 2015;12(3):031001. [CITATION NEEDED: verify exact citation]
- Practice: Run the complete detection pipeline on the tutorial dataset, vary the threshold N from 1 to 6, and plot detection count vs. N to visualize the sensitivity/specificity tradeoff empirically
- Practice: Compute sigma and MAD on a simulated signal with added spike events; verify that MAD-based threshold is more stable than sigma-based threshold as spike rate increases
- Practice: In Tutorial 13 (SSP), compare cleaning quality with and without the "Remove simultaneous" step to observe how composite events degrade SSP component purity

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Cardiac artifact | signal | Contamination of MEG/EEG recordings by electromagnetic fields generated by cardiac muscle contractions, appearing as a regular pulsatile waveform time-locked to the QRS complex. Arises via two mechanisms: volume conduction of cardiac electrical activity, and the magnetohydrodynamic (MHD) effect in MEG. | ECG, QRS complex, SSP, cardiac event marker | beginner |
| Blink artifact | signal | Large-amplitude, low-frequency (1–10 Hz) deflection in frontal MEG/EEG sensors caused by the movement of the corneoretinal dipole during eyelid closure. Amplitude typically 50–200 microvolts in VEOG; projects strongly to frontal sensors. | VEOG, corneoretinal potential, SSP, EOG | beginner |
| Electrooculogram (EOG) | signal | Recording of the potential changes caused by eye movement and blinking, measured by electrodes placed near the eyes. VEOG (vertical electrooculogram) captures blinks; HEOG (horizontal electrooculogram) captures lateral saccades. | Blink artifact, VEOG, HEOG, saccade artifact | beginner |
| QRS complex | signal | The largest and sharpest deflection in the electrocardiogram (ECG) waveform, lasting approximately 80–120 ms, corresponding to rapid ventricular depolarization. The R-peak is the highest-amplitude feature and serves as the timing reference for heartbeat artifact event marking. | ECG, cardiac artifact, R-peak detection | beginner |
| Threshold-based detection | algorithm | Artifact detection strategy that marks time points where a bandpass-filtered reference channel signal exceeds N standard deviations (or N times the median absolute deviation) above the baseline. Combines a bandpass filter (as approximate matched filter) with z-score thresholding and an optional refractory period. | Bandpass filter, z-score, MAD, artifact event marker | intermediate |
| Median absolute deviation (MAD) | statistics | A robust estimator of signal spread defined as MAD = median(|x_i - median(x)|). More resistant to outliers than standard deviation; preferable as the threshold basis for epilepsy recordings where epileptic spikes inflate the recording-wide standard deviation. Converts to standard-deviation equivalent by multiplying by 1.4826 under Gaussian assumption. | Standard deviation, threshold detection, robust statistics | intermediate |
| Shape correlation classification | algorithm | A post-detection clustering step that groups detected artifact events into morphological subcategories based on pairwise waveform correlation above a threshold (default 0.8). Categories below a minimum count threshold (default 5) are deleted. Serves to separate stereotyped artifact waveforms from atypical events and mis-detections before SSP training. | Pearson correlation, SSP, event clustering, artifact event marker | intermediate |
| Remove simultaneous events | algorithm | A Brainstorm process that deletes artifact event markers of one type (e.g., cardiac) when they occur within a specified time window (default 250 ms) of another event type (e.g., blink). Prevents composite artifact waveforms from contaminating SSP training sets for either artifact type. | SSP, artifact event marker, temporal proximity, cardiac artifact, blink artifact | intermediate |
| Signal gradient | signal | The first temporal derivative of the signal, approximated as G(t) = |x(t+1) - x(t)| / dt. Large gradient values indicate abrupt signal discontinuities, characteristic of electrode pop artifacts (step-function time profiles). Used for detecting electrode contacts with impulsive, non-physiological signal transitions. | Electrode pop artifact, peak-to-peak amplitude, threshold detection | intermediate |
| Corneoretinal potential | signal | The standing electrical potential difference of approximately 0.4–1.0 mV between the electrically positive cornea and the electrically negative retina. The source of the EOG signal and of blink artifacts in EEG/MEG. Modulated by ambient light level through retinal adaptation. | Blink artifact, EOG, VEOG | intermediate |
| Ballistocardiogram (BCG) artifact | signal | An artifact in simultaneous EEG-fMRI recordings arising from pulsatile mechanical motion of EEG electrode leads in the static magnetic field (B0) of the MRI scanner. Generated by Faraday induction. Amplitude is 50–200 microvolts at 3T, time-locked to the cardiac R-peak but delayed by approximately 200–400 ms. Removed by Average Artifact Subtraction (AAS) or Optimal Basis Set (OBS) decomposition. | Cardiac artifact, EEG-fMRI, Average Artifact Subtraction, Faraday induction | advanced |
| Magnetohydrodynamic (MHD) effect | signal | Generation of an electrical current and associated magnetic field by electrically conducting blood flowing through the aorta in the ambient magnetic field. Contributes to cardiac artifact in MEG and to T-wave enhancement in ECG recorded inside MRI scanners, where T-wave amplitude may exceed R-peak amplitude at 3T. | Cardiac artifact, ECG, MEG, BCG artifact | advanced |
| Head Position Indicator (HPI) | signal | Small electromagnetic coils attached to anatomical fiducial landmarks on the MEG subject's head, emitting sinusoidal signals at known frequencies. The MEG sensor array measures these signals continuously, allowing real-time computation of head position and orientation relative to the dewar. Foundation of MEG movement detection and coregistration accuracy monitoring. | MEG, coregistration, movement artifact, BEM | intermediate |
| Average Artifact Subtraction (AAS) | algorithm | The principal algorithm for gradient artifact removal in EEG-fMRI. Computes a template of the artifact by averaging multiple artifact epochs time-locked to the MRI slice acquisition trigger or to the cardiac R-peak (for BCG), then subtracts the template from continuous EEG. Effective when artifact morphology is consistent across epochs. | Gradient artifact, BCG artifact, EEG-fMRI, template subtraction | advanced |
| Artifact event marker | software | A timestamp annotation stored in a Brainstorm recording data structure (.mat file events field) labeling the occurrence of a specific artifact type. Used as training data for SSP projector computation (Tutorial 13) and ICA component identification. The event name string is the key linking detection (Tutorial 12) to cleaning (Tutorial 13). | SSP, ICA, event markers, Brainstorm data structure | beginner |
| Pan-Tompkins algorithm | algorithm | A widely used R-peak detection algorithm for ECG signals, using sequential differentiation, squaring, moving window integration, and adaptive thresholding to robustly identify QRS complex peaks. More robust to moderate ECG noise than simple amplitude thresholding. The algorithm used by Brainstorm's Detect heartbeats process is not confirmed in the tutorial source; Pan-Tompkins is one likely candidate. | QRS complex, R-peak detection, cardiac artifact, threshold detection | advanced |

---
_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 12 — ArtifactsDetect](https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect)_
