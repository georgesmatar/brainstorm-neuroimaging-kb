# Technical Companion: Tutorial 7 — Event Markers

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Continuous EEG/MEG signal structure, digital sampling, TTL trigger
> logic, basic understanding of Brainstorm database layout (Tutorials 1–6), familiarity with
> epoch-based analysis concepts
> **Source:** [Brainstorm Tutorial 7 — Event Markers](https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers)
> **Medical disclaimer:** Research and education only. Not medical advice. All epilepsy surgical
> evaluation and clinical decision-making must involve qualified multidisciplinary teams.

---

## Overview

Tutorial 7 teaches the creation, organization, and management of event markers in Brainstorm's
continuous recording viewer. At the level of principle, this tutorial addresses a foundational
problem in systems neuroscience data management: how do discrete, semantically meaningful
time-stamped labels get placed accurately on a continuous electrophysiological stream, stored
reliably without corrupting the original recording, and consumed correctly by every downstream
analysis step? Event markers are not bookkeeping — they are the primary bridge between raw
voltage samples and scientifically interpretable neurophysiological data. The tutorial
demonstrates four event types: simple (single time point), extended (duration-spanning),
channel-specific (electrode-level annotation), and BAD (artifact exclusion). It also
introduces Hierarchical Event Descriptors (HED), non-destructive annotation architecture,
and efficient keyboard-driven annotation workflows. For epilepsy researchers in particular,
the mechanics taught here map directly onto the annotation vocabulary used by clinical
neurophysiologists during presurgical evaluation: seizure onset marking, interictal discharge
counting, high-frequency oscillation detection, and artifact exclusion are all implemented
using exactly these event primitives.

---

## Mathematical Foundations

### Sample-Aligned Event Time Storage

**The problem:** A continuous digital recording consists of voltage samples indexed by
integer sample numbers. Event times originate from diverse sources — hardware trigger pulses,
manual mouse clicks, software-generated timestamps — none of which are guaranteed to fall
exactly at a sample boundary. If event times are stored as arbitrary floating-point values
(e.g., 1.23456789 s), downstream epoch extraction must decide which sample to treat as the
epoch anchor. Different rounding conventions applied at different stages can produce
inconsistent epoch lengths and misaligned time axes across conditions.

**Mathematical formulation:**

```
t_stored = round(t_raw × f_s) / f_s
```

| Variable | Definition | Units/Range |
|---|---|---|
| t_stored | Stored event time, aligned to nearest sample boundary | seconds |
| t_raw | Raw event time as measured or recorded | seconds |
| f_s | Sampling frequency of the recording | Hz (e.g., 600, 1000, 2048) |
| round(·) | Standard rounding to nearest integer | — |

**Derivation sketch:** The sample index corresponding to time t is n = floor(t × f_s).
The exact time of sample n is t_n = n / f_s. Storing t_stored = round(t_raw × f_s) / f_s
ensures that t_stored equals t_n for the nearest sample n, so the inverse mapping
n = t_stored × f_s yields an exact integer. Any other stored value would require
float-to-integer coercion with potential rounding ambiguity at epoch extraction.

**Interpretation:** Every stored event time is exactly representable as an integer sample
index. Epoch extraction routines can safely compute n_event = t_stored × f_s without
floating-point error, guaranteeing that all epochs extracted relative to events of the
same condition have identical sample counts and an identical time axis. At f_s = 1000 Hz
the maximum alignment error introduced by rounding is 0.5 ms — negligible for all standard
EEG/MEG analyses. At f_s = 250 Hz (common in long-term monitoring) the error is 2 ms,
still small relative to typical epoch windows but worth noting for sub-millisecond
synchrony studies.

---

### Epoch Window Frequency Resolution Trade-off

**The problem:** Connectivity estimators and time-frequency analyses require a sufficient
number of cycles within the analysis window to resolve a target frequency. Short windows
improve temporal specificity (capturing a narrow peri-event period) but degrade spectral
resolution. This tension is fundamental to all event-locked analyses.

**Mathematical formulation:**

```
Δf = 1 / T
```

| Variable | Definition | Units/Range |
|---|---|---|
| Δf | Spectral frequency resolution | Hz |
| T | Epoch duration | seconds |

**Derived constraint for connectivity estimation:**

```
T ≥ k / f_low
```

| Variable | Definition | Units/Range |
|---|---|---|
| T | Minimum required epoch duration | seconds |
| k | Number of cycles desired at lowest frequency (typically 3–10) | dimensionless |
| f_low | Lowest frequency of interest | Hz |

