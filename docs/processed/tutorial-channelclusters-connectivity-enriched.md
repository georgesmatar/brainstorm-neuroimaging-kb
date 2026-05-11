---
agent: connectivity-expert
source_tutorial: channelclusters
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 19 — Clusters of Sensors

## Connectivity Analysis Context

Tutorial 19 covers the creation, management, display, and extraction of channel clusters in
Brainstorm. From a connectivity standpoint, this tutorial introduces a foundational
dimensionality-reduction step: the aggregation of multiple electrodes into a single representative
signal. This operation directly underpins seed-based connectivity analysis, region-of-interest
(ROI) connectivity, and network node definition at the sensor level.

Although the tutorial itself does not perform connectivity computation, the cluster extraction
workflow it describes is the immediate precursor to any sensor-level connectivity analysis.
Every pairwise connectivity measure (coherence, PLV, Granger causality, PAC, AEC) requires
that signals be associated with meaningful "nodes" in the network. Channel clusters are one
principled way to define those nodes before the channel file reaches a connectivity pipeline.

---

## Step-by-Step Expert Notes

### Step 1: Open the Cluster Tab

**Connectivity perspective:** The Cluster tab is the sensor-level analogue of the Scout tab
used in source-space analysis. In network analysis terminology, the act of opening this tab
initiates the node-definition phase of a connectivity workflow. Before any pairwise connectivity
metric can be computed, the investigator must decide what constitutes a "node" in the network.
At the sensor level, a node can be a single electrode, a spatial average of a group of
electrodes, or a weighted linear combination. The Cluster tab formalizes this decision.

**Volume conduction / reference note:** The distinction between Cluster tab (sensor space) and
Scout tab (source space) is connectivity-critical. Sensor-level clusters group electrodes that
are spatially close on the scalp. Because of volume conduction, electrodes within a few
centimetres of each other may share a substantial fraction of their signal variance from a
common neural generator, even before any averaging is applied. If such co-located electrodes
are then used as two separate "nodes" in a connectivity analysis, spurious connectivity will
result. Averaging them into one cluster is therefore a principled strategy for reducing this
artefact, provided the cluster is anatomically coherent. However, averaging also discards
spatial specificity within the cluster.

**Epilepsy network application:** In epilepsy EEG research, investigators often define clusters
aligned with clinical electrode groupings (e.g., temporal chain, frontal chain). These
sensor-level cluster definitions serve as the starting nodes for inter-regional coherence
analysis, and research suggests that coherence between such pre-defined clusters can help
characterise ictal propagation patterns [CITATION NEEDED: sensor-level coherence in epilepsy].

**Graph theory integration:** In graph-theoretic terms, this step defines the vertex set V of
the connectivity graph G = (V, E). The number of clusters determines the size of the
adjacency matrix that will eventually be computed. Smaller V (fewer, larger clusters) reduces
computational burden but sacrifices spatial resolution; larger V (many small or single-channel
clusters) preserves spatial detail but increases multiple-comparisons burden and sensitivity to
volume conduction.

---

### Step 2: Create Clusters

**Connectivity perspective:** Cluster creation defines the spatial pooling kernel applied to
the sensor array before any connectivity computation. The default aggregation function is the
arithmetic mean:

C(t) = (1/N) * sum_{i=1}^{N} x_i(t)

where N is the number of channels in the cluster and x_i(t) is the time series of channel i.
This operation is mathematically equivalent to applying a spatial filter with equal weights
across the N channels. The resulting single time series C(t) then becomes the input signal for
a connectivity measure.

**Assumptions of the mean aggregation:**
- Channels within the cluster are assumed to measure activity from the same underlying source
  or region of interest.
- Contributions from each channel are treated as equally informative (uniform weighting).
- The spatial average suppresses independent noise across channels (noise averages toward
  zero if uncorrelated), improving signal-to-noise ratio for connectivity estimation.

**Limitations:**
- If channels within the cluster have heterogeneous orientations relative to the neural source
  (common in MEG, less so in EEG), the mean may partially cancel true signal.
- Averaging a large cluster spanning multiple anatomically distinct areas destroys the spatial
  specificity that connectivity analysis requires. A large occipital cluster, for example, would
  conflate activity from V1, V2, and surrounding association cortex.
- The mean aggregation is not robust to bad channels within the cluster; a single artefactual
  electrode will contaminate the cluster signal. Bad channels must be identified and excluded
  before cluster definition (see Tutorial 11: BadChannels).
