# Tutorial 28: Scripting — Structured Concept Summary

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
**Tutorial number:** 28
**Authors:** Not specified in raw source
**Extraction quality:** partial — WebFetch summarized content; full code listings and detailed UI steps may be incomplete
**Extracted:** 2026-05-04

---

## Overview

This tutorial teaches how to create automated MATLAB analysis pipelines for neuroimaging studies using Brainstorm scripts. In a typical study with tens or hundreds of subjects, manual analysis is infeasible — scripting enables batch processing, parallel execution, HPC cluster deployment, and automated quality control reporting.

---

## Prerequisites

- Tutorials 1-27 (full Brainstorm tutorial series)
- MATLAB programming knowledge
- Tutorial 9 (Pipeline Editor) — process pipeline understanding
- Familiarity with Brainstorm database structure (subjects, studies, conditions, files)

---

## Major Steps with Ten-Dimensions Analysis

### Step 1: Start Brainstorm in Appropriate Mode

| Dimension | Detail |
|---|---|
| **What** | Launches Brainstorm in the correct mode for the execution context |
| **Why** | Different contexts (interactive, batch, HPC) require different startup modes; wrong mode may fail |
| **Input** | MATLAB installation; Brainstorm installation |
| **Output** | Brainstorm instance in selected mode |
| **Parameters** | startup_mode (see table below) |
| **Common Mistakes** | Running interactive GUI on a headless compute node |
| **Clinical Relevance** | Cluster execution enables large-scale epilepsy cohort processing |
| **Mathematical Basis** | N/A — startup configuration |
| **Limitations** | Server mode requires compiled Brainstorm with MATLAB Runtime |
| **Related Concepts** | MATLAB Runtime, HPC cluster, batch processing, headless mode |

**Startup modes:**
| Command | Mode | Use case |
|---|---|---|
| `brainstorm` | Regular GUI | Interactive analysis |
| `brainstorm nogui` | Silent, hidden interface | Batch on local machine |
| `brainstorm server` | Headless | HPC cluster execution |
| `brainstorm <script.m>` | Execute script and quit | Automated pipeline |
| `brainstorm <script.m> <params>` | Execute with parameters | Parameterized pipeline |

---

### Step 2: Generate Script Template from Process Pipeline

| Dimension | Detail |
|---|---|
| **What** | Selects files and processes in Process1/Process2 tabs, then clicks 'Generate .m script' |
| **Why** | Generates syntactically correct template with exact process names and parameter structures |
| **Input** | Files selected in Process1/Process2; configured process pipeline |
| **Output** | .m MATLAB script file with correct process calls |
| **Parameters** | None |
| **Common Mistakes** | Using the generated script as-is without adding multi-subject looping |
| **Clinical Relevance** | Ensures automated pipeline matches manually validated analysis |
| **Mathematical Basis** | N/A — code generation step |
| **Limitations** | [CONTENT GAP: Exact UI steps for Generate .m script not fully captured in source] |
| **Related Concepts** | Pipeline editor, Process1, Process2, bst_process, script template |

---

### Step 3: Understand Script Structure

| Dimension | Detail |
|---|---|
| **What** | Organizes a Brainstorm script into three sections: Header (inputs + report start), Body (process calls), Footer (save + export report) |
| **Why** | Structured format ensures consistent reporting, reproducibility, and proper QC |
| **Input** | MATLAB with Brainstorm running |
| **Output** | Structured .m script producing analysis results and an HTML report |
| **Parameters** | bst_report('Start'), bst_process('CallProcess', ...), bst_report('Save'), bst_report('Export') |
| **Common Mistakes** | Forgetting to start reporting before process calls; not exporting report |
| **Clinical Relevance** | Automated reports provide audit trails for clinical research pipelines |
| **Mathematical Basis** | N/A — script architecture |
| **Limitations** | Script must run with Brainstorm already started in appropriate mode |
| **Related Concepts** | bst_report, bst_process, CallProcess, HTML report, QC |

**Script skeleton:**
```matlab
% Header
SubjectNames = {'Subject01'};
bst_report('Start', sFiles);

% Body
output_files = bst_process('CallProcess', process_name, input_files_A, input_files_B, options_list);

% Footer
ReportFile = bst_report('Save', sFiles);
bst_report('Export', ReportFile, 'path/to/report.html');
```

**Process call variants:**
```matlab
% Two-input process (e.g., contrast A vs B)
output = bst_process('CallProcess', process_name, input_A, input_B, options);

% Single-input process
output = bst_process('CallProcess', process_name, input, options);
```

