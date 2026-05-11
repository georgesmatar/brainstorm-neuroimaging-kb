# Technical Companion: Tutorial 2 — Import the Subject Anatomy

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Basic MRI physics (T1 contrast, voxel space), triangulated mesh concepts, coordinate geometry (rotation matrices, translation vectors), familiarity with FreeSurfer output directory structure
> **Source:** [Brainstorm Tutorial 2 — Import the Subject Anatomy](https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy)
> **Medical disclaimer:** Research and education only. Not medical advice. No output from this document should inform clinical decisions. Epilepsy diagnosis, surgical planning, and treatment require qualified medical professionals.

---

## Overview

Tutorial 2 establishes the anatomical foundation for every subsequent analysis in Brainstorm. It does not process any electrophysiological signal, yet it determines the spatial precision ceiling of every source estimate, connectivity map, and seizure onset zone localization that the later tutorials build toward. The tutorial involves three computationally and neurophysiologically distinct operations: (1) importing a cortical surface reconstruction produced by FreeSurfer's `recon-all` pipeline — a multi-hour process that has already transformed a raw T1-weighted MRI into a triangulated mesh of the pial surface plus subcortical volume labels; (2) manually identifying three anatomical landmarks (nasion, left and right preauricular points) to define a rigid-body Subject Coordinate System (SCS) that bridges MRI space to sensor space; and (3) computing an affine registration of the subject's MRI to the MNI ICBM152 standard space to enable cross-subject comparison and atlas-based parcellation. Each of these steps introduces its own class of approximation and potential error, and understanding their mathematical structure is essential for interpreting the limitations of any downstream result, particularly in the context of epilepsy research where localization precision translates directly into the clinical research question of where the seizure onset zone resides.

---

## Mathematical Foundations

### Rigid-Body Coordinate Transformation: Subject Coordinate System (SCS)

**The problem:** MEG and EEG sensors are positioned in physical space relative to the subject's head. The MRI is a digital volume in its own voxel space. To project sensor measurements onto the brain, a common coordinate system must be defined that both the sensor geometry and the MRI anatomy can be expressed in. The SCS provides this bridge using three anatomical landmarks that are identifiable both on the MRI and on the physical head.

**Mathematical formulation:**

```
r_SCS = R · r_MRI + T
```

where R is constructed from the three fiducial vectors as follows. Let:

```
v_NAS  = MRI coordinate of nasion (millimeters)
v_LPA  = MRI coordinate of left preauricular point
v_RPA  = MRI coordinate of right preauricular point

Origin = (v_LPA + v_RPA) / 2

x_hat  = (v_NAS - Origin) / || v_NAS - Origin ||          [anterior direction]
z_hat  = (x_hat × (v_LPA - Origin)) / || x_hat × (v_LPA - Origin) ||   [superior]
y_hat  = z_hat × x_hat                                     [left]

R      = [x_hat | y_hat | z_hat]^T     (3×3 orthogonal rotation matrix)
T      = -R · Origin                   (3×1 translation vector)
```

| Variable | Definition | Units/Range |
|---|---|---|
| r_MRI | Position vector in MRI voxel millimeter space | mm, subject-specific |
| r_SCS | Position vector in Subject Coordinate System | mm |
| R | 3×3 orthogonal rotation matrix; columns are unit vectors of SCS axes expressed in MRI space | Dimensionless |
| T | 3×1 translation vector | mm |
| v_NAS | Nasion MRI coordinates | mm (e.g., [127, 213, 139] for tutorial dataset) |
| v_LPA | Left preauricular MRI coordinates | mm |
| v_RPA | Right preauricular MRI coordinates | mm |
| Origin | Midpoint between LPA and RPA — SCS origin | mm |

**Derivation sketch:** The construction is a standard orthonormal frame derivation (Gram-Schmidt orthogonalization applied to the three landmark vectors). The x-axis is the normalized vector from the LPA-RPA midpoint toward the nasion. The z-axis is chosen to be orthogonal to x and in the plane defined by all three fiducials (via the cross product). y completes the right-handed frame. The resulting R is an orthogonal matrix (R^T = R^{-1}) so the inverse transform — projecting from SCS back to MRI — is simply r_MRI = R^T · (r_SCS - T).

**Interpretation:** Every point in MRI space is expressible in SCS millimeters with anatomical meaning: positive x is anterior, positive y is left, positive z is superior. Sensor positions digitized in the physical lab — using Polhemus or similar digitizers referenced to the same three landmarks — can be expressed in SCS and thereby co-registered to the MRI anatomy. The SCS is the spatial hub that all modalities pass through.

