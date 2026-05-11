---
agent: connectivity-expert
source_tutorial: scouts
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 23 — Scouts

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments. Scout-based network
characterizations described here are investigational research methods. They do not diagnose
epilepsy, localize seizure onset zones, or guide surgical decisions without integration with
full clinical evaluation by qualified multidisciplinary teams.

---

## Connectivity Analysis Context

Tutorial 23 introduces scouts — Brainstorm's mechanism for defining regions of interest (ROIs)
on the cortical surface and extracting aggregate time series from distributed source models.
From a connectivity perspective, scouts are the foundational step that converts a high-dimensional
source space (~15,000 vertices per hemisphere) into a tractable set of network nodes. Every
downstream connectivity measure — coherence, PLV, Granger causality, PDC, AEC, PAC — operates
on the time series that scouts produce.

This tutorial directly engages with the following connectivity concepts:
- Network node definition (scouts as graph nodes)
- ROI-to-ROI connectivity matrix construction
- Dimensionality reduction strategies (Mean vs. PCA scout functions) and their impact on connectivity estimation
- Atlas-based parcellation as a prerequisite for group-level connectivity studies
- Sign flip and its effect on phase-sensitive connectivity measures
- Scout selection strategies for epileptic network characterization

---

## Step-by-Step Expert Notes

### Step 1: Create a Scout on the Cortical Surface

**Connectivity perspective:**
A scout is, in graph-theoretic terms, the definition of a node. Before any connectivity measure
can be computed between brain regions, those regions must be operationally defined. Scout creation
is node definition. The choice of where to place a node — and how large to make it — has direct
consequences for every connectivity metric computed downstream.

Graph G = (V, E, W) where V is the set of scouts (nodes), E is the set of pairwise connections,
and W is the matrix of connectivity weights. The quality of V determines the interpretability
of all subsequent E and W estimates.

The geodesic growth algorithm adds vertices with minimum geodesic surface distance to existing
members. This is topologically appropriate for cortical ROIs because geodesic distance on the
folded cortical surface respects the actual folding geometry, unlike Euclidean distance which
would conflate spatially close but functionally distant sulcal walls.

**Volume conduction / reference note:**
Scout-based source-space connectivity substantially mitigates, but does not eliminate, volume
conduction artifacts. Because source localization projects sensor-space signals through the
lead-field inverse, spatially separated scouts receive attenuated contributions from the same
underlying sources. Residual spatial leakage from the inverse solution (not from volume
conduction in the physical sense) can still artificially inflate connectivity estimates between
neighboring scouts. Studies report [CITATION NEEDED: Hauk et al. leakage in source-space
connectivity] that source-space connectivity leakage is most severe for scouts closer than
~2 cm. Scout pairs below this distance should be interpreted with additional caution.

**Epilepsy network application:**
In epilepsy research, scouts serve as candidate nodes in the seizure propagation network. The
Epileptogenicity Index (EI; Bartolomei et al.) [CITATION NEEDED: Bartolomei 2008 Brain] is
computed per-region, requiring a time series representative of that region's ictal engagement.
Scout placement at putative seizure onset zones, early propagation zones, and reference
regions (assumed non-epileptogenic) defines the network whose connectivity is then examined.

Research suggests [UNCERTAIN: specific seizure network topology papers vary widely by patient]
that SOZ-adjacent scouts tend to show higher outflow in directed connectivity measures (PDC,
Granger causality) during seizures, making precise SOZ scout placement critical for
connectivity-based SOZ identification research.

**Graph theory integration:**
Node definition directly controls graph density. A scout that is too large may span
functionally heterogeneous subregions, conflating distinct network roles into a single node
and artificially suppressing within-region variance. A scout that is too small may yield
noisy time series with poor signal-to-noise ratio, inflating apparent connectivity through
noise correlations. The recommended size of 20 vertices (~1–2 cm² surface area) represents a
practical compromise, but group studies should justify this choice explicitly.

---

### Step 2: Select and Apply Scout Function

