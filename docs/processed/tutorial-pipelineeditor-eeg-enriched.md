---
agent: eeg-seeg-expert
source_tutorial: pipelineeditor
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 9 — Select Files and Run Processes (Pipeline Editor)

## Signal Processing Context

The Pipeline Editor tutorial is, on the surface, a software workflow tutorial. From the signal
processing perspective, however, it is the tutorial that determines whether every upstream
decision — filter parameters, reference scheme, epoch boundaries — is applied consistently and
reproducibly across every subject, session, and condition in a dataset.

For epilepsy EEG and SEEG research, this matters acutely. Preprocessing choices that are
individually reasonable can interact destructively when applied in the wrong order or with
inconsistent parameters across subjects. A pipeline that filters before referencing produces
different results than one that references before filtering, and that difference is not
cosmetically minor: it propagates forward through source reconstruction, functional connectivity
estimation, and any group-level statistical inference.

The expert value of this tutorial is therefore not in any individual processing step — it is in
understanding that a pipeline is a mathematical composition of operators, and that the composition
order is as much a scientific decision as the parameter values themselves.

---

## Step-by-Step Expert Notes

### Step 1: Selecting Files to Process

**What is actually happening (signal perspective):**
Dragging files into Process1 assembles the input set for every subsequent operation. From a
signal processing standpoint, this step defines the sample population over which all subsequent
statistical and mathematical operations will be computed. The file count shown in brackets is
the N for every downstream operation — miscount here propagates silently.

**Common mistakes:**
The most dangerous version of this mistake in epilepsy datasets is unintentional mixing of file
types that appear similar but are not: raw continuous recordings, pre-notched recordings, and
already-epoched recordings may all be listed under the same subject folder. Running a bandpass
filter on an already-filtered file is not merely redundant — cascaded filtering changes the
effective filter response. The combined filter has a different roll-off, a different phase
response, and potentially different edge-effect characteristics than either filter alone.

[EXPERT NOTE: In SEEG datasets especially, recordings from intraoperative versus long-term
monitoring epochs may coexist in the same protocol folder. Intraoperative recordings often
have different amplifier settings, sampling rates, or electrode configurations. Mixing them
in a single Process1 run without segregation by tag or condition is a common source of
silent batch processing errors.]

**SEEG-specific notes:**
SEEG datasets frequently contain recordings from multiple electrode shafts with heterogeneous
channel counts per shaft. Selecting all files without filtering by condition risks applying
ictal preprocessing parameters (e.g., a wider bandpass to preserve seizure morphology) to
interictal recordings that should be processed with narrower parameters, or vice versa.

**Epilepsy connection:**
For multi-session epilepsy monitoring (days of continuous recording), the file count can be in
the hundreds of one-hour segments. The Process1 file list must be verified not just by count
but by confirming the right sessions are present: pre-ictal, ictal, early post-ictal, and
interictal segments have distinct preprocessing requirements in some analysis frameworks.

**Parameter tradeoffs:**
The Process1 tab accepts Recordings, Sources, and Time-frequency files. Mixing data at
different stages of processing (e.g., raw recordings alongside source-projected files) into a
single pipeline run will cause the pipeline to apply source-level processes to sensor-level data
or vice versa, likely silently failing or producing nonsensical output.

---

### Step 2: Filter by Name

**What is actually happening (signal perspective):**
Name-based filtering is a file-set selection operation — it determines which recordings enter
the mathematical pipeline. This is not signal filtering (bandpass, notch) despite the shared
term. Name filtering controls the composition of the sample population.

**Common mistakes:**
Forgetting to reset or document filter strings between pipeline runs is a reproducibility
failure. If a researcher applies a pipeline with a name filter selecting "seizure" files, then
re-runs with a filter selecting "baseline" files but forgets to update the pipeline documentation,
the two runs are not recoverable as methodologically distinct unless the saved pipeline files
differ.

