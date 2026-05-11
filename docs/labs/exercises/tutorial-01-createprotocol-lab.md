# Lab Notebook: Tutorial 1 — Create a New Protocol

> **Estimated time:** 45–60 minutes
> **Difficulty:** Beginner
> **Dataset required:** None — this tutorial requires no neuroimaging data files
> **Download:** N/A
> **Medical disclaimer:** This lab is for research and education only. No output from this workflow constitutes medical advice or a clinical recommendation.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Create two correctly named and located Brainstorm directories (`brainstorm3` and `brainstorm_db`) on your local filesystem, with paths that contain no spaces or special characters.
2. Launch Brainstorm, navigate the first-run setup dialogs, and confirm a successful startup using the Matlab console log.
3. Create a protocol named `TutorialIntroduction` with the correct anatomy and channel file policy settings, and verify its presence in the database explorer.
4. Locate and confirm the temporary folder path in Brainstorm preferences, and explain why it matters for large datasets.
5. Describe the correct procedure for moving or sharing a protocol without breaking internal file references.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed: program files placed in your `brainstorm3` folder [UNVERIFIED: check the installation guide at https://neuroimage.usc.edu/brainstorm/Installation]
- [ ] Matlab is installed and licensed, OR the compiled Brainstorm standalone executable is available
- [ ] You have at least 5 GB of free space on a local drive (not a network share) where you plan to create `brainstorm_db`
- [ ] No previous Brainstorm database directory exists in an unintended location (if it does, note its path before proceeding)

---

## Exercises

### Exercise 1.1: Create and Verify the Brainstorm Directory Structure

**Task:** Create the two required Brainstorm directories with compliant paths, then verify that neither is nested inside the other and that their paths contain no problematic characters.

**Steps:**
1. On your computer, navigate to your Documents folder (Windows: `C:\Users\YourName\Documents`; macOS/Linux: `~/Documents`).
2. Create a folder named exactly `brainstorm3` inside Documents. This is the program directory.
3. Create a second folder named exactly `brainstorm_db` inside Documents. This is the database directory.
4. Confirm visually that `brainstorm3` and `brainstorm_db` are siblings (at the same level), not one inside the other.
5. Write down both full paths on paper or in a text file. Check each character: spaces, parentheses `()`, ampersands `&`, hashes `#`, accented letters, and non-ASCII characters are all disallowed. If any are present in a parent folder name, move the directories now.
6. Confirm that both directories are on a local drive, not a mapped network drive or cloud-synced folder during active use.

**Expected output:**
Two folders exist on your filesystem. Their absolute paths look similar to:
- `C:\Users\YourName\Documents\brainstorm3`
- `C:\Users\YourName\Documents\brainstorm_db`

Both folders are empty. No Brainstorm files are inside them yet. When you inspect the full path of each folder in your file manager's address bar, you can confirm no spaces or special characters appear anywhere in the path.

**Screenshot checkpoint:** Take a screenshot of your file manager showing both folders as siblings within Documents. Save it as `lab-01-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Brainstorm fails to start or throws a path error immediately on first launch | A space or special character exists somewhere in the path to `brainstorm3` or `brainstorm_db` — often in a parent folder name such as `OneDrive - Company Name` | Move both directories to a path with no spaces; on Windows, `C:\bst3` and `C:\bst_db` are safe fallback locations |
| Cannot create folders in Documents due to a permissions error | IT policy restricts folder creation in certain locations, or the drive is read-only | Create the folders under `C:\brainstorm3` and `C:\brainstorm_db` instead; do not use a network share |
| `brainstorm_db` fills up unexpectedly during later tutorials | A small system partition (often `C:\` on Windows) was chosen | Move `brainstorm_db` to a data drive with larger capacity; on Windows, `D:\brainstorm_db` is a common choice |
| A previous Brainstorm database already exists at a different path | Brainstorm was previously installed and the old preference file points to the old location | Note the old path; after launching Brainstorm for the first time in this lab, use `File > Edit preferences` to confirm the database path shown matches your new `brainstorm_db` folder |

---

### Exercise 1.2: Launch Brainstorm and Create the TutorialIntroduction Protocol

**Task:** Start Brainstorm for the first time, complete the first-run dialogs, and create the `TutorialIntroduction` protocol with the two required settings.

**Steps:**
1. In Matlab, change directory to your `brainstorm3` folder, then type `brainstorm` and press Enter. (If using the compiled version, launch the Brainstorm application directly.)
2. Accept the license agreement dialog when it appears.
3. In the database directory selection dialog, navigate to and select your `brainstorm_db` folder. Click OK.
4. Wait for the Brainstorm main interface window to open. Read the startup messages in the Matlab console. Confirm:
   - A version number appears (e.g., `Brainstorm (version YYYY-MM-DD)` or similar [UNVERIFIED: exact format — check your console]).
   - No error dialogs appear.
   - The message log does not show a red error about missing toolboxes. (If it does, note which toolbox is missing — this will matter in later tutorials.)
5. In the Brainstorm menu, click `File > New protocol`.
6. In the protocol name field, type exactly: `TutorialIntroduction` (no spaces).
7. When asked about **Default anatomy**, select: `No, use individual anatomy`.
8. When asked about **Default channel file**, select: `No, use one channel file per acquisition run`.
9. Click OK.
10. In the database explorer panel, confirm the protocol appears. Click the **Anatomy** tab — you should see a `Default anatomy` node showing ICBM152. Click the **Functional data** tab — it should be empty.

**Expected output:**
The Brainstorm database explorer shows `TutorialIntroduction` as the active protocol. The Anatomy tab contains a single node labeled `Default anatomy (ICBM152)`. The Functional data tab is empty. The Matlab console shows the startup log with no red error messages. No dialog boxes are waiting for your input.

**Screenshot checkpoint:** Take a screenshot of the Brainstorm database explorer showing the `TutorialIntroduction` protocol with the Anatomy tab active and the ICBM152 node visible. Save it as `lab-01-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Brainstorm opens but immediately shows an error about a missing or invalid database directory | The selected `brainstorm_db` path contains a special character, or you accidentally selected a file rather than a folder | Type `brainstorm reset` in the Matlab console to clear the saved preference, then relaunch and reselect the correct folder |
| Protocol does not appear in the database explorer after clicking OK | Brainstorm could not write to `brainstorm_db` (permissions issue or path problem) | Check that `brainstorm_db` is on a writable local drive; use `File > Load protocol > Load from folder` and navigate to `brainstorm_db` to see if the folder was partially created |
| Warning about missing Signal Processing Toolbox or Statistics Toolbox appears in the Matlab console | Matlab license does not include these toolboxes | Note the warning; you can proceed with this tutorial, but some filtering and artifact detection steps in later tutorials (Tutorials 10–13) will fail — contact your Matlab license administrator |
| Brainstorm was previously configured and loads an old protocol automatically instead of the empty interface | Old preferences file points to a prior installation | Use `File > Delete protocol > Only detach from database` to hide the old protocol, then proceed to create the new one; do not delete files you did not intentionally create in this session |

---

### Exercise 1.3: Configure the Temporary Folder and Document Your Storage Plan

**Task:** Verify the current temporary folder path in Brainstorm preferences, assess whether it has sufficient capacity for your expected data volumes, and produce a written storage plan.

**Steps:**
1. In Brainstorm, go to `File > Edit preferences`.
2. Locate the **Temporary folder** field. Write down the path currently shown. (Default is `$HOME/.brainstorm/tmp/` on macOS/Linux, or `C:\Users\YourName\.brainstorm\tmp\` on Windows.)
3. On your computer, check the available free space on the drive that contains the temporary folder. On Windows: open File Explorer, right-click the drive, select Properties. On macOS: open Disk Utility or use Finder > Get Info on the drive. On Linux: run `df -h` in a terminal.
4. If the drive containing the tmp folder has less than 20 GB free, click the folder icon in preferences and redirect the temporary folder to a drive with more space. Click Save.
5. After verifying or updating the path, close the preferences dialog.
6. In a plain text file (or on paper), write a storage plan with the following four entries:
   - **Program directory path:** `{your brainstorm3 path}`
   - **Database directory path:** `{your brainstorm_db path}`
   - **Temporary folder path:** `{path shown in preferences}`
   - **Backup target path and schedule:** `{where you will back up brainstorm_db and how often}`

**Expected output:**
The preferences dialog shows a temporary folder path on a drive with at least 20 GB of free space. A written storage plan document exists with all four entries filled in. If you changed the tmp path, the preferences dialog confirms the new path when reopened.

**Screenshot checkpoint:** Take a screenshot of the Brainstorm preferences dialog showing the Temporary folder field. Save it as `lab-01-exercise-3-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The preferences dialog does not have a visible Temporary folder field | You are on an older version of Brainstorm that places this option in a different location [UNCERTAIN: exact UI layout varies by version] | Update Brainstorm to the current release; in the interim, the default tmp path is `$HOME/.brainstorm/tmp/` and can be managed manually |
| The drive with the tmp folder shows only 2–5 GB free | Home directory is on a quota-limited partition, or the Windows C: drive is nearly full | Redirect the tmp folder to a data drive (e.g., `D:\brainstorm_tmp` on Windows) using the preferences dialog; create the folder first if it does not exist |
| After clicking Save in preferences, the path reverts to the old value on next open | Write permissions are missing on the `.brainstorm` preferences folder, preventing the preference file from being updated | Check and correct permissions on `$HOME/.brainstorm/` (macOS/Linux) or `C:\Users\YourName\.brainstorm\` (Windows) |
| You cannot create a test file at the new tmp path | The target drive is read-only or the path does not exist | Create the folder manually before selecting it in preferences; verify you have write access by creating and deleting a test file in that folder |

---

### Exercise 1.4: Simulate Protocol Export and Reload

**Task:** Export the `TutorialIntroduction` protocol using the Brainstorm menu, then practice reloading it — simulating what you would do when moving your database to a new computer or sharing it with a collaborator.

**Steps:**
1. In Brainstorm, go to `File > Export protocol`.
2. Choose **Export as zip file**. (The protocol is currently empty, so the zip will be very small.)
3. When prompted for a save location, choose a folder outside `brainstorm_db` — for example, your Desktop or a `brainstorm_exports` folder. Name the file `TutorialIntroduction_export.zip`.
4. Wait for the export to complete. Confirm the `.zip` file appears at the chosen location.
5. Now simulate re-importing: go to `File > Load protocol > Load from zip file`. Navigate to `TutorialIntroduction_export.zip` and select it.
6. If Brainstorm prompts about an existing protocol with the same name, choose to overwrite or load alongside it as prompted.
7. Confirm the protocol appears in the database explorer with the correct settings. Click the Anatomy tab and verify the ICBM152 node is still present.

**Expected output:**
A file named `TutorialIntroduction_export.zip` exists in your chosen export location. After reloading, the `TutorialIntroduction` protocol appears in the database explorer with the Anatomy tab showing the `Default anatomy (ICBM152)` node and the Functional data tab empty. No "file not found" error dialogs appear.

**Screenshot checkpoint:** Take a screenshot of your file manager showing `TutorialIntroduction_export.zip` alongside the Brainstorm database explorer showing the reloaded protocol. Save it as `lab-01-exercise-4-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Export fails with a write permission error | The chosen save location is read-only, or it is inside `brainstorm_db` which Brainstorm may lock during the operation | Choose a different export destination outside `brainstorm_db`, such as the Desktop |
| The reloaded protocol does not appear in the database explorer | The zip file was corrupted during export, or the Load from zip file operation was cancelled prematurely | Re-export the protocol and try again; if the problem persists, use `File > Load protocol > Load from folder` and navigate directly to the `brainstorm_db/TutorialIntroduction` folder instead |
| Brainstorm shows a "file not found" error when opening a recording after reload | The zip did not include raw recording files (not an issue for this empty protocol, but will occur in later tutorials if raw files are not embedded) | For future exports containing recordings, use `File > Export protocol > Copy raw files to database` before exporting to make the protocol self-contained |
| After reload, the protocol settings show a different anatomy or channel file policy than what you configured | A second protocol with the same name existed from a previous session and was loaded instead | Use `File > Delete protocol > Only detach from database` to remove duplicate entries, then reload from the correct zip file |

---

## Reflection Questions

Answer each in 2–5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. **The protocol's two settings — anatomy policy and channel file policy — cannot be easily changed after subjects are added. Why would changing either setting mid-project cause problems, rather than simply applying to subjects going forward?**

   _Consider what each setting governs, what data has already been imported under the old setting, and what a mismatch between subject-level data and protocol-level configuration would mean for downstream analyses like source reconstruction._

   _Your answer:_
   > ___

2. **Brainstorm stores all processed data as `.mat` files in `brainstorm_db`, and it has no undo button. Given these two facts, what is the single most important operational precaution a researcher must take before beginning any long processing run — and why is automating that precaution better than relying on manual effort?**

   _Your answer:_
   > ___

3. **Imagine you are a researcher at a hospital conducting a multi-year SEEG study of 40 drug-resistant epilepsy patients. Each patient has an individual MRI, a CT scan for electrode localization, and up to three weeks of continuous 150-channel SEEG recording. You must share anonymized processed data with two collaborating sites. What configuration decisions made in this tutorial would be most consequential for that project, and what would happen if you made them incorrectly?**

   _Your answer:_
   > ___

4. **The tutorial warns against placing `brainstorm_db` on a network share with a disk quota. Why does Brainstorm's file-writing behavior make this particularly dangerous compared to, say, saving a Word document on a network share?**

   _Your answer:_
   > ___

---

## Epilepsy Context Exercise

**Task:** You are preparing to analyze interictal SEEG recordings from a patient with drug-resistant temporal lobe epilepsy. The patient has an individual T1 MRI, a post-implantation CT, and SEEG recordings from 12 depth electrodes (approximately 120 contacts) sampled at 2048 Hz over 5 days. You are creating a new protocol for this patient.

Answer the following questions based on what you learned in this lab:

**Question 1:** Which anatomy setting would you choose for this protocol, and why? What would go wrong if you chose the other option?

_Your answer:_
> ___

**Question 2:** Which channel file policy would you choose, and why? Why would the global channel file option be particularly dangerous for SEEG data?

_Your answer:_
> ___

**Question 3:** Estimate the approximate raw data volume for this patient's recording (2048 Hz, 120 channels, 5 days). Would the default temporary folder location be adequate for processing this dataset on a typical institutional workstation? What would you change?

_Your answer:_
> ___

**Model answer:** Individual anatomy must be selected because source reconstruction and SEEG electrode localization require the patient's specific MRI and CT — using the ICBM152 template would map electrode contacts to incorrect anatomical locations, potentially misidentifying the seizure onset zone. One channel file per run must be selected because each SEEG patient has a unique electrode implantation; a global channel file shared across patients would assign one patient's electrode coordinates to another patient's data. At 2048 Hz, 120 channels, 5 days: 2048 samples/sec x 120 channels x 8 bytes/sample x 86400 sec/day x 5 days ≈ 850 GB of raw data. The default tmp folder (typically on a home directory partition limited to 50–100 GB on institutional systems) would be completely inadequate. The tmp folder must be redirected to a local data drive with at least several hundred gigabytes free before any import begins.

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why each step is necessary, not just what it does: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch: ___/5
- [ ] I understand how this analysis fits into epilepsy research: ___/5
- [ ] I know what can go wrong and how to detect it: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-01-createprotocol-guide.md`
- The technical companion: `docs/summaries/tutorial-01-createprotocol-companion.md` (if available)
- Specifically the sections:
  - "Why This Matters" — for ratings below 3 on conceptual understanding
  - "Step 3: Create a New Protocol" — for ratings below 3 on the protocol settings
  - "Step 4: Set Up a Backup Strategy" — for ratings below 3 on operational precautions
  - "How This Connects to Epilepsy Research" — for ratings below 3 on clinical context

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| `brainstorm3` directory | `Documents/brainstorm3` (or your chosen path) | The Brainstorm program installation; contains no user data |
| `brainstorm_db` directory | `Documents/brainstorm_db` (or your chosen path) | The root of your Brainstorm database; all processed results will live here |
| `TutorialIntroduction` protocol folder | `brainstorm_db/TutorialIntroduction/` | The protocol container with anatomy and channel file policies configured |
| `TutorialIntroduction_export.zip` | Your chosen export location | A portable archive of the empty protocol; useful for testing the export/import workflow |
| Storage plan document | Your notes (paper or text file) | Records all three directory paths and your backup schedule for future reference |
| Screenshots `lab-01-exercise-{1-4}-{initials}.png` | Your chosen screenshot folder | Visual verification of each major checkpoint in this lab |

These outputs will be used in **Tutorial 2 — Import Anatomy** as the starting point for importing a subject's T1 MRI into the `TutorialIntroduction` protocol. Tutorial 2 requires the protocol to exist with individual anatomy enabled — which you configured in Exercise 1.2.

---
_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 1 — Create a New Protocol](https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol)_
