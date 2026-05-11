---
agent: eeg-seeg-expert
source_tutorial: importanatomy
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 2 — Import the Subject Anatomy

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Signal Processing Context

Tutorial 2 is not, at first glance, a signal processing tutorial. No waveforms are filtered,
no epochs are cut, no artifacts are removed. Yet every quantitative signal processing step
performed later — filtering, source estimation, HFO localization, interictal spike mapping,
connectivity analysis — inherits its spatial accuracy from the anatomical foundation built here.

The central signal processing challenge addressed by this tutorial is the **multimodal
registration problem**: how do we place the abstract voltage measurements recorded at scalp
electrodes or SEEG depth contacts into a shared anatomical space with the subject's brain?
The answer is a chain of coordinate transforms, each of which introduces a potential
localization error that compounds across subsequent processing stages. The quality of the
anatomy imported here determines the ceiling on the spatial precision of every downstream
result.

For SEEG datasets in particular, this tutorial's steps underpin a second critical task:
**SEEG electrode localization**. After a patient undergoes depth electrode implantation, a
post-implant CT (or MRI) is co-registered to the pre-implant MRI imported here. Every
SEEG contact coordinate, every label of which brain region a contact sits in, and every
calculation of bipolar distance between adjacent contacts derives from the anatomical
framework established in this tutorial.

[EXPERT NOTE: The propagation of fiducial error into source localization error is
well-documented in the MEG/EEG literature. Errors of 5 mm in fiducial placement can produce
source localization errors exceeding 10 mm in certain head geometries. For SEEG data, the
same fiducial errors propagate into the CT-to-MRI co-registration, directly misattributing
contact anatomical labels. This error is often invisible if not explicitly quantified.]

---

## Step-by-Step Expert Notes

### Step 1: Create a New Subject

**What is actually happening (signal perspective):**
Brainstorm creates a subject metadata record that links anatomy data to functional recordings.
From the signal processing perspective this is a namespace creation step: all subsequent
forward models, source estimates, and connectivity results will be stored under this subject
identity. The subject record enforces that the same coordinate system is used consistently
across all data files associated with that individual.

**Common mistakes:**
Beginners sometimes create multiple subject entries for the same patient (e.g., one for
resting-state and one for seizure recordings) without understanding that this breaks the
anatomical linkage. All recordings from the same individual should share a single subject
anatomy so that source estimates are spatially comparable across conditions.

**SEEG-specific notes:**
In SEEG epilepsy workflows, the subject folder typically needs to accommodate multiple
recording sessions: pre-surgical evaluation (interictal and ictal SEEG), post-implant CT for
electrode localization, and sometimes a follow-up scan. Planning the subject folder structure
before import avoids later data management confusion.

**Epilepsy connection:**
Indirect but foundational. The subject container created here will eventually hold the
anatomical data against which seizure onset zone coordinates are reported. Naming conventions
matter for multi-site research consortia where subject identifiers must be anonymized.

**Parameter tradeoffs:**
None at this step. The only configuration choice is the subject name string, which has no
effect on signal processing outcomes.

---

### Step 2: Import the FreeSurfer Anatomy Folder

**What is actually happening (signal perspective):**
FreeSurfer's cortical surface reconstruction pipeline generates a triangulated mesh of the
pial surface (approximately 336,000 vertices per hemisphere at native resolution). Brainstorm
imports this mesh and applies a **mesh decimation algorithm** to reduce it to a user-specified
vertex count (default 15,000 vertices total across both hemispheres). This downsampled mesh
becomes the **source space**: the set of candidate dipole locations used in all subsequent
EEG/MEG forward and inverse modeling.

The head surface mesh imported simultaneously defines the boundary for the **boundary element
model (BEM)**, which approximates the volume conductor geometry needed to compute the lead
field matrix (the forward model). The accuracy of this BEM surface directly affects how
accurately the forward model predicts what a source at any given cortical location looks like
at the sensors.