**Connectivity perspective:**
The scout aggregation function is not merely a display choice — it directly determines the
time series fed into connectivity estimators. This is among the most consequential methodological
decisions in scout-based connectivity analysis.

**Mean function:**
x_scout(t) = (1/N) * sum_{i=1}^{N} x_i(t)

Mean is appropriate when all vertices within the scout have consistent sign and similar
amplitude. When sign is consistent (after sign flip; see Step 5), Mean preserves the true
mean amplitude and is the most computationally transparent. For coherence and PLV (which
operate on filtered signals), Mean is widely used. However, if any vertices have opposing
sign (signal cancellation), Mean systematically underestimates amplitude and biases
phase estimates toward zero — which can artifactually suppress connectivity.

**PCA function:**
x_scout(t) = u_1^T · X(t)

where u_1 is the first left singular vector of the vertex-by-time data matrix X (i.e., the
first principal component of the spatial covariance). PCA extracts the dominant mode of
spatiotemporal activity in the scout, maximizing explained variance. This is preferable when:
(a) vertices have heterogeneous amplitudes, (b) the dominant component is well-separated from
noise components (high first-to-second eigenvalue ratio), and (c) connectivity is to be
computed via measures sensitive to amplitude (AEC, Pearson correlation, PAC).

Limitation of PCA: PCA assumes the dominant mode explains most of the relevant variance.
In epileptogenic scouts where multiple pathological processes co-occur (e.g., fast ripples
superimposed on slow waves during ictal onset), the first PC may not capture HFO activity
because slow-wave amplitude dominates. For high-frequency connectivity, bandpass filtering
before PCA — or separate extraction at the frequency band of interest — is more appropriate.

**RMS and Power functions:**
RMS(t) = sqrt((1/N) * sum x_i(t)^2)
Power(t) = (1/N) * sum x_i(t)^2

These are amplitude-only measures (always positive). They are appropriate for amplitude
envelope correlation (AEC), where the signed signal envelope is not needed. However, they
discard phase information entirely, making them incompatible with phase-based connectivity
measures (PLV, PLI, wPLI, coherence). Using RMS as input to coherence analysis would
yield meaningless results.

**All function:**
Returns all N vertex time series individually. This is incompatible with scalar pairwise
connectivity measures (which require one time series per node) but is used for:
- Multivariate connectivity methods (MVAR-based PDC/DTF applied to all vertices jointly)
- Spatial pattern visualization of connectivity within a region

**Connectivity estimator compatibility matrix:**

| Scout Function | Coherence | PLV/PLI | Granger/PDC | AEC | PAC |
|---|---|---|---|---|---|
| Mean | Yes (after sign flip) | Yes | Yes | Suboptimal | Yes |
| PCA | Recommended | Recommended | Recommended | Yes | Yes |
| RMS | No (phase lost) | No | No | Yes | No |
| Power | No | No | No | Yes | No |
| All | Multivariate only | No | Multivariate | No | No |

**Volume conduction / reference note:**
PCA does not eliminate source leakage between neighboring scouts. If two scouts share
overlapping source leakage from the same neural generator, their PCA time series will be
correlated regardless of true functional connectivity. This is a fundamental limitation of
source-space connectivity that cannot be resolved by scout function choice alone; it requires
orthogonalization techniques (e.g., symmetric orthogonalization as in Colclough et al. 2015
[CITATION NEEDED]) applied after scout extraction.

**Epilepsy network application:**
Research suggests that PCA-based scout extraction is preferable for epilepsy network analysis
because ictal and interictal discharges have spatially coherent structure within a region,
and the first PC typically captures this epileptiform activity with higher SNR than vertex-wise
Mean. Studies report [UNCERTAIN: specific citation needed] that PCA scouts show higher
inter-ictal spike detectability than Mean scouts in SEEG-informed source models.

---

### Step 3: Display Scout Time Series and Compare Conditions

**Connectivity perspective:**
Visual overlay of scout time series across conditions is a qualitative precursor to formal
connectivity analysis. When multiple scouts are displayed simultaneously, the observer can
assess:
- Temporal lead-lag relationships between scouts (prerequisite for Granger causality
  interpretation)
