---
agent: mri-dti-expert
source_tutorial: importanatomy
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 2 — Import the Subject Anatomy

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.

---

## Structural Neuroimaging Context

Tutorial 2 is the anatomical foundation of every subsequent Brainstorm analysis. Before any
sensor-level or source-level computation can proceed, Brainstorm must know the shape and
geometry of the subject's head and brain. This tutorial engages three structurally distinct
operations:

1. Importing a pre-computed FreeSurfer cortical surface reconstruction (the product of a
   multi-hour pipeline run outside Brainstorm).
2. Manually identifying fiducial landmarks on the T1 MRI to establish the Subject Coordinate
   System (SCS), which is the geometric bridge between sensor space and MRI space.
3. Normalizing the subject MRI to MNI standard space so that source results can be compared
   across subjects and against published neuroimaging atlases.

Each of these operations has specific T1 MRI quality requirements, anatomical knowledge
prerequisites, and failure modes that are not discussed in the tutorial itself but are critical
for research-quality work — especially in epilepsy datasets where subtle lesions and
post-surgical anatomy can degrade automated pipelines.

---

## Step-by-Step Expert Notes

---

### Step 1: Create a New Subject

**Neuroimaging perspective:**
This is purely a database management step, but it mirrors the subject-level organizational
structure used by FreeSurfer itself (the `subjects/` directory). In Brainstorm, each subject
entry is a container that will ultimately hold both the structural anatomy (MRI, surfaces,
atlases) and the functional data (EEG/MEG recordings, source estimates). The structural and
functional arms of a subject must be correctly linked for source estimation to work. Creating
the subject with the correct settings (default anatomy vs. individual anatomy) determines
whether Brainstorm will use a template MRI or the subject's own MRI for forward modeling.

**Common mistakes:**
Using the default anatomy (MNI template) when individual MRI data is available. Template-based
forward models introduce systematic source localization errors — on the order of 1-2 cm for
scalp EEG — that are unacceptable for seizure onset zone research. Always import individual
anatomy when it exists.

**CT/MRI-specific considerations:**
Not directly applicable at this step, but the subject name chosen here must be used
consistently when running FreeSurfer outside Brainstorm. FreeSurfer uses the environment
variable `SUBJECTS_DIR` and the subject ID as folder naming conventions. Mismatches between
the FreeSurfer subject ID and Brainstorm subject label are a common source of confusion in
multi-modality epilepsy datasets.

**Epilepsy structural imaging connection:**
In epilepsy research, each patient typically has: a pre-surgical T1 MRI (anatomy), a
post-implantation CT (electrode localization), and optionally a T2/FLAIR MRI (lesion
detection). All of these are eventually imported under the same subject entry. Getting the
subject structure right from the start prevents later coregistration and labeling errors.

---

### Step 2: Import the FreeSurfer Anatomy Folder

**Neuroimaging perspective:**
This is the most technically consequential step in the tutorial. What Brainstorm imports is not
the raw T1 MRI — it is the output of FreeSurfer's `recon-all` pipeline, which is itself a
~6-hour automated processing chain. Understanding what `recon-all` has already done is
essential for interpreting what Brainstorm is receiving.

**FreeSurfer recon-all pipeline — what has already run before this import:**

The key stages relevant to what Brainstorm imports are:

- *Motion correction and averaging:* If multiple T1 runs exist, they are registered and
  averaged to improve SNR.
- *Talairach registration:* An initial affine registration to the Talairach atlas is used
  internally by FreeSurfer for hemisphere labeling and orientation normalization. This is
  NOT the same as MNI normalization.
- *Bias field correction (nu_correct / mri_nu_correct):* Corrects for MRI intensity
  inhomogeneity caused by B1 field variation. This is critical: without it, the gray/white
  matter intensity boundary is inconsistent across the volume, causing surface extraction
  errors. [EXPERT NOTE: On 3T MRI the B1 inhomogeneity is substantially larger than at 1.5T
  and bias field correction quality has a measurable impact on cortical thickness estimates,
  particularly in the temporal lobes.]
