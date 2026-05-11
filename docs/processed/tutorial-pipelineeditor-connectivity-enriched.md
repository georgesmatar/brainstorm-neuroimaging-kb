---
agent: connectivity-expert
source_tutorial: pipelineeditor
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 9 — Select Files and Run Processes (Pipeline Editor)

## Connectivity Analysis Context

Tutorial 9 covers Brainstorm's Pipeline Editor — the mechanism for assembling, ordering,
configuring, saving, and executing chains of signal processing operations across multiple files.
At first glance this is a purely operational tutorial with no connectivity mathematics.
However, from a connectivity research perspective, the Pipeline Editor is the single most
consequential tool in the entire Brainstorm workflow. Every preprocessing decision made in a
pipeline directly shapes the connectivity estimates that emerge downstream. The order of steps,
the choice of filter parameters, the referencing scheme, and the epoching strategy are not
neutral engineering choices — they each introduce specific biases into coherence, PLV, PDC,
PAC, and graph-theoretic metrics.

This enrichment focuses on three themes:

1. How pipeline design choices bias or protect connectivity estimates.
2. How pipeline reproducibility enables valid multi-subject and multi-site connectivity studies.
3. How pipeline documentation serves as the methodological audit trail required for
   connectivity-based epilepsy network research.

---

## Step-by-Step Expert Notes

### Step 1: Selecting Files to Process

**Connectivity perspective:** The file selection defines the analysis population. For
connectivity studies, inconsistent file selection across subjects is a primary source of
spurious group-level differences. If files from different experimental conditions, different
recording montages, or different artifact-rejection epochs are accidentally mixed in one
Process1 list, the resulting connectivity matrices will reflect procedural heterogeneity rather
than true network differences. In epilepsy research, this is particularly consequential when
comparing ictal versus interictal connectivity — an inadvertent mixture renders both estimates
meaningless.

**Volume conduction / reference note:** The file selection step itself has no direct effect on
volume conduction. However, the selection of files recorded under different reference schemes
(e.g., some sessions under linked-mastoid reference, others under average reference) into the
same pipeline run would propagate reference-dependent coherence artifacts uniformly across the
batch, with no way to detect the error post hoc. [EXPERT NOTE: Always verify reference
homogeneity across the Process1 file list before running any connectivity pipeline.]

**Epilepsy network application:** In multi-session epilepsy datasets (e.g., presurgical
monitoring with days of continuous SEEG recording), file selection must separate seizure-onset
segments, propagation segments, and interictal baseline segments into distinct Process1 runs.
Research suggests that mixing ictal and interictal epochs in a single connectivity computation
artificially elevates broadband coherence and suppresses frequency-specific phase relationships
that are diagnostically informative. [CITATION NEEDED: studies on epoch-type contamination in
connectivity estimation]

**Graph theory integration:** The set of files selected corresponds implicitly to the set of
time samples over which the adjacency matrix will be estimated. Larger, more representative
samples generally stabilize graph metrics such as clustering coefficient and characteristic path
length, both of which are sensitive to sample size in finite-data regimes.

---

### Step 2: Filter by Name

**Connectivity perspective:** Name-based filtering is the practical mechanism by which
condition-specific, subject-specific, or session-specific file subsets are isolated for
separate connectivity pipeline runs. For coherence and PLV studies, it is standard practice to
compute connectivity separately for each condition (e.g., eyes-open vs. eyes-closed baseline,
pre-ictal vs. post-ictal) and then compare the resulting matrices. This requires that the
filter step cleanly separates conditions without overlap.

**Volume conduction / reference note:** No direct effect. However, if naming conventions embed
reference information (e.g., "avg_ref_" vs. "mastoid_ref_" prefixes), the filter step can be
used as a guard against accidentally mixing reference schemes in one connectivity batch.
[EXPERT NOTE: Establishing a strict file naming convention that encodes reference scheme,
epoch type, and preprocessing stage is strongly recommended for connectivity research. This
transforms an otherwise purely aesthetic choice into an error-prevention mechanism.]

**Epilepsy network application:** In multi-condition epilepsy protocols, filtering by tags such
as "interictal," "preictal," or "ictal" enables automated routing of data segments to the
appropriate connectivity pipeline. Studies on seizure network dynamics require that this routing
be exact — a single misrouted file can inflate within-condition connectivity variance enough to
obscure group effects. [UNCERTAIN: whether Brainstorm's tag system enforces mutual exclusivity
between condition labels or allows duplicate tagging of the same file]

