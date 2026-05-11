# Technical Companion: Tutorial 14 — Additional Bad Segments

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Basics of EEG/MEG signal acquisition; spectral analysis (Fourier transform, bandpass filtering); principal component analysis (PCA); Tutorial 10 (ArtifactsFilter), Tutorial 11 (BadChannels), Tutorial 12 (ArtifactsDetect), Tutorial 13 (ArtifactsSsp)
> **Source:** [Brainstorm Tutorial 14 — Additional Bad Segments](https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments)
> **Medical disclaimer:** Research and education only. Not medical advice. Epilepsy diagnosis and surgical planning must involve qualified medical professionals.

---

## Overview

Tutorial 14 addresses the systematic identification and exclusion of artifact-contaminated time segments from continuous MEG and EEG recordings — a step that is deceptively simple in its Brainstorm GUI implementation but carries profound implications for every downstream analysis. The tutorial covers three complementary approaches: manual visual inspection as the gold standard; automated power-based detection in two artifact-specific frequency bands (1-7 Hz and 40-240 Hz); and Signal Space Projection (SSP) as an alternative to temporal rejection when artifacts have stable spatial topographies. A dedicated section addresses SQUID jump artifacts specific to Elekta-Neuromag MEG systems and their catastrophic interaction with Maxwell-filter Signal Space Separation (SSS) processing. In epilepsy research — the primary focus of this workspace — bad segment annotation is not merely a preprocessing formality: the decision of what to reject and what to retain directly shapes the validity of interictal spike localization, high-frequency oscillation analysis, seizure onset zone characterization, and connectivity-based epileptic network mapping. The tension between preserving data integrity and retaining clinically informative (yet artifact-contaminated) ictal data is a central scientific problem that no automated algorithm resolves, requiring electrophysiological judgment that this companion document aims to scaffold.

---

## Mathematical Foundations

### Frequency-Band Power Thresholding for Artifact Detection

**The problem:** Automated artifact detection requires a principled, computationally tractable criterion for deciding whether a given time window is contaminated. Pure time-domain thresholding (reject if amplitude exceeds X) is insufficiently selective because large-amplitude neural events (interictal spikes, sleep spindles, alpha bursts) can exceed amplitude thresholds designed for artifact. Frequency-domain selectivity allows the detector to be sensitive to amplitude elevations in artifact-specific bands while ignoring physiological signals in other bands.

**Mathematical formulation:**

The detector filters the continuous recording x(t) through a bandpass filter with passband [f_low, f_high] to obtain a band-limited signal x_bp(t). The signal power within non-overlapping epochs of duration T_epoch is then estimated:

```
P(k) = (1/N) * sum_{n=kN}^{(k+1)N - 1} x_bp(n)^2
```

where N = T_epoch * Fs samples, Fs is the sampling frequency, and k indexes epochs. Alternatively, the amplitude envelope via the Hilbert transform may be used:

```
A(t) = |H{x_bp(t)}|

P_envelope(k) = mean( A(t) for t in epoch k )
```

An epoch k is flagged as an artifact if:

```
P(k) > mu_P + s * sigma_P
```

where mu_P and sigma_P are the mean and standard deviation of P(k) across the recording, and s is a sensitivity-derived multiplier.

[UNCERTAIN: the Brainstorm tutorial does not specify the exact threshold formula. The form above represents the most common implementation in MEG/EEG preprocessing literature; the actual Brainstorm implementation may differ.]

| Variable | Definition | Units/Range |
|---|---|---|
| x(t) | Continuous raw signal | Tesla (MEG) or Volts (EEG) |
| x_bp(t) | Bandpass-filtered signal | Same as x(t) |
| f_low, f_high | Bandpass filter cutoff frequencies | Hz; fixed: 1-7 Hz or 40-240 Hz |
| Fs | Sampling frequency | Hz |
| N | Samples per detection epoch | Integer; N = T_epoch * Fs |
| T_epoch | Epoch duration for detection | Seconds; approximately 1 s |
| P(k) | Band power in epoch k | (Units of x)^2 |
| H{·} | Hilbert transform operator | — |
| A(t) | Instantaneous amplitude envelope | Same as x(t) |
| mu_P | Mean power across all epochs | (Units of x)^2 |
| sigma_P | Standard deviation of epoch power | (Units of x)^2 |
| s | Sensitivity multiplier (derived from parameter 1-5) | Dimensionless; larger s = less sensitive |

**Derivation sketch:** The statistical foundation is equivalent to outlier detection in a univariate distribution. Under the assumption that artifact-free epochs produce P(k) values that are approximately normally distributed, the threshold mu_P + s * sigma_P corresponds to a rejection criterion at roughly the (1 + erf(s/sqrt(2)))/2 percentile of the clean-data power distribution. The sensitivity parameter shifts the effective percentile threshold.

**Interpretation:** An epoch that exceeds the threshold is flagged as likely containing a signal component whose power in the detection band is inconsistent with background brain activity. This is a statistical suggestion, not a certainty — the tutorial authors explicitly describe detected markers as "suggestions, not actual reality."

**Band selection rationale:**

The 1-7 Hz band targets:
- Gross body and head movement (quasi-DC to ~3 Hz transients)
- Horizontal eye saccades via the corneoretinal dipole (predominantly 1-4 Hz step functions)
- Dental implant and metallic artifact in MEG (slow field distortions)

