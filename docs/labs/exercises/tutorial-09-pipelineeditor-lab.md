# Lab Notebook: Tutorial 9 — Select Files and Run Processes (Pipeline Editor)

> **Estimated time:** 60–75 minutes
> **Difficulty:** Beginner
> **Dataset required:** Tutorial dataset from Tutorial 4 (ChannelFile) — the same Brainstorm protocol must be active
> **Download:** Use the dataset from Tutorial 1: sample_introduction.zip (https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol)
> **Medical disclaimer:** Research and education only. No pipeline output, report, or analysis produced in this lab constitutes medical advice. Epilepsy diagnosis, seizure onset zone identification, and surgical outcome prediction require qualified medical professionals. These exercises are not clinical tools.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Select a specific subset of recording files in Process1 using drag-and-drop and the Filter tool, and verify the correct file count in the bracket display.
2. Assemble a multi-step preprocessing pipeline in the correct order, save it as a `.mat` file, reload it in a fresh session, and generate a corresponding Matlab `.m` script.
3. Read a Brainstorm HTML pipeline report and identify whether any warnings or errors occurred, and match the processed file count in the report to the Process1 file count.
4. Write and execute an advanced Boolean database search query that retrieves exactly the files you specify and no others.
5. Run two variants of the same pipeline with distinct tags and confirm that the resulting output files are unambiguously distinguishable in the database explorer.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists and is active (check the protocol dropdown in the Brainstorm main window)
- [ ] Tutorial 4 (ChannelFile) is complete: recording files exist under at least one subject in the database explorer
- [ ] Tutorial 5 (ReviewRaw) is complete: you have viewed at least one raw continuous recording in Brainstorm
- [ ] Dataset file accessible: `sample_introduction.zip` contents imported into your protocol
- [ ] Previous tutorial outputs: at least one recording file visible under a subject in the database tree

---

## Exercises

### Exercise 9.1: Populate Process1 and Verify File Count

**Task:** Load all recording files from your subject into the Process1 tab, confirm the bracket count is correct, then use the Filter tool to narrow the selection — first by name, then by parent name — and verify that the count changes as expected.

**Steps:**
1. In the Brainstorm main window, locate the **Process1** tab at the bottom of the interface.
2. In the database explorer tree, expand your subject folder so you can see the recording files underneath it.
3. Click and drag the entire subject folder (or individual recording files) and drop it into the blank Process1 area. Release the mouse over the panel.
4. Note the number shown in the bracket next to the Process1 tab — for example, `Process1 [3]`. Write this number down: ___
5. Click the **Recordings** type toggle button and confirm the count matches your expectation for how many raw recording files the subject has.
6. Now locate the **Filter** search box above the Process1 file list. Set the search target to **Names** and the mode to **Select**.
7. Type a partial string that matches at least one file name in your list (for example, part of the condition name). Note the new bracket count: ___
8. Clear the filter text and confirm the bracket count returns to its original value: ___
9. Change the search target to **Parent names**, type your subject's name, and confirm the count is the same as the full list (since all files in Process1 belong to that subject).
10. Clear the filter before proceeding to Exercise 9.2.

**Expected output:**
The Process1 bracket count changes each time you apply or clear a filter. After step 4, the count matches the total number of recording files under the subject. After step 7, the count is less than or equal to the original count. After step 8, the count returns to the original value. The file list at all stages shows only recordings, not channel files or other non-recording items.