**Graph theory integration:** The file subset selected at this stage defines the nodes of the
eventual functional connectivity graph only indirectly (nodes are defined by channels or
sources, not by files). However, filtering ensures that edge weights estimated across subjects
reflect equivalent experimental conditions, which is a prerequisite for valid group-level graph
comparisons.

---

### Step 3: Selecting and Ordering Processes

**Connectivity perspective:** This is the most consequential step in the entire pipeline for
connectivity research. The order of preprocessing operations determines whether the final
signal retains the neurophysiological coupling structure of interest or whether it reflects
methodological artifacts. The following ordering principles are critical:

**Recommended order for scalp EEG connectivity pipelines:**

1. Notch filter (power-line noise removal) — before any other filtering, to avoid
   intermodulation with bandpass edges.
2. Bandpass filter (frequency band of interest) — before re-referencing when using
   data-adaptive references such as average reference, because the spatial properties of the
   average reference depend on the spectral content of all channels.
3. Re-referencing — after bandpass filtering. [UNCERTAIN: whether Brainstorm enforces or
   recommends a specific ordering of filtering relative to re-referencing; source does not
   specify]
4. Artifact removal (ICA / SSP) — after referencing, because ICA decomposition is
   reference-dependent.
5. Epoching — after all continuous-data operations, to avoid edge effects within epochs.
6. Baseline correction — immediately before connectivity estimation, to remove slow drift
   that inflates low-frequency coherence.

[EXPERT NOTE: There is no universally agreed ordering for all preprocessing steps across all
connectivity measures. The ordering above reflects common practice in EEG connectivity
literature but specific scenarios (e.g., high-density EEG with spatial filters, SEEG with
bipolar referencing) may require modified sequences. Always justify ordering choices in methods
sections.]

**Volume conduction / reference note:** The position of the re-referencing step in the
pipeline is one of the most impactful decisions for scalp EEG connectivity. Average referencing
applied before bandpass filtering will spread broadband noise from artifact-contaminated
channels into the reference signal, subsequently inflating coherence estimates uniformly across
all channel pairs. Bipolar referencing for SEEG, by contrast, is generally applied as the
first step because it eliminates common-mode noise specific to the recording environment before
any frequency-selective operation.

The choice of reference has the following known effects on connectivity metrics:

- **Coherence:** Average reference introduces spurious coherence proportional to 1/N (where N
  is the number of channels) between all channel pairs that share the reference. This effect
  does not disappear with large N in typical EEG cap configurations. Imaginary coherence
  (Im(Cxy)) is theoretically immune to reference-induced zero-lag coupling but requires
  verification that the imaginary part is non-trivially large relative to noise floor.
- **PLV:** Same volume-conduction and reference sensitivity as coherence. PLI and wPLI are
  preferred when zero-lag coupling from common reference is a concern.
- **Granger causality / PDC / DTF:** These measures are sensitive to the reference through
  their MVAR model fits. Reference-induced spatial correlations create apparent causal
  influences between channels that share a reference even when no true directional coupling
  exists. [CITATION NEEDED: publications quantifying reference effects on Granger-based
  connectivity in EEG]

**Epilepsy network application:** In intracranial EEG (SEEG, ECoG), bipolar montages are
frequently preferred for connectivity analyses because they cancel common-mode noise from
adjacent contacts, reducing spurious coherence between physically close electrode pairs.
Research suggests that functional connectivity matrices derived from bipolar SEEG more reliably
identify seizure-onset zone contacts compared to monopolar referencing, although direct
comparative studies are limited. [CITATION NEEDED: comparison of monopolar vs. bipolar
referencing for SEEG connectivity-based SOZ identification]

**Graph theory integration:** Because the ordering of processes directly affects the signal
entering connectivity estimation, and connectivity estimates define the edge weights of the
functional network graph, the process ordering step effectively determines the topology of the
graph before any graph-theoretic analysis begins. Degree distribution, hub identification, and
small-world properties are all sensitive to whether edge weights reflect true synchrony or
reference-induced artifacts.

---

### Step 4: Saving and Loading Pipelines

**Connectivity perspective:** Pipeline saving is the technical implementation of
methodological reproducibility for connectivity studies. In connectivity research, a pipeline
is not merely a convenience — it is the formal definition of the analytical method. Two
pipelines that differ in a single filter parameter (e.g., bandpass upper cutoff 40 Hz vs.
45 Hz) will produce systematically different coherence and PLV estimates in the gamma band,
which could change the interpretation of functional hub structure in an epilepsy network.

