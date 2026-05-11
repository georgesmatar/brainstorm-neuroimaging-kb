---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
tutorial_number: 28
tutorial_slug: scripting
fetched_at: 2026-05-04T00:00:00
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/Introduction
    text: Introduction
  - url: https://neuroimage.usc.edu/bst/download.php
    text: Download
  - url: https://neuroimage.usc.edu/brainstorm/Installation
    text: Installation
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials
    text: Tutorials
  - url: https://neuroimage.usc.edu/forums/
    text: Forum
  - url: https://neuroimage.usc.edu/brainstorm/Training
    text: Courses
  - url: https://neuroimage.usc.edu/brainstorm/Community
    text: Community
  - url: https://neuroimage.usc.edu/brainstorm/Pub
    text: Publications
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Difference
    text: "25"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
    text: "26"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows
    text: "27"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
    text: "28"
extraction_quality: partial
extraction_notes: WebFetch summarized content rather than returning full verbatim page text. Two fetch attempts both returned summarized output. Core concepts, code examples, structure, and warnings are captured. Detailed step-by-step UI navigation and full code listings may be incomplete.
---

# Tutorial 28: Scripting

## Overview

"In the context of a typical neuroimaging study, you may have tens or hundreds of subjects to process in the same way, it is unrealistic to do everything manually."

This tutorial teaches how to create automated analysis pipelines for neuroimaging studies using Brainstorm scripts, enabling batch processing of multiple subjects rather than manual, repetitive operations.

---

## Starting a New Script

The script generator creates initial templates by selecting files and processes, then using **Generate .m script**. This provides a foundation for custom analysis pipelines.

- Use the script generator from the Process1/Process2 tabs
- Select files and processes, then choose "Generate .m script"
- The generated script serves as a template for customization

---

## Script Structure

Scripts consist of three parts:

### Header
Defines inputs and starts the reporting system.

```matlab
SubjectNames = {'Subject01'};
bst_report('Start', sFiles);
```

### Body
Contains process calls using the syntax:

```matlab
output_files = bst_process('CallProcess', process_name, input_files_A, input_files_B, options_list);
```

Full syntax:
```matlab
output_files = bst_process('CallProcess', process_name, input_files, options_list);
```

### Footer
Saves and exports reports.

```matlab
ReportFile = bst_report('Save', sFiles);
bst_report('Export', ReportFile, 'path/to/report.html');
```

---

## Important Warnings

"Never call **clear**, **clear functions**, **clear classes** or **clear all** while Brainstorm is running."

"Always represent text as character vectors ('like this') rather than string arrays ("like this") when writing scripts."

---

## File Structure Information

Variables returned from `bst_process()` contain structured data including:
- **iStudy/iItem**: Database references
- **FileType**: 'raw', 'data', 'results', 'timefreq', or 'matrix'
- **Comment**: File name/description
- **Condition**: Folder location
- **SubjectFile/SubjectName**: Subject associations
- **ChannelFile**: Associated channel information
- **ChannelTypes**: Available modalities

---

## Naming Conventions

The codebase follows specific patterns:
- Structures: Start with 's' (sFiles, sStudy)
- Indices: Start with 'i' (iSubject, iStudy)
- Counts: Start with 'n' (nAvg, nTrials)
- Graphic handles: Start with 'h' (hFig, hAxes)
- Filenames: lowercase with underscores (process_fft, bst_get)
- Sub-functions: CamelCase (CallProcess, Start)

---

## Database Queries

The `bst_get()` and `bst_set()` functions query and modify database configurations. Examples include:

```matlab
ProtocolInfo = bst_get('ProtocolInfo')
sStudy = bst_get('Study', iStudy)
sSubject = bst_get('Subject', SubjectName)
```

- `bst_get()` and `bst_set()` query/modify configuration
- Protocol selection and structure navigation
- Subject/study/file lookups by index or name

---

## Starting Brainstorm

Several startup modes exist:
- `brainstorm`: Regular GUI
- `brainstorm nogui`: Silent mode with hidden interface
- `brainstorm server`: Headless mode for cluster computation
- `brainstorm <script.m>`: Execute script and quit
- `brainstorm <script.m> <parameters>`: Execute with parameters and quit

---

## Advanced Features

### Refining File Selections
- Explicitly refine file selections to avoid re-processing
- Tag output files for later retrieval
- Prevents unintended re-processing in batch pipelines

### Looping Over Subjects and Runs
Scripts support iteration over subjects and acquisition runs for batch processing.

### Parallel Processing
Scripts can execute multiple subjects simultaneously for improved efficiency.

### Cluster Execution
Scripts can run on remote servers using compiled Brainstorm with MATLAB Runtime.

```matlab
brainstorm server
```

### Email Reporting
Results can be automatically sent via email using:

```matlab
bst_report('Email', ...)
```

### Quality Control
Implementation of quality control checks within automated pipelines.

---

## Best Practices

- Explicitly refine file selections to prevent unintended re-processing
- Tag output files when subsequent selection is needed
- Use meaningful variable names following naming conventions
- Start scripts with protocol verification
- Evaluate code sections individually before full execution

---

## Internal Links

- [Introduction](https://neuroimage.usc.edu/brainstorm/Introduction)
- [Download](https://neuroimage.usc.edu/bst/download.php)
- [Installation](https://neuroimage.usc.edu/brainstorm/Installation)
- [Tutorials](https://neuroimage.usc.edu/brainstorm/Tutorials)
- [Forum](https://neuroimage.usc.edu/forums/)
- [Tutorial 25: Difference](https://neuroimage.usc.edu/brainstorm/Tutorials/Difference)
- [Tutorial 26: Statistics](https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics)
- [Tutorial 27: Workflows](https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows)

[CONTENT GAP: Full step-by-step process instructions with exact menu paths, complete code listings, parameter tables, and detailed examples were not captured due to WebFetch summarization. The tutorial likely contains more detailed MATLAB code examples and UI navigation steps.]