The alpha band (8-12 Hz) is deliberately excluded from the low-frequency detector. Including it would produce massive false positives in awake recordings where occipital alpha activity — a genuine neural rhythm — generates high-amplitude, narrowband power precisely in this range. The choice of the 1-7 Hz upper edge creates a gap between the detector ceiling and the alpha peak.

The 40-240 Hz band targets:
- Scalp EMG from temporal and frontal muscles (broadband, typically >30-40 Hz)
- SQUID sensor noise in MEG (predominantly high-frequency)
- Electrode cable and connector artifacts

The choice of 40 Hz as the lower edge exploits the fact that most physiologically meaningful brain oscillations in resting MEG/EEG (delta, theta, alpha, beta, low gamma) fall below 40 Hz. The 240 Hz upper edge covers the full muscle EMG spectrum while remaining within the acquisition bandwidth of most MEG/EEG systems (typical hardware filter -3 dB points are 200-300 Hz at standard sampling rates).

---

### Signal Space Projection (SSP) for Artifact Subspace Removal

**The problem:** Temporal rejection (bad segments) discards all data in the affected time windows. When artifacts are recurrent and have a stable spatial topography, it is more efficient to remove the artifact's spatial direction from the sensor data permanently — preserving the temporal extent of the recording while eliminating the artifact component.

**Mathematical formulation:**

Let X be the M x T data matrix (M sensors, T time samples). Given a set of artifact time windows, compute the artifact-epoch data covariance:

```
C_artifact = (1/T_a) * X_a * X_a^T
```

where X_a contains only artifact-epoch columns. Perform eigendecomposition:

```
C_artifact = V * Lambda * V^T
```

The first k columns of V (eigenvectors corresponding to the k largest eigenvalues lambda_1 >= lambda_2 >= ... >= lambda_k) capture the dominant spatial directions of the artifact.

The SSP projection operator is:

```
P = I_M - V_k * V_k^T
```

where V_k is the M x k matrix of the first k eigenvectors and I_M is the M x M identity matrix.

The cleaned data is:

```
X_clean = P * X
```

| Variable | Definition | Units/Range |
|---|---|---|
| X | Full sensor data matrix | Tesla or Volts; M sensors x T samples |
| X_a | Artifact-epoch data submatrix | Same as X; T_a artifact-window samples |
| C_artifact | Artifact epoch covariance matrix | (Units)^2; M x M symmetric positive semidefinite |
| V | Eigenvector matrix of C_artifact | Dimensionless; M x M orthogonal |
| Lambda | Diagonal eigenvalue matrix | (Units)^2; ordered lambda_1 >= ... >= lambda_M |
| V_k | First k eigenvectors (artifact subspace) | Dimensionless; M x k |
| k | Number of SSP components applied | Integer; typically 1 for saccade SSP |
| P | SSP projection operator | Dimensionless; M x M symmetric, idempotent |
| I_M | M x M identity matrix | — |
| X_clean | Projected (artifact-cleaned) data | Same as X |

**Derivation sketch:** The operator P is an orthogonal projector onto the null space of V_k. It is idempotent (P^2 = P) and symmetric. Applying P to any vector removes all components lying in the artifact subspace spanned by V_k, while leaving components orthogonal to V_k exactly unchanged. This is mathematically equivalent to high-dimensional PCA in which the top k components are removed.

**Interpretation:** SSP does not modify the time course of the remaining data — it removes a fixed spatial direction. The trade-off is a permanent reduction in the rank of the data by k, and potential attenuation of any neural signal whose spatial topography has non-zero projection onto the artifact eigenvectors. For saccade correction (k=1), the removed direction corresponds to the principal ocular-field pattern across MEG sensors; for most sensors this direction has minimal overlap with neural source topographies except for frontal and orbital sensors.

**Critical note for epilepsy:** If the epileptogenic zone is in orbitofrontal or anterior temporal cortex — both anatomically adjacent to eye musculature — the SSP saccade projector direction may overlap with the forward field of seizure-onset sources. This can be verified by computing the inner product between the artifact eigenvector v_1 and the forward field g of a hypothesized source dipole at the epileptogenic zone. If |v_1^T g| / (|v_1| |g|) is large (say >0.3), the SSP projector will meaningfully attenuate that source. [CITATION NEEDED: methodology for evaluating SSP-source overlap in epilepsy MEG preprocessing]

---

### Signal Space Separation (MaxFilter/SSS) and SQUID Jump Propagation

**The problem:** Elekta-Neuromag MEG systems produce SQUID jump artifacts — abrupt step-function discontinuities in single sensor channels caused by flux quantum transitions in the SQUID electronics. When these are present in the raw data before MaxFilter/SSS processing, they propagate through the spherical harmonic decomposition to all sensors.

**Mathematical formulation:**

MaxFilter models the measured MEG field b (a vector over all M sensors) as a sum of spherical harmonic basis functions:

```
b = A_in * alpha_in + A_out * alpha_out + epsilon
```

where A_in and A_out are basis matrices for the internal and external harmonic components (dimensions M x L_in and M x L_out respectively), alpha_in and alpha_out are the corresponding coefficient vectors, and epsilon is noise. SSS retains only the internal component:

