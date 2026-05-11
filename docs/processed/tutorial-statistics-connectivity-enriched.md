---
agent: connectivity-expert
source_tutorial: statistics
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 26 — Statistics

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments. All epilepsy network
claims below use hedged research language and require integration with full clinical evaluation
by qualified multidisciplinary teams.

---

## Connectivity Analysis Context

Tutorial 26 covers general statistical testing in Brainstorm — parametric t-tests, FDR
and Bonferroni correction, nonparametric permutation tests, cluster-based correction via
FieldTrip, and time-frequency statistics. Although the tutorial does not directly compute
any connectivity metric, its statistical machinery is the **indispensable inferential
backbone for every connectivity analysis** in the pipeline. Every coherence map, PLV matrix,
phase-lag index surface, or graph-theoretic hub score that a researcher computes must
ultimately be tested against a null hypothesis, and the methods described here (permutation
testing, FDR, cluster-based correction) are the current best-practice tools for doing so.

The enrichment below addresses:

1. Why connectivity metric distributions violate parametric assumptions.
2. How permutation testing is correctly applied to connectivity matrices.
3. Network-Based Statistics (NBS) as the graph-theory extension of cluster-based correction.
4. Specific considerations for each statistical step when the data under test is a
   connectivity measure rather than a raw EEG amplitude or source current density.

---

## Step-by-Step Expert Notes

### Step 1: Assess Data Distribution

**Connectivity perspective:**
Connectivity metrics almost universally violate the normality assumption of parametric tests.
The reasons are structural, not incidental:

- Coherence Cxy(f) = |Sxy(f)|^2 / (Sxx(f) * Syy(f)) is bounded [0, 1] and follows a
  beta distribution under the null hypothesis of no coupling. It is right-skewed for small
  coherence values and left-skewed near 1. Neither extreme is Gaussian.
- Phase-Locking Value (PLV) = |mean(e^{i*delta_phi})| is bounded [0, 1] and also
  non-Gaussian; its null distribution (for zero coupling) depends on the number of trials N
  and the number of time points used to estimate phase.
- Phase-Lag Index (PLI) = |mean(sign(Im(Cxy)))| is bounded [0, 1] with a distribution
  that concentrates around zero under the null, again non-Gaussian.
- Amplitude Envelope Correlation (AEC) uses Pearson r, bounded [-1, 1]; for connectivity
  research null distributions derived from r are often Fisher-z transformed (z = 0.5 *
  ln((1+r)/(1-r))), which is closer to normal but still not guaranteed normal for small N.
- Mutual Information (MI) and Transfer Entropy (TE) are non-negative, follow approximate
  chi-squared distributions for low coupling, and are heavily affected by finite-sample bias.
- Graph-theoretic metrics (degree, betweenness centrality, clustering coefficient) computed
  from connectivity matrices are derived quantities that combine multiple non-normal
  distributions; their sampling distributions are generally unknown analytically.

**Consequence:** The Shapiro-Wilk test and Q-Q plot inspection described in Step 1 of the
tutorial are mandatory before applying any parametric test to connectivity data. In practice,
experienced researchers assume non-normality for all connectivity metrics and default to
permutation-based inference, using parametric tests only after explicit normality verification
or transformation (e.g., Fisher-z for correlation coefficients).

**Volume conduction / reference note:**
Distributional non-normality is compounded by the volume-conduction inflation of coherence
and PLV in scalp EEG. Spurious high-coherence values near 1 from common-source contamination
pull the empirical distribution far from its theoretical null form. Imaginary coherence (ImCoh)
and wPLI, which discard zero-lag interactions, produce distributions that better conform to
theoretical expectations under the null.

**Epilepsy network application:**
In epilepsy connectivity research, interictal coherence between electrode pairs in the putative
seizure onset zone (SOZ) region is typically higher and more right-skewed than in controls.
Research suggests (with important caveats about replication) that this excess coherence is
partly genuine pathological coupling and partly volume-conduction artifact. Applying a
Shapiro-Wilk test to per-pair coherence values before group-level t-tests is therefore
essential. [EXPERT NOTE: Many published epilepsy connectivity papers have applied parametric
tests to coherence or PLV without normality verification; this is a known methodological
concern in the literature.]

---

### Step 2: Parametric t-test on Recordings