**Interpretation:** For delta-band connectivity (f_low = 1 Hz, k = 5), a minimum epoch
of 5 seconds is required. For gamma-band analysis (f_low = 40 Hz, k = 5), 125 ms suffices.
This is why short peri-IED windows (100–500 ms) are adequate for high-gamma connectivity
but inadequate for low-frequency network analyses — the latter require the extended event
windows introduced in Tutorial 7 Step 3.

---

### MVAR Model Dimensionality Constraint

**The problem:** Multivariate autoregressive (MVAR) models used for Granger causality,
partial directed coherence (PDC), and directed transfer function (DTF) have a free parameter
count that grows quadratically with channel count. The available data points from an epoch
must exceed the parameter count by a sufficient margin for stable estimation.

**Mathematical formulation:**

```
N_samples > κ × p × n²
```

| Variable | Definition | Units/Range |
|---|---|---|
| N_samples | Number of time samples in the epoch = T × f_s | samples |
| κ | Safety factor (typically 10 by informal convention) | dimensionless |
| p | MVAR model order (lags) | dimensionless, typically 10–30 |
| n | Number of channels simultaneously modeled | dimensionless |

**Derivation sketch:** An MVAR model of order p for n channels has p × n² coefficient
parameters. Stable estimation generally requires data points substantially exceeding this
number; the factor κ = 10 is a widely cited but formally weakly justified rule of thumb
[CITATION NEEDED: systematic study of MVAR stability vs. sample size].

**Interpretation:** For 64-channel sensor-space EEG at f_s = 1000 Hz with model order p = 20:
N_required = 10 × 20 × 64² = 819,200 samples, requiring T ≈ 819 seconds — impractical for
most event-locked windows. This is the mathematical reason why MVAR-based connectivity in
high-density recordings is computed on source-space region-of-interest (scout) time series
(Tutorial 23) with n = 5–20 rather than on sensor-space data. Extended event windows
(Tutorial 7 Step 3) that define minutes-long resting-state segments can support MVAR
estimation for moderate channel counts.

---

### Coherence Estimator Variance and Trial Count

**The problem:** Connectivity estimators are statistical quantities whose variance decreases
with the number of independent observations (epochs). With few trials, estimates are noisy
and unreliable. Understanding this scaling determines whether the trial count in a given
event structure supports reliable connectivity analysis.

**Mathematical formulation (squared coherence variance approximation):**

```
Var[|C_xy(f)|²] ≈ (1 - |C_xy(f)|²)² / N_epochs
```

| Variable | Definition | Units/Range |
|---|---|---|
| C_xy(f) | Complex coherence between channels x and y at frequency f | dimensionless, |C| ∈ [0,1] |
| N_epochs | Number of independent epochs used in the estimate | integer ≥ 1 |

**Interpretation:** With N_epochs = 40 (the deviant condition in the tutorial's auditory
oddball paradigm) and true coherence C = 0.5, the standard deviation of the coherence
estimate is approximately (1 − 0.25) / sqrt(40) ≈ 0.12. The 95% confidence interval spans
roughly ±0.24 — a wide uncertainty for a measure bounded at [0,1]. Doubling trials to 80
reduces this to ±0.17. The practical implication for epilepsy research: rare seizure types
(1–2 captured) produce highly uncertain connectivity estimates; IED-based epochs with
hundreds of events per night provide much more stable estimates.

---

## Signal Processing and Neuroimaging Concepts

### TTL Trigger Pulse and Event Encoding

**What it is:** A Transistor-Transistor Logic (TTL) pulse is a rapid digital voltage
transition from 0 V (logic low) to 5 V (logic high) and back, lasting 1–100 ms. In MEG
and EEG systems, the stimulus delivery computer asserts TTL signals on a parallel port or
dedicated trigger interface, which are recorded on a dedicated digital channel in the
amplifier. When multiple trigger lines are present (typically 8 bits = 256 possible codes),
the binary combination of simultaneously active lines encodes a decimal event code. Brainstorm
reads these codes at file import and converts each unique code value into a named event group.

**Why Brainstorm does it this way:** The conversion from raw trigger codes to named event
groups at import time separates the physical encoding layer from the semantic labeling layer.
A trigger code of 3 (binary 00000011) may represent "deviant tone" in one paradigm and
"left button press" in another. By converting to named groups early, all downstream functions
see semantically meaningful labels rather than arbitrary integers.

**Key parameters and their effect:**
- Trigger channel name: must match the actual channel name in the recording (e.g., UPPT001
  for CTF, STI 101 for Elekta). Misidentification leads to no events or incorrect events.
- Detection threshold: for analog trigger channels, the threshold for rising-edge detection
  determines sensitivity to noise. Too low: noise produces spurious events. Too high: genuine
  pulses are missed.