```
b_SSS = A_in * alpha_in_hat
```

where:

```
alpha_in_hat = argmin || b - A_in * alpha_in ||^2
             = (A_in^T * A_in)^{-1} * A_in^T * b    [standard least-squares]
```

A SQUID jump on sensor m produces a step-function time course delta_m(t) on channel m. Because delta_m is spatially highly localized (a single basis vector e_m in sensor space), and because e_m has non-zero projections onto many columns of A_in (each spherical harmonic basis function has global support over all sensors), the coefficient estimate alpha_in_hat inherits contributions from the jump:

```
alpha_in_hat(t) = (A_in^T A_in)^{-1} A_in^T [b_true(t) + delta_m(t) * e_m]
               = alpha_in_true(t) + (A_in^T A_in)^{-1} A_in^T delta_m(t) e_m
```

The second term is a jump in the coefficient vector that, when multiplied back through A_in, distributes the artifact over all M reconstructed sensors:

```
b_SSS_artifact = A_in * (A_in^T A_in)^{-1} A_in^T delta_m(t) * e_m
```

This is a projection of a single-sensor step function onto the full sensor array via the internal harmonic subspace — the artifact is spread globally.

| Variable | Definition | Units/Range |
|---|---|---|
| b | Measured MEG field vector | Tesla; M-dimensional |
| A_in | Internal spherical harmonic basis matrix | Dimensionless; M x L_in |
| A_out | External spherical harmonic basis matrix | Dimensionless; M x L_out |
| L_in, L_out | Number of internal/external harmonics | Integer; L_in typically 80, L_out 15 |
| alpha_in | Internal harmonic coefficients | Tesla; L_in-dimensional |
| b_SSS | SSS-reconstructed field (internal only) | Tesla; M-dimensional |
| delta_m(t) | SQUID jump time course on sensor m | Tesla; scalar time series |
| e_m | Unit basis vector for sensor m | Dimensionless; M-dimensional |

**Interpretation:** Once a SQUID jump has been spread through MaxFilter, the resulting artifact has a smooth spatial structure (because it passes through the limited-order spherical harmonic basis) and non-zero phase relationships between sensors. This means that even imaginary coherence — a metric designed to suppress zero-lag volume conduction artifacts — cannot reliably detect the MaxFilter-propagated SQUID jump as spurious. The only effective remedy is detection and handling before MaxFilter is applied.

---

## Signal Processing Concepts

### Bad Segment as a Temporal Exclusion Mask

**What it is:** A bad segment is a labeled time interval attached to a continuous recording file. In Brainstorm, any event group whose name begins with "bad_" (or which has been designated bad via the Events > Mark group as bad menu) functions as an exclusion mask. During epoching (Tutorial 15), any trial whose time window overlaps the bad segment mask by even one sample is excluded from analysis. The underlying raw data is never deleted — only the downstream access is blocked.

**Why Brainstorm does it this way:** The non-destructive annotation approach (masking rather than deletion) is scientifically correct practice: raw data is preserved intact and the exclusion decision can be revised without recomputing from raw files. This is standard in mature MEG/EEG software platforms.

**Key parameters and their effect:**
- Naming convention (bad_ prefix): case-sensitive [UNCERTAIN: case sensitivity not confirmed in tutorial source]; a typographic error silently includes contaminated data.
- Temporal granularity: 1 second for automatic detection output; manual marking can be sample-precise.
- Overlap criterion: any overlap triggers exclusion — a 10 ms overlap is treated identically to a fully contaminated epoch.

**Edge cases:**
- A bad segment at the edge of a trial time window still excludes that trial. For very short epochs (1-2 seconds) near artifact boundaries, this can cause unexpectedly high rejection rates.
- Global application: Brainstorm's standard bad segment system applies the exclusion across all channels simultaneously. For channel-specific transient artifacts in SEEG (e.g., a single contact showing a momentary impedance spike), global bad segment marking wastes data from all unaffected contacts. [UNCERTAIN: whether Brainstorm supports per-channel temporal masks distinct from global bad segments]
- The "bad_" prefix convention means that any downstream script that queries event names must be aware of this prefix to correctly identify or skip bad segments.

---

### Bad Segments vs. Bad Channels: Orthogonal Exclusion Criteria

**What it is:** Bad channels are excluded for the entire recording duration, regardless of time. Bad segments are excluded for a specific time window, for all channels. These are orthogonal exclusion axes in the data matrix.

**Why the distinction matters:** A SEEG contact that consistently shows a 5x higher noise floor throughout the recording is a bad channel. A scalp EEG channel that shows normal signal for most of the recording but has a 2-second electrode displacement artifact is a source of one bad segment, not a bad channel. Conflating the two wastes data: marking a transiently noisy contact as a globally bad channel removes its contribution from all analyses across the entire recording.

**Edge cases:** A contact at a poor tissue-impedance location (e.g., SEEG contact sitting in CSF) may show consistently elevated noise that meets bad channel criteria even though the hardware is functioning correctly. The decision requires interpreting signal amplitude in the context of anatomy (contact location from CT-MRI coregistration), not just signal amplitude alone.

---

### Stationarity and the Effect of Data Gaps on Connectivity

