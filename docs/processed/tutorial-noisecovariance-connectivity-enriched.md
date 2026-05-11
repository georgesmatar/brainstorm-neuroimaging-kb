---
agent: connectivity-expert
source_tutorial: noisecovariance
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 21 — Noise and Data Covariance Matrices

## Connectivity Analysis Context

Tutorial 21 sits one level upstream of all beamformer-based connectivity analyses in
Brainstorm. While the tutorial itself does not compute a connectivity metric, every
frequency-domain or time-domain beamformer that produces a connectivity map — including
LCMV (linear constrained minimum variance) for time-domain connectivity and DICS (dynamic
imaging of coherent sources) for frequency-domain coherence-based connectivity — depends
critically on the covariance matrices built in this step.

This enrichment documents:
- How noise covariance enters the spatial filter mathematics of LCMV and DICS.
- How data covariance quality gates the accuracy of any beamformer-derived connectivity metric.
- How rank deficiency, non-stationarity, and epileptic contamination propagate into connectivity
  estimates as structured errors rather than random noise.
- Regularization strategies and their trade-offs for connectivity work.

---

## Step-by-Step Expert Notes

### Step 1: Compute Noise Covariance from Recordings

**Connectivity perspective.**

The noise covariance matrix C_n is [Nchannels x Nchannels] with element (i,j) equal to the
expected product of sensor noise on channels i and j:

    C_n = E[n_i(t) · n_j(t)]  ≈  F_noise · F_noise' / T_noise

where F_noise is the [Nchannels x T_noise] data matrix from the noise or baseline segment and
T_noise is the number of samples.

In beamformer source estimation, C_n appears in the whitening step. Data are pre-whitened by
the inverse square root of C_n:

    F_white = C_n^{-1/2} · F

Whitening decorrelates sensor noise and normalizes its variance across channels. This is
mathematically equivalent to solving the source estimation problem in a space where noise is
identity-distributed. After whitening, the effective lead field is L_white = C_n^{-1/2} · L.

**Consequence for connectivity:** If C_n is biased — for instance, because epileptic spikes
were present in the baseline — then C_n^{-1/2} is correspondingly biased, and the whitened
lead field L_white distorts the spatial filter. Beamformer output at every node is then a
linear combination that deviates from the true source projection. Pairwise connectivity metrics
computed between any two beamformer nodes will inherit this distortion, potentially inflating
or deflating coherence and phase-coupling estimates at frequencies contaminated by the spike.

**Volume conduction / reference note.**

For scalp EEG, noise covariance captures both sensor noise and the structured spatial
covariance imposed by volume conduction. When C_n is estimated from resting EEG rather than
a truly noise-only segment, volume-conduction-induced correlations are absorbed into C_n and
then partially cancelled by whitening. This is a double-edged property: it can reduce some
spurious connectivity but also suppresses genuine zero-lag functional connectivity. For
connectivity studies, source-level beamformer output after whitening is generally preferable
to sensor-level coherence, but the whitening step does not fully solve the volume conduction
problem. Imaginary coherence (Im(Cxy)) or weighted Phase-Lag Index (wPLI) are still
recommended at the source level if zero-lag artefacts remain a concern.

**Epilepsy network application.**

In epilepsy, baseline segments for noise covariance estimation must be carefully screened.
Research suggests that interictal epileptiform discharges (IEDs) occurring during the noise
window inflate the off-diagonal elements of C_n, creating a spurious spatial correlation
structure. When this inflated C_n is inverted, it produces a whitening matrix that
over-subtracts the IED-related spatial pattern. Studies of ictal and interictal SEEG
beamforming report that contaminated noise windows cause SOZ nodes to show artificially
reduced beamformer output power — the opposite of the expected ictal enhancement — which
would produce a false-negative connectivity null result at the true epileptogenic node.
[CITATION NEEDED: Beamformer source localization in epilepsy and noise window contamination]

Recommended practice for epilepsy research: use a dedicated pre-ictal baseline free of
IEDs, verified by visual inspection or automated IED detection, for noise covariance
estimation. The minimum sample requirement N*(N+1)/2 means that for a 256-channel EEG,
approximately 32,896 samples are needed — roughly 54 seconds at 600 Hz — so a clean
resting segment of at least 1–2 minutes is advisable.

**Graph theory integration.**

Noise covariance does not define graph nodes or edges directly, but it gates every subsequent
step that does. A beamformer-derived connectivity graph (nodes = source-space regions of
interest, edges = coherence or PLV between node pairs) inherits the spatial filter quality
from C_n. Poor C_n means node weights are wrong, which means edge weights are wrong, and
graph-theoretic hub detection will identify artefactual rather than physiological hubs. This
is particularly critical in epilepsy, where the hub hypothesis posits that the SOZ functions
as a betweenness-centrality hub in the ictal network.

