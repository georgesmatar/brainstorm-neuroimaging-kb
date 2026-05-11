---
agent: mri-dti-expert
source_tutorial: badsegments
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 14 — Additional Bad Segments

## Structural Neuroimaging Context

Tutorial 14 is primarily an electrophysiology data-quality tutorial: its subject matter is the
identification and rejection of artifact-contaminated time segments from MEG/EEG recordings.
At first glance this appears orthogonal to structural neuroimaging. In practice, however, bad
segment marking is deeply entangled with structural MRI in three specific ways that are often
overlooked by beginners:

1. **Head motion corrupts the geometric relationship between electrode/sensor positions and the
   MRI-derived head model.** A bad segment caused by subject head movement is not merely a
   signal-quality problem — it also represents a window during which the forward model (computed
   from MRI anatomy) no longer accurately describes the data geometry.

2. **Simultaneous EEG-fMRI acquisitions produce scanner-timing artifacts** whose periodicity is
   determined by MRI gradient switching sequences. Understanding why these artifacts appear, and
   why they have the precise spectral structure they do, requires MRI physics knowledge.

3. **MEG head localizer unit (HLU) coil signals provide continuous head position tracking** that
   can be used to generate head-motion-based bad segments. This workflow bridges MEG
   preprocessing and the spatial assumptions embedded in the MRI-derived head model.

These three structural-imaging connections are developed in detail below.

---

## Step-by-Step Expert Notes

### Step 1: Manual Inspection of Recordings

**Neuroimaging perspective:**
Manual inspection of the raw trace is the one preprocessing step that can reveal head motion
events that are invisible to frequency-domain detectors. A slow, broad-amplitude drift across
many MEG sensors simultaneously — particularly if it begins and ends abruptly and is
correlated across both magnetometers and gradiometers — is the characteristic signature of a
head movement rather than a neural or muscle source.

Crucially, the severity of head motion for downstream analyses is not simply about signal
amplitude. It is about **displacement relative to the digitized head-surface point cloud** that
was used to co-register the MEG sensor array to the MRI. In a typical MEG workflow:

- Pre-session: the subject's nasion, left/right pre-auricular points (fiducials), and an
  additional ~100 head-surface digitization points are acquired with a Polhemus stylus.
- These points are used to register MEG sensor coordinates to the T1w MRI via a rigid-body
  transformation.
- The head model (BEM or single-sphere) is then computed in this shared coordinate frame.

If the subject's head moves substantially during the recording — even if the signal is
subsequently "cleaned" — the solved sources are being projected into a space that no longer
correctly represents the anatomy at that moment. Bad segment rejection is therefore partially
a structural geometry problem, not only a signal-quality problem.

**Common mistakes:**
Beginners often evaluate bad segments solely in terms of signal amplitude, without considering
the spatial interpretation: a large-amplitude segment that results from head motion invalidates
the head model's geometric assumptions for the duration of that segment. Simply rejecting the
segment is correct; attempting to retain and "clean" motion segments is more problematic than
it appears.

**CT/MRI-specific considerations:**
Not directly applicable to this step. However, in simultaneous EEG-fMRI recordings, the
equivalent manual inspection step must contend with gradient artifacts (described in Step 2)
that are so large they completely obscure the neural signal in the raw trace. Manual inspection
of EEG-fMRI data therefore requires that gradient artifact correction (typically using an
average artifact subtraction approach, e.g., Allen et al. 2000) has already been applied
before meaningful visual review is possible. [EXPERT NOTE: The Allen et al. average artifact
subtraction method assumes that the gradient artifact is periodic and temporally stable;
movement during scanning violates this assumption and leaves residual artifact that then
appears as a bad segment in the post-correction trace.]

