---
agent: connectivity-expert
source_tutorial: workflows
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 27 — Workflows

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments. All references to epilepsy
network characterization, seizure onset zone prediction, or surgery outcome research are
investigational and require integration with full clinical evaluation by qualified teams.

---

## Connectivity Analysis Context

Tutorial 27 is a workflow integration tutorial. It does not introduce new signal processing
operations but instead codifies correct sequencing of the analysis steps covered in Tutorials
1–26 into reproducible pipelines. From a connectivity standpoint, this tutorial is critically
important because every connectivity analysis rests on decisions made at each workflow stage:
preprocessing quality determines connectivity estimate validity; normalization choices determine
whether phase and amplitude metrics are comparable across subjects; statistical design determines
whether group-level connectivity differences are interpretable.

The tutorial explicitly covers event-related designs at sensor level, source level (constrained
and unconstrained), scout-level regions of interest, and time-frequency maps. Resting-state
pipelines — the dominant paradigm for functional connectivity analysis — are explicitly noted as
not yet covered. This is a meaningful gap for connectivity researchers, as most coherence, PLV,
and PAC analyses in epilepsy research are performed on either resting-state or ictal/interictal
continuous recordings rather than event-related epochs.

Key connectivity-relevant workflow decisions addressed in this tutorial:

- Statistical test selection (A=B vs. Power(A)=Power(B)) has direct implications for how
  coherence or synchrony differences between conditions should be assessed.
- Z-score normalization at the subject level is a prerequisite for valid group-level amplitude
  envelope correlation (AEC) and power-based connectivity comparisons.
- Sign ambiguity in cortical source maps is directly relevant to phase-based connectivity
  metrics: PLV and imaginary coherence computed on rectified or flattened source time series
  lose phase direction information.
- Scout-level region of interest extraction is the standard first step before computing
  source-space functional connectivity matrices (coherence, PDC, PAC) in epilepsy network studies.
- Time-frequency workflow (magnitude, ERD/ERS normalization) is the foundation for
  cross-frequency coupling (PAC) and event-related connectivity analysis.

---

## Step-by-Step Expert Notes

### Step 1: Define the Research Question

**Connectivity perspective:** The choice between the A=B test and the Power(A)=Power(B) test
maps directly onto two fundamentally different connectivity hypotheses. In connectivity analysis:

- A=B (signed difference): appropriate when testing whether phase-synchrony measures such as
  PLV or imaginary coherence differ between conditions in a direction-sensitive manner.
  Signed connectivity metrics (e.g., Granger causality values, imaginary part of cross-spectrum)
  benefit from this test because their sign carries directional information.

- Power(A)=Power(B): appropriate for non-negative connectivity metrics such as coherence
  magnitude, AEC, or PAC modulation index, where only the strength of coupling — not its
  direction — is being compared. Magnitude coherence Cxy(f) = |Sxy(f)|² / (Sxx(f)·Syy(f))
  is bounded to [0,1] and has no meaningful negative value; the Power test is correct for
  comparing such metrics between groups.

Incorrect test selection in connectivity studies: researchers comparing coherence magnitudes
between epilepsy patients and controls should use Power(A)=Power(B), not A=B, because
coherence has no physiologically meaningful sign after averaging across subjects.

**Volume conduction / reference note:** The research question stage must specify the reference
scheme and whether volume conduction correction will be applied. This decision must be made
before data acquisition, not post hoc. For scalp EEG connectivity, imaginary coherence
(Im(Cxy)) and wPLI are immune to spurious zero-lag coupling from volume conduction and
shared references; specifying their use in the research question stage is best practice.

**Epilepsy network application:** Group epilepsy connectivity studies must pre-specify whether
the comparison is within-subject (ictal vs. interictal synchrony within each patient) or
between-subject (patient vs. control connectivity). These map onto paired and independent
statistical tests respectively, exactly as described in the tutorial. Research suggests that
ictal networks show increased broadband coherence and gamma-band PLV in the seizure onset
zone relative to interictal periods [CITATION NEEDED: Varotto et al., or equivalent].