- Alternative aggregation functions (e.g., PCA first component, median) may be more
  appropriate for connectivity analysis but are not the default [UNCERTAIN: full list of
  available cluster functions not specified in source].

**Seed-based connectivity analysis:** When one cluster is designated as a "seed" region, the
cluster mean signal C_seed(t) is correlated or phase-compared with the mean signal of every
other cluster C_j(t). This yields the seed-based connectivity profile: a vector of connectivity
values from the seed to all other nodes. This approach is conceptually identical to the
seed-based functional connectivity analysis widely used in resting-state fMRI, but applied to
EEG at millisecond resolution. Research has applied seed-based coherence from clinically
identified epileptogenic clusters to quantify propagation to distal sites [CITATION NEEDED].

**Volume conduction / reference note:** Clusters defined from spatially adjacent channels
amplify zero-lag coherence artefacts due to volume conduction. For EEG, imaginary coherence
(Im(C_xy)) or PLI/wPLI between clusters is preferable to standard coherence or PLV, because
these measures are insensitive to zero-lag (instantaneous) interactions, which are the
hallmark signature of volume conduction. Averaging channels that share a common reference
also inflates PLV between clusters, because the reference signal contributes identically to
all channels. A reference-free approach (e.g., average reference, bipolar montage, or
Laplacian derivation) should be applied before cluster extraction when the analysis will
compute phase-based connectivity.

**Epilepsy network application:** In epilepsy research, clusters are often defined to match
clinical electrode groupings (temporal, frontal, occipital) or are positioned to bracket a
suspected seizure onset zone (SOZ). Research suggests that pre-ictal changes in inter-cluster
coherence may precede electrographic seizure onset, though reproducibility across patients
and centres is variable [EXPERT NOTE: inter-cluster coherence changes are an active research
topic; findings should be considered hypothesis-generating, not diagnostic].

---

### Step 3: Display Clusters

**Connectivity perspective:** The two overlay modes (Overlay: Cluster, Overlay: Files) provide
complementary windows into the data that are directly relevant to connectivity interpretation.

- **Overlay: Cluster** mode shows multiple cluster time series simultaneously. This enables
  visual inspection of temporal synchrony between clusters: if two cluster signals rise and fall
  together, they are likely functionally coupled. This is the visual precursor to computing a
  formal coherence or correlation measure between them.

- **Overlay: Files** mode shows the same cluster signal across conditions. In an event-related
  connectivity paradigm, this reveals whether the cluster's mean response differs between
  conditions, which is a prerequisite check before computing event-related coherence or PLV.

**Limitations:**
- Visual inspection of time series synchrony is not equivalent to, and should not replace,
  formal statistical connectivity analysis. Phase alignment that appears consistent to the eye
  may not survive statistical testing, and genuine high-frequency coupling (gamma, HFOs) is
  invisible in broadband time series plots.
- Overlay plots do not reveal frequency-band-specific connectivity. A flat-looking overlay
  may still show strong band-limited coherence in the theta or beta band.

**Volume conduction / reference note:** If two cluster signals appear near-identical in
Overlay: Cluster mode, this is a warning sign of volume conduction or reference contamination
rather than genuine functional connectivity. The investigator should inspect the spatial
separation of the clusters and the reference scheme before proceeding to formal connectivity
computation.

---

### Step 4: Apply Clusters from Database Explorer

**Connectivity perspective:** Applying pre-defined cluster definitions uniformly across multiple
files is essential for multi-run and multi-subject connectivity analyses. In network analysis,
consistent node definitions across recordings are necessary for the adjacency matrices to be
comparable. If cluster definitions differ between runs (e.g., slightly different channel
selections), the resulting connectivity matrices represent different graphs and cannot be
directly averaged or compared.

**Epilepsy network application:** In multi-run epilepsy EEG studies (interictal, pre-ictal,
ictal, post-ictal), the same cluster definitions must be used across all recording segments to
obtain a consistent network representation at each epoch. Research on seizure network dynamics
requires tracking how connectivity between the same pairs of regions changes as a function of
seizure phase [EXPERT NOTE: this is an active research area; see ictal network papers for
methodological guidance].

---

### Step 5: Extract Cluster Time Series (Process)

