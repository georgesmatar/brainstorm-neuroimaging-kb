---
agent: connectivity-expert
source_tutorial: scripting
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 28 — Scripting

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments. All references to
epilepsy network analysis, seizure onset zone localization, and outcome prediction are
investigational research contexts only.

---

## Connectivity Analysis Context

Tutorial 28 teaches MATLAB-based scripting of the Brainstorm analysis pipeline. While the
tutorial itself is infrastructure-oriented — covering startup modes, script generation,
database queries, and batch execution — it provides the computational scaffold on which every
connectivity pipeline in this series ultimately runs.

From a connectivity perspective, this tutorial is critical because:

1. Virtually all meaningful connectivity analyses require processing many subjects, many
   frequency bands, and often many parameter configurations simultaneously. Manual GUI
   interaction is not scalable to that scope.
2. Connectivity estimates (coherence, PLV, PAC, Granger causality, graph metrics) are highly
   parameter-sensitive. Scientific rigor requires systematic parameter sweeps, which are only
   tractable through scripting.
3. Reproducibility — an absolute requirement for connectivity research used to support
   clinical hypotheses — depends on scripted, version-controlled analysis pipelines.

The scripting infrastructure described here does not introduce new connectivity mathematics,
but it governs how every connectivity method described elsewhere in this series is applied
at scale.

---

## Step-by-Step Expert Notes

### Step 1: Start Brainstorm in Appropriate Mode

**Connectivity perspective:** The choice of startup mode is the first design decision in any
large-scale connectivity study. Interactive GUI mode (brainstorm) is appropriate only for
exploration and parameter development. For any production connectivity pipeline processing
more than a handful of subjects, `brainstorm nogui` or `brainstorm server` must be used.

Connectivity pipelines are computationally intensive. Spectral coherence and phase-coupling
estimates scale with O(N^2 * F * T) where N is the number of channels, F is the number of
frequency bins, and T is the number of time samples. For a 256-channel EEG with broadband
spectral analysis over a 10-minute recording, the resulting connectivity matrices are
substantial in both computation time and memory. Cluster execution is not optional for
cohort-scale connectivity research — it is a practical necessity.

**Volume conduction / reference note:** Not directly applicable to this step, but the
execution mode determines whether volume conduction correction steps (imaginary coherence,
wPLI, PLI) can be validated interactively before batch deployment. Always validate the
volume conduction correction strategy on a representative subject in GUI mode before
deploying the batch script.

**Epilepsy network application:** Multi-center epilepsy connectivity studies — comparing
functional connectivity profiles across patients with different epilepsy syndromes, or
tracking connectivity changes across pre-ictal, ictal, and post-ictal states — require
processing cohorts of tens to hundreds of subjects. Cluster execution (brainstorm server) is
the enabling step for these studies.

**Graph theory integration:** Graph-theoretic analyses of epilepsy networks require
constructing adjacency matrices across all channel pairs for all subjects, then computing
degree, betweenness centrality, clustering coefficient, and path length per subject, and
finally performing group-level statistics. All of these steps must be scripted for cohort
work. The graph is defined as: nodes = EEG/SEEG channels or source-space parcels; edges =
connectivity metric values (e.g., coherence magnitude, PLV, or wPLI) thresholded or
weighted.

---

### Step 2: Generate Script Template from Process Pipeline

**Connectivity perspective:** The "Generate .m script" function is particularly valuable
for connectivity pipelines because connectivity processes in Brainstorm have many nested
parameter options — frequency band definitions, window lengths, overlap, coherence type
(magnitude, imaginary), phase-coupling methods — that are error-prone to specify manually.
Generating the template from a validated GUI pipeline guarantees that parameter structures
match what Brainstorm expects.

For a coherence pipeline, the generated template will include the correct invocation of
`process_cohere1` or `process_cohere2` with all nested option fields pre-populated. For
phase-amplitude coupling, it will capture the correct low-frequency phase band and
high-frequency amplitude band parameters. The researcher's task is then to wrap this
validated single-subject call in a subject loop.