[EXPERT NOTE: In epilepsy cohort studies involving multiple seizure types (focal onset tonic,
focal onset clonic, focal to bilateral tonic-clonic), name filters are the primary mechanism
for isolating seizure-type-specific subsets. A naming convention applied consistently at
recording import time — for example, embedding seizure type and patient ID in every file comment
— pays compounding dividends when the dataset reaches hundreds of files. The filter interface
here is only as powerful as the naming discipline applied earlier in the workflow.]

**Epilepsy connection:**
Parent-name filtering is particularly useful for isolating a specific patient across a
multi-patient protocol, or for processing only recordings from a specific electrode implantation
configuration when patients have staged electrode placements.

---

### Step 3: Selecting and Ordering Processes

**What is actually happening (signal perspective):**
This is the step with the highest scientific stakes in the entire tutorial. The Pipeline editor
assembles an ordered sequence of mathematical operators f1, f2, ..., fn, and applies the
composition fn(...f2(f1(x))...) to each input file. Because most EEG/SEEG preprocessing
operators are not commutative — the result of applying them in one order differs from applying
them in reverse order — the scientific validity of all downstream results depends on getting
this order correct.

**Correct ordering of preprocessing steps for EEG/SEEG:**

The following ordering is consistent with current practice in EEG/SEEG preprocessing for
epilepsy research [EXPERT NOTE: derived from general signal processing principles and
established preprocessing literature; specific Brainstorm pipeline orderings should be
verified against the individual process documentation]:

1. Bad channel marking (before any spatial operation; bad channels propagate noise into
   re-referencing and spatial filters if not excluded first)
2. Notch filter / powerline removal (50 or 60 Hz and harmonics; best applied to continuous
   raw data before any epoching to avoid edge effects at epoch boundaries)
3. Bandpass filter (applied to continuous data; see detailed discussion below)
4. Re-referencing (average reference, bipolar SEEG, or Laplacian; must follow bad channel
   removal to avoid polluting the reference with bad channel data)
5. Epoching or bad segment marking (after filtering; avoids edge effects within epochs)
6. Artifact rejection or ICA (after epoching when using epoch-based rejection; ICA may be
   run on continuous data depending on implementation)
7. Baseline correction (immediately before or after averaging; must use artifact-free baseline)
8. Averaging (last among time-domain operations on single trials)

[EXPERT NOTE: The ordering above is a general recommendation. Some pipelines legitimately
deviate — for example, high-pass filtering before ICA is standard practice because ICA
algorithms are sensitive to slow drift. The critical point is that the ordering must be
documented and applied consistently across subjects.]

**Filter before or after epoching — the key pitfall:**

Filtering after epoching introduces edge effects at every epoch boundary. A bandpass filter
with a finite impulse response produces a transient response (ringing) at the start and end of
any data segment. When epochs are short — for example, 1-second interictal spike epochs —
the edge effect can corrupt a substantial fraction of the epoch duration.

[EXPERT NOTE: A 4th-order Butterworth bandpass filter with a 1 Hz low-cut applied to a 1-second
epoch will produce an approximately 1-second settling transient — meaning nearly the entire
epoch is contaminated. This is not a theoretical concern; it is a routine source of baseline
distortion in published EEG analyses. The safe practice is to filter continuous data and then
epoch, preserving the filter's natural settling behavior within the continuous recording rather
than forcing it to restart at each epoch boundary.]

The exception is when continuous data is unavailable and only pre-segmented epochs are provided
(e.g., legacy datasets). In this case, filtering should be applied with zero-padding or
mirror-padding to mitigate edge effects, and the contaminated margin should be trimmed after
filtering.

**Re-referencing order:**

Re-referencing must occur after bad channel marking and, typically, after the bandpass filter.
For scalp EEG, applying an average reference before bandpass filtering means the reference
signal contains the full broadband noise of all channels; filtering afterward removes it but
the reference has already been constructed from noisy data. For SEEG bipolar referencing, the
order matters less because bipolar subtraction removes common-mode signals regardless of when
it is applied — but it must still occur after bad channel exclusion to avoid a bad channel
contaminating its adjacent bipolar pair.

