---
agent: connectivity-expert
source_tutorial: epoching
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching
tutorial_number: 15
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 15 — Import Epochs

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.

---

## Connectivity Analysis Context

Tutorial 15 covers the conversion of continuous EEG/MEG recordings into fixed-length epochs
(trials) anchored to event markers. At first glance this appears to be a purely procedural step.
From a connectivity analysis standpoint, epoching is one of the most consequential decisions in
the entire pipeline. Every connectivity metric computed downstream — coherence, PLV, PLI, wPLI,
PAC, AEC, Granger causality, PDC, and graph-theoretic derived measures — inherits its
frequency resolution, time resolution, and statistical power directly from epoch design choices
made at this stage. Errors introduced here propagate silently through all subsequent analyses.

This tutorial engages with the following connectivity-relevant concepts:

- Frequency resolution as a function of epoch length (Rayleigh resolution)
- Wavelet edge effects and their interaction with connectivity estimation windows
- DC offset and baseline correction as prerequisites for valid cross-channel estimation
- Trial averaging for connectivity measures (pooling vs. averaging strategies)
- Artifact rejection as a prerequisite for unbiased connectivity estimation
- The relationship between number of good trials, stationarity assumptions, and connectivity
  reliability

---

## Step-by-Step Expert Notes

### Step 1: Import Epochs into Database

**Connectivity perspective.**
The epoch time window [-100, +500] ms (600 ms total) directly determines the frequency
resolution of any spectral connectivity measure computed on individual trials.

Fourier-based spectral resolution: delta_f = 1 / T_epoch

For T = 0.6 s: delta_f = 1.67 Hz. This means coherence, PLV, PDC, and DTF estimates will
have a native resolution of ~1.67 Hz per frequency bin. Frequency bins below approximately
3-4 Hz will be represented by only 1-2 data points, making low-frequency connectivity
estimates unreliable from this epoch length alone.

For Morlet wavelet-based connectivity (which does not rely on a single epoch-level FFT), the
resolution is frequency-dependent by design, but the epoch must still be long enough that the
wavelet fit window (cone of influence) falls within the usable analysis period. At 2 Hz the
cone of influence extends 500 ms from each edge, meaning a 600 ms epoch leaves essentially
zero usable time points at 2 Hz for wavelet-based connectivity.

Practical implication: connectivity analyses targeting delta (1-4 Hz) or theta (4-8 Hz) bands
require substantially longer epochs, typically 2-4 seconds of usable data per trial after
discarding edge-contaminated regions.

DC offset removal is a critical prerequisite for cross-channel connectivity measures. A
non-zero mean (DC offset) inflates the zero-frequency component of the power spectrum and can
produce spurious low-frequency coherence between channels sharing similar electrode impedances
or reference-related offsets. Brainstorm's baseline subtraction step (subtracting the pre-
stimulus interval mean) removes this confound before any spectral computation.

formula: channel_corrected[t] = channel[t] - mean(channel[t_baseline_start : t_baseline_end])

This is mathematically equivalent to a high-pass operation at DC, and it reduces artificially
inflated coherence at very low frequencies introduced by drift and DC coupling.

**Volume conduction / reference note.**
SSP projectors applied during epoch import project out components identified as cardiac or
blink artifacts. However, SSP operates by removing spatial patterns from the data, which alters
the spatial mixing matrix of the signal. This changes the volume conduction structure of the
data in a way that is not trivially characterized. Researchers computing sensor-level coherence
or PLV after SSP should note that the effective source mixing has been modified.

For scalp EEG: the common reference problem means that any channel used as a reference
appears in all channels with opposite polarity, creating spurious coherence between electrode
pairs. This is present regardless of SSP application. Imaginary coherence or wPLI should be
preferred over raw coherence or PLV for sensor-level EEG connectivity to mitigate zero-lag
coupling from volume conduction and common reference.

**Epilepsy network application.**
In SEEG-based epilepsy connectivity studies, epoch import parameters are defined around
interictal epileptiform discharges (IEDs) or seizure onset markers. The epoch length in these
paradigms is typically set to capture the full ictal discharge evolution: 1-30 seconds
depending on seizure duration and the connectivity metric planned. Studies using the
Epileptogenicity Index (EI; Bartolomei et al.) require epochs spanning at least several seconds
before and after seizure onset to estimate the time course of ictal recruitment
[CITATION NEEDED: Bartolomei et al., EI original paper].

