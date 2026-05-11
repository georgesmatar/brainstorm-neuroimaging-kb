# Technical Companion: Tutorial 23 — Scouts

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Tutorial 22 (Source Estimation), Tutorial 3 (Explore Anatomy), Tutorial 2 (Import Anatomy), linear algebra (eigendecomposition), cortical surface topology
> **Source:** [Brainstorm Tutorial 23 — Scouts](https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts)
> **Medical disclaimer:** Research and education only. Not medical advice.

---

## Overview

Tutorial 23 addresses the dimensionality reduction problem that bridges cortical source estimation and
network analysis: how to convert a high-dimensional source map spanning ~15,000 cortical vertices into
a tractable set of anatomically anchored, interpretable time series. Scouts are Brainstorm's ROI
(region of interest) construct — structured sets of vertices on the cortical surface mesh, each
associated with an aggregation function that collapses the vertex ensemble into a representative signal.
At a deeper level, scouts instantiate the node set of a functional brain graph. Every downstream
connectivity metric — coherence, phase-locking value, Granger causality, amplitude envelope correlation
— operates on the time series that scouts produce, making scout definition one of the most
consequential methodological choices in any source-space connectivity analysis. The tutorial also
introduces atlas management: importing, organizing, subdividing, and projecting standardized
cortical parcellations (FreeSurfer Desikan-Killiany, Destrieux) that enable reproducible, cross-subject
network analysis. The sign flip mechanism, geodesic growth algorithm, and PCA aggregation function are
the three technical pillars that determine signal quality in the extracted time series. Understanding
each — their mathematical basis, their assumptions, and the conditions under which they fail — is
essential for defensible use of scouts in epilepsy network research.

---

## Mathematical Foundations

### Scout Aggregation Functions

**The problem:** A scout containing N vertices yields an N × T data matrix X (vertices × time samples).
Connectivity estimators expect a scalar time series per node. Eight aggregation functions reduce X to
a 1 × T vector with different statistical and signal-processing properties.

#### Mean Function

**Mathematical formulation:**
```
x_mean(t) = (1/N) * sum_{i=1}^{N} x_i(t)
```

| Variable | Definition | Units/Range |
|---|---|---|
| x_mean(t) | Aggregate scout signal at time t | Same units as source estimate (e.g., Am, Z-score) |
| x_i(t) | Source signal at vertex i at time t | Same units as source estimate |
| N | Number of vertices in the scout | Integer ≥ 1 |
| t | Time sample index | ms |

**Derivation sketch:** Arithmetic mean of the N vertex signals at each time step independently. No
cross-time information is used. Linearity means that x_mean preserves the mean spatial pattern of
the source field at each instant.

**Interpretation:** Mean works correctly only when all vertices have consistent sign conventions. In
a constrained dipole model, vertices on opposite walls of a sulcus have antiparallel surface normals
and therefore carry signals of opposite polarity for the same underlying neural source. Raw mean then
partially or completely cancels the signal. Sign flip (see below) must precede mean aggregation for
scouts spanning sulci.

#### PCA Function

**Mathematical formulation:**
```
Covariance matrix:     C = X * X^T  (N x N, vertices x vertices)
Eigendecomposition:    C * u_1 = lambda_1 * u_1
Scout time series:     x_PCA(t) = u_1^T * x(t)
Sign convention:       s = sign(u_1[argmax(abs(u_1))])
Output:                x_PCA_signed(t) = s * x_PCA(t)
```

| Variable | Definition | Units/Range |
|---|---|---|
| C | Spatial covariance matrix of scout vertices | Squared source units |
| u_1 | First eigenvector (principal spatial mode) | Dimensionless, unit length |
| lambda_1 | First eigenvalue (variance explained) | Squared source units |
| x_PCA(t) | First principal component time series | Same units as source estimate |
| s | Sign correction scalar derived from highest-loading vertex | {-1, +1} |

**Derivation sketch:** PCA finds the unit vector u_1 in vertex space that maximizes the projection
variance var(u_1^T X). This is equivalent to the eigenvector associated with the largest eigenvalue
of the spatial covariance matrix C = X X^T. The sign of u_1 is mathematically arbitrary (u_1 and
-u_1 explain equal variance), so Brainstorm resolves the ambiguity by matching the sign of the
dominant vertex (highest absolute loading). The fraction of total variance explained by the first
PC equals lambda_1 / sum(lambda_k), a useful quality diagnostic.

**Interpretation:** PCA extracts the dominant mode of synchronized activity within the scout. It
is more robust than Mean to sign inconsistency because it finds the weighted spatial combination
that maximizes explained variance, effectively handling mixed-sign vertices by differentially
weighting them. When the first PC explains less than approximately 60–70% of total scout variance,
the scout likely contains multiple functionally distinct processes, and PCA captures only the
dominant one.

#### Power and RMS Functions

**Mathematical formulation:**
```
Power(t) = (1/N) * sum_{i=1}^{N} x_i(t)^2
RMS(t)   = sqrt((1/N) * sum_{i=1}^{N} x_i(t)^2)
```

