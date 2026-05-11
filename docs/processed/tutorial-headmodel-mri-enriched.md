---
agent: mri-dti-expert
source_tutorial: headmodel
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 20 — Head Modeling

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.

---

## Structural Neuroimaging Context

Tutorial 20 sits at the intersection of structural MRI processing and electromagnetic forward
modeling. Before any source estimation can proceed, Brainstorm must solve the "forward problem":
given a hypothetical current dipole at a known location inside the brain, what signal would
appear at each sensor? The answer depends entirely on the geometry and electrical conductivity
of the intervening tissues — scalp, skull, cerebrospinal fluid (CSF), and brain parenchyma.
That geometry comes from structural MRI.

This tutorial therefore engages the following structural imaging concepts directly:

- Cortical surface reconstruction (from FreeSurfer recon-all) as the source space
- Inner skull surface extraction as the boundary for BEM models
- Tissue segmentation (brain, skull, scalp) for multi-shell BEM
- CT integration for SEEG electrode localization (relevant to SEEGMethod field)
- MRI-sensor coregistration to align anatomy with sensor positions

Understanding what goes into those surfaces — and what can go wrong during their
construction — is essential for evaluating the quality of any forward model that uses them.

---

## Step-by-Step Expert Notes

### Step 1: Understand Why Source Estimation is Needed

**Neuroimaging perspective:**
The ambiguity of sensor-level MEG/EEG data is a direct consequence of volume conduction. A
single dipole in the brain generates a spatially broad potential or field pattern across many
sensors because the current spreads diffusely through tissues with heterogeneous conductivities.
This diffusion is not random noise — it follows Maxwell's equations applied to a conductive
volume with specific geometry. The head model encodes exactly this physics.

Sub-centimeter localization accuracy is achievable when:
(a) the MRI-derived anatomy is accurate and properly segmented,
(b) the MRI and sensor coordinate frames are well co-registered,
(c) the tissue conductivity model is appropriate for the modality (EEG vs. MEG), and
(d) the source estimation algorithm is matched to the data and research question.

Any degradation in (a) or (b) directly reduces localization accuracy — no amount of
sophisticated inverse algorithm compensates for a poorly constructed forward model.

**Common mistakes:**
Assuming source estimation accuracy is determined entirely by the inverse algorithm. In
practice, forward model errors (bad segmentation, poor co-registration, wrong conductivity
values) dominate localization error in many real datasets.

**Epilepsy structural imaging connection:**
For epilepsy MEG/EEG source localization research, the spatial precision of the forward model
determines whether a reconstructed source falls within or outside a hypothesized epileptogenic
zone. Errors of even 5–10 mm can change the anatomical label assigned to a source cluster,
with significant consequences for research interpretation.

---

### Step 2: Understand MEG/EEG Signal Origins and Source Models

**Neuroimaging perspective:**
The cortical surface used as the source space in Brainstorm (default ~15,000 vertices) is not
a generic template. It is derived from the individual subject's T1-weighted MRI via FreeSurfer
recon-all. Understanding this pipeline is critical for evaluating the quality of the source
space.

FreeSurfer recon-all cortical surface pipeline (abbreviated):
1. Motion correction and averaging of multiple T1 volumes (if available)
2. Talairach registration (affine normalization to MNI space for atlas lookup)
3. Intensity normalization and bias field correction (N3 algorithm or similar)
4. Skull stripping using a watershed algorithm
5. White matter (WM) segmentation and filling
6. Tessellation of the WM surface (white surface: boundary between WM and GM)
7. Pial surface refinement (boundary between GM and CSF)
8. Cortical thickness computation (distance between white and pial surface)
9. Inflation and spherical registration for parcellation

The cortex surface Brainstorm imports represents the mid-thickness or the white matter surface
depending on the export settings. The ~15,000 vertex downsampled version retains the gross
folding geometry (gyri and sulci) while reducing computational burden for the gain matrix.