- Coherent vs. independent amplitude fluctuations (prerequisite for AEC analysis)
- Phase alignment between oscillatory bursts across scouts (prerequisite for PLV/PLI)

The "Overlay: Scouts" mode is particularly informative for connectivity because it reveals
whether putative network nodes activate in sequence (consistent with directed propagation)
or simultaneously (consistent with common-driver or volume-conduction artifact).

**Volume conduction / reference note:**
Source-space scout time series have reduced but non-zero susceptibility to common-source
contamination. If A1L and A1R scouts show highly correlated responses with near-zero lag,
this could reflect either true bilateral auditory co-activation or residual leakage from a
midline source. Visual inspection alone cannot distinguish these; lagged connectivity measures
(imaginary coherence, wPLI) would be needed to test for true interaction vs. zero-lag
contamination.

**Epilepsy network application:**
The analogous clinical research application — comparing ictal vs. interictal scout time
series — requires that the same scouts are tracked across both states. Research on seizure
network dynamics suggests [UNCERTAIN: broad claim across many studies] that inter-ictal
connectivity patterns partially predict ictal propagation pathways, making the temporal
comparison of scout activity across states a key analysis in epileptogenic network
characterization.

**Graph theory integration:**
Visual time series comparison does not produce graph metrics. However, it provides a sanity
check before constructing the connectivity matrix W: if two scouts clearly show no relationship
in the time domain, a high connectivity weight between them in W likely reflects a methodological
artifact rather than true functional coupling.

---

### Step 4: Define Multiple Anatomical Scouts

**Connectivity perspective:**
Defining multiple scouts (A1L, A1R, IFGL, M1L in this tutorial) instantiates the node set V
of the connectivity graph. This is the critical network design step. The four scouts in this
tutorial represent a bilateral auditory-frontal-motor network with well-established functional
connectivity in the ERP literature (auditory-frontal P50 suppression, N100 mismatch, motor
response to deviant stimuli).

**ROI-to-ROI connectivity matrix:**
With N scouts, the connectivity matrix C is N × N (for undirected measures) or N × N
directed (for Granger, PDC). For 4 scouts:

C = [ C(A1L,A1L)  C(A1L,A1R)  C(A1L,IFGL)  C(A1L,M1L) ]
    [ C(A1R,A1L)  C(A1R,A1R)  C(A1R,IFGL)  C(A1R,M1L) ]
    [ C(IFGL,A1L) C(IFGL,A1R) C(IFGL,IFGL) C(IFGL,M1L)]
    [ C(M1L,A1L)  C(M1L,A1R)  C(M1L,IFGL)  C(M1L,M1L) ]

The diagonal (self-connectivity) is typically set to 0 or 1 by convention and excluded from
analysis. For undirected measures (coherence, PLV, AEC), C is symmetric and only the upper
or lower triangle is informative. For directed measures (Granger, PDC), asymmetry in C
reveals the direction of information flow.

**Consistent scout sizing:**
The tutorial recommends 20 vertices for all scouts. From a connectivity standpoint, this is
important because scout size affects the SNR of the extracted time series, which in turn
affects connectivity estimate variance. If different scouts have different sizes, connectivity
estimates between large and small scouts will have asymmetric variance, complicating
statistical inference. Consistent sizing is a methodological quality requirement for
connectivity matrix analysis.

**Volume conduction / reference note:**
A1L and A1R are bilateral homologs. Interhemispheric coherence between bilateral homologs is
often inflated by volume conduction in scalp EEG. In source space, bilateral homolog
connectivity may still be inflated by the spatial spread of the inverse solution. Research
suggests using imaginary coherence or wPLI between bilateral homologs to assess true
interhemispheric coupling free from zero-lag contamination.

