---
agent: connectivity-expert
source_tutorial: importanatomy
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 2 — Import the Subject Anatomy

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All clinical interpretations require integration with full clinical evaluation by qualified teams.

---

## Connectivity Analysis Context

Tutorial 2 is the anatomical foundation for every connectivity analysis performed in
Brainstorm. Although no connectivity metric is computed in this tutorial, every subsequent
functional connectivity (coherence, PLV, PDC, AEC) and structural connectivity
(tractography-based, FA-weighted) analysis depends directly on the outputs produced here.

The four critical outputs — the cortical mesh, the head surface, the Subject Coordinate
System (SCS), and the MNI normalization transform — serve as the anatomical substrate upon
which all source-projected connectivity results are expressed and compared.

This tutorial engages with connectivity in three specific and foundational ways:

1. **Source space definition:** The cortical mesh defines the nodes in source-level functional
   connectivity graphs. The vertex count chosen here directly determines the spatial resolution
   of all connectivity maps derived from source estimation.

2. **Atlas-based region of interest (ROI) definition:** The FreeSurfer parcellations and ASEG
   subcortical atlas imported here define the anatomical ROIs used to construct connectivity
   matrices. The choice of parcellation (Desikan-Killiany, Destrieux, ASEG) determines the
   number and anatomical labeling of nodes in the connectivity graph.

3. **Cross-subject normalization prerequisite:** MNI normalization computed here is the
   prerequisite for group-level functional and structural connectivity analyses, including
   normative connectome comparisons relevant to epilepsy network research.

---

## Step-by-Step Expert Notes

### Step 1: Create a New Subject

**Connectivity perspective:** This step has no direct connectivity computation. However, the
subject entity is the container that will eventually hold both functional data (EEG/MEG/SEEG
time series) and anatomical data (surfaces, MRI, coordinate transforms). The separation of
anatomy from functional data in Brainstorm's database architecture allows connectivity analyses
to project functional results onto anatomical spaces and compare across modalities — a
prerequisite for multimodal connectivity integration.

**Volume conduction / reference note:** Not applicable at this step.

**Epilepsy network application:** In epilepsy research, the subject container must correctly
associate pre-operative structural MRI with post-implant SEEG electrode coordinates and
ictal/interictal recordings. Errors at the subject-creation level (e.g., mismatched subject
names or protocol assignments) can corrupt the anatomy-functional linkage for all downstream
network analyses.

**Graph theory integration:** Not applicable at this step.

---

### Step 2: Import the FreeSurfer Anatomy Folder

**Connectivity perspective:** This is the single most consequential step for source-level
connectivity analysis. The cortical mesh imported here defines the **source space** — the set
of candidate dipole locations from which neural activity, and therefore connectivity, will be
estimated.

The cortical mesh is the node set of the source-level connectivity graph:

- **Nodes:** cortical surface vertices (default 15,000; range approximately 5,000–75,000)
- **Edges:** pairwise connectivity values (coherence, PLV, AEC, Granger, etc.) computed
  between all or selected vertex pairs
- **Node reduction for connectivity matrices:** In practice, vertices are grouped into atlas
  parcels (e.g., Desikan-Killiany 68 regions, Destrieux 148 regions, ASEG subcortical
  structures) to produce tractable N×N connectivity matrices where N equals the number of
  atlas parcels

[EXPERT NOTE: Computing all-to-all vertex-level connectivity on a 15,000-vertex mesh would
yield a 15,000×15,000 matrix (~225 million pairs). This is computationally prohibitive for
most metrics. Atlas-based parcellation reduces this to manageable dimensions (e.g., 68×68 or
148×148 matrices) while sacrificing spatial resolution. The choice of parcellation is a
research design decision with no single correct answer.]

**Surface decimation and connectivity resolution:** The mesh decimation from FreeSurfer's
~336,000-vertex pial surface to the Brainstorm default of 15,000 vertices preserves topology
but reduces spatial resolution. For connectivity analyses requiring fine-grained spatial
discrimination (e.g., within-lobe connectivity in epilepsy), higher vertex counts (up to
75,000) may be warranted at the cost of substantially increased computation time.