**What it is:** Wide-sense stationarity requires that the mean and covariance (equivalently, the power spectrum) of a process are constant over time. Standard connectivity metrics — coherence, PLV, PLI, Granger causality — are derived under this assumption.

**Why bad segment rejection violates stationarity in practice:** Removing scattered bad segments converts a continuous recording into a set of non-contiguous clean windows. If these windows are concatenated and treated as a single time series for FFT-based spectral estimation, the segment boundaries introduce amplitude discontinuities that generate spectral leakage. The Gibbs phenomenon at each boundary adds broadband power to the spectrum, inflating coherence across all frequencies.

**Correct approach:** Treat each clean window as an independent epoch. Compute the cross-spectral density matrix within each epoch, then average cross-spectral density matrices across epochs before computing coherence. This is mathematically more rigorous than computing coherence independently per epoch and averaging the coherence values (the latter is biased when epoch lengths are short).

**Edge cases:** If bad segments cluster temporally (e.g., all artifacts in the first 5 minutes of a 20-minute recording), the remaining clean windows may span only a portion of the session. This introduces a sampling bias: connectivity estimates reflect only the late-session brain state, not the full recording session. This is rarely reported in the literature but is a genuine confound in any study where behavioral or pharmacological state changes over the session.

---

### Coherence Statistical Reliability and Minimum Data Duration

**What it is:** For a frequency resolution of delta_f Hz, coherence estimated from N_seg independent (non-overlapping) epochs of length T_epoch has a chi-squared sampling distribution with 2 * N_seg degrees of freedom. Reliability increases with N_seg.

**Minimum data duration formula:**

```
T_min_total = N_seg / delta_f
```

For a statistically reliable coherence estimate, a rule of thumb is N_seg >= 10-20. Therefore:

| Target frequency resolution (delta_f) | Minimum N_seg | Minimum total clean data |
|---|---|---|
| 1 Hz | 20 | 20 seconds |
| 0.5 Hz | 20 | 40 seconds |
| 0.1 Hz (sub-band) | 20 | 200 seconds (~3.3 min) |

[UNCERTAIN: these figures represent rules of thumb from spectral estimation theory; published consensus on minimum duration specifically for MEG/EEG connectivity does not exist]

**Implication for epilepsy research:** If aggressive bad segment rejection reduces clean data below these thresholds, all connectivity estimates from that dataset are statistically unreliable regardless of the sophistication of the connectivity metric used. Data retention fraction is therefore a direct determinant of whether any connectivity analysis is scientifically valid.

---

### High-Frequency Oscillations (HFOs) and the 40-240 Hz Detection Band Conflict

**What it is:** High-frequency oscillations are transient oscillatory events in the 80-500+ Hz range recorded from intracranial electrodes. The two principal subtypes are ripples (80-250 Hz) and fast ripples (250-500 Hz). They have been proposed — in a research context — as biomarkers of the epileptogenic zone.

**Why it conflicts with automated detection:** The Brainstorm 40-240 Hz artifact detection band encompasses the entire ripple range (80-250 Hz) and the lower portion of the fast ripple range. An HFO event with sufficient amplitude will be flagged as a potential artifact by this detector. In SEEG or ECoG datasets where HFO analysis is planned, running the automatic detector without prior HFO annotation and cross-referencing the two outputs risks silent, systematic discard of the most clinically informative events in the dataset.

**Correct workflow:**
1. Perform HFO detection and annotation (using a dedicated HFO detector or manual marking).
2. Run automatic artifact detection with sensitivity 4-5 (conservative) to reduce false positives.
3. Cross-reference all 40-240 Hz flagged segments against the HFO annotation.
4. Segments that contain confirmed HFOs should be preserved; only those with confirmed non-HFO artifact (muscle, cable noise) should be marked bad.

**Research and education only:** HFO-based epileptogenic zone identification is investigational. HFO detection for surgical planning purposes is not a validated clinical tool and must not be used to guide surgical decisions outside of approved research protocols. [CITATION NEEDED: Jacobs et al. (2012). High-frequency oscillations: The state of clinical research. Epilepsia.]

---

## Brainstorm Implementation Details

**Data structures:** Bad segment annotations in Brainstorm are stored as event markers within the recording's associated `.mat` file (or within the sidecar event file, depending on the recording format). Each event has a name field (the bad_ prefix is the recognition criterion), a set of latency timestamps (extended events with onset and offset times), and a color designation for visual display. The raw signal data itself is never modified.

**Protocol folder organization:** Within the Brainstorm protocol directory structure, bad segment markers reside in the same `.mat` data structure as all other event groups for that recording. They are not stored in separate "bad segment" files — they are event groups that happen to follow the bad_ naming convention. This means that exporting event tables from a Brainstorm recording will include bad segment markers alongside all other event types.

**Pipeline scripting implications:**
- In Brainstorm MATLAB scripts, bad segments can be programmatically added using `panel_record('SetEventsColorBad', ...)` or by directly manipulating the events structure within the raw link file. [UNCERTAIN: precise function names — verify in current Brainstorm API documentation]
- Any script that performs epoching must ensure that bad segment events are present and correctly named before calling the epoching function; there is no automatic check.
- The 1-second temporal resolution of automatic detection is a hard constraint of the current Brainstorm implementation. Scripts that need finer-grained rejection must use manual marking or post-processing to trim detected segment boundaries.