**Volume conduction / reference note:** The choice between magnitude coherence and imaginary
coherence must be made before generating the script template. These are different process
calls in Brainstorm. Once the template is generated for imaginary coherence, it cannot be
silently reverted to magnitude coherence at runtime without modifying the process name and
options — making the script an explicit record of the volume conduction correction strategy.
This is scientifically desirable: the analysis choice is encoded in the script, not left
implicit.

**Epilepsy network application:** For epilepsy studies, the pipeline validated manually
on one patient's SEEG recording (verifying that connectivity estimates look sensible,
that artifact epochs are excluded, that frequency bands of interest are correctly specified)
should be the exact pipeline captured by script generation. This validated-then-scripted
workflow protects against the common error of running a slightly different parameter
configuration in batch than in the exploratory analysis.

---

### Step 3: Understand Script Structure (Header, Body, Footer)

**Connectivity perspective:** For connectivity-specific scripts, the three-section structure
maps naturally onto the stages of a connectivity analysis:

- **Header:** Define subjects, define frequency bands of interest (e.g., theta 4-8 Hz,
  alpha 8-13 Hz, beta 13-30 Hz, gamma 30-80 Hz, HFO 80-250 Hz for SEEG), define connectivity
  method parameters (window length, overlap, normalization), and initialize the report.
- **Body:** Execute the connectivity pipeline in sequence — typically: (1) import and
  preprocess data, (2) compute connectivity matrices per subject per frequency band, (3)
  aggregate to group-level matrices, (4) threshold and binarize for graph analysis, (5)
  compute graph metrics.
- **Footer:** Save the report, export connectivity matrices and graph metric tables to
  standard formats (.mat, .csv) for statistical analysis, and send email notification.

The `bst_process('CallProcess', process_name, sFiles_A, sFiles_B, options)` syntax for
two-input processes (Process2) is essential for all pairwise connectivity measures. The
distinction between Process1 (single file list) and Process2 (two file lists, A and B) maps
directly to the mathematical structure of connectivity: pairwise connectivity between two
sets of signals requires two input streams. For within-set connectivity (all pairs within a
single recording), both sFiles_A and sFiles_B refer to the same file.

**Volume conduction / reference note:** The report generated by `bst_report` provides an
audit trail that should explicitly document the volume conduction correction strategy used.
Consider adding a comment to the script header that states the chosen correction method
(e.g., "imaginary coherence used to address volume conduction; average reference applied")
so that the HTML report serves as a complete methodological record.

**Epilepsy network application:** The body section of an epilepsy connectivity script
will typically contain calls to:

1. `process_cohere1` or `process_cohere2` for spectral coherence or imaginary coherence
2. `process_plv1` or `process_plv2` for phase-locking value or wPLI
3. `process_pac` for phase-amplitude coupling analysis in SEEG
4. Graph metric computation steps applied to the resulting connectivity matrices

Each of these produces `sFiles` structures with FileType `'timefreq'` or `'matrix'`, which
must be correctly chained as inputs to subsequent steps.

---

### Step 4: Query and Modify the Database

**Connectivity perspective:** For connectivity pipelines, database queries are used to
select specific file types at specific processing stages. The critical distinction is
FileType:

- `'data'` files: preprocessed EEG/SEEG epochs — input to connectivity computation
- `'timefreq'` files: time-frequency or spectral decomposition results — intermediate
  products, or outputs of coherence/PAC computation stored in time-frequency format
- `'matrix'` files: connectivity matrices (e.g., PLV matrices, coherence matrices across
  channel pairs) — the primary output of most connectivity processes, and input to
  graph analysis steps

`bst_get('Study', iStudy)` retrieval followed by inspection of the study's DataList or
ResultList fields enables the script to select, for example, only the artifact-free epochs
tagged for connectivity analysis, not raw or unprocessed data files that may also exist in
the same study folder.

**Volume conduction / reference note:** If the database contains files processed with
different reference montages (e.g., average reference vs. linked mastoid vs. Laplacian),
`bst_get` queries must include logic to select only files with the correct reference applied.
Failure to enforce this programmatically in database queries can result in mixing files
preprocessed with different reference strategies in the same connectivity analysis, silently
inflating or deflating coherence estimates in ways that are difficult to detect post hoc.

