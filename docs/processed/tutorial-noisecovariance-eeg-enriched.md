---
agent: eeg-seeg-expert
source_tutorial: noisecovariance
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 21 — Noise and Data Covariance Matrices

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Signal Processing Context

The noise covariance matrix is the statistical backbone of every linear inverse solution for EEG
and MEG source estimation. Without it, the inverse problem collapses into assuming that every
channel is equally noisy — an assumption that is almost never true in practice. A 64-channel
scalp EEG array will have electrodes with poor scalp contact, bridged electrodes, or channels
near strong artifact sources (temporal muscle, ocular) that are far noisier than central
electrodes. A SEEG depth array will include contacts seated in sulcal fluid, in white matter,
or adjacent to a blood vessel — each with a distinct noise floor. The noise covariance matrix
captures all of these channel-specific and cross-channel noise relationships, and its inversion
is what allows the minimum-norm estimate (MNE), LORETA, sLORETA, and the LCMV beamformer to
give an appropriately weighted solution rather than simply amplifying the noisiest channels.

This tutorial addresses the single most commonly underestimated preprocessing step in EEG/MEG
source localization: estimating a clean, stable, full-rank noise covariance from data that is
free of epileptiform activity. Getting this wrong does not cause a pipeline error — it silently
degrades every source map that follows.

---

## Step-by-Step Expert Notes

### Step 1: Compute Noise Covariance from Recordings

**What is actually happening (signal perspective):**
The sample covariance estimator NoiseCov = F * F' / Nsamples computes the outer product of the
data matrix F ([Nchannels x Nsamples]) and divides by sample count. The result is a symmetric
positive semi-definite matrix whose diagonal entries are the per-channel noise variances and
whose off-diagonal entries describe correlated noise between channel pairs. The matrix is then
used to whiten the data: multiplying the data by the inverse square root of NoiseCov decorrelates
the noise and equalizes channel variances, placing all sensors on a common noise scale before the
inverse problem is solved.

[EXPERT NOTE: The phrase "baseline or empty-room recording" covers two conceptually different
situations. For MEG, an empty-room recording (no subject present) captures the environmental
noise of the shielded room and sensor electronics — this is the gold standard. For scalp EEG
and SEEG, there is no analogue to an empty-room recording because the biological tissue
generating the noise is inseparable from the subject. For EEG/SEEG, the noise estimate always
comes from a pre-stimulus or resting-state baseline, which means biological noise (eye movements,
muscle, cardiac, respiratory) and true sensor noise are both included in the covariance — this
is actually desirable for EEG, because the inverse solver needs to account for these biological
noise sources.]

**Common mistakes:**

- Selecting a baseline window that contains interictal epileptiform discharges (IEDs). Even a
  single spike in a 2-second baseline window can inflate the variance of multiple channels by
  an order of magnitude, producing a noise covariance that overestimates noise in channels
  closest to the discharge. The MNE solution will then suppress those channels, shifting the
  reconstructed source away from the true epileptogenic zone. Always inspect the baseline
  window visually before computing the covariance.

- Using too few samples. The theoretical minimum of N*(N+1)/2 samples (where N = number of
  channels) is the absolute floor at which the full-rank sample covariance can be estimated
  without mathematical singularity. In practice this minimum is far too low for a stable
  estimate. For a 64-channel EEG array the minimum is 2080 samples — only 2.08 seconds at
  1000 Hz. A baseline of 10-30 seconds is strongly recommended. For a 256-channel array the
  minimum climbs to 32,896 samples (32.9 seconds at 1000 Hz); the practical recommendation
  is 60-120 seconds of clean data.

- Using data collected on a different day than the active task. Electrode impedances change,
  amplifier gains may differ, and the subject's skin condition changes — all of these alter
  the noise structure. The noise covariance is non-stationary and should ideally be estimated
  immediately before or after the task recording.