The .mat save format captures all parameter values with numerical precision, whereas a written
methods section in a paper often rounds or omits parameters. Sharing the .mat pipeline file
alongside a publication is therefore a concrete form of computational reproducibility that
exceeds the documentation standard of most current neuroimaging publications. [EXPERT NOTE:
For multi-site or multi-investigator connectivity studies, version-controlling pipeline .mat
files in a repository (e.g., Git) alongside the data provenance log is strongly recommended.
This is not currently automated by Brainstorm but can be implemented externally.]

**Volume conduction / reference note:** No direct effect. However, saved pipelines that omit
the referencing step entirely create a reproducibility trap: researchers who reload the
pipeline and apply it to data recorded under a different reference than the original dataset
will obtain connectivity results that are incomparable but will not receive an automatic
warning. [UNCERTAIN: whether Brainstorm stores reference metadata in the pipeline .mat file or
only stores the process sequence]

**Epilepsy network application:** Standardized pipeline files shared across epilepsy surgery
centers would enable multi-center connectivity benchmarking studies, which are currently
limited by methodological heterogeneity. Studies attempting to validate connectivity-based SOZ
predictors across centers have reported that preprocessing differences account for a
substantial fraction of inter-site variability in functional network metrics. [CITATION NEEDED:
multi-center connectivity reproducibility studies in epilepsy; [UNCERTAIN: whether any
published multi-center Brainstorm-based connectivity pipelines have been deposited publicly]]

**Graph theory integration:** Reproducible pipelines ensure that the graph construction
procedure (threshold selection, weight normalization, binarization vs. weighted networks) is
identical across subjects and sites, which is a prerequisite for meaningful group-level graph
comparisons of clustering coefficients, path lengths, and hub centrality.

---

### Step 5: Automatic Script Generation

**Connectivity perspective:** Script generation converts the GUI pipeline into executable code,
enabling fully automated, operator-independent processing of large connectivity datasets.
For connectivity studies involving hundreds of epochs or dozens of subjects, GUI-based
processing is not feasible — a single operator introduces variability through inconsistent
manual parameter entries that would be invisible to reviewers. Scripted pipelines eliminate
this operator-dependent variability entirely.

[EXPERT NOTE: Script-based pipelines are particularly important for phase-amplitude coupling
(PAC) analyses, which require processing at two frequency bands simultaneously and typically
involve nested loops over frequency pairs. Manual GUI operation for PAC across a multi-subject
dataset would be error-prone and not scalable. The generated .m script provides a natural
template for extending to PAC loops by adding band-specific parameters programmatically.]

**Volume conduction / reference note:** Scripts generated from pipelines that include a
re-referencing step will hard-code the reference type and parameters. This is appropriate for
reproducibility but requires that the script author verify the reference is correctly specified
before batch execution — a wrong reference applied silently to 40 subjects in a cohort study
would require full reprocessing of all connectivity matrices.

**Epilepsy network application:** Automated scripting supports the construction of
subject-level connectivity matrices for subsequent group-level network analysis (e.g.,
computing betweenness centrality for each contact across all subjects in a SEEG cohort to
identify putative epileptogenic hubs). Without automated scripting, cohort-level connectivity
analyses of this type are practically infeasible. Research using connectivity-based hub
identification for SOZ prediction has uniformly relied on scripted rather than GUI-based
pipelines, which is a prerequisite for the sample sizes needed to achieve statistical power.
[CITATION NEEDED: specific studies using scripted Brainstorm pipelines for SEEG connectivity]

**Graph theory integration:** Scripted pipelines can be extended to include post-connectivity
graph construction steps — threshold the connectivity matrix, binarize or retain weights,
compute degree and betweenness centrality per node, and export to graph analysis toolboxes
(e.g., Brain Connectivity Toolbox). This extension is not part of the Brainstorm pipeline
editor natively but is the standard next step in a connectivity analysis workflow.

---

### Step 6: Report Viewer

**Connectivity perspective:** The report viewer provides the audit trail for detecting silent
processing failures that would corrupt connectivity estimates without producing visible output
errors. In connectivity research, the most dangerous failure mode is not a crash but a silent
completion with subtly wrong parameters — for example, a filter that ran at the wrong
frequency due to a sampling-rate mismatch, or an epoch that contained a retained artifact
segment. Both would produce a connectivity matrix that looks plausible but reflects artifact
rather than neural synchrony.

[EXPERT NOTE: For connectivity pipelines, the report should be reviewed with particular
attention to: (1) warnings about filter instability or transition-band aliasing, (2) the number
of files successfully processed vs. the number selected (discrepancies indicate silent failures),
(3) processing duration anomalies that may indicate data dimension mismatches, and (4) any
warnings about insufficient data length relative to requested epoch duration, which affects
spectral resolution and therefore the frequency precision of coherence estimates.]