[UNCERTAIN: The exact relationship between cortex mesh vertex count and functional
connectivity estimation accuracy has not been systematically characterized in published
Brainstorm validation studies known to this agent at the knowledge cutoff date. Higher vertex
counts do not necessarily improve connectivity accuracy if the underlying source estimation
is resolution-limited by sensor count or noise.]

**ASEG subcortical atlas import:** Importing FreeSurfer with the "Volume atlases" option adds
subcortical structures (thalamus, hippocampus, amygdala, basal ganglia, etc.) as additional
nodes in the source model. These structures are particularly relevant for epilepsy network
analyses because:

- The hippocampus is the primary seizure onset zone in mesial temporal lobe epilepsy (the
  most common form of drug-resistant focal epilepsy)
- Thalamic nuclei are hypothesized relay nodes in seizure propagation networks
- Subcortical-cortical connectivity (e.g., thalamo-cortical coherence) is an active research
  area for epilepsy network characterization

[EXPERT NOTE: ASEG is a volumetric atlas. Subcortical nodes in Brainstorm are represented as
volume-based source models, not surface meshes, which means different forward model assumptions
apply compared to cortical surface sources. This difference propagates into any connectivity
estimate involving subcortical nodes.]

**Tractography prerequisite:** Although Brainstorm does not perform diffusion MRI tractography
(this belongs to the mri-dti-expert domain), the cortical mesh imported here serves as the
endpoint definition for white matter streamlines when structural connectivity matrices are
constructed. The same atlas parcels used to group cortical surface vertices for functional
connectivity are used to define streamline endpoints for structural connectivity, enabling
direct structure-function comparisons. [UNCERTAIN: Brainstorm's native structural connectivity
pipeline is not fully documented in the AllIntroduction series; the extent to which
Tutorial 2 anatomy outputs are directly consumed by tractography-based structural connectivity
tools within Brainstorm requires verification against Brainstorm's connectivity-specific
documentation.]

**Volume conduction / reference note:** Not directly applicable at this step, but the cortex
mesh quality affects the accuracy of the forward model (Tutorial 20), which in turn determines
how well volume conduction is modeled and partially corrected for in source-projected
connectivity analyses.

**Epilepsy network application:** Cortical surface quality directly affects SEEG/MEG source
localization accuracy for seizure onset zone (SOZ) mapping. Research suggests that higher
spatial resolution in cortical meshes improves the ability to discriminate adjacent gyral and
sulcal sources, which can be relevant for distinguishing SOZ from adjacent eloquent cortex.
[CITATION NEEDED: specific papers validating mesh resolution effects on source localization
accuracy in epilepsy cohorts]

**Graph theory integration:** The imported atlas parcellations establish the node set for
graph-theoretic analyses of epileptic networks. The ASEG parcellation adds subcortical nodes,
enabling computation of network metrics (degree, betweenness centrality, clustering
coefficient) that include subcortical relay structures — nodes which the hub hypothesis
suggests may have disproportionately high betweenness centrality in epileptic networks.

---

### Step 3: Set Fiducial Points in MRI Viewer

**Connectivity perspective:** The Subject Coordinate System (SCS) defined by the three
fiducial points (NAS, LPA, RPA) is the coordinate system in which all source-level
connectivity results are initially expressed. The SCS defines the rigid-body transformation
from MRI voxel space to a subject-specific millimeter space aligned with anatomical axes.

Formally, the transformation is:

```
r_SCS = R · r_MRI + T
```

where R is a 3×3 rotation matrix derived from the three fiducial vectors and T is a
3×1 translation vector to the SCS origin. Fiducial placement errors propagate directly into
this transformation, degrading the accuracy of:

- Sensor-to-MRI coregistration (Tutorial 4)
- Forward model accuracy (Tutorial 20)
- Source estimation accuracy (Tutorial 22)
- Source-level connectivity spatial precision (Tutorial 24 and beyond)

