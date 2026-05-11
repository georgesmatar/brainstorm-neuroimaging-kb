---
agent: mri-dti-expert
source_tutorial: exploreanatomy
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 3 — Display the Anatomy

---

## Structural Neuroimaging Context

Tutorial 3 is the structural neuroimaging gateway to the entire Brainstorm pipeline. Before any
source localization, head model computation, or connectivity analysis is meaningful, the
practitioner must understand exactly what data objects they are looking at: what a T1-weighted
MRI volume physically encodes, why FreeSurfer produces multiple surface representations of the
same cortex, what the Desikan-Killiany atlas actually parcellates (and why it sometimes fails),
and why coordinate system choices made here propagate errors forward into every downstream step.

This tutorial engages with the following structural imaging domains:

- T1w MRI contrast physics and tissue segmentation
- FreeSurfer cortical surface reconstruction outputs (pial, white, mid, inflated)
- Cortical parcellation atlases (Desikan-Killiany, Destrieux, DKT)
- Subcortical segmentation (ASEG) and surface tesselation
- MNI space normalization and fiducial-based Subject Coordinate System (SCS)
- MRI-to-surface registration accuracy — the foundational quality gate for source modeling
- Surface mesh topology: vertices, faces, normals, curvature, sulcal maps

---

## Step-by-Step Expert Notes

### Step 1: Anatomy Folder and Default Surfaces

**Neuroimaging perspective:**
The anatomy folder in Brainstorm mirrors the output of `recon-all` from FreeSurfer. When
`recon-all` completes successfully, the `subjects/<subjectname>/` directory contains (among other
things): `surf/lh.white`, `surf/lh.pial`, `surf/lh.inflated`, `label/lh.aparc.annot`
(Desikan-Killiany), `label/lh.aparc.a2009s.annot` (Destrieux), and `mri/aseg.mgz`
(subcortical segmentation). Brainstorm ingests all of these and converts them to `.mat` files.

The surfaces present in the anatomy folder represent a resolution hierarchy that is a key
architectural decision in FreeSurfer:

| Surface name (approx.) | Vertex count | Use |
|---|---|---|
| Cortex_336000V | ~336,000 | Full-resolution pial; maximum anatomical fidelity |
| Cortex_15002V | ~15,000 | Low-resolution downsampled; default for source modeling |
| Cortex_8000V | ~8,000 | Very coarse; sometimes used for rapid prototyping |

The downsampling from ~336k to ~15k vertices is performed by Brainstorm using a
surface resampling algorithm (iterative vertex removal preserving topology). This is
distinct from FreeSurfer's own `mris_remesh` tool but achieves a similar goal: preserving
sulcal/gyral topology at reduced computational cost.

[EXPERT NOTE: The 15,002-vertex surface is not a biologically meaningful boundary. It is a
practical compromise: enough vertices to approximate gyral-scale anatomy (~5-10mm spatial
resolution of cortical sources) without making the forward model matrix prohibitively large.
For SEEG contact projection requiring sub-centimeter precision, the full-resolution surface
should be used.]

**Common mistakes:**
Setting the high-resolution (~336k vertex) surface as the default cortex. This forces
Brainstorm to compute a lead-field matrix with ~336,000 columns, which is computationally
intractable with most BEM solvers on standard hardware. The default 15k surface is the
appropriate choice for EEG/MEG source modeling in most research contexts.

**CT/MRI-specific considerations:**
The surfaces visible here are derived exclusively from the T1w MRI. T1 contrast (white matter
bright > gray matter > CSF dark, at standard 3T field strength with MPRAGE or SPGR sequences)
is what drives FreeSurfer's tissue classification. If the input T1w had poor gray-white
contrast (e.g., due to scanner heterogeneity, excessive head motion, or incorrect flip angle),
the surfaces will be inaccurate regardless of what Brainstorm displays.

**Epilepsy structural imaging connection:**
For presurgical SEEG planning, having access to both high- and low-resolution surfaces matters.
The low-resolution surface is used computationally (source modeling); the high-resolution surface
is used visually (confirming electrode contact positions relative to sulcal walls). Patients with
focal cortical dysplasia (FCD) Type II may show abnormal sulcal depth or blurring of the
gray-white junction on the surface that is detectable when overlaying the FreeSurfer surface on
the T1 in the MRI viewer — a qualitative indicator that the surface reconstruction in that region
may be imprecise.

---

### Step 2: MRI Viewer — 2D Slice Navigation

**Neuroimaging perspective:**
The MRI displayed in the Brainstorm viewer is a T1-weighted volume that has already undergone
several preprocessing steps during `recon-all`:

1. Motion correction (averaging multiple T1 runs if provided): aligns repeated acquisitions to
   reduce motion artifact.
