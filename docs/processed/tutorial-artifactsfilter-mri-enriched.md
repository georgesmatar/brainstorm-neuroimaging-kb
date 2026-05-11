---
agent: mri-dti-expert
source_tutorial: artifactsfilter
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 10 — Power Spectrum and Frequency Filters

## Structural Neuroimaging Context

Tutorial 10 is primarily a signal processing tutorial, but its subject matter — artifact
characterization and frequency-domain filtering — is deeply interconnected with the structural
MRI acquisition environment. Every MEG and EEG recording made in proximity to MRI hardware, or
during simultaneous EEG-fMRI acquisition, is shaped by electromagnetic interference originating
from the scanner itself. Filtering decisions made here have direct downstream consequences for
the quality of source reconstruction, which depends on the BEM head model built from structural
MRI surfaces.

This enrichment covers four MRI-specific dimensions of the tutorial:

1. MRI gradient artifacts in simultaneous EEG-fMRI acquisition and how they manifest in PSD.
2. MRI scanner RF (radiofrequency) interference on nearby MEG/EEG recordings.
3. Helium pump and cryogenic compressor noise in MEG-MRI hybrid environments.
4. How filtering choices propagate into and degrade (or preserve) source reconstruction quality.

---

## Step-by-Step Expert Notes

### Step 1: Evaluate Noise Level Using Power Spectrum Density (Welch)

**Neuroimaging perspective:** The PSD is the first diagnostic tool for understanding what
electromagnetic environment the recording was made in. In a standard MEG shielded room, the
dominant non-biological peaks visible in the 10–200 Hz range are power line harmonics (60 Hz
or 50 Hz depending on country) and, in many installations, mechanical resonances of the building
or ventilation system. However, in facilities where an MRI scanner is operated in close proximity
to the MEG room — or in simultaneous EEG-fMRI setups — the PSD takes on a radically different
character.

**MRI gradient artifact spectral signature:** In simultaneous EEG-fMRI, the MRI gradient coils
switch at frequencies that are entirely determined by the pulse sequence parameters. For a typical
echo-planar imaging (EPI) sequence used in fMRI, the slice acquisition repetition rate creates a
periodic artifact at the volume TR (repetition time) frequency and its harmonics. For a TR of
2000 ms, the fundamental artifact frequency is 0.5 Hz; however, because the gradient switching
is a rapid trapezoidal waveform (not a sine wave), it contains high-energy harmonics extending
well into the hundreds of Hz range. These appear in the PSD as a comb of peaks superimposed on
the neural signal spectrum, distinct from and often much larger in amplitude than the 60 Hz
power line peaks described in the tutorial.

[EXPERT NOTE: MRI gradient artifact amplitude in EEG recorded inside the scanner bore can be
10,000–100,000 times larger than the EEG signal itself (microvolts versus tens of millivolts).
Standard notch filtering at 60/120/180 Hz is entirely insufficient for gradient artifact
removal. Dedicated algorithms are required: (a) Average Artifact Subtraction (AAS, Allen et al.
2000 NeuroImage), which time-locks to each volume or slice trigger and subtracts the average
artifact template; (b) optimal basis set methods; (c) adaptive filtering. These are outside the
scope of Tutorial 10 but are critical context for any researcher attempting simultaneous EEG-fMRI.]

**Common mistakes:** Running the standard Brainstorm notch pipeline (this tutorial) on
simultaneously acquired EEG-fMRI data without first removing gradient artifacts. The result is
filtered data that still contains artifact energy orders of magnitude above neural signals.

**CT/MRI-specific considerations:** The MRI scanner is relevant here not as an imaging tool but
as an electromagnetic source. The gradient coils produce switching magnetic fields with dB/dt
(rate of change of magnetic flux density) values of tens of Tesla per second. Any conductor
(including EEG electrode leads) placed in this field develops induced voltages via Faraday
induction. The artifact waveform is stereotyped per slice because the pulse sequence is
deterministic — this is what makes template subtraction possible.

**Epilepsy structural imaging connection:** In presurgical epilepsy evaluation, simultaneous
EEG-fMRI is used to identify BOLD activation correlated with interictal epileptiform discharges
(IEDs). The EEG signal quality after gradient artifact removal directly determines whether IEDs
can be detected and time-locked to BOLD responses. Poor artifact removal = missed IED-BOLD
correlations = incomplete presurgical mapping. [UNCERTAIN: specific sensitivity values for
IED-BOLD detection as a function of artifact removal quality not derived from a single primary
source — varies across scanner field strength, EEG system, and pulse sequence]