**Error propagation:** If a fiducial is misplaced by distance δ in any direction, this introduces a rotation error of approximately δ/d radians in the affected axis, where d is the relevant inter-fiducial distance (~100-150 mm for typical adult heads). A 5 mm error in the preauricular point translates to ~3-5 degrees of rotational error, which at temporal lobe distances of 80-90 mm from the SCS origin produces source localization displacements of 4-8 mm. Errors in fiducials closer to the axis of rotation (i.e., nasion for roll) produce smaller angular errors. Errors at the preauricular points — the most variable fiducials — produce the largest rotational errors about the anterior-posterior axis, maximally affecting superior and inferior source positions.

---

### Affine MNI Normalization (maff8)

**The problem:** Each individual's brain occupies a unique geometry in MRI voxel space. Without a common reference space, source localization results from different subjects cannot be compared, and published neuroimaging atlases — which are defined in standard space — cannot be applied to assign anatomical labels. MNI normalization computes a spatial transform mapping the individual MRI to a standard template, making cross-subject and cross-atlas comparisons possible.

**Mathematical formulation:**

The maff8 method minimizes a cost function derived from the SPM12 Unified Segmentation framework (Ashburner and Friston, NeuroImage 26:839-851, 2005):

```
minimize over {A, c_k}:  sum_voxels [ - log P(I(x) | c_k, A) - log P(c_k | x, A) ]

subject to: A is a 12-parameter affine transformation matrix
            c_k are tissue class parameters (GM, WM, CSF)
```

In the simpler affine-only formulation (the maff8 approximation):

```
A* = argmin_A  sum_x [ I_subject(A(x)) - I_template(x) ]^2 + lambda * R(A)
```

where R(A) is a regularization term penalizing deviations from the identity transform, weighted by lambda.

The 12-parameter affine transform A encompasses:

```
A = T_translate · R_rotate · S_scale · H_shear

Parameters:
  3 translations (t_x, t_y, t_z)
  3 rotations    (phi_x, phi_y, phi_z) — Euler angles
  3 scale factors (s_x, s_y, s_z)
  3 shear factors (h_xy, h_xz, h_yz)
```

| Variable | Definition | Units/Range |
|---|---|---|
| I_subject(x) | Voxel intensity of subject T1 MRI at position x after applying transform | Arbitrary MRI intensity units |
| I_template(x) | Voxel intensity of MNI ICBM152 template at standard-space position x | Arbitrary units |
| A | 4×4 homogeneous affine transformation matrix | Dimensionless (applied to mm coordinates) |
| A* | Optimal affine transform minimizing cost function | — |
| lambda | Regularization weight | Dimensionless |
| R(A) | Regularization term penalizing excessive deformation | Dimensionless |
| P(I | c_k, A) | Likelihood of observed intensity given tissue class and transform | Probability |
| P(c_k | x, A) | Prior probability of tissue class c_k at standard-space location x | Probability (from SPM12 tissue probability maps) |

**Derivation sketch:** The SPM12 unified segmentation treats registration and tissue segmentation as coupled problems that are optimized simultaneously via an Expectation-Maximization (EM) algorithm. In the E-step, tissue class memberships (GM/WM/CSF probabilities) are estimated given the current transform. In the M-step, the transform and tissue class parameters are updated to maximize the expected complete-data log-likelihood. The maff8 method applies a restricted version of this framework that solves only the affine (linear) registration component, using the tissue probability maps to guide registration without explicitly solving for non-linear deformation fields. The result is a 4×4 affine matrix that places the subject brain in approximate alignment with the MNI ICBM152 template.

**Interpretation:** After normalization, each voxel in the subject's MRI can be mapped to an MNI coordinate (x, y, z) in millimeters, with the MNI origin placed near the anterior commissure. MNI coordinates follow the radiological convention: +x is right, +y is anterior, +z is superior. A source localized at, for example, MNI [-26, -14, -22] can be identified as left hippocampus by lookup in published anatomical atlases (AAL, Brainnetome) or by comparison with published coordinates from epilepsy research series.

**Critical limitation — linearity:** A 12-parameter affine transform preserves straight lines and planes. The human brain is not globally affine: individual sulcal patterns deviate non-linearly from the template. After affine normalization, gross lobar positions align well, but sulcal-level anatomy (gyral crowns, sulcal fundus positions) may be displaced by 5-15 mm in highly variable regions (frontal pole, temporal pole, parieto-occipital regions). This residual error is acceptable for coordinate reporting to the precision standard of the published literature (~5-10 mm), but is insufficient for voxel-level group analyses (VBM) or precise atlas parcel boundary assignment in structurally abnormal brains.

---

### Mesh Decimation: Cortical Surface Downsampling

**The problem:** FreeSurfer produces a cortical surface with approximately 163,000 vertices per hemisphere (~326,000 total). Computing a lead field matrix for source estimation at this resolution is computationally impractical: for a 275-channel MEG system, the lead field matrix alone would require approximately 270 million floating-point values. Mesh decimation reduces this to a computationally tractable representation while preserving the surface topology and minimizing geometric distortion.

**Mathematical formulation:**

Brainstorm applies a topology-preserving surface decimation algorithm (broadly of the class described by Garland and Heckbert, 1997 — quadric error metrics):

