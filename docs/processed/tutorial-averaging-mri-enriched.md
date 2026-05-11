---
agent: mri-dti-expert
source_tutorial: averaging
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 16 — Average Response

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.

---

## Structural Neuroimaging Context

Tutorial 16 focuses on signal averaging in sensor space (MEG/EEG channels), which at first glance
appears to be a pure electrophysiology step with no direct MRI content. However, sensor-space
averaging sits at the foundation of every subsequent structural-imaging-informed analysis step in
the Brainstorm pipeline. Three downstream workflows depend critically on well-constructed averages
and carry substantial structural imaging content:

1. **Source estimation (Tutorial 22):** the averaged evoked response is projected through a
   boundary element model (BEM) derived from FreeSurfer cortical surface reconstruction onto
   the cortical sheet. The spatial resolution and anatomical accuracy of the resulting source map
   depend entirely on the quality of the average that feeds it.

2. **Scout-based analysis (Tutorial 23):** evoked source waveforms extracted from anatomically
   defined cortical parcels (Desikan-Killiany or Destrieux atlases) require a stable, high-SNR
   average as input.

3. **Spike-triggered averaging for SEEG:** in epilepsy research, the averaging framework
   described here is directly reused to construct spike-triggered averages from intracranial
   contacts whose spatial coordinates are defined by CT-MRI coregistration.

This enrichment addresses the anatomical generators of the evoked components being averaged, the
head model assumptions implicit in sensor-space GFP, the structural basis of MEG-versus-EEG
differences in ERP visibility, and the particular relevance of these concepts for epilepsy MRI
datasets.

---

## Step-by-Step Expert Notes

### Step 1: Computing the Evoked Average

**Neuroimaging perspective:**
The mathematical rationale for averaging — that random (non-phase-locked) noise cancels while
time-locked signal survives — has a direct anatomical substrate. The N100 component being averaged
here reflects synchronous post-synaptic potentials in primary auditory cortex (Heschl's gyrus,
Brodmann areas 41/42) and secondary auditory cortex (superior temporal gyrus, BA 22). These
generators produce a spatially coherent dipolar field detectable at the scalp precisely because
the apical dendrites of pyramidal neurons are radially organized with respect to the cortical
sheet. On the inflated FreeSurfer surface, Heschl's gyrus is visible as a transverse gyrus on
the superior surface of the temporal lobe, often buried within the Sylvian fissure — a tangential
cortical orientation that makes it an ideal MEG generator (tangential dipoles produce maximum
external magnetic flux) but a weaker EEG generator (radial dipoles dominate scalp potential).
This geometric fact explains why the N100 appears prominently in MEG but the P300 (which has
more diffuse and partially radially oriented generators) is weaker in MEG than EEG.

**Common mistakes:**
Beginners often treat the average as a single undifferentiated waveform. In reality each ERP
component has distinct anatomical generators. Treating the entire waveform as arising from one
location is incorrect and becomes consequential when source-imaging the average.

**CT/MRI-specific considerations:**
When this averaging workflow is applied to SEEG data (rather than MEG), the "sensor space" is
the set of intracranial electrode contacts. Each contact has a spatial coordinate defined by
rigid-body coregistration of the post-implantation CT to the pre-surgical MRI. A well-constructed
spike-triggered average in SEEG therefore has a precise anatomical address, provided the
CT-MRI coregistration is accurate. Errors in coregistration (>1–2 mm) propagate directly into
errors in anatomical labeling of which contact is in which structure.

**Tractography notes:**
The white matter pathways underlying auditory evoked response propagation — specifically the
arcuate fasciculus, superior longitudinal fasciculus (SLF), and thalamocortical auditory
radiations (through the posterior limb of the internal capsule) — can be reconstructed with
probabilistic tractography (FSL FDT or MRtrix3 iFOD2). These structural connections define
the anatomical routes by which the auditory MMN and P300 are generated through cortico-cortical
and thalamo-cortical networks. [EXPERT NOTE: Tractography of short-range U-fibers within the
superior temporal plane is technically challenging and requires high angular resolution diffusion
imaging (HARDI) with b-value ≥2000 s/mm² and CSD reconstruction; DTI-based tractography
underperforms in this region due to crossing fibers.]