---

### Step 1 (continued): RF Interference from the MRI Scanner

**Neuroimaging perspective:** Modern MRI scanners transmit radiofrequency pulses at the Larmor
frequency of protons in the static magnetic field: f_0 = γ × B0 / (2π), where γ is the
gyromagnetic ratio of hydrogen (42.577 MHz/T). For a 3T scanner, the Larmor frequency is
approximately 127.7 MHz; for 1.5T, approximately 63.9 MHz. For a 7T scanner, approximately
297.2 MHz.

These RF pulses are transmitted during every pulse sequence repetition. Although the MEG
shielded room provides attenuation of external RF, the attenuation is not perfect and the
MRI's RF transmission hardware (especially if poorly shielded) can introduce narrowband
contamination at the Larmor frequency into nearby EEG or MEG recordings.

[EXPERT NOTE: In most well-designed MEG facilities, the RF shielding of the magnetically
shielded room (MSR) provides >80 dB attenuation at Larmor frequencies above 60 MHz, making
this a minor concern for MEG. However, for EEG recorded outside the scanner bore but in the
same room as an MRI scanner (an unusual but described configuration), RF interference can
appear as a spectral peak at the Larmor frequency.]

**MRI-specific considerations:** The relevant concern in Brainstorm tutorial 10's context —
a standard MEG dataset from a CTF system — is not MRI RF interference but power line noise.
The tutorial's 60/120/180 Hz notch filtering workflow is appropriate for this scenario.
The MRI scanner RF interference context is important for users who will adapt this pipeline
to EEG-fMRI data, where the workflow must be fundamentally extended before the notch step.

---

### Step 1 (continued): Helium Pump and Cryogenic Compressor Noise in MEG-MRI Environments

**Neuroimaging perspective:** MEG superconducting quantum interference devices (SQUIDs) operate
at liquid helium temperature (4.2 K). The helium cooling system traditionally uses a mechanical
helium pump or cryogenic compressor to recondense evaporated helium. These mechanical systems
introduce vibration at their operating frequency — typically 1.4 Hz for helium compressors,
though the exact frequency depends on manufacturer and model. The vibration propagates through
the building structure and couples into the MEG dewar as mechanical noise, appearing in the
PSD as a peak at 1.4 Hz and harmonics (2.8, 4.2 Hz...).

[UNCERTAIN: The 1.4 Hz value is a commonly cited approximate frequency for helium compressor
vibration noise. Actual frequency is compressor-model-dependent and should be confirmed from
the site's technical documentation or by measuring the PSD with the compressor running versus
stopped.]

In the PSD viewer described in Step 1 of the tutorial, this would appear as a very low
frequency peak below the alpha rhythm, easily mistaken for physiological slow-wave activity
(delta band: 0.5–4 Hz) or movement artifact. Distinguishing characteristics: helium pump
noise is present in both subject recordings and empty-room noise recordings with nearly
identical amplitude, because it is instrument noise rather than subject noise. Biological
slow-wave activity is absent or much weaker in the empty-room recording.

[EXPERT NOTE: More recent MEG systems from some manufacturers (e.g., MEGIN/Elekta Triux neo
[VERSION - VERIFY CURRENT RELEASE]) use liquid helium recirculation systems that significantly
reduce or eliminate compressor vibration noise. Zero-boiloff systems are also emerging.
Researchers using older CTF or MEGIN/Elekta systems should check their empty-room PSD for
this low-frequency mechanical artifact before interpreting delta-band neural activity.]

**Practical consequence for Brainstorm users:** If a helium pump artifact is present at 1.4 Hz
and a researcher applies a high-pass filter with a cutoff at 1 Hz (common in ERP and event-
related pipeline setups), the artifact may be attenuated. However, if delta-band oscillations
are of interest (e.g., for slow oscillation analysis in sleep MEG or for slow ictal discharges
in epilepsy), a high-pass cutoff at 1 Hz would also attenuate genuine neural activity. The
correct approach is to identify the artifact in the empty-room PSD, then decide whether
high-pass filtering or dedicated notch filtering at the compressor frequency is more appropriate.

**Epilepsy structural imaging connection:** Slow ictal discharges (DC shifts, infra-slow
activity) in MEG are of emerging research interest in epilepsy. Helium pump noise in the delta
band is a direct confound for this research direction. The tutorial's emphasis on examining the
empty-room PSD before any filtering decision is therefore especially important for epilepsy
researchers extending the pipeline into low-frequency analyses.