[EXPERT NOTE: For functional connectivity analysis, the SCS accuracy determines the spatial
precision with which connectivity maps can be localized on the cortex. An error of 5mm in
fiducial placement can degrade source localization by approximately 1cm or more, depending
on the source estimation method and sensor array geometry. For SEEG-based connectivity in
epilepsy, where precise localization relative to implanted electrodes is required, fiducial
accuracy is critical.]

**Volume conduction / reference note:** Fiducial accuracy affects forward model computation,
which directly determines how well volume conduction (the spread of electrical potentials
through tissue) is modeled. In EEG source modeling, the forward model encodes the volume
conduction effects; an inaccurate forward model means volume conduction effects are not
correctly separated from true source activity, inflating apparent connectivity between
spatially adjacent regions.

**Epilepsy network application:** In SEEG-based epilepsy research, the SCS is the coordinate
system used to co-register post-implant CT electrode positions onto the pre-operative MRI.
Errors in SCS definition cascade into errors in electrode localization, which directly affect
the accuracy of network analyses that use electrode positions to define connectivity nodes.
Research on connectivity-based SOZ prediction depends critically on accurate electrode
co-registration. [EXPERT NOTE: This is a research application; connectivity-based SOZ
prediction is investigational and not a validated clinical tool.]

**Graph theory integration:** Fiducial accuracy determines the spatial reliability of node
positions in anatomically-defined connectivity graphs. Betweenness centrality and hub
detection results are sensitive to node assignment accuracy — if a source is mislocalized to
the wrong parcel, its contribution to the network topology is misattributed.

---

### Step 4: Compute MNI Normalization

**Connectivity perspective:** MNI normalization is the prerequisite for group-level functional
and structural connectivity analyses. It provides the mapping from subject-specific anatomy to
a common reference space, enabling:

1. **Cross-subject connectivity comparisons:** Connectivity matrices from multiple subjects can
   be averaged or statistically compared only after transforming source locations to a common
   coordinate system. MNI space provides this common reference.

2. **Atlas-based ROI definition in standard space:** Many published connectivity atlases
   (AAL, Brainnetome, Schaefer parcellations) are defined in MNI space. MNI normalization
   allows application of these atlases to the subject's anatomy without manual parcellation.

3. **Normative connectome comparisons:** Comparing an individual patient's epileptic network
   to a normative (healthy control) connectome requires both to be expressed in the same
   coordinate space.

The maff8 method computes a 12-parameter affine transformation (3 translations, 3 rotations,
3 scales, 3 shears) that minimizes the intensity difference between the subject MRI and the
MNI ICBM152 template using the SPM12 unified segmentation framework (Ashburner and Friston,
NeuroImage, 2005).

[EXPERT NOTE: The maff8 affine normalization is adequate for reporting source locations in
MNI coordinates and for group-level comparisons in population studies where individual
anatomical variation is acceptable. However, for precise atlas-based parcellation in subjects
with significant brain abnormalities (e.g., focal cortical dysplasia, post-surgical cavities,
large lesions) — which are common in drug-resistant epilepsy — affine normalization may
produce poor alignment in affected regions. Non-linear normalization (SPM12 segment method)
should be considered in these cases, though it increases computation time and requires SPM12
installation.]

[UNCERTAIN: The specific accuracy of maff8 versus non-linear normalization for atlas-based
parcellation in epilepsy patients with structural lesions has not been systematically evaluated
in published Brainstorm-specific literature known to this agent. This is an important
methodological gap for epilepsy connectivity research.]

**Volume conduction / reference note:** MNI normalization does not directly address volume
conduction. However, it enables the application of MNI-space tissue probability maps
(gray matter, white matter, CSF) which are used by the forward model to account for
conductivity differences across head compartments.

**Epilepsy network application:** MNI coordinates allow reporting seizure onset zone locations
in standard space for comparison with published epilepsy cohorts and surgical outcome
databases. Research suggests that SOZ locations in MNI space can be compared across
institutions, enabling multi-center studies of epileptic network topography.
[CITATION NEEDED: multi-center epilepsy network studies using MNI-space SOZ coordinates]