**The anatomical validity of the source space depends entirely on FreeSurfer's success.**
Common FreeSurfer failure points that degrade the source space:
- Skull stripping errors near temporal lobe (dura and temporal muscle are dense on T1; watershed
  algorithm may include them or over-erode cortex) — check visually in freeview
- Surface topology errors (holes, handles) in complex sulci — require manual correction with
  recon-all -autorecon2 or mris_topo_fixer [VERSION-SPECIFIC: FreeSurfer 6+]
- Bias field artifacts from certain MRI protocols causing non-uniform segmentation
- Low-resolution T1 (<1mm isotropic) producing coarse surface tessellations

**Orientation constraint — anatomical basis:**
The constrained orientation model (one dipole per vertex, perpendicular to the local cortical
surface) is justified by cortical neurophysiology. Pyramidal neurons, whose apical dendrites
generate the primary current underlying MEG/EEG signals, are oriented radially to the cortical
surface in most of the neocortex. This geometric prior reduces the number of unknowns from
3 × 15,000 to 15,000 and improves the conditioning of the inverse problem.

However, this constraint has important exceptions:
- Cortex in the fundus of deep sulci may have tangentially oriented neurons relative to the
  scalp, which the constraint handles correctly (the normal to the sulcal wall is tangential
  to the scalp).
- Pathological cortex (focal cortical dysplasia, perilesional tissue) may have disrupted
  cytoarchitecture with atypical neuronal orientations — the constraint is less valid here.
- Subcortical structures (thalamus, hippocampus) cannot be represented on the cortical surface;
  a volume source space or mixed model is required.

**Epilepsy structural imaging connection:**
When studying mesial temporal lobe epilepsy with hippocampal involvement, a cortical surface
source model (even if hippocampus is added as a separate surface) cannot adequately represent
deep archicortical generators. A volume source space or mixed surface+volume model is more
appropriate for such cases.

---

### Step 3: Understand the Forward Model (Leadfield Matrix)

**Neuroimaging perspective:**
The forward model encodes the physics of volume conduction through head tissues. The choice of
method (single sphere, overlapping spheres, BEM, FEM) determines which tissue properties are
modeled and with what accuracy.

**Tissue conductivity values used in standard models:**
- Brain (gray + white matter): ~0.33 S/m
- CSF: ~1.79 S/m (high conductivity; acts as a low-resistance layer that blurs potentials)
- Skull: ~0.01–0.018 S/m (extremely low conductivity; primary barrier for EEG, nearly
  irrelevant for MEG)
- Scalp: ~0.33 S/m

The skull-to-brain conductivity ratio (~1:33) is the dominant factor in EEG forward modeling.
Even small errors in skull thickness or conductivity assignment produce large errors in the
predicted scalp potential distribution. This is why:
- MEG is relatively insensitive to skull conductivity (magnetic fields pass through skull
  with negligible attenuation) — simpler sphere models are acceptable.
- EEG requires explicit skull modeling — BEM or FEM with a skull compartment is necessary
  for accurate forward modeling.

**CSF layer significance:**
The CSF layer between the pial surface and the inner skull is a thin but high-conductivity
sheath. In BEM models it is represented as a separate compartment (four-shell: brain, CSF,
skull, scalp) in the most detailed implementations. The standard three-shell BEM (inner skull =
outer brain boundary) approximates the CSF-brain interface as a single surface, which is
adequate for most research applications but underestimates the smearing effect of CSF.

**Common mistakes:**
Applying default conductivity values from literature to pediatric subjects (skull conductivity
changes with age and myelination), subjects with skull defects (post-craniotomy), or subjects
with hydrocephalus (enlarged CSF spaces). These cases require adjusted or subject-specific
conductivity models.

**CT/MRI-specific considerations:**
Individual skull thickness from CT improves BEM skull compartment accuracy significantly.
A post-implantation CT (used for SEEG contact localization) can simultaneously provide skull
geometry for a patient-specific BEM, provided metal artifact from the electrodes does not
corrupt the bone segmentation. This dual use of the CT is possible but requires careful
quality checking of the skull surface near electrode entry points.