---

### Step 2: Interpret the PSD — Identify Artifact Frequencies

**Neuroimaging perspective:** For structural MRI-related artifacts, the PSD interpretation
step is where MRI environment fingerprints become visible. The tutorial correctly instructs
users to compare spectra across different sensor types (magnetometers versus gradiometers in
MEG), because different sensor geometries have different sensitivities to environmental noise.

In a CTF MEG system (first-order gradiometer design), the gradiometer geometry inherently
cancels spatially uniform fields, making it less sensitive to distant interference sources
including power line noise. This is different from Elekta/MEGIN magnetometer systems, where
environmental noise is more prominent and typically requires more aggressive noise cancellation
(signal space separation, SSS [VERSION - VERIFY CURRENT RELEASE]) in addition to notch filtering.

**Epilepsy structural imaging connection:** Knowing the sensor type determines the appropriate
filtering strategy. A researcher adapting Tutorial 10's pipeline to Elekta MEGIN data for an
epilepsy source localization study must be aware that the notch filter alone is insufficient
without prior SSS application on magnetometer data. SSS itself has MRI implications: it
requires an accurate head digitization (Polhemus system) and a BEM head model for optimal
performance, connecting signal processing back to the structural MRI pipeline.

**Common mistakes:** Assuming that the tutorial's default filter settings (60/120/180 Hz notch)
generalize to all MEG systems and recording environments without examining the actual PSD.
In an EEG-fMRI setting, this would be a critical error.

---

### Step 3: Apply a Notch Filter to Remove Power Line Harmonics

**Neuroimaging perspective:** The notch filter applied here (2nd order IIR, zero-phase via
filtfilt) operates entirely in the time domain on the sensor-level data. From a structural
neuroimaging perspective, the key implication is that the filter must be applied consistently
to all datasets that will be used in subsequent source reconstruction steps. This includes
noise recordings that feed into the noise covariance matrix.

**How filtering choices affect source reconstruction quality:** Source reconstruction in
Brainstorm (minimum norm imaging, beamformer, or LCMV) computes an inverse solution that
depends on two matrices: the forward model (BEM head model from structural MRI) and the noise
covariance matrix. The noise covariance matrix is estimated from empty-room noise recordings
or pre-stimulus baseline periods. If the noise covariance is estimated from unfiltered data
while the subject data is filtered, the spectral content mismatch will produce a biased inverse
solution — the regularization will be tuned to a noise level that does not match the filtered
data.

Specifically:
- If the noise recording contains 60 Hz power (because it was not notch-filtered) but the
  subject data does not (because it was notch-filtered), the noise covariance matrix will
  overestimate noise power in the 60 Hz band. The inverse solution will then apply excessive
  regularization in that frequency band, suppressing any source activity near 60 Hz.
- Conversely, if the subject data contains residual artifact that was not removed from the
  noise recording, the noise covariance will underestimate noise in that band and the inverse
  solution will be underdamped, producing spurious source activation.

[EXPERT NOTE: This is why Tutorial 10 explicitly instructs users to apply the same notch
filter to subject recordings AND empty-room noise recordings. The consistency requirement
propagates from signal processing (Tutorial 10) through noise covariance estimation (Tutorial
21) and into source estimation (Tutorial 22). Filtering only subject data is one of the most
commonly observed preprocessing errors in beginner MEG pipelines.]

**BEM head model connection:** The BEM surfaces (inner skull, outer skull, scalp) imported
from FreeSurfer define where dipolar source currents can be placed. The accuracy of the BEM
model is determined by the quality of the T1w MRI segmentation. However, even a geometrically
perfect BEM model will produce poor source localization if the noise covariance matrix used
in regularization is contaminated by artifacts that were not symmetrically removed from both
subject and noise data.

**CT/MRI-specific considerations:** In SEEG studies where intracranial electrodes are present,
the electrodes themselves introduce new artifact sources. Tungsten or iridium-platinum contacts
(visible as hyperdense foci on CT) are non-magnetic but can capacitively couple to power line
fields. Reference electrode placement on the scalp relative to implanted electrodes also
changes the power line artifact topology. SEEG recordings therefore often require contact-
specific notch filtering strategies, not a single uniform filter applied to all channels.