Importantly, MNI normalization also enables application of the Epileptogenicity Index (EI,
Bartolomei et al.) in standard space — a time-frequency measure of how early a region shows
ictal activity, used to rank putative SOZ nodes. EI computation itself requires accurate
source-level data, but comparison across subjects requires MNI normalization.
[CITATION NEEDED: Bartolomei et al., Epileptogenicity Index original publication]

**Graph theory integration:** MNI normalization enables the construction of group-average
connectivity graphs. Graph theory metrics (degree, clustering coefficient, betweenness
centrality, small-world index) can be computed per subject and then compared across groups
(e.g., responders vs. non-responders to surgery) using MNI-normalized node assignments.
This is the methodological basis for connectivity-based surgery outcome prediction research,
which is currently investigational.

---

## Key Connectivity Concepts Introduced

### Source Space (Cortical Mesh)

**Definition:** The set of candidate dipole locations from which source-level connectivity is
estimated; in Brainstorm, defined by the vertices of the downsampled cortical surface mesh.

**Formula/Parameters:** N vertices (default 15,000); grouped into parcels for connectivity
matrix construction. Connectivity matrix dimensionality = P×P where P is the number of atlas
parcels.

**Assumptions:** Cortical sources can be modeled as dipoles constrained to the cortical
surface; surface mesh accurately represents true cortical geometry after FreeSurfer
reconstruction and mesh decimation.

**Limitations:** Mesh decimation reduces spatial resolution; subcortical sources require
separate volume-based models; accuracy depends on FreeSurfer segmentation quality; highly
gyrified regions may be underrepresented at low vertex counts.

**Epilepsy use:** Defines spatial precision of SOZ localization and epileptic network node
positions.

---

### Atlas Parcellation as Connectivity Graph Node Set

**Definition:** A labeling scheme assigning cortical surface vertices (and optionally
subcortical volume voxels) to named anatomical regions; each region becomes a node in the
connectivity graph.

**Common parcellations available via FreeSurfer import:**
- Desikan-Killiany: 68 cortical regions (34 per hemisphere)
- Destrieux: 148 cortical regions (74 per hemisphere)
- ASEG: subcortical structures (~35 labels)

**Assumptions:** Vertices within a parcel share sufficient functional homogeneity to be
treated as a single connectivity node; parcel boundaries are anatomically meaningful for the
research question.

**Limitations:** Parcel boundaries are anatomical, not functional; epileptic networks do not
respect anatomical boundaries; parcels vary substantially in surface area; the choice of
parcellation changes connectivity matrix dimensions and graph topology metrics.
[EXPERT NOTE: There is no consensus on the optimal parcellation scheme for epilepsy
connectivity research. Coarser parcellations (68 regions) produce more stable connectivity
estimates but less spatially precise results.]

**Epilepsy use:** Atlas parcels define the nodes for epileptic network graph analysis,
including computation of betweenness centrality to identify putative network hubs.

---

### Subject Coordinate System (SCS) and Connectivity Spatial Precision

**Definition:** Orthogonal coordinate system defined by three fiducial points (NAS, LPA, RPA)
providing the spatial reference frame for all source and connectivity results.

**Formula:** r_SCS = R · r_MRI + T (R: 3×3 rotation, T: 3×1 translation)

**Assumptions:** Fiducial points are correctly identified; MRI is free of geometrical
distortion; transformation is rigid (no scaling or shearing).

**Limitations:** Fiducial placement error of 5mm can degrade source localization by ~1cm;
errors propagate into all downstream connectivity spatial estimates; cannot be retrospectively
corrected without re-importing anatomy.

**Epilepsy use:** Determines spatial precision of connectivity node localization relative to
implanted SEEG electrodes and surgical targets.

---

### MNI Normalization and Group-Level Connectivity

**Definition:** Affine or non-linear spatial transformation mapping subject MRI to MNI ICBM152
standard space, enabling cross-subject and atlas-based analyses.

**Formula (affine, maff8):** 12-parameter affine transformation minimizing:
sum_voxels [ I_subject(T(x)) - I_template(x) ]^2 with SPM12 tissue regularization.

**Assumptions:** Subject brain shape is adequately approximated by an affine deformation of
the MNI template; tissue contrast is sufficient for registration; no large structural
abnormalities in critical registration regions.

