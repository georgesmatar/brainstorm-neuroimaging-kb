---
agent: mri-dti-expert
source_tutorial: artifactsdetect
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 12 — Artifact Detection

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.

---

## Structural Neuroimaging Context

Tutorial 12 addresses automated detection of physiological artifacts — primarily cardiac (ECG)
and ocular (EOG) — in MEG and scalp EEG recordings. From a structural neuroimaging perspective,
the artifacts targeted here are deeply entangled with MRI acquisition physics and with the
hardware environment in which simultaneous EEG-MRI or MEG recordings are performed.

The three primary structural/hardware domains engaged by this tutorial are:

1. **MRI-induced artifacts in simultaneous EEG-fMRI:** gradient artifacts and
   ballistocardiogram (BCG) artifacts introduced when EEG is recorded inside an MRI scanner.
   The detection and removal strategies covered in this tutorial are directly analogous to —
   but distinct from — the specific removal algorithms required in EEG-fMRI pipelines.

2. **Head movement detection in MEG via HPI coils:** MEG relies on superconducting quantum
   interference devices (SQUIDs) that are exquisitely sensitive to head position changes.
   Continuous head position indicator (HPI/cHPI) coils emit sinusoidal signals that allow
   real-time head localization relative to the MEG dewar. Movement detection in Brainstorm
   (Step 9, "Detect movement") relies on this HPI infrastructure.

3. **MRI-compatible ECG hardware considerations:** The ECG channel used for cardiac detection
   (Step 2) must use MRI-compatible materials when simultaneous EEG-fMRI is performed. Standard
   ECG electrodes and leads contain ferromagnetic components that are contraindicated in the MRI
   environment and can produce severe gradient-induced artifacts.

---

## Step-by-Step Expert Notes

### Step 1: Visual Identification of Artifacts

**Neuroimaging perspective:** Visual inspection of ECG and EOG channels before running automated
detection mirrors the quality control step that is mandatory in EEG-fMRI preprocessing. In
simultaneous EEG-MRI acquisition, the same physiological channels (ECG, EOG) serve dual purpose:
they are used for artifact detection in the EEG domain AND the ECG channel is frequently used to
time-lock BCG artifact removal (see BCG section below). Poor ECG quality in a standard MEG
recording has the same consequence as poor ECG quality in an EEG-fMRI recording — the artifact
removal pipeline fails.

**CT/MRI-specific considerations:** In EEG-fMRI recordings, the raw EEG trace displayed at this
step would be dominated by the gradient artifact — a large-amplitude, stereotyped waveform
synchronous with each MRI slice acquisition, with amplitudes 10–100x larger than the cardiac
artifact seen in standard MEG. Visual inspection of the ECG channel in this context requires
first applying Average Artifact Subtraction (AAS) to remove gradient artifacts, or inspecting
only the inter-volume periods. [EXPERT NOTE: In standard Brainstorm MEG workflows, gradient
artifacts are not present because the recording is not inside an MRI scanner. The EEG-fMRI
context is architecturally different from the CTF MEG dataset used in this tutorial.]

**Common mistakes:** Beginners confuse MRI gradient artifacts with cardiac artifacts. Gradient
artifacts occur at the MRI acquisition repetition time (TR), are perfectly periodic, and have a
completely different morphology (sharp rectangular bursts) compared to the smooth QRS complex of
the ECG. Cardiac artifacts in standard MEG are much lower amplitude and do not have this rigid
periodicity tied to external hardware.

**Epilepsy structural imaging connection:** In epilepsy EEG-fMRI studies, the quality of
artifact removal from both gradient and BCG sources determines whether genuine ictal or
interictal BOLD responses can be detected. Visual inspection of physiological channel quality
before running any automated process is non-negotiable in this context.

---

### Step 2: Detect Heartbeats (ECG-based Cardiac Artifact Detection)

**Neuroimaging perspective:** Cardiac artifact in MEG arises from two distinct sources:

1. **The magnetohydrodynamic (MHD) effect:** Blood flowing through the aorta in the presence of
   the Earth's magnetic field generates a weak electrical current, which in turn generates a
   detectable magnetic field. This is the dominant source of cardiac artifact in MEG and occurs
   without any direct electrical conduction through the body.

2. **Volume conduction of cardiac electrical activity:** The QRS complex electrical field
   propagates through the body and reaches MEG sensors through volume-conducted electrical
   currents — the same mechanism that generates the ECG signal at surface electrodes.

Both sources produce a waveform in MEG sensors that is time-locked to the QRS complex, which is
why QRS-triggered R-peak detection on the ECG channel successfully identifies MEG cardiac artifact
epochs.

**MRI-specific considerations — Ballistocardiogram (BCG) Artifact in EEG-fMRI:**

[EXPERT NOTE: This is the most critical MRI-structural neuroimaging concept introduced by the
cardiac detection step, even though it is not explicitly discussed in the Brainstorm tutorial
source.]

When EEG is recorded simultaneously inside an MRI scanner (EEG-fMRI), a second, physically
distinct cardiac artifact appears: the **ballistocardiogram (BCG) artifact**. The BCG arises
from the pulsatile mechanical motion of the head, scalp, and electrode leads caused by each
heartbeat, occurring within the strong static magnetic field of the MRI scanner (B0, typically
1.5T or 3T). The physics: a conductor (the electrode lead) moving through a magnetic field
generates an induced electromotive force (EMF) according to Faraday's law. This induced voltage
appears as a large artifact in every EEG channel, time-locked to but morphologically different
from the QRS complex.

BCG artifact characteristics:
- Amplitude: typically 50–200 microvolts at 3T — comparable to or exceeding EEG signal amplitude
- Morphology: a broad, multi-component waveform peaking approximately 200–400 ms after the
  R-peak [UNCERTAIN: exact latency varies with field strength, head position, and scanner model]
- Spatial distribution: affects all EEG channels, with maximal amplitude at electrodes with
  longer lead lengths or those oriented perpendicular to B0
- Not present in MEG recordings taken outside the MRI scanner (as in the CTF MEG dataset used
  in Tutorial 12)

BCG removal strategies (distinct from SSP used in Tutorial 13):
- **Average artifact subtraction (AAS):** ECG-triggered averaging of BCG epochs, then
  subtraction from continuous EEG. This is the approach most directly analogous to what
  Tutorial 12's heartbeat detection step prepares for (marking QRS events for epoch averaging).
- **Optimal basis set (OBS):** Principal component decomposition of the BCG-triggered epoch
  matrix, retaining the first N components as the BCG spatial pattern. More flexible than simple
  averaging.
- **ICA-based:** Independent component analysis to separate BCG components. Requires careful
  inspection because BCG components can overlap with genuine neural components in frequency
  content.
[CITATION NEEDED: Allen et al. (1998) for AAS BCG removal; Niazy et al. (2005) for OBS approach]

The QRS detection algorithm used in Brainstorm's "Detect heartbeats" process serves as the
trigger for BCG epoch extraction in EEG-fMRI workflows, even though the tutorial demonstrates it
in a standard MEG context. [UNCERTAIN: exact QRS detection algorithm used by Brainstorm's
Detect heartbeats process; the source does not specify whether it uses simple amplitude
thresholding, Pan-Tompkins algorithm, or template matching.]

**MRI-compatible ECG hardware:**

To record a usable ECG signal inside an MRI scanner, specialized MRI-compatible ECG equipment is
required. Key considerations:

- Standard ECG leads contain ferromagnetic materials (nickel, copper) that are attracted to the
  magnet and experience strong gradient-induced currents — both a safety risk and a source of
  severe artifact
- MRI-compatible ECG leads use carbon fiber or fiber optic conductors [UNCERTAIN: specific
  materials vary by manufacturer; verify current hardware specifications]