**SEEG-specific notes:**
SEEG arrays present a unique noise estimation challenge. A typical SEEG implant uses 5-18
multi-contact depth electrodes, with 8-18 contacts per electrode, yielding 50-250 channels.
The contacts are physically distributed throughout the brain from cortex to deep structures.
Contacts seated in white matter or sulcal CSF will have a different noise floor than contacts
in gray matter, and contacts adjacent to the middle cerebral artery will show rhythmic cardiac
pulsation artifact that inflates noise variance at approximately 1 Hz and its harmonics.
Dead contacts (flat line) will produce a singular contribution to the covariance and must be
marked as bad before covariance estimation. For SEEG, the noise baseline should be carefully
selected from artifact-free inter-ictal rest with all bad channels excluded.

[EXPERT NOTE: For SEEG, the bipolar derivation (contact A minus adjacent contact B) is the
standard clinical reference scheme because it removes common-mode noise and confines the signal
to the tissue volume between adjacent contacts (~3.5 mm). However, Brainstorm's noise covariance
estimation is applied to whatever reference scheme is active at the time of computation. If you
plan to use bipolar SEEG signals for source estimation, the noise covariance must be estimated
on the bipolar-referenced data, not the monopolar data.]

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY — the following describes research-context signal processing, not
clinical diagnostic practice.]
Epilepsy recordings present the most challenging baseline selection problem in clinical
neurophysiology. Even during apparent "rest," patients with drug-resistant epilepsy may have
frequent interictal spikes, high-frequency oscillations (ripples 80-250 Hz, fast ripples
250-500 Hz), or subclinical seizure activity. Any of these events in the noise baseline will
corrupt the covariance estimate. Recommended strategy for epilepsy datasets:

1. Review the full baseline segment in a time-frequency display before selecting it.
2. Mark any segments containing spikes, HFOs, or ictal activity as bad segments.
3. Compute the noise covariance only from the remaining clean samples, even if this produces
   a shorter window than desired.
4. If clean baseline is insufficient (e.g., near-continuous spiking), consider using a
   separate resting session or applying diagonal regularization to stabilize the estimate.

**Parameter tradeoffs:**

- Block-by-block vs. Global baseline correction: Block-by-block DC removal subtracts the mean
  of each contiguous block separately, which is appropriate when the recording has multiple
  discontinuous segments at different DC levels. Global baseline correction subtracts a single
  mean across the entire noise window and is appropriate for a single continuous recording.
  For SEEG with high electrode drift (common with older recordings), block-by-block is safer.
  Incorrect DC offset removal introduces a large rank-1 bias into the covariance matrix.

- Sampling rate effects: The noise covariance captures noise up to the Nyquist frequency. If
  the data is sampled at 1000 Hz, the covariance reflects noise across 0-500 Hz. If the data
  is heavily bandpass filtered before covariance estimation, the covariance will not capture
  out-of-band noise structure. For HFO analysis pipelines that retain 0-500 Hz bandwidth,
  the noise covariance should be estimated on the full-bandwidth signal.

---

### Step 2: Compute Data Covariance

**What is actually happening (signal perspective):**
The data covariance matrix Cd = F_active * F_active' / Nsamples captures the spatial pattern
of signal variance and channel-to-channel correlations in the active period — the window
containing the brain response of interest. For evoked potentials, this window encompasses
the stimulus-locked activity. For spontaneous data (resting-state, ictal, interictal), it
encompasses the period of interest. The LCMV (Linearly Constrained Minimum Variance) beamformer
uses Cd to construct a spatial filter W for each source location that maximizes the signal-to-
noise ratio from that location while suppressing activity from all other locations.

