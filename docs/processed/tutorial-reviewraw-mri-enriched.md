---
agent: mri-dti-expert
source_tutorial: reviewraw
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 5 — Review Continuous Recordings

## Structural Neuroimaging Context

Tutorial 5 is primarily a signal-review tutorial focused on MEG and EEG time-series visualization
in Brainstorm. Its direct interaction with structural MRI is limited, but the tutorial sits within
a pipeline that is deeply anatomically grounded. The recording being reviewed is an auditory evoked
field (AEF) dataset acquired on a CTF MEG system. Several structural neuroimaging concepts are
implicitly engaged:

1. The anatomical context of MEG sensor locations relative to the reconstructed cortical surface
   (imported in Tutorial 2) informs which sensors capture signals from which brain regions, and
   therefore which montage to inspect for a given clinical or research question.

2. CTF MEG systems are housed in magnetically shielded rooms (MSR) whose design directly follows
   from MRI physics principles regarding magnetic field containment. Familiarity with MRI
   scanner room infrastructure helps interpret MEG environmental noise.

3. Head-position monitoring channels (HLU, FitErr) in the CTF dataset track skull position
   relative to sensor array — a structural-imaging-adjacent problem because accurate
   source reconstruction requires the co-registration between cortical surface (from MRI)
   and the actual head position during MEG acquisition.

4. Visualization filters at gamma frequencies are directly relevant to high-frequency oscillation
   (HFO) research in epilepsy, where the structural substrate (hippocampal sclerosis,
   focal cortical dysplasia) shapes HFO expression.

---

## Step-by-Step Expert Notes

### Step 1: Open the Recordings

**Neuroimaging perspective:**
Opening a "Link to Raw File" rather than copying the raw data is analogous to a common pattern
in structural MRI pipelines: FreeSurfer's `recon-all` produces outputs that are referenced by
downstream tools without duplication. Brainstorm's link strategy preserves disk space, which
matters because CTF `.ds` directories can reach several gigabytes for long recordings, while
MRI DICOM archives for a single subject can reach 2–5 GB. The `.mat` link file stores header
metadata (channel locations, sampling rate, trigger times) extracted at import — exactly as a
NIfTI sidecar `.json` stores MRI acquisition parameters in BIDS format.

**Common mistakes:**
Researchers accustomed to MRI workflows sometimes expect Brainstorm to copy the raw data into
the database folder. When the source `.ds` directory is moved or renamed after linking, all
linked files become invalid — a problem structurally identical to breaking symlinks in a
FreeSurfer `subjects/` directory.

**CT/MRI-specific considerations:**
Not directly applicable to this step, but the channel file loaded alongside this raw recording
(from Tutorial 4) contains digitized head-shape points and sensor positions that were acquired
with a Polhemus 3D digitizer immediately before or after the MEG session. These points are
the bridge between the MEG sensor frame and the MRI anatomical frame — the co-registration
problem that makes accurate source modeling possible.

**Epilepsy structural imaging connection:**
In epilepsy MEG studies, the first step of reviewing a recording should always include
confirming that the subject's anatomy (cortical surface, parcellation) was correctly imported
before opening raw data. Source localization of interictal epileptiform discharges (IEDs)
identified during raw review will be meaningless if the anatomical registration is incorrect.

---

### Step 2: Navigate in Time

**Neuroimaging perspective:**
Time navigation in MEG/EEG is conceptually analogous to slice navigation in volumetric MRI:
just as an MRI viewer steps through axial/coronal/sagittal slices, the MEG viewer steps through
time windows. The critical difference is that MEG data dimensionality is
sensors x time (typically 274 x N_samples), while MRI data is voxels x 1 (a single volume per
acquisition). Long-duration epilepsy MEG recordings (1–3 hours) present the same data-management
challenges as whole-brain diffusion MRI datasets with many gradient directions.