**Graph theory integration:** At the research question stage, investigators should specify
which graph-theoretic properties will be compared: node degree distribution, clustering
coefficient, betweenness centrality, or small-world index. Each requires a different
normalization strategy and a different null model (random graph matched for density). Failing
to specify this before analysis introduces researcher degrees of freedom that inflate
false-positive rates in graph metric comparisons.

---

### Step 2: Common Preprocessing Pipeline

**Connectivity perspective:** Every connectivity estimate is only as valid as the preprocessing
that precedes it. Specific preprocessing decisions with direct connectivity implications:

- **Filtering:** Bandpass filtering to a frequency band of interest before connectivity
  analysis is standard but introduces Gibbs artifacts and phase distortion at band edges.
  Zero-phase (bidirectional) filters are essential for phase-based metrics (PLV, PLI) because
  any causal filter introduces an artificial phase lag that contaminates phase synchrony
  estimates. In Brainstorm, the recommended notch and bandpass filters are zero-phase.

- **Artifact rejection:** Residual muscle artifact introduces high-frequency power that
  masquerades as genuine gamma connectivity or high-frequency oscillation (HFO) coupling.
  For PAC analysis in particular, the amplitude envelope of the high-frequency band is
  highly sensitive to muscle artifact; thorough artifact rejection is a prerequisite.

- **Epoching:** Epoch length determines frequency resolution achievable in connectivity
  estimates. Coherence estimation from short epochs (e.g., 1 s) has poor frequency
  resolution (1 Hz) and high variance. For resting-state connectivity, longer epochs
  (4–10 s) with overlap are preferred. [EXPERT NOTE: This tutorial covers only event-related
  epochs; resting-state connectivity epoching strategies are not addressed here.]

- **Trial count:** The tutorial recommends using a similar number of trials per subject for
  group analyses and rejecting outlier subjects. This is especially important for connectivity
  because coherence, PLV, and transfer entropy estimates are all biased by sample size;
  subjects with many more trials will have lower variance estimates, violating the
  assumptions of subsequent group-level tests.

**Volume conduction / reference note:** For EEG connectivity analysis, the choice of reference
electrode contaminates all pairwise connectivity estimates. Average reference reduces but does
not eliminate this problem. The correct solution for coherence is to use imaginary coherence;
for phase metrics, to use wPLI. These choices must be embedded in the preprocessing pipeline
definition, not added ad hoc.

**Epilepsy network application:** For SEEG (stereo-EEG) connectivity studies, preprocessing
differs importantly from scalp EEG: SEEG electrodes are implanted in brain tissue, so volume
conduction is negligible and zero-lag coherence is physiologically meaningful rather than
artifactual. The trial count recommendation applies with equal force: SEEG ictal epochs are
often limited in number, and the tutorial's guidance to reject subjects with very low trial
counts translates to excluding recordings with very few seizures.

---

### Step 3: EEG Recordings — Averaging and Statistics

**Connectivity perspective:** The tutorial's statement that EEG electrodes are in standard
positions and can be averaged across subjects is correct for evoked responses but requires
important qualification for connectivity analysis:

- Pairwise EEG connectivity matrices (e.g., coherence between all electrode pairs) can be
  compared across subjects using standard electrode montages, but the spatial specificity of
  scalp EEG connectivity is limited by volume conduction. Two electrodes with high coherence
  may be reflecting a common subcortical source rather than genuine cortico-cortical coupling.

- For group-level connectivity comparisons using EEG sensor pairs, the prohibition on absolute
  values (noted in the tutorial) applies to the real part of the cross-spectrum. However,
  imaginary coherence — which is already sign-meaningful and volume-conduction-immune — can be
  directly averaged across subjects without rectification.

- The recommendation to use paired t-test for within-subject group designs translates directly
  to connectivity: if each subject contributes one connectivity matrix per condition (e.g.,
  pre-ictal vs. interictal coherence), a paired t-test at each electrode pair is appropriate,
  with FDR correction across all pairs.

