---
agent: mri-dti-expert
source_tutorial: scouts
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 23 — Scouts

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
CT and MRI-based surgical planning must never be based solely on these outputs.

---

## Structural Neuroimaging Context

Tutorial 23 sits at the intersection of source imaging and cortical anatomy: it asks users to
place, grow, and organize regions of interest (scouts) directly on reconstructed cortical
surfaces. Every operation — seed placement, scout growth, atlas import, sign-flip correction —
rests on decisions that originate in the quality and precision of the underlying structural MRI
processing. Understanding the anatomy encoded in the surface mesh, the provenance of standard
parcellation atlases, and the relationship between sulcal geometry and dipole orientation is
essential for using scouts in a scientifically defensible way.

The tutorial demonstrates manual scout placement with anatomically labeled targets (primary
auditory cortex A1, inferior frontal gyrus IFG, primary motor cortex M1). It also introduces
importing FreeSurfer atlas parcellations (Desikan-Killiany, Destrieux) as pre-defined scout
collections. Both workflows depend critically on the accuracy of the FreeSurfer recon-all
reconstruction underpinning the cortical surface mesh.

---

## Step-by-Step Expert Notes

### Step 1: Create a Scout on the Cortical Surface

**Neuroimaging perspective:**
The cortical surface mesh in Brainstorm is derived from FreeSurfer's recon-all pipeline. The
white matter surface (white/gray matter boundary) and the pial surface (outer cortical surface)
are tessellated typically at approximately 150,000 vertices per hemisphere at native resolution,
then downsampled to lower-density meshes (commonly ~15,000 vertices per hemisphere) for source
estimation. Each vertex carries a 3D coordinate in MRI voxel space, a surface normal vector
(perpendicular to the local surface), and parcellation label information from the atlas.

When a user clicks on the 3D surface to place a scout seed, Brainstorm identifies the closest
mesh vertex to the click location. The anatomical accuracy of this placement therefore depends
directly on: (1) how faithfully the mesh represents the individual's cortical folding pattern,
(2) how well FreeSurfer's skull stripping and surface extraction performed, and (3) whether
the displayed surface has been smoothed for visualization purposes (the tutorial recommends 70%
smoothing, which displaces visible surface geometry relative to the underlying mesh vertices —
this is a display transform only and does not alter the vertex coordinates used for source
extraction).

Scout growth uses geodesic distance along the surface, not Euclidean distance through 3D space.
This is anatomically appropriate: Heschl's gyrus and the superior temporal plane are folded
structures, and geodesic propagation respects sulcal boundaries to some degree (it can cross
shallow sulci but tends to follow gyral crowns). However, geodesic growth is not constrained
by sulcal anatomy; it does not know that a sulcal fundus is a distinct anatomical sub-region
from the gyral crown.

**Common mistakes:**
Placing seeds using the 70% smoothed display surface can introduce a perceptual offset: the
visual peak on the smoothed surface does not always coincide with the vertex location on the
underlying mesh. Users should verify seed placement by switching to a lower smoothing level
after initial placement or cross-referencing with MRI coordinates via "Edit in MRI."

Relying on functional amplitude peaks alone (brightest spot on the source map) for seed
placement is methodologically circular if the same data will later be used to compute
connectivity or statistics from the scout time series — this introduces a selection bias known
as the "double-dipping" problem. For group studies or hypothesis testing, atlas-based scouts
(Step 6) are strongly preferred.

**CT/MRI-specific considerations:**
The mesh displayed in Brainstorm originates from T1-weighted MRI. At standard clinical
resolution (1 mm isotropic), sulcal anatomy is captured reasonably well for major gyri, but
small sulci and deep buried cortex (e.g., depths of the insula, subcentral gyrus, fundus of
the central sulcus) may be geometrically distorted in the tessellated mesh. Higher-resolution
T1w acquisitions (0.7–0.8 mm isotropic, achievable on 3T and 7T scanners) improve surface
reconstruction fidelity for these regions. [EXPERT NOTE: The sensitivity of FreeSurfer
surface extraction to acquisition resolution is documented but specific thresholds for
acceptable mesh quality are dataset-dependent.]