**Naming convention case sensitivity:** [UNCERTAIN: whether Brainstorm recognizes "Bad_muscle" (capital B) as a bad segment marker. The tutorial implies lowercase "bad_" is required but does not explicitly test case sensitivity. Researchers should use consistent lowercase to avoid silent inclusion of contaminated data.]

---

## Limitations and Assumptions

### Automatic Artifact Detector

| Assumption | What it means | When it breaks |
|---|---|---|
| Artifact power exceeds background brain power in detection bands | The detector can separate artifact from brain based on amplitude | High-amplitude neural events (IEDs, large alpha bursts, ictal onset) exceed threshold in the detection bands, causing false positives |
| Background signal is approximately stationary | Threshold computed from recording-wide statistics is appropriate for all time windows | Non-stationary recordings (fatigue, medication effects, state changes) produce time-varying background power; early vs. late session may have different thresholds |
| Prior SSP cleaning has removed cardiac and blink artifacts | Residual artifacts from prior cleaning do not dominate band power | If cardiac/blink SSP was incomplete or not applied, residual artifacts shift the power distribution and degrade detection specificity |
| 1-second epoch resolution is sufficient | 1-second granularity captures artifact boundaries accurately | Brief artifacts (100-200 ms muscle bursts) waste up to 900 ms of clean flanking data per event |
| Alpha band (8-12 Hz) is physiological | Excluding 8-12 Hz from low-frequency detection prevents false positives | Pathological high-amplitude delta or theta activity (tumor, encephalopathy) may appear artifact-like below 8 Hz |

### Manual Inspection

| Assumption | What it means | When it breaks |
|---|---|---|
| The reviewer can reliably distinguish artifact from physiology | Expert visual pattern recognition is sufficient | Atypical artifact morphologies (subtle motion, low-amplitude SQUID jumps, EEG-fMRI residuals) may evade detection; inter-rater reliability is not perfect |
| Fixed voltage scale provides a consistent amplitude reference | Disabling autoscale lets the reviewer detect relative amplitude changes | Recordings with very high dynamic range (ictal + baseline) may require scale adjustment to see moderate artifacts within the same viewing window |
| All artifact types are visible in the 5-20 second viewing window | Common display widths are appropriate for the artifacts of interest | Low-frequency drifts may only be visible over 30-60+ second windows; high-frequency artifacts may only be visible at 1-5 second scales |

### SSP Projectors

| Assumption | What it means | When it breaks |
|---|---|---|
| Artifact has a stable, reproducible spatial topography | The first SSP eigenvector captures a consistent artifact pattern | Mixed artifact types (blink+saccade) in training events produce a blended projector that does not cleanly remove either |
| Artifact subspace is orthogonal to neural signal subspace | Removing artifact direction preserves brain signals | Orbitofrontal and anterior temporal sources partially overlap with ocular artifact topographies; SSP removes some genuine frontal signal |
| The first k components capture all significant artifact variance | Using k=1 for saccade SSP is sufficient | In patients with large conjugate saccades or abnormal eye movements (e.g., nystagmus in some epilepsy syndromes), higher-order components may be needed |

**What to do when assumptions break:**
- If automatic detection produces excessive false positives, increase sensitivity (parameter 4-5), manually review all flagged events before marking as bad, or switch to fully manual annotation.
- If SSP produces inadequate artifact suppression, examine whether the training events were pure (verify against EOG/HEOG channel), consider using more components, or fall back to bad segment rejection.
- For HFO-containing datasets, disable the 40-240 Hz automatic detector entirely and rely on manual annotation combined with a dedicated HFO detector.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Manual bad segment marking (this tutorial) | Gold standard; no false negatives for experienced rater; preserves all data outside marked segments | Time-intensive; inter-rater variability; not scalable to long recordings; requires domain expertise | Epilepsy datasets where clinical events must be distinguished from artifact; any situation where automated detection produces unacceptable false positive rate |
| Automated power-based detection (this tutorial) | Fast; reproducible; handles large datasets; does not require continuous supervision | Fixed 1-second resolution; cannot distinguish HFOs from muscle artifact; threshold calibration affects sensitivity/specificity; limited to two fixed frequency bands | Large normative datasets with well-characterized artifact profiles; first-pass screening before manual review; MEG studies with predominantly cardiac/eye/movement artifacts already removed by SSP |
| SSP / spatial filtering (this tutorial, Tutorial 13) | Retains temporal data; effective for topographically stable artifacts; no data loss in time | Permanently reduces data rank; may suppress neural signals sharing topography with artifact; cannot handle artifacts without stable spatial structure (transient equipment failures) | Recurrent artifacts with stable topography (cardiac, blinks, saccades, SQUID jumps [UNCERTAIN: current Brainstorm availability]); when data quantity is limited (rare seizure recordings) |
| ICA (Independent Component Analysis) | More flexible than SSP; can separate multiple overlapping artifact sources simultaneously | Computationally expensive; requires sufficient data for stable decomposition; component selection requires expert judgment; can destroy phase relationships needed for connectivity | Long recordings with multiple concurrent artifact types; when SSP is insufficient; rarely used in Brainstorm for this tutorial's workflow |
| Rejection based on statistical measures (z-score, kurtosis, range) | Principled, quantifiable, reproducible threshold | Still frequency-band agnostic in basic forms; high-kurtosis threshold will flag interictal spikes as artifacts in epilepsy data | Normative MEG/EEG studies without epileptiform activity; automated preprocessing pipelines for large cohort studies |
| MaxFilter continuous HPI-based motion correction | Corrects data geometry continuously for head motion, rather than rejecting motion epochs | Proprietary to Elekta-Neuromag; introduces spatial interpolation artifacts; smooths fine spatial detail | When head motion is unavoidable (children, uncomfortable patients) and data rejection would be prohibitive; requires Elekta system |