**Volume conduction / reference note:** EEG sensor-level connectivity analysis is most
susceptible to common-reference and volume-conduction confounds. For any EEG connectivity
study, imaginary coherence or wPLI should be the primary metric. Pearson correlation of raw
EEG signals as a connectivity measure is not recommended because it conflates volume
conduction with genuine coupling.

**Epilepsy network application:** Multicenter scalp EEG epilepsy connectivity studies rely on
standardized 10-20 or 10-10 montages to enable cross-site comparison of interictal discharge
propagation patterns. The tutorial's confirmation that sensor-level averaging is valid for EEG
provides the statistical foundation for such studies. However, studies comparing connectivity
in patients with different seizure types or drug-resistance categories must pre-specify whether
they are testing signed synchrony differences (A=B) or unsigned power differences (Power test),
as described in Step 1. [EXPERT NOTE: This distinction is often insufficiently reported in
published EEG connectivity papers, limiting reproducibility.]

---

### Step 4: MEG Recordings — Averaging and Statistics

**Connectivity perspective:** The tutorial's strong prohibition on cross-subject MEG sensor-
level averaging is even more critical for connectivity than for evoked responses. MEG sensor
geometry is device-fixed; different subjects have different head positions inside the helmet.
This means the same MEG sensor pair samples different cortical regions in different subjects.
Any pairwise connectivity matrix computed in MEG sensor space is therefore not interpretable
at the group level — the pair (sensor_i, sensor_j) does not correspond to the same cortical
pair across subjects.

MEG connectivity analysis for group studies must be performed in source space, where
connectivity nodes correspond to fixed anatomical locations. This is the principal motivation
for source-level connectivity analysis in MEG research.

**Volume conduction / reference note:** MEG has a significant advantage over EEG for connectivity
analysis: MEG signals are reference-free (no common reference electrode) and are less affected
by volume conduction in soft tissue because the skull is largely transparent to magnetic fields.
However, field spread (the MEG analogue of volume conduction) still produces spurious zero-lag
coupling between spatially adjacent source locations. Imaginary coherence and wPLI remain the
recommended metrics even for MEG connectivity.

**Epilepsy network application:** MEG source-space connectivity is increasingly used in pre-
surgical epilepsy evaluation research, particularly for identifying interictal ripple generators
and mapping the irritative zone. Research suggests that MEG beamformer source imaging followed
by scout-level coherence or PLV analysis can identify regions with elevated ictal-onset-related
connectivity [CITATION NEEDED: specific MEG epilepsy connectivity paper]. The tutorial's
routing of all MEG group analysis to source space is therefore the correct workflow for such
studies.

**Graph theory integration:** MEG source-space connectivity matrices can be converted into
adjacency graphs for network analysis. Nodes are source parcels (scouts); edges are connectivity
weights (e.g., imaginary coherence values). Graph must be defined with explicit thresholding
strategy (proportional density threshold vs. absolute value threshold) before computing
degree, clustering coefficient, or betweenness centrality.

---

### Step 5: Constrained Cortical Sources — Single Subject Average

**Connectivity perspective:** Z-score normalization of source maps is a prerequisite for
amplitude-based connectivity metrics across subjects. The formula Z(t) = (x(t) - mean_baseline)
/ std_baseline applied at the single-subject stage removes amplitude variability due to
individual differences in skull thickness, cortical folding depth, and signal-to-noise ratio.
This is directly analogous to what is required before computing group-level amplitude envelope
correlation (AEC): each subject's source amplitude envelope must be normalized before
correlation across subjects or conditions is meaningful.

The tutorial warns that filtering before normalization with a short baseline (< 200 timepoints)
biases Z-score estimation because filtering increases autocorrelation. This bias is particularly
severe for connectivity analysis: autocorrelated residuals in source time series inflate
coherence estimates. For connectivity analysis, filtering should always be applied to the raw
or minimally processed signal before epoching, not to the source average.