The LCMV spatial filter formula W = (Cd^-1 * L) / (L' * Cd^-1 * L) inverts the data covariance
and applies it to the lead field L at each putative source location. This means that locations
whose spatial projection onto the sensor array is well predicted by Cd receive a sharpened
filter response, while locations with signal patterns that are orthogonal to the measured data
covariance are suppressed. The quality of the data covariance estimate directly controls the
spatial resolution and accuracy of the beamformer.

**Common mistakes:**

- Using a window that is too short. The 500 ms minimum for evoked responses is a bare floor.
  For a 64-channel array, 500 ms at 1000 Hz provides only 500 samples — well below the N*(N+1)/2
  minimum of 2080 samples needed for a full-rank 64-channel covariance. The 500 ms guideline
  implicitly assumes that multiple epochs are concatenated before covariance estimation, or that
  the data covariance is regularized. When in doubt, use the longest clean window available.

- Including artifactual data in the active window. For the beamformer, artifact-contaminated
  data produces a data covariance dominated by the artifact's spatial pattern rather than the
  brain signal. The beamformer then builds a spatial filter that suppresses the artifact, which
  may simultaneously suppress the brain activity of interest if they share a similar spatial
  topography.

- Confusing the noise and data covariance roles. The noise covariance describes what the sensors
  measure when there is no brain signal of interest. The data covariance describes what the
  sensors measure when there IS brain signal. They play complementary roles: noise covariance
  regularizes the inversion, data covariance drives the spatial filter design.

**SEEG-specific notes:**
[EXPERT NOTE: The LCMV beamformer is less commonly applied to SEEG than to scalp EEG or MEG,
because SEEG depth electrodes already provide direct intracranial recordings with excellent
spatial specificity — source localization from SEEG signals back to the same brain is
conceptually circular. The data covariance concept remains relevant for SEEG in the context
of multivariate signal decomposition (e.g., common spatial pattern filters for seizure
detection) but is not the primary use case. For SEEG epilepsy analysis, the noise covariance
is used primarily to drive MNE-family inverse solutions when the SEEG data is being combined
with scalp EEG in a simultaneous recording setup.]

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY.]
For ictal beamforming — estimating the source of seizure-onset activity from scalp EEG — the
data covariance is computed over the ictal window. This requires the seizure to be long enough
to provide sufficient samples (30 seconds is the recommended minimum for spontaneous data).
Short seizures (less than 10 seconds) will produce an unstable data covariance. The non-
stationarity of seizure activity (it evolves rapidly in amplitude and spatial distribution)
further destabilizes the covariance estimate. Some research groups address this by computing
the data covariance over a sliding window and tracking its evolution, or by selecting a specific
ictal sub-phase (e.g., the first 10 seconds of the most rhythmic ictal activity). [CITATION
NEEDED: published protocols for ictal LCMV beamforming in drug-resistant epilepsy.]

**Parameter tradeoffs:**

- Evoked (500 ms minimum) vs. spontaneous (30 s minimum): The difference reflects the
  signal-to-noise ratio available. Evoked responses are time-locked to stimuli — multiple trials
  can be concatenated to increase the effective sample count. Spontaneous data has no temporal
  locking, so all samples must come from a single continuous window or carefully stitched
  clean segments. For resting-state connectivity analysis in epilepsy, 60-120 seconds of clean
  spontaneous data is preferred over the 30-second minimum.

- Regularization of the data covariance: Just as the noise covariance can be regularized, the
  data covariance used for LCMV beamforming benefits from regularization, especially when the
  number of samples is modest. Tikhonov regularization adds a small multiple of the identity
  matrix to the data covariance before inversion: Cd_reg = Cd + alpha * I. The parameter alpha
  controls the tradeoff between spatial resolution (low alpha) and stability (high alpha).
  Brainstorm applies regularization internally; understanding the tradeoff allows the user to
  make informed choices about regularization level in the source estimation step.

---

### Step 3: Select Noise Covariance Modeling Option

**What is actually happening (signal perspective):**
This step is a configuration decision that determines the noise model structure used by all
subsequent inverse solutions in the subject's database. The four options correspond to four
different assumptions about noise:

1. "Compute from recordings" — uses the empirical sample covariance from a noise segment;
   captures the full channel-specific and cross-channel noise structure.

2. "No noise modeling" — uses an identity matrix I; assumes all channels are equally noisy and
   all noise is uncorrelated across channels. This is mathematically equivalent to assuming
   white, spatially uncorrelated noise of unit variance on every channel.

