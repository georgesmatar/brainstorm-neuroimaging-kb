---
agent: connectivity-expert
source_tutorial: createprotocol
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 1 — Create a New Protocol

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.

---

## Connectivity Analysis Context

Tutorial 1 performs no connectivity computations. It is a pure software configuration and
organizational step. Nevertheless, every decision made in this tutorial has direct, sometimes
irreversible, consequences for the validity and reproducibility of all subsequent connectivity
analyses. Protocol organization determines:

- Whether connectivity can be computed within a subject, across runs, or across subjects.
- Whether channel geometry is consistent enough to compare functional connectivity matrices
  across sessions or participants.
- Whether source-space connectivity (which requires accurate individual anatomy) can be
  performed at all.
- Whether the database can be shared with collaborators running the same pipeline on multi-site
  epilepsy cohorts.

[EXPERT NOTE: Experienced connectivity researchers configure their protocol settings
deliberately before importing any data. Changing these settings after data import often
requires re-importing all recordings, which is time-consuming and error-prone in large
epilepsy datasets with tens of SEEG channels per subject.]

---

## Step-by-Step Expert Notes

### Step 1: Set Up Brainstorm Directory Structure

**Connectivity perspective:** No computation occurs here. However, separating the program
directory (brainstorm3) from the database directory (brainstorm_db) is structurally important
for connectivity pipelines. Connectivity analyses — particularly coherence matrices, phase-locking
matrices, and graph-theoretic outputs — generate large .mat files that accumulate in
brainstorm_db. Keeping this directory on a high-throughput local drive (rather than a network
share or USB drive) prevents I/O bottlenecks during long connectivity computation loops.

[EXPERT NOTE: Connectivity computation on long continuous SEEG recordings (common in
epilepsy monitoring) can generate intermediate .mat files in the temporary folder that are
many gigabytes in size. Directing brainstorm_db and the tmp folder to fast local storage
(NVMe preferred) is not merely a convenience — it can be the difference between a pipeline
completing in hours versus days.]

**Volume conduction / reference note:** Not applicable at this step.

**Epilepsy network application:** Epilepsy monitoring datasets frequently include multi-day
recordings with 50–150 SEEG channels. The directory structure must accommodate data at this
scale. [UNCERTAIN: Brainstorm's documented behavior for databases exceeding 100 GB has not
been verified in the source tutorial material.]

**Graph theory integration:** Not applicable at this step.

---

### Step 2: Start Brainstorm and Accept License

**Connectivity perspective:** Software initialization. The main relevance is confirming that
required plugins for connectivity computation (e.g., the signal processing toolbox, FieldTrip
plugin for specific metrics) load correctly at startup. Brainstorm's startup messages include
plugin status; researchers planning to use phase-amplitude coupling or information-theoretic
connectivity measures should verify that their dependency plugins initialize without errors.

[EXPERT NOTE: Some connectivity measures available in Brainstorm depend on external toolboxes
(e.g., EEGLAB, FieldTrip). These are installed as plugins and appear in startup diagnostics.
Confirming their presence at Step 2 avoids discovering missing dependencies mid-pipeline after
hours of preprocessing.]

**Volume conduction / reference note:** Not applicable.

**Epilepsy network application:** Indirect — foundational setup.

**Graph theory integration:** Not applicable.

---

### Step 3: Create a New Protocol

**Connectivity perspective:** This is the most consequential step for downstream connectivity
analysis. Two parameters set here — the anatomy policy and the channel file policy — directly
determine the validity of connectivity computations.

**Anatomy policy and source-space connectivity:**

Source-space connectivity (e.g., coherence or phase-locking between reconstructed cortical
source time series) requires an accurate forward model, which in turn requires individual T1
MRI anatomy. Selecting "Yes, use default anatomy (ICBM152)" at the protocol level means all
subjects will use the MNI template brain. For group-level connectivity studies this may be
acceptable when individual MRIs are unavailable, but the spatial precision of source-level
connectivity estimates is substantially reduced. The ICBM152 template does not capture
individual sulcal-gyral geometry; source mislocalization propagates into spurious or missing
connectivity edges.

