# Technical Companion: Tutorial 19 — Clusters of Sensors

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Basic EEG/MEG signal theory; sensor array concepts; familiarity with the Brainstorm database and channel file structure (Tutorials 1, 4, 5, 17, 18); understanding of the difference between sensor-space and source-space analysis.
> **Source:** [Brainstorm Tutorial 19 — ChannelClusters](https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters)
> **Medical disclaimer:** Research and education only. Not medical advice. All references to clinical SEEG interpretation, seizure onset zone delineation, or surgical outcome prediction are strictly investigational research findings.

---

## Overview

Tutorial 19 introduces sensor-level channel clustering: the practice of grouping one or more EEG, MEG, or SEEG electrode contacts into named sets and collapsing those sets to a single representative time series using an aggregation function (default: arithmetic mean). At its core, this is a principled spatial dimensionality reduction — transforming a high-dimensional array of hundreds of electrode signals into a small number of anatomically or functionally motivated region signals. The resulting cluster time series are used for visual comparison across conditions or runs, and as the direct input to downstream statistical and connectivity analyses. Although the tutorial's example dataset uses scalp EEG auditory evoked potentials, the mechanism applies equally and is arguably more consequential for SEEG depth-electrode analysis, where individualized implantations produce datasets of 100–200+ contacts that must be organized into coherent anatomical groupings before any network-level analysis can proceed. The tutorial covers the full lifecycle of cluster management: interactive creation via 2D topography or channel index, visual display in two overlay modes, batch application across multiple files from the database explorer, extraction of cluster signals as permanent matrix-format database objects, cross-subject import, and fully scripted pipeline management using the MATLAB function `db_set_clusters`.

---

## Mathematical Foundations

### Cluster Mean: Spatial Averaging

**The problem:** A researcher observing 64 or more EEG channels simultaneously cannot meaningfully compare every channel with every other channel. Reducing the representation to a small number of anatomically motivated region signals makes subsequent statistical testing tractable and visual inspection interpretable.

**Mathematical formulation:**

```
C(t) = (1/N) * sum_{i=1}^{N} x_i(t)
```

| Variable | Definition | Units/Range |
|---|---|---|
| C(t) | Cluster mean signal at time t | Same units as x_i — microvolts (EEG), femtotesla (MEG) |
| N | Number of channels in the cluster | Integer >= 1 |
| x_i(t) | Time series of channel i at time t | Microvolts or femtotesla |
| t | Discrete time index | Seconds or samples |

**Derivation sketch:** The arithmetic mean is the maximum-likelihood estimator of the population mean under the assumption that each channel samples the same underlying signal corrupted by independent, identically distributed zero-mean Gaussian noise. Under this model, the mean across N channels has noise variance sigma^2 / N versus sigma^2 for any single channel — giving a signal-to-noise ratio (SNR) improvement of sqrt(N). The assumption of identically sampled signal across channels within a cluster is valid when all cluster members lie within the spatial extent of a single coherent cortical generator and when the head volume conductor introduces no differential gain across the selected electrodes. This assumption is approximately met for tightly defined anatomical clusters but breaks progressively as cluster spatial extent grows.

**Interpretation:** The cluster mean C(t) is the best linear unbiased estimate of the common signal shared by N electrodes, attenuated by 1/N for any signal that is present in only one electrode and preserved at full amplitude for signals that are identical across all electrodes. This is equivalent to a spatial low-pass filter: spatially coherent (broad) signals pass at full amplitude; spatially focal signals (e.g., a single-contact epileptic discharge or isolated artifact) are attenuated by a factor of 1/N.

---

### Signal-to-Noise Ratio Scaling with Cluster Size

**The problem:** The investigator needs to understand how cluster size affects the detectability of focal versus distributed neural signals.

**Mathematical formulation (noise averaging):**

```
SNR_cluster = sqrt(N) * SNR_single
```

For a focal signal s present in exactly one of the N channels:

```
C_focal(t) = s(t)/N + (1/N) * sum_{i=1}^{N} noise_i(t)
```

Signal amplitude at cluster output is s(t)/N — attenuated by N relative to the single-channel observation — while the noise standard deviation is sigma/sqrt(N). Net SNR for the focal signal at the cluster output equals (s(t)/N) / (sigma/sqrt(N)) = SNR_single / sqrt(N).

| Variable | Definition | Units/Range |
|---|---|---|
| SNR_cluster | Signal-to-noise ratio of the cluster mean | Dimensionless |
| SNR_single | Signal-to-noise ratio at the single-channel level | Dimensionless |
| N | Number of channels in the cluster | Integer >= 1 |
| s(t) | Focal signal present at exactly one channel | Microvolts |
| sigma | Standard deviation of independent channel noise | Microvolts |

