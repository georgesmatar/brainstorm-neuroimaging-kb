---
agent: connectivity-expert
source_tutorial: reviewraw
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 5 — Review Continuous Recordings

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.

---

## Connectivity Analysis Context

Tutorial 5 does not directly compute any connectivity metric. It covers raw data visualization,
navigation, display modes, montage selection, amplitude scaling, and on-the-fly visualization
filters. From a connectivity analysis perspective, however, every action performed at this stage
has direct and consequential implications for every connectivity metric that will be derived
downstream.

Raw data quality is the single most important determinant of connectivity estimate validity.
Artifact contamination, non-stationarity, recording length, and reference configuration all
introduce systematic bias into coherence, PLV, PLI, Granger causality, PAC, and graph-theoretic
measures derived from those metrics. This enrichment addresses those upstream dependencies
explicitly.

The steps in this tutorial are therefore prerequisites to — not disconnected from — connectivity
analysis. Decisions made here (which segments to keep, whether a filter is applied, how much
data is reviewed) propagate directly into connectivity estimates.

---

## Step-by-Step Expert Notes

### Step 1: Open the Recordings

**Connectivity perspective:** Opening and inspecting raw recordings is the entry point of the
connectivity analysis quality control pipeline. Before computing any pairwise metric (coherence,
PLV, AEC, Granger), the analyst must confirm that the signal present in each channel is
neurophysiological in origin and not dominated by artifact. A connectivity matrix computed from
artifact-contaminated channels will reflect the spatial distribution of the artifact source, not
neural coupling.

**Volume conduction / reference note:** For MEG data (as used in this tutorial), volume
conduction is less severe than for scalp EEG because the magnetic field does not smear as
severely through the skull and scalp. However, CTF axial gradiometers have overlapping spatial
sensitivity, meaning that a single strong brain source can still appear correlated across many
sensors — producing spurious coherence that does not reflect direct functional coupling.
[EXPERT NOTE: For scalp EEG, the common reference electrode is the dominant source of
artifactual zero-lag coherence. Choosing a reference (average, linked mastoid, Laplacian) at
the raw review stage — or confirming the reference used — is therefore a connectivity-relevant
decision, not merely a display choice.]

**Epilepsy network application:** Visual inspection of raw SEEG or scalp EEG at this step is
where an experienced reader first identifies channels with continuous ictal or interictal
discharge. These channels carry abnormally high spectral power at epileptic frequencies and will
dominate coherence, PLV, and directionality estimates if included without care. A channel
showing near-continuous spiking is not an independent signal source for connectivity purposes —
it is effectively a driven oscillator.

**Graph theory integration:** Not yet applicable at this step. The graph (nodes = channels or
source parcels, edges = connectivity metric values) cannot be defined until channels are
validated.

---

### Step 2: Navigate in Time

**Connectivity perspective:** Time navigation during raw review is the practical mechanism for
assessing stationarity — one of the core assumptions underlying most connectivity metrics.

Stationarity requires that the statistical properties of the signal (mean, variance, spectral
content) do not change over the analysis window. Connectivity metrics that assume stationarity
include:

- **Coherence** Cxy(f) = |Sxy(f)|² / (Sxx(f) · Syy(f)): computed from power spectral density
  estimates that assume ergodicity over the averaging window.
- **PLV** (Phase-Locking Value): assumes that phase differences are drawn from a stationary
  distribution.
- **Granger causality / MVAR models**: explicitly require weak stationarity (constant mean and
  autocovariance).

During time navigation, the analyst should observe whether:

1. Signal amplitude is approximately constant across the recording (no progressive drift or
   step changes suggesting electrode movement, sweat artifact, or impedance change).
2. Spectral content appears visually consistent across epochs (no abrupt shifts in dominant
   frequency that would indicate a state change — sleep-wake transitions, interictal bursts,
   seizures).
3. There are no sustained segments of flat signal (electrode loss) interspersed with normal
   data.

[EXPERT NOTE: Non-stationarity is the most common and least acknowledged source of error in
EEG/MEG connectivity studies. A recording that looks continuous on a global scale may contain
multiple stationary sub-segments separated by state transitions. Connectivity computed across
such transitions will be a meaningless blend of coupling regimes. Segment-based approaches
(computing connectivity within stationary windows and aggregating) mitigate this but require
sufficient data per window.]