- Minimum duration: a minimum pulse width filter prevents noise spikes from being detected
  as events. [UNCERTAIN: exact threshold and minimum-duration logic in Brainstorm's trigger
  channel parser]

**Edge cases:** Software triggers sent via USB or serial interfaces have jitter of 5–50 ms
due to operating system scheduling. This motivates the stim delay correction discussed in
Tutorial 8. Photodiode and microphone-based trigger systems measure the physical stimulus
directly and achieve sub-millisecond timing.

---

### Simple vs. Extended Events: Internal Representation

**What it is:** Simple events represent instantaneous occurrences and are stored as a
[1 × N_events] row vector of times. Extended events represent duration-spanning phenomena
and are stored as a [2 × N_events] matrix where row 1 contains start times and row 2
contains end times.

**Why Brainstorm enforces type consistency within a group:** Every consumer function that
iterates over events in a group (epoching, connectivity computation, statistical analysis)
must handle the times matrix with consistent dimensionality. Mixing [1 × N] and [2 × N]
representations within one group would require conditional branching in every consumer.
More importantly, the semantic concept of "epoch center" is unambiguous for simple events
(the single time) but requires a convention for extended events (start, center, or end).
Enforcing group-type homogeneity eliminates this ambiguity. The type of a group is set
permanently by the first event added to it.

**Key parameters and their effect:**
- Event type choice at creation: irreversible after the first occurrence is added (conversion
  functions exist but create a new group). Choose the type carefully at group creation.
- Start vs. peak marking for extended events: for phenomena with a defined onset (seizure,
  HFO), store onset as t_start; for phenomena with a defined center (peak of a slow wave),
  consider whether simple or extended is the better representation.

**Edge cases:** Automated detection algorithms may output extended events with t_end = t_start
(zero-duration "extended" events) if the detector did not identify a clear offset. These will
display as point events but are technically extended events and will propagate through the
pipeline differently than true simple events.

---

### BAD Segment Naming Convention

**What it is:** Any event group whose name contains the string 'BAD' (case-sensitive in
Brainstorm) is treated as an artifact exclusion region. During epoching, trials whose time
window overlaps any BAD segment are flagged and excluded from averaging and analysis. Multiple
BAD groups with different names are supported, allowing stratified artifact tracking (e.g.,
BAD_muscle, BAD_ictal, BAD_electrode).

**Why Brainstorm implements it as string matching:** The string-match approach allows flexible
naming without requiring a separate database field for the bad-segment flag. A researcher can
create as many BAD groups as needed, each with a descriptive name, and all are uniformly
treated as exclusion regions. The alternative — a per-group Boolean flag — would be cleaner
architecturally but would require a database field change and would not allow the label to
carry semantic content about artifact type.

**Key parameters and their effect:**
- String 'BAD' must be present: a group named 'bad_segment' (lowercase) will NOT be treated
  as bad. Case sensitivity is a known source of user error.
- Multiple BAD groups: all are treated identically by built-in tools. Custom MATLAB scripts
  iterating over events must explicitly handle all BAD group variants or they will silently
  include excluded data.

**Edge cases:** A BAD group with zero events (created but unpopulated) has no effect. A BAD
group that spans the entire recording effectively marks all data as bad; this can happen if
the full-page shortcut is misconfigured to create BAD events on every page.

---

### Non-Destructive Annotation Architecture

**What it is:** Brainstorm stores all modifications to a recording — event markers, bad
channel flags, filter parameters, SSP projectors — in the database link file
(data_0raw_*.mat) without modifying the original raw recording file. The original .ds
directory, .fif file, .eeg file, etc. is never overwritten.

**Why Brainstorm does it this way:** The original raw recording is the ground truth of the
experiment. Modifying it would make it impossible to audit, undo, or re-analyse from a
clean baseline. The link-file architecture ensures that multiple independent annotation
passes can coexist (e.g., for inter-rater reliability studies), annotations can be versioned,
and the original data can be shared with collaborators without embedded modifications.

**Key parameters and their effect:**
- Save frequency: Brainstorm prompts to save when closing, but does not auto-save during
  annotation. Regular manual saves (File > Save modifications) are essential in long sessions.
- Export portability: the data_0raw_*.mat file is specific to the Brainstorm database layout
  and is not directly readable by other software. File > Export all events produces a
  format-independent backup.

**Edge cases:** Because events are stored in the link file and not the original recording,
a collaborator opening the same raw file in MNE-Python, EEGLAB, or FieldTrip will not see
Brainstorm annotations. Cross-tool workflows require an explicit export step.

