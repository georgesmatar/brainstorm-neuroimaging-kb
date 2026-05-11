---
agent: connectivity-expert
source_tutorial: artifactsfilter
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 10 — Power Spectrum and Frequency Filters

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments. All statements about
epilepsy network analysis below are framed as research findings and investigational concepts.

---

## Connectivity Analysis Context

Tutorial 10 covers power spectral density (PSD) evaluation and frequency filtering — steps
that appear to precede connectivity analysis but that in fact define and constrain every
downstream connectivity metric. The filter choices made here determine which functional
coupling can be measured and which is irreversibly destroyed or distorted. This tutorial is
therefore a foundational dependency for all phase-based connectivity (PLV, PLI, wPLI,
coherence), amplitude-based connectivity (AEC, Pearson envelope correlation), and
causal/directed connectivity (Granger causality, PDC, DTF).

The five key connectivity-relevant topics addressed in this enrichment are:

1. How bandpass filtering defines the frequency band analysed by connectivity metrics.
2. Filter-induced phase distortion and its consequences for phase-sensitive connectivity.
3. Zero-phase (filtfilt) filtering and residual group delay in FIR filters.
4. Narrow-band filtering for high-frequency oscillation (HFO) connectivity research.
5. Filter length (order) effects on short-epoch connectivity estimation.

---

## Step-by-Step Expert Notes

### Step 1: Evaluate Noise Level Using Power Spectrum Density (Welch)

**Connectivity perspective:**
The PSD computed here is not only a diagnostic tool — it is the denominator of the coherence
function. Coherence between channels X and Y at frequency f is:

    Cxy(f) = |Sxy(f)|^2 / (Sxx(f) * Syy(f))

where Sxx(f) and Syy(f) are the auto-spectra estimated by precisely the Welch method
described in this step. The quality and frequency resolution of those auto-spectra directly
determines the dynamic range and bias of any subsequent coherence estimate.

Frequency resolution delta_f = fs / 2^nextpow2(N_estimator) controls the narrowest
frequency band in which coherence can be discriminated. With the tutorial parameters
(4 s window, 600 Hz sampling), delta_f ≈ 0.1465 Hz. This is sufficient for separating
classic EEG bands (delta < 4 Hz, theta 4–8 Hz, alpha 8–13 Hz, beta 13–30 Hz, gamma >30 Hz),
but may be coarser than desirable for fine-grained gamma or HFO connectivity analyses that
require sub-Hz frequency precision.

**Volume conduction / reference note:**
The PSD step itself does not introduce volume conduction, but it reveals the spectral
structure that will later affect how volume conduction manifests in connectivity estimates.
Broadband high-power artifacts (e.g., muscle activity visible as elevated power above 40 Hz)
will inflate coherence between any pair of channels seeing that artifact, producing spurious
high-frequency functional connectivity. Identifying such artifacts here — before computing
connectivity — is critical.

[EXPERT NOTE: A channel-level PSD map (2D sensor cap view, available by right-clicking the
spectrum figure) is particularly useful for identifying whether high-frequency power is
spatially focal (likely neural) or spatially diffuse (likely artifactual). Diffuse high-frequency
power is a red flag for volume conduction-inflated coherence in downstream analysis.]

**Epilepsy network application:**
In epilepsy research, PSD evaluation serves as a screening step before network analysis.
Research groups report that channels with pathologically elevated broadband power or
prominent interictal spike-related spectral peaks require special handling before coherence
or PLV matrices are computed. A channel that dominates the spectrum will appear falsely
connected to all other channels via volume conduction when coherence is used without
imaginary-part correction.

[CITATION NEEDED: PSD-guided channel exclusion protocols in epilepsy connectivity pipelines]

**Graph theory integration:**
Not directly applicable at this step, but the identification of noisy channels here determines
which nodes will be excluded from the connectivity graph. Excluding a high-artifact channel
affects the degree distribution and potentially the identification of hub nodes — an exclusion
decision that should be documented and justified in any published graph analysis.

---

### Step 2: Interpret the PSD — Identify Artifact Frequencies