**Epilepsy structural imaging connection:**
In epilepsy MEG studies, spike-triggered co-registration maps are computed by projecting
averaged interictal spike waveforms back through the head model onto the MRI. Any bad
segment containing a SQUID jump or motion artifact that co-occurs with a spike will either
be rejected (losing data) or, if not marked, will smear the spike dipole solution. Because
pre-surgical MEG spike counts may be limited, the trade-off between data loss and source
localization accuracy is clinically significant. [UNCERTAIN: No published quantitative
threshold for acceptable spike dipole source localization error as a function of head
displacement during recording is known to the author from the Brainstorm tutorial source.]

---

### Step 2: Automatic Artifact Detection

**Neuroimaging perspective:**
The two detection bands — 1-7 Hz and 40-240 Hz — correspond to physically distinct artifact
sources, and understanding their structural-imaging relevance requires separating them:

**1-7 Hz band (movement, eye, dental):**
This band captures head movement events because gross head motion modulates the MEG field
at the timescale of the motion itself (typically 0.5-3 Hz for voluntary or postural
movements). The detector is therefore functioning as a proxy for head position change.

For MEG, Elekta-Neuromag systems provide continuous head position information via HLU
(Head Localizer Unit) coils — small coils attached to the subject's head whose positions are
continuously tracked by the MEG system's calibration tones. The HLU displacement signal is
the gold standard for identifying head-motion bad segments:

- HLU coil positions are recorded at the sampling rate of the MEG acquisition.
- Continuous head position is computed by fitting a rigid-body transformation between the
  instantaneous HLU coil positions and their reference positions at the start of the run.
- Displacement exceeding a threshold (commonly 5 mm from the run-start position, though
  this is dataset-dependent and not universally standardized) is used to mark bad segments.
  [EXPERT NOTE: The 5 mm threshold is widely cited in the MEG literature as a practical
  heuristic but is not a universal standard. Optimal thresholds depend on head model
  geometry, source depth, and analysis goals. Always report the threshold used.]

[UNCERTAIN: The Brainstorm tutorial for badsegments does not explicitly describe an HLU-based
bad segment workflow. Whether current Brainstorm versions provide native HLU-to-bad-segment
conversion from continuous head position data is not confirmed in the tutorial source. MNE-Python
provides this via `mne.preprocessing.annotate_movement`. Users should verify Brainstorm's
current HLU import capabilities. [VERSION - VERIFY CURRENT RELEASE]]

**40-240 Hz band (muscle, sensor noise):**
This band is also where MRI-related artifacts appear in simultaneous EEG-fMRI. The MRI
gradient coil switching rate, slice acquisition frequency, and TR (repetition time) all
produce artifact harmonics that can extend well above 100 Hz in EEG recorded inside the
scanner. The artifact spectrum in EEG-fMRI is structured as follows:

- **Gradient artifact (GA):** appears at the slice acquisition frequency and all harmonics;
  amplitude can be 50-100 times larger than the EEG signal.
- **Ballistocardiogram (BCG) artifact:** cardiac-synchronous movement of the subject's head
  in the magnetic field; appears at cardiac harmonics (~1-4 Hz range primarily, but harmonics
  extend into higher frequencies).
- **RF pulse artifacts:** appear at the Larmor frequency (63 MHz at 1.5T, 127 MHz at 3T)
  but are typically filtered by hardware; residuals appear as broadband noise spikes.

[EXPERT NOTE: When the Brainstorm automatic detector runs on simultaneous EEG-fMRI data
and gradient artifact correction has not yet been applied, the 40-240 Hz detector will flag
essentially the entire recording as artifactual because gradient artifacts at those frequencies
completely dominate the signal. The correct workflow is: apply gradient artifact correction
(and optionally BCG correction) first, then run bad segment detection. This is analogous to
the tutorial's instruction to run SSP cardiac/blink correction before running automatic
detection.]

**Common mistakes:**
In EEG-fMRI, applying the 40-240 Hz bad segment detector before gradient artifact correction
will produce mass rejection of all data. In standard MEG, running detection before
cardiac SSP produces analogous but less severe over-flagging. Both errors share the same
root cause: the detector assumes the residual signal after prior cleaning represents only
neural signal plus true artifacts.