**Common mistakes:**
In clinical epilepsy MEG reviews, reviewers sometimes navigate only through the first 30 minutes
of a recording, missing late-session interictal spikes that may be more numerous after the subject
relaxes. This is an analogue of reviewing only a subset of MRI slices during lesion detection.

**Epilepsy structural imaging connection:**
Efficient time navigation is the prerequisite for IED marking, which is the prerequisite for
MEG source localization of the irritative zone. The accuracy of that localization depends on
the quality of the co-registered MRI anatomy — therefore slow or incomplete time review
propagates errors all the way to surgical planning.

---

### Step 3: Switch Epoched/Continuous Mode

**Neuroimaging perspective:**
The CTF system's practice of storing continuous data as fixed-length (1 s) epochs is a hardware
legacy rooted in the system's real-time processing architecture. This is not related to MRI
acquisition directly, but the concept of "epoch boundaries creating artificial discontinuities"
has a structural MRI parallel: some older MRI scanners stored k-space data in fixed-size
acquisition blocks, and reconstruction artifacts appeared at block boundaries if not handled
correctly. In both cases, the solution is to reassemble the continuous representation before
downstream analysis.

**Common mistakes:**
A frequent error in multi-file MEG studies is switching only the first file to continuous mode.
All session files (AEF#01, AEF#02, Noise) must be switched. In MRI terms, this is analogous
to running FreeSurfer bias-field correction on only the first of several T1w runs acquired in
the same session.

**Epilepsy structural imaging connection:**
For ictal MEG recordings, events often begin in one epoch and end in a later epoch. Failing to
switch to continuous mode before event marking will fragment the ictal discharge across epoch
boundaries, producing false onset and offset times that corrupt source localization accuracy.

---

### Step 4: Select Display Mode (Butterfly / Column)

**Neuroimaging perspective:**
The butterfly display is a global overview tool analogous to a maximum intensity projection (MIP)
in MRI: it collapses multiple dimensions (sensors) into a single overlay to reveal the
envelope of activity. The column display is analogous to a multi-slice display in MRI: each
channel (slice) is shown separately at a fixed vertical offset. Neither display mode processes
the underlying signal — they are purely visualization transformations.

**Common mistakes:**
Attempting to identify electrode-specific signals in butterfly mode with 274 MEG sensors is as
uninformative as reading clinical pathology from an MIP without viewing individual slices.
Butterfly mode is useful for detecting global outliers (a single noisy sensor will produce
a trace that extends far beyond the signal envelope), but individual channel inspection
requires column mode with an appropriate montage.

**Epilepsy structural imaging connection:**
In epilepsy MEG, butterfly mode over left-temporal sensors (CTF LT montage) can reveal whether
an interictal discharge has a focal or diffuse field distribution — information that will later
be used to determine whether dipole source modeling or distributed source modeling is more
appropriate for that patient's anatomy.

---

### Step 5: Montage Selection

**Neuroimaging perspective:**
MEG montages (e.g., CTF LT = Left Temporal, CTF RF = Right Frontal) are defined by the
physical proximity of sensors to underlying cortical regions. This grouping is anatomically
grounded: it reflects the same parcellation logic used in FreeSurfer's Desikan-Killiany atlas,
where the cortex is divided into named gyral regions. When a reviewer selects the CTF LT
montage to look for left temporal epileptiform activity, they are implicitly applying an
anatomical prior derived from the structural MRI — specifically, the co-registration between
sensor positions and the patient's pial surface.

[EXPERT NOTE: In practice, the spatial correspondence between a CTF regional montage label and
the underlying anatomy depends on the specific subject's head size and shape, as well as the
quality of the MEG-MRI co-registration. Two subjects with the same sensor montage may have
different underlying cortical regions sampled. This is why source modeling on the individual
anatomy is more precise than sensor-space montage-based localization.]

**Common mistakes:**
Researchers working with MRI-negative epilepsy patients sometimes restrict their review to
temporal and frontal montages because those are the most common seizure-onset zones. This can
cause them to miss parietal, occipital, or insular discharges, which are less common but
clinically important and often associated with specific structural substrates (e.g., posterior
cortex dysplasias, periventricular heterotopia).

**CT/MRI-specific considerations:**
For patients with SEEG electrodes, the montage concept translates directly: each contact pair
in a bipolar SEEG montage samples a specific 1–3 mm cortical or subcortical segment, whose
anatomical label is determined by CT-MRI co-registration and atlas parcellation. The principles
of reviewing a regional montage in MEG and a depth electrode montage in SEEG are conceptually
identical, though the spatial resolution differs by approximately two orders of magnitude.

**Epilepsy structural imaging connection:**
Left temporal montage selection is the single most common initial review choice in temporal
lobe epilepsy MEG studies, reflecting the prevalence of mesial temporal sclerosis (hippocampal
sclerosis) as the most common cause of drug-resistant focal epilepsy. Hippocampal sclerosis
is visible on T2w and FLAIR MRI as T2 hyperintensity and volume loss in the hippocampus.
[UNCERTAIN: The specific CTF regional montage labels (LT, RF, etc.) are CTF-proprietary
groupings; their exact anatomical coverage may vary with MEG system configuration and has
not been independently validated against FreeSurfer parcellations in the tutorial source.]

---

### Step 6: Amplitude Scale Adjustment

**Neuroimaging perspective:**
DC offset removal in MEG time series is conceptually analogous to bias-field correction in MRI.
Both represent low-frequency, spatially (or temporally) smooth non-neural signals that corrupt
the signal of interest:
- MRI bias field: spatially smooth intensity non-uniformity from B1 field inhomogeneity,
  corrected by FreeSurfer's `mri_nu_correct` (N3/N4 algorithm) during `recon-all`.
- MEG DC offset: temporally smooth mean offset from SQUID amplifier drift or sensor
  coupling, removed by subtracting the windowed mean.

In both cases, the correction is an approximation that assumes the confound is much slower
than the signal of interest — a valid assumption for MEG neural signals (>1 Hz) relative to
amplifier drift, and for MRI tissue contrast relative to B1 spatial variation.

[EXPERT NOTE: DC offset removal in Brainstorm is window-dependent: the subtracted value
changes with each new time window displayed. This means that the displayed amplitude of a
signal at the same time point will differ depending on which window is currently shown. This
is a display-only effect and does not affect the raw data, but it can create confusion when
comparing apparent amplitudes across different display windows — particularly relevant for
comparing interictal spike amplitudes across a recording session.]

**Common mistakes:**
Leaving auto-scale enabled while scrolling through MEG data is particularly problematic in
epilepsy recordings because ictal or IED segments have much higher amplitudes than background
activity. Auto-scaling will compress the background display to accommodate the spike amplitude,
making the baseline appear flat and potentially hiding subtle low-amplitude activity. This is
analogous to windowing a brain MRI with a window that encompasses both bone and soft tissue —
the soft tissue contrast is lost.

**CT/MRI-specific considerations:**
CTF compensation (3rd-order gradient noise cancellation) should be applied before inspecting
amplitudes. Without it, environmental magnetic noise from outside the MSR can dominate the
signal envelope and mask neural activity, producing apparent amplitude patterns that have
no anatomical substrate. Verifying that CTF compensation is enabled is as foundational
to MEG data quality as verifying that a T1w MRI was acquired with MPRAGE sequence parameters
appropriate for FreeSurfer segmentation (1 mm isotropic, adequate SNR).

**Epilepsy structural imaging connection:**
Standard clinical EEG amplitude conventions (7 µV/mm, 30 mm/s) were established for surface
EEG with skull and scalp attenuation. Intracranial SEEG amplitudes are typically 5–10x larger
than scalp EEG for the same underlying cortical source because the recording is at or within
the cortex, without attenuation by skull and scalp. MEG amplitudes are on the order of
50–500 fT for epileptiform discharges. These amplitude differences all trace back to the
structural anatomy separating electrode from source.

---

### Step 7: Set Axis Resolution

**Neuroimaging perspective:**
Setting a fixed axis resolution for reproducible MEG display is the signal-processing analogue
of acquiring MRI with fixed voxel size and field of view: it ensures that visual features
(spike morphology, oscillation frequency appearance) are consistently represented across subjects
and sessions. Just as a voxel size of 1 mm isotropic is the de facto standard for FreeSurfer
T1w input, a display resolution of 30 mm/s is the de facto standard for clinical EEG review.

[EXPERT NOTE: For MEG data, no universally accepted display resolution standard equivalent to
the clinical EEG 30 mm/s convention exists. Research groups vary in their display conventions.
This is a known inconsistency in the MEG epilepsy literature that complicates visual comparison
of published trace figures across research centers. [CITATION NEEDED: systematic comparison of
MEG display conventions in epilepsy MEG studies]]

**Epilepsy structural imaging connection:**
Reproducing clinical EEG display conventions in Brainstorm is particularly important when MEG
and EEG are recorded simultaneously (as is increasingly common in pre-surgical epilepsy
evaluation). The ability to compare MEG and EEG traces at matched resolution allows
clinicians to assess propagation patterns from deep (MEG-invisible) to superficial
(MEG-visible) generators — information that relates directly to the structural depth
of the epileptogenic zone on MRI.

---

### Step 8: Visualization Filters

**Neuroimaging perspective:**
Visualization filters in Brainstorm (high-pass, low-pass, notch) are the temporal-domain
equivalent of spatial frequency filtering in MRI post-processing (e.g., Gaussian smoothing
applied to cortical thickness maps in FreeSurfer group analyses). In both cases:
- The filter operates on the displayed data only, not the raw data on disk.
- Filter parameters affect what features are visible, without changing the underlying measurement.
- Inappropriate filter settings (too aggressive smoothing in MRI; too narrow bandpass in MEG)
  can obscure pathological features.

The notch filter at 50 or 60 Hz removes power-line interference, which enters MEG recordings
through electromagnetic coupling from building electrical systems. This is fundamentally a
scanner room shielding problem — the same type of interference that motivated the development
of radiofrequency (RF) shielding in MRI scanner rooms. Both MEG shielded rooms and MRI RF
cages use Faraday cage principles, though the frequency ranges they target differ by six orders
of magnitude (MEG targets DC–1000 Hz; MRI RF shields target 10–300 MHz at clinical field
strengths).

[EXPERT NOTE: The CTF MEG system uses a magnetically shielded room (MSR) with mu-metal
and aluminum layers to attenuate both DC/low-frequency magnetic fields (mu-metal, high
permeability) and high-frequency eddy-current-based interference (aluminum, high conductivity).
The 3rd-order gradient compensation (CTF compensation) further suppresses spatially uniform
environmental noise by using reference sensors outside the helmet. Despite this, 50/60 Hz
power-line noise commonly remains and requires a notch filter during review.
[UNCERTAIN: Specific CTF MSR attenuation specifications vary by installation; values cited
in vendor documentation may not reflect the specific room used in this tutorial dataset.]]

**CT/MRI-specific considerations:**
High-frequency oscillations (HFOs) in the ripple (80–250 Hz) and fast ripple (250–500 Hz)
bands are a research focus in epileptogenic zone localization. Visualization filters with
an 80 Hz high-pass cutoff can reveal HFOs in MEG data from patients with large cortical
generators (e.g., large FCD lesions or gyral-crest epileptogenic zones that produce detectable
extracranial magnetic fields). The structural substrate visible on MRI — lesion size,
cortical orientation (tangential vs. radial dipole), and depth — directly determines whether
HFOs at these frequencies will be detectable in MEG.

[EXPERT NOTE: MEG sensitivity to HFOs is substantially lower than intracranial EEG (SEEG/ECoG)
sensitivity. MEG HFO detection is limited to superficial, large, tangentially oriented sources.
For patients with deep or radially oriented epileptogenic zones (e.g., mesial temporal lobe,
straight gyri), SEEG remains the gold standard for HFO recording regardless of MEG filter
settings. [CITATION NEEDED: systematic comparison of MEG and SEEG HFO detection rates by
source depth and orientation]]

**Epilepsy structural imaging connection:**
Gamma-band filtering (30–80 Hz) during raw MEG review can reveal ictal fast activity that
is invisible in the broadband display. The structural anatomy of the epileptogenic zone
shapes its MEG expression: cortical dysplasias in sulcal fundus positions (radial sources)
produce strong MEG signals; those on gyral lips (tangential sources) may produce weaker or
more complex field patterns. Understanding the 3D anatomy from the MRI is essential context
for interpreting what the filtered MEG signal does or does not show.

---

### Head Localizing Unit (HLU) and FitErr Channels: Structural Imaging Context

These channels are unique to CTF MEG and have a direct structural imaging connection that the
tutorial does not explicitly develop.

**HLU channels** record the x, y, z displacement of three head-position coils (nasion, left
pre-auricular, right pre-auricular — the same three anatomical landmarks used to define the
MEG-MRI co-registration transform) relative to the MEG sensor array. Reviewing HLU channels
during raw data inspection serves two purposes:

1. **Head motion rejection:** Segments with large HLU excursions (typically >5 mm) indicate
   head movement that will reduce the accuracy of source localization on the co-registered
   anatomy. [UNCERTAIN: The 5 mm threshold is commonly cited in the MEG community but
   is not universally standardized — it is dataset- and analysis-dependent.]

2. **Co-registration validation:** The mean head position across the recording (computed from
   HLU channels) should match the digitized fiducial positions stored in the channel file.
   Systematic discrepancy indicates either a digitization error (incorrect identification of
   the anatomical landmarks on the subject's head) or that the subject's head moved
   significantly during recording. Either error will corrupt source localization even if
   the MRI anatomy is perfectly segmented.

**FitErr** (fitting error) reflects how well the head-position coil model fits the measured
magnetic field from those coils. Elevated FitErr (>5%) indicates that the coil positions
cannot be accurately reconstructed — either due to noisy coil signals, a coil detaching
from the scalp, or coil interaction with nearby metallic objects. This is structurally
relevant because it degrades the MEG-to-MRI registration accuracy.

[EXPERT NOTE: In pre-surgical epilepsy MEG studies, head motion is a significant confound
because patients may be sedated, uncomfortable, or seizing. Reviewing HLU channels before
any source analysis is a mandatory quality control step. MEG labs performing clinical
pre-surgical mapping typically reject or correct any data segment with >3–5 mm head
displacement from the mean position before dipole fitting or distributed source modeling.
[UNCERTAIN: Clinical-grade MEG labs may apply different thresholds depending on source
localization method and clinical protocol — consult local lab SOPs.]]

---

## Key Structural Imaging Concepts Introduced

**Magnetically Shielded Room (MSR):** A mu-metal and aluminum enclosure housing the MEG
scanner, designed to attenuate external magnetic interference. Uses the same Faraday cage
principles as MRI RF shielding, targeting the DC–1 kHz range rather than the RF range.
Critical infrastructure context for understanding residual noise in MEG recordings.

**MEG-MRI Co-registration:** The rigid-body (6 DOF) spatial transform aligning the MEG sensor
frame (defined by fiducial coil positions: nasion, LPA, RPA) to the subject's MRI anatomy
frame. This is the structural imaging prerequisite that makes MEG source localization
anatomically interpretable. Errors in this transform propagate directly to source localization
accuracy.

**Head Position Coils (HPC):** Small electromagnetic coils placed at anatomical landmarks on
the subject's head before MEG acquisition. Their positions define the MEG-to-head coordinate
frame and are the same landmarks used to co-register the MEG data to the MRI anatomy.
Reviewed via HLU and FitErr channels.

**CTF 3rd-Order Gradient Compensation:** Noise cancellation using reference sensors to suppress
spatially uniform environmental magnetic interference. The structural neuroimaging equivalent
would be retrospective motion correction in MRI — both suppress confounds that originate
outside the brain but contaminate the measurement.

**High-Frequency Oscillations (HFOs):** Gamma and ripple-band transient oscillations (80–500 Hz)
recorded in epileptic tissue. In MEG, detectable HFOs arise primarily from large, superficial,
tangentially oriented cortical generators. The structural substrate (FCD size, location,
orientation relative to MEG sensors) determines MEG HFO detectability; this is why
intracranial SEEG recording is required for small or deep epileptogenic zones.

**DC Offset in MEG:** A low-frequency baseline drift in SQUID-based MEG amplifiers, analogous
to MRI B1 bias field. Removed by windowed mean subtraction (display only) or high-pass
filtering (permanent). Does not reflect neural activity.

**Visualization Filter vs. Permanent Filter:** The distinction between a filter applied only
to the current display window (no data modification) and a filter permanently applied in
the processing pipeline (modifies stored data). Analogous to MRI display windowing (changes
appearance only) vs. MRI preprocessing (e.g., bias-field correction, changes stored voxel
values).

---

## MRI Pitfalls for Epilepsy Datasets

**MRI-negative epilepsy and MEG review strategy:**
In MRI-negative drug-resistant epilepsy (approximately 20–30% of surgical candidates),
there is no visible structural lesion to guide MEG review. Reviewers must rely on
electroclinical hypotheses and review all regional montages systematically rather than
focusing on a lesion-guided region. Missing subtle activity in a non-lesional case
during raw review is a direct cause of false-negative MEG source localization reports.

**Co-registration errors propagating to source analysis:**
If the MEG-MRI co-registration performed in Tutorial 4 (channel file import) contained
errors — misidentified fiducials, incorrect scaling, or wrong MRI imported — those errors
are invisible during raw recording review in Tutorial 5. However, they will corrupt all
subsequent source localization. Reviewing HLU channels and FitErr in Tutorial 5 is one
of the few opportunities to indirectly validate co-registration quality before reaching
source estimation steps.

**Skull-stripping failures affecting sensor proximity:**
FreeSurfer skull-stripping errors (particularly in the temporal pole region, a known
failure mode) can cause the inner skull surface of the BEM head model to be incorrectly
positioned. When MEG source localization is performed with a misshapen head model,
sources near the temporal pole will be mislocalized — even if the raw data review
in Tutorial 5 was performed perfectly.

**Motion artifact misinterpreted as neural signal:**
Sudden head movements during MEG recording (visible as step changes in HLU channels)
produce broadband artifacts that can mimic epileptiform discharges in the filtered MEG
display. In patients with frequent involuntary movements (dystonia, startle responses,
ictal motor activity), distinguishing true epileptiform MEG from motion artifact requires
simultaneous review of HLU channels alongside the MEG traces — a structural-imaging-aware
practice that Tutorial 5 introduces via the FitErr and HLU channel types.

**Field of view considerations for large lesions:**
Patients with large structural lesions (large cavernomas, large FCDs, hemimegalencephaly)
may have very large-amplitude MEG signals from the epileptogenic zone. Auto-scale settings
and amplitude ranges appropriate for typical MEG recordings may clip or compress these
signals. Manual amplitude range setting (Step 6–7 of this tutorial) is especially important
in structural epilepsy.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI and MEG interpretation for surgical planning requires qualified neuroradiologists,
neurophysiologists, and neurosurgeons. The structural observations above are educational
context for research pipeline understanding only.
