# Tutorial 9: Select Files and Run Processes — Concepts

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor
**Tutorial number:** 9
**Extraction quality:** partial
**Extracted:** 2026-05-04

---

## Overview

This tutorial introduces Brainstorm's graphical batching system — the Pipeline Editor — which allows users to select files from the database explorer, assemble ordered chains of signal processing operations, and execute them as a batch. It also covers advanced database search, pipeline saving, Matlab script generation, and the report viewer for execution auditing.

**Prerequisites:**
- Tutorial 1: CreateProtocol
- Tutorial 4: ChannelFile
- Tutorial 5: ReviewRaw
- Familiarity with the Brainstorm database explorer

---

## Steps with Ten Dimensions

### Step 1: Selecting Files to Process

| Dimension | Detail |
|---|---|
| **What** | Drag and drop files or folders from the database explorer into the Process1 tab to assemble a batch processing list. |
| **Why** | Without selecting files first, no process can be run; the file list defines the scope of any subsequent pipeline operation. |
| **Input** | Any data files in the Brainstorm database explorer (recordings, sources, time-frequency); channel files cannot be dropped here. |
| **Output** | A populated Process1 file list showing total selected file count in brackets. |
| **Key Parameters** | File type toggle buttons: Recordings, Sources, Time-frequency, Other |
| **Common Mistakes** | Attempting to drag channel files into Process1; not checking file count before running pipeline. |
| **Clinical Relevance** | Batch selection enables uniform processing of multiple patient recording sessions, critical for reproducible epilepsy research pipelines. |
| **Mathematical Basis** | N/A — UI configuration step |
| **Limitations** | Channel files cannot be added; files from different data types may require separate runs. |
| **Related Concepts** | Process2 tab, Database explorer, Pipeline editor |

---

### Step 2: Filter by Name

| Dimension | Detail |
|---|---|
| **What** | Use the Filter search box to include or exclude files from the selection based on name, path, or parent name patterns. |
| **Why** | Large datasets require selective processing; filtering prevents unwanted files from entering the pipeline without manual removal. |
| **Input** | Populated Process1 file list; a search string or pattern. |
| **Output** | Reduced or targeted file selection matching filter criteria. |
| **Key Parameters** | Search target (File paths, Names, Parent names); Mode (Select, Exclude); Case sensitivity toggle |
| **Common Mistakes** | Forgetting to reset filters between pipeline runs, causing unintended file subsets. |
| **Clinical Relevance** | Indirect — enables selection of condition-specific or patient-specific recording subsets. |
| **Mathematical Basis** | N/A — UI configuration step |
| **Limitations** | Boolean mixing of AND and OR in the same filter block is not supported in the GUI. |
| **Related Concepts** | Advanced search queries, Boolean operators, Database search |

---

### Step 3: Selecting and Ordering Processes

| Dimension | Detail |
|---|---|
| **What** | Click Run to open the Pipeline editor, then add, reorder, and configure processes to execute sequentially on selected files. |
| **Why** | Processes must be applied in the correct order because the output of one step feeds the next. |
| **Input** | Populated Process1 list; at least one compatible process for the current data type. |
| **Output** | A configured pipeline displayed in the Pipeline editor ready for execution. |
| **Key Parameters** | Process selection from categorized menus; arrow buttons for reordering; Delete/[X] for removal |
| **Common Mistakes** | Adding processes incompatible with the current data type (appear greyed out); wrong process order. |
| **Clinical Relevance** | Indirect — reproducible ordering of preprocessing steps is essential for multi-subject epilepsy analysis. |
| **Mathematical Basis** | N/A — UI configuration step |
| **Limitations** | Grey menu items indicate incompatibility; no automatic dependency checking between processes. |
| **Related Concepts** | Process functions, plugin architecture, brainstorm3/toolbox/process/functions/ |

---

### Step 4: Saving and Loading Pipelines

| Dimension | Detail |
|---|---|
| **What** | Save the assembled pipeline configuration to a .mat file or load a previously saved pipeline for reuse. |
| **Why** | Saving pipelines ensures reproducibility and allows the same processing chain to be applied consistently across sessions or subjects. |
| **Input** | A configured pipeline in the Pipeline editor. |
| **Output** | A .mat file containing the pipeline definition, or a reloaded pipeline configuration. |
| **Key Parameters** | Save format: .mat; alternative: export as .m Matlab script |
| **Common Mistakes** | Generating a Matlab script before saving the pipeline — scripts cannot be reloaded into the pipeline editor. |
| **Clinical Relevance** | Indirect — standardized pipelines enable inter-site reproducibility in multi-center epilepsy studies. |
| **Mathematical Basis** | N/A — UI configuration step |
| **Limitations** | Generated .m scripts are one-way exports; they cannot be reloaded into the Pipeline editor. |
| **Related Concepts** | Automatic script generation, Matlab scripting, Reproducibility |

---

### Step 5: Automatic Script Generation

| Dimension | Detail |
|---|---|
| **What** | Generate a Matlab .m script from the current pipeline that can be run from Matlab or from the pipeline editor Run button. |
| **Why** | Scripting enables fully automated batch processing without GUI interaction, required for large dataset pipelines. |
| **Input** | A fully configured pipeline with at least one process. |
| **Output** | A Matlab .m script file with one block per process and embedded input file list. |
| **Key Parameters** | None beyond the pipeline state at time of generation |
| **Common Mistakes** | Trying to reload a generated script back into the pipeline editor (not supported); generating before saving. |
| **Clinical Relevance** | Indirect — automated scripting supports reproducible cohort-level processing in epilepsy outcome research. |
| **Mathematical Basis** | N/A — UI configuration step |
| **Limitations** | Scripts cannot be reloaded; pipeline must be saved separately before script generation. |
| **Related Concepts** | Pipeline saving, Scripting tutorial, Batch processing |

