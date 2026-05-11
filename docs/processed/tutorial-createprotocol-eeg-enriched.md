---
agent: eeg-seeg-expert
source_tutorial: createprotocol
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 1 — Create a New Protocol

## Signal Processing Context

Tutorial 1 establishes the database and organizational infrastructure inside Brainstorm before
any neurophysiological signal is ever touched. From a signal processing standpoint this is not
a trivial "housekeeping" step: the decisions made here — anatomy strategy, channel file sharing
policy, directory paths, temporary storage — propagate through every downstream operation and
directly constrain what preprocessing and analysis are possible later without re-importing data.

For EEG and SEEG users in particular, the channel file policy and anatomy choice interact with
two of the most consequential signal processing decisions in epilepsy research: (1) how
electrode geometry is represented and shared across sessions, and (2) whether individual anatomy
is available for source reconstruction or template anatomy must be used. Both affect localization
accuracy, which is the core scientific objective of pre-surgical SEEG mapping.

[EXPERT NOTE: Although this tutorial uses a CTF MEG dataset as its demonstration case, every
concept described here applies equally to scalp EEG, intracranial ECoG grid, and SEEG depth
electrode datasets. The expert notes below call out where EEG and SEEG behavior diverges from
MEG.]

---

## Step-by-Step Expert Notes

### Step 1: Set Up Brainstorm Directory Structure

**What is actually happening (signal perspective):**
No signal is processed here, but the directory architecture being established determines how
Brainstorm will read, write, and reference neurophysiological data throughout a project's
lifetime. The three-directory separation (brainstorm3 program, brainstorm_db database,
.brainstorm user preferences) reflects a clean-architecture principle: executable code, mutable
data, and user state are kept separate so that updating the software does not overwrite
processed data.

For signal processing workflows the most important directory is brainstorm_db. Every processed
file — raw continuous recordings, filtered data, bad channel annotations, ICA decompositions,
SSP projectors, epoched trials, averaged responses, source maps, and connectivity matrices —
is stored here as a MATLAB .mat struct. The entire computational history of a dataset lives
inside brainstorm_db.

**Common mistakes:**
- Placing brainstorm_db on a network share with a disk quota. Brainstorm writes many small and
  medium .mat files during processing (e.g., temporary epoch files during import). A quota
  reached mid-operation causes a process crash and leaves the database in a partially written
  state. [EXPERT NOTE: This is a particularly common failure mode in hospital IT environments
  where home directories are quota-limited. Always confirm free space before importing large
  SEEG recordings.]
- Placing brainstorm_db inside the brainstorm3 folder. A software update that deletes or
  overwrites brainstorm3 content will destroy the database.
- Using paths with spaces or accented characters. Brainstorm constructs file paths by string
  concatenation; spaces can break path parsing in MATLAB file I/O calls on Windows.
  [UNCERTAIN: whether all Brainstorm versions handle spaces gracefully on all platforms;
  the tutorial explicitly warns against special characters.]

**SEEG-specific notes:**
SEEG datasets from clinical centers typically arrive as multi-gigabyte files (Nihon Kohden
.eeg/.21e pairs, Micromed TRC, EDF+). The brainstorm_db drive must have several times the raw
data size in free space to accommodate raw file copies (.bst format), filtered intermediate
files, and source reconstruction outputs.

**Epilepsy connection:**
Long-term epilepsy monitoring data can span days to weeks per patient. A poorly planned
directory structure that fills disk space mid-import corrupts the database and requires full
re-import. For multi-patient epilepsy cohorts (e.g., 20-40 patients for a surgical outcome
study), total database size can reach hundreds of gigabytes. Plan storage before the first
subject is imported.

**Parameter tradeoffs:**
No numerical parameters in this step. The only tradeoff is drive selection: local SSD (fast
I/O, limited capacity) vs. network-attached storage (large capacity, slower I/O and quota
risk). For active processing, local SSD is strongly preferred; NAS is appropriate for archival.

