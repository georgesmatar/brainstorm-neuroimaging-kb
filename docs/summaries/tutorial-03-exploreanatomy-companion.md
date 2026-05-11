# Technical Companion: Tutorial 3 — Display the Anatomy

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Basic MRI physics (T1 contrast), triangular mesh geometry, coordinate system concepts, FreeSurfer recon-all pipeline, Tutorial 1 (Create Protocol), Tutorial 2 (Import Anatomy)
> **Source:** [Brainstorm Tutorial 3 — Display the Anatomy](https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy)
> **Medical disclaimer:** Research and education only. Not medical advice. Epilepsy diagnosis, surgical planning, and clinical decisions require qualified medical professionals.

---

## Overview

Tutorial 3 is the anatomical verification and configuration gateway for the entire Brainstorm pipeline. It does not perform signal processing or statistical analysis; instead it establishes the spatial substrate — surfaces, coordinate systems, parcellation atlases, subcortical labels, and the surface-to-MRI interpolation operator — upon which all downstream source modeling, electrode localization, and connectivity analysis depends. A researcher who understands this tutorial deeply is reasoning about three interacting geometric structures simultaneously: the MRI volume (a discrete 3D intensity lattice), the cortical surface (a triangulated manifold embedded in 3D space), and a set of coordinate systems (SCS and MNI) that relate both structures to each other and to standard space. Every Brainstorm step in this tutorial either configures one of these structures, verifies the accuracy of their alignment, or exposes their internal data representation for inspection. The scientific decisions made here — which surface resolution to use, which atlas to apply, whether MRI/surface registration meets quality standards — propagate silently through every subsequent analysis, making them among the most consequential choices in the pipeline.

---

## Mathematical Foundations

### Rigid-Body Coordinate Transformation: MRI Voxel Space to Subject Coordinate System (SCS)

**The problem:** MRI voxel coordinates are scanner-specific integers (i, j, k) with no anatomical meaning across subjects or sessions. EEG/MEG forward models require all geometric objects — scalp surface, skull surface, cortex surface, sensor array — to be expressed in a common metric Cartesian space. The Subject Coordinate System (SCS) serves this role, anchored to three external fiducial landmarks measured on both the MRI and the subject's head.

**Mathematical formulation:**
```
SCS_coords = R * MRI_coords + T
```

where the transformation is a rigid-body mapping with 6 degrees of freedom (3 rotation, 3 translation), no scaling or shearing.

| Variable | Definition | Units/Range |
|---|---|---|
| `SCS_coords` | 3x1 vector of coordinates in the Subject Coordinate System | meters |
| `R` | 3x3 orthogonal rotation matrix (det(R) = +1) | dimensionless |
| `MRI_coords` | 3x1 vector of MRI voxel coordinates converted to millimeters via Voxsize | mm |
| `T` | 3x1 translation vector (origin shift) | mm |

**Derivation sketch:** The SCS origin is placed at the centroid of the three fiducial points: Nasion (NAS), Left Pre-auricular (LPA), Right Pre-auricular (RPA). The coordinate axes are constructed as:

```
x-axis: unit vector from RPA toward LPA
z-axis: unit vector from origin toward NAS (after orthogonalization)
y-axis: cross product z x x (right-hand rule)
```

The rotation matrix R is then the 3x3 matrix whose rows are these unit vectors, and T is the negative of the origin position in the original MRI voxel millimeter space. This construction is uniquely defined for any three non-collinear fiducial points.

**Interpretation:** Because R is orthogonal (R^T = R^{-1}) and the transformation includes no scaling, Euclidean distances between points are preserved exactly. A distance of 5 mm between two cortical vertices in SCS is a true physical distance of 5 mm. This metric preservation is critical for SEEG contact localization: inter-contact distances computed in SCS space directly reflect the physical distances within the patient's brain.

**Stored in Brainstorm as:** `SCS.R`, `SCS.T`, `SCS.NAS`, `SCS.LPA`, `SCS.RPA` fields within `subjectimage_*.mat`.

---

### Non-Linear MNI Normalization

**The problem:** SCS coordinates are subject-specific and cannot be compared across individuals. Group-level research — comparing seizure onset zones across patients, meta-analyzing electrode coordinates across studies, performing voxel-based morphometry — requires mapping each subject's brain onto a common template. This template is the MNI152 coordinate space.

**Mathematical formulation:**
```
MNI_coords = f_y(R_mni * MRI_coords + T_mni)
```

The full transformation is composed of two stages:

```
Stage 1 (linear): MNI_affine = R_mni * MRI_coords + T_mni
Stage 2 (non-linear): MNI_coords = MNI_affine + displacement_field(MNI_affine)
```

| Variable | Definition | Units/Range |
|---|---|---|
| `R_mni`, `T_mni` | Affine (12 degrees of freedom) alignment to MNI152 template | mm |
| `f_y` | Non-linear deformation function encoded by forward warp field y | dimensionless field |
| `y` | 3D forward warp field: maps individual MRI voxels to MNI space | mm displacement per voxel |
| `iy` | 3D inverse warp field: maps MNI coordinates back to individual MRI space | mm displacement per voxel |
| `MNI_coords` | Final MNI152 coordinates (origin near anterior commissure; x = right, y = anterior, z = superior) | mm |

**Derivation sketch:** SPM12's Segment algorithm simultaneously estimates tissue class probability maps (gray matter, white matter, CSF, skull, scalp) and aligns them to the MNI152 tissue probability atlas via a symmetric diffeomorphic registration. The deformation field y is parameterized as a sum of cosine basis functions and optimized to minimize the sum of a data fidelity term (alignment of subject tissue classes to atlas) and a regularization term (penalty on field curvature). See Ashburner & Friston (2005) [CITATION NEEDED: Ashburner J, Friston KJ. Unified segmentation. NeuroImage.] for the mathematical details.

