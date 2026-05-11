# Technical Companion: Tutorial 28 — Scripting

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Tutorials 1-27 (full Brainstorm introductory series); MATLAB programming at the intermediate level (functions, loops, structs, error handling); familiarity with the Brainstorm database structure (protocols, subjects, studies, conditions); basic understanding of EEG/SEEG preprocessing pipelines; optional but valuable — HPC cluster job submission (SLURM/PBS)
> **Source:** [Brainstorm Tutorial 28 — Scripting](https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting)
> **Medical disclaimer:** Research and education only. Not medical advice. Consult qualified epileptologists and neurosurgeons for all clinical decisions. No output of any scripted pipeline described here constitutes a clinical recommendation.

---

## Overview

Tutorial 28 is the capstone of the Brainstorm introductory series. Its subject is not a new analysis method but the computational infrastructure that makes every method from Tutorials 1-27 applicable at cohort scale: MATLAB-based scripting of the entire Brainstorm analysis pipeline. From a scientific standpoint, this tutorial addresses the three pillars of rigorous neuroimaging research — reproducibility, scale, and auditability. Reproducibility is achieved when every analysis parameter is encoded in executable code rather than recalled from memory. Scale is achieved when a validated single-subject pipeline is wrapped in a subject loop and submitted to an HPC cluster, allowing identical processing of a multi-center epilepsy cohort overnight. Auditability is achieved through Brainstorm's automated HTML report system, which records every process call, parameter value, and file processed. The tutorial covers four technical domains: Brainstorm startup modes and their execution contexts; script generation from validated GUI pipelines; the database query and file structure API (`bst_get`, `bst_set`, `bst_process`, `bst_report`, `sFiles`); and production pipeline features including subject looping, error handling, parallelization, cluster deployment, output file tagging, and quality control assertions. For epilepsy connectivity research specifically, this tutorial is the computational prerequisite for any cohort-level study of interictal networks, seizure onset zone biomarkers, or drug resistance classification.

---

## Computational Foundations

### The Brainstorm Execution Model

**The problem:** Different execution contexts — interactive exploration, local batch processing, HPC cluster jobs — have incompatible requirements for graphical output, MATLAB licensing, and resource management. A single startup mode cannot serve all contexts.

**Execution mode taxonomy:**

```
brainstorm              -> Full GUI; interactive use; blocking figure windows
brainstorm nogui        -> Hidden GUI; MATLAB license required; no figure blocking
brainstorm server       -> Headless; compiled binary; MATLAB Runtime (no license)
brainstorm <script.m>   -> Execute script and quit; requires appropriate mode flag
```

| Mode | GUI | MATLAB license | Display server | Use case |
|---|---|---|---|---|
| `brainstorm` | Yes | Required | Required | Interactive development |
| `brainstorm nogui` | Hidden | Required | Optional | Local batch processing |
| `brainstorm server` | None | Not required | Not required | HPC cluster nodes |
| `brainstorm <script.m>` | Depends on above | Depends | Depends | Automated script execution |

**Why this matters for signal processing:** In full GUI mode, any Brainstorm process that generates a visualization (spectrum plot, topographic map, ICA component display) opens a blocking figure window. On a batch run over 100 subjects, this generates 100 windows that each pause execution until manually closed. Memory consumption from accumulated figure handles can exhaust system RAM. The `nogui` and `server` modes suppress all figure generation, allowing uninterrupted execution.

**MATLAB Runtime version pinning:** The compiled Brainstorm binary for `server` mode is compiled against a specific MATLAB version. The MATLAB Compiler Runtime (MCR) installed on the cluster must exactly match that version. An MCR version mismatch — for example, a binary compiled against MATLAB R2022b run with MCR R2023a — produces a hard launch failure. Version pinning is essential for reproducible cluster deployments.

[EXPERT NOTE: On Linux HPC systems without a display server, even `brainstorm nogui` may fail if MATLAB cannot initialize its Java Virtual Machine graphics subsystem. The workaround is to point the `DISPLAY` environment variable to a virtual X server (Xvfb) or to use the compiled server mode, which bypasses the JVM graphics requirement entirely.]

---

### bst_process: The Scripting API Core

**The problem:** Brainstorm has hundreds of analysis processes. Each has its own parameter structure. Manually constructing these structures is error-prone and requires knowledge of undocumented internal field names.

**Mathematical formulation of the call signature:**

```
sFiles_out = bst_process('CallProcess', ProcessName, sFiles_A, sFiles_B, Options...)
```

| Argument | Type | Definition | Notes |
|---|---|---|---|
| `ProcessName` | char | Name of the process file in `toolbox/process/` | Case-sensitive; no `.m` extension; obtain via script generator |
| `sFiles_A` | struct array | Input file handles (first stream) | Required; contains database references, not signal data |
| `sFiles_B` | struct array or `[]` | Input file handles (second stream) | `[]` for single-input processes; used for Process2 condition contrasts |
| `Options...` | key-value pairs | Process-specific parameter fields | Field names are process-dependent; generated by script generator |
| `sFiles_out` | struct array | Output file handles | References to newly created files in the database |

**The Process1 vs. Process2 distinction:** Process1 operates on a single file list; Process2 operates on two file lists simultaneously. Mathematically, Process2 corresponds to operations that are defined over two data streams — for example, coherence between condition A and condition B, or a statistical contrast between two groups. For epilepsy connectivity analyses comparing ictal and interictal states, the Process2 form is required.