---

### Step 2: Start Brainstorm and Accept License

**What is actually happening (signal perspective):**
Brainstorm initializes its plugin system, checks for MATLAB toolboxes, verifies OpenGL
rendering, and connects to the selected brainstorm_db. No signal processing occurs, but the
initialization confirms that all computational dependencies are available.

The startup log messages (version, OpenGL status, plugin status) are diagnostically important.
If a required plugin is not found or fails to load, downstream signal processing steps that
depend on it will fail silently or with cryptic errors rather than at the point of use.

**Common mistakes:**
- Ignoring startup warnings about missing toolboxes. Signal Processing Toolbox and Statistics
  Toolbox are used by core preprocessing functions (filtering, ICA). Running without them
  causes function-not-found errors during artifact cleaning.
- Selecting the wrong brainstorm_db at startup. If a user has multiple projects, pointing to
  the wrong database silently loads the wrong subjects, and any processing applied will modify
  the wrong dataset.

**SEEG-specific notes:**
[EXPERT NOTE: The FieldTrip and SPM plugins, if loaded, provide additional SEEG-relevant
functions (e.g., FieldTrip's automatic SEEG channel detection, SPM's source priors). These
are not initialized at startup by default; they must be explicitly enabled via the plugin
manager before being available in processing pipelines.]

**Epilepsy connection:**
Indirect at this step. The recovery command `brainstorm reset` (typed in MATLAB) reinitializes
preferences without touching brainstorm_db. This is the correct first response if a corrupted
preference file prevents Brainstorm from launching — a scenario that can arise after a crash
during a long processing run on epilepsy data.

---

### Step 3: Create a New Protocol

**What is actually happening (signal perspective):**
Protocol creation establishes two critical metadata decisions that will govern all subsequent
signal processing: (1) whether to use individual or template anatomy, and (2) how channel
files are shared across acquisition runs. Both choices directly affect the accuracy of any
spatial operation performed on the data — source reconstruction, dipole fitting, connectivity
analysis in source space.

**What is actually happening — anatomy choice:**
Individual anatomy (T1 MRI, cortical surface from FreeSurfer) enables accurate forward model
computation. The head model — whether BEM, overlapping spheres, or FEM — depends on realistic
head geometry. Using template anatomy (ICBM152) introduces a systematic anatomical registration
error that varies across subjects and brain regions. For scalp EEG source reconstruction,
[CITATION NEEDED: quantitative studies comparing localization error with template vs.
individual anatomy] this error can be 10-20 mm. For SEEG, where electrode positions are
localized from post-implant CT and co-registered to individual anatomy, template anatomy is
inappropriate: it would misplace the head model relative to actual electrode coordinates.

[EXPERT NOTE: For SEEG analysis, individual anatomy is not optional — it is a scientific
requirement. SEEG electrode contacts are implanted in patient-specific sulci and gyri that
do not align with any template. Using ICBM152 as the anatomy for a SEEG patient would
invalidate all source-to-anatomy spatial assignments.]

**What is actually happening — channel file policy:**
The channel file stores: sensor names, sensor types (EEG, MEG, SEEG, ECoG, ECG, EOG, EMG),
3D positions of each sensor/contact, and SSP projector operators computed for artifact
cleaning. The channel file policy determines whether one channel file is shared across all
runs (global), one per subject (shared across sessions), or one per acquisition run (the
safest default).

For MEG, head position changes between runs are common and each run may need its own head
position correction — hence one channel file per run is the default. For scalp EEG with a
cap placed once per session, positions are stable within a session and a per-subject channel
file is often acceptable. For SEEG, electrode positions are fixed by implanted hardware and
do not change; a per-subject channel file is both accurate and appropriate.

The critical signal processing implication: SSP projectors (for cardiac and ocular artifact
removal) are stored in the channel file. If the channel file is shared across runs but SSP
projectors were computed only for one run, the projectors will be applied to all runs — which
may or may not be appropriate depending on whether the artifact topography was stable.