**Tractography notes:**
Not directly applicable to this step.

**Epilepsy structural imaging connection:**
The 40-240 Hz detection band overlaps substantially with high-frequency oscillations (HFOs)
studied in epilepsy: ripples (80-250 Hz) and fast ripples (250-500 Hz). An automatic detector
operating in this band without HFO awareness will flag and potentially reject true HFO events.
This is especially problematic because HFOs detected on MEG/EEG are already rare and brief
(often 50-500 ms), and their source localization on MRI is a key component of the
epileptogenic zone hypothesis in drug-resistant epilepsy. Rejecting HFO-containing segments
removes data that would otherwise map directly onto structural MRI lesion hypotheses.

---

### Step 3: Marking Detected Events as Bad Segments

**Neuroimaging perspective:**
The mechanical step of converting event group labels to bad segment status has a direct
consequence for source localization and connectivity analyses that depend on the MRI-derived
head model. Once a segment is marked bad, it is excluded from:

- Noise covariance matrix estimation (which feeds into beamformer and minimum-norm source
  reconstruction)
- Epoching and trial averaging
- Connectivity metric computation

The noise covariance matrix is estimated from the "clean" portions of the continuous recording
or from a dedicated noise-only recording (empty room for MEG). If bad segment marking is
too aggressive, the noise covariance estimate may be computed from an unrepresentatively
small and potentially biased portion of the recording. Conversely, if bad segment marking is
too conservative (insufficient rejection), artifact-contaminated data inflates the noise
covariance, leading to over-regularized source reconstructions with diffuse spatial profiles
on the MRI cortical surface.

[CONTENT GAP: No quantitative guidance exists in the Brainstorm tutorial on acceptable
percentages of data rejection, or on how rejection fraction affects noise covariance matrix
quality and source localization accuracy. This is an important practical gap for epilepsy
MEG users.]

**CT/MRI-specific considerations:**
Not directly applicable. However, in post-implantation iEEG (SEEG or subdural grid) studies,
the equivalent concept of bad segment marking applies: electrode contacts that are poorly
seated, bridging adjacent tissue, or in white matter rather than gray matter produce recording
segments that look like artifacts but reflect legitimate tissue-contact physiology.
Differentiating these from true artifacts requires correlating the contact location (from
CT-MRI coregistration) with the signal morphology. [EXPERT NOTE: A contact at a white matter
location will record signals that appear "cleaner" and lower amplitude than gray matter
contacts; this can be mistaken for a bad channel or bad segment rather than a localization
difference.]

**Epilepsy structural imaging connection:**
In SEEG, the spatial relationship between electrode contacts and anatomical targets
(defined on MRI) determines whether a bad-appearing segment is likely an artifact or a
genuine deep structure signal. For example, a contact in the hippocampus may show
theta-frequency (4-8 Hz) bursts that could trigger the 1-7 Hz automatic detector; manual
review informed by anatomical contact location (from CT-MRI coregistration) is required to
prevent rejection of true hippocampal theta activity.

---

### Step 4: Advanced Saccade SSP Projector Application

**Neuroimaging perspective:**
The SSP projector for saccade removal is computed from the spatial topography of saccade
artifacts across MEG sensors. The topography of saccade artifacts reflects the electromagnetic
field pattern generated by the ballistic rotation of the corneoretinal dipole — an electric
dipole approximately 1 mV in magnitude located between the cornea (positive) and retina
(negative) of each eye. In MEG, this manifests as a field pattern that varies with gaze
direction.

From a head modeling perspective, SSP is a data-driven approach that does not require
knowledge of the source geometry: it operates purely on sensor-space covariance. This is in
contrast to forward model-based methods (e.g., signal space separation, or dipole fitting
of the ocular source). The projector removes the dominant direction of artifact variance
from the sensor data without reference to the MRI anatomy.