**Epilepsy structural imaging connection:**
Patients with extensive resection or skull defects from prior surgery require modified forward
models. Standard three-shell BEM assumes intact skull geometry; a defect creates a
low-resistance channel that distorts EEG scalp potentials and invalidates standard conductivity
assumptions. [EXPERT NOTE: The literature on adapting BEM/FEM for skull defects is limited;
consult [CITATION NEEDED: BEM with skull defects in post-surgical EEG] before applying source
estimation to such cases in research.]

---

### Step 4: Compute Head Model for Run#01

**Neuroimaging perspective:**
This is where the MRI-derived anatomy and the sensor positions are combined into the forward
model. The quality of this step depends on every upstream structural MRI processing step.

**MRI co-registration — the critical prerequisite:**
Before head model computation, the MRI (and derived cortex/skull surfaces) must be co-registered
to the MEG/EEG sensor coordinate frame. This co-registration is a rigid-body transformation
(6 degrees of freedom: 3 translations + 3 rotations) because the skull is rigid and preserves
the spatial relationship between brain anatomy and sensor positions during a single session.

Brainstorm performs this co-registration using anatomical landmarks (nasion, left/right
pre-auricular points) or HPI (head position indicator) coils in MEG. The accuracy of this
step is limited by:
- Digitization precision (typically ±3–5 mm for manual landmark digitization)
- Landmark placement consistency between sessions
- Head movement during MEG acquisition (separate issue, handled per-run)

[EXPERT NOTE: Iterative closest point (ICP) algorithms using the full digitized head shape
against the MRI scalp surface can improve co-registration accuracy compared to landmark-only
methods. This is implemented in Brainstorm and in external tools such as MNE-Python.]

**Method selection — structural imaging basis:**

Overlapping spheres (MEG default):
Each sensor's local sphere center is estimated by fitting to the inner skull surface beneath
that sensor. If no explicit inner skull surface is available in the Brainstorm database,
the software estimates a pseudo-inner skull by inflating the cortex surface outward by a
fixed offset (~9 mm [APPROX — verify in Brainstorm source code; this value is implementation-
specific]). This approximation works reasonably well for MEG because the sphere center location
matters more than the exact skull geometry for the magnetic field calculation. However, for
EEG, this approximation is insufficient.

OpenMEEG BEM (EEG/sEEG/ECoG):
Requires three explicit surfaces: inner skull, outer skull, and scalp (three-shell model).
These surfaces must be:
(a) Geometrically nested (no self-intersections, no inter-surface intersections)
(b) Sufficiently detailed (typically 1000–5000 vertices per surface [APPROX — no universal
    standard; more vertices improve accuracy at the cost of longer computation])
(c) Accurately representing the subject's anatomy

In Brainstorm, these BEM surfaces are typically generated from the subject's T1 MRI. The
inner skull surface can come from:
- FreeSurfer's brain.mgz segmentation (watershed skull stripping boundary)
- ANTs or FSL BET skull stripping results
- A dilated/eroded version of the cortex surface (less accurate)

The outer skull and scalp surfaces require explicit skull segmentation, which is difficult
from T1 alone because compact bone gives low signal on T1 (appears dark, similar to air).
Adding a T2 or FLAIR sequence, or using CT for skull segmentation, substantially improves
outer skull surface accuracy.

**Common mistakes:**
Using overlapping spheres for EEG because it is the default and computationally faster.
This is the most common head modeling error in student projects. The overlapping-spheres
model does not include a skull compartment; it ignores skull conductivity entirely, making
it inappropriate for EEG or intracranial recordings.

**CT/MRI-specific considerations for SEEG:**
For SEEG electrode contacts inside the brain, the forward model problem is fundamentally
different from scalp EEG. SEEG contacts measure local field potentials directly from brain
tissue; volume conduction distance is much shorter and tissue boundaries (skull, scalp) are
less relevant. OpenMEEG BEM is still the implemented method in Brainstorm for sEEG, using
the brain surface as the inner boundary.

