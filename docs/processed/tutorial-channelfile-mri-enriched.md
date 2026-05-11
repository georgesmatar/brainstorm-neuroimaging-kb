---
agent: mri-dti-expert
source_tutorial: channelfile
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 4 — Channel File / MEG-MRI Coregistration

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.

---

## Structural Neuroimaging Context

Tutorial 4 sits at the intersection of MEG signal acquisition and structural MRI anatomy. Its
central task — MEG-MRI coregistration — is a foundational step in any MEG source analysis
pipeline and is directly dependent on the quality of the structural MRI and the accuracy of
fiducial marking. From a structural neuroimaging standpoint, this tutorial engages with three
tightly coupled topics:

1. The physical space of the MRI volume and how anatomical landmarks (fiducials) are identified
   within it.
2. The physical space of the MEG sensor array and how electromagnetic digitization captures head
   geometry in that space.
3. The mathematical transform that maps sensor-space coordinates to MRI-space coordinates,
   enabling brain anatomy to be attached to electrophysiological source estimates.

Every downstream step — BEM head model computation, source estimation, atlas-based parcellation,
and ultimately connectivity analysis — inherits coregistration accuracy or error. Understanding
the structural imaging assumptions embedded in this tutorial is therefore essential for
interpreting all subsequent results.

---

## Step-by-Step Expert Notes

### Step 1: Presentation of the Experiment

**Neuroimaging perspective:**
The tutorial dataset uses a CTF 275-channel MEG system recording at 600 Hz (downsampled from
2400 Hz). From an MRI standpoint this step is a preparation step, but it establishes a key
structural fact: the subject has a pre-surgical (or pre-experimental) T1-weighted MRI that will
serve as the anatomical reference throughout the analysis. Without a high-quality T1w MRI, no
MEG-MRI coregistration is possible, and source analysis must fall back to template anatomy —
a significant loss of individual precision.

**Common mistakes:**
Beginners often treat the MRI as a visualization backdrop. In reality the MRI defines the
coordinate system into which all source analysis results are projected. An MRI with poor contrast
at the scalp surface (e.g., due to surface coil dropout, or acquired with the neck coil only)
will degrade head surface extraction and therefore ICP fitting accuracy.

**CT/MRI-specific considerations:**
The T1w MRI for MEG use requires adequate coverage of the entire scalp — including the vertex
and inferior temporal regions — because the head surface mesh used in ICP fitting and BEM
modeling must fully encompass the sensor array. Acquisitions that cut off the top of the skull
or the inferior cerebellum produce incomplete meshes that cause fitting failures.

[EXPERT NOTE: For MEG studies, a standard 1 mm isotropic T1w MPRAGE or SPGR with full head
coverage is the minimum requirement. Partial-volume acquisitions optimized for cortical
segmentation alone (e.g., with a 240 mm inferior-superior FOV cropped at the chin) are
frequently insufficient for scalp surface extraction.]

---

### Step 2: Link Raw Files to Database

**Neuroimaging perspective:**
When Brainstorm links a CTF .ds file, it reads the file header, which contains the digitized
head shape (.pos data embedded in the CTF dataset). This digitization was performed before the
MEG recording session using an electromagnetic 3D digitizer (Polhemus FastTrak or Patriot).
The digitization captures:
- The three fiducial points (Nasion, LPA, RPA) as physical locations in the lab coordinate frame.
- ~100-300 head surface points sampled across the scalp, forehead, and face.
- The positions of the head localization coils (HLC coils) placed on the scalp.

At link time, Brainstorm applies the initial coregistration transform (fiducial-based rigid body)
and offers the option to immediately run ICP refinement. Selecting YES for "Refine registration"
is strongly recommended for any dataset where high source localization accuracy is required.

**Common mistakes:**
Declining the ICP refinement at import time and forgetting to run it later is one of the most
common and consequential mistakes in MEG preprocessing. Many users proceed to head model
computation with only the fiducial-based registration, accepting ~1 cm of systematic spatial
error in their source results without realizing it.

**CT/MRI-specific considerations:**
The MRI fiducial marks set in Tutorial 2 must correspond precisely to the same anatomical
landmarks digitized physically in the MEG suite. Brainstorm uses the Nasion (the bridge of the
nose at the fronto-nasal suture), Left Pre-Auricular (LPA, the cartilaginous notch anterior to
the tragus of the left ear), and Right Pre-Auricular (RPA) as the three registration anchors.