**Screenshot checkpoint:** Take a screenshot of the Process1 panel with the filter active (step 7) showing the reduced file count. Save it as `lab-09-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Bracket count is lower than the number of recording files you see in the database tree | A channel file was accidentally dragged into Process1 (silently ignored) or the Recordings type toggle is hiding some files | Click each type toggle (Recordings, Sources, Time-frequency, Other) to find which type is suppressed; re-drag the files, excluding the channel file |
| Filter does not reduce the count even though some file names clearly match | Filter mode is set to Exclude instead of Select, or the search target (Names vs. Parent names) is wrong | Check the mode toggle and search target dropdown; switch to Select mode |
| Bracket count does not return to its original value after clearing the filter | The filter text field still contains characters (possibly a space) | Click inside the filter text field and use Ctrl+A then Delete to fully clear it |
| Dragging files does nothing — they do not appear in Process1 | You are dragging a channel file or a folder type that Process1 does not accept | In the database tree, expand the folder and drag the individual recording files rather than the channel file node |

---

### Exercise 9.2: Build, Save, and Reload a Pipeline

**Task:** Open the Pipeline editor, add two processes in a specific order, save the pipeline as a `.mat` file, close and reopen the editor, reload the file, and confirm all steps survived the save-load cycle. Then generate a Matlab `.m` script from the saved pipeline.

**Steps:**
1. With at least one recording file in Process1 from Exercise 9.1 (re-add if needed), click the **Run** button in the Process1 panel. The Pipeline editor window opens.
2. In the Pipeline editor, click **Add process**. The process browser opens.
3. Navigate to the **Standardize** category (or use the search box) and add the process **Standardize > Uniform time vector** (if available for your data type), or add any available process from the **File** category such as **File > Add tag**.
4. Return to the process browser and add a second process from the **File** category: **File > Add tag**. Configure the tag text as `lab09test`.
5. Confirm the Pipeline editor shows exactly two processes in order: the first process first, then the Add tag process second.
6. Click the **Save** button in the pipeline toolbar. Choose a save location you can find (for example, your Desktop or Documents folder). Name the file `lab09_pipeline_v1.mat`. Click Save.
7. Close the Pipeline editor entirely (click the X or close button on the Pipeline editor window).
8. Click **Run** again in Process1 to reopen a fresh Pipeline editor. It should open empty.
9. Click **Load** in the pipeline toolbar. Navigate to `lab09_pipeline_v1.mat` and open it.
10. Confirm the pipeline list now shows the same two processes in the same order as before closing.
11. Click **Generate .m script** in the pipeline toolbar. Save the script as `lab09_pipeline_v1.m` in the same folder as the `.mat` file.
12. Open the `.m` file in any text editor. Count the number of `bst_process('CallProcess', ...)` blocks.

**Expected output:**
After step 6, a file named `lab09_pipeline_v1.mat` exists in your chosen location. After step 10, the Pipeline editor shows exactly two processes with the same names and parameter values as you configured. After step 11, a file named `lab09_pipeline_v1.m` exists in the same location. After step 12, the `.m` file contains exactly **two** `bst_process('CallProcess', ...)` blocks — one per pipeline process. The tag string `lab09test` appears in the second block's parameter section.

**Screenshot checkpoint:** Take a screenshot of the Pipeline editor immediately after reloading (step 10) showing both processes listed. Save it as `lab-09-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| After loading the `.mat` file, the pipeline shows fewer processes than expected | The `.mat` file was saved before all processes were added — an earlier partial save overwrote the intended one | Delete the `.mat` file, reassemble the pipeline from scratch, and save again only after all processes are added |
| The generated `.m` file contains fewer `bst_process` blocks than the number of pipeline processes | A process was added but had an incompatible data type and was silently skipped during script generation | Check the Pipeline editor for greyed-out processes; remove any incompatible ones and regenerate the script |
| The Load button is not visible in the pipeline toolbar | The Pipeline editor did not open in its full-width view | Resize the Pipeline editor window horizontally; all toolbar buttons should become visible |
| Saving the `.mat` file produces no file on disk | The target folder does not have write permissions | Choose a different save location (Desktop or Documents) where you have write access |

---

### Exercise 9.3: Read and Interpret the Pipeline Report

**Task:** Run the pipeline from Exercise 9.2 on your Process1 file list. Open the HTML report that is generated. Locate the file count in the report and compare it to the Process1 bracket count. Identify whether any warnings appear and determine their cause.

**Steps:**
1. Ensure your Process1 tab has at least one recording file loaded (re-add from the database tree if needed). Note the bracket count: ___
2. With the pipeline from Exercise 9.2 loaded in the Pipeline editor (reload `lab09_pipeline_v1.mat` if the editor is empty), click the **Run** button inside the Pipeline editor to execute it.
3. Wait for execution to complete. Brainstorm may show a progress bar.
4. After execution finishes, the report viewer may open automatically. If it does not, open it via **File > Report viewer** in the Brainstorm main menu.
5. In the report, find and record:
   - The **execution date and time**: ___
   - The **total processing duration**: ___
   - The **number of files listed as processed**: ___
   - Whether any lines are marked **Warning** or **Error**: ___
6. Compare the number of files processed in the report (step 5, third bullet) with the bracket count from step 1. They must match.
7. If any warnings appear, read the warning text and note which process generated it: ___
8. Find the report HTML file on disk. It is saved to `$HOME/.brainstorm/reports/` (on Windows, `$HOME` is typically `C:\Users\{your-username}`). Confirm the file exists at that path.

