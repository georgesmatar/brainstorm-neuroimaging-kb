---
agent: mri-dti-expert
source_tutorial: scripting
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 28 — Scripting

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.

---

## Structural Neuroimaging Context

Tutorial 28 is Brainstorm's capstone scripting tutorial. Although its primary focus is MATLAB
automation of EEG/MEG pipelines, the scripting infrastructure it teaches is equally — and
arguably more — consequential for structural neuroimaging workflows in epilepsy research.
Anatomical MRI processing pipelines (FreeSurfer recon-all, BEM model construction, CT-MRI
coregistration for SEEG, DTI tractography preparation) are computationally intensive, long-running,
and must be applied consistently across large cohorts. Manual execution is a major source of
procedural error and is practically infeasible beyond a handful of subjects.

This enrichment addresses three structural imaging automation domains where Brainstorm
scripting has direct application:

1. Batch anatomical importation and FreeSurfer surface loading across multi-subject cohorts
2. Automated BEM/FEM head model computation for source modeling pipelines
3. Scripted CT-MRI coregistration and SEEG electrode localization bookkeeping

Additionally, this tutorial's cluster-execution model (brainstorm server) has a direct parallel
in how FreeSurfer and FSL/MRtrix3 are batch-submitted on HPC clusters — understanding the
conceptual bridge is essential for researchers managing multimodal epilepsy datasets.

---

## Step-by-Step Expert Notes

### Step 1: Start Brainstorm in Appropriate Mode

**Neuroimaging perspective:**
The choice of Brainstorm startup mode maps directly onto the realities of structural MRI processing
infrastructure. FreeSurfer recon-all, the industry-standard cortical reconstruction pipeline,
routinely requires 6-12 hours per subject per hemisphere at standard resolution. On HPC clusters,
jobs for dozens of epilepsy patients are submitted in parallel — Brainstorm's server mode is the
equivalent abstraction within the Brainstorm ecosystem.

On a Linux HPC cluster, the analogous FreeSurfer command submitted as a batch job would be:
`recon-all -subject SubjectName -i T1w.nii.gz -all -qcache`
The `-qcache` flag computes smoothed cortical thickness maps for group comparison — directly
relevant to detecting subtle cortical dysplasia across a cohort. The principle is identical to
Brainstorm server mode: no interactive GUI, script-driven, resource-managed.

For CT-MRI coregistration pipelines (e.g., using FSL FLIRT or ANTs for rigid registration of
post-implantation CT to pre-surgical T1w MRI), headless execution on a cluster is the standard
approach. Dozens of SEEG patients cannot have their CT-MRI registrations performed manually
one at a time without significant analyst time and risk of inconsistency.

**Common mistakes:**
Attempting to run Brainstorm's anatomical import processes interactively on a headless node
produces no output and fails silently. Similarly, submitting FreeSurfer jobs without adequate
memory allocation (minimum 8 GB RAM per subject is a practical guideline) causes cryptic
failures during white matter segmentation or surface tessellation steps.

**CT/MRI-specific considerations:**
For SEEG electrode localization pipelines, the post-implant CT scan and the pre-surgical T1w MRI
are typically stored in separate directories (or PACS systems) and must be paired correctly for
each subject before the coregistration script is invoked. Scripted pipelines must include explicit
subject-level validation (e.g., verifying that CT acquisition date is post-implantation and T1w date
is pre-surgical) before proceeding.

**Epilepsy structural imaging connection:**
Large drug-resistant epilepsy cohort studies (multi-center trials, surgical outcome prediction
research) are only feasible with fully automated pipelines running in server mode. A cohort of
100 SEEG-implanted patients, each requiring CT-MRI coregistration, FreeSurfer parcellation import,
BEM computation, and source model generation, represents hundreds of hours of compute time that
must be parallelized on a cluster.

---

### Step 2: Generate Script Template from Process Pipeline

