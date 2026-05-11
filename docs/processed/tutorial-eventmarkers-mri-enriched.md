---
agent: mri-dti-expert
source_tutorial: eventmarkers
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 7 — Event Markers

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.

---

## Structural Neuroimaging Context

Tutorial 7 covers event markers — the time-stamped labels that define experimental conditions,
artifact epochs, and clinical annotations within a continuous recording. From a structural
neuroimaging perspective, event markers are the critical synchronization bridge between brain
electrophysiology and imaging modalities that operate on slower timescales (fMRI, PET) or that
require physical synchronization signals (MRI gradient pulses, slice-acquisition triggers).

The three major structural/multimodal imaging contexts in which event markers become central
are:

1. **Simultaneous EEG-fMRI**: gradient artifact markers must be recorded so that MRI
   acquisition cycles can be identified and removed from the EEG signal; BOLD response
   timing is anchored to event onset times.
2. **MRI-synchronized EEG or MEG acquisition**: precise trigger alignment between the MRI
   scanner clock and the recording system clock determines whether source localization
   using the structural MRI will be spatially accurate.
3. **SEEG with post-implantation CT/MRI**: electrode contact localization depends on the
   same event marking infrastructure to identify stimulation pulses and seizure onsets
   relative to specific anatomical locations derived from CT-MRI coregistration.

Understanding the event marker system in depth is therefore prerequisite to any analysis
pipeline that fuses electrophysiology with structural neuroimaging.

---

## Step-by-Step Expert Notes

### Step 1: Lists of Events — Exploring Existing Markers

**Neuroimaging perspective:**
In a pure MEG or scalp-EEG paradigm the event list is populated by stimulus-computer
trigger pulses arriving on a digital stim channel. In simultaneous EEG-fMRI, this same
event list will also contain MRI-generated markers:

- **Volume triggers**: one marker per whole-brain volume acquisition (TR repetition time,
  typically 1500–3000 ms for standard fMRI). These are injected by the MRI scanner into
  the EEG amplifier's digital input or trigger channel.
- **Slice triggers**: one marker per slice acquisition within each volume (faster, often
  used for more precise gradient artifact template construction). Slice timing is critical
  when applying slice-timing correction to fMRI data.
- **Gradient artifact envelope markers**: some acquisition setups place markers at the
  start and end of each gradient pulse train to define the contaminated window.