**Connectivity perspective:**
Spectral peaks at 60/120/180 Hz (North America) or 50/100/150 Hz (Europe) are sinusoidal
artifacts with very high and stable amplitude. If they survive into connectivity analysis, they
produce near-perfect coherence (approaching 1.0) between all channel pairs at those
frequencies. This is not physiological synchrony — it is a shared external source picked up
by every electrode simultaneously.

Muscle artifact has a different spectral signature: broadband power elevation above
approximately 40 Hz, spatially distributed across temporal and frontal channels. This
broadband artifact:
- Inflates wideband coherence (especially > 40 Hz).
- Inflates PLV at high frequencies because the artifact imposes a consistent instantaneous
  phase relationship.
- Cannot be corrected by imaginary coherence alone if the artifact is not strictly zero-lag
  (muscle artifact often shows small but non-zero phase offsets between channels).

[EXPERT NOTE: The distinction between power line artifact (sinusoidal, zero-lag across
channels, coherence = 1 at artifact frequency) and muscle artifact (broadband, spatially
variable phase lags) is important because they require different connectivity corrections.
Power line: notch filter. Muscle: ICA, SSP, or careful epoch rejection — not filtering alone.]

**Epilepsy network application:**
Research suggests that uncontrolled muscle artifact is one of the major confounds in
high-frequency connectivity studies of epilepsy. High-frequency oscillations (HFOs: ripples
80–250 Hz, fast ripples 250–500 Hz) are used as putative markers of the seizure onset zone,
but they occupy the same spectral range as muscle artifact. A PSD showing diffuse broadband
power elevation above 80 Hz across all temporal channels should raise a flag before any
HFO-based connectivity analysis proceeds.

[EXPERT NOTE: Visual PSD inspection, as described in this step, is a necessary but not
sufficient method for separating HFO signal from muscle artifact. Additional validation
methods (spatial filtering, independent component analysis, waveform morphology inspection)
are required in research pipelines targeting HFO connectivity.]

---

### Step 3: Apply a Notch Filter to Remove Power Line Harmonics

**Connectivity perspective:**
The IIR notch filter used here (2nd order, implemented with filtfilt for zero-phase
application) has a direct and important relationship with phase-sensitive connectivity metrics.

Zero-phase filtering via filtfilt: the forward pass introduces a frequency-dependent group
delay; the backward pass applies the same delay in reverse, producing a net group delay of
zero. This means the instantaneous phase of the filtered signal is not distorted at frequencies
away from the notch. For PLV, coherence, and other phase-coupling metrics, zero-phase
filtering is strongly preferred because it does not introduce artificial phase offsets between
channels.

However, there is a subtlety: filtfilt effectively squares the filter's amplitude response
(doubles its order in terms of magnitude) and also alters the transient (edge effect)
behavior. The edge effects introduced by the notch filter at the start of each recording
contaminate phase estimates in those segments. Any connectivity analysis window overlapping
with a transient_notch event marker should be excluded.

Mathematical note on phase distortion at adjacent frequencies:
A 2nd order notch filter centered at 60 Hz with 2 Hz bandwidth causes some attenuation
(and thus phase distortion) in a small region around 60 Hz. The width of this phase-distortion
zone is approximately the filter's 3-dB bandwidth (2 Hz in this implementation). Connectivity
estimates in the 58–62 Hz range should be interpreted with caution even after notch filtering.