[EXPERT NOTE: There is well-documented inter-rater variability in pre-auricular point
identification on MRI — the LPA and RPA are soft tissue landmarks with no bony correlate
visible on standard T1w imaging. Anatomical MRI viewers show the auditory canal and surrounding
cartilage but the precise pre-auricular indentation must be inferred. Studies have reported
inter-rater variability of 3-8 mm for LPA/RPA on MRI. This variability is a fundamental
limitation of fiducial-only registration that ICP fitting partially compensates for.]

[UNCERTAIN: Published benchmarks for inter-rater fiducial marking variability on T1w MRI
vary widely across studies; the 3-8 mm range is an approximation from the broader MEG
coregistration literature.]

**Epilepsy structural imaging connection:**
In epilepsy MEG studies, the pre-surgical MRI is typically a dedicated high-resolution 3T or
7T acquisition with specific sequences (T1w, T2w, FLAIR, sometimes post-gadolinium T1w). The
same MRI used for clinical lesion detection should be imported into Brainstorm and have
fiducials marked consistently, as it will be used for both coregistration and source
localization. Using a different (lower-resolution or differently oriented) MRI for
coregistration than for lesion interpretation introduces a spatial mismatch that can mislead
surgical planning.

---

### Step 3: Automatic Registration — Fiducials

**Neuroimaging perspective:**
The fiducial-based registration solves a 6-degree-of-freedom rigid body alignment problem:
3 translations and 3 rotations that map the 3 digitized fiducial points (in MEG device
coordinates, typically centered in the device room) to their 3 counterparts in MRI voxel space.
The resulting 4x4 homogeneous transformation matrix is stored in the channel file as the
TransfMeg field.

This transform establishes the Subject Coordinate System (SCS) in Brainstorm, which is defined
as:
- Origin: midpoint of LPA and RPA
- X axis: pointing from origin toward Nasion
- Y axis: pointing from RPA toward LPA
- Z axis: perpendicular to the XY plane, pointing superiorly

This coordinate system is not standard across all MEG software. FSL and FreeSurfer use
RAS (Right-Anterior-Superior) voxel coordinates; MNI space uses a similar RAS convention.
Brainstorm's SCS is a subject-specific coordinate frame designed for anatomical intuition
during sensor visualization, not for inter-subject normalization.

**Common mistakes:**
Confusing SCS with MNI coordinates is extremely common. Sensor positions displayed in
Brainstorm's 3D viewer are in SCS, not MNI space. Source localization results can be exported
to MNI space for group analysis, but the channel file itself operates in SCS throughout the
pipeline.

**CT/MRI-specific considerations:**
The accuracy of this step is limited by:
1. Precision of Polhemus digitization in the MEG suite (~1-2 mm device accuracy, but
   operator technique adds variability).
2. Accuracy of fiducial identification on the MRI (see Step 2 notes on LPA/RPA variability).
3. Whether the subject moved their head between digitization and recording (HLC coils track
   head position during recording, but post-hoc correction is not always applied).

[EXPERT NOTE: The Nasion is generally the most reliably identified fiducial on both MRI and
physical examination. The pre-auricular points are the dominant source of fiducial registration
error. Some MEG centers supplement NAS/LPA/RPA with additional landmarks (e.g., the inion)
or use a dense surface scan (structured light or photogrammetry) to reduce dependence on
fiducial accuracy. Brainstorm does not natively support structured light surface input, but
the resulting point clouds can be imported as additional head points.]

**Tractography notes:**
Not directly relevant at this step, but the coordinate transform established here will later
be used to project DTI-derived white matter tracts (in native MRI space) into SCS for
visualization alongside MEG source results.

**Epilepsy structural imaging connection:**
For ictal MEG source localization in epilepsy, coregistration errors of even 5 mm can place
a source in the wrong gyrus, potentially misdirecting surgical resection planning. This makes
the fiducial-based registration step not merely a technical preprocessing step but a
patient-safety-relevant procedure in clinical research contexts.

---

### Step 4: Automatic Registration — Head Shape Refinement (ICP)

**Neuroimaging perspective:**
The Iterative Closest Point (ICP) algorithm is the standard method for point-cloud-to-surface
registration. In this context, the "point cloud" is the set of ~150 digitized scalp surface
points from the Polhemus device, and the "surface" is the outer head mesh extracted from the
subject's MRI (the scalp surface, typically derived from the T1w volume via thresholding or
FreeSurfer's watershed skull stripping).