**Connectivity perspective:**
When a parametric t-test is used on connectivity data, the test statistic is applied to each
element (i, j) of the connectivity matrix independently — for example, testing whether
coherence at electrode pair (i, j) and frequency f differs between patients and controls. The
mathematical form is unchanged:

  t_{ij}(f) = (mean_A[C_{ij}(f)] - mean_B[C_{ij}(f)]) / sqrt(var_A/N_A + var_B/N_B)

Three conditions must be met:
1. The connectivity values across subjects/trials must be approximately normally distributed.
2. The variances across groups should be approximately homogeneous (or Welch correction
   applied, which Brainstorm uses by default).
3. The observations (subjects or trials) must be independent.

For AEC and Fisher-z-transformed coherence with large subject counts (N > 30), the Central
Limit Theorem provides some justification for parametric testing at the group level. For PLV,
PLI, and raw coherence with small N (common in epilepsy studies where surgical cohorts
often contain 10–30 subjects), the parametric t-test is inappropriate and permutation testing
is required.

**Epilepsy network application:**
In multi-subject epilepsy connectivity studies comparing drug-resistant to drug-responsive
patients, parametric t-tests on connectivity matrices (one t-statistic per electrode pair per
frequency) produce a mass-univariate testing problem of enormous scale. A 64-channel EEG
at 32 frequency bins produces 64*63/2 * 32 = 64,512 simultaneous tests. This is the
multiple-comparisons problem in its most severe form for connectivity analysis, addressed in
Step 3.

**Graph theory integration:**
Parametric t-tests can be applied to graph-theoretic metrics (e.g., nodal degree, clustering
coefficient, betweenness centrality) computed from connectivity matrices, comparing patient
groups. However, these derived metrics inherit non-normality from the underlying connectivity
values and from the graph construction threshold or proportional threshold used. Normality
must be assessed metric by metric.

---

### Step 3: Multiple Comparisons Correction

**Connectivity perspective:**
This is the most consequential statistical step for connectivity analysis. A full connectivity
matrix for M sensors tested across F frequency bands produces M*(M-1)/2 * F simultaneous
hypotheses. For a 128-channel SEEG array (a moderate intracranial recording) and 40 frequency
bins, this is 128*127/2 * 40 = 325,280 tests. Corrections available in Brainstorm:

**Bonferroni: alpha_corrected = alpha / N_tests**
For N_tests = 325,280, the required p-value per test is 0.05 / 325,280 = 1.5e-7. This is
extremely conservative and will suppress most genuine connectivity differences. Bonferroni
is appropriate only when tests are truly independent. Adjacent electrode pairs and adjacent
frequency bins in a connectivity matrix are strongly correlated — the independence assumption
is violated. Therefore Bonferroni overcorrects severely for connectivity matrices.

**FDR (Benjamini-Hochberg):**
Controls the expected proportion of false positives among rejected hypotheses rather than
the probability of any false positive. For connectivity data with strong spatial correlations
(neighboring electrodes, overlapping frequency bands), FDR is substantially more powerful
than Bonferroni while still controlling the false discovery rate. This is the recommended
default in Brainstorm and in most connectivity software. Formula:

  Reject H0(i) if p(i) <= (i/m) * alpha

where p(i) is the i-th ranked p-value (ascending), m is the total number of tests, and
alpha is the target FDR level (typically 0.05 or 0.10 for exploratory connectivity research).

**Limitation common to both Bonferroni and FDR:**
Both treat each electrode pair independently. They do not exploit the network structure of
connectivity data — the fact that if pair (A, B) shows significant change, nearby pairs
(A, C) and (B, C) are likely to as well due to genuine network topology. This is precisely
the limitation that Network-Based Statistics (NBS) addresses (see below).

**Volume conduction / reference note:**
Volume conduction creates artificial correlations between electrode pairs sharing a scalp
region, producing clusters of spuriously high coherence. These false clusters survive FDR
correction if not accounted for. Imaginary coherence (which is zero under pure volume
conduction) and wPLI should be used for scalp EEG before applying these corrections.

**Epilepsy network application:**
Research studies on epilepsy connectivity networks typically apply FDR correction
independently within each frequency band and then report surviving electrode pairs as the
"epileptic connectivity network." The threshold used (and whether it was corrected for the
number of frequency bands tested in addition to electrode pairs) should always be reported
explicitly. [EXPERT NOTE: Inconsistent reporting of correction methods is a significant
source of non-reproducibility in epilepsy connectivity literature.]