**Recording length requirements:**

The minimum recording length needed for a reliable connectivity estimate is a function of:
- The frequency of interest: lower frequencies require longer windows for spectral resolution.
  For frequency f, a single window of at least 1/f seconds is needed for one cycle; in practice,
  spectral estimation requires many cycles. A standard recommendation for coherence estimation
  in the alpha band (8-12 Hz) is at minimum 10 seconds of artifact-free data, and preferably
  60 seconds or more.
- The number of spectral averages: coherence estimators using Welch's method average over
  K overlapping windows. More windows yield lower variance estimates. As K → ∞, the coherence
  estimate converges to the true value. [UNCERTAIN: the exact minimum K is dataset- and
  frequency-dependent; published recommendations range from K ≥ 10 to K ≥ 30 for coherence
  stability, but no universal threshold exists.]
- The complexity of the network: graph-theoretic analyses of N × N connectivity matrices are
  numerically unstable when N is large and the number of independent data samples is small
  relative to N².

[EXPERT NOTE: A common error in connectivity studies is computing pairwise coherence over
very short segments (e.g., 1–2 seconds) without explicit validation that spectral estimates
are stable. The visualization in this tutorial — where the default epoch is 1 second — would
be entirely insufficient for reliable coherence estimation in slow frequency bands. This
tutorial's purpose is visual review, not connectivity computation, but the analyst should be
aware of this distinction before selecting analysis windows downstream.]

**Epilepsy network application:** For ictal connectivity analysis, the concept of stationarity
is fundamentally challenged: seizure dynamics are by definition non-stationary. Research
approaches to this include short-time connectivity (sliding window coherence, instantaneous
PLV), state-space models, and time-varying MVAR models. [CITATION NEEDED: specific
methodological papers on non-stationary connectivity in ictal recordings.]

---

### Step 3: Switch Epoched/Continuous Mode

**Connectivity perspective:** This step has direct implications for connectivity analysis because
epoch boundaries introduce artificial discontinuities into the signal that can corrupt spectral
and phase estimates.

When a continuous recording is artificially segmented into 1-second epochs and then a Fourier
transform is applied across epoch boundaries, the discontinuity at the boundary generates
spectral leakage — spurious broadband power that artificially inflates coherence across all
frequencies. Switching to continuous mode before applying spectral connectivity analysis avoids
this artifact.

**Critical point for connectivity:** If analysis is later performed on epoched data (e.g., event-
related connectivity around stimulus onset), the analyst must ensure:

1. Epochs are long enough to accommodate the spectral frequency of interest.
2. A taper (Hann, Slepian multitaper) is applied to each epoch before FFT to suppress edge
   artifacts.
3. Epochs that span a genuine signal discontinuity (e.g., a seizure onset or a bad segment) are
   excluded.

[EXPERT NOTE: Multitaper spectral estimation (Thomson, 1982; implemented in Brainstorm via
the time-frequency tools) is substantially more robust to edge effects and provides better
spectral concentration than single-taper methods. For connectivity analyses where frequency
resolution matters, multitaper methods are preferred over the Welch periodogram.]

**Epilepsy network application:** For interictal connectivity analysis in epilepsy, continuous
recordings are typically used and the analyst must select contiguous artifact-free segments of
sufficient length. Identifying those segments requires exactly the kind of careful visual review
described in this tutorial.

---

### Step 4: Select Display Mode (Butterfly / Column)

**Connectivity perspective:** The Butterfly display mode, where all traces are overlaid, provides
a rapid visual estimate of the global amplitude correlation structure across channels. A
recording in which all channels simultaneously deflect in the same direction — visible as
concerted movements in the butterfly plot — is showing a global signal component consistent
with:

1. Volume conduction (common neural source seen by all sensors).
2. A common reference artifact.
3. A movement artifact (head movement in MEG, electrode bridging in EEG).

All three of these produce spurious zero-lag synchrony — artificially inflated coherence and
PLV values at all electrode pairs. The butterfly display is therefore an informal but rapid
screening tool for the presence of these globally correlated artifact components.

[EXPERT NOTE: A visually "clean" butterfly plot with independent channel fluctuations does not
guarantee the absence of volume conduction effects at the level of individual electrode pairs.
Volume conduction can create spurious connectivity between nearby electrodes even when the
global pattern looks uncorrelated. Imaginary coherence (Im[Cxy(f)]) and PLI/wPLI are the
recommended metrics for addressing this.]