ICP alternates between two operations:
1. For each digitized point, find the nearest point on the MRI head surface (correspondence step).
2. Solve the rigid body transform that minimizes the sum of squared distances for the current
   correspondences (estimation step).

The algorithm converges when the mean point-to-surface distance falls below a threshold or
after a maximum number of iterations.

The key insight is that ICP uses ~150 independent spatial constraints versus the 3 used by
fiducial alignment. This redundancy makes the ICP result much more stable and accurate,
typically reducing RMS registration error from ~8-12 mm (fiducial-only) to ~2-4 mm
(after ICP).

[UNCERTAIN: The 8-12 mm vs. 2-4 mm error reduction figures are commonly cited in the MEG
coregistration literature but depend heavily on digitization density, head point placement,
and MRI head surface quality. Dataset-specific validation is required.]

**Common mistakes:**
The most important practical failure mode is digitizing head points on compressible soft tissue
regions:
- The nose (highly compressible in supine MRI, often indented by glasses or tape during MEG
  recordings in seated position)
- The ear lobule and pinna cartilage
- Regions with hair that has been flattened or styled differently between MRI and MEG sessions

These points will be geometrically inconsistent with the MRI surface because the tissue
configuration differs between modalities. ICP will attempt to minimize their contribution
but may be pulled toward a locally suboptimal solution if too many such points are present.

The "Percentage of head points to ignore" parameter addresses this by allowing iterative
outlier rejection: points whose distance to the surface after fitting exceeds a threshold are
removed and the ICP is re-run. For datasets with noisy digitization, values of 10-20% are
commonly used.

**CT/MRI-specific considerations:**
Defaced MRI datasets — in which the facial surface has been algorithmically removed for
de-identification — present a specific failure mode. The ICP algorithm will find no MRI
surface in the facial region, causing digitized face/nose points to produce spurious large
distances and biasing the registration. For defaced MRI:
1. Set "Percentage of head points to ignore" to a value sufficient to exclude all facial points
   (typically 20-40% depending on digitization pattern).
2. Alternatively, manually delete the facial head points from the channel file before running ICP.

[EXPERT NOTE: The de-identification requirement for shared datasets is increasingly common
(BIDS-compliant repositories, OpenNeuro). Researchers working with shared MEG data that
includes defaced MRI must always check whether facial head points exist in the digitization
and handle them appropriately. Failure to do so can produce visually plausible but
geometrically incorrect coregistrations.]

The MRI head surface quality also depends critically on FreeSurfer's skull stripping. A
common FreeSurfer failure mode — particularly in subjects with large temporal lobes, low
signal-to-noise ratio in the inferior temporal cortex, or post-surgical anatomy — is
excessive "skull stripping" that removes temporal lobe cortex from the brain mask, creating
holes or deformations in the head surface. This degrades the ICP target surface and can
produce systematic registration errors in the temporal region. Visual inspection of the
FreeSurfer head surface before ICP is recommended.

**Epilepsy structural imaging connection:**
In epilepsy patients who have undergone prior neurosurgery (resection, lesionectomy,
callosotomy), the head surface may be deformed at the surgical site. ICP will attempt to
fit digitized points over the surgical region to a head surface that may no longer match
the post-surgical scalp anatomy. Post-surgical MEG studies should use a post-surgical MRI
(not the pre-surgical MRI) for coregistration.

---

### Step 5: Display Sensors

**Neuroimaging perspective:**
The 3D sensor visualization serves as the primary quality control gate for coregistration.
The visual check exploits the physical constraint that the MEG sensor array (helmet) must
always lie outside the subject's head — the sensors are housed in a rigid dewar, and the
scalp must be interior to the sensor array for physically plausible MEG recordings.

Brainstorm displays three surfaces simultaneously:
1. The MRI-derived head surface (grey) — the outer scalp surface extracted from T1w MRI.
2. The MEG helmet surface (yellow) — the inner surface of the CTF dewar housing the sensors.
3. The individual MEG sensor positions and coil orientations (white dots and lines).

For a correct coregistration, the grey head surface must be entirely interior to the yellow
helmet, with an air gap between them (the space between subject scalp and sensor housing in
the real acquisition). Any penetration of the head surface through the helmet surface is
a coregistration failure that will also cause errors in the BEM forward model computation
(the BEM requires the head surface to be inside the sensor array).