---

### Step 4: Nonparametric Permutation Test

**Connectivity perspective:**
Permutation testing is the gold standard for connectivity metric significance testing.
The procedure for connectivity matrices is conceptually identical to the sensor/source-level
procedure described in the tutorial, but the test statistic is a connectivity measure rather
than an EEG amplitude:

1. Compute the connectivity metric (e.g., PLV, coherence, wPLI) for all electrode pairs
   and all frequency bins in the observed data. Call this the observed connectivity matrix C_obs.
2. Randomly permute condition labels (e.g., which trials belong to condition A vs. B, or
   which subjects are patients vs. controls) and recompute connectivity. Call this C_perm.
3. Repeat step 2 many times (typically 1,000–10,000 permutations for stable p-values at
   alpha = 0.05; at least 500/alpha permutations are needed for reliable tail estimates).
4. For each element (i, j, f) of the matrix, the permutation p-value is the proportion of
   C_perm values exceeding C_obs at that position.

**Exchangeability assumption:**
Permutation testing requires that under the null hypothesis, condition labels are exchangeable
— that is, swapping them does not change the data distribution. This assumption is satisfied
for between-subjects comparisons (permuting subject labels) and for within-subject trial-level
comparisons (permuting trial labels within each subject). It is violated if subjects differ
systematically in any way that is not captured by the test (e.g., different recording lengths
or channel counts per subject), which is common in clinical epilepsy datasets.

**Connectivity-specific considerations:**
- Permutation tests applied to connectivity matrices are computationally expensive because
  the connectivity estimation itself must be recomputed from scratch for each permutation.
  For spectral measures requiring Fourier transforms or Hilbert transforms on long recordings,
  this can require hours of computation.
- A valid shortcut for linear connectivity measures: for coherence and cross-spectral
  measures, permuting time-shifted surrogates (circular shifts of one signal relative to
  another) generates a null distribution without recomputing the full pipeline. This is
  faster but makes different exchangeability assumptions.
- For directed connectivity measures (Granger causality, PDC, DTF), permutation testing is
  applied to the directionality difference (e.g., GC from X to Y minus GC from Y to X);
  permuting condition labels tests whether the directional asymmetry differs between
  conditions.

**Epilepsy network application:**
In seizure network analysis, permutation tests are used to determine which electrode pairs
show significantly higher ictal versus interictal connectivity. Research suggests that nodes
with significant outflow (measured by directed connectivity measures) during seizures are
candidate seizure onset zones. [CITATION NEEDED: Corresponding Granger-causality epilepsy
papers, e.g., Coito et al. or Wilke et al.] [EXPERT NOTE: The mapping from statistical
significance in connectivity differences to clinical SOZ identification is an active research
area with variable results across centers and patient cohorts; these findings must not be
used directly for surgical planning without integration with full clinical evaluation.]

**Graph theory integration:**
For graph-theoretic measures, permutation testing compares observed network properties
(e.g., hub degree distribution, small-world index) against a null distribution generated
either by permuting condition labels (patient/control) or by comparing against random graphs
matched for degree sequence (configuration model). These two null models test different
hypotheses: the former tests clinical group differences in network topology; the latter tests
whether the observed network departs from random structure.

---

### Step 5: Cluster-Based Correction (FieldTrip)

**Connectivity perspective:**
Cluster-based permutation testing (Maris and Oostenveld, 2007) is directly applicable to
connectivity matrices and is arguably better suited to connectivity data than to raw signal
data because connectivity matrices have natural neighborhood structure in both the frequency
dimension and the spatial (electrode-pair) dimension.

The algorithm as applied to connectivity matrices:

1. Compute a t-statistic (or other test statistic) for each element (i, j, f) of the
   connectivity matrix comparing two conditions.
2. Apply a first-level threshold (e.g., uncorrected p < 0.05) to create a binary mask of
   candidate significant elements.
3. Group connected elements (neighboring in frequency and/or in sensor space) into clusters.
   "Neighboring" in sensor space for connectivity matrices means pairs sharing one electrode
   (i.e., (A,B) and (A,C) are neighbors because they share electrode A).