---

### Step 4: Query and Modify the Database

| Dimension | Detail |
|---|---|
| **What** | Uses bst_get() and bst_set() to navigate the database, find subjects/studies/files, and modify configurations |
| **Why** | Scripted pipelines must navigate the database without GUI; correct navigation prevents operating on wrong files |
| **Input** | Brainstorm database with initialized protocols, subjects, studies |
| **Output** | MATLAB structures: ProtocolInfo, sStudy, sSubject |
| **Parameters** | bst_get('ProtocolInfo'), bst_get('Study', iStudy), bst_get('Subject', SubjectName) |
| **Common Mistakes** | Calling `clear all` while Brainstorm running (destroys internal state); using string arrays instead of character vectors |
| **Clinical Relevance** | Automated subject selection in large epilepsy cohort scripts |
| **Mathematical Basis** | N/A — database API |
| **Limitations** | Index-based lookup can select wrong subjects if database indices are incorrect |
| **Related Concepts** | bst_get, bst_set, ProtocolInfo, iStudy, iSubject, sStudy |

**Database query examples:**
```matlab
ProtocolInfo = bst_get('ProtocolInfo');
sStudy = bst_get('Study', iStudy);
sSubject = bst_get('Subject', SubjectName);
```

---

### Step 5: Understand File Structure Variables (sFiles)

| Dimension | Detail |
|---|---|
| **What** | Interprets the output structures from bst_process() containing database references, file type, comment, condition, and channel information |
| **Why** | Correct field interpretation is required to chain process steps and select the right output files |
| **Input** | bst_process() return values |
| **Output** | Understanding of sFiles fields for pipeline chaining |
| **Parameters** | FileType, iStudy, iItem, Comment, Condition, SubjectName, ChannelFile, ChannelTypes |
| **Common Mistakes** | Not refining file selections after processing (risks operating on wrong files); mixing FileType strings |
| **Clinical Relevance** | Correct file navigation prevents mixing patient/control files in automated pipelines |
| **Mathematical Basis** | N/A — data structure reference |
| **Limitations** | [UNCERTAIN: sFiles field stability across Brainstorm versions] |
| **Related Concepts** | sFiles, iStudy, FileType, Condition, SubjectName, ChannelFile |

**sFiles structure fields:**

| Field | Description |
|---|---|
| iStudy / iItem | Database index references |
| FileType | 'raw', 'data', 'results', 'timefreq', 'matrix' |
| Comment | File name/description in database explorer |
| Condition | Folder/condition the file belongs to |
| SubjectFile / SubjectName | Subject associations |
| ChannelFile | Associated channel information |
| ChannelTypes | Available modalities |

---

### Step 6: Follow Naming Conventions

| Dimension | Detail |
|---|---|
| **What** | Applies Brainstorm's codebase naming conventions for all variables, functions, and filenames |
| **Why** | Consistent naming makes scripts readable, maintainable, and compatible with Brainstorm internals |
| **Input** | MATLAB scripting environment |
| **Output** | Consistently named script variables and functions |
| **Parameters** | Prefixes: s (structures), i (indices), n (counts), h (handles); conventions: lowercase_underscores (filenames), CamelCase (sub-functions) |
| **Common Mistakes** | Using string arrays ("text") instead of character vectors ('text') |
| **Clinical Relevance** | Indirect — naming consistency reduces human error in clinical cohort scripts |
| **Mathematical Basis** | N/A — coding conventions |
| **Limitations** | Applies to Brainstorm conventions; custom functions may differ |
| **Related Concepts** | Character vectors, CamelCase, variable naming, MATLAB conventions |

**Naming convention table:**

| Category | Convention | Examples |
|---|---|---|
| Structures | Start with 's' | sFiles, sStudy, sSubject |
| Indices | Start with 'i' | iSubject, iStudy, iItem |
| Counts | Start with 'n' | nAvg, nTrials, nSubjects |
| Graphic handles | Start with 'h' | hFig, hAxes |
| Filenames | lowercase_underscores | process_fft, bst_get |
| Sub-functions | CamelCase | CallProcess, Start |

**Critical warning:** Always use character vectors ('text') not string arrays ("text") in Brainstorm scripts.

**Critical warning:** NEVER call `clear`, `clear functions`, `clear classes`, or `clear all` while Brainstorm is running.

---

### Step 7: Implement Advanced Script Features