[EXPERT NOTE: The choice between "FreeSurfer" and "FreeSurfer + Volume atlases" is more
consequential than the tutorial emphasizes. The ASEG subcortical parcellation is critical
for SEEG analysis because many SEEG contacts sit in or near subcortical structures (thalamus,
hippocampus, amygdala, caudate). Without ASEG import, Brainstorm cannot automatically label
these contacts during electrode localization. For any epilepsy SEEG dataset, always import
with Volume atlases enabled.]

**Common mistakes:**
- Importing with an incomplete FreeSurfer run (e.g., the recon-all pipeline failed partway
  through). Brainstorm may import silently but with degraded or missing surfaces. Always
  verify FreeSurfer completion by checking that both `lh.pial` and `rh.pial` exist and are
  non-zero-size files before importing.
- Setting vertex count too low (e.g., 5,000) for source-level connectivity analyses. At
  5,000 vertices, average inter-vertex distance is approximately 7-8 mm, which is coarser
  than the spatial resolution of SEEG recordings and will smooth out focal seizure onset
  patterns.
- Setting vertex count too high (e.g., 75,000) without adequate RAM. The lead field matrix
  scales as (n_sensors x n_vertices); at 75,000 vertices with 150 EEG channels, this is an
  11.25 million element matrix that must be held in memory during source estimation.

**SEEG-specific notes:**
FreeSurfer's cortical reconstruction quality is highly dependent on MRI quality. Artifacts
in the T1 MRI (susceptibility from prior metal implants, motion artifact, ghosting) can
cause local failures in the pial surface reconstruction. For patients who have had prior
brain surgery, the resection cavity can confuse FreeSurfer's tissue classification. These
local surface errors propagate into incorrect cortical contact labels during SEEG electrode
localization.

[EXPERT NOTE: For SEEG datasets, the subcortical structures imported via ASEG — particularly
hippocampus (FreeSurfer label 17/53), amygdala (18/54), and thalamus (10/49) — are the
anatomical targets most commonly involved in mesial temporal lobe epilepsy and thalamic
propagation networks. Verifying that these structures are correctly segmented and present in
the Brainstorm anatomy folder is a critical quality check before any SEEG electrode
localization step.]

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY] The cortical surface quality imported here directly determines
the spatial precision of interictal spike source mapping and high-frequency oscillation (HFO)
source localization. A degraded cortical mesh in the region of the seizure onset zone (e.g.,
due to a cortical dysplasia that distorted the sulcal pattern) can cause systematic
mislocalization of the epileptogenic source.

**Parameter tradeoffs:**
- **Vertex count 5,000:** Fast computation, suitable for quick screening analyses. Spatial
  resolution approximately 7-8 mm average inter-vertex spacing. Not suitable for focal
  cortical dysplasia or HFO source mapping.
- **Vertex count 15,000 (default):** Balanced. Average inter-vertex spacing approximately
  3-4 mm. Suitable for most clinical research source estimation workflows.
- **Vertex count 75,000:** Near-native resolution, minimal decimation artifact. Required for
  high-resolution cortical mapping analyses. Computationally expensive; lead field matrix
  computation time scales roughly linearly with vertex count.

---

### Step 3: Set Fiducial Points in MRI Viewer

**What is actually happening (signal perspective):**
The three fiducial points (NAS, LPA, RPA) define a rigid body coordinate transformation from
MRI voxel space to the **Subject Coordinate System (SCS)**. Mathematically, this is a 3D
affine transform comprising a rotation matrix R (3x3) and translation vector T (3x1). This
same transformation is later applied in reverse to map digitized electrode positions
(measured in physical space with a 3D digitizer or extracted from a post-implant CT) onto
the MRI coordinate frame.

The quality of this transform determines coregistration accuracy. The SCS is defined such
that:
- The origin lies at the midpoint between LPA and RPA
- The x-axis points from the origin toward NAS
- The y-axis is perpendicular to x in the plane containing all three fiducials
- The z-axis completes the right-handed orthogonal frame

Any error in fiducial placement rotates or translates this coordinate frame, causing a
systematic spatial shift in all subsequently coregistered electrode positions.