**Expected output:**
The HTML report opens in a browser or Brainstorm's built-in viewer. The report contains an execution timestamp, a process list matching the two pipeline steps from Exercise 9.2, and a file list. The number of files listed as processed equals the Process1 bracket count from step 1. If the pipeline ran cleanly, no Warning or Error lines appear. The `.html` report file exists on disk at `%USERPROFILE%\.brainstorm\reports\` with a timestamp in its filename.

**Screenshot checkpoint:** Take a screenshot of the open HTML report showing the process list and file count. Save it as `lab-09-exercise-3-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The report shows fewer files processed than the Process1 bracket count | One or more files failed or were skipped — this is a silent failure | Read the Warning or Error section of the report carefully; the failed file's name should appear with an error message |
| The Report viewer does not open automatically and File > Report viewer opens an empty viewer | No pipeline has been run in this Brainstorm session yet, or the report path is wrong | Navigate manually to `%USERPROFILE%\.brainstorm\reports\` and open the most recently dated `.html` file in a web browser |
| The report HTML file does not exist on disk after running | Brainstorm wrote the report to a different location (non-default HOME) | In the Brainstorm main window, go to File > Report viewer — the title bar or header of the viewer may show the actual file path |
| A warning appears saying "File already processed" or similar | The same process has been run on these files before; the output exists and Brainstorm is noting a potential overwrite | This is expected behavior on a second run; for this exercise, note the warning text and continue |

---

### Exercise 9.4: Advanced Database Search with Boolean Queries

**Task:** Use the Brainstorm database search interface to write three increasingly specific search queries. For each query, verify the result count is what you expect, then drag the results into Process1.

**Steps:**
1. In the Brainstorm main window, click the **magnifying glass** icon to open the database search interface.
2. **Query A — broad search:** Type the query `[name CONTAINS "Sub"]` (substitute a string that is present in at least one of your file or subject names — check the database tree first). Run the search. Note the result count: ___
3. **Query B — exact match:** Modify the query to use `EQUALS` instead of `CONTAINS`. Type `[name EQUALS "Sub01"]` (substitute your subject's exact name as shown in the database tree). Run the search. Note the result count: ___
4. **Query C — combined Boolean:** Write a query that finds files whose name contains a term present in your data AND excludes files of a specific type. Use the structure:
   `[name CONTAINS "raw"] AND NOT [type EQUALS "channel"]`
   Adjust the name string to match your actual files. Run the search. Note the result count: ___
5. Verify Query C: take the result count from Query C and manually count the matching files in the database tree to confirm the query is correct.
6. From the search results of Query C, drag the resulting files into the Process1 tab. Confirm the bracket count in Process1 matches the result count from Query C.
7. Run a deliberately wrong query — for example, `[name CONTAINS "xyzzy_nonexistent"]`. Confirm the result count is zero.

**Expected output:**
Query A returns one or more files. Query B returns either zero files (if no file is named exactly "Sub01") or exactly the files with that precise name. Query C returns a non-zero count that is less than or equal to Query A's count. The deliberate wrong query (step 7) returns exactly zero results. After step 6, the Process1 bracket count equals Query C's result count.

**Screenshot checkpoint:** Take a screenshot of the search interface showing the Query C result tab with the file list visible. Save it as `lab-09-exercise-4-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Query syntax error — search returns no results when results are expected | The case of keywords is wrong: `searchFor` terms must be lowercase (`name`, `type`, `path`, `parent`) and `EQUALITY` terms must be uppercase (`CONTAINS`, `EQUALS`) | Check: `[name CONTAINS "Sub"]` not `[Name contains "Sub"]` |
| AND and OR combined in the same bracket produce an error | Brainstorm does not allow mixing AND and OR within the same parenthetical block | Restructure using nested parentheses: `([name CONTAINS "a"] AND [name CONTAINS "b"]) OR [name CONTAINS "c"]` |
| Query C returns more results than expected | The name string in Query C matches more files than you anticipated (substring match) | Switch from `CONTAINS` to `EQUALS` for the name clause, or use a more specific substring |
| Dragging search results into Process1 shows fewer files than the search result count | Some of the search results are channel files (which Process1 silently ignores) | Add `AND NOT [type EQUALS "channel"]` to your query to exclude channel files before dragging |

---

### Exercise 9.5: Tag Two Pipeline Variants and Distinguish Their Outputs