**Volume conduction / reference note:** For this tutorial's CTF MEG data, a globally coherent
deflection visible in Butterfly mode should prompt investigation of whether CTF 3rd-order
gradient compensation was applied (Step 6 context, CTF compensation term). Incomplete
compensation leaves correlated environmental magnetic noise across all sensors — a direct
source of spurious coherence.

---

### Step 5: Montage Selection

**Connectivity perspective:** Montage selection in this tutorial refers to choosing a spatial
subset of sensors for display. In scalp EEG this term also covers re-referencing strategies,
which are among the most consequential decisions for connectivity analysis.

**Re-referencing and connectivity:**

- **Linked mastoid / earlobe reference:** Introduces a common signal component to all channels.
  Any two channels sharing this reference will appear coherent even in the absence of true
  coupling. Coherence and PLV will be inflated for all channel pairs — systematically.
- **Average reference:** The average reference removes the mean scalp potential. For N
  electrodes, this introduces a correlation of −1/(N−1) between any two electrode pairs, which
  artificially reduces estimated coherence for large arrays and creates complex biases for
  smaller arrays. [UNCERTAIN: the direction of bias depends on the true field configuration and
  N; no single correction fully eliminates this bias.]
- **Laplacian (current source density) reference:** Spatially high-pass filters the potential
  field, strongly attenuating volume-conducted far-field contributions. Improves spatial
  specificity of coherence estimates but reduces sensitivity to distant coupling and alters
  spectral content.
- **Bipolar montage:** The most common in SEEG. Each channel is the difference of two adjacent
  electrode contacts. Bipolar derivations are largely immune to volume conduction because they
  subtract the common far-field component. Coherence between bipolar SEEG channels primarily
  reflects local functional coupling between cortical territories sampled by adjacent contacts.

[EXPERT NOTE: For SEEG data specifically, the bipolar montage is the connectivity analyst's
preferred reference strategy. It is not available in the basic Montage drop-down described in
this tutorial — it requires the Montage Editor (a separate tutorial). Analysts planning
connectivity analyses should plan bipolar derivation configuration early in the pipeline.]

**Epilepsy network application:** In epilepsy SEEG connectivity studies, montage choice
(particularly bipolar vs. monopolar) substantially changes which connections appear significant
in the functional connectivity matrix. Research groups do not always use the same montage,
which is one source of between-study irreproducibility. [EXPERT NOTE: Studies should always
report the reference strategy used, and connectivity claims should be validated with at least
one reference-free metric (imaginary coherence, wPLI) as a sensitivity check.]

---

### Step 6: Amplitude Scale Adjustment

**Connectivity perspective:** Amplitude scaling in the display does not affect connectivity
computation (connectivity metrics operate on saved data, not display scaling). However, the
display gain controls and DC offset removal in this step reveal two artifact types that directly
degrade connectivity estimates:

1. **DC drift / slow potential shift:** A slowly drifting DC component adds low-frequency power
   to every affected channel. If the drift is common to many channels (e.g., from a shared
   ground or reference electrode issue), it creates spurious low-frequency coherence. High-pass
   filtering (typically ≥ 0.5 Hz or ≥ 1 Hz) before connectivity analysis removes this. The DC
   offset removal toggle in the display is a visualization convenience — it does not apply the
   filter to the saved data.
2. **High-amplitude artifact channels:** Channels with intermittent high-amplitude artifacts
   (muscle, movement) will have high variance. When amplitude is displayed without DC removal
   or appropriate gain, these channels are recognizable by their large excursions. In Granger
   causality and MVAR-based measures (PDC, DTF), a single channel with intermittent large-
   amplitude artifacts will distort the model fit for all other channels — a "bad leverage point"
   problem in regression terms.

[EXPERT NOTE: The amplitude scale at which epileptic spikes are visible (approximately 7 µV/mm
in standard EEG) is not the same amplitude scale at which subtle high-frequency oscillations
(HFOs, 80–500 Hz) are visible. HFO analysis requires substantial amplitude gain increase and
a display bandpass of 80–500 Hz. This distinction matters for connectivity: PAC analyses
coupling low-frequency phase (theta/alpha) to HFO amplitude require that HFO-containing
channels are first identified by this kind of high-gain, high-pass filtered review.]