**Process name discovery:** Process function filenames follow the pattern `process_{name}.m` in the `toolbox/process/` subdirectory of the Brainstorm installation. The most reliable way to obtain the exact name for a given operation is through the "Generate .m script" GUI function, which introspects the process registry and outputs syntactically correct names. Inferring names from documentation or memory introduces case-sensitivity errors.

**sFiles as a lazy file handle:** The `sFiles` structure does not load signal data into MATLAB memory. It contains a database index (`iStudy`, `iItem`) that Brainstorm resolves to a disk path when a process is actually executed. This design means that a script can construct an arbitrarily long chain of `bst_process` calls without loading any data — each call appends to the analysis pipeline description, and disk I/O occurs only when each step executes. The implication for large SEEG datasets (multi-day recordings at 2 kHz with 120+ contacts) is that the script's memory footprint per file handle is negligible; the memory cost is incurred only during actual process execution.

---

### The sFiles Structure: Anatomy of a File Handle

**What it contains:**

```matlab
sFiles(k).FileType    % 'raw' | 'data' | 'results' | 'timefreq' | 'matrix'
sFiles(k).FileName    % Relative path within Brainstorm database
sFiles(k).iStudy      % Integer index of containing study
sFiles(k).iItem       % Integer index within the study's file list
sFiles(k).Comment     % Display label shown in database explorer
sFiles(k).Condition   % Name of condition folder (e.g., 'interictal', 'ictal')
sFiles(k).SubjectName % Subject name string
sFiles(k).ChannelFile % Relative path to the associated channel definition file
```

**FileType hierarchy and signal processing semantics:**

```
raw        Unprocessed continuous recording as imported from source format
  |
  v
data       Processed and/or epoched data (filtered, artifact-removed, referenced)
  |
  v
results    Source-localized data (output of inverse solution, Tutorial 22)
  |
  v
timefreq   Time-frequency decomposition (spectra, coherence, PAC)
  |
  v
matrix     Generic matrix (connectivity matrices, covariance matrices, graph metrics)
```

The hierarchy is directional and mostly irreversible: most transformations from an upstream FileType to a downstream FileType cannot be trivially inverted. Filtering `raw` data before epoching to `data` avoids epoch boundary ringing; applying a filter to `results` files instead would filter source-space signals, producing a fundamentally different result. The `FileType` field is therefore the primary validation criterion in pipeline chaining logic.

**The pipeline chaining pattern:**

```matlab
% Correct: explicit named variable chaining
sFilesRaw      = bst_process('CallProcess', 'process_import_data', ...);
sFilesFiltered = bst_process('CallProcess', 'process_bandpassfilter', sFilesRaw, [], opts);
sFilesEpoched  = bst_process('CallProcess', 'process_epoch', sFilesFiltered, [], opts);
sFilesCohere   = bst_process('CallProcess', 'process_cohere1', sFilesEpoched, [], opts);

% Incorrect: re-querying the database between steps
sFilesFiltered = bst_process(...);
% DO NOT re-query here — new query would return both input and output files
sFilesAllData  = bst_get('FilesWithCondition', ...);  % selects too broadly
```

Re-querying the database between steps is dangerous because newly created output files are added alongside their inputs. A subsequent query for all `'data'` files would return both the pre-filter originals and the post-filter outputs, causing the next process step to operate on both, effectively doubling the data and undoing selective processing.

---

### bst_get / bst_set: The Database Query API

**The problem:** Scripts must navigate the Brainstorm database — finding subjects, studies, and conditions — without the GUI. The database stores protocol metadata in a structured hierarchy.

**Key query forms:**

```matlab
ProtocolInfo = bst_get('ProtocolInfo')           % Current protocol metadata
sStudy       = bst_get('Study', iStudy)          % Study structure by integer index
sSubject     = bst_get('Subject', SubjectName)   % Subject structure by name string
```

**Index-based vs. name-based queries:**

| Query form | Advantage | Disadvantage | When to use |
|---|---|---|---|
| `bst_get('Study', iStudy)` | Fast | Fragile: order-dependent | Only when index is certain and stable |
| `bst_get('Subject', SubjectName)` | Robust to database reordering | Slightly slower | Always preferred in production scripts |

In a clinical research database where subject identity must be maintained for outcome correlation, an index that shifts because a subject was added or removed is a data integrity risk. Name-based queries using stable research IDs (e.g., `'TLE_Pt001_Sess02'`) are the appropriate design for any epilepsy cohort pipeline.

**The `clear all` prohibition:** MATLAB's `clear all` command destroys all workspace variables including Brainstorm's internal global state structures. These global variables hold the current protocol index, the database connection state, and the GUI event queue. After `clear all`, all subsequent `bst_get` calls return empty results or incorrect data — silently, without error messages in most cases. The failure manifests several steps later as empty `sFiles` arrays or zero-length processing results, making the root cause difficult to diagnose. The prohibition extends to `clear global`, `clear functions`, and `clear classes`. Explicit variable overwriting (`myVar = newValue`) is the safe alternative.

---

### bst_report: The Audit Trail System

**The problem:** Large-scale batch analyses over many subjects need reproducible records of what was done, to which files, with what parameters, and when.

**Report lifecycle:**

```matlab
% Header — MUST precede all bst_process calls
bst_report('Start', sFiles);

% ... body with bst_process calls ...

% Footer
ReportFile = bst_report('Save', sFiles);
bst_report('Export', ReportFile, '/path/outside/database/report.html');
bst_report('Email',  ReportFile, 'investigator@institution.edu', 'Subject line');
```

