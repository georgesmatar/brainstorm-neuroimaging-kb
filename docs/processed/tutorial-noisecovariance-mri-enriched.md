---
agent: mri-dti-expert
source_tutorial: noisecovariance
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 21 — Noise and Data Covariance Matrices

## Structural Neuroimaging Context

Tutorial 21 occupies a precise position in the source localization pipeline: it sits between
head model computation (Tutorial 20) and source estimation (Tutorial 22). From a structural
neuroimaging perspective, noise covariance estimation is not an abstract statistical formality —
it is the step where the quality of electromagnetic source reconstruction becomes directly
dependent on the geometric and anatomical fidelity of the BEM head model that precedes it.

The noise covariance matrix tells the inverse solver how to weight sensor observations. But
those sensors observe signal that has been shaped — both in amplitude and phase — by the
conductivity geometry encoded in the forward model (lead field matrix L). An inaccurate BEM
model introduces systematic forward model error that cannot be corrected by noise covariance
regularization, no matter how clean the covariance estimate is. This interdependence is the
central structural imaging insight for this tutorial.

For epilepsy MRI specifically, this tutorial matters because every subsequent step in
epileptogenic network mapping — source localization, connectivity, and eventually
atlas-based network parcellation — inherits whatever inaccuracies are introduced here.

---

## Step-by-Step Expert Notes

### Step 1: Compute Noise Covariance from Recordings

**Neuroimaging perspective:**
The noise covariance matrix NoiseCov = F * F' / Nsamples is estimated in sensor space, but
it is consumed in source space through the whitened lead field. In the context of a BEM head
model, the lead field matrix L has dimensions [Nchannels x 3*Ndipoles]. When the noise
covariance is used to whiten the data (pre-multiplying both data and lead field by
NoiseCov^(-1/2)), it effectively rescales the contribution of each sensor according to its
empirically measured noise level. This whitening step is geometrically non-trivial: sensors
positioned over sulci, near the temporal pole, or over regions where skull thickness varies
strongly (e.g., frontal sinuses) may have structurally elevated noise that is entirely
independent of any electrode or amplifier problem. A BEM model that accurately captures
skull geometry (via T1-MRI-derived segmentation of the inner and outer skull surfaces) will
produce a lead field that correctly predicts those geometric sensitivity variations — but the
noise covariance must then accurately reflect the actual sensor noise for the weighting to
be appropriate.

For MEG, the noise covariance serves a different anatomical purpose. MEG sensors are
insensitive to the skull conductivity compartment (which is why one-shell BEM is sufficient
for MEG), but they are highly sensitive to radial vs. tangential source orientation.
Deep sources in sulcal walls (tangential dipoles) produce stronger MEG signals than sources
on gyral crowns (radial dipoles). The noise covariance, when used to whiten the forward
model, partially compensates for this orientation-dependent sensitivity difference —
but only if the covariance accurately represents quiet background noise, not brain signal.

**Common mistakes:**
- Estimating noise covariance from a segment that contains muscle artifact (particularly
  temporal muscle contamination in EEG near the ears) will inflate noise covariance
  elements for temporal channels. This mimics genuine sensor noise but actually suppresses
  temporal lobe source reconstruction, which is catastrophic in temporal lobe epilepsy.
- Using pre-surgical resting EEG recorded in a different session than the task data
  introduces non-stationarity: electrode impedances, patient head position relative to the
  coil/array, and room noise characteristics all differ between sessions.

**CT/MRI-specific considerations:**
The baseline recording used to estimate noise covariance should be as close as possible in
time to the implantation geometry captured by CT-MRI coregistration in SEEG patients.
Post-implantation changes (edema, pneumocephalus visible on post-op CT as hypodense regions)
alter brain geometry modestly but persistently in the first 48-72 hours. If the noise
covariance is estimated from a very early post-implantation recording, BEM geometry derived
from pre-surgical MRI will be slightly mismatched. This is not routinely corrected in
research practice but should be acknowledged as a source of forward model error.
[EXPERT NOTE: Pneumocephalus introduces an air compartment not present in the BEM model;
its conductivity is near zero and its effect on EEG source localization is not universally
characterized — [UNCERTAIN: quantitative impact on source localization accuracy is
dataset-dependent and not well-standardized in the literature]]

**Tractography notes:**
Not directly applicable to this step. However, for studies that combine noise covariance
EEG source localization with DTI-based structural connectivity, the temporal resolution of
noise estimation should match the temporal resolution of the connectivity analysis. DTI
tractography provides static white matter pathway maps; EEG source covariance fluctuates
with brain state. Ensuring the noise baseline is from the same vigilance state as the
active data is important for aligning electrophysiological and structural connectivity
interpretations.

