# Tutorial 2 — Import the Subject Anatomy

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy
**Medical Disclaimer:** This content is for research and education only. No output constitutes medical advice.
**Extraction Quality:** full

## Steps

### Step 1: Create a new subject
- **What:** Add new subject entry to TutorialIntroduction protocol via right-click > New subject.
- **Why:** Subjects are containers for anatomy and functional data; must exist before importing data.
- **Common Mistakes:** Right-click may not work on some Apple trackpads; use external two-button mouse.
- **Verify:** Subject folder appears under protocol in anatomy view.

### Step 2: Import the FreeSurfer anatomy folder
- **What:** Import FreeSurfer segmentation output folder into Brainstorm, specifying cortex vertex count and format.
- **Why:** Brain source estimation requires cortex mesh and head surface that FreeSurfer pre-computes.
- **Input:** FreeSurfer output directory with MRI volume, pial surfaces, white matter surfaces, subcortical labels.
- **Output:** Anatomy folder with MRI, cortex surfaces, head mask, subcortical structures.
- **Key Parameters:** Cortex surface vertices: 15000; File format: "FreeSurfer + Volume atlases".
- **Mathematical Basis:** Surface downsampling uses mesh decimation from ~336,000 to 15,000 vertices preserving topology.
- **Epilepsy:** Cortical surface quality directly affects SEEG/MEG source localization accuracy for seizure onset zone mapping.
- **Limitations:** Incorrect folder selection; incomplete segmentation; insufficient disk space for ASEG import.

### Step 3: Set fiducial points in MRI Viewer
- **What:** Identify and mark NAS, LPA, RPA landmarks in MRI Viewer to define the Subject Coordinate System.
- **Why:** SCS fiducials required to register MEG/EEG sensors onto MRI; errors propagate directly into source localization.
- **Key Parameters:** NAS: 127,213,139; LPA: 52,113,96; RPA: 202,113,91 (tutorial-specific values).
- **Mathematical Basis:** Three fiducials define orthogonal coordinate transformation (R [3x3] rotation + T [3x1] translation).
- **Common Mistakes:** Misidentifying ear fiducials (tragus vs. helix) introduces rotational errors; errors of 5mm degrade source localization by ~1cm.
- **Epilepsy:** SCS accuracy determines how well SEEG/MEG estimates co-register with implanted electrode locations.

### Step 4: Compute MNI normalization
- **What:** Compute affine transformation mapping subject MRI to MNI ICBM152 standard space using maff8 method.
- **Why:** MNI coordinates enable comparison with published literature, atlases, and other subjects.
- **Key Parameters:** Normalization method: maff8 (affine) or segment (SPM12 non-linear).
- **Mathematical Basis:** Affine co-registration minimizes voxel intensity difference using SPM12 unified segmentation (Ashburner & Friston 2005); 12-parameter affine transformation.
- **Common Mistakes:** Offline Brainstorm cannot download SPM12 tissue probability maps; macOS may block mexmaci64 files.
- **Epilepsy:** MNI coordinates allow reporting seizure onset zone locations in standard space for comparison with published epilepsy cohorts.

## Key Concepts

| Term | Definition |
|---|---|
| T1-weighted MRI | Structural MRI providing high tissue contrast for anatomy identification |
| FreeSurfer | Open-source software performing cortical surface reconstruction and parcellation |
| Cortex envelope | Triangulated mesh representing outer boundary of cerebral cortex |
| Fiducial points | Anatomical landmarks (NAS, LPA, RPA) defining the Subject Coordinate System |
| Subject Coordinate System (SCS) | Coordinate system defined by three fiducial points for sensor registration |
| MNI normalization | Spatial transformation mapping subject MRI to MNI ICBM152 standard space |
| maff8 | Brainstorm's embedded MNI normalization based on SPM12 tissue probability maps |
| ASEG parcellation | FreeSurfer's automatic subcortical segmentation volume atlas |

## Parameters

| Parameter | Value | Notes |
|---|---|---|
| Cortex surface vertices | 15000 | Default; range typically 5000-75000 |
| MNI normalization method | maff8 | Affine (linear); segment is SPM12 non-linear |
| NAS coordinates | 127, 213, 139 | Tutorial-specific; must be re-identified per subject |
| LPA coordinates | 52, 113, 96 | Left preauricular point |
| RPA coordinates | 202, 113, 91 | Right preauricular point |

## Menu Paths

- File > New subject
- Right-click subject folder > New subject
- Right-click subject folder > Import anatomy folder
- Right-click MRI > MNI normalization
- Right-click figure > Edit fiducials positions > MRI coordinates
- Right-click MRI > Display

## Clinical Connections

- Fiducial point accuracy directly determines source localization precision for seizure onset zone mapping
- MNI normalization enables reporting epileptic source locations in standard coordinates for surgical planning research
- Cortex surface resolution (vertex count) affects spatial precision of interictal discharge source mapping

## Mathematical Concepts

- Affine transformation: R [3x3] rotation matrix + T [3x1] translation vector for MRI-to-SCS and MRI-to-MNI transforms
- Mesh decimation: reduction of cortex surface from ~336,000 to 15,000 vertices preserving topology
- SPM12 Unified Segmentation (Ashburner & Friston 2005): simultaneous tissue classification and spatial normalization

## Content Gaps

- [CONTENT GAP: No quantitative guidance on acceptable fiducial placement error thresholds for clinical research]
- [CONTENT GAP: Non-linear MNI normalization (segment method) not detailed]