[EXPERT NOTE: In a standard EEG-fMRI dataset, the event list will be dominated by MRI
trigger markers — at TR=2s over a 10-minute scan, approximately 300 volume markers will
appear. The MEG tutorial dataset (AEF#01) used here does not include such MRI markers, but
the infrastructure for reading and interpreting them is identical.]

When reviewing the event list in any multimodal dataset, the neuroimager must first
distinguish between:
- Experimental condition markers (standard, deviant, button) — define analysis epochs
- Physiological markers (cardiac, respiratory triggers) — used for artifact modeling
- MRI acquisition markers (volume, slice) — used for gradient artifact removal and
  hemodynamic response alignment
- Artifact markers added manually (BAD segments) — define exclusion windows

**Common mistakes:**
Beginners often assume all events in an EEG-fMRI dataset are stimulus triggers and ignore
the MRI volume markers. This leads to incorrect epoch counts and missed artifact windows.
In Brainstorm, every event group in the left panel is equally visible; the naming
convention (e.g., "volume", "slice", "gradient_on", "gradient_off") must be established
by the acquisition laboratory and documented clearly.

**CT/MRI-specific considerations:**
The stim channel in MEG systems (CTF, Elekta/MEGIN, BTi) carries discrete trigger bits
that correspond to event codes. In EEG-fMRI systems, the MRI scanner sends a 5V TTL pulse
to the EEG amplifier at the start of each TR. This pulse appears as a rising edge on the
trigger channel and must be detected automatically using `File > Read events from channel`
or `File > Detect analog triggers`.

[UNCERTAIN: The exact menu path in Brainstorm for detecting MRI volume triggers from an
analog channel may vary between Brainstorm versions; verify in the current release.]

**Epilepsy structural imaging connection:**
In presurgical epilepsy evaluation, the same event list interface is used to navigate
seizure onsets and interictal discharges during long-term video-EEG monitoring. Ictal
onset times annotated here are later correlated with the SEEG electrode contact coordinates
(derived from CT-MRI coregistration) to construct the seizure onset zone map.

---

### Step 2: Adding Events

**Neuroimaging perspective:**
Manual event addition in the context of structural neuroimaging serves several specific
purposes beyond experimental paradigm annotation:

1. **MRI artifact onset/offset marking**: In EEG-fMRI, if the automated trigger detection
   misses a volume trigger (e.g., due to amplifier saturation from gradient noise), the
   analyst must manually add the missing marker at the correct interpolated time. Missed
   volume markers lead to an incomplete gradient artifact average template, leaving residual
   MRI artifact in the cleaned EEG.

2. **SEEG stimulation pulse marking**: During intracranial stimulation mapping (cortico-
   cortical evoked potentials, CCEP), biphasic electrical pulses are delivered through SEEG
   electrode pairs. These pulses must be marked as events. The anatomical identity of the
   stimulated contact (derived from CT-MRI coregistration) becomes the "source" label in
   the CCEP analysis. Incorrect event marking at this stage propagates directly to errors in
   the structural connectivity inference.

3. **MRI scanner anomaly flagging**: Occasionally an MRI volume is acquired with a failed
   slice (due to motion exceeding the volume gating threshold, or a field of view shift).
   The corresponding EEG segment must be manually flagged so that the gradient artifact
   template built from that volume is not used in artifact subtraction.

**Common mistakes:**
In high-density EEG-fMRI data streams, clicking on the waveform to add a marker at a
visually estimated time can introduce timing errors of several milliseconds — acceptable for
fMRI (where hemodynamic response resolution is ~1s) but unacceptable for event-related
potential (ERP) analyses requiring sub-millisecond precision. Use the `Events > Add time
offset` function to correct systematic timing offsets after identifying the true pulse onset
from the trigger channel.

[EXPERT NOTE: The event time storage formula t_stored = round(t * sfreq) / sfreq means that
at sfreq=600 Hz (common for MEG), the minimum quantization is 1.67 ms. At sfreq=5000 Hz
(used in some EEG-fMRI setups to faithfully sample gradient artifact waveforms), quantization
is 0.2 ms. The sampling rate of the acquisition directly determines achievable event timing
precision — this is why EEG-fMRI systems are typically acquired at high sampling rates despite
the increased data volume.]

**Tractography notes:**
Not directly applicable at this step, but note that for tractography-guided SEEG implantation
studies, the stimulation events added here define the CCEP responses used to infer structural
connectivity between electrode pairs. The anatomical labels on those electrode pairs come from
the DTI or T1-based parcellation registered to the post-implantation CT.

---

### Step 3: Extended Events

**Neuroimaging perspective:**
Extended events are the canonical representation for MRI acquisition epochs in simultaneous
EEG-fMRI:

- **Gradient artifact window**: The MRI gradient switching window (typically 20–50 ms per
  slice in EPI sequences, though this varies considerably by scanner model and sequence)
  is ideally represented as an extended event, not a point event, because the contamination
  spans a duration that must be template-subtracted or interpolated in the EEG signal.
  [UNCERTAIN: Exact gradient artifact duration is highly sequence- and scanner-dependent;
  values cited here are illustrative approximations for standard 3T EPI sequences.]

- **fMRI acquisition volume**: The entire TR window (e.g., 2000 ms) can be represented as
  an extended event to explicitly delineate the temporal correspondence between a BOLD
  volume and the underlying EEG epoch.

- **Ictal event duration**: From the structural imaging perspective, ictal event duration
  is critically important because prolonged seizures (status epilepticus, seizures >5 min)
  can produce diffusion restriction visible on DWI sequences acquired post-ictally, and
  T2/FLAIR signal increase in the affected cortex. These transient MRI changes can mimic
  structural lesions and must be correlated with event marker timestamps to distinguish
  peri-ictal MRI changes from true structural pathology.

  [EXPERT NOTE: Post-ictal DWI changes are typically most prominent 24–48 hours after
  prolonged seizures and resolve over days to weeks. FreeSurfer cortical thickness analysis
  performed on MRI acquired during this window may show spurious thinning in affected
  regions. The event marker timestamps from the monitoring study are essential for
  documenting how recently a seizure occurred relative to the structural MRI acquisition.]

**Common mistakes:**
Using simple (point) events instead of extended events for gradient artifact marking means
that the artifact template window must be reconstructed from a fixed offset and duration
relative to each point marker — this works if the acquisition geometry is perfectly regular,
but fails if TR jitter exists (common in cardiac-gated fMRI). Extended events with accurate
start/end times are more robust.

**CT/MRI-specific considerations:**
In MRI-guided SEEG studies (robot-assisted implantation using pre-operative MRI/CT fusion),
the trajectory planning uses the anatomical MRI to define safe insertion paths. Events
marking stimulation and seizure activity in the subsequent monitoring recordings are
georeferenced to those trajectories via the CT-MRI coregistration. The temporal precision
of extended events (accurate start and end times) directly determines the quality of
spatiotemporal seizure propagation maps derived from the implantation.

---

### Step 4: Bad Segments

**Neuroimaging perspective:**
In EEG-fMRI, the BAD segment system serves an additional function beyond the standard
artifact rejection purpose: it must handle MRI-specific artifact types that are qualitatively
different from standard electromagnetic contamination.

**MRI artifact types requiring BAD marking:**

1. **Gradient artifact (GA)**: Produced by rapidly switching magnetic field gradients.
   Amplitude can reach tens of millivolts — orders of magnitude larger than neural signals.
   In principle, GA is removed by average artifact subtraction (AAS, Allen et al. 2000
   [CITATION NEEDED: verify Allen 2000 publication details]) or optimal basis set (OBS)
   methods. However, volumes where motion degrades GA regularity leave residual artifact
   that is best marked BAD.

2. **Ballistocardiogram (BCG) artifact**: Produced by pulsatile motion of scalp electrodes
   in the static magnetic field (B0). Amplitude ~100–200 µV; waveform resembles a QRS
   complex delayed ~200 ms after the cardiac R-peak. BCG is reduced by ICA, but residual
   BCG artifact in segments with arrhythmia or high pulse pressure is best marked BAD.
   [UNCERTAIN: BCG amplitude values vary substantially with field strength, electrode
   placement, and subject cardiovascular physiology; values cited are approximate.]

3. **RF pulse artifact**: Radiofrequency excitation pulses produce brief broadband
   contamination. In standard EPI sequences these are concurrent with gradient artifacts
   and handled together; in MR-conditional EEG systems the RF filtering is done in hardware.

4. **Head motion volumes**: fMRI volumes with framewise displacement >0.5 mm (Power et al.
   2012 threshold [CITATION NEEDED: verify]) should have the corresponding EEG segment
   flagged BAD because: (a) the BOLD signal in that volume is motion-corrupted and will
   produce spurious event-related BOLD responses, and (b) motion changes the GA waveform
   geometry, leaving residual artifact that contaminates the EEG even after AAS removal.

[EXPERT NOTE: A recommended workflow for EEG-fMRI preprocessing is: (1) mark MRI volume
triggers as simple events; (2) perform gradient artifact subtraction; (3) compute head
motion parameters from fMRI realignment; (4) mark high-motion volumes as BAD extended
events in Brainstorm, synchronized by volume trigger timestamps; (5) proceed with ICA for
BCG removal. Steps 3–4 require cross-software data transfer between the fMRI preprocessing
software (SPM, FSL) and Brainstorm.]

**Epilepsy structural imaging connection:**
For presurgical patients undergoing simultaneous EEG-fMRI to map the BOLD correlates of
interictal epileptiform discharges (IEDs), the BAD segment workflow interacts with the
spike-marking workflow. IED markers (simple events on specific channels) and MRI gradient
artifact BAD segments must coexist in the event list. The analysis then correlates IED
timing with BOLD changes in regions defined by the structural parcellation (Desikan-Killiany
or Destrieux atlas), making the accuracy of both the event marking and the T1 segmentation
equally critical for valid results.

---

### Step 5: Channel Events

**Neuroimaging perspective:**
Channel events are structurally significant because they create an explicit link between
a time-stamped electrophysiological phenomenon and a specific electrode — and in SEEG, each
electrode contact has an anatomical address derived from CT-MRI coregistration.

**The channel event to anatomy chain:**

```
Channel event marker (e.g., "spike" on contact "A04")
    ↓
sFile.events.channels field: stores electrode contact name
    ↓
Channel file: maps contact name to 3D MNI coordinates
    ↓
CT-MRI coregistration: MNI coordinates from post-implant CT registered to pre-surgical MRI
    ↓
FreeSurfer parcellation: anatomical label (e.g., left hippocampus, right insula)
    ↓
Structural connectivity: tract density between labeled regions (from DTI tractography)
```

At each step in this chain, errors compound. A channel event marked on the wrong contact
name propagates an incorrect anatomical address through all downstream analyses. This is
particularly problematic in SEEG because:

- Contact naming conventions vary across centers (A01 vs A1 vs LA1)
- Contacts close to gray/white matter boundaries may be ambiguous
- Contacts near the seizure onset zone may have high impedance, producing different
  signal characteristics

[EXPERT NOTE: When reviewing SEEG channel events, always cross-reference the contact name
against the CT-MRI coregistration result. A discharge marked on a contact that the
coregistration places in white matter rather than gray matter should trigger verification
of both the coregistration accuracy and the contact labeling. MRI artifacts near metal
implants (susceptibility artifact from electrode shafts) can locally distort T1/T2 anatomy
and reduce coregistration precision for contacts nearest the shaft entry point.]

**CT/MRI-specific considerations:**
Post-implantation CT for SEEG contact localization ideally has isotropic voxel size ≤1 mm
to resolve individual contact positions (contact spacing is typically 3.5 mm center-to-
center on standard SEEG electrodes). Thicker slices introduce partial volume effects that
reduce localization precision beyond the diameter of individual contacts (~0.8 mm for
standard DIXI/ALCIS electrodes [UNCERTAIN: verify current DIXI electrode specifications]).
The CT-MRI rigid-body registration (6 degrees of freedom: 3 translations + 3 rotations)
is appropriate because the skull is rigid, but brain shift relative to the skull can occur
peri-operatively and is not corrected by rigid registration. Brain shift is typically
small (<5 mm) but may be relevant for superficial contacts.

**Tractography notes:**
Channel events on specific SEEG contacts define the "seed" regions for patient-specific
tractography analyses of the epileptic network. For example, contacts where seizures begin
(ictal onset zone, marked as channel events) can serve as tractography seed regions to map
the white matter pathways most likely to support seizure propagation. This analysis requires:
(a) accurate contact localization from CT-MRI coregistration; (b) DWI acquisition (ideally
multi-shell with b ≥ 1000 s/mm² for CSD, or standard DTI with b = 1000 s/mm²); (c)
tractography parameters selected for the anatomy of interest (not universally optimal —
[EXPERT NOTE: seed region size, step length, angular threshold, and FOD amplitude cutoff
all interact and must be adjusted per dataset and anatomical region of interest]).

---

### Step 6: Custom Keyboard Shortcuts

**Neuroimaging perspective:**
The full-page mode (30-second annotation blocks with automatic advance) maps directly onto
the standard sleep staging epoch duration used in polysomnography and clinical sleep EEG.
From an MRI perspective, sleep staging annotations become relevant when:

1. **Sleep fMRI**: Some research groups acquire simultaneous EEG-fMRI during natural sleep
   to study default mode network deactivation, memory consolidation networks, and slow-wave
   sleep BOLD correlates. The full-page shortcut enables rapid staging of the EEG record,
   with stage labels then used to sort fMRI volumes by sleep stage for separate GLM analyses.
   The structural MRI (T1w, FreeSurfer parcellation) provides the anatomical reference for
   these BOLD analyses.

2. **Epilepsy sleep monitoring**: Seizure frequency and IED rate are strongly modulated by
   sleep stage. In presurgical evaluation, the ratio of IEDs during sleep versus wakefulness
   in specific SEEG contacts (identified anatomically via CT-MRI coregistration) can inform
   the epileptogenic network model. Rapid keyboard-shortcut-based sleep staging followed by
   channel-specific spike counting combines the event marking infrastructure from this
   tutorial with the anatomical infrastructure from the CT-MRI coregistration workflow.

**Common mistakes:**
Using full-page mode when the recording has variable-duration events (ictal activity,
post-ictal suppression) that do not fit neatly into 30-second windows causes misclassification
at epoch boundaries. This is analogous to the slice-timing problem in fMRI: discrete binning
of continuous physiological states introduces classification errors at state transitions.

---

### Step 7: Saving Modifications

**Neuroimaging perspective:**
The non-destructive annotation principle — modifications saved to the database link
(data_0raw_*.mat), never to the original raw file — has specific implications for multimodal
neuroimaging pipelines:

1. **Provenance for multimodal fusion**: When event markers are later used to define epochs
   for source localization on a BEM head model derived from the FreeSurfer T1 segmentation,
   the entire chain of provenance — from the original raw recording, through the event
   annotations, to the head model and source analysis — must be traceable. Brainstorm's
   non-destructive approach ensures the original data is always recoverable, which is
   essential for clinical research reproducibility.

2. **Synchronization with fMRI preprocessing**: In EEG-fMRI studies, the MRI gradient
   artifact markers saved in the Brainstorm link file must be consistent with the volume
   timing used in the SPM/FSL fMRI preprocessing pipeline. Any timing offset introduced
   between the EEG system clock and the MRI scanner clock — even a few milliseconds per
   TR — accumulates over the session and can produce a temporal drift between the EEG event
   timeline and the fMRI volume timeline. The `Events > Add time offset` function provides
   a manual correction pathway, but accurate offline correction requires knowledge of the
   clock drift measured from the trigger channel.

   [EXPERT NOTE: Clock drift between EEG amplifier and MRI scanner is typically <1 ms/min
   for modern MR-conditional EEG systems with hardware synchronization, but can be much
   larger for systems relying on software timestamps. At TR=2s over 60 minutes, even 0.5
   ms/min drift produces 30 ms of cumulative offset — negligible for fMRI BOLD (resolution
   ~1–2s) but potentially significant for EEG phase-locking analyses.
   [UNCERTAIN: Specific drift values vary by manufacturer and system generation; verify with
   equipment documentation.]]

3. **Interoperability with BIDS**: BIDS (Brain Imaging Data Structure) stores events in
   tab-separated _events.tsv files. FreeSurfer outputs, MRI NIFTI files, and EEG/SEEG
   recordings from iEEG-BIDS all live in the same directory structure. Brainstorm's
   `File > Export all events` and HED tag export functions provide a pathway to generate
   BIDS-compatible event files from the annotations created in this tutorial. This is
   important for data sharing of multimodal epilepsy datasets that include both structural
   MRI and intracranial recordings.

---

## Key Structural Imaging Concepts Introduced

**MRI gradient artifact (GA)**: High-amplitude artifact (tens of mV) in EEG recordings
acquired simultaneously with fMRI, produced by rapidly switching magnetic field gradients
in the MRI scanner. GA waveform is time-locked to the MRI slice acquisition sequence and
is reduced by average artifact subtraction (AAS) or optimal basis set (OBS) methods.
Residual GA after subtraction is best marked as BAD using the extended event infrastructure
from this tutorial.

**Ballistocardiogram (BCG) artifact**: Pulsatile motion artifact in EEG-fMRI caused by
cardiac-driven scalp motion in the static B0 field. Resembles a delayed, distorted QRS
complex. Reduced by ICA applied after GA removal. Residual BCG in arrhythmic segments
should be BAD-marked.

**MRI volume trigger**: A TTL pulse sent by the MRI scanner to the EEG amplifier at the
onset of each whole-brain volume acquisition, appearing as a simple event on the trigger
channel. Defines the temporal grid for gradient artifact template averaging and for
aligning EEG event timing to fMRI BOLD volumes.

**Slice timing**: Within each MRI volume, individual slices are acquired sequentially (or
in an interleaved order). Slice triggers define when each slice is acquired. Relevant for
high-temporal-resolution EEG-fMRI analyses where subsecond timing of BOLD responses is
investigated. [UNCERTAIN: Brainstorm's handling of slice-level trigger markers for
EEG-fMRI is not documented in the tutorial source; verify in Brainstorm EEG-fMRI
documentation.]

**CT-MRI coregistration**: Rigid-body (6 DOF) registration of post-implantation CT to
pre-surgical structural MRI T1w volume. Provides the anatomical address (brain region,
parcellation label) for each SEEG electrode contact, enabling the translation of channel
event markers into anatomically labeled electrophysiological events.

**CCEP (Cortico-Cortical Evoked Potential)**: Single-pulse or paired-pulse electrical
stimulation delivered through SEEG electrode contacts, with responses recorded on other
contacts. CCEP responses are event-marker-triggered averages. The stimulating contact's
anatomical location (from CT-MRI coregistration) defines the structural source of the
evoked response, enabling effective connectivity mapping within the structural white matter
network.

**BOLD-IED correlation (EEG-fMRI spike-fMRI)**: Analysis correlating interictal
epileptiform discharge (IED) event markers with BOLD signal changes in fMRI. IEDs are
marked as channel events on specific SEEG or scalp EEG channels; their timing is used as
regressors in a GLM applied to the fMRI time series. BOLD increases and decreases identify
areas of ictal network involvement that may not be visible on standard structural MRI.

**Non-destructive annotation**: Brainstorm design principle ensuring all modifications
(events, bad channel flags, spatial filters) are stored in the database link file
(data_0raw_*.mat) rather than the original raw recording, preserving data integrity and
enabling full provenance tracking essential for multimodal clinical research.

**HED (Hierarchical Event Descriptors)**: Standardized vocabulary for machine-readable
event annotation. In multimodal datasets, HED tags can distinguish MRI acquisition events,
experimental stimuli, physiological markers, and clinical annotations within a single
event structure, enabling automated, interoperable analysis pipelines. JSON HED sidecar
format is compatible with BIDS event annotation.

---

## MRI Pitfalls for Epilepsy Datasets

**Peri-ictal MRI changes mistaken for structural lesions:**
Seizures — particularly prolonged seizures or status epilepticus — can produce transient
DWI restriction, FLAIR signal increase, and cortical swelling that closely mimics structural
lesions (FCD, cortical infarction) on post-ictal MRI. The event marker timestamps from the
seizure monitoring recording are the only objective evidence of seizure recency. Always
document the time interval between the last marked seizure and the MRI acquisition.
[EXPERT NOTE: If FreeSurfer recon-all is run on MRI acquired within 48–72 hours of a
prolonged seizure, cortical thickness measurements in the peri-ictal region may be
artifactually abnormal. Re-acquisition of structural MRI after seizure resolution (2–4 weeks
post-ictal) is strongly recommended for presurgical structural analysis.]

**Clock drift between EEG and MRI systems:**
Even small clock offsets (a few milliseconds per minute) compound over long fMRI sessions.
If uncorrected, BOLD-IED correlations will be spatially displaced relative to the true
epileptic focus. Verify hardware synchronization between EEG amplifier and MRI scanner
before acquisition; apply `Events > Add time offset` correction post-hoc if drift is
measurable from the trigger channel.

**Missing gradient artifact markers:**
If MRI volume triggers are missing from the event list (e.g., due to trigger cable
disconnection, amplifier saturation, or software crash), the gradient artifact subtraction
will be incomplete, leaving high-amplitude artifact in the EEG. This artifact can mimic
high-amplitude epileptiform activity in the theta/alpha range and lead to false spike
detections. Always verify the trigger event count equals the expected number of MRI volumes
(total scan time / TR) before proceeding with any EEG preprocessing.

**Coregistration failure near electrode shafts:**
Metal SEEG electrode shafts produce susceptibility artifacts on T1w and T2w MRI (signal
dropout, local distortion) that can reduce the accuracy of rigid-body CT-MRI coregistration
near the insertion point. Contacts in the deep mesial structures (hippocampus, amygdala,
insula) are less affected; contacts near the superficial entry points may have position
errors of 2–5 mm. Channel events marked on contacts in these high-artifact zones should be
interpreted with caution regarding their anatomical localization.

**Electrode contact naming inconsistencies:**
Channel events are stored with contact names as strings (sFile.events.channels). If the
electrode naming convention in the channel file does not exactly match the naming used
during event annotation (e.g., "A04" vs "A4"), the channel event will lose its anatomical
link. Enforce consistent naming conventions across the channel file, the CT-MRI
coregistration software output, and the event annotation step.

**BIDS interoperability gaps:**
[CONTENT GAP: Brainstorm's specific workflow for exporting event markers to BIDS-compatible
_events.tsv format, including HED tag export for iEEG-BIDS datasets, is not fully
documented in the tutorial source. Verify current Brainstorm BIDS export capabilities.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
CT and MRI for clinical decision-making in epilepsy surgery planning must be performed
and interpreted by qualified neuroradiologists and neurosurgeons in a clinical setting.