---

### Channel Events and Spatial Specificity

**What it is:** Channel events associate an event occurrence with one or more named channels,
stored in the sFile.events.channels cell array. When channels is empty, the event is global
(affects all channels). When channels contains one or more names, the event is interpreted
as a local phenomenon at those recording sites.

**Why this matters in SEEG:** SEEG electrodes sample brain tissue at millimetre-scale spatial
resolution. A discharge visible on bipolar contact pair B'3–B'4 but not on adjacent pairs
identifies activity localized to the grey matter between those contacts. Storing this as a
channel event rather than a global event preserves this spatial specificity — which is the
primary scientific and clinical information in SEEG-based epilepsy research.

**Key parameters and their effect:**
- Montage at annotation time: events marked in bipolar montage carry bipolar pair labels;
  those marked in monopolar montage carry monopolar contact labels. The two are not
  interchangeable and must be consistently documented.
- Channel selection before marking: the channel must be selected in the viewer before using
  Ctrl+E. Forgetting to select produces a global event silently.

**Edge cases:** Volume conduction in scalp EEG means that a focal discharge may be visible
on many channels with varying amplitude. In scalp EEG, channel events are less spatially
specific than in SEEG. The bipolar derivation used in SEEG substantially limits volume
conduction spread, making channel events much more anatomically precise.

---

### HED (Hierarchical Event Descriptors)

**What it is:** HED is a standardized, machine-readable vocabulary for annotating
experimental events with semantic content beyond a simple label string. A HED tag for a
deviant auditory tone might be: "Sensory-event, Auditory, Oddball, Frequency/440 Hz". HED
is part of the BIDS (Brain Imaging Data Structure) specification for EEG and MEG data and
is designed to enable cross-study meta-analysis by providing a common semantic layer over
diverse event naming conventions.

**Why Brainstorm implements it:** HED tags extend event annotation from local meaningfulness
(a label that only the originating lab understands) to global interoperability (a label
that any tool or database understanding HED can interpret). For multi-site connectivity
research, HED-tagged events from different labs can be pooled into meta-analyses that would
otherwise be impossible due to inconsistent label naming.

**Key parameters and their effect:**
- CTagger integration: the CTagger GUI provides structured tag editing with validation.
  Free-text HED entry without CTagger is error-prone.
- BIDS sidecar JSON: HED tags can be exported as a JSON sidecar conforming to BIDS, making
  them readable by the full BIDS analysis ecosystem.

**Edge cases:** [UNCERTAIN: extent to which HED tags are currently consumed by downstream
Brainstorm analysis functions beyond display and export. Most Brainstorm analysis tools
use event group labels, not HED strings, for condition selection.]

---

## Brainstorm Implementation Details

### sFile.events Structure

The internal representation of all event information for a recording is the `sFile.events`
struct array. Each element corresponds to one event group and contains:

| Field | Type | Content |
|---|---|---|
| label | char | Group name (e.g., 'standard', 'deviant', 'BAD_muscle') |
| color | [1×3] double | RGB color for display (values in [0,1]) |
| epochs | [1×N] int | Trial indices (for epoched files; empty for continuous) |
| times | [1×N] or [2×N] double | Event times in seconds (sample-aligned) |
| reactTimes | [1×N] double | Reaction times (for response events) |
| select | logical | Whether the group is visible in the viewer |
| channels | {1×N} cell | Per-occurrence channel name lists (empty = global) |
| notes | {1×N} cell | Per-occurrence free-text notes |

This structure is passed by reference to all I/O functions (bst_read_events, bst_save, etc.).
The 'BAD' string match operates on the `label` field.

### Trigger Channel Reading Pipeline

File > Read events from channel invokes a trigger channel parsing routine that:
1. Reads the selected digital channel as a time series.
2. Identifies state transitions by comparing successive samples.
3. Groups transitions by their associated code value.
4. Creates one event group per unique code, named by the decimal code value.
5. Optionally merges codes into named groups based on a user-supplied mapping.

[UNCERTAIN: the exact threshold logic — whether transitions are detected by absolute
threshold crossing or by relative change — is not documented in the tutorial source.]

### Analog Trigger Detection

File > Detect analog triggers applies a threshold-crossing algorithm to a continuous
analog channel (e.g., photodiode, microphone, speaker monitor). This is the correct
approach when hardware TTL synchronization was unavailable or unreliable. The analog
channel is preserved in the recording; only the detected events are added to the
event structure. This does not modify the analog channel data.

### data_0raw_*.mat File Organization