- Even MRI-compatible ECG leads experience gradient-induced artifact on the ECG signal itself;
  the ECG within MRI is always noisier than outside the scanner
- Some centers use photoplethysmography (PPG) — an optical pulse oximeter signal recorded from
  a fingertip — as an alternative cardiac reference inside MRI; PPG has a delay relative to the
  R-peak (approximately 200–400 ms depending on cardiac output) that must be compensated before
  use as a BCG trigger [UNCERTAIN: exact compensation methods vary by implementation]

**Common mistakes:** Using a PPG pulse oximeter signal directly as if it were time-locked to the
R-peak without applying the PPG-to-R-peak delay correction. This causes BCG subtraction epochs
to be misaligned, worsening rather than improving the BCG artifact.

**Epilepsy structural imaging connection:** Epilepsy EEG-fMRI studies attempt to detect BOLD
signal changes correlated with interictal epileptiform discharges (IEDs). Since BOLD signals are
small (0.1–2% signal change) and BCG artifact amplitudes are large (50–200 microvolts), cardiac
artifact removal quality is the single most important preprocessing determinant of whether
IED-correlated BOLD activations can be detected. The heartbeat detection step in Tutorial 12 is
the foundation of this entire workflow.

---

### Step 3: Detect Eye Blinks (EOG-based Ocular Artifact Detection)

**Neuroimaging perspective:** Eye blink artifacts arise from the corneoretinal potential — a
standing electric dipole between the electrically positive cornea and the electrically negative
retina (approximately 0.4–1 mV potential difference). When the eyelid closes during a blink, it
acts as a moving conductor carrying this potential, generating a large voltage change at frontal
electrodes and a corresponding magnetic field change detectable by anterior MEG sensors.

**MRI-specific considerations — EOG in EEG-fMRI:**

