# Technical Companion: Tutorial 9 — Select Files and Run Processes (Pipeline Editor)

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Basic familiarity with Brainstorm database explorer (Tutorial 1: CreateProtocol); channel file concepts (Tutorial 4: ChannelFile); raw data review (Tutorial 5: ReviewRaw); elementary signal processing (filtering, sampling theory)
> **Source:** [Brainstorm Tutorial 9 — PipelineEditor](https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor)
> **Medical disclaimer:** Research and education only. Not medical advice.

---

## Overview

Tutorial 9 introduces Brainstorm's Pipeline Editor, the mechanism by which arbitrary sequences of signal processing and data management operations are assembled, parameterized, saved, and executed reproducibly across collections of files. At the operational level the tutorial explains how to drag files into the Process1 panel and how to save a pipeline to disk. At the scientific level, however, this tutorial addresses one of the most consequential and under-appreciated problems in neuroimaging research: the non-commutativity of preprocessing operators. Most EEG, SEEG, and MRI preprocessing operations are not mathematically interchangeable — applying them in different orders produces numerically and scientifically different outputs. The Pipeline Editor is the computational instrument that enforces a specified ordering and records it reproducibly. For epilepsy connectivity research specifically, where preprocessing choices directly shape coherence, phase-locking value, and graph-theoretic network metrics, the pipeline is not a convenience tool but the formal specification of the analytical method.

---

## Mathematical Foundations

### Pipeline as Operator Composition

**The problem:** A sequence of preprocessing operations applied to a signal is not simply a list of steps — it is a mathematical composition of functions. Because most EEG/SEEG preprocessing operations are non-commutative, the scientific validity of all downstream results depends on the order in which these operators are applied.

**Mathematical formulation:**

Let a preprocessing pipeline consist of n operators F = {f_1, f_2, ..., f_n}, each mapping signals from one representation to another. The pipeline applies the composition:

```
y = f_n( f_{n-1}( ... f_2( f_1(x) ) ... ) )
```

where x is the raw input signal and y is the processed output. The composition is generally non-commutative:

```
f_2( f_1(x) ) ≠ f_1( f_2(x) )   for most EEG/SEEG operators
```

| Variable | Definition | Units/Range |
|---|---|---|
| x | Raw input signal (continuous recording or epoch set) | Volts (EEG/SEEG), dimensionless after normalization |
| f_i | The i-th preprocessing operator (filter, reference, ICA, etc.) | Operator on R^{C×T} where C = channels, T = time samples |
| y | Processed output signal | Same domain as x, transformed |
| n | Number of operators in the pipeline | Integer >= 1 |
| F | Ordered set of all operators | Ordered tuple |

**Derivation sketch:** The non-commutativity is most clearly demonstrated for the filtering and re-referencing pair. Let H be a bandpass filter operator (convolution with impulse response h) and R be a re-referencing operator (e.g., average reference: R(x)_c = x_c - (1/C) * sum_{k=1}^{C} x_k). Then:

```
H(R(x))_c = (x_c - (1/C) * sum_k x_k) * h
R(H(x))_c = (x_c * h) - (1/C) * sum_k (x_k * h)
```

By linearity of convolution these are equivalent: H(R(x)) = R(H(x)) for linear filters. However, this equivalence breaks when operators are non-linear (ICA, artifact rejection, bad channel marking), when filters are applied to finite segments of different lengths (edge effects), or when the reference computation excludes bad channels that are excluded at different pipeline stages. The practical consequence is that bad channel marking must precede average reference computation for the reference to be uncontaminated, and filtering must precede epoching to avoid edge effects within epoch boundaries.

**Interpretation:** The output of a pipeline is a function of both the parameter values and the application order of every operator in the sequence. Two researchers who apply the same set of operations in different orders are not computing the same quantity, even if they use the same parameter values.

---

### Edge Effects in Finite-Duration Filtering

**The problem:** When a digital filter is applied to a finite-duration data segment, the filter's impulse response extends beyond the available data at both ends of the segment, producing a transient artifact called an edge effect (or filter transient). This is especially important for epoch-based processing.

**Mathematical formulation:**

For a causal FIR filter of order M with impulse response h[k], the filtered output y[n] is:

```
y[n] = sum_{k=0}^{M} h[k] * x[n-k]
```

For an IIR filter (e.g., Butterworth) with transfer function H(z), the step response settles to within a fraction epsilon of its final value after approximately:

```
T_settle ≈ -ln(epsilon) / |ln(|p_max|)|
```

where p_max is the pole with the largest magnitude (closest to the unit circle), which for a 4th-order Butterworth high-pass with 1 Hz cutoff applied at 1000 Hz sampling rate is approximately:

```
T_settle ≈ 1 / f_cutoff   [seconds, APPROX]
```

| Variable | Definition | Units/Range |
|---|---|---|
| h[k] | Filter impulse response at sample k | Dimensionless |
| M | Filter order (FIR) | Integer >= 1 |
| x[n] | Input signal at sample n | Volts |
| y[n] | Filtered output at sample n | Volts |
| T_settle | Approximate settling time of the filter | Seconds |
| f_cutoff | Low-frequency cutoff of a high-pass filter | Hz |
| p_max | Dominant pole of IIR filter transfer function | Complex, |p_max| < 1 |
| epsilon | Acceptable deviation from steady-state response | Dimensionless, e.g., 0.01 |

**Derivation sketch:** For a first-order high-pass IIR, the pole is located at p = exp(-2*pi*f_cutoff/f_s). The step response is 1 - p^n, which reaches (1 - epsilon) of its final value at n = -ln(epsilon)/|ln(p)| ≈ f_s / (2*pi*f_cutoff) samples. For f_cutoff = 1 Hz and f_s = 1000 Hz, this is approximately 159 samples (0.159 s). Higher-order filters have longer effective settling times because multiple poles interact.

**Interpretation:** When epochs shorter than T_settle are filtered, the edge effect contaminates a significant fraction of the epoch. For 1-second epochs filtered with a 1 Hz high-pass, essentially the entire epoch may be within the settling transient. The correct practice is to filter continuous data before epoching, allowing the filter to settle within the recording between epochs rather than restarting at every epoch boundary.

---

### Reference Scheme Effects on Connectivity Estimation

**The problem:** EEG and SEEG recordings measure potential differences between each active electrode and a reference. The choice of reference introduces a systematic spatial filter on the data, which subsequently biases functional connectivity estimates in reference-specific ways.

**Mathematical formulation:**

For common average reference (CAR) applied to C channels:

```
x_c^{CAR}[n] = x_c[n] - (1/C) * sum_{k=1}^{C} x_k[n]
```

The spurious coherence introduced by CAR between any two channels i and j (absent any true coupling) is:

```
Coh_{ij}^{spurious} ≈ 1 / C
```

For bipolar SEEG referencing between adjacent contacts a and a+1 on the same shaft:

```
x_{a,a+1}^{bip}[n] = x_a[n] - x_{a+1}[n]
```

| Variable | Definition | Units/Range |
|---|---|---|
| x_c[n] | Raw recording at channel c, sample n | Volts |
| x_c^{CAR}[n] | Average-referenced recording at channel c | Volts |
| C | Number of channels included in reference computation | Integer, must exclude bad channels |
| Coh_{ij}^{spurious} | Spurious zero-lag coherence induced by CAR | [0, 1], approximately 1/C |
| x_{a,a+1}^{bip} | Bipolar SEEG channel between contacts a and a+1 | Volts |

**Interpretation:** CAR introduces a floor of spurious coherence approximately equal to 1/C between all channel pairs. For a 64-channel EEG cap, this is approximately 0.016 (1.6%), which is small but non-zero and becomes significant for low-coherence frequency bands or for statistical comparisons near threshold. For SEEG with few channels per shaft, bipolar referencing eliminates common-mode noise without introducing a shared reference bias, making it preferable for intracranial connectivity analyses. Imaginary coherence (Im[Cxy]) and weighted phase lag index (wPLI) are reference-insensitive alternatives when CAR must be used.

---

### Spectral Resolution and Epoch Length

**The problem:** Connectivity measures based on cross-spectral analysis (coherence, PLV, PDC) require that epoch length be chosen to provide sufficient spectral resolution for the frequency band of interest.

**Mathematical formulation:**

The frequency resolution of a spectral estimate from an epoch of duration T is:

```
Delta_f = 1 / T   [Hz]
```

The minimum epoch length required to resolve a frequency band of width W centered at frequency f_0 is:

```
T_min >= K / W
```

where K is a constant (typically 5-10) reflecting the number of cycles required for reliable estimation.

A commonly applied rule of thumb for coherence analysis:

```
T_epoch >= 10 / f_lowest   [seconds, APPROX]
```

where f_lowest is the lowest frequency of interest.

| Variable | Definition | Units/Range |
|---|---|---|
| Delta_f | Spectral frequency resolution | Hz, = 1/T |
| T | Epoch duration | Seconds |
| W | Bandwidth of frequency band of interest | Hz |
| f_lowest | Lowest frequency included in analysis | Hz |
| T_min | Minimum epoch duration for reliable estimation | Seconds |
| K | Safety factor (number of cycles) | Dimensionless, typically 5-10 [APPROX] |

**Interpretation:** Short epochs impose a fundamental trade-off: they allow more temporal resolution (more non-overlapping windows, more statistical power per unit recording time) but coarsen spectral resolution. For delta-band connectivity (1-4 Hz), an epoch of at least 2.5 seconds is needed just to resolve the band, and longer epochs (10+ seconds) may be needed for stable coherence estimation. This constraint interacts with pipeline design: the epoch length set in the epoching step of the pipeline must be chosen with the downstream connectivity analysis in mind, not solely for computational convenience.

---

## Signal Processing Concepts

### Operator Non-Commutativity in Preprocessing Pipelines

**What it is:** The property of most EEG/SEEG preprocessing operators whereby applying operators A then B produces a different result than applying B then A. Contrast with linear convolution of two filters, which is commutative; most real preprocessing steps are non-linear or involve data-adaptive operations that break commutativity.

**Why Brainstorm does it this way:** The Pipeline Editor's sequential, ordered list of processes makes the composition order explicit and enforces it identically across all files in a batch. Without this explicit ordering mechanism, operator ordering becomes implicit, undocumented, and potentially inconsistent across subjects.

**Key parameters and their effect:**
- Bad channel marking position: must precede average reference computation; placing it after corrupts the reference with bad-channel artifacts
- Notch filter position: should precede bandpass to avoid intermodulation between the notch and the bandpass transition band
- ICA position: should follow bandpass filtering (ICA is sensitive to slow drift) and average referencing (ICA decomposition is reference-dependent)
- Epoching position: should follow all continuous-data filtering operations to avoid edge effects within epochs

**Edge cases:** Linear operators (multiplication by a constant, linear detrending) are trivially commutative with each other and with linear FIR filters. The non-commutativity that matters is between data-adaptive operators (ICA, average reference with bad channel exclusion) and other operations.

---

### Filter Edge Effects and Their Practical Consequences

**What it is:** A filter transient artifact at the start and end of any finite data segment that arises because the filter's impulse response requires past (and for zero-phase filters, future) data beyond the segment boundaries.

**Why Brainstorm does it this way:** Brainstorm implements filtering on continuous data by default (when raw continuous recordings are loaded), allowing the filter to operate across the full recording length without segment-boundary restarts. The edge effect is then localized to the very beginning and end of the entire recording rather than recurring at every epoch boundary.

**Key parameters and their effect:**
- Filter order (FIR) or pole placement (IIR): higher-order filters have longer settling times, increasing the edge-contaminated margin
- Low-frequency cutoff: lower cutoffs require longer settling times (T_settle ≈ 1/f_cutoff); 0.5 Hz high-pass has a ~2-second edge effect; 0.1 Hz high-pass has a ~10-second edge effect
- Zero-phase filtering (forward-backward): doubles the effective filter order and edge contamination length relative to causal filtering, but eliminates phase distortion

**Edge cases:** When only pre-segmented epochs are available (legacy or shared datasets), edge effects can be partially mitigated by zero-padding or mirror-padding before filtering and then trimming the contaminated margin. The trimmed margin should be at least T_settle on each side.

---

### Re-referencing in EEG and SEEG

**What it is:** The post-acquisition mathematical transformation that changes the reference electrode or derived reference signal against which all channel potentials are expressed. All EEG and SEEG recordings are inherently referenced; re-referencing changes, but cannot eliminate, the reference.