[EXPERT NOTE: If connectivity analysis targets the gamma band (30–80 Hz) or any range
adjacent to power line frequencies, it is advisable to inspect the filter's phase response
function explicitly (e.g., using MATLAB's freqz) to confirm the magnitude of phase distortion
at the frequencies of interest. A 2 Hz notch bandwidth produces minimal distortion at 55 Hz
or 65 Hz, but a wider notch would extend the distortion zone further.]

**Volume conduction / reference note:**
The notch filter does not alter the spatial structure of the signal — all channels receive the
same filter. Volume conduction relationships between channels are therefore unchanged by
notch filtering. A channel pair that was coherent due to volume conduction before notch
filtering will remain coherent after it (at non-notch frequencies).

**Epilepsy network application:**
In SEEG (stereo-EEG) recordings used in epilepsy presurgical evaluation, power line artifact
removal is essential before any connectivity matrix computation. SEEG records directly from
brain tissue with no skull attenuation, so volume conduction is minimal, but 50/60 Hz artifact
can still contaminate channels near poorly shielded equipment or near the scalp surface.

Research on epileptic network characterization using SEEG-based connectivity (coherence,
PDC, phase-locking) consistently applies notch filtering as a first preprocessing step.
[CITATION NEEDED: SEEG connectivity preprocessing standards paper]

**Graph theory integration:**
Not directly applicable. Notch filtering is a preprocessing step that precedes graph
construction.

---

### Step 4: Evaluate the Filter Effect by Re-Running PSD on Filtered Data

**Connectivity perspective:**
This verification step has a direct analogue in connectivity quality control: after any
filtering step, it is good practice to inspect not only the PSD (univariate) but also to
check that the cross-spectral density (CSD) between channel pairs does not show residual
artifact peaks. A residual 60 Hz peak in the CSD between two channels that are far apart
anatomically would indicate incomplete notch filtering and would inflate coherence at that
frequency.

[UNCERTAIN: Brainstorm does not appear to provide a direct cross-spectral matrix visualization
in the standard PSD viewer at this tutorial stage; verification of CSD residuals may require
exporting data to MATLAB for custom inspection.]

The edge effect duration for this dataset's notch filter is approximately 500 ms. For
connectivity analysis using short epochs (e.g., 1–2 s), an edge effect of 500 ms represents
25–50% of the epoch length — a substantial loss. This has implications discussed further
under Filter Length Effects below.

**Epilepsy network application:**
Residual power line peaks visible in the post-filter PSD indicate that the notch bandwidth
was too narrow relative to the actual frequency spread of the artifact (e.g., due to power
line frequency fluctuations around the nominal 60 Hz). In HFO connectivity studies, residual
harmonics at 120 and 180 Hz are particularly problematic because they fall within the ripple
and fast ripple bands used to define HFO connectivity networks.

---

### Step 5: Delete Original Unfiltered Files

**Connectivity perspective:**
This is a database management step with no direct effect on connectivity metrics. However,
it underscores an important pipeline integrity principle: once a filtering decision has been
made, downstream connectivity analyses must be performed exclusively on the filtered data.
Mixing filtered and unfiltered data in a connectivity comparison (e.g., comparing pre- and
post-filter coherence without proper controls) would produce spurious differences attributable
to the filter rather than to the biology.

---

## Key Connectivity Concepts Introduced by This Tutorial

### 1. Bandpass Filtering Defines the Connectivity Frequency Band

**Formula / Operation:**
A bandpass filter with lower cutoff f_low and upper cutoff f_high passes signal energy only
in [f_low, f_high] Hz. All phase and amplitude information outside this band is attenuated
or eliminated.

**Assumptions:**
The band of interest maps onto a physiologically or clinically meaningful oscillatory
process. Connectivity metrics computed after bandpass filtering are band-limited: they
measure coupling only within the passband.

**Implications for connectivity:**
- PLV after bandpass filtering to [8, 13] Hz measures alpha-band phase synchrony.
- Coherence after [80, 250] Hz bandpass measures ripple-band synchrony.
- The filter must be applied identically to all channels before computing the connectivity
  matrix; any channel-specific filtering would introduce artificial phase offsets.

**Limitations:**
Bandpass filtering can introduce spurious phase relationships if two channels have different
signal-to-noise ratios within the passband. A high-SNR channel will have a stable
instantaneous phase while a low-SNR channel's phase estimate will be dominated by noise —
producing a low but non-zero PLV that reflects noise correlation rather than neural coupling.

[EXPERT NOTE: For narrow-band connectivity analysis (e.g., HFO band, 80–250 Hz), the
signal-to-noise ratio of the instantaneous phase estimate is critically dependent on the
power of the narrowband signal relative to broadband noise in that range. Always inspect
the time-domain filtered signal before computing PLV or coherence in the HFO range.]

---

### 2. Filter-Induced Phase Distortion and Phase-Based Connectivity

**Core issue:**
Non-zero-phase filters (e.g., forward-only application of an IIR filter) introduce
frequency-dependent group delay:

    tau(f) = -d(phi(f)) / df

where phi(f) is the filter's phase response. This means that different frequency components
of the signal are delayed by different amounts. When two channels are filtered independently
with the same non-zero-phase filter, the delay is identical for both (assuming identical
sampling) and cancels in cross-spectral coherence or PLV. However, if channels have
different effective filter responses (e.g., due to different signal amplitudes clipping
digitally, or different filter implementations per channel), residual phase offsets appear.

**FIR filter (used in Brainstorm bandpass):**
Linear phase FIR filters introduce a constant group delay of M = N/2 samples (where N is
the filter order). Brainstorm compensates for this by shifting the output backward by M
samples. After this correction, the filter is effectively zero-phase for the passband.
However, in the transition band (between passband and stopband), phase behavior deviates
from linearity, and group delay is no longer constant.

[EXPERT NOTE: If connectivity is computed in a frequency range that falls partially within
the transition band of a FIR filter, PLV and coherence values in that range will include
a contribution from non-constant phase delay — i.e., an artificial phase structure introduced
by the filter. Always ensure the frequencies of interest are well inside the passband, not
at the band edges. A margin of at least one transition width is recommended.]

**IIR filter (used in Brainstorm notch):**
IIR filters have non-linear phase responses. Brainstorm applies IIR notch filters using
filtfilt (forward-backward), which achieves zero net phase delay across the signal. This is
correct for single-channel processing. For cross-channel connectivity, zero-phase filtfilt
is appropriate and does not introduce differential phase offsets between channels.

**Implications for PLV:**
PLV = |<exp(i * (phi_x(t) - phi_y(t)))>|_t

If both channels are filtered with the same zero-phase filter, their instantaneous phases
phi_x(t) and phi_y(t) are both free of filter-induced offsets. PLV then reflects genuine
phase synchrony. If filters differ between channels (different cutoffs, different orders,
different implementations), PLV will include a deterministic offset from the filter phase
difference — producing a spurious non-zero PLV.

**Implications for coherence:**
Coherence magnitude |Cxy(f)| is unaffected by constant phase offsets (because magnitude
discards phase). However, coherence phase (the argument of Cxy(f)) will be shifted by
filter-induced phase differences. This matters for causal connectivity metrics (PDC, DTF,
Granger causality in the frequency domain) that rely on coherence phase to infer directionality.

[EXPERT NOTE: A common error in pipeline development is to apply a bandpass filter to the
data for artifact removal, then compute directed connectivity on the filtered data without
verifying that the filter did not introduce directional asymmetry. If the filter was applied
causally (forward-only) rather than with filtfilt, the resulting data will appear to have
a "past predicts future" structure even for uncoupled channels — inflating Granger causality
and PDC estimates in the direction imposed by filter delay.]

---

### 3. Narrow-Band Filtering for HFO Connectivity

**Clinical research context:**
High-frequency oscillations (HFOs) — ripples (80–250 Hz) and fast ripples (250–500 Hz) —
are investigated as markers of epileptogenic tissue. Research suggests that regions generating
HFOs may form a network that overlaps with the seizure onset zone. Connectivity within this
HFO network (e.g., HFO-band coherence, PLV, or HFO co-occurrence rates between SEEG channels)
is an active area of epilepsy research.

[CITATION NEEDED: HFO network connectivity and epileptogenic zone identification — Jacobs et al.,
Zijlmans et al., or similar]

**Filter requirements for HFO connectivity:**
A bandpass filter targeting 80–250 Hz (ripple band) must meet the following requirements:

1. Passband ripple must be small (< 1 dB is typical) to avoid amplitude modulation artifacts.
2. Transition bands must be narrow relative to the passband to avoid contamination from
   neighboring muscle artifact (> 300 Hz) or lower-frequency activity.
3. The filter must be zero-phase (or have linear phase with full compensation) to preserve
   instantaneous phase for PLV computation.
4. Filter order must be sufficient: for an FIR filter at 1000 Hz sampling rate targeting
   80–250 Hz with 15% transition width, the order N can exceed several hundred samples.
   At N = 300 samples and 1000 Hz, the edge effect is 150 ms per end — substantial for
   short HFO events (typical HFO duration: 30–100 ms).

[EXPERT NOTE: Narrow-band FIR filtering in the HFO range applied to short HFO events
(< 200 ms) produces edge effects that can occupy the entire HFO epoch. In this case,
wavelet-based or Hilbert-based instantaneous frequency estimation may be more appropriate
than FIR-filtered PLV for HFO connectivity. This is a known limitation of filter-based
HFO connectivity pipelines.]

[UNCERTAIN: Brainstorm's built-in bandpass FIR implementation at high sampling rates and
its minimum epoch length requirements for HFO-band connectivity have not been explicitly
documented in the tutorials reviewed. Custom scripting may be required for HFO connectivity
in the Brainstorm environment.]

**Muscle artifact contamination of HFO connectivity:**
The HFO frequency range (80–500 Hz) overlaps with the spectral range of scalp and temporal
muscle artifact. Narrow-band filtering in this range does not distinguish neural HFOs from
muscle bursts — it passes both. Connectivity computed in the HFO band on scalp EEG is
therefore unreliable without additional spatial filtering (ICA, SSP, beamformer) or source
localization. SEEG is strongly preferred for HFO connectivity research precisely because
its intracranial placement minimizes scalp muscle contamination.

---

### 4. Filter Length (Order) Effects on Short-Epoch Connectivity Estimation

**Core constraint:**
FIR filter order N is related to the edge effect duration: M = N/2 samples are corrupted
at each end of a filtered segment. For a connectivity analysis based on short epochs (e.g.,
1-second post-stimulus windows in evoked response paradigms), the edge effect duration
directly reduces the usable epoch length:

    Usable epoch length = Epoch length - 2 * M / fs  (in seconds)

For a 60-dB stopband attenuation FIR bandpass filter targeting delta band (0.5–4 Hz) at
600 Hz sampling rate with 15% transition width:
- Transition width ≈ 0.15 * 0.5 Hz = 0.075 Hz
- Required filter order N ≈ fs / (transition_width) = 600 / 0.075 = 8000 samples
- Edge effect = 8000 / 2 / 600 = ~6.7 seconds per end

This means a low-frequency bandpass filter with tight transition bands requires epochs
longer than approximately 13.4 seconds just to have a single sample of usable data.
This is not a theoretical concern — it is a practical limit that catches many researchers
who apply low-frequency bandpass filtering to short epochs before computing connectivity.

[EXPERT NOTE: Brainstorm's automatic transition width setting (50% of the lower passband
edge for cutoffs <= 5 Hz) is specifically designed to widen the transition band for
low-frequency high-pass filters, reducing filter order and edge effects at the cost of
a less sharp transition. This design choice reflects the practical epoch-length constraint
described above. Researchers overriding this default to achieve sharper low-frequency
transitions must account for the resulting increase in edge effect duration.]