**Interpretation:** MNI coordinates enable anatomical labels to be assigned from a coordinate lookup table without subject-specific parcellation. A point at MNI coordinates (−26, −18, −20) mm corresponds approximately to the left hippocampal body in most subjects. The accuracy of this mapping degrades in regions of high inter-individual anatomical variability (temporal poles, orbitofrontal cortex) where normalization errors can reach 3–5 mm, and in pathological anatomy (large lesions, atrophy, malformations) where the normalization may fail locally.

**Stored in Brainstorm as:** `NCS.R`, `NCS.T` for the affine component; warp field files linked from the subject's anatomy folder when SPM12 normalization has been performed.

---

### Surface-to-Volume Interpolation: tess2mri_interp

**The problem:** Source estimation produces a time-series at each vertex of the cortical surface mesh. Downstream operations frequently need to: (1) visualize source maps overlaid on the MRI volume, (2) extract MRI intensity values at vertex positions for registration verification, and (3) project source maps into voxel space for volumetric analysis. A mathematical operator mapping from the surface vertex domain to the MRI voxel domain is required.

**Mathematical formulation:**
```
V_voxel = tess2mri_interp * V_surface
```

```
tess2mri_interp: sparse matrix of dimension [N_voxels x N_vertices]
```

| Variable | Definition | Units/Range |
|---|---|---|
| `V_surface` | Column vector of values at surface vertices, length N_vertices | any (e.g., Am for source estimates) |
| `V_voxel` | Column vector of interpolated values at MRI voxels, length N_voxels | same as V_surface |
| `N_voxels` | Total number of MRI voxels within the brain mask | typically ~700,000–1,200,000 |
| `N_vertices` | Number of vertices on the selected cortex surface | 15,002 (default) to ~336,000 |
| `tess2mri_interp` | Sparse interpolation matrix: entry (v, k) is non-zero when voxel v is within the neighborhood of vertex k | dimensionless weights |

**Derivation sketch:** For each surface vertex k, Brainstorm identifies the set of MRI voxels within a small neighborhood (typically the voxels closest to the vertex position in 3D space) and assigns interpolation weights based on inverse distance or nearest-neighbor assignment. The result is a sparse matrix because each vertex influences only O(1) nearby voxels out of the full volume. The sparsity makes the forward projection `V_voxel = tess2mri_interp * V_surface` computationally efficient despite the large dimensions of the matrix.

**Interpretation:** This matrix is computed once and cached in the `tess_*.mat` surface file. It is used silently by many Brainstorm visualization and analysis steps. Its accuracy is contingent on correct MRI/surface registration: if the surface is displaced from its true position in the MRI, the interpolation will assign source values to anatomically wrong voxels. This is why the registration check (Step 8) must be performed before any downstream analysis.

---

### Surface Normal Computation

**The problem:** In EEG/MEG dipole source modeling with orientation constraints, each source dipole must be assigned a preferred orientation. The neurophysiological justification is that cortical pyramidal neurons have apical dendrites oriented perpendicular to the cortical surface — their currents therefore flow normal to the local cortex. The surface normal at each vertex encodes this orientation.

**Mathematical formulation:**

For a triangular face with vertices A, B, C:
```
face_normal = (B - A) x (C - A)
```

The vertex normal at vertex k is the area-weighted average of the normals of all faces sharing vertex k:

```
n_k = normalize( sum_{f in faces(k)} area_f * face_normal_f )
```

| Variable | Definition | Units/Range |
|---|---|---|
| `A, B, C` | 3D coordinates of triangle vertices | mm |
| `x` | Cross product operator | — |
| `face_normal` | Normal vector to the triangular face, magnitude = 2 * face area | mm^2 |
| `n_k` | Unit normal vector at vertex k, pointing outward from the brain surface | dimensionless unit vector |
| `area_f` | Area of face f (half the magnitude of its face_normal) | mm^2 |

**Interpretation:** The sign of n_k (inward vs. outward) matters for connectivity analysis. Two source dipoles with opposite-facing normals (e.g., one on each wall of a sulcus) will produce source time-series that are sign-inverted relative to each other even when both regions are functionally active together. This sign ambiguity is a known confound for correlation-based connectivity metrics and must be explicitly addressed by using sign-insensitive metrics (amplitude envelope correlation, imaginary coherence) or by manually harmonizing dipole signs across the source space.

---

### Cortical Surface Mean Curvature and Sulcal Map

**The problem:** Distinguishing sulcal from gyral surface vertices is necessary for sulcal-depth shading, atlas registration, and for interpreting the orientation of cortical dipoles. Mean curvature provides a scalar measure of local surface concavity/convexity at each vertex.

**Mathematical formulation (discrete surface):**

Mean curvature at vertex k is approximated using the cotangent Laplacian:

```
H_k = (1 / 2A_k) * | sum_{j in N(k)} (cot(alpha_kj) + cot(beta_kj)) * (v_k - v_j) |
```

The sulcal map is derived as:

```
SulciMap(k) = 1  if  H_k < 0   (concave: sulcus)
SulciMap(k) = 0  if  H_k >= 0  (convex: gyrus)
```

| Variable | Definition | Units/Range |
|---|---|---|
| `H_k` | Mean curvature at vertex k | 1/mm (inverse radius of curvature) |
| `A_k` | Voronoi cell area around vertex k | mm^2 |
| `N(k)` | Set of vertices adjacent to k in the mesh | — |
| `alpha_kj, beta_kj` | Angles opposite the edge (k,j) in the two triangles sharing that edge | radians |
| `v_k, v_j` | 3D position vectors of vertices k and j | mm |