4. Compute the cluster statistic as the sum of t-values within each cluster.
5. Generate the null distribution of maximum cluster statistics by permuting condition labels
   many times and repeating steps 1–4.
6. Reject clusters whose observed cluster statistic exceeds the 95th percentile of the null
   distribution (for alpha = 0.05).

**Limitation (directly from tutorial source, extended):**
Cluster-based correction "allows us to report that the two conditions are different, without
specifying where or when." For connectivity data, this becomes: we can report that the
connectivity networks differ between conditions, but we cannot specify which exact electrode
pair at which exact frequency drives the difference. This loss of spatial-frequency
specificity is the price paid for improved sensitivity. Many connectivity papers report results
as "significant clusters" without isolating individual edges, which is the correct reporting
practice for cluster-based correction.

**Network-Based Statistics (NBS) — the connectivity-specific extension:**
The Network-Based Statistic (Zalesky et al., 2010, NeuroImage) adapts the cluster-based
framework specifically to connectivity matrices by defining "clusters" as connected components
of the graph formed by suprathreshold connections, rather than spatiotemporally contiguous
signal points. The procedure is:

1. Compute a test statistic for each edge (i, j) of the connectivity matrix comparing two
   groups (e.g., patients vs. controls, or two conditions within subjects).
2. Apply a first-level threshold T to retain only edges with test statistic exceeding T.
   The choice of T is a free parameter that affects results; sensitivity analyses across
   multiple T values are recommended.
3. Identify connected components (subgraphs) of the thresholded graph. These are the
   "network-level clusters" — sets of nodes and edges that are mutually connected.
4. Compute the size of each component (typically the number of suprathreshold edges it
   contains, though the sum of test statistics can also be used).
5. Permute condition labels, repeat steps 1–4, and record the maximum component size in
   each permutation. This builds the null distribution of maximum component sizes under no
   group difference.
6. Assign a p-value to each observed component as the proportion of permutations in which
   the maximum component size exceeded the observed component size.

NBS formula for component size statistic:
  S_k = number of edges in connected component k (suprathreshold)
  p_k = proportion of permutations where max_k'(S_k') >= S_k

**Why NBS matters for epilepsy connectivity research:**
Epileptic networks are hypothesized to involve coordinated changes in multiple connected
brain regions simultaneously — not isolated changes in individual electrode pairs. NBS is
designed precisely to detect such network-level patterns while controlling for multiple
comparisons across all possible edges. Research studies applying NBS to intracranial EEG
connectivity in epilepsy patients have reported detecting distributed subnetworks that
differ between ictal and interictal states, with the NBS providing higher sensitivity than
FDR-corrected edge-wise testing. [CITATION NEEDED: Specific NBS-epilepsy application papers]

**Limitations of NBS:**
- The first-level threshold T is arbitrary and strongly influences results. Lower T produces
  larger, more diffuse components; higher T produces smaller, more specific components.
  There is no principled method for choosing T.
- NBS identifies the existence of a significant connected component but does not specify
  which individual edges within it are truly different (the same loss-of-specificity issue
  as cluster-based correction).
- NBS assumes that the null distribution is correctly modeled by label permutation, which
  requires exchangeability.
- NBS was originally developed for structural connectivity (white matter tractography) and
  functional connectivity from fMRI; its performance characteristics in the context of
  high-density intracranial EEG with complex spatial sampling patterns are less well
  characterized. [UNCERTAIN: Specific NBS performance studies in iEEG epilepsy contexts]

**Graph theory integration:**
NBS operates at the edge level of the graph, testing each connection independently before
identifying connected subgraphs. It does not test graph-theoretic derived metrics (degree,
betweenness centrality) directly — those require separate permutation tests as described in
Step 4. NBS and graph-metric permutation testing are complementary, not interchangeable.

---

### Step 6: Source-Level Statistics

**Connectivity perspective:**
Source-level statistics define the regions of interest (scouts, parcels) that serve as nodes
in the functional connectivity graph. The quality of source-level statistical localization
therefore directly determines the quality of subsequent connectivity analysis.

Two issues require emphasis:

First, the parametric vs. nonparametric choice at source level mirrors the connectivity level:
non-rectified source current density maps follow approximately normal distributions (parametric
t-test valid); rectified maps follow chi-squared distributions (nonparametric required). This
distinction also applies when computing connectivity from source time series: if source
activity is estimated as the absolute value of current density (rectified), the resulting
amplitude envelope is chi-squared distributed, and AEC computed from it requires permutation
testing.