Within an MRI scanner, EOG electrodes experience the same gradient-induced artifacts as scalp
EEG electrodes, plus an additional source specific to electrodes placed near the eyes: the
relatively large movement of the eyelid and eyeball within B0 generates stronger MHD-like
artifacts than scalp electrodes due to the higher water content and vascular supply of periorbital
tissues. [UNCERTAIN: the relative contribution of periorbital MHD to EOG artifact in EEG-fMRI
has not been rigorously quantified in the literature to the author's knowledge.]

The VEOG channel in standard MEG (as used in Tutorial 12) captures a clean blink signal
because there is no gradient artifact. In EEG-fMRI, the VEOG channel requires gradient artifact
removal (AAS) before blink detection can proceed.

**Epilepsy structural imaging connection:** In MRI-negative epilepsy cases with suspected frontal
lobe epilepsy (FLE), frontal interictal discharges must be carefully distinguished from blink
artifacts and from eye movement-related artifacts. Both produce large-amplitude frontal
deflections. Undetected blink artifact events that are not marked and removed from SSP training
sets can result in a spatial SSP component that inadvertently attenuates genuine frontal spike
activity — specifically suppressing sources in the orbitofrontal cortex, which is a common
epileptogenic zone in FLE.

---

### Step 4: Remove Simultaneous Blink and Heartbeat Events

**Neuroimaging perspective:** The 250 ms exclusion window used here reflects the physiological
observation that blink-triggered and heartbeat-triggered artifacts have temporal extents of
approximately 100–200 ms in MEG/EEG sensor space. Two overlapping artifact types within this
window create a composite waveform that cannot be cleanly attributed to either source.

**MRI-specific considerations:** In EEG-fMRI BCG removal using AAS, simultaneous event exclusion
is equally critical: a BCG epoch containing a co-occurring blink or saccade will contaminate the
average BCG template, degrading subtraction quality across all channels. Some EEG-fMRI pipelines
extend the exclusion window to 500 ms to account for the longer BCG waveform duration at 3T
compared to the 250 ms default used in this tutorial. [UNCERTAIN: optimal exclusion window for
BCG removal in EEG-fMRI is not universally established and is field-strength dependent.]

---

### Step 5: Batch Processing (Run #02)

**Neuroimaging perspective:** Applying identical detection parameters across recording runs is
essential for multi-run structural neuroimaging studies. In the context of simultaneous EEG-fMRI,
each fMRI run is a separate MRI acquisition session with potentially different physiological
states (heart rate variability, blinking frequency). Parameter consistency across runs ensures
that the resulting cleaned EEG data can be pooled for IED detection across the full recording
session.

---

### Step 6: Artifact Classification by Shape Correlation

**Neuroimaging perspective:** Shape correlation classification addresses an important
physiological reality: cardiac and ocular artifact morphology is not perfectly stereotyped. In
MEG, cardiac artifact morphology varies with:

- **Respiratory phase:** The heart moves within the chest with each breath, changing its distance
  and orientation relative to fixed MEG sensors. This produces a respiratory modulation of the
  cardiac artifact amplitude and spatial distribution — a phenomenon sometimes called the
  "cardiac-respiratory interaction" artifact.
- **Beat-to-beat heart rate variability:** QRS complex amplitude and duration vary slightly
  between heartbeats due to autonomic modulation.
- **Head position changes:** Even small head movements (sub-millimeter) shift the relationship
  between cardiac field sources and MEG sensors.

[EXPERT NOTE: The 0.8 correlation threshold for shape classification reflects the empirical
observation that artifactual waveforms sharing >80% of their variance are likely to project onto
the same spatial SSP component. Lower correlation groups would require separate SSP components,
increasing the risk of removing genuine neural signal.]

**MRI-specific considerations:** In EEG-fMRI, BCG artifact morphology varies even more than
MEG cardiac artifact because the mechanical motion of electrode leads in B0 is sensitive to
subtle changes in lead configuration between heartbeats. Shape classification before AAS or OBS
BCG removal can identify BCG epochs with atypical morphology (e.g., due to subject movement)
that would distort the average BCG template. These atypical epochs should be excluded from the
BCG template computation in the same way Tutorial 12 excludes low-correlation cardiac events
from SSP training.

---

### Step 7: Custom Event Detection (Generic Threshold-Based)

**Neuroimaging perspective:** The generic threshold-based detection framework introduced in this
step has a direct structural neuroimaging analog in MRI image quality control. Just as a
band-pass filtered signal exceeding N standard deviations indicates an artifact in time-series
EEG/MEG data, a voxel in an fMRI time series exceeding N standard deviations from the mean may
indicate a volume with excessive motion artifact. The mathematical framework (band-pass
filtering + z-score thresholding) is shared between EEG artifact detection and fMRI motion
scrubbing.

**MRI-specific considerations — Gradient Artifact in EEG-fMRI:**

[EXPERT NOTE: This is the most important MRI artifact type not covered in Tutorial 12 but
directly relevant to researchers using Brainstorm for EEG-fMRI analysis.]

Gradient artifacts in simultaneous EEG-fMRI arise from the rapidly switching magnetic field
gradients used to spatially encode the MRI signal. These gradients induce voltages in EEG
electrode leads according to Faraday's law: V = -dΦ/dt, where Φ is the magnetic flux through
the electrode lead loop. Because MRI gradient switching occurs at the radiofrequency (RF) pulse
repetition rate (TR typically 1–3 seconds) and within each TR at slice acquisition timing
(typically milliseconds), gradient artifacts appear as massive periodic bursts in the EEG signal.

Gradient artifact characteristics:
- Amplitude: typically 1–10 millivolts — 1,000x larger than typical EEG amplitudes
- Timing: precisely synchronized with MRI slice acquisition triggers
- Frequency content: broadband, extending from DC to several kHz depending on gradient slew
  rate and EEG amplifier bandwidth
- Spatial distribution: affects all EEG channels approximately equally, though lead geometry
  creates channel-specific amplitude scaling

The threshold-based detection approach from Tutorial 12 would be entirely insufficient for
gradient artifact detection — the threshold would need to be set orders of magnitude above
physiological signal levels. Gradient artifact removal uses a completely different strategy:
Average Artifact Subtraction (AAS), which exploits the near-perfect periodicity of gradient
artifacts to estimate and subtract the artifact template from each EEG slice-timing period.
[CITATION NEEDED: Allen et al. (2000) Neuroimage for AAS gradient artifact removal]

The frequency bands specified in Tutorial 12 (1.5–15 Hz for EOG-type, 10–40 Hz for ECG-type)
would be completely inappropriate for gradient artifact — the entire frequency spectrum up to
the Nyquist frequency is contaminated. After AAS gradient removal, residual artifact remains
and is typically removed by a low-pass filter at 40–70 Hz before EEG analysis.

---

### Step 8: Troubleshooting Failed Detection

**Neuroimaging perspective:** ECG detection failure in a recording context where MRI hardware
is present has distinct causes from failure in a standard EEG/MEG recording:

1. **Gradient saturation of ECG amplifier:** Inside an MRI scanner, the gradient-induced voltage
   on ECG leads can saturate the input amplifier, producing a clipped signal from which QRS
   detection is impossible. Solution: use a purpose-built MRI-compatible EEG amplifier with
   dedicated gradient artifact protection circuitry.

2. **Gradient artifact masking QRS complex:** Even without saturation, the gradient burst
   amplitude may exceed QRS amplitude by 100x, making automated R-peak detection impossible
   without prior gradient removal. Solution: apply AAS gradient artifact removal to the ECG
   channel before running heartbeat detection.

3. **PPG signal delay:** If a photoplethysmograph is used instead of ECG, the pulse arrival
   time delay (approximately 200–400 ms) causes systematic misalignment of detected cardiac
   events. The troubleshooting step in Tutorial 12 (adjust threshold) would be insufficient
   — a fixed temporal offset correction is required.

[UNCERTAIN: Brainstorm's native support for PPG-specific delay correction in the Detect
heartbeats process has not been confirmed from the source documentation.]

---

### Step 9: Other Detection Processes — Movement Detection

**Neuroimaging perspective:** The "Detect movement" process mentioned in Tutorial 12's Step 9
is the structural neuroimaging interface point most directly relevant to head model accuracy.

**MEG Head Position Indicator (HPI) System:**

MEG systems (including CTF, as used in Tutorial 12) use head position indicator (HPI) coils —
small electromagnetic coils attached to fiducial landmarks on the subject's head (nasion, left
and right preauricular points). The MEG dewar continuously measures the magnetic field from
these coils to compute the head's position and orientation relative to the MEG sensor array
in real time.