**Interpretation:** In practice, Brainstorm imports the curvature map directly from FreeSurfer's `lh.curv` and `rh.curv` files, which store the same quantity computed by `mris_curvature` during `recon-all`. The sign convention (negative = sulcal/concave) is preserved across the import. The SulciMap binary field derived from this curvature is used both for the sulcal shading visualization and as anatomical prior information in some source modeling and atlas registration applications.

---

## Signal Processing and Neuroimaging Concepts

### T1-Weighted MRI: Physical Basis and Tissue Classification

**What it is:** T1-weighted MRI measures longitudinal (spin-lattice) relaxation time T1 of tissue hydrogen nuclei after a radiofrequency pulse. Tissues with short T1 (white matter, fat) recover magnetization quickly and appear bright; tissues with long T1 (CSF, water) recover slowly and appear dark at the imaging time point.

**Why Brainstorm uses it this way:** The T1 contrast that makes white matter bright and gray matter intermediate is precisely the contrast gradient that FreeSurfer's `mris_make_surfaces` exploits to detect the gray-white and pial-CSF tissue boundaries. The cortical surfaces imported into Brainstorm are defined entirely by these intensity gradients; a T1 volume with poor gray-white contrast (motion artifact, incorrect inversion time, strong bias field) will produce inaccurate surfaces regardless of Brainstorm settings.

**Key parameters and their effect:**
- Inversion time (TI) in MPRAGE sequences: optimal TI for 3T MPRAGE is approximately 900 ms for maximum gray-white contrast; deviation reduces contrast and surface accuracy
- Voxel size: 1 mm isotropic is the minimum for reliable FreeSurfer surface extraction; coarser voxels introduce partial-volume effects that blur the tissue boundaries
- Bias field correction: must be applied before or during FreeSurfer processing; uncorrected bias field causes spatially varying segmentation errors

**Edge cases:** Gadolinium-enhanced T1 images must not be used as FreeSurfer input because dural enhancement mimics cortex and causes the pial surface to be reconstructed outside the true brain boundary. Post-operative MRI with resection cavities, large FCD lesions, or metallic implant artifacts can cause FreeSurfer topology errors requiring manual correction.

---

### FreeSurfer Cortical Surface Reconstruction

**What it is:** FreeSurfer's `recon-all` pipeline extracts the white matter surface by thresholding and deforming a sphere to follow the white/gray intensity gradient, then deforms it outward to the pial surface. The result is a pair of topologically correct triangulated manifolds per hemisphere, each homeomorphic to a sphere (genus-zero topology).

**Why Brainstorm does it this way:** Brainstorm imports rather than re-computes these surfaces, because FreeSurfer's reconstruction is a mature pipeline with extensive validation. The surfaces encode not only vertex positions but curvature maps, atlas parcellations, and inter-subject registration (via the fsaverage spherical template), which are all needed downstream.

**Key parameters and their effect:**

| Parameter | Default | Effect |
|---|---|---|
| Surface resolution for source modeling | 15,002 vertices (downsampled by Brainstorm) | Balances anatomical fidelity with BEM computation cost; adequate for standard 64–128 ch EEG |
| Pial vs. white matter vs. mid surface | Pial (recommended default) | Changes assumed dipole depth; pial = most superficial, closest to sulcal apices; white = 3–5 mm deeper on average |
| Atlas parcellation | Desikan-Killiany (68 regions) or Destrieux (148 regions) | Determines node count and spatial granularity of connectivity analyses |

**Edge cases:** FreeSurfer's skull stripping frequently fails at the temporal and frontal poles in epilepsy datasets due to proximity of brain tissue to skull base. This manifests as surfaces that either protrude beyond the brain (false cortex in dura) or are truncated at the inferior surface. These errors are visible in the surface display step and must be corrected before source modeling.

---

### Atlas-Based Cortical Parcellation

**What it is:** Cortical atlases assign a named anatomical label to every vertex of the cortical surface based on probabilistic correspondence with a population-level anatomical template. In Brainstorm, three atlases are imported simultaneously from FreeSurfer and stored as `Atlas` array entries within each `tess_*.mat` surface file: Desikan-Killiany (34 gyral regions per hemisphere), Destrieux (74 sulco-gyral regions per hemisphere), and DKT (a refined version of Desikan-Killiany with improved boundary reliability).

**Why Brainstorm does it this way:** Storing multiple atlases in the same surface file allows instantaneous switching between parcellation schemes without re-processing. Each atlas's `Scouts` array defines the vertex indices belonging to each named region, enabling immediate extraction of region-average time-series for connectivity analysis.

**Key parameters and their effect:**

| Atlas | Regions (per hemisphere) | Granularity | Best for |
|---|---|---|---|
| Desikan-Killiany | 34 | Coarse gyral | Standard whole-brain connectivity; widely used in literature |
| Destrieux | 74 | Fine sulco-gyral | SEEG contact labeling (sulcal contacts); finer-grained connectivity |
| DKT | 31 | Gyral (refined boundaries) | Modern FreeSurfer default; improved inter-rater reliability |

**Edge cases:** Parcellation accuracy degrades near the temporal poles, orbitofrontal cortex, and insular cortex — regions with high inter-individual sulcal variability that are also among the most common SEEG target areas. Atlas labels in these regions should be treated as approximate and cross-checked against individual sulcal anatomy in the surface viewer.

---

### ASEG Subcortical Segmentation

**What it is:** FreeSurfer's Automatic Segmentation (ASEG) is a volumetric labeling of approximately 45 subcortical and white matter structures, produced by applying a Gaussian classifier atlas (trained on manually labeled brains) to the T1 intensity volume via the `mri_ca_label` step of `recon-all`. Each voxel in the output volume is assigned an integer label corresponding to a named structure.