**Epilepsy network application:** For epilepsy SEEG studies, the database structure
typically contains studies organized by condition (e.g., interictal, pre-ictal, ictal,
post-ictal). Database queries in the connectivity script must explicitly select the correct
condition folder to avoid mixing connectivity estimates across seizure states. The
`sStudy.Condition` field is the programmatic handle for this selection.

**Graph theory integration:** Graph-theoretic epilepsy network analysis requires consistent
node definitions across subjects. The database query step must verify that all subjects have
the same channel set (or a common subset) before connectivity matrices are aggregated for
group-level graph analysis. A mismatch in channel count between subjects produces
non-comparable adjacency matrices that cannot be meaningfully averaged or compared.

---

### Step 5: Understand File Structure Variables

**Connectivity perspective:** The FileType field is the primary filter for selecting
connectivity outputs from the database:

| FileType | Connectivity meaning |
|---|---|
| `'raw'` | Raw continuous recording — not yet suitable for connectivity analysis |
| `'data'` | Preprocessed epoch — input to connectivity computation |
| `'results'` | Source estimates — input to source-space connectivity analysis |
| `'timefreq'` | Spectral/TF output — coherence, PSD, PAC stored in time-frequency format |
| `'matrix'` | Connectivity matrix — PLV, wPLI, Granger, DTF, graph metrics |

For connectivity pipelines, the chaining logic is:

```
data (FileType='data')
  -> coherence (FileType='timefreq' or 'matrix')
    -> graph metrics (FileType='matrix')
      -> statistical comparison (FileType='matrix')
```

Failure to correctly filter by FileType at each chaining step is one of the most common
errors in scripted connectivity pipelines, leading to the wrong file type being passed to
a downstream process (e.g., passing a `'timefreq'` spectral map to a process expecting a
`'matrix'` connectivity file).

The `Comment` field is also practically important: Brainstorm labels connectivity output
files with descriptions like "Coherence 1xN, [4-8] Hz" or "PLV, 2022". Filtering on
the `Comment` field string allows the script to select outputs from a specific frequency
band or method without relying solely on file ordering.

**Volume conduction / reference note:** The `ChannelFile` field in sFiles records which
channel definition was applied to this file. In a script that processes data with different
channel configurations (e.g., different electrode layouts across patients), verifying that
`ChannelFile` points to the correct electrode configuration before computing connectivity
prevents silent node-index mismatches that would corrupt the connectivity matrix structure.

**Epilepsy network application:** In SEEG-based epilepsy connectivity studies, the
`SubjectName` field is the programmatic handle for patient identity. Any group-level
comparison of connectivity matrices (e.g., SOZ hemisphere vs. contralateral hemisphere,
or responders vs. non-responders to surgery [EXPERT NOTE: surgery outcome prediction from
connectivity is investigational research with variable replication]) must be organized by
`SubjectName` to ensure correct patient-level data segregation.

---

### Step 6: Follow Naming Conventions

**Connectivity perspective:** Naming conventions become especially important in connectivity
scripts because these pipelines produce many intermediate matrix files. Consistent naming
of output files — using the `Comment` field set by the connectivity process — enables
reliable downstream selection. The naming convention for connectivity-specific variables
should extend Brainstorm's standard:

- `sCohere` — coherence output file structures
- `sPLV` — phase-locking value output file structures
- `sPAC` — phase-amplitude coupling output file structures
- `sGraph` — graph metric output structures
- `nFreqBands` — count of frequency bands in a sweep
- `iFreq` — loop index over frequency bands
- `iSubj` — loop index over subjects

Frequency band parameters should be defined as named constants at the script header rather
than as literal numbers embedded in process option lists. This prevents the common error
of using a different band definition in one step of the pipeline than another:

```matlab
% Define frequency bands as constants in script header
FreqBands = {
    'theta',  [4,  8],  'mean';
    'alpha',  [8,  13], 'mean';
    'beta',   [13, 30], 'mean';
    'gamma',  [30, 80], 'mean'
};
nFreqBands = size(FreqBands, 1);
```