**What the HTML report contains:** For each `bst_process` call executed after `bst_report('Start', ...)`, the report records the process name, all parameter values, the input file names and types, the output file names and types, and a timestamp. This constitutes a machine-readable methods record that can be appended to a paper's supplementary materials.

**Report portability caveat:** The HTML report contains absolute filesystem paths to figure images stored in the Brainstorm database directory. If the database is migrated to a different filesystem location, embedded figure links will break. Reports must be exported immediately after processing and stored in a stable archive location.

**Email reporting on HPC systems:** `bst_report('Email', ...)` requires MATLAB's outgoing mail configuration (SMTP server, sender credentials). On HPC compute nodes, outgoing SMTP traffic is frequently blocked by the cluster's firewall. An alternative is to write the report path to a monitored log file on the login node, which can trigger a notification through a separate mechanism.

---

### Script Architecture: Header, Body, Footer

**The three-section pattern:**

```
HEADER
  Define subject list and session parameters
  Set frequency band constants and analysis parameters
  Initialize reporting: bst_report('Start', sFiles)

BODY
  bst_process chain (sequential CallProcess calls)
  Per-subject: sFilesStep1 -> sFilesStep2 -> sFilesStep3 -> ...
  QC assertions at critical checkpoints

FOOTER
  ReportFile = bst_report('Save', ...)
  bst_report('Export', ReportFile, exportPath)
  bst_report('Email', ...) [optional]
  Log success/failure per subject
```

**Order matters for signal processing:** The ordering of `bst_process` calls in the body is not arbitrary. It encodes the signal processing sequence, and changing the order changes the result:

- Filtering must precede epoching: applying a causal filter to epoched data introduces edge-effect ringing at the start and end of every epoch boundary. Filtering the continuous recording before epoching avoids this.
- Bad channel marking must precede common average referencing: a bad channel included in the reference computation contaminates all other channels with its noise through the subtraction. The bad channel process must run first.
- Artifact detection must precede artifact rejection: detection identifies candidate events; rejection removes them. Reversing the order produces no rejections because no detections have been registered.
- Bipolar SEEG re-referencing must precede any spatial analysis: raw SEEG signals referenced to a distant common electrode include volume-conducted contributions from remote sources. Connectivity estimated on unreferenced SEEG artificially inflates long-range coupling.

---

### Naming Conventions and Type Safety

**Brainstorm's variable naming standard:**

| Prefix | Variable type | Example |
|---|---|---|
| `s` | MATLAB struct | `sFiles`, `sStudy`, `sSubject` |
| `i` | Integer index | `iSubject`, `iStudy`, `iFreq` |
| `n` | Integer count | `nSubjects`, `nTrials`, `nFreqBands` |
| `h` | Graphic handle | `hFig`, `hAxes` |
| (none) | Function files | `process_bandpassfilter`, `bst_get` |
| CamelCase | Sub-function names | `CallProcess`, `Start`, `GetFilesWithCondition` |

**The char vs. string type distinction:** MATLAB introduced the `string` class in R2016b (double-quoted literals: `"text"`). The older `char` array type uses single-quoted literals: `'text'`. Brainstorm's internal infrastructure — including C MEX functions, `strcmp`/`strcmpi` comparisons, and string concatenation operations — was designed for and expects `char` arrays. Passing a `string` object where a `char` array is expected can produce silent type coercion failures or errors deep in Brainstorm internals that are difficult to trace to their root cause. The practical rule is absolute: use single-quoted character vectors for every text argument passed to any Brainstorm function.

The most common manifestation of this error: using `"process_bandpassfilter"` (double-quoted) as the process name in `bst_process('CallProcess', ...)`. The resulting error message reports the process as "unrecognized" — the name is correct but the type is wrong.

---

### Batch Processing: Looping, Parallelization, and QC

**Subject loop skeleton:**

```matlab
SubjectList = {'Sub01', 'Sub02', 'Sub03'};   % char vectors, not string arrays
nSubjects   = length(SubjectList);

for iSubj = 1:nSubjects
    SubjectName = SubjectList{iSubj};
    try
        % File selection
        sSubject = bst_get('Subject', SubjectName);
        % Pipeline (assign named output at each step)
        sFilesFiltered = bst_process('CallProcess', 'process_bandpassfilter', ...);
        % QC assertion
        if isempty(sFilesFiltered)
            warning('[QC] No output for %s — skipping', SubjectName);
            continue;
        end
        % Continue pipeline ...
    catch ME
        fprintf('[ERROR] Subject %s: %s\n', SubjectName, ME.message);
        continue;
    end
end
```

**QC assertion categories for EEG/SEEG pipelines:**

| Assertion | What it checks | Failure action |
|---|---|---|
| Epoch count minimum | `length(sFilesEpoched) >= 30` for covariance estimation | Skip subject; log warning |
| Bad channel fraction | `nBadChans / nTotalChans < 0.20` | Skip subject or flag for manual review |
| Signal variance range | Within expected physiological range (e.g., 1-1000 µV² for SEEG) | Flag possible gain error or flat signal |
| Output FileType match | `strcmp(sFiles(1).FileType, expected_type)` | Assert error; halt subject processing |
| Subject identity check | `strcmp(sFiles(1).SubjectName, SubjectName)` | Assert error; critical data integrity check |
| Sampling rate (HFO) | `Fs >= 1000` before ripple-band filter | Skip HFO step; log incompatibility |