**Volume conduction / reference note:** Constrained source estimates orient dipoles perpendicular
to the cortical surface; this means adjacent cortical patches oriented toward each other will
have opposite-sign source time series even if they are genuinely coupled. This is a form of
orientation-induced sign ambiguity distinct from the inter-subject sign ambiguity discussed
in the tutorial. For connectivity between scouts, PCA-based scout extraction (Step 9) partially
addresses this by finding the dominant polarity within each scout.

**Epilepsy network application:** Single-subject Z-scored source maps are the starting point
for epileptogenicity index (EI) computation. EI (Bartolomei et al.) is a time-frequency measure
that quantifies how early and strongly a brain region engages in ictal activity. Regions with
the highest EI are putative seizure onset zone nodes. [CITATION NEEDED: Bartolomei F et al.,
Epilepsia 2008 or equivalent.] The Z-score normalization framework in this step provides the
statistical baseline comparison that EI methods rely on. [EXPERT NOTE: EI computation is a
specialized research tool; it is not a standard Brainstorm workflow step and requires custom
implementation or a dedicated Brainstorm plugin.]

---

### Step 6: Constrained Cortical Sources — Group Analysis

**Connectivity perspective:** Rectification (absolute value) before group averaging resolves
inter-subject sign ambiguity but introduces a critical constraint for connectivity analysis:
after rectification, the source time series no longer has a well-defined instantaneous phase.
This means:

- PLV and PLI cannot be computed on rectified source maps; these metrics require complex-
  valued analytic signals with meaningful phase.
- Coherence between two rectified source time series reflects amplitude co-variation, not
  phase synchrony. This is more analogous to AEC than to coherence in its traditional sense.
- The Granger causality and PDC/DTF frameworks also require signed source time series; they
  cannot be applied to rectified data.

The correct workflow for source-space connectivity analysis therefore diverges from the group
averaging workflow described here: connectivity metrics must be computed on signed single-trial
source time series (before rectification), and the resulting connectivity matrices then undergo
the averaging and group comparison steps.

The tutorial's equal-weight group average is the correct approach for connectivity matrix
comparison: each subject contributes one connectivity matrix per condition, and the group
average is the element-wise mean across subjects.

**Volume conduction / reference note:** Projection to template anatomy (noted in this step) is
required for group connectivity analysis because nodes of the connectivity graph must correspond
to the same anatomical locations across subjects. Without this projection, comparing the
connectivity matrix of subject A (individual anatomy) with that of subject B produces a node-
misalignment problem where edge (i,j) in subject A and edge (i,j) in subject B connect
anatomically different regions.

**Epilepsy network application:** Group cortical source maps of rectified power are used in
studies comparing ictal power distribution across patients with a common seizure type. Research
suggests that patients with temporal lobe epilepsy show elevated rectified source power in
mesial temporal structures relative to controls during interictal periods [CITATION NEEDED].
The equal-weight group average ensures that each patient contributes equally regardless of
the number of recorded seizures.

**Graph theory integration:** To define a group-level epilepsy connectivity graph:
1. Nodes: cortical parcels projected to common template anatomy (e.g., Desikan-Killiany atlas).
2. Edges: group-average connectivity weight (coherence, PLV, or AEC) between parcel pairs.
3. Threshold: specify density threshold to produce a sparse adjacency matrix before computing
   network metrics. Proportional thresholding (fixed density across subjects) is recommended
   to control for global connectivity differences that would otherwise confound degree
   distribution comparisons.

---

### Step 7: Constrained Cortical Sources — Statistics

**Connectivity perspective:** The statistical tests described here for comparing source power
between conditions translate directly to connectivity matrix comparison:

- **Within-subject paired test (Chi2 or paired t-test):** appropriate for comparing connectivity
  matrices between two conditions collected from the same subjects (e.g., pre-seizure vs.
  interictal coherence matrices). Each subject contributes a condition-A and condition-B
  connectivity value for each edge; a paired test compares these across subjects.

- **Between-subject F-test or independent t-test:** appropriate for comparing connectivity
  matrices between patient and control groups. Each subject contributes one connectivity
  value per edge; an independent test compares the two groups.