```
For each vertex v_i with associated quadric error matrix Q_i:
  Cost of collapsing edge (v_i, v_j) = v*^T (Q_i + Q_j) v*
  where v* = argmin_v  v^T (Q_i + Q_j) v    (optimal collapse position)
  
Remove edges in order of increasing collapse cost until target vertex count is reached.
```

| Variable | Definition | Units/Range |
|---|---|---|
| v_i | Position vector of vertex i | mm (3D Cartesian) |
| Q_i | 4×4 quadric error matrix for vertex i; encodes the sum of squared distances from surrounding triangular planes | mm^2 |
| v* | Optimal position for the merged vertex after edge collapse | mm |
| Target vertex count | User-specified output resolution | Default 15,000; range ~5,000–75,000 |

**Derivation sketch:** Each vertex is associated with the set of triangles sharing it. The quadric matrix Q_i encodes the summed squared distance from the vertex to all its surrounding planes. Collapsing an edge merges two vertices into one at the position v* that minimizes the combined quadric error — minimizing distortion of the local surface geometry. Edges whose collapse introduces the smallest geometric error are removed first, iterating until the target vertex count is reached. Topology preservation is enforced by constraints that prevent the creation of non-manifold configurations (self-intersections, holes, handles).

**Interpretation and tradeoffs:**

| Vertex count | Approx. inter-vertex spacing | Lead field size (275-ch MEG) | Suitable for |
|---|---|---|---|
| 5,000 | ~10-12 mm | ~11 MB | Quick screening only; loses sulcal detail |
| 15,000 (default) | ~4-6 mm | ~33 MB | Standard scalp EEG/MEG source estimation |
| 30,000 | ~3-4 mm | ~66 MB | High-density EEG (256+ channels), MEG |
| 75,000 | ~1-2 mm | ~165 MB | Near-native resolution; high-res cortical mapping |

The spatial resolution of source estimation cannot exceed the inter-vertex spacing. Importantly, adding vertices beyond the information content of the sensor array provides no benefit: the spatial resolution of source estimation is ultimately limited by the sensor count and configuration, not the mesh resolution, once the mesh is finer than the sensor spatial Nyquist.

---

## Signal Processing and Neuroimaging Concepts

### Source Space Definition

**What it is:** The source space is the discrete set of candidate current dipole locations at which Brainstorm will model neural activity. The cortical mesh vertices define these locations. Each vertex typically represents a fixed-orientation dipole constrained to be perpendicular to the local surface normal (cortical constraint), or alternatively a free-orientation triplet with three independent components.

**Why Brainstorm does it this way:** Constraining dipoles to the cortical surface encodes the prior knowledge that the primary generators of scalp EEG and MEG are pyramidal neurons in the cortical gray matter, which are arranged in columns perpendicular to the local cortical surface. This constraint reduces the source estimation problem from 3 degrees of freedom per location (free dipole) to 1 (fixed-orientation), reducing the ill-posed inverse problem dimensionality by a factor of 3.

**Key parameters and their effect:**
- **Vertex count:** Controls the spatial resolution/computation tradeoff (see Mesh Decimation above).
- **Surface type (pial vs. white vs. mid):** Pial surface (default) places dipoles at the CSF-gray matter boundary; white surface places them at the WM-GM boundary; mid-cortical surface (midway between) is sometimes preferred for MEG. The choice introduces a ~2-3 mm systematic displacement in apparent source depth.
- **Orientation constraint:** Fixed-normal (default in Brainstorm) vs. unconstrained (free) vs. loosely-constrained. Fixed-normal is appropriate for smooth sulcal/gyral surfaces; near regions with high curvature, fixed-normal orientations may be less accurate.

**Edge cases:** FreeSurfer surface reconstruction errors (holes, topological handles, skull stripping artifacts) propagate directly into the source space. A surface with a topological error near the temporal pole creates vertices with incorrect normal orientations, causing systematic source estimate errors in that region even if the estimation algorithm is correct.

---

### Boundary Element Model (BEM) Head Surface

**What it is:** The BEM approximates the volume conductor of the head as a set of nested, piecewise-homogeneous shells (brain/CSF, skull, scalp). The head surface and inner skull mesh imported alongside the cortex in Tutorial 2 define the BEM geometry used to compute the forward model (Tutorial 20).

**Why Brainstorm does it this way:** The quasi-static electromagnetic forward problem (computing the sensor potentials or fields produced by a dipole source) requires modeling how electrical currents spread through the conducting medium of the head. The BEM solves this problem numerically on the interface surfaces between compartments, avoiding the need to mesh the full 3D volume. The head surface quality from FreeSurfer import directly determines forward model accuracy.