**Common mistakes:**
Accepting a coregistration where the temporal or occipital scalp touches or penetrates the
helmet surface. These regions are the most prone to coregistration error because:
1. LPA/RPA fiducials are in the temporal region and carry the largest fiducial marking error.
2. The inferior temporal scalp has the largest curvature, making it most sensitive to small
   rotational errors.

**CT/MRI-specific considerations:**
The color-coded head points display (Ctrl+H in Brainstorm, or right-click figure > Channels >
Color head points by distance) provides quantitative verification: each digitized point is
colored by its distance from the MRI head surface after ICP fitting. A well-registered dataset
shows a uniform, low-distance distribution (predominantly blue/green in Brainstorm's default
color scale). Red or yellow outlier points indicate regions where the digitized surface and
MRI surface do not agree, warranting investigation.

[EXPERT NOTE: A typical acceptable RMS distance after ICP is approximately 2-5 mm for a
standard clinical MEG dataset. Values consistently above 8-10 mm suggest a registration
problem that will degrade source localization accuracy. These thresholds are empirical
guidelines from the field, not universally validated standards. Dataset-specific assessment
is always required.]

---

### Step 6: Manual Registration

**Neuroimaging perspective:**
Manual registration is a fall-back for cases where automatic alignment fails. In Brainstorm,
the manual interface allows the user to apply incremental rotations and translations to the
MEG sensor array position relative to the head surface.

From an MRI perspective, the critical constraint is that manual registration should only be
used to correct alignment, never to force a specific anatomical placement. It is tempting
to "eyeball" the sensors to what looks like a correct position over the cortex — but manual
registration that is not grounded in accurate fiducial identification can introduce systematic
errors that are visually invisible but mathematically significant for source analysis.

**Common mistakes:**
Using manual registration to "fix" coregistrations in cases where the underlying problem is
incorrect MRI fiducial placement. In these cases, the correct solution is to return to
Tutorial 2, re-mark the fiducials on the MRI more precisely, and redo the automatic
registration.

**CT/MRI-specific considerations:**
Manual registration is most justifiably applied when there is a known digitization failure
— for example, if the Polhemus device malfunctioned and only a few unreliable head points
were recorded, or if the digitization file was corrupted. In these cases, aligning the sensor
array to the head surface using visible anatomical constraints (vertex, temporal regions,
forehead) provides a reasonable first approximation pending better digitization data.

---

### Step 7: Multiple Runs and Head Positions

**Neuroimaging perspective:**
The CTF MEG system includes three Head Localization Coils (HLC coils) placed on the scalp
surface (typically nasion, left mastoid, right mastoid region, though exact placement varies
by site). These coils generate a small continuous sinusoidal magnetic field at a known
frequency, allowing the MEG system to track their position continuously throughout the
recording. The HLC coil positions are recorded in the .ds file header and can be read per
run to quantify head movement.

When a subject moves their head between runs (e.g., leaves the scanner for a break), the
sensor positions relative to the brain change. This is fundamentally a structural
imaging problem: the brain is a fixed structure in the skull, and the skull moves relative
to the fixed MEG sensor array when the subject repositions.

Three handling strategies are described in the tutorial:
- Method 1 (separate analysis per run): Most conservative; avoids any assumption about
  movement correction. Appropriate when displacement is large (>1 cm) or when different
  run-specific preprocessing (different SSP projectors) is required.
- Method 2 (ignore small movements, use Run 1 channel file for both): Appropriate when
  displacement is less than ~1 cm and the runs share the same SSP projectors.
- Method 3 (Process > Standardize > Co-register MEG runs): Attempts to compute a
  virtual re-referencing of sensors from Run 2 into Run 1's coordinate frame using the
  HLC coil displacement. [UNCERTAIN: The tutorial warns this method has known issues with
  differing SSP projectors across runs and may not work correctly in all cases.]

**Common mistakes:**
Combining runs with large inter-run displacements (>2 cm) without correction, which produces
broadened source distributions and reduced spatial specificity — a critical problem for
epileptic discharge source localization.

**CT/MRI-specific considerations:**
For subjects who underwent implantation of SEEG electrodes or have metallic cranial implants
(burr holes, bone flaps), head movement tracking may be affected by magnetic perturbations
from the implant material. Most SEEG electrode materials (platinum-iridium, nickel-chromium)
are MRI-conditional but produce local field perturbations that can affect the HLC coil
tracking fidelity at close range.