The DC offset baseline range [-100, -1.7] ms used in this tutorial is appropriate for an
auditory evoked potential study. For IED-triggered epochs, the interictal-to-ictal transition
may itself alter the "baseline" mean; researchers should verify that the chosen baseline period
is genuinely pre-ictal and not contaminated by sub-threshold ictal activity.

**Graph theory integration.**
Not directly applicable at this step. However, the number of good trials imported here
determines the statistical power available for constructing connectivity matrices and
subsequently applying graph measures. Sparse trial counts yield noisy connectivity matrices,
which in turn yield unreliable graph metrics (degree, betweenness centrality, clustering
coefficient). A minimum trial count for stable graph metric estimation has not been established
universally but is generally treated as a sample-size consideration analogous to statistical
testing power [CONTENT GAP: no consensus minimum N for graph metric stability from epoched EEG].

---

### Step 2: Review Individual Trials

**Connectivity perspective.**
Trial-by-trial artifact rejection is not merely cosmetic quality control. Connectivity measures
computed from averaged or pooled trials inherit any artifacts present in unrejected trials. A
single trial containing a muscle artifact (broadband high-frequency energy) elevates power
spectral estimates in both channels involved, inflating coherence or PLV across all frequencies.
A single trial containing a movement artifact may produce apparent long-range synchrony between
distant electrodes that is entirely artifactual.

For phase-based connectivity measures (PLV, PLI, wPLI): a single large-amplitude artifact trial
can dominate the phase distribution when N_trials is small, producing a spurious phase-lock
that does not cancel across trials. The resistance of wPLI to this problem is better than PLV
(because wPLI weights by imaginary part magnitude and is less sensitive to noise-floor effects)
but is not immune when N is small.

For amplitude-based measures (AEC, Pearson correlation of envelopes): outlier trials with
anomalously high amplitude strongly influence correlation estimates. Envelope correlation is
not robust to amplitude outliers without explicit z-score normalization or trimming.

For information-theoretic measures (mutual information, transfer entropy): artifact trials
alter the joint probability distribution from which entropy is estimated, biasing TE toward
apparent information transfer in the direction of the artifact's propagation.

Recommendation: manual trial rejection should be completed before any connectivity estimation.
Automatic outlier rejection based on epoch-level amplitude variance (max absolute value or
z-score across channels) is a complementary — not substitute — step.

**Volume conduction / reference note.**
Butterfly view inspection reveals amplitude outliers across all channels simultaneously. A key
connectivity-specific concern during manual review: correlated large-amplitude deflections
across spatially distant channels are a red flag for volume conduction artifacts (e.g.,
movement artifact picked up simultaneously at many electrodes). These trials inflate apparent
synchrony and must be rejected regardless of whether any single channel exceeds a threshold.

**Epilepsy network application.**
In epilepsy research, manual trial review of SEEG epochs sometimes reveals subclinical
seizures or IED runs embedded within a nominally "interictal" baseline epoch. These epochs,
if included, bias connectivity estimates toward ictal-like synchrony in the baseline condition
and create false positives in comparisons between resting and ictal connectivity. Research
suggests this is a significant but underreported confound in published SEEG connectivity
studies [EXPERT NOTE: based on general methodological consensus, specific citation not
immediately available].

---

### Step 3: Raster Plot for Trial Overview

**Connectivity perspective.**
The raster plot (trials x time, colored by amplitude at one sensor) has a direct connectivity
analysis interpretation: it visualizes the trial-to-trial stationarity of the signal at that
sensor. Connectivity estimation methods that operate across the trial dimension — particularly
phase locking value (PLV = |mean_across_trials(e^{i*phi(t)})| ) — assume that the phase
relationship between channels is consistent (stationary) across trials. The raster plot is a
rapid diagnostic for whether this stationarity assumption holds.

If the raster plot shows that response amplitude varies systematically across trials (e.g.,
habituation, learning, fatigue), the connectivity estimates derived from later trials will
differ from early trials. Aggregating all trials into a single connectivity estimate in this
case conflates genuinely different network states. Researchers studying dynamic connectivity
should consider splitting trials into early and late blocks and testing for non-stationarity.

For inter-trial coherence (ITC) — the phase analog of the raster plot — the raster
visualization at multiple sensors simultaneously is the conceptual foundation of this measure.
ITC = PLV computed across trials at each time-frequency point; it quantifies phase consistency
relative to the event marker rather than between sensors.