**Common mistakes:**
- Selecting "global channel file" for a MEG study where the subject repositioned between runs.
  The global channel file will contain the head position from whichever run was imported first,
  and all subsequent runs will be spatially misregistered.
- Selecting "per-subject channel file" for a scalp EEG study where electrode caps were
  re-applied between sessions. If cap placement varied, sensor positions need to be
  re-digitized and stored separately per session.
- Using template anatomy (ICBM152) for SEEG patients because "the MRI hasn't been processed
  yet." This decision cannot be easily reversed; anatomy must be changed before the head model
  is computed, and changing anatomy invalidates all previously computed source reconstructions.

**SEEG-specific notes:**
SEEG channel files have a unique feature not present in scalp EEG or MEG: contacts are
grouped by depth electrode shaft (e.g., A1-A18 on electrode A, B1-B15 on electrode B). This
grouping information must be correctly encoded in the channel file for bipolar montage
computation to work correctly. Bipolar SEEG montage (A1-A2, A2-A3, ...) is the clinical
standard for interictal and ictal visual review, and it is computed from adjacent contact
pairs within the same shaft. If the channel naming convention does not follow the expected
pattern (letter + number), Brainstorm's automatic bipolar channel grouping may fail silently.

[EXPERT NOTE: Always verify SEEG channel naming immediately after import. The most common
clinical conventions are: single letter + number (A1, A2... for electrode A), two letters +
number (LA1, LA2... for left amygdala), or center name-specific codes. Brainstorm's
bipolar computation relies on alphabetical + numerical parsing of contact names.]

**Epilepsy connection:**
RESEARCH AND EDUCATION ONLY — NOT MEDICAL ADVICE. Epilepsy diagnosis and surgical decisions
must be made by qualified medical professionals.

For epilepsy research, the protocol anatomy setting determines whether the final source maps
can be meaningfully overlaid on patient-specific anatomy to identify putative seizure onset
zones. Inaccurate anatomy degrades spatial specificity and reduces the scientific value of
source reconstruction results. In multi-patient cohort studies (which are the basis for
surgery outcome research), using individual anatomy for each patient is required for
inter-patient spatial normalization to make sense.

**Parameter tradeoffs:**

| Parameter | Option A | Option B | Signal processing implication |
|---|---|---|---|
| Anatomy | Individual T1 | ICBM152 template | Individual: accurate head model; Template: ~10-20 mm localization error [APPROX] |
| Channel file | Per run | Per subject | Per run: correct if positions vary; Per subject: acceptable for stable EEG/SEEG caps |
| Channel file | Per subject | Global | Global: only safe if all subjects use identical sensor arrays |

---

### Step 4: Configure Backup Strategy

**What is actually happening (signal perspective):**
Brainstorm has no undo function at the signal processing level. Applying a filter, running ICA,
marking bad channels, or deleting epochs modifies the .mat files in brainstorm_db directly.
Some operations are reversible (bad channel marks can be toggled), but many are not (e.g.,
deleting a study node removes all associated files).

For EEG and SEEG preprocessing pipelines — which involve many sequential decisions (filter
parameters, ICA component selection, bad epoch rejection) that interact non-trivially — losing
processed intermediates means repeating potentially hours of expert review.

**Common mistakes:**
- Assuming Brainstorm will warn before destructive operations. Some delete operations proceed
  without confirmation dialogs.
- Backing up only the final processed data. Many research questions require returning to
  intermediate processing stages (e.g., re-examining raw data to validate an artifact decision).
  The full brainstorm_db should be backed up incrementally, preserving all intermediate states.
- Not backing up the raw data separately from brainstorm_db. If raw files are linked from
  their original location (not copied to database), brainstorm_db alone is not sufficient for
  full recovery.