**Key parameters and their effect:**
- **Skull conductivity:** The most influential and least well-known BEM parameter. Literature values range 0.006-0.032 S/m (a five-fold range), substantially affecting source depth estimates in EEG. MEG is less sensitive to skull conductivity. [CITATION NEEDED: skull conductivity variability meta-analysis, search terms: EEG skull conductivity range]
- **Number of BEM surfaces:** Single-layer (scalp only, appropriate for MEG) vs. three-layer (scalp, outer skull, inner skull, required for EEG). The cortex mesh is used as the innermost BEM surface in some implementations.

---

### Coordinate System Chain

The anatomy import tutorial establishes three sequential coordinate transforms that all downstream analyses inherit:

```
MRI voxel space
    ↓  [fiducial placement — Step 3]
Subject Coordinate System (SCS)
    ↓  [channel file import — Tutorial 4]
Sensor space / SEEG contact space
    
MRI voxel space
    ↓  [MNI normalization — Step 4]
MNI standard space
    ↓  [atlas lookup]
Anatomical region labels (AAL, Desikan-Killiany, Destrieux)
```

Each transform is a potential source of localization error. These errors are approximately independent and their effects add in quadrature to determine total spatial uncertainty. For epilepsy research where source estimates are compared to SEEG contact positions (themselves localized via CT-MRI co-registration), the chain extends further:

```
Post-implant CT voxel space
    ↓  [mutual information co-registration]
Pre-implant MRI (= FreeSurfer T1) voxel space
    ↓  [fiducial-defined SCS transform]
SCS space
    ↓  [forward model / inverse solution]
Source estimate space
```

---

### FreeSurfer recon-all: What Has Already Run Before Import

When Brainstorm imports a FreeSurfer folder, it is receiving the output of a completed ~6-hour pipeline. Understanding what recon-all has computed matters for interpreting what can go wrong. The stages most relevant to Brainstorm import quality are:

| recon-all stage | What it produces | Import consequence if this fails |
|---|---|---|
| Motion correction & averaging | Improved SNR T1 volume | Noisy surface placement |
| B1 bias field correction (nu_correct) | Intensity-homogenized T1 | Incorrect GM/WM boundary placement, especially at temporal poles |
| Skull stripping (watershed) | brain.mgz, brainmask.mgz | Over/under-erosion → pial surface deviation from true cortex |
| White matter segmentation | wm.mgz | Incorrect inner surface, affects cortical thickness |
| Pial surface extraction | lh.pial, rh.pial | The primary source space mesh: errors here propagate into all source estimates |
| Subcortical segmentation (ASEG) | aseg.mgz | Loss of hippocampal/thalamic/amygdalar labels if missing |
| Cortical parcellation | .annot files | Loss of Desikan-Killiany / Destrieux atlas labels for ROI analyses |

**The file that Brainstorm uses as the MRI volume** is `mri/T1.mgz` — the FreeSurfer-conformed version (isotropic 1 mm, 256^3 voxels), not the original DICOM or NIfTI input. All fiducial and normalization coordinates computed in Brainstorm are in the conformed T1 space. Any post-implant CT used for SEEG electrode localization must be registered to this conformed T1, not to the original acquisition.

---

## Brainstorm Implementation Details

**Subject directory structure:**
Brainstorm stores all subject anatomy in `<protocol_folder>/anat/<SubjectName>/`. The core files created by import are:

- `brainstormsubject.mat` — subject metadata record; links anatomy to functional data
- `subjectimage_*.mat` — the imported MRI volume plus SCS (`Landmarks.SCS` struct with fields `R`, `T`, `NAS`, `LPA`, `RPA`) and NCS (`Landmarks.NCS` struct with fields `R`, `T`, `AC`, `PC`, `IH`, plus `Orig2MNI` affine matrix)
- `tess_cortex_pial_low.mat` — downsampled pial surface (default 15,000 vertices); this is the primary source space
- `tess_cortex_pial_high.mat` — higher resolution pial surface if imported
- `tess_head.mat` — head surface mesh (outer scalp boundary; used for BEM and visualization)
- `tess_innerskull.mat`, `tess_outerskull.mat` — skull boundary surfaces for three-layer BEM
- `tess_cortex_white_low.mat` — white matter surface
- Additional surfaces for each ASEG-labeled subcortical structure when Volume atlases option is selected

[UNCERTAIN: exact file naming may vary between Brainstorm versions; verify naming against the Brainstorm release in use before scripting — VERSION - VERIFY CURRENT RELEASE]

**SCS and NCS storage in .mat files:**
The `Landmarks.SCS` field stored in `subjectimage_*.mat` contains:
- `R`: 3×3 rotation matrix (MRI→SCS)
- `T`: 3×1 translation vector (mm)
- `NAS`, `LPA`, `RPA`: MRI millimeter coordinates of each fiducial

The `Landmarks.NCS` field contains:
- `R`: 3×3 rotation matrix (MRI→NCS)
- `T`: 3×1 translation vector
- `AC`, `PC`, `IH`: MRI millimeter coordinates of commissure landmarks
- `Orig2MNI`: the affine matrix mapping MRI voxel indices to MNI millimeters