**Interpretation:** For distributed signals (present coherently across all N channels), clustering improves SNR by sqrt(N). For focal signals present at only one channel, clustering degrades SNR by sqrt(N). This fundamental tradeoff governs optimal cluster size: large clusters for detecting distributed ERP components; small, precise clusters for detecting focal epileptic discharges or HFOs.

---

### Cross-Spectral Density and Coherence Between Clusters

**The problem:** When cluster signals are used as inputs to connectivity analysis, the analyst needs to understand how the spatial averaging step affects the resulting connectivity estimates.

**Mathematical formulation:**

For two cluster signals C_A(t) and C_B(t):

```
S_AB(f) = E[ C_A*(f) * C_B(f) ]
```

Coherence:

```
Coh_AB(f) = |S_AB(f)|^2 / ( S_AA(f) * S_BB(f) )
```

Imaginary coherence (volume-conduction robust):

```
ImCoh_AB(f) = Im(S_AB(f)) / sqrt( S_AA(f) * S_BB(f) )
```

Weighted Phase Lag Index (wPLI):

```
wPLI_AB = |E[ |Im(C_AB)| * sign(Im(C_AB)) ]| / E[ |Im(C_AB)| ]
```

| Variable | Definition | Units/Range |
|---|---|---|
| C_A(f), C_B(f) | Fourier transform of cluster signals A and B | Complex, microvolts*seconds |
| * | Complex conjugate | — |
| S_AB(f) | Cross-spectral density between clusters A and B | Microvolts^2 / Hz |
| S_AA(f), S_BB(f) | Auto-spectra of clusters A and B | Microvolts^2 / Hz |
| Coh_AB(f) | Magnitude-squared coherence | Range [0, 1] |
| ImCoh_AB(f) | Imaginary part of coherence | Range [-1, 1] |
| Im(...) | Imaginary part of a complex number | — |
| E[...] | Expectation (average over trials or time segments) | — |

**Interpretation:** Spatial averaging within clusters affects the auto-spectra (S_AA, S_BB) by suppressing intra-cluster independent noise, which improves the stability of coherence estimates. The cross-spectrum S_AB preserves the phase relationship between clusters provided both signals are computed from recordings using the same reference. Standard coherence Coh_AB is inflated by volume conduction because both true zero-lag interactions and spurious instantaneous mixing (from volume conduction) contribute to |S_AB|^2. ImCoh and wPLI selectively retain non-zero-lag phase interactions, making them appropriate for inter-cluster connectivity analysis when the clusters contain nearby scalp electrodes subject to common volume-conducted sources.

---

### Dimensionality Reduction: From Sensor Array to Cluster Matrix

**The problem:** Pairwise connectivity analysis on a full sensor array is statistically intractable due to the multiple comparisons burden.

**Mathematical formulation:**

```
Number of unique sensor pairs: P_full = N_ch * (N_ch - 1) / 2
Number of unique cluster pairs: P_cluster = N_cl * (N_cl - 1) / 2
Reduction factor: P_full / P_cluster = N_ch * (N_ch - 1) / ( N_cl * (N_cl - 1) )
```

Example: 64 EEG channels reduced to 10 clusters:
P_full = 2016 pairs; P_cluster = 45 pairs; reduction factor = 44.8x.

| Variable | Definition | Units/Range |
|---|---|---|
| N_ch | Number of individual channels in the full array | Integer, typically 32–256 for scalp EEG; up to 200+ for SEEG |
| N_cl | Number of clusters defined | Integer, typically 4–20 |
| P_full | Number of unique sensor pairs | Integer |
| P_cluster | Number of unique cluster pairs | Integer |

**Interpretation:** Each cluster pair represents one hypothesis test. Reducing from 2016 pairs to 45 pairs dramatically reduces the multiple-comparisons correction penalty (e.g., Bonferroni threshold shifts from p < 0.05/2016 ≈ 2.5×10^-5 to p < 0.05/45 ≈ 1.1×10^-3), improving statistical power without sacrificing the spatial level of the scientific hypothesis.

---

## Signal Processing / Neuroimaging Concepts

### Spatial Averaging as a Spatial Low-Pass Filter

**What it is:** The arithmetic mean across N spatially distributed electrodes is mathematically equivalent to convolution of the scalp potential distribution with a rectangular spatial kernel centered on the cluster's centroid position, evaluated at the spatial frequency corresponding to the cluster's extent.

**Why Brainstorm does it this way:** The arithmetic mean is the simplest, most interpretable aggregation function. It requires no assumptions beyond additive noise, is computationally trivial, and produces output in the same units as the input signals.

**Key parameters and their effect:**

