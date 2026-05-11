# Tutorial 9: Select Files and Run Processes (Pipeline Editor) — Practical Guide

> **Difficulty level:** Beginner
> **Estimated time:** 45–60 minutes
> **Prerequisites:** Tutorial 1 (CreateProtocol), Tutorial 4 (ChannelFile), Tutorial 5 (ReviewRaw), familiarity with the Brainstorm database explorer
> **Source:** [Brainstorm Tutorial 9 — PipelineEditor](https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor)
> **Medical note:** This guide is for research and education only. Not medical advice. Epilepsy diagnosis, seizure onset zone identification, and surgical outcome prediction require qualified medical professionals and are not within the scope of this guide. No pipeline output constitutes clinical evidence.

---

## What You Will Accomplish

By the end of this tutorial you will know how to select groups of files from the Brainstorm database, arrange a sequence of processing steps in the correct order, save that sequence as a reusable pipeline, generate a Matlab script from it, and review an HTML report that confirms every step ran successfully. You will also know how to use the advanced database search to locate specific files, and how to tag output files so that different processing variants can coexist in your database without confusion.

## Why This Matters

A neuroimaging experiment does not process a single file once. It processes dozens or hundreds of files, and it does so multiple times — as subjects are added, as parameters are revised, as reviewers request replication. Without a pipeline, each run is performed manually, with parameters re-entered from memory, which means each run is slightly different from the last. In epilepsy research, where the goal may be to compare interictal network topology across 30 patients from three different hospitals, this inconsistency is not a minor inconvenience — it is a scientific validity problem. A pipeline that is saved and shared ensures that every subject receives exactly the same treatment, which is the minimum condition for a group-level finding to be credible. This tutorial teaches you how to build and manage that pipeline.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 1: CreateProtocol — so you have an active Brainstorm protocol
- [ ] Tutorial 4: ChannelFile — so there are files in your database to work with
- [ ] Tutorial 5: ReviewRaw — so you understand what raw recording files look like in Brainstorm

