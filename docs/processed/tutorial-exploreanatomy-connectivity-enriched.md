---
agent: connectivity-expert
source_tutorial: exploreanatomy
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 3 — Display the Anatomy

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.

---

## Connectivity Analysis Context

Tutorial 3 (ExploreAnatomy) is a foundational anatomical setup tutorial. It does not perform
any connectivity computation directly. However, every decision made in this tutorial — surface
selection, atlas choice, coordinate system verification, subcortical labeling, and
MRI/surface registration quality — has direct and substantial downstream consequences for the
validity, interpretability, and reproducibility of any functional or structural connectivity
analysis conducted in later pipeline stages.

The three primary connectivity-relevant operations in this tutorial are:

1. **Atlas-based parcellation selection** — determines the node set of all subsequent
   connectivity matrices (functional and structural).
2. **Subcortical structure labeling** — governs whether thalamic, hippocampal, and amygdalar
   nodes are included in connectivity graphs, which is critical for epilepsy network analysis.
3. **MRI/surface registration verification** — is the spatial accuracy gate that determines
   whether source-level connectivity estimates can be correctly mapped back to anatomy.

---

## Step-by-Step Expert Notes

---

### Step 1: Anatomy Folder and Default Surfaces

**Connectivity perspective:**
The default cortex surface set here becomes the scaffold on which source-level connectivity
nodes are defined. In functional connectivity workflows, the cortex surface is tessellated
into regions-of-interest (scouts/parcels) and the time-series extracted from each parcel
become the node signals fed into connectivity estimators (coherence, PLV, Granger, etc.).

The choice of surface resolution (e.g., Cortex_15002V vs. Cortex_336002V) has a direct
effect on parcellation granularity:

- A 15,002-vertex surface divided by the Desikan-Killiany atlas yields 68 cortical nodes.
- The same atlas on the 336k surface yields identical region labels but with many more
  vertices per region, enabling finer-grained intra-regional analysis or vertex-level
  connectivity mapping.

[EXPERT NOTE: For connectivity matrix computation, the operative question is not surface
resolution per se, but the number of scouts (parcels) used as nodes. Scout-averaged
time-series connectivity is computationally tractable at any surface resolution. Vertex-level
connectivity on a 336k surface produces a 336k x 336k matrix — computationally prohibitive
and rarely interpretable at that scale.]

**Volume conduction / reference note:** Not directly applicable at this step. However, the
surface choice indirectly affects spatial leakage correction: beamformer or MNE source
estimates (later tutorials) on a higher-resolution surface can, in principle, achieve better
spatial resolution before connectivity is computed, potentially reducing source-level
leakage.

**Epilepsy network application:**
For SEEG-based connectivity, the default cortex surface also governs where SEEG electrode
contacts are projected onto the cortex for anatomical labeling. Research studies on
epileptic networks (e.g., using directed connectivity to identify seizure onset zone
drivers) require accurate contact-to-parcel assignments. Choosing white matter vs. pial
surface as default shifts projected contact positions by several millimeters, which can
change atlas label assignments for contacts near gyral crowns or sulcal walls.