2. Talairach transform: an affine transform to align the MRI to the Talairach coordinate system
   (anterior commissure — posterior commissure line). This is an internal FreeSurfer step and
   is largely superseded by MNI normalization in modern pipelines.
3. Bias field correction (non-uniformity correction): removes the slow spatial variation in
   signal intensity caused by radiofrequency coil inhomogeneity. This step is essential:
   uncorrected bias fields cause FreeSurfer's intensity-threshold-based segmentation to fail
   at the cortical boundaries, particularly in temporal and parietal regions near the coil.
4. Skull stripping: removes non-brain tissue using FreeSurfer's watershed algorithm.

The volume stored in `subjectimage_*.mat` has been reoriented by FreeSurfer into a canonical
space (typically RAS orientation: x = Right, y = Anterior, z = Superior). The voxel-to-mm
mapping is encoded in the `Voxsize` vector and the `R` / `T` transformation matrices within
the Brainstorm `.mat` file.

T1w signal intensities in a 1.5T/3T scanner (approximate, highly sequence-dependent):
- White matter: highest signal (~800-1000 au in normalized volumes)
- Gray matter cortex: intermediate (~500-700 au)
- CSF / sulcal spaces: lowest (~100-200 au)
- Skull / bone: very low (near zero — hence skull stripping)

[EXPERT NOTE: These intensity ranges are illustrative approximations. Actual values depend on
TR, TI (for MPRAGE), flip angle, B1 field, and scanner vendor normalization. The absolute
numbers in any given dataset must be treated as relative, not absolute, tissue discriminators.]

**Common mistakes:**
Left-right confusion from neurological vs. radiological orientation. In neurological convention
(used by Brainstorm by default), the left brain hemisphere appears on the left side of the
axial view — this matches the subject's perspective. In radiological convention (standard in
clinical PACS systems), left and right are flipped. Failure to check this setting when
comparing Brainstorm displays to clinical reports is a frequent source of lateralization errors
in SEEG studies.

**CT/MRI-specific considerations:**
MIP (Maximum Intensity Projection) is particularly informative when a CT scan is displayed
rather than MRI, because bone and metal are hyperintense and "project through" soft tissue.
For T1 MRI, MIP highlights white matter structures and any hyperintense lesions (e.g.,
post-surgical changes, cavernous malformations). It is not useful for visualizing cortical
gray matter detail and should be turned off for routine anatomy inspection.

**Epilepsy structural imaging connection:**
MRI slice-by-slice review at this stage is an indirect quality control for epilepsy imaging.
A carefully trained observer can sometimes detect subtle T1 signal abnormalities associated with
FCD (e.g., blurring of the gray-white junction, abnormal gyral patterning, transmantle sign
pointing from the cortex to the ventricle) even at this early pipeline stage. However, formal
MRI interpretation for lesion detection requires a neuroradiologist with epilepsy MRI expertise
and dedicated high-resolution T1 sequences (e.g., 1mm isotropic MPRAGE at 3T with IR
preparation optimized for gray-white contrast).

[EXPERT NOTE: Brainstorm's MRI viewer is not a clinical diagnostic tool. Lesion detection in
epilepsy requires dedicated post-processing (e.g., morphometric analysis with MAPER, MAP17
or voxel-based morphometry) beyond the standard FreeSurfer pipeline.]

---

### Step 3: MRI in 3D — Orthogonal Slice Display

**Neuroimaging perspective:**
The 3D orthogonal slice display renders the T1 volume as three intersecting planes in a shared
3D coordinate space. The three planes are defined by:

- Sagittal (YZ plane): separates left from right hemispheres; most informative for evaluating
  corpus callosum integrity and midline structures.
- Coronal (XZ plane): separates anterior from posterior brain; optimal for hippocampal
  evaluation (visible as a "C"-shaped structure with characteristic internal lamination on
  coronal slices).
- Axial (XY plane): separates superior from inferior; standard orientation for identifying
  basal ganglia, thalami, internal capsule, and cortical lesions at different levels.

The keyboard shortcuts [x], [y], [z] in Brainstorm map directly to stepping through sagittal,
coronal, and axial slices respectively — a convention that follows the standard neuroimaging
axis labeling (LR = x, AP = y, IS = z in RAS space).

[EXPERT NOTE: The relationship between MRI voxel axes and anatomical axes depends on the
image orientation stored in the NIfTI header (or the equivalent FreeSurfer MGZ transform).
Brainstorm reads this from the `Vox2RAS` matrix. If a non-standard acquisition orientation was
used (e.g., oblique coronal for hippocampal protocol), the "axial" slices in Brainstorm may
not correspond to true axial brain slices — they will follow the voxel grid instead. This is
a common point of confusion when importing non-standard acquisitions.]