**Common mistakes:**
- Confusing the tragus (cartilage flap anterior to the ear canal) with the preauricular
  point (the notch just anterior to the tragus). This is the most common source of LPA/RPA
  error and introduces rotational errors about the anterior-posterior axis, which displaces
  superior and inferior sources in opposite directions.
- Placing the nasion at the nasal tip rather than the nasion proper (the bony bridge
  depression at the junction of nasal and frontal bones). The nasal tip is 10-20 mm anterior
  to the true nasion in most subjects, introducing a systematic anterior shift in the
  x-axis.
- Not verifying fiducial placement across all three orthogonal slice views (axial, coronal,
  sagittal). A point that appears correctly placed in the sagittal view may be off-slice in
  the axial view.

[EXPERT NOTE: The preauricular point is notoriously variable across anatomical descriptions
and clinical labs. Some protocols use the tragion (the notch between the tragus and the
ear canal); others use the point just anterior to the tragus. Within a single study, the
most important requirement is internal consistency: every subject must have fiducials placed
using the same anatomical convention. The absolute error matters less than inter-subject
consistency for group-level analyses.]

**SEEG-specific notes:**
For SEEG patients, the SCS fiducials defined here serve a second critical purpose beyond
sensor coregistration. The post-implant CT is registered to the pre-implant MRI using a
rigid body transform that may itself be initialized from the fiducial landmarks, or may use
automated mutual information-based registration. Errors in the fiducials defined here can
cascade into errors in the CT-MRI registration, which then mislocalize every SEEG contact.

[EXPERT NOTE: In SEEG electrode localization workflows (e.g., using Brainstorm's SEEG
localization module, or external tools like FieldTrip, MRIcroGL, or iElectrodes), the
fiducials defined in this step are typically used as the common reference frame. A
quantitative check recommended by experienced SEEG researchers: after CT-MRI coregistration,
visually verify at least three known electrode tip locations against the post-implant MRI
(if available) or against the surgeon's implantation scheme. A systematic offset of more
than 2 mm warrants re-examination of the fiducial placements.]

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY] The SCS accuracy is the single most important quality
determinant for seizure onset zone localization precision. In SEEG-guided epilepsy surgery
research, source estimates are compared against the ictal-onset contacts to validate the
accuracy of non-invasive or source-level localization methods. If the anatomical registration
is degraded, this validation is meaningless — the apparent localization error reflects
registration error rather than source estimation error.

**Parameter tradeoffs:**
The fiducial coordinates themselves are not parameters in the usual sense — they must be
placed accurately at the true anatomical landmarks. The only "tradeoff" is operator time
invested in careful placement versus speed. Given that fiducial accuracy propagates into
every downstream localization result, this step deserves more careful attention than its
brief description in the tutorial suggests.

---

### Step 4: Compute MNI Normalization

**What is actually happening (signal perspective):**
MNI normalization computes an additional coordinate transform mapping the subject's MRI into
the MNI ICBM152 standard space. The maff8 method uses SPM12's tissue probability maps (gray
matter, white matter, CSF) to guide an affine registration (12 degrees of freedom:
translation, rotation, scaling, shear in each dimension) between the subject MRI and the
ICBM152 template.

From a signal processing standpoint, MNI normalization serves two purposes:
1. It allows source localization results to be expressed in MNI coordinates, enabling
   comparison with published literature, activation atlases (AAL, Desikan-Killiany), and
   other subjects.
2. It enables atlas-based parcellation of source activity: each cortical vertex can be
   assigned to a named brain region, allowing computation of region-of-interest time series
   for connectivity analysis.

The affine transform computed here is a linear approximation. Individual brain anatomy
deviates from the ICBM152 template nonlinearly, particularly in sulcal folding patterns.
[EXPERT NOTE: The maff8 affine transform will misalign sulcal details, particularly in
subjects with unusual brain morphology (e.g., polymicrogyria, pachygyria, postoperative
anatomy). For group-level source analyses requiring precise anatomical correspondence, the
non-linear SPM12 "segment" method provides substantially better sulcal alignment at the cost
of longer computation time and a more complex deformation field representation.]

