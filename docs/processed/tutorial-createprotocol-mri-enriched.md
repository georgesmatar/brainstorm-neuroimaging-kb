---
agent: mri-dti-expert
source_tutorial: createprotocol
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 1 — Create a New Protocol

## Structural Neuroimaging Context

Tutorial 1 covers Brainstorm's organizational infrastructure and contains no MRI
processing operations in itself. However, the decisions made here — about anatomy
defaults, channel file sharing, and directory layout — have direct and lasting
consequences for every structural neuroimaging step that follows. Understanding
these foundational choices from a structural imaging perspective prevents hard-to-fix
errors downstream, particularly when integrating FreeSurfer-derived surfaces, BEM
head models, and CT-coregistered SEEG electrode coordinates into a unified analysis.

The two structurally critical choices in this tutorial are:

1. Whether subjects use individual T1 MRI anatomy or the ICBM152 template.
2. Whether sensor geometry (channel file) is shared across runs or kept per-run.

Both choices propagate through every source reconstruction and connectivity analysis
performed within the protocol.

---

## Step-by-Step Expert Notes

### Step 1: Set Up Brainstorm Directory Structure

**Neuroimaging perspective:**
The `brainstorm_db` directory is the root of a flat-ish hierarchical structure that
mirrors the organization of a neuroimaging study: one folder per protocol, one
subfolder per subject containing `anat/` (MRI surfaces, parcellations, fiducials)
and `data/` (functional recordings and analyses). This mirrors the BIDS (Brain Imaging
Data Structure) convention at a conceptual level, though Brainstorm's internal `.mat`
format is not BIDS-compliant.

[CONTENT GAP: Brainstorm does not natively read BIDS anatomy directories without a
conversion step; no official guidance appears in Tutorial 1 on bridging the two.]

The `anat/` subfolder will ultimately contain all FreeSurfer-derived surfaces (white,
pial, inflated), parcellation atlases (Desikan-Killiany, Destrieux), and the tessellated
BEM shells (inner skull, outer skull, scalp). Keeping this directory on a local,
fast drive is important because surface rendering and head model computation perform
repeated reads of large mesh files.

**Common mistakes:**
Placing `brainstorm_db` on a network share or cloud-synced folder (e.g., OneDrive,
Dropbox) causes file locking conflicts and corrupted `.mat` writes, particularly
during long FreeSurfer surface import operations. Structural MRI files for a single
subject with full cortical surfaces can reach 200-400 MB in Brainstorm's internal
format; multiply by the number of subjects and the I/O implications become significant.

**CT/MRI-specific considerations:**
The separation of `brainstorm3` (program) from `brainstorm_db` (data) is especially
important for SEEG research groups. Post-implantation CT files and pre-surgical MRI
files are often stored externally to Brainstorm and only their processed derivatives
(coregistered contact coordinates, skull surface meshes) enter `brainstorm_db`. The
original DICOM archives must never be placed inside `brainstorm_db` because Brainstorm
does not manage raw DICOM files and the GUI has no mechanism to track them.

**Epilepsy structural imaging connection:**
In a multi-patient epilepsy study, each patient occupies one "Subject" folder within
the protocol. The `anat/` folder for each patient will hold both their pre-surgical
MRI anatomy and the CT-derived electrode contact coordinates after coregistration.
Proper directory hygiene from the start prevents confusion between patients' datasets,
which is particularly important in de-identified research datasets.

---

### Step 2: Start Brainstorm and Accept License

**Neuroimaging perspective:**
At startup, Brainstorm loads the ICBM152 template anatomy into memory as the default
anatomy. This template is a nonlinearly averaged T1-weighted MRI constructed from
152 healthy adult subjects by the Montreal Neurological Institute (MNI). It is
registered to MNI152 space, the de facto standard coordinate system for reporting
neuroimaging results. The template's cortical surface mesh (the "Colin27" or
"ICBM152" surface in Brainstorm) provides a generic set of ~15,000 vertices per
hemisphere for source modeling when individual MRI is unavailable.

[EXPERT NOTE: MNI152 and Talairach space are different coordinate systems with
different origins and scaling. Brainstorm uses MNI152. When reading papers that
report Talairach coordinates, be aware that a conversion is needed. The two
systems agree reasonably in neocortex but diverge near the cerebellum and
subcortical structures.]