**Why Brainstorm does it this way:** ASEG provides the only automated method for labeling subcortical structures without manual delineation. The integer label map is stored in the `Labels` field of the MRI `.mat` file, enabling both visual overlay and coordinate-based lookup. When an electrode contact's MRI voxel coordinates are known, the ASEG label at that voxel position is the automated anatomical assignment.

**Key parameters and their effect:**
- Voxel resolution: 1 mm isotropic — sets the spatial precision of structure boundaries; label assignment uncertainty at boundaries is ±1 voxel (±1 mm)
- Atlas training set: Buckner Lab manually labeled brains — valid for typical adult anatomy; may be less accurate for pediatric brains, atrophied brains, or large lesions

**Edge cases:** At the hippocampal-amygdala boundary, ASEG label assignments are particularly uncertain due to similar T1 signal intensities and small inter-structure distances. In patients with hippocampal sclerosis, the atrophic hippocampus may be undersegmented (labeled as amygdala or white matter), leading to systematic contact misclassification. Manual review against the T1 is always recommended for contacts near this boundary.

---

### MRI/Surface Registration Verification

**What it is:** The registration check computes the `tess2mri_interp` matrix (see Mathematical Foundations section) and projects the cortical surface back onto the MRI volume as a set of contour lines in all three slice planes. The yellow lines represent where the surface vertex positions fall within the MRI voxel grid. Correct registration is visually confirmed when these lines coincide with the gray matter tissue boundary visible in the T1 intensity image.

**Why Brainstorm does it this way:** FreeSurfer extracts surfaces that are, by construction, aligned to the MRI from which they were computed. However, the MRI imported into Brainstorm may have been resampled, reoriented, or had incorrect coordinate metadata, which can introduce a misalignment between the MRI volume and its associated surfaces. The registration check catches any such discrepancy at the earliest point in the pipeline.

**Key parameters and their effect:** This step has no user-adjustable parameters within Brainstorm. The quality of registration is entirely determined by the upstream FreeSurfer pipeline and the accuracy of fiducial placement during MRI import (Tutorial 2).

**Edge cases:**
- Cached interpolation matrix: the `tess2mri_interp` result is cached in the surface `.mat` file after first computation. If fiducials are repositioned or the MRI is re-imported, the cache must be manually deleted and the check re-run. Brainstorm does not automatically invalidate the cache on upstream file changes.
- Regional failure: surfaces may be well-registered globally but show local deviations at the inferior temporal pole or orbitofrontal cortex due to FreeSurfer skull stripping errors; systematic review of all three planes across the full brain extent is necessary.
- Mirror flip: a left-right coordinate flip (from swapped LPA/RPA fiducials) produces a mirror-image surface that will appear plausible in one hemisphere but reversed in the other; this catastrophic error invalidates all lateralized analyses.

---

## Brainstorm Implementation Details

### Internal Data Structures

**`subjectimage_*.mat`** — Stores a T1 MRI volume with the following key fields:

| Field | Content |
|---|---|
| `Cube` | 3D array of MRI intensity values (uint8 or int16) |
| `Voxsize` | 3-element vector of voxel dimensions in mm |
| `R` | 3x3 rotation matrix for MRI-to-SCS transformation |
| `T` | 3x1 translation vector for MRI-to-SCS transformation |
| `SCS.NAS, SCS.LPA, SCS.RPA` | Fiducial coordinates in MRI voxel millimeter space |
| `NCS.R, NCS.T` | Affine component of MNI normalization |
| `Labels` | 3D integer array of ASEG labels (same size as Cube), populated when ASEG atlas is displayed |

**`tess_*.mat`** — Stores a surface mesh with the following key fields:

| Field | Content |
|---|---|
| `Vertices` | [N_vertices x 3] matrix of vertex coordinates in SCS (meters) |
| `Faces` | [N_faces x 3] matrix of face indices (1-indexed, each row = triangle) |
| `VertNormals` | [N_vertices x 3] matrix of unit normal vectors at each vertex |
| `Curvature` | [N_vertices x 1] vector of mean curvature values (from FreeSurfer) |
| `SulciMap` | [N_vertices x 1] binary vector (1 = sulcal, 0 = gyral) |
| `VertConn` | Sparse [N_vertices x N_vertices] adjacency matrix of mesh topology |
| `Atlas` | Array of atlas structures, each with `Name` (string) and `Scouts` (array of labeled vertex sets) |
| `tess2mri_interp` | Sparse [N_voxels x N_vertices] interpolation matrix (cached after first registration check) |

### Brainstorm-Specific Naming Conventions

- Default surface designation is stored as an integer index in the subject database structure (`sSubject.iCortex`, `sSubject.iScalp`, `sSubject.iInnerSkull`, `sSubject.iOuterSkull`). This is a database-level property, not a file-level property; re-importing anatomy does not reset it.
- Surface file names encode the surface type and vertex count (e.g., `tess_cortex_pial_low.mat`, `tess_cortex_white_15002V.mat`). The `_low` suffix indicates Brainstorm-downsampled versions.
- The ASEG atlas file is typically named `subjectimage_aseg.mat` and contains the `Labels` field as its primary content.

### Pipeline Scripting Implications

When scripting in MATLAB via Brainstorm's process pipeline:
- The default cortex surface is accessed via `sSubject = bst_get('Subject', SubjectName); CortexFile = sSubject.Surface(sSubject.iCortex).FileName;`
- The `tess2mri_interp` cache can be cleared by loading the surface `.mat` file, removing the `tess2mri_interp` field, and saving. The next call to a function that requires it will recompute.
- Atlas scouts are accessed as `sSurf.Atlas(iAtlas).Scouts(iScout).Vertices` — a vector of vertex indices for that region.

