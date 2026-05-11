---
agent: mri-dti-expert
source_tutorial: epoching
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 15 — Import Epochs

## Structural Neuroimaging Context

Tutorial 15 introduces epoch extraction from continuous recordings. At first glance this appears
to be a purely electrophysiological operation, yet the choices made here — epoch length, baseline
duration, number of retained trials — have direct consequences for three structural neuroimaging
workflows: (1) source-level time-frequency analysis using Morlet wavelets applied to data
projected onto the cortical surface, (2) noise covariance matrix estimation that underlies the
BEM-based forward model inversion, and (3) synchronized EEG-fMRI acquisition where
epoch boundaries must align to fMRI volume repetition times. Each of these downstream uses
imposes its own constraints on epoch design that the tutorial text does not fully develop.

---

## Step-by-Step Expert Notes

### Step 1: Import Epochs into Database

**Neuroimaging perspective:**
When epochs are imported into Brainstorm they inherit the channel geometry defined by the BEM
head model constructed in Tutorial 20. The SSP projectors applied at this stage remove
topographic components from the sensor data. Because SSP operates by projecting out directions
in sensor space, it implicitly modifies the lead field geometry seen by any subsequent minimum-norm
or beamformer source estimator. Applying SSP during import (rather than later) is therefore the
correct order of operations: the epoch data that will be used to compute the noise covariance
matrix and to run source estimation should both have the same projectors applied, otherwise the
forward model and the data live in inconsistent subspaces.

**Common mistakes:**
Failing to apply SSP projectors at import and then applying them only at source estimation stage.
This creates an inconsistency: the noise covariance matrix is estimated from un-projected data
while source estimation uses projected data, inflating the apparent signal-to-noise ratio
artifactually.

**CT/MRI-specific considerations:**
Not directly applicable at this step. However, if the recording is from a SEEG patient,
individual electrode contacts flagged bad via ChannelFlag (-1) should reflect the coregistered
CT-MRI labeling decisions: contacts lying within sulcal CSF, hemorrhagic tracks, or white matter
(as determined from CT-MRI coregistration) should be marked bad here if they were not caught
by automatic detection.

**Epilepsy structural imaging connection:**
For interictal spike-triggered epochs in SEEG recordings, the contact quality decisions made at
this stage determine which contacts contribute to source imaging. Contacts whose CT-confirmed
position places them in gray matter (the presumed generator tissue) should be protected from
erroneous bad-flagging based solely on amplitude thresholds, since SEEG signals in cortex can
have much larger amplitudes than scalp EEG.

---

### Step 2: Review Individual Trials

**Neuroimaging perspective:**
Trial-by-trial visual inspection in butterfly view provides information that automated rejection
cannot: it allows identification of stimulus-correlated MRI gradient artifacts in simultaneous
EEG-fMRI data, cardiac pulse artifacts that escaped SSP in deep electrode contacts, and
slow-wave contamination from adjacent interictal discharges. In SEEG recordings, propagating
ictal activity can appear in individual trials as a traveling wave across contacts, visible as
a sequential onset of high-amplitude deflections moving from one contact group to another — a
pattern that is both a rejection candidate (if it contaminates the epoch of interest) and
scientifically meaningful (reflecting the structural connectivity of the propagation network).

**Common mistakes:**
Rejecting trials with large SEEG amplitudes without checking whether those amplitudes reflect
genuine neural events (e.g., sharp wave/ripple at a hypothesized seizure onset zone) versus
artifacts (e.g., wire movement). Structural context from CT-MRI coregistration of the generating
contact is essential for this decision.

**Epilepsy structural imaging connection:**
Trials that show high-amplitude sharp activity at contacts localized (via CT-MRI coregistration)
to the hypothesized seizure onset zone are scientifically distinct from artifact. A quality
assurance workflow for epilepsy SEEG epoching should maintain a log of rejected trials per
contact, cross-referenced against the anatomical label of that contact.

---

### Step 3: Raster Plot for Trial Overview

**Neuroimaging perspective:**
The raster plot (trials x time) is a sensor-level tool, but its logic directly parallels the
source-level analyses that follow. When source estimation is applied to these epochs and the
resulting cortical time series are parcellated by a FreeSurfer atlas (Desikan-Killiany or
Destrieux), raster plots of parcel-level activation become the primary tool for visualizing
trial-by-trial variability of source responses. The same artifact patterns visible at the
sensor raster level (e.g., a block of bad trials in rows 40–60 corresponding to a period of
patient movement) will appear identically in the source-level parcel raster.