**Volume conduction / reference note:** No direct effect on connectivity estimates. However,
report warnings about channel dropout or bad-channel interpolation events can indicate that the
reference computation (average reference) was affected by channel loss, potentially inflating
coherence in ways not captured by the final matrices.

**Epilepsy network application:** In regulated presurgical evaluation research, the report
viewer output constitutes part of the data provenance documentation. Studies investigating
whether connectivity-based metrics contribute to surgical decision support require
demonstrable processing integrity — the HTML report is currently the primary mechanism
Brainstorm provides for this. [EXPERT NOTE: For publishable epilepsy network studies, saving
and archiving all pipeline reports alongside the processed data is strongly recommended as part
of a reproducible research data management plan.]

**Graph theory integration:** Report review should precede any graph construction step. A
connectivity matrix derived from a pipeline run with unreviewed warnings may contain
non-physiological edges with anomalously high weights that artificially inflate hub centrality
for specific nodes — potentially misidentifying artifact channels as network hubs.

---

### Step 7: Advanced Database Search

**Connectivity perspective:** Advanced search enables programmatic selection of connectivity-
relevant file subsets from large databases — for example, retrieving only source-level
time-series files (as opposed to sensor-level) for source-space connectivity analysis, or
selecting only files tagged with a specific frequency-band label after spectral decomposition.

[EXPERT NOTE: In large SEEG connectivity datasets where hundreds of file variants may exist
(different reference schemes, different bandpass settings, different epoch types), the
advanced Boolean search is the primary mechanism for ensuring that the correct file version
enters each connectivity pipeline. A query error that selects sensor-space files instead of
source-space files for a source-level connectivity analysis will produce numerically valid but
scientifically invalid results that are difficult to detect post hoc.]

**Epilepsy network application:** The ability to search by parent name (subject or condition)
enables automated construction of subject-specific connectivity loops — iterating through all
subjects in an epilepsy cohort and processing each subject's interictal segments through an
identical connectivity pipeline without manual file selection at each iteration.

---

### Step 8: Controlling Output File Names with Tags

**Connectivity perspective:** Output tagging is the mechanism by which multiple connectivity
analyses with different parameters can coexist in the same database without overwriting each
other. In connectivity research this is essential when exploring parameter sensitivity —
for example, comparing coherence matrices computed with different frequency bands, different
epoch lengths, or different connectivity measures (PLV vs. wPLI vs. imaginary coherence) on
the same dataset.

[EXPERT NOTE: A systematic tagging convention for connectivity outputs is strongly recommended.
Example: appending "plv_alpha_2s_avgref" to tag a PLV matrix computed in the alpha band using
2-second epochs under average reference. This encodes all analysis-defining parameters in the
file name, enabling re-selection of specific connectivity variants for downstream graph
analysis without ambiguity.]

**Volume conduction / reference note:** No direct effect. However, if the reference scheme
used in a connectivity analysis is not encoded in the output tag, the resulting file is
methodologically ambiguous. Two coherence matrices from the same subject computed under
different references are not interchangeable for graph construction, and without a tag
distinguishing them, a downstream pipeline step may select the wrong one silently.

**Epilepsy network application:** In multi-parameter connectivity studies (e.g., comparing
ictal vs. interictal functional connectivity across multiple frequency bands), the tag system
allows all variants to be stored in the database simultaneously and retrieved selectively for
statistical comparison — for example, comparing delta-band coherence matrices between ictal
and interictal conditions across all subjects in a cohort, while keeping theta, alpha, and
gamma variants available for follow-up analyses.

**Graph theory integration:** Tags that encode connectivity parameters directly support
reproducible graph construction, since the edge weights of the functional network graph are
uniquely identified by the connectivity parameter set embedded in the tag. This enables
systematic graph-metric comparisons across parameter variations, which is a standard
sensitivity analysis in epilepsy network research.

---

## Key Connectivity Concepts Introduced

| Concept | Connectivity Relevance | Critical Limitation |
|---|---|---|
| Process ordering | Determines whether preprocessing artifacts precede or follow reference correction, shaping coherence and PLV baseline | No automatic dependency enforcement in Brainstorm pipeline editor |
| Re-referencing position | Reference scheme inflates zero-lag coherence and PLV; position in pipeline determines whether filtered or unfiltered signal enters the reference computation | Average reference spreads channel-specific artifacts into all channels |
| Pipeline reproducibility | Identical pipelines across subjects are prerequisite for valid group-level graph metrics | Pipeline .mat files do not self-document data recording conditions (montage, sampling rate) that affect connectivity |
| Script generation | Enables cohort-scale connectivity analysis without operator-introduced variability | Generated scripts cannot be reloaded into GUI pipeline editor; requires external version control |
| Output tagging | Enables coexistence of multiple connectivity variants with different parameters in the same database | Tags are appended to comment strings; underlying filenames may not encode all relevant parameters |
| Report auditing | Detects silent processing failures that would corrupt connectivity matrices | Report does not flag reference-related biases; requires expert interpretation |