[EXPERT NOTE: In epilepsy SEEG research, using template anatomy for source reconstruction is
rarely acceptable. SEEG electrodes are implanted according to individual neuroanatomy, and
their contact positions relative to the cortical surface must be computed from the patient's
own MRI and CT. Protocols containing SEEG subjects should always be configured with
"No, use individual anatomy." Using the ICBM152 template for SEEG source reconstruction
would yield systematically incorrect estimates of epileptic network topology.]

**Channel file policy and sensor-space connectivity:**

Sensor-space connectivity measures (coherence, PLV, PLI, wPLI, AEC) are computed between
electrode pairs. The channel file defines which electrodes exist, their names, and their
3-D positions. The choice among three policies has direct implications:

1. **One channel file per acquisition run (default, recommended for MEG):** Each run gets
   its own channel file. SSP projectors computed per run are stored in the correct file.
   Connectivity matrices computed within a run are self-consistent. Cross-run connectivity
   comparisons require verifying that channel layouts match between runs.

2. **One channel file per subject:** All runs within a subject share a single channel file
   and a single set of SSP projectors. This is acceptable for scalp EEG when electrode
   positions are stable across sessions, but requires caution: if electrode positions shift
   between sessions, connectivity estimates will be inconsistent because the spatial filter
   (implied by electrode position) no longer matches the actual recording geometry.

3. **One global channel file for all subjects:** All subjects share a single channel file.
   This setting is appropriate only for studies where every participant was recorded with
   identical sensor geometry (e.g., a standard 64-channel EEG cap with fixed positions and
   no repositioning). For epilepsy studies with variable SEEG implantations across patients,
   this setting is incorrect and will produce invalid connectivity comparisons.

**Formula context — why geometry matters for connectivity:**

Phase-Locking Value: PLV = |⟨e^{i(φx(t) - φy(t))}⟩_t|

The phase difference φx(t) - φy(t) between two electrode signals is interpretable only if we
know which brain regions those electrodes sample. Coherence:

Cxy(f) = |Sxy(f)|² / (Sxx(f) · Syy(f))

is a purely signal-level measure, but interpreting it as reflecting inter-regional coupling
requires that the electrode positions (encoded in the channel file) correctly map signals to
anatomical regions. An incorrect or shared channel file introduces systematic geometric errors
into all spatial interpretations of connectivity matrices.

**Volume conduction / reference note:** The choice of common reference electrode is recorded
in the channel file. For scalp EEG, a common average reference or mastoid reference affects
which pairs of electrodes appear coherent due to the mathematical coupling introduced by
reference sharing. Imaginary coherence (Im(Cxy)) and phase-lag index (PLI) are partially
immune to this artifact because they discard zero-lag interactions attributable to a common
reference. However, this immunity assumes the reference contribution is truly zero-lag; in
practice it is advisable to use a reference-free measure or to explicitly re-reference before
connectivity computation. [UNCERTAIN: Brainstorm's connectivity pipeline documentation on
reference treatment at the protocol-creation stage has not been fully reviewed in this
enrichment pass.]

**Epilepsy network application:** In SEEG-based epilepsy research, the channel file encodes
the implantation scheme: which contacts belong to which depth electrode, their anatomical
labels (hippocampus, amygdala, orbitofrontal cortex, etc.), and their MNI coordinates after
co-registration. This anatomical labeling is the bridge between raw signal connectivity
(a pairwise matrix of coherence or phase synchrony values) and network-level interpretations
such as: "the left hippocampus shows elevated outflow betweenness centrality during the
ictal onset period." Getting the channel file policy wrong at protocol creation will corrupt
all downstream network interpretations.

**Graph theory integration:** Connectivity matrices (N × N, where N = number of channels)
are the adjacency matrices from which graph-theoretic metrics are derived. The nodes of the
graph are defined by the channel file. If the channel file is incorrect or inconsistently
shared across runs, the node set is ill-defined and degree, clustering coefficient, path
length, and betweenness centrality estimates are unreliable.