**Key Terms** _(defined here so you don't need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Pipeline editor | Brainstorm's graphical interface for assembling, configuring, and running an ordered sequence of signal processing operations on a set of files. Think of it as a recipe card: it lists the ingredients (files) and the steps (processes) in the order they must be executed. |
| Process1 tab | The lower panel in Brainstorm's main window where you drag files to define the batch that will be processed. The number in brackets shows how many files are selected. |
| Process2 tab | A variant of Process1 that accepts two separate file lists, used for operations that compare two conditions (for example, pre-ictal versus post-ictal). This tutorial does not cover Process2 in detail. |
| Plugin architecture | Brainstorm's design in which every process is an independent Matlab function stored in `brainstorm3/toolbox/process/functions/`. Brainstorm detects all functions in that folder automatically at startup, which means custom processes can be added by simply placing a new function file there. |
| Report viewer | The Brainstorm HTML report interface that records every file processed, the parameters used, warnings, errors, and total processing time. It is your audit trail. |
| Advanced search query | A structured text query using `SearchFor`, `Equality`, and Boolean operators (`AND`, `OR`, `NOT`) to find specific files in the Brainstorm database. |
| Edge effect (filter transient) | The unreliable signal that appears at the start and end of a filtered data segment because the filter's mathematical response extends beyond the available data. This is why filtering should be done on continuous recordings before cutting them into shorter epochs. |
| Re-referencing | The mathematical operation that changes which electrode (or combination of electrodes) serves as the voltage reference after the recording has been acquired. Common choices for scalp EEG include the average of all good channels; for SEEG, the difference between adjacent contacts on the same shaft (bipolar) is standard. |
| Batch reproducibility | The property that a pipeline, when run again on the same data, produces identical results — because every parameter was saved, not remembered. |

---

## Step-by-Step Instructions

---

### Step 1: Select Files to Process

**What you are doing:** Drag files or folders from the Brainstorm database explorer into the Process1 tab to define the set of recordings that the pipeline will act on.

**Why:** Every operation you add to the pipeline will run on exactly this set of files. If you include the wrong files — or miss some — every downstream result inherits that error, silently.

**Instructions:**
1. In the Brainstorm main window, locate the **Process1** tab at the bottom of the interface.
2. In the database explorer (the tree view of your subjects and files), click and drag the files you want to process — individual recordings, entire subject folders, or entire condition folders — and drop them into the Process1 area.
   - _In Brainstorm:_ The drag target is the blank Process1 panel. Release the mouse over it.
3. After releasing, look at the bracket display in the Process1 tab header. It shows the total number of files loaded.
   - Example: `Process1 [12]` means 12 files are selected.
4. Use the type toggle buttons (Recordings | Sources | Time-frequency | Other) to confirm that the file count matches the data type you intended to process.

**What you should see:** The Process1 tab lists each selected file by name, and the bracket count matches your expectation of how many files should be there.

> **Common mistake:** Dragging a channel file into Process1. Channel files are not accepted and will be silently ignored. If your expected count does not match, verify that you did not accidentally drag a channel file rather than a recording file. Also watch for accidentally mixing file types — raw continuous recordings, pre-filtered recordings, and already-epoched recordings may live in the same folder and look similar in the file tree, but running the same bandpass filter on an already-filtered file changes the effective filter response in ways that are hard to detect afterward.

> **Connect to epilepsy:** In a multi-session SEEG monitoring dataset, a single patient may generate dozens of one-hour recording files across several days. The file count in Process1 is the N for every downstream analysis. Before running any seizure-detection or connectivity pipeline, confirm that all expected sessions are present and that ictal and interictal segments are not accidentally mixed if the pipeline is designed for one or the other. These two segment types often require different preprocessing parameters and should be kept in separate Process1 runs.

> **Verify your work:** The number shown in the Process1 bracket equals the number of files you intended to include. Scroll through the list and confirm the names match what you expect. If the count is lower than expected, check whether a channel file was accidentally dragged in (channel files are silently ignored) or whether a file type toggle button is hiding some files — click each toggle (Recordings, Sources, Time-frequency, Other) to confirm which types are visible.

---

### Step 2: Filter the File List by Name

**What you are doing:** Use the Filter search box to narrow the selection to only the files whose names match a specific pattern — without manually removing files one by one.

**Why:** Large databases contain hundreds of files from many conditions, sessions, and subjects. If you want to process only the interictal recordings, or only the files from a specific patient, manual selection is error-prone. The filter automates this.

**Instructions:**
1. With files already loaded in Process1, look for the **Filter** search box above the file list.
2. Choose what to search:
   - **File paths** — searches the full path of each file
   - **Names** — searches the file's display name
   - **Parent names** — searches the name of the subject or folder the file belongs to (useful for isolating one patient across a multi-patient protocol)
3. Choose the mode:
   - **Select** — keep only files whose names match the search term
   - **Exclude** — remove files whose names match the search term
4. Type your search string. Matching is case-insensitive by default.
5. Confirm the bracket count has updated to reflect the filtered selection.

**What you should see:** The bracket count decreases (or changes) to reflect only the files matching your filter, and the list shows only those files.

> **Common mistake:** Forgetting to reset or clear the filter before running a different pipeline. If you filter for "seizure" files in one run and then re-use the same Process1 list for a baseline analysis without clearing the filter, only the seizure files will be processed. The filter does not reset automatically between sessions. Always verify the file list and bracket count at the start of each new pipeline run.

> **Connect to epilepsy:** Parent-name filtering is particularly useful in multi-center epilepsy studies. If your Brainstorm protocol contains 30 patients labeled "sub-01" through "sub-30," you can process all files from one patient at a time by filtering on the parent name — enabling a per-patient loop without manual file selection. In protocols where file names encode seizure type (for example "focal_tonic" versus "bilateral_clonic"), name-based filtering enables automated routing of each seizure type to the appropriate analysis pipeline.

> ✓ **Verify your work:** The files remaining in the list after filtering are exclusively the ones you intended. Cross-check the bracket count against a manual count of the files you expected to include. If the numbers disagree, re-examine your filter string for typos or over-broad matching.

---

### Step 3: Add and Order Processes in the Pipeline Editor

**What you are doing:** Click **Run** to open the Pipeline editor, then add the signal processing steps you want to apply, arrange them in the correct sequence, and configure each step's parameters.

**Why:** A pipeline is not just a list of steps — it is a mathematical composition of operations applied in a specific order. Because most EEG and SEEG preprocessing operations are order-dependent, the sequence you choose here determines whether your output data is scientifically valid. Applying the same steps in the wrong order produces different — and potentially invalid — results.

**Instructions:**
1. In the Process1 panel, click the **Run** button. The Pipeline editor window opens.
2. In the Pipeline editor, click the **Add process** button (or the equivalent menu) to open the process browser.
3. Browse or search for the process you want to add. Processes are organized by category (for example: Filter, Artifacts, Standardize, File).
   - _In Brainstorm:_ Processes that appear greyed out are incompatible with the file type currently loaded in Process1. Do not add greyed-out processes.
4. Click the process name to add it to the pipeline. A configuration panel appears for that process.
5. Set any required parameters in the configuration panel. Each parameter includes a brief description of what it controls.
6. Repeat steps 3–5 to add additional processes. Each new process is added to the bottom of the queue.
7. To reorder processes, drag them up or down in the pipeline list.

**Recommended ordering for EEG/SEEG preprocessing pipelines** [EXPERT NOTE: the following ordering reflects established signal processing practice and is not stated explicitly in the Brainstorm tutorial source — it is added here as guidance beyond the tutorial scope. Specific analyses may require justified deviations, which should be documented.]

1. Bad channel marking (must come first; bad channels contaminate re-referencing and spatial filters if not excluded beforehand)
2. Notch filter — power-line removal at 50 Hz or 60 Hz and harmonics (applied to continuous data)
3. Bandpass filter (applied to continuous data, before epoching, to avoid edge effects at epoch boundaries)
4. Re-referencing (after bad channel removal; for scalp EEG, use average of good channels; for SEEG, bipolar subtraction between adjacent contacts on the same shaft is standard)
5. Epoching or bad segment marking (after all continuous-data filtering)
6. Artifact rejection or ICA (after epoching when using epoch-based rejection)
7. Baseline correction (before averaging or connectivity estimation)
8. Averaging (last among time-domain single-trial operations)

**What you should see:** The Pipeline editor displays a numbered list of your chosen processes in the order you arranged them. Each process shows its name and a summary of its key parameter values.

> **Common mistake:** Placing the epoching step before the bandpass filter. When a filter is applied to short epochs rather than continuous data, it introduces edge effects — a ringing artifact at the start and end of every epoch caused by the filter's impulse response. For a 1 Hz high-pass filter, this transient can last approximately one second, which may corrupt the entire usable portion of a short epoch. Always filter continuous data first, then epoch. A second common mistake is running ICA before re-referencing: ICA decomposition is reference-dependent, and components identified on un-referenced data will not cleanly separate artifact topographies from signal topographies.

> **Connect to epilepsy:** For focal cortical dysplasia, where the epileptogenic zone may produce high-frequency oscillations (HFOs, 80–500 Hz) — a research-stage finding, not a validated clinical marker — the preprocessing pipeline must avoid any low-pass filter step that would destroy frequencies above the HFO band before those frequencies are analyzed. A pipeline designed for auditory evoked potentials will typically apply an aggressive low-pass filter and would make HFO analysis impossible on the same data. Process ordering and filter parameter choices are therefore not generic — they must be designed with the downstream analysis in mind. [RESEARCH AND EDUCATION ONLY — HFO analysis is investigational.]

> ✓ **Verify your work:** Read the pipeline list from top to bottom before clicking Run. Confirm that: (1) filtering appears before epoching, (2) bad channel marking appears before re-referencing, (3) no greyed-out or incompatible processes have been included, and (4) the parameter summary for each step matches what you intended.

---

### Step 4: Save and Load Pipelines

**What you are doing:** Save the assembled pipeline to a `.mat` file so it can be reloaded and reused identically in future sessions or shared with collaborators.

**Why:** A pipeline that exists only in the GUI is gone the moment you close the window. Saving it captures every step and every parameter value as a machine-readable record. This is the technical foundation of reproducible research: the same `.mat` file, loaded at any time, reconstructs the exact pipeline you built.

**Instructions:**
1. With your pipeline assembled in the Pipeline editor, click the **Save** button in the pipeline toolbar.
   - _In Brainstorm:_ `Pipeline toolbar > Save` or `Pipeline toolbar > Save as .mat matrix`
2. Choose a location and filename for the `.mat` file. Use a descriptive name that encodes the pipeline's purpose — for example, `seeg_interictal_preprocessing_v1.mat`.
3. Click **Save**.
4. To reload a saved pipeline in a future session: open the Pipeline editor, click **Load** in the toolbar, and navigate to the saved `.mat` file.
   - _In Brainstorm:_ `Pipeline toolbar > Load`
5. The pipeline reloads with all processes and parameters restored exactly as saved.

**What you should see:** After saving, the pipeline toolbar title or status area confirms the save completed. When loading, the pipeline list fills with all previously saved steps and their parameter values.

> **Common mistake:** Generating a Matlab script (Step 5) before saving the pipeline. Scripts are a one-way export — they cannot be reloaded into the Pipeline editor. If you generate the script first and then close without saving the `.mat` file, the pipeline configuration is lost and cannot be recovered from the script alone. Always save the `.mat` file before generating the script.

> **Connect to epilepsy:** Multi-center epilepsy studies require that every participating site apply preprocessing with identical parameters. Distributing a single `.mat` pipeline file to all sites is the most direct way to enforce this uniformity. Even small differences in filter cutoff frequencies or epoch lengths across sites introduce systematic between-site variance that can masquerade as biological signal when sites are compared. For any study intended for publication or cross-site replication, the saved pipeline file should be treated as a primary research output and archived alongside the data.

> ✓ **Verify your work:** After saving, close the Pipeline editor and then reopen it via the Run button in Process1. Click **Load** and reload the `.mat` file you just saved. Confirm that all processes appear in the correct order and that all parameters show the expected values.

---

### Step 5: Generate an Automatic Matlab Script

**What you are doing:** Export the current pipeline as a `.m` Matlab script file that can be run from the Matlab command line or submitted to a computing cluster, without any GUI interaction.

**Why:** Running a pipeline through the GUI is practical for small datasets and early development. For large datasets — a five-day SEEG monitoring recording with 200 channels produces hundreds of gigabytes — GUI-based processing is not feasible. A script runs unattended, overnight, on a server, and produces identical results every time.

**Instructions:**
1. With the pipeline fully configured and saved (complete Step 4 first), click the **Generate .m script** button in the pipeline toolbar.
   - _In Brainstorm:_ `Pipeline toolbar > Generate .m script`
2. Choose a save location for the `.m` file. Use a name that matches the corresponding `.mat` pipeline file — for example, `seeg_interictal_preprocessing_v1.m`.
3. Click **Save**. Brainstorm writes the script.
4. To examine the script, open it in any text editor or in the Matlab editor. Each process appears as a call to `bst_process('CallProcess', ...)` with the parameter values filled in numerically.
5. The script can be run from Matlab by typing its name at the command line, or it can be submitted to a high-performance computing environment by wrapping it in a cluster job submission script.

**What you should see:** A `.m` file appears in the location you specified. Opening it in a text editor shows one block per pipeline process, with process function names and numerical parameter values.

> **Common mistake:** Editing the generated `.m` script to add conditional logic or change parameters, then using that modified script as your analysis method going forward. This creates a divergence between the `.mat` pipeline file and the script: if you later reload the `.mat` pipeline, it no longer matches what the script does. Any change to processing parameters should be made in the Pipeline editor — not in the script — and the pipeline should be re-saved and a new script re-generated. A second mistake is trying to reload the `.m` script into the Pipeline editor: scripts are one-way exports and cannot be imported back.

> **Connect to epilepsy:** For SEEG cohort studies with 50 patients, five seizures per patient, and 10 interictal epochs per patient, GUI-based processing of the full dataset is practically impossible. The generated script is the entry point for cluster-based batch processing. It can be wrapped in a loop over subject identifiers to process all subjects without manual intervention. This is not a convenience for epilepsy research — it is a practical necessity.

> ✓ **Verify your work:** Open the generated `.m` file and count the number of `bst_process('CallProcess', ...)` blocks. The count should equal the number of processes in your pipeline. Spot-check two or three parameter values in the script against the values visible in the Pipeline editor to confirm they match.

---

### Step 6: Review the Pipeline Report

**What you are doing:** After a pipeline run completes, open the HTML report viewer to inspect which files were processed, whether any warnings or errors occurred, and how long each step took.

**Why:** A pipeline that appears to complete normally may still have produced warnings about missing files, bad channel counts, or filter edge conditions. Without reviewing the report, you would not know. Silent warnings can indicate that some files were skipped, that the signal was already filtered before your filter ran (resulting in cascaded filtering with changed frequency response), or that a bad channel count was unexpectedly high for a specific subject.

**Instructions:**
1. After a pipeline run finishes, the report viewer may open automatically. If it does not:
   - _In Brainstorm:_ `File > Report viewer`
2. The report opens in a browser or Brainstorm's built-in HTML viewer. It contains:
   - Execution date and time
   - Total duration
   - List of processes run, in order
   - For each process: the files it acted on, and any warnings or errors
3. Scroll through the report and look for any lines marked **Warning** or **Error**.
4. For each warning, determine whether it indicates a data quality issue or an expected condition.
5. To send the report to a collaborator: `File > Send report by email`
6. To save a snapshot: `File > Save snapshot`

**Important:** Report HTML files are saved automatically to `$HOME/.brainstorm/reports/` with timestamps. They are not stored inside the Brainstorm protocol folder. For long-term archiving alongside your data, copy relevant reports to your data directory manually.

**What you should see:** An HTML page that lists every process run, every file processed, and a clear indication of whether any warnings or errors occurred. If the pipeline ran cleanly on all files, no **Warning** or **Error** lines should appear.

> **Common mistake:** Skipping the report review because the pipeline appeared to finish without crashing. A pipeline that completes without crashing is not the same as a pipeline that ran correctly. The most common silent problems in epilepsy EEG datasets include: a notch filter that detected no powerline artifact (possibly because the recording was already hardware-notch-filtered by the amplifier — applying a second software notch filter changes the filter response at that frequency), and partial file failures where a process succeeded on 11 of 12 files but the 12th failed silently. Always read the report.

> **Connect to epilepsy:** In any study where data were collected under IRB or ethics approval, the pipeline report is part of the data provenance chain. If a reviewer asks which files contributed to a group-level connectivity result, or whether any subject's data was excluded due to processing failure, the report is where that information lives. Archive reports alongside processed data files. [RESEARCH AND EDUCATION ONLY — no pipeline report constitutes clinical documentation.]

> ✓ **Verify your work:** Confirm that the number of files listed as successfully processed in the report matches the number you placed in Process1 before running. If any file is missing from the "processed" list, identify why it was skipped before proceeding.

---

### Step 7: Use the Advanced Database Search

**What you are doing:** Use the magnifying glass search interface to query the Brainstorm database using structured Boolean query strings, retrieving exactly the file subset you need for a given analysis.

**Why:** As a protocol grows to hundreds of files from multiple subjects, sessions, and processing stages, manual browsing becomes unreliable. A structured search that precisely specifies what you want eliminates the risk of accidentally selecting files from the wrong processing stage or the wrong condition.

**Instructions:**
1. In the Brainstorm main window, click the **magnifying glass** icon or the database search button.
2. A search bar or dialog appears. Queries follow this syntax:
   - `[searchFor EQUALITY "value"]`
   - Where `searchFor` is one of: `name`, `type`, `path`, `parent` (lowercase)
   - Where `EQUALITY` is one of: `CONTAINS`, `CONTAINS_CASE`, `EQUALS`, `EQUALS_CASE` (uppercase)
   - Example: `[name CONTAINS "interictal"]` returns all files whose names contain the word "interictal"
3. Combine conditions with Boolean operators:
   - `AND` — both conditions must be true
   - `OR` — either condition must be true
   - `NOT` — the condition must not be true
   - **Important restriction:** You cannot mix `AND` and `OR` within the same parenthetical block. Use nested parentheses to combine them.
4. Run the search. Results appear in a separate tab showing only the matching files.
5. From this filtered view, you can drag files directly into Process1 for pipeline execution.

**What you should see:** A separate tab in the database explorer showing only the files that match your query. The file count in that tab confirms how many matches were found.

> **Common mistake:** Using `CONTAINS` when `EQUALS` is needed — or the reverse. If your files are named "spike_burst_001" and "spike_001," a `CONTAINS "spike"` query matches both. If you only want exact matches, use `EQUALS`. A second common mistake is using the wrong case for the operator keywords: `searchFor` must be lowercase (`name`, `type`, `path`, `parent`), and `EQUALITY` keywords must be uppercase (`CONTAINS`, `EQUALS`). Getting the case wrong produces a failed search or unexpected results.

> **Connect to epilepsy:** In a large SEEG protocol with data from multiple patients at different processing stages (raw, filtered, re-referenced, source-estimated), the advanced search is the practical mechanism for building the exact input set for each analysis pipeline. For a study comparing left-temporal versus right-temporal seizure onset zones, a query combining `[parent EQUALS "sub-12"] AND [name CONTAINS "ictal"]` retrieves exactly the ictal files from subject 12, and nothing else.

> ✓ **Verify your work:** After running a search query, compare the resulting file list against a manually verified expected list for a subset of subjects. Confirm that the query returns all expected files and no unexpected ones. Run a test query with an intentionally wrong term to verify the search correctly returns zero results for non-matching files.

---

### Step 8: Control Output File Names with Tags

**What you are doing:** Add the **File > Add tag** process at the end of your pipeline to append a descriptive label to every output file's name, distinguishing it from files produced by other pipeline runs on the same data.

**Why:** If you run the same pipeline twice with different parameters — for example, once with a 1–70 Hz bandpass and once with an 80–250 Hz bandpass — both runs produce files with the same name. Without a tag, the second run's files will collide with or be confused for the first run's files. Tags make every version uniquely identifiable and re-selectable.

**Instructions:**
1. In the Pipeline editor, after adding all your substantive processing steps, click **Add process** and navigate to:
   - _In Brainstorm:_ `File > Add tag`
2. In the tag process configuration, enter the string you want to append to the output file names. Choose a tag that encodes the key parameters that distinguish this run — for example:
   - `bp1-70` for a 1–70 Hz bandpass pipeline
   - `bp80-250` for an 80–250 Hz bandpass pipeline
   - `bipolar_avgref` for a bipolar-referenced run
3. Add the tag process as the last step in your pipeline.
4. After the pipeline runs, the output files in the database will have your tag appended to their displayed name.
5. To re-select files by tag in a future pipeline: use `File > Select files: By tag` from the process browser.

**What you should see:** After the pipeline runs, the output files in the database explorer show your tag string appended to their names. For example, a file previously named "Sub01_Recording" becomes "Sub01_Recording_bp1-70".

> **Common mistake:** Not tagging files when running the same source data through different parameter variants. If both runs produce files with identical names, there is no way to determine which file corresponds to which parameter set without re-running the pipeline. In the worst case, one run's output silently overwrites the other's. Tag every distinct pipeline variant.

> **Connect to epilepsy:** In SEEG epilepsy research, the same raw recording is often analyzed at multiple frequency bands: a broadband pass for visual review, a ripple band (80–250 Hz) for oscillation detection, and a fast ripple band (250–500 Hz) for additional analysis — all of which are investigational. [RESEARCH AND EDUCATION ONLY.] Tags keep these three derivative recordings distinguishable in the database. A disciplined tagging strategy — encoding filter band, reference scheme, and artifact rejection method — enables downstream analyses to retrieve exactly the right file version by tag without ambiguity.

> ✓ **Verify your work:** After the pipeline completes, locate one of the output files in the database explorer and confirm that the tag string appears in its displayed name. Then use `File > Select files: By tag` to search for that tag and verify the search returns exactly the files produced by this run.

---

## Checkpoint: You Have Completed This Tutorial

After completing all steps you should have produced:

- [ ] A populated Process1 file list showing the correct number of files in brackets
- [ ] A configured Pipeline editor window with processes in the correct order
- [ ] A saved `.mat` pipeline file stored in a named location you can find again
- [ ] A generated `.m` Matlab script corresponding to that pipeline
- [ ] An HTML pipeline report reviewed for warnings and errors, with the correct file count confirmed
- [ ] At least one successful advanced database search returning the expected file subset
- [ ] Output files with a descriptive tag appended to their names

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor) and compare step-by-step. The most common global issue is generating the Matlab script before saving the `.mat` pipeline file, which results in losing the pipeline configuration with no way to recover it from the script alone.