---

### Step 2: Compute Data Covariance

**Connectivity perspective.**

The data covariance matrix C_d is:

    C_d = E[x_i(t) · x_j(t)]  ≈  F_active · F_active' / T_active

where F_active is the [Nchannels x T_active] data matrix from the active signal window.

C_d is the central input to the LCMV beamformer. The LCMV spatial filter for a source
location r with lead field column vector l(r) is:

    W(r) = [l(r)' · C_d^{-1} · l(r)]^{-1} · l(r)' · C_d^{-1}

The beamformer output (estimated source time series at location r) is:

    s(r, t) = W(r) · F(t)

For DICS (frequency-domain beamformer), the cross-spectral density matrix C_d(f) at frequency
f replaces the time-domain C_d:

    C_d(f) = E[X(f) · X(f)^H]

where X(f) is the Fourier transform of the data and ^H denotes the conjugate transpose.
The DICS spatial filter at frequency f is:

    W(r, f) = [l(r)' · C_d(f)^{-1} · l(r)]^{-1} · l(r)' · C_d(f)^{-1}

**Beamformer-based connectivity — LCMV.**

Connectivity between two source locations r1 and r2 using LCMV is typically computed as the
correlation, coherence, or Granger causality between the beamformer time series s(r1, t) and
s(r2, t). The quality of C_d directly determines the quality of the spatial filter W, and
therefore the separation of s(r1) from s(r2). If C_d is estimated from a too-short window
or from a non-stationary segment, the filter is suboptimal: nearby sources bleed into each
other's time series. This leakage appears as spurious positive connectivity between adjacent
nodes — a source-level analogue of volume conduction.

Minimum data covariance window guidelines from the tutorial (500 ms for evoked, 30 s for
resting state) are empirical thresholds. For connectivity analyses involving large sensor
arrays (e.g., 306-channel MEG or 256-channel EEG), these minima may be insufficient for
stable inversion of C_d. Research on beamformer connectivity recommends windows of at least
10 times the number of channels in seconds as a conservative rule of thumb.
[UNCERTAIN: this rule of thumb is community practice; no single canonical citation confirmed]

**Beamformer-based connectivity — DICS.**

DICS computes the imaginary part of coherence between two source locations:

    iCoh(r1, r2, f) = Im(s(r1,f) · s(r2,f)*) / sqrt(|s(r1,f)|^2 · |s(r2,f)|^2)

Using imaginary coherence rather than full coherence in DICS output confers immunity to
zero-lag artefacts from leakage and volume conduction — a major advantage for scalp EEG.
However, this property depends on the DICS spatial filter having been built from a well-
conditioned C_d(f). A rank-deficient C_d(f) degrades the spatial filter precision and reintroduces
leakage that imaginary coherence cannot fully suppress.

**Rank deficiency and regularization.**

If T_active < N (fewer time samples than channels), C_d is rank-deficient and cannot be
inverted directly. In practice this occurs with short evoked windows or high-density arrays.
Solutions:

1. Tikhonov regularization: C_d_reg = C_d + lambda * I, where lambda is a regularization
   parameter. Small lambda preserves spatial resolution but retains sensitivity to
   rank-deficiency. Large lambda degrades spatial resolution (filters become more similar
   across locations) and can suppress genuine connectivity differences between nodes.

2. Diagonal loading (same formula, lambda chosen as a fraction of the mean eigenvalue of C_d).

3. Dimensionality reduction via PCA or SSP before covariance estimation.

The choice of lambda has a direct effect on connectivity: over-regularization homogenises
spatial filters, artificially inflating pairwise coherence across all node pairs and flattening
the graph's degree distribution. Under-regularization allows noise to dominate the inversion,
producing erratic source projections and spurious connectivity fluctuations.
[EXPERT NOTE: Optimal lambda selection for connectivity (as opposed to source power) is an
open research question; cross-validation approaches exist but are computationally expensive]

**Volume conduction / reference note.**

Data covariance C_d estimated from EEG includes the spatial structure imposed by volume
conduction. When LCMV uses C_d, it attempts to suppress contributions from off-target
sources, but it does so based on the lead field model. If the forward model (head model,
Tutorial 20) is inaccurate, suppression is incomplete, and volume conduction persists in the
beamformer output. This affects connectivity: coherence and PLV between beamformer nodes
will be inflated by residual volume conduction, particularly between nodes that are spatially
adjacent or that share similar lead field columns.

For SEEG, volume conduction is substantially reduced because electrodes are intracranial, and
C_d is dominated by local neural activity rather than volume-conducted signals. SEEG data
covariance matrices tend to be sparser (more block-diagonal structure), reflecting focal
rather than global activity patterns.

**Epilepsy network application.**

In ictal beamformer analysis, C_d is ideally computed from the ictal segment to capture the
spatial covariance of seizure activity. Research reports that beamformer spatial filters
estimated from ictal C_d produce source maps that more accurately reflect the ictal onset
zone compared to filters from interictal data. [CITATION NEEDED: Hillebrand et al. or
equivalent DICS/LCMV epilepsy localization papers]

For resting-state connectivity in drug-resistant epilepsy, C_d from prolonged interictal
recording (with IED segments excluded) is used to build connectivity graphs comparing
patients to controls. Non-stationarity of epileptic activity means C_d changes over time,
violating the stationarity assumption of standard beamformer theory. This is a recognised
limitation: studies should verify covariance stationarity (e.g., by comparing C_d across
sub-windows) before interpreting connectivity results.
[EXPERT NOTE: Stationarity testing for EEG/MEG covariance matrices is an active area of
methods development; no single validated standard exists as of 2026]

**Graph theory integration.**

In beamformer connectivity graphs, nodes correspond to atlas-defined brain regions (e.g.,
Desikan-Killiany parcels or custom ROIs), and edges correspond to pairwise coherence,
PLV, or transfer entropy between LCMV/DICS time series at each node. C_d quality gates
every edge weight in this graph. A biased C_d systematically distorts edge weights in
spatially structured ways (e.g., inflating connections between regions with similar lead
fields), which means degree, clustering coefficient, path length, and betweenness centrality
are all susceptible to the same bias. Hub detection in epilepsy connectivity graphs is
therefore only as reliable as the underlying beamformer estimation pipeline.

---

### Step 3: Select Noise Covariance Modeling Option

**Connectivity perspective.**

The four options represent a gradient of spatial noise structure detail:

| Option | Noise model | Effect on whitening | Connectivity consequence |
|---|---|---|---|
| Compute from recordings | Full-rank sample C_n | Proper decorrelation across channels | Best spatial filter quality if C_n is clean |
| No noise modeling | Identity matrix I | Uniform noise assumption | Appropriate only for near-identical sensors; inflates connectivity between high-noise channels |
| Import from file | External C_n | Depends on quality of external file | Appropriate when matched empty-room or baseline is unavailable for the session |
| Import from Matlab | Custom C_n | Flexible | Allows model-based or regularized C_n from custom pipelines |

The identity matrix fallback ('No noise modeling') is often used when no clean baseline
exists. For connectivity analysis, this is the worst-case option: channels with high noise
(e.g., channels near movement artefact or epileptic high-frequency oscillation) receive the
same noise weight as clean channels. After whitening with identity, noisy channels contribute
disproportionately to the beamformer spatial filter, creating ghost connectivity edges between
the brain locations with the highest projections onto the noisy channel.

For SEEG, sensor noise levels are typically more homogeneous within a single bipolar contact
pair, so identity matrix whitening is less catastrophic than for scalp EEG. Nonetheless,
using a properly estimated C_n from a quiet recording segment is always preferable for
connectivity work.

**Volume conduction / reference note.**

For scalp EEG, the choice of common reference affects the off-diagonal structure of both
C_n and C_d. Average reference removes the mean across all channels, which redistributes
common-mode noise (including volume-conducted signals) across all channel pairs. Linked
mastoid or vertex reference creates artificial correlations between channels referenced to
the same electrode. These reference-induced correlations appear as structured off-diagonal
terms in C_n and, if not accounted for, bias the spatial filter. Re-referencing to average
before covariance estimation is standard practice for scalp EEG beamformer connectivity.

**Epilepsy network application.**

In clinical epilepsy research workflows, the noise covariance modelling choice is documented
as part of the analysis pipeline and reported in methods sections. Reviewers increasingly
expect authors to specify: (1) the noise recording duration and content, (2) whether IED
screening was applied to the baseline, (3) the regularization strategy applied, and (4)
sensitivity analyses testing the effect of different noise covariance choices on connectivity
results. These are considered minimum standards for reproducible beamformer connectivity
studies. [EXPERT NOTE: These are community norms, not yet formally codified in a published
consensus guideline as of 2026]

---

## Key Connectivity Concepts Introduced

### Noise Covariance Matrix (C_n)

**Formula:** C_n = F_noise · F_noise' / T_noise

**Assumptions:**
- Noise is stationary across the recording session.
- Noise and brain signal are uncorrelated (violated by IEDs in baseline).
- Sufficient samples: T_noise >= N*(N+1)/2 for full rank.

**Limitations:**
- Epileptic discharges in the baseline window bias C_n, degrading all downstream spatial filters.
- Non-stationarity between the noise recording session and the task recording session introduces
  a mismatch.
- Identity matrix fallback loses all spatial noise structure.

**Epilepsy connectivity use:** Whitening input for LCMV and DICS spatial filters used in
seizure onset zone mapping and resting-state epilepsy network analysis.

---

### Data Covariance Matrix (C_d) / Cross-Spectral Density Matrix (C_d(f))

**Formula (time domain):** C_d = F_active · F_active' / T_active

**Formula (frequency domain, DICS):** C_d(f) = E[X(f) · X(f)^H]

**Assumptions:**
- Signal is stationary within the active window.
- Window is sufficiently long for stable estimation (500 ms evoked, 30 s resting state).
- No rank deficiency (T_active >= N, or regularization is applied).

**Limitations:**
- Short windows produce rank-deficient C_d, requiring regularization that trades off spatial
  resolution against stability.
- Non-stationary epileptic activity (ictal onset, propagation) violates stationarity assumption.
- Artifact contamination biases spatial filter, creating spurious connectivity.
- [EXPERT NOTE: Regularization parameter lambda selection for connectivity studies is an open
  methodological question]

**Epilepsy connectivity use:** Core input to LCMV and DICS beamformers for ictal source
localization and epileptic network connectivity mapping.

---

### LCMV Beamformer Spatial Filter

**Formula:** W(r) = [l(r)' · C_d^{-1} · l(r)]^{-1} · l(r)' · C_d^{-1}

**Connectivity output:** Time series s(r,t) = W(r) · F(t); pairwise connectivity between
s(r1,t) and s(r2,t) using coherence, PLV, wPLI, or Granger causality.

**Limitations:** Assumes single dipolar source at r; breaks down with correlated sources
(source correlation problem). Leakage between spatially proximal nodes inflates pairwise
connectivity. C_d quality-gates all connectivity estimates.

---

### DICS Beamformer

**Formula:** W(r,f) = [l(r)' · C_d(f)^{-1} · l(r)]^{-1} · l(r)' · C_d(f)^{-1}

**Connectivity output:** Imaginary coherence or coherence between DICS source spectra at
pairs of locations.

**Limitations:** Cross-spectral density matrix must be estimated from sufficient data at each
frequency; high-frequency bands require more data for stable estimation. Source correlation
problem applies as for LCMV. Not natively available in all Brainstorm versions for
connectivity [UNCERTAIN: verify current Brainstorm DICS connectivity implementation].

---

### Whitening Transform

**Formula:** F_white = C_n^{-1/2} · F; L_white = C_n^{-1/2} · L

**Assumptions:** C_n is positive definite (full rank, no IED contamination).

**Limitations:** IED contamination makes C_n non-representative of background noise; whitening
then suppresses features of the noise spectrum that overlap with epileptic activity, distorting
source estimates near the SOZ.

---

## Multimodal Connectivity Integration Notes

**Structural-functional integration.**

Noise and data covariance matrices are purely functional (sensor-level) constructs, but they
gate the quality of source-space time series that are then correlated with structural
connectivity (tractography-based FA-weighted connectivity from Tutorial 22/DTI). In practice:

1. LCMV or DICS beamformer produces source time series at each cortical node (requires C_n
   and C_d from Tutorial 21).
2. Pairwise functional connectivity (coherence, PLV, wPLI, AEC) is computed between node
   time series.
3. The resulting functional connectivity graph is compared to the structural connectivity
   graph derived from tractography (streamline count or FA-weighted edges between the same
   node pairs).
4. Correlation between functional and structural connectivity edges tests the structure-function
   relationship hypothesis in epilepsy networks.

The key integration point: if C_n or C_d is biased, the functional connectivity graph is
biased in structured ways (spatially correlated errors, not random noise), which inflates the
apparent functional-structural correlation in regions with high lead-field similarity. This
can produce a false positive structure-function coupling result in regions with converging
tractography streamlines but no genuine functional coupling.

**Epilepsy-specific multimodal note.**

Research on drug-resistant epilepsy suggests that pre-surgical connectivity analysis combining
beamformer-derived ictal functional connectivity with structural connectivity from diffusion
MRI may improve SOZ localization accuracy beyond each modality alone.
[CITATION NEEDED: multimodal beamformer + tractography epilepsy localization studies]
[EXPERT NOTE: These findings are preliminary; results have not been replicated in
multi-centre prospective studies as of 2026. All such analyses are investigational research.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
Noise and data covariance matrices, beamformer spatial filters, and derived connectivity
graphs do not by themselves localize seizure onset zones or predict surgical outcomes.
All clinical interpretations require integration with full clinical evaluation by qualified
multidisciplinary epilepsy teams.