**Volume conduction / reference note:** The correction method should be encoded in variable
names and file comments. Using `sImagCohere` rather than `sCohere` as the variable name
for imaginary coherence outputs makes the volume conduction correction strategy explicit
throughout the script. Similarly, setting the `Comment` option in the process call to
include the method name (e.g., 'ImagCohere [4-8 Hz]') ensures that the database file
label distinguishes volume-conduction-corrected outputs from uncorrected ones.

---

### Step 7: Implement Advanced Script Features

**Connectivity perspective:** The advanced scripting features described in this step —
looping, parallel execution, cluster deployment, and QC — have direct implications for
the validity and efficiency of connectivity analyses at scale.

**Parameter sweeps for connectivity methods:** One of the most scientifically important
uses of Brainstorm scripting for connectivity research is systematic parameter sweeps.
Connectivity estimates are sensitive to:

- Window length for spectral estimation (Welch method): shorter windows give better time
  resolution but worse frequency resolution; the relationship is governed by the
  uncertainty principle. For connectivity studies, window lengths of 1-4 seconds are common
  for ictal analysis, while 10-30 seconds are used for interictal resting-state connectivity.
  [EXPERT NOTE: optimal window length is data and question dependent; there is no universal
  recommendation]
- Overlap percentage: 50% overlap is a common default but affects the effective number of
  independent spectral estimates and thus the statistical degrees of freedom.
- Frequency resolution: determined by 1/window_length; a 1-second window gives 1 Hz
  resolution, which may be too coarse to distinguish alpha (8-13 Hz) from low beta cleanly.
- Connectivity method: imaginary coherence vs. wPLI vs. AEC gives different answers for
  the same data because they measure different aspects of coupling and have different
  sensitivities to volume conduction.
- Graph threshold: binarizing a weighted connectivity matrix at different thresholds
  produces different graph structures with different hub assignments.

A parameter sweep script loops over these parameters systematically:

```matlab
WindowLengths = [1, 2, 4];   % seconds
Overlaps = [0, 50, 75];      % percent
nWL = length(WindowLengths);
nOvlp = length(Overlaps);

for iWL = 1:nWL
    for iOvlp = 1:nOvlp
        % Call connectivity process with current parameters
        % Store results tagged with parameter values
    end
end
```

This systematic approach enables assessment of how sensitive connectivity findings are to
analysis choices — a requirement for robust connectivity research.

**Automated batch connectivity analysis:** For cohort-scale connectivity studies, the outer
loop structure should be:

```
for each subject:
    for each session (interictal / pre-ictal / ictal):
        for each frequency band:
            compute connectivity matrix
            compute graph metrics
            store tagged output
```

Parallel execution (parfor in MATLAB, or distributing subjects across cluster nodes) can
reduce wall-clock time for large connectivity studies by an order of magnitude. However,
parallel connectivity computations must be carefully managed:

1. Database writes: Brainstorm's database may not be thread-safe for simultaneous writes.
   [UNCERTAIN: Brainstorm's handling of parallel database writes in concurrent execution
   not documented in source]. A safe pattern is to compute connectivity in parallel but
   write results to the database serially, or to use separate protocol instances per
   parallel worker.
2. Memory: each connectivity matrix (N x N x F for N channels and F frequency bins) must
   fit within the per-worker memory allocation. For 256-channel broadband EEG, this can
   exceed several gigabytes per worker.
3. Reproducibility: parallel execution order must not affect results. Connectivity
   computations for individual subjects are embarrassingly parallel (independent), so this
   constraint is satisfied as long as group-level aggregation is done serially after all
   subjects complete.

**Volume conduction / reference note:** In a parallel batch pipeline, the volume conduction
correction step (re-referencing, imaginary coherence selection) must be applied before
parallelization and must be verified in the QC report for each subject. A common error is
assuming that a reference montage applied in one processing step has propagated correctly
to all parallel branches. The script should explicitly verify the applied reference for
each subject's files before connectivity computation.