**Common mistakes:**
Accepting the default ICBM152 anatomy for clinical epilepsy subjects without
understanding its limitations is a significant error. Individual anatomical
variability — particularly relevant for lesional epilepsy (focal cortical dysplasia,
hippocampal sclerosis, tumors, heterotopias) — cannot be captured by a population
average template. Source localization accuracy degrades measurably when template
anatomy is used instead of a subject-specific FreeSurfer reconstruction.

---

### Step 3: Create a New Protocol

**Neuroimaging perspective:**
The two anatomy choices presented at protocol creation time have fundamentally
different structural neuroimaging implications:

**Option A — Individual anatomy ("No, use individual anatomy"):**
Each subject will have their own FreeSurfer-processed T1 MRI imported into their
`anat/` folder. This is the correct choice for any study involving source
reconstruction, BEM head modeling, or CT-MRI coregistration for SEEG electrode
placement. Individual anatomy supports:

- Subject-specific cortical surface tessellation (white matter and pial surfaces
  generated by FreeSurfer `recon-all`)
- Subject-specific BEM shells derived from FreeSurfer's `mri_watershed` skull
  stripping and segmentation outputs
- Accurate co-registration of post-implantation CT to individual MRI for SEEG
  contact localization
- Subject-specific cortical parcellations (Desikan-Killiany: 68 regions;
  Destrieux: 148 regions) for region-of-interest analyses

**Option B — Default anatomy (ICBM152 template):**
All subjects share the MNI152 template. Appropriate only for studies where spatial
precision at the individual level is not required (e.g., purely sensor-space
connectivity analyses, ERP studies with no source modeling).

[EXPERT NOTE: Even when the protocol default is set to "individual anatomy," a
subject can be configured to use the template if their MRI is unavailable or of
insufficient quality. The protocol default is a convenience setting, not a hard lock.]

The channel file sharing policy interacts with structural imaging as follows: in
MEG, the sensor array position relative to the head changes between sessions because
subjects are repositioned; each run therefore has a different head transformation
matrix. If the channel file is shared across runs (per-subject), the head-to-sensor
transformation stored in that file applies to only one of the runs, introducing
coregistration error for all others. This coregistration error propagates directly
into the accuracy of the forward model (BEM) because the forward model depends on
the relative positions of sensors and cortical surface.

**Common mistakes:**
Selecting "use default anatomy" when subjects have T1 MRI scans available — even if
MRI import will happen "later" — creates a mismatch if subjects are subsequently
assigned individual anatomy: the protocol default does not retroactively update
already-created subjects. Each subject's anatomy setting must be manually verified.

**CT/MRI-specific considerations:**
For SEEG studies, individual anatomy is mandatory. The electrode contact coordinates
localized from post-implantation CT are meaningful only in the coordinate space of
that individual's MRI. Reporting contacts in MNI space (template) is a valid
secondary normalization step for group analyses, but the primary localization must
always be performed in native T1 space.