When computing the SEEG forward model, the critical requirement is accurate electrode contact
positions (GridLoc) inside the brain. These positions come from CT-MRI coregistration:
1. Post-implantation CT is acquired (bone: hyperdense, electrode contacts: very bright due
   to tungsten/iridium material)
2. CT is co-registered rigidly to the pre-surgical T1 MRI
3. Contact positions are localized on CT (manually, semi-automatically, or with tools such
   as SEEG-Assistant, ALICE, or iELVis [VERSION - VERIFY CURRENT RELEASE])
4. Contact positions are transformed into MRI coordinates via the CT-to-MRI transform
5. These coordinates become the SEEG channel positions loaded into Brainstorm

Errors at any stage of the CT-MRI coregistration pipeline directly corrupt the GridLoc
entries for SEEG channels and therefore corrupt the SEEG forward model.

CT resolution recommendation: ideally 1 mm isotropic or better for contact localization
precision. Thicker slices (e.g., 3 mm) may miss inter-contact spacing in electrode shafts
with 3.5 mm contact separation.

**DUNEuro FEM:**
This method requires a volumetric mesh of the entire head segmented into tissue compartments.
The mesh generation pipeline typically involves:
- T1 MRI segmentation (brain, CSF, skull, scalp) — often using FSL FAST, FreeSurfer, or
  SPM12 tissue segmentation
- Mesh generation from segmented labels (tools: SimNIBS, MeshFix, tetrahedral meshing)
- Assignment of conductivity values to each tissue class
- FEM solution of the Poisson equation for each dipole location

DUNEuro FEM allows anisotropic conductivity modeling (WM anisotropy from DTI) and is the most
physically accurate forward modeling approach available in Brainstorm. However:
- Computation time is substantially longer than BEM
- Mesh quality strongly affects accuracy (poorly conditioned meshes produce errors)
- DTI-based WM conductivity requires additional diffusion MRI acquisition and processing
  (DTI preprocessing, tensor estimation, conductivity mapping via volume normalization [CITATION
  NEEDED: DTI-informed FEM conductivity for source localization])

**Epilepsy structural imaging connection:**
For MRI-negative epilepsy patients, the structural MRI may appear normal to the radiologist
yet subtle FCD (focal cortical dysplasia) may be present. In such cases, the FreeSurfer
cortical surface may still be accurate (no macroscopic lesion distorts the surface geometry),
and the head model construction is standard. The challenge shifts entirely to the inverse
problem — but a valid forward model is still a prerequisite.

---

### Step 5: Verify Head Model — Check Spheres

**Neuroimaging perspective:**
This visual QC step exposes the inner skull surface geometry used by the overlapping-spheres
model. Each sphere is centered at a location that best fits the inner skull curvature below
the corresponding sensor.

What to look for:
- Sphere centers should form a smooth distribution inside the head, near the inner skull
  surface
- Sphere radii should be consistent across neighboring sensors
- Outlier spheres (very large, very small, or displaced outside the head) indicate a problem
  with the inner skull surface or with sensor position registration

A common cause of outlier spheres is temporal muscle inclusion in the "brain" mask during
FreeSurfer skull stripping. Temporal muscle is dense on T1 (high signal) and may not be
excluded by the watershed algorithm, creating an artificially enlarged brain mask. The
resulting inner skull surface bulges laterally, causing incorrect sphere fitting for temporal
MEG sensors.

**Common mistakes:**
Accepting visually reasonable-looking spheres without checking temporal and frontal regions,
where skull stripping errors are most common.

**Epilepsy structural imaging connection:**
Temporal lobe epilepsy studies are particularly vulnerable to temporal skull-stripping errors
because the seizure generators (hippocampus, amygdala, lateral temporal cortex) are directly
beneath the region where sphere fitting errors are most frequent.