**Epilepsy network application:** Research suggests that epilepsy connectivity studies
require particular attention to seizure state tagging in batch pipelines. The script must
correctly segregate interictal from ictal files — using event markers and file condition
names — before computing connectivity, because mixing ictal and interictal epochs in the
same connectivity estimate produces a composite measure that reflects neither state cleanly.

For studies applying the epileptogenicity index (EI; Bartolomei et al.) [CITATION NEEDED:
Bartolomei et al. original EI paper], the batch script would compute the EI for each SEEG
channel across multiple seizures per patient and aggregate across seizures. This requires
careful seizure-by-seizure loop logic with explicit seizure onset and offset time markers.

Hub detection in epilepsy networks — testing whether putative SOZ channels have
disproportionately high betweenness centrality or out-degree in directed connectivity
graphs [EXPERT NOTE: the hub hypothesis for epilepsy networks is an active research area
with variable replication across centers and data modalities] — requires computing graph
metrics for each subject's connectivity matrix and then performing group-level comparisons.
The batch script is the only practical way to do this for a multi-patient cohort.

**QC for connectivity pipelines:** The QC checks embedded in a connectivity batch script
should include:

- Verify that the connectivity matrix is symmetric (for undirected measures: coherence,
  PLV, wPLI, AEC) or has the expected asymmetry structure (for directed measures: Granger,
  PDC, DTF)
- Verify that diagonal elements of the connectivity matrix are set appropriately (typically
  1.0 for coherence, 0 for graph adjacency matrices, or NaN to exclude self-connections)
- Flag subjects where mean connectivity is more than 3 standard deviations from the group
  mean — these may indicate artifact contamination that survived preprocessing
- Verify that the graph density (proportion of suprathreshold connections) is within a
  pre-specified range; graphs that are too dense or too sparse are uninformative for
  hub analysis

---

## Key Connectivity Concepts Introduced

| Concept | Formula / Definition | Assumptions | Limitations | Epilepsy Use |
|---|---|---|---|---|
| Scripted coherence pipeline | Cxy(f) = |Sxy(f)|^2 / (Sxx(f) * Syy(f)) computed across subjects via bst_process loop | Stationarity within windows; sufficient epochs for spectral averaging | Volume conduction inflates coherence for scalp EEG; common reference inflates estimates | Interictal network mapping; seizure propagation characterization |
| Scripted imaginary coherence | Im(Cxy(f)) — imaginary part of cross-spectrum normalized by auto-spectra | Same as coherence; additionally assumes true coupling has non-zero phase lag | Insensitive to zero-lag coupling (both true and artifactual); may miss truly synchronous distant coupling | Preferred over magnitude coherence for scalp EEG connectivity in epilepsy research |
| Scripted wPLI pipeline | wPLI = |E[Im(Cxy)]| / E[|Im(Cxy)|] — weighted by imaginary component magnitude | Stationarity; sufficient data for stable phase distribution estimates | Less biased than PLI for large N; still sensitive to broadband noise | Phase synchrony mapping in epilepsy networks; less affected by volume conduction than PLV |
| Scripted PAC analysis | Modulation Index (MI, Tort et al.) between low-frequency phase and high-frequency amplitude | Sufficient trial length; artifact-free signal; appropriate frequency band separation | Highly sensitive to artifact and SNR; spurious PAC from non-sinusoidal waveforms | Research suggests PAC between theta/alpha phase and gamma/HFO amplitude may mark epileptogenic tissue [CITATION NEEDED] |
| Parameter sweep | Systematic variation of window length, overlap, frequency bands, and thresholds across scripted batch runs | All other parameters held constant within each sweep dimension | Increases computational cost multiplicatively; requires careful result organization | Sensitivity analysis for connectivity-based SOZ localization |
| Graph metric batch computation | Degree, betweenness centrality, clustering coefficient, path length computed per subject across connectivity matrices | Graph defined consistently across subjects (same node set); threshold applied consistently | Results depend critically on threshold choice; graph density must be controlled | Hub detection for epilepsy network characterization; SOZ as hub hypothesis testing |
| Scripted EI computation | EI (Bartolomei et al.): time-frequency measure of how early a region shows ictal activity, aggregated across seizures | Multiple seizures per patient; consistent seizure onset marking | Requires careful seizure-by-seizure loop logic; EI is a research measure not validated for clinical SOZ localization | Putative SOZ ranking from SEEG recordings [CITATION NEEDED: Bartolomei original] |