- *Skull stripping (watershed algorithm / mri_watershed):* Removes non-brain tissue.
  FreeSurfer's watershed skull stripper is reliable on standard T1 but fails on: heavily
  dura-attached sagittal sinus, lipomas adjacent to brain, post-surgical cavities, and MRI
  at field strengths >3T with strong inhomogeneity. Failure manifests as over-erosion
  (brain tissue removed) or under-erosion (dura/meninges included). Both cause the pial
  surface to deviate from the true cortical boundary.
- *White matter segmentation and surface tessellation:* The white matter volume is
  segmented and a triangulated mesh is placed at the boundary. FreeSurfer then deforms this
  mesh outward to the pial surface (gray/CSF boundary).
- *Surface extraction — white surface:* The boundary between white matter and gray matter
  (WM/GM interface). This surface is used in Brainstorm for the inner cortical boundary.
- *Surface extraction — pial surface:* The boundary between gray matter and CSF. This is
  the outer cortical surface. Brainstorm imports the pial surface as the primary cortex mesh.
- *Parcellation (Desikan-Killiany atlas, Destrieux atlas):* Automated cortical labeling
  based on sulcal/gyral morphology. These atlases become available as scout sets in
  Brainstorm for region-of-interest connectivity analysis.
- *Subcortical segmentation (aseg.mgz):* Assigns volumetric labels to subcortical
  structures (thalamus, putamen, caudate, amygdala, hippocampus, etc.). Brainstorm imports
  this when "FreeSurfer + Volume atlases" format is selected.

**What Brainstorm actually imports from the FreeSurfer folder:**

| FreeSurfer file | Brainstorm object | Notes |
|---|---|---|
| `mri/T1.mgz` | MRI volume | Conformed 256^3 1mm isotropic |
| `surf/lh.pial`, `rh.pial` | Cortex surface (pial) | Downsampled to selected vertex count |
| `surf/lh.white`, `rh.white` | White matter surface | Used for cortical thickness |
| `surf/lh.sphere.reg`, `rh.sphere.reg` | Surface registration for atlas mapping | |
| `mri/aseg.mgz` | Subcortical structures | Only with Volume atlases option |
| Annotation files (`.annot`) | Cortical parcellation scouts | Desikan-Killiany, Destrieux |

**The mesh decimation step — technical detail:**
FreeSurfer produces pial surfaces with approximately 150,000-170,000 vertices per hemisphere
(~300,000-340,000 total). For source estimation in Brainstorm, this is computationally
impractical. Brainstorm applies a mesh decimation algorithm (topology-preserving surface
simplification) to reduce this to the user-specified vertex count. At the default 15,000
vertices, each vertex represents approximately one resolution element of ~8 mm spacing —
roughly comparable to the spatial resolution of EEG source estimation. For MEG, higher vertex
counts (e.g., 30,000-50,000) can be justified given MEG's superior spatial resolution.
[EXPERT NOTE: Mesh decimation algorithms preserve topology (no handles, no holes introduced)
but do not uniformly preserve curvature. Sulcal walls may be slightly smoothed at low vertex
counts, which can affect source estimates in deep sulci — particularly relevant for focal
cortical dysplasia in peri-sylvian or intrasylvian locations.]

**T1 MRI quality requirements for successful FreeSurfer import:**
Before running `recon-all`, the T1 MRI must meet the following criteria for reliable output
that Brainstorm can use:

- Resolution: 1 mm isotropic or better strongly preferred. FreeSurfer conforms all input to
  256x256x256 at 1 mm; anisotropic acquisitions are interpolated which can degrade surface
  accuracy in the slice direction.
- Contrast: T1-weighted with good gray/white matter contrast. MPRAGE or MP2RAGE sequences
  at 1.5T or 3T are standard. Inversion time (TI) should be optimized for the field strength
  to maximize white matter suppression relative to gray matter.
- SNR: Low SNR leads to incorrect surface placement, particularly in deep sulci. Multiple
  T1 runs averaged together (recon-all -i run1.nii -i run2.nii) improve SNR before
  processing.