---

## Preprocessing Choices That Affect Connectivity: A Reference Table

The following table summarizes how each major preprocessing decision made in a Brainstorm
pipeline affects downstream connectivity estimates. This is not covered in Tutorial 9 itself
but is the essential interpretive context for pipeline design in connectivity research.

| Preprocessing Decision | Affected Connectivity Measures | Direction of Bias | Mitigation |
|---|---|---|---|
| Common average reference (scalp EEG) | Coherence, PLV, PDC | Inflates spurious zero-lag coherence by ~1/N | Use imaginary coherence, PLI, or wPLI; use bipolar or Laplacian reference for connectivity |
| Linked-mastoid reference | Coherence, PLV | Inflates coherence between hemispheres and mastoid-proximal channels | Avoid for connectivity; prefer average or source-space analysis |
| Low bandpass cutoff too high (e.g., 1 Hz instead of 0.1 Hz) | AEC, slow cortical connectivity | Removes slow amplitude envelope fluctuations; underestimates infraslow connectivity | Use appropriate low-cutoff for frequency band of interest |
| Notch filter at power-line frequency | Coherence at line frequency | Removes genuine neural synchrony if present near line frequency (rare) | Apply notch before bandpass; verify no physiological signal at notch frequency |
| Epoch length too short | Spectral coherence, PDC | Insufficient spectral resolution; frequency bins too coarse for narrow-band connectivity | Epoch length >= 10 / (lowest frequency of interest) seconds as a rule of thumb [APPROX] |
| Epoch overlap | PLV, coherence variance | Reduces statistical independence between epochs; inflates effective sample size | Avoid overlap for statistics; use non-overlapping epochs for connectivity estimation |
| Baseline correction method | PAC, event-related coherence | Wrong baseline period shifts amplitude normalization, affecting PAC modulation index | Select task-appropriate baseline; document baseline choice in methods |
| ICA artifact removal | All connectivity measures | Removal of non-neural ICA components reduces artifact-driven coherence | Verify components removed are artifactual; ICA component selection affects connectivity |

[EXPERT NOTE: This table is based on general principles from the EEG connectivity methods
literature and should be treated as a reference framework rather than a definitive protocol.
Specific parameter choices must be validated against the characteristics of the dataset and
the connectivity measure being used.]

---

## Multimodal Connectivity Integration Notes

Tutorial 9 does not directly address multimodal connectivity, but the pipeline architecture it
establishes is the foundation for integrating functional and structural connectivity in
epilepsy research:

**Structural-functional pipeline separation:** In multimodal studies, separate pipelines are
typically run for functional connectivity (from EEG/SEEG recordings) and structural
connectivity (from DTI tractography). The Pipeline Editor's save and load functionality
enables these separate pipelines to be documented, version-controlled, and reported
independently — which is required when methods sections must describe functional and
structural preprocessing separately.

**Source-space connectivity pipeline:** Functional connectivity computed in source space
(after source estimation using beamformers or MNE, Tutorials 20-23) is more directly
comparable to structural connectivity than sensor-space connectivity, because sources can be
co-registered with tractography atlas regions. A source-space connectivity pipeline therefore
requires that the pipeline editor sequence: preprocessing → source estimation → scout-level
time-series extraction → connectivity computation. The ordering of these four macro-steps,
each of which may itself be a sub-pipeline, must be documented using the save/load
functionality to ensure reproducibility across subjects.

**Edge definition consistency:** For functional-structural connectivity comparison, the nodes
of both graphs must be defined identically (e.g., the same parcellation atlas). The pipeline
editor's file tagging mechanism can encode the atlas used in the scout extraction step,
ensuring that the functional connectivity matrix and structural connectivity matrix being
compared are both defined over the same node set.

[EXPERT NOTE: The Pipeline Editor is a necessary but not sufficient tool for multimodal
connectivity research. It manages the computational sequence but does not manage the
conceptual alignment between functional and structural connectivity definitions. That
alignment requires explicit methodological decisions that must be documented outside the
pipeline .mat file.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All claims about epilepsy network characterization and surgical outcome are investigational
and require integration with full clinical evaluation by qualified multidisciplinary teams.