3. "Import from file" — loads a previously computed covariance matrix; useful for multi-session
   protocols where a single noise recording is reused across sessions.

4. "Import from Matlab" — allows custom noise covariance matrices to be injected from external
   scripts, enabling advanced noise modeling (e.g., diagonal covariance, shrinkage estimators,
   or covariance estimated from a different modality).

**Common mistakes:**

- Accepting "No noise modeling" without realizing the downstream consequences. The identity
  matrix assumption produces MNE source maps that are biased toward channels with the highest
  signal variance (which are often also the noisiest channels), and beamformers that do not
  suppress noisy channels appropriately. For any dataset with heterogeneous channel quality
  (essentially all real EEG and SEEG datasets), "No noise modeling" will degrade source
  localization accuracy.

- Reusing a noise covariance from a different subject or session without verifying stationarity.
  An "Import from file" workflow is valid only when the recording conditions (amplifier, electrode
  impedances, environmental noise) are identical or nearly identical between sessions. Across
  subjects, reuse is never appropriate for scalp EEG (electrode placement differs) and rarely
  appropriate for SEEG (electrode geometry differs by implantation plan).

**SEEG-specific notes:**
For simultaneous scalp EEG + SEEG recordings, the noise covariance must be computed on the
combined channel array. Cross-modal covariance terms (between scalp EEG and SEEG channels) will
typically be small because the signals come from physically separated systems, but they are not
zero — scalp EEG and SEEG amplifiers may share a common ground or reference, introducing
correlated noise. Including these cross-terms in the covariance matrix allows the inverse solver
to account for any cross-modal noise correlation.

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY.]
In practical epilepsy source localization workflows, the "Compute from recordings" option with
careful baseline selection is the standard approach. The "No noise modeling" fallback is
occasionally used when no clean baseline can be identified (e.g., in patients with near-
continuous status epilepticus), but users must acknowledge that source maps produced under
this assumption carry additional localization uncertainty. Any surgical planning decisions
based on such source maps require additional validation from concurrent SEEG recording or
other electrophysiological evidence.

**Parameter tradeoffs:**
The choice of noise model determines the effective regularization structure of the inverse
problem. An empirical noise covariance captures spatially correlated noise (e.g., from a
noisy reference electrode that appears in all channels) and allows the inverse solver to
discount those correlated components. An identity matrix cannot do this. For datasets with
a single noisy reference electrode that has not been re-referenced, the empirical covariance
will reveal a dominant first eigenvector aligned with the reference noise, which the inverse
solver will then suppress — an implicit and often beneficial reference noise correction.

---

## Key Signal Processing Concepts Introduced

**Noise covariance matrix:** A symmetric positive semi-definite [Nchannels x Nchannels] matrix
whose (i,j) entry is the statistical covariance between sensor i and sensor j measured during
a noise period. The diagonal entries are per-channel noise variances; off-diagonal entries
encode correlated noise between channel pairs. It is used to whiten the sensor data before
source estimation, equalizing the effective noise floor across all channels and removing the
influence of spatially correlated noise sources (reference electrode artifact, amplifier
crosstalk, shared environmental interference). A full-rank noise covariance requires at least
N*(N+1)/2 samples where N is the number of channels, though in practice several multiples of
this minimum are needed for a stable estimate. The matrix quality is critically sensitive to
contamination by epileptiform activity in the noise window.

**Data covariance matrix:** A symmetric positive semi-definite [Nchannels x Nchannels] matrix
computed from the active data window (stimulus-locked evoked response or spontaneous brain
activity). Unlike the noise covariance, it encodes the spatial structure of brain-generated
signals. It is the central input to beamformer algorithms (LCMV, DICS), which use it to
construct optimal spatial filters that maximize the signal-to-noise ratio at each source
location. The data covariance must be computed from clean, artifact-free data and from a
window long enough to provide a stable estimate. For resting-state or ictal epilepsy analysis,
minimum 30 seconds of clean data is recommended; for evoked responses, multiple epochs are
typically concatenated.