| Variable | Definition | Units/Range |
|---|---|---|
| Power(t) | Mean squared amplitude across vertices at time t | Squared source units |
| RMS(t) | Root mean squared amplitude across vertices at time t | Same units as source estimate |

**Interpretation:** Both are sign-invariant (always non-negative) and capture the energy of the
source ensemble regardless of dipole polarity. Appropriate for amplitude envelope correlation (AEC)
and high-frequency oscillation (HFO) band power analysis. Not suitable for phase-based connectivity
measures (PLV, imaginary coherence, Granger causality) because phase information is discarded.

#### Max Function

**Mathematical formulation:**
```
i*(t) = argmax_i |x_i(t)|
x_max(t) = sign(x_{i*(t)}(t)) * max_i |x_i(t)|
```

**Interpretation:** Returns the vertex with the largest absolute amplitude at each time step,
preserving its sign. The "winner" vertex can change from sample to sample, making the Max
function temporally unstable — the extracted signal does not represent a fixed spatial location
but a moving maximum across the region. This instability is generally unsuitable for connectivity
analysis.

---

### Sign Flip Algorithm

**The problem:** In a constrained dipole source model, vertices on opposing walls of a sulcus have
antiparallel surface normals. Sources on both walls activated simultaneously carry opposite-polarity
signals in the source model, even though the underlying neural current flows in the same direction.
Mean aggregation without correction partially cancels these contributions.

**Mathematical formulation:**
```
Dominant orientation:    d = (1/N) * sum_{i=1}^{N} n_i / |n_i|
Flip criterion:          flip_i = 1 if dot(n_i, d) < 0, else 0
Corrected signal:        x_i_corrected(t) = (-1)^{flip_i} * x_i(t)
Corrected mean:          x_flipped_mean(t) = (1/N) * sum_i x_i_corrected(t)
```

| Variable | Definition | Units/Range |
|---|---|---|
| n_i | Surface normal unit vector at vertex i | Dimensionless, 3D unit vector |
| d | Dominant orientation (mean of unit normals) | Dimensionless, 3D vector |
| flip_i | Binary flip indicator for vertex i | {0, 1} |
| dot(n_i, d) | Projection of vertex normal onto dominant direction | [-1, +1] |

**Derivation sketch:** The dominant orientation d is the centroid of the unit normal vectors
across all N scout vertices. Any vertex whose normal projects negatively onto d is considered
antiparallel to the dominant orientation and has its source value sign-inverted before
aggregation. This is a heuristic based on the assumption that the scout has a single dominant
orientation — valid for small scouts on a single gyral wall, increasingly approximate for large
scouts spanning multiple folds where the orientation distribution is multimodal.

**Interpretation:** Sign flip should be applied before Mean aggregation whenever a scout spans
sulcal geometry. The number of flipped vertices (logged by Brainstorm) is a diagnostic of sulcal
complexity: more than approximately 30% flipped vertices indicates the scout spans a deep sulcus
and the single dominant orientation assumption may be unreliable.

**Impact on connectivity measures by type:**

| Connectivity Measure | Effect of Missing Sign Flip |
|---|---|
| Magnitude-squared coherence | Minimal (phase-invariant metric) |
| Imaginary coherence | Severe — sign error inverts imaginary part, reversing apparent phase relationship |
| Phase-locking value (PLV) | Severe — sign flip of π radians yields completely erroneous PLV |
| Phase-lag index (PLI) / wPLI | Severe — as PLV |
| Granger causality / PDC | Severe — directional coefficients are sign-sensitive |
| AEC / Power correlation | Negligible — power is sign-invariant |

---

### Geodesic Growth Algorithm

**The problem:** Scout growth must expand along the cortical surface topology, not through the
white matter, to ensure that added vertices belong to the same gyral structure as the seed.

**Mathematical formulation:**
```
Geodesic distance: d_geo(v_i, v_j) = min path length along mesh edges from v_i to v_j
Growth step:       add vertex v* = argmin_{v not in S} d_geo(v, S)
                   where d_geo(v, S) = min_{u in S} d_geo(v, u)
Constrained growth: add v* only if amplitude(v*, t*) >= threshold * max_amplitude(t*)
```

| Variable | Definition | Units/Range |
|---|---|---|
| d_geo(v_i, v_j) | Geodesic distance between vertices along mesh surface | mm |
| S | Current scout vertex set | Set of vertex indices |
| v* | Next vertex to add (minimum geodesic distance to S) | Vertex index |
| threshold | Amplitude fraction threshold for constrained growth | [0, 1] |
| t* | Time point at which constrained growth is evaluated | ms |

**Interpretation:** Geodesic distance is always ≥ Euclidean distance; the two can differ
substantially for vertices on opposing walls of a deep sulcus, which are close in Euclidean
space but separated by a long path along the surface. This ensures that unconstrained growth
follows the gyral sheet. Amplitude-constrained growth additionally requires that the candidate
vertex exceeds a fraction of the peak source amplitude, adapting scout shape to the functional
activation pattern at the chosen time point.

---