[UNCERTAIN: The exact magnitude of contact localization error introduced by surface type
choice (pial vs. white vs. mid) has not been quantified in a published Brainstorm-specific
validation study to this author's knowledge.]

**Graph theory integration:**
The surface tessellation and atlas define the node set V = {v1, v2, ..., vN} of the
brain graph G = (V, E). Every graph-theoretic metric (degree, clustering coefficient,
betweenness centrality, small-world index) is computed on this graph. Changing the atlas
from Desikan-Killiany (68 nodes) to Destrieux (148 nodes) does not merely add nodes — it
changes the entire topology of the graph, and all derived graph metrics will differ. Node
count affects characteristic path length normalization and small-world comparison against
random graph surrogates, which must be matched in node count to the empirical graph.

---

### Step 2: MRI Viewer — 2D Slice Navigation

**Connectivity perspective:**
This is a quality-control step with no direct connectivity computation. Its connectivity
relevance is that the MRI viewer is used to verify the accuracy of the voxel-to-millimeter
coordinate mapping:

    SCS_coords = R * MRI_coords + T

where R is a 3x3 rotation matrix and T a 3x1 translation vector defining the Subject
Coordinate System (SCS). This transformation is the foundation of all subsequent spatial
operations, including the computation of lead fields (used in source-based connectivity),
electrode projection, and MNI normalization.

**Volume conduction / reference note:**
Accurate SCS and MNI coordinate transformations are necessary for interpreting the physical
plausibility of volume conduction effects. In EEG, volume conduction from a source propagates
along anatomical pathways governed by head geometry — geometry defined by the MRI. An
incorrectly oriented MRI would generate a physically incorrect head model, resulting in
systematic errors in source separation and therefore in source-level connectivity estimates.

**Epilepsy network application:**
MNI coordinates obtained from the MRI viewer are used in group-level epilepsy network
studies to define common nodes across patients. Studies reporting connectivity differences
between drug-resistant and drug-responsive patients typically align individual anatomy to
MNI space precisely through this coordinate mapping chain.

[EXPERT NOTE: Comparison of epileptic network topologies across subjects requires all
individual brains to be registered to a common space (typically MNI152). Small errors in
MNI normalization, cumulative across the pipeline starting from MRI import, can degrade
group-level connectivity findings. This is a common source of variability in multi-site
studies.]

---

### Step 3: MRI in 3D — Orthogonal Slice Display

**Connectivity perspective:**
The 3D MRI slice viewer has indirect relevance to connectivity: it is used to inspect the
spatial relationship between cortical surfaces, subcortical structures, and electrode
implantation trajectories. For SEEG-based connectivity studies, neurosurgeons use this view
to verify that implanted electrode trajectories pass through intended target structures,
which defines which brain regions are sampled and therefore which nodes enter the
connectivity analysis.

**Epilepsy network application:**
Research suggests that SEEG sampling bias — the fact that only regions near electrode
contacts are sampled — introduces systematic gaps in epileptic network reconstruction.
Connectivity matrices derived from SEEG represent only the sampled subgraph of the full
brain network. Interpreting hub metrics or outflow centrality from a partial graph requires
caution: apparent hubs may reflect sampling density rather than true network architecture.

[EXPERT NOTE: This sampling limitation is intrinsic to SEEG-based connectivity and is not
resolved by any Brainstorm setting. Researchers should document the spatial coverage of
electrode implantation and discuss its effect on connectivity inferences explicitly in
publications.]

---

### Step 4: Surface Display and Visualization Controls

**Connectivity perspective:**
Sulcal depth information (SulciMap, curvature map) displayed here has a direct relationship
to connectivity. Sulcal depth is used in some parcellation schemes to distinguish gyral from
sulcal regions and, more importantly, is the basis for orientation-constrained source
modeling: cortical dipoles are constrained to be perpendicular to the local surface normal,
computed from the cross-product of face edges.

Orientation-constrained source models produce source time-series whose sign is determined
by the local surface normal direction. When computing connectivity between source-space
signals, sign ambiguity (two sources with the same functional state but opposite normal
orientations produce anti-correlated signals) can produce spurious apparent anti-correlation
or suppressed correlation. Approaches to manage this include:

- Flipping sign by absolute value of source orientation (loses directional information).
- Using power-based connectivity metrics (AEC: Amplitude Envelope Correlation) which are
  sign-insensitive.
- Using the imaginary part of coherence (Im(Cxy)), which is also sign-robust.

[EXPERT NOTE: The surface normal sign ambiguity problem in source-level connectivity is a
known issue in the MEG/EEG source imaging field. Studies computing connectivity from
Brainstorm MNE or beamformer source estimates should explicitly state how sign ambiguity
was handled. Unconstrained source models (three-orientation dipoles) avoid the sign problem
but at the cost of more complex connectivity metrics.]

**Volume conduction / reference note:**
Surface smoothing (display-only inflation) does not affect the source model used for
connectivity. However, a researcher inspecting the surface may mistake display smoothing
artifacts for true sulcal anatomy, leading to incorrect anatomical interpretation of source
locations.

**Graph theory integration:**
The VertConn sparse adjacency matrix stored in tess_*.mat files encodes the vertex-to-vertex
mesh topology. This matrix represents the geometric adjacency graph of the cortex surface
— which is distinct from the functional connectivity graph computed from neural time-series.
However, VertConn is used internally by Brainstorm for spatial smoothing of source maps and
can influence the effective spatial resolution of source estimates. Researchers using
surface-based graph diffusion methods (e.g., network propagation of epileptic activity
models) would use VertConn as the structural substrate.

---

### Step 5: Get Coordinates

**Connectivity perspective:**
The coordinate retrieval function is the primary interface for mapping brain locations
to standard space for connectivity node definition. In practice, this function is used to:

1. Extract MNI coordinates of SEEG electrode contacts for atlas labeling, defining which
   parcels each contact samples.
2. Verify that connectivity analysis nodes (atlas parcels) are correctly positioned in
   MNI space for cross-subject comparison.
3. Record seed region coordinates for seed-based functional connectivity analyses in
   source space.

The coordinate transformation chain is:

    MNI_coords = f(R * MRI_voxel_coords + T)

where f is the non-linear SPM12 deformation field. Any error in R or T (fiducial
misplacement) propagates through this chain into MNI coordinate errors, which in turn
affect atlas parcel assignments for electrode contacts.

**Epilepsy network application:**
SEEG contact localization is the entry point for patient-specific epileptic network
construction. Studies on epileptic network hubs (research hypothesis: seizure onset zone
nodes exhibit high betweenness centrality or outflow in directed connectivity) depend
entirely on the accuracy of contact-to-parcel assignments. The Get Coordinates function
enables this assignment by providing the anatomical label of the surface location closest
to each contact.

[EXPERT NOTE: Automated contact localization pipelines (e.g., using post-implantation CT
co-registered to MRI) typically achieve sub-millimeter localization accuracy. Manual
coordinate extraction via the Get Coordinates function is appropriate for verification
but not for large-scale automated pipelines. For research-grade SEEG connectivity studies,
dedicated contact localization tools (e.g., GARDEL, iElectrodes, or Brainstorm's own SEEG
localization module) should be used and their accuracy characterized.]

---

### Step 6: Subcortical Regions — Volume Parcellation (ASEG)

**Connectivity perspective:**
The ASEG parcellation is the primary mechanism for including subcortical structures as
nodes in whole-brain connectivity analyses. Without ASEG-derived subcortical nodes,
connectivity matrices would be restricted to cortical parcels and miss potentially critical
network components.

Subcortical structures of highest connectivity relevance in epilepsy network research:

| Structure | Connectivity role |
|---|---|
| Hippocampus (bilateral) | Core node in mesial temporal lobe epilepsy networks; often shows highest eigenvector centrality in temporal networks |
| Amygdala (bilateral) | Strongly connected to hippocampus and prefrontal cortex; implicated in fear/emotion seizure semiology networks |
| Thalamus (bilateral) | Central relay hub; thalamocortical connectivity is a key mechanism in generalized and focal epilepsies |
| Putamen/caudate | Basal ganglia; emerging evidence for role in modulating seizure propagation [CITATION NEEDED] |

[EXPERT NOTE: The thalamus occupies a structurally privileged position as a network hub
in virtually all published structural connectivity analyses of the human brain. Research
suggests that thalamocortical functional connectivity is altered in multiple epilepsy
syndromes, including juvenile myoclonic epilepsy and temporal lobe epilepsy. However,
specific connectivity signatures discriminating epilepsy subtypes remain investigational
and have not been validated for clinical use.]

**Volume conduction / reference note:**
Subcortical sources are deep and therefore spatially separated from scalp EEG electrodes.
Volume conduction from deep structures is attenuated by distance and by the resistivity
of intervening tissue layers. Detecting subcortical connectivity contributions from scalp
EEG is limited by the low signal-to-noise ratio of deep sources. SEEG or stereoEEG
recordings that sample these structures directly avoid this problem.

**Graph theory integration:**
Adding subcortical nodes substantially changes graph-theoretic properties of the brain
network. The thalamus typically emerges as a high-degree, high-betweenness centrality
node (hub) in structural connectivity graphs derived from diffusion tractography. If
thalamic nodes are excluded from a functional connectivity analysis, any hub metrics
derived from the remaining cortical-only graph are incomparable to published whole-brain
connectivity studies. Researchers should specify whether subcortical nodes are included
and document the complete node set as part of methods reporting.

---

### Step 7: Subcortical Regions — Surface Tessellation

**Connectivity perspective:**
Three-dimensional surface meshes of subcortical structures enable source modeling within
those structures — a prerequisite for source-level connectivity estimation involving
deep regions. When these surfaces are used as source spaces (advanced Brainstorm deep
atlas tutorials), SEEG contacts inside the hippocampus or amygdala can be modeled as
sources on the surface mesh and their time-series included in connectivity matrices.

The tess2mri_interp matrix ([Nvoxels x Nvertices]) is the computational bridge enabling:

- Projection of surface-based source estimates onto MRI voxel space for visualization.
- Projection of MRI-based parcellation labels onto surface vertices for atlas assignment.
- Interpolation enabling connectivity maps to be displayed as anatomical overlays.

[EXPERT NOTE: Subcortical surface meshes from FreeSurfer ASEG are derived from volumetric
labels via tessellation (likely marching cubes or equivalent algorithm [UNCERTAIN: exact
algorithm not specified in Brainstorm or FreeSurfer documentation reviewed]). The resulting
surfaces are not as topologically clean as cortical pial surfaces. Researchers using these
meshes as source spaces should inspect them for topological defects (holes, self-
intersections) before using them in source-level connectivity pipelines.]

**Epilepsy network application:**
Research in mesial temporal lobe epilepsy suggests that hippocampal-neocortical connectivity
patterns, estimated from iEEG/SEEG recordings, differ between the epileptogenic and
contralateral hemispheres. Surface tessellation of the hippocampus enables spatial mapping
of these asymmetric connectivity patterns onto the structure's three-dimensional geometry,
potentially revealing spatial gradients of functional connectivity within the hippocampus
itself. This is an active research area. [CITATION NEEDED: hippocampal SEEG connectivity
spatial gradient studies]

---

### Step 8: MRI/Surface Registration Check

**Connectivity perspective:**
The MRI/surface registration check is the quality gate most critical for source-level
connectivity validity. The check verifies that the sparse interpolation matrix
tess2mri_interp correctly maps between surface vertices and MRI voxels. Any systematic
misregistration propagates errors through the entire source connectivity pipeline:

    Misregistration → Incorrect lead field → Incorrect source estimate → Invalid connectivity

The mathematical relationship is: if surface vertex k is displaced by vector delta from
its true cortical position, the corresponding row of the lead field matrix L shifts the
predicted scalp topography of a source at that vertex toward a different brain location.
Connectivity estimated between misregistered sources may appear to reflect coupling between
anatomically incorrect regions.

[EXPERT NOTE: A common rule of thumb in the MEG/EEG source modeling community is that
MRI/surface registration errors above approximately 3-5mm produce clinically significant
source localization errors. For connectivity studies — where errors at two nodes combine —
the effective spatial error budget is correspondingly tighter. There is no universally
accepted threshold; researchers should report registration error metrics as part of methods.]

[UNCERTAIN: The Brainstorm documentation does not specify a quantitative threshold for
acceptable MRI/surface misalignment in the registration check. The check is currently
visual inspection only, which is subjective and not reproducible across analysts.]

**Volume conduction / reference note:**
The head model computed from the registered surfaces defines the volume conduction model
(boundary element method or finite element method). Volume conduction correction methods
applied to connectivity (imaginary coherence, PLI, wPLI) reduce but do not eliminate
the dependence of connectivity estimates on the accuracy of the lead field. A poorly
registered MRI/surface pair produces a systematically incorrect lead field, which cannot
be corrected post-hoc by imaginary coherence or PLI.

**Graph theory integration:**
Registration accuracy determines the spatial precision of node placement in the brain
graph. In graph-theoretic analyses of epileptic networks, the precise spatial location
of putative hub nodes is used to guide surgical planning hypotheses (research context
only). Inaccurate node placement due to registration error could misidentify hub
candidates anatomically.

---

## Key Connectivity Concepts Introduced

| Concept | Formula / Definition | Assumptions / Limitations | Epilepsy Research Use |
|---|---|---|---|
| Atlas-based node definition | Nodes V = parcels from Desikan-Killiany / Destrieux / ASEG | Atlas choice determines node count and topology; graph metrics are not comparable across atlases | Defines epileptic network nodes for seizure onset zone characterization |
| Surface normal orientation constraint | Dipole direction n = normalized (face_edge1 x face_edge2) | Sign ambiguity: two dipoles with opposite normals appear anti-correlated in connectivity | Must be handled before sign-sensitive connectivity metrics are applied to source estimates |
| MNI normalization for group connectivity | MNI = f(R * voxel + T) via SPM12 deformation | Non-linear registration accuracy varies by individual anatomy; abnormal brains (atrophy, dysplasia) may register poorly | Required for cross-patient epileptic network comparison |
| tess2mri_interp | Sparse [Nvoxels x Nvertices] matrix | Registration error propagates into source estimates; cached matrix must be refreshed after re-registration | Enables source estimate projection onto MRI for connectivity visualization |
| VertConn | Sparse vertex adjacency matrix | Encodes geometric graph of cortex surface, not functional connectivity | Used in surface-based network propagation models |

---

## Multimodal Connectivity Integration Notes

Tutorial 3 establishes the anatomical substrate required for multimodal connectivity
integration. The specific integration points are:

**Functional + Structural Connectivity:**
- Structural connectivity: derived from diffusion MRI tractography, represents white matter
  fiber density between atlas parcels. The parcels (Desikan-Killiany, Destrieux) defined
  on the FreeSurfer cortical surface in this tutorial are the same parcels used as
  tractography endpoints in structural connectome pipelines.
- Functional connectivity: estimated from EEG/MEG source time-series, projected onto the
  same atlas parcels.
- Integration: structure-function coupling analysis (correlation of structural connectivity
  matrix with functional connectivity matrix across parcel pairs) requires that both
  matrices share an identical node set. This is only possible if the same atlas and surface
  are used in both pipelines — a choice made in this tutorial.

[EXPERT NOTE: Structure-function coupling is typically quantified by the Pearson correlation
between upper triangles of the structural connectivity matrix (SC) and functional
connectivity matrix (FC): r(SC, FC). Studies in healthy cohorts report r approximately
0.3-0.6 depending on frequency band and connectivity metric. In epilepsy, research suggests
reduced structure-function coupling in regions involved in seizure networks, but this
remains an active research question. [CITATION NEEDED: SC-FC coupling in epilepsy]]

**Atlas choice and its consequences for connectivity reproducibility:**
Different atlases (Desikan-Killiany 68 nodes, Destrieux 148 nodes, DKT, ASEG subcortical)
produce non-comparable connectivity matrices. A connectivity finding reported using one
atlas cannot be directly compared to a finding using a different atlas, even if both use
the same raw data. The field has not converged on a standard atlas for epilepsy network
studies, which limits cross-study comparability.

[EXPERT NOTE: Multi-scale connectivity analysis — computing connectivity matrices at
multiple atlas resolutions and testing whether graph-theoretic conclusions are stable
across resolutions — is considered best practice in connectomics research but is rarely
reported in epilepsy network studies. Researchers should consider atlas sensitivity
analyses as part of robust connectivity workflows.]

**SEEG-specific multimodal integration:**
The coordinate systems verified in this tutorial (SCS, MNI) are used to:
1. Localize SEEG contacts to atlas parcels (atlas-based node definition).
2. Co-register post-implantation CT (contact positions) to pre-implantation MRI (anatomy).
3. Map functional connectivity estimated between SEEG contacts onto the structural
   connectome for comparison.

This chain makes Tutorial 3's anatomical setup the critical foundation for all subsequent
SEEG-based multimodal connectivity analyses.

---

## Summary of Connectivity-Relevant Limitations

1. **Atlas dependence:** All connectivity metrics and graph measures derived later are
   contingent on the atlas selected here. This choice should be pre-registered or explicitly
   justified in research methods.

2. **Registration accuracy:** Visual-only MRI/surface registration check is subjective.
   Quantitative registration error metrics are not currently reported by Brainstorm's
   built-in check. [CONTENT GAP: No quantitative registration error metric reported]

3. **Subcortical node inclusion:** Excluding ASEG-based subcortical nodes from connectivity
   analyses produces an incomplete network graph. All graph-theoretic metrics from such
   analyses are specific to the cortex-only subgraph and should not be described as
   "whole-brain" network properties.

4. **Surface normal sign ambiguity:** Orientation-constrained source models produce
   sign-ambiguous time-series that must be handled before sign-sensitive connectivity metrics
   are applied.

5. **Sampling bias in SEEG:** SEEG-based connectivity matrices represent only the
   sampled subgraph of the full brain network. Apparent hub nodes in SEEG connectivity
   analyses may reflect sampling density.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All epilepsy network claims above use hedged language — they reflect research findings
and hypotheses, not established clinical standards of care.

---

CONNECTIVITY ENRICHMENT: docs/processed/tutorial-exploreanatomy-connectivity-enriched.md