[EXPERT NOTE: MEG is generally not performed in SEEG-implanted patients due to the magnetic
susceptibility and potential safety concerns of metallic intracranial electrodes. The multiple
runs discussion is therefore most relevant for scalp MEG in non-implanted epilepsy patients —
for example, pre-surgical MEG in patients awaiting SEEG implantation.]

**Epilepsy structural imaging connection:**
Prolonged ictal MEG recordings (capturing seizures) require continuous head position
monitoring. Head movement during a seizure (due to automatisms, tonic activity, or
post-ictal restlessness) can produce spatially smeared source estimates that mimic bilateral
or diffuse ictal onset patterns when the true onset is focal. Run-level head position
correction or motion exclusion is essential for ictal MEG analysis.

---

### Step 8: Edit Channel File

**Neuroimaging perspective:**
From an MRI standpoint, the most important aspect of channel file editing is ensuring that
MEG sensor position and orientation fields (Loc and Orient columns) are not inadvertently
modified. These fields encode the 3D position and primary coil orientation of each sensor
in SCS coordinates and are derived from the coregistration pipeline. Altering them
invalidates the forward model.

For SEEG and ECoG channel files, the IntraElectrodes field stores:
- Electrode name (label of the depth electrode shaft)
- Contact labels (individual channel names per contact, e.g., A1, A2, ..., A10)
- Contact positions in SCS coordinates (derived from CT-MRI coregistration, not MEG
  digitization)

This structural distinction is fundamental: MEG sensor positions come from electromagnetic
digitization; SEEG contact positions come from CT-MRI coregistration (post-implantation CT
rigidly registered to pre-implantation MRI). These are entirely different localization
workflows requiring entirely different data (see CT for SEEG Electrode Localization below).

**Common mistakes:**
For EEG channels that are classified as MEG by the acquisition system (a known issue with
some CTF configurations where EEG channels are written with MEG channel type codes),
re-labeling them in the channel editor is required for correct preprocessing. Leaving
EEG channels typed as MEG causes them to be included in MEG-specific processing steps
(gradient compensation, MEG-specific artifact detection) for which they are inappropriate.

**CT/MRI-specific considerations (SEEG/iEEG):**
When the channel file is used for SEEG analysis, the group assignment of channels is
structurally meaningful: each group corresponds to one depth electrode shaft, and the
contacts within that group are ordered from the deepest (white matter or deep gray
structure) to the most superficial (cortical or subcortical entry point). This ordering
must match the surgical implantation documentation and the CT-MRI coregistration output.