**Limitations:** Affine normalization inadequate for subjects with focal lesions, large tumors,
or post-surgical cavities (common in drug-resistant epilepsy cohorts); non-linear normalization
recommended for these cases; normalization accuracy degrades near large abnormalities
regardless of method.

**Epilepsy use:** Required for multi-subject epileptic network studies, normative connectome
comparisons, and reporting SOZ locations in standard space for cross-institutional comparison.

---

## Multimodal Connectivity Integration Notes

Tutorial 2 creates the anatomical substrate for multimodal connectivity integration in two
complementary ways:

### Functional-Structural Connectivity Integration

The cortical mesh and atlas parcellations imported here will serve as the node definitions
for both:

- **Functional connectivity matrices** (coherence, PLV, AEC, Granger causality) derived from
  EEG, MEG, or SEEG time series projected onto the cortical surface
- **Structural connectivity matrices** (streamline count, FA-weighted streamline density)
  derived from diffusion MRI tractography using the same parcel boundaries as streamline
  endpoints

This common anatomical substrate enables direct comparison of functional and structural
connectivity: the degree to which functional connectivity (measured during interictal or ictal
periods) follows structural connectivity (measured by white matter tracts) is an active
research question in epilepsy network analysis. Research suggests that epileptic propagation
pathways show higher structural-functional connectivity coupling than non-epileptic networks,
though this finding requires replication. [CITATION NEEDED: structural-functional coupling
in epileptic propagation networks]

### MNI Space as the Common Reference for Multimodal Fusion

MNI normalization (Step 4) provides the spatial common reference for fusing:

- Source-level functional connectivity maps (from EEG/MEG/SEEG)
- Tractography-based structural connectivity matrices (from diffusion MRI)
- FDG-PET hypometabolism maps (metabolic network correlates)
- fMRI resting-state connectivity (BOLD-based functional connectivity)

[EXPERT NOTE: Multimodal fusion requires not only a common coordinate system (MNI space) but
also careful consideration of the different temporal and spatial resolutions of each modality.
EEG/SEEG functional connectivity captures millisecond-scale dynamics at electrode spatial
scale; fMRI BOLD connectivity captures second-scale hemodynamic fluctuations at millimeter
scale; tractography captures static structural white matter organization. These modalities
are complementary, not interchangeable, and their joint interpretation requires explicit
modeling of cross-modality relationships.]

### Subcortical Network Nodes

The ASEG subcortical atlas imported in Step 2 adds hippocampus, amygdala, thalamus, and
basal ganglia as nodes in both functional and structural connectivity graphs. This is
particularly important for mesial temporal lobe epilepsy research, where the hippocampus is
the primary SOZ and thalamic connectivity is hypothesized to mediate seizure generalization.
[EXPERT NOTE: Subcortical node connectivity estimates from surface EEG are subject to greater
uncertainty than cortical estimates due to the depth of these structures and the limited
sensitivity of scalp sensors to deep sources. SEEG electrodes implanted near subcortical
structures provide far more reliable connectivity estimates for these nodes.]

---

## Summary of Connectivity Prerequisites Established by This Tutorial

| Output of Tutorial 2 | Connectivity Use |
|---|---|
| Cortical surface mesh (15,000 vertices) | Defines source space nodes for all source-level connectivity |
| Atlas parcellations (Desikan, Destrieux, ASEG) | Defines ROI nodes for functional and structural connectivity matrices |
| Head surface mesh | Required for EEG forward model, which corrects for volume conduction in source-level connectivity |
| Subject Coordinate System (SCS) | Spatial reference frame for all connectivity results; determines co-registration accuracy with sensors and electrodes |
| MNI normalization transform | Enables group-level connectivity analysis, normative comparisons, atlas-based parcellation in standard space |

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All connectivity-based SOZ prediction and surgery outcome research is investigational.
Clinical decisions require full evaluation by qualified multidisciplinary epilepsy teams.

CONNECTIVITY ENRICHMENT: docs/processed/tutorial-importanatomy-connectivity-enriched.md