---

## Epilepsy Research Applications

**Research and education only. Not medical advice.**

### Ictal vs. Interictal Annotation: A Critical Pipeline Decision

The most consequential decision in bad segment annotation for epilepsy recordings is the handling of ictal periods. Two entirely distinct analysis pipelines share the same recording file:

1. Interictal pipeline: Ictal and peri-ictal segments are marked bad to ensure stationarity of the clean data and prevent ictal dynamics from contaminating background connectivity, spectral power, and spike localization analyses.

2. Ictal analysis pipeline: Ictal segments must not be marked bad — they must be annotated with a neutral event type (e.g., "seizure_onset", "ictal_activity") and routed to a dedicated ictal analysis stream. Connectivity metrics for seizure onset zone characterization (e.g., the Epileptogenicity Index) require these exact segments. [CITATION NEEDED: Bartolomei et al. Epileptogenicity Index methodology]

The failure to explicitly document and justify this bifurcation decision is identified in the clinical enrichment as a common methodological weakness in published MEG/EEG epilepsy studies.

### High-Frequency Oscillations: HFO-Artifact Disambiguation in SEEG/ECoG

HFOs (ripples: 80-250 Hz; fast ripples: 250-500 Hz) are investigational biomarkers proposed to co-localize with the seizure onset zone in drug-resistant focal epilepsy. Their detection requires:
- High-density SEEG or ECoG recordings at ≥1000 Hz sampling rate (≥2000 Hz for fast ripples)
- Systematic differentiation from muscle artifact (also broadband, >40 Hz) and electrode cable noise
- Preservation of HFO-containing segments that would otherwise be flagged by the 40-240 Hz automatic detector

Any SEEG workflow that applies the Brainstorm automatic 40-240 Hz detector without prior HFO annotation risks systematically discarding the events of greatest scientific interest. This is not a theoretical concern — it is a practical workflow collision that requires explicit handling. [CITATION NEEDED: Jacobs et al. (2012). High-frequency oscillations: The state of clinical research. Epilepsia.]

### Interictal Epileptiform Discharge (IED) Annotation and Separation

IEDs (interictal spikes and spike-wave complexes) should not be marked as bad segments in any analysis targeting epileptiform network activity (spike-triggered source localization, IED connectivity, spike propagation mapping). They have characteristic morphology (asymmetric sharp component followed by a slow wave) and reproducible topography that distinguishes them from random-morphology artifact. For resting-state connectivity analyses, IEDs and their peri-IED periods (where background connectivity is transiently altered) should be segregated into a separate event category, not simply marked bad. This allows the researcher to perform paired IED-inclusive and IED-exclusive connectivity analyses.

### Data Retention and Statistical Power in Drug-Resistant Epilepsy

Epilepsy patients undergoing presurgical evaluation consistently show higher artifact rates than healthy controls: higher IED rates, ictal events, medication-related movement and tremor, and (in SEEG studies) cable movement artifacts from depth electrode implants. This creates two confounds in case-control connectivity studies:

1. Statistical power confound: connectivity estimates derived from shorter datasets have higher variance. Group differences may reflect data quantity, not neural coupling differences.
2. Sampling bias confound: if bad segments cluster at specific times (post-ictally, during clinical interventions), retained data may not represent a behaviorally comparable state to control data.

Recommended mitigation: match total clean data duration across groups before connectivity analysis, and report per-participant data retention fractions. [EXPERT NOTE: these are emerging research best practices, not universal standards in the field]

### MEG Spike Localization and Source Reconstruction Validity

In MEG-based spike source localization for epilepsy presurgical evaluation (non-invasive, research context), bad segment annotation affects:
- Noise covariance matrix quality: the matrix estimated from clean data after bad segment rejection is used as a regularization term in minimum-norm and beamformer source reconstructions. Insufficiently clean data inflates noise covariance and diffuses source solutions on the MRI cortical surface.
- Data quantity for dipole fitting: if few spikes survive bad segment filtering, dipole cluster variability increases and localization confidence decreases.
- Head model validity: motion-related bad segments correspond to windows where the MRI-derived head model no longer accurately represents the sensor-brain geometry.

MEG spike localization for surgical planning is a research tool. Clinical decisions require multidisciplinary validation. [CITATION NEEDED: meta-analysis of MEG spike localization accuracy and surgical outcomes in focal epilepsy]

### SEEG-Specific Considerations