**Connectivity perspective:** This step is the critical bridge between cluster definition and
connectivity computation. The output matrix file (shape: [N_clusters x N_timepoints]) is the
direct input to Brainstorm's connectivity analysis processes (coherence, PLV, Granger, etc.).
Reducing the full sensor array to N_clusters time series before connectivity computation
provides several advantages:

1. **Dimensionality reduction:** Computing pairwise connectivity on a full 64-channel EEG
   array requires estimating 64 x 63 / 2 = 2016 pairs. Reducing to 10 clusters yields 45
   pairs, dramatically reducing multiple-comparisons burden and improving statistical power.

2. **ROI connectivity framework:** The extracted cluster matrix implements a region-of-interest
   (ROI) connectivity approach, where each ROI is a spatial average of neighbouring channels.
   This is analogous to parcellating the brain into anatomical regions before computing
   structural or functional connectivity in source space.

3. **Improved SNR for connectivity estimation:** Because the cluster mean suppresses
   channel-independent noise, connectivity estimates derived from cluster signals generally
   have lower variance than single-channel estimates, especially for short recordings.

**Mathematical note on connectivity from cluster signals:**
For two clusters A and B with mean signals C_A(t) and C_B(t), the cross-spectral density is:

S_AB(f) = C_A*(f) * C_B(f)

where C_A(f) and C_B(f) are the Fourier transforms and * denotes complex conjugate. Coherence
is then:

Coh_AB(f) = |S_AB(f)|^2 / (S_AA(f) * S_BB(f))

The within-cluster spatial averaging affects S_AA and S_BB (auto-spectra) but preserves the
phase relationship between clusters in S_AB, provided both clusters are computed from
recordings with the same reference.

**Limitations:**
- The Concatenate option, when enabled, merges time series from multiple files into a single
  long recording. This assumes stationarity of connectivity across the concatenated segments.
  For non-stationary processes such as seizure recordings, concatenation is inappropriate
  for connectivity estimation; epoch-by-epoch connectivity should be used instead.
- Matrix files are not formatted as EEG/MEG recordings and cannot be directly epoched or
  filtered in Brainstorm's recording-level tools. All preprocessing must be complete before
  cluster extraction.
- Cluster extraction discards the spatial detail within each cluster permanently. If a later
  analysis requires single-channel resolution within a region, the process must be re-run
  from raw recordings.

**Epilepsy network application:** Extracted cluster time series from interictal recordings are
used as inputs to directed connectivity measures (PDC, DTF, Granger causality) to identify
putative "driver" clusters — those whose past activity predicts the future activity of other
clusters. Research suggests that outflow hubs identified by directed connectivity may overlap
with the SOZ, though this relationship is imperfect and should be considered investigational
[EXPERT NOTE: directed connectivity as a SOZ localisation tool is a research hypothesis;
it should not be used clinically without validation in individual patients].

---

### Step 6: Import Clusters via Process

**Connectivity perspective:** Standardising cluster definitions across subjects is the
sensor-level equivalent of using a common brain parcellation (e.g., Desikan-Killiany atlas)
in source-space connectivity analyses. Without consistent node definitions, group-level
connectivity matrices cannot be meaningfully averaged, and between-subject variability in
connectivity cannot be distinguished from between-subject variability in node placement.

**Epilepsy network application:** In multi-subject epilepsy cohort studies, identical
inter-electrode cluster definitions ensure that group-averaged connectivity matrices reflect
genuine differences in inter-regional coupling rather than differences in which channels
happened to be included in each subject's cluster definitions. This is a prerequisite for
any statistical comparison of connectivity networks between patient groups (e.g.,
drug-resistant vs. drug-responsive epilepsy — [EXPERT NOTE: research context only; such
comparisons are investigational]).

---

### Step 7: Scripting with db_set_clusters

**Connectivity perspective:** Programmatic cluster management via db_set_clusters enables fully
automated, reproducible network analysis pipelines. In large-scale connectivity studies, the
full workflow from raw EEG to connectivity matrices must be scripted to ensure reproducibility.
The ability to define cluster structures programmatically means that node definitions can be
derived algorithmically (e.g., from ICA component topographies, from cortical parcellation
projected to sensors, or from a data-driven clustering of channels) and then injected directly
into the Brainstorm database without any GUI interaction.

**Epilepsy network application:** Automated pipelines using db_set_clusters are used in
research settings where cluster definitions are updated iteratively (e.g., as new subjects are
added to a longitudinal dataset, or as cluster boundaries are refined based on source
localisation results). This supports reproducible epilepsy network analysis across large
cohorts.