---

### Step 6: Report Viewer

| Dimension | Detail |
|---|---|
| **What** | Open the HTML report viewer to review execution results, warnings, errors, file lists, and processing duration for a completed run. |
| **Why** | Silent errors or warnings may go unnoticed without report review, leading to corrupted downstream results. |
| **Input** | A completed pipeline execution. |
| **Output** | HTML report at $HOME/.brainstorm/reports/ containing execution date, duration, processes, files, warnings, errors. |
| **Key Parameters** | None — display tool |
| **Common Mistakes** | Not reviewing warnings; skipping report review when pipeline appears to complete normally. |
| **Clinical Relevance** | Indirect — report auditing is required for quality assurance in any publishable neuroimaging study. |
| **Mathematical Basis** | N/A — UI configuration step |
| **Limitations** | [CONTENT GAP: specific warning categories not enumerated in source] |
| **Related Concepts** | Error management, Pipeline execution, Quality control |

---

### Step 7: Advanced Database Search

| Dimension | Detail |
|---|---|
| **What** | Use the magnifying glass search interface to query the Brainstorm database using structured query strings with Boolean operators. |
| **Why** | Large databases with hundreds of files require programmatic search to locate specific file subsets efficiently. |
| **Input** | An active Brainstorm protocol with files in the database. |
| **Output** | A filtered view of database files matching the query, displayed in a separate tab. |
| **Key Parameters** | SearchFor: name/type/path/parent; Equality: CONTAINS/EQUALS variants; Boolean: AND/OR/NOT |
| **Common Mistakes** | Mixing AND and OR in the same parenthetical block (not allowed); wrong case for keywords. |
| **Clinical Relevance** | Indirect — enables systematic retrieval of condition-specific files across large multi-session epilepsy datasets. |
| **Mathematical Basis** | N/A — UI configuration step |
| **Limitations** | AND and OR cannot be mixed within the same parenthetical block. [CONTENT GAP: full GUI limitations list] |
| **Related Concepts** | Filter by name, Boolean logic, Database explorer |

---

### Step 8: Controlling Output File Names with Tags

| Dimension | Detail |
|---|---|
| **What** | Add the File > Add tag process after other processes to append a custom string tag to output file names. |
| **Why** | Without tags, multiple runs with different parameters produce identically named files causing confusion. |
| **Input** | Pipeline with at least one process preceding the tag step. |
| **Output** | Output files with appended tag strings enabling re-selection by tag. |
| **Key Parameters** | Tag string (user-defined) |
| **Common Mistakes** | Not tagging files when running the same pipeline with different parameters. |
| **Clinical Relevance** | Indirect — tagging enables condition-coded file organization needed for multi-condition epilepsy analysis. |
| **Mathematical Basis** | N/A — UI configuration step |
| **Limitations** | Tags appended to file comment strings; underlying file naming may differ from displayed name. |
| **Related Concepts** | Pipeline saving, File management, Select files with tag |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Pipeline editor | Brainstorm's graphical interface for assembling, configuring, and executing ordered sequences of signal processing operations. | software |
| Process1 tab | The lower panel in Brainstorm where a single list of files is assembled for sequential processing. | software |
| Process2 tab | A variant accepting two separate file lists for operations requiring two inputs (e.g., comparisons). | software |
| Plugin architecture | Design pattern where each process is an independent Matlab function in brainstorm3/toolbox/process/functions/, auto-detected at startup. | software |
| Report viewer | Brainstorm's HTML report interface displaying execution details, warnings, and errors for a completed pipeline run. | software |
| Advanced search query | A structured text query using SearchFor, Equality, and Boolean operators to retrieve specific files from the Brainstorm database. | software |
| Edge effect (transient) | The unreliable signal segment at the start and end of a filtered time series caused by the filter's impulse response. | signal |

---

## Menu Paths

- `File > Report viewer`
- `File > Save snapshot`
- `File > Send report by email`
- `File > Add tag`
- `File > Select files: By tag`
- `Pipeline toolbar > Load`
- `Pipeline toolbar > Save`
- `Pipeline toolbar > Save as .mat matrix`
- `Pipeline toolbar > Generate .m script`
- `Pipeline toolbar > Delete`
- `Pipeline toolbar > Reset options`

---

## Parameters Table

| Parameter | Value | Notes |
|---|---|---|
| Search query format | `[searchFor EQUALITY NOT "value"]` | Square bracket syntax for advanced database search |
| File type toggle | Recordings / Sources / Time-frequency / Other | Filters Process1 count display |
| Search mode | Select / Exclude | Whether filter includes or removes matching files |

---

## File Formats

| Format | Description |
|---|---|
| .mat | Pipeline save format; also used for Brainstorm data files |
| .m | Generated Matlab script (one-way export, cannot be reloaded) |
| .bst | Brainstorm binary data format |

---

## Concept Connections

| From | To | Relationship |
|---|---|---|
| Process1 tab | Pipeline editor | enables |
| Pipeline editor | Automatic script generation | enables |
| Pipeline saving | Reproducibility | enables |
| Plugin architecture | Custom process development | enables |
| Advanced search | Filter by name | is_a_type_of |

---

## Uncertainty and Content Gaps

- `[UNEXTRACTABLE: details about GUI limitations not fully captured in extraction]`
- `[CONTENT GAP: full list of GUI search limitations not documented in source]`
- `[CONTENT GAP: Process2 tab usage not described in this tutorial]`

---

_Research and education only. Not medical advice._