**Pipeline scripting implications:**
When scripting anatomy import (Tutorial 28), the relevant Brainstorm functions are `bst_import_anatomy_folder()` for FreeSurfer data and `bst_normalize_mni()` for normalization. Fiducial positions can be set programmatically by modifying the `Landmarks.SCS` struct before calling the pipeline functions. For multi-subject batch processing, scripted anatomy import is standard practice; manual fiducial placement must still be performed per subject (it cannot be meaningfully automated) unless automated landmark detection tools are separately integrated.

**ASEG import behavior and storage:**
When "FreeSurfer + Volume atlases" is selected, Brainstorm creates individual `.mat` surface files for each ASEG-labeled structure. For a full FreeSurfer ASEG, this may add 30-40 surface files to the anatomy folder. For multi-subject studies, this significantly increases storage and database query time. Consider importing ASEG selectively for subjects where subcortical contact labeling is required.

---

## Limitations and Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| Fiducial points are anatomically precise | SCS orientation and origin depend on landmark accuracy | Inter-rater variability in preauricular point placement (4-7 mm RMS) degrades rotational accuracy; temporal lobe sources maximally affected |
| FreeSurfer pial surface accurately represents cortical geometry | Source space locations match true cortical positions | FCD lesions, perilesional edema, prior resections, skull stripping failure, motion artifact in T1 — all cause local pial surface errors |
| Affine normalization adequately maps subject to MNI space | MNI coordinate labels are accurate to ~5-10 mm | Subjects with unusual brain morphology, focal lesions, post-surgical cavities; children; hippocampal sclerosis |
| Mesh decimation preserves functionally relevant cortical geometry | 15,000-vertex mesh is geometrically faithful to the original | Below ~10,000 vertices, sulcal detail is progressively lost; high-curvature regions (sulcal walls) are most affected |
| FreeSurfer was run on the pre-surgical T1 MRI | Cortex surface is accurate to the current brain anatomy | Post-operative MRI (resection cavity), post-SEEG-implant MRI (susceptibility artifacts) used as input |
| ASEG subcortical labels are anatomically accurate | Hippocampal, thalamic, and amygdalar labels correctly identify those structures | Hippocampal sclerosis (atrophic hippocampus resists automated segmentation); large cisterns; structural variants |
| T1 MRI has adequate resolution and SNR | FreeSurfer surface extraction is reliable | Anisotropic voxels > 1.5 mm, excessive motion artifact, inadequate GM/WM contrast |

**What to do when assumptions break:**

- **Pial surface errors near epileptic lesion:** Manually edit the FreeSurfer surface using `tkmedit` and `tksurfer` before Brainstorm import. Document all manual edits. For extensive FCD cases, consider increasing vertex count to 30,000-50,000 to preserve local surface detail after decimation.
- **Poor MNI normalization:** Switch from maff8 to the SPM12 `segment` (non-linear) method, which requires SPM12 installation but provides substantially better sulcal alignment. For severely atypical anatomy, region-of-interest non-linear warping may be required.
- **Fiducial placement uncertainty:** Use additional digitized head surface points (Polhemus) to constrain the rigid-body coregistration via iterative closest-point (ICP) refinement, reducing dependence on the three fiducial points alone.
- **Post-surgical anatomy:** Use pre-surgical MRI as the FreeSurfer input; mask resection cavities before running recon-all if using post-surgical MRI is unavoidable.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| FreeSurfer recon-all (Tutorial 2 default) | Gold standard cortical surface reconstruction; widely validated; provides Desikan-Killiany, Destrieux, ASEG atlases; ~163k vertices/hemisphere at native resolution | ~6-hour processing time; requires good-quality T1; fails on severely atypical anatomy; requires manual editing for lesional brains | Default choice for any individual T1 MRI source estimation research |
| CAT12 (Brainstorm plugin) | Faster than FreeSurfer; integrated directly as Brainstorm plugin (no external install); includes VBM analysis; good automated QC | Less validated for cortical surface extraction than FreeSurfer; community-sourced atlas coverage may differ | When FreeSurfer is unavailable or when VBM analysis is a primary goal |
| BrainSuite | Faster processing; includes DWI processing tools alongside structural; useful for combined structural-diffusion workflows | Less widely validated for EEG/MEG source estimation than FreeSurfer; smaller user community | When diffusion MRI processing is simultaneous with structural analysis |
| CIVET | Designed for multi-site longitudinal studies; good surface-based morphometry pipeline | Less commonly used; fewer compatible atlas sets in Brainstorm | Longitudinal studies with CIVET-standardized morphometry pipeline |
| MNI template anatomy (no individual MRI) | No MRI acquisition required; fast; sufficient for group-average analyses | Introduces 1-2 cm systematic source localization error for individual subjects; unacceptable for SEEG-validated epilepsy research | Only acceptable for pilot feasibility work; never for individual patient source localization research |
| Affine normalization (maff8, default) | Embedded in Brainstorm; no SPM12 installation required; fast (<2 min); adequate for coordinate reporting | Does not model local sulcal shape differences; 5-15 mm residual error at sulcal level; inadequate for VBM | Coordinate reporting, atlas labeling for individual subjects, most clinical research source localization |
| Non-linear normalization (SPM12 segment) | Better sulcal-level alignment; required for VBM and group-level morphometric analyses | Requires SPM12 install; slower; produces complex deformation fields | Group-level morphometric analyses, VBM, subjects with unusual morphology |