**Limitations:**
- Programmatic cluster definitions bypass the visual verification that GUI-based cluster
  creation provides. When clusters are defined algorithmically, the investigator should
  separately verify cluster topographies to ensure anatomical plausibility.
- Errors in iStudy indices can silently overwrite cluster definitions in unintended channel
  files. Connectivity analyses run on incorrectly defined clusters may appear numerically
  valid but be scientifically meaningless.

---

## Key Connectivity Concepts Introduced

| Concept | Formula / Definition | Limitations | Epilepsy Use |
|---|---|---|---|
| Cluster mean signal | C(t) = (1/N) * sum x_i(t) | Uniform weighting; sensitive to bad channels; destroys within-cluster spatial detail | Reduces sensor array to ROI signals for pairwise connectivity computation |
| Sensor-level ROI connectivity | Pairwise connectivity between cluster mean signals | Inherits volume conduction artefacts of sensor space; requires reference-aware measures | Pre-ictal and ictal inter-regional coherence; seizure network mapping |
| Seed-based connectivity | Connectivity of one designated cluster to all others | Seed choice biases results; not data-driven | Quantifying propagation from clinically identified SOZ cluster |
| Node definition in graph | Each cluster = one vertex in G = (V, E) | Cluster granularity determines graph resolution; inconsistent clusters make graphs incomparable | Network hub analysis at sensor level |
| Imaginary coherence (for cluster pairs) | Im(C_xy(f)) = Im(S_xy(f)) / sqrt(S_xx(f) * S_yy(f)) | Insensitive to true zero-lag interactions; misses genuine instantaneous coupling | Volume-conduction-robust inter-cluster coupling measure |
| wPLI (between clusters) | wPLI = |E[|Im(C_xy)| * sign(Im(C_xy))]| / E[|Im(C_xy)|] | Less biased than PLI for large N; still discards zero-lag interactions | Phase-based inter-cluster connectivity robust to reference artefact |

---

## Multimodal Connectivity Integration Notes

**Sensor clusters as functional network nodes complementing structural connectivity:**
Sensor-level cluster connectivity can be compared with structural connectivity derived from
diffusion tractography (see mri-dti-expert enrichment). A principled multimodal approach
defines clusters that spatially correspond to cortical parcels with known structural connections,
then tests whether functional cluster connectivity is predicted by white matter tract strength.
Research in healthy controls suggests that structural and functional connectivity are
correlated, particularly in the theta and alpha bands [CITATION NEEDED: structure-function
coupling in EEG].

**Sensor clusters as spatial projections of source-space scouts:**
The closest source-space analogue of a sensor cluster is a Scout defined in the Scout tab
(Tutorial 23). When source estimation is available, the preferred workflow for connectivity
analysis is to extract scout time series (source space) rather than cluster time series (sensor
space), because source-space signals are partially corrected for volume conduction. However,
when source estimation is not performed (e.g., in clinical SEEG with limited coverage, or in
situations where the head model is unavailable), sensor-level clusters remain a valid
dimensionality-reduction strategy.

**Integration with time-frequency analysis (Tutorial 24):**
Extracted cluster time series are direct inputs to time-frequency decomposition (Morlet
wavelets, Hilbert transform) used in PAC and PLV analyses. The [N_clusters x N_timepoints]
matrix output of Step 5 maps directly onto the input requirements of Brainstorm's
time-frequency processes, enabling band-limited connectivity analysis between pre-defined
anatomical regions.

**Combining cluster connectivity across subjects:**
When identical cluster definitions are propagated across subjects (Steps 6–7), the resulting
[N_clusters x N_clusters] connectivity matrices can be entered into group-level statistical
analyses (non-parametric permutation tests, NBS — Network-Based Statistics) to identify
connections that differ between groups. This is the sensor-level equivalent of the
connectome-level statistical analysis used in structural connectivity studies.
[EXPERT NOTE: Group-level sensor connectivity analysis in epilepsy is investigational; results
should be interpreted with caution given the heterogeneity of electrode placement and skull
geometry across individuals.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
Clinical interpretation requires integration with full clinical evaluation by qualified teams.
All references to epilepsy network characterisation, SOZ identification, or surgery outcome
prediction are investigational research findings and must not be used for clinical
decision-making.