**Parallelization considerations:** MATLAB's `parfor` loop or distributing subjects across cluster nodes as separate jobs can reduce wall-clock time for large cohorts by an order of magnitude (embarrassingly parallel structure: each subject is independent). However, concurrent writes from multiple MATLAB workers to the same Brainstorm database introduce a race condition risk for database index files. [UNCERTAIN: Brainstorm's handling of parallel database writes in concurrent execution is not documented in the tutorial source and should be tested empirically.] The conservative pattern is: compute data transformations in parallel (signal processing); serialize database write operations.

Memory scaling for parallelization: each parallel worker requires its own Brainstorm instance and must load the relevant subject's data. For long SEEG recordings (8 hours at 2 kHz with 120 contacts), each worker requires approximately 7-14 GB of RAM. Local workstations typically support 2-4 parallel workers; larger cohorts require HPC cluster deployment.

**Output file tagging:** When a script produces filtered data files across 50 subjects, the next pipeline stage (epoching) must select exactly the filtered files and not the originals or other intermediates. The `Comment` field of process output files serves as the tagging mechanism. Setting a descriptive Comment in the process options (e.g., `'Filtered_4_40Hz'`) creates a queryable label. Downstream file selection queries can then filter on `{sFiles.Comment}` rather than relying on database ordering.

---

## Brainstorm Implementation Details

**Process name resolution:** Process names in `bst_process('CallProcess', ProcessName, ...)` are resolved by Brainstorm against the filenames in the `toolbox/process/` directory of the Brainstorm installation. Each process file is a MATLAB function named `process_{name}.m`. Names have been generally stable across Brainstorm versions, but the only guaranteed-correct way to obtain a process name is through the "Generate .m script" function, not documentation or inference.

**Database directory structure:** The Brainstorm database (protocol folder) contains a `data/` subdirectory with subject and condition folders, and an `anat/` subdirectory with anatomy data. The `.mat` files within these folders are the actual data files referenced by `sFiles.FileName`. These paths are relative to the protocol root stored in `ProtocolInfo.STUDIES` (for data) and `ProtocolInfo.SUBJECTS` (for anatomy). Scripts should use `file_fullpath(sFiles(k).FileName)` to resolve absolute paths rather than constructing them manually from the protocol root.

**sFiles structure versioning:** [UNCERTAIN: whether sFiles field definitions are guaranteed stable across Brainstorm versions.] The `FileType`, `iStudy`, `iItem`, `Comment`, `Condition`, `SubjectName`, and `ChannelFile` fields have been present in recent versions. Scripts should include a Brainstorm version check in their header (`bst_get('Version')`) and be retested when upgrading Brainstorm versions.

**HTML report paths:** Reports exported by `bst_report('Export', ReportFile, htmlPath)` embed absolute paths to figure PNG files stored in the Brainstorm database. These links break on database migration. For archival and sharing, export reports immediately after processing and store them in a stable location outside the database directory.

**MEX compilation requirements:** Brainstorm uses compiled MEX functions for performance-critical operations (e.g., IIR filter application, matrix operations). These MEX binaries are platform-specific and must be compiled for the target OS and MATLAB version. When deploying a Brainstorm pipeline to a new cluster architecture (e.g., moving from x86_64 Linux to ARM Linux), MEX recompilation is required: `brainstorm compile` in the MATLAB command window triggers the compilation process.

---

## Signal Processing / Neuroimaging Concepts

### Batch Preprocessing Pipeline

**What it is:** A sequence of EEG/SEEG signal processing operations encoded as a MATLAB script and applied identically to every recording in a study.

**Why Brainstorm does it this way:** The script captures not just the sequence of operations but the exact parameter values used in the validated GUI pipeline. This parameter invariance is the scientific contribution: every recording receives identical filter cutoffs, identical artifact detection thresholds, and identical epoch boundaries, eliminating the operator-to-operator variability that would otherwise confound group-level analyses.

**Key parameters and their effect:**

- Filter cutoffs: directly determine the frequency content of the processed signal. A 1-Hz high-pass cutoff in an interictal connectivity analysis will include slow drift components; a 4-Hz cutoff removes them. Both are defensible choices, but the choice must be consistent across subjects.
- Artifact detection thresholds: determine the trade-off between data quantity (more data if threshold is permissive) and data quality (less artifact contamination if threshold is strict). The threshold validated on the pilot subject must be appropriate for the artifact burden typical of the cohort.
- Epoch length and baseline period: determine time-frequency resolution trade-offs. Longer epochs give better frequency resolution but are more susceptible to non-stationarity, particularly for ictal data.

**Edge cases:** Filter parameter propagation across different sampling rates. If the template was generated from a recording at 2048 Hz, filter cutoffs specified in Hz are defined relative to a Nyquist frequency of 1024 Hz. Applied to a recording at 1000 Hz (Nyquist = 500 Hz), the same cutoffs still apply correctly in absolute frequency, but any filter specified as a fraction of the Nyquist will behave differently. Brainstorm processes generally handle this gracefully for absolute Hz specifications.

### FileType Hierarchy

**What it is:** A sequential encoding of processing stage in the `sFiles.FileType` field, progressing from `raw` through `data`, `results`, `timefreq`, to `matrix`.

**Why Brainstorm does it this way:** The hierarchy enforces downstream selection logic. A process expecting `'data'` files will not silently operate on `'results'` files; the FileType mismatch surfaces as a process error rather than silently producing nonsensical output.