**Common mistakes:**
Treating the 3D slice display as a surface rendering. The slices show intensity values of the
raw MRI volume; they do not show the reconstructed cortical surface. Overlaying surfaces onto
this view (as done in the MRI registration check in Step 8) is necessary to understand the
relationship between the volume and the surface.

**Epilepsy structural imaging connection:**
The 3D orthogonal view is the closest Brainstorm comes to a standard neurosurgical planning
display. Neurosurgeons performing SEEG implantation use precisely this type of visualization
(in dedicated neuronavigation software such as Brainlab or Medtronic StealthStation) to plan
electrode trajectories. Understanding the anatomical relationship between orthogonal planes at
this stage directly prepares the researcher to interpret SEEG implantation atlases.

---

### Step 4: Surface Display and Visualization Controls

**Neuroimaging perspective:**
This step is where the deep machinery of FreeSurfer's cortical surface reconstruction becomes
visible. The surfaces stored in `tess_cortex_pial_*.mat` contain:

**Vertices:** 3D coordinates (x, y, z in mm) for each point on the surface. On the
full-resolution surface, each vertex represents approximately 0.5-1 mm² of cortical area.

**Faces:** Triangular patches defined by indices of three vertices. The total face count is
approximately 2 × vertex count for a closed triangular mesh.

**Normals:** Unit vectors perpendicular to the surface at each vertex, computed from the
cross-product of adjacent face edges. Surface normals are critical for source modeling: in
EEG/MEG dipole modeling, the primary current source is assumed to be oriented perpendicular
to the cortical surface (i.e., parallel to the apical dendrites of pyramidal neurons). The
surface normal thus directly encodes the assumed dipole orientation at each source point.

**Curvature (SulciMap):** A binary or continuous measure of local surface curvature. Gyri
(convex, "hills") have positive curvature; sulci (concave, "valleys") have negative curvature.
The `Sulci` display mode colors gyri light and sulci dark, which matches the standard
neuroimaging convention for inflated surface displays. This shading allows recognition of
individual named gyri and sulci even on a smoothed surface.

FreeSurfer computes mean curvature at each vertex using the local surface geometry. The
`SulciMap` in Brainstorm is derived from this FreeSurfer curvature file (`lh.curv`, `rh.curv`).

The display-only "Smooth" (inflation) parameter in Brainstorm applies a Laplacian smoothing
to the vertex positions for visualization only, iteratively averaging each vertex position
with its neighbors. This mimics the FreeSurfer inflated surface but is computed on-the-fly
without modifying the stored surface file. The result is a partially inflated surface that
makes sulcal regions more visible without the full distortion of a completely inflated
or spherical surface.

**Surface types and their structural meaning:**

- White matter surface (`lh.white`): the inner boundary of the cortical ribbon. Defined by
  FreeSurfer as the surface where the MRI intensity gradient transitions from white matter to
  gray matter. This surface closely follows the deep (infragranular) layers of cortex.

- Pial surface (`lh.pial`): the outer boundary of the cortical ribbon. Defined as the surface
  where the MRI intensity gradient transitions from gray matter to CSF. This surface follows
  the superficial (supragranular) layers of cortex and dips into the depths of sulci.

- Mid surface: the arithmetic mean of white and pial vertex positions. Conceptually represents
  the cortical layer IV (input layer of cortex), though this correspondence is approximate
  [UNCERTAIN: the mid-surface does not precisely correspond to a specific cortical lamina;
  this is a geometric approximation, not a histologically validated boundary].

- Cortical thickness: the Euclidean distance between the white and pial surfaces at each
  vertex. Normal cortical thickness ranges from approximately 1.5 mm (primary motor and
  sensory cortices, which are thin) to 4.5 mm (prefrontal and cingulate cortices, which are
  thick). [EXPERT NOTE: FreeSurfer cortical thickness measurements have been extensively
  validated against post-mortem histology but show systematic biases of 0.3-0.5mm depending
  on sequence and scanner. These biases are generally consistent within scanner and can be
  corrected with site harmonization methods such as ComBat.]

**Common mistakes:**
Confusing the pial surface with the white matter surface for EEG source modeling. Most
introductory tutorials use the pial surface as the default cortex, which places dipole sources
at the outer boundary of gray matter. This is physiologically reasonable (pyramidal neurons
have apical dendrites that reach toward the pial surface), but it means source estimates are
placed as superficial as possible. For SEEG contact mapping, the distinction between pial and
white surfaces matters: electrode contacts in white matter will not appear to overlie any
cortical source if the pial surface is used as the source space.

**CT/MRI-specific considerations:**
The accuracy of both pial and white matter surfaces is critically dependent on MRI quality.
The pial surface is particularly sensitive to:
- Dural enhancement after gadolinium injection (contra-indicated for FreeSurfer input)
- Partial volume effects at the cortical ribbon (problematic if voxel size > 1mm isotropic)
- Pulsation artifacts near major arteries (basilar, MCA) causing false "dimpling" of the
  pial surface