---

## Epilepsy Research Applications

**Research and education only. Not medical advice. All clinical claims below are from published research; individual outcomes require full clinical evaluation.**

### Seizure Onset Zone Localization

The individual cortical surface imported in this tutorial is the spatial substrate against which all seizure onset zone (SOZ) localization methods report their results. The accuracy of the cortical mesh and the SCS coordinate system directly determines how precisely source-level methods (beamformer, minimum norm, LORETA) can localize interictal spike generators and ictal onset patterns.

Published research on the concordance between non-invasive source imaging and SEEG-confirmed SOZ consistently reports that individual anatomy (vs. template) is a prerequisite for clinically meaningful spatial agreement [CITATION NEEDED: systematic review of EEG/MEG source imaging concordance with SEEG, search terms: MEG source localization SEEG concordance epilepsy].

### SEEG Electrode Localization

For patients who undergo SEEG, the anatomy imported here serves as the reference space for electrode localization. A post-implant CT is co-registered to the FreeSurfer-conformed T1 MRI using rigid-body mutual information registration. The SEEG contact coordinates are then expressed in the MRI space and mapped onto the FreeSurfer parcellation atlases to assign anatomical labels (e.g., "contact B3: right hippocampus, CA1 subfield region"). Errors in the SCS fiducials propagate into these anatomical labels via the coordinate transform chain. The full dependency chain is:

```
Post-implant CT → [co-registration] → Pre-implant T1 (FreeSurfer-conformed)
   → [ASEG/atlas lookup] → Anatomical label
   → [SCS transform + forward model] → Source estimate comparison
```

### Focal Cortical Dysplasia (FCD) Detection

FCD lesions — particularly FCD Type IIb with the transmantle sign — alter the local GM/WM boundary on T1 MRI, causing local FreeSurfer surface reconstruction errors. The FCD zone may appear as a local surface topology artifact in the imported Brainstorm cortex mesh. High-quality individual T1 MRI at 3T with isotropic 1 mm voxels, combined with cortical thickness morphometric analysis (available via the "FreeSurfer + cortical thickness" import option), is the research standard for MRI-based FCD detection. Published research reports FCD detection sensitivity of approximately 60-70% on standard 1.5T MRI, rising toward 80% with 3T and dedicated post-processing, though these figures are from research series and vary substantially by study [CITATION NEEDED: Bernasconi et al., systematic review MRI in FCD; Adler et al., MELD project, 2022].

### Hippocampal Sclerosis and Mesial TLE

FreeSurfer's ASEG subcortical segmentation provides hippocampal volume measurements that serve as quantitative markers of hippocampal sclerosis (HS). Ipsilateral hippocampal volume asymmetry (atrophy) is a key presurgical indicator in mesial temporal lobe epilepsy (MTLE). The ASEG import in Tutorial 2 makes hippocampal labels available as connectivity nodes in subsequent analyses. FreeSurfer 6.0+ includes an improved hippocampal subfield segmentation module (`recon-all -hippocampal-subfields-T1`) that substantially improves accuracy for atrophic hippocampi, though this is not imported automatically by the standard Brainstorm anatomy import procedure and requires manual integration.

Research series report approximately 60-70% seizure freedom (Engel Class I) at one year following anterior temporal lobectomy for unilateral HS [CITATION NEEDED: Wiebe et al., 2001, NEJM randomized trial of temporal lobe surgery]. The quality of individual anatomy import does not directly predict surgical outcome, but it is the substrate upon which all pre-surgical localization research is built. **This is a research context statistic only; individual patient outcomes cannot be predicted from population averages.**

### MNI Normalization for Multi-Center Epilepsy Research

MNI normalization enables reporting SOZ and HFO source locations in standard space for comparison across centers and against published databases (e.g., the MELD FCD lesion atlas). It also enables group-level connectivity analyses — comparing epileptic network topology between drug-resistant and drug-responsive patient cohorts — which are among the most active areas of epilepsy network research [CITATION NEEDED: multi-center SEEG epileptic network studies using MNI coordinates]. All such group-level and normative comparisons are investigational; they are not validated clinical tools for surgical planning or drug resistance prediction.

---

## Connectivity Analysis Integration

Tutorial 2 establishes the anatomical prerequisites for every connectivity analysis in the series:

**Source space nodes:** The 15,000-vertex cortical mesh defines the candidate locations from which source-level connectivity will be estimated. Computing all-to-all vertex-level connectivity on a 15,000-vertex mesh would yield a 15,000×15,000 = 225 million-entry matrix; in practice, vertices are grouped into atlas parcels to produce tractable N×N connectivity matrices (N = 68 for Desikan-Killiany, N = 148 for Destrieux, plus additional subcortical nodes from ASEG).

**Subcortical connectivity nodes:** The ASEG parcellation imported via "FreeSurfer + Volume atlases" adds hippocampus, amygdala, thalamus, and basal ganglia as connectivity nodes — structures of particular importance in epileptic network analyses. Thalamic relay connectivity and hippocampal-neocortical functional coupling are hypothesized to mediate seizure generalization and propagation in several epilepsy syndromes.

**Structural connectivity substrate:** The same atlas parcellations used for functional connectivity node definition (from Tutorial 2) serve as streamline endpoint definitions for white matter tractography-based structural connectivity analyses. This common parcellation basis enables direct structure-function comparison: the degree to which functional connectivity (from EEG/MEG/SEEG ictal/interictal recordings) follows structural connectivity (from diffusion tractography) is an active area of epilepsy network research [CITATION NEEDED: structural-functional connectivity coupling in epileptic propagation networks].

**MNI space for group connectivity:** MNI normalization from Step 4 is the prerequisite for computing group-average connectivity matrices, normative connectome comparisons, and atlas-based parcel assignment in MNI space. Group-level connectivity analyses comparing epilepsy patient subgroups require all subjects' source-level results to be expressed in the same standard space.

**Volume conduction implications:** The head surface mesh imported here defines the BEM geometry used in Tutorial 20's forward model computation. Forward model accuracy (itself determined by head mesh quality and skull conductivity assumptions) determines how well volume conduction contamination is modeled and partially corrected in source-projected connectivity analyses. Inadequate forward modeling inflates apparent connectivity between spatially adjacent source regions.

---

## Learning Path

**To understand this more deeply:**

- Study: Rigid-body coordinate transforms and rotation matrix construction from basis vectors (linear algebra prerequisite)
- Study: MRI contrast mechanisms and T1 relaxation physics to understand why GM/WM contrast drives FreeSurfer surface extraction
- Study: Triangulated mesh topology and the genus/Euler characteristic to understand what "topology-preserving decimation" preserves
- Read: Ashburner J and Friston KJ (2005). Unified segmentation. NeuroImage 26:839-851. [The foundational paper for the maff8 algorithm]
- Read: Dale AM, Fischl B, and Sereno MI (1999). Cortical surface-based analysis. NeuroImage 9:179-194. [FreeSurfer surface extraction foundations]
- Read: Garland M and Heckbert PS (1997). Surface simplification using quadric error metrics. Proceedings of SIGGRAPH 1997. [Mesh decimation algorithm foundation]
- Read: Baillet S, Mosher JC, and Leahy RM (2001). Electromagnetic brain mapping. IEEE Signal Processing Magazine 18(6):14-30. [Overview of the full coordinate transform chain from MRI import through source estimation]
- Read: [CITATION NEEDED: quantitative study on MEG/EEG fiducial placement inter-rater variability — search: fiducial placement accuracy MEG coregistration variability MRI]
- Practice: Run FreeSurfer recon-all on the tutorial dataset, identify the key output files (`lh.pial`, `rh.pial`, `aseg.mgz`, `.annot` annotation files), then import into Brainstorm and verify each surface type appears correctly
- Practice: Re-import the same anatomy with vertex counts of 5,000, 15,000, and 75,000 and visually compare the sulcal detail preservation in Brainstorm's 3D viewer
- Practice: Deliberately misplace one preauricular fiducial by 10 mm and observe the downstream effect on coregistration quality in Tutorial 4

---

## Glossary Contributions