**Key parameters and their effect:** FileType determines what kind of MATLAB structure is loaded from disk when the file handle is passed to a process. Passing a `'results'` handle to a bandpass filter process would filter source-space data rather than sensor-space data — a valid but different operation.

**Edge cases:** After a processing step, both input and output files coexist in the database with the same FileType. Re-querying the database for all files of a given FileType without using the named output variable returns both, causing unintended double-processing.

### Script-Level QC Assertions

**What it is:** Programmatic checks embedded in the pipeline body that validate whether the output of a processing step meets a priori criteria before the script proceeds.

**Why this matters:** In a GUI workflow, the analyst sees each output and can abort if something looks wrong. In a batch script, silent failures cascade: a failed bad channel rejection step passes unreferenced data to the filter, which passes contaminated data to the epocher, which yields epochs with systematically inflated variance across all channels — potentially undetectable until the final connectivity matrices are inspected.

**QC assertion design principle:** Each assertion should be as close as possible to the step whose output it validates, and should either halt processing of the current subject (via `continue` in a `try-catch` block) or log a warning without halting, depending on whether the failure is fatal to that subject's analysis.

---

## Limitations and Assumptions

### bst_process Call-Based Pipeline

| Assumption | What it means | When it breaks |
|---|---|---|
| Sequential execution | Each step completes fully before the next begins | When parallel workers share a database; race conditions possible |
| Stable process names | Process file names are consistent across Brainstorm versions | After Brainstorm major version upgrades; test after every upgrade |
| Homogeneous channel configurations | The same channel file format works for all subjects in the loop | Multi-site datasets with different amplifier systems, channel counts, or montage conventions |
| Stable sFiles fields | sFiles struct fields are version-stable | Between Brainstorm major version upgrades [UNCERTAIN] |
| Report capture completeness | All process steps appear in the HTML report | If `bst_report('Start')` is called after any process call; first step(s) are not recorded |

**What to do when assumptions break:**
- Version instability: pin the Brainstorm version used for a study; document it in the script header; retest explicitly after upgrades
- Heterogeneous configurations: implement per-subject validation in the loop header; load and inspect each subject's channel file before processing
- Parallel database conflicts: use one database per worker or serialize all write operations

### Batch Subject Looping

| Assumption | What it means | When it breaks |
|---|---|---|
| Consistent event marker naming | Seizure onset and offset markers have identical names across subjects | Recordings from different clinical monitoring systems or centers use different marker naming conventions |
| Consistent data structure | All subjects have the same conditions and file hierarchy | Subjects with missing sessions, failed imports, or additional conditions |
| Sufficient data per subject | Each subject has enough artifact-free data for the analysis | High-artifact subjects, very brief ictal recordings, or subjects with failed channel configurations |
| Independent subjects | Subjects can be processed in any order | Group-level normalization that requires knowing all subjects' statistics before any single subject completes |

**What to do when assumptions break:** Implement a pre-processing validation loop that checks each subject's database structure before the main analysis loop; maintain a per-subject metadata table external to Brainstorm that tracks expected file counts, conditions, and clinical labels.

### Cluster Deployment (brainstorm server)

| Assumption | What it means | When it breaks |
|---|---|---|
| MCR version match | MATLAB Runtime version matches compilation target | Cluster OS upgrade that includes a different MCR; binary must be recompiled |
| Shared filesystem access | All cluster nodes can read the input data and write to the database | Network filesystem latency or permissions issues on compute nodes |
| No display required | All processes run without figure generation | A process that unconditionally opens a figure will hang on a headless node |
| Database write safety | Concurrent writes from multiple workers are safe | [UNCERTAIN: not documented; assume unsafe; serialize writes] |

---

## Comparison with Alternatives

| Approach | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Brainstorm MATLAB scripting (this tutorial) | Native API; full Brainstorm process access; integrated reporting; single language (MATLAB) | Requires MATLAB license (unless server mode); Brainstorm-specific knowledge curve | Primary approach for Brainstorm-based pipelines |
| SPM12 batch scripting | MATLAB-based; strong statistical analysis integration; widely used in fMRI and EEG | MEG/EEG support less comprehensive than Brainstorm; different process naming | Studies already using SPM12 for source analysis |
| MNE-Python scripting | Python-based; open source; no licensing cost; strong community; integrates with BIDS/nilearn | GUI workflow validation requires MNE-Python GUI (separate learning curve); different process ecosystem | Multi-site studies requiring zero-cost software; Python-centric teams |
| Fieldtrip scripting | Extremely flexible MATLAB API; strong reference for algorithm implementations | No GUI; no integrated reporting; higher expertise bar; less guided parameter setting | Advanced algorithm development; custom connectivity methods |
| EEGLAB scripting | Pop-function API; extensive plugin ecosystem | Less structured than Brainstorm; reporting requires third-party tools | Studies already embedded in EEGLAB ecosystem |
| Custom MATLAB without Brainstorm | Maximum flexibility; no dependency on Brainstorm | Must re-implement all preprocessing, source estimation, and connectivity methods from scratch | Algorithms not available in any GUI tool; purely algorithmic research |

**When Brainstorm scripting is the clear choice:** When the analysis pipeline has been developed and validated interactively in the Brainstorm GUI, and the primary task is scaling that validated pipeline to a larger cohort without introducing variability. The script generator makes this transition nearly mechanical.