**Epilepsy structural imaging connection:**
In epilepsy presurgical evaluation, scout placement guided purely by ictal or interictal source
maps risks confirming a pre-existing hypothesis rather than objectively localizing the
epileptogenic zone. Atlas-based scouts distributed across a network of candidate regions
(e.g., temporal, frontal, insular) provide a more principled framework for evaluating
propagation patterns.

---

### Step 2: Select and Apply Scout Function

**Neuroimaging perspective:**
The choice of scout aggregation function has a direct analog in white matter tractography: just
as a tractography streamline bundle passing through a region can be summarized by the mean FA
(fractional anisotropy) or the peak FA of its constituent streamlines, a cortical scout can be
summarized by the mean, maximum, or dominant component of its vertex signals. The PCA function
is conceptually equivalent to extracting the first eigenvector of the signal ensemble — it
captures the mode of coordinated activity shared across the scout vertices.

The sign-ambiguity problem addressed by the sign-flip mechanism (Step 5) is a direct
consequence of the surface normal convention in constrained dipole models. FreeSurfer assigns
outward-pointing normals to each vertex on the pial surface. When a scout spans a sulcus,
vertices on the two opposing sulcal walls have normals that point in opposite directions. In a
constrained source model (dipole oriented along surface normal), sources on the two walls
contribute opposite-polarity signals to the same scout. Mean aggregation without sign flip
yields spurious cancellation; PCA is more robust to this because the first eigenvector captures
the dominant spatial pattern regardless of individual vertex sign.

**Common mistakes:**
Selecting the "All" function to get every vertex time series separately, then manually averaging
or analyzing them outside Brainstorm, is not advisable as it bypasses the sign-flip correction.
The exported individual vertex signals will carry the raw orientation-dependent signs.

**Epilepsy structural imaging connection:**
For spike analysis in epilepsy, RMS or Power functions may be preferable to Mean because they
capture signal magnitude regardless of sign, which matters when spikes from the generator
cortex are recorded from both sulcal wall orientations. The Power function (mean of squared
signals) is equivalent to the energy of the regional activity and is sign-insensitive by
construction. [EXPERT NOTE: The optimal scout function for interictal spike analysis depends
on the source model, region geometry, and specific scientific question — no universal
recommendation exists.]

---

### Step 3: Display Scout Time Series and Compare Conditions

**Neuroimaging perspective:**
This step is primarily a visualization and verification step, but it has structural imaging
implications through the concept of regional labeling. When comparing A1L vs. IFGL vs. M1L
scout time series, the neuroimaging assumption is that each scout faithfully represents a
distinct anatomical region with a homogeneous functional role. This assumption is only as
valid as the anatomical accuracy of the scout placement.

Heschl's gyrus (the anatomical substrate of A1) is highly variable in morphology across
individuals: it can appear as a single gyrus, duplicated gyrus, or as two oblique gyri with
an intermediate sulcus (sulcus intermedius of Beck). This sulcal variability is captured in
individual FreeSurfer reconstructions but is not visible from source maps alone. A scout
placed at the "brightest spot" in the auditory response may land on Heschl's gyrus, on the
planum temporale posterior to it, or on the posterior superior temporal gyrus — all distinct
structures with different roles in auditory processing.

