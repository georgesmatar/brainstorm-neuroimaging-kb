# Tutorial 1 — Create a New Protocol

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
**Medical Disclaimer:** This content is for research and education only. No output constitutes medical advice.
**Extraction Quality:** full

## Steps

### Step 1: Set up Brainstorm directory structure
- **What:** Create three separate directories: brainstorm3 (program), brainstorm_db (database), .brainstorm (user prefs).
- **Why:** Separating program, database, and user files prevents data loss during software updates.
- **Input:** File system directories; no neuroimaging data yet.
- **Output:** Configured directory structure ready for Brainstorm startup.
- **Key Parameters:** Program dir: `Documents/brainstorm3`; DB dir: `Documents/brainstorm_db`.
- **Common Mistakes:** Paths with special characters or spaces cause startup errors; placing original data inside brainstorm_db breaks GUI management.
- **Clinical Relevance:** Indirect — foundational setup required before any epilepsy data analysis.
- **Mathematical Basis:** N/A — UI configuration step.
- **Limitations:** Networked file systems with quotas may require local drive redirection.
- **Related Concepts:** brainstorm_db, brainstorm3, .brainstorm

### Step 2: Start Brainstorm and accept license
- **What:** Launch Brainstorm from Matlab or compiled executable, accept license, select database directory.
- **Why:** License acceptance and database selection are required one-time initialization steps.
- **Common Mistakes:** Overlapping brainstorm_db and brainstorm3 paths causes conflicts; `brainstorm reset` reinitializes.
- **Verify:** Main interface window appears without error dialogs.

### Step 3: Create a new protocol
- **What:** Create protocol named TutorialIntroduction via File > New protocol, setting anatomy and channel file options.
- **Why:** Protocol is the top-level organizational container; its settings determine MRI and sensor data handling for all subjects.
- **Key Parameters:** Default anatomy: "No, use individual anatomy"; Default channel file: "No, use one channel file per acquisition run".
- **Common Mistakes:** Choosing 'one channel file per subject' when head positions vary between runs causes sensor registration errors.
- **Epilepsy:** Protocol-level settings directly affect SEEG/EEG channel grouping and source reconstruction.

### Step 4: Configure backup strategy
- **What:** Set up automated daily or weekly backup of brainstorm_db.
- **Why:** Brainstorm has no undo; software bugs and accidental deletions can irreversibly destroy months of data.
- **Common Mistakes:** No backup means any corruption is permanent.

### Step 5: Configure temporary folder
- **What:** Optionally redirect $HOME/.brainstorm/tmp/ to a local disk via File > Edit preferences.
- **Why:** Some processes create large temporary files; insufficient space causes crashes.
- **Epilepsy:** Large SEEG datasets require careful tmp space management.

### Step 6: Move or export a protocol
- **What:** Export a protocol as zip or copy to new location via File > Export protocol.
- **Why:** Internal paths must be updated; manual file copying breaks Brainstorm references.
- **Common Mistakes:** Manually copying folders breaks internal path references; zips crash for databases larger than a few GB.

## Key Concepts

| Term | Definition |
|---|---|
| Protocol | Brainstorm organizational unit grouping subjects' datasets and analyses |
| Subject | Participant within a protocol, containing anatomy and functional data |
| brainstorm_db | Database directory managed exclusively by Brainstorm |
| brainstorm3 | Program directory containing Matlab scripts and binaries |
| .brainstorm | Hidden user directory storing preferences, plugins, reports |
| Default anatomy | ICBM152 MNI template used when no individual MRI is available |
| Channel file | Database file defining sensor types, names, and positions |
| SSP projector | Signal Space Projection operator stored in channel file |

## Parameters

| Parameter | Value | Notes |
|---|---|---|
| Default anatomy | No, use individual anatomy | Protocol-level default for all subjects |
| Default channel file | No, use one channel file per acquisition run | Per-run recommended for MEG |

## Menu Paths

- File > New protocol
- File > Edit preferences
- File > Export protocol > Copy raw files to database
- File > Export protocol > Export as zip file
- File > Load protocol > Load from zip file
- File > Load protocol > Load from folder
- File > Delete protocol > Only detach from database
- Right-click subject > File > Export subject

## Clinical Connections

- Protocol organization mirrors clinical study design; each subject's anatomy/functional pairing supports patient-level analysis
- SEEG electrode grouping in channel files is a clinical-facing feature configured at protocol level
- Data portability (zip export) enables sharing of de-identified research datasets for multisite epilepsy studies

## Mathematical Concepts

No mathematical operations performed in this tutorial; all steps are organizational/configuration.

## Content Gaps

- [CONTENT GAP: No explicit instructions on handling BIDS-format datasets at the protocol level]
- [CONTENT GAP: No guidance on recommended protocol naming conventions for multi-session epilepsy studies]
