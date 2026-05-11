---
agent: mri-dti-expert
source_tutorial: channelclusters
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 19 — Clusters of Sensors

## Structural Neuroimaging Context

Tutorial 19 introduces sensor-level channel clustering in Brainstorm. From a structural
neuroimaging standpoint, this tutorial sits at the interface between sensor-space EEG/MEG
analysis and the anatomical parcellation framework that underlies source-space analysis.
Although channel clusters operate in sensor space rather than anatomical space, they are
most meaningful when their spatial layout corresponds to a coherent cortical region or
anatomical subdivision.

The core structural imaging relevance here is threefold:

1. **Cortical parcellation as the anatomical rationale for clustering.** Channel clusters
   defined over particular scalp regions implicitly reflect the signal from underlying cortical
   regions delineated by atlases such as Desikan-Killiany or Destrieux (both derived from
   FreeSurfer's recon-all pipeline). A cluster of frontal electrodes (e.g., F3, F7, FC5)
   corresponds approximately to portions of the prefrontal and premotor cortex, while
   temporal clusters (T7/T8, TP9/TP10) overlie superior temporal gyrus, planum temporale,
   and adjacent opercular regions.

2. **The sensor-to-source projection problem.** Grouping sensors into clusters is a
   dimensionality-reduction step that implicitly assumes spatial coherence. Whether that
   assumption is valid depends on the conductivity profile of the head — modeled by the
   boundary element model (BEM) in Brainstorm — and on the depth and orientation of the
   sources. A cluster of five sensors over the parietal lobe does not purely reflect the
   parietal cortex; volume conduction spreads signal from deeper and distant sources
   across the scalp.

3. **SEEG electrode clusters as anatomically grounded groupings.** While this tutorial
   focuses on scalp EEG/MEG sensors, the cluster mechanism in Brainstorm is directly
   applicable to intracranial EEG (SEEG/ECoG) contact groupings. In SEEG, contact clusters
   can be explicitly defined to match anatomically localized brain regions confirmed by
   CT-MRI coregistration, giving them far stronger anatomical specificity than scalp sensor
   clusters.

---

## Step-by-Step Expert Notes

### Step 1: Open the Cluster Tab

**Neuroimaging perspective:** The distinction Brainstorm draws between the Cluster tab
(sensor space) and the Scout tab (source space) reflects a fundamental methodological divide
in neuroimaging. Scouts are defined on the cortical surface reconstructed by FreeSurfer and
parcellated into anatomically labeled regions of interest (ROIs). Clusters are defined on
the channel array and are agnostic to brain anatomy unless the user deliberately aligns
them with anatomical knowledge.

For scalp EEG, this agnosticism is a limitation: the montage is laid out according to the
10-20 system, which places electrodes at fixed skull landmarks rather than over specific
cytoarchitectonic areas. For SEEG, electrode contacts are implanted along trajectories
verified by CT-MRI coregistration, so each contact has a confirmed anatomical address
(e.g., "right hippocampus CA1," "left posterior insula"), and contact clusters carry
direct anatomical meaning.

**Common mistakes:** Analysts sometimes use scalp EEG clusters as proxies for cortical
regions without accounting for the smearing effect of the skull. The skull has very low
electrical conductivity (~0.01 S/m versus brain ~0.33 S/m), which causes radial blurring
of scalp potentials. A single underlying cortical source may spread its signal across 5–10
cm of scalp, meaning a geographically tight cluster may still aggregate contributions from
multiple distinct cortical regions.

**CT/MRI-specific considerations:** Not directly applicable for scalp EEG clusters.
For SEEG, the anatomical assignment of each contact to a cluster should be derived from
CT-MRI coregistration results (rigid-body registration, 6 DOF) and confirmed against the
FreeSurfer parcellation label for that contact's coordinates.

**Epilepsy structural imaging connection:** In epilepsy EEG, the Cluster tab is used
most effectively when cluster membership is informed by the electroclinical hypothesis:
electrodes over the presumed irritative zone are grouped separately from electrodes over
normal-appearing cortex. This hypothesis is itself informed by MRI findings (e.g., a
visible FCD on T2/FLAIR sequences, hippocampal sclerosis, or a structural lesion).

---

### Step 2: Create Clusters

**Neuroimaging perspective:** The two creation methods — graphical selection on a 2D
topography ([NEW SEL]) and index/name/type selection ([NEW IND]) — have different
anatomical implications.

Graphical selection on the 2D topography is spatially intuitive but anatomically approximate.
The 2D topography is a flat projection of the 3D sensor positions using azimuthal equal-area
projection (or similar). Spatially adjacent sensors on the 2D map correspond to spatially
adjacent scalp regions, but not necessarily to a coherent cytoarchitectonic region.

Index/name/type selection allows the analyst to define clusters that align with a
neuroanatomical scheme. For example, one can define a "left temporal" cluster (T7, TP9,
FT9, P9) that corresponds anatomically to the left temporal lobe projection zone, informed
by the known topographic correspondence between scalp positions and underlying cortex.

For SEEG datasets, [NEW IND] is the preferred approach because contact names encode the
implanted structure (e.g., contacts named "AH1-3" for anterior hippocampus), and clustering
by name directly creates anatomically coherent groups.

**The cluster mean: spatial averaging and its anatomical consequences.** The cluster
aggregation formula C(t) = (1/N) * sum_{i=1}^{N} x_i(t) is equivalent to a spatial
low-pass filter across the selected sensor positions. This operation:
- Increases SNR by canceling uncorrelated noise across electrodes
- Reduces sensitivity to highly focal sources (which would only appear in one or two contacts)
- Preserves signals from spatially distributed sources that coherently activate the region

From a structural imaging standpoint, this means cluster mean signals are most representative
of broad cortical networks (default mode, sensorimotor, language) rather than focal
microstructural abnormalities. Focal cortical dysplasias (FCD) generating high-frequency
oscillations (HFOs, 80–500 Hz) may be diluted when the dysplastic contact is averaged with
normal neighboring contacts.

**Common mistakes:** Defining clusters that span a sulcal boundary without realizing it.
Cortical dipoles on opposite banks of a sulcus have opposing orientations for surface-normal
components; averaging the scalp signals from two sensors — one predominantly seeing the
gyral crown and one predominantly seeing the fundus — can cause partial signal cancellation.

**CT/MRI-specific considerations:** For SEEG, cluster definition should be cross-referenced
with the CT-derived contact coordinates mapped onto the MRI parcellation. FreeSurfer's
mri_vol2surf or equivalent tools can assign each contact's Talairach/MNI coordinate to a
Desikan-Killiany or Destrieux atlas label, providing an objective anatomical basis for
cluster membership.

**Tractography notes:** When channel clusters are used as seeds for connectivity analysis
(not in this tutorial but in downstream workflows), the structural white matter connectivity
between cluster regions — quantified via diffusion MRI tractography — provides an independent
validation of whether two clusters should be expected to show functionally coherent signals.
Strong structural connectivity (high streamline count between two FreeSurfer parcels
corresponding to the cluster regions) supports the hypothesis that the clusters will show
correlated activity. This is particularly relevant in epilepsy network analysis where
propagation pathways follow white matter tracts. [EXPERT NOTE: Tractography-connectivity
correlation is an active area of research; parameters are highly dataset-dependent and
no universal thresholds exist.]

**Epilepsy structural imaging connection:** In temporal lobe epilepsy (TLE), a standard
anatomically motivated cluster scheme for scalp EEG would group the ipsilateral temporal
electrodes (T7/T8, TP9/TP10, FT9/FT10) as the "ipsilateral temporal" cluster, separate
from contralateral temporal and frontal groups. This grouping reflects the MRI anatomy:
the seizure onset zone in TLE is typically the hippocampus/amygdala complex, which projects
volume-conducted signal to the overlying temporal scalp. For SEEG, hippocampal contacts
themselves (confirmed by CT-MRI coregistration) would form a separate anatomically precise cluster.

---

### Step 3: Display Clusters

**Neuroimaging perspective:** The two overlay modes have different interpretive implications
rooted in the anatomy of the recording:

- **Overlay: Cluster** — Juxtaposes signals from spatially distinct cortical projection
  zones in one view. Divergence between a frontal and temporal cluster in an auditory
  paradigm (e.g., mismatch negativity) reflects the distributed cortical generator network:
  superior temporal generators (auditory cortex, Heschl's gyrus, planum temporale) versus
  frontal generators (inferior frontal gyrus, premotor cortex). The timing difference between
  cluster responses reflects axonal conduction delays along the connecting white matter tracts
  — primarily the arcuate fasciculus and superior longitudinal fasciculus (SLF).

- **Overlay: Files** — Shows how the same cortical region (represented by a cluster) responds
  differently across experimental conditions. This is the standard approach for localizing
  condition-specific modulation of a regional cortical response.

**CT/MRI-specific considerations:** The interpretation of waveform morphology within a
cluster depends on whether the dominant generators have a favorable orientation for the
sensors in the cluster. MRI-derived cortical surface normals (available from FreeSurfer's
surface tessellation) indicate the predominant dipole orientation. Radially oriented dipoles
on gyral crowns are visible to scalp EEG; tangentially oriented dipoles in sulcal walls
are invisible (zero projection onto the scalp normal) and will not appear in cluster
time series regardless of sensor density.

**Epilepsy structural imaging connection:** In focal epilepsy, a cluster over the lesion
(identified on MRI as T2/FLAIR abnormality or morphometric outlier on thickness maps) should
show earlier or more prominent interictal epileptiform discharge (IED) peaks relative to
distant clusters. The spatial gradient of IED amplitude across clusters provides a rough
localizing inference — but this is only a heuristic and must not substitute for formal
source localization or clinical interpretation by qualified specialists.

---

### Step 4: Apply Clusters from Database Explorer

**Neuroimaging perspective:** Batch application of fixed cluster definitions across multiple
files is the sensor-level analogue of atlas-based ROI analysis in structural MRI, where the
same parcellation labels are applied across subjects via nonlinear registration to a common
template (e.g., MNI space). The key difference is that scalp EEG clusters are defined in
sensor space, which is subject-specific (each subject's electrode positions differ), whereas
MRI atlas ROIs are defined in a shared anatomical reference frame.

This means that a cluster defined as "F3, F7, FC5, FT9" has subtly different anatomical
footprints across subjects because head size, skull geometry, and brain anatomy vary. In
contrast, a Scout defined on the FreeSurfer surface in MNI space (e.g., the "bankssts" region
in Desikan-Killiany) targets an identical anatomical structure across subjects after
normalization.

**Epilepsy structural imaging connection:** For multi-subject epilepsy EEG studies, applying
uniform cluster definitions is a necessary but anatomically imperfect standardization. The
ideal is to perform individual FreeSurfer-based source localization and define Scouts in
parcellated source space, but when computational resources or data quality preclude this,
fixed sensor clusters applied uniformly are an acceptable approximation for group-level
analyses.

---

### Step 5: Extract Cluster Time Series (Process)

**Neuroimaging perspective:** Extracting cluster time series into matrix files performs
a dimensionality reduction: from the full electrode array (64–256 channels in high-density
EEG, or 10–200 contacts in SEEG) to N_clusters signals, where N_clusters is typically
much smaller (4–20 regions of interest). This reduction mirrors the approach used in
structural connectivity analysis, where a full diffusion MRI tractography connectome
(N_parcels x N_parcels matrix, with N_parcels = 68–360 depending on atlas) is often
analyzed at the level of network communities rather than individual parcel pairs.

The resulting [N_clusters x N_timepoints] matrix is equivalent in form to the regional
time series matrices used as inputs for functional connectivity analyses (Pearson correlation,
coherence, mutual information) in tools like MRtrix3's tck2connectome or FSL's ptx2 for
structural connectivity.

**Epilepsy structural imaging connection:** Extracted cluster time series in matrix format
are the natural input to Granger causality analysis, dynamic causal modeling, or other
directed connectivity methods that characterize seizure propagation networks. When these
functional connectivity results are combined with structural connectivity priors from
tractography (white matter tract integrity between cluster regions, measured via FA from
DTI), the combined multimodal model provides stronger evidence for epileptic network
topology. [CITATION NEEDED: Multimodal structural-functional connectivity in epilepsy
network analysis — see Bernhardt et al., van Diessen et al. for representative approaches]

---

### Step 6: Import Clusters via Process

**Neuroimaging perspective:** Portable, reusable cluster definitions are directly analogous
to standard atlas ROI files in MRI analysis (e.g., the Harvard-Oxford atlas .nii.gz files
used in FSL, or the Freesurfer parcellation .annot files). Just as MRI analysts apply a
fixed parcellation to each subject's warped brain, EEG analysts import standardized cluster
definitions to each subject's channel file.

The limitation noted in the tutorial — that clusters are only sensor-space objects and do
not adapt to individual anatomy — is precisely the limitation that motivates FreeSurfer-based
individual surface reconstruction and source-space analysis for high-stakes research.

**CT/MRI-specific considerations:** For SEEG studies, "importing clusters" takes on a
different character: rather than transferring a fixed set of electrode names (which differ
across subjects based on their individualized implantation plans), SEEG cluster import
typically means transferring a rule (e.g., "group contacts within the hippocampus as
determined by the CT-MRI coregistration atlas label") rather than a fixed contact list.
This requires per-subject execution of CT-MRI coregistration and anatomical labeling
before cluster definitions can be generated.

**Epilepsy structural imaging connection:** Standardized cluster definitions across a
cohort enable group-level comparisons of epileptic activity across anatomical regions.
However, the validity of this approach depends on the precision of the anatomical targeting.
For scalp EEG: approximate. For SEEG with CT-MRI coregistration: anatomically precise to
within ~1–2 mm if coregistration error is minimized by using rigid-body (6 DOF) registration
with mutual information as the cost function (implemented in FSL FLIRT, ANTs, or Brainstorm's
built-in coregistration).

---

### Step 7: Scripting with db_set_clusters

**Neuroimaging perspective:** Programmatic cluster management mirrors the scripted
parcellation pipelines used in MRI structural connectivity analysis. In FreeSurfer, the
equivalent automated workflow would use mri_vol2surf, mris_anatomical_stats, and
mri_label2label to apply parcellation labels across subjects programmatically. In FSL FDT,
automated tractography from seed ROIs uses similar batch scripting logic.

The sClusters structure in Brainstorm encodes the same information that a parcellation
atlas encodes for source space: which analysis units exist, what they are named, and which
low-level elements (channels vs. surface vertices) belong to each unit.

**Common mistakes:** In automated MRI pipelines, analogous errors occur when subject
identifiers are confused, causing parcellation labels from one subject to be applied to
another subject's data — a serious error in group connectivity studies. The same risk
applies when Brainstorm iStudy indices are used incorrectly in db_set_clusters scripts.

**Epilepsy structural imaging connection:** Fully automated cluster management via
db_set_clusters enables large-scale epilepsy EEG cohort analysis where hundreds of
recordings must be processed uniformly. This is directly analogous to automated
FreeSurfer batch processing (recon-all run via shell scripting) for structural MRI
morphometry in epilepsy cohorts (e.g., ENIGMA Epilepsy consortium analyses of cortical
thickness).

---

## Key Structural Imaging Concepts Introduced

**Cortical parcellation (Desikan-Killiany, Destrieux atlases)** — FreeSurfer-derived
subdivisions of the cortical surface into anatomically labeled regions. Desikan-Killiany
parcellates into 68 regions (34/hemisphere); Destrieux into 148 regions (74/hemisphere).
These provide the anatomical reference frame for converting scalp sensor clusters into
anatomically meaningful groupings when source localization is not performed.

**Volume conduction** — The passive spread of electrical potentials through the conductive
head tissues (brain, CSF, skull, scalp). Causes each scalp electrode to record a spatially
blurred mixture of signals from multiple underlying sources. Skull conductivity (~0.01 S/m)
is approximately 30x lower than brain conductivity, creating a strongly low-pass spatial
filter effect. This is the structural physics reason why sensor clusters are anatomically
imprecise proxies for cortical regions.

**Boundary element model (BEM)** — A computational head model representing the head as
nested conducting shells (scalp, skull, inner skull/brain). Used in Brainstorm for source
localization (forward model). Three-shell BEM is required for EEG (scalp and skull
conductivities matter); one-shell inner-skull BEM suffices for MEG (which is insensitive
to skull conductivity). BEM geometry is derived from segmented MRI surfaces.

**CT-MRI coregistration (rigid-body, 6 DOF)** — Registration of a post-implantation CT
scan to the pre-surgical MRI to determine the anatomical location of SEEG electrode contacts.
Rigid-body because the skull is effectively rigid relative to the brain post-implantation.
Coregistration accuracy of ≤1 mm is achievable with mutual information-based registration
(FSL FLIRT, ANTs). Contact localization error directly determines the precision of any
SEEG-based cluster anatomical assignment.

**FreeSurfer recon-all** — The FreeSurfer pipeline (motion correction, bias field correction,
skull stripping, white matter segmentation, surface tessellation, parcellation) that produces
the cortical surface model and atlas parcellation used in Brainstorm's source-space analysis.
Output is imported into Brainstorm from the FreeSurfer subjects/ directory. Surface normals
from this pipeline determine dipole orientations used in the BEM forward model.

**Fractional anisotropy (FA)** — A DTI scalar metric (range 0–1) reflecting white matter
fiber coherence. FA is used to characterize the structural integrity of white matter tracts
connecting the cortical regions that sensor clusters proxy. High FA indicates well-organized
myelinated axon bundles; reduced FA in epilepsy may indicate white matter damage along
propagation pathways. [EXPERT NOTE: FA is sensitive but not specific — reductions can
reflect demyelination, edema, axonal loss, or crossing fibers.]

**Arcuate fasciculus / Superior longitudinal fasciculus (SLF)** — Major association white
matter tracts connecting temporal and frontal cortices. These tracts structurally underlie
the conduction delays observed between temporal and frontal sensor clusters in auditory
paradigms. Tractography of these tracts via MRtrix3 (using CSD-based probabilistic or
deterministic streamlines) provides structural priors for interpreting inter-cluster
functional connectivity.

---

## MRI Pitfalls for Epilepsy Datasets

**MRI-negative epilepsy and sensor cluster analysis.** In MRI-negative focal epilepsy
(no visible lesion on standard T1/T2/FLAIR sequences), there is no MRI-derived anatomical
target to guide cluster definition. Clusters must be defined based on the electroclinical
hypothesis alone. This reduces the anatomical specificity of the cluster analysis and
increases the risk of missing focal activity by averaging it with adjacent normal-region
signals. High-resolution MRI (3T or 7T), post-processing morphometric analysis
(FreeSurfer cortical thickness asymmetry, junction analysis for FCD detection), and
multivariate voxel-based analysis may reveal subtle abnormalities that could retrospectively
justify a more focused cluster.

**Skull stripping errors near temporal lobe.** FreeSurfer's skull stripping step
(watershed algorithm) is known to fail in the temporal region in approximately 5–15% of
cases [UNCERTAIN: exact prevalence varies across datasets and FreeSurfer versions].
This produces incorrect inner skull BEM surfaces that distort the forward model, which in
turn corrupts any source-space analysis downstream of sensor clustering. Manual correction
of skull stripping (recon-all -autorecon2 with manual edits using tkmeditfv or freeview)
is required before BEM computation for temporal lobe epilepsy patients.

**Coregistration error in SEEG contact localization.** Rigid-body CT-MRI coregistration
can achieve ≤1 mm mean displacement error under ideal conditions, but errors of 2–4 mm
can occur if the CT has thick slices (>1.5 mm), if the patient head moved between pre- and
post-implantation imaging, or if the coregistration cost function is poorly initialized.
An error of 3 mm can shift a contact's apparent location from hippocampus CA1 to subiculum
or even entorhinal cortex — fundamentally changing its anatomical cluster assignment.
Always verify coregistration visually by overlaying CT and MRI in Brainstorm or ITK-SNAP.

**Sensor clusters masking focal high-frequency oscillations.** Focal cortical dysplasias
and epileptic foci generate high-frequency oscillations (HFOs: ripples 80–250 Hz, fast
ripples 250–500 Hz). When a dysplastic SEEG contact is included in a multi-contact cluster
and averaged with normal contacts, the HFO signal is diluted proportionally to the cluster
size (dilution factor = 1/N). Single-contact clusters or very small clusters should be
considered for any contact suspected of being within the seizure onset zone.

**Dipole orientation and sensor cluster sensitivity.** The cortical surface contains
both radial (gyral crown) and tangential (sulcal wall) dipoles. Scalp EEG clusters are
sensitive primarily to radial dipoles. Epileptic foci located in sulcal fundi (a common
location for type II FCD, which preferentially involves the base of sulci) may generate
predominantly tangential dipoles that are invisible to scalp EEG sensor clusters. MEG is
sensitive to tangential dipoles and provides complementary coverage. Neither modality sees
all cortical orientations equally — a fundamental limitation that cannot be overcome by
cluster design alone.

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
CT-MRI coregistration for SEEG electrode localization is a clinical procedure requiring
neurosurgical expertise. All structural imaging interpretation referenced here is in a
research and educational context only.