**Common mistakes:**
- Skipping MNI normalization and then attempting to use atlas-based parcellations. Brainstorm
  will use an approximate transform or fail silently, producing incorrect anatomical labels.
- Accepting automatically placed AC/PC/IH points without visual verification. The maff8
  algorithm generally places these correctly, but in subjects with unusual brain morphology
  or low MRI quality, the automatic placement may be inaccurate.
- Running MNI normalization without internet access and not having the SPM12 tissue
  probability maps pre-downloaded. The computation will fail or produce degraded results.

**SEEG-specific notes:**
MNI coordinates are essential for SEEG research involving comparison across patients.
[RESEARCH AND EDUCATION ONLY] When reporting seizure onset zone locations in research papers,
MNI coordinates allow readers to contextualize results relative to known epileptic network
anatomy. The SEEG contact MNI coordinates derived from the normalization computed here are
used in group-level analyses of epileptogenic network localization.

[EXPERT NOTE: For patients with focal cortical dysplasia (FCD), the abnormal cortex may
resist accurate MNI normalization because the dysplastic tissue does not match the tissue
probability maps derived from neurotypical brains. This can cause local registration
failures precisely in the region of greatest clinical interest. Some research groups perform
a secondary, region-of-interest nonlinear warp to improve alignment in the dysplastic zone.
This is an area of active methodological development. [CITATION NEEDED: FCD-specific MRI
normalization accuracy studies]]

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY] MNI normalization is a prerequisite for two important
epilepsy research capabilities enabled in downstream tutorials:
1. Reporting seizure onset zone coordinates in standard space for meta-analysis and
   comparison with published epileptic network atlases.
2. Computing group-level connectivity matrices by parcellating source activity into atlas
   regions — the foundation for network-based biomarkers of drug resistance and surgical
   outcome prediction (both strictly research-context applications at this time).

**Parameter tradeoffs:**
- **maff8 (affine, 12-DOF):** Fast (typically under 2 minutes), no SPM12 installation
  required, embedded in Brainstorm. Adequate for most source-level analyses. Accuracy
  degrades for subjects with substantially atypical brain morphology.
- **segment (SPM12 non-linear):** Slower, requires SPM12 installation, produces deformation
  fields (y_ and iy_ volumes). Substantially better alignment of sulcal anatomy. Required
  for voxel-based group analyses or when precise atlas parcellation in individual folding
  patterns is needed.

---

## Key Signal Processing Concepts Introduced

**Subject Coordinate System (SCS):**
The SCS is a Cartesian coordinate frame anchored to three external anatomical landmarks
(nasion, left preauricular, right preauricular). Its purpose is to provide a stable reference
frame that can be reproduced during both MRI scanning and electrode recording. During MEG/EEG
data acquisition, the same three landmarks are digitized or coils placed at them, providing
the rigid body transform from physical recording space to MRI space. In SEEG workflows, the
SCS provides the reference frame against which the post-implant CT is registered. Any
coordinate expressed in SCS — whether a sensor position, a dipole estimate, or a SEEG contact
location — can be transformed to MRI voxel space or MNI space using the transforms computed
in this tutorial.

**Forward Model Source Space:**
The cortical surface mesh imported in Step 2 defines the set of candidate dipole locations
for EEG/MEG source estimation. Each vertex represents a point at which a current dipole may
be placed, with orientation typically constrained to be perpendicular to the local surface
normal (though unconstrained orientations are also possible). The lead field matrix L has
dimensions (n_sensors x n_vertices) for fixed-orientation models or (n_sensors x 3*n_vertices)
for free-orientation models. The spatial resolution of any source estimate cannot exceed the
inter-vertex spacing of this mesh; mesh decimation artifacts can introduce systematic biases
in source estimates near the boundaries of high-curvature regions.