- **Cluster size (N):** Larger N increases noise rejection for distributed signals (SNR +sqrt(N)) but attenuates focal signals by factor N. Optimal N depends on the spatial scale of the phenomenon of interest.
- **Cluster spatial extent (in cm on the scalp):** Determines which cortical generators contribute to the cluster mean, given volume conduction spreading. In scalp EEG, a point source's potential spreads over approximately 5–10 cm of scalp due to skull resistivity. A cluster spanning this scale will aggregate signal from that source regardless of precise electrode placement within the cluster.
- **Aggregation function (default: Mean):** Alternatives may include RMS (preserves power, better for amplitude-variable signals such as epileptic spikes), median (robust to outlier channels), or PCA first component (captures maximum variance direction, adaptively weights channels). The full list available in Brainstorm is [UNCERTAIN: not fully specified in source tutorial]. [VERSION - VERIFY CURRENT RELEASE]

**Edge cases:**
- Cluster containing a single channel: valid but equivalent to single-channel extraction; the mean of one signal is that signal.
- Cluster containing one bad channel among N: the bad channel's artifact is diluted by 1/N but not eliminated. Bad channels must be removed before cluster definition (see Tutorial 11).
- Empty cluster: will produce an error or undefined behavior; a cluster must contain at least one channel.

---

### Sensor Space vs. Source Space: Clusters vs. Scouts

**What it is:** Brainstorm provides two parallel organizational systems for defining regions of interest: the Cluster tab (sensor space, groups electrode channels) and the Scout tab (source space, groups cortical surface vertices or parcels). These represent two fundamentally different spatial frameworks.

**Why Brainstorm does it this way:** Sensor-space analysis is valid and complete for recordings where the electrode is physically close to the generator — particularly SEEG depth contacts, which are placed within or adjacent to the neural tissue. Source-space analysis adds a computational inference step (inverse modelling) that requires a head model, MRI anatomy, and a noise covariance estimate. When those inputs are unavailable or their quality is insufficient, sensor-space cluster analysis is the appropriate approach.

**Key parameters and their effect:**
- **Sensor type:** In MEG, tangentially oriented dipoles (sulcal walls) dominate the signal; radial dipoles (gyral crowns) contribute minimally. Scalp EEG is sensitive to both but with different amplitude profiles. SEEG contacts sample local field potentials directly and are orientation-independent within their sampling volume (approximately 1–3 mm radius).
- **Volume conduction in scalp EEG:** Skull resistivity (~0.01 S/m) is approximately 30x lower than brain (~0.33 S/m), creating strong spatial blurring. A scalp cluster over the left temporal region will contain contributions from sources throughout the hemisphere, not only from the cortex immediately beneath the selected electrodes.

**Edge cases:**
- When a cluster is defined in scalp EEG, the correspondence between sensor positions and underlying cortical anatomy is approximate because: (1) skull conductivity varies across individuals; (2) the 10-20 system is defined by skull landmarks, not cytoarchitectonic boundaries; (3) overlapping dipole fields from distant sources reach each electrode.
- In MEG, source-space Scouts are strongly preferred over sensor clusters for any analysis requiring anatomical interpretability, because MEG source reconstruction with a good BEM model is more accurate than scalp EEG source reconstruction (MEG is insensitive to skull conductivity which is the dominant source of EEG forward model error).

---

### The [NEW SEL] vs. [NEW IND] Cluster Creation Methods

**What it is:** Two distinct mechanisms for specifying which channels belong to a cluster: graphical selection on the 2D topography projection ([NEW SEL]) or explicit specification by channel name, index, or type ([NEW IND]).

**Why Brainstorm does it this way:** Graphical selection is intuitive for visual explorers unfamiliar with the exact channel naming conventions; index-based selection is reproducible, scriptable, and less prone to accidental inclusion of adjacent channels.

**Key parameters and their effect:**
- **[NEW SEL]:** Uses the azimuthal equal-area (or similar) 2D projection of 3D sensor positions. Channels are selected by drawing a lasso region on the 2D topography. The projection may place anatomically distant channels near each other if their 3D positions happen to project to adjacent 2D locations (most problematic for SEEG contacts with individualized trajectories). Selection is position-based, not anatomy-based.
- **[NEW IND]:** Selection by explicit channel label or index number. Fully reproducible across sessions and subjects (when using standardized montages). For SEEG, this is the only correct method because SEEG contact names encode electrode shaft and contact number (e.g., "A1-A2"), allowing anatomically coherent grouping by selecting all contacts from a given shaft.

**Edge cases:**
- In SEEG displayed with a 2D layout derived from 3D co-registered positions, [NEW SEL] may group contacts from anatomically distant structures whose 3D trajectories project to nearby 2D positions. Always verify anatomical coherence of graphically selected SEEG clusters.

---

### Matrix File Format for Extracted Cluster Signals