- **FDR correction for connectivity matrices:** a connectivity matrix between N nodes has
  N(N-1)/2 unique edges. Each edge is a separate statistical test. FDR correction is
  essential; Bonferroni correction is typically too conservative for large connectivity
  matrices (e.g., N=68 parcels gives 2278 edges). Network-based statistics (NBS, Zalesky
  et al.) are an alternative that controls for cluster-level false discovery in graph space.
  [EXPERT NOTE: NBS is not currently implemented in standard Brainstorm workflows.]

- **The Chi2 warning (high sensitivity, risk of false positives) applies with even greater
  force to connectivity matrices** because the number of tests is N(N-1)/2, much larger than
  the number of source grid points in a typical analysis.

**Volume conduction / reference note:** For EEG source-space connectivity statistics, zero-lag
coherence values may still be inflated by residual volume conduction even after source imaging.
Reporting imaginary coherence or wPLI alongside standard coherence is recommended to
demonstrate that results are not driven by volume conduction artifacts.

**Epilepsy network application:** The hub hypothesis of epilepsy (research context only) posits
that seizure onset zones function as network hubs with disproportionately high betweenness
centrality and outflow in directed connectivity measures. Statistical testing of hub status
requires comparing betweenness centrality values between candidate SOZ nodes and non-SOZ
nodes across patients — a node-level paired comparison that follows the same logic as the
within-subject source statistics described here. [EXPERT NOTE: Hub-based SOZ prediction
remains an active research hypothesis; replication across centers and seizure types is
incomplete as of the knowledge cutoff.]

---

### Step 8: Unconstrained Cortical Sources

**Connectivity perspective:** The vector norm operation |A| = sqrt(Ax^2 + Ay^2 + Az^2) that
replaces rectification for unconstrained sources produces a strictly positive, orientation-
invariant scalar time series. The connectivity implications are identical to those described
in Step 6: flattened source time series have no well-defined phase, and phase-based
connectivity metrics (PLV, imaginary coherence, Granger causality) cannot be computed on
flattened maps.

For connectivity analysis with unconstrained sources, the correct approach is to extract the
dominant orientation component (first PCA component across the three orientations) before
computing pairwise connectivity. This preserves the signed time series required for phase
metrics while capturing the dominant source orientation at each grid point.

The change in Chi2 degrees of freedom from Nsubj to 3*Nsubj for unconstrained sources
reflects the tripling of independent observations per grid point. For connectivity between
unconstrained source pairs, the degrees of freedom adjustment must propagate into the
connectivity statistic as well: the cross-spectral density matrix between two unconstrained
dipoles is a 3x3 complex matrix; computing a scalar coherence requires collapsing across
orientations (e.g., using the multivariate coherence or the trace of the cross-spectral matrix).

**Epilepsy network application:** Unconstrained sources are particularly valuable in epilepsy
studies where individual anatomy is unavailable (template-based source estimation). In these
cases, the lack of individual cortical surface normals makes constrained orientation
inappropriate. The flatten operation provides an orientation-invariant power map suitable for
group comparisons of ictal activity spread, though at the cost of phase information.

---

### Step 9: Regions of Interest (Scouts) — Statistics

**Connectivity perspective:** Scout-level region of interest extraction is the standard first
step before computing functional connectivity matrices in source space. This step is therefore
the most connectivity-critical step in the entire workflow. Key considerations:

**PCA vs. mean averaging for scout time series:**
- Mean averaging within a scout (even with polarity correction) attenuates signals from
  sources with opposing orientations within the region. For a scout covering a sulcal wall,
  neurons on opposing walls have opposite-sign source projections; their mean partially cancels.
- PCA extracts the dominant mode of variation across source locations within the scout. The
  first principal component captures the spatially coherent signal; this is the appropriate
  input for connectivity analysis because it represents the scout's dominant oscillatory mode.