**Why Brainstorm does it this way:** Brainstorm implements re-referencing as an explicit pipeline step rather than a recording-time property, allowing the researcher to apply and compare multiple reference schemes to the same raw data.

**Key parameters and their effect:**
- Common average reference (CAR): subtracts the mean of all good channels; introduces ~1/C spurious coherence; appropriate for high-density scalp EEG
- Linked mastoids: mean of two mastoid electrodes; inflates coherence between hemispheres; generally avoided for connectivity analysis
- SEEG bipolar: difference between adjacent contacts on the same shaft; attenuates common-mode noise; best for intracontact local field analysis
- Laplacian: second spatial derivative; highly local; reduces volume conduction at expense of sensitivity to distant sources

**Edge cases:** Bad channel exclusion before CAR computation is mandatory. Including a flatline or high-impedance channel in the average reference distributes its extreme values across all channels.

---

### Brainstorm Plugin Architecture

**What it is:** Brainstorm's design pattern in which each process is an independent Matlab function stored at `brainstorm3/toolbox/process/functions/`. All functions in this directory are automatically registered at startup. Process functions follow a fixed API (GetDescription, Run) enabling uniform integration into the Pipeline Editor.

**Why Brainstorm does it this way:** The plugin architecture separates the pipeline execution engine from individual process implementations, allowing new processes to be added without modifying core code. This extensibility enables researchers to implement custom algorithms (HFO detectors, custom SEEG reference schemes, custom connectivity measures) that integrate transparently with the pipeline framework.

**Key parameters and their effect:**
- Function file naming (e.g., `process_bandpass.m`): determines the menu label and category in the process browser
- `GetDescription` return fields: define process name, category, input type compatibility, and parameter GUIs
- `Run` function signature: receives input file structs and parameter values, returns output file structs

**Edge cases:** Custom processes must declare compatible input types correctly; incorrect type declarations cause the process to appear grey in menus for incompatible data types, but in some configurations may still be added to the pipeline without an error at configuration time. Runtime errors from type mismatches may produce silent failures rather than explicit errors.

---

### Advanced Database Search Query Syntax

**What it is:** A structured text query language used in Brainstorm's magnifying-glass search interface to filter database files by metadata attributes using logical operators.

**Why Brainstorm does it this way:** Large databases (hundreds to thousands of files across many subjects) cannot be practically browsed manually. A structured query language allows systematic, reproducible file subset retrieval based on metadata attributes.

**Key parameters and their effect:**

| Parameter | Valid Values | Notes |
|---|---|---|
| SearchFor | `name`, `type`, `path`, `parent` | Lowercase; specifies which file attribute to match |
| Equality | `CONTAINS`, `CONTAINS_CASE`, `EQUALS`, `EQUALS_CASE` | Uppercase; specifies matching mode |
| Boolean operators | `AND`, `OR`, `NOT` | AND and OR cannot be mixed within the same parenthetical block |
| Query syntax | `[SearchFor EQUALITY NOT "value"]` | Square brackets delimit conditions; NOT is optional |

**Edge cases:** AND and OR cannot be mixed within a single parenthetical block; nested blocks with consistent operators within each block must be used for complex multi-condition queries. Case-sensitive matching (`CONTAINS_CASE`, `EQUALS_CASE`) is required when file names include distinguishing uppercase/lowercase patterns.

---

## Brainstorm Implementation Details

### Pipeline .mat File Structure

The saved pipeline file is a Matlab `.mat` file containing a structured array. Each array element corresponds to one process and contains:
- `Function`: the process function name (e.g., `'process_bandpass'`)
- `Params`: a struct with all parameter values at the precision used internally by Brainstorm
- `Comment`: the human-readable process label shown in the Pipeline Editor

This format can be inspected programmatically in Matlab (`load('pipeline.mat')`) to extract and tabulate all parameter values without running Brainstorm, which is useful for methods section preparation and cross-pipeline parameter comparison.

### Generated .m Script Structure

The auto-generated `.m` script uses Brainstorm's public process API:

```matlab
sFiles = bst_process('CallProcess', 'process_name', sFiles, [], ...
    'param1', value1, 'param2', value2);
```