This makes SSP both powerful (no anatomical knowledge required) and limited (it removes
a fixed direction in sensor space regardless of the spatial structure of underlying brain
signals). In practice, SSP for saccades can remove a small amount of frontal cortex signal
because frontal MEG sensors capture both saccade fields and genuine frontally-generated
neural activity; these two sources partially overlap in sensor-space topography.

[EXPERT NOTE: For source-localized epilepsy analyses, it is worth verifying that the SSP
saccade projector does not substantially attenuate activity at the seizure onset zone if
that zone is in orbitofrontal or anterior temporal cortex, both of which have sensor-space
topographies that partially overlap with ocular artifacts. This can be checked by computing
the forward field of a dipole at the hypothesized onset zone and measuring its projection
onto the SSP projector direction — a high inner product indicates the projector will
attenuate that source.]

**Common mistakes:**
Applying an SSP projector trained on impure saccade events (e.g., blinks or combined
blink-saccade events included in the training set) will produce a projector that suppresses
a mixture of artifact types inefficiently. The tutorial correctly emphasizes verifying that
training events show a clear HEOG step — the MEG equivalent of this anatomical criterion is
that the spatial topography of the training set covariance matrix should be consistent with
an ocular dipole and not show bilateral occipital field patterns (which would suggest blink
contamination).