**Epilepsy structural imaging connection:**
In epilepsy recordings, the baseline window is almost never neurologically silent.
Interictal epileptiform discharges (IEDs) — which may be invisible to the reader during
preprocessing — produce large synchronous sensor deflections that directly inflate the
noise covariance matrix for channels over the epileptogenic zone. This inflation causes
the source estimator to underweight precisely those channels that carry the most
diagnostically relevant signal. The structural consequence is a systematic under-
reconstruction of sources in the epileptogenic zone: the region the clinician most needs
to localize will have its source amplitude suppressed.

For MRI-confirmed lesions (visible FCD, hippocampal sclerosis), this bias is detectable
because the expected source location is known from structural imaging. For MRI-negative
epilepsy, where the epileptogenic zone can only be inferred from electroclinical and
tractography-guided hypotheses, this bias is invisible and potentially misleading.

Recommended mitigation: visual inspection (or automated IED detection) of the baseline
window before noise covariance estimation; exclusion of IED-containing epochs from the
noise estimation window.

---

### Step 2: Compute Data Covariance

**Neuroimaging perspective:**
The data covariance matrix C_d is the structural/spatial fingerprint of the brain signal
during the active window. In the LCMV beamformer formula
W = (C_d^-1 * L) / (L' * C_d^-1 * L), the lead field matrix L appears explicitly.
This means the spatial filter W is directly shaped by the BEM-derived forward model.
The geometric accuracy of the BEM head model — which depends on the quality of MRI
segmentation of scalp, skull, and brain surfaces — propagates directly into every
spatial filter computed from the data covariance.

For epilepsy beamformer source analysis, the data covariance captures the spatial pattern
of the interictal or ictal signal. If the active window contains a seizure, C_d will reflect
the propagation network activated during the seizure. This is not noise: it is the signal
of interest. But the BEM must resolve the anatomical regions involved. Sulcal sources
(which represent the majority of cortical EEG-detectable activity, since sulcal walls
present tangentially oriented dipoles to scalp sensors) require a fine tessellation of the
inner skull and cortical surfaces to be modeled accurately.

**Common mistakes:**
- Including muscle artifact or eye movement artifact in the data covariance window will
  distort the spatial filter, creating spurious superficial "sources" near eye muscles or
  temporal muscle that contaminate deep epileptic source reconstruction.
- For resting-state beamformer connectivity analysis, a 30-second window minimum is
  recommended. However, in drug-resistant epilepsy patients with frequent IEDs, a
  "clean" 30-second window may be difficult to obtain. Selecting a window simply to meet
  the duration threshold, while ignoring IED contamination, produces a biased C_d.

**CT/MRI-specific considerations:**
In SEEG patients, the data covariance computed from intracranial electrodes (rather than
scalp EEG) does not require a BEM head model — iEEG bypasses the forward problem entirely
for electrode-to-electrode connectivity. However, when scalp EEG and iEEG are recorded
simultaneously (a setup used in some presurgical monitoring protocols), mixed-modality
covariance estimation is technically challenging because the forward models for iEEG and
scalp EEG are different in nature (iEEG samples local field potentials with no volume
conduction model required; scalp EEG requires full BEM).

**Tractography notes:**
The spatial covariance of brain activity captured by C_d, when projected through the LCMV
beamformer to produce source-space power maps, can be compared against DTI tractography
connectivity. Regions that show high beamformer power during ictal activity and are also
strongly connected via DTI white matter tracts (e.g., the cingulum bundle connecting
mesial temporal structures, the arcuate fasciculus in language network epilepsies, or the
U-fibers connecting adjacent FCD and propagation zones) represent candidate epileptic
networks grounded in both electrophysiology and structural anatomy.
[EXPERT NOTE: The quantitative correspondence between LCMV power maps and DTI tract
density is not governed by a universal formula; it requires patient-specific network
analysis — [CITATION NEEDED: methods papers combining LCMV beamformer with tractography
for epilepsy network delineation]]

**Epilepsy structural imaging connection:**
In temporal lobe epilepsy (TLE), the data covariance during interictal periods captures
the distributed synchrony of hippocampal-to-neocortical projections. FreeSurfer-derived
hippocampal volume asymmetry (detected via bilateral comparison of hippocampal segmentation
volumes in the subfields atlas) can predict which hemisphere will dominate the data
covariance spatial pattern. When FreeSurfer asymmetry analysis identifies contralateral
hippocampal involvement, this is sometimes reflected in bilateral data covariance
structure — an important structural-electrophysiological concordance check.

---

### Step 3: Select Noise Covariance Modeling Option

**Neuroimaging perspective:**
The choice of noise model has direct consequences for how anatomical source constraints
operate. The BEM head model defines a physically realistic forward model, but the inverse
solver's ability to respect anatomical boundaries depends on whether sensor noise is
correctly characterized.

Consider the identity matrix fallback ("No noise modeling"): this assumes all channels
have equal, uncorrelated noise. In a real EEG recording, channels over the frontal midline
(Fz) systematically have different noise characteristics than channels over the temporal
lobes (T7/T8), because temporal channels are closer to the jaw muscles and susceptible to
EMG contamination. By treating all channels equally, the identity matrix allows temporal
muscle artifact to masquerade as a genuine temporal lobe source — precisely the brain
region most relevant in TLE.

For MEG, the identity matrix fallback is even more problematic: MEG channels have
fundamentally different noise characteristics depending on their orientation relative to
the head (tangential vs. radial sensitivity profiles), their physical location relative
to SQUID shielding, and environmental electromagnetic noise that varies across the sensor
array. Ignoring this structure with an identity matrix degrades deep source reconstruction
in particular, since deep sources (e.g., hippocampus, insula) produce smaller signals
that are harder to distinguish from noise without accurate noise characterization.

**Common mistakes:**
- Accepting the identity matrix as "good enough for a quick look" and then forgetting to
  recompute with a proper noise covariance before drawing scientific conclusions. Source
  maps look plausible with an identity matrix, but source localization error increases
  substantially for any channel array with heterogeneous noise.
- Importing a noise covariance from a different subject or session. The noise covariance
  is specific to: (1) the recording device, (2) the electrode impedances on that specific
  day, (3) the patient's specific anatomy affecting sensor-to-scalp coupling, and
  (4) the environmental noise of that specific recording environment. None of these
  properties transfer between subjects or sessions.

**CT/MRI-specific considerations:**
In post-implantation SEEG recordings, electrode contacts implanted through the skull
introduce metallic artifacts visible on both CT (blooming artifact around tungsten contacts)
and potentially on EEG (increased impedance near bone entry points). Channels near
electrode entry points may show elevated impedance-related noise. The noise covariance
computed from a post-implantation baseline will correctly capture this electrode-specific
noise structure — provided the baseline window is used consistently. Importing a noise
covariance from a pre-implantation scalp EEG recording would be entirely inappropriate
because the recording geometry has changed fundamentally.

**Tractography notes:**
Not directly applicable. The noise covariance model selection does not interact with
tractography parameters. However, if the downstream source estimation uses structural
constraints derived from tractography (e.g., tractography-informed source space
parcellation), an inaccurate noise covariance will degrade the ability to distinguish
between sources in anatomically proximal but tractographically distinct regions.

**Epilepsy structural imaging connection:**
For MRI-negative epilepsy specifically, where no structural lesion guides the analysis,
the accuracy of noise covariance modeling becomes even more critical. Without a lesion
to anchor source localization expectations, there is no external structural reference to
detect that a noise covariance error has produced an artifactual "source." Every
methodological safeguard — including accurate noise covariance — becomes more important
precisely because the structural imaging provides no independent check.

---

## Key Structural Imaging Concepts Introduced

**Lead field matrix (L):** A [Nchannels x 3*Ndipoles] matrix computed from the BEM head
model; each column describes the voltage pattern that a unit-moment dipole at a given
cortical location produces at all sensors. The noise covariance and data covariance are
both used in operations that invert or weight this matrix during source estimation.

**BEM surface tessellation accuracy:** The accuracy of the inner skull surface tessellation
(derived from T1-MRI segmentation) determines the spatial resolution of the lead field.
Coarse tessellations (e.g., 642 nodes per surface) produce smoother but less spatially
precise lead fields; fine tessellations (e.g., 2562 nodes) are more accurate but
computationally heavier. Noise covariance regularization cannot compensate for tessellation
inaccuracies.

**Whitening transform:** Pre-multiplication of the data vector and lead field by
NoiseCov^(-1/2), which transforms the sensor space into a "noise-normalized" space where
the residual noise is approximately identity. This is geometrically equivalent to rescaling
the coordinate axes of sensor space so that equal distances correspond to equal
signal-to-noise steps rather than equal physical voltage steps.

**Source space:** The discrete set of dipole locations at which source activity is estimated.
In Brainstorm, the source space is typically the cortical surface (derived from FreeSurfer
recon-all output) or a volumetric grid. The noise covariance affects which source space
locations are reliably reconstructed (locations with low noise will have stable source
estimates; locations covered only by noisy channels will have inflated uncertainty).

**Rank deficiency:** A noise covariance matrix is rank-deficient when the number of
independent samples used for estimation is less than N*(N+1)/2 (where N = number of
channels). A rank-deficient matrix cannot be inverted and requires regularization
(e.g., diagonal loading, Tikhonov regularization). Brainstorm handles this automatically
but the regularization introduces a bias toward distributed (as opposed to focal) source
estimates — which has direct implications for epileptic focus localization.

**FreeSurfer parcellation and source constraints:** When source estimation is performed
constrained to the cortical surface reconstructed by FreeSurfer, the noise covariance
indirectly determines which parcels (Desikan-Killiany or Destrieux atlas regions) receive
reliable source estimates. Parcels covered by high-noise channels will have systematically
attenuated source amplitudes regardless of their true neural activity level.

---

## MRI Pitfalls for Epilepsy Datasets

**Temporal muscle contamination masking temporal lobe sources:**
EEG channels overlying the temporal lobes (T7, T8, TP7, TP8, FT9, FT10) are anatomically
proximate to the temporalis muscle. EMG contamination from jaw clenching, swallowing, or
even postural muscle tone will inflate noise covariance entries for these channels. The
inverse solver will then underweight temporal channels during source estimation, producing
apparent temporal lobe source suppression. In a patient with temporal lobe epilepsy, this
creates a systematic bias against detecting the true epileptogenic zone.
Mitigation: rigorous artifact rejection from baseline window; visual inspection of
temporal channels specifically; consider muscle artifact removal (ICA or SSP) before
baseline covariance estimation.

**IED contamination of baseline window (detailed):**
Interictal epileptiform discharges occurring in the baseline window inflate the covariance
matrix entries for channels overlying the epileptogenic zone. The magnitude of this effect
scales with IED rate (discharges per minute) and IED amplitude. For patients with frequent,
high-amplitude IEDs (e.g., Lennox-Gastaut syndrome, extensive FCD), finding a truly
IED-free baseline window may require screening many minutes of recording. Automated IED
detectors (e.g., MNI detector, EEGLAB FASTER) can assist but should be validated against
expert review for each patient.

**MRI-derived skull segmentation errors near frontal sinuses:**
The frontal paranasal sinuses contain air (conductivity near zero), which is often
incompletely modeled in BEM segmentations derived from standard T1-MRI. The frontal sinus
region appears dark on T1 but may be confused with CSF by automated segmentors. If the
BEM incorrectly treats the frontal sinus as CSF (conducting), the forward model for
frontal channels will be inaccurate. Noise covariance regularization cannot correct this:
a structural imaging error in BEM construction propagates all the way through to source
localization irreversibly.
Mitigation: visual inspection of BEM surfaces overlaid on T1-MRI in Brainstorm before
proceeding to noise covariance step; manual correction of BEM surfaces in the frontal
region if sinus is large.
[UNCERTAIN: quantitative impact of frontal sinus BEM error on source localization accuracy
is not universally characterized; severity is patient-specific]

**Post-SEEG-implantation noise non-stationarity:**
In the days following SEEG electrode implantation, perielectrode edema develops and
resolves, electrode impedances drift as tissue reaction occurs, and the patient's state
changes (pain, sedation, return to baseline). The noise covariance estimated on
post-implantation day 1 may not represent the noise environment on post-implantation
day 7 when the definitive seizures are recorded. Serial noise covariance estimation
(separate estimates for different recording sessions) is preferable to using a single
noise estimate for the entire implantation period.

**MRI-negative epilepsy — heightened dependence on accurate noise modeling:**
In patients without a visible structural lesion on MRI (MRI-negative FCD, subtle
heterotopia, non-lesional TLE), there is no structural imaging anchor to validate source
localization results. Every source map produced depends entirely on the accuracy of the
forward model chain: MRI segmentation quality → BEM tessellation accuracy → lead field
precision → noise covariance estimation accuracy → source estimate quality. Errors at any
stage of this chain produce source maps that look plausible but are anatomically incorrect,
and there is no independent MRI finding to trigger suspicion of the error.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
CT and MRI findings described here are for educational illustration only.
All clinical decisions must involve qualified medical professionals.
