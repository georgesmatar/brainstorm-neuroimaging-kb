---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
tutorial_number: 1
tutorial_slug: createprotocol
fetched_at: 2026-05-04T00:00:00
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/DatasetIntroduction
    text: Introduction dataset
  - url: https://neuroimage.usc.edu/brainstorm/Installation
    text: Installation
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting#Temporary_files
    text: Scripting tutorial
extraction_quality: complete
extraction_notes: All sections extracted. Authors and last-edited date preserved.
---

# Tutorial 1: Create a new protocol

## Contents

1. How to read these tutorials
2. Presentation of the experiment
3. Brainstorm folders
4. Starting Brainstorm for the first time
5. Main interface window
6. The text is too small
7. Database structure
8. Database files
9. Create your first protocol
10. Protocol exploration
11. Set up a backup
12. Changing the temporary folder
13. Summary
14. Roadmap
15. Moving a database

## How to read these tutorials

The introduction tutorials guide users through Brainstorm features using the same example dataset. "The results of one section are most of the time used in the following section", so sequential reading is essential.

Sections marked **[Advanced]** contain optional details that can be skipped initially.

The authors recommend following tutorials "with the data we provide" before analyzing personal recordings. Users should expect "minor differences" between screenshots and their own results due to ongoing software improvements.

For EEG or intracranial recordings, the MEG-based tutorials remain applicable since "Most of the practical aspects of the data manipulation is very similar in EEG and MEG."

## Presentation of the experiment

The introduction tutorials use a simple auditory oddball experiment:

- One subject, two acquisition runs of 6 minutes each
- Binaural stimulation with intra-aural earphones
- Each run: 200 regular beeps and 40 deviant beeps
- CTF MEG system with 275 axial gradiometers
- 1.5T MRI processed with FreeSurfer 5.3

"Full dataset description available on this page: [Introduction dataset](https://neuroimage.usc.edu/brainstorm/DatasetIntroduction)."

## Brainstorm folders

Brainstorm requires different directories:

### 1. Program directory: "brainstorm3"

- Contains all program files: Matlab scripts, compiled binaries, templates
- No user data included
- Can be deleted and replaced without affecting data
- Recommended locations:
  - **Windows**: Documents\brainstorm3
  - **Linux**: /home/username/brainstorm3
  - **MacOS**: Documents/brainstorm3

### 2. Database directory: "brainstorm_db"

- User-created folder
- Contains all Brainstorm database files
- Managed by application—do not manually move, delete, or add files
- Recommended locations:
  - **Windows**: Documents\brainstorm_db
  - **Linux**: /home/username/brainstorm_db
  - **MacOS**: Documents/brainstorm_db

### 3. User directory: ".brainstorm"

- Created at Brainstorm startup
- Typical locations:
  - **Windows**: C:\Users\username\.brainstorm
  - **Linux**: /home/username/.brainstorm
  - **MacOS**: /Users/username/.brainstorm

Contains:
- **brainstorm.mat**: User preferences
- **defaults/**: Anatomy templates downloaded by Brainstorm
- **mex/**: Mex files requiring recompilation
- **plugins/**: Downloaded plugins
- **process/**: Personal process folder
- **reports/**: Execution reports
- **tmp/**: Temporary folder, emptied at startup with user confirmation

### 4. Original data files

- Recordings for processing with Brainstorm
- Store "wherever you want **but not in any of the previous folders**"

**Important**: "Be sure that the paths to the **Program**, **Database**, and **User** directories do not contain special characters."

## Starting Brainstorm for the first time

1. Read the installation instructions: [Installation](https://neuroimage.usc.edu/brainstorm/Installation)
2. Start Brainstorm from Matlab or compiled executable
3. Read and accept the license file
4. Select the Brainstorm database directory (brainstorm_db)
5. To reinitialize: type "**brainstorm reset**" in Matlab command window or click [Reset] in preferences

Startup messages indicate:
- Version information
- Internet connectivity check
- Compilation status
- Configuration loading
- OpenGL engine initialization
- Plugin and protocol loading

## Main interface window

"The Brainstorm window described below is designed to remain on one side of the screen." Users should not maximize the window, as "the automatic management of the data figures might not work correctly. Keep it on one side of your screen, just large enough so you can read the file names in the database explorer."

## The text is too small

For high-resolution screens with scaling issues, select **File > Edit preferences**. "The slider at the bottom of the option window lets you increase the ratio of the Brainstorm interface." If unsuccessful, adjust scaling in operating system preferences.

## Database structure

Brainstorm organizes recordings and analysis using three organizational levels:

### Protocol

- Group of datasets processed or displayed together
- Can include one or several subjects
- Some users call this an "experiment" or "study"
- "You can only open one protocol at a time"
- Collection constitutes the Brainstorm database

### Subject

- Participant in a given protocol
- Contains anatomy and functional data
- **Anatomy**: MRI volume and surfaces extracted from MRI
- **Functional data**: MEG/EEG acquisition-related files
- Can use individual MRI or anatomy templates

### Sub-folders

- Organize functional files for each subject
- Represent different recording sessions or experimental conditions
- "The current structure of the database does not allow more than one level of sub-folders for each subject."

## Database files

- The brainstorm_db folder is managed through the GUI
- "All the files in the database have to be imported through the GUI. Do not try to copy files by yourself in the brainstorm_db folder, it won't work."
- All files stored in Matlab .mat format:
  - **Anatomy data**: brainstorm_db/protocol_name/**anat**/subject_name
  - **Functional data**: brainstorm_db/protocol_name/**data**/subject_name/subfolder/