- Motion: Even 1-2 mm head motion during the T1 acquisition creates ringing artifacts that
  cause FreeSurfer surface topology errors. Motion-corrupted T1 MRI should be excluded or
  corrected before FreeSurfer processing.
- Field strength: 3T is preferred over 1.5T for gray/white contrast. 7T requires specific
  FreeSurfer settings due to B1+ inhomogeneity [UNCERTAIN: optimal FreeSurfer parameters for
  7T T1 vary by scanner manufacturer and sequence; verify with FreeSurfer documentation for
  the version in use].
- Pathology effects: Post-surgical cavities, large lesions, or metallic implant artifacts
  (e.g., from vagal nerve stimulator) can severely disrupt skull stripping and surface
  extraction. Manual editing of brainmask.mgz may be required.

**Common mistakes:**
- Selecting "FreeSurfer" format instead of "FreeSurfer + Volume atlases" loses all
  subcortical parcellation information. For epilepsy connectivity, subcortical structures
  (especially thalamus, hippocampus, amygdala) are important nodes and should always be
  imported.
- Importing an incomplete FreeSurfer run (e.g., `recon-all` crashed partway through).
  Check that `surf/lh.pial` and `surf/rh.pial` both exist and have non-zero sizes before
  attempting import.
- Using the wrong vertex count for the application. 15,000 is appropriate for standard EEG
  (64-256 channels). For high-density EEG (256+ channels) or MEG, consider 30,000-50,000.
  [EXPERT NOTE: There is no universally agreed optimal vertex count; it depends on sensor
  count, sensor type (EEG vs. MEG), and computational resources available.]

**CT/MRI-specific considerations:**
The FreeSurfer output folder contains `mri/T1.mgz`, which is the conformed (isotropic 1mm,
256^3) version of the input T1. This is distinct from the original DICOM or NIfTI input.
Brainstorm imports the conformed T1 as its internal MRI volume. All subsequent fiducial
coordinates and MNI normalizations are in the conformed T1 space, not the original acquisition
space. This is an important point when correlating with CT-based electrode coordinates
in SEEG: the CT must ultimately be coregistered to the FreeSurfer-conformed T1, not to
the original DICOM T1, to be consistent with the Brainstorm coordinate system.

**Epilepsy structural imaging connection:**
Cortical surface quality is the primary determinant of source localization accuracy for
ictal and interictal MEG/EEG in epilepsy. In patients with focal cortical dysplasia (FCD),
the dysplastic cortex may have abnormal thickness, abnormal sulcal morphology, and
atypical blurring of the gray/white matter boundary on MRI. These features can cause
FreeSurfer to produce topologically incorrect or spatially inaccurate surfaces in the
lesion zone — precisely the region most relevant to seizure onset mapping. Manual editing
of the FreeSurfer surfaces (using `tkmedit` and `tksurfer`) may be required in FCD cases.
[EXPERT NOTE: FreeSurfer's automatic surface reconstruction is designed for neurotypical
brains. Its accuracy in perilesional regions in FCD Type II is substantially reduced compared
to normal cortex, and this limitation is rarely mentioned in published epilepsy source imaging
papers.]

---

### Step 3: Set Fiducial Points in MRI Viewer

**Neuroimaging perspective:**
Fiducial placement is the human-judgment step that determines the accuracy of the entire
MEG/EEG-to-MRI registration chain. The three anatomical points — nasion (NAS), left
preauricular (LPA), right preauricular (RPA) — are used to define the Subject Coordinate
System (SCS). This is a right-handed Cartesian coordinate system where:

- The origin is the midpoint between LPA and RPA.
- The x-axis points from the origin toward NAS (anterior direction).
- The y-axis is perpendicular to x in the plane of the three fiducials, pointing left.
- The z-axis is orthogonal to this plane, pointing superior.

[EXPERT NOTE: The exact SCS convention varies between MEG system manufacturers (CTF, Elekta,
4D Neuroimaging). Brainstorm normalizes these to a common internal representation, but the
original digitizer fiducial definitions from each manufacturer differ slightly. This can
introduce small but systematic orientation errors if not carefully accounted for during
channel file import.]

**Anatomical precision of each fiducial:**