**Epilepsy network application.**
In spike-triggered epoch studies, a raster plot of IED-locked epochs at a putative SOZ contact
can reveal whether each IED produces a consistent early high-amplitude response (consistent
with a primary driver) versus variable or late responses (consistent with a propagation zone).
This is a qualitative precursor to quantitative connectivity measures such as PDC or directed
coherence. Research suggests but does not conclusively establish that SOZ contacts show more
consistent early IED-locked responses than propagation zone contacts [EXPERT NOTE: this is an
active area of investigation; specific studies not cited here].

---

### Step 4: Epoch Length Considerations

**Connectivity perspective.**
This is the most connectivity-critical step in the tutorial. The trade-offs described in the
tutorial source (filter edge effects, wavelet cone of influence, ISI constraints, baseline
duration) must be understood in full quantitative detail before designing a connectivity study.

**Frequency resolution and epoch length.**

For Fourier-based connectivity (coherence, PLV via FFT, PDC, DTF):
  delta_f = 1 / T_epoch

The minimum usable frequency for a given epoch length is approximately 2-3 times the
frequency resolution bin, because spectral estimates at the lowest frequencies are dominated
by edge effects and have the highest variance. For the 600 ms epoch in this tutorial:
  delta_f ~ 1.67 Hz
  Minimum reliable frequency ~ 3-5 Hz (theta band and above only)

This epoch length is therefore inappropriate for delta-band (1-4 Hz) connectivity analyses.

Recommendations by frequency band:
  - Gamma (30-80 Hz): 200-500 ms epochs may be sufficient
  - Beta (13-30 Hz): 500 ms - 1 s
  - Alpha (8-13 Hz): 1-2 s
  - Theta (4-8 Hz): 2-4 s
  - Delta (1-4 Hz): 4-10 s (difficult to reconcile with typical ISI in evoked paradigms)

**Morlet wavelet edge effects and connectivity.**

For wavelet-based phase connectivity (PLV, PLI computed from instantaneous phase via Hilbert
after narrowband filtering, or from complex Morlet wavelet coefficients):
  Unreliable region = T = 1/f seconds from each edge of the epoch

At f = 5 Hz (theta): discard first and last 200 ms
At f = 2 Hz (delta): discard first and last 500 ms

For a 600 ms epoch, the usable window at 5 Hz is only 200 ms (600 - 2*200). Phase estimates
within the cone of influence are unreliable and must not be included in connectivity
computations. Brainstorm's time-frequency toolbox applies this masking by default when using
Morlet wavelets, but connectivity scripts operating on raw wavelet output must implement this
explicitly.

**Hilbert transform edge effects.**

The Hilbert transform is commonly used to extract instantaneous phase for PLV, PLI, AEC, and
PAC computation. It is applied after narrowband filtering. The filter itself introduces edge
transients whose duration depends on filter order and the transition bandwidth. A typical
bandpass filter for theta (4-8 Hz) using a finite impulse response (FIR) filter of order
proportional to 3*fs/low_cutoff introduces transients of approximately 3/4 = 750 ms at 4 Hz.
This exceeds the total epoch length of 600 ms, making direct Hilbert-based connectivity
impossible for theta and lower bands without extending the epoch to include a throwaway buffer
on each side.

Recommended approach: import epochs with an extended time window (e.g., [-700, +1200] ms),
apply bandpass filtering and Hilbert transform, then crop to the analysis window of interest
(e.g., [-100, +500] ms) after discarding the filter transient regions. Brainstorm supports
this workflow via the continuous processing pipeline before epoching, or via extended epoch
import followed by time-window selection in subsequent steps.

**Trial count and connectivity reliability.**

The number of good trials determines the reliability of connectivity estimates:

For PLV: PLV has an inherent positive bias for small N. The expected value of PLV under the
null (no coupling) is approximately 1/sqrt(N_trials). For N=20 trials, spurious PLV ~ 0.22.
For N=100, spurious PLV ~ 0.10. Statistical thresholding via permutation or z-score
normalization is essential.