The white matter surface is sensitive to:
- Signal voids from microhemorrhages or susceptibility artifacts
- White matter hyperintensities (T2/FLAIR hyperintense, T1 iso/hypointense) which FreeSurfer
  may misclassify as gray matter, creating spurious surface deformations

**Tractography notes:**
The white matter surface generated here is the starting boundary for diffusion MRI
tractography seeding in an anatomically-constrained tractography (ACT) framework (MRtrix3).
Streamlines that would cross the white matter surface from outside to inside are rejected by
ACT. For epilepsy connectivity analysis, the quality of the white matter surface therefore
directly affects which structural connections can be detected.

**Epilepsy structural imaging connection:**
FCD Type IIb (with balloon cells) often produces a characteristic "transmantle sign" on T1
MRI: a funnel-shaped zone of abnormal signal extending from the cortex to the ventricular
wall. On the pial surface, the overlying cortex may show abnormal gyral folding (simplified
gyration, pachygyria-like appearance) or subtly increased apparent cortical thickness in
FreeSurfer output. These findings, when present, can be identified by comparing the surface
thickness map to the underlying MRI slices — a workflow this tutorial introduces.

---

### Step 5: Get Coordinates

**Neuroimaging perspective:**
The coordinate retrieval function exposes the three-layer coordinate system architecture that
underlies all spatial referencing in Brainstorm:

**MRI voxel coordinates:** Integer or fractional voxel indices (i, j, k) in the original
image grid. These are scanner-specific and have no standardized meaning across subjects.

**SCS (Subject Coordinate System):** A Cartesian millimeter space defined by three external
anatomical landmarks — the nasion (N, midpoint of the nasofrontal suture, typically at the
bridge of the nose) and the left and right pre-auricular points (LPA, RPA, anterior to each
tragus of the ear). The origin of SCS is placed at the centroid of N, LPA, RPA; the x-axis
points from RPA to LPA; the z-axis points from the origin to the nasion; y-axis is
orthogonal to both. This convention is shared with MEG system coordinate systems (CTF,
Neuromag), enabling direct co-registration of MRI anatomy with sensor arrays.

[EXPERT NOTE: The SCS is geometrically similar to but not identical with the standard
10-20 EEG coordinate system. In Brainstorm, EEG electrode positions digitized with a
Polhemus or similar system are expressed in SCS, making the fiducial placement accuracy
directly critical for EEG source modeling precision. An error of 5mm in nasion placement
translates to approximately 5mm of systematic source localization error across all cortical
dipoles.]

**MNI coordinates (NCS in Brainstorm):** The Montreal Neurological Institute standard brain
space, defined by the MNI152 template (average of 152 healthy adult brains aligned by affine
registration). MNI coordinates are expressed in mm, with origin near the anterior commissure,
x = left-right (positive = right), y = anterior-posterior (positive = anterior),
z = inferior-superior (positive = superior). This is the space in which most neuroimaging
results are reported and compared across studies.

The transformation from SCS to MNI involves two steps:
1. SCS to MRI voxel: inverse of the rigid-body R/T transformation applied during MRI import
2. MRI voxel to MNI: the non-linear deformation field computed by SPM12 Segment algorithm
   (stored as forward `y` and inverse `iy` deformation field volumes)

[EXPERT NOTE: The quality of MNI normalization is highly dependent on image quality and
brain morphology. For pediatric patients (developing brain), elderly patients (atrophied
brain), or patients with large structural lesions, the SPM12 Segment normalization may fail
or produce inaccurate deformation fields. In these cases, lesion-masked normalization or
alternative toolboxes (ANTs SyN, FSL FNIRT) may produce superior results, but Brainstorm
does not natively interface with these alternatives for the NCS transformation
[UNCERTAIN: whether Brainstorm supports ANTs-derived deformation fields as NCS input as of
current versions].]

**Common mistakes:**
Using MRI voxel coordinates to report anatomical locations across subjects. Voxel coordinates
are subject-specific and cannot be compared without first transforming to MNI space.
In multi-subject SEEG studies, this is a common error: contacts reported in voxel space
appear to have widely varying locations even for anatomically equivalent positions.

**CT/MRI-specific considerations:**
For SEEG electrode localization, the `Get Coordinates` function is used after co-registering
the post-implantation CT to the pre-surgical MRI. Each electrode contact center (visible as
a bright hyperdense artifact on CT) is clicked on the surface or volume viewer, and the
resulting MNI coordinates are used to label the contact within the atlas parcellation. The
accuracy of this process depends on:
- CT spatial resolution (ideally ≤ 1mm isotropic for ±0.5mm contact positioning)
- Rigid-body CT-MRI co-registration accuracy (typical residual error: 0.5-1.5mm with
  mutual information-based registration)