*Nasion (NAS):*
The nasion is the midline bony indentation at the junction of the nasal and frontal bones,
identifiable on the MRI as the point where the nasal bridge meets the forehead. It is best
identified on the sagittal view as the anteriormost point of the frontal bone at the
root of the nose. The nasion is the most reproducible of the three standard fiducials
because it is a distinct bony landmark with a characteristic MRI appearance. Placement
error at the nasion primarily affects the anterior-posterior orientation of the SCS.

*Left and Right Preauricular Points (LPA, RPA):*
The preauricular points are conventionally defined as the point just anterior to the
tragus of the ear, at the superior aspect of the tragus-helix junction. However, there
is substantial inter-rater variability in preauricular point placement, which is the
dominant source of SCS error in practice. The tragus, helix, and acoustic meatus are
all in close proximity and are not easily distinguished on standard T1 MRI. The choice of
exact sub-millimeter location at the ear — even among experienced operators — can vary
by 3-8 mm. This translates directly into rotational errors of the SCS.

[EXPERT NOTE: Quantitative studies have found that inter-rater variability in preauricular
point identification on MRI is in the range of 4-7 mm (RMS), compared to ~1-2 mm for
nasion. This asymmetric variability structure means that the dominant source of SCS error
is almost always the ear fiducials, not the nasion. Some MEG centers use anatomically
defined alternatives such as the tragion (cartilaginous notch between tragus and helix) or
the center of the acoustic meatus as more reproducible reference points.]
[CITATION NEEDED: Published quantitative study on inter-rater variability of MEG fiducial
placement on MRI — search terms: fiducial placement accuracy MEG coregistration variability]

**Consequence of fiducial error for source localization:**
A 5 mm error in a single fiducial point corresponds approximately to a 1 cm error in
source localization at the cortical surface after the full forward-inverse modeling chain.
For seizure onset zone localization, where surgical margins are planned in millimeters,
this is a clinically meaningful error — though it should be emphasized that Brainstorm
outputs are for research purposes only, not surgical navigation.

A rotational error from asymmetric ear fiducial placement is particularly damaging: it
introduces a systematic shift that scales with distance from the origin. Sources in the
temporal lobes (the most epileptogenic regions) are maximally distant from the SCS origin
and therefore maximally affected by rotational fiducial errors.

**Common mistakes:**
- Placing the preauricular point on the center of the external auditory meatus (the ear
  canal opening visible as a dark void on T1 MRI) rather than anterior to the tragus.
  The meatus is typically 5-10 mm posterior and inferior to the correct preauricular point.
- Placing the nasion at the tip of the nose rather than at the nasofrontal junction.
- Not re-checking fiducial positions after MNI normalization automatically populates AC/PC/IH
  coordinates — those NCS points do not affect SCS fiducials but the two sets are displayed
  together, which can cause confusion.
- Using fiducial positions from a previous subject without re-identifying landmarks for the
  current subject.

**CT/MRI-specific considerations:**
In post-operative epilepsy patients with temporal craniotomy or subtemporal SEEG trajectories,
the preauricular region may be distorted by surgical scars, craniotomy defects, or skin
staples. These artifacts can make the preauricular point difficult to identify with confidence
on T1 MRI. In such cases, supplementary high-resolution MRI sequences (e.g., T2 or
constructive interference in steady state, CISS) of the ear region may improve fiducial
identification accuracy.

When CT-MRI coregistration is performed for SEEG electrode localization, the rigid-body
transformation is computed between the post-implantation CT and the pre-surgical T1 MRI —
the same T1 that was used for FreeSurfer processing and fiducial definition. The SCS
fiducials therefore propagate into CT space via this coregistration chain. Any error in
SCS fiducial placement on the T1 will map directly into errors in the reported MNI
coordinates of the SEEG electrode contacts.

**Epilepsy structural imaging connection:**
For SEEG patients, the accuracy of the SCS fiducials is the geometric link between the
electrophysiological recording coordinates and the anatomical MRI/FreeSurfer parcellation.
When a SEEG contact is labeled as being "in the hippocampus" or "in the insula" based on
its MRI coordinates, that label depends on the chain: CT electrode localization -> CT-to-T1
coregistration -> T1 fiducials -> SCS -> FreeSurfer parcellation atlas. Errors at any step,
including fiducial placement, propagate to anatomical contact labeling errors.

