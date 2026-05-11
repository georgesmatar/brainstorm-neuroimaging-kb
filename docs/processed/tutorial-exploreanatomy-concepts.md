# Tutorial 3: Display the Anatomy — Structured Concepts

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy
**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet
**Extracted:** 2026-05-04
**Prerequisites:** Tutorial 1 (Create Protocol), Tutorial 2 (Import Anatomy), FreeSurfer segmentation imported

---

## Overview

This tutorial covers the display and exploration of anatomical data in Brainstorm. Topics include MRI visualization in 2D and 3D, surface rendering of cortex and subcortical structures, coordinate system navigation, MRI-surface registration verification, and the internal file structures for MRI and surface data.

---

## Steps — Ten Dimensions Framework

### Step 1: Anatomy Folder and Default Surfaces

| Dimension | Detail |
|---|---|
| **What** | Inspect anatomy folder contents and configure default surface selections for downstream processing. |
| **Why** | The default cortex surface is used in all source modeling and visualization; wrong selection affects localization accuracy. |
| **Data** | Surface files (pial, white, mid, head, skull) and MRI volume from FreeSurfer. |
| **Formats** | `.mat` (tess_*.mat, subjectimage_*.mat) |
| **Math** | N/A — UI configuration step |
| **Failures** | High-resolution cortex as default causes excessive computation; white vs. pial surface changes source depth assumptions. |
| **Verify** | Default surfaces display in green in database explorer; Cortex_15002V selected by default. |
| **Epilepsy** | Indirect — cortex surface choice affects where seizure generators can be localized; high-res needed for SEEG contact projection. |
| **Connectivity** | Indirect — parcellation atlases here define connectivity analysis nodes. |
| **Pipeline** | Foundational; selected default cortex used in head model computation and source estimation. |

**Parameters:**

| Parameter | Default | Notes |
|---|---|---|
| Default cortex surface | Cortex_15002V (15k vertex pial) | Low-res for computational efficiency |

---

### Step 2: MRI Viewer — 2D Slice Navigation

| Dimension | Detail |
|---|---|
| **What** | Open and navigate T1 MRI in 2D slice viewer with axial, coronal, and sagittal orientations. |
| **Why** | Verifying MRI quality and orientation is essential before coregistration and source analysis. |
| **Data** | T1 MRI volume (subjectimage_*.mat), resampled and re-aligned by FreeSurfer. |
| **Formats** | `.mat` (subjectimage_*.mat), originally `.nii` or `.mgz` |
| **Math** | Voxel-to-mm mapping via Voxsize; coordinate transforms via R (3x3 rotation) and T (3x1 translation) matrices. |
| **Failures** | Wrong neurological/radiological orientation causes left-right confusion; poor MRI affects all anatomy-dependent steps. |
| **Verify** | Three orthogonal slices display; cursor position shown in SCS and MNI coordinates. |
| **Epilepsy** | Indirect — MRI quality directly affects detection of structural abnormalities underlying epileptogenic zones. |
| **Connectivity** | Indirect — foundational preprocessing step. |
| **Pipeline** | Prerequisite for registration verification and atlas-based parcellation. |

**Parameters:**

| Parameter | Default | Notes |
|---|---|---|
| MIP Anatomy | Off | Maximum Intensity Projection mode |
| Display orientation | Neurological | Neurological vs. Radiological convention |

---

### Step 3: MRI in 3D — Orthogonal Slice Display

| Dimension | Detail |
|---|---|
| **What** | Display MRI as interactive 3D orthogonal slices that can be repositioned and rotated. |
| **Why** | 3D visualization enables simultaneous inspection of all three planes and spatial relationships. |
| **Data** | T1 MRI volume rendered as three intersecting planes. |
| **Formats** | `.mat` (subjectimage_*.mat) |
| **Math** | Orthogonal plane intersections; slice positions along sagittal (x), coronal (y), axial (z) axes. |
| **Failures** | Misuse of Resect panel can obscure regions of interest. |
| **Verify** | Three colored slice planes visible; positions adjustable via [x], [y], [z] keys or Resect panel. |
| **Epilepsy** | Indirect — foundational visualization step. |
| **Connectivity** | Indirect — foundational preprocessing step. |
| **Pipeline** | Quality control of MRI import and surface registration. |

**Keyboard Shortcuts:**

| Key | Action |
|---|---|
| [x] | Move sagittal slice |
| [y] | Move coronal slice |
| [z] | Move axial slice |
| [shift] + direction | Reverse slice movement |
| [+] / [-] | Zoom |
| 0-9, [=] | Predefined views |

---

### Step 4: Surface Display and Visualization Controls