[EXPERT NOTE: The concept of "hub nodes" in epileptic networks — channels or brain regions
with disproportionately high betweenness centrality that are hypothesized to drive seizure
propagation — depends entirely on having a correct and complete node definition. A missing or
mislabeled channel in the channel file can create artefactual hubs or suppress real ones.
This is an active area of research and hub identification should be treated as a research
hypothesis, not a clinically validated finding.]

---

### Step 4: Configure Backup Strategy

**Connectivity perspective:** Connectivity pipelines in Brainstorm are computationally
expensive. Coherence, PLV, or transfer entropy matrices computed over long SEEG recordings
across 100+ electrode pairs can require hours of computation. Because Brainstorm has no undo
operation, a database corruption event without a backup means losing not just raw data but
all processed connectivity results.

[EXPERT NOTE: In practice, many research groups maintain versioned snapshots of the
brainstorm_db at key pipeline milestones: after preprocessing, after source modeling, and
after connectivity computation. This allows reverting to a known-good state if a downstream
analysis step corrupts a file or if new preprocessing decisions require recomputation from
an intermediate stage rather than from raw data.]

**Volume conduction / reference note:** Not applicable.

**Epilepsy network application:** Multi-year epilepsy research projects accumulate large
databases. Data loss due to absence of backup is a significant risk in long-term studies
tracking connectivity changes across seizures or pre/post-surgical intervals.

**Graph theory integration:** Not applicable.

---

### Step 5: Configure Temporary Folder

**Connectivity perspective:** Connectivity analyses on long recordings are among the most
disk-intensive operations in Brainstorm. For example, computing a cross-spectral density
matrix (the basis of coherence and imaginary coherence) over a 30-minute SEEG recording
with 150 channels requires staging large intermediate matrices in the temporary folder.
Insufficient tmp space causes process crashes that leave partial results and corrupt the
database entry for that analysis node.

[EXPERT NOTE: When running batch connectivity pipelines over multiple subjects (common in
epilepsy cohort studies), the tmp folder should be redirected to the largest available local
drive before starting. The default location ($HOME/.brainstorm/tmp/) is often on a system
partition with limited quota on institutional computing clusters. Failure to redirect tmp
is one of the most common causes of pipeline crashes in large-scale connectivity studies.]

**Volume conduction / reference note:** Not applicable.

**Epilepsy network application:** Long ictal and interictal SEEG recordings are standard
in presurgical epilepsy evaluation datasets. Processing these at scale requires deliberate
disk space management.

**Graph theory integration:** Not applicable.

---

### Step 6: Move or Export a Protocol

**Connectivity perspective:** Protocol portability is essential for multi-site connectivity
research. When a protocol containing completed connectivity analyses is exported, all
computed connectivity matrices (stored as .mat files in brainstorm_db/data/) are included.
This allows collaborators to load a fully processed dataset and inspect connectivity results
without rerunning computationally expensive pipelines.

However, raw file links embedded in Brainstorm's database structure may break if the
original raw data directory is not preserved. The "Copy raw files to database" export option
(File > Export protocol > Copy raw files to database) converts raw file links to embedded
.bst files, making the protocol self-contained. This is the recommended approach for sharing
connectivity analysis datasets.

[EXPERT NOTE: For multi-site epilepsy research consortia, protocol portability allows
harmonization of connectivity analysis pipelines across centers. However, researchers must
verify that channel file definitions, anatomy co-registration procedures, and preprocessing
steps are identical across sites before pooling connectivity matrices. Differences in
reference electrode choice, filter parameters, or epoch length will produce systematically
different connectivity estimates even for the same underlying neural activity.]