---

### Step 4: Compute MNI Normalization

**Neuroimaging perspective:**
MNI normalization places the subject's MRI into a standard reference space defined by the
MNI ICBM152 template, which is a non-linear average of 152 normal adult brains. The
transformation allows source localization results expressed in individual subject coordinates
to be reported in the standard MNI coordinate system, enabling comparison with published
neuroimaging literature, activation likelihood estimation meta-analyses, and automated
atlas labeling.

**The maff8 algorithm:**
Brainstorm implements MNI normalization via the `maff8` method, which is a MATLAB
implementation of a subset of SPM12's unified segmentation framework (Ashburner & Friston,
NeuroImage 26:839-851, 2005). The method simultaneously:
1. Estimates a 12-parameter affine transformation (3 translations, 3 rotations, 3 scales,
   3 shears) that maps the subject's T1 MRI to the MNI ICBM152 template.
2. Segments the T1 into tissue probability maps (gray matter, white matter, CSF) using
   SPM12's probabilistic tissue priors.
The two operations are interdependent: better registration improves segmentation, and better
segmentation improves registration, hence the iterative "unified" approach.

**Affine vs. non-linear normalization — when does it matter?**
The maff8 affine (linear) transform accounts for global differences in brain size and
orientation but cannot account for local shape differences between subjects. A 12-parameter
affine transform will place the anterior commissure and gross lobar structures near their
template positions, but sulcal/gyral morphology will differ between the subject and template.
For reporting source coordinates in the published literature, affine MNI normalization is
generally adequate — MNI coordinates in the literature are typically reported to 5-10 mm
precision, well within the error of affine normalization.

Non-linear normalization (SPM12 `segment`, FSL FNIRT, ANTs SyN) warps the brain locally
to match the template sulcal anatomy. This produces better alignment for voxel-based
morphometry (VBM) and group-level statistical analyses, but for the primary purpose of
Brainstorm's MNI normalization (coordinate reporting and atlas labeling), the non-linear
improvement is modest.
[EXPERT NOTE: For population-level analyses of structural connectivity or cortical thickness
in epilepsy cohorts, non-linear normalization is strongly preferred over affine. The choice
of normalization method should be matched to the downstream analysis requirements. Brainstorm's
default maff8 is appropriate for single-subject coordinate reporting but may be insufficient
for group-level VBM-style analyses.]

**The AC, PC, and IH reference points:**
After MNI normalization, Brainstorm auto-populates three NCS (Neuroimaging Coordinate System)
landmarks:
- Anterior Commissure (AC): The midline white matter bundle connecting the anterior temporal
  lobes and olfactory regions, visible on the sagittal T1 as a small round hypointensity at
  the anterior wall of the third ventricle.
- Posterior Commissure (PC): A small white matter bundle at the posterior wall of the third
  ventricle, dorsal to the cerebral aqueduct.
- Interhemispheric point (IH): A point on the superior surface of the corpus callosum in the
  interhemispheric fissure.

These three points define the Talairach-Tournoux coordinate system, a predecessor of MNI
space that is still encountered in older neuroimaging literature. The AC-PC line is used as
the horizontal reference plane in Talairach space. Brainstorm uses AC/PC/IH to define the
NCS, which is distinct from the SCS (fiducial-based) coordinate system.
[EXPERT NOTE: Talairach space and MNI space are similar but not identical. The MNI ICBM152
template is not perfectly aligned with the Talairach atlas. Published transformations between
the two spaces exist (e.g., Brett et al. 2002 — icbm_spm2tal), but these are approximations.
When comparing results across studies, always note which standard space was used.]