**Epilepsy network application:**
In temporal lobe epilepsy (TLE) research, auditory cortex scouts (analogous to A1L/A1R here)
have been used to examine pathological interictal connectivity with mesial temporal structures.
Studies report [CITATION NEEDED: TLE auditory connectivity literature] altered auditory-frontal
connectivity in TLE patients relative to controls, consistent with network-level disruption
beyond the SOZ. IFGL scouts are relevant to presurgical language lateralization: connectivity
patterns between IFGL and bilateral temporal cortex scouts may reflect language network
organization. [EXPERT NOTE: Language lateralization from connectivity requires task-based
paradigms with statistical group comparisons; single-patient connectivity maps are
investigational only.]

**Graph theory integration:**
With 4 nodes, a fully connected undirected graph has 4*(4-1)/2 = 6 edges. Graph metrics
(degree, clustering coefficient) are interpretable but trivially constrained by the small
network size. For meaningful graph analysis, atlases with 68–300+ parcels (Desikan-Killiany,
Destrieux, Schaefer) are required to produce networks where small-world statistics, hub
detection, and betweenness centrality have statistical power.

---

### Step 5: Handle Sign Flip for Scouts Spanning Sulci

**Connectivity perspective:**
Sign flip is not merely a visualization correction — it is a prerequisite for valid
phase-sensitive connectivity analysis. If vertices within a scout have opposing signs due to
antiparallel normals, averaging without flip produces partial cancellation:

x_mean(t) = (1/N)[sum_{i: no flip} x_i(t) - sum_{j: flip} x_j(t)]

This cancellation reduces the amplitude of x_mean(t) and, critically, introduces a phase
ambiguity: the "phase" of the mean time series reflects not the neural signal's phase but
the accidental imbalance between flipped and non-flipped vertices at each time point.

**Formula for sign flip criterion:**
d_i = dominant_orientation (mean of unit normals across all scout vertices)
flip vertex i if: dot(n_i, d_i) < 0
corrected signal: x_i_corrected(t) = -x_i(t) if flip, else x_i(t)

After sign flip, all corrected vertex signals are in consistent phase alignment, and Mean
aggregation produces a time series whose phase correctly reflects the dominant neural source
orientation.

**Impact on specific connectivity measures:**

- Coherence: unaffected by sign (coherence is magnitude-squared, sign-invariant)
- Imaginary coherence: CRITICAL — sign flip mandatory; imaginary part of cross-spectrum
  is sign-sensitive; a sign error inverts the imaginary coherence, incorrectly reversing
  the apparent phase relationship
- PLV: sign flip mandatory; phase of a sign-flipped signal is shifted by pi radians,
  yielding completely erroneous PLV values
- Granger / PDC: sign flip mandatory for Mean aggregation; regression coefficients capture
  directional influence, which is inverted by sign errors
- AEC / Power correlation: sign flip not strictly needed (power is sign-invariant) but
  recommended for consistency

**Volume conduction / reference note:**
Sulcal scouts are geometrically prone to spanning opposing cortical faces (gyral crown vs.
sulcal wall). Such scouts in source space may aggregate signals from different functional
areas with distinct connectivity profiles. This is an ROI definition problem that sign flip
does not resolve — it corrects the signal aggregation within the defined scout, but if the
scout itself is poorly delineated (spanning functionally distinct tissue), connectivity
estimates will be a mixture of potentially unrelated functional signals.

**Epilepsy network application:**
Cortical dysplasia, a common substrate of drug-resistant focal epilepsy, frequently occurs
in sulcal depths. Scouts targeting dysplastic cortex will almost invariably span sulcal walls.
Sign flip is therefore not optional in epilepsy network analysis — it is mandatory for any
phase-sensitive connectivity measure applied to scouts covering suspected epileptogenic regions
in sulcal cortex. Research suggests [UNCERTAIN: not widely cited explicitly in this context]
that failure to apply sign flip in sulcal scouts can lead to spurious near-zero PLV values
between an epileptogenic sulcal scout and surrounding cortex, falsely suggesting network
isolation rather than true pathological coupling.

---

### Step 6: Manage Atlases and Scout Collections

**Connectivity perspective:**
Atlas management is the infrastructure layer for systematic, reproducible connectivity analysis.
A connectivity matrix C computed from a consistently defined atlas is comparable across
subjects, sessions, and studies. Ad hoc user-defined scouts are appropriate for pilot analyses
and case studies; standardized atlases are required for group-level connectivity studies.