---

### Step 6: Compute Head Model for Run#02

**Neuroimaging perspective:**
This step illustrates a fundamental feature of MEG that distinguishes it from EEG: in MEG,
the sensors are fixed in the scanner helmet while the subject's head moves. The brain-to-sensor
spatial relationship therefore changes between runs and must be re-estimated for each
acquisition.

The head position at each time point is tracked in MEG by HPI (head position indicator) coils
whose positions in both the head frame and the sensor frame are measured continuously or at
the start of each run. This produces the device-to-head transformation matrix stored in the
channel file.

The gain matrix G depends on both the source positions (in MRI/brain coordinates) and the
sensor positions (in device coordinates). When the head-to-device transform changes between
runs, all sensor positions effectively shift relative to the brain anatomy, requiring a new
G to be computed.

**MRI-specific implication:**
The MRI-derived anatomy (cortex surfaces, skull surfaces) is the same for all runs of the
same subject. Only the transformation between brain coordinates and device coordinates
changes. Brainstorm handles this by reusing the same anatomy but recomputing the gain matrix
with the run-specific channel file, which contains the run-specific head position transform.

**Common mistakes:**
Forgetting that "same subject, same session" does not mean "same head model" in MEG. Head
movement of even 5–10 mm between runs (common in clinical populations, including patients
with epilepsy who may be uncomfortable or medicated) shifts source projections by a comparable
amount, adding systematic bias to source estimates computed from a mismatched head model.

**Epilepsy structural imaging connection:**
Long MEG recordings for spike detection in epilepsy often span multiple runs. Movement
between runs is particularly likely in pediatric epilepsy patients. Per-run head models
are essential for valid multi-run spike localization analyses.

---

### Step 7: Manage Head Models in Database Explorer

**Neuroimaging perspective:**
The database management aspect of this step has a structural imaging consequence. When
batch-computing head models across multiple subjects in a group study, ensuring that each
subject's head model was computed from that subject's individual anatomy (not from a template)
is critical for between-subject source localization comparisons.

Using a template anatomy (e.g., ICBM152 MNI template) instead of individual anatomy produces
systematic localization biases that can vary by 10–20 mm depending on how well the template
approximates the individual's head geometry. This bias is not random — it is consistently
in the same direction for individuals with larger or smaller heads than the template,
potentially introducing confounds in group-level analyses.

**Epilepsy structural imaging connection:**
When a patient's individual MRI is unavailable (e.g., MRI-contraindicated due to deep brain
stimulator) or of poor quality, a template-based head model may be used as a fallback.
This should be clearly disclosed in any research report and the increased localization
uncertainty acknowledged [EXPERT NOTE: literature suggests localization errors of 10–20 mm
for template-based EEG source localization in adults [CITATION NEEDED: systematic comparison
of individual vs. template BEM accuracy]].

---

### Step 8: Inspect Head Model File on Hard Drive

**Neuroimaging perspective:**
The internal structure of the headmodel .mat file exposes the direct outputs of the structural
MRI processing pipeline that feeds into the forward model.

GridLoc [Nvertices x 3]:
These (x, y, z) coordinates are the cortical surface vertices in the co-registered MRI
coordinate frame. Their accuracy is bounded by:
- FreeSurfer surface reconstruction accuracy (typically sub-millimeter for gray-white surface
  in high-quality T1 images)
- MRI voxel resolution (1 mm isotropic T1 is the standard minimum)
- The accuracy of the MRI-to-sensor co-registration transform

GridOrient [Nvertices x 3]:
These surface normals are computed from the local cortical surface geometry. They encode
the neurophysiologically meaningful orientation of pyramidal neurons. For a vertex in the
wall of a sulcus, the normal is approximately tangential to the scalp — such sources are
well-detected by MEG (tangential dipoles generate stronger extracranial magnetic fields)
but weakly detected by EEG. For a vertex on a gyral crown, the normal points radially
outward — such sources project strongly to scalp EEG but weakly to MEG.