Second, the "directionality problem" noted in the tutorial — that t-statistics at the source
level lack meaningful sign due to dipole orientation ambiguity — has a direct analogue in
directed connectivity. Granger causality and PDC computed from source time series may flip
directionality for sources with arbitrary orientation if signs of the source waveforms are
not fixed consistently. This is a known issue in source-space directed connectivity analysis
that requires sign-corrected or envelope-based measures.

**Epilepsy network application:**
Source-level statistical maps comparing ictal vs. interictal conditions are used to identify
candidate SOZ nodes. These nodes then become the entry points for connectivity analysis
(e.g., which source-space scouts show highest outflow during seizure onset). Research suggests
that nodes with statistically significant ictal source activation that also show high directed
connectivity outflow (measured by source-space Granger causality or PDC) are stronger
candidates for SOZ identification than activation alone. [EXPERT NOTE: This hypothesis has
variable support across published studies and is not validated for clinical use.]

---

### Step 7: Scout-Based Statistics

**Connectivity perspective:**
Scout-based statistics are directly and critically relevant to connectivity analysis: the
time series extracted from scouts (mean or first PCA component of source activity within a
cortical parcel) are the inputs to connectivity estimation between brain regions.

When scouts are defined a priori (e.g., anatomical parcellation from an atlas), the
statistical testing burden is reduced from the number of individual sources (~15,000 in a
typical cortical mesh) to the number of parcels (68–360 depending on atlas). This reduction
in multiple comparisons also applies to connectivity: connectivity between N_scouts scouts
produces N_scouts*(N_scouts-1)/2 edges to test, which is orders of magnitude fewer than
source-level connectivity.

The choice of scout summary method matters for connectivity:
- Mean of source time series within scout: appropriate when sources are spatially coherent.
  Connectivity between mean scout signals measures coherence between the dominant activity
  patterns of two regions.
- PCA first component: captures the dominant mode of variation within the scout, discarding
  intra-region heterogeneity. This may be more appropriate for regions with heterogeneous
  functional organization.
- Selecting a single representative source (e.g., peak activation): preserves sign
  information, which is important for directed connectivity measures and for correctly
  computing phase relationships.

**Volume conduction / reference note:**
Source reconstruction inherently reduces (but does not eliminate) volume conduction effects
because it separates activity into anatomically distinct sources. However, source leakage
(cross-talk between nearby sources due to limited spatial resolution of the inverse solution)
can still produce spurious coherence between neighboring scouts. Orthogonalization of
amplitude envelopes (removing the zero-lag component of AEC) is often applied after source
reconstruction to address leakage. [CITATION NEEDED: Hipp et al. 2012 on orthogonalized AEC]

**Epilepsy network application:**
Scout-based connectivity analysis between temporal, frontal, and parietal parcels is a common
approach in temporal lobe epilepsy research, where the hypothesis is that the epileptogenic
temporal lobe shows anomalous connectivity profiles with the rest of the brain. Statistical
testing of these scout-level connectivity matrices follows exactly the permutation and
FDR/cluster-based procedures described in this tutorial, applied to N_scouts*(N_scouts-1)/2
connectivity values.

---

### Step 8: Time-Frequency Statistics

**Connectivity perspective:**
Time-frequency statistics for connectivity analysis are required when the research question
is whether coupling at a specific frequency changes over time — for example, during ictal
onset, propagation, or the postictal period.

Time-resolved connectivity metrics include:
- Short-time coherence: computed in sliding time windows; produces a time-frequency
  connectivity spectrogram for each electrode pair. Non-normally distributed.
- Time-resolved PLV: PLV computed in short windows; similarly non-normal.
- Phase-Amplitude Coupling (PAC): the Modulation Index (MI, Tort et al.) produces a
  coupling value for each (phase frequency, amplitude frequency) pair at each time point.
  PAC values are non-normal and require permutation testing against a null distribution
  generated by shuffling time series.

For all of these time-resolved connectivity measures, the permutation testing framework
from Step 4 applies without modification. The null distribution is generated by permuting
condition or trial labels and recomputing the entire time-frequency connectivity estimate.