- For PAC analysis, PCA-extracted scout time series provides a cleaner phase carrier (low-
  frequency component) and amplitude envelope (high-frequency component) than a mean, because
  the dominant mode is less contaminated by spatially incoherent noise.

**Sign consistency across conditions for connectivity:**
The tutorial recommends computing PCA across all epochs and conditions to ensure the same
component is selected everywhere. This is essential for connectivity analysis: if PCA is
computed separately for condition A and condition B, the extracted component may flip sign
between conditions, producing spurious condition differences in directed connectivity measures
(Granger causality, PDC) that reflect PCA sign flipping rather than genuine causal direction
changes.

**Connectivity matrix definition from scouts:**
- Nodes: scouts (cortical parcels from an atlas such as Desikan-Killiany, AAL, or custom
  epilepsy network regions).
- Edges: pairwise connectivity between scout PCA time series (coherence, imaginary coherence,
  PLV, wPLI, Granger causality, PDC, PAC, AEC).
- The resulting N x N connectivity matrix (where N = number of scouts) is the foundation for
  graph-theoretic network analysis.

**Volume conduction / reference note:** Scout-based connectivity in source space has lower
volume conduction contamination than sensor-space connectivity, because source imaging
partially disambiguates spatially overlapping signals. However, source leakage (spread of
estimated source activity beyond the true source location) is the source-space analogue of
volume conduction and still produces spurious zero-lag coupling between nearby scouts.
Imaginary coherence between scout time series remains the recommended first metric.

**Epilepsy network application:** Scout analysis of the epileptic network requires careful
atlas selection. Standard atlases (Desikan-Killiany, AAL) may not align with individual
epilepsy network anatomy. Research suggests that patient-specific scout definitions based on
SEEG electrode placement or ictal onset regions produce connectivity matrices with higher
clinical relevance than standard atlas parcellations. [EXPERT NOTE: Patient-specific scout
definition introduces circular reasoning if SOZ scouts are defined based on the same EEG
used for connectivity analysis — blinding procedures should be documented.]

---

### Step 10: Time-Frequency Maps — Averaging and Statistics

**Connectivity perspective:** The time-frequency workflow described here — magnitude (not power),
ERD/ERS or Z-score normalization, averaged across trials before statistics — is the foundation
for event-related connectivity analysis, and particularly for phase-amplitude coupling (PAC):

**PAC in the time-frequency workflow:**
PAC measures the coupling between the phase of a low-frequency oscillation and the amplitude
of a high-frequency oscillation. The modulation index (MI, Tort et al. method) requires:
1. A phase time series extracted from the low-frequency band (theta, alpha): instantaneous
   phase via Hilbert transform.
2. An amplitude envelope extracted from the high-frequency band (gamma, HFO): magnitude
   (= sqrt(power)) of the analytic signal, exactly as described in this tutorial step.

The tutorial's recommendation to use magnitude (not power) before t-tests maps onto the
standard practice of using the amplitude envelope (magnitude of the analytic signal) as the
input to PAC analysis. Using power (magnitude squared) before PAC would bias the MI estimate.

**ERD/ERS and connectivity:**
ERD (Event-Related Desynchronization) reflects a decrease in band power relative to baseline,
associated with cortical activation. ERS (Event-Related Synchronization) reflects an increase
in band power. Both are strictly positive normalized magnitude values — directly comparable
across subjects without rectification. For connectivity studies comparing ERD/ERS patterns
between patient groups, the between-subject F-test described in Step 7 is appropriate.

**Cross-frequency connectivity and the time-frequency workflow:**
The time-frequency approach extends beyond PAC to cross-frequency coherence (CFC): the
coherence between the phase time series at frequency f1 and the amplitude envelope at
frequency f2. This requires maintaining complex-valued time-frequency representations, not
just magnitude. Averaging complex TF maps across trials computes the inter-trial coherence
(ITC), which quantifies phase locking across trials at each time-frequency point — a measure
of event-related phase synchrony.