[UNCERTAIN: Whether Brainstorm's zip export faithfully preserves all connectivity result
nodes (spectrum files, coherence files, graph metric files) for databases larger than a
few GB has not been verified in the source tutorial material. Manual folder copy + "Load
from folder" may be more reliable for large connectivity databases.]

**Volume conduction / reference note:** Not applicable directly. However, when sharing
preprocessed data, the reference electrode choice embedded in the channel file travels with
the protocol and affects how receiving researchers interpret connectivity results.

**Epilepsy network application:** Data sharing enables pooled analyses across epilepsy
centers, increasing statistical power for connectivity-based biomarker studies. This is
particularly important for rare surgical outcome cohorts where single-center N is small.

**Graph theory integration:** Graph metric files (degree, betweenness centrality, etc.)
stored in brainstorm_db are included in protocol exports, allowing direct comparison of
network topology metrics across sites without recomputation.

---

## Key Connectivity Concepts Introduced

This tutorial introduces no connectivity metrics directly. The following concepts are
established here that are prerequisites for all subsequent connectivity work:

| Concept | Relevance to Connectivity | Limitation Introduced If Misconfigured |
|---|---|---|
| Protocol anatomy policy | Determines whether source-space connectivity is valid | Template anatomy (ICBM152) reduces source localization accuracy; SEEG studies require individual anatomy |
| Channel file policy | Defines the node set of all connectivity graphs | Shared/incorrect channel file corrupts node geometry; invalidates all spatial interpretation |
| Common reference (in channel file) | Affects zero-lag coherence estimates | Common reference inflates coherence and PLV for spatially distant electrodes; use Im(Cxy) or PLI to mitigate |
| brainstorm_db storage location | Determines I/O throughput for connectivity computation | Slow network storage causes pipeline timeouts on large matrices |
| Temporary folder location | Staging area for intermediate connectivity files | Insufficient space causes process crashes mid-computation |
| Protocol portability | Enables multi-site connectivity comparisons | Path mismatches and raw file links can break on destination machines |

---

## Multimodal Connectivity Integration Notes

Tutorial 1 establishes the infrastructure that will later support joint functional and
structural connectivity analysis:

**Functional connectivity pipeline prerequisites established here:**
- Protocol anatomy setting determines whether MEG/EEG source reconstruction (needed for
  source-space functional connectivity) uses individual or template anatomy.
- Channel file policy determines consistency of sensor-space functional connectivity matrices
  across runs and subjects.

**Structural connectivity pipeline prerequisites established here:**
- The anatomy policy ("No, use individual anatomy") is a prerequisite for importing
  diffusion MRI tractography results in later tutorials. Structural connectivity matrices
  (white matter tract strength between cortical regions) require individual parcellations
  aligned to the same MRI space.
- Protocol organization (one subject = one folder with both anatomy and functional data)
  enforces the data coupling needed to register functional connectivity nodes (EEG/SEEG
  contacts) to structural connectivity nodes (tractography endpoints on the cortical surface).

**Joint analysis implication:** Combining functional connectivity (e.g., SEEG coherence
between limbic contacts) with structural connectivity (e.g., white matter tract strength
between hippocampus and temporal neocortex) requires that both modalities share the same
subject anatomy and coordinate space. This is only possible if the protocol was configured
with individual anatomy from the start.

[EXPERT NOTE: The integration of functional and structural connectivity is central to
current epileptic network research. Studies have reported [CITATION NEEDED: multimodal
connectivity in epilepsy] that concordance between high functional connectivity and strong
structural connectivity identifies putative epileptic network cores. Discordance — high
functional coupling without underlying white matter tract — may indicate volume conduction
artifacts or polysynaptic functional coupling. These multimodal comparisons are only
tractable in a correctly configured Brainstorm protocol.]

---

## Content Gaps Identified

- [CONTENT GAP: No explicit instructions on how to handle BIDS-format datasets at the
  protocol level. BIDS-organized data has its own channel and anatomy file conventions that
  may not map directly to Brainstorm's protocol structure.]
- [CONTENT GAP: No guidance on recommended protocol naming conventions for multi-session
  epilepsy studies (e.g., pre-ictal, ictal, post-ictal sessions within one patient).]
- [CONTENT GAP: No discussion of how to configure a protocol for a group-level connectivity
  study where a common parcellation (e.g., Desikan-Killiany atlas) must be applied uniformly
  across all subjects.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All connectivity-based findings cited above as relevant to epilepsy localization or surgery
outcome prediction are research hypotheses. They require validation by qualified clinical
teams integrated with full presurgical evaluation before any clinical use.

CONNECTIVITY ENRICHMENT: docs/processed/tutorial-createprotocol-connectivity-enriched.md