**Epilepsy structural imaging connection:**
In interictal discharge studies, raster plots of spike-triggered epochs can reveal whether the
response of a given cortical parcel varies systematically with trial order — an indirect sign
of network plasticity or fatigue effects at the putative irritative zone. This is only
interpretable if the parcellation is derived from the patient's own FreeSurfer reconstruction,
not from a template brain.

[EXPERT NOTE: Using a template brain parcellation for SEEG source-level raster analysis in
epilepsy is a significant source of mislocalization error, because individual sulcal geometry
determines which cortical patch each electrode contact samples. Patient-specific FreeSurfer
recon-all output is strongly preferred.]

---

### Step 4: Epoch Length Considerations

**Neuroimaging perspective:**
This step is where structural neuroimaging constraints intersect most directly with epoching
decisions. Three specific issues deserve detailed treatment.

#### Morlet Wavelet Edge Effects in Source-Level Time-Frequency Analysis

When Brainstorm's time-frequency analysis (Tutorial 24) is applied to source-estimated epoch
data — that is, to the cortical surface time series produced by projecting sensor data through
the inverse operator — the Morlet wavelet edge effect problem becomes more severe than at the
sensor level. This occurs for two reasons.

First, the minimum-norm inverse operator is computed from the noise covariance matrix and the
forward model (lead field). If the epoch is short, the noise covariance estimate is dominated
by edge-corrupted samples (see noise covariance section below), making the inverse operator
itself unreliable at the frequencies where edge effects are worst.

Second, source-level oscillatory analyses in epilepsy research commonly target low-frequency
bands: theta (4–8 Hz), alpha (8–12 Hz), and the slow-wave activity following interictal
discharges (0.5–4 Hz). For a Morlet wavelet at 2 Hz, the cone of influence — the region of
the time-frequency plane contaminated by edge effects — extends T = 1/f = 500 ms from each
end of the epoch. A 600 ms epoch therefore has zero reliable time-frequency content at 2 Hz:
the entire epoch is within the cone of influence.