**Connectivity-specific impact of filter order:**

For PLV estimation with K time points after edge trimming:
- PLV variance decreases as 1/K. Short usable epochs → high variance → unreliable PLV.
- Minimum recommended epoch length for stable PLV: > 10 / f_center (where f_center is the
  center frequency of the band), but this is a heuristic, not a formal bound.
  [UNCERTAIN: formal minimum epoch length requirements for stable PLV have not been
  established with high consensus in the literature; different papers use different rules]

For coherence estimation:
- Coherence estimated from a single epoch with K points has very high variance.
- Welch-style coherence (averaging cross-spectral estimates across multiple epochs) requires
  at least 5–10 independent epochs for reasonable coherence estimates; more is better.
- Fewer usable time points per epoch (due to edge trimming) means either fewer epochs
  (lower K for Welch averaging) or more original data needed.

For Granger causality / MVAR models:
- Model order selection (AIC/BIC) requires a minimum data length of several times the
  selected model order times the number of channels. Short epochs after edge trimming
  may produce underdetermined MVAR models — inflating apparent connectivity.
- [EXPERT NOTE: For MVAR-based directed connectivity (PDC, DTF, Granger) on short epochs,
  it is preferable to fit the MVAR model to the broadband signal and then evaluate
  frequency-domain connectivity measures (PDC, DTF) at the frequencies of interest, rather
  than applying a bandpass filter before MVAR fitting. Bandpass filtering before MVAR
  fitting can introduce filter-artifact directionality as described above.]