**Volume conduction / reference note:** Time-frequency PAC analysis on scalp EEG sensor signals
is highly susceptible to volume conduction: a single epileptogenic source showing PAC will
appear to show PAC at all nearby electrodes due to field spread. PAC analysis should
preferentially be performed on source-projected scout time series (after Step 9) rather than
on raw EEG sensors. [EXPERT NOTE: PAC analysis is highly sensitive to artifact and signal-to-
noise ratio; results from sensor-level EEG PAC should be interpreted with significant caution.]

**Epilepsy network application:** Research suggests that PAC between theta/alpha phase and
gamma or HFO amplitude marks epileptogenic tissue in both SEEG and MEG recordings [CITATION
NEEDED: Frauscher et al. or equivalent]. The time-frequency workflow in this step provides
the computational foundation for such analysis. ERD/ERS analysis of the beta band in temporal
and frontal regions is also used in research to characterize ictal spread dynamics. All such
findings are investigational and should not be used for clinical decision-making without
integration with full clinical evaluation.

---

## Key Connectivity Concepts Introduced or Implied

| Metric | Formula | Assumptions | Limitations | Epilepsy Research Use |
|---|---|---|---|---|
| Coherence | Cxy(f) = |Sxy(f)|² / (Sxx(f)·Syy(f)) | Stationarity; linearity; sufficient epochs for spectral estimation | Volume conduction inflates zero-lag coherence; common reference contaminates EEG | Inter-ictal and ictal network synchrony quantification |
| Imaginary coherence | Im(Cxy(f)) | Same as coherence | Insensitive to zero-lag coupling; may miss genuine zero-lag interactions | Volume-conduction-robust EEG network analysis |
| PLV | |⟨e^{i(φx-φy)}⟩_t| | Phase stationarity within epochs | Volume conduction; common reference inflate PLV | Seizure propagation phase synchrony |
| wPLI | |⟨|Im(Cxy)|·sign(Im(Cxy))⟩| / ⟨|Im(Cxy)|⟩ | Sufficient trials for stable Im estimate | Less biased than PLI; cannot detect zero-lag coupling | Large-group scalp EEG connectivity studies |
| AEC | Pearson(envelope_x, envelope_y) | Amplitude stationarity | Does not capture phase relationships | Resting-state source connectivity (not covered in this tutorial) |
| PAC (MI) | Kullback-Leibler divergence of phase-amplitude distribution from uniform | High SNR; artifact-free data | Highly sensitive to muscle artifact; volume conduction contaminates sensor-level PAC | Epileptogenic zone marking via theta-gamma or alpha-HFO coupling |
| Granger causality | F-test on VAR model prediction improvement | Linearity; stationarity; correct model order | Does not imply direct anatomical connection; bivariate GC confounded by common drivers | Directed connectivity for SOZ outflow hub identification |

---

## Reproducibility and Parameter Documentation for Connectivity Pipelines

The workflow tutorial's primary contribution is forcing explicit parameter documentation. For
connectivity analysis pipelines in epilepsy research, the following additional parameters must
be specified and documented for reproducibility:

**Connectivity metric parameters:**
- Frequency band(s) of interest (specify exact Hz boundaries, not just "theta" or "gamma")
- Connectivity metric (coherence, imaginary coherence, PLV, wPLI, Granger, PAC, AEC — specify)
- Epoch length and overlap for spectral estimation
- Number of tapers or wavelet cycles (for multitaper or Morlet coherence)
- Whether connectivity is computed on sensor-level or source-level time series

**Source-space connectivity additional parameters:**
- Source estimation method (MNE, LCMV beamformer, LORETA — specify)
- Orientation constraint (constrained / unconstrained)
- Scout atlas and parcel selection rationale
- Scout time series extraction method (mean, PCA, first PCA component)
- PCA computed across which files (all conditions combined — recommended per tutorial Step 9)

**Graph analysis parameters:**
- Adjacency matrix threshold type (absolute or proportional density)
- Threshold value(s) used
- Null model for normalization (matched random networks — specify generation algorithm)
- Graph metrics computed and their definitions