"Most of the files you see in the database explorer in Brainstorm correspond to files on the hard drive, but there is no one-to-one correspondence."

Database structure is saved in user preferences, avoiding repeated file reading during startup or protocol changes.

"If Brainstorm or Matlab crashes before the database structure is correctly saved, the files that are displayed in the Brainstorm database explorer may differ from what is actually on the disk." Force rebuilding by right-clicking > **Reload**.

## Create your first protocol

1. Menu **File > New protocol**
2. Enter protocol name: "**TutorialIntroduction**"
   - Paths automatically update; do not manually edit unless using non-standard organization
3. Select default properties for subjects:

### Default anatomy options:

- **No, use individual anatomy**: Select with individual MRI scans for all participants
- **Yes, use default anatomy**: Select when using anatomy templates without individual scans

### Default channel file options:

- **No, use one channel file per acquisition run**: Default for most studies
  - Accommodates different head positions in MEG
  - Handles varying channel counts across recordings
  - Manages separate artifact cleaning per run

- **Yes, use one channel file per subject**: Use with caution
  - Suitable for EEG with consistent electrode positions
  - Requires identical channel counts across files
  - Avoid with SSP/ICA projectors unless computed simultaneously

- **Yes, use only one global channel file**: Not recommended
  - Only for standard EEG positions on standard anatomy without advanced source reconstruction
  - Complications arise from sharing anatomical data between subjects

### Tutorial settings:

- **No, use individual anatomy**: Subject has T1 MRI scan
- **No, use one channel file per condition/run**: Typical MEG setup

Click [Create]

## Protocol exploration

After creation, the protocol appears in the database explorer as the top node:

- Switch between anatomy and functional data using three buttons above the database explorer
- **Anatomy view** contains "Default anatomy" node with ICBM152 anatomy from Montreal Neurological Institute (MNI)
- Default anatomy used for subjects without individual anatomy or group analysis registration
- Functional data views remain empty until subjects are added
- Right-click on any object to access available operations

## Set up a backup

"Your Brainstorm database is always at risk. Software bugs, computer or network crashes and manipulation errors can cause the loss of months of data curation and computation. If the database structure gets corrupted or if you delete or modify accidentally some files, you might not be able to get your data back. **There is no undo button!**"

Set up "automatic daily or weekly backup" of sensitive data to avoid potential data loss.

## Changing the temporary folder

Some processes create temporary files. "For example, when epoching MEG/EEG recordings, Brainstorm would first create a temporary folder 'import_yymmdd_hhmmss', store all the epochs in it, then move them to the database when the epoching process is completed."

Default temporary folder: **$HOME/.brainstorm/tmp/**

Ensure sufficient storage space before importing or calculating large models.

For limited disk quotas on centralized networks, change the temporary folder via **File > Edit preferences** to a local hard drive without storage limitations.

If processes crash before deleting temporary files, Brainstorm offers deletion at startup. Click **Empty** button in preferences to delete manually. See [Scripting tutorial](https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting#Temporary_files) for more information.

## Summary

Key points:
- Separate folders for: **program** (brainstorm3), **database** (brainstorm_db), **original recordings**
- Never manually modify database folder contents
- Store original recordings outside Brainstorm folders; import via interface
- Do not maximize the Brainstorm window; keep it small on screen side

## Roadmap

The introduction tutorial workflow includes:

- Importing subject anatomy, sensor definitions, and recordings
- Pre-processing, cleaning, epoching, and averaging EEG/MEG recordings
- Estimating sources from imported recordings
- Computing measures from brain signals in sensor or source space

## Advanced: Moving a database

Each protocol is handled independently. Repeat operations below for each protocol when moving the entire brainstorm_db folder.

### Copy the raw files

Original continuous files remain outside the Brainstorm database. "Link to raw files" depends on static paths and cannot move easily between computers.

Copy using: **File > Export protocol > Copy raw files to database**

This creates local .bst format copies, making protocols larger but portable. Also available per file: right-click > File > **Copy to database**

### Export a protocol

**Export**: **File > Export protocol > Export as zip file**
- Avoid spaces and special characters in filename

**Import**: **File > Load protocol > Load from zip file**
- Protocol name in brainstorm_db matches zip filename
- Returns error if protocol name exists; rename zip file to import differently

**Size limitation**: Solution limited to smaller databases; creating files larger than "a few Gb can take a lot of time or even crash." Use other options for larger databases.

### Export a subject

Extract files needed by a single subject.

**Export**: Right-click subject > File > **Export subject**

**Import as new protocol**: **File > Load protocol > Load from zip file**

**Import in existing protocol**: **File > Load protocol > Import subject from zip**

### Move a protocol

1. [Optional] Backup entire brainstorm_db folder; "There will be no undo button to press if something bad happens"
2. [Optional] Copy raw files to database
3. **Unload**: **File > Delete protocol > Only detach from database**
4. **Move**: Relocate entire protocol folder to new location. "Remember a protocol folder should be located in the 'brainstorm_db' folder and should contain only two subfolders 'data' and 'anat'. Never move or copy a single subject manually."
5. **Load**: **File > Load protocol > Load from folder** > Select new location

To move entire "brainstorm_db" folder at once, detach all protocols first.

### Duplicate a protocol

1. **Copy**: Full copy of protocol in brainstorm_db folder (e.g., TutorialIntroduction => TutorialIntroduction_copy). Avoid spaces and special characters.
2. **Load**: **File > Load protocol > Load from folder** > Select new protocol folder

---

**Authors**: Francois Tadel, Elizabeth Bock, Sylvain Baillet

**Last edited**: 2023-08-13 09:20:39