---

## Key Connectivity Concepts Introduced

| Metric / Concept | Formula | Limitations | Epilepsy Research Use |
|---|---|---|---|
| Coherence | Cxy(f) = |Sxy(f)|^2 / (Sxx(f)*Syy(f)) | Volume conduction, common reference, spurious peaks at artifact frequencies | Ictal/interictal connectivity matrices, SOZ identification (investigational) |
| Phase-Locking Value (PLV) | PLV = |<exp(i*(phi_x - phi_y))>|_t | Not robust to volume conduction; sensitive to filter phase errors; high variance at short epochs | Band-specific phase synchrony in epileptic networks (investigational) |
| Imaginary Coherence | Im(Cxy(f)) / normalization | Discards zero-lag coupling (including genuine zero-lag); reduced sensitivity | Preferred for scalp EEG where volume conduction is severe |
| Filter group delay tau(f) | tau(f) = -d(phi(f))/df | Non-zero for IIR; zero (after compensation) for linear-phase FIR | Must be verified to be zero-phase before PLV/coherence on filtered data |
| Edge effect (FIR) | M = N/2 samples per end | Reduces usable epoch length; severe for low-frequency filters | Must be excluded from all connectivity windows |
| Welch PSD | P(f) = (1/K)*sum|FFT(w*x_k)|^2 / (fs*sum(w^2)) | Frequency resolution limited by window length; biased near spectrum edges | Noise characterization before connectivity; denominator of coherence |