This complementarity of MEG and EEG for detecting differently oriented sources is the
primary scientific argument for combined MEG+EEG acquisition in epilepsy source localization
research.

SEEGMethod = openmeeg:
The presence of this field and its value signals that the forward model was computed
incorporating SEEG contact positions. As discussed in Step 4, these positions originate from
CT-MRI coregistration. The integrity of the CT-MRI coregistration transform is therefore
embedded (implicitly) in the GridLoc coordinates for SEEG channels.

**Common mistakes:**
Treating GridLoc coordinates as if they are in a standard MNI space. They are in subject-
specific MRI space (or scanner space, depending on how the anatomy was imported). Reporting
source coordinates from GridLoc directly as MNI coordinates without applying the individual-
to-MNI normalization transform is a frequent error in neuroimaging manuscripts.

**CT/MRI-specific considerations:**
For sEEG recordings, each row of GridLoc corresponding to an sEEG channel is the position
of one electrode contact as determined by CT-MRI coregistration. If multiple contacts are
localized per shaft and the contact spacing does not match the manufacturer specifications
for the implanted electrode model, this is a flag for coregistration error or contact
mislabeling.

**Epilepsy structural imaging connection:**
Programmatic access to the gain matrix (via in_bst_headmodel) enables custom forward
modeling approaches for research applications such as:
- Computing the overlap between leadfield patterns of neighboring contacts (to assess
  spatial independence of sEEG channels)
- Identifying which cortical parcels a given sEEG contact is most sensitive to (spatial
  filter analysis)
- Combining sEEG and scalp EEG leadfields for multimodal source localization

---

## Key Structural Imaging Concepts Introduced

**Cortical surface source space** — The set of vertices on the FreeSurfer-reconstructed
cortical surface (white or mid-thickness) used as candidate dipole locations. Accuracy
depends on T1 MRI quality and FreeSurfer processing success. Downsampled to ~15,000 vertices
for computational tractability in Brainstorm.

**Inner skull surface** — The inner boundary of the skull bone, separating bone from
dura/CSF/brain. Required explicitly for BEM models. In T1 MRI it appears as a dark boundary
that may be difficult to segment without additional sequences (T2, CT). FreeSurfer
watershed-based skull stripping generates an approximation of this surface.

**Outer skull surface** — The outer boundary of the skull bone, separating bone from scalp
soft tissue. Essential for the skull compartment in three-shell BEM. Particularly difficult
to segment from T1 alone; CT or dual-echo MRI sequences improve accuracy.

**Three-shell BEM** — A boundary element model representing the head as three nested
conducting shells: inner skull (brain boundary), outer skull, and scalp. The skull shell
encodes the critical low-conductivity barrier between brain and scalp. Required for EEG;
optional for MEG.

**One-shell BEM** — A BEM using only the inner skull surface, suitable for MEG because
the skull's low conductivity is electromagnetically transparent to magnetic fields.

**Overlapping spheres model** — A MEG-specific forward model that approximates the inner
skull geometry locally beneath each sensor with a fitted sphere. Fast and accurate enough
for MEG but invalid for EEG because it entirely omits tissue conductivity layering.

**Volume conduction** — The passive spread of ionic currents from neural generators through
brain tissue, CSF, skull, and scalp to reach recording electrodes. The physics of volume
conduction is encoded in the gain matrix G. All MEG/EEG signal recorded at the scalp or
inside the brain is a mixture of multiple volume-conducted source signals.

**CT-MRI coregistration for SEEG** — Rigid-body (6 DOF) registration of post-implantation
CT to pre-surgical T1 MRI. CT provides precise electrode contact localization (contacts
are very bright on CT due to tungsten or iridium); MRI provides anatomical parcellation.
The combined result maps contacts to cortical and subcortical anatomy. Contact position
accuracy propagates directly into the SEEG forward model quality.