**Stationarity note:** Channels showing abrupt amplitude changes (transient saturation,
electrode movement artefacts) violate the stationarity assumption of all MVAR-based connectivity
methods. These segments must be excluded (marked as bad segments in Tutorial 14) before
connectivity estimation.

---

### Step 7: Set Axis Resolution

**Connectivity perspective:** Axis resolution at standard clinical EEG settings (30 mm/s,
7 µV/mm) allows the analyst to visually discriminate:

- **Spike morphology:** Sharp-component duration < 70 ms, slow-wave component 200–300 ms;
  distinguishing these morphologies from normal background rhythms is critical because sustained
  interictal discharge channels should be treated differently in connectivity analyses (see Step 1
  note).
- **Oscillation frequency:** At 30 mm/s, alpha oscillations (8–12 Hz) produce approximately
  2.5–3.75 mm per cycle, which is visually resolvable. Gamma band oscillations (> 30 Hz) are
  not individually resolvable at this speed — a separate high-gain narrow time-window is needed.

The axis resolution step does not alter connectivity computations, but it determines the visual
quality of the data inspection that precedes those computations. Poor review quality at this
stage leads to incomplete artifact rejection and unreliable connectivity estimates.

**Graph theory integration:** Not directly applicable. However, the number of valid (non-
artifact) channels identified through careful visual review at this step determines the number
of nodes in the subsequent connectivity graph. A graph built from N channels, K of which are
artifact-contaminated, will have K corrupted nodes with inflated degree and betweenness
centrality — potentially misidentifying artifact nodes as network hubs.

---

### Step 8: Visualization Filters

**Connectivity perspective:** This is the step with the most direct and nuanced relationship to
connectivity analysis. The visualization filters applied here are transient (not saved), but they
provide the analyst with a preview of what the signal looks like in specific frequency bands —
the same bands in which connectivity will later be computed.

**Band-specific artifact identification:**

| Frequency band | Visualization filter | Artifact type revealed | Connectivity impact |
|---|---|---|---|
| Delta (1–4 Hz) | High-pass 0.5 Hz, low-pass 4 Hz | Slow drift, sweat, movement | Spurious low-frequency coherence |
| Alpha (8–12 Hz) | Band-pass 8–12 Hz | Eye movement contamination (occipital) | Inflated occipital coherence |
| Beta (13–30 Hz) | Band-pass 13–30 Hz | Muscle artifact (frontal, temporal) | Inflated coherence at artifact-affected channels |
| Gamma (30–100 Hz) | High-pass 30 Hz | Muscle, electrode noise | Inflated gamma coherence, spurious PAC |
| HFO (80–500 Hz) | High-pass 80 Hz | Electrode noise, ripples, fast ripples | Critical for PAC analysis |
| Power line | Notch 50 or 60 Hz | Power-line interference | Notch-shaped coherence artifact at 50/60 Hz |

**Filter edge effects and connectivity:**

When visualization filters are applied to short time windows (the default 1-second window in
this tutorial), edge transients occur at the start and end of the window. For a FIR filter of
order M, approximately M/2 samples at each edge are corrupted by the transient. For a 0.5 Hz
high-pass filter, M may be several hundred samples at typical EEG sampling rates (600–2048 Hz),
meaning the edge corruption can consume a significant fraction of a short window.

[EXPERT NOTE: This edge artifact problem is even more severe for connectivity analysis than for
visualization, because connectivity methods that use short-time Fourier transforms or
instantaneous phase extraction are applied to windows of the same length. Analysts must ensure
that the effective artifact-free portion of each window is long enough for reliable connectivity
estimation after accounting for filter ringing. A minimum window length of 5× the filter
transition band period is a practical heuristic. [UNCERTAIN: No universally accepted minimum
window length formula exists; the correct value is filter- and frequency-dependent.]]

**Notch filters and coherence:**

Power-line notch filters create a narrow spectral null at 50 or 60 Hz. This null is correlated
across all channels (the notch is applied identically). As a consequence, coherence at or
near the notch frequency will be artificially inflated (because the suppression of a common
component paradoxically creates a common residual pattern). Connectivity analyses in the
40–80 Hz gamma band should either avoid the notch frequency or use methods that are robust
to spectral line contamination (e.g., multitaper methods with adaptive weighting).

**PAC and visualization filters:**