**What "MNI coordinates" mean for SEEG contacts:**
After MNI normalization, each SEEG electrode contact localized in T1 space can be
transformed to MNI coordinates. This allows comparison of electrode contact locations and
the associated electrophysiological recordings across patients. However, the MNI coordinates
of a SEEG contact in patient A and patient B refer to the same nominal MNI location — they
do not imply anatomically identical cortex, because the affine normalization leaves
considerable residual anatomical variability. This caveat applies especially to
mesiotemporal structures (hippocampus, entorhinal cortex, amygdala) where both morphological
variability and pathological changes (hippocampal sclerosis) make affine normalization
particularly imprecise.

**Common mistakes:**
- Not verifying that the automatically placed AC, PC, and IH points are anatomically correct
  after MNI normalization runs. The auto-placement can fail on brains with large ventricles,
  significant mass effect, or severe atrophy — all of which occur in epilepsy patients.
- Assuming that MNI coordinates from maff8 affine normalization are interchangeable with
  MNI coordinates from non-linear normalization (FSL, ANTs). Systematic differences of
  5-10 mm can exist between methods, particularly in temporal and frontal poles.
- Running MNI normalization without internet access if SPM12 tissue probability maps have
  not been previously downloaded. This causes a silent failure in some Brainstorm versions.

**CT/MRI-specific considerations:**
Post-operative T1 MRI (after SEEG explantation or resection) will have surgical artifacts
that degrade MNI normalization quality. Pre-surgical T1 MRI should always be used as the
normalization reference. If only a post-operative MRI is available, normalization accuracy
should be treated with caution, particularly near the surgical site.

In patients with hippocampal sclerosis (HS), the ipsilateral hippocampus has volume
reduction and T2 signal change. Standard MNI normalization does not model this pathology
and will map the atrophic hippocampus to the template location of a normal hippocampus —
introducing a systematic spatial error in the mesiotemporal region that can affect
hippocampal connectivity analyses.

**Epilepsy structural imaging connection:**
MNI normalization is the prerequisite for any group-level analysis of epileptic networks.
Studies comparing seizure onset zones, propagation patterns, or structural connectivity
across epilepsy patients all rely on MNI space to define a common reference. The accuracy
of this step directly determines whether cross-patient results reflect true biological
similarity or normalization artifacts. For single-patient clinical research (e.g., pre-
surgical mapping), the individual anatomical space (FreeSurfer surface coordinates) may
be more directly useful than MNI coordinates.

---

## Key Structural Imaging Concepts Introduced

**T1-weighted MRI (T1w):** A standard MRI acquisition based on longitudinal relaxation (T1
contrast). At 1.5T-3T with MPRAGE or SPGR sequences, T1w provides high gray/white matter
contrast. White matter appears bright (short T1, fast recovery), gray matter intermediate,
and CSF dark (long T1, slow recovery). This contrast is the basis for FreeSurfer's surface
extraction. Field inhomogeneity and B1+ variation reduce contrast consistency across the
brain volume, particularly at 3T; bias field correction is therefore essential.

**FreeSurfer recon-all:** The complete cortical surface reconstruction pipeline. Stages include
motion correction, Talairach transform, intensity normalization, skull stripping, white matter
segmentation, cutting/filling for topological correction, surface tessellation, surface
refinement, inflation, registration to the fsaverage spherical template, cortical parcellation
(Desikan-Killiany and Destrieux atlases), and subcortical segmentation. Total runtime: 4-8 hours
per subject on typical research computing hardware. [VERSION - VERIFY CURRENT RELEASE: FreeSurfer
version behavior differs significantly between v5.3, v6.0, v7.x; always document version used.]

**Pial surface:** The outer boundary of the cortex, separating gray matter from CSF. This is
the primary cortex mesh imported by Brainstorm and used as the source space for MEG/EEG source
estimation. Pial surface accuracy is most sensitive to skull stripping errors and local MRI
artifact.

**White matter surface:** The boundary between white matter and gray matter (WM/GM interface).
Used in FreeSurfer to compute cortical thickness (distance from white to pial surface) and as
the starting point for surface deformation to the pial boundary.

**Mesh decimation:** The process of reducing a triangulated mesh from a high vertex count
(~336,000 for FreeSurfer pial) to a lower count (e.g., 15,000) while preserving the overall
shape and topology. Topology-preserving decimation ensures the mesh remains a closed orientable
surface with no handles or holes introduced.