**SEEG-specific notes:**
[EXPERT NOTE: SEEG datasets acquired during pre-surgical evaluation are often irreplaceable —
the implantation is removed after 2-4 weeks and the exact ictal patterns recorded cannot be
reproduced. Losing a SEEG dataset through storage failure without a backup is a permanent
loss of scientific data. Redundant backup (at minimum 2 copies on separate physical media) is
strongly recommended for clinical research datasets.]

**Epilepsy connection:**
Long-term epilepsy monitoring datasets (days of continuous recording) take many hours to
preprocess. A backup discipline from the start of the project protects this investment.

---

### Step 5: Configure Temporary Folder

**What is actually happening (signal perspective):**
The temporary folder is the staging area where Brainstorm writes intermediate files during
multi-step operations before assembling and moving them to their final locations in
brainstorm_db. The most space-intensive operations are:

1. Epoching long continuous recordings: Brainstorm reads the continuous file, extracts
   individual trial windows, and writes each trial as a separate .mat file. For a 4-hour
   SEEG recording with 256 channels at 2048 Hz, the raw data alone is approximately:
   4 hours x 3600 s/hr x 2048 samples/s x 256 channels x 4 bytes/float = ~30 GB.
   Epoching this file to extract 500 ictal/interictal epochs writes a proportional volume
   of .mat files through the tmp directory.

2. Source reconstruction: Forward model and inverse operator computation may generate large
   intermediate matrix files depending on the number of dipoles (cortical source points) and
   sensors.

3. Time-frequency decomposition: Morlet wavelet or multitaper spectrograms generate data
   volumes that are frequency_bins x time_bins x channels, which can exceed raw data size by
   an order of magnitude for broadband analyses.

**Common mistakes:**
- Leaving tmp on the system partition on Windows, which often has limited free space. A full
  system partition causes OS instability in addition to crashing Brainstorm.
- Not clearing tmp after a failed process. Brainstorm prompts to delete leftover tmp files at
  next startup, but only if the shutdown was clean. A power failure or OS crash may leave
  large orphaned files that silently consume disk space.

**SEEG-specific notes:**
SEEG datasets with high channel counts (128-256 contacts) sampled at 2048 Hz or higher for
HFO analysis generate substantially more tmp traffic than typical 64-channel scalp EEG
sampled at 256-512 Hz. The calculation above illustrates the scale difference. Configure
tmp on the largest and fastest available local drive.

[EXPERT NOTE: For HFO analysis specifically (ripples 80-250 Hz, fast ripples 250-500 Hz),
SEEG recordings are often acquired at 2048 Hz or higher to satisfy the Nyquist criterion
for the highest frequency of interest (minimum 2x the highest frequency, so 1000 Hz minimum
for fast ripples at 500 Hz). At 2048 Hz, 256-channel SEEG data occupies approximately 2 GB
per hour of recording. A one-week monitoring period represents ~336 GB of raw data.
Temporary files generated during processing add significantly to this figure.]

**Epilepsy connection:**
RESEARCH AND EDUCATION ONLY — NOT MEDICAL ADVICE. HFO analysis for surgical planning is
investigational and requires specialist interpretation.

The practical tmp space requirement scales directly with the ambition of the analysis.
Basic interictal spike analysis on short segments requires modest tmp space. Full HFO
characterization across days of continuous SEEG recording requires terabyte-class tmp storage.
This infrastructure decision must be made before data import begins.

**Parameter tradeoffs:**
- Default ($HOME/.brainstorm/tmp/): safe, always available, may be on quota-limited or slow
  network filesystem.
- Custom local path: requires manual configuration but provides control over speed and
  capacity.
- No single "correct" value; the right choice depends on recording duration, channel count,
  and sampling rate.

---

### Step 6: Move or Export a Protocol

**What is actually happening (signal perspective):**
Brainstorm's .mat database files contain absolute path references to raw data files. Simply
copying brainstorm_db to a new location breaks these internal references; Brainstorm's export
and load workflow updates the path structure correctly. This is not merely an administrative
concern: if path references are broken, the raw data link is severed and Brainstorm will
display "file not found" errors when trying to display or reprocess continuous recordings.