### ROI-to-ROI Connectivity Matrix

**The problem:** With N scouts representing brain network nodes, functional connectivity between
all pairs must be organized into a matrix structure for network analysis.

**Mathematical formulation:**
```
Node set:              V = {scout_1, scout_2, ..., scout_N}
Connectivity matrix:   C[i,j] = f(x_i(t), x_j(t))   for all i ≠ j
Undirected:            C is symmetric, C[i,j] = C[j,i]
Directed:              C may be asymmetric; C[i,j] ≠ C[j,i] (Granger, PDC)
Number of edges:       N*(N-1)/2 for undirected; N*(N-1) for directed
```

| Variable | Definition | Units/Range |
|---|---|---|
| C[i,j] | Connectivity weight between scouts i and j | Depends on measure (0-1 for normalized metrics) |
| f(·,·) | Connectivity estimator function | Coherence, PLV, Granger, AEC, etc. |
| x_i(t) | Scout i aggregate time series | Source amplitude units |
| N | Number of scouts | Integer ≥ 2 |

**Interpretation:** For a 68-parcel atlas, the upper triangle of C contains 68*67/2 = 2,278 edges,
requiring multiple-comparison correction at the statistical testing stage. Graph-theoretic properties
(degree, betweenness centrality, clustering coefficient, path length) are computed from the
thresholded adjacency matrix derived from C.

---

## Signal Processing and Neuroimaging Concepts

### Scout Aggregation Function Selection

**What it is:** The mathematical operation that reduces the N × T vertex time series matrix
within a scout to a 1 × T representative signal.

**Why Brainstorm does it this way:** Each aggregation function makes different assumptions about
signal structure, and no single function is optimal for all applications. Brainstorm exposes
all options to allow methodologically informed choice rather than imposing a single default.

**Key parameters and their effect:**

- **Mean:** Most transparent, minimum computational cost. Valid only after sign flip for sulcal scouts.
  Sensitive to noise in individual vertices because all vertices weighted equally.
- **PCA:** Optimal for capturing dominant synchronized mode. Variance-explained diagnostic
  available. Sign-ambiguous — resolved by dominant-vertex convention. Preferred for connectivity analysis.
- **Power/RMS:** Always non-negative; discard phase. Use for amplitude-envelope correlation (AEC)
  and HFO energy analysis. Incompatible with phase-based connectivity.
- **Max:** Temporally unstable. Appropriate only for visualizing the peak vertex location over time.
- **All:** Returns full matrix; incompatible with scalar connectivity estimators. Use only for
  multivariate methods or diagnostic purposes.

**Edge cases:**

- If a scout has only one vertex, all functions (except All) return identical results.
- If all vertices within a scout are perfectly correlated with identical amplitudes, Mean and PCA
  produce identical results.
- For unconstrained source models (three orientations per vertex), PCA is computed independently
  on each orientation or on the vector norm, depending on Brainstorm version and settings.
  [UNCERTAIN: exact implementation for unconstrained PCA scout; verify in current Brainstorm release]

**Important pipeline behavior:** The scout function configured in the Scout panel GUI is used only
for interactive display and extraction. When running batch processes through the Process tab,
the pipeline's own scout function parameter overrides any per-scout setting. Failing to configure
the pipeline parameter independently is a common source of methodological inconsistency.

---

### Atlas Parcellation Systems

**What it is:** A standardized partition of the cortical surface into non-overlapping named regions
(parcels), providing a reproducible node set for group-level connectivity analysis.