---

## Connectivity Analysis Integration

Tutorial 28 scripting is the operational substrate for every connectivity analysis in this series. The relationship is asymmetric: connectivity methods (Tutorials 22-24) define what to compute; scripting (Tutorial 28) determines how it is applied at scale, with what reproducibility guarantees, and across how many subjects.

**Connectivity pipeline chaining in sFiles terms:**

```
data (FileType='data') — preprocessed epochs
  -> coherence computation -> FileType='timefreq' or 'matrix'
  -> graph metric computation -> FileType='matrix'
  -> statistical comparison -> FileType='matrix'
```

**Spectral connectivity computational complexity:** Spectral coherence and phase-coupling estimates scale as O(N² × F × T) where N is the number of channels, F is the number of frequency bins, and T is the number of time windows. For 256-channel broadband EEG, this represents substantial computation and memory. Cluster deployment is not optional for cohort-scale connectivity research.

**Parameter sweep scripting:** One of the most scientifically important uses of batch scripting for connectivity research is systematic parameter sensitivity analysis. Connectivity estimates depend on window length, overlap, frequency band boundaries, and volume conduction correction strategy. A script that loops over these parameter combinations systematically produces evidence for or against the robustness of connectivity findings. A result that replicates across a range of window lengths and frequency band definitions is more credible than one that appears only for a specific parameter configuration.

```matlab
% Header constants for parameter sweep
WindowLengths = [1, 2, 4];     % seconds
Overlaps      = [0, 50, 75];   % percent
FreqBands     = {
    'theta',  [4,  8],  'mean';
    'alpha',  [8,  13], 'mean';
    'beta',   [13, 30], 'mean';
    'gamma',  [30, 80], 'mean'
};
nFreqBands    = size(FreqBands, 1);
nWL           = length(WindowLengths);
nOvlp         = length(Overlaps);
```

**Volume conduction correction encoding:** The choice between magnitude coherence and imaginary coherence must be made before generating the script template. These are different process names in Brainstorm. Once encoded in the script, this choice becomes part of the audit trail. Using descriptive variable names (`sImagCohere` rather than `sCohere`) and descriptive Comment tags (`'ImagCohere [4-8Hz]'`) makes the correction strategy explicit throughout the pipeline and in all database file labels.

**Directed connectivity and epileptogenicity index (EI):** The EI (Bartolomei et al.) is a time-frequency measure quantifying how early and how intensely a brain region participates in a seizure, aggregated across multiple seizures. [CITATION NEEDED: Bartolomei F et al. original EI paper] Scripted batch implementation requires a seizure-by-seizure loop with explicit seizure onset and offset time markers, followed by aggregation across seizures per subject. The loop logic must verify consistent seizure marker naming before each iteration. This is research-only; EI is not a validated clinical diagnostic tool.

**Multimodal structure-function coupling:** Scripting is the only practical mechanism for multimodal connectivity integration. A multimodal epilepsy connectivity pipeline would: (1) load DTI-derived structural connectivity matrices (from MRtrix3 tractography); (2) compute functional connectivity matrices for each frequency band from source-projected SEEG (Tutorials 22-24); (3) correlate structural and functional edges across subjects or across parcel pairs; (4) test the hypothesis that the epileptogenic zone is characterized by anomalous structure-function decoupling. [EXPERT NOTE: the structure-function decoupling hypothesis for the epileptogenic zone is an active research area with limited replication.] [CONTENT GAP: Brainstorm does not appear to natively load external tractography-derived connectivity matrices via bst_process; structural connectivity integration likely requires custom MATLAB code outside the bst_process framework.]

---

## Epilepsy Research Applications

All applications below are investigational research. None constitutes a clinical decision-support tool or medical recommendation.

**Cohort-scale interictal network analysis:** The foundational application of Tutorial 28 in epilepsy research. A scripted pipeline processes interictal SEEG or scalp EEG recordings from tens to hundreds of patients, computing consistent connectivity matrices (coherence, PLV, wPLI) and graph metrics (degree, clustering coefficient, betweenness centrality, path length). Studies have investigated whether network topology differences between drug-resistant and drug-responsive patients are detectable in interictal recordings. Results are heterogeneous across centers and require replication. [CITATION NEEDED: van Diessen E et al. graph-theoretic epilepsy network reviews; Lopes da Silva FH reviews]

**Drug-resistant epilepsy (DRE) biomarker pipeline:** Under the ILAE 2010 DRE definition (Kwan et al., 2010, NEJM) — failure of two adequate antiseizure medication trials — approximately 30% of people with epilepsy are drug-resistant. Scripted batch analysis of large DRE cohorts has produced investigational findings regarding interictal connectivity differences, HFO rate elevations in the SOZ, and network topology metrics. No individual-level DRE biomarker has been prospectively validated for clinical use. [CITATION NEEDED: Bernhardt BC et al.; Frauscher B et al. HFO reviews; Zijlmans M et al.]

**Seizure onset zone localization (research context):** Multiple investigational approaches to SOZ localization depend on scripted batch pipelines: HFO rate mapping requires a high-sampling-rate filter and detector loop over all contacts and all seizures per patient; directed connectivity analysis (Granger causality, PDC, DTF) requires a process sweep over all contact pairs; EI computation requires a seizure-level loop with time-frequency analysis. All are research methods. [RESEARCH AND EDUCATION ONLY]