[EXPERT NOTE: The cone of influence for a Morlet wavelet of center frequency f and number of
cycles n_c is approximately T = n_c / (2 * pi * f) seconds from each end, where n_c is the
wavelet parameter (commonly 7 in Brainstorm's default). At f=2 Hz, n_c=7: T ≈ 7/(2*pi*2) ≈
0.56 seconds. The tutorial value of T=1/f=500 ms is an approximation for n_c near 2*pi ≈ 6.3,
consistent with standard usage. For n_c=7 the edge-affected region is slightly larger.]

[UNCERTAIN: Brainstorm's exact default n_c (number of cycles) for the Morlet wavelet used in
Tutorial 24 is not confirmed in the Tutorial 15 source material. The value must be verified
in the Tutorial 24 documentation before applying the formula above to a specific dataset.]

The practical recommendation for source-level time-frequency analysis in epilepsy studies
requiring low-frequency resolution is to acquire epochs of at least 2 * (1/f_min) + duration_of_interest
seconds, where f_min is the lowest frequency of interest. For 2 Hz analysis of a 500 ms
post-stimulus response, this implies a minimum epoch of 2 * 500 ms + 500 ms = 1500 ms, with
the understanding that only the central 500 ms is analyzed. This requires verifying that the
ISI is sufficient to support a 1500 ms epoch without contamination from adjacent stimuli.

#### Epoch Length Impact on Noise Covariance Matrix Estimation

The noise covariance matrix C_noise [Nchannels x Nchannels] is estimated from either a
pre-stimulus baseline or a dedicated empty-room/resting-state recording. In BEM-based source
estimation, C_noise is inverted (or regularized via the diagonal loading / Tikhonov approach)
to weight the minimum-norm or beamformer solution. The quality of this estimate depends
critically on the number of time samples available.

For a well-conditioned covariance estimate, a commonly cited rule of thumb requires at least
5 * Nchannels independent time samples. For a 275-channel MEG system at 1200 Hz sampling rate,
this means approximately 275 * 5 / 1200 ≈ 1.15 seconds of artifact-free baseline data per
trial, or equivalently many trials with shorter baselines pooled together.

[UNCERTAIN: The "5 * Nchannels" rule for covariance conditioning is a heuristic derived from
random matrix theory considerations and is not universally agreed upon in the source estimation
literature. Some implementations require 10–20 times Nchannels. The appropriate minimum depends
on regularization strategy and sensor count.]

When epochs are short (100 ms baseline as in the tutorial example), each individual epoch
contributes only 100 ms * 1200 Hz = 120 samples to the noise covariance estimate. Across
200 standard trials this yields 24,000 samples — likely sufficient for a 275-channel system
with heavy regularization, but marginal without it. For SEEG recordings with potentially
hundreds of active contacts and shorter recordings, this constraint becomes critical.

[EXPERT NOTE: Brainstorm's noise covariance computation (Tutorial 21) offers diagonal
regularization (shrinkage) precisely because short baselines produce rank-deficient or
ill-conditioned covariance matrices. Understanding that epoch length at the Tutorial 15
stage propagates forward to covariance quality at the Tutorial 21 stage is essential for
designing a coherent analysis pipeline from the start.]

#### fMRI TR Synchronization for Simultaneous EEG-fMRI Epoching

In simultaneous EEG-fMRI recordings — relevant for epilepsy patients undergoing spike-fMRI
studies to localize the hemodynamic correlate of interictal discharges — epoching must account
for the fMRI volume acquisition repetition time (TR).

The fMRI BOLD signal is sampled at TR intervals (typically 1.5–3 seconds for whole-brain
coverage at standard resolution). The hemodynamic response function (HRF) peaks approximately
5–6 seconds after a neural event and returns to baseline over 20–30 seconds. For
spike-triggered fMRI analysis, EEG epochs are typically defined around the spike onset, while
the corresponding fMRI volumes covering the window [spike_onset - 5 s, spike_onset + 30 s]
are identified.

EEG epoch boundaries do not need to align to TR boundaries for EEG-only analysis. However,
when EEG epochs are used to define the fMRI design matrix regressors, the temporal precision
of the spike timestamp (derived from EEG epoching) determines the accuracy of the HRF
convolution. An error of 100 ms in spike onset marking (within the EEG epoch) translates
to effectively zero error in the fMRI GLM (given the sluggish HRF), but systematic biases
(e.g., consistently marking the peak rather than the onset of the spike) can shift the
estimated hemodynamic peak by seconds.

[UNCERTAIN: The specific method used by Brainstorm to integrate EEG event timestamps with
fMRI volume timing for spike-fMRI analyses is not described in Tutorial 15. This workflow
may involve external tools (SPM, FSL) or a separate Brainstorm EEG-fMRI plugin. Verification
against current Brainstorm documentation is required before applying this workflow.]

[EXPERT NOTE: MRI gradient artifacts from EPI acquisition (occurring at TR intervals) appear
as large-amplitude, stereotyped voltage deflections in simultaneously recorded EEG. These
must be subtracted before EEG epoching using average artifact subtraction (AAS) referenced
to TR onset markers — a prerequisite step not described in this tutorial series but critical
for any simultaneous EEG-fMRI application in epilepsy.]

**Common mistakes:**
Using the tutorial's 600 ms epoch for any analysis requiring low-frequency TF decomposition.
Not extending the epoch with buffer periods when source-level Morlet wavelet analysis is planned.
Estimating noise covariance from a single very short pre-stimulus baseline without regularization.
Marking spike onset at the peak rather than the onset when building fMRI regressors.

**Epilepsy structural imaging connection:**
In MRI-negative epilepsy, spike-fMRI is one of the few tools that can reveal hemodynamic
changes overlying a structurally invisible FCD (focal cortical dysplasia). The precision
of EEG epoch timing directly determines the spatial accuracy of the resulting BOLD activation
map. Errors at the epoching stage propagate into the fMRI source localization, potentially
misleading electrode implantation planning.

---

### Step 5: File Structure on Hard Drive

**Neuroimaging perspective:**
The data_*.mat F matrix [Nchannels x Ntime] is the electrophysiological counterpart to
the structural MRI data volume: both are dense spatiotemporal arrays, and the operations
applied to them (parcellation at the surface level for MRI, source estimation for EEG/MEG)
reduce them to lower-dimensional representations. The ChannelFlag array in Brainstorm epoch
files has a direct analogue in FreeSurfer surface vertex masking, where vertices in medial
wall or non-cortical regions are excluded from analysis.

The Leff field (effective number of averages) is particularly important when combining
structural and functional data across sessions. If a patient has two SEEG recording sessions
with different numbers of retained trials, the Leff-weighted average ensures that the
session with more retained trials contributes proportionally more to any grand average.
This is analogous to the voxel-wise weighting used in VBM (voxel-based morphometry)
meta-analyses where study-level sample sizes weight the pooled effect estimate.

**Common mistakes:**
When scripting custom analyses that loop over epoch files, reading ChannelFlag from
individual data_*.mat files without checking brainstormstudy.mat for the bad trial list.
A trial whose data_*.mat ChannelFlag is all-ones can still be marked bad at the folder
level, and including it in a covariance or average computation inflates noise.

**Epilepsy structural imaging connection:**
In SEEG studies, the brainstormstudy.mat bad trial list should ideally be cross-referenced
against CT-MRI anatomical labels. If trials are rejected disproportionately for contacts
located in the seizure onset zone (because those contacts have high-amplitude ictal activity),
the surviving "good" trial set may be biased toward inter-ictal quiet periods, potentially
underestimating the true connectivity of the epileptogenic network.

---

## Key Structural Imaging Concepts Introduced

**Morlet wavelet cone of influence** — The time-frequency region contaminated by edge effects
for a wavelet of center frequency f. Extends approximately T = n_c / (2*pi*f) seconds from
each signal boundary, where n_c is the number of wavelet cycles. Any time-frequency estimate
within this region is unreliable and should be excluded from analysis. Critical for source-level
TF analysis of low-frequency epileptiform activity.

**Noise covariance matrix conditioning** — The noise covariance C_noise [Nchannels x Nchannels]
must be full-rank (or appropriately regularized) for reliable BEM-based inverse solution. Epoch
length determines how many baseline samples contribute to this estimate. Ill-conditioned
covariance from too-short baselines leads to spatially unstable source maps. Tikhonov/diagonal
regularization is the standard mitigation strategy.

**fMRI hemodynamic response function (HRF)** — A canonical impulse response function peaking
at ~5–6 seconds post-event, used to convolve EEG event timestamps into fMRI design matrix
regressors. The temporal precision of EEG epoch event marking determines HRF convolution
accuracy. Relevant for spike-fMRI studies in MRI-negative epilepsy.

**MRI gradient artifact (simultaneous EEG-fMRI)** — Large-amplitude, TR-periodic artifacts
superimposed on EEG during simultaneous fMRI acquisition. Must be removed by average artifact
subtraction (AAS) before EEG epoching. Not addressed in this tutorial but prerequisite for
any simultaneous EEG-fMRI pipeline.

**SSP projector subspace consistency** — SSP projectors remove directions from sensor space.
For the noise covariance and source estimation to be mathematically consistent, the same
projectors must be applied to both the baseline data (used for covariance) and the epoch
data (used for source estimation). Applying projectors at import (as recommended in Tutorial 15)
achieves this consistency automatically.

**Patient-specific FreeSurfer parcellation** — The use of the individual patient's own cortical
surface reconstruction (from recon-all) for source-level parcellation of SEEG or EEG source
estimates. Template brain parcellations introduce mislocalization errors proportional to the
degree of sulcal geometry divergence from the template. Essential in epilepsy source imaging.

---

## MRI Pitfalls for Epilepsy Datasets

**Short epochs and low-frequency epileptiform activity.** The tutorial's 600 ms epoch is
explicitly noted as insufficient for low-frequency time-frequency analysis. In epilepsy research,
slow waves (0.5–4 Hz), theta oscillations (4–8 Hz), and ripples superimposed on slow activity
are all scientifically relevant. Using 600 ms epochs for theta analysis at 4 Hz leaves a
reliable analysis window of only 600 - 2*(1000/4) ms = 600 - 500 ms = 100 ms — far too narrow
for meaningful time-frequency characterization. Epoch length must be planned before acquisition
if possible, not retrofitted.

**Noise covariance rank deficiency in SEEG.** SEEG recordings may have 100–200 active contacts.
A 100 ms pre-stimulus baseline at 1000 Hz sampling provides only 100 samples per trial. Even
with 100 trials, the pooled covariance has 10,000 samples for a 100-channel system —
approximately at the marginal threshold. Aggressive diagonal regularization or a separate
resting-state segment (several minutes) should be used as the noise covariance source in
high-channel-count SEEG.

**Spike-fMRI timing precision.** In MRI-negative epilepsy spike-fMRI, the EEG epoch marking
precision (Tutorial 7 event markers + Tutorial 15 import) directly determines BOLD localization
accuracy. Systematic marking bias (peak vs. onset of the interictal discharge) shifts the
hemodynamic map by several seconds, potentially misassigning activation to an adjacent
gyrus with different structural connectivity. This is a covert source of error in the
epilepsy surgical planning pipeline.

[UNCERTAIN: Whether Brainstorm provides built-in tools for spike-fMRI analysis or whether this
requires external SPM/FSL integration is not determinable from the Tutorial 15 source material
alone. Users planning spike-fMRI workflows should verify the current state of Brainstorm's
fMRI integration capabilities against the latest documentation.]

**Propagation artifact in SEEG trial rejection.** Rejecting epochs with large-amplitude activity
in SEEG — if done indiscriminately — preferentially removes trials containing ictal or
peri-ictal activity at the seizure onset zone. The surviving "clean" trial set may represent
a biologically unrepresentative subset of the recording. Any connectivity analysis built from
this biased set will underestimate the degree of pathological coupling at the epileptogenic
network core.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
CT and MRI-based localization for surgical planning must be performed by qualified clinicians.