**Epilepsy structural imaging connection:**
In temporal lobe epilepsy, the relationship between the ictal onset zone and primary auditory
cortex (Heschl's gyrus) has direct implications for surgical risk. A scout that mislabels
mesial temporal lobe activity as A1 activity can lead to incorrect network characterization.
Brainstorm's "Edit in MRI" scout editing tool (accessible from the Scout menu) allows
cross-referencing scout vertex positions with the original MRI volume — this should be a
standard verification step when scouts are used in clinical research.

---

### Step 4: Define Multiple Anatomical Scouts

**Neuroimaging perspective:**
This step is the most anatomically demanding in the tutorial and deserves detailed structural
commentary for each target region.

**Primary Auditory Cortex (A1L, A1R — Heschl's Gyrus):**
Cytoarchitecturally, primary auditory cortex (Brodmann area 41/42) occupies the medial
two-thirds of Heschl's gyrus, buried within the lateral sulcus (Sylvian fissure). On a
standard FreeSurfer surface reconstruction, Heschl's gyrus appears as a relatively small
transverse gyrus running obliquely on the superior temporal plane. It is not directly visible
on lateral views of the surface — it requires either an inflated surface view (to unfold the
Sylvian fissure) or a superior temporal plane view.

The tutorial uses a 90 ms time point for A1 seed placement in the standard condition. The
M100 (N100) component at ~90–100 ms post-stimulus is a well-established electrophysiological
marker of primary auditory cortex activation. However, source maps at this latency also contain
contributions from secondary auditory areas (planum temporale, posterior STG), and without
careful anatomical verification against the individual's Heschl's gyrus morphology, the seed
may not land on true A1. The Desikan-Killiany atlas label "transversetemporal" corresponds to
Heschl's gyrus and provides a more principled way to define A1 scouts (see Step 6).

**Inferior Frontal Gyrus (IFGL — Brodmann Area 44/45):**
The inferior frontal gyrus has three cytoarchitectural subdivisions: pars orbitalis (BA47),
pars triangularis (BA45), and pars opercularis (BA44). Broca's area in the language-dominant
hemisphere corresponds to pars triangularis and pars opercularis (BA44/45). In the Desikan-
Killiany atlas, the inferior frontal gyrus is parcellated as "parsopercularis,"
"parstriangularis," and "parsorbitalis" — three separate labels. A scout placed at a 130 ms
peak in a deviant auditory response will likely land in pars opercularis (BA44), the most
posterior IFG subdivision, which is involved in phonological processing and working memory.

The tutorial uses a 30% amplitude threshold for IFGL growth, which is less restrictive than
the 50% used for A1. This is anatomically reasonable because IFG activation for the MMN is
weaker and more spatially diffuse than primary auditory cortex activation. However, with a
lower threshold, the scout is more likely to spread across sulcal boundaries into adjacent
regions (middle frontal gyrus, precentral gyrus). Verification against atlas parcellation
labels is advisable.

**Primary Motor Cortex (M1L — Brodmann Area 4):**
The central sulcus separates the precentral gyrus (primary motor cortex, BA4) from the
postcentral gyrus (primary somatosensory cortex, BA3a/3b/1/2). On the cortical surface,
the hand knob — the anatomical landmark for the hand area of M1 — appears as an omega- or
epsilon-shaped fold on the precentral gyrus, visible on axial MRI and on the lateral surface
of a FreeSurfer reconstruction. The tutorial targets M1L at 440 ms post-stimulus; this late
response likely reflects motor preparation or execution, not a primary motor evoked response.

The 25% amplitude threshold for M1L growth is the most permissive of the three manual scouts.
At this threshold, the scout could easily cross the central sulcus and include postcentral
vertices (somatosensory cortex). The Desikan-Killiany atlas labels "precentral" and
"postcentral" provide a cleaner anatomical boundary for motor vs. somatosensory separation
than amplitude-threshold growth from a single seed vertex.

**Common mistakes:**
Using the same vertex count (20 vertices) for all scouts regardless of target region size
introduces a hidden inconsistency: 20 vertices on the small transverse temporal gyrus (A1)
covers a larger fraction of that gyrus than 20 vertices on the large precentral gyrus (M1).
This means the scouts represent different levels of regional specificity, which confounds
direct comparisons of scout time series amplitudes across regions. For group studies, using
atlas-defined parcels (all vertices within a parcellation label) or area-normalized scouts
is more appropriate.

**CT/MRI-specific considerations:**
All four scout targets (A1, IFG, M1 bilaterally) are gyral structures that are well-
represented on high-quality 1 mm T1w FreeSurfer reconstructions. However, subjects with
cortical atrophy (common in chronic epilepsy), prior surgery, or mass lesions may have
distorted gyral anatomy that makes landmark-based seed placement unreliable. In such cases,
atlas-based scouts with explicit overlap quantification (what fraction of the atlas label
contains active sources) are more appropriate than manual placement.

**Tractography notes:**
Structural connectivity between the scout regions defined in this tutorial is well-documented
by white matter tractography. The arcuate fasciculus connects A1/STG with IFG (language
network); the corticospinal tract connects M1 with subcortical and spinal targets; the
superior longitudinal fasciculus (SLF) II connects IFG with superior parietal lobule and
parietal operculum. DTI-based tractography can provide independent structural validation that
two scouts with correlated time series (as expected for A1-IFGL in the MMN paradigm) are
also connected by white matter fibers. [EXPERT NOTE: DTI tractography parameters and the
ability to resolve crossing fibers vary substantially across datasets; CSD-based tractography
is preferred for SLF and arcuate fasciculus reconstruction due to crossing fibers with
corticospinal projections.]

**Epilepsy structural imaging connection:**
For a patient with temporal lobe epilepsy, defining scouts at A1L, IFGL, and M1L and
computing their connectivity measures from interictal SEEG or scalp EEG data can characterize
the involvement of auditory-language-motor networks in the propagation network. The IFG scout
is particularly relevant to language lateralization — pathological connectivity between the
left IFG and ipsilateral temporal structures is a potential marker of language network
reorganization in left temporal lobe epilepsy.

---

### Step 5: Handle Sign Flip for Scouts Spanning Sulci

**Neuroimaging perspective:**
The sign-flip problem is a direct consequence of the surface normal convention used in
constrained dipole source models. FreeSurfer's recon-all pipeline computes outward-pointing
surface normals for the pial and white matter surfaces using the local surface geometry. In a
sulcus, the two opposing walls have normals pointing toward each other (roughly anti-parallel).
When these walls are included in the same scout, and the scout function is applied without sign
correction, positive source values on one wall cancel negative source values on the other
wall, even though both walls may be simultaneously active in the same direction relative to
the underlying neural current.

The anatomical structures most susceptible to this problem are:
- Scouts spanning the central sulcus (including both precentral and postcentral walls)
- Scouts spanning the Sylvian fissure (including both superior temporal plane and parietal operculum)
- Scouts spanning the calcarine sulcus (primary visual cortex on both banks)
- Scouts in the cingulate cortex (which has a complex folding with multiple opposing surfaces)

In epilepsy source imaging, spikes and fast ripples are often generated in the walls and
fundus of sulci (particularly in focal cortical dysplasia, which preferentially affects
sulcal fundus cortex — the so-called "bottom-of-sulcus dysplasia" morphology). A scout placed
over a bottom-of-sulcus dysplasia will almost certainly span two opposing walls and require
sign-flip correction for accurate amplitude extraction.

**Common mistakes:**
The sign-flip correction is applied automatically in Brainstorm when the Mean or PCA scout
function is used, but users should check the log output reporting the number of flipped
vertices. A high proportion of flipped vertices (e.g., >30–40% of scout vertices) indicates
that the scout spans a deep sulcus with complex orientation, and the single dominant
orientation assumption underlying the flip algorithm may be unreliable. In such cases,
subdividing the scout into separate gyral wall and sulcal wall sub-scouts may produce more
anatomically interpretable results.

**CT/MRI-specific considerations:**
The accuracy of sign-flip correction depends on the accuracy of the surface normal vectors
in the FreeSurfer mesh. Surface reconstruction errors (topology errors, mesh intersections,
locally inverted normals) produce incorrect normal vectors that will propagate to incorrect
sign assignments. FreeSurfer's recon-all pipeline includes topology correction steps, but
residual errors are common particularly in regions with thin cortex (e.g., temporal pole),
large vessels causing surface artifacts, or near WM lesions. Users should visually inspect
the mesh for these artifacts using FreeSurfer's tksurfer or FreeView before relying on
sign-flip-corrected scout signals from these regions.

**Epilepsy structural imaging connection:**
Bottom-of-sulcus focal cortical dysplasia (FCD type IIb) is a particularly important target
in MRI-negative epilepsy. These lesions produce subtle MRI findings (blurring of the gray-
white junction, increased FLAIR signal, focal cortical thickening) that may be invisible at
standard clinical resolution. When scouts are placed over suspected FCD regions for
connectivity analysis, the sign-flip mechanism is critical for accurate signal extraction
because the dysplastic cortex is buried in the sulcal fundus and its dipole orientation is
fundamentally different from adjacent gyral crown cortex.

---

### Step 6: Manage Atlases and Scout Collections

**Neuroimaging perspective:**
This is the most structurally important step in the tutorial from an MRI expert perspective.
The atlas management system in Brainstorm provides direct access to two major FreeSurfer
cortical parcellation schemes — Desikan-Killiany and Destrieux — which deserve detailed
characterization.

**Desikan-Killiany Atlas (DK40):**
Published by Desikan et al. (2006) in NeuroImage, the Desikan-Killiany atlas defines 34
cortical parcels per hemisphere (68 total) based on sulcal and gyral geometry combined with
cytoarchitectural information. The parcellation was derived from a training set of 40 subjects
and uses a probabilistic atlas of sulcal depth and curvature patterns.

Key anatomical properties for epilepsy applications:
- Large gyral-level parcels (e.g., "superiortemporal" encompasses the entire superior temporal
  gyrus, not just primary auditory cortex)
- Parcels are named after gyri, not Brodmann areas — the correspondence to cytoarchitectural
  areas is approximate
- The "transversetemporal" parcel corresponds to Heschl's gyrus (best approximation to A1)
- "parsopercularis," "parstriangularis," "parsorbitalis" subdivide the inferior frontal gyrus
- "precentral" includes the entire precentral gyrus (M1 plus premotor cortex BA6 anteriorly)
- Temporal lobe parcels relevant to epilepsy: "entorhinal," "parahippocampal,"
  "fusiform," "inferiortemporal," "middletemporal," "superiortemporal," "temporalpole,"
  "transversetemporal"

Limitations: The 68-parcel DK atlas is coarse — individual parcels can span multiple distinct
functional areas. For example, "superiortemporal" encompasses auditory association cortex,
superior temporal sulcus (involved in multisensory processing), and the posterior STG
(involved in phonological processing), which are functionally and cytoarchitecturally distinct.
[EXPERT NOTE: For detailed auditory network analysis, the Destrieux atlas or a dedicated
auditory cortex atlas provides better parcellation of the superior temporal plane.]

**Destrieux Atlas (a2009s):**
Published by Destrieux et al. (2010) in NeuroImage, the Destrieux atlas defines 74 cortical
parcels per hemisphere (148 total) based on a morphological analysis of gyri AND sulci as
separate entities. The key conceptual difference from Desikan-Killiany is that Destrieux
treats each sulcus as a distinct parcel alongside the gyrus it borders. This approximately
doubles the parcel count and provides finer anatomical granularity.

Key advantages for epilepsy applications:
- Sulcal parcels are explicitly defined — this is critical for FCD analysis, where lesions
  are often located in the fundus or wall of a specific named sulcus
- The superior temporal plane is subdivided: "G_temp_sup-Plan_polar" (temporal pole), 
  "G_temp_sup-Plan_tempo" (planum temporale), "G_temp_sup-G_T_transverse" (Heschl's gyrus)
  provide separate labels for auditory cortex subregions
- Central sulcus ("S_central") is a distinct label from "G_precentral" and "G_postcentral"
- Provides named sulcal labels useful for localizing seizure onset to specific sulcal anatomy

Limitations: The finer parcellation introduces more parcels with small surface area and low
vertex counts, which can result in less stable scout time series extraction (fewer vertices
means more susceptibility to outlier vertex signals). For subjects with significant cortical
atrophy or unusual sulcal patterns, some Destrieux labels may contain very few vertices or
may be absent. [EXPERT NOTE: Parcellation quality should be verified by inspecting the
FreeSurfer label files or Brainstorm atlas overlays before using Destrieux labels in group
studies.]

**Atlas Import from FreeSurfer:**
When Brainstorm imports a FreeSurfer subject directory via "Import anatomy," it reads the
annotation files from the FreeSurfer `label/` directory:
- `lh.aparc.annot` / `rh.aparc.annot` — Desikan-Killiany
- `lh.aparc.a2009s.annot` / `rh.aparc.a2009s.annot` — Destrieux
- `lh.aparc.DKTatlas.annot` / `rh.aparc.DKTatlas.annot` — DKT40 variant [UNCERTAIN: exact
  file naming may vary by FreeSurfer version; verify with FreeSurfer 7.x documentation]

These annotation files encode a per-vertex parcel label on the FreeSurfer native surface mesh.
Brainstorm resamples these labels onto its downsampled source estimation mesh. The resampling
is nearest-neighbor assignment from the high-density FreeSurfer mesh to the lower-density
Brainstorm mesh. This means that small parcels (with few native mesh vertices) may be
substantially distorted or may gain/lose vertices after downsampling. Users should verify that
expected small parcels (e.g., "transversetemporal" for A1) are present and anatomically
plausible after import by visually inspecting the atlas overlay on the 3D surface.

**Scout projection across subjects:**
The Atlas menu option "Project to: Contralateral hemisphere" performs a symmetric projection
based on the assumption of approximate bilateral symmetry of sulcal patterns. More general
cross-subject scout projection (mentioned but not detailed in the tutorial) relies on FreeSurfer
surface registration to the fsaverage template, which aligns individual sulcal patterns to a
common coordinate system. The quality of this alignment is the primary determinant of cross-
subject scout correspondence accuracy.

FreeSurfer's spherical surface registration (recon-all -surfreg) aligns the individual's
sulcal depth map to the fsaverage sphere. Major sulci (central sulcus, Sylvian fissure,
calcarine sulcus, superior frontal sulcus) are aligned well; minor sulci and tertiary folding
patterns have larger registration errors. [EXPERT NOTE: For epilepsy cohort studies,
inter-subject variability in sulcal anatomy — particularly in temporal lobe structures near
the epileptogenic zone — may lead to systematic misalignment of atlas-projected scouts across
patients.]

**Common mistakes:**
Importing the atlas without verifying the mesh downsampling quality is a common oversight.
The "User scouts" atlas, "Structures" atlas, and "Source model" atlas have reserved meanings
in Brainstorm and should not be overwritten with imported parcellations. Creating a new
named atlas (e.g., "Desikan-Killiany" or "Destrieux") through "New atlas > Empty atlas"
before importing avoids corrupting these reserved structures.

**Epilepsy structural imaging connection:**
For epilepsy connectivity research, importing the Desikan-Killiany or Destrieux atlas as a
scout collection provides the most reproducible and interpretable framework for network
analysis across patients. However, the anatomical correspondence between atlas labels and
individual patient anatomy degrades in the presence of:
- Cortical atrophy or hippocampal sclerosis (common in temporal lobe epilepsy)
- Prior resection or focal lesions that deform adjacent cortex
- Malformations of cortical development (PMG, heterotopia) where normal sulcal patterns
  are absent
In these cases, atlas-based scouts should be supplemented with individual anatomical
verification, and any connectivity metrics derived from them should acknowledge this limitation
in the methods.

---

## Key Structural Imaging Concepts Introduced

**Cortical surface mesh** — Tessellated triangular mesh representing the pial or white matter
surface boundary, derived from FreeSurfer's recon-all pipeline. Vertex coordinates are in
individual MRI space; vertex normals define the local surface orientation used for constrained
dipole models.

**FreeSurfer recon-all** — Automated pipeline for cortical surface reconstruction from T1w MRI,
encompassing motion correction, bias field correction, skull stripping, WM segmentation,
surface tessellation, topology correction, cortical parcellation, and registration to standard
templates. Output surfaces are the foundation for all cortical scouts in Brainstorm.

**Desikan-Killiany atlas (DK40)** — Gyral-based parcellation of the cortex into 34 regions per
hemisphere using sulcal/gyral geometry and cytoarchitectural priors. Coarser parcellation,
widely used in group studies due to its stability and interpretability.

**Destrieux atlas (a2009s)** — Morphological parcellation separating gyri and sulci into 74
labeled regions per hemisphere. Finer granularity; sulcal parcels are explicitly named, making
it preferable for FCD localization and detailed auditory cortex analysis.

**Geodesic distance (on surface)** — The shortest path between two vertices along the surface,
respecting the curvature and folding of the cortex. Used for scout growth; does not respect
sulcal boundaries as anatomical dividers unless constrained by amplitude thresholding.

**Surface normal vector** — The unit vector perpendicular to the cortical surface at each vertex,
pointing outward from the brain surface. Determines the orientation of the constrained dipole
model at each source location; antiparallel normals on opposing sulcal walls cause sign-flip
artifacts.

**Sign flip** — Brainstorm's automatic correction that inverts source values at vertices whose
normal is antiparallel to the scout's dominant orientation, preventing cancellation when the
Mean scout function aggregates activity across a sulcus.

**Heschl's gyrus** — Transverse temporal gyrus on the superior temporal plane, variable in
morphology (single, duplicate, or oblique gyrus); anatomical substrate of primary auditory
cortex (BA41/42). The Desikan-Killiany label "transversetemporal" and Destrieux label
"G_temp_sup-G_T_transverse" correspond to this structure.

**Bottom-of-sulcus dysplasia** — FCD type IIb frequently located in the fundus of a named sulcus,
producing subtle MRI findings (blurring, FLAIR signal, thickening) and requiring sign-flip-
corrected scout signal extraction due to the opposing sulcal wall normals bracketing the
dysplastic cortex.

**Spherical surface registration** — FreeSurfer's method for aligning individual sulcal patterns
to the fsaverage template sphere, enabling atlas label transfer and cross-subject scout
projection. Accuracy is high for major sulci; lower for minor and tertiary folds.

**Cortical thickness** — Distance between the white matter and pial surfaces at each vertex
(typically 1.5–4.5 mm in adults). Reduced thickness is a marker of neurodegeneration; focally
increased thickness may indicate FCD. Thickness values are not directly encoded in Brainstorm
scouts but are available in FreeSurfer's subject directory and can inform scout placement.

---

## MRI Pitfalls for Epilepsy Datasets

**Poor skull stripping near temporal lobes:** FreeSurfer's watershed skull stripping frequently
leaves residual dura or clips temporal lobe cortex near the temporal pole and inferior temporal
gyrus. This produces mesh errors in the temporal cortex that are directly relevant to temporal
lobe epilepsy analysis. Visual inspection of the brainmask.mgz and the pial surface in FreeView
is essential before using temporal scouts in epilepsy research.

**Surface reconstruction failure in lesional cortex:** Focal cortical dysplasias, heterotopias,
and postoperative deformations can cause local surface reconstruction failures or mesh
self-intersections. FreeSurfer may produce topologically correct but geometrically inaccurate
surfaces around these regions. Scouts placed over lesional cortex may have incorrect vertex
coordinates and normals.

**FreeSurfer version dependence:** Parcellation boundaries, surface reconstruction algorithms,
and atlas registration methods have changed across FreeSurfer major versions (5.x, 6.x, 7.x).
[VERSION - VERIFY CURRENT RELEASE] Mixing subjects processed with different FreeSurfer versions
in a group study introduces systematic atlas boundary differences. All subjects in a cohort
should be processed with the same FreeSurfer version.

**Atlas label absence in individual subjects:** Small parcels in the Destrieux atlas (e.g.,
"G_temp_sup-G_T_transverse" for Heschl's gyrus) may be absent in subjects with unusual sulcal
morphology, prior surgery affecting that region, or mesh downsampling that reduces the parcel
below the minimum vertex count. Brainstorm should be checked for missing atlas labels before
running batch scout-based connectivity analyses.

**Sign-flip instability in large scouts:** For scouts covering more than approximately 15–20
vertices spanning complex sulcal geometry, the single dominant orientation assumption underlying
sign-flip correction becomes unreliable. Computing the distribution of inter-vertex angular
differences within a scout is a diagnostic check for this problem — multimodal orientation
distributions indicate the scout should be subdivided.

**Cross-subject scout projection errors in temporal lobe epilepsy:** Inter-individual variability
in superior temporal sulcus depth and Heschl's gyrus morphology is among the highest in the
cortex. FreeSurfer surface registration minimizes but does not eliminate this variability.
Projected scouts from a standard template subject to a patient with hippocampal sclerosis and
temporal atrophy may land substantially off-target from the intended anatomy.

**MRI-negative epilepsy and atlas-based ROIs:** In MRI-negative epilepsy, no lesion is visible
to guide scout placement. Atlas-based scouts distributed across a broad network (covering
temporal, frontal, parietal, and insular cortex bilaterally) provide the most unbiased framework
for hypothesis-generating network analysis. The Desikan-Killiany 68-parcel atlas is a common
choice for this application. However, the epileptogenic zone may fall within a parcel that also
includes large non-epileptic cortex, diluting the detected signal. [EXPERT NOTE: Subdividing
large atlas parcels in suspected regions using the Destrieux atlas or custom subdivision may
improve sensitivity in MRI-negative cases.]

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