---

## How This Connects to Epilepsy Research

The Pipeline Editor is the infrastructure on which all reproducible epilepsy research in Brainstorm depends. In practice, a pre-surgical evaluation research program may involve dozens of patients monitored for multiple days each, with SEEG recordings from up to 200 channels, multiple seizure types, and both interictal and ictal epochs requiring separate analysis. Processing this volume manually — with parameters entered by hand each time — introduces operator-dependent variability that makes cross-subject and cross-site comparisons unreliable. Saved pipeline files, distributed to all participating sites in a multi-center study, are the technical mechanism that enforces identical preprocessing across the cohort. Script generation makes it possible to re-run the entire analysis chain when a parameter must be changed — for example, if a reviewer requests a different filter cutoff — without re-tracing every manual step. Pipeline reports provide the audit trail that demonstrates processing integrity to reviewers and institutional review boards. In research aimed at connectivity-based identification of seizure onset zones or at predicting surgical outcomes, every one of these reproducibility mechanisms is a prerequisite, not an optional enhancement. [RESEARCH AND EDUCATION ONLY — connectivity-based SOZ identification and surgical outcome prediction are investigational and not validated for clinical use.]

---

## What Comes Next

Tutorial 10 — **ArtifactsFilter** builds on the file selection and pipeline management skills you developed here by introducing the specific processes for notch filtering and bandpass filtering that you will add as the first steps of your standard EEG/SEEG preprocessing pipeline.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 9 — PipelineEditor](https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor)_