| Dimension | Detail |
|---|---|
| **What** | Adds subject/run looping, parallel processing, cluster execution, email reporting, QC checks, and output file tagging |
| **Why** | Production pipelines for large cohorts require these features to be practically feasible |
| **Input** | Basic script structure; subject list; acquisition run list |
| **Output** | Production-ready script for multi-subject parallel processing with reporting and QC |
| **Parameters** | brainstorm server (cluster); bst_report('Email', ...); file tagging |
| **Common Mistakes** | Not tagging output files — leads to processing wrong files in subsequent steps |
| **Clinical Relevance** | Parallel cluster processing makes large epilepsy cohort studies feasible |
| **Mathematical Basis** | N/A — software engineering step |
| **Limitations** | [UNCERTAIN: Parallel database write safety in Brainstorm not documented in source] |
| **Related Concepts** | Parallel processing, HPC cluster, MATLAB Runtime, email reporting, file tagging, QC |

**Advanced features summary:**
| Feature | Mechanism | Purpose |
|---|---|---|
| Subject looping | `for` loop over SubjectNames | Process each subject identically |
| Run looping | Nested `for` loop | Process each acquisition run |
| Parallel processing | MATLAB parallel toolbox | Process multiple subjects simultaneously |
| Cluster execution | `brainstorm server` + compiled Brainstorm | HPC deployment |
| Email notification | `bst_report('Email', ...)` | Automated completion notification |
| QC checks | Conditional logic in script body | Validate outputs before proceeding |
| File tagging | Tag output files after processing | Prevent unintended re-processing |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| bst_process | Core MATLAB function for executing Brainstorm processes: bst_process('CallProcess', name, inputs, options) | software |
| bst_get | Database query function: retrieves ProtocolInfo, sStudy, sSubject by name or index | software |
| bst_set | Database modification function: updates configuration settings | software |
| bst_report | Report management: Start, Save, Export, Email sub-commands | software |
| sFiles | Output structure from bst_process() with database references, FileType, Comment, Condition, SubjectName | software |
| Script template | .m file generated by Brainstorm's 'Generate .m script' function as a starting point | software |
| Server mode | brainstorm server: headless Brainstorm for HPC cluster execution | software |
| FileType | sFiles field: 'raw' | 'data' | 'results' | 'timefreq' | 'matrix' | software |
| Character vector | MATLAB single-quoted text ('text') — required in Brainstorm scripts instead of string arrays | software |
| iStudy | Integer database index identifying a specific study/condition folder | software |
| Naming convention | Brainstorm standard: s=structures, i=indices, n=counts, h=handles, lowercase_underscores, CamelCase | software |

---

## Parameters Table

| Parameter | Value/Default | Notes |
|---|---|---|
| startup_mode | brainstorm | Regular GUI; see table for alternatives |
| text_type | Character vectors ('single quotes') | NEVER string arrays |
| clear_prohibition | Prohibited while Brainstorm running | Never use clear/clear all |
| report_start | bst_report('Start', sFiles) | Call before any process |
| process_call | bst_process('CallProcess', name, A, B, opts) | Core body syntax |
| report_export | bst_report('Export', File, 'path.html') | Footer |
| email_report | bst_report('Email', ...) | Optional notification |

---

## External Tools

| Tool | Purpose |
|---|---|
| MATLAB Runtime | Enables compiled Brainstorm on HPC clusters without full MATLAB license |

---

## Menu Paths

- `Process1 tab > (select files and processes) > Generate .m script`
- `Process2 tab > (select files and processes) > Generate .m script`

---

## Concept Connections

| From | To | Relationship |
|---|---|---|
| bst_process | bst_report | enables |
| Script template | bst_process | enables |
| bst_get | bst_set | contrasts |
| sFiles | bst_process | is_a_type_of |
| Server mode | MATLAB Runtime | prerequisite |
| Pipeline editor (Tutorial 9) | Script generation | prerequisite |
| Character vector | string array | contrasts |

---

## Uncertainty and Content Gaps

- [UNCERTAIN: sFiles structure field stability across Brainstorm versions not verified]
- [UNCERTAIN: Brainstorm's handling of parallel database writes in concurrent execution not documented in source]
- [CONTENT GAP: Full step-by-step process instructions with exact menu paths not captured due to WebFetch summarization of raw file]
- [CONTENT GAP: Complete MATLAB code listings for looping over subjects and runs not captured]
- [CONTENT GAP: Exact parameter tables for all bst_report sub-commands not specified in source]
- [CONTENT GAP: Detailed examples of output file tagging syntax not captured]

---

_Research and education only. Not medical advice._