**PAC-specific note:**
PAC between the phase of low-frequency oscillations (theta: 4–8 Hz, alpha: 8–13 Hz) and
the amplitude of high-frequency oscillations (gamma: 30–80 Hz; high-frequency oscillations
(HFOs): 80–250 Hz) has been proposed as a marker of epileptogenic tissue. [CITATION NEEDED:
Tort et al. 2010 on MI; Jacobs et al. on HFO-PAC in epilepsy] Research suggests elevated
theta-HFO PAC in the SOZ compared to surrounding regions. Statistical testing of PAC requires
permutation against time-shifted surrogates (shuffling the phase time series relative to the
amplitude time series) rather than condition-label permutation.

[EXPERT NOTE: PAC analysis is highly sensitive to artifact. Muscle artifact, electrode
impedance changes, and HFO detection errors can all produce spurious PAC. Rigorous artifact
rejection and surrogate testing are mandatory before interpreting PAC results in epilepsy
data.]

The cluster-based correction for time-frequency statistics (Step 5 of the tutorial) can be
extended to time-resolved connectivity spectrograms: "clusters" in the time-frequency plane
of a connectivity matrix element (i, j) are contiguous regions of suprathreshold coupling.
This reduces the multiple comparisons burden across both time and frequency for each pair.

**Epilepsy network application:**
Time-frequency connectivity statistics are central to characterizing seizure dynamics:
- Ictal onset may be marked by a rapid increase in gamma-band coherence within the SOZ
  network, detectable by permutation testing of time-resolved coherence.
- Seizure propagation is associated with sequential recruitment of additional nodes, visible
  as traveling clusters of significant connectivity in the time-frequency plane.
- High-frequency oscillation (HFO) analysis uses permutation tests to determine whether
  HFO-band power (80–250 Hz) in specific source regions or channels is significantly elevated
  above a baseline distribution. [EXPERT NOTE: HFO analysis is an active research area with
  clinical translation potential, but detection algorithms and significance thresholds are not
  yet standardized.]

---

## Key Connectivity Concepts Introduced

The following table summarizes connectivity-relevant statistical concepts introduced or
required by Tutorial 26.

| Concept | Formula / Definition | Limitations | Epilepsy Network Use |
|---|---|---|---|
| Permutation test for connectivity | Null distribution from label/surrogate shuffling; p = proportion of permuted statistics exceeding observed | Computationally expensive; requires exchangeability; unstable with <1000 permutations | Gold standard for PLV, coherence, PAC, Granger significance testing |
| FDR correction for connectivity matrices | BH procedure: reject p(i) <= (i/m)*alpha | Does not exploit network structure of connectivity data | Recommended correction for edge-wise connectivity comparisons |
| Bonferroni correction | alpha_corrected = alpha / N_tests | Overcorrects severely for correlated connectivity pairs; very low power | Rarely appropriate for full connectivity matrices; use only for few targeted hypotheses |
| Cluster-based correction (FieldTrip) | Cluster statistic = sum of suprathreshold t-values; null from permutation of labels | Loses spatial-temporal specificity within cluster; requires neighborhood definition | Spatiotemporal connectivity network inference in sensor space |
| Network-Based Statistics (NBS) | Connected components of suprathreshold edge graph; component size vs. null from permutation | First-level threshold T is free parameter; no edge-level specificity within component | Group-level comparison of functional/structural connectivity networks |
| Time-surrogate permutation for PAC | Phase time series shifted randomly; MI computed on shuffled pairs as null | Requires stationarity; sensitive to artifact; does not test condition differences directly | Testing significance of theta-gamma or theta-HFO PAC as epilepsy biomarker |
| Fisher-z transform for AEC | z = 0.5 * ln((1+r)/(1-r)); approximately normal for large N | Still not exactly normal for small N; assumes no amplitude correlation bias | Enables parametric t-tests on amplitude envelope correlations in large cohorts |

---

## Multimodal Connectivity Integration Notes

The statistical framework in Tutorial 26 applies equally to functional and structural
connectivity, enabling multimodal integration:

**Functional connectivity (from Tutorial 24 time-frequency data):**
PLV, coherence, and PAC matrices computed from EEG or SEEG data are tested using permutation
tests and FDR correction exactly as described here. NBS can be applied to compare functional
connectivity networks between patient groups (e.g., drug-resistant vs. drug-responsive
epilepsy — research context only, investigational).