**BEM Head Model Surfaces:**
The head surface, inner skull, and outer skull meshes imported alongside the cortex define
the nested-sphere or realistic-geometry boundary element model. The BEM solves the quasi-static
electromagnetic forward problem in a piecewise-homogeneous volume conductor, approximating
the conductivity boundaries between brain, skull, and scalp. The accuracy of this model
depends critically on the quality of the surface meshes and the assumed tissue conductivity
values. [EXPERT NOTE: Skull conductivity is the most influential and least well-known
parameter in EEG BEM models; typical values range from 0.006 to 0.032 S/m across published
studies, a five-fold range that substantially affects source depth estimates.]

**MNI ICBM152 Standard Space:**
The MNI ICBM152 template is a stereotaxic average of 152 T1-weighted MRI scans from healthy
adults, used as the standard reference space for neuroimaging. Coordinates expressed in MNI
space are directly comparable across subjects and across studies, enabling meta-analytic
comparisons and the use of published anatomical atlases (AAL, Brainnetome, HCP-MMP). For
source-level EEG/SEEG analyses, MNI coordinates allow each source estimate to be anatomically
labeled using these atlases, converting a spatial coordinate into a brain region name.

**Mesh Decimation:**
The process of reducing the vertex count of a triangulated surface mesh while preserving
topology (genus, connectivity) and minimizing geometric distortion. FreeSurfer's native pial
surface has approximately 163,000 vertices per hemisphere (~326,000 total). Brainstorm
applies quadric error metric decimation (or similar) to reduce this to the user-specified
count. Below approximately 10,000 total vertices, decimation artifacts become visible as
flattening of gyral crowns and loss of sulcal detail, which can introduce systematic errors
in source estimation for superficial cortical sources.

---

## Pitfalls Specific to Epilepsy Datasets

- **Perilesional MRI artifacts:** Patients with focal cortical dysplasia, prior resections,
  or cavernous malformations often have local signal abnormalities in the T1 MRI. FreeSurfer
  may fail to reconstruct the cortical surface correctly near these regions, causing holes,
  folds, or topological errors in the mesh precisely where the epileptogenic zone may be
  located. Manual surface editing in FreeSurfer before import may be necessary.

- **Post-operative anatomy:** For patients being evaluated after a prior failed surgery, the
  resection cavity will appear as a void in the cortical surface. FreeSurfer's recon-all
  pipeline is not designed for post-operative brains; specialized pipelines (e.g., using
  lesion masking) are required. Importing an uncorrected post-operative FreeSurfer surface
  will produce a severely distorted source space in the surgical region.

- **SEEG metal artifacts in MRI:** Some implanted depth electrodes produce susceptibility
  artifacts in post-implant MRI that extend several mm beyond the electrode shaft. If the
  post-implant MRI (rather than pre-implant MRI) is used for anatomy import, these artifacts
  degrade the cortical surface reconstruction. Best practice is to use the pre-implant MRI
  for anatomy import and register the post-implant CT to it for electrode localization.

- **Fiducial inconsistency across sessions:** If the same patient undergoes multiple
  recording sessions (e.g., scalp EEG followed by SEEG), the fiducials may be placed
  slightly differently each time if the MRI is re-opened and fiducials re-marked. This
  introduces an inter-session coregistration error that is invisible unless explicitly checked.
  Use the first fiducial placement as the ground truth and do not re-mark unless there is
  clear anatomical error.

- **Hemisphere asymmetry in vertex distribution:** After decimation, vertices are not
  uniformly distributed across the cortex. High-curvature regions (sulcal walls) may have
  higher local vertex density than gyral crowns. For focal epilepsies in sulcal fundus
  locations (a common site for type II FCD), local vertex density should be checked to
  ensure adequate spatial sampling of the epileptogenic region.

- **MNI normalization failure in atypical brains:** Children, patients with pachygyria or
  polymicrogyria, and patients with large porencephalic cysts may produce poor MNI
  normalization results with the affine maff8 method. Visual inspection of the MNI overlay
  in Brainstorm's MRI Viewer is essential; a poor normalization will be obvious as a
  mismatch between the subject anatomy and the ICBM152 template contours.