[EXPERT NOTE: For common average reference in scalp EEG, the rule is: exclude bad channels
first, then compute the average reference from remaining good channels, then apply the bandpass.
If high-frequency oscillation (HFO) analysis is planned, the reference must be computed before
any aggressive low-pass filter that would have removed the HFO band from the reference signal.
RESEARCH AND EDUCATION ONLY — HFO analysis for surgical planning is investigational and not
validated for clinical use.]

**SEEG-specific notes:**
SEEG bipolar reference (A1-A2, A2-A3, etc. between adjacent contacts on the same shaft) is the
standard reference for SEEG interpretation and analysis. In Brainstorm pipelines, the bipolar
re-referencing process must be applied after bad contact marking: a bad contact corrupts both
the channel it appears in and the bipolar channel derived from its adjacent pair. It is common
practice to mark both members of a bipolar pair as bad if either contact is bad.

SEEG pipelines that plan to analyze high-frequency oscillations must include a check that no
low-pass filter in the pipeline is set below 500 Hz (for fast ripple analysis) before the
reference computation step. [RESEARCH AND EDUCATION ONLY — HFO analysis is investigational.]

**Common mistakes:**
Adding an ICA artifact removal step before re-referencing means ICA is decomposing data that
still contains common-mode noise. The ICA components will reflect the un-referenced data
distribution and will not cleanly separate artifact topographies from signal topographies.
For scalp EEG, ICA should be run on average-referenced, bandpass-filtered data.

**Parameter tradeoffs:**
Pipeline processes that are greyed out indicate type incompatibility but do not prevent
incorrect additions in all cases. The absence of automatic dependency checking means a
researcher can assemble a pipeline that applies source-level statistics to sensor-level data
without any error at configuration time. Errors surface only at execution, and in some cases
may not surface as explicit errors at all — they may produce numerically meaningless output
that passes silently through to the report.

---

### Step 4: Saving and Loading Pipelines

**What is actually happening (signal perspective):**
Saving a pipeline to .mat format preserves not just the process list but the exact parameter
values for every process. This is the machine-readable methods section for every preprocessing
decision made in the pipeline.

**Common mistakes:**
The critical mistake documented in the source — generating a Matlab script before saving the
pipeline — has a deeper implication for reproducibility. The .mat pipeline file is the
authoritative record of what was done. A generated .m script is a human-readable transcript
but cannot be reloaded. If only the script is preserved and the .mat is lost, the pipeline can
be manually reconstructed from the script, but this reintroduction of human steps reintroduces
human error.

[EXPERT NOTE: In any study intended for publication, both the .mat pipeline file and the
generated .m script should be archived. The .mat enables exact replication within Brainstorm;
the .m script enables independent audit of what parameters were used without requiring
Brainstorm to be installed. Many journals and data repositories now require that preprocessing
code or parameter files be deposited alongside data.]

**Epilepsy connection:**
Multi-center epilepsy studies (essential for adequate statistical power in surgical outcome
research — RESEARCH AND EDUCATION ONLY) require that participating sites apply identical
preprocessing parameters. A shared .mat pipeline file distributed to all sites is the most
direct mechanism for enforcing parameter consistency. Even small differences in filter cutoffs
or epoch lengths across sites introduce systematic between-site variance that can masquerade
as between-subject biological variance.

**Parameter tradeoffs:**
Pipeline portability across Brainstorm versions is not guaranteed.
[UNCERTAIN: Whether .mat pipeline files saved in older Brainstorm versions load correctly
in substantially newer versions has not been verified from the source documentation. Users
should test pipeline loading after any Brainstorm software update.]

---

### Step 5: Automatic Script Generation

**What is actually happening (signal perspective):**
The generated .m script is a programmatic representation of the same pipeline, using
Brainstorm's process_... function API. From a signal processing standpoint, the script
applies the same mathematical operations as the GUI pipeline but removes the requirement for
human interaction at execution time.