The link-to-raw file stores:
- Extracted file header (format, sampling rate, channel list, duration)
- The complete sFile.events struct array (all event groups)
- ChannelFlag vector (good/bad channel markers)
- History log of all operations applied to the file
- References to SSP projectors and filter parameters

The raw signal data is not stored in this file — it is read on demand from the original
recording file path stored in the header.

---

## Limitations and Assumptions

### Event Marker Methodology

| Assumption | What it means | When it breaks |
|---|---|---|
| Hardware trigger timing is accurate | TTL rising edges are within milliseconds of true stimulus onset | Software triggers via USB/serial have 5–50 ms jitter; non-real-time OS scheduling introduces variable latency |
| Sample alignment captures true event time | round(t × f_s) / f_s is within 0.5/f_s seconds of the biological event | Low sampling rates (f_s = 250 Hz) introduce up to 2 ms alignment uncertainty |
| Event group type is consistent | All events in a group are either simple or extended | Cannot be mixed; type is permanent after first event creation |
| 'BAD' string match identifies all exclusion groups | Any group containing 'BAD' in its name is an exclusion region | Case sensitivity means 'bad_segment' is NOT excluded; typos create silent analysis errors |
| Non-destructive storage preserves all annotations | Saving to link file preserves events across sessions | Crash before saving loses all annotations since last save |
| Channel events reflect local generators | Events marked on specific channels indicate focal neural activity at those sites | Volume conduction in scalp EEG can make focal activity appear on distant channels |
| Event timing consistency across reviewers | Multiple reviewers marking equivalent events produce comparable latencies | Without a pre-specified marking criterion (peak vs. onset), inter-rater latency spread is 20–80 ms for IEDs |
| Automated trigger reading correctly decodes event codes | Brainstorm maps trigger codes to the correct condition labels | Multi-bit code ambiguities, recording system-specific encoding conventions, and partial trigger overlap can produce incorrect groupings |

**What to do when assumptions break:**

- Hardware timing uncertainty: apply stim delay correction (Tutorial 8) or use direct
  physical stimulus monitoring (photodiode, microphone trigger).
- Sampling rate-induced jitter: document as a limitation; for sub-millisecond analyses,
  use a higher sampling rate at acquisition time.