**Desikan-Killiany Atlas (DK40):**
Desikan et al. (2006). An automated labeling system for subdividing the human cerebral cortex on MRI
scans into gyral based regions of interest. NeuroImage. 31(3):968-980.
- 34 parcels per hemisphere (68 total); gyral-level granularity
- Stored in FreeSurfer as `lh/rh.aparc.annot`
- Key epilepsy-relevant parcels: entorhinal, parahippocampal, fusiform, superiortemporal,
  transversetemporal (Heschl's gyrus), parsopercularis, parstriangularis, precentral

**Destrieux Atlas (a2009s):**
Destrieux et al. (2010). Automatic parcellation of human cortical gyri and sulci using standard
anatomical nomenclature. NeuroImage. 53(1):1-15.
- 74 parcels per hemisphere (148 total); separates gyri and sulci as distinct labels
- Stored in FreeSurfer as `lh/rh.aparc.a2009s.annot`
- Preferred for FCD analysis (sulcal parcels explicitly named) and auditory subregion analysis

**Key parameters and their effect:**

- **Parcel count (granularity):** Coarser (DK40: 68) → higher SNR per node, less spatial resolution;
  finer (Destrieux: 148) → better anatomy, lower SNR, heavier multiple-comparison burden
- **Downsampling accuracy:** FreeSurfer annotation labels are mapped onto Brainstorm's lower-density
  mesh by nearest-neighbor assignment; small parcels may lose or gain vertices; visual inspection
  required after import
- **Surface registration quality:** Atlas accuracy degrades with cortical atrophy, lesions,
  post-surgical anatomy, or unusual sulcal morphology; individual verification is mandatory
  for epilepsy patients with structural abnormalities

**Edge cases:**

- Small Destrieux parcels (e.g., transversetemporal gyrus) may have zero vertices after downsampling
  in subjects with unusual Heschl's gyrus morphology
- Reserved atlas names in Brainstorm ("User scouts", "Structures", "Source model") must not be
  overwritten during atlas import
- [VERSION - VERIFY CURRENT RELEASE] FreeSurfer annotation file naming conventions vary between
  versions 5.x, 6.x, and 7.x; all subjects in a study should use the same FreeSurfer version

---

### Cortical Surface Topology and Geodesic Geometry

**What it is:** The cortical surface is a 2D manifold (sheet) embedded in 3D space, folded into
gyri and sulci. Its topology determines both scout growth behavior and the sign-flip problem.

**Why it matters for scouts:**
- Geodesic distance on the surface can be substantially larger than Euclidean (3D) distance,
  particularly for vertices on opposing sulcal walls. Scout growth based on geodesic distance
  correctly respects the cortical folding topology.
- Surface normals (perpendicular vectors at each vertex) are used both for constrained dipole
  orientation in source models and for the sign-flip dominant orientation computation.
  Surface reconstruction errors propagate to incorrect normals and incorrect sign flip assignments.
- The displayed surface in Brainstorm can be visually smoothed (tutorial recommends 70%
  smoothing for visualization), but vertex coordinates used for source computation remain
  on the unsmoothed mesh. A seed placed visually on the smoothed surface corresponds to
  the nearest underlying mesh vertex, which may not be at the visually apparent peak.

---

### dSPM Z-Score Trial-Count Dependence

**What it is:** Dynamic Statistical Parametric Mapping (dSPM) normalizes source amplitude estimates
by a noise-equivalent source amplitude derived from the noise covariance. Because averaging reduces
noise by 1/sqrt(N_trials), dSPM Z-scores scale with the square root of the number of averaged trials.

**Mathematical formulation:**
```
dSPM_Z = MNE_amplitude / noise_equivalent_source_amplitude
noise_equivalent_source_amplitude proportional to 1/sqrt(N_trials)
Therefore: dSPM_Z proportional to sqrt(N_trials)
```

**Consequence for scout comparison:** A scout extracted from a standard condition average (e.g.,
1000 trials) will have systematically higher Z-scores than the same scout extracted from a deviant
condition average (e.g., 100 trials), even if the true neural response is identical. Comparing
dSPM Z-score scout amplitudes across conditions with unequal trial counts is methodologically invalid
without explicit trial-count normalization. This issue is especially acute in epilepsy research,
where ictal epochs are far fewer than interictal epochs.

---

## Brainstorm Implementation Details

**Scout storage in .mat surface files:**
Scouts are stored within the cortical surface `.mat` file (not in source result files) in a field
called `Atlas`, which is a MATLAB struct array. Each element of `Atlas` represents one named atlas
(e.g., "User scouts", "Desikan-Killiany") and contains:

- `Atlas.Name` — atlas name string (reserved: "User scouts", "Structures", "Source model")
- `Atlas.Scouts` — array of scout structures, each with:
  - `Vertices` — array of vertex indices (1-based) into the surface mesh
  - `Seed` — single index of the seed vertex (most representative vertex)
  - `Color` — RGB triplet for display
  - `Label` — text name for the scout
  - `Function` — string encoding the aggregation function ("Mean", "PCA", etc.)
  - `Region` — hierarchical anatomical code in HLxxx format (H: hemisphere L/R/U; L: lobe F/PF/C/P/T/O/L/U; xxx: optional sub-region)

**HLxxx region encoding:**
This Brainstorm-specific code system encodes anatomical location hierarchically. For example:
- `LTT` = Left hemisphere, Temporal lobe, Transverse temporal (Heschl's gyrus)
- `LFO` = Left hemisphere, Frontal lobe, Opercular (pars opercularis of IFG)
- `LCC` = Left hemisphere, Central (motor/sensory), Central sulcus

**Pipeline scout function override:**
When connectivity or time-frequency processes are run from the Process tab, the `Function` field
stored in each scout structure is ignored. The pipeline has its own scout function parameter that
must be configured separately. This is a deliberate design choice in Brainstorm for batch processing
uniformity, but it frequently causes inconsistencies when users set the function interactively
and forget to replicate the setting in the pipeline.

**Absolute vs. relative display mode:**
- Absolute mode: `abs(ScoutFunc(sources))` for constrained models;
  `sqrt(Sx² + Sy² + Sz²)` for unconstrained (where Sx, Sy, Sz are per-orientation PCA/Mean results)
- Relative mode: returns signed scout function output
- This toggle affects only interactive display and extraction, not saved result files or pipeline output

**Atlas import workflow:** FreeSurfer parcellation annotations are read from the `label/` subdirectory
during subject anatomy import. Brainstorm performs nearest-neighbor resampling of parcel labels from
the high-density FreeSurfer mesh (~150,000 vertices/hemisphere) to the downsampled source estimation
mesh (~15,000 vertices/hemisphere by default). Small parcels are most susceptible to resampling
distortion.

---

## Limitations and Assumptions

### Scout Placement and Growth

| Assumption | What it means | When it breaks |
|---|---|---|
| Seed vertex approximates true generator | The surface vertex closest to a user click corresponds to the neural source of interest | Deep generators (hippocampus, insula) produce surface source maps displaced from the true anatomy; geodesic growth may miss the generator entirely |
| 20-vertex target size is appropriate | Scout covers ~1–2 cm² of cortical surface at sufficient SNR | Fine gyri (Heschl's gyrus) are over-represented by 20 vertices; large gyri (precentral) are under-represented; inconsistent regional specificity |
| Functional peak corresponds to true generator | Peak source amplitude at chosen time point reflects the generator's location | Minimum-norm estimates have smooth point spread functions; the peak of the blur may be displaced from the true source, especially for deep generators |
| Unconstrained growth respects anatomy | Geodesic growth stays within the intended anatomical region | Without amplitude thresholding, growth crosses sulcal boundaries into adjacent regions with different functional roles |

### Sign Flip Algorithm

| Assumption | What it means | When it breaks |
|---|---|---|
| Single dominant orientation exists | All scout vertices share an approximately common surface normal direction | Scouts spanning multiple gyral folds have multimodal orientation distributions; dominant orientation is not representative |
| Surface normals are geometrically accurate | FreeSurfer mesh normals correctly reflect the true cortical surface orientation | Topology errors, thin cortex, large vessels, post-surgical anatomy, or WM lesions produce inaccurate normals that propagate to incorrect flip decisions |
| Sign flip fully resolves cancellation | After flip, Mean aggregation faithfully represents regional activity | Large scouts with complex folding (>30% vertices flipped) may have residual phase mixing even after flip; PCA is more robust in these cases |

### PCA Aggregation

| Assumption | What it means | When it breaks |
|---|---|---|
| First PC captures the relevant signal | The dominant mode of variance across time corresponds to the neural process of interest | In HFO analysis, low-amplitude fast oscillations may be dominated by high-amplitude slow waves; first PC captures slow waves, not HFOs |
| First PC explains most scout variance | The scout contains one coherent functional process | If first PC explains <60% of variance, the scout is likely functionally heterogeneous |
| PCA sign convention is consistent | The dominant-vertex sign rule produces a biologically meaningful sign | In subjects with unusual sulcal anatomy, the dominant vertex may change across epochs, creating sign inconsistency across time windows |

### Atlas-Based Scouts

| Assumption | What it means | When it breaks |
|---|---|---|
| Atlas labels correspond to intended anatomy | Desikan-Killiany / Destrieux parcels land on the correct gyri after registration | Cortical atrophy, resection cavities, tumors, or malformations of cortical development displace sulcal patterns relative to the atlas template |
| Cross-subject atlas projection is accurate | Scouts projected from a template to an individual (or vice versa) land on corresponding anatomy | Inter-subject sulcal variability is highest in temporal, frontal, and insular regions — precisely the regions most relevant to epilepsy network analysis |
| FreeSurfer version consistency | Parcellation boundaries are stable across FreeSurfer versions | Mixing subjects processed with FreeSurfer 5.x, 6.x, and 7.x introduces systematic boundary differences in group studies |

**What to do when assumptions break:**
- For complex sulcal geometry: subdivide large scouts into sub-scouts confined to individual gyral
  walls; use PCA instead of Mean; inspect the number of sign-flipped vertices in the Brainstorm log
- For atlas failure in lesional anatomy: manually verify each atlas-imported scout vertex set against
  the patient's MRI using "Edit in MRI" in the Scout menu; consider excluding parcels that overlap
  with lesions or resection cavities
- For heterogeneous scouts (low first PC variance explained): reduce scout size; split into
  sub-scouts; or replace with Destrieux atlas parcels that finer-resolve the region
- For trial-count-dependent dSPM comparison: normalize all conditions to the same trial count
  before computing source estimates, or use an absolute source metric (MNE in Am) instead of
  a Z-score metric (dSPM)

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Manual seed-based scout (Brainstorm) | Flexible, hypothesis-driven, can target specific activation peaks | Operator-dependent; not reproducible across analysts; unsuitable for group studies | Single-subject pilot analysis; well-defined anatomical hypotheses guided by clinical data |
| Atlas-based scout (Desikan-Killiany, DK40) | Reproducible, cross-subject comparable, widely published | Coarse spatial resolution (68 regions); parcels may span multiple functional areas; temporal lobe parcels miss mesial structures | Group-level connectivity studies; cross-study comparisons; first-pass whole-brain network analysis |
| Atlas-based scout (Destrieux) | Fine-grained; sulci explicitly named; better FCD localization | More parcels → lower SNR per node; heavier multiple-comparison burden; small parcels vulnerable to registration errors | Sulcal epileptogenic zones; detailed auditory cortex analysis; when sulcal/gyral distinction matters |
| Functional parcellation (Schaefer/Yeo, etc.) | Aligned with fMRI-defined functional networks; enables task-rest comparison | Not natively available in Brainstorm tutorial workflow; requires external import; based on healthy group averages | Comparison of EEG/MEG functional connectivity with resting-state fMRI network structure |
| Volume ROI (source grid voxels) | Captures subcortical structures (hippocampus, thalamus, basal ganglia) | Not surface-based; requires volume source model; cannot use cortical surface scouts | Deep structure analysis; temporal lobe mesial structures inaccessible from cortical surface scouts |
| SEEG contact grouping (SEEG analysis) | High SNR; direct neural recording without source model | Spatially undersampled; only available in SEEG patients; no full-brain coverage | When SEEG is available and electrode contacts are in the region of interest |

---

## Epilepsy Research Applications

### Scout Placement as Epileptic Network Node Definition

In epilepsy source imaging research, scouts at the suspected seizure onset zone (SOZ), early
propagation regions, and control (non-epileptic) regions define the nodes of an epileptic network
graph. The placement rationale mirrors the clinical SEEG implantation hypothesis: which anatomical
regions need to be sampled to characterize the network?

For temporal lobe epilepsy, node sets typically include parahippocampal cortex, entorhinal cortex,
anterior temporal neocortex, temporal pole, insula, and orbitofrontal cortex. The Desikan-Killiany
atlas provides appropriate parcels for all of these regions (entorhinal, parahippocampal, fusiform,
temporalpole, superiortemporal) except the hippocampus and amygdala, which are subcortical and
require volume-source or manual scouts.

[CITATION NEEDED: Bartolomei et al. TLE network SEEG characterization studies, Marseille group]

### PCA Scouts for Interictal Spike Extraction

The PCA scout function is preferred over Mean for spike analysis because interictal discharges
generate spatially coherent dipole fields within the irritative zone. The first PC captures this
coherent mode with higher SNR than vertex-wise averaging. For amplitude quantification in research
contexts, the first PC time series can be examined for spike peaks and characterized by
amplitude, duration, and inter-spike interval. Mean(norm) or RMS functions are appropriate when
spike polarity is not of interest and only energy is needed (e.g., for high-frequency oscillation
band analysis).

[CITATION NEEDED: comparative study of scout function performance for interictal spike analysis]

### Sign Flip and Bottom-of-Sulcus Focal Cortical Dysplasia

FCD Type IIb (focal cortical dysplasia with balloon cells) preferentially involves the fundus
of named sulci — the so-called "bottom-of-sulcus dysplasia" morphology. Scouts placed over
such lesions span opposing sulcal walls with antiparallel normals. Sign flip correction is
mandatory for accurate spike amplitude extraction from these scouts. Failure to apply sign flip
in this context can produce spuriously low amplitude estimates for the dysplastic node, which
may cause it to appear as a weakly connected outlier rather than the network hub it is.

[CITATION NEEDED: FCD type IIb source imaging and sign flip methodology]

### Atlas-Based Network Analysis in Drug-Resistant Epilepsy Research

Research investigating biomarkers for drug-resistant epilepsy (DRE) has employed atlas-based
scout connectivity analysis with the hypothesis that abnormal network hub structure distinguishes
DRE patients from drug-responsive patients. Studies have used Desikan-Killiany atlas scouts to
compute directed connectivity (Granger causality, PDC) matrices and identify nodes with elevated
betweenness centrality as candidate SOZ hubs.

[CITATION NEEDED: Khambhati et al. or similar DRE network hub research]

Drug resistance is defined by ILAE 2010 clinical criteria (failure of two adequate antiseizure
drug trials) and not by any network metric. Atlas-based connectivity analysis as a DRE biomarker
is investigational. Research and education only. Not medical advice.

### Language Network Scouts in Presurgical Lateralization Research

The left inferior frontal gyrus (IFGL, pars opercularis / Broca's area, Brodmann area 44)
is a key node in the language network. Scout-based connectivity between IFGL and bilateral
temporal cortex has been investigated as a research marker for language lateralization,
which is a critical question in presurgical evaluation for left temporal lobe epilepsy.

[CITATION NEEDED: MEG/EEG source connectivity for language lateralization in TLE]

Language lateralization determinations for clinical surgical planning require validated methods
(Wada test, task-based fMRI) performed by qualified teams and cannot be based on scout
connectivity analysis alone. Research and education only. Not medical advice.

### Sign Flip for Superior Temporal Sulcus Auditory Scouts

Heschl's gyrus, the anatomical substrate of primary auditory cortex, is buried in the lateral
sulcus (Sylvian fissure). Its dorsal (planum temporale-facing) and lateral surfaces have
different normal orientations. Scouts placed on the superior temporal plane that include both
Heschl's gyrus and the adjacent planum temporale span opposing sulcal geometry. Sign flip
is required for accurate extraction of the M100/N100 auditory evoked response from A1
scouts, particularly when using Mean aggregation.

---

## Connectivity Analysis Integration

Scouts are the prerequisite for all ROI-based connectivity analysis in Brainstorm. The pipeline
from scouts to connectivity metrics has the following architecture:

1. **Node definition (Tutorial 23):** Define scout set V from atlas or manual placement; choose
   aggregation function; apply sign flip
2. **Time-frequency analysis (Tutorial 24):** Extract broadband or narrow-band scout time series;
   compute frequency-specific representations (Hilbert envelope, Fourier transforms)
3. **Connectivity estimation (downstream tutorials):** Compute pairwise C[i,j] for all scout pairs:
   - Coherence: |cross-spectrum(x_i, x_j)|² / (PSD(x_i) * PSD(x_j))
   - PLV: |(1/T) * sum_t exp(i * (phi_i(t) - phi_j(t)))|
   - AEC: correlation(envelope(x_i), envelope(x_j))
   - Granger/PDC: multivariate autoregressive model coefficient directionality
4. **Network construction:** Threshold C to adjacency matrix A; compute graph metrics
5. **Visualization and interpretation:** Overlay graph metrics on atlas surface

**Critical interface between Tutorial 23 and downstream connectivity:**

The choice of scout aggregation function (Step 2) directly propagates to connectivity estimate
quality. The compatibility matrix (repeated below for reference):

| Scout Function | Coherence | PLV/wPLI | Granger/PDC | AEC | Recommended for |
|---|---|---|---|---|---|
| Mean (post sign flip) | Yes | Yes | Yes | Suboptimal | General evoked response analysis |
| PCA | Recommended | Recommended | Recommended | Yes | Most connectivity analyses |
| RMS | No | No | No | Yes | HFO band energy correlation |
| Power | No | No | No | Yes | HFO band energy correlation |
| All | Multivariate only | No | Multivariate | No | Diagnostic or multivariate methods |

**Source leakage and connectivity artifacts:**
Source-space connectivity substantially reduces volume conduction artifacts compared to sensor-space
analysis, but it does not eliminate all artificial correlations. Spatial leakage from the inverse
solution can inflate connectivity between scouts closer than approximately 2 cm. Zero-lag
connectivity measures (coherence, PLV) remain vulnerable; lagged measures (imaginary coherence,
wPLI, lagged coherence index) are more robust. For bilateral homolog scouts (A1L/A1R), imaginary
coherence or wPLI should be preferred over magnitude-squared coherence to minimize zero-lag
contamination from common sources.

**Functional-structural connectivity coupling:**
When scouts are defined using the same atlas as tractography endpoints (e.g., Desikan-Killiany),
the functional connectivity matrix C_func can be directly correlated with the structural
connectivity matrix SC derived from DTI tractography streamline counts between parcels.
This functional-structural correlation quantifies how well white matter architecture predicts
functional coupling — a comparison that requires scouts defined on a common atlas.

[CITATION NEEDED: functional-structural connectivity correlation in healthy adults, estimated range 0.3–0.6]

---

## Learning Path

**To understand this more deeply:**

- Study: Dimensionality reduction methods — PCA, SVD, ICA — with application to neuroimaging data
- Study: Cortical surface topology and FreeSurfer recon-all pipeline outputs (white matter surface,
  pial surface, surface normals, parcellation annotation files)
- Study: Graph theory fundamentals — nodes, edges, weighted adjacency matrices, degree, betweenness
  centrality, clustering coefficient, path length, small-world index
- Read: Desikan et al. (2006). An automated labeling system for subdividing the human cerebral cortex
  on MRI scans into gyral based regions of interest. NeuroImage. 31(3):968-980.
- Read: Destrieux et al. (2010). Automatic parcellation of human cortical gyri and sulci using standard
  anatomical nomenclature. NeuroImage. 53(1):15-35.
- Read: [CITATION NEEDED: review of source-space connectivity analysis in MEG/EEG — Brookes et al. or similar]
- Read: [CITATION NEEDED: sign flip and orientation handling in distributed source models]
- Read: Bartolomei et al. on Epileptogenicity Index and epileptic network characterization
  [CITATION NEEDED: Bartolomei 2008 Brain — Epileptogenicity of brain structures in partial epilepsy]
- Practice: Apply scout analysis to the tutorial auditory dataset; compare Mean vs. PCA extraction
  for the IFGL scout; inspect the number of sign-flipped vertices; examine variance explained by
  the first PC; plot the connectivity matrix for A1L, A1R, IFGL, M1L using coherence
- Practice: Import the Desikan-Killiany atlas; extract all 68 parcel time series; visualize the
  68 × 68 connectivity matrix; identify the parcels with highest betweenness centrality

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Scout | algorithm | A region of interest (ROI) defined on the cortical surface mesh in Brainstorm as a set of vertex indices, with an associated aggregation function that collapses multiple vertex time series into a single representative signal. Scouts serve as the nodes of a functional brain network graph. | Atlas, seed vertex, scout function, ROI, parcellation | beginner |
| Scout function | algorithm | The aggregation operation applied to combine the time series of all vertices within a scout into a single representative time series. Options include Mean, PCA, Power, RMS, Max, Mean(norm), Fast PCA, and All; each makes different assumptions about signal structure and has different compatibility with downstream connectivity measures. | PCA, sign flip, Mean, RMS, Power, dimensionality reduction | intermediate |
| Sign flip | algorithm | An automatic correction applied before Mean or PCA scout aggregation that inverts the source amplitude sign at vertices whose surface normal projects antiparallel to the scout's dominant orientation. Prevents partial cancellation of signals from vertices on opposing sulcal walls in constrained dipole source models. | Surface normal, sulcus, constrained source model, dipole orientation, scout function | intermediate |
| Seed vertex | anatomy | The initial and most representative vertex of a scout, selected by the user's click on the 3D cortical surface. Serves as the coordinate reference and starting point for scout growth. The seed vertex index is stored in the scout structure and used as the spatial label for the ROI. | Scout, geodesic distance, scout growth, cortical surface | beginner |
| Geodesic distance | algorithm | The shortest path length between two vertices measured along the edges of the cortical surface mesh, in contrast to Euclidean straight-line distance through 3D space. Geodesic distance is always ≥ Euclidean distance and can be substantially larger for vertices on opposing sulcal walls. Used as the expansion metric in scout growth algorithms. | Scout growth, cortical surface, topology, sulcus | intermediate |
| Atlas (Brainstorm) | software | A named, structured collection of scouts stored within the cortical surface .mat file that partitions the cortical surface into non-overlapping regions. Atlases may be user-defined, anatomy-based (imported from FreeSurfer or BrainSuite), or task-based. Reserved atlas names ("User scouts", "Structures", "Source model") carry special meaning in Brainstorm's internal processing. | Scout, parcellation, Desikan-Killiany, Destrieux, FreeSurfer | beginner |
| Desikan-Killiany atlas | anatomy | A gyral-based cortical parcellation defining 34 regions per hemisphere (68 total) derived from sulcal/gyral geometry and cytoarchitectural priors. Published by Desikan et al. (2006), widely used in structural and functional connectomics. Stored in FreeSurfer as lh/rh.aparc.annot. Coarse spatial resolution; widely cited and reproducible for group studies. | Atlas, Destrieux atlas, FreeSurfer, parcellation, connectivity | intermediate |
| Destrieux atlas | anatomy | A morphological cortical parcellation defining 74 regions per hemisphere (148 total) that treats gyri and sulci as separate entities, providing finer granularity than Desikan-Killiany. Published by Destrieux et al. (2010). Preferred for focal cortical dysplasia analysis and detailed auditory cortex parcellation. Stored in FreeSurfer as lh/rh.aparc.a2009s.annot. | Atlas, Desikan-Killiany atlas, FCD, FreeSurfer, parcellation | intermediate |
| PCA scout function | algorithm | Scout aggregation using the first principal component of the vertex-by-time covariance matrix within the scout. Extracts the dominant mode of synchronized activity across vertices, maximizing explained variance. Sign-ambiguous; resolved by the sign of the vertex with the highest absolute loading. Preferred for connectivity analysis when scout vertices have heterogeneous amplitudes or partially inconsistent signs. | PCA, scout function, eigendecomposition, dimensionality reduction, covariance matrix | advanced |
| Region code (HLxxx) | software | Brainstorm's hierarchical anatomical label system for scouts encoding hemisphere (H: L/R/U), lobe (L: F/PF/C/P/T/O/L/U), and optional sub-region (xxx). Used for grouping scouts by anatomy in batch processing and display. | Atlas, scout, anatomy, parcellation | beginner |
| Bottom-of-sulcus dysplasia | clinical | Focal cortical dysplasia (FCD) type IIb preferentially located in the fundus of a named sulcus, producing subtle MRI findings. Highly relevant to sign flip because scouts over these lesions span opposing sulcal walls with antiparallel normals, requiring sign flip correction for accurate signal extraction. | FCD, sign flip, sulcus, cortical dysplasia, epileptogenic zone | advanced |
| ROI-to-ROI connectivity matrix | connectivity | A symmetric (for undirected measures) or asymmetric (for directed measures) N × N matrix where element C[i,j] encodes the connectivity strength between scout i and scout j, computed from their aggregate time series. The foundation for graph-theoretic network analysis of brain function. | Scout, connectivity, graph theory, coherence, PLV, Granger causality | intermediate |
| Source leakage | connectivity | Artificial correlations between source-space time series caused by the spatial spread (blurring) of the inverse solution, not by true volume conduction. Source leakage most severely affects connectivity estimates between scouts separated by less than approximately 2 cm. Mitigated but not eliminated by source localization; addressed by lagged connectivity measures. | Volume conduction, coherence, imaginary coherence, wPLI, inverse solution | advanced |
| dSPM trial-count dependence | signal | The property that dSPM Z-scores scale with sqrt(N_trials), because the noise-equivalent source amplitude used for normalization scales as 1/sqrt(N_trials). Prevents direct comparison of dSPM scout amplitudes across conditions with unequal trial counts without explicit normalization. | dSPM, noise covariance, Z-score, source estimation, averaging | intermediate |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 23 — Scouts](https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts)_