**Whitening:** A linear data transformation that pre-multiplies the sensor data by the inverse
square root of the noise covariance matrix: F_white = NoiseCov^(-1/2) * F. After whitening,
the transformed data has a noise covariance equal to the identity matrix — all channels are
equally noisy and noise is uncorrelated. This places the inverse problem in a noise-normalized
space where the minimum-norm estimator can apply a uniform regularization without inadvertently
amplifying noisy channels. Whitening is conceptually equivalent to a principal component
analysis (PCA) rotation into the noise eigenvector basis followed by normalization by the noise
eigenvalues.

**Fourth moment matrix:** A higher-order statistical descriptor stored alongside the covariance
matrix in Brainstorm's noisecov_*.mat file. The fourth moment (or kurtosis) characterizes the
departure from Gaussianity in the noise distribution. For MEG, this information can be used by
advanced noise models that assume non-Gaussian sensor noise. For scalp EEG and SEEG, biological
noise sources (cardiac, respiratory, muscle) are highly non-Gaussian, so the fourth moment may
provide additional information for robust noise modeling. [UNCERTAIN: the extent to which
Brainstorm's current inverse solvers actively use the fourth moment matrix versus storing it
for potential future use is not fully documented in the tutorial source.]

**Regularization of the covariance matrix:** When the number of samples is insufficient to
produce a full-rank sample covariance, or when the sample covariance is ill-conditioned
(condition number very large), direct inversion amplifies estimation error. Regularization adds
a structured term to the covariance before inversion to improve numerical stability. Tikhonov
(diagonal loading) regularization: NoiseCov_reg = NoiseCov + alpha * trace(NoiseCov)/N * I,
where alpha is the regularization fraction and the trace-normalized identity term scales the
added noise to be proportional to the mean channel variance. Ledoit-Wolf shrinkage estimation
is an analytically optimal regularization that minimizes the mean squared error between the
sample covariance and the true population covariance under Gaussian assumptions.
[EXPERT NOTE: Brainstorm applies regularization internally during source estimation, not during
noise covariance computation. The noisecov_*.mat file stores the raw sample covariance;
regularization parameters are set in the source estimation step. Users working with very short
baselines or very high channel counts should increase the regularization fraction accordingly.]