Each `CallProcess` block corresponds to one pipeline step. The script embeds the input file list at the top as a cell array of database file paths. Key limitation: this script cannot be reloaded into the Pipeline Editor GUI; it is a one-way export. It can be executed from within a running Brainstorm session via the Script editor or from the command line with Brainstorm in server mode.

### Report File Location

HTML reports are written to `$HOME/.brainstorm/reports/` (on Windows: `%USERPROFILE%\.brainstorm\reports\`) with filenames incorporating timestamps. Reports are not stored inside the Brainstorm protocol folder. For long-term archiving alongside data, reports must be explicitly copied to a persistent location. The "Send report by email" option (File > Send report by email) provides distribution to collaborators.

### Process Type Compatibility

The Process1 panel accepts files of type: Recordings, Sources, Time-frequency, and Other. The Process2 panel accepts two separate lists for operations requiring two input sets (e.g., condition comparisons). Channel files cannot be added to either panel. Processes that are incompatible with the current data type appear greyed out in the process browser but Brainstorm does not always prevent their addition; runtime type mismatch errors may be silent or cryptic.

---

## Limitations and Assumptions

### Limitations of the Pipeline Editor Framework

| Assumption | What it means | When it breaks |
|---|---|---|
| Sequential execution | All processes execute in the specified order, each consuming the output of the previous step | When a process requires a different input type than the prior step's output type; fails silently or with opaque error |
| No automatic dependency validation | Process ordering is entirely the researcher's responsibility | Any pipeline where operator ordering matters scientifically (filtering, referencing, bad channel marking) — incorrect ordering produces wrong results without error |
| .mat pipeline portability | A saved pipeline can be loaded in any Brainstorm installation | Portability across major Brainstorm versions is not guaranteed [UNCERTAIN: exact version compatibility range — verify before cross-version use] |
| Script-pipeline equivalence | The generated .m script applies exactly the same parameters as the .mat pipeline | [UNCERTAIN: whether generated script parameter precision is identical to .mat pipeline in all versions — verify by comparing outputs on test data] |
| Report completeness | All warnings and errors are captured in the HTML report | Silent type-mismatch failures or crashes within process functions may not generate report entries |
| File naming uniqueness | Tags disambiguate re-processed files | Tags are appended to comment strings, not to underlying filesystem filenames; comment-only tags may be ambiguous if not enforced consistently |
| Process2 tab coverage | Not covered in Tutorial 9 | [CONTENT GAP: Process2 tab behavior, use cases, and limitations are not documented in the tutorial source] |

**What to do when assumptions break:** When pipeline outputs appear numerically plausible but scientifically suspect, re-run the pipeline on a single well-understood test file and verify each intermediate output manually. For version-portability issues, regenerate the pipeline from scratch in the new Brainstorm version rather than attempting to load an old .mat file. For silent failures, inspect the report HTML source directly (search for "error" and "warning" strings) and compare the processed file count against the input file count.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Brainstorm Pipeline Editor (.mat) | GUI-configurable; saves exact parameters; loadable across sessions; tight integration with Brainstorm database | No cross-software portability; cannot reload generated .m scripts; no automatic dependency enforcement; not version-controlled natively | Standard choice for Brainstorm-based EEG/SEEG/MEG preprocessing within a single lab |
| Hand-written Matlab scripts | Full programmatic control; conditional logic; loops over subjects; can be version-controlled in Git | Requires manual parameter management; error-prone for large parameter sets; no GUI-level documentation | Large cohort processing with subject-specific conditional logic; HPC cluster execution; multi-software pipelines |
| Nipype (Python) | Cross-software workflow (FSL, FreeSurfer, SPM, ANTs); provenance tracking; distributed execution; version-controlled natively | Does not natively integrate with Brainstorm GUI; requires Python infrastructure; steep learning curve | Multi-software pipelines requiring FSL + FreeSurfer + Brainstorm in one reproducible workflow [CITATION NEEDED: Gorgolewski et al. 2011. Nipype: A flexible, lightweight and extensible neuroimaging data processing framework in Python. Frontiers in Neuroinformatics.] |
| BIDS-Apps / fMRIPrep-style containers | Maximum portability (Docker/Singularity); community-standardized; journal-recommended | EEG/SEEG BIDS support is still maturing; MNE-Python based tools may not cover all Brainstorm-specific analyses | Multi-center studies requiring maximal methodological standardization and container-level reproducibility |
| SPM batch editor | Similar GUI pipeline concept; well-documented; long history in neuroimaging | MRI and fMRI focused; limited EEG support compared to Brainstorm; SEEG not well supported | fMRI and structural MRI preprocessing outside Brainstorm |

---

## Epilepsy Research Applications

### Presurgical SEEG Data Processing

The Pipeline Editor is the operational foundation for any scalable presurgical SEEG research analysis. A 5-day continuous SEEG monitoring recording at 2048 Hz sampling rate from 200 channels produces approximately 200-500 GB of raw data. GUI-based manual processing of this volume is impractical; scripted pipeline execution is a practical requirement, not an option.

A conceptual SEEG seizure analysis pipeline structure (research framework, not a validated clinical protocol):

1. Data import and channel labeling with anatomical assignment
2. Bipolar re-referencing (adjacent contacts within shaft)
3. Notch filter (50 Hz / 60 Hz and harmonics)
4. Bandpass filter matched to analysis frequency band
5. Bad channel and bad segment marking
6. Epoch extraction around seizure onset markers
7. Baseline definition and normalization
8. Connectivity estimation (phase-based or amplitude-based)
9. Statistical comparison across contact groups (seizure onset zone vs. propagation zone vs. non-involved)

[CITATION NEEDED: Standardized SEEG analysis protocols; see Bartolomei group, Frauscher group, and Engel group publications on SEEG methodology]

### High-Frequency Oscillation Analysis Pipelines

[RESEARCH AND EDUCATION ONLY — HFO analysis is investigational and not validated for clinical use]

HFO analysis requires that the preprocessing pipeline preserve frequencies up to 500 Hz (fast ripples). The pipeline must:
- Verify sampling rate is >= 1000 Hz (Nyquist for 500 Hz); SEEG at 512 Hz cannot support fast-ripple analysis
- Set bandpass upper cutoff well above the HFO band of interest (not 70 Hz or 150 Hz)
- Apply bandpass filtering on continuous data to avoid introducing edge-effect artifacts at epoch boundaries
- Use separate tagged pipeline runs for each frequency band (80-250 Hz ripples; 250-500 Hz fast ripples; broadband)

The tag system introduced in Step 8 is the mechanism that prevents the three derivative recordings from overwriting each other in the database.

### Multi-Centre Epilepsy Studies

For multi-centre epilepsy research (necessary for adequate statistical power in surgical outcome and drug-resistance biomarker studies), a shared `.mat` pipeline file distributed to all participating sites is the most direct mechanism for enforcing identical preprocessing parameters. Studies have reported that preprocessing heterogeneity across sites accounts for a substantial fraction of inter-site variability in functional network metrics. [CITATION NEEDED: multi-center connectivity reproducibility studies in epilepsy]

The pipeline file constitutes the shared analytical protocol. Version-controlling this file in a shared repository (Git, OSF) alongside the study analysis plan transforms it from a local configuration file into a community-auditable methods document.

### Interictal Epileptiform Discharge (IED) Quantification

Batch pipeline processing of overnight recordings (Phase I pre-surgical evaluation) enables systematic IED rate quantification across recording sessions. Name filtering by condition (interictal, ictal, post-ictal) is the mechanism for isolating the appropriate segments before IED detection processes are applied. The report viewer provides the file-by-file success log that confirms whether IED detection completed on every session without silent errors.

### Drug Resistance Biomarker Research

[INVESTIGATIONAL — Not validated for clinical use]

DRE biomarker research requires large cohorts (typically N > 50 to achieve adequate power for network topology comparisons) processed with identical pipelines. The combination of pipeline saving, automated script generation, and report auditing addresses the three technical prerequisites: parameter consistency across subjects, scalable execution, and processing integrity documentation. [CITATION NEEDED: Kwan et al. 2010. Definition of drug resistant epilepsy. Epilepsia.]

---

## Connectivity Analysis Integration

The Pipeline Editor is the upstream determinant of every connectivity estimate computed downstream. The following dependencies are critical:

**Preprocessing choices that propagate into connectivity estimates:**

| Preprocessing Decision | Affected Connectivity Measures | Direction of Bias |
|---|---|---|
| Common average reference | Coherence, PLV, PDC | Inflates zero-lag coherence by ~1/C (C = channel count) |
| Linked-mastoid reference | Coherence, PLV | Inflates coherence between hemispheres |
| Low bandpass cutoff too high | AEC, infra-slow connectivity | Underestimates slow amplitude envelope coupling |
| Epoch length too short | Spectral coherence, PDC | Spectral resolution insufficient for narrow-band analysis |
| Epoch overlap | PLV, coherence variance | Inflates effective sample size; reduces statistical independence |
| ICA component rejection of epileptic activity | All connectivity measures | Removes real neural signal if epileptiform components are misclassified as artifact |
| Baseline correction period | PAC, event-related coherence | Wrong baseline shifts amplitude normalization |

**Source-space connectivity pipeline sequence:** For source-space functional connectivity (which is more directly comparable to structural connectivity from DTI tractography than sensor-space connectivity), the correct pipeline macro-structure is:

```
Preprocessing (Tutorial 9) → Head model (Tutorial 20) → Noise covariance (Tutorial 21) →
Source estimation (Tutorial 22) → Scout extraction (Tutorial 23) → Connectivity estimation (Tutorial 24)
```

The pipeline save/load mechanism must document each of these macro-stages as separate saved pipelines or as one combined pipeline, depending on whether intermediate QC steps require human intervention between stages.

**Graph theory implications:** Functional connectivity matrices used to build network graphs (adjacency matrices) are directly determined by the preprocessing pipeline. Degree distribution, hub centrality (betweenness, eigenvector), clustering coefficient, and characteristic path length are all sensitive to whether edge weights reflect true neural synchrony or preprocessing artifacts introduced by incorrect reference schemes, cascaded filtering, or epoch contamination.

---

## Learning Path

**To understand this more deeply:**

- Study: Digital signal processing fundamentals — filter design, impulse response, convolution, the z-transform. [CITATION NEEDED: Oppenheim & Schafer. Discrete-Time Signal Processing. Prentice Hall.]
- Study: Functional connectivity measures in EEG — coherence, PLV, imaginary coherence, wPLI — and their sensitivity to preprocessing choices. [CITATION NEEDED: Nolte et al. 2004. Identifying true brain interaction from EEG data using the imaginary part of coherency. Clinical Neurophysiology.]
- Read: Makeig et al. on ICA for EEG artifact removal; review ICA ordering relative to referencing. [CITATION NEEDED: Makeig et al. 1996. Independent component analysis of electroencephalographic data. Advances in Neural Information Processing Systems.]
- Read: Gross et al. 2013 Good practice for conducting and reporting MEG research. Neuroimage. (Methods transparency standards applicable to EEG/SEEG as well.)
- Read: Gorgolewski et al. 2011. Nipype: A flexible, lightweight and extensible neuroimaging data processing framework in Python. Frontiers in Neuroinformatics. (Alternative pipeline framework for comparison.)
- Practice: Build a minimal test pipeline on a known synthetic signal (sine wave at a known frequency), apply filter > reference > epoch in both orders, and quantify the difference in the output. This demonstrates non-commutativity concretely.
- Practice: Apply the same pipeline to 5 subjects from a public dataset. Save the .mat file. Generate the .m script. Confirm that both execution modes produce bit-identical output files. [UNCERTAIN: whether bit-identical outputs are guaranteed across GUI and script execution modes — verify on test data]

---

## Glossary Contributions

New terms for master glossary (to be merged into `docs/glossary/master-glossary.md`):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Pipeline (neuroimaging) | algorithm | An ordered composition of mathematical operators applied sequentially to neuroimaging data. The pipeline defines a function mapping raw recordings to processed output; because most EEG/SEEG operators are non-commutative, the application order is a scientific decision equal in importance to parameter values. | operator composition, non-commutativity, pipeline editor, batch processing | intermediate |
| Pipeline Editor | software | Brainstorm's graphical interface for assembling, configuring, ordering, saving, and executing sequences of signal processing operations on selected files. Found in the Process1/Process2 panel at the bottom of the Brainstorm GUI. | Process1 tab, Process2 tab, plugin architecture, batch processing | beginner |
| Process1 tab | software | The lower panel in the Brainstorm GUI where a single list of files is assembled for sequential pipeline processing. Accepts Recordings, Sources, Time-frequency, and Other file types; does not accept channel files. | Pipeline Editor, Process2 tab, file selection | beginner |
| Process2 tab | software | A variant of the Brainstorm process panel that accepts two separate file lists, enabling operations requiring two inputs such as between-condition comparisons or contrast analyses. Not covered in detail in Tutorial 9. | Process1 tab, Pipeline Editor, difference | beginner |
| Plugin architecture (Brainstorm) | software | Brainstorm's design in which each process is an independent Matlab .m file in brainstorm3/toolbox/process/functions/, automatically registered at startup. Enables custom processes to be added without modifying core Brainstorm code. | Pipeline Editor, custom process development, process function API | advanced |
| Edge effect (filter transient) | signal | The unreliable signal segment at the start and end of a filtered data segment, caused by the filter's impulse response extending beyond the available data. Duration is approximately inversely proportional to the filter's lowest cutoff frequency (T_settle ≈ 1/f_cutoff for a 1st-order IIR high-pass). Avoided in practice by filtering continuous data before epoching. | FIR filter, IIR filter, filter order, epoching, bandpass | intermediate |
| Operator non-commutativity | algorithm | The mathematical property of most EEG/SEEG preprocessing operators whereby applying operators A then B produces a result different from B then A. The most consequential non-commutativities in practice involve bad channel marking with average referencing, ICA with referencing, and filtering with epoching. | pipeline, operator composition, preprocessing order | advanced |
| Common average reference (CAR) | signal | A re-referencing scheme in which the mean of all good channels is subtracted from each channel. Introduces spurious zero-lag coherence of approximately 1/C between all channel pairs (C = number of channels). Must be computed after bad channel exclusion to avoid contamination. | re-referencing, bipolar SEEG, Laplacian, coherence, volume conduction | intermediate |
| SEEG bipolar reference | signal | A referencing scheme for stereoelectroencephalography in which the potential difference between adjacent contacts on the same electrode shaft is computed. Eliminates common-mode noise, localizes the signal to inter-contact tissue, and is the standard reference for SEEG interpretation and connectivity analysis. | re-referencing, common average reference, SEEG, electrode shaft | intermediate |
| Batch reproducibility | algorithm | The property of a preprocessing pipeline that guarantees identical parameter values are applied to every subject and session in a dataset. Requires a saved pipeline file, a documented file naming convention, and a post-run audit mechanism. | pipeline editor, pipeline saving, report viewer, methods transparency | intermediate |
| Report viewer | software | The Brainstorm HTML report interface displaying execution details, warnings, errors, file counts, and processing duration for a completed pipeline run. Reports are stored in $HOME/.brainstorm/reports/ and must be explicitly copied for long-term archiving. | pipeline editor, pipeline execution, quality control, provenance | beginner |
| Advanced search query | software | A structured text query using SearchFor, Equality, and Boolean operators to retrieve specific files from the Brainstorm database. AND and OR cannot be mixed within the same parenthetical block. | filter by name, Boolean operators, database explorer | intermediate |
| File tag (Brainstorm) | software | A user-defined string appended to an output file's comment field to encode processing history or parameters. Enables re-selection by tag and prevents version confusion when the same recording is processed with different parameters. | pipeline editor, file management, output naming, select files by tag | beginner |
| Imaginary coherence | connectivity | The imaginary part of complex coherence, Im[Cxy(f)], which is theoretically insensitive to zero-lag coupling induced by common reference schemes and volume conduction. Preferred over ordinary coherence when reference-induced artifacts are a concern. | coherence, PLV, wPLI, volume conduction, common average reference | advanced |
| Drug-resistant epilepsy (DRE) | clinical | Epilepsy defined per ILAE 2010 criteria as failure of adequate trials of two appropriately chosen and used antiseizure drug schedules to achieve sustained seizure freedom. Affects approximately 30% of people with epilepsy. No EEG-based computational biomarker for DRE is currently validated for clinical use. | epilepsy, antiseizure medication, biomarker, ILAE, seizure freedom | beginner |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 9 — PipelineEditor](https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor)_