| Dimension | Detail |
|---|---|
| **What** | Display cortical and subcortical surfaces in 3D with smoothing, sulci display, and resection controls. |
| **Why** | Visual inspection confirms correct FreeSurfer import and identifies registration errors or mesh artifacts. |
| **Data** | Surface mesh files (tess_*.mat) with vertices, faces, curvature, and atlas. |
| **Formats** | `.mat` (tess_*.mat) |
| **Math** | Surface normals from cross-product of face edges; sulcal depth from signed curvature; inflation via Laplacian smoothing. |
| **Failures** | High Smooth value distorts geometry; Edge display on high-res meshes may cause rendering slowdowns. |
| **Verify** | Cortex renders in 3D with sulcal shading; vertex and face counts at tab bottom. |
| **Epilepsy** | Indirect — surface visualization supports identification of cortical malformations relevant to epilepsy surgery. |
| **Connectivity** | Indirect — surface parcellations define connectivity ROIs. |
| **Pipeline** | Required before MRI-surface registration check; surfaces used in head model computation. |

**Parameters:**

| Parameter | Default | Notes |
|---|---|---|
| Smooth (inflation) | 0 | Display-only; does not modify surface file |
| Sulci display | On (recommended) | Darker coloring for sulcal regions |

---

### Step 5: Get Coordinates

| Dimension | Detail |
|---|---|
| **What** | Click any point on cortex surface to retrieve coordinates in SCS, MNI, and voxel systems simultaneously. |
| **Why** | Essential for verifying fiducial placement, coregistration accuracy, and recording electrode contact positions. |
| **Data** | Cortex surface mesh; coordinate transformation matrices (SCS, MNI). |
| **Formats** | `.mat` (tess_*.mat, subjectimage_*.mat) |
| **Math** | SCS: R * MRI_coords + T; MNI: linear R*x+T or non-linear deformation field. |
| **Failures** | Clicking outside valid vertices returns incorrect coordinates; coordinate system confusion misidentifies anatomy. |
| **Verify** | Yellow cross at clicked point; coordinate values display in all systems; [View/MRI] opens MRI at that location. |
| **Epilepsy** | Direct — used to record SEEG contact positions in MNI space for atlas-based labeling and connectivity. |
| **Connectivity** | Enables node coordinate extraction for connectivity matrices in standard space. |
| **Pipeline** | Used in SEEG implantation planning and post-implantation contact localization. |

---

### Step 6: Subcortical Regions — Volume Parcellation

| Dimension | Detail |
|---|---|
| **What** | Display FreeSurfer ASEG volume parcellation overlaid on T1 MRI with labeled subcortical regions. |
| **Why** | Subcortical structures (hippocampus, amygdala, thalamus) are clinically important in epilepsy and source modeling. |
| **Data** | ASEG volume parcellation; T1 MRI background. |
| **Formats** | `.mat` (subjectimage_*.mat with Labels field) |
| **Math** | N/A — label lookup from integer voxel value to structure name. |
| **Failures** | Wrong atlas selection mislabels regions; high transparency makes labels hard to read. |
| **Verify** | MRI viewer shows T1 with colored overlay; structure name in top-right corner as cursor moves. |
| **Epilepsy** | Direct — hippocampal and amygdala parcellations critical for mesial temporal lobe epilepsy analysis. |
| **Connectivity** | Enables inclusion of subcortical nodes in functional and structural connectivity analyses. |
| **Pipeline** | Subcortical parcellations used as seed regions; required for deep source modeling. |

---

### Step 7: Subcortical Regions — Surface Tesselation

| Dimension | Detail |
|---|---|
| **What** | Display FreeSurfer-derived subcortical structures as 3D surface meshes grouped in the Structures atlas. |
| **Why** | Surface representations enable 3D visualization, deep source modeling, and spatial relationship analysis. |
| **Data** | Subcortical surface file: 8 bilateral structures + brainstem = 17 total regions. |
| **Formats** | `.mat` (tess_*.mat) |
| **Math** | Structures derived from ASEG volume labels via tesselation algorithm [UNCERTAIN: exact algorithm not specified]. |
| **Failures** | Structures atlas not selected prevents individual structure isolation. |
| **Verify** | [Struct] button at Surface tab bottom isolates individual structures for viewing. |
| **Epilepsy** | Direct — hippocampus and amygdala surfaces central to mesial temporal lobe epilepsy studies. |
| **Connectivity** | Enables structural connectivity analysis between cortical and subcortical nodes. |
| **Pipeline** | Required for deep cerebral structure source modeling (DeepAtlas, TutVolSource tutorials). |

---

### Step 8: MRI/Surface Registration Check