**Statistical parameters:**
- Test type (A=B or Power test — critical for connectivity, as discussed in Step 1)
- Multiple comparison correction (FDR threshold — 0.05 or other value)
- Whether NBS or cluster-based correction was applied to connectivity matrices

Incomplete specification of any of these parameters makes connectivity results from epilepsy
studies non-reproducible and prevents meta-analysis across centers.

---

## Workflow Design for Epilepsy Network Studies

The tutorial's workflow logic maps onto a connectivity-specific epilepsy network analysis
protocol as follows. This is a research framework — clinical validation is required before
any component is used to inform patient care.

**Recommended event-related connectivity workflow for epilepsy research:**

1. Define research question: which connectivity metric, which frequency bands, which contrast
   (ictal vs. interictal; patient vs. control; pre-surgical vs. post-surgical).
2. Preprocessing: zero-phase bandpass filter; thorough artifact rejection including muscle
   artifact (critical for gamma and HFO connectivity); epoch around event markers (seizure
   onset, interictal discharge, stimulus).
3. Source estimation: individual anatomy when available; constrained sources for better
   spatial specificity; unconstrained if individual MRI unavailable.
4. Z-score normalization relative to interictal baseline (per-subject, per-run, per-session).
5. Scout extraction: PCA across all epochs and conditions; project to common template if
   group analysis.
6. Connectivity matrix computation: imaginary coherence and/or wPLI as primary metrics
   (volume-conduction-robust); report standard coherence and PLV as supplementary.
7. Group statistics: paired test (within-subject ictal vs. interictal) or independent test
   (patient vs. control); FDR correction across all matrix edges.
8. Graph analysis: threshold connectivity matrix; compute degree, betweenness centrality,
   clustering coefficient; test hub hypothesis by comparing SOZ vs. non-SOZ node metrics.
9. Multimodal integration: compare functional connectivity hubs with structural connectivity
   (FA-weighted tractography) to identify convergent evidence for epileptogenic nodes.

**Note on resting-state connectivity:** The tutorial explicitly notes that resting-state
pipelines are not yet covered. For resting-state functional connectivity (the dominant paradigm
in epilepsy network research using scalp EEG and MEG), a different workflow applies: no event
markers, longer continuous epochs, sliding-window connectivity to capture non-stationarity,
and different normalization strategies. [CONTENT GAP: Resting-state connectivity workflow is
not addressed in this tutorial series as of the knowledge cutoff.]

---

## Multimodal Connectivity Integration Notes

The workflow framework in this tutorial provides the statistical scaffolding for integrating
functional and structural connectivity:

**Functional connectivity (from this tutorial's workflow):**
- Source-space coherence, PLV, or AEC matrices between scout parcels.
- Statistical comparison between conditions or groups at each edge.
- Graph metrics identifying functional hubs.

**Structural connectivity (from tractography-based analysis):**
- FA-weighted or streamline-count connectivity matrices between the same atlas parcels.
- Structural graph metrics (structural degree, structural betweenness centrality).

**Integration approaches (research context only):**
- Correlation between functional and structural connectivity matrices (structure-function
  coupling): higher structure-function coupling may indicate more intact network organization;
  reduced coupling in epilepsy may reflect disease-related network reorganization.
- Concordance of functional hubs (high betweenness centrality in connectivity graph) with
  structural hubs (high structural degree) as convergent evidence for epileptogenic zone nodes.
- Graph alignment: compare whether nodes identified as functional hubs by EEG connectivity
  are also structural hubs by diffusion MRI tractography — concordance strengthens the
  hub hypothesis as a marker of epileptogenic tissue.

All multimodal integration findings are investigational. The hub hypothesis of epilepsy and
the use of functional-structural concordance for SOZ identification have not been validated
to a level that supports clinical use. [EXPERT NOTE: These remain active research questions
with variable replication across epilepsy centers and seizure etiologies.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments. Epilepsy network findings
require integration with full clinical evaluation by qualified neurologists, neurophysiologists,
and neurosurgeons before informing any patient care decision.