**Neuroimaging perspective:**
The script generation approach maps cleanly onto a best practice in structural MRI pipeline
development: prototype manually on one or two subjects with full GUI inspection, then automate.
In FreeSurfer, a researcher would first run `recon-all` interactively on a pilot subject, inspect
outputs in Freeview (white surface, pial surface, cortical thickness maps, parcellation labels),
confirm quality, and then write a batch submission script. The Brainstorm "Generate .m script"
function enforces this same prototype-then-automate discipline.

For anatomical pipelines specifically, the steps that are candidates for script generation include:
- Process: Import anatomy (loads FreeSurfer output directory into Brainstorm subject)
- Process: Compute head model (OpenMEEG BEM or DUNEuro FEM, depending on EEG/MEG configuration)
- Process: Project sources on default anatomy (for group-level analysis)

Each of these processes has parameters that should be validated manually before automation.
For example, BEM mesh quality (number of vertices per shell, mesh regularity) should be verified
visually on a pilot subject before the parameter values are locked into a batch script.

**Common mistakes:**
A frequent error in structural imaging automation is generating a script from a pilot subject
whose anatomy is atypical (e.g., post-surgical brain, large lesion, severe skull base artifact)
and assuming those parameters will work for all subjects. Cortical surface extraction fails
are much more common in patients with prior craniotomy, extensive cortical dysplasia, or
temporal lobe resection cavities — these subjects require manual intervention and should not
be submitted to a generic batch pipeline without inspection.

**Epilepsy structural imaging connection:**
In epilepsy surgical candidates, the MRI-negative cases (no visible lesion) are the most
challenging for automated pipelines. FreeSurfer's skull stripping, which uses a watershed
algorithm, can fail near temporal poles and orbito-frontal regions — exactly the regions
where focal cortical dysplasia most commonly occurs. A script generated from a lesional
pilot subject may not handle MRI-negative cases well, and vice versa.

---

### Step 3: Understand Script Structure (Header, Body, Footer)

**Neuroimaging perspective:**
The header-body-footer structure of a Brainstorm script has direct parallels in robust structural
MRI pipeline design:

- **Header equivalent in FreeSurfer/FSL pipelines:** Environment variable declarations
  (`SUBJECTS_DIR`, `FREESURFER_HOME`), subject list loading, output directory validation,
  and prerequisite checking (e.g., confirming that the T1w NIfTI file exists before submitting
  the recon-all job). Missing or mis-specified `SUBJECTS_DIR` is one of the most common
  causes of FreeSurfer pipeline failures.

- **Body equivalent:** The sequence of processing steps: skull stripping (`mri_watershed`),
  Talairach transform, subcortical segmentation (`recon-all -autorecon1`), white matter
  segmentation, surface tessellation, inflation, and parcellation (`recon-all -autorecon2`,
  `-autorecon3`). In Brainstorm terms, this is the sequence of `bst_process('CallProcess', ...)`
  calls for anatomy import, head model computation, and source estimation setup.