- **ASEG label errors in mesial temporal structures:** FreeSurfer's hippocampal and amygdala
  segmentation can be inaccurate in the presence of hippocampal sclerosis (volume loss,
  T2 signal change). If the hippocampus is the seizure onset zone, an inaccurate ASEG label
  will cause incorrect anatomical attribution of SEEG contacts localized to that region.
  [EXPERT NOTE: FreeSurfer version 6+ includes a dedicated subfield segmentation module
  (hippocampal subfields) that provides substantially improved segmentation of hippocampal
  internal structure in patients with mesial temporal lobe epilepsy. This is not imported
  by the standard Brainstorm anatomy import but can be incorporated as a custom parcellation.]

---

## Expert Notes on Brainstorm Implementation

**Coordinate system storage in .mat files:**
Brainstorm stores the SCS and NCS coordinate transforms in the `subjectimage_*.mat` file
associated with each imported MRI. The SCS struct contains fields `R` (3x3 rotation matrix),
`T` (3x1 translation vector), and the original fiducial MRI coordinates. The NCS struct
contains the same for MNI normalization, plus `MNI` transformation fields. Understanding
this storage format is important for scripting workflows that read or modify fiducial
positions programmatically (Tutorial 28).

**Surface file naming conventions:**
Brainstorm stores downsampled cortex surfaces as `tess_cortex_pial_low.mat` and high-
resolution versions as `tess_cortex_pial_high.mat`. The head surface is stored as
`tess_head.mat`. These naming conventions matter when scripting anatomy import or when
using the Brainstorm API to select surfaces for forward modeling. [UNCERTAIN: exact file
naming may vary between Brainstorm versions; verify against current release.]

**ASEG import behavior:**
When "FreeSurfer + Volume atlases" is selected, Brainstorm imports the ASEG parcellation
and creates individual surface meshes for each labeled subcortical structure. This
significantly increases import time and the number of files in the anatomy folder. For large
multi-subject studies, this can create storage and database management challenges. Consider
importing ASEG only for subjects where subcortical contact localization is required.

**MNI normalization and plugin dependency:**
The maff8 method requires downloading SPM12 tissue probability map files (~5 MB) on first
use. In offline or restricted-network environments, these files must be pre-staged.
Brainstorm's plugin manager can download these files when internet is available; they are
then cached for offline use. For institutional computing clusters, pre-staging this download
in the shared Brainstorm user directory avoids redundant downloads.

**Vertex count and memory scaling:**
At the default 15,000-vertex cortex, the forward model lead field matrix for a typical
275-channel MEG system requires approximately 33 MB of storage per condition. At 75,000
vertices, this scales to approximately 165 MB. For large-scale connectivity analyses across
many subjects and conditions, vertex count selection has a direct impact on total storage
and RAM requirements for the analysis pipeline.

---

## Summary of Coordinate Transform Chain

The anatomy import tutorial establishes three sequential coordinate transforms that underpin
all subsequent EEG/SEEG signal processing:

1. **MRI voxel space → Subject Coordinate System (SCS):**
   Defined by fiducial points (NAS, LPA, RPA). Used to register electrode positions.

2. **SCS → Sensor space (MEG/EEG) or SEEG contact space:**
   Established during channel file import (Tutorial 4) or SEEG electrode localization.
   Depends entirely on the accuracy of transform 1.

3. **MRI voxel space → MNI space:**
   Defined by MNI normalization (maff8 or segment). Enables atlas labeling and
   group-level comparison. Depends on MRI quality and normalization method.

Each transform introduces a potential error. These errors are independent and add in
quadrature to determine the total spatial uncertainty in any source localization result.
For epilepsy research, quantifying and minimizing each source of error is essential
before interpreting source-level seizure onset zone or HFO localization findings.

[RESEARCH AND EDUCATION ONLY] Source localization and HFO mapping results interpreted
without explicit characterization of their spatial uncertainty cannot reliably support
clinical decisions about epilepsy surgery planning.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
HFO analysis is investigational and not validated for clinical use.