| Dimension | Detail |
|---|---|
| **What** | Verify alignment between T1 MRI volume and cortical surfaces by computing and displaying an interpolation overlay. |
| **Why** | Misalignment invalidates source localization; this check confirms successful FreeSurfer import. |
| **Data** | Low-resolution cortex surface and T1 MRI volume. |
| **Formats** | `.mat` (tess_*.mat, subjectimage_*.mat) |
| **Math** | Sparse interpolation matrix tess2mri_interp [Nvoxels x Nvertices]; yellow lines show surface re-interpolation in MRI volume. |
| **Failures** | Large misalignment (>1-2 mm) indicates registration failure; result is cached — re-running requires deletion of cache. |
| **Verify** | Yellow lines closely follow cortical gray matter boundaries in all three MRI planes. |
| **Epilepsy** | Indirect — poor registration mislocates sources relative to structural lesions relevant to surgery. |
| **Connectivity** | Indirect — ensures spatial accuracy of connectivity analysis nodes. |
| **Pipeline** | Quality control gate before head model computation and source estimation. |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| MRI Viewer | Brainstorm viewer for T1 MRI in axial, coronal, sagittal orientations | software |
| MIP | Maximum Intensity Projection — shows maximum intensity across slices | visualization |
| SCS | Subject Coordinate System defined by Nasion, LPA, RPA fiducials | anatomy |
| MNI / NCS | Montreal Neurological Institute standard coordinate system | anatomy |
| Pial Surface | Outer boundary of cortical gray matter | anatomy |
| White Matter Surface | Boundary between white and gray matter | anatomy |
| Mid Surface | Midpoint between pial and white matter surfaces | anatomy |
| ASEG | FreeSurfer automatic subcortical segmentation volume | algorithm |
| Desikan-Killiany | 68-region cortical parcellation atlas | anatomy |
| Destrieux | Fine-granularity cortical parcellation including sulcal regions | anatomy |
| tess2mri_interp | Sparse matrix mapping MRI voxels to surface vertices | algorithm |
| SulciMap | Binary mask indicating sulcal vertices on cortex surface | anatomy |
| VertConn | Sparse adjacency matrix for vertex-to-vertex surface connectivity | algorithm |
| subjectimage_*.mat | Brainstorm internal format for MRI volumes with metadata | format |
| tess_*.mat | Brainstorm internal format for surface meshes with atlases | format |
| Scout | Region of interest on brain surface for time-series extraction | software |

---

## Menu Paths

- `Right-click MRI > Display > MRI Viewer`
- `Right-click MRI > Display > 3D orthogonal slices`
- `Right-click MRI > MIP Anatomy`
- `Right-click surface > Display`
- `Right-click surface > Set as default`
- `Right-click surface > Get coordinates`
- `Right-click surface > MRI Registration > Check MRI/surface registration`
- `Right-click surface > File > View file contents`
- `Right-click surface > File > View file history`
- `Right-click surface > File > Export to file`
- `Right-click surface > File > Export to Matlab`
- `Right-click surface > File > Import from Matlab`
- `Right-click MRI > File > View file contents`
- `Right-click volume parcellation > Anatomical atlas`

---

## MRI File Structure (subjectimage_*.mat)

| Field | Description |
|---|---|
| Cube | [Nsagittal x Ncoronal x Naxial] MRI volume |
| Voxsize | Voxel size in mm (sagittal, coronal, axial) |
| SCS.NAS/LPA/RPA | Fiducial coordinates in MRI RAS space |
| SCS.R / SCS.T | [3x3] rotation and [3x1] translation MRI to SCS |
| NCS.AC/PC/IH | Anterior commissure, posterior commissure, inter-hemispheric point |
| NCS.R / NCS.T | Linear MNI normalization matrices |
| NCS.y / NCS.iy | Forward and inverse non-linear MNI deformation fields (SPM12) |
| Labels | [Nlabels x 3] structure names and RGB colors |
| History | Operations list |

---

## Surface File Structure (tess_*.mat)

| Field | Description |
|---|---|
| Vertices | [Nvertices x 3] coordinates in SCS |
| Faces | [Nfaces x 3] triangular face indices |
| Curvature | [Nvertices x 1] curvature values |
| SulciMap | [Nvertices x 1] binary sulci mask |
| VertNormals | [Nvertices x 3] surface normal directions |
| VertConn | [Nvertices x Nvertices] sparse adjacency matrix |
| tess2mri_interp | [Nvoxels x Nvertices] sparse interpolation matrix |
| Atlas | Array of atlas structures (name, scouts) |
| Reg.Sphere.Vertices | FreeSurfer registered sphere vertices |
| History | Operations list |

---

## External Tools

| Tool | Purpose |
|---|---|
| FreeSurfer | Cortical surface reconstruction, parcellation, subcortical segmentation |
| SPM12 | Non-linear MNI normalization (Segment algorithm) |

---

## Concept Connections

| From | Relationship | To |
|---|---|---|
| FreeSurfer segmentation | prerequisite | Brainstorm anatomy import |
| SCS coordinate system | enables | MNI coordinate system |
| Default cortex surface | prerequisite | Head model computation |
| ASEG parcellation | enables | Subcortical surface tesselation |
| MRI/surface registration | enables | Source estimation accuracy |
| Desikan-Killiany atlas | contrasts | Destrieux atlas |
| Pial surface | contrasts | White matter surface |
| Surface parcellation | enables | Connectivity node definition |

---

## Clinical Connections

- Hippocampal and amygdala surface meshes are directly relevant to mesial temporal lobe epilepsy characterization.
- Precise cortical surface visualization supports identification of focal cortical dysplasia.
- MNI coordinates enable group-level comparison of seizure generator localizations.
- SEEG contact localization uses Get Coordinates to map contacts to anatomical atlas labels.

---

## Content Gaps

- [CONTENT GAP: Exact algorithm for subcortical tesselation from ASEG labels not specified]
- [CONTENT GAP: No explicit acceptable MRI/surface misalignment threshold beyond visual inspection]

---

_Research and education only. Not medical advice._