For EEG and SEEG, the raw data link is particularly important because many operations
(viewing raw recordings, re-epoching, recomputing SSP projectors from raw data) require
access to the original continuous file. If the raw file is not embedded in the database
(i.e., the .bst copy was not made), a broken path reference means the raw data is inaccessible
even if the file physically exists — only the path record is wrong.

**Common mistakes:**
- Sending a collaborator only the brainstorm_db folder without the raw files, assuming the
  epoched data contains everything needed. If the collaborator needs to re-run any step that
  requires the continuous raw recording (re-epoching, artifact review, SSP recomputation),
  they cannot do so.
- Using the zip export for databases larger than a few GB. The zip creation may time out or
  run out of tmp space. The tutorial explicitly recommends the "copy folder + load from
  folder" approach for large databases.
- Forgetting to anonymize before export. SEEG and EEG files from clinical acquisitions
  typically embed patient name, date of birth, and recording date in file headers (EDF+
  header, Nihon Kohden patient info fields). De-identification must occur before sharing.

**SEEG-specific notes:**
[EXPERT NOTE: Anonymization of SEEG data for research sharing is a non-trivial task. Patient
identity information may be present in: (1) the raw file header, (2) the Brainstorm channel
file (if patient name was used as a channel file label), (3) the subject folder name in
brainstorm_db, and (4) any report files generated during processing. A complete
de-identification pipeline should address all four. This is outside the scope of Brainstorm
itself and must be handled before data entry into the research database. [UNCERTAIN: whether
Brainstorm has a built-in anonymization workflow; none was identified in this tutorial.]]

**Epilepsy connection:**
Multisite epilepsy research consortia (e.g., those building normative HFO databases or
surgical outcome prediction models) require reliable data portability. The protocol
portability features described in this step are the mechanism that enables raw + processed
data to move between institutions while preserving all preprocessing decisions.

---

## Key Signal Processing Concepts Introduced

**Channel file:**
The channel file is the Brainstorm representation of sensor geometry and type. For scalp EEG,
it stores 3D electrode positions (typically digitized with a Polhemus system or derived from
a standard template like the 10-20 system). For SEEG, it stores the 3D coordinates of each
depth electrode contact, derived from post-implant CT co-registered to the pre-implant MRI.
The channel file is also the container for SSP projectors — linear operators that project data
away from artifact topographies. The accuracy of the channel file directly determines the
accuracy of source reconstruction and, for SEEG, the anatomical labeling of recorded activity.

**SSP projector:**
Signal Space Projection operates by computing the principal topographic pattern of an artifact
(e.g., cardiac artifact across all scalp EEG channels), constructing a projection operator that
removes that component, and storing the operator in the channel file. When applied, every
sample of data is projected into a subspace orthogonal to the artifact topography. For
epilepsy EEG data, the risk is that an interictal spike topography may overlap with an ocular
artifact topography — particularly for frontal lobe spikes, which produce frontal channel
deflections similar in distribution to eye blink artifacts. SSP computed on data contaminated
by spikes may inadvertently project out epileptiform activity. Always compute SSP from
artifact-rich but spike-free segments when possible, and inspect the projector topography
before applying.

**Default anatomy (ICBM152):**
The ICBM152 is a 152-subject average T1 MRI in MNI space, with an associated cortical surface
model. It is used when no individual MRI is available. For scalp EEG studies without
individual anatomy, ICBM152 provides a reasonable but imprecise head model. For SEEG, its
use is scientifically inappropriate because depth electrode coordinates are implant-specific
and cannot be meaningfully mapped to a population-average brain surface. [EXPERT NOTE: Several
studies have quantified EEG source localization error when using template vs. individual
anatomy; errors of 1-2 cm are common, with larger errors near sulcal regions and in children
whose head geometry deviates more from the adult ICBM152 template. [CITATION NEEDED for
specific quantitative comparison studies.]]