**Subject Coordinate System (SCS):** A right-handed Cartesian system defined by the three
fiducial points (NAS, LPA, RPA). Origin between LPA and RPA; x-axis toward NAS. This is the
coordinate system in which MEG/EEG sensor positions are expressed and in which source estimates
are initially computed before transformation to other spaces.

**Neuroimaging Coordinate System (NCS):** A Brainstorm-internal coordinate system defined by
the anterior commissure (AC), posterior commissure (PC), and interhemispheric point (IH).
Closely related to Talairach space and used as an intermediate frame for MNI normalization.

**MNI ICBM152 template:** A probabilistic atlas constructed by non-linearly averaging 152 normal
adult T1 MRI brains to a common space. The standard reference space for most modern functional
and structural neuroimaging studies. The MNI coordinate origin is placed near the anterior
commissure. MNI coordinates are conventionally reported as (x, y, z) in millimeters, with x
increasing rightward, y increasing anteriorly, z increasing superiorly.

**maff8:** Brainstorm's embedded MNI normalization method. An affine (linear, 12-parameter)
coregistration of the subject T1 to the MNI ICBM152 template using SPM12's unified
segmentation approach. Requires SPM12 tissue probability maps (downloaded automatically).
Affine normalization — does not model local sulcal shape differences.

**ASEG parcellation (aseg.mgz):** FreeSurfer's automatic subcortical segmentation atlas,
stored as a labeled volumetric image. Labels include: thalamus, putamen, caudate, pallidum,
brainstem, hippocampus, amygdala, accumbens, and cortical white matter. Essential for
including subcortical nodes in connectivity analyses.

**Desikan-Killiany atlas:** A surface-based cortical parcellation dividing each hemisphere into
34 regions based on gyral anatomy. Widely used as the standard parcellation scheme for
structural and functional connectivity. Available as scout set in Brainstorm after FreeSurfer
import.

**Destrieux atlas (aparc.a2009s):** A finer-grained surface parcellation (74 regions per
hemisphere) based on sulcal/gyral anatomy. More spatially precise than Desikan-Killiany but
with greater morphological variability across subjects at the parcel boundaries.

---

## MRI Pitfalls for Epilepsy Datasets

**Skull stripping failure near temporal poles:**
FreeSurfer's watershed skull stripper tends to over-erode brain tissue in the anterior
temporal region, particularly in patients with narrow temporal poles relative to the template.
This is the most common failure mode of recon-all in epilepsy patients. The result is a pial
surface that does not reach the anterior temporal cortex, creating a spatial gap precisely in
the most epileptogenic region for temporal lobe epilepsy. Manual editing of the skull strip
(brainmask.mgz) and re-running from the surface extraction stage is required.

**Focal cortical dysplasia (FCD) and surface reconstruction accuracy:**
FCD lesions — particularly FCD Type IIb with the "transmantle sign" — alter the local
gray/white matter contrast on T1 MRI. The blurred WM/GM boundary causes FreeSurfer to
misplace the white matter surface inward or the pial surface outward at the lesion site.
The resulting cortical surface in the FCD zone may not accurately represent the true cortical
boundary, introducing errors in both source localization and cortical parcellation. FCD
lesions may appear as a local "bump" or surface topology error in the imported Brainstorm
cortex mesh.

**Hippocampal sclerosis and mesiotemporal accuracy:**
Hippocampal sclerosis causes ipsilateral hippocampal atrophy and T2 hyperintensity. FreeSurfer's
subcortical segmentation (aseg) accuracy is reduced for atrophic hippocampi because the
Bayesian atlas used for segmentation assumes near-normal hippocampal morphology.
[EXPERT NOTE: FreeSurfer 6.0+ includes an improved multi-atlas hippocampal segmentation
module (`recon-all -hippocampal-subfields-T1`) that substantially improves accuracy in
hippocampal sclerosis cases. This module must be run separately from standard recon-all
and produces an additional segmentation volume not automatically imported by Brainstorm's
standard anatomy import. Manual integration is required.]
[VERSION - VERIFY CURRENT RELEASE: hippocampal subfield module availability and syntax differs
between FreeSurfer v6.0 and v7.x]