SEEG recordings differ from scalp MEG/EEG in several ways that affect bad segment practice:
- No SQUID electronics: SQUID jumps and MaxFilter propagation artifacts do not occur in SEEG.
- Per-contact noise variability: impedance environment varies by anatomical location. Contacts in CSF-filled spaces or white matter show systematically different amplitude characteristics than gray-matter contacts. Amplitude-based detection thresholds must account for this spatial inhomogeneity.
- Duration: clinical SEEG monitoring lasts days to weeks. Automated detection with conservative settings is the only practical primary screening tool; manual review is reserved for ambiguous cases.
- Contact short-circuits: adjacent SEEG contacts bridged by CSF or wiring faults produce near-unity coherence across all frequencies, mimicking high functional connectivity. This must be detected and marked during bad segment/bad channel review, not interpreted as a connectivity result.

---

## Connectivity Analysis Integration

Bad segment annotation in Tutorial 14 is the single most important preprocessing determinant of connectivity analysis quality. All downstream connectivity metrics — coherence, PLV, PLI, wPLI, amplitude envelope correlation (AEC), Granger causality, partial directed coherence — assume that the analyzed data segments are free of non-neural artifacts. The relationships are:

**Pre-Tutorial 14:** SSP cleaning (Tutorial 13) removes cardiac and ocular artifacts in sensor space. Automatic detection in Tutorial 14 then operates on data where these major recurrent artifacts have been suppressed, meaning the background power distribution used to calibrate detection thresholds more accurately represents true neural noise.

**Post-Tutorial 14 → Tutorial 15 (Epoching):** Bad segment markers are consumed by the epoching engine. Only epochs free from bad segment overlap enter the epoch database. The connectivity analysis therefore operates on a set of clean, independent epochs whose statistical properties satisfy the stationarity assumptions required for spectral connectivity estimation.

**Key connectivity-specific constraints introduced by this tutorial:**
- Coherence requires a minimum of approximately 10-20 independent epochs per target frequency resolution; bad segment rejection directly governs how many clean epochs are available.
- Granger causality/MVAR requires continuous stationary data; bad segment rejection fragments the recording into non-contiguous windows that must be treated as independent rather than concatenated.
- AEC is sensitive to amplitude outliers; any artifact epoch that survives bad segment marking will disproportionately inflate the amplitude envelope correlation.
- Imaginary coherence (designed to suppress zero-lag volume conduction) does not protect against MaxFilter-propagated SQUID jumps, which may carry non-zero phase lags between sensors.

The connectivity enrichment document provides a detailed analyst checklist for verifying data quality before proceeding to any connectivity metric computation.

---

## Learning Path

**To understand this more deeply:**

- Study: Spectral estimation theory — the periodogram, Welch method, multitaper estimation, and how epoch length determines frequency resolution.
  - Read: Percival DB, Walden AT. (1993). Spectral Analysis for Physical Applications. Cambridge University Press.
- Study: Principal Component Analysis and its relationship to SSP — the covariance matrix, eigendecomposition, and orthogonal projection.
  - Read: Jolliffe IT. (2002). Principal Component Analysis (2nd ed.). Springer.
- Study: Signal Space Separation / MaxFilter for MEG.
  - Read: Taulu S, Simola J. (2006). Spatiotemporal signal space separation method for rejecting nearby interference in MEG measurements. Physics in Medicine and Biology. [CITATION NEEDED: verify full citation]
- Study: High-frequency oscillations in epilepsy.
  - Read: Jacobs J, Staba R, et al. (2012). High-frequency oscillations: The state of clinical research. Epilepsia. [CITATION NEEDED: verify volume/page]
  - Read: Frauscher B, et al. (2017). High-frequency oscillations in the normal human brain. Annals of Neurology. [CITATION NEEDED: verify full citation]
- Study: Coherence and phase-based connectivity metrics.
  - Read: Nolte G, et al. (2004). Identifying true brain interaction from EEG data using the imaginary part of coherency. Clinical Neurophysiology. [CITATION NEEDED: verify full citation]
- Study: MVAR models and Granger causality for EEG.
  - Read: Bressler SL, Seth AK. (2011). Wiener-Granger Causality: A well established methodology. NeuroImage. [CITATION NEEDED: verify full citation]