---

## Limitations and Assumptions

### MRI and Surface Quality Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| T1 MRI has adequate gray-white contrast | FreeSurfer surface extraction depends on intensity gradients at the gray-white and pial-CSF boundaries | Poor contrast (incorrect TI, motion, low field strength) produces inaccurate or failed surfaces |
| No gadolinium enhancement in T1 input | Dural enhancement mimics cortex and corrupts pial surface extraction | Any T1 acquired with contrast agent must not be used for FreeSurfer surface reconstruction |
| 1 mm isotropic or better voxel resolution | Sub-millimeter tissue boundaries require adequate spatial sampling to avoid partial volume errors | Coarser voxels produce blurred intensity gradients; surfaces may be displaced by 0.5–2 mm |
| FreeSurfer `recon-all` completed without errors | All surfaces and parcellations assume a topologically correct reconstruction | Topology errors, skull stripping failures, or incomplete `recon-all` produce invalid surfaces that must be repaired before import |
| Fiducial points placed accurately during import | SCS coordinate accuracy scales directly with fiducial placement precision | Errors of >2 mm in nasion or preauricular point placement produce equivalent systematic source localization errors |

### Coordinate System Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| SCS is a rigid-body transformation (no scaling) | Metric distances in SCS exactly reflect physical distances in millimeters | Violation is impossible by construction; only applies if the fiducials were correctly placed on the MRI |
| MNI normalization is accurate throughout the brain | Atlas-based anatomical labels and cross-subject comparisons assume the deformation field correctly maps individual anatomy to the MNI152 template | Large structural lesions, extreme atrophy, pediatric brains, or post-operative anatomy may cause local normalization failures with errors >1 cm |
| Brain shift between pre-surgical MRI and post-implantation CT is negligible | CT-to-MRI rigid-body coregistration assumes the brain has not moved between acquisitions | Pneumocephalus after SEEG implantation causes brain displacement of 2–5 mm; this is a systematic error in all post-implantation contact localization |

### Atlas and Parcellation Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| Population atlas is representative of individual anatomy | Atlas-based labels (DK, Destrieux, ASEG) assign labels based on group average anatomy | Patients with significant structural abnormality (large FCD, heterotopia, extensive atrophy) may have individual anatomy that deviates substantially from atlas priors |
| Atlas choice does not affect scientific conclusions | In practice the node set is fixed by atlas choice | Connectivity matrices and graph metrics computed with different atlases are not directly comparable; atlas sensitivity must be tested for robust findings |
| ASEG hippocampal boundary is accurate | Contact-to-structure assignments near hippocampal-amygdala boundary rely on ASEG voxel labels | ASEG boundary precision is ±1 mm in healthy anatomy; degrades to ±3–5 mm in hippocampal sclerosis |

**What to do when assumptions break:**
- Poor MRI quality: attempt `recon-all` with alternative preprocessing options (e.g., `-gcut` for skull stripping); if reconstruction remains inadequate, use an alternative MRI acquisition; consider using a template-based anatomy for group analysis
- MNI normalization failure: apply lesion-masked normalization in SPM12 (lesion in exclusion mask during segmentation); consider ANTs SyN registration as an alternative [UNCERTAIN: Brainstorm may not natively import ANTs-derived warp fields]
- ASEG errors near hippocampal sclerosis: perform manual correction of the ASEG volume in FreeSurfer's `freeview`, then re-import; use dedicated hippocampal subfield segmentation (`recon-all -hippocampal-subfields`) for higher precision
- Registration check failure: re-examine fiducial placements from Tutorial 2; if FreeSurfer surfaces show systematic offset from the MRI, FreeSurfer reconstruction may need to be rerun

---

## Comparison with Alternatives

### Cortical Surface Reconstruction Pipelines

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| FreeSurfer recon-all (used here) | Mature pipeline; extensively validated; computes surfaces, thickness, curvature, atlases, and ASEG in single workflow; >20 years of published use | Computationally expensive (~6–12 hours per subject); requires good quality T1 MRI; known failures at temporal/frontal poles; not robust for pediatric or pathological brains without modification | Standard choice for adult neuroimaging with 3T MPRAGE; default for Brainstorm integration |
| CAT12 (SPM toolbox) | Faster (~2 hours); integrated with SPM12 workflow; good performance on diverse MRI qualities; VBM and surface analysis in one pipeline | Less widely used for SEEG/ECoG pipelines; Brainstorm integration requires additional steps; atlas parcellations differ from FreeSurfer | When FreeSurfer fails on challenging data; when SPM12 is already the primary analysis environment |
| FastSurfer | Neural network-based; ~1 hour processing time; demonstrated comparable accuracy to FreeSurfer 6 | Newer pipeline with less validation history; requires GPU for fast processing; Brainstorm import pathway less established | Large cohort studies where processing time is a constraint; increasingly used in clinical research settings |
| ANTs cortical thickness | Flexible; handles non-standard anatomies well; can be tuned for pediatric or atrophied brains | Complex pipeline requiring substantial expertise to configure; no direct Brainstorm import pathway | Pediatric cohorts; pathological anatomy where FreeSurfer consistently fails |

### Cortical Parcellation Atlases