Continuous HPI (cHPI, used in systems such as Elekta/MEGIN Neuromag and newer CTF systems)
allows frame-by-frame head position tracking throughout the recording. When the computed head
position deviates from the initial position by more than a defined threshold (typically 5 mm
translation or 3 degrees rotation — [UNCERTAIN: these thresholds vary by system and laboratory
protocol]), the corresponding time segment is flagged as a movement artifact.

Why this matters for structural neuroimaging:

1. **BEM head model validity:** The boundary element model (BEM) used for MEG/EEG source
   localization is computed based on the head position at the beginning of the recording (initial
   HPI digitization). If the head moves significantly during recording, the actual head-to-sensor
   geometry differs from the model, introducing systematic source localization errors. Detected
   movement events allow these segments to be excluded from source analysis, or alternatively
   trigger head position correction algorithms.

2. **Coregistration accuracy:** MEG source localization requires accurate coregistration between
   the MEG coordinate system (defined by HPI fiducials) and the subject's MRI anatomy. Movement
   artifacts that shift HPI coil positions relative to the digitized fiducials degrade this
   coregistration, potentially producing source estimates that are displaced by several
   millimeters from their true anatomical location. In epilepsy MEG, source localization accuracy
   of 5–10 mm is considered acceptable for surgical planning; HPI-detected movement exceeding
   this magnitude invalidates that guarantee. [UNCERTAIN: exact clinical-grade accuracy
   requirements for epilepsy MEG source localization are site-specific and not universally
   standardized.]