- Brain shift between pre-surgical MRI and post-implantation CT (pneumocephalus after
  craniotomy can cause 2-5mm brain displacement; SEEG implantation via twist-drill causes
  less shift than craniotomy but still some CSF redistribution)

**Epilepsy structural imaging connection:**
The Get Coordinates function is the primary interface for transforming SEEG electrode contact
positions from image space to anatomical label space. After co-registering CT to MRI, the
researcher clicks each contact visible on the electrode artifact and records its MNI
coordinates. These coordinates are then used to query the Desikan-Killiany or Destrieux
atlas (loaded on the cortical surface) to assign anatomical labels. This workflow is foundational
to SEEG-based epileptic network characterization: which atlas region a contact samples
determines its role in any subsequent connectivity analysis.

---

### Step 6: Subcortical Regions — Volume Parcellation (ASEG)

**Neuroimaging perspective:**
FreeSurfer's ASEG (Automatic Segmentation) is computed by the `mri_ca_label` step within
`recon-all`, using a Gaussian classifier atlas trained on manually labeled brains. ASEG
labels 45 subcortical structures including:

- Bilateral: hippocampus, amygdala, caudate, putamen, pallidum, thalamus proper,
  accumbens area, ventral diencephalon, cerebellum cortex, cerebellum white matter
- Midline: brainstem, third ventricle, fourth ventricle, lateral ventricles
- White matter: cerebral white matter (labeled but not used as surfaces)

The ASEG is stored as a 3D integer-labeled volume (`aseg.mgz`), where each voxel value is
a FreeSurfer structure index. Brainstorm imports this into the `Labels` field of the MRI
`.mat` file.

The hippocampus deserves particular attention in the context of epilepsy neuroimaging. On
coronal T1 MRI, the hippocampus is visible as a seahorse-shaped gray matter structure in the
mesial temporal lobe. Its internal architecture (alveus, stratum oriens, CA1-CA4 subfields,
dentate gyrus, subiculum) is not resolved on standard 1mm isotropic T1, requiring dedicated
high-resolution sequences (e.g., 0.4mm isotropic T2 with CISS or TSE for hippocampal
subfield segmentation). FreeSurfer's ASEG segments the hippocampus as a single label; the
optional `recon-all -hippocampal-subfields` flag uses a separate atlas for subfield
parcellation [VERSION - VERIFY CURRENT RELEASE for hippocampal subfields module].

[EXPERT NOTE: In hippocampal sclerosis (the most common pathology in mesial temporal lobe
epilepsy), the affected hippocampus shows T1 signal increase (gliosis), T2 hyperintensity,
loss of internal architecture, and volume reduction. FreeSurfer's ASEG-based hippocampal
volume is one of the most widely used quantitative biomarkers for hippocampal sclerosis,
with sensitivity ~80-90% when compared to pathological confirmation [CITATION NEEDED:
specific sensitivity/specificity values from meta-analysis]. However, a neuroradiologist
review remains essential for diagnosis.]

**Common mistakes:**
Relying on ASEG hippocampal boundaries for precise seizure onset zone delineation. ASEG is
a population-atlas-based segmentation with ~1-2mm boundary precision. For SEEG contact
anatomical labeling near the hippocampal-amygdala boundary (a common ambiguous zone), the
ASEG label alone should not be used to classify contacts as "hippocampal" vs. "amygdala"
without cross-checking with the T1 MRI directly.

**Epilepsy structural imaging connection:**
ASEG parcellation provides the anatomical substrate for identifying the mesial temporal lobe
epilepsy (MTLE) network components. The standard MTLE circuit involves: hippocampus
(ictal onset), entorhinal cortex (propagation), parahippocampal gyrus (propagation),
amygdala (variable onset or early propagation), and the thalamus (particularly the
anterior nucleus, which is the target of deep brain stimulation in drug-resistant MTLE).
All of these structures are labeled in ASEG and visible in this step's display.

---

### Step 7: Subcortical Regions — Surface Tesselation

**Neuroimaging perspective:**
The subcortical surface file in Brainstorm contains 3D mesh representations of the ASEG-labeled
structures. These are generated by applying a marching cubes (or equivalent iso-surface
extraction) algorithm to each integer label in the ASEG volume, followed by mesh smoothing
[UNCERTAIN: exact tesselation algorithm not specified in Brainstorm documentation; marching
cubes is the most common approach but Brainstorm may use an alternative such as isosurface
in Matlab or a custom smoothing pipeline].