For coherence: coherence variance decreases with the number of epochs used in spectral
averaging. For a fixed total data length, more short epochs (higher N) reduce variance but
also reduce frequency resolution. This is the fundamental bandwidth-variance trade-off in
spectral estimation (Welch's method).

For Granger causality / PDC: the MVAR model order selection (via AIC or BIC) and the
reliability of coefficient estimation both depend on the total number of time samples. With
N_trials epochs of length T at sampling rate fs, the effective sample count per MVAR estimate
is N_trials * T * fs (if epochs are concatenated for model fitting) or T * fs per trial (if
model is fit within each trial separately). The former is recommended for short epochs.

**Volume conduction / reference note.**
Baseline correction (DC offset removal) over the pre-stimulus window, as implemented in this
tutorial, removes the signal mean. For connectivity measures that depend on the full power
spectrum (coherence), this removes the DC component but does not address slow drifts. If the
baseline period contains slow oscillations (e.g., respiratory coupling ~0.3 Hz), these will
enter the spectral connectivity estimate. Consider high-pass filtering (>1 Hz) in addition to
DC offset removal for connectivity pipelines.

**Epilepsy network application.**
Research suggests that the optimal epoch length for SEEG connectivity in epilepsy depends
strongly on the target analysis:

- For ictal connectivity (seizure propagation networks): epochs of 5-30 seconds capturing the
  ictal period are required; connectivity is often computed in non-overlapping sliding windows
  to capture the time evolution of network synchrony.
- For interictal connectivity (background network): long resting-state epochs (60-300 seconds)
  are preferable for reliable low-frequency connectivity; these are typically segmented into
  overlapping windows and averaged.
- For IED-triggered connectivity: epochs of 1-5 seconds around each IED are common. Epoch
  length must accommodate the complete IED waveform (typically 200-500 ms) plus sufficient
  pre-IED baseline.

The 600 ms epoch in this tutorial is appropriate for auditory evoked response analysis but
would be inadequate for most epilepsy connectivity applications except high-frequency (>13 Hz)
connectivity analyses.

---

### Step 5: File Structure on Hard Drive

**Connectivity perspective.**
The F matrix [Nchannels x Ntime] stored in each data_*.mat file is the direct input to all
pairwise connectivity computations. Understanding this structure is essential for scripting
connectivity pipelines in Brainstorm or MATLAB.

For pairwise connectivity: for each pair of channels (i, j), extract rows i and j of F,
apply preprocessing (filtering, Hilbert), and compute the desired measure. For N channels,
there are N*(N-1)/2 unique pairs, producing a symmetric connectivity matrix C [N x N].

This connectivity matrix C is the adjacency matrix of the brain functional network graph:
  - Nodes: channels (sensors) or parcellated brain regions (after source estimation)
  - Edges: connectivity values C(i,j)
  - Weights: the connectivity measure value (e.g., coherence, PLV, wPLI)
  - Graph type: undirected for symmetric measures (coherence, PLV, AEC); directed for
    asymmetric measures (Granger causality, PDC, DTF)

Graph theory metrics (degree, clustering coefficient, path length, betweenness centrality)
are then applied to this adjacency matrix. Before computing graph metrics, thresholding or
proportional thresholding (retaining only the top K% of edges) is required to convert the
weighted matrix to a sparse or binary representation appropriate for standard graph algorithms.

The Leff field is connectivity-relevant for multi-session or multi-subject analyses. When
computing grand-average connectivity across sessions, Leff can be used for weighted averaging
of connectivity matrices, giving more weight to sessions with more trials (higher Leff).

**Epilepsy network application.**
For SEEG connectivity studies, F contains electrode contact time series. The spatial structure
of contacts (channels correspond to individual electrode contacts at known anatomical locations)
directly defines the nodes of the epileptic network graph. Contacts identified as putative SOZ
by the Epileptogenicity Index or clinical EEG reading are labeled as a subgraph of interest;
their centrality in the directed connectivity graph (high out-degree or high betweenness
centrality in Granger/PDC networks) is the subject of active investigation as a connectivity-
based SOZ marker. Research in this area is ongoing and results vary across centers and patient
cohorts [EXPERT NOTE: hub hypothesis for SOZ is an active research hypothesis, not established
clinical practice].

---

## Key Connectivity Concepts Introduced

| Concept | Formula | Assumptions | Limitations | Epilepsy Use |
|---|---|---|---|---|
| Frequency resolution | delta_f = 1/T_epoch | Stationarity within epoch | Shorter epochs = coarser spectral bins; 600 ms insufficient for delta/theta | Longer epochs needed for ictal slow-wave connectivity |
| Morlet wavelet edge effect | Unreliable region = 1/f seconds from each edge | Wavelet center frequency well-separated from edges | Must discard cone of influence; limits usable time per epoch | Critical for theta-band IED connectivity |
| PLV positive bias | E[PLV|null] ~ 1/sqrt(N) | Phase uniform distribution under null | Inflated PLV for small N; permutation testing required | SOZ may show genuinely high PLV but must exceed bias threshold |
| DC offset / mean removal | channel_corrected[t] = channel[t] - mean(channel[t_baseline]) | Baseline is stationary and pre-event | Does not remove slow drifts; baseline contamination in IED studies | Pre-IED baseline must be confirmed artifact-free |
| MVAR model fit across concatenated epochs | Concatenate N_trials epochs for reliable coefficient estimation | Stationarity across trials; epochs are homogeneous | Non-stationarity across trials violates assumption | Ictal vs. interictal epochs must not be concatenated for single MVAR |
| Connectivity matrix as graph | C[N x N] adjacency matrix; nodes = channels; edges = C(i,j) | Connectivity measure chosen is appropriate for graph interpretation | Thresholding method affects graph metrics; no consensus threshold | SOZ node centrality in directed graph is investigational SOZ marker |

---

## Multimodal Connectivity Integration Notes

Epoching is the entry point for functional connectivity computation. Its relationship to
structural connectivity integration is indirect but important:

1. Source-space epoching and parcellation. After source estimation (Tutorial 22) and scout
   definition (Tutorial 23), epoch-level source time series can be extracted per brain region
   (parcel). Functional connectivity between parcels, computed from epoched source activity,
   is directly comparable to structural connectivity (tractography-derived fiber density or
   FA-weighted connection strength between the same parcels). This parcel-level integration
   requires that epochs be long enough for reliable source estimation and connectivity
   estimation simultaneously.

2. Epoch quality and structural validity. Rejected trials (bad segments, Ctrl+B rejection)
   reduce the N available for functional connectivity estimation. In multimodal studies where
   structural connectivity provides a prior on which functional connections are expected (e.g.,
   only structurally connected region pairs are expected to show strong functional connectivity),
   sparse trial counts may produce noise-level functional connectivity estimates that incorrectly
   imply absent structure-function coupling.

3. Epoch length and rs-fMRI comparability. Resting-state fMRI functional connectivity (often
   AEC-based in MEG) requires long continuous recordings rather than short event-related epochs.
   The epoching paradigm in this tutorial (event-related, 600 ms) is not directly compatible
   with resting-state connectivity frameworks. Researchers planning to compare EEG/MEG
   connectivity with fMRI-derived networks should use resting-state recording segments (minutes
   long) rather than event-related epochs.

4. Trial averaging and connectivity. A conceptually important distinction: averaging the F
   matrix across trials (Tutorial 16) produces the event-related potential (ERP). Computing
   PLV across trials at each time point produces inter-trial coherence (ITC). These are
   complementary measures: ERP captures the phase-locked evoked response; ITC quantifies
   phase consistency. Neither is the same as inter-channel connectivity (which measures
   synchrony between two different channels). Confusing ERP averaging with connectivity
   averaging is a common error in novice analyses. The correct connectivity workflow retains
   individual trials and computes pairwise phase or amplitude relationships per trial, then
   aggregates those relationships across trials.

---

## Content Gaps Inherited from Source and Connectivity-Specific

- [CONTENT GAP: No guidance on minimum number of good trials for reliable connectivity
  estimation at different frequency bands and with different connectivity measures.]
- [CONTENT GAP: No description of how SEEG or LFP epoching differs from scalp EEG epoching
  for connectivity purposes — notably that SEEG contacts do not share a scalp reference and
  volume conduction is dramatically reduced, making PLV and coherence less susceptible to
  zero-lag artifact.]
- [CONTENT GAP: No guidance on buffer epoch strategies — importing with extended time windows
  specifically to accommodate filter and wavelet edge effects before cropping to analysis window.]
- [CONTENT GAP: No treatment of non-overlapping vs. overlapping epoch strategies for
  connectivity estimation in longer resting-state or ictal recordings.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics discussed here are research tools for investigating brain network
properties. They do not diagnose epilepsy, localize seizure onset zones, or predict surgical
outcomes. All clinical interpretations require integration with full clinical evaluation by
qualified epilepsy teams.