**Epilepsy structural imaging connection:**
In temporal lobe epilepsy (TLE), the primary auditory cortex and surrounding superior temporal
gyrus may be structurally normal on standard MRI even when functionally abnormal. The N100
amplitude reduction ipsilateral to the seizure onset zone, cited in the tutorial's clinical
connections, reflects functional suppression rather than structural absence. FreeSurfer cortical
thickness analysis of the superior temporal gyrus can sometimes reveal subtle atrophy that is
invisible on manual inspection but quantifiable with surface-based morphometry. A structurally
subtle TLE case may show normal T1w MRI but reduced cortical thickness in ipsilateral temporal
lobe parcels (e.g., transverse temporal gyrus in Desikan-Killiany atlas).

---

### Step 2: Grouping Options for Averaging

**Neuroimaging perspective:**
The choice between within-run, subject-level, and grand averages maps directly onto structural
imaging decisions about normalization space. Within-run averages preserve individual anatomy —
source imaging of within-run averages can be done on the native FreeSurfer surface of that
subject. Grand averages across subjects require MNI normalization: the individual cortical
surfaces must be registered to a common template (fsaverage in FreeSurfer) before source-level
grand averaging is anatomically meaningful. Averaging sensor-space data across subjects without
surface registration is mathematically valid but anatomically imprecise, as individual sulcal
and gyral variability means that the same sensor pair overlies different cortical structures
in different subjects.

**Common mistakes:**
Computing grand averages in sensor space and interpreting them as if the resulting source map
reflects a single anatomical location. The same sensor picks up signal from different gyri
across subjects, so a grand-average source estimate is an average over a cloud of anatomical
locations that may span centimeters of cortex.

**CT/MRI-specific considerations:**
For SEEG spike-triggered averaging, grouping is determined by anatomical structure rather than
stimulus condition. Contacts within the same structure (e.g., anterior hippocampus, labeled
via CT-MRI coregistration and Freesurfer parcellation) can be grouped and their time series
averaged. This requires that the CT coregistration and parcellation labels are consistent across
the grouping. [UNCERTAIN: Brainstorm's automated handling of contact-level anatomical grouping
for SEEG averaging — verify in current Brainstorm SEEG documentation.]

**Epilepsy structural imaging connection:**
In multi-patient epilepsy studies, grand averaging is only anatomically interpretable if all
patients' interictal discharge patterns are first morphologically classified (by waveform shape,
spatial extent, and propagation) and confirmed to arise from homologous anatomical structures —
a classification that requires both clinical expertise and structural MRI review.

---

### Step 3: Visual Exploration of Averaged Response

**Neuroimaging perspective:**
The 2D topographic map displayed alongside the butterfly view is a projection of the three-
dimensional MEG sensor array onto a flat surface. The topography at ~90 ms (N100/M100 peak)
should show a bilateral dipolar pattern over bilateral temporal sensors, consistent with
simultaneous activation of both primary auditory cortices in Heschl's gyri. The left-right
asymmetry of this topography provides a coarse lateralization cue: a leftward amplitude
dominance for speech stimuli (as opposed to pure tones) would be consistent with left hemisphere
language dominance, a finding that has direct surgical planning relevance in temporal lobe
epilepsy where resection proximity to Heschl's gyrus must be considered.

GFP peaks identify moments of maximal spatial coherence in the evoked field. From a structural
imaging perspective, a sharp GFP peak corresponds to a spatially compact, well-localized dipolar
generator — the type that is most faithfully reconstructable by BEM-based source imaging. A
broad or flat GFP plateau suggests spatially distributed or incoherent generators, where BEM
source imaging will produce a smeared, less anatomically specific result.

**Common mistakes:**
Interpreting the sensor topography as if it directly maps onto cortical anatomy. The distortion
introduced by the 2D projection of a 3D sensor array, and the spatial blurring inherent to
volume conduction through skull and scalp (BEM physics), means that a temporal sensor hotspot
does not correspond one-to-one to the underlying Heschl's gyrus.