Phase-Amplitude Coupling (MI, Tort et al.) requires that both the phase signal (low-frequency
band) and the amplitude signal (high-frequency band) are cleanly resolved. The visualization
filter in this tutorial provides a direct preview of whether:
1. The low-frequency band (e.g., theta 4–8 Hz) contains visible oscillatory structure or is
   dominated by noise.
2. The high-frequency band (e.g., gamma 40–100 Hz or HFO 80–250 Hz) contains identifiable
   broadband power increases rather than narrow-band artifact.

Research suggests that PAC between theta/alpha phase and gamma/HFO amplitude may be elevated
in epileptogenic tissue compared to non-epileptogenic regions, but this claim is investigational
and subject to significant methodological sensitivity. [CITATION NEEDED: Canolty et al. 2006;
Tort et al. 2008; specific epilepsy PAC papers such as Weiss et al. 2013 or similar.] [EXPERT
NOTE: PAC is particularly susceptible to contamination by epileptic sharp transients, which
produce broadband high-frequency power that can be phase-locked to the low-frequency component
of the spike waveform — generating apparent PAC that reflects spike morphology rather than
neural coupling. Visual review at this step should specifically flag channels with frequent
sharp transients before any PAC analysis.]

---

## Key Connectivity Concepts Introduced

This tutorial introduces no connectivity metrics directly. It introduces the data quality
conditions that connectivity metrics require. The table below maps tutorial concepts to their
downstream connectivity implications.

| Tutorial concept | Connectivity relevance | Key limitation |
|---|---|---|
| Continuous recording | Provides long uninterrupted segments for stationarity | Long recordings may contain state changes that violate stationarity |
| Epoched file | Short segments suitable for event-related connectivity | Edge effects, insufficient length for low-frequency coherence |
| Visualization filter | Preview of band-specific signal quality | Not saved; edge artifacts in short windows |
| Butterfly display | Visual screen for global artifact (volume conduction proxy) | Does not detect pairwise volume conduction |
| Montage (re-referencing) | Reference choice determines coherence bias direction | No reference is free of all bias; reference-robust metrics (wPLI) needed |
| DC offset removal | Identifies slow drift (spurious low-frequency coherence source) | Window-dependent; does not replace high-pass filtering |
| Amplitude scaling | Identifies high-amplitude artifact channels | Does not quantify artifact — only enables visual detection |
| CTF compensation | Reduces correlated environmental noise across sensors | Residual environmental noise still possible after compensation |

---

## Stationarity: The Critical Upstream Requirement

All major connectivity metrics used in EEG/MEG/SEEG research carry an explicit or implicit
stationarity requirement. This section consolidates the stationarity constraints by metric
class, because the raw data review described in Tutorial 5 is precisely the step at which
non-stationarity must be identified and addressed.

**Spectral methods (coherence, imaginary coherence):** Require the cross-spectral density
estimate to be computed over a stationary window. Non-stationarity inflates the variance of
the coherence estimate and can produce coherence values between 0 and 1 that have no
interpretable meaning. Welch's method with many short windows averages over local stationarity
but still assumes that the process is stationary across the full averaging period.

**Phase methods (PLV, PLI, wPLI):** PLV is the time-average of the unit complex exponential
of the phase difference. If the phase relationship between two channels is not stable across
the analysis window (non-stationary coupling), PLV will underestimate the true coupling during
coupled sub-intervals and the estimate is a mixture of coupled and uncoupled states.
[UNCERTAIN: whether this leads to systematic underestimation or merely increased variance
depends on the structure of the non-stationarity.]

**Granger causality / MVAR (PDC, DTF):** These methods fit a linear multivariate autoregressive
model to the data. The model assumes weak stationarity (constant mean, constant autocovariance
structure). Any non-stationarity — particularly abrupt changes from artifacts, state
transitions, or seizure activity — will cause the MVAR model to fit a spurious average of
multiple dynamical regimes. The resulting PDC and DTF values will not correspond to any actual
directed coupling in the data.

**Recommended practice:** Before connectivity analysis, identify and exclude or segment all
data intervals flagged during raw review (this tutorial) as containing artifacts, state
changes, or sustained pathological activity. This is the function of Tutorials 11–14 (bad
channels, artifact detection, SSP, bad segments) and must precede any connectivity computation.

---

## Recording Length Guidelines for Connectivity Estimation