3. **FreeSurfer-derived surfaces:** The pial and white matter surfaces imported from FreeSurfer
   into Brainstorm define the source space for MEG source estimation. If head movement artifact
   is not detected and the affected segments are not excluded, dipole sources estimated during
   movement periods may be projected onto anatomically incorrect cortical regions of the
   FreeSurfer surface, leading to erroneous anatomical labels being assigned to the epileptogenic
   zone.

[EXPERT NOTE: In pediatric epilepsy MEG studies, head movement is often the dominant data
quality issue. Children under 10 years frequently produce HPI-detected movement events that
contaminate 20–50% of the recording. Some MEG systems support movement compensation algorithms
(signal space separation, SSS) that can partially recover data quality from moderate movement,
but these are distinct from simple artifact detection and exclusion.]

**CT/MRI-specific considerations:** HPI fiducials are placed on anatomical landmarks (nasion,
preauricular points) that are also used for CT-MRI coregistration in SEEG electrode localization
workflows. When the same subject undergoes both MEG (using HPI coils) and post-implantation CT,
ensuring that the fiducial digitization is consistent across modalities is essential. Any
discrepancy between the nasion position digitized during MEG and the nasion visible on CT will
propagate into coregistration error.

---

## Key Structural Imaging Concepts Introduced

**Ballistocardiogram (BCG) artifact** — Artifact in simultaneous EEG-fMRI recordings arising
from pulsatile mechanical motion of electrode leads in the static magnetic field (B0) of the MRI
scanner. Generated by Faraday induction: a conductor (electrode lead) moving through B0
generates an electromotive force proportional to the rate of change of magnetic flux through the
lead loop. Amplitude is proportional to B0 field strength and lead length; larger at 3T than 1.5T.
Morphology is time-locked to the QRS complex but delayed by 200–400 ms. Removal strategies
include Average Artifact Subtraction (AAS), Optimal Basis Set (OBS), and ICA decomposition.

**Gradient artifact (MRI)** — Massive periodic voltage artifact induced in EEG electrode leads
by the rapidly switching magnetic field gradients of the MRI scanner during slice acquisition.
Amplitude is 100–1,000x larger than physiological EEG signals. Removed by Average Artifact
Subtraction synchronized to MRI slice timing triggers. Cannot be addressed by the standard
threshold-based detection methods described in Tutorial 12.

**Magnetohydrodynamic (MHD) effect** — Generation of an electrical current and associated
magnetic field by blood flowing through a conductor (the aorta) in an ambient magnetic field.
Contributes to cardiac artifact in MEG. Also contributes to T-wave amplitude enhancement in ECG
recorded inside MRI scanners (the MHD-enhanced T-wave can exceed QRS amplitude in some subjects
at 3T, complicating R-peak detection). [CITATION NEEDED: Tenforde et al. for MHD bioeffects
review]

**Head Position Indicator (HPI) coils** — Small electromagnetic coils attached to fiducial
landmarks on the MEG subject's head, emitting sinusoidal signals at known frequencies. The MEG
dewar's sensors measure these signals continuously, allowing real-time computation of head
position and orientation relative to the sensor array. Foundation of MEG movement detection and
head position correction.

**MRI-compatible ECG electrodes** — Electrodes and leads designed for safe use in the MRI
environment, using non-ferromagnetic conductors (carbon fiber, copper-beryllium, or fiber optic
designs) to avoid magnetic attraction, gradient-induced heating, and RF burns. Required whenever
ECG is recorded simultaneously with MRI.

**Photoplethysmography (PPG)** — Optical measurement of blood volume pulse from a fingertip or
earlobe, used as an alternative cardiac reference signal in EEG-fMRI when ECG quality is
insufficient. Has a pulse transit time delay (approximately 200–400 ms) relative to the R-peak
that must be corrected before use as a cardiac artifact trigger.