**Epilepsy structural imaging connection:**
In epilepsy studies examining interictal discharges in temporal or frontal lobe structures,
SSP saccade projectors should be validated not to attenuate the target source. This requires
computing the forward field (using the patient's MRI-derived head model) at the putative
epileptogenic zone and evaluating its angular distance from the SSP projector direction.

---

### Step 5: Handling Elekta-Neuromag SQUID Jumps

**Neuroimaging perspective:**
SQUID jumps are non-biological, electronics-origin artifacts: they represent sudden flux
quantum jumps in the SQUID sensor loop that cause an abrupt offset in the measured field.
Their relevance to structural neuroimaging arises specifically through the interaction with
MaxFilter/SSS (Signal Space Separation):

**MaxFilter/SSS and head model geometry:**
SSS decomposes the MEG field into a set of spherical harmonic basis functions, separating
contributions originating inside the sensor array (brain signals) from those originating
outside (environmental noise). This decomposition depends on a geometric model of the sensor
array — typically described relative to a sphere centered on the subject's head. The center
of this sphere is estimated from the digitized head shape and is therefore linked to the
MRI co-registration.

When a SQUID jump is present on one sensor before MaxFilter is applied, the step-function
artifact has broadband spectral content and high spatial localization (it originates at a
single sensor). However, SSS attempts to represent this high-amplitude, spatially localized
event in a basis of smooth spherical harmonics. Because a step function at one sensor cannot
be efficiently represented by a limited number of spherical harmonics, the algorithm
distributes the artifact across multiple harmonics — and these harmonics are shared by all
sensors. The result is that after MaxFilter, the SQUID jump artifact propagates to every
sensor in the array as a smoothly varying distortion.

This is distinct from the ordinary "interpolation" one might apply to a bad channel in EEG:
MaxFilter's spherical harmonic basis means that even sensors on the opposite side of the
helmet from the affected sensor will show the artifact. The only reliable remedies are to
mark the affected sensor bad before running MaxFilter, or to reject the bad segment
containing the jump.

[EXPERT NOTE: The geometric sensitivity of MaxFilter to SQUID jumps means that for
multi-run MEG protocols (common in epilepsy presurgical evaluation, where a patient may
undergo multiple one-hour recording sessions), SQUID jump screening should be performed
on each run independently before any MaxFilter processing. A SQUID jump in run 3 does
not affect MaxFilter output from runs 1-2, but will corrupt run 3 if not caught.]

**Common mistakes:**
Applying MaxFilter to raw data without first inspecting for SQUID jumps. The tutorial
appropriately flags this as a critical warning. A secondary mistake is assuming that the
1-7 Hz automatic detector will always catch SQUID jumps — while this is usually true,
very brief or low-amplitude jumps near the noise floor may not trigger the threshold.
Direct visualization of the raw sensor traces remains important.

**CT/MRI-specific considerations:**
SQUID jumps have no direct CT/MRI counterpart. However, the conceptual analogy in
iEEG data quality is worth noting: a contact with poor tissue impedance due to incorrect
implantation trajectory (identifiable on post-implant CT) may produce abrupt amplitude
steps in the SEEG recording that mimic SQUID jumps. In both cases, the recommended
approach is to mark the affected channel bad rather than attempt artifact subtraction.

**Epilepsy structural imaging connection:**
In multi-hour or overnight MEG recording sessions (uncommon but used in some epilepsy
presurgical protocols), the probability of encountering SQUID jumps increases with session
duration. A SQUID jump occurring during an ictal or peri-ictal period — which is precisely
the data of greatest clinical interest — creates a dilemma: the segment contains critical
information but is severely contaminated. MaxFilter cannot recover this segment after the
fact. Prevention (SQUID jump screening before MaxFilter) is the only effective strategy.

---

## Key Structural Imaging Concepts Introduced

**Head Localizer Unit (HLU) coils** — Small electromagnetic coils attached to the subject's
head during MEG recording (standard in Elekta-Neuromag systems) that allow continuous
tracking of head position relative to the MEG sensor array. HLU-derived head displacement
time series can be used to generate motion-based bad segment annotations, providing a direct
link between recording quality and the geometric assumptions of the MRI-derived head model.
[UNCERTAIN: Native HLU-to-bad-segment workflow within Brainstorm not confirmed from tutorial
source; verify in current Brainstorm version.]

**Rigid-body co-registration** — The 6-degree-of-freedom (3 translations, 3 rotations)
transformation that maps MEG sensor coordinates to MRI anatomical space using fiducials and
digitized head points. Any head motion during the MEG recording that exceeds the accuracy
of this co-registration invalidates the forward model geometry for the duration of the motion.

**Forward model validity window** — The time interval during which the geometric relationship
between MEG sensors and the subject's MRI anatomy is sufficiently stable to support accurate
source localization. Bad segments from head motion define the complement of this window.
This concept is not named in the Brainstorm tutorial but is the structural neuroimaging
rationale for motion-based bad segment marking.

**Gradient artifact (EEG-fMRI)** — High-amplitude artifact in EEG recorded simultaneously
with fMRI, caused by electromagnetic induction from rapidly switching MRI gradient coils.
The artifact frequency spectrum is determined by the MRI pulse sequence timing parameters
(TR, slice acquisition rate, gradient switching rate). Amplitude can exceed the EEG signal
by factors of 50-100, necessitating dedicated correction (e.g., average artifact subtraction)
before standard EEG artifact detection can be applied.

**Ballistocardiogram (BCG) artifact** — Cardiac-synchronous artifact in EEG-fMRI caused by
pulsatile movement of the subject's head and electrodes in the strong static magnetic field
(B0). Distinct from the cardiac artifact in standard EEG (which arises from bioelectric
cardiac potentials). BCG amplitude scales with field strength (more severe at 7T than 3T
or 1.5T). [EXPERT NOTE: BCG correction methods include ICA decomposition and optimal basis
set (OBS) subtraction. Both require that BCG artifact has been separated from simultaneously
occurring neural signals of interest — a non-trivial assumption during ictal activity.]

**Signal Space Separation (SSS) / MaxFilter** — Elekta's algorithm for separating MEG
signals originating inside versus outside the sensor helmet using spherical harmonic
decomposition. Dependent on a geometric head model that is itself derived from MRI-based
co-registration. SQUID jump artifacts propagate through SSS to all sensors because the
spherical harmonic basis cannot efficiently represent single-sensor step functions.

**Noise covariance matrix** — A sensor-space matrix describing the background noise
amplitude and cross-sensor correlations, estimated from clean recording segments after bad
segment marking. This matrix is a critical input to the minimum-norm inverse (MNE) and
beamformer source localization methods. Its quality is directly affected by the completeness
and accuracy of bad segment marking.

---

## MRI Pitfalls for Epilepsy Datasets

**Head motion and source localization accuracy:**
Head motion during MEG recording that displaces the subject's head beyond the accuracy of
the initial co-registration (typically a few millimeters for fiducial-based registration)
will introduce systematic errors in source localization. These errors are largest for
superficial sources and near the sensors that subtend the largest solid angle from the
moving source. In epilepsy, where accurate localization of the seizure onset zone relative
to MRI anatomy is a primary goal, undetected or unrejected motion segments are a significant
threat to validity.

**EEG-fMRI data: gradient artifact mimicking neural oscillations:**
Residual gradient artifacts after correction can have spectral peaks at harmonics of the
slice acquisition frequency. If the MRI sequence is designed with a TR that places gradient
harmonics in the gamma or beta band (possible depending on TR and number of slices), residual
artifacts will appear as neural oscillations in those bands. This is especially problematic
for epilepsy EEG-fMRI where gamma-band activity is a marker of both ictal activity and HFOs.
[EXPERT NOTE: For EEG-fMRI in epilepsy, it is advisable to design the fMRI sequence so that
gradient harmonics do not fall in clinically relevant neural frequency bands (e.g., avoid
placing gradient harmonics in the 70-110 Hz range where HFOs are expected). This requires
collaboration between the EEG analyst and MRI physicist during sequence design.]

**HFO rejection by automatic artifact detection:**
The 40-240 Hz detection band used by Brainstorm's automatic detector fully encompasses the
ripple (80-250 Hz) and lower fast ripple (250-500 Hz) bands. Any HFO event with sufficient
amplitude will be flagged as an artifact. In patients with MRI-visible lesions (e.g., FCD,
hippocampal sclerosis), HFOs may be co-located with the MRI abnormality; rejecting HFO
segments would eliminate the most spatially informative electrophysiological events for
validating the structural lesion hypothesis. Manual review of all 40-240 Hz flagged segments
is mandatory in epilepsy studies using this band for bad segment detection.

**MRI-negative epilepsy and sparse data:**
In MRI-negative focal epilepsy, there is no lesion to anchor the source hypothesis. The
entire epileptogenic zone characterization depends on the electrophysiological data (MEG
spikes, HFOs, ictal activity). Aggressive bad segment rejection in these patients, while
necessary for data quality, directly reduces the number of analyzable events that would
otherwise map onto source localization solutions. The structural imaging consequence is
that sparse clean data may produce source solutions with larger uncertainty ellipsoids,
making it harder to lateralize or lobar-localize the epileptogenic zone on MRI.

**Contact location ambiguity in SEEG:**
In SEEG recordings, a contact position determined from CT-MRI coregistration to lie at
a tissue boundary (e.g., gray-white matter interface, or between two adjacent gyri) may
record mixed signals from both compartments. Segments from such contacts may appear
artifactual (unexpected morphology for either compartment) but actually represent genuine
boundary-zone physiology. Marking these as bad segments discards data that may be
diagnostically relevant in SEEG-guided epilepsy surgery planning.

[CONTENT GAP: No quantitative guidance in the Brainstorm tutorial on acceptable bad
segment rejection fractions, or on the impact of varying rejection thresholds on
source localization confidence intervals in epilepsy MEG analyses.]

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI and CT interpretation for clinical decisions must be performed by qualified
neuroradiologists and neurosurgeons. MEG/EEG source localization for surgical planning
requires multidisciplinary clinical validation.