**Common mistakes:**
Modifying the generated script to add conditional logic (e.g., "if this subject has more than
X bad channels, skip ICA") is a natural impulse but introduces a maintenance problem: the
script has now diverged from the .mat pipeline. Any modification must be documented separately.
A better practice for conditional preprocessing is to use Brainstorm's tag system (Step 8) to
pre-segregate files that require different treatment into separate pipeline runs.

[EXPERT NOTE: For epilepsy cohort processing with hundreds of recording files, the generated
script is typically the entry point for a high-performance computing cluster submission.
Each process_... call maps naturally to a single function call that can be wrapped in a
subject-level loop. The generated script structure makes this wrapping straightforward, but
the researcher must ensure that all file path references within the script are generalized to
the new execution environment.]

**Epilepsy connection:**
Batch scripting enables overnight processing of full SEEG datasets without manual intervention.
A 5-day SEEG monitoring recording at 2048 Hz with 200 channels produces several hundred
gigabytes of raw data. GUI-based processing of this volume is impractical. Script generation
is therefore not a convenience feature for epilepsy SEEG datasets — it is a practical
requirement.

---

### Step 6: Report Viewer

**What is actually happening (signal perspective):**
The HTML report is the provenance record for every file transformation in the pipeline. It
documents which files were processed, in what order, with what parameters, and what warnings
or errors occurred.

**Common mistakes:**
Silent warnings are the most dangerous report entries. A warning that a notch filter produced
no detectable powerline artifact may indicate a correctly clean recording — or it may indicate
that the recording has already been notch-filtered at acquisition time (a common situation
with some clinical EEG systems that apply hardware notch filters). Applying a software notch
filter to already-notch-filtered data is benign in terms of the 50/60 Hz component but can
introduce an artifact at the notch frequency edges if the filter response does not align
precisely with the hardware filter.

[EXPERT NOTE: When processing clinical SEEG recordings from hospital acquisition systems,
always verify with the recording technologist whether the amplifier applied any hardware
filters at acquisition time. Many clinical systems apply a hardware 50 Hz notch by default.
The acquisition metadata embedded in the file header (accessible in Brainstorm's channel
file view) may record this, but hardware filter documentation is often incomplete in clinical
export files.]

**Epilepsy connection:**
For any study involving regulatory-adjacent data (clinical epilepsy recordings obtained under
IRB/ethics approval), the pipeline report constitutes part of the data provenance trail.
Archiving reports alongside data files is required for audit purposes. RESEARCH AND EDUCATION
ONLY — no pipeline report constitutes clinical documentation.

---

### Step 7: Advanced Database Search

**What is actually happening (signal perspective):**
Boolean database search is a file metadata operation. The signal processing implication is
identical to that of name filtering (Step 2): the precision of the search determines the
homogeneity of the file set entering the pipeline.

**Common mistakes:**
Using CONTAINS when EQUALS is required will match file names that include the target string
as a substring. In a dataset where some files are named "spike_burst_001" and others
"spike_001", a CONTAINS search for "spike" will match both, which may or may not be the
intent.

[EXPERT NOTE: In well-structured multi-patient epilepsy databases, a consistent file naming
schema designed at study inception makes advanced search queries simple and reliable. A
recommended schema embeds: patient ID, session number, condition (ictal/interictal/baseline),
seizure type if applicable, and any major preprocessing flag (raw/filtered/referenced).
Retrofitting naming conventions onto an existing disorganized database is substantially more
effort than establishing the convention before data acquisition begins.]

---

### Step 8: Controlling Output File Names with Tags

**What is actually happening (signal perspective):**
File tagging is metadata management. From a signal processing perspective, its importance is
in preventing parameter confusion: when the same recording has been processed with two
different bandpass settings (e.g., 1-70 Hz for spike analysis and 80-250 Hz for ripple
analysis), the tag distinguishes which version is which in the database.

**Common mistakes:**
Not tagging files when running the same pipeline with different parameters causes file
confusion that can contaminate analyses. If two versions of a filtered recording are both
named identically and one overwrites the other, the overwritten processing cannot be
recovered without re-running the pipeline.

[EXPERT NOTE: A disciplined tagging strategy for EEG/SEEG epilepsy pipelines would include
at minimum: the filter band (e.g., "bp1-70", "bp80-250"), the reference scheme (e.g.,
"bipolar", "avgref"), and the artifact rejection method (e.g., "ICA3comp", "SSPcard").
This tagging allows subsequent select-by-tag operations to retrieve exactly the file version
needed for each downstream analysis without ambiguity.]

**Epilepsy connection:**
In HFO analysis pipelines [RESEARCH AND EDUCATION ONLY — HFO analysis is investigational],
the same raw recording may need to be passed through multiple filter configurations: a
broadband pass for visual review, a ripple band for 80-250 Hz detection, and a fast ripple
band for 250-500 Hz detection. Tags are the mechanism that keeps these three derivative
recordings from colliding in the database.

---

## Key Signal Processing Concepts Introduced

**Pipeline (signal processing definition):** An ordered composition of mathematical operators
applied sequentially to a signal. The pipeline is not merely a list of steps — it is a
specification of the mathematical function that maps raw recordings to processed output.
The composition order is a scientific decision because most EEG/SEEG preprocessing operators
are non-commutative: re-referencing followed by filtering produces a result that differs from
filtering followed by re-referencing.

**Edge effect (filter transient):** When a finite-impulse-response or infinite-impulse-response
filter is applied to a finite-duration data segment, the filter's impulse response extends
beyond the available data at both ends of the segment. The resulting transient at segment
boundaries is called an edge effect. Edge effects corrupt a margin of data proportional to the
filter order and the inverse of the lowest filter cutoff frequency. For a 1 Hz high-pass filter,
the edge effect can extend for approximately 1 second on each side of the segment boundary.
Filtering continuous data before epoching avoids introducing edge effects within every epoch.

**Re-referencing:** All EEG and SEEG recordings measure potential differences between each
active electrode and a reference electrode or derived reference signal. Re-referencing
mathematically changes the reference after acquisition. Common schemes: average reference
(mean of all good channels subtracted from each channel — assumes equal spatial sampling of
the scalp), linked mastoids (mean of two mastoid electrodes), bipolar SEEG (difference between
adjacent contacts on the same shaft — standard for SEEG; removes common-mode noise and
localizes the signal to the tissue between the two contacts).

**Batch reproducibility:** The property of a preprocessing pipeline that guarantees identical
parameter values are applied to every subject and session in a dataset. Batch reproducibility
requires: a saved pipeline file (not just a remembered procedure), a documented file naming
convention that prevents version confusion, and a post-run audit mechanism (the report viewer)
that confirms successful execution on every file.

**Plugin architecture (Brainstorm):** Each Brainstorm process is an independent Matlab function
stored in brainstorm3/toolbox/process/functions/. At Brainstorm startup, all functions in that
directory are automatically discovered and registered. This architecture allows custom processes
to be added by placing a new function file in that directory without modifying the core
Brainstorm code. For EEG/SEEG researchers, this means custom HFO detectors, custom SEEG
bipolar reference calculators, or custom artifact rejection algorithms can be integrated
directly into the Pipeline editor framework.

---

## Pitfalls Specific to Epilepsy Datasets

- **Mixed ictal and interictal files in a single pipeline run:** Ictal and interictal segments
  may require different preprocessing parameters (e.g., different epoch lengths, different
  baseline definitions). Mixing them in one pipeline run without careful filtering produces
  inconsistent outputs that are difficult to detect after the fact.

- **Cascaded filtering from re-running pipelines:** If a pipeline is re-run on already-processed
  files (because the output was not tagged and the re-run overwrote the input), the effective
  filter is the cascade of both runs. Cascaded filters change roll-off characteristics and
  group delay, producing a different signal than either filter alone.

- **Average reference contamination by bad channels:** In scalp EEG epilepsy recordings, the
  average reference is computed across all channels. If bad channels (flat lines, electrode
  pops, high-impedance contacts) are not marked before average reference computation, their
  extreme values distort the reference signal and inject artifact into every good channel.
  Bad channel marking must precede re-referencing in any pipeline.

- **ICA component rejection in epilepsy data:** [RESEARCH AND EDUCATION ONLY] ICA components
  that appear artifact-like (e.g., frontal topography with eye-blink morphology) may in some
  cases partially overlap with propagated epileptic discharge topographies, especially in
  frontal lobe epilepsy. Rejecting ICA components without reviewing their time courses for
  epileptiform activity risks removing real neural signal. Every ICA component marked for
  rejection should be reviewed for epileptiform waveform morphology before rejection.

- **Notch filtering already-notch-filtered clinical recordings:** Clinical EEG amplifiers
  often apply hardware notch filters at acquisition. Applying an additional software notch
  filter introduces a second filtering operation at the same frequency. The result depends
  on the alignment of the two notch filters: if they are not identical, the combined response
  may leave a narrow residual artifact or introduce a slight notch frequency shift artifact.

- **Pipeline script modification after generation:** Editing a generated .m script introduces
  a divergence from the .mat pipeline file. If the script is used for batch processing and
  the .mat pipeline is later reloaded for a new batch, the two versions apply different
  operations. All modifications to processing parameters should be made in the Pipeline editor
  and the pipeline re-saved before generating a new script.

- **Epoch length and HFO analysis:** [RESEARCH AND EDUCATION ONLY — HFO analysis is
  investigational] Short epochs (< 500 ms) are incompatible with reliable detection of
  ripple-band oscillations (80-250 Hz), which require several cycles to be detected reliably.
  Pipeline epoch length parameters must be set with the planned downstream analysis in mind.

- **Sampling rate verification before pipeline design:** SEEG recordings at 512 Hz cannot
  support HFO analysis above 256 Hz (Nyquist limit). Designing a pipeline that includes
  an HFO detection step for recordings sampled below 1000 Hz will produce either an error
  or false detections from aliased high-frequency content. Verify sampling rate before
  designing any pipeline that includes high-frequency analysis.
  [RESEARCH AND EDUCATION ONLY]

---

## Expert Notes on Brainstorm Implementation

**Process ordering in the Pipeline editor is not validated automatically.** Brainstorm does
not enforce that re-referencing precedes filtering, or that bad channel marking precedes
average reference computation. The pipeline editor will accept any process ordering.
Scientific correctness of the ordering is entirely the researcher's responsibility.

**The .mat pipeline file stores process parameters as a structured Matlab array.** Each element
of the array contains the process function name and its parameter struct. This format can be
inspected programmatically in Matlab to extract and document all parameter values, which is
useful for methods section writing and for comparison across protocols.

**The generated .m script uses the bst_process('CallProcess', ...) API.** Each line calls one
process function with named parameter arguments. The script is human-readable and can serve
as a methods section template. [UNCERTAIN: Whether all parameter values in the generated
script are guaranteed to be numerically identical to the .mat pipeline parameters in all
Brainstorm versions — this should be verified by comparing output files from both execution
modes on test data.]

**Report files are stored as HTML in $HOME/.brainstorm/reports/.** They are not stored inside
the Brainstorm protocol folder. For long-term archiving alongside data, reports must be
explicitly copied to a persistent location. The "Send report by email" option provides one
mechanism for distributing reports to collaborators.

**Process2 tab** accepts two separate file lists for operations requiring two input sets
(e.g., condition A versus condition B comparisons, or pre-ictal versus post-ictal contrasts).
This tutorial does not cover Process2 in detail. [CONTENT GAP: Process2 tab usage not
described in Tutorial 9 source.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis, surgical planning, and drug-resistance classification require evaluation
by qualified medical teams including neurologists, epileptologists, and neurosurgeons.
No pipeline, automated analysis, or software output from this system constitutes a clinical
recommendation. HFO analysis referenced in this document is investigational and not validated
for clinical use.