**Standard atlases and their connectivity properties:**

Desikan-Killiany (DK40, 68 regions): 68-node connectivity matrices.
- Widely used in structural connectomics (DTI tractography)
- Enables direct functional-structural connectivity comparison: functional C_DK vs.
  structural SC_DK from tractography
- Node size varies substantially across parcels (range ~100–2000 mm²), creating unequal
  SNR across nodes; this must be accounted for in statistical analysis

Destrieux (aparc.a2009s, ~150 regions): finer parcellation, better sulcal/gyral resolution.
- Preferred when sulcal regions (dysplasia) must be individually resolved
- Higher dimensionality increases statistical comparison burden (multiple comparison
  correction across ~150*149/2 = 11,175 edges)

Schaefer/Yeo atlases (100–1000 parcels, functional parcellations based on resting-state fMRI):
- Align with established functional networks (default mode, salience, etc.)
- [CONTENT GAP: Not mentioned in Brainstorm tutorial; may require external import workflow]

**ROI-to-ROI connectivity matrix construction pipeline:**
1. Define atlas (V scouts, consistent size or atlas-defined)
2. Extract scout time series for each scout using chosen aggregation function
3. Compute pairwise connectivity: C[i,j] = connectivity_measure(x_i(t), x_j(t)) for all i,j
4. Threshold C at statistical significance level (with correction for N*(N-1)/2 comparisons)
5. Construct adjacency matrix A = binarize(C) or use weighted A = C directly
6. Compute graph metrics from A or C

**Scout projection across subjects:**
The "Project to: Contralateral hemisphere" function and cross-subject atlas projection
assume cortical surface alignment via spherical registration (typically FreeSurfer's fsaverage
space). Projection accuracy depends on sulcal alignment quality, which varies across subjects.
For connectivity group studies, atlas-based parcellations in fsaverage space provide better
cross-subject correspondence than manually placed scouts projected from one subject's anatomy.

**Graph theory integration — defining the graph from scouts:**

Nodes V: scouts (one per atlas parcel)
Edges E: pairs (i,j) where connectivity measure C[i,j] exceeds threshold theta
Weights W[i,j]: connectivity value C[i,j]

Graph metrics applicable to scout-based connectivity networks:

Degree: k_i = sum_{j != i} A[i,j] — number of connected scouts for node i
- High degree scouts are candidate hubs in the functional network
- In epilepsy research, studies report [CITATION NEEDED: hub hypothesis papers] that SOZ
  nodes sometimes show elevated degree in ictal networks

Clustering coefficient: C_i = (triangles through i) / (possible triangles through i)
- Measures local network density
- Research suggests altered clustering in epileptic networks [UNCERTAIN: mixed findings]

Betweenness centrality: BC_i = sum_{s != i != t} [sigma(s,t|i) / sigma(s,t)]
where sigma(s,t) = total shortest paths from s to t; sigma(s,t|i) = those passing through i
- High BC nodes are network bottlenecks and critical for information flow
- Hub hypothesis in epilepsy: epileptogenic nodes may have elevated BC in the ictal network,
  making them candidates for network-based SOZ identification
- [EXPERT NOTE: Hub hypothesis has variable replication; it is an active research hypothesis,
  not an established clinical finding]

Characteristic path length: L = (1/N(N-1)) * sum_{i!=j} d(i,j)
- Average geodesic distance in the network graph (not anatomical geodesic)
- Small-world networks have high C relative to random graphs and low L relative to lattices

Small-world index: sigma = (C/C_rand) / (L/L_rand)
- sigma >> 1: small-world organization
- Normal brain networks show sigma typically 1.5–3 [UNCERTAIN: varies by methodology]
- Research suggests altered small-world properties in epilepsy [CITATION NEEDED]