**Structural connectivity (from DTI tractography):**
Tract density or FA-weighted connectivity matrices between brain regions are non-normally
distributed (bounded below by zero, zero-inflated due to absent tracts). Permutation testing
and NBS are the appropriate statistical tools. NBS was in fact originally developed for
structural connectivity analysis (Zalesky et al., 2010).

**Structure-function correspondence:**
Testing whether functional connectivity strength is significantly correlated with structural
connectivity weight (e.g., FA between two regions predicts coherence between their source
time series) requires permutation tests that simultaneously preserve the spatial structure
of both matrices. Mantel tests (permutation tests for matrix-matrix correlation) are the
standard approach: the null distribution is generated by randomly permuting the rows and
columns of one matrix (preserving its internal structure) and recomputing the Pearson or
Spearman correlation with the other matrix. [CITATION NEEDED: Mantel test application to
structure-function connectivity]

**Epileptogenicity Index statistical testing:**
The Epileptogenicity Index (EI, Bartolomei et al.) combines time-frequency source power with
timing of ictal onset to produce a per-electrode score. Statistical thresholding of EI (which
electrode scores are significantly above baseline) requires the same nonparametric permutation
framework described here, because EI values are non-normally distributed. [CITATION NEEDED:
Bartolomei et al. original EI paper]

**Graph-theory metrics — statistical testing summary:**
Define the graph: nodes = brain regions (scouts or electrodes); edges = connectivity metric
values; weights = continuous connectivity values or thresholded binary edges.
- Nodal metrics (degree, clustering, betweenness centrality): test group differences using
  permutation tests on the derived scalar metric per node. FDR correction across nodes.
- Network-level metrics (characteristic path length, small-world index, global efficiency):
  compare observed value against null distribution from random graphs matched for degree
  sequence (configuration model) OR against permuted-label distribution from the other group.
- Hub identification: nodes with high degree AND high betweenness centrality across
  permutation-derived null distributions; no standard threshold exists — [UNCERTAIN: field
  consensus on hub identification threshold for epilepsy networks].

---

## Summary of Statistical Best Practices for Connectivity Analysis

1. Always assess the distribution of connectivity values before choosing parametric vs.
   nonparametric tests. Assume non-normality for PLV, PLI, wPLI, coherence, PAC, and
   graph-theoretic metrics unless normality is verified.
2. Use permutation testing (with at least 1,000 permutations for alpha = 0.05) as the
   default inference method for all connectivity metrics.
3. Apply FDR correction (Benjamini-Hochberg) as the minimum correction for edge-wise
   connectivity testing. Do not use uncorrected thresholds on full connectivity matrices.
4. For network-level inferences (are two groups' connectivity networks structurally different
   as networks?), apply NBS rather than edge-wise correction alone.
5. For scalp EEG, use volume-conduction-robust metrics (imaginary coherence, wPLI) before
   applying any statistical test. Do not test raw coherence or PLV on scalp EEG without
   this precaution.
6. For PAC and other time-frequency coupling measures, use time-surrogate permutation
   (phase-shuffled null) rather than condition-label permutation.
7. Report all correction methods, number of permutations, and first-level thresholds
   explicitly. These choices materially affect results and reproducibility.
8. Interpret statistically significant connectivity differences as research findings, not
   clinical indicators. Connectivity metrics do not by themselves diagnose epilepsy,
   localize SOZ, or predict surgery outcomes.

---

**Sources:**
- Tutorial 26: https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
- Maris and Oostenveld (2007): nonparametric cluster-based permutation testing for EEG/MEG.
  Journal of Neuroscience Methods 164(1):177–190.
- Zalesky, Fornito, Bullmore (2010): Network-based statistic — identifying differences in
  brain networks. NeuroImage 53(4):1197–1207.
- [CITATION NEEDED: Bartolomei et al. — Epileptogenicity Index]
- [CITATION NEEDED: Tort et al. 2010 — Modulation Index for PAC]
- [CITATION NEEDED: Coito et al. or Wilke et al. — directed connectivity in seizure onset]
- [CITATION NEEDED: Hipp et al. 2012 — orthogonalized AEC for leakage correction]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments. All epilepsy network
applications described above are investigational research findings that require integration
with full clinical evaluation by qualified multidisciplinary epilepsy teams before any
clinical interpretation.