The following are approximate guidelines synthesized from the connectivity methods literature.
[UNCERTAIN: these values are approximate and vary with signal-to-noise ratio, sampling rate,
frequency of interest, and specific estimator used. They should be treated as minimums, not
guarantees.]

| Connectivity metric | Minimum artifact-free duration | Notes |
|---|---|---|
| Coherence (delta, 1–4 Hz) | 60–120 s recommended | Very long windows needed; or many short averages |
| Coherence (alpha, 8–12 Hz) | 20–60 s | Standard resting-state EEG paradigm |
| Coherence (beta, 13–30 Hz) | 10–30 s | |
| Coherence (gamma, 30–80 Hz) | 5–15 s | But muscle artifact is severe in this band |
| PLV / wPLI (any band) | Similar to coherence for same band | Instantaneous PLV can be computed per window |
| Granger / MVAR (broadband) | 10–30 s minimum; more is better | Model order selection (AIC/BIC) requires sufficient data |
| PAC (theta-gamma) | 30–60 s minimum | PAC estimators have high variance in short windows |
| AEC (amplitude envelope) | 20–60 s | Similar to coherence requirements |

The 1-second default display epoch in Tutorial 5 is two to three orders of magnitude shorter
than what is required for reliable low-frequency connectivity estimation. Systematic long-
segment review, as enabled by the navigation tools in this tutorial, is the mechanism for
identifying and aggregating sufficient artifact-free data.

---

## Artifact Contamination of Connectivity Metrics: Summary

| Artifact type | Visual signature in raw review | Connectivity metric most affected |
|---|---|---|
| Muscle (EMG) | High-frequency broadband bursts, typically frontal/temporal | Gamma coherence, gamma PLV, PAC (HF amplitude), Granger (model order inflation) |
| Eye movement (EOG) | Large-amplitude slow deflection, maximal at frontal/prefrontal | Delta coherence, low-frequency PLV, DC drift |
| Eye blink | Large-amplitude sharp biphasic, frontal | Broadband coherence (artifact spread), wPLI less affected |
| Cardiac (ECG) | Regular ~1 Hz large deflection visible in all channels | 1 Hz and harmonics coherence, PLV at cardiac frequency |
| Power-line (50/60 Hz) | Sinusoidal visible at high gain | Narrow-band coherence at notch frequency |
| Electrode movement | Step change in one channel, high amplitude | MVAR model corruption, betweenness centrality inflation for that channel |
| Head movement (MEG) | Correlated broadband deflection across many sensors | Global coherence, spurious network hubs |
| Epileptic spike | Sharp transient + slow wave, focal or generalized | PAC (spike morphology mimics PAC), coherence (spike spread) |
| Sleep state transition | Sustained change in background frequency content | Non-stationarity in all metrics; requires segmentation |

---

## Multimodal Connectivity Integration Notes

Tutorial 5 involves a MEG dataset (CTF, .ds format). MEG functional connectivity downstream
from this tutorial can be integrated with structural connectivity as follows:

**MEG functional connectivity → structural connectivity comparison:**
Functional coupling measured by coherence or AEC in MEG source space (after source
reconstruction, Tutorials 20–23) can be compared with white matter tract strength measured by
diffusion MRI tractography. Research suggests that the backbone of resting-state MEG functional
connectivity overlaps substantially with the major structural connectivity pathways, particularly
for long-range alpha-band coupling. [CITATION NEEDED: Brookes et al. 2011; Wirsich et al.
2020 or similar.] [EXPERT NOTE: This comparison is only valid after source reconstruction, not
at the sensor level, because MEG sensors do not map one-to-one onto brain regions.]

**MEG → EEG/SEEG:** The raw data review skills from Tutorial 5 transfer directly to SEEG data
review in epilepsy. The key difference is that SEEG electrodes sample local field potentials
from within the cortex, dramatically reducing volume conduction. Coherence between bipolar SEEG
channels is therefore a more spatially specific measure than scalp EEG coherence. The artifact
types differ (SEEG: electrode noise, movement artifact, post-ictal suppression; MEG: head
movement, environmental noise), but the visual inspection workflow is identical.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All connectivity-based claims about epileptogenic zone localization or surgery outcome are
investigational research findings and must not be used for clinical decision-making without
integration with full clinical evaluation by a qualified epilepsy team.