**Epilepsy structural imaging connection:**
Protocol anatomy settings determine whether FreeSurfer parcellations (Desikan-Killiany,
Destrieux) imported for epilepsy subjects will be subject-specific or template-based.
Subject-specific parcellations are required for accurate labeling of SEEG electrode
contacts to anatomical regions (e.g., "this contact is in left anterior hippocampus,
subiculum, or entorhinal cortex"), which is the first step in any SEEG-based
epileptic network analysis.

---

### Step 4: Configure Backup Strategy

**Neuroimaging perspective:**
Brainstorm stores all processed MRI derivatives — FreeSurfer surface meshes, BEM
tessellations, parcellation atlases, electrode coordinates — in binary `.mat` files
inside `brainstorm_db`. Unlike raw DICOM or NIfTI files, which are standardized and
re-processable, these `.mat` files represent hours to days of computation:

- FreeSurfer `recon-all` for a single T1 MRI takes 6-12 hours on a modern CPU.
  [EXPERT NOTE: Newer FreeSurfer 7.x versions with `-parallel` flag run faster, but
  a full reconstruction still takes several hours. [VERSION - VERIFY CURRENT RELEASE]]
- BEM tessellation and conductivity fitting: 15-60 minutes per subject.
- CT-MRI coregistration and electrode localization: 30-120 minutes per patient
  depending on the method (manual vs. semi-automated).

Losing `brainstorm_db` without a backup means re-running all of this computation.
For epilepsy cohorts of 20+ patients this represents weeks of lost work.

**Common mistakes:**
Backing up `brainstorm_db` alone is insufficient if the backup strategy omits the
original DICOM files. FreeSurfer `recon-all` requires the original T1 DICOM (or
NIfTI); if only the Brainstorm-internal `.mat` derivatives are backed up and the
original MRI DICOMs are lost, re-processing is impossible.

---

### Step 5: Configure Temporary Folder

**Neuroimaging perspective:**
The temporary folder hosts intermediate files during data import and processing. For
structural neuroimaging operations, the most space-intensive temporary operations
are:

- Surface import from FreeSurfer: unpacking and converting large `.pial`, `.white`,
  and `.inflated` mesh files. A full hemisphere mesh at FreeSurfer's default
  resolution (~150,000 vertices) produces several hundred MB of intermediate data.
- BEM mesh computation: tesselation algorithms generate large adjacency matrices
  before the final surface is written to `anat/`.
- DTI/tractography import: streamline files in `.tck` or `.trk` format can be
  several GB; converting to Brainstorm's internal format requires staging in tmp.

[UNCERTAIN: Brainstorm's current release may handle large tractography files
differently from earlier versions; verify with current Brainstorm documentation
whether `.tck` import is supported natively or requires MRtrix3 conversion first.]

**Common mistakes:**
On systems with home directory disk quotas (common on HPC clusters), the default
`$HOME/.brainstorm/tmp/` location fills quickly during FreeSurfer surface import
or BEM computation, causing crashes that leave partial `.mat` files in the database.
These partial files cause silent errors in downstream analyses — the subject appears
in the database explorer but some surfaces or BEM shells are missing or corrupted.

**Epilepsy structural imaging connection:**
SEEG datasets with many depth electrodes and long continuous recordings generate
very large intermediate files during epoching and source projection. Ensuring adequate
tmp space before beginning is particularly important in epilepsy pipelines.

---

### Step 6: Move or Export a Protocol

**Neuroimaging perspective:**
When moving a Brainstorm protocol between machines, structural neuroimaging files
present special considerations:

- FreeSurfer surfaces inside `anat/` contain absolute path references to the
  original FreeSurfer `subjects/` directory. When the protocol is moved, these
  paths become stale. Brainstorm handles this internally because it stores its
  own copies of FreeSurfer outputs in `.mat` format, but if the user also runs
  FreeSurfer commands post-import (e.g., to fix surface topology errors), the
  discrepancy between the FreeSurfer directory on the source machine and the
  new machine must be managed manually.

- CT-MRI coregistration matrices stored in channel files encode the rigid-body
  transformation in the coordinate frame of the original CT and MRI files on
  the source machine. These transformations are self-contained within the `.mat`
  structures and are machine-independent, so protocol portability does not
  introduce errors in electrode coordinates — provided the zip/copy operation
  completes without file corruption.

- BEM meshes are fully self-contained in Brainstorm's `.mat` format and port
  without any path issues.

**Common mistakes:**
Manually copying `brainstorm_db` using the OS file manager (Finder, Windows Explorer)
instead of Brainstorm's export function can leave the internal `brainstormstudy.mat`
index file unsynchronized with the actual folder contents, causing the database
explorer to show incorrect or missing subjects. This is especially problematic for
multi-patient epilepsy protocols where the subject index is critical for cross-patient
analyses.

**Epilepsy structural imaging connection:**
Multi-site epilepsy research consortia frequently share pre-processed Brainstorm
protocols. When sharing protocols containing CT-coregistered SEEG data, the
de-identification of MRI and CT metadata must be verified before export. Raw MRI
data embedded as NIfTI or DICOM inside the protocol (if "copy raw files to database"
was selected during import) may contain patient-identifying header information
(name, date of birth, study date) that must be stripped before sharing.

[EXPERT NOTE: Brainstorm does not automatically anonymize MRI DICOM headers during
import. De-identification must be performed on the source DICOM files before import,
using dedicated tools such as pydicom, dcm2niix with anonymization flags, or
institution-specific DICOM de-identification pipelines.]

---

## Key Structural Imaging Concepts Introduced

**ICBM152 / MNI152 template** — A T1-weighted MRI constructed by nonlinear averaging
of 152 healthy adult brains, registered to MNI152 standard space. Used as Brainstorm's
default anatomy. Appropriate for studies without individual MRI; insufficient for
subject-specific source reconstruction or SEEG contact labeling.

**Individual anatomy** — A subject-specific T1 MRI processed through FreeSurfer
`recon-all` (or equivalent) to produce white matter surface, pial surface, inflated
surface, and cortical parcellations. Required for accurate BEM head modeling, SEEG
contact localization, and region-level source analysis.

**anat/ folder** — Brainstorm's per-subject directory storing all structural
neuroimaging derivatives: tessellated cortical surfaces, BEM shells, parcellation
atlases, fiducial coordinates (nasion, LPA, RPA), and SEEG electrode contact
coordinates after CT-MRI coregistration.

**FreeSurfer recon-all** — The cortical reconstruction pipeline that takes a raw T1
MRI and produces (among many outputs): white matter surface mesh, pial surface mesh,
inflated surface, cortical thickness map, and parcellations (Desikan-Killiany 68
regions; Destrieux 148 regions). Runtime 6-12 hours per subject.
[VERSION - VERIFY CURRENT RELEASE: behavior differs between FreeSurfer 5.3, 6.0, 7.x]

**BEM (Boundary Element Model)** — A forward model representing the head as nested
conducting shells (brain/inner skull, outer skull, scalp). Requires tessellated
surfaces derived from FreeSurfer or FSL BET segmentation. Three-shell BEM is most
accurate for EEG; one-shell (inner skull only) is standard for MEG. BEM computation
requires individual anatomy; template anatomy produces inaccurate BEM because skull
geometry is highly variable across individuals.

**MNI coordinate system** — The standard neuroimaging coordinate frame centered at
the anterior commissure, with axes defined by MNI152 orientation. All Brainstorm
source reconstructions can be reported in MNI coordinates for cross-subject comparison.
Distinct from Talairach space; conversion tools exist but introduce approximation error.

**Channel file** — Stores not only sensor type and name but also the head-to-device
transformation matrix that encodes the precise spatial relationship between the
subject's head (via fiducials: nasion, LPA, RPA) and the MEG sensor array. For EEG
and SEEG, it stores digitized electrode positions in head coordinates. This geometric
information is consumed by the BEM forward model.

**CT-MRI coregistration** — Rigid-body (6 degrees of freedom: 3 translations,
3 rotations) registration of post-implantation CT to pre-surgical MRI. Enables
anatomical labeling of SEEG electrode contacts. The resulting transformation matrix
is stored in the channel file. Individual MRI is required; template MRI cannot be
used for this step.

---

## MRI Pitfalls for Epilepsy Datasets

**Using template anatomy for SEEG contact labeling:** The ICBM152 template does not
reflect the individual patient's sulcal and gyral anatomy. A contact localized on the
template as being in "hippocampus" may be in parahippocampal gyrus or entorhinal
cortex in the actual patient. Individual anatomy is mandatory for contact labeling.

**FreeSurfer failure near lesions:** In lesional epilepsy (FCD, heterotopia, tumor),
FreeSurfer `recon-all` often fails or produces incorrect surfaces near the lesion.
Skull stripping may include lesional tissue or exclude adjacent normal tissue; white
matter surface may be incorrectly placed. Visual inspection of all FreeSurfer outputs
is mandatory for lesional cases before importing into Brainstorm.

**MRI-negative epilepsy cases:** Approximately 30-40% of drug-resistant focal epilepsy
patients have normal-appearing MRI on standard clinical sequences. FreeSurfer asymmetry
analysis (bilateral comparison of cortical thickness, sulcal depth, and gray/white
signal ratio) can reveal subtle abnormalities invisible to radiological inspection.
These cases require especially careful anatomy setup — the individual MRI must still
be processed with FreeSurfer even if it appears "normal."
[CITATION NEEDED: FreeSurfer morphometric analysis sensitivity in MRI-negative FCD]

**Protocol anatomy lock-in:** Once a protocol is created with "individual anatomy,"
subjects configured to use the default template (ICBM152) produce source estimates
in a different coordinate space than subjects with individual anatomy. Mixing template-
and individual-anatomy subjects in the same protocol without careful normalization to
MNI space produces group analyses with incompatible source spaces.

**De-identification before import:** Raw MRI and CT DICOM files imported into
Brainstorm with "copy raw files to database" may retain patient-identifying metadata.
Verify de-identification before exporting protocols for sharing or publishing.
[EXPERT NOTE: This is a data governance issue with direct regulatory implications
in clinical research. IRB/REB protocols typically require proof of de-identification.
Brainstorm itself provides no de-identification functionality as of current releases.]

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