**What it is:** The output of the "Extract > Clusters time series" process is a Brainstorm matrix file (`.mat`), distinct from standard EEG/MEG recording files. Its data array has shape [N_clusters x N_timepoints] per input file.

**Why Brainstorm does it this way:** Matrix files are a general-purpose container for any time series that does not map to a specific sensor array — extracted cluster signals, component signals from ICA or PCA, or custom-computed features. They integrate with Brainstorm's Process pipeline (statistics, time-frequency, connectivity) while being free of the sensor-type-specific metadata (channel positions, coil geometry) that recording files carry.

**Key parameters and their effect:**
- **Concatenate option:** If enabled, cluster signals from all input files are concatenated along the time axis into a single matrix file. Appropriate for cross-trial statistical tests requiring all observations in one structure. Inappropriate for non-stationary recordings (seizures, drug-response transitions) because it assumes stationarity across the concatenated period.
- **One file per input (default):** Each input recording produces one matrix file. Maintains trial-by-trial independence, appropriate for variability analysis.

**Edge cases:**
- Matrix files cannot be visualized as raw EEG traces in the Review Raw viewer. They require the matrix-specific display panels.
- All preprocessing must be complete before extraction; matrix files cannot be further epoched or filtered in Brainstorm's recording-level tools.
- Extracted cluster signals permanently discard within-cluster spatial detail. Re-extraction from raw data is required if cluster membership is later revised.

---

## Brainstorm Implementation Details

### Cluster Storage Architecture

Cluster definitions are stored as a sub-structure embedded within the Brainstorm channel file (`.mat`). Each cluster is encoded as a structure with fields for the cluster label, the list of member channel indices, and the aggregation function. Because clusters live inside the channel file, they travel automatically with the channel file and are available to all studies that share that channel file. This design suits scalp EEG with standardized caps (one shared channel file per cohort) but requires per-patient management for SEEG (each patient has a unique channel file with unique contact names).

### Database Indexing and db_set_clusters

The `db_set_clusters(ChannelFile, target, sClusters)` function directly manipulates the Brainstorm internal database structures. Key implementation considerations:

- `iStudy` indices are positional in the global study array and can shift when studies are added or removed. Safe scripting practice retrieves `iStudy` dynamically via `bst_get('StudyWithCondition', ...)` rather than hardcoding values from an interactive session.
- The `target` argument accepts: an integer `iStudy` (single study), the string `'AllConditions'` (all conditions within the current subject), or `'AllSubjects'` (all subjects in the protocol). The `'AllSubjects'` scope is appropriate only when all subjects share a compatible channel layout (standardized scalp EEG). For SEEG it is incorrect.
- Passing `sClusters = []` removes all existing clusters from the targeted channel files. This operation has no undo via the standard GUI.
- Never call `clear` or `clear all` in MATLAB while Brainstorm is running; these commands clear the global variables that hold the database state, forcing a restart.

### Internal .mat File Organization

The channel file contains a top-level `Channel` structure (N_channels x 1 array of channel structs with fields `Name`, `Loc`, `Orient`, `Type`, etc.) and a `Clusters` sub-structure array. Each element of `Clusters` has:
- `Label`: string name of the cluster
- `Channels`: cell array of channel name strings
- `Function`: string name of the aggregation function (e.g., `'Mean'`)

Matrix files produced by "Extract > Clusters time series" contain a `Value` array [N_clusters x N_timepoints], a `Description` cell array [N_clusters x 1] with cluster labels, and `Time` vector [1 x N_timepoints].

---

## Limitations and Assumptions

### Cluster Mean Aggregation

| Assumption | What it means | When it breaks |
|---|---|---|
| All cluster channels sample the same underlying source | The spatial average meaningfully represents a single regional signal | When cluster spans multiple anatomically distinct generators (e.g., mixing hippocampal and lateral temporal contacts in SEEG, or spanning a sulcal boundary in scalp EEG) |
| Uniform channel weighting is appropriate | Each channel contributes equally to the cluster mean | When channels have heterogeneous noise levels, orientations, or distances from the generator; a single bad channel contaminates the mean |
| Cluster size N is appropriate for the signal scale | Neither too many (focal signal dilution) nor too few (no SNR benefit) channels | For focal epileptic discharges: even N=3 non-spiking channels dilute the spike by 75% if only 1 of 4 channels shows it |
| Preprocessing is complete before cluster definition | The cluster function is applied to clean, preprocessed signals | If bad channels, line noise, or ictal contamination is present in cluster members, the cluster mean carries those artifacts |
| Stationarity within concatenated files | When Concatenate is enabled, connectivity and statistics computed on the output assume the signal properties are stable across the concatenated period | Seizure recordings, medication changes, or wake/sleep transitions violate stationarity |

### Scalp EEG Spatial Specificity