---

## Multimodal Connectivity Integration Notes

**Structural connectivity prerequisite:**
The filtering decisions made in Tutorial 10 apply equally to MEG/EEG functional connectivity
and to SEEG-based structural-functional comparisons. When overlaying functional connectivity
matrices onto structural connectivity (tractography-derived white matter pathways), the
frequency band of the functional connectivity must be chosen to match the timescale of
structural processes under investigation. Low-frequency (delta/theta) connectivity is
generally associated with long-range structural pathways; gamma and HFO connectivity is
associated with local cortical networks.

**Source-level connectivity:**
Source estimation (Tutorial 22) and scout-based analysis (Tutorial 23) typically require
filtered sensor-level data as input. The bandpass filter applied in Tutorial 10-style
preprocessing defines which frequency band the source model will represent. Source-level
functional connectivity (e.g., between reconstructed cortical parcels) inherits all the
filter-related properties described above — including the phase distortion, edge effects,
and SNR constraints.

**Cross-frequency coupling:**
Phase-amplitude coupling (PAC) analysis — measuring the coupling between the phase of a
low-frequency oscillation and the amplitude of a high-frequency oscillation — requires
independent bandpass filtering for the phase signal and the amplitude signal. The filter for
the phase signal (e.g., theta: 4–8 Hz) and the filter for the amplitude signal (e.g., HFO:
80–250 Hz) must each satisfy the zero-phase and edge-effect requirements described above,
independently. [EXPERT NOTE: PAC analysis is highly sensitive to non-stationarity and to
spectral leakage between the phase band and the amplitude band. A sufficiently sharp bandpass
for the phase signal is critical to prevent low-frequency amplitude modulation of the signal
from being misinterpreted as amplitude modulation at the carrier frequency.]

---

## Summary of Connectivity-Critical Decisions in Tutorial 10

1. The PSD window length (4 s) defines the frequency resolution of auto-spectra that
   form the denominator of coherence — coarser resolution means band-averaging in coherence.
2. The notch filter (IIR, filtfilt) is zero-phase and appropriate for use before phase-based
   connectivity; edge effects from the notch must be excluded from connectivity windows.
3. Bandpass filter (FIR, linear phase) introduces edge effects of M = N/2 samples per end
   that scale with filter order; low-frequency bandpass filters can have edge effects of
   several seconds, consuming entire short epochs intended for connectivity analysis.
4. Filtering to a narrow HFO band (80–250 Hz or 250–500 Hz) is feasible but requires
   careful validation of the SNR, edge effects, and separation from muscle artifact before
   HFO-band connectivity matrices are interpreted.
5. Any causal (forward-only) filter application before Granger causality or PDC estimation
   will introduce artifactual directionality in the connectivity output.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments. All epilepsy network
statements above are framed as investigational research findings. Clinical decisions require
full evaluation by qualified multidisciplinary teams.

---

CONNECTIVITY ENRICHMENT: docs/processed/tutorial-artifactsfilter-connectivity-enriched.md