**Task:** Run two variants of a simple one-step pipeline on the same source file, each with a different tag. Confirm that both output files coexist in the database with distinct names, and then re-select each set by its tag.

**Steps:**
1. Load one recording file into Process1 (just one file, from the database tree).
2. Click **Run** to open the Pipeline editor.
3. Add a single process: **File > Add tag**. In the tag configuration, enter the string `variant_A`.
4. Run the pipeline (click the Run button inside the Pipeline editor). Wait for completion.
5. In the Brainstorm database explorer, locate the output file. Its displayed name should now include `variant_A`. Write the full displayed name here: ___
6. Now load the **same original source file** into Process1 again (drag from the database tree, not the tagged output).
7. Open the Pipeline editor, add **File > Add tag** again, but this time enter the tag string `variant_B`.
8. Run the pipeline. Wait for completion.
9. In the database explorer, confirm that two output files now exist for that source: one with `variant_A` in its name and one with `variant_B` in its name.
10. To re-select by tag: in the process browser, navigate to **File > Select files: By tag**. Enter `variant_A`. Confirm the resulting Process1 list contains only the `variant_A` file.
11. Repeat step 10 for `variant_B` and confirm only the `variant_B` file is selected.

**Expected output:**
After step 5, at least one file in the database explorer displays a name containing `variant_A`. After step 9, two distinct files are visible — one for each variant tag — neither of which overwrites the other. After step 10, Process1 contains exactly one file (the `variant_A` file). After step 11, Process1 contains exactly one file (the `variant_B` file). The tag re-selection in steps 10–11 demonstrates that each variant is independently addressable.