| Assumption | What it means | When it breaks |
|---|---|---|
| Scalp electrodes reflect the cortical region beneath them | A "temporal cluster" captures temporal lobe activity | Volume conduction from distant sources (e.g., frontal IEDs spreading to temporal electrodes) contaminates the cluster mean; skull resistivity spreads sources over ~5–10 cm of scalp |
| The 10-20 system electrode positions are consistent across subjects | Cross-subject cluster definitions represent the same cortical regions | Differences in head size, skull thickness, and brain anatomy cause inter-individual variation in the cortical footprint of a given electrode position |

### SEEG-Specific

| Assumption | What it means | When it breaks |
|---|---|---|
| CT-MRI coregistration is accurate | Contact positions are correctly assigned to anatomical structures | Coregistration errors of 2–4 mm can shift a contact's apparent anatomical label (e.g., from hippocampus CA1 to subiculum), invalidating anatomy-based cluster assignments |
| Bipolar referencing removes common-mode signals | SEEG cluster means reflect local tissue activity only | If a reference electrode is epileptically active, monopolar-referenced cluster signals contain reference artifact; only bipolar-referenced SEEG should be used for cluster analysis |
| Individual electrode implantations are not cross-patient transferable | SEEG cluster definitions are patient-specific | Applying the same contact label list to different patients is invalid because different patients have different electrode trajectories and contact-to-anatomy mappings |

**What to do when assumptions break:**
- Focal signal dilution: reduce cluster size; verify individual contact traces before interpreting cluster mean.
- Volume conduction contamination: use reference-robust connectivity measures (ImCoh, wPLI) for inter-cluster connectivity; consider Laplacian or bipolar derivation before clustering.
- CT-MRI coregistration error: perform visual verification of coregistration in Brainstorm or ITK-SNAP; request re-coregistration if error appears to exceed 1–2 mm.
- Non-stationarity in concatenated files: extract separate matrix files per epoch/seizure; use epoch-by-epoch connectivity analysis rather than concatenated analysis.
- Bad channel contamination: identify and mark bad channels (Tutorial 11) before defining clusters; never include known bad channels in a cluster.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Channel Cluster (Brainstorm, this tutorial) | Simple; interpretable units (microvolts); no model assumptions; works in sensor space without MRI; directly applicable to SEEG | Aggregation destroys within-cluster spatial detail; scalp EEG clusters are anatomically imprecise due to volume conduction; uniform weighting may not be optimal | When source reconstruction is unavailable or unreliable; for SEEG with intracranial contacts already close to generators; for batch pipeline ROI analysis with defined anatomical hypotheses |
| Source-Space Scout (Brainstorm Tutorial 23) | Anatomically precise after source reconstruction; parcellation-based scouts follow cytoarchitectonic boundaries; partially corrects for volume conduction | Requires MRI, head model (BEM), and noise covariance; inverse model introduces additional assumptions and regularization artifacts; invalid if head model quality is poor | When individual MRI anatomy is available; when spatial precision of source localization is needed; preferred for scalp MEG/EEG network analysis |
| Laplacian (surface or local current density) | Sharpens spatial resolution on scalp EEG; reduces volume conduction spread | Amplifies high-frequency noise; boundary effects at edge electrodes; does not localize to cortex | As a preprocessing step before cluster definition on scalp EEG to improve spatial specificity of scalp signal |
| ICA-based spatial filter | Data-driven; can separate artifactual from neural components; captures non-stationary spatial patterns | Requires sufficient data length; components may not map to anatomical regions; difficult to interpret without expert review | For artifact separation; also useful as a data-driven alternative to anatomical clustering, though components are not anatomically labeled |
| PCA first component (within-cluster) | Adapts weights to maximize variance capture; not limited to uniform weighting | Less interpretable than mean; computationally more expensive; first component may not represent the desired neural signal if noise has the highest variance | When cluster channels show heterogeneous amplitude profiles and the dominant spatial pattern within the cluster is of interest |
| Full sensor pairwise connectivity (no clustering) | Retains maximum spatial resolution; no spatial assumptions | Massive multiple-comparisons burden (2016 pairs for 64-channel EEG); dominated by volume conduction for nearby pairs; computationally demanding | Only for exploratory data-driven analyses with strong multiple-comparisons correction; not recommended for hypothesis-driven studies |

---

## Epilepsy Research Applications

All content in this section is research and education only. Not medical advice. Clinical decisions require qualified epileptologists and neurosurgeons.

### Pre-Surgical SEEG Organization