**CT/MRI-specific considerations:**
The 40 Hz low-pass filter used for visualization does not affect subsequent source imaging if
that is done on unfiltered data. However, if the researcher applies the same filter before source
imaging, high gamma band (>40 Hz) cortical activity — which is of particular interest for
mapping eloquent cortex and the seizure onset zone — will be attenuated. High-frequency
oscillations (HFOs, 80–500 Hz) used as biomarkers of the epileptogenic zone require no low-pass
filtering (or a much higher cutoff).

**Epilepsy structural imaging connection:**
In epilepsy patients with a lesion visible on MRI (e.g., focal cortical dysplasia in the frontal
lobe), the 2D topography of the interictal discharge average may be asymmetric in ways that
correlate with the lesion location. A structural MRI-informed interpretation of the topography —
overlaying the sensor positions on the patient's own MRI surface — is far more informative than
a generic sensor map. This is only possible after Brainstorm has imported the patient's
individual FreeSurfer reconstruction.

---

### Step 4: Interpreting ERP Components

**Neuroimaging perspective:**
Each canonical ERP component has an established anatomical generator hierarchy derived from
intracranial recordings, lesion studies, and MEG/fMRI source imaging:

- **P50 (~50 ms):** Primary auditory cortex (Heschl's gyrus, BA 41/42). The earliest cortical
  response after thalamic relay through medial geniculate nucleus. On a FreeSurfer surface, this
  generator sits on the posterior bank of Heschl's gyrus, deep within the Sylvian fissure — a
  strongly tangential orientation for MEG.

- **N100/M100 (~95–100 ms):** Primary and secondary auditory cortex. The MEG M100 is one of the
  best-characterized MEG generators: a tangential dipole in superior temporal plane. Source
  imaging of a clean M100 average typically produces a compact source cluster within or
  immediately posterior to Heschl's gyrus, verifiable against the subject's FreeSurfer surface.
  This component is the standard validation target for MEG source imaging accuracy.

- **P200 (~170 ms):** Polyphasic; contributions from auditory association cortex (superior
  temporal sulcus, planum temporale) and frontal lobe. Generator geometry is more complex and
  less well-constrained by MEG alone.

- **MMN (~230 ms):** Distributed generator network including superior temporal plane (automatic
  change detection) and prefrontal cortex (attention/working memory modulation). In TLE,
  reduced MMN amplitude on the side of the seizure onset zone reflects local disruption of
  auditory cortical change-detection circuitry. The MMN generator in planum temporale is a
  critical region for language processing — its functional integrity is relevant to surgical
  planning in dominant-hemisphere TLE.

- **P300 (~300 ms):** Highly distributed generators including bilateral temporal-parietal
  junction, posterior parietal cortex, and anterior cingulate cortex. Because many P300
  generators are radially oriented on gyral crowns, they produce strong EEG responses but weak
  MEG responses (radial dipoles produce little external magnetic flux). This is not a
  measurement failure — it reflects fundamental MEG physics.

[EXPERT NOTE: The anatomical generator assignments above are derived from the published
intracranial EEG and MEG source imaging literature. The exact generator loci are population
averages and show substantial individual variability — particularly in planum temporale, where
leftward asymmetry (planum temporale leftward asymmetry, a structural MRI finding measurable
with FreeSurfer) correlates with language dominance.]

**Common mistakes:**
Assuming ERP latencies are fixed biological constants. In individual epilepsy patients,
particularly those with temporal lobe lesions or post-operative changes, N100 and MMN latencies
can be substantially shifted. Always interpret latencies relative to the individual's anatomy
and clinical context.

**Epilepsy structural imaging connection:**
FreeSurfer morphometry of the auditory cortex is directly relevant to interpreting these
components in TLE patients:
- Reduced cortical thickness in ipsilateral superior temporal gyrus (BA 22) correlates with
  reduced N100 and MMN amplitudes.
- Hippocampal volume asymmetry (routinely extracted by FreeSurfer's `aseg` subcortical
  segmentation) is a standard MRI biomarker for mesial TLE, and the same patients often show
  altered auditory ERP latencies.
- [CITATION NEEDED: Published studies quantifying N100 amplitude change as a function of
  FreeSurfer-measured superior temporal cortical thickness in TLE.]

---

### Step 5: Handling Bad Channels in Averages

**Neuroimaging perspective:**
For MEG, bad channel exclusion has a spatial consequence: each MEG sensor has a spatial
sensitivity profile (lead field) determined by its position and orientation relative to the head.
If sensors over a particular brain region (e.g., left temporal sensors overlying Heschl's gyrus)
are bad in many trials, the average for those sensors will have lower SNR, and subsequent source
imaging will have reduced sensitivity specifically for generators in that region. This is a
spatial bias that is invisible from the sensor time series alone but becomes apparent when
examining source maps.

For SEEG, bad contacts are anatomically specific: a bad contact in the anterior hippocampus
is not interchangeable with a good contact in the posterior hippocampus. Bad contact patterns
in SEEG averages therefore produce anatomically specific gaps in spatial coverage of the
epileptogenic network, not uniform SNR reduction.

**Common mistakes:**
Not mapping bad channel distributions onto the cortical surface to visualize which brain regions
have reduced coverage before proceeding to source imaging. Brainstorm's sensor position display
allows this visualization when the individual MRI is imported.

**CT/MRI-specific considerations:**
In SEEG recordings, a contact may be artifactual due to its position near a blood vessel, CSF
space, or heterotopia visible on MRI — not due to electronic failure. Reviewing bad contact
patterns against the MRI can reveal anatomically informative signal dropout (e.g., contacts
within the lesion show altered signal characteristics, which may be physiologically meaningful
rather than artifactual). This distinction requires clinical expertise and is beyond
automated bad-channel detection.

---

### Step 6: Selecting Equal Numbers of Trials

**Neuroimaging perspective:**
Trial count balancing is particularly important when comparing structural subgroups in epilepsy
research (e.g., left-TLE vs. right-TLE vs. controls), because trial count differences interact
with SNR in ways that can mimic real amplitude differences between groups. The spatial
distribution of this SNR effect across sensors is non-uniform: sensors with more bad trials
lose more SNR and show more amplitude attenuation, producing a spatially structured bias in
group comparisons.

When the evoked average is subsequently projected to source space (Tutorial 22), this
sensor-space SNR imbalance translates into spatially structured source estimation errors —
concentrated in the brain regions whose generators were sensed by the noisier channels. Ensuring
equal trial counts is therefore a prerequisite not just for statistical validity in sensor space,
but for unbiased spatial source imaging.

**Common mistakes:**
Applying trial balancing only at the sensor-space averaging stage but not re-examining whether
the resulting source maps are spatially consistent across conditions. A condition with fewer
high-quality trials will have a noisier source estimate even after trial-count balancing, because
the remaining trials may be systematically different (e.g., less motion-contaminated trials may
have different amplitude distributions).

**Epilepsy structural imaging connection:**
In epilepsy research comparing patient groups with different lesion types (e.g., MRI-positive
FCD vs. MRI-negative TLE), the groups often have very different trial counts due to differences
in interictal discharge frequency and behavioral performance. Unbalanced designs in these
comparisons can produce apparent source imaging differences that reflect SNR inequality rather
than true biological differences — a critical quality control issue for MRI-guided SEEG research.

---

### Step 7: Standard Error Computation and Display

**Neuroimaging perspective:**
The standard error across trials quantifies the spatial reliability of the evoked response:
which sensors (and therefore which underlying brain regions) show consistent, low-variance
responses versus noisy, high-variance responses across trials. A spatially structured standard
error pattern — where some sensors show large SE while others show small SE — can reflect
genuine spatial variability in neural generator strength, or differential sensor quality, or
both.

When this average is subsequently used for source imaging, the spatial pattern of standard error
propagates into the source domain. Minimum norm estimation methods (used in Brainstorm's source
estimation) use the noise covariance matrix to weight sensor contributions. A channel with high
trial-to-trial variance will be downweighted in the source estimate, reducing its spatial
contribution. Understanding the SE pattern therefore has direct implications for which cortical
regions will be reliably reconstructed.

**Common mistakes:**
Not examining the spatial distribution of standard error before source imaging. A global average
SE metric conceals spatially structured problems. Displaying SE per sensor alongside the sensor
positions (available after MRI import in Brainstorm) reveals which brain regions have unreliable
sensor coverage.

**Tractography notes:**
Standard error is not directly relevant to tractography. However, when structural connectivity
matrices are combined with functional evoked response data (e.g., assigning N100 amplitude to
cortical nodes and comparing against DTI-based structural connectivity strength), the trial-to-
trial reliability of the N100 estimate — quantified by its standard error — determines how
meaningful that functional-structural correlation is. A node with high SE in the N100 average
should not be used as a reliable functional anchor point in structure-function analysis without
appropriate uncertainty quantification.

**Epilepsy structural imaging connection:**
Standard error of spike-triggered averages in SEEG provides a measure of seizure-onset-zone
discharge consistency. Contacts with small SE (consistent spikes) are more likely to be within
the core epileptogenic zone, while contacts with large SE (variable spike morphology) may be
in the zone of propagation rather than generation. This functional distinction can be overlaid
on MRI-based structural parcellations to test whether the consistent spiking contacts cluster
within MRI-visible lesions or extend beyond lesion boundaries — a question directly relevant to
surgical planning. [EXPERT NOTE: This interpretation is speculative and not yet standard clinical
practice; it requires validation in surgical outcome studies.]

---

## Key Structural Imaging Concepts Introduced

**Auditory cortex generator geometry:** The primary auditory cortex (Heschl's gyrus, BA 41/42)
lies on the superior surface of the temporal lobe, buried within the Sylvian fissure, oriented
predominantly tangentially relative to the scalp surface. This tangential orientation makes it
a strong MEG generator (tangential dipoles maximize external magnetic flux) and a relatively
weak EEG generator (EEG is most sensitive to radially oriented sources on gyral crowns). This
geometric relationship is directly quantifiable from a FreeSurfer surface reconstruction by
computing the cortical surface normal vector at the Heschl's gyrus parcel centroid.

**Planum temporale and language lateralization:** The planum temporale (posterior superior
temporal plane, posterior to Heschl's gyrus) is larger in the left hemisphere in ~70% of
right-handed individuals — a structural MRI finding measurable with FreeSurfer that correlates
with left language dominance and MMN amplitude asymmetry. Relevant for surgical planning in
dominant-hemisphere TLE.

**Volume conduction and BEM physics:** The spread of electrical potentials from cortical
generators through brain, CSF, skull, and scalp to EEG sensors is governed by volume conduction,
modeled by the boundary element method (BEM) in Brainstorm. The skull compartment (conductivity
~0.01 S/m) acts as a spatial low-pass filter, blurring EEG topographies relative to MEG
topographies. This is why MEG topographies appear sharper and more spatially informative than
EEG topographies for the same generator — not a measurement quality difference but a physics
difference. MEG is insensitive to skull conductivity and therefore not affected by skull
conductivity uncertainty.

**Cortical parcellation (Desikan-Killiany atlas):** FreeSurfer's default atlas parcellates
each hemisphere into 34 cortical regions. Relevant parcels for auditory ERP interpretation
include: transverse temporal (Heschl's gyrus), superior temporal gyrus, banks of the superior
temporal sulcus, and middle temporal gyrus. These parcels serve as anatomical anchors for scout-
based analysis in Tutorial 23.

**Hippocampal segmentation (aseg):** FreeSurfer's automated subcortical segmentation (`aseg`)
provides volumetric measurements of hippocampus, amygdala, and other subcortical structures.
Hippocampal volume asymmetry index (AI = (L-R)/(L+R)) is the standard MRI biomarker for
mesial TLE. Patients with significant AI (typically |AI| > 0.05–0.10) [APPROX] are considered
MRI-positive for hippocampal sclerosis, which is directly relevant to interpreting their auditory
ERP data.

**MRI-negative epilepsy implications for averaging:** In MRI-negative epilepsy (no lesion
visible on standard MRI), evoked response averaging still proceeds identically. However, the
subsequent source imaging step (Tutorial 22) loses the ability to constrain the prior based on
lesion location. Source estimates in MRI-negative patients rely entirely on the generic BEM
head model and have no structural anchor — making the quality of the underlying average
(SNR, trial count, bad channel distribution) even more critical.

---

## MRI Pitfalls for Epilepsy Datasets

**Head movement between MEG runs invalidates cross-run sensor averages.**
Mentioned in the tutorial's common mistakes. From a structural imaging perspective, this happens
because different head positions in the MEG helmet correspond to different spatial relationships
between sensors and the underlying cortical anatomy. A sensor that overlies Heschl's gyrus in
Run 1 may overlie planum temporale in Run 2 if the subject moved 5–10 mm. Brainstorm's
recommended solution — average within runs first, then apply head-position correction (MaxFilter
or similar) before cross-run averaging — preserves the sensor-anatomy relationship. [UNCERTAIN:
Brainstorm's native head movement correction capabilities for MEG — verify in current
Brainstorm MEG documentation.]

**Coregistration errors in SEEG spike-triggered averaging.**
When the averaging framework is applied to SEEG data, the anatomical labels assigned to contacts
(via CT-MRI coregistration) must be accurate. A coregistration error of even 2–3 mm can
misassign a contact from hippocampus to parahippocampal gyrus, or from amygdala to entorhinal
cortex — structures with very different functional roles in the epileptogenic network. All
spike-triggered averaging results from SEEG should be interpreted with awareness of the
coregistration accuracy, typically ±1 mm for rigid-body CT-MRI registration with ≤1 mm
isotropic CT resolution.

**Subtle FCD may generate atypical ERP topographies.**
Focal cortical dysplasia (FCD) disrupts the normal laminar organization of pyramidal neurons.
Because the columnar alignment of apical dendrites is the source of the EEG/MEG signal, FCD
tissue may generate abnormal dipole orientations that do not conform to the expected gyral
geometry imported from FreeSurfer. Source imaging of averages that include contributions from
FCD generators may therefore produce spatial errors — the reconstructed source may not align
with the MRI-visible dysplasia. This is a known limitation of BEM source imaging in FCD and
is not corrected by averaging more trials.

**MRI-positive lesions near auditory cortex affect ERP interpretation.**
A lesion (FCD, tumor, cavernoma) in or near the superior temporal plane will alter the local
generator geometry and potentially the ERP topography. If FreeSurfer fails to correctly
reconstruct the cortical surface in the vicinity of the lesion (common near large lesions, cysts,
or post-operative cavities), the BEM model will be inaccurate in that region, and source imaging
of N100 or MMN averages will be unreliable ipsilateral to the lesion. Manual correction of
FreeSurfer surfaces near lesions is sometimes required. [EXPERT NOTE: Surface editing near
lesions requires significant FreeSurfer expertise and is beyond the scope of automated pipelines.
Consult FreeSurfer documentation for `tkmedit` and surface editing procedures; version-specific
behavior should be confirmed for the FreeSurfer version in use.]

**Grand averaging across patients requires MNI normalization.**
If evoked averages from multiple epilepsy patients are to be compared or grand-averaged at the
source level, individual FreeSurfer surfaces must be registered to the fsaverage template
(using `mri_surf2surf` or equivalent). Performing grand averaging in sensor space and then
source imaging the result is methodologically unsound because it implicitly assumes identical
anatomy across subjects — an assumption that is strongly violated in epilepsy populations
where lesions, atrophy, post-operative changes, and developmental abnormalities produce
substantial individual anatomical variability.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
Clinical ERP interpretation in epilepsy must be performed by qualified neurologists and
neurophysiologists in the context of full clinical evaluation.