The resulting meshes approximate the volumetric boundaries of each subcortical structure as
a triangulated surface. These surfaces are coarser and less accurate than the cortical surfaces
(which were produced by FreeSurfer's geodesic flow algorithm with sub-millimeter precision)
because:
1. The ASEG boundaries are defined by voxel-level intensity classification (1mm grid)
2. No sulcal-depth-based deformation is applied (unlike cortical surface extraction)
3. Subcortical structures have less sharp MRI boundaries than the gray-white junction

The Structures atlas in Brainstorm groups the bilateral subcortical meshes by structure name,
enabling individual isolation of, for example, the left hippocampus for 3D visualization or
seed-based tractography.

[EXPERT NOTE: The 3D subcortical surfaces are useful for visualization and for defining
tractography seed/target ROIs, but should not be used for precision anatomical measurements.
For volumetric measurements of hippocampal atrophy, the ASEG volume-based measurements
(from FreeSurfer's `asegstats2table`) are more reliable than surface-derived volumes, which
introduce additional discretization error from the marching cubes step.]

**Tractography notes:**
In diffusion MRI connectivity analysis, subcortical surface meshes serve as tractography seed
or endpoint regions. A common connectivity analysis in SEEG epilepsy research is to compute
structural connectivity between the hippocampus (or an SEEG-implanted region) and the
thalamus, to characterize the thalamocortical network involved in seizure propagation. The
surfaces generated here are directly usable as ROI masks in MRtrix3's `tckgen` with
`-seed_image` or `-include` flags after converting the surface to a volumetric mask.

**Epilepsy structural imaging connection:**
The bilateral hippocampus and amygdala surface meshes are the most clinically relevant objects
in this step for epilepsy research. 3D visualization of these structures alongside electrode
trajectories (from a co-registered CT) enables rapid assessment of whether SEEG electrodes
are sampling target structures. For thalamic surgery planning (DBS or SEEG-guided
ablation), the thalamic surface mesh here provides a first approximation of target anatomy,
though dedicated thalamic atlases (e.g., Morel atlas or histological thalamic parcellations)
offer much higher precision [CITATION NEEDED: specific thalamic atlas reference].

---

### Step 8: MRI/Surface Registration Check

**Neuroimaging perspective:**
This is the single most important quality control step in Tutorial 3 for downstream pipeline
validity. The `tess2mri_interp` matrix — a sparse Nvoxels × Nvertices matrix computed here —
encodes the spatial relationship between every surface vertex and its surrounding MRI voxels.
This matrix is used in multiple critical downstream computations:

1. Projecting source estimates from surface vertices onto MRI voxel space (for volume rendering
   of source maps)
2. Extracting MRI intensity values at surface vertex positions (for registration quality checks)
3. Constraining head model geometry (BEM inner skull surface vs. cortex surface alignment)

The visual check consists of overlaying the cortical surface vertices (displayed as yellow
lines or contours) onto the three MRI slice planes. A correctly registered surface should
follow the gray-white junction (for the white matter surface) or the outer edge of gray matter
(for the pial surface) within approximately 1-2mm throughout all three planes.

Registration failure signatures to look for:
- Systematic offset (surface consistently displaced from brain tissue boundary): indicates a
  global coordinate transformation error, typically from incorrect fiducial placement or
  incorrect Vox2RAS matrix import
- Regional offset (surface fits most of brain but deviates at temporal poles or cerebellum):
  typical FreeSurfer skull stripping failure or surface topology error in those regions
- Flip/mirror (surface appears on wrong side): left-right flip in the coordinate system, a
  catastrophic error that invalidates all subsequent lateralized analyses

[EXPERT NOTE: A registration error of >2mm between the cortical surface and the MRI gray-white
boundary is generally considered unacceptable for source localization. Errors of 1-2mm are
common at the temporal poles and orbital frontal cortex due to susceptibility distortion in
EPI-based MRI and are considered tolerable in practice. For standard T1w MPRAGE, errors
>1mm outside of known artifact regions should be investigated before proceeding.]

The `tess2mri_interp` result is cached in the surface `.mat` file. If the MRI or surface is
updated (e.g., fiducials are re-placed), this cache must be deleted and recomputed. Brainstorm
does not automatically invalidate the cache when upstream files change
[UNCERTAIN: whether recent Brainstorm versions (2023+) include cache invalidation logic
triggered by file modification timestamps].

**Common mistakes:**
Proceeding to head model computation without performing this registration check. Many users
skip Step 8 in practice. A misregistered anatomy will produce a head model where the
dipole positions (on the surface) do not correspond to their correct physical locations
relative to the EEG/MEG sensors, resulting in systematic source localization bias that
cannot be corrected post-hoc.

**CT/MRI-specific considerations:**
In SEEG workflows, after CT-MRI co-registration, an additional registration check analogous
to this one is performed: the electrode artifacts visible on CT should overlie the
corresponding expected positions on the cortical surface and ASEG structures visible in the
MRI viewer. If the CT-MRI registration has large residuals (>2mm), electrode contact
anatomical labels will be incorrect, invalidating the connectivity analysis that follows.

**Epilepsy structural imaging connection:**
Surface registration accuracy is particularly critical in epilepsy source imaging because
the presumed seizure onset zone is often small (FCD patches can be as small as 1-2cm²
of cortical area). A 3-5mm registration error can displace the source estimate from the
actual lesion cortex onto an adjacent normal-appearing gyrus, producing a false negative
result in MRI-guided source analysis. This is one reason why high-quality T1w MRI
(1mm isotropic, 3T, with B1 correction) is recommended as the anatomical reference for
epilepsy presurgical evaluation.

---

## Key Structural Imaging Concepts Introduced

**T1-weighted MRI** — Contrast modality where tissue signal is determined by longitudinal
relaxation time T1. White matter (short T1) appears bright; gray matter (intermediate T1)
appears medium; CSF (long T1) appears dark. This contrast drives FreeSurfer's cortical
surface segmentation. [EXPERT NOTE: MPRAGE and SPGR are the most common T1w sequences
used for FreeSurfer input. The inversion time (TI) parameter controls gray-white contrast
and must be optimized per scanner field strength.]

**Pial surface** — The outer boundary of the cortical gray matter ribbon, following the
interface between cortex and CSF/meninges. Generated by FreeSurfer's `mris_make_surfaces`
applied to the T1 intensity gradient. Defined at the supragranular cortical layers.
Represents the maximal depth of sulci and the full extent of gyral crowns.

**White matter surface** — The inner boundary of the cortical gray matter ribbon, following
the gray-white intensity transition in T1. Lies at the infragranular layers of cortex
(approximately layers V-VI). Used as an alternative source space in Brainstorm and as the
seeding surface for tractography in ACT-based diffusion MRI pipelines.

**Mid surface** — The average of white and pial vertex positions. A geometric approximation
to the mid-cortical depth. Not a specific histological layer; used primarily to balance the
biases of placing sources at the extreme superficial (pial) vs. deep (white) positions.

**Surface normals** — Unit vectors perpendicular to the cortical surface at each vertex.
In EEG/MEG forward modeling, each cortical source is modeled as a dipole oriented along
the surface normal, reflecting the columnar organization of pyramidal neurons perpendicular
to the cortical layers.

**Desikan-Killiany (DK) atlas** — A gyral-based parcellation of the human cortex into 34
labeled regions per hemisphere (68 total). Based on the work of Desikan et al. (2006)
[CITATION: Desikan RS et al., NeuroImage, 2006]. Regions follow major gyral and sulcal
landmarks. Widely used for cortical thickness analysis and as nodes in structural/functional
connectivity matrices. Limitations: coarse granularity (~2cm² per region average) misses
sub-regional functional specialization; gyral-based labeling causes some sulcal regions
to be assigned to adjacent gyri.

**Destrieux atlas** — A sulco-gyral parcellation with 74 labeled regions per hemisphere
(148 total), introduced by Destrieux et al. (2010) [CITATION: Destrieux C et al.,
NeuroImage, 2010]. Includes separate labels for sulcal walls, providing approximately
2× the spatial resolution of Desikan-Killiany. Preferred for studies requiring finer
anatomical specificity, such as SEEG contact labeling where contacts may sample a narrow
sulcal wall rather than a broad gyrus.

**DKT atlas** — The Desikan-Killiany-Tourville atlas. A refinement of the DK atlas with
improved inter-rater reliability at region boundaries, introduced by Klein and Tourville
(2012). Used as the default parcellation in some FreeSurfer versions for `mri_ca_label`
[VERSION - VERIFY CURRENT RELEASE for which parcellation is default in FreeSurfer 7.x].

**ASEG** — FreeSurfer's subcortical and white matter volumetric segmentation. Computed
using a probabilistic atlas of 45+ structures trained on manually labeled brains (the
Buckner Lab training set). Produces integer-labeled 3D volumes used to define subcortical
ROIs for connectivity analysis and to seed subcortical surface tesselation.

**MNI coordinate system** — The standard brain coordinate space defined by the MNI group
at the Montreal Neurological Institute. MNI152 (152-subject average) is the current standard
template for SPM, FSL, and FreeSurfer normalization. Coordinates reported in MNI space allow
direct comparison across subjects and studies. Distinct from the older Talairach coordinate
system (based on a single post-mortem brain); Talairach and MNI coordinates differ by up to
~1cm in some regions [CITATION NEEDED: specific Talairach-MNI comparison reference].

**SCS (Subject Coordinate System)** — A fiducial-based Cartesian coordinate system defined
by nasion and pre-auricular points. Subject-specific; enables alignment of MRI anatomy with
EEG/MEG sensor positions. The transformation from SCS to MRI voxel space is a rigid-body
transform (rotation + translation, 6 degrees of freedom) computed from the fiducial
coordinates marked during MRI import.

**tess2mri_interp** — A sparse matrix of dimension Nvoxels × Nvertices encoding the
correspondence between MRI voxel space and cortical surface vertex space. Computed by
finding the nearest voxels to each surface vertex (using volumetric distance from the
binary brain mask). Used to project source time-series from surface space to volume space
for MRI overlay visualization. Cached in the surface file after first computation.

**SulciMap** — A per-vertex binary or continuous indicator of sulcal location derived from
FreeSurfer's mean curvature. Negative curvature = sulcal (concave); positive curvature =
gyral (convex). Used in Brainstorm for the sulcal shading visualization and in some source
modeling applications to distinguish superficial (gyral) from deep (sulcal) sources.

**VertConn** — A sparse vertex-to-vertex adjacency matrix encoding the mesh topology.
Used internally for surface-based smoothing, spatial filtering, and propagating values across
the mesh (e.g., in surface-based statistics). Each vertex is connected to its immediate
neighbors as defined by the triangulation.

---

## MRI Pitfalls for Epilepsy Datasets

**1. MRI-negative epilepsy and FreeSurfer surface artifacts.**
Approximately 30-40% of patients undergoing presurgical evaluation have no visible lesion
on standard clinical MRI (MRI-negative epilepsy). FreeSurfer's cortical surface and
thickness measurements can sometimes reveal subtle abnormalities (focal cortical thinning,
localized sulcal depth asymmetry, blurring of the gray-white junction) that are invisible
on standard clinical review. However, these FreeSurfer-derived abnormalities have high
false-positive rates in individual patients and require careful normative comparison and
neuroradiological review before clinical interpretation.

**2. Skull stripping failures at temporal lobes.**
FreeSurfer's watershed-based skull stripping frequently over-strips or under-strips
in the temporal and frontal poles, where brain tissue approaches the skull base and
dural sinuses. This produces cortical surfaces that either extend beyond the brain
boundary (false cortex in dura) or are truncated (missing inferior temporal cortex).
Repair requires: `recon-all -skullstrip -wsthresh <value> -autorecon1` with adjusted
threshold, or manual mask editing in `freeview` followed by `recon-all -autorecon2`.
This is particularly relevant for epilepsy patients where temporal lobe abnormalities
are common.

**3. Topology errors in high-resolution surfaces.**
FreeSurfer's surface reconstruction assumes the cortex is topologically equivalent to
a sphere (genus zero surface). Topology errors (handles, holes) occur when MRI artifacts
or partial volume effects create spurious connections across sulcal walls. These are
corrected automatically by `mris_topology_fixer` during `recon-all`, but in approximately
5-10% of clinical datasets (particularly in patients with perilesional edema or post-surgical
changes) manual intervention is required. Uncorrected topology errors appear as "bridges"
between gyri on the 3D surface view.

**4. Left-right flip in coordinate systems.**
A left-right flip in the SCS transformation (from incorrect fiducial placement: LPA and
RPA swapped) causes a mirror-image anatomy in all downstream analyses. This is visually
detectable in the MRI viewer if the user knows which hemisphere should be dominant for
the patient's language function or lesion lateralization. All lateralized SEEG analyses
(left vs. right hippocampus, dominant hemisphere language mapping) are invalidated by
this error.

**5. Non-linear MNI normalization failure in lesional epilepsy.**
SPM12 Segment (used for MNI normalization in Brainstorm) assumes the input brain has
approximately normal tissue class distribution. Large FCD lesions, porencephalic cysts,
or post-operative defects create regions that do not fit the expected tissue probability
maps, causing local normalization failures. The resulting MNI coordinates near the lesion
may be off by >1cm. For studies comparing lesional cortex across patients in MNI space,
lesion-masked normalization (where the lesion is excluded from the normalization cost
function) is strongly recommended [CITATION NEEDED: specific lesion-masked normalization
methodology reference].

**6. Coregistration errors between post-implantation CT and pre-surgical MRI.**
Brain shift between the MRI and CT acquisitions (days to weeks apart, plus pneumocephalus
from implantation) can cause rigid-body co-registration residuals of 2-5mm even with
mutual information-based registration. Deeper structures (mesial temporal, thalamus) are
less affected than superficial cortex. For contacts near the hippocampal-amygdala boundary
(a common ambiguous zone), the co-registration error alone may be large enough to
misassign the contact to the wrong atlas region.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI and CT interpretation for clinical decisions — including seizure onset zone
localization, surgical candidacy assessment, and electrode implantation planning —
must be performed by qualified neuroradiologists and neurosurgeons.
