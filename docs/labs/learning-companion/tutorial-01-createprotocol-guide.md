# Tutorial 1: Create a New Protocol — Practical Guide

> **Difficulty level:** Beginner
> **Estimated time:** 30–45 minutes
> **Prerequisites:** Brainstorm installed (see https://neuroimage.usc.edu/brainstorm/Installation); Matlab installed or access to the compiled Brainstorm executable; basic familiarity with navigating folders on your operating system
> **Source:** [Brainstorm Tutorial 1 — Create a New Protocol](https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol)
> **Medical note:** This guide is for research and education only. Not medical advice. No output from this workflow constitutes a clinical recommendation.

---

## What You Will Accomplish

By the end of this tutorial you will have a working Brainstorm installation with three correctly
separated directories (program files, database, and user preferences), a new protocol named
TutorialIntroduction visible in the Brainstorm database explorer, and a clearly understood
strategy for backing up and moving your data. Nothing is analyzed yet — but the entire
infrastructure that every future analysis depends on will be in place and correctly configured.

## Why This Matters

Every neuroimaging analysis you will ever run in Brainstorm lives inside a structure called a
protocol. The protocol holds your subjects, their anatomy, their recordings, and every
processed result you produce from those recordings. The two decisions you make when creating a
protocol — whether subjects use individual MRI anatomy or a population template, and how sensor
geometry files are shared across recording sessions — propagate through every downstream
operation. Change them incorrectly and you may need to delete all your subjects and re-import
everything from scratch. Getting this right at the start is not an administrative formality; it
is the first scientific decision of your project.

In epilepsy research specifically, a single protocol may eventually hold dozens of patients,
each with weeks of continuous intracranial recordings, individual MRI and CT scans, and
multiple analysis stages. The organizational choices made in this tutorial determine whether
that dataset will be reproducible, shareable, and auditable — or a tangle of mismatched
files that cannot be pooled across centers.

## Before You Start

**You need to have completed:**
- [ ] Brainstorm installation (https://neuroimage.usc.edu/brainstorm/Installation)
- [ ] Matlab installation, OR downloaded the compiled Brainstorm standalone executable

**Key Terms** _(defined here so you do not need to stop and look them up)_

| Term | Plain-language definition |
|---|---|
| Protocol | The top-level organizational container in Brainstorm, grouping one or more subjects and all their analyses — analogous to a single experiment or study. |
| Subject | A participant within a protocol. Each subject has an anatomy folder (MRI and surfaces) and a functional data folder (EEG/MEG recordings and results). |
| brainstorm_db | The Brainstorm database directory. Every processed file — raw recordings, filtered data, source maps, connectivity matrices — is stored here as a .mat file. Brainstorm manages this folder; you should never move or rename files inside it manually. |
| brainstorm3 | The Brainstorm program directory containing Matlab scripts and compiled code. Contains no user data. |
| .brainstorm | A hidden folder in your home directory created at first startup. Stores user preferences, plugins, and the temporary folder path. |
| Default anatomy | The ICBM152 template — an MRI averaged from 152 healthy adults by the Montreal Neurological Institute, used when no individual MRI scan is available. |
| ICBM152 | The specific population-average MRI template used as Brainstorm's default anatomy, registered to MNI standard coordinate space. |
| Channel file | A database file that records sensor names, types, and 3D positions for a recording run. For intracranial SEEG, it also stores depth electrode contact coordinates after CT-MRI co-registration. |
| SSP projector | Signal Space Projection — a mathematical operator stored in the channel file that removes a specific artifact pattern (such as cardiac interference) from all data in that run. |
| Sub-folder | A single level of organizational folder inside a subject's functional data, representing one recording session or experimental condition. |
| CTF MEG system | The MEG recording system used for the tutorial demonstration dataset — 275 sensors manufactured by CTF Systems Inc. The concepts in this tutorial apply equally to EEG and SEEG. |
| Auditory oddball paradigm | The experimental design used in the tutorial dataset: frequent standard tones and rare deviant tones are played, producing brain responses that are later analyzed. |
| Temporary folder | A staging directory ($HOME/.brainstorm/tmp/ by default) where Brainstorm writes intermediate files during processing, before moving them into the database. |

---

## Step-by-Step Instructions

---

### Step 1: Create Your Three Directories

**What you are doing:** Creating three separate folders on your computer — one for the Brainstorm program, one for your data, and one that Brainstorm will manage automatically for your preferences.

**Why:** Keeping program files, data files, and preference files separate prevents a software update from accidentally overwriting your processed data, and makes it straightforward to move your entire database to a new computer later.

**Instructions:**

1. On your computer, create the following two folders. The third (`.brainstorm`) will be created automatically by Brainstorm at startup.
   - _Program folder:_ `Documents/brainstorm3` (Windows: `Documents\brainstorm3`)
   - _Database folder:_ `Documents/brainstorm_db` (Windows: `Documents\brainstorm_db`)

2. Verify these two rules before continuing:
   - The database folder (`brainstorm_db`) must **not** be inside the program folder (`brainstorm3`), and vice versa.
   - Neither path should contain spaces, accented letters, or special characters such as `&`, `(`, `)`, or `#`. Brainstorm builds file paths by joining strings, and special characters cause file-not-found errors on Windows in particular.

3. Do **not** place your raw original data files inside `brainstorm_db`. Keep original recordings in their own location outside Brainstorm's database. Brainstorm will link to them or import copies, but the originals belong in a separate, independently backed-up location.

**What you should see:** Two folders exist on your filesystem at paths without spaces or special characters. No Brainstorm files are inside them yet.

> **Common mistake:** Placing `brainstorm_db` on a network share that has a disk quota. Brainstorm writes many small .mat files during processing. If the quota is reached mid-operation the process crashes and leaves the database in a partially written, potentially corrupt state. This is especially common in hospital IT environments. Use a local drive for active processing; use network storage only for archival.

> **Common mistake (for SEEG researchers specifically):** Not accounting for data volume before choosing a drive. A single patient's SEEG monitoring at 2048 Hz across 150 channels for one week generates approximately 300 GB of raw data. Processed derivatives, temporary files, and source reconstruction outputs add substantially more. Plan your storage before importing the first subject.

> **Verify your work:** Both `brainstorm3` and `brainstorm_db` folders exist, are on a local drive with sufficient free space, and their paths contain no spaces or special characters.

---

### Step 2: Start Brainstorm and Accept the License

**What you are doing:** Launching Brainstorm for the first time, accepting the license agreement, and pointing it to your database folder.

**Why:** The database path you select here is saved to your user preferences and remembered at every future startup. Choosing the wrong path silently loads the wrong database, meaning any processing you do will affect the wrong dataset.

**Instructions:**

1. In Matlab, navigate to your `brainstorm3` folder and run:
   ```
   brainstorm
   ```
   If you are using the compiled (standalone) version, launch the Brainstorm application directly.

2. On first launch, a license agreement dialog appears. Read it and accept to continue.

3. A folder selection dialog appears asking you to choose your database directory. Navigate to and select your `brainstorm_db` folder. This selection is saved permanently in your `.brainstorm` preferences folder.

4. Brainstorm's main interface window appears. Read the startup messages in the Matlab console — they report the Brainstorm version, OpenGL rendering status, and the loading status of any plugins.

**What you should see:** The Brainstorm main interface window opens. The console shows a version number, confirms OpenGL is working, and lists no error messages. No error dialogs appear.

> **Common mistake:** Ignoring startup warnings about missing Matlab toolboxes. The Signal Processing Toolbox and Statistics Toolbox are used by core preprocessing functions including filtering and artifact cleaning. Running Brainstorm without them causes confusing function-not-found errors later — not at startup, but in the middle of an analysis step.

> **Common mistake:** If Brainstorm fails to start due to a corrupted preference file (which can happen after a crash during a long processing run), type `brainstorm reset` in the Matlab command window. This reinitializes your preferences without touching your database.

> **Verify your work:** The Brainstorm interface window is open. The Matlab console shows the startup log with no errors. No dialog boxes are waiting for your input.

---

### Step 3: Create a New Protocol

**What you are doing:** Creating a named protocol container (TutorialIntroduction) and choosing two critical settings that govern how all subjects in this protocol handle anatomy and sensor files.

**Why:** The protocol is the root of your entire analysis. The two settings you choose here — anatomy policy and channel file policy — cannot be easily changed after subjects are added. They determine whether source reconstruction will be anatomically accurate, and whether artifact cleaning will be applied correctly across recording sessions.

**Instructions:**

1. In the Brainstorm menu, go to `File > New protocol`.

2. In the dialog that appears, enter the protocol name: `TutorialIntroduction`

3. You will be asked two questions. Set them as follows:

   **Question 1: Default anatomy**
   - _Parameter:_ Set **Default anatomy** to `No, use individual anatomy`
   - This means each subject will use their own MRI scan, not the population template.
   - Choose `Yes, use default anatomy (ICBM152)` only for studies where no individual MRI scans are available and spatial precision is not a priority.

   **Question 2: Default channel file**
   - _Parameter:_ Set **Default channel file** to `No, use one channel file per acquisition run`
   - This means each recording session gets its own sensor geometry file.
   - This is the safest default for all modalities.

4. Click OK. Brainstorm creates the protocol folder structure inside `brainstorm_db`.

**Understanding your channel file choice in more detail:**

The channel file is not just a list of sensor names — it also stores SSP projectors (the artifact-cleaning operators) computed for that specific recording. The three options have different consequences:

| Policy | Safe for | Caution |
|---|---|---|
| One file per run (recommended) | MEG, EEG, SEEG | None — this is the safest choice |
| One file per subject | EEG with stable electrode placement across sessions | Do not use if electrode positions change between sessions |
| One global file for all subjects | Only if every subject uses an identical sensor array | Never use for SEEG (each patient has a unique implantation) |

**What you should see:** The protocol `TutorialIntroduction` appears as the top node in the Brainstorm database explorer panel. Under the Anatomy view, you see a `Default anatomy` node showing the ICBM152 template. The functional data view is empty — no subjects or recordings yet.

> **Common mistake:** Choosing `Yes, use default anatomy (ICBM152)` for a study where subjects do have individual MRI scans. If you later import individual MRI for a subject, the protocol default does not automatically update previously created subjects — you must manually verify each subject's anatomy setting. Starting with individual anatomy avoids this bookkeeping problem entirely.

> **Common mistake (SEEG-specific):** Choosing the global channel file policy for a multi-patient SEEG study. Every SEEG patient has a unique electrode implantation with contacts in different anatomical locations. A global channel file shared across patients would assign one patient's electrode positions to another patient's data — making all spatial analysis meaningless. Always use per-run or per-subject for SEEG.

> **Verify your work:** In the Brainstorm database explorer, `TutorialIntroduction` appears as the active protocol. Click the Anatomy tab — you should see `Default anatomy (ICBM152)`. Click the Functional data tab — it should be empty. If the protocol does not appear, go to `File > Load protocol > Load from folder` and navigate to `brainstorm_db/TutorialIntroduction`.

---

### Step 4: Set Up a Backup Strategy

**What you are doing:** Establishing a systematic, automated backup of your `brainstorm_db` folder before you import any data.

**Why:** Brainstorm has no undo button. Applying a filter, deleting a study, or running ICA modifies the .mat files in `brainstorm_db` directly and many of these operations cannot be reversed. For epilepsy datasets — where intracranial recordings come from clinical procedures that carry real patient risk and cannot be repeated — losing processed data without a backup is a permanent scientific loss.

**Instructions:**

1. Brainstorm itself does not include a backup tool. Use your operating system's backup software or a third-party tool (e.g., Windows Backup, Time Machine on macOS, rsync on Linux).

2. Configure **automated** backups — not manual ones. Choose a schedule:
   - _Daily incremental backup_ (backs up only files that changed since yesterday) — recommended during active processing.
   - _Weekly full backup_ — sufficient for archival periods between active analysis.

3. Your backup must include:
   - The entire `brainstorm_db` folder (all processed derivatives live here).
   - Your original raw recording files in their separate storage location (these are not automatically inside `brainstorm_db` unless you used "Copy raw files to database").

4. Confirm the backup destination is on a physically separate drive or offsite location (not the same hard drive as `brainstorm_db`).

5. Test the backup by verifying that a file backed up yesterday is retrievable today, before you trust the system with real data.

**What you should see:** Your backup software shows a scheduled task or job targeting `brainstorm_db`. A test restore confirms files are intact.

> **Common mistake:** Backing up only the final processed results and not intermediate stages. Preprocessing involves many expert decisions (filter parameters, ICA component selection, bad epoch rejection) that interact in non-obvious ways. If you need to revisit a decision made early in the pipeline, you must have intermediate-stage backups to return to — not just the final source maps.

> **Common mistake:** Assuming that because `brainstorm_db` is on a server, it is backed up. Many institutional servers are not backed up automatically, or their backup retention window is shorter than a multi-year research project. Verify with your IT department.

> **Verify your work:** Your backup system is configured, scheduled, and has completed at least one test backup. You can retrieve a test file from the backup. The backup is on a separate physical medium from `brainstorm_db`.

---

### Step 5: Configure the Temporary Folder

**What you are doing:** Optionally redirecting Brainstorm's temporary processing folder from its default location (inside your home directory) to a drive with more storage space.

**Why:** Some operations — particularly importing large recordings and performing source reconstruction — write large intermediate files to the temporary folder before moving results into the database. If the temporary folder runs out of space, the operation crashes partway through, leaving the database in an inconsistent state.

**Instructions:**

1. In the Brainstorm menu, go to `File > Edit preferences`.

2. Locate the **Temporary folder** field. The default value is `$HOME/.brainstorm/tmp/` (on Windows: `C:\Users\YourName\.brainstorm\tmp\`).

3. If you are on a system where your home directory has a disk quota, or if the home directory drive has limited free space, click the folder icon next to this field and select a path on a larger local drive.

4. Click Save to apply.

5. At next Brainstorm startup, if leftover files from a previous crashed operation are found in the tmp folder, Brainstorm will offer to delete them. Accept this offer — orphaned tmp files consume space without serving any purpose.

**When you must change the default tmp path:**
- You are working on an institutional compute cluster where home directories are quota-limited (often 10-50 GB).
- You are processing high-density SEEG data (128-256 channels at 2048 Hz). A 4-hour recording at these parameters produces approximately 30 GB of raw data; epoching it generates proportional temporary file volume.
- You are running time-frequency analyses across long recordings, which generate data volumes that can exceed the raw recording size by an order of magnitude.

**What you should see:** The preferences dialog shows the updated temporary folder path. The target drive has adequate free space (at minimum several times your largest expected recording file size, as a rough guide).

> **Common mistake:** Leaving the tmp folder on the Windows system partition (usually C:\). Windows system partitions are often small or nearly full. A full system partition causes the operating system itself to become unstable, not just Brainstorm.

> **Common mistake:** Not knowing your tmp folder is the problem when a process crashes. If Brainstorm crashes during import or epoching with a disk-full error, the tmp folder is the first place to check — and clearing it may recover several gigabytes.

> **Verify your work:** `File > Edit preferences` shows the tmp folder path pointing to a drive with sufficient free space. You can create and delete a test file at that path to confirm write permissions.

---

### Step 6: Learn to Move or Export a Protocol

**What you are doing:** Understanding how to correctly share a protocol with a collaborator or move it to a new computer, using Brainstorm's built-in export tools rather than manual file copying.

**Why:** Brainstorm's .mat database files contain internal path references to raw data files. Simply copying the `brainstorm_db` folder using Windows Explorer or Finder breaks these references, causing Brainstorm to display "file not found" errors when you try to view or reprocess raw recordings. The export and load workflow updates path references correctly.

**Instructions — exporting a protocol:**

1. In Brainstorm, go to `File > Export protocol`.

2. Two options are available:
   - `Copy raw files to database`: Creates embedded `.bst` copies of all raw recording files inside `brainstorm_db`, making the protocol self-contained but doubling disk usage.
   - `Export as zip file`: Packages the protocol into a single `.zip` archive.

3. Choose the option appropriate for your use case. For sharing with collaborators, the self-contained copy (raw files embedded) is the safest choice. For databases larger than a few gigabytes, the zip approach may be too slow or fail — in that case, use the manual folder copy approach described below.

**Instructions — manual folder copy for large databases:**

1. Close Brainstorm on the source machine.
2. Copy the entire protocol folder (e.g., `brainstorm_db/TutorialIntroduction/`) to the destination machine using any file transfer tool.
3. On the destination machine, open Brainstorm and go to `File > Load protocol > Load from folder`.
4. Navigate to the copied protocol folder and select it. Brainstorm updates internal path references automatically.

**Instructions — loading a shared protocol:**

1. Go to `File > Load protocol > Load from zip file` (if you received a zip archive) or `File > Load protocol > Load from folder` (if you received a folder copy).
2. Navigate to the file or folder and confirm. The protocol appears in the database explorer.

**What you should see:** The imported protocol appears in the database explorer with all subjects, anatomy, and functional data intact. No "file not found" error dialogs appear.

> **Common mistake:** Sending a collaborator the `brainstorm_db` folder without the raw recordings, assuming the processed data is sufficient. If the collaborator needs to re-epoch, re-run artifact rejection, or recompute SSP projectors from the continuous recording, they cannot do so without access to the original raw file. Use "Copy raw files to database" before sharing, or transfer raw files separately.

> **Common mistake (SEEG-specific):** Forgetting to de-identify before export. SEEG and EEG files acquired in clinical settings embed patient name, date of birth, and recording date in the file header (EDF+, Nihon Kohden, BrainVision formats all do this). Brainstorm's export function does not strip this information. De-identification must be performed on the source files before they are imported into Brainstorm and before any export for sharing. Additionally, make sure the subject folder name in `brainstorm_db` uses a coded study ID, not a patient name.

> **Verify your work:** On the destination machine (or after a simulated re-import), the protocol appears in the database explorer with all subjects and studies visible. Open one recording to confirm the raw data link is intact and the file displays correctly.

---

## Checkpoint: You Have Completed This Tutorial

After completing all steps, you should have:
- [ ] A `brainstorm3` program folder and a `brainstorm_db` database folder, both on a local drive, with paths containing no spaces or special characters
- [ ] Brainstorm launching successfully with no error dialogs, showing the startup log in the Matlab console
- [ ] A protocol named `TutorialIntroduction` visible in the Brainstorm database explorer, configured with individual anatomy and one channel file per acquisition run
- [ ] An automated backup system scheduled and tested, targeting the full `brainstorm_db` folder and your raw data location
- [ ] The temporary folder confirmed to have adequate disk space for your expected data volumes
- [ ] An understanding of how to export and re-import a protocol using Brainstorm's File menu, not manual file copying

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol) and compare step-by-step. The most common issue in this tutorial is launching Brainstorm before setting up the two directories, causing the database to be created in an unintended location. If this has happened, use `brainstorm reset` in Matlab to reset preferences, then relaunch and select the correct `brainstorm_db` path.

---

## How This Connects to Epilepsy Research

Every step in the pre-surgical evaluation of a drug-resistant epilepsy patient — from reviewing scalp EEG for interictal spike localization in Phase I, to analyzing SEEG depth recordings for seizure onset zone identification in Phase II, to comparing surgical resection with network connectivity maps in outcome research — depends on data that is correctly organized, attributed to the right patient, and reproducibly processable. The protocol structure you set up in this tutorial is the container for all of that work. The anatomy setting you choose here (individual vs. template) determines whether source reconstruction can accurately map recorded activity to a specific sulcus in a specific patient's brain — the kind of spatial precision that matters when the question is whether to resect hippocampus, temporal neocortex, or a subtle focal cortical dysplasia lesion. The channel file policy determines whether SEEG electrode coordinates — representing an implantation that carries real procedural risk for the patient — are correctly preserved across every analysis that uses them. Getting the protocol right is not a preliminary exercise; it is the first analytical decision of a research project that may eventually contribute to understanding which patients benefit from surgery and why.

---

## What Comes Next

Tutorial 2 — **Import Anatomy** builds on the protocol you created here by importing a subject's individual T1 MRI, running FreeSurfer surface reconstruction, and populating the anatomy folder that will support all subsequent source reconstruction and SEEG electrode localization.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 1 — Create a New Protocol](https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol)_
