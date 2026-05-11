# Lab Notebook: Tutorial 28 — Scripting

> **Estimated time:** 120-150 minutes
> **Difficulty:** Advanced
> **Dataset required:** Any Brainstorm database with at least one subject and processed files from Tutorials 1-27
> **Download:** Use the dataset from Tutorial 1: sample_introduction.zip (https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol)
> **Medical disclaimer:** Research and education only. Not medical advice. Consult qualified epileptologists and neurosurgeons for all clinical decisions.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Generate a valid MATLAB `.m` script from a Brainstorm GUI pipeline and identify the function calls it contains.
2. Write a correctly structured three-section Brainstorm script (header, body, footer) that produces a verifiable HTML report.
3. Implement a subject loop with `try-catch` error handling, output file tagging, and QC assertions.
4. Use `bst_get` to query the database by subject name and verify that the returned structure belongs to the intended subject.
5. Identify and correct the three most common scripting errors: wrong startup mode, missing `bst_report('Start')`, and use of double-quoted strings.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and MATLAB can run it [UNVERIFIED: check installation guide at https://neuroimage.usc.edu/brainstorm/Installation]
- [ ] Tutorials 1-27 are complete, or at minimum you have a working Brainstorm protocol with at least one subject containing raw and processed files
- [ ] The Tutorial 9 pipeline (Pipeline Editor) has been completed — you need a validated GUI pipeline to generate from
- [ ] A `scripts/` folder exists outside your Brainstorm database directory for saving generated scripts
- [ ] A `reports/` folder exists outside your Brainstorm database directory for saving HTML reports
- [ ] MATLAB is open and Brainstorm is accessible from the MATLAB path

---

## Exercises

### Exercise 28.1: Generate a Script Template and Identify Its Structure

**Task:** Use the Brainstorm GUI to configure a two-step pipeline (bandpass filter followed by epoching, or any two consecutive steps you have previously validated), generate a `.m` script from it, open the file, and answer specific questions about its contents.

**Steps:**
1. Launch Brainstorm in standard GUI mode by typing `brainstorm` in the MATLAB command window. Wait for the startup confirmation.
2. In the Brainstorm database explorer, select a raw or processed recording from your existing subject.
3. Drag the file to the **Process1** tab (bottom of the Brainstorm window).
4. Add two processes in sequence. Suggested pair: `Pre-process > Band-pass filter` (1-40 Hz) followed by `Standardize > Epoch: Time window`. Any two validated steps from your prior tutorials are acceptable.
5. Do not click Run yet. Click **Generate .m script** (the button at the top-right of the Process1 panel).
6. In the save dialog, navigate to your `scripts/` folder outside the Brainstorm database directory. Save as `my_first_pipeline.m`.
7. Open `my_first_pipeline.m` in the MATLAB editor.
8. Answer the identification questions in the Expected Output section below before continuing.

**Expected output:**

The file `my_first_pipeline.m` exists in your `scripts/` folder. When opened in the MATLAB editor, it contains all of the following:

- At least one line matching the pattern `bst_process('CallProcess', '...', ...)` — the process name inside the first single-quoted argument must match the operation you added (for example, `'process_bandpassfilter'`).
- A call to `bst_report('Start', sFiles)` appearing before the first `bst_process` call.
- A call to `bst_report('Save', sFiles)` appearing after the last `bst_process` call.

Fill in the table below by inspecting the generated file:

| Question | Your answer |
|---|---|
| What is the exact process name string in the first `bst_process('CallProcess', ...)` call? | ___ |
| How many `bst_process('CallProcess', ...)` calls appear in total? | ___ |
| Does `bst_report('Start', ...)` appear before the first process call? (yes/no) | ___ |
| Does the script use single quotes (`'`) or double quotes (`"`) for text arguments? | ___ |
| What is the path or variable used in `bst_report('Export', ...)` for the HTML report? | ___ |

All answers for the last two rows must be "single quotes" and a valid file path respectively for this exercise to be complete.

**Screenshot checkpoint:** Take a screenshot of `my_first_pipeline.m` open in the MATLAB editor, showing at least the first `bst_process` call and the `bst_report('Start', ...)` line. Save as `lab-28-exercise-1-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| The "Generate .m script" button is greyed out or absent | No files were dragged to Process1, or no processes were added to the pipeline | Drag at least one file to Process1, add at least one process, then look for the Generate button |
| The generated script contains `"double quotes"` around process names | Brainstorm version mismatch or manual editing introduced them | Do not edit the file before this exercise; if they appear in a freshly generated file, note it as an anomaly and flag for your supervisor |
| The file saves inside the Brainstorm database directory | You navigated to the wrong folder in the save dialog | Move the file to your `scripts/` folder outside the database; re-run the generation if needed |
| Only one `bst_process` call appears even though you added two pipeline steps | The second step may not have been added before clicking Generate | Go back to Process1, confirm both steps appear in the pipeline list, then re-generate |

---

### Exercise 28.2: Build a Complete Three-Section Script and Verify the HTML Report

**Task:** Starting from the generated `my_first_pipeline.m`, restructure it into a correctly organized three-section script (header, body, footer), run it on your test subject, and verify that the HTML report captures all process steps.

**Steps:**
1. In the MATLAB editor, open `my_first_pipeline.m`. Save a copy as `my_structured_pipeline.m` in the same `scripts/` folder.
2. In `my_structured_pipeline.m`, locate the existing `bst_report('Start', sFiles)` call. Confirm it appears before all `bst_process` calls. If it does not, cut it and paste it above the first `bst_process` call.
3. Add a comment block immediately above the `bst_report('Start', ...)` line:
   ```matlab
   % ===== HEADER =====
   % Input files are defined above this block.
   % Reporting must start before the first process call.
   ```
4. Add a comment block immediately above the first `bst_process` call:
   ```matlab
   % ===== BODY =====
   ```
5. After the last `bst_process` call, add or confirm the footer section:
   ```matlab
   % ===== FOOTER =====
   ReportFile = bst_report('Save', sFiles);
   bst_report('Export', ReportFile, 'C:/reports/report_structured_pipeline.html');
   ```
   Replace `C:/reports/` with the actual path to your `reports/` folder. Use forward slashes even on Windows, or escape backslashes.
6. Save the file.
7. In MATLAB, type `brainstorm nogui` if Brainstorm is not already running in nogui mode (or keep the GUI open for debugging). Run the script by typing `run('C:/scripts/my_structured_pipeline.m')` substituting your actual path.
8. After the script completes, navigate to your `reports/` folder and open `report_structured_pipeline.html` in a web browser.

**Expected output:**

The file `report_structured_pipeline.html` exists in your `reports/` folder. When opened in a browser it shows:
- A header identifying the protocol and subject name.
- At least two process entries, one for each step in your pipeline, each showing the process name and its parameter values.
- No blank or missing entries — every `bst_process` call that ran must appear in the report.

The MATLAB command window shows no error output from the script. If Brainstorm printed warnings, note them but confirm they did not prevent the report from being generated.

**Screenshot checkpoint:** Take a screenshot of the HTML report open in your browser, showing at least two process entries with their parameter values visible. Save as `lab-28-exercise-2-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| The HTML report file does not appear in the `reports/` folder | The `bst_report('Export', ...)` path contains a backslash that was not escaped, or the folder does not exist | Create the folder manually; use forward slashes in the path string inside the script |
| The HTML report exists but shows only one process entry, not two | `bst_report('Start', ...)` was placed after the first `bst_process` call, so the first step was not captured | Move `bst_report('Start', sFiles)` above the first `bst_process` call and re-run |
| Script errors with "Unrecognized function or variable 'sFiles'" | The file selection logic at the top of the generated script selected zero files (e.g., subject or condition not found) | Open Brainstorm GUI, confirm the subject and files exist, then check the file selection code at the top of the script matches |
| MATLAB reports "process_bandpassfilter not found" or similar | Process name was accidentally changed to double-quoted string, or a typo was introduced during editing | Compare the process name character-by-character against the original generated file; restore single quotes |
| Brainstorm GUI opens when you expected nogui | The `brainstorm nogui` command was not run before executing the script, or Brainstorm was already running in GUI mode | Quit Brainstorm, type `brainstorm nogui` in MATLAB, then run the script |

---

### Exercise 28.3: Add a Subject Loop with Error Handling and QC Assertions

**Task:** Extend `my_structured_pipeline.m` into a two-subject batch script. Introduce a `for` loop over a subject list, `try-catch` error handling, output file tagging, and a QC assertion that warns if fewer than the expected number of output files are produced.

**Steps:**
1. Save a new copy of `my_structured_pipeline.m` as `my_batch_pipeline.m` in your `scripts/` folder.
2. Near the top of the script (before the `bst_report('Start', ...)` line), add a subject list. Use the name of your existing subject for the first entry and a deliberately misspelled name for the second (to trigger the error handler):
   ```matlab
   SubjectList = {'YourRealSubjectName', 'NonExistentSubject99'};
   nSubjects = length(SubjectList);
   ```
   Replace `'YourRealSubjectName'` with the exact subject name as it appears in your Brainstorm database.
3. Wrap the entire body of the script (from `bst_report('Start', ...)` to `bst_report('Save', ...)`) in a `for` loop and a `try-catch` block:
   ```matlab
   for iSubj = 1:nSubjects
       SubjectName = SubjectList{iSubj};
       fprintf('Processing subject %d/%d: %s\n', iSubj, nSubjects, SubjectName);
       try
           % --- HEADER ---
           sFiles = ...; % update file selection to use SubjectName variable
           bst_report('Start', sFiles);

           % --- BODY ---
           sFilesOut = bst_process('CallProcess', 'process_bandpassfilter', sFiles, [], ...
               'highpass', 1, 'lowpass', 40, 'mirror', 0);

           % --- QC assertion ---
           if isempty(sFilesOut)
               warning('Subject %s: no output files produced. Skipping.', SubjectName);
               continue;
           end
           if length(sFilesOut) < 1
               warning('Subject %s: fewer output files than expected (%d).', ...
                   SubjectName, length(sFilesOut));
           end

           % --- FOOTER ---
           ReportFile = bst_report('Save', sFilesOut);
           ReportPath = ['C:/reports/report_' SubjectName '.html'];
           bst_report('Export', ReportFile, ReportPath);
           fprintf('Report saved: %s\n', ReportPath);

       catch ME
           fprintf('ERROR for subject %s: %s\n', SubjectName, ME.message);
       end
   end
   ```
4. Update the file selection code inside the loop to select files belonging to `SubjectName` rather than the hardcoded subject from the original generated script. Use `bst_get('Subject', SubjectName)` to verify the subject exists before selecting files.
5. Add output file tagging by setting the `Comment` field option in your `bst_process` call to include a descriptive label. For a bandpass filter step, add `'comment', 'Filtered_1_40Hz'` to the options list if the process supports it, or set `sFilesOut(1).Comment` to `'Filtered_1_40Hz'` immediately after the process call for inspection purposes.
6. Save and run the script: `run('C:/scripts/my_batch_pipeline.m')`.
7. Observe the MATLAB command window output.

**Expected output:**

The MATLAB command window shows:
```
Processing subject 1/2: YourRealSubjectName
Report saved: C:/reports/report_YourRealSubjectName.html
Processing subject 2/2: NonExistentSubject99
ERROR for subject NonExistentSubject99: <some informative error message>
```

Exactly one HTML report file appears in `reports/`: `report_YourRealSubjectName.html`. No report is created for the nonexistent subject. The script does not crash — it completes the loop and reaches the end of the file even though the second subject failed.

Open `report_YourRealSubjectName.html` in a browser and confirm the process entry appears with its parameters.

**Screenshot checkpoint:** Take a screenshot of the MATLAB command window showing both the success message for the real subject and the error message for the nonexistent subject. Save as `lab-28-exercise-3-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| The script crashes on the second subject instead of catching the error | The `catch ME` block is present but the error occurs outside the `try` block (e.g., in the file selection code before `bst_report('Start', ...)`) | Ensure the entire subject processing block, including file selection, is inside the `try` block |
| Both subjects show errors, including the real subject | The `SubjectName` variable is not being used in the file selection code — the script still uses the hardcoded subject from the original generated script | Locate the file selection code at the top of the script and replace the hardcoded subject name with `SubjectName` |
| Two HTML reports are created even though the second subject does not exist | `bst_report('Save', ...)` and `bst_report('Export', ...)` are outside the `try` block or the `continue` statement is missing | Move the report save/export inside the `try` block after the QC check, and confirm `continue` is reached when `sFilesOut` is empty |
| `bst_get('Subject', 'NonExistentSubject99')` returns an empty struct without throwing an error | This is expected behavior — `bst_get` returns empty for missing subjects rather than throwing | Add an explicit check: `if isempty(sSubject); error('Subject not found: %s', SubjectName); end` before the `bst_report('Start', ...)` call |

---

### Exercise 28.4: Parameter Exploration — Startup Mode and Its Consequences

**Task:** Change the Brainstorm startup mode from `brainstorm nogui` to `brainstorm` (standard GUI mode) and observe what happens when a process that generates a visualization runs inside a script.

**Instructions:**
1. If Brainstorm is running, quit it: type `brainstorm stop` in MATLAB.
2. Restart in standard GUI mode: type `brainstorm` in MATLAB and wait for the GUI to appear.
3. Run `my_structured_pipeline.m` again by typing `run('C:/scripts/my_structured_pipeline.m')`.
4. Observe what happens when the pipeline reaches a step that produces a figure (spectrum, topographic map, or epoch display).
5. Note whether the script pauses waiting for you to close a window, or whether it continues automatically.
6. After observing, quit Brainstorm and restart in `nogui` mode: `brainstorm nogui`.
7. Re-run the same script and confirm it completes without opening any windows.

**Question to answer:** Why does choosing the wrong startup mode turn a batch script into a manually attended process? Explain in 2-3 sentences what specifically blocks execution in GUI mode.

_Your answer:_
> ___

**Expected observation:** In GUI mode, any process step that produces a visualization opens a figure window. MATLAB execution pauses at that step because the figure is a blocking call — the script cannot advance to the next `bst_process` call until the window is dismissed. In `nogui` mode, visualization calls are suppressed and execution proceeds without interruption. The difference is measurable: a 10-subject pipeline that takes 20 minutes in `nogui` mode may require hours of manual window-closing in GUI mode.

**Explanation hint:** If you expected GUI mode to simply produce extra windows without blocking, re-read "Step 1: Start Brainstorm in the Appropriate Mode" in `docs/labs/learning-companion/tutorial-28-scripting-guide.md`. The blocking behavior is specific to figure display calls that wait for user interaction.

---

### Exercise 28.5: Epilepsy Context — Designing a Cohort Script for Interictal vs. Ictal Comparison

**Task:** You are designing a script to compare functional connectivity between interictal and ictal SEEG recordings from a cohort of 30 drug-resistant epilepsy patients. Each patient has two condition folders in the Brainstorm database: `'interictal'` and `'ictal'`. You need the script to select files from each condition separately and apply the same preprocessing pipeline to both.

Write pseudocode (or actual MATLAB) that shows how you would use the `Condition` field of the `sFiles` structure to separate interictal from ictal files after running a preprocessing step. Your answer does not need to be runnable — it must demonstrate that you understand how `Condition` distinguishes file groups.

**Your answer:**
> ___

**Model answer:** After running a preprocessing step that produces output files for multiple conditions, you can use the `Condition` field to separate them:

```matlab
% Run preprocessing on all files for this subject (all conditions)
sFilesAll = bst_process('CallProcess', 'process_bandpassfilter', sFilesRaw, [], options);

% Separate by condition using the Condition field
sFilesInterictal = sFilesAll(strcmp({sFilesAll.Condition}, 'interictal'));
sFilesIctal      = sFilesAll(strcmp({sFilesAll.Condition}, 'ictal'));

% Now apply condition-specific steps
sConnInterictal = bst_process('CallProcess', 'process_connectivity', sFilesInterictal, [], options);
sConnIctal      = bst_process('CallProcess', 'process_connectivity', sFilesIctal,      [], options);
```

The `strcmp({sFilesAll.Condition}, 'interictal')` pattern extracts the `Condition` field from every element of the `sFilesAll` array and returns a logical index. This prevents inadvertently applying ictal connectivity analysis parameters to interictal recordings — a critical correctness requirement in epilepsy network research where the two states have fundamentally different network topology. All such research outputs must be interpreted by a qualified epileptologist and must not be used for standalone clinical decisions.

---

## Reflection Questions

Answer each in 2-5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. **Reproducibility and audit trails:** A script generates an HTML report documenting every processing step. But a colleague points out that the report alone is not sufficient to reproduce the analysis — they also need the script file itself and the Brainstorm version. Do you agree? What specific information does the HTML report capture that the script does not, and what does the script capture that the report does not?

2. **Order dependency in processing chains:** The guide states that filtering must precede epoching, and that the order of `bst_process` calls directly affects the signal processing result. Construct a concrete example from epilepsy SEEG data where swapping two steps in a pipeline would produce numerically different results — not just aesthetically different outputs. Explain the mechanism.

3. **The `clear all` prohibition:** The guide identifies calling `clear all` while Brainstorm is running as a serious risk that can cause the script to process the wrong files silently. Why is a silent failure (processing files without an error message) more dangerous in a clinical research context than an outright crash? What property of the `sFiles` structure makes this failure mode possible?

4. **Scaling from one subject to a cohort:** You have a validated single-subject pipeline that runs correctly in 8 minutes. You now need to process 120 patients. What specific elements from this tutorial would you add to the script before applying it to the full cohort — and why would adding them before running the full cohort, rather than after seeing problems, matter for the integrity of the results?

---

## Self-Assessment

Rate your confidence (1 = not at all, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why each step is necessary, not just what it does: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch: ___/5
- [ ] I understand how this analysis fits into epilepsy research: ___/5
- [ ] I know what can go wrong and how to detect it: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-28-scripting-guide.md`
- The technical companion: `docs/summaries/tutorial-28-scripting-companion.md` (if generated)
- Specifically the section: **Step 3 (Script Structure)** and **Step 7 (Advanced Features)** — these are the sections that explain why the ordering of `bst_report` calls and file tagging are not optional.

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| `my_first_pipeline.m` | `scripts/my_first_pipeline.m` | Auto-generated Brainstorm script template for a two-step pipeline |
| `my_structured_pipeline.m` | `scripts/my_structured_pipeline.m` | Three-section structured script with header, body, and footer |
| `my_batch_pipeline.m` | `scripts/my_batch_pipeline.m` | Production-ready batch script with subject loop, error handling, and QC assertions |
| `report_structured_pipeline.html` | `reports/report_structured_pipeline.html` | HTML audit trail documenting all process steps and parameters for the single-subject run |
| `report_{SubjectName}.html` | `reports/report_{SubjectName}.html` | Per-subject HTML report generated by the batch pipeline |
| Exercise screenshots (3) | `lab-28-exercise-{1,2,3}-{initials}.png` | Visual checkpoints for each exercise |

These outputs are the culmination of the full Brainstorm introductory series. Tutorial 28 is the final tutorial. The batch scripting infrastructure built here is the direct foundation for applying every analysis from Tutorials 1-27 at cohort scale. The natural next step is to design a complete end-to-end pipeline for your specific research question — for example, a connectivity analysis pipeline combining source estimation (Tutorial 22) and time-frequency analysis (Tutorial 24) — wrapped in the subject loop and QC framework built in this lab, and pre-registered on a public repository (e.g., Open Science Framework) before application to a full patient cohort.

---
_Research and education only. Not medical advice. Consult qualified epileptologists and neurosurgeons for all clinical decisions. Source: [Brainstorm Tutorial 28 — Scripting](https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting)_