**Average Artifact Subtraction (AAS)** — The dominant algorithm for gradient and BCG artifact
removal in EEG-fMRI. Computes a template of the artifact by averaging across multiple artifact
epochs time-locked to the MRI slice trigger (for gradient) or QRS complex (for BCG), then
subtracts the template from the continuous EEG. Effective when artifact morphology is consistent
across epochs.

**Corneoretinal potential** — The standing voltage difference (approximately 0.4–1 mV) between
the electrically positive cornea and the electrically negative retina. Source of the EOG signal
and of blink artifacts in EEG/MEG. Modulated by light levels and retinal adaptation.

**Respiratory modulation of cardiac artifact** — The variation in cardiac artifact amplitude and
spatial distribution across MEG sensors caused by the beat-to-beat change in heart position
within the chest due to breathing. Responsible for some of the morphological variability that
motivates shape-correlation classification of cardiac events.

---

## MRI Pitfalls for Epilepsy Datasets

**Pitfall 1 — BCG mistaken for epileptic activity in EEG-fMRI:**
The BCG artifact in EEG-fMRI has a broad waveform with frontocentral maximum that can be
mistaken for slow wave activity or even postictal slowing in epilepsy patients. If BCG removal
is incomplete, residual BCG components may be incorrectly interpreted as genuine neural signals
and included in the IED detection used to model hemodynamic response functions. This directly
contaminates the primary outcome variable of EEG-fMRI epilepsy studies.

**Pitfall 2 — MHD T-wave enhancement at 3T obscuring QRS detection:**
In some subjects at 3T, the MHD effect enhances the T-wave of the ECG to amplitudes exceeding
the R-peak. Automated QRS detection algorithms that use amplitude thresholding may detect T-wave
peaks as "heartbeats," producing doubled event counts and misaligned BCG removal epochs. Visual
verification of detected cardiac event timing against the raw ECG trace (as demonstrated in
Tutorial 12's Step 1) is essential in this context.

**Pitfall 3 — Gradient artifact residuals contaminating blink detection:**
If gradient artifact removal (AAS) is incomplete before running blink detection in EEG-fMRI,
residual gradient artifact transients — which have sharp onset and offset — can be
misidentified as blinks or eye movements by the threshold-based blink detector. This produces
false blink events at MRI slice acquisition times rather than at genuine blink occurrences,
completely corrupting the subsequent SSP or ICA cleaning step.

**Pitfall 4 — HPI movement threshold and FreeSurfer surface accuracy:**
When movement events detected by the HPI system are used to exclude data segments, the choice of
movement threshold determines both the amount of data retained and the accuracy of the BEM head
model for the retained data. An overly permissive threshold (e.g., 10 mm) retains more data but
allows segments with substantial head-to-sensor geometry errors to contribute to source
estimates. In epilepsy MEG, where source localization guides surgical planning, permissive
movement thresholds can produce apparent source shifts that are purely artifactual, not
reflecting genuine differences in epileptogenic zone location.

**Pitfall 5 — Non-MRI-compatible ECG leads used in simultaneous recording:**
A ferromagnetic ECG lead inside an MRI scanner will experience force from the static B0 field
and induced voltages from gradient switching. Beyond the artifact implications (the ECG signal
will be unusable for heartbeat detection), this poses a patient safety risk through
lead heating from RF absorption and possible lead displacement from magnetic force.
[EXPERT NOTE: This is a patient safety issue, not merely a data quality issue. All hardware used
in simultaneous EEG-fMRI must be explicitly certified as MRI-compatible at the relevant field
strength by the manufacturer.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
CT and MRI interpretation for clinical decisions must be performed by qualified specialists.

MRI-DTI ENRICHMENT: docs/processed/tutorial-artifactsdetect-mri-enriched.md