---

## Multimodal Connectivity Integration Notes

Scripting is the essential mechanism for multimodal connectivity integration, which cannot
be done through GUI interaction alone. A multimodal connectivity script would:

1. **Structural connectivity extraction:** Load DTI-derived tractography streamlines (from
   MRI-DTI pipeline) and extract FA-weighted structural connectivity matrices between
   parcels — one structural adjacency matrix per subject.

2. **Functional connectivity computation:** Compute functional connectivity (coherence, PLV,
   or AEC) in source space (using source estimates from Tutorial 22) between the same
   parcels — one functional connectivity matrix per frequency band per subject.

3. **Structure-function coupling analysis:** Correlate structural and functional connectivity
   matrices across subjects or across parcel pairs (edge-level analysis). The Pearson
   correlation between structural FA values and functional coherence values across edges is
   a common structure-function coupling measure. Scripting enables this correlation to be
   computed across all frequency bands and all subjects systematically.

4. **Epilepsy-specific integration:** Research suggests that the epileptogenic zone may
   be characterized by a decoupling of structural and functional connectivity — high
   structural connectivity without corresponding functional synchrony, or anomalous functional
   synchrony in structurally disconnected regions [EXPERT NOTE: this is a research hypothesis
   with limited replication; interpret with caution]. Scripted multimodal analysis is the
   only tractable approach for testing this hypothesis at the cohort level.

The `FileType` field in sFiles structures enables the script to navigate between processing
stages: `'results'` files (source estimates) feed into source-space connectivity computation;
`'matrix'` files (functional connectivity matrices) are then compared against externally
loaded structural connectivity matrices. The script coordinates this file flow explicitly,
making the multimodal integration logic transparent and reproducible.

[CONTENT GAP: Brainstorm does not appear to natively load external tractography-derived
connectivity matrices via bst_process; integration with structural connectivity likely
requires custom MATLAB code to load .mat files and compute structure-function correlations
outside the bst_process framework before writing results back to the database.]

---

## Summary: Scripting as Connectivity Research Infrastructure

Tutorial 28 describes the computational infrastructure that enables every connectivity
analysis in this series to be applied rigorously at scale. The key contributions of
scripting to connectivity research are:

1. **Reproducibility:** Scripts are an exact record of every parameter choice. This is
   essential for connectivity research because small parameter changes (window length,
   frequency band boundaries, graph threshold) can substantially change results.

2. **Scale:** Cohort-level connectivity studies — the only studies with sufficient power
   to draw conclusions about epilepsy network structure — require batch processing of
   many subjects across multiple conditions and frequency bands. This is only possible
   through scripting.

3. **Parameter sensitivity assessment:** Systematic parameter sweeps, feasible only through
   scripting, quantify how robust connectivity findings are to analysis choices. Findings
   that replicate across parameter settings are more credible than those that emerge only
   for specific configurations.

4. **Multimodal integration:** Combining functional and structural connectivity requires
   coordinating multiple processing streams — source estimation, tractography, connectivity
   computation, graph analysis — that can only be orchestrated through scripting.

5. **Audit trail:** The `bst_report` HTML output provides a methodological record for each
   subject's analysis, supporting the quality standards required for connectivity research
   used to support clinical hypotheses.

[UNCERTAIN: The degree to which Brainstorm's parallel execution mode supports concurrent
connectivity matrix computation across subjects without database write conflicts is not
documented in the tutorial source and should be tested empirically before deploying large
parallel connectivity pipelines.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All claims about epilepsy network structure, seizure onset zone localization, and
surgery outcome prediction are investigational research findings requiring validation
by qualified clinical teams with full clinical evaluation.