**MRI-negative epilepsy:**
In MRI-negative focal epilepsy, the pathological cortex appears normal on standard T1 MRI.
FreeSurfer recon-all will complete without obvious errors, but the cortical surface in the
epileptogenic zone is indistinguishable from normal. In this context, FreeSurfer asymmetry
analysis (bilateral comparison of cortical thickness, gyrification index, sulcal depth) can
reveal subtle unilateral abnormalities invisible to visual inspection. However, this analysis
must be interpreted with extreme caution — normal population variability in cortical thickness
is substantial, and false positives are common in small-sample single-subject analyses.

**Post-surgical anatomy and FreeSurfer failure:**
In patients with prior resective surgery (temporal lobectomy, lesionectomy, hemispherotomy),
FreeSurfer recon-all will fail or produce grossly incorrect surfaces in the resected region.
The post-surgical MRI should not be used as the primary FreeSurfer input; the pre-surgical MRI
must be used. If only post-surgical MRI is available, manual masking of the resection cavity
before running FreeSurfer is required.

**Motion artifact in T1 MRI:**
In patients with epilepsy, particularly children or patients with frequent subclinical seizures,
T1 MRI motion artifact is common. Motion appears as ringing (Gibbs artifact) in the phase
encode direction and blurring of the gray/white boundary. Even mild motion can cause FreeSurfer
to generate topological surface errors that manifest as holes or handles in the imported
Brainstorm cortex mesh. These are visible as locally erratic surface triangulation in the
3D viewer. Reacquiring the T1 with motion correction sequences or averaging multiple T1 runs
is the appropriate mitigation.

**Metallic implant artifacts:**
Vagal nerve stimulator (VNS) wires and clips from prior surgery create susceptibility artifacts
on MRI that can corrupt local T1 signal. If a SEEG patient has a prior VNS implant, the MRI
may have substantial signal loss in the neck and lower brainstem region. Deep brain stimulator
(DBS) leads, if present, preclude standard MRI in many centers. These artifacts do not
typically affect cortical surface reconstruction but can compromise skull stripping in the
posterior fossa.

**Fiducial coordinate system consistency across sessions:**
In longitudinal epilepsy studies with multiple MRI sessions, fiducial placement must be
internally consistent to allow valid comparison of source estimates across sessions. Even
experienced operators will place preauricular fiducials 3-5 mm differently on the same
patient on different occasions. This session-to-session fiducial variability is a major
confound in studies tracking connectivity changes over time or across pre/post-surgical
sessions. Standardized fiducial placement protocols, operator training, and double-reading
of fiducial positions are recommended.

---

## Summary of Expert Recommendations for Epilepsy Research Use

1. Always use "FreeSurfer + Volume atlases" import format to include subcortical structures
   as connectivity nodes (thalamus, hippocampus, amygdala are particularly important in
   epilepsy networks).
2. Verify skull stripping quality in the temporal poles before accepting FreeSurfer output for
   any temporal lobe epilepsy patient.
3. Document the FreeSurfer version used; surface reconstruction and parcellation results are
   not guaranteed to be identical across major versions.
4. For preauricular fiducial placement, establish and document a clear anatomical protocol
   (e.g., "cartilaginous notch between tragus and helix") and apply it consistently across all
   subjects in a study.
5. After MNI normalization, manually verify that AC and PC auto-placement is anatomically
   correct — do not assume it is correct for atypical brains.
6. Use individual MRI (not MNI template anatomy) for all epilepsy source localization research.
7. Be aware that affine MNI normalization may be inadequate for group-level comparisons of
   mesiotemporal connectivity in hippocampal sclerosis cohorts — consider non-linear
   normalization for such analyses.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation, lesion identification, and surgical planning require qualified
neuroradiologists and neurosurgeons. No output from this document should be used to guide
clinical decisions.

---

MRI-DTI ENRICHMENT: docs/processed/tutorial-importanatomy-mri-enriched.md