**Screenshot checkpoint:** Take a screenshot of the database explorer showing both tagged output files (variant_A and variant_B) coexisting under the same subject. Save it as `lab-09-exercise-5-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Both pipeline runs produce files with identical names — no tag visible | The Add tag process was configured but the tag text field was left empty, or the process did not execute | Open the pipeline report and confirm the Add tag step ran; re-run with a non-empty tag string |
| The second run (variant_B) overwrites or replaces the first run's file (variant_A) | You added the second tag to the already-tagged output file rather than to the original source file | In step 6, ensure you drag the original pre-tagged source file from the database tree — not the variant_A output |
| File > Select files: By tag returns zero files | The tag string does not exactly match what was appended (case mismatch or trailing space) | Check the exact tag string as shown in the database explorer and re-enter it precisely |
| The database explorer does not show the new tagged files after the pipeline runs | The database view has not refreshed | Right-click in the database tree and choose Refresh, or press F5 if supported |

---

### Exercise 9.6: Epilepsy Research Context

**Task:** You are preparing to process SEEG recordings from 12 patients in a multi-center epilepsy study. Each patient has five interictal files and three ictal files, named with the pattern `{subject-id}_interictal_{n}.mat` and `{subject-id}_ictal_{n}.mat`. You need to run a preprocessing pipeline on only the interictal files from all patients, save the pipeline for distribution to a collaborating center, and generate a script for unattended server processing. Outline how you would accomplish this using only the tools introduced in Tutorial 9. Then answer the question that follows.

**Instructions:**
1. Think through the following sub-questions, writing your answers in the spaces below:
   - Which file selection method (drag-and-drop filter, advanced search, or a combination) would you use to load only the interictal files from all 12 patients into Process1? Why?
   - What tag string would you add to the pipeline to distinguish the interictal output from any future ictal output?
   - Why is it critical to save the `.mat` pipeline file before generating the `.m` script, specifically in the context of distributing the pipeline to a collaborating center?
   - What would you look for in the pipeline report to confirm that all 60 interictal files (12 patients × 5 files) were processed — and none of the 36 ictal files was accidentally included?

2. Write a search query that would retrieve exactly the interictal files from subject `sub-07`, assuming the file naming convention described above.

**Your answers:**

Sub-question 1 (file selection method):
> ___

Sub-question 2 (tag string):
> ___

Sub-question 3 (why save .mat before generating .m):
> ___

Sub-question 4 (what to look for in the report):
> ___

Search query for sub-07 interictal files:
> ___

**Model answer:** Use the advanced search query `[parent EQUALS "sub-07"] AND [name CONTAINS "interictal"]` to retrieve interictal files from subject 07. Across all 12 patients, use the Process1 Filter with target "Names", mode "Select", and filter string "interictal" — after loading all patient folders — to reduce the selection to interictal files only. Tag the output with a string encoding the condition and pipeline version, such as `interictal_preproc_v1`. The `.mat` file must be saved before generating the script because the script is a one-way export that cannot be reloaded into the Pipeline editor; the collaborating center needs the `.mat` file to verify and adjust parameters if needed. In the report, confirm that exactly 60 files appear in the processed list and that no file names contain "ictal" without also containing "interictal" as a substring (the filter or search query should have excluded pure ictal files). The file count of 60 is the ground-truth check.

---

## Reflection Questions

Answer each question in 2–5 sentences. These require genuine understanding — they cannot be answered by restating the steps.

1. The guide states that filtering should always be applied to continuous recordings before epoching. Explain why this ordering rule exists in terms of what a digital filter actually does at the boundaries of a data segment. What would a researcher observe in the data if this rule were violated?

2. A colleague argues that saving pipelines in `.mat` files is unnecessary overhead — they prefer to write the parameter values in a lab notebook and re-enter them manually each time. Identify two specific ways this approach could introduce scientific errors that would be undetectable without a saved pipeline file.

3. The pipeline report is described as part of the "data provenance chain." What does provenance mean in the context of neuroimaging data, and why would a journal reviewer or institutional review board specifically need access to it — rather than just seeing the final processed data?

4. You run an advanced search with `[name CONTAINS "ictal"]` and expect 36 files. You receive 60. Describe two plausible explanations for why the query returned more files than expected, and explain how you would reformulate the query to fix each explanation.

5. Tutorial 10 (ArtifactsFilter) will teach notch filtering and bandpass filtering. Given what you learned in Tutorial 9 about pipeline ordering, where in a standard preprocessing pipeline should the notch filter appear relative to the bandpass filter, and why? (Answer based on signal processing principles introduced in Tutorial 9, not prior knowledge.)

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what the Pipeline Editor accomplishes without looking at any notes: ___/5
- [ ] I understand why process ordering matters and can give a concrete example of what goes wrong if the order is incorrect: ___/5
- [ ] I could reproduce this analysis — file selection, pipeline assembly, save, load, report review — on a new dataset from scratch: ___/5
- [ ] I understand how the Pipeline Editor enables reproducible epilepsy research across multiple patients and sites: ___/5
- [ ] I know what can go wrong (silent failures, filter collisions, file count mismatches) and how to detect each problem: ___/5
- [ ] I can write a correctly formed advanced search query for a specific file subset: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-09-pipelineeditor-guide.md`
- The technical companion: `docs/summaries/tutorial-09-pipelineeditor-companion.md`
- Specifically the sections: "Step 3: Add and Order Processes" (for ordering questions), "Step 6: Review the Pipeline Report" (for report reading), and "Step 7: Advanced Database Search" (for query syntax)

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| `lab09_pipeline_v1.mat` | Chosen save folder (Desktop or Documents) | The complete pipeline configuration that can be reloaded into any Brainstorm session |
| `lab09_pipeline_v1.m` | Same folder as the `.mat` file | The auto-generated Matlab script equivalent of the pipeline, ready for unattended server execution |
| Pipeline HTML report | `%USERPROFILE%\.brainstorm\reports\` (timestamped filename) | The execution audit log showing which files were processed, warnings, and duration |
| `lab-09-exercise-1-{your-initials}.png` | Your screenshots folder | Process1 with active filter showing reduced file count |
| `lab-09-exercise-2-{your-initials}.png` | Your screenshots folder | Pipeline editor after successful save-load cycle |
| `lab-09-exercise-3-{your-initials}.png` | Your screenshots folder | HTML report showing process list and file count |
| `lab-09-exercise-4-{your-initials}.png` | Your screenshots folder | Advanced search results tab with Boolean query |
| `lab-09-exercise-5-{your-initials}.png` | Your screenshots folder | Database explorer showing two tagged output variants coexisting |
| Tagged output files (variant_A, variant_B) | Brainstorm database explorer, under your subject | Demonstration that distinct pipeline variants produce independently addressable outputs |

These outputs will be used in **Tutorial 10 — ArtifactsFilter** as inputs: the pipeline skills practiced here (Process1 file selection, pipeline assembly, save/load, report review) are the infrastructure within which the notch and bandpass filter processes from Tutorial 10 will be added as the first substantive steps of your standard EEG/SEEG preprocessing pipeline.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 9 — PipelineEditor](https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor)_