| Atlas | Regions | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|---|
| Desikan-Killiany (used here) | 68 cortical | Most widely used; maximizes comparability with published literature | Coarse; sulcal contacts assigned to adjacent gyri; misses sub-gyral specialization | Standard whole-brain connectivity studies requiring cross-study comparison |
| Destrieux | 148 cortical | Includes sulcal labels; finer granularity; better SEEG contact specificity | Less widely used in literature; finer nodes increase connectivity matrix sparsity | SEEG contact labeling; studies requiring sulcal-level anatomical precision |
| DKT | 62 cortical | Improved boundary reliability over DK; modern FreeSurfer default | Less published connectivity work; regions differ slightly from DK | New studies not constrained by DK convention; when inter-rater reliability at boundaries is important |
| Schaefer parcellations | 100–1000 cortical (user-selected) | Functional architecture-based; available at multiple resolutions; increasingly used in connectivity literature | Requires additional import into Brainstorm beyond standard FreeSurfer output; not available in Tutorial 3 directly | High-resolution functional connectivity studies; when atlas resolution must be varied as sensitivity analysis |

---

## Epilepsy Research Applications

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**

### SEEG Contact Localization

The coordinate system pipeline established in this tutorial is the foundation for all SEEG contact localization. The chain — MRI voxel coordinates → SCS coordinates → MNI coordinates — converts contact positions from image space to anatomical atlas space. At each SEEG contact, the analyst can determine: (1) which atlas parcel the contact overlies (cortical surface proximity), (2) which ASEG label is present at the contact's voxel position (subcortical assignment), and (3) the MNI coordinates for group-level comparison.