- **Footer equivalent:** Output validation (checking that expected surfaces exist, are
  topologically correct, have plausible vertex counts), quality control metric computation
  (e.g., FreeSurfer's euler number as a surface quality proxy), and report generation.

The `bst_report` system in Brainstorm serves the same function as FreeSurfer's `-log` output
and FSL's verbose logging — creating an auditable record of what was processed, with what
parameters, and whether it succeeded.

**Common mistakes:**
Structural MRI pipelines that lack footer validation steps can silently produce incomplete outputs.
FreeSurfer's recon-all will complete with exit code 0 even if certain intermediate steps
produced warnings (e.g., topology correction warnings, surface self-intersections). A footer
that checks for the existence and size of key output files (`lh.white`, `rh.pial`, `lh.aparc.annot`)
and logs any anomalies is essential for batch pipelines.

**CT/MRI-specific considerations:**
For CT-MRI coregistration scripts, the report should include the registration quality metric
(e.g., normalized mutual information from FSL FLIRT, or the final cost function value from ANTs)
for each subject, so that outlier registrations can be flagged for manual inspection. A
coregistration that appears to succeed numerically but has failed anatomically (e.g., left-right
flip, large translational error due to incorrect field of view) is a serious error in an SEEG
electrode localization pipeline — it would assign electrode contact labels to the wrong anatomy.

**Tractography notes:**
DTI preprocessing pipelines (eddy current correction with FSL eddy, motion outlier rejection,
tensor fitting with MRtrix3's `dwi2tensor`, FA/MD map computation) benefit from the same
header-body-footer structure. The header should verify that the DWI acquisition has the
expected number of volumes and b-values; the body runs the preprocessing chain; the footer
computes quality metrics (mean framewise displacement, number of outlier slices, FA histogram
shape) and generates a per-subject QC report.

**Epilepsy structural imaging connection:**
In multi-center epilepsy studies, automated reporting via `bst_report` combined with
external imaging QC (FreeSurfer Euler number, MRIQC scores for T1w images) enables
centralized quality monitoring without requiring each site analyst to manually review
every subject's output. This is essential for maintaining pipeline consistency in collaborative
research protocols.

---

### Step 4: Query and Modify the Database

**Neuroimaging perspective:**
The Brainstorm database query functions (`bst_get`, `bst_set`) perform the same logical role
as BIDS (Brain Imaging Data Structure) query tools in the broader neuroimaging ecosystem.
In a BIDS-compliant dataset, a researcher would query `pybids` or `ancpbids` to retrieve the
path to a subject's T1w file, their dwi file, their CT file, and their electrode coordinates file.
In Brainstorm, `bst_get('Subject', SubjectName)` serves the same purpose.

For anatomical pipelines, the most structurally relevant database queries are:

- Retrieving the FreeSurfer subject directory path stored in Brainstorm's anatomy record,
  so that surface files can be accessed programmatically (e.g., to compute additional metrics
  not natively available in Brainstorm, such as local gyrification index).

- Querying which subjects have a head model computed (to skip re-computation) versus which
  still need BEM construction.

- Identifying subjects whose anatomy uses a default MNI template (e.g., ICBM152) versus
  those with individual FreeSurfer reconstructions — critically important distinction for
  source localization accuracy, particularly in epilepsy where seizure onset zone localization
  depends on accurate source reconstruction in individual anatomy.

**Common mistakes:**
Querying subjects by index (`iSubject`) rather than by name (`SubjectName`) in a multi-subject
loop creates fragility: if the database ordering changes (e.g., due to a subject being removed
or added), the indices no longer map to the intended subjects. In a clinical research dataset
where subject identity must be maintained for outcome correlation, this is a serious data
integrity risk. Always query by name or another stable identifier.

**CT/MRI-specific considerations:**
When automating SEEG workflows, the database must contain both the pre-surgical MRI anatomy
and the post-implantation CT derived electrode coordinates for each subject. A scripted
pipeline should explicitly verify that both are present — and that the electrode count in
the Brainstorm channel file matches the expected number of contacts for that patient's
implantation scheme — before proceeding with source localization.

**Epilepsy structural imaging connection:**
In a cohort study comparing structural connectivity between seizure onset zones of different
types (temporal lobe epilepsy vs. frontal lobe epilepsy vs. MRI-negative cases), the database
queries must be able to filter subjects by implantation type, resection outcome, and MRI
lesion status. The Brainstorm database structure as queried by `bst_get` needs to be mapped
to an external metadata table (typically a CSV or spreadsheet) containing these clinical labels.
This mapping must be implemented explicitly in the script's header.

---

### Step 5: Understand File Structure Variables

**Neuroimaging perspective:**
The `sFiles` structure returned by `bst_process()` contains the Brainstorm database references
that link processed files to their anatomical context. The `SubjectName` field in `sFiles` is
the critical bridge between EEG/MEG data processing and the anatomical MRI that defines
the source space for that subject.

In a structural imaging context, the file types most relevant to MRI/DTI workflows are:

- `FileType = 'results'`: Source estimation results, which depend on the head model (BEM
  or FEM), the MRI-derived source space (cortical surface or volumetric grid), and the
  noise covariance. The anatomical quality of the source space — determined by FreeSurfer's
  surface extraction quality — directly affects the anatomical validity of source estimates.

- `FileType = 'data'`: SEEG recordings that are mapped to anatomical space through the
  CT-MRI coregistration and electrode localization. The `Condition` field in `sFiles` for
  SEEG data should encode the anatomical implantation region or at minimum the subject
  identifier, so that scripts can correctly associate recordings with anatomy.

The `iStudy` field, as an integer index, must be interpreted with caution in anatomically
heterogeneous cohorts. If subjects have different numbers of runs or conditions, the mapping
from `iStudy` to anatomical region (e.g., which hemisphere, which implanted structure) must
be maintained in an external lookup table, not inferred from index alone.

**Common mistakes:**
In SEEG source localization pipelines, a common error is processing source results without
verifying that the `SubjectName` field of the `sFiles` results structure matches the subject
whose anatomy was used to compute the head model. This mismatch can occur if copy-paste
script errors cause the head model to be computed for one subject but source estimation
to be run for another.

**CT/MRI-specific considerations:**
When the output of a CT-MRI coregistration step is stored as a Brainstorm channel file update
(refined electrode coordinates in MRI space), the resulting `sFiles` structure references an
updated channel file. Scripts must explicitly retrieve this updated channel file rather than
the pre-coregistration version, which may still reside in the database alongside it.

**Epilepsy structural imaging connection:**
In epilepsy connectivity studies, the `Condition` field in `sFiles` often encodes the seizure
phase (ictal, pre-ictal, inter-ictal, post-ictal) or stimulation condition (SPES — single-pulse
electrical stimulation). Scripts that compute structural connectivity from source-projected SEEG
data must preserve this condition labeling through the entire pipeline to enable valid comparison
of connectivity networks across seizure phases.

---

### Step 6: Follow Naming Conventions

**Neuroimaging perspective:**
Brainstorm's naming conventions (structures prefix `s`, indices prefix `i`) have a direct
parallel in neuroimaging software conventions. In FreeSurfer, the distinction between a
hemisphere label (`lh`, `rh`), a surface type (`white`, `pial`, `inflated`), and a metric
(`thickness`, `curv`, `sulc`) is encoded in the filename itself. The file
`lh.aparc.thickness.fwhm10.fsaverage.mgh` unambiguously encodes: left hemisphere,
Desikan-Killiany parcellation, cortical thickness metric, 10mm FWHM smoothing kernel,
projected to fsaverage common space, in MGH format.

In Brainstorm scripts that handle both MRI anatomy and EEG/SEEG data, using consistent
prefixes prevents the common confusion between:
- `sSubject` (Brainstorm subject database structure) and `sStudy` (study/condition structure)
- `iSubject` (subject index) and `iStudy` (study index) — these are NOT interchangeable
- `nSubjects` (count for looping) and `nContacts` (electrode contacts count for SEEG validation)

For tractography-related scripts that call external FSL or MRtrix3 commands from within
MATLAB (using `system()` calls), the naming convention for shell variables and output files
should be documented explicitly alongside the Brainstorm naming convention — mixed
MATLAB/shell pipelines are a common source of variable shadowing bugs.

**Common mistakes:**
Using string arrays (`"SubjectName"`) instead of character vectors (`'SubjectName'`) causes
silent failures in Brainstorm's internal string comparisons. This is particularly insidious in
anatomical import pipelines where subject names must match FreeSurfer directory names exactly —
a case-sensitivity mismatch on Linux (where FreeSurfer's `SUBJECTS_DIR` is case-sensitive)
combined with a MATLAB string type mismatch can cause the import to silently create a new
default anatomy subject rather than importing the intended individual's FreeSurfer output.

**Epilepsy structural imaging connection:**
In multi-center epilepsy studies with de-identified data, subject naming conventions (e.g.,
`SITE_PATID_SESID` format) must be enforced consistently across the Brainstorm database,
the FreeSurfer subjects directory, the SEEG electrode coordinate files, and the clinical
metadata table. A single naming inconsistency (e.g., `Sub01` in Brainstorm vs. `sub-01`
in BIDS vs. `SUB001` in the clinical spreadsheet) can cause a subject's anatomy to be
disconnected from their electrophysiology data in an automated pipeline.

---

### Step 7: Implement Advanced Script Features

**Neuroimaging perspective:**
The advanced scripting features described in this step — looping over subjects, parallel
execution, cluster submission, quality control checks, email reporting — are the core
infrastructure requirements for production structural neuroimaging pipelines.

**Batch FreeSurfer processing parallel:**
A production FreeSurfer batch pipeline for an epilepsy cohort would typically:
1. Submit one `recon-all -all` job per subject to a SLURM or PBS queue
2. Upon completion, run `recon-all -qcache` to project thickness maps to fsaverage
3. Run an automated QC step (e.g., computing Euler number: `mris_euler_number lh.orig.nofix`)
4. Send an email summary (equivalent to `bst_report('Email', ...)`)
5. Flag subjects with Euler number below a threshold (e.g., below -200) for manual inspection

The Euler number of a cortical surface is a topological metric; a highly negative value
indicates many surface self-intersections and holes, indicating a poor-quality reconstruction
that should not be used for cortical thickness analysis or BEM mesh generation.
[EXPERT NOTE: Euler number thresholds for QC are dataset-dependent; no universal cutoff applies]

**Automated CT-MRI coregistration pipeline:**
A scripted SEEG electrode localization pipeline would loop over subjects and for each:
1. Locate the pre-surgical T1w MRI and the post-implantation CT in the filesystem
2. Run rigid-body coregistration (FSL FLIRT: `flirt -in CT.nii -ref T1w.nii -dof 6`)
3. Apply the resulting transform matrix to map CT-space electrode centroids to MRI space
4. Import the MRI-space electrode coordinates into Brainstorm as a channel file update
5. Perform automated anatomical labeling using the subject's FreeSurfer parcellation
   (Desikan-Killiany or Destrieux atlas) to assign each contact to a cortical region

[EXPERT NOTE: Fully automated contact localization tools include iELVis, ALICE, and
SEEG-Assistant — verify current release versions before use. These tools vary in their
degree of automation and the level of manual review recommended.]

**DTI tractography batch pipeline:**
For structural connectivity analysis complementing SEEG recordings, a batch pipeline would:
1. Run DWI preprocessing (denoising with `dwidenoise`, distortion correction with `dwifslpreproc`)
2. Estimate fiber orientation distributions using CSD (`dwi2fod msmt_csd`)
3. Perform tractography (`tckgen`) with biologically constrained tractography (ACT) using
   the FreeSurfer parcellation as the target ROI definition
4. Compute a structural connectivity matrix (connectome) using the Desikan-Killiany 84-region
   atlas, matching the parcellation used in Brainstorm's source-level connectivity analysis

Tractography parameters (step size, angle threshold, minimum track length, number of streamlines)
are highly dataset-dependent and must be validated on pilot data before batch submission.
[EXPERT NOTE: No universally optimal tractography parameter values exist; parameters must be
chosen based on voxel size, b-value, number of directions, and anatomical target]

**Parallel processing and race conditions:**
When running anatomy-related steps in parallel (e.g., computing BEM models for multiple subjects
simultaneously), each subject's FreeSurfer output directory must be on shared storage accessible
from all compute nodes. File locking is not typically implemented for FreeSurfer outputs, so
simultaneous writes by different processes to the same subject directory should be avoided.
[UNCERTAIN: Brainstorm's handling of concurrent database writes in parallel scripting mode
not fully documented in the tutorial source]

**Common mistakes:**
Not implementing per-subject error catching in the loop body is the most consequential mistake
in batch anatomical pipelines. If one subject's FreeSurfer reconstruction has a corrupted surface
file and the script does not catch the resulting error, the entire batch may abort. In a 100-subject
cohort running overnight on a cluster, this means losing all results beyond the failed subject.
MATLAB's `try-catch` block around each subject's processing loop, combined with a log file
recording success/failure per subject, is essential.

**CT/MRI-specific considerations:**
For automated SEEG localization pipelines, coregistration quality must be assessed programmatically
for each subject before electrode labels are assigned. A rigid-body CT-MRI registration that fails
(e.g., due to CT field of view not encompassing the full brain, or metal artifact overwhelming
the mutual information optimizer) will produce anatomically incorrect electrode labels with no
visible error message. Post-registration checks should include: verifying that the registered
CT shows electrode artifact within the expected brain volume, and that the distribution of
electrode-to-brain-surface distances is physiologically plausible.

**Epilepsy structural imaging connection:**
The email reporting feature (`bst_report('Email', ...)`) is particularly valuable in multi-center
epilepsy studies where a central analyst is overseeing batch processing at remote sites. Automated
per-subject reports documenting which anatomy was used, which BEM model parameters were applied,
and which electrode contacts were successfully localized — delivered by email at pipeline
completion — provide the audit trail required for reproducible clinical research.

---

## Key Structural Imaging Concepts Introduced

**Batch FreeSurfer processing** — Running `recon-all` sequentially or in parallel across multiple
subjects using cluster job submission (SLURM/PBS) or scripted loops; analogous to Brainstorm's
server mode scripting for large epilepsy cohorts.

**Euler number (surface QC metric)** — A topological measure of cortical surface quality computed
by FreeSurfer's `mris_euler_number`; highly negative values indicate surface reconstruction
failures (self-intersections, holes) that compromise BEM mesh quality and cortical thickness
validity. [EXPERT NOTE: Threshold for flagging is dataset-dependent]

**FreeSurfer SUBJECTS_DIR** — The environment variable specifying the root directory of all
FreeSurfer subject reconstructions; must be set consistently and accessible from all compute
nodes in a cluster pipeline; case-sensitive on Linux.

**Rigid-body CT-MRI coregistration** — A 6-DOF registration (3 translations + 3 rotations)
aligning post-implantation CT to pre-surgical T1w MRI; appropriate because the skull is
rigid between the two acquisitions; implemented with FSL FLIRT, ANTs, or Brainstorm's
built-in coregistration; output is a transformation matrix used to map electrode coordinates
to MRI anatomical space.

**SEEG electrode localization pipeline** — The sequence: CT acquisition after electrode implantation
→ CT-MRI coregistration → contact centroid detection → anatomical labeling via FreeSurfer
parcellation → import into Brainstorm channel file. Must be automated for multi-patient cohort studies.

**BEM mesh generation (scripted)** — Computation of the three-shell (scalp, skull, inner skull)
or one-shell (inner skull) boundary element model from FreeSurfer surface outputs; typically
performed once per subject and stored; must be validated for mesh quality (regularity, absence of
self-intersections) before batch automation.

**Constrained Spherical Deconvolution (CSD) batch pipeline** — A sequence of MRtrix3 commands
(`dwidenoise`, `dwi2response`, `dwi2fod`, `tckgen`, `tcksift2`, `tck2connectome`) that can be
scripted and batch-submitted for structural connectivity analysis across a cohort; parameters
are dataset-dependent and require pilot validation.

**Biologically Constrained Tractography (ACT)** — A tractography framework using FreeSurfer-derived
tissue segmentation (5TT: gray matter, white matter, CSF, subcortical GM, pathological tissue)
to constrain fiber tracking; reduces anatomically implausible streamlines; requires MRtrix3
and a compatible FreeSurfer segmentation.

**fsaverage / MNI space** — Common anatomical reference spaces for group-level structural analysis;
FreeSurfer's fsaverage is a surface-based template; MNI152 is a volumetric template. Brainstorm
uses MNI space for source localization with default anatomy; individual FreeSurfer anatomy is
required for accurate SEEG source localization.

**Desikan-Killiany atlas** — A 68-region cortical parcellation (34 per hemisphere) produced
by FreeSurfer's `recon-all`; stored as `lh.aparc.annot` / `rh.aparc.annot`; used in Brainstorm
as the basis for scout regions and for labeling SEEG electrode contacts to cortical anatomy.

---

## MRI Pitfalls for Epilepsy Datasets

**Skull stripping failures near temporal poles:**
FreeSurfer's watershed-based skull stripping (`mri_watershed`) frequently over-strips temporal
poles and orbito-frontal cortex — precisely the regions of interest in temporal lobe epilepsy
and frontal lobe epilepsy. A batch pipeline must include automated checks on stripped volume
plausibility (e.g., comparing against age-matched normative brain volumes) and flag outliers
for manual correction using `recon-all -skullstrip -wsthresh <value>` or manual mask editing.

**Surface topology errors requiring manual intervention:**
FreeSurfer's automatic topology correction (`mri_sphere`, `mris_fix_topology`) fails in a
subset of subjects, particularly those with pathological anatomy (post-surgical cavities, large
heterotopias, severe cortical dysplasia). These subjects produce surfaces with self-intersections
that corrupt BEM mesh generation. A scripted pipeline must detect these cases (via Euler number
check) and route them to a manual correction pathway rather than propagating the error to
downstream source modeling steps.

**CT metal artifact degrading coregistration:**
SEEG depth electrodes produce extensive metal artifact on CT (hypointense blooming around
contacts, beam hardening). This can corrupt mutual information-based CT-MRI registration
if the artifact is severe enough to dominate the image histogram. Masking the artifact
region before registration, or using a registration cost function less sensitive to intensity
outliers, may be necessary. This failure mode is not detectable from registration cost
function values alone — visual inspection of the registered CT overlaid on MRI is required
for quality assurance, at minimum for a representative sample of the batch.

**MRI-negative epilepsy and subtle FreeSurfer findings:**
In MRI-negative focal epilepsy, FreeSurfer cortical thickness and sulcal depth maps may reveal
subtle (sub-millimeter) asymmetries in regions of focal cortical dysplasia that are invisible
on standard radiological review. A batch pipeline that produces these maps for all subjects
enables computational morphometry analysis (e.g., cortical thickness z-scores relative to
a normative database). However, these findings are research-level only and must not be used
for clinical surgical planning without neuroradiological validation.
[UNCERTAIN: Sensitivity of FreeSurfer morphometry for MRI-negative FCD detection varies
substantially with MRI field strength and acquisition protocol; no universal threshold applies]

**DWI susceptibility distortion in temporal lobe:**
In DTI tractography pipelines, EPI-based DWI sequences suffer from susceptibility-induced
geometric distortion, most severe in the temporal lobes (near the petrous bone air-temporal
lobe interface) — again the most critical region for temporal lobe epilepsy structural
connectivity analysis. Distortion correction using a fieldmap or reverse phase-encode
blip-up/blip-down acquisition (`topup` in FSL) is essential before tractography. A batch
script that omits this step will produce systematically distorted tractography in temporal
lobe regions, biasing structural connectivity estimates for temporal lobe epilepsy subjects.

**Subject identity integrity in batch pipelines:**
In de-identified multi-center datasets, the mapping from anonymized subject IDs to
FreeSurfer subject directories to Brainstorm database subjects to SEEG electrode files
to clinical outcome data must be maintained through a single authoritative lookup table,
not embedded in directory naming conventions or script logic. A single inconsistency in
this chain — e.g., a right-left hemisphere labeling swap in a FreeSurfer surface that
was manually corrected and re-imported — can silently corrupt anatomical localization
for that subject across all downstream analyses.

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