**GridOrient (surface normals)** — The unit vectors perpendicular to the cortical surface at
each vertex, representing the preferred dipole orientation for the constrained source model.
Derived from the FreeSurfer surface geometry. Neurophysiologically, they approximate the
orientation of apical dendrites of pyramidal neurons.

**Gain matrix column ordering** — Each source vertex contributes three consecutive columns
to the gain matrix G (x, y, z dipole components): [v1_x, v1_y, v1_z, v2_x, v2_y, v2_z, ...].
Understanding this ordering is necessary for programmatic manipulation of the leadfield.

**DTI-informed FEM conductivity** — An advanced extension of the FEM forward model in which
white matter conductivity is modeled as anisotropic, with the principal conductivity axis
aligned to the local diffusion tensor (estimated from DWI data). Requires diffusion MRI
preprocessing and tensor-to-conductivity conversion. Implemented via DUNEuro in Brainstorm.
[EXPERT NOTE: whether DTI-informed anisotropy meaningfully improves source localization
accuracy compared to isotropic FEM depends on the brain region and signal-to-noise ratio;
results are mixed in the literature [CITATION NEEDED: systematic comparison of isotropic
vs. DTI-anisotropic FEM for EEG source localization].]

---

## MRI Pitfalls for Epilepsy Datasets

**Skull stripping errors near temporal lobe:**
FreeSurfer's watershed skull stripping commonly fails near the temporal muscle, which can be
included in the brain mask. This enlarges the inner skull surface in the temporal region and
distorts overlapping-sphere fitting for temporal MEG sensors — the region most important for
temporal lobe epilepsy localization. Always visually inspect skull stripping results in
freeview before proceeding to head model computation.

**Thin or irregular skull in epilepsy patients:**
Patients who have undergone prior craniotomy (resective surgery, grid/strip implantation)
have skull defects that violate the nested-shell geometry assumption of BEM. A standard
three-shell BEM applied to such anatomy will produce incorrect scalp potential predictions.
A FEM approach with explicit segmentation of the defect region is more appropriate.

**MRI-negative epilepsy and subtle FCD:**
Focal cortical dysplasia type I or IIa may be invisible on standard T1 MRI but present as
subtle cortical thickening, blurring of the gray-white boundary, or T2/FLAIR signal increase.
FreeSurfer may generate a plausible-looking surface that does not accurately represent the
true cortical geometry in the dysplastic region. The source space in the vicinity of the FCD
may therefore be geometrically inaccurate. This is a fundamental limitation of MRI-based
source space construction for MRI-negative epilepsy.

**CT metal artifact near SEEG contacts:**
Beam hardening artifact from metal electrode shafts can corrupt CT Hounsfield values in a
region surrounding each contact. If the artifact obscures a contact or creates a bright
artifact blob, automated contact localization algorithms may mislocalize contacts. Manual
verification of each contact position against the CT image is recommended regardless of
the localization method used.

**Template anatomy in pediatric epilepsy:**
Pediatric brains have different gyral morphology and skull thickness relative to adult
templates. Using an adult MNI template for head modeling in a pediatric epilepsy cohort
introduces larger localization errors than in adults. Age-appropriate templates should be
used when individual MRI is unavailable [CITATION NEEDED: pediatric EEG source localization
accuracy with age-appropriate vs. adult templates].

**Low-resolution or motion-degraded MRI:**
Epilepsy patients, especially children, may not tolerate long MRI sequences, resulting in
motion-degraded T1 images. FreeSurfer may still produce a surface reconstruction from a
blurry T1, but surface accuracy will be degraded. This is not always visually obvious in
the Brainstorm 3D display but will increase forward model error systematically.

**Missing or inaccurate digitization:**
If anatomical landmark digitization (nasion, pre-auricular points) during MEG acquisition
was inaccurate, the MRI-sensor co-registration will be biased. This is one of the most
common and underappreciated sources of MEG localization error in clinical research settings.
A co-registration error of 10 mm at the landmark level can produce source localization
errors of similar magnitude.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