Contact localization accuracy is clinically consequential because the distinction between, for example, a contact in hippocampal CA1 vs. the parahippocampal gyrus vs. the entorhinal cortex determines how interictal spike and ictal onset patterns are interpreted within the mesial temporal lobe epilepsy circuit. Current automated contact localization pipelines (GARDEL, iElectrodes, Brainstorm's SEEG module) typically achieve sub-millimeter localization accuracy for individual contacts, but atlas label assignment accuracy is limited by the atlas boundary precision (~1–2 mm for ASEG, ~2–5 mm for Desikan-Killiany) rather than by contact localization per se.

### Mesial Temporal Lobe Epilepsy (mTLE) Anatomical Substrate

Mesial temporal lobe epilepsy — the most common form of drug-resistant focal epilepsy in adults — involves the hippocampus, amygdala, entorhinal cortex, and parahippocampal gyrus as the core anatomical circuit. All of these structures are visible and labeled in Tutorial 3: the hippocampus and amygdala as ASEG volume labels (Step 6) and subcortical surface tessellations (Step 7); the entorhinal cortex and parahippocampal gyrus as Destrieux atlas parcels on the cortical surface (Step 4/5).

Research has reported that approximately 60–70% of patients with unilateral hippocampal sclerosis (HS) who undergo anterior temporal lobectomy achieve Engel Class I (seizure freedom) outcomes at 1–2 years post-operatively. [CITATION NEEDED: Wiebe S et al. (2001). A randomized, controlled trial of surgery for temporal-lobe epilepsy. New England Journal of Medicine. 345(5):311–318.] The anatomical precision required to determine whether an individual patient's hippocampus is sclerotic, correctly lateralize the pathology, and assess its relationship to potential SEEG electrode targets is precisely the workflow that Tutorial 3's anatomy inspection tools support — in a research context.

### Focal Cortical Dysplasia (FCD) Localization

Focal cortical dysplasia lesions, particularly FCD Type IIb (with balloon cells) and FCD Type I (subtle laminar disorganization), are frequently located within sulcal depths. The pial surface's rendering of sulcal anatomy in 3D (Step 4) — with sulcal depths visible as darker regions in the curvature-based shading — is one of the few tools that makes sulcal-floor lesions visually accessible. FreeSurfer's surface curvature and thickness maps (both accessible from the surface visualization) can reveal regions of abnormal cortical folding geometry that may correspond to dysplastic cortex. These observations are research-level indicators that require formal neuroradiological confirmation.

The high-resolution (65k or 336k vertex) surfaces are particularly important for FCD research because FCD lesions can span as few as 1–2 cm² of cortical area, and the 15k-vertex default surface may not represent sulcal geometry at sufficient detail to capture these features accurately.

### Hippocampal Sclerosis and ASEG Volumetry

FreeSurfer's ASEG-based hippocampal volume measurement is among the most widely used research biomarkers in epilepsy neuroimaging, with reported sensitivity of approximately 80–90% for detecting unilateral hippocampal sclerosis relative to pathological confirmation [CITATION NEEDED: meta-analysis of hippocampal volumetry sensitivity in HS]. The ASEG display in Step 6 provides visual confirmation that the hippocampal segmentation is correct — particularly important in patients with severe atrophy where ASEG may underestimate hippocampal volume.

FreeSurfer 7's dedicated hippocampal subfield segmentation module (`recon-all -hippocampal-subfields`) provides parcellation into CA1, CA3, CA4, dentate gyrus, subiculum, and other subfields, enabling research into which hippocampal subfields are affected by sclerosis and how this relates to seizure onset patterns and surgical outcomes [VERSION - VERIFY CURRENT RELEASE for hippocampal subfields module availability]. This extended segmentation is not covered in Tutorial 3 but builds directly on the ASEG foundation.

### Thalamocortical Networks and Generalization

The thalamus plays a central role in seizure propagation and generalization. Research on thalamocortical network involvement in multiple epilepsy syndromes, including temporal lobe epilepsy (anterior nucleus) and juvenile myoclonic epilepsy (diffuse thalamocortical connectivity), motivates the inclusion of thalamic nodes in connectivity analyses. The ASEG thalamic label (viewed in Step 6) and thalamic surface mesh (Step 7) provide the entry points for thalamic node definition in Brainstorm connectivity workflows. Note that ASEG treats the thalamus as a single bilateral structure; thalamic nucleus-level resolution requires dedicated tools (e.g., FreeSurfer 7 thalamic segmentation or the Morel histological atlas) [CITATION NEEDED: Morel A et al. atlas reference] that are beyond Tutorial 3's scope.

### MRI-Negative Epilepsy

Approximately 30–40% of patients undergoing presurgical evaluation have no visible lesion on standard clinical MRI. In this population, the accuracy of the anatomical model established in Tutorial 3 is especially critical: source-localized scalp EEG discharges or SEEG-based connectivity findings have no visible structural anchor, and their anatomical interpretation depends entirely on the precision of atlas registration and coordinate system accuracy. Any registration error that would be clinically tolerable in the lesional case (where the surgeon can visually verify proximity to a visible target) becomes a potential source of false negative findings in MRI-negative epilepsy.

---

## Connectivity Analysis Integration

Tutorial 3 establishes the anatomical infrastructure for all subsequent connectivity analyses. The three primary integration points are:

**1. Atlas parcels as connectivity nodes.** The Desikan-Killiany, Destrieux, or DKT atlas parcels selected in this tutorial define the node set V = {v1, ..., vN} of all subsequent brain graphs. Every graph-theoretic metric — degree centrality, betweenness centrality, clustering coefficient, characteristic path length — is computed on this graph and is therefore contingent on atlas choice. Connectivity matrices computed with Desikan-Killiany (68 nodes) and Destrieux (148 nodes) are not directly comparable; small-world statistics must be normalized against null models with the same N.

**2. Surface normals and source-level connectivity sign ambiguity.** The surface normal vectors computed from the cortical mesh (see Mathematical Foundations) define the orientation of each source dipole in orientation-constrained source models. Two adjacent sources on opposite sulcal walls have anti-parallel normals and will produce sign-inverted time-series even when functionally synchronous. Researchers computing connectivity from Brainstorm source estimates must either: use sign-insensitive connectivity metrics (amplitude envelope correlation, imaginary coherence, phase-lag index), use unconstrained (free-orientation) dipole models, or manually harmonize dipole signs. The failure to address this is a common cause of spurious anti-correlations in source-level functional connectivity.

**3. tess2mri_interp as a source projection operator.** The interpolation matrix computed in Step 8 is used to project source time-series onto MRI voxel space for visualization of connectivity maps as anatomical overlays. Its accuracy determines the spatial fidelity of these projections. In multi-modal connectivity analyses (structure-function coupling), the same parcels must be applied consistently to both structural connectivity matrices (from diffusion tractography) and functional connectivity matrices (from EEG/MEG source estimates), requiring that both pipelines use the same atlas and the same surface.

**SEEG sampling bias.** A critical limitation specific to SEEG-based connectivity: SEEG electrodes sample only the regions near implanted contacts, representing a subgraph of the full brain network. Apparent hub nodes in SEEG connectivity analyses may reflect sampling density rather than true network centrality. This limitation is intrinsic to SEEG and is not addressable by any Brainstorm setting; it should be explicitly acknowledged in connectivity analyses derived from SEEG data.

---

## Learning Path

**To understand this more deeply:**

- **Study:** Triangular mesh geometry and the discrete Laplace-Beltrami operator — foundational for understanding curvature, normal computation, and surface-based smoothing
- **Study:** Coordinate system transformations in neuroimaging — the NIfTI header, vox2ras matrices, and the relationship between scanner, world, and standard space
- **Read:** Dale AM, Fischl B, Sereno MI. (1999). Cortical surface-based analysis: I. Segmentation and surface reconstruction. NeuroImage. 9(2):179–194. — the foundational FreeSurfer paper
- **Read:** Fischl B. (2012). FreeSurfer. NeuroImage. 62(2):774–781. — comprehensive FreeSurfer review [CITATION NEEDED: verify journal and page numbers]
- **Read:** Ashburner J, Friston KJ. (2005). Unified segmentation. NeuroImage. 26(3):839–851. — mathematical basis of SPM12 Segment normalization
- **Read:** Desikan RS et al. (2006). An automated labeling system for subdividing the human cerebral cortex on MRI scans into gyral based regions of interest. NeuroImage. 31(3):968–980. — Desikan-Killiany atlas original paper
- **Read:** Destrieux C et al. (2010). Automatic parcellation of human cortical gyri and sulci using standard anatomical nomenclature. NeuroImage. 53(1):1–15. — Destrieux atlas original paper
- **Read:** Talairach J, Tournoux P. Co-Planar Stereotaxic Atlas of the Human Brain. Thieme, 1988. — historical context for coordinate system conventions [CITATION NEEDED: verify publisher and year]
- **Practice:** Inspect the `tess_*.mat` file contents via "View file contents" in Brainstorm; compare vertex counts across surface resolutions; load the file in MATLAB and examine the Atlas, SulciMap, and VertConn fields directly
- **Practice:** Run the MRI/surface registration check on a test dataset; deliberately displace a fiducial point and observe the effect on registration quality; restore the original fiducial and note how the cache must be cleared

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Subject Coordinate System (SCS) | anatomy | A fiducial-based Cartesian coordinate system defined by the nasion and bilateral pre-auricular points. Serves as the common metric space for co-registering MRI anatomy with EEG/MEG sensor arrays and SEEG electrode positions. Transformation from MRI voxel space is a rigid-body operation (rotation + translation) that preserves metric distances. | MNI coordinate system, fiducial, rigid-body transformation | intermediate |
| MNI Coordinate System (NCS) | anatomy | The Montreal Neurological Institute standard brain space based on the MNI152 template (average of 152 healthy adult brains). Coordinates expressed in mm with origin near the anterior commissure. Required for cross-subject comparison of brain locations, atlas-based labeling, and group-level meta-analysis. | SCS, MNI152, SPM12 Segment, non-linear normalization | intermediate |
| Pial Surface | anatomy | The outer boundary of cortical gray matter, following the interface between cortex and CSF/meninges. Generated by FreeSurfer at the gray matter-CSF intensity transition. Represents the outermost extent of cortical gyri and the deepest extent of sulci. The anatomically preferred surface for EEG/MEG dipole source modeling (closest to pyramidal neuron apical dendrites) and for SEEG contact-to-cortex distance measurement. | White matter surface, mid surface, cortical ribbon, FreeSurfer recon-all | beginner |
| White Matter Surface | anatomy | The inner boundary of cortical gray matter, following the gray matter-white matter intensity transition in T1 MRI. Lies at approximately the infragranular cortical layers (V-VI). Used as an alternative cortex surface in source modeling and as the seeding boundary in anatomically constrained diffusion MRI tractography (ACT). | Pial surface, mid surface, cortical thickness, tractography | intermediate |
| Mid Surface | anatomy | The arithmetic mean of white matter and pial surface vertex positions. Represents approximately the mid-cortical depth. Used as a geometric compromise in source modeling; does not correspond precisely to any specific histological cortical layer. | Pial surface, white matter surface, cortical lamina | intermediate |
| Desikan-Killiany Atlas | anatomy | A gyral-based cortical parcellation dividing each hemisphere into 34 labeled regions (68 total) following major gyral and sulcal landmarks. Published by Desikan et al. (2006). The most widely used cortical atlas in structural and functional connectivity literature, enabling cross-study comparison. Limitations include coarse granularity (~2 cm² per region average) and assignment of sulcal regions to adjacent gyri. | Destrieux atlas, DKT atlas, cortical parcellation, connectivity node | beginner |
| Destrieux Atlas | anatomy | A sulco-gyral cortical parcellation providing 74 labeled regions per hemisphere (148 total), including separate labels for sulcal walls. Published by Destrieux et al. (2010). Preferred over Desikan-Killiany for SEEG contact labeling when contacts lie within sulci. Approximately twice the spatial resolution of Desikan-Killiany. | Desikan-Killiany atlas, sulcal map, SEEG contact labeling | intermediate |
| ASEG | algorithm | FreeSurfer's Automatic Segmentation: a probabilistic atlas-based volumetric labeling of approximately 45 subcortical and white matter structures in MRI voxel space. Computed by `mri_ca_label` during `recon-all`. Used in Brainstorm for subcortical structure display, SEEG contact subcortical labeling, and as the basis for subcortical surface tessellation. Boundary precision is ±1 mm in healthy anatomy; reduced in pathological cases. | FreeSurfer, hippocampus, subcortical segmentation, SEEG contact localization | intermediate |
| tess2mri_interp | algorithm | A sparse matrix of dimension [N_voxels x N_vertices] that maps surface vertex values to nearby MRI voxel positions by neighborhood interpolation. Computed during the MRI/surface registration check and cached in the `tess_*.mat` file. Used for projecting source estimates onto MRI volume space and for registration quality visualization. Must be recomputed after any anatomy modification. | Surface-to-volume interpolation, source estimation, MRI/surface registration | advanced |
| VertConn | algorithm | A sparse square matrix of dimension [N_vertices x N_vertices] encoding the vertex-to-vertex adjacency of a surface mesh. Non-zero entry (i,j) indicates that vertices i and j share a triangle edge. Used for surface-based spatial smoothing, propagation of values across the mesh, and as the geometric substrate for network propagation models. | Surface mesh, triangular tessellation, cortical surface smoothing | advanced |
| SulciMap | anatomy | A per-vertex binary (or continuous) indicator of cortical folding derived from mean surface curvature. Vertices with negative curvature (concave regions) are labeled sulcal; positive curvature (convex regions) are labeled gyral. Imported from FreeSurfer's curvature files (`lh.curv`, `rh.curv`). Used for sulcal shading visualization and in atlas registration algorithms. | Surface curvature, pial surface, sulcus, gyrus | intermediate |
| Surface Normal | algorithm | A unit vector perpendicular to the cortical surface at each vertex, computed from the cross-product of adjacent triangle edges and area-weighted averaging over neighboring faces. Defines the orientation of constrained dipole sources in EEG/MEG forward models, reflecting the columnar organization of pyramidal neurons. Sign ambiguity of surface normals is a known confound for source-level connectivity analyses. | Dipole orientation, cortical column, source model, sign ambiguity | advanced |
| MIP (Maximum Intensity Projection) | visualization | A display mode that renders a 3D volume by selecting the maximum intensity value along each viewing ray. In the context of T1 MRI, MIP highlights white matter and hyperintense structures (calcifications, post-operative changes) but collapses depth information and obscures gray/white matter contrast. More informative for CT volumes (where bone and metal are bright) than for T1 MRI. | MRI viewer, T1-weighted MRI, CT, volume rendering | beginner |
| Neurological orientation | visualization | MRI display convention where the left side of the axial image corresponds to the patient's left hemisphere (brain viewed from the patient's own perspective). Default in Brainstorm. Contrasts with radiological orientation (left side of image = patient's right). Confusion between these conventions is a common source of lateralization errors in SEEG research. | Radiological orientation, axial slice, lateralization | beginner |
| Cortex Surface Resolution | algorithm | The number of vertices on the cortical mesh used as the source space for EEG/MEG inverse modeling. The default 15,002-vertex surface balances anatomical fidelity with BEM computation cost, appropriate for standard 64–128 channel EEG. Higher resolutions (65k, 336k vertices) are needed for high-density EEG, ECoG, or detailed SEEG contact projection. | Source estimation, BEM, forward model, surface mesh | intermediate |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 3 — Display the Anatomy](https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy)_