In Phase II pre-surgical evaluation, SEEG contacts are organized into anatomically defined clusters — typically: seizure onset zone (SOZ), early propagation zone (EPZ), late propagation zone (LPZ), and distant uninvolved cortex. The Brainstorm cluster infrastructure operationalizes this clinically standard organizational scheme in a computational pipeline. The cluster mean of the SOZ contacts provides a single aggregate signal representing the region's ictal dynamics, which can then be compared quantitatively with EPZ and LPZ signals across multiple recorded seizures.

### Ictal Propagation Latency Analysis

Extracting cluster time series (Step 5) from ictal recordings enables quantitative measurement of propagation latency: the time from sustained rhythmic discharge onset in the SOZ cluster to onset in the EPZ cluster. Research suggests that shorter propagation latencies and more widespread early involvement correlate with larger necessary resection margins. [CITATION NEEDED: Propagation latency as a predictor of surgical margin in focal epilepsy — investigational]

### High-Frequency Oscillation (HFO) Analysis

SEEG contacts within or adjacent to the epileptogenic zone generate HFOs (ripples 80–250 Hz; fast ripples 250–500 Hz). Cluster-level HFO rate comparison (SOZ cluster vs. non-SOZ cluster) reduces the multiple-comparisons problem but may dilute HFO signal if the dysplastic contact is averaged with normal adjacent contacts. For HFO analysis, single-contact clusters or pairs of closely adjacent contacts are preferable. Research has associated HFO rates with the epileptogenic zone, but clinical translation remains investigational. Zijlmans et al. (2012, Clinical Neurophysiology) and Frauscher et al. (2017, Brain) provide representative methodological references — clinical application requires independent validation.

### Epileptogenicity Index (EI) and Cluster-Level Interpretation

The epileptogenicity index (EI), developed by Bartolomei and colleagues (Bartolomei et al., 2017, Brain — "Defining epileptogenic networks"), is a signal-processing measure quantifying the involvement of each SEEG contact in the seizure onset based on energy ratio and time of high-frequency involvement. While EI is computed at the individual contact level, its clinical interpretation groups contacts into anatomical clusters to determine whether a given structure is part of the epileptogenic network. Brainstorm's cluster infrastructure provides the organizational layer supporting this style of analysis. EI-based surgical guidance is investigational and not in routine validated clinical use.

### Interictal Discharge Mapping

Scalp EEG cluster means from pre-defined anatomical groupings (e.g., left temporal F7-T7-P7, right temporal F8-T8-P8) are used for visual and quantitative comparison of interictal epileptiform discharge (IED) amplitude and rate between regions. This provides a rough localizing inference: the cluster with highest mean IED amplitude approximates the scalp projection of the irritative zone. Formal source localization is required for precise irritative zone mapping.

### Multi-Subject Cohort Studies

Standardized cluster definitions propagated across subjects (Steps 6–7) enable group-level comparisons of epileptic network properties. Drug-resistant epilepsy (DRE) research has examined whether interictal connectivity between anatomical clusters — measured as coherence, PLV, or Granger causality — differs between patients who achieve Engel Class I outcomes after surgery versus those who do not. [CITATION NEEDED: Interictal connectivity biomarkers in DRE — active research area, see Bartolomei et al. for representative approaches; investigational status confirmed]

Drug-resistant epilepsy is defined per ILAE 2010 criteria (Kwan et al., 2010, NEJM) as failure of two adequate, tolerated antiseizure medication trials. Approximately 30% of people with epilepsy meet this definition. Cluster-based SEEG biomarkers of DRE remain investigational and are not validated for clinical classification.

### Surgical Outcome Reference Points

- TLE with unilateral hippocampal sclerosis: approximately 60–70% Engel Class I at one year. Spencer and Huh (2008, Lancet Neurology) and Wiebe et al. (2001, NEJM — randomized trial) provide primary references. [CITATION NEEDED: verify current meta-analysis statistics]
- Neocortical focal epilepsy: approximately 50–55% Engel Class I; lower for MRI-negative cases (~30–40%). Téllez-Zenteno et al. (2010, Brain — meta-analysis) [CITATION NEEDED: verify].
- These figures are from published research series and must not be used to predict individual outcomes.

---

## Connectivity Analysis Integration

Channel clusters are the sensor-level node definition step for all subsequent connectivity analyses. The workflow dependence is direct:

1. **Node definition (this tutorial):** Define N_cl clusters, each associated with a mean signal C_j(t). This establishes the vertex set V of the functional connectivity graph G = (V, E).

2. **Time-frequency decomposition (Tutorial 24):** Extracted cluster matrix files [N_cl x N_t] are the direct input to Morlet wavelet or Hilbert-transform time-frequency analysis for band-limited power and phase estimation within each cluster.

3. **Pairwise connectivity computation (coherence, PLV, Granger, PAC):** The [N_cl x N_t] matrix is the input to any pairwise connectivity process in Brainstorm, yielding a [N_cl x N_cl] connectivity matrix. This is the edge weight matrix defining E in the graph G.