**Auditory oddball paradigm (tutorial dataset context):**
The tutorial MEG dataset uses an auditory oddball design (standard tones vs. deviant tones).
This is a well-characterized paradigm for eliciting the mismatch negativity (MMN) and auditory
evoked potentials (AEPs). From a signal processing standpoint, this paradigm produces
time-locked responses that are extracted by epoching and trial averaging. The signal-to-noise
improvement from averaging scales as the square root of the number of trials (sqrt(N)), so
more repetitions of the deviant tone improve response detection. This statistical principle
is the same whether applied to auditory MEG, scalp EEG auditory responses, or interictal
spike-triggered averages in SEEG.

---

## Pitfalls Specific to Epilepsy Datasets

- **Individual anatomy is required for SEEG.** Using ICBM152 template anatomy with SEEG
  electrode coordinates from a specific patient produces spatially meaningless source
  assignments. This error will propagate silently through all downstream analyses.

- **Channel file naming conventions for SEEG must be verified before bipolar montage
  computation.** Clinical SEEG systems export contacts with center-specific naming schemes
  that may not parse correctly into Brainstorm's letter+number grouping logic.

- **Disk space planning must precede data import.** SEEG recordings at HFO-capable sampling
  rates (2048 Hz+) are large; the tmp folder and brainstorm_db drive must be provisioned
  accordingly before the first import operation.

- **Backup strategy is especially critical for SEEG data.** Clinical SEEG recordings are
  irreplaceable after electrode removal. Loss of data through storage failure without backup
  is a permanent scientific loss.

- **SSP projectors computed from data containing ictal activity may remove seizure signals.**
  For epilepsy data, artifact projectors should be computed from carefully selected
  seizure-free and spike-sparse segments.

- **De-identification before data sharing is a legal and ethical requirement.** EEG and SEEG
  files from clinical monitoring embed patient-identifying information in file headers.
  Brainstorm's export function does not automatically anonymize this information.
  [CONTENT GAP: No guidance in this tutorial on anonymization workflows for clinical EEG/SEEG.]

- **Protocol-level settings cannot be changed without re-importing all data.** The anatomy
  and channel file policy selected at protocol creation are applied to all subjects.
  Choosing incorrectly (e.g., template anatomy for a patient who has an MRI) means either
  accepting the error or deleting and re-importing all subjects.

---

## Expert Notes on Brainstorm Implementation

- The .bst file format (created by "Copy raw files to database") is a Brainstorm-proprietary
  copy of the raw recording stored inside brainstorm_db. Its advantage is self-contained
  portability; its disadvantage is doubled disk usage (original + .bst copy). For large SEEG
  datasets, this tradeoff must be considered explicitly.

- The brainstorm_db/.brainstorm/tmp/ path is distinct from $HOME/.brainstorm/tmp/. The latter
  is the user preferences and temp folder; it is different from the database itself. Users
  sometimes confuse these two "brainstorm" directories. The program directory (brainstorm3),
  the database (brainstorm_db), and the preferences ($HOME/.brainstorm) are three separate
  trees that must remain separate.

- Brainstorm's database explorer (the GUI tree) and the actual filesystem are kept in sync by
  the GUI. Manual filesystem operations (copying, renaming, deleting brainstorm_db folders
  outside Brainstorm) will desynchronize the explorer from disk. The "Reload" function
  re-reads the filesystem to reconcile discrepancies.

- [CONTENT GAP: No explicit instructions in this tutorial on how to handle BIDS-format
  (Brain Imaging Data Structure) datasets at the protocol level. BIDS is an increasingly
  common standard for sharing EEG and SEEG datasets; Brainstorm's BIDS importer exists
  but is not covered here.]

- [CONTENT GAP: No guidance on recommended protocol naming conventions for multi-session
  epilepsy studies (e.g., how to handle pre- and post-surgical recordings for the same
  patient within the same protocol).]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All HFO analysis discussion is in a research and investigational context only.