**Tractography notes:** Not directly applicable to notch filtering. However, for studies that
combine diffusion tractography with MEG source localization to characterize structural-
functional network relationships in epilepsy, the structural connectivity matrices derived from
tractography are used to constrain the source space or to interpret source localization results.
Any filtering error that degrades source localization accuracy will therefore also degrade
the apparent agreement between structural connectivity (from DWI tractography) and functional
connectivity (from source-level MEG). [UNCERTAIN: the specific magnitude of this downstream
effect has not been characterized in a systematic tractography-MEG integration study to the
author's knowledge as of 2026]

**Epilepsy structural imaging connection:** High-frequency oscillations (HFOs: ripples at
80–250 Hz, fast ripples at 250–500 Hz) are candidate biomarkers of the seizure onset zone.
The notch filter applied at 60/120/180 Hz removes three specific frequencies but preserves
the rest of the spectrum including the HFO band. However, the IIR notch filter's phase
response — even when implemented with zero-phase filtfilt — may introduce subtle spectral
distortion in adjacent bins due to the finite transition band. Researchers using HFO detection
pipelines should verify that spectral power in the 80–250 Hz band is not artificially
depressed by the 120 Hz notch filter's transition band.

---

### Step 4: Evaluate the Filter Effect by Re-Running PSD on Filtered Data

**Neuroimaging perspective:** Post-filter PSD verification is the signal processing equivalent
of quality control in MRI: just as a radiographer checks that the acquired MRI volume is free
from motion artifact before releasing the patient, the MEG analyst must verify that the filter
produced the intended spectral change before proceeding to downstream analysis.

**MRI gradient artifact verification context:** In simultaneous EEG-fMRI pipelines, the
post-processing PSD verification step is substantially more complex. After gradient artifact
removal (AAS or equivalent), the residual PSD should show a spectrum consistent with neural
signals and power line noise but no longer dominated by the gradient harmonic comb. Verifying
this requires visual inspection of both the spectral and time-domain data, because AAS can
introduce its own artifacts (e.g., residual pulse artifact from cardioballistic effects).

**Common mistakes:** Accepting a visually clean post-filter PSD without examining the time
domain for edge effects. The tutorial notes that edge effects (transient_notch events) create
unreliable segments of approximately 500 ms duration. In epilepsy data, where interictal
spikes can occur at any time, a 500 ms artifact introduced at the start of a recording segment
can obscure or mimic an early spike. The edge effect markers added by Brainstorm should be
treated as bad segments in subsequent event detection steps.

---

### Step 5: Delete Original Unfiltered Files

**Neuroimaging perspective:** This step is a data management procedure with no direct MRI
content. However, the principle it embodies — preserving raw data on disk while operating on
derivative processed copies in the analysis database — mirrors best practice in structural MRI
processing. In FreeSurfer, the original DICOM or NIfTI input is preserved in the subjects/
directory while all derivative surfaces and volumes are computed outputs. The same separation
of raw and derived data is maintained here: the original CTF .ds files on disk are never
deleted; only the Brainstorm database copy of the unfiltered data is removed.

**MRI parallel:** This is analogous to never deleting the original T1w NIfTI after running
recon-all, because the surfaces and parcellations in the subjects/ directory can always be
regenerated from the original MPRAGE volume. Likewise, new filtered derivatives can always
be regenerated from the preserved raw .ds files on disk.

---

## Key Structural Imaging Concepts Introduced

**MRI gradient artifact** — Electromagnetic contamination of EEG signals recorded inside
or near an MRI scanner bore, caused by rapidly switching gradient coils. Amplitude can be
10,000–100,000 times the neural signal amplitude. Requires dedicated preprocessing (Average
Artifact Subtraction or equivalent) before standard frequency filtering is applicable.
Standard notch filtering (Tutorial 10 workflow) does not address gradient artifacts.

**Larmor frequency RF interference** — Narrowband RF emission from MRI transmit coils at
the hydrogen Larmor frequency (42.577 MHz/T × B0). Relevant to MEG/EEG recordings made
in environments with MRI scanners. Typically attenuated by MSR shielding but may require
attention in specific recording configurations.

**Helium pump / cryogenic compressor vibration** — Mechanical vibration from the MEG
cryogenic cooling system, appearing in the PSD as a peak near 1.4 Hz (compressor-model-
dependent) and harmonics. Overlaps with the physiological delta band. Distinguished from
neural delta activity by presence in empty-room noise recordings with amplitude comparable
to subject recordings.

**Noise covariance matrix spectral consistency** — The requirement that empty-room noise
recordings used for noise covariance estimation in MEG/EEG source reconstruction be filtered
identically to subject data. Inconsistency produces biased regularization in the inverse
solution and spurious or suppressed source activity in specific frequency bands.

**Inverse solution regularization** — In minimum norm imaging and beamformer source
reconstruction, a regularization parameter (often derived from the noise covariance matrix)
controls the trade-off between spatial resolution and noise amplification. The noise covariance
matrix, estimated from noise recordings, must faithfully represent the noise spectrum in the
filtered subject data for regularization to be accurate.

**Average Artifact Subtraction (AAS)** — The standard algorithm for removing MRI gradient
artifacts from simultaneously acquired EEG-fMRI data. Creates a template artifact by averaging
EEG epochs time-locked to gradient triggers (volume or slice), then subtracts the template
from each epoch. Reference: Allen PJ et al. (2000) NeuroImage 12:230–239.

**Echo-planar imaging (EPI) gradient artifact spectrum** — The spectral signature of EPI
sequence gradient switching, appearing as a comb of harmonics at the slice repetition rate
and its multiples. For a TR=2000 ms with 30 slices, the fundamental artifact frequency is
approximately 15 Hz (slice repetition rate = 30 slices / 2 s), with harmonics throughout
the EEG bandwidth.

**BEM head model and filtering consistency** — The boundary element model (three shells:
inner skull, outer skull, scalp) defines the forward model for source reconstruction. It is
built from structural MRI surfaces (FreeSurfer output). The inverse solution that uses this
forward model also requires a noise covariance matrix. If filtering applied to compute the
noise covariance is inconsistent with filtering applied to subject data, the source localization
accuracy is degraded independently of BEM model quality.

---

## MRI Pitfalls for Epilepsy Datasets

**Simultaneous EEG-fMRI without gradient artifact removal.** Researchers adapting this
tutorial's notch filtering pipeline to simultaneously acquired EEG-fMRI data must first apply
gradient artifact removal (AAS or equivalent). Applying only the 60/120/180 Hz notch filter
to raw EEG-fMRI data will produce a cleaned spectrum at exactly three frequencies while the
gradient harmonic comb — which overlaps with all clinically relevant EEG frequency bands
including the spike band (0.5–70 Hz) and HFO bands (80–500 Hz) — remains in the data.

**Helium pump noise masquerading as pathological delta activity.** In MEG epilepsy studies,
slow ictal or interictal activity in the delta band (1–4 Hz) is a target for source
localization. If helium pump vibration noise at approximately 1.4 Hz is present in the
MEG recording and is not identified as instrument noise via comparison with the empty-room
PSD, it may be incorrectly source-localized as neural delta activity. This is particularly
dangerous in MRI-negative epilepsy cases where there is no structural lesion to anchor
expectations about the source location.

**Notch filter transition band suppression of high-frequency oscillations.** The 120 Hz
notch filter used in North American datasets has a 3-dB bandwidth of 2 Hz (±1 Hz). The
transition band of the IIR filter extends somewhat beyond this. Researchers performing
ripple detection (80–250 Hz) should verify that power in the 119–121 Hz range is not being
used as a detection criterion, as it will be attenuated by the filter.

**Inconsistent filtering of SEEG and scalp EEG in combined recordings.** Some epilepsy
centers record simultaneous scalp EEG and SEEG. The two recording systems may have different
electrode impedances and grounding, resulting in different power line artifact amplitudes.
A single notch filter setting applied uniformly may over-filter low-artifact SEEG channels
while under-filtering high-artifact scalp channels, or vice versa. Per-channel artifact
characterization and channel-type-specific filtering is preferable for combined SEEG/scalp
recordings.

**MRI-negative epilepsy and source reconstruction quality.** In MRI-negative epilepsy (no
visible lesion on clinical MRI), the only guidance for seizure onset localization comes from
electroclinical analysis and functional imaging. Source reconstruction quality is therefore
especially critical. Any degradation introduced by inconsistent filtering (subject data
versus noise recordings), unremoved MRI-environment artifacts, or inadequate spectral
cleanup propagates directly into the source localization result, which may be the primary
evidence for surgical planning hypotheses. Extra care in the filtering and noise covariance
pipeline is warranted. [UNCERTAIN: quantitative relationship between filtering consistency
errors and source localization accuracy has not been systematically benchmarked for MRI-
negative epilepsy datasets in any published comparison study known to the author as of 2026]

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
Clinical decisions must not be based on outputs from this pipeline.