**HFO detection batch pipeline:** Ripple band (80-250 Hz) and fast ripple band (250-500 Hz) detection requires sampling rate verification (minimum 1000 Hz for ripples; 2000 Hz preferred for fast ripples) before filter application. A batch HFO detection script must assert `Fs >= minimum_required` for each subject's data before proceeding. Detection algorithms (threshold-based, line-length detector, machine learning classifiers) have different false positive rates. [CITATION NEEDED: Frauscher B et al.; Zijlmans M et al.; Jacobs J et al.] [RESEARCH AND EDUCATION ONLY]

**Surgical outcome prediction research:** Temporal lobe epilepsy surgery achieves Engel Class I seizure freedom in approximately 60-70% of published series for patients with unilateral hippocampal sclerosis (Wiebe et al., NEJM 2001; de Tisi et al. meta-analyses [CITATION NEEDED]). Neocortical focal epilepsy surgery achieves approximately 50-55% Engel Class I outcomes, lower in MRI-negative cases. Scripted connectivity pipelines have been used to investigate whether pre-surgical network metrics are predictive of post-surgical outcome. Results are preliminary and heterogeneous. Engel classification (Class I-IV) and ILAE Outcome Scale (Scale 1-6) are the standard outcome measures. [CITATION NEEDED: Jobst BC, Cascino GD. Neurology 2015]

**Multi-center study infrastructure:** The ENIGMA consortium and similar collaborative groups [CITATION NEEDED: ENIGMA epilepsy papers] require that identical pipelines be run at each participating site. The Brainstorm server mode enables a pre-compiled binary to be deployed at each site and run from a shared script, with HTML reports providing site-level QC evidence. Federated analysis — where scripts run locally at each site and only summary statistics are shared — minimizes data privacy risk while enabling cohort-scale research.

**Ethics and data governance:** Scripts handling patient EEG/SEEG recordings must comply with applicable data protection legislation (GDPR in Europe, HIPAA in the US, provincial health privacy acts in Canada). Subject names in the Brainstorm database must use research pseudonyms, never patient names or health record numbers. Pipeline scripts should be pre-registered (e.g., via Open Science Framework) before application to clinical cohorts to prevent p-hacking through post-hoc parameter optimization.

**SEEG-specific batch pipeline considerations:**
- Each patient's implantation is unique (contact count, anatomical targets, bipolar montage); scripts must load and apply per-patient channel files
- Bipolar SEEG re-referencing must be applied as the first post-import step to reduce volume conduction
- Ictal recordings may have large DC offsets that cause filter ringing; DC correction must precede bandpass filtering for ictal data
- Seizure onset time markers placed during clinical monitoring have inter-rater variability of 1-5 seconds; batch epoch alignment must account for this
- Multi-day recordings require session-level (not subject-level) looping

---

## Learning Path

**To understand this more deeply:**