4. **Graph-level analysis (Tutorial 26, external tools):** The [N_cl x N_cl] adjacency matrix can be submitted to graph-theoretic measures (clustering coefficient, path length, hub detection via betweenness centrality) to characterize network topology.

Key connectivity implications:
- Clusters defined from spatially adjacent channels amplify zero-lag coherence artifacts due to volume conduction. Use ImCoh or wPLI rather than magnitude-squared coherence for inter-cluster connectivity between nearby clusters.
- Connectivity estimates derived from cluster signals have lower variance than single-channel estimates due to noise averaging in the spatial mean — improving the reliability of network inference, especially with short recordings.
- When cluster definitions are not standardized across subjects or runs, the resulting connectivity matrices represent different graphs and cannot be averaged or statistically compared.
- The Concatenate option in cluster extraction assumes stationarity of the connectivity structure across the concatenated period. For ictal recordings, extract per-seizure files and compute connectivity epoch-by-epoch.
- Source-space Scouts (Tutorial 23) provide anatomically more precise node definitions when individual MRI and head models are available; they should be preferred over sensor clusters for scalp MEG/EEG connectivity analyses.

---

## Learning Path

**To understand this more deeply:**

- Study: Spatial filtering theory, particularly spatial matched filters and spatial whitening. Understanding why the arithmetic mean is optimal under independent identically distributed noise across channels grounds the choice of aggregation function.
- Study: Volume conduction in EEG — the forward model derivation from Maxwell's equations, boundary element method construction, and the quasi-static approximation. This explains why scalp EEG clusters are anatomically imprecise.
- Study: SEEG clinical practice — electrode implantation planning, contact-to-anatomy coregistration, and the standard SEEG interpretation workflow (longitudinal and transverse reading). Nunez and Srinivasan, *Electric Fields of the Brain* (2006, Oxford) covers EEG forward physics. [CITATION NEEDED: primary SEEG methodology reference — see Bancaud and Talairach original papers, or Kahane et al. (2006) for modern SEEG practice]
- Study: Graph theory fundamentals — vertex, edge, adjacency matrix, degree, clustering coefficient, path length, betweenness centrality. Bullmore and Sporns (2009, Nature Reviews Neuroscience — "Complex brain networks") is a standard reference.
- Read: Bartolomei F, Chauvel P, Wendling F. (2008). Epileptogenicity of brain structures in human temporal lobe epilepsy: a quantified study from intracerebral EEG. Brain. For context on how SEEG contact-level analysis informs network-level understanding of epilepsy.
- Read: Zijlmans M et al. (2012). High-frequency oscillations as a new biomarker in epilepsy. Annals of Neurology. [CITATION NEEDED: verify journal and year] For HFO analysis context in the cluster framework.
- Read: Nunez PL & Srinivasan R. (2006). Electric Fields of the Brain: The Neurophysics of EEG. 2nd ed. Oxford University Press. For EEG forward problem, volume conduction, and spatial filtering foundations.
- Practice: Define clusters on a 64-channel EEG auditory ERP dataset; extract cluster means; compare the cluster mean time series against individual channel time series to directly observe focal signal dilution by cluster averaging.
- Practice: For SEEG datasets, compare cluster means at progressively increasing cluster sizes (N=1, 2, 4, 8 contacts) on a recording containing an interictal spike to observe the attenuation factor empirically.

---

## Glossary Contributions