**Epilepsy network application:**
The FreeSurfer Desikan-Killiany atlas imported as a Brainstorm atlas provides the node
definition for multi-patient epilepsy network studies. Research protocols for SOZ
characterization using functional connectivity from SEEG source estimates typically:
(a) define nodes from cortical parcellations aligned to patient anatomy
(b) extract PCA scout time series in multiple frequency bands
(c) compute directed connectivity (PDC or Granger) between all node pairs
(d) identify outflow hubs with high BC as candidate SOZ nodes
(e) validate against clinical SOZ designation

[EXPERT NOTE: Steps (d) and (e) represent an active research paradigm, not a validated
clinical tool. Sensitivity and specificity vary across patient populations and centers.
Results must be integrated with EEG, MRI, and clinical findings by experienced epileptologists.]

---

## Key Connectivity Concepts Introduced

| Metric / Concept | Formula | Limitations | Epilepsy Use |
|---|---|---|---|
| Scout as graph node | V = {scout_1, ..., scout_N} | Node definition is operator-dependent without atlas standardization | Defines candidate SOZ and propagation nodes |
| ROI-to-ROI connectivity matrix | C[i,j] = f(x_i(t), x_j(t)) | Leakage between neighboring nodes; multiple comparison burden scales as N^2 | Maps seizure propagation network |
| PCA scout aggregation | x = u_1^T X | First PC may not capture HFO if dominated by slow waves | Extracts dominant ictal/interictal mode per ROI |
| Sign flip | flip if dot(n_i, d_dom) < 0 | Assumes unimodal orientation distribution; fails for large heterogeneous scouts | Mandatory for phase-based connectivity of sulcal epileptic scouts |
| Betweenness centrality | BC_i = sum sigma(s,t|i)/sigma(s,t) | Sensitive to network thresholding choice; requires connected graph | Hub hypothesis for SOZ identification (investigational) |
| Small-world index | sigma = (C/C_rand)/(L/L_rand) | Requires matched random network ensemble; sensitive to network density | Network topology characterization in epilepsy (mixed findings) |
| Atlas parcellation | Standard parcels (DK, Destrieux) | Inter-subject sulcal variability limits projection accuracy | Group-level SOZ network comparisons |

---

## Multimodal Connectivity Integration Notes

Scouts defined from cortical source models provide the bridge between functional and structural
connectivity analysis:

**Functional-structural connectivity coupling:**
For scouts defined on the same atlas as tractography endpoints (e.g., Desikan-Killiany),
functional connectivity C_func[i,j] (from scout time series coherence, AEC, or Granger
causality) can be directly compared with structural connectivity SC[i,j] (from FA-weighted
tractography streamline count between atlas parcels i and j).

The functional-structural correlation rho(C_func, SC) quantifies how well white matter
architecture predicts functional coupling patterns. Research suggests [CITATION NEEDED]
that this correlation is typically 0.3–0.6 in healthy adults, and is altered in epilepsy
patients with white matter disruption from long-standing seizures.

**Scout-based SEEG-informed connectivity:**
In SEEG patients, source models constrained to the SEEG electrode-sampled cortex can be
combined with cortical atlas scouts to produce hybrid functional connectivity maps:
- SEEG electrodes define high-SNR nodes near contacts
- Source model scouts fill in sampled cortex between contacts
- DTI tractography provides structural priors for connectivity plausibility

**Integration workflow:**
1. Import FreeSurfer parcellation as atlas (Tutorial 23, Step 6)
2. Extract scout time series (Tutorial 23, Steps 1-5)
3. Compute frequency-band-specific connectivity matrices (Tutorial 24: Time-frequency analysis)
4. Apply graph theory analysis to connectivity matrices
5. Overlay graph metrics on cortical atlas surface for spatial interpretation
6. Cross-reference with DTI tractography for structural-functional comparison

[EXPERT NOTE: Steps 4–6 exceed the scope of Tutorial 23 and require additional Brainstorm
tools not covered in the introductory series. See Brainstorm connectivity tutorials for
specific implementation paths. [CONTENT GAP: Dedicated Brainstorm connectivity tutorial
URLs not extracted in current knowledge base.]]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments. All clinical
interpretations require integration with full clinical evaluation by qualified teams.