**LCMV beamformer:** The Linearly Constrained Minimum Variance beamformer is a spatial filtering
technique that estimates the time series of a target source location by designing a linear
spatial filter W that passes activity from that location with unit gain while minimizing total
output power (which is dominated by noise and interfering sources). The filter weight vector
for a source with lead field L is W = Cd^-1 * L * (L' * Cd^-1 * L)^-1, where Cd is the data
covariance. Unlike the MNE family of inverse solutions, which use only the noise covariance,
LCMV requires both the noise covariance (for regularization) and the data covariance (to adapt
the spatial filter to the actual signal distribution). This makes LCMV particularly powerful
for localizing sustained oscillatory activity (e.g., alpha rhythm, ictal rhythmic activity)
but less appropriate for brief transients (interictal spikes) where the data covariance cannot
be stably estimated from the brief event duration.

---

## Pitfalls Specific to Epilepsy Datasets

- Interictal spike contamination of the noise baseline is the single most consequential error
  in epilepsy source localization pipelines. A single spike complex lasting 150 ms in a 10-
  second baseline window represents 1.5% of the data but can dominate the covariance estimate
  if its amplitude is large relative to background activity. Always review the baseline window
  in a time-frequency display and mark all spiking intervals as bad before computing the
  covariance.

- High-frequency oscillations (HFOs: ripples 80-250 Hz, fast ripples 250-500 Hz) in the
  baseline window will inflate noise variance estimates in the high-frequency bands.
  [RESEARCH AND EDUCATION ONLY — HFO analysis for surgical planning is investigational.]
  If the analysis pipeline includes HFO detection or high-gamma source mapping, ensure the
  noise baseline is collected from brain regions that do not generate pathological HFOs — or
  accept that the noise covariance will include HFO variance and the inverse solver will
  partially suppress HFO sources.

- Non-stationarity of epileptic noise: drug-resistant epilepsy patients may have fluctuating
  interictal discharge rates, state-dependent changes in background activity, and post-ictal
  suppression windows. A noise covariance estimated during one brain state (e.g., drowsy)
  will not accurately represent noise during another state (e.g., alert). Segment the recording
  into stationary epochs using visual inspection or automated stationarity tests before
  selecting the noise baseline.

- Very high channel count SEEG arrays (>150 contacts) will require extremely long clean baseline
  windows for a full-rank covariance estimate. At 150 channels, the minimum sample count is
  150*151/2 = 11,325 samples (11.3 seconds at 1000 Hz). In practice, a 60-second clean baseline
  is recommended. If insufficient clean data is available, regularization becomes essential and
  its level should be explicitly reported in publications.

- Reference scheme mismatch: if the noise covariance is estimated on monopolar SEEG data but
  the source estimation is performed on bipolar-referenced data (or vice versa), the covariance
  matrix will not match the data it is meant to describe. Ensure the reference scheme is
  consistent between noise covariance estimation and source estimation.

- Muscle artifact in temporal and frontotemporal EEG channels inflates broadband (20-200 Hz)
  noise variance in those channels. If the noise covariance is estimated from a rest period
  during which the patient has jaw muscle tension, temporal channels will appear noisier than
  they actually are during the task of interest. This leads the inverse solver to underweight
  temporal channels in the source map, reducing sensitivity to temporal lobe epileptic sources.

- Post-ictal suppression windows (flat or near-flat EEG following a seizure) should not be
  used as noise baselines despite appearing artifact-free. Post-ictal suppression reflects
  abnormal brain state physiology and may have a different noise structure than the inter-ictal
  resting state.

---

## Expert Notes on Brainstorm Implementation

**File format:** Brainstorm stores both the noise covariance (noisecov_*.mat) and the data
covariance (ndatacov_*.mat) as MATLAB .mat files with the same internal structure: the
covariance matrix itself, the fourth moment matrix, the number of samples used, and metadata
linking the file to the subject and recording. The file is linked to the subject node in the
Brainstorm database and is automatically applied to all source estimation operations for that
subject unless overridden.

**Database linkage:** The noise covariance file is linked at the subject level (not the
condition level), which means it is shared across all conditions and recordings for that subject.
If noise conditions differ substantially between recording sessions (different day, different
electrode impedance), users should create separate subjects in the Brainstorm database for each
session rather than sharing a single noise covariance.

**Block-by-block vs. global baseline correction in Brainstorm:** When computing from recordings,
Brainstorm applies DC offset removal before estimating the covariance. The "block by block"
option removes the mean of each continuous data segment independently, which is appropriate
when the noise recording consists of multiple discontinuous segments concatenated into a single
file. The "global" option removes the grand mean across the entire noise window. For standard
pre-stimulus baseline estimation (a single continuous segment), both options produce equivalent
results; for stitched clean segments from epilepsy recordings, block-by-block is safer.

**No noise modeling (identity matrix) fallback:** Brainstorm's "No noise modeling" option
installs an identity matrix as the noise covariance. All subsequent source maps computed with
this setting will be unweighted by channel noise levels. In the sLORETA and dSPM normalizations,
the identity matrix assumption is explicitly built into the derivation — these source imaging
methods are somewhat more robust to noise covariance errors than standard MNE because they
include an additional z-score normalization. However, even for sLORETA/dSPM, a well-estimated
noise covariance will produce better-localized source maps than an identity matrix.

**Regularization in subsequent source estimation steps:** The noise covariance stored in the
.mat file is the raw sample estimate. Regularization is applied in Brainstorm's source
estimation interface (Tutorial 22), where a "Regularize noise covariance" parameter (expressed
as a fraction of the matrix trace, e.g., 0.1 = 10%) is available. Users should not confuse
the absence of regularization in the noise covariance computation step with the absence of
regularization in the overall inverse pipeline.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All claims about HFO analysis are explicitly in the investigational/research context.