- Practice: Apply bad segment marking to a publicly available MEG epilepsy dataset (e.g., from the Brainstorm tutorial dataset), compare manual and automatic detection outputs, and quantify agreement.
- Practice: Compute coherence from the same dataset using different amounts of clean data (e.g., randomly subsample to 50%, 75%, and 100% of available clean epochs) and observe how connectivity estimates change to develop intuition for data duration requirements.

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Bad segment | signal | A labeled time interval in a continuous MEG/EEG recording marked as containing non-neural artifact. In Brainstorm, any event group with the "bad_" prefix is treated as a bad segment, causing all overlapping epochs to be excluded from epoching and downstream analyses. The raw data is not modified — only downstream access is blocked. | Bad channel, epoch rejection, event markers, epoching | beginner |
| SQUID jump | signal | A step-function baseline artifact in Elekta-Neuromag MEG superconducting sensor channels caused by a flux quantum transition in the SQUID (Superconducting Quantum Interference Device) electronics. Produces an instantaneous large-amplitude step that contaminates the full acquisition bandwidth of the affected sensor. Critically dangerous when MaxFilter/SSS is applied prior to correction, as the step function propagates through the spherical harmonic decomposition to all sensors. | MaxFilter, SSS, MEG artifacts, SQUID electronics | intermediate |
| Signal Space Projection (SSP) | algorithm | A spatial filtering technique for artifact removal in MEG/EEG. Identifies the dominant topographic pattern of an artifact class via PCA of the artifact-epoch covariance matrix, then projects all data onto the subspace orthogonal to that pattern. Equivalent to constructing a projection operator P = I - V_k * V_k^T and applying it to the sensor data. Removes artifact variance without discarding time, at the cost of permanently reducing data rank. | PCA, spatial filter, artifact removal, bad segments, projection operator | intermediate |
| Signal Space Separation (SSS) / MaxFilter | algorithm | Elekta's proprietary MEG preprocessing algorithm that decomposes the measured field into spherical harmonic basis functions originating inside versus outside the sensor array, retaining only the internal components. Highly effective for environmental noise rejection. Propagates single-sensor artifacts (including SQUID jumps) across all sensors because spatially localized signals require many spherical harmonic terms to represent. | SQUID jump, MEG preprocessing, spherical harmonics, head model | advanced |
| Eye saccade artifact | signal | A transient MEG/EEG artifact caused by rapid horizontal eye movements. Driven by rotation of the corneoretinal electric dipole (~1 mV), producing a step-function deflection predominantly in the 1-7 Hz band at frontal EEG electrodes and frontally-sensitive MEG sensors. Distinguished from blink artifacts (vertical eye movement, different scalp topography) and smooth pursuit eye movements (slower, more sinusoidal profile). | Corneoretinal dipole, EOG, SSP, bad segments, ocular artifact | intermediate |
| Sensitivity parameter | algorithm | A threshold control parameter in Brainstorm's automatic artifact detector, ranging from 1 (most sensitive, highest false positive rate) to 5 (most conservative, highest false negative rate). Scales the power-threshold criterion relative to the background signal distribution in the detection frequency band. Default value of 3 is recommended for typical research MEG/EEG datasets. | Automatic artifact detection, power thresholding, bad segments | beginner |
| High-frequency oscillations (HFOs) | clinical | Transient oscillatory events in the 80-500+ Hz frequency range recorded from intracranial EEG (SEEG, ECoG). Subtypes include ripples (80-250 Hz) and fast ripples (250-500 Hz). Proposed in research as biomarkers of the epileptogenic zone in drug-resistant focal epilepsy. Detection requires sampling rates of ≥1000 Hz. Overlap with the Brainstorm 40-240 Hz artifact detection band creates a risk of systematic false rejection in epilepsy research workflows. INVESTIGATIONAL — not validated for clinical use. | Ripples, fast ripples, epileptogenic zone, SEEG, interictal activity | advanced |
| Noise covariance matrix | algorithm | A sensor-space matrix describing background noise amplitude and cross-sensor correlations, estimated from clean recording segments after bad segment marking. A critical input to minimum-norm (MNE) and beamformer source localization methods in Brainstorm. Quality of the noise covariance matrix is directly degraded by insufficient or inaccurate bad segment marking, leading to over-regularized source solutions with diffuse spatial profiles. | Minimum-norm estimation, beamformer, source localization, bad segments | intermediate |
| Corneoretinal dipole | signal | An electric dipole of approximately 1 mV oriented from the retina (negative) to the cornea (positive) of the human eye. Rotates when the eye moves, generating a slowly varying electric field detectable by scalp EEG (EOG channels) and surface magnetic field detectable by frontal MEG sensors. The physical source of saccade and blink artifacts in scalp recordings. | Eye saccade artifact, blink artifact, EOG, SSP | intermediate |
| Gradient artifact (EEG-fMRI) | signal | High-amplitude artifact in EEG recorded simultaneously with fMRI, caused by electromagnetic induction from rapidly switching MRI gradient coils. Amplitude can exceed the EEG signal by 50-100 times. Spectrum consists of harmonics at the slice acquisition frequency and related MRI sequence timing parameters. Must be corrected (e.g., average artifact subtraction) before standard EEG artifact detection can be applied. | EEG-fMRI, ballistocardiogram, MRI artifacts, average artifact subtraction | advanced |
| Peri-IED period | clinical | The time window surrounding an interictal epileptiform discharge (IED) during which background brain connectivity and spectral properties are transiently altered. Duration varies (approximately 1-5 seconds before and after the IED, but reported estimates vary). In resting-state connectivity analyses targeting background brain networks, peri-IED periods should be segregated from clean interictal data. Peri-IED connectivity itself is a distinct research topic. | Interictal epileptiform discharge, IED, resting-state connectivity, bad segments | advanced |
| Epileptogenicity Index (EI) | connectivity | A quantitative metric for characterizing seizure onset zone localization from ictal SEEG recordings, based on the time-frequency characteristics of ictal discharge propagation patterns. Requires clean ictal recordings rather than rejection of ictal segments. Proposed by Bartolomei et al. [CITATION NEEDED: Bartolomei et al. EI methodology papers]. RESEARCH USE ONLY — not a validated clinical diagnostic tool. | Seizure onset zone, ictal analysis, SEEG, ictal connectivity | advanced |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 14 — Additional Bad Segments](https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments)_