New terms for master glossary:

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Subject Coordinate System (SCS) | algorithm | A right-handed Cartesian coordinate frame defined by three anatomical fiducial points (NAS, LPA, RPA) used to register MEG/EEG sensor positions onto the subject's MRI. The origin is the LPA-RPA midpoint; the x-axis points toward the nasion. Mathematically expressed as r_SCS = R·r_MRI + T. | Fiducial points, MRI voxel space, coregistration, NCS | intermediate |
| Neuroimaging Coordinate System (NCS) | algorithm | A Brainstorm-internal coordinate system defined by the anterior commissure (AC), posterior commissure (PC), and interhemispheric point (IH), used as an intermediate frame for MNI normalization. Related to but not identical with Talairach space. | SCS, MNI normalization, AC, PC | intermediate |
| Fiducial points | anatomy | Anatomical landmarks (nasion = NAS, left preauricular = LPA, right preauricular = RPA) identified on the MRI and physical head to define the Subject Coordinate System. Their accurate placement is the single most important quality determinant for MEG/EEG source localization. | SCS, nasion, preauricular point, coregistration | beginner |
| Nasion (NAS) | anatomy | The midline bony indentation at the junction of the nasal and frontal bones, identifiable on sagittal T1 MRI as the anteriormost concavity of the frontal bone at the root of the nose. One of three standard SCS fiducials; the most reproducible (placement error ~1-2 mm RMS). | Fiducial points, SCS, LPA, RPA | beginner |
| Preauricular point (LPA/RPA) | anatomy | Anatomical landmark just anterior to the tragus of the ear (at the superior tragus-helix junction), one of the three SCS fiducials. Subject to the highest inter-rater variability (~4-7 mm RMS) among standard fiducials because the tragus, helix, and acoustic meatus are not easily distinguished on standard T1 MRI. | Fiducial points, SCS, nasion | beginner |
| MNI ICBM152 | anatomy | The Montreal Neurological Institute International Consortium for Brain Mapping 152-subject nonlinear average T1 MRI atlas; the standard reference space for modern neuroimaging. MNI coordinates: +x right, +y anterior, +z superior, origin near anterior commissure. | MNI normalization, NCS, Talairach, AAL atlas | beginner |
| maff8 | algorithm | Brainstorm's embedded MNI normalization method; a 12-parameter affine registration of the subject T1 to the MNI ICBM152 template using a restricted version of SPM12's unified segmentation framework (Ashburner and Friston, 2005). Affine only — does not model local sulcal shape differences. Requires SPM12 tissue probability maps (auto-downloaded). | MNI normalization, SPM12, affine transformation, unified segmentation | advanced |
| Mesh decimation | algorithm | The process of reducing the vertex count of a triangulated surface mesh (e.g., from FreeSurfer's ~326,000-vertex pial surface to Brainstorm's default 15,000 vertices) while preserving topological structure and minimizing geometric distortion, using quadric error metric or similar algorithms. | Source space, pial surface, vertex count, topology | intermediate |
| Pial surface | anatomy | The outer boundary of the cerebral cortex at the interface between gray matter and cerebrospinal fluid; the primary cortical surface extracted by FreeSurfer and imported by Brainstorm as the source space for EEG/MEG source estimation. | White matter surface, cortex mesh, FreeSurfer, source space | beginner |
| ASEG parcellation | anatomy | FreeSurfer's automatic subcortical segmentation atlas (aseg.mgz); a labeled volumetric image assigning tissue labels to subcortical structures including hippocampus, amygdala, thalamus, putamen, caudate, and brainstem. Imported by Brainstorm when "FreeSurfer + Volume atlases" option is selected. | FreeSurfer, subcortical structures, connectivity nodes, hippocampus | intermediate |
| FreeSurfer recon-all | software | FreeSurfer's complete automated cortical surface reconstruction pipeline; transforms a T1-weighted MRI into cortical surfaces, subcortical segmentation, and parcellation atlases via a ~6-hour multi-stage process including skull stripping, white matter segmentation, surface tessellation, inflation, registration, and parcellation. | Pial surface, ASEG, Desikan-Killiany atlas, mesh decimation | intermediate |
| Desikan-Killiany atlas | anatomy | A surface-based cortical parcellation dividing each hemisphere into 34 regions (68 total) based on gyral anatomy; widely used as a standard parcellation scheme for structural and functional connectivity. Available as a scout set in Brainstorm after FreeSurfer import. | Destrieux atlas, atlas parcellation, connectivity matrix, FreeSurfer | intermediate |
| Destrieux atlas | anatomy | A finer-grained surface-based cortical parcellation dividing each hemisphere into 74 regions (148 total) based on sulcal and gyral anatomy (aparc.a2009s). More spatially precise than Desikan-Killiany but with greater morphological variability across subjects at parcel boundaries. | Desikan-Killiany atlas, FreeSurfer, connectivity matrix | intermediate |
| Affine transformation (12-parameter) | algorithm | A linear spatial transformation comprising 3 translations, 3 rotations, 3 scaling factors, and 3 shear factors (12 degrees of freedom total). Preserves straight lines and planes; does not model the nonlinear local shape differences between individual brains. Used in maff8 MNI normalization. | maff8, MNI normalization, rigid-body transform, non-linear normalization | intermediate |
| Source space | algorithm | The discrete set of candidate current dipole locations at which neural activity and functional connectivity are modeled in Brainstorm source estimation. Defined by the vertices of the downsampled cortical mesh; typically constrained to be perpendicular to the local cortical surface normal. | Cortex mesh, lead field matrix, forward model, source estimation | intermediate |
| CAT12 | software | Computational Anatomy Toolbox for SPM12; an alternative to FreeSurfer for cortical surface reconstruction and morphometric analysis, fully interfaced as a Brainstorm plugin. Provides VBM analysis alongside surface extraction; generally faster than FreeSurfer. | FreeSurfer, SPM12, Brainstorm plugin, mesh decimation | intermediate |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 2 — Import the Subject Anatomy](https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy)_