[EXPERT NOTE: In Brainstorm's SEEG workflow, IntraElectrodes entries link to the contact
positions computed during CT-MRI coregistration (typically performed in a separate step
using tools such as iELVis [VERSION - VERIFY CURRENT RELEASE], SEEG-Assistant
[VERSION - VERIFY CURRENT RELEASE], or Brainstorm's native SEEG localization module).
The channel file editing step in Tutorial 4 is where the results of that coregistration
are tied to the electrophysiology channel names.]

---

## Key Structural Imaging Concepts Introduced

**Subject Coordinate System (SCS):** A right-handed Cartesian frame defined by the three
fiducial points (NAS, LPA, RPA). Origin at the midpoint of LPA-RPA, X toward Nasion,
Y toward LPA, Z superior. All sensor positions and head shape data in the channel file
are expressed in SCS. Not equivalent to MNI or Talairach space.

**Fiducial landmarks (NAS, LPA, RPA):** Anatomical points identified both on the T1w MRI
(in Tutorial 2) and physically on the subject's head (via Polhemus digitization). NAS is the
fronto-nasal suture (bony, reliable on MRI and physical palpation). LPA/RPA are soft tissue
pre-auricular notches (variable, primary source of fiducial registration error).

**Polhemus electromagnetic digitization:** Uses a transmitter coil generating a low-frequency
magnetic field and a receiver stylus. Accuracy is approximately 1-3 mm in a magnetically
unperturbed environment. Accuracy degrades near ferromagnetic objects and in the fringe field
of the MEG dewar. The resulting .pos file (embedded in CTF .ds) contains 3D coordinates of
fiducials and head shape points in the digitizer's local coordinate frame.

**Head localization coils (HLC):** Small electromagnetic coils generating known sinusoidal
signals, placed on the scalp surface. The MEG system continuously tracks their position
relative to the sensor array. HLC positions define the subject's head position at the start
(and end) of each recording run. Inter-run HLC displacement quantifies head movement.

**Iterative Closest Point (ICP) registration:** Point-cloud-to-surface algorithm. Alternates
between nearest-neighbor correspondence finding and rigid body transform estimation.
Converges to a local minimum — initialization from fiducial alignment is critical to avoid
convergence to an incorrect local solution. Sensitive to outlier head points on compressible
tissue.

**TransfMeg field:** 4x4 homogeneous transformation matrix stored in the Brainstorm channel
file (.mat) encoding the rigid body transform from MEG device coordinates to MRI/SCS
coordinates. Updated by each coregistration step (fiducial alignment, ICP refinement,
manual adjustment).

**MEG head surface (scalp mesh):** The outer surface of the subject's head extracted from T1w
MRI, used as the ICP target surface and as the outer shell of the BEM head model. Quality
depends on MRI coverage (must include full scalp vertex and inferior skull base) and
FreeSurfer skull stripping accuracy.

**Defaced MRI:** T1w volume with algorithmically removed facial features for de-identification.
Standard for data sharing (BIDS). Incompatible with full-coverage ICP fitting because the
facial head surface is absent. Requires exclusion of facial digitized head points before ICP.

**SEEG IntraElectrodes structure:** Channel file field encoding depth electrode shaft geometry,
contact names, and 3D contact positions derived from post-implantation CT-MRI coregistration.
Distinct from MEG sensor positions, which come from electromagnetic digitization.

---

## MRI Pitfalls for Epilepsy Datasets

**Incomplete scalp coverage:** MRI acquired with a partial FOV (e.g., 200 mm inferior-superior,
optimized for cortical imaging only) produces a head surface mesh with no vertex or inferior
temporal coverage. ICP fitting fails or converges to an erroneous rotation. All epilepsy
pre-surgical MRI should be acquired with full head coverage (typically 256 mm FOV isotropic,
1 mm resolution).

**Using pre- vs. post-surgical MRI:** Post-surgical patients with craniotomy or resection have
a structurally altered scalp surface (surgical scar, possible bone flap irregularities).
Using a pre-surgical MRI for a post-surgical MEG recording introduces systematic coregistration
error at the surgical site. The correct approach is to use the most recent MRI that temporally
corresponds to the MEG recording session.

**Fiducial inconsistency across sessions:** In multi-session epilepsy monitoring, different
operators may identify the LPA and RPA at slightly different anatomical positions on the MRI.
This introduces session-to-session coregistration variability that manifests as inconsistent
source localization results even when the same subject's MRI is used. Standardized fiducial
marking protocols (written with precise anatomical descriptions, possibly using landmarks
visible on CT such as the external auditory meatus) improve consistency.

**Scalp electrode artifact in EEG-MEG:** Scalp EEG electrodes worn during combined EEG-MEG
recording create local susceptibility perturbations near the MEG sensors. If metallic electrode
caps (e.g., Ag/AgCl cap electrodes) are used, their physical positions add constraints to the
head model that must be correctly digitized. Electrode positions that are assumed but not
digitized introduce a potential source of forward model error.

**CT artifact near SEEG contacts:** Post-implantation CT images used for SEEG contact
localization have metal artifact halos around tungsten or platinum contacts, with halo radius
proportional to contact diameter and material density. Automated contact localization
algorithms that threshold CT intensity to find contacts may locate the centroid of the metal
artifact halo rather than the true center of the contact. This produces contact position
errors of 0.5-2 mm per contact — small in absolute terms but potentially meaningful when
assigning contacts to thin cortical layers or sulcal banks.
[CITATION NEEDED: Quantitative validation of contact localization accuracy for automated
SEEG localization tools on clinical CT datasets]

**MRI-negative epilepsy:** When no structural lesion is visible on standard clinical MRI
sequences, the coregistration accuracy becomes even more critical because the epileptogenic
zone can only be inferred from functional/electrophysiological data projected onto normal-
appearing anatomy. In these cases, any coregistration error that shifts sources by even a
few millimeters may place them in the wrong anatomical region, leading to incorrect
electroclinical correlation. Higher-resolution MRI (3T with dedicated epilepsy protocols,
thin-slice FLAIR, double inversion recovery, MP2RAGE) may reveal subtle focal cortical
dysplasia or hippocampal sclerosis that was invisible on standard 1.5T acquisitions and should
be considered before concluding MRI-negativity.

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