- Inter-rater inconsistency: pre-specify marking criterion in a written annotation protocol;
  compute inter-rater reliability (Cohen's kappa or intraclass correlation) before analysis;
  report reliability coefficient as a methods limitation.
- BAD group not recognized: verify spelling and case; confirm that the string 'BAD' (all
  uppercase) appears in the group name.
- Non-destructive constraint: export events regularly with File > Export all events to
  create a portable backup independent of the Brainstorm database structure.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Brainstorm manual event marking | Tightly integrated with viewer; supports simple, extended, and channel events; non-destructive; HED tags | Events stored in proprietary .mat link file; no auto-save; requires Brainstorm database structure | Primary annotation tool in an all-Brainstorm pipeline |
| EEGLAB event structure | Widely used; exported in .set format readable by many tools; large user community | No native channel-event concept; BAD segment handling differs; no integrated HED support | EEGLAB-centric pipelines; when EEGLAB processing is planned downstream |
| MNE-Python annotations | Pure Python; JSON/CSV export; BIDS-compatible Annotations class; integrates with MNE-BIDS | Different internal structure (onset + duration + description); requires Python environment | Python-based pipelines; BIDS-compliant studies; collaborative multi-tool workflows |
| EDF+ annotations (in-file) | Events embedded in the original recording file; readable by any EDF-compatible software | Modifies the original file (destructive unless a copy is saved); EDF+ text annotation length limited | Clinical systems where annotations must travel with the raw file; hospital archive interoperability |
| BIDS sidecar _events.tsv | Standard format; human-readable; tool-agnostic; supports HED | Separate from the recording; requires manual synchronization; no interactive annotation interface | Data archiving and sharing; multi-site studies; publication-ready annotation format |
| CTF MarkerFile | Native CTF format; compatible with CTF DataEditor; stored in .ds directory | CTF-specific; not portable to other recording formats; requires CTF software to edit | All-CTF MEG workflows where events will be viewed in CTF DataEditor |

---

## Epilepsy Research Applications

Event marker infrastructure is the foundational layer for all quantitative epilepsy
electrophysiology research. The specific applications enabled by Tutorial 7's mechanics are:

### Seizure Inventory and Characterization

Every SEEG and scalp video-EEG monitoring admission requires a seizure inventory: how many
seizures were captured, when did they occur, what was their duration, and what clinical
features accompanied each. This inventory is created and managed as Brainstorm event groups:
simple events for electrographic onset times, extended events for seizure duration, and notes
fields for semiological observations. The temporal density and clustering patterns of the
event list provide the raw data for seizure frequency analyses and pre-ictal state research.

### Interictal Epileptiform Discharge Analysis

Interictal epileptiform discharges (IEDs: spikes, sharp waves, spike-wave complexes) occur
between seizures and are among the primary research variables in epilepsy SEEG studies.
Channel events marking individual IEDs on specific SEEG contacts constitute the input for:

- IED rate per contact per hour (irritative zone density maps)
- IED topographic distribution (irritative zone delineation)
- IED-triggered averages (morphological characterization)
- IED-locked functional connectivity (network activation at discharge time)
- IED propagation sequence analysis (spread from generator to network)

Manual IED marking should follow a pre-specified annotation protocol that defines the
morphological feature being marked (peak of spike, onset of first deflection), the minimum
amplitude criterion, and the minimum inter-event interval. Without this protocol, pooled
annotations from multiple reviewers produce artificially broadened spike-triggered averages.

[CITATION NEEDED: Inter-rater reliability of interictal spike marking — systematic studies
with kappa statistics]

### High-Frequency Oscillation Detection and Marking

HFOs — ripples (80–250 Hz) and fast ripples (250–500 Hz) — have been proposed as
biomarkers of epileptogenic tissue since foundational work in the 1990s–2000s (Bragin A et
al., work in rodent and human hippocampus). Current research examines whether HFO-generating
tissue, marked as channel events after visual or automated detection, overlaps with the
seizure onset zone and whether its inclusion in a surgical resection improves outcomes.

[CITATION NEEDED: Jacobs J et al. on HFO and surgical outcomes; Zijlmans M et al. review
on HFO as biomarker; specific citations to be verified from primary literature]

HFO marking as extended channel events (onset and offset on the specific contact) is the
correct representation. Automated HFO detectors have non-trivial false positive rates due to
muscle artifact in the same frequency range; all automated detections require manual review
before use as epoch definitions.

**RESEARCH CONTEXT ONLY. HFO-based surgical planning is investigational and not in routine
clinical use as of the knowledge cutoff date of this document.**

### Seizure Onset Zone Localization

The epileptologist reviewing SEEG recordings annotates the first contact(s) showing ictal
discharge as channel events. This creates a spatially explicit SOZ record that:
- Documents the onset contact names and their anatomical locations (from CT-MRI coregistration)
- Feeds seed-based connectivity analyses (Tutorial 24) comparing SOZ vs. non-SOZ channels
- Serves as the ground-truth label for machine learning models predicting surgical outcome
  in research contexts

[CITATION NEEDED: SEEG-guided resection outcomes and SOZ localization accuracy —
Cardinale F et al. and Rheims S et al. series; specific citations to be verified]

**RESEARCH AND EDUCATION ONLY. SOZ identification for surgical planning must be performed
by qualified epileptologists as part of a multidisciplinary presurgical evaluation.**

### Ictal Connectivity Analysis with Extended Events

Extended events marking the full ictal period (from electrographic onset to termination)
are prerequisites for the Epileptogenicity Index (EI) computation (Bartolomei et al.)
and for ictal time-frequency and connectivity analyses. The EI quantifies how early and
how strongly a region activates during seizure onset; it is computed from ictal time-
frequency data within extended event windows.

[CITATION NEEDED: Bartolomei F et al. — original EI paper; specific citation details
to be verified from primary literature]

The stationarity assumption of most connectivity estimators is violated during seizure onset,
when the signal transitions rapidly from background to ictal activity. Time-varying methods
(sliding-window coherence, Kalman-filter MVAR, wavelet-based PLV) are more appropriate for
ictal data. Extended event markers define the outer boundaries of these sliding analyses.

### Peri-Ictal Exclusion Strategy

For interictal analyses, ictal and peri-ictal periods must be excluded as BAD segments.
The appropriate peri-ictal buffer (typically 30–120 seconds before onset and after
termination) prevents pre-ictal network changes and post-ictal suppression from contaminating
the interictal data pool. The buffer duration is patient- and dataset-specific and should
be documented as a methods parameter.

[CITATION NEEDED: Standardized peri-ictal exclusion windows for interictal SEEG analysis
— methodological consensus paper if one exists]

### Annotation Quality as a Research Validity Determinant

In epilepsy SEEG research, the annotation file is a primary research data product. Its
quality — completeness, inter-rater reliability, criterion consistency — directly determines
the validity of all downstream analyses. Poorly annotated datasets produce unreliable
connectivity models, incorrect IED rate estimates, and biased SOZ localizations. Research
papers should document: who performed annotations, what criterion was used, and what
inter-rater reliability coefficient was achieved.

---

## Connectivity Analysis Integration

Tutorial 7 is the gating step for event-locked connectivity analyses in the Brainstorm
pipeline (Tutorial 24). The specific integration points are:

**Epoch boundary definition:** Event group labels and their times vectors are the input to
the epoch extraction function (Tutorial 15). The epoch window [t_pre, t_post] relative to
each event defines the connectivity analysis window. Precise event placement (sample-aligned,
hardware-triggered) determines temporal specificity of connectivity estimates.

**Condition structure:** Event groups (standard, deviant, button in the auditory experiment;
seizure, IED, HFO, BAD_ictal in an epilepsy dataset) define the conditions for multi-condition
connectivity contrasts. Each group produces one connectivity matrix (or one connectivity
time-series for time-varying methods). The ratio of trial counts across conditions determines
relative estimator variance.

**Artifact exclusion:** BAD segment markers prevent contaminated epochs from entering
connectivity matrices. Given that connectivity measures scale quadratically with signal
amplitude (coherence involves products of cross-spectra; AEC involves products of envelopes;
MVAR involves covariance matrices), a single missed high-amplitude artifact can corrupt an
entire session's connectivity estimate.

**Resting-state analysis windows:** Extended events marking artifact-free rest periods (not
named BAD) define the long contiguous segments submitted to resting-state connectivity
estimators (AEC, broadband coherence). Frequency resolution is 1/T for each such segment.

**Multimodal integration:** Event markers placed in simultaneous EEG-fMRI recordings include
MRI volume and slice triggers in addition to experimental condition markers. Volume triggers
(one per TR repetition) are used to build gradient artifact templates for removal. After
removal, the condition markers define the HRF convolution model for task-based fMRI analysis.
This multimodal link between electrophysiology timing and BOLD hemodynamics is established
entirely through the event marker infrastructure taught in this tutorial.

---

## Learning Path

**To understand this more deeply:**

- Study: Digital signal theory — sampling theorem, sample indexing, floating-point
  representation in discrete-time systems. Essential for understanding why sample alignment
  matters.

- Study: EEG/MEG trigger systems — TTL logic, parallel port event encoding, photodiode
  vs. speaker triggers, hardware vs. software synchronization. Bridges the gap between
  physical experimental design and the event list seen in Brainstorm.

- Read: Delorme A, Makeig S (2004). EEGLAB: an open source toolbox for analysis of
  single-trial EEG dynamics. Journal of Neuroscience Methods. — Provides context for
  how event structures are handled across the field, not only in Brainstorm.

- Read: Pernet CR et al. (2020). Issues and recommendations from the OHBM COBIDAS MEEG
  committee for reproducible EEG and MEG research. Nature Neuroscience. — Covers
  annotation and metadata standards including HED.

- Read: Niso G et al. (2022). BIDS for MEG. Scientific Data. — For understanding how
  event structures fit into BIDS-compliant data organization.

- Practice: Apply the annotation workflow to an open EEG epilepsy dataset (e.g., from
  Temple University Hospital EEG Corpus or the CHB-MIT Scalp EEG Database) — mark seizure
  onsets as simple events, seizure durations as extended events, and a subset of IEDs as
  channel events. Compute inter-rater agreement with a colleague.

- Next tutorial in sequence: Tutorial 8 (StimDelays) — the direct continuation of
  event timing precision, addressing how to measure and correct stimulus delivery latency
  using the event structure established here.

- Then: Tutorial 15 (Epoching) — where the event structure created here is consumed to
  extract trial-based data segments, and BAD segments are applied for artifact rejection.

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Event marker | signal | A time-stamped label attached to a continuous electrophysiological recording indicating a stimulus, response, artifact, or other event of interest. The primary mechanism by which continuous recordings are converted into analysable trial-based data. | Simple event, Extended event, Event group, Epoching | beginner |
| Event group | software | A named collection of event occurrences sharing the same label, color, and type (simple or extended) in Brainstorm. Corresponds to one experimental condition or annotation category. | Event marker, sFile, Condition label | beginner |
| Simple event | signal | An event marker representing a single time point, stored as a scalar time value. Used for instantaneous phenomena such as stimulus onsets, spike peaks, and response button presses. | Extended event, Event group | beginner |
| Extended event | signal | An event marker representing a time range, stored as a [start_time, end_time] pair. Used for duration-spanning phenomena such as seizures, artifact intervals, sleep stages, and HFO bursts. | Simple event, BAD segment, Ictal window | beginner |
| BAD segment | signal | An extended event group whose name contains the string 'BAD' (case-sensitive). Marks recording intervals to be excluded from analysis. Any epoch overlapping a BAD segment is rejected during epoching. | Extended event, Artifact rejection, Epoching | beginner |
| Channel event | signal | An event marker attached to a specific channel or set of channels rather than the whole recording. Used to annotate focal phenomena such as SEEG interictal discharges, HFOs, and seizure onset contacts. | Event marker, SEEG, Irritative zone | intermediate |
| TTL trigger | signal | Transistor-Transistor Logic pulse — a rapid digital voltage transition (0 V to 5 V) used to communicate event timing from stimulus computers to recording amplifiers. The gold standard mechanism for event synchronization in MEG/EEG with sub-millisecond precision. | Trigger channel, Event jitter, Stim delay | intermediate |
| Trigger channel | signal | A dedicated digital channel in a recording that carries encoded event codes as TTL pulse patterns. Read by Brainstorm at file import to generate named event groups. System-specific channel names: UPPT001 (CTF), STI 101 (Elekta), EXT/STATUS (BioSemi). | TTL trigger, Event group, sFile | intermediate |
| Event jitter | signal | Variability in the time difference between the true onset of a stimulus and the trigger pulse recorded in the EEG/MEG file. Caused by sound card latency, OS scheduling, and cable delays. Jitter broadens event-related averages and connectivity estimates. | TTL trigger, Stim delay, Temporal precision | intermediate |
| Non-destructive annotation | algorithm | A data management design where all analysis modifications (events, bad channels, filters) are stored in separate metadata files without altering the original raw recording. Brainstorm implements this via the data_0raw_*.mat link file. | data_0raw_*.mat, Link to raw file, sFile | intermediate |
| Sample-aligned event storage | algorithm | The practice of rounding event times to the nearest sample boundary: t_stored = round(t_raw × f_s) / f_s. Ensures event times are exactly representable as integer sample indices, preventing floating-point inconsistencies in epoch extraction. | Sampling frequency, Epoching, Time precision | intermediate |
| sFile structure | format | Brainstorm's internal data structure passed to all continuous file I/O functions. Contains file metadata, the complete events struct array, channel flags, and processing history. Not the signal data itself (which is read on demand from the raw file). | data_0raw_*.mat, Event group, ChannelFlag | advanced |
| data_0raw_*.mat | format | Brainstorm database file for a link to a raw continuous recording. Stores extracted header information, the sFile.events struct, ChannelFlag vector, SSP projectors, and filter parameters without copying the raw signal data. | sFile structure, Non-destructive annotation, Link to raw file | intermediate |
| HED tags | software | Hierarchical Event Descriptors — a standardized, machine-readable vocabulary for annotating neuroimaging events with semantic content (e.g., stimulus type, response modality) that is interoperable across tools and datasets. Part of the BIDS specification. | CTagger, BIDS, Event group | advanced |
| CTagger | software | An external GUI tool integrated with Brainstorm for creating and editing HED (Hierarchical Event Descriptor) tags on event groups. Provides validation against the HED schema. | HED tags, Event group, BIDS | advanced |
| Irritative zone | clinical | The brain region generating interictal epileptiform discharges (IEDs), defined by the spatial distribution of IED-annotated channel events across SEEG contacts. Typically broader than the seizure onset zone. Research context only — surgical planning requires multidisciplinary evaluation. | Seizure onset zone, Channel event, IED | intermediate |
| Seizure onset zone (SOZ) | clinical | The cortical or subcortical region from which seizures are generated, identified by channel event annotations on the first SEEG contacts showing ictal discharge. The primary target of epilepsy surgery. Research context only. | Channel event, SEEG, Irritative zone, Engel classification | intermediate |
| Interictal epileptiform discharge (IED) | clinical | A spike, sharp wave, or spike-wave complex occurring between seizures, visible on EEG or SEEG. Marked as channel events in Brainstorm during epilepsy monitoring review. IED distribution defines the irritative zone. | Channel event, BAD segment, Spike | intermediate |
| High-frequency oscillation (HFO) | clinical | Ripples (80–250 Hz) and fast ripples (250–500 Hz) recorded on SEEG contacts. A proposed biomarker of epileptogenic tissue, marked as extended channel events. Detection and use in surgical planning is investigational. Research context only. | Channel event, Extended event, SEEG, Epileptogenic zone | advanced |
| Epoch stationarity | signal | The assumption that signal statistics (mean, variance, spectral density) are constant within an analysis epoch. Required by most connectivity estimators (coherence, MVAR, PDC). Violated during seizure evolution and IED propagation. | Connectivity, Coherence, MVAR | advanced |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 7 — Event Markers](https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers)_