- Study: MATLAB programming — particularly global variables, MEX interface, `parfor`, and `try-catch` error handling patterns
- Study: HPC cluster job submission frameworks (SLURM, PBS) — job arrays, memory and CPU allocation, output logging
- Study: BIDS (Brain Imaging Data Structure) — the community standard for organizing neuroimaging datasets, which provides a principled alternative to Brainstorm's internal database for data storage and sharing
- Read: Tadel F, Baillet S, Mosher JC, Pantazis D, Leahy RM (2011). Brainstorm: A User-Friendly Application for MEG/EEG Analysis. Computational Intelligence and Neuroscience. — The primary Brainstorm reference describing the software architecture that this tutorial's scripting API exposes
- Read: Gorgolewski KJ et al. (2016). The brain imaging data structure, a format for organizing and describing outputs of neuroimaging experiments. Scientific Data. — BIDS standard context for pipeline organization
- Read: Kwan P, Arzimanoglou A, Berg AT et al. (2010). Definition of drug resistant epilepsy: consensus proposal by the ad hoc Task Force of the ILAE Commission on Therapeutic Strategies. Epilepsia. — DRE definition used for patient classification in cohort studies
- Read: Wiebe S, Blume WT, Girvin JP, Eliasziw M (2001). A randomized, controlled trial of surgery for temporal-lobe epilepsy. NEJM. — Reference for TLE surgical outcome benchmarks
- Read: [CITATION NEEDED: systematic review of computational epilepsy biomarkers — e.g., Bernhardt BC et al. Neurology or similar]
- Practice: Take an analysis pipeline you have previously run manually in Brainstorm (Tutorials 1-27), generate its MATLAB script template, and extend it to process a second subject with a different channel count, verifying that the `try-catch` error handling behaves correctly

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| bst_process | software | The core Brainstorm MATLAB function for executing any analysis process programmatically. Syntax: `bst_process('CallProcess', ProcessName, sFiles_A, sFiles_B, Options)`. Returns an sFiles structure array referencing the output files. Process names correspond to filenames in the `toolbox/process/` directory. | sFiles, bst_get, bst_report, CallProcess | intermediate |
| bst_get | software | A Brainstorm MATLAB function for querying the database without the GUI. Common forms: `bst_get('ProtocolInfo')`, `bst_get('Study', iStudy)`, `bst_get('Subject', SubjectName)`. Returns MATLAB structures encoding database metadata. | bst_set, ProtocolInfo, sStudy, sSubject, iStudy | intermediate |
| bst_set | software | A Brainstorm MATLAB function for modifying database configuration and settings programmatically, complementary to bst_get. | bst_get, ProtocolInfo | intermediate |
| bst_report | software | A Brainstorm MATLAB function managing the analysis audit trail. Four sub-commands: Start (initialize before first bst_process call), Save (save after last call), Export (write HTML file), Email (send notification). The HTML report records every process name, parameter value, input file, and output file for each run. | bst_process, HTML report, audit trail | intermediate |
| sFiles | software | A MATLAB structure array returned by bst_process() containing database file handles, not signal data. Key fields: FileType, iStudy, iItem, Comment, Condition, SubjectName, ChannelFile. Used to chain successive bst_process calls without re-querying the database. | bst_process, FileType, iStudy, Condition | intermediate |
| FileType | software | A field in the sFiles structure encoding the processing stage of a Brainstorm database file. Possible values: 'raw' (imported continuous data), 'data' (processed/epoched), 'results' (source-localized), 'timefreq' (spectral/TF decomposition), 'matrix' (connectivity or covariance matrices). | sFiles, bst_process, raw, data, results | beginner |
| Script template | software | A MATLAB script generated by Brainstorm's "Generate .m script" function from a Process1 or Process2 pipeline. Contains syntactically correct bst_process calls with exact process names and parameter structures, derived from the currently configured GUI pipeline. Must be customized for multi-subject looping before cohort use. | bst_process, Process1, Process2, pipeline editor | intermediate |
| Server mode | software | Brainstorm startup mode invoked with `brainstorm server`. Executes headlessly without any graphical interface using a compiled Brainstorm binary with the MATLAB Compiler Runtime (MCR). Eliminates MATLAB license requirements on HPC cluster nodes. MCR version must exactly match the MATLAB version used to compile the binary. | MATLAB Runtime, HPC cluster, brainstorm nogui, headless execution | advanced |
| Character vector | software | A MATLAB text data type created with single quotes ('like this'), representing a char array. Required for all text arguments passed to Brainstorm functions. Distinct from the MATLAB string class (double-quoted, "like this", introduced in R2016b), which can cause silent failures in Brainstorm's internal string comparison and string manipulation operations. | string array, char array, MATLAB type system | beginner |
| iStudy | software | An integer database index in Brainstorm scripts identifying a specific study (condition folder) within the protocol. Index-based queries are fast but fragile (order-dependent); name-based queries via bst_get('Subject', SubjectName) are preferred for production scripts. | bst_get, sStudy, sFiles, database index | intermediate |
| Output file tagging | software | The practice of setting a descriptive Comment field on output files produced by a bst_process step, enabling reliable downstream file selection by filtering on the Comment string rather than relying on implicit database ordering. Prevents unintended selection of both input and output files in subsequent processing steps. | sFiles, Comment, bst_process, pipeline chaining | intermediate |
| Batch preprocessing pipeline | algorithm | A sequence of EEG/SEEG signal processing operations (filtering, artifact rejection, epoching, source estimation) encoded as a MATLAB script and applied identically to every recording in a cohort study. The key property is parameter invariance: every recording receives identical filter cutoffs, artifact detection thresholds, and epoch boundaries. | bst_process, reproducibility, operator variability, script template | intermediate |
| Script-level QC assertion | algorithm | A programmatic check embedded in a batch pipeline body that validates whether the output of a processing step meets a priori criteria (e.g., minimum epoch count, maximum bad channel fraction, expected signal variance range) before the pipeline proceeds. Prevents cascading failures from propagating through the cohort. | batch processing, quality control, sFiles, try-catch | intermediate |
| Pipeline chaining | software | The pattern of passing the sFiles output of one bst_process call directly as the input to the next call, creating a sequential signal processing chain without re-querying the database between steps. Ensures that each step operates on the output of the previous step and not on both input and output files. | sFiles, bst_process, FileType, database re-query | intermediate |
| MATLAB Runtime (MCR) | software | The MATLAB Compiler Runtime, a free standalone runtime environment that allows compiled MATLAB applications (including Brainstorm server mode) to execute without a MATLAB license. The MCR version must exactly match the MATLAB version used to compile the application. | server mode, brainstorm server, HPC cluster, compiled binary | advanced |
| Headless execution | software | Running a computational pipeline without any graphical display, typically on an HPC cluster node that has no monitor attached. For Brainstorm, achieved via `brainstorm server` (compiled mode) or `brainstorm nogui` (requires MATLAB license and may need virtual display). | server mode, brainstorm nogui, HPC cluster, Xvfb | intermediate |
| Epileptogenicity index (EI) | clinical | A time-frequency measure (Bartolomei et al.) quantifying how early and how intensely a brain region participates in a seizure. Computed from SEEG recordings by comparing seizure-period spectral energy to baseline; aggregated across multiple seizures per patient to produce a per-contact EI score. An investigational research tool, not validated for clinical SOZ localization. [CITATION NEEDED: Bartolomei F et al.] | seizure onset zone, SEEG, time-frequency analysis, HFO, scripted batch | advanced |
| Engel Classification | clinical | A four-class surgical outcome scale (Class I: seizure freedom; Class II: worthwhile improvement; Class III: doubtful improvement; Class IV: no improvement or worse) widely used in epilepsy surgery research. Class I is the standard benchmark for reporting surgical success. | ILAE Outcome Scale, surgical outcome, drug-resistant epilepsy | beginner |

---
_Research and education only. Not medical advice. Consult qualified epileptologists and neurosurgeons for all clinical decisions._
_Source: [Brainstorm Tutorial 28 — Scripting](https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting)_