New terms for master glossary (to be merged into `docs/glossary/master-glossary.md`):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Channel cluster | signal | A named group of one or more EEG/MEG/SEEG electrode contacts whose time series are aggregated by a function (default: arithmetic mean) into a single representative signal. Brainstorm's sensor-space analogue of a source-space Scout. | Scout, spatial averaging, cluster function, dimensionality reduction | beginner |
| Cluster function | algorithm | The mathematical operation applied sample-by-sample across the N channels of a cluster to produce a single time series. Default is arithmetic mean; alternatives may include RMS, median, or PCA first component. | cluster mean, spatial filter, aggregation | intermediate |
| Spatial averaging | algorithm | The arithmetic mean of N simultaneously sampled electrode signals at each time point. Equivalent to a spatial low-pass filter: attenuates focal (single-electrode) signals by 1/N and preserves spatially coherent (multi-electrode) signals at full amplitude. SNR benefit for distributed signals: sqrt(N). | cluster mean, spatial filter, SNR | intermediate |
| Volume conduction | signal | The passive spread of electrical potential through conductive head tissues (brain, CSF, skull, scalp). In scalp EEG, skull resistivity (~0.01 S/m) is approximately 30x lower than brain (~0.33 S/m), causing each electrode to record a spatially blurred mixture of signals from multiple distant sources. Makes scalp EEG clusters anatomically imprecise. | BEM, skull conductivity, spatial blurring, dipole | intermediate |
| Dimensionality reduction (sensor) | algorithm | The reduction of a high-dimensional sensor array [N_ch x N_t] to a lower-dimensional cluster matrix [N_cl x N_t] by spatial averaging. Reduces multiple-comparisons burden for pairwise connectivity: N_ch*(N_ch-1)/2 pairs reduced to N_cl*(N_cl-1)/2 pairs. | cluster, matrix file, connectivity, statistical power | intermediate |
| Matrix file (Brainstorm) | format | A Brainstorm database file format (.mat) storing extracted time series data as a [N_rows x N_timepoints] array without the full sensor-type metadata of EEG/MEG recording files. Used to store extracted cluster signals, ICA components, or custom-computed features. | channel file, cluster extraction, process pipeline | beginner |
| db_set_clusters | software | A MATLAB function in Brainstorm for programmatically adding, copying, or removing cluster definitions from channel files. Signature: db_set_clusters(ChannelFile, target, sClusters). Enables fully automated cluster management without GUI interaction. | channel file, iStudy, batch pipeline, sClusters | advanced |
| Seizure onset zone (SOZ) | clinical | The region of cortex from which seizures are generated, defined by the earliest sustained electrographic changes in intracranial recordings. In SEEG analysis, contacts within the SOZ are typically grouped into a dedicated cluster for comparison with propagation zone clusters. All SOZ delineation for clinical purposes requires qualified epileptologists. | epileptogenic zone, SEEG, propagation zone, EI | intermediate |
| Epileptogenicity index (EI) | algorithm | A signal-processing measure developed by Bartolomei et al. quantifying the involvement of each SEEG electrode contact in seizure onset, based on the ratio of high-frequency energy during seizure onset versus baseline. Interpreted at the cluster (anatomical) level to identify epileptogenic networks. Investigational only. | SEEG, seizure onset zone, high-frequency oscillations, connectivity | advanced |
| High-frequency oscillations (HFOs) | signal | Transient oscillatory events in intracranial EEG recordings above the conventional EEG frequency range: ripples (80–250 Hz) and fast ripples (250–500 Hz). Research associates HFO rates with the epileptogenic zone. Cluster averaging can dilute HFO signals from focal contacts; single-contact clusters are preferred for HFO analysis. | ripples, fast ripples, epileptogenic zone, SEEG | advanced |
| Imaginary coherence (ImCoh) | connectivity | The imaginary part of the complex coherence between two signals: Im(S_AB(f)) / sqrt(S_AA(f) * S_BB(f)). Insensitive to zero-lag (instantaneous) interactions, which are the hallmark of volume conduction and reference contamination. Used for volume-conduction-robust inter-cluster functional connectivity in scalp EEG. | coherence, volume conduction, wPLI, cross-spectral density | advanced |
| Weighted phase lag index (wPLI) | connectivity | A phase-based connectivity measure: |E[|Im(C_xy)| * sign(Im(C_xy))]| / E[|Im(C_xy)|]. Discards zero-lag interactions and weights by the magnitude of the imaginary part of the cross-spectrum, reducing sensitivity to noise at small phase lags. Less biased than PLI for finite sample sizes. Appropriate for inter-cluster phase connectivity in scalp EEG. | PLI, imaginary coherence, volume conduction, phase | advanced |
| CT-MRI coregistration | anatomy | Rigid-body (6 DOF) registration of a post-implantation CT scan to a pre-surgical MRI to localize SEEG electrode contacts within brain anatomy. Achieves ~1 mm accuracy under optimal conditions; errors of 2–4 mm can shift contacts' apparent anatomical labels. Provides the anatomical basis for SEEG cluster definitions. | SEEG, rigid-body registration, contact localization, FreeSurfer | intermediate |
| Engel classification | clinical | A surgical outcome scale for epilepsy: Class I = seizure freedom; Class II = worthwhile improvement; Class III = doubtful improvement; Class IV = no worthwhile improvement. Used as the primary outcome measure in epilepsy surgery research. Engel J Jr (1987) defined the original scale. [CITATION NEEDED: Engel 1987 original citation] | ILAE outcome scale, surgical outcome, drug-resistant epilepsy | beginner |
| Drug-resistant epilepsy (DRE) | clinical | Epilepsy defined (ILAE 2010, Kwan et al.) as failure of adequate trials of two tolerated, appropriately chosen antiseizure drug schedules to achieve sustained seizure freedom. Affects approximately 30% of people with epilepsy and is the primary indication for pre-surgical evaluation including SEEG. | ILAE 2010, antiseizure medication, pre-surgical evaluation, SEEG | beginner |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 19 — ChannelClusters](https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters)_
