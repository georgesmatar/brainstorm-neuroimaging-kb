---
agent: connectivity-expert
source_tutorial: sourceestimation
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 22 — Source Estimation

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.

---

## Connectivity Analysis Context

Tutorial 22 is the essential gateway between sensor-space recordings and source-space
connectivity analysis. Every functional connectivity measure applied to reconstructed source
time series inherits the mathematical properties, biases, and spatial resolution limits of the
inverse solution that produced those time series. This tutorial is therefore not merely about
source estimation in isolation — it is the foundational step that determines the validity,
interpretability, and limitations of all subsequent connectivity analyses.

The core connectivity-relevant issues engaged by this tutorial are:

1. **Source leakage (spatial spread / crosstalk):** Inverse operators spread power from a
   true source onto neighboring and distant vertices. Connectivity metrics computed between
   leaky sources detect the inverse operator's spreading kernel, not neural coupling.
2. **Zero-lag spurious connectivity:** Linear inverse operators introduce instantaneous
   mixing between nearby source estimates, mimicking volume conduction at the source level.
3. **Algorithm choice and its downstream connectivity consequences:** Minimum norm, LCMV
   beamformer, and dipole modeling produce source estimates with fundamentally different
   spatial spread and inter-source independence properties.
4. **Single-trial source time series for connectivity:** Connectivity requires the full
   temporal structure of single trials; averaging before connectivity estimation destroys
   the variance structure needed for coherence, PLV, Granger, and information-theoretic
   measures.
5. **Regularization and its effect on connectivity:** Regularization smooths the inverse
   solution spatially, increasing leakage between source estimates and inflating apparent
   functional connectivity.

---

## Step-by-Step Expert Notes

### Step 1: Choose Source Estimation Approach

**Connectivity perspective:**
The choice of inverse algorithm is the most consequential decision for downstream connectivity
analysis. Each method imposes a different spatial covariance structure on the reconstructed
source signals, with direct implications for connectivity estimation.

- **Minimum norm (MN/dSPM/sLORETA):** The L2-norm constraint produces source estimates that
  are a linear superposition of sensor signals: S = K * D, where K is the imaging kernel
  [Nsources x Nchannels] and D is the sensor data [Nchannels x Ntime]. Because K is a fixed
  linear operator, the covariance structure of the sources is C_S = K * C_D * K'. This means
  neighboring sources share covariance even when the true neural activity is independent.
  Coherence or PLV computed between two minimum-norm source time series will be non-zero
  purely because of kernel overlap — a form of "inverse-operator-induced" spurious
  connectivity. This is mathematically analogous to volume conduction at the sensor level but
  operating at the source level.

- **LCMV beamformer:** Spatial filters are designed to maximize output at the target location
  while suppressing leakage from others. In principle, beamformer outputs from well-separated
  locations are more statistically independent than minimum norm outputs. However, the critical
  limitation is correlated source suppression: LCMV is biased when two sources at different
  locations are simultaneously active and correlated — precisely the situation in seizure
  networks where coupled generators are the target of study. Research suggests that coherent
  sources with coupling > ~0.7 can be substantially attenuated by LCMV. [CITATION NEEDED:
  Brookes et al. 2007, Van Veen et al. 1997 on beamformer limitations for correlated sources]

- **Dipole modeling:** Assumes a small number of point sources. If the true network involves
  distributed generators, dipole fits force activity into a minimal representation, making
  network-level connectivity analysis between more than 2-3 nodes unreliable.

**Formula:**
MN source covariance: C_S = K * C_D * K'
LCMV cross-spectrum at locations i, j: C_S(i,j) = W_i' * C_D * W_j
where W_i and W_j are the beamformer weight vectors for locations i and j.

**Volume conduction / reference note:**
Minimum norm does not eliminate volume conduction artifacts — it relocates them. After
applying the inverse operator, spurious zero-lag correlations persist between nearby source
estimates because K rows for neighboring vertices are highly correlated. Imaginary coherence
or wPLI computed in source space will suppress these zero-lag contributions, but will still
be inflated by source leakage from non-zero-lag components of the spreading kernel.
[EXPERT NOTE: Source-space wPLI or imaginary coherence is the recommended starting point
for connectivity in distributed source models to mitigate leakage-induced false positives]

**Epilepsy network application:**
Research suggests that the algorithm choice should align with the analytical question.
For mapping the epileptogenic network at rest (resting-state interictal), LCMV may offer
better spatial specificity for individual foci assuming they are not strongly correlated.
For propagation dynamics where multiple nodes are simultaneously active and coupled, minimum
norm may be more reliable because it does not suppress correlated sources. Studies report
that LCMV beamforming can resolve gamma-band activity associated with seizure onset zones in
MEG recordings, but results should be interpreted with caution given the correlated source
limitation. [CITATION NEEDED: Barnes et al. 2004 on LCMV for epilepsy; Hillebrand et al.
2016 on MEG connectivity in epilepsy]

---

### Step 2: Compute Sources for an Averaged Response

**Connectivity perspective:**
The imaging kernel K [Nsources x Nchannels] is the central data structure for source-space
connectivity. Because it is a fixed linear operator, the same K is applied to every time
point and trial. This has a critical implication for connectivity analysis: the spatial
covariance structure introduced by K is identical across all trials and conditions. Two source
estimates s_i(t) and s_j(t) satisfy:

  s_i(t) = K_i * d(t)
  s_j(t) = K_j * d(t)

Their cross-correlation at zero lag is:

  <s_i(t) * s_j(t)> = K_i * C_D * K_j'

This term is non-zero whenever sensor data rows K_i and K_j are not orthogonal — which is
always the case for nearby source locations in underdetermined inverse problems. This is the
mathematical definition of source leakage.

The "Kernel only" output mode is critical for efficient connectivity computation: storing K
alone allows on-the-fly multiplication K * D(t) for any trial, enabling computation of source
time series for each trial without storing full source arrays. All connectivity pipelines in
Brainstorm that use the imaging kernel automatically exploit this.

**Limitations for connectivity:**
Averaging ERP/ERF files produces source maps suitable for characterizing evoked spatial
patterns but not for estimating functional connectivity. Connectivity measures (coherence,
PLV, Granger, PAC) require single-trial time series. Applying connectivity to the averaged
source map is equivalent to correlating deterministic templates — the result reflects
stimulus-locked activity structure, not neural coupling.

---

### Step 3: Display Source Maps on Cortex Surface

**Connectivity perspective:**
The spatial smoothing parameter applied during visualization (and optionally in processing via
"Process > Sources > Spatial smoothing") directly affects the leakage structure of source
estimates. Increasing spatial smoothing widens the point-spread function of the inverse
operator, increasing apparent functional connectivity between neighboring regions. Any
spatial smoothing applied before connectivity estimation must be documented as a potential
source of inflated local connectivity measures.

The amplitude threshold displayed during visualization corresponds to excluding sources below
a fraction of maximum amplitude. In connectivity analysis, such thresholding should not be
applied to source time series before connectivity computation — connectivity measures require
the full time-varying amplitude, not a thresholded snapshot.

**Graph theory integration:**
For graph-theoretic analysis of epileptic networks, source-space connectivity maps are
typically parcellated into anatomically defined regions of interest (scouts/ROIs). The
choice of parcellation granularity determines the number of graph nodes. Coarser parcellations
(e.g., Desikan-Killiany atlas with ~68 regions) reduce leakage by averaging over larger
cortical patches and are generally more robust for graph analysis. Finer parcellations at the
individual vertex level (15,000 nodes for a standard surface) produce graphs dominated by
leakage between neighboring vertices.

---

### Step 4: Standardize Source Maps with Baseline Normalization

**Connectivity perspective:**
Baseline normalization with Z-scoring scales source time series by the standard deviation of
the baseline period. When these Z-scored time series are subsequently used for connectivity,
the normalization affects the amplitude but not the phase structure of the signal. Coherence
and PLV are amplitude-independent (by normalization in their definitions), so Z-scoring does
not directly bias these measures. However, amplitude-based connectivity metrics — Amplitude
Envelope Correlation (AEC) and Pearson correlation of time series — are affected: dividing
each source by its own baseline standard deviation changes relative amplitude relationships
and can alter AEC values.

**Formula for normalized source:**
z_i(t) = (s_i(t) - mu_baseline_i) / sigma_baseline_i

AEC between z_i and z_j: Pearson(envelope(z_i), envelope(z_j))
The sigma_baseline_i normalization ensures each source has unit variance in baseline, which
equalizes the contribution of each source to AEC regardless of depth or amplitude — a
desirable property for group analysis but one that removes depth-of-source information.

**Epilepsy network application:**
Research suggests that Z-scored source maps enable inter-patient comparison of interictal
spike topographies, supporting identification of common epileptic network templates across
cohorts. The assumption that baselines are free of pathological activity is frequently
violated in patients with frequent interictal discharges, high-frequency oscillations, or
subclinical seizures. Baseline intervals should be verified as clean before normalization.

---

### Step 5: Compute Sources for Single Trials and Average in Source Space

**Connectivity perspective:**
This step is the most direct enabler of valid functional connectivity analysis in source
space. Applying the imaging kernel to each single trial separately:

  S_k(t) = K * D_k(t)    for trial k = 1, ..., N

produces per-trial source time series that retain the full temporal structure of neural
activity, including induced (non-phase-locked) oscillations. These single-trial source time
series are the correct input to:

- **Phase-based connectivity (PLV, PLI, wPLI):** Requires consistent phase relationships
  across trials. Computed as PLV(i,j) = |mean_k( e^{i(phi_ik(t) - phi_jk(t))} )|.
- **Spectral connectivity (coherence, imaginary coherence):** Cross-spectral density
  estimated by averaging cross-spectra across trials.
- **Granger causality / PDC / DTF:** Requires a sufficiently long concatenated source time
  series or single-trial MVAR fitting.
- **Phase-Amplitude Coupling (PAC):** Requires single-trial time series to detect coupling
  between low-frequency phase and high-frequency amplitude.
- **Amplitude Envelope Correlation (AEC):** Can use single-trial envelopes averaged, or
  estimated from concatenated source time series.

The tutorial's warning that "computing TF or connectivity on averaged source maps loses
induced components" directly addresses the most common methodological error in source-space
connectivity: the averaged source map represents only the evoked (phase-locked) component and
has a variance structure of 1/N relative to single trials — entirely inappropriate for
connectivity that depends on variance across trials.

**Leakage and its interaction with single-trial analysis:**
Because K is fixed across trials, the leakage structure K_i * C_D * K_j' is constant.
However, trial-to-trial variability in source amplitudes (due to genuine neural variability)
is correctly preserved. Connectivity measures that rely on trial-to-trial variability (e.g.,
AEC using Pearson correlation across concatenated trials) will reflect both genuine
connectivity and the fixed leakage term. Orthogonalization of source time series (Hipp et al.,
2012) [CITATION NEEDED: verify Hipp et al. 2012 NeuroImage for AEC orthogonalization] is a
recommended post-processing step to remove leakage in AEC analysis. Brainstorm does not
natively implement source time series orthogonalization as of the current version [UNCERTAIN:
verify current Brainstorm AEC implementation].

---

### Step 6: Evaluate Source Model Quality

**Connectivity perspective:**
Residual analysis — comparing original sensor recordings with forward-projected source
estimates — provides an indirect measure of source leakage at the sensor level. A large
residual (low goodness-of-fit) indicates that the inverse operator is not capturing a
substantial portion of the recorded activity. This unmodeled component contributes to
sensor-level signals that, after back-projection through K, appear as spatially distributed
noise across the cortex. Connectivity computed from source estimates with large residuals
will be contaminated by this spatially spread noise source.

**Formula:**
Residual = D - L * S    where L is the lead field, S = K * D
Goodness of Fit (GoF) = 1 - ||D - L*K*D||_F^2 / ||D||_F^2
                       = 1 - ||D*(I - L*K)||_F^2 / ||D||_F^2

For connectivity purposes, a GoF < 80-85% should prompt investigation of whether the head
model, electrode positions, or source space configuration are appropriate before proceeding
to connectivity analysis. [EXPERT NOTE: GoF thresholds are not standardized across the
field; 80-85% is a commonly used informal guideline, not a validated cutoff]

**Epilepsy network application:**
In patients with epilepsy, pathological sources (deep mesial temporal, insular, or
periventricular) may be poorly modeled by standard head models. Studies report that poor
source reconstruction GoF in regions of interest correlates with decreased reliability of
connectivity estimates from those regions. Independent validation with SEEG recordings,
when available, is the appropriate gold standard. [EXPERT NOTE: This is a clinical research
principle, not an operationalized validation protocol]

---

### Step 7: Configure Advanced Minimum Norm Options

**Connectivity perspective:**
Regularization is the parameter with the most direct impact on source leakage magnitude.
The regularized inverse operator:

  K_lambda = (L' * C_n^-1 * L + lambda * I)^-1 * L' * C_n^-1

introduces a trade-off: larger lambda (stronger regularization) improves numerical stability
but increases spatial smoothing of the source estimates, widening the point-spread function
and therefore increasing the spatial extent of leakage between source estimates.

The relationship between lambda and connectivity bias:
- Stronger regularization -> wider PSF -> more leakage -> inflated coherence between
  neighboring source estimates.
- Weaker regularization (smaller lambda) -> narrower PSF -> less leakage but increased
  sensitivity to noise -> spurious connectivity from noise amplification.

There is no universally optimal lambda for connectivity analysis. For connectivity studies,
the regularization choice should be reported explicitly and sensitivity analyses across
multiple regularization values are advisable when interpreting source-space connectivity
results.

**SNR parameter and connectivity:**
The default SNR amplitude = 3 (SNR power = 9) is appropriate for averaged evoked responses.
For single-trial source estimates used in connectivity, the effective SNR is lower by a
factor of sqrt(N_trials) relative to the average. Using the default SNR = 3 for single-trial
source estimation may over-regularize (assuming too much noise), producing overly smoothed
source estimates with inflated local connectivity. Research groups computing source-space
connectivity typically re-estimate the optimal regularization for the single-trial data
distribution. [EXPERT NOTE: No consensus exists on optimal SNR for single-trial source-space
connectivity — this is an active methodological question]

**Ledoit-Wolf regularization and connectivity:**
Ledoit-Wolf shrinkage of the noise covariance provides an analytically optimal regularization
under a Frobenius norm criterion. For connectivity analysis, this estimator may provide a
more stable imaging kernel than ad-hoc L2 regularization, particularly when the number of
trials is small relative to the number of channels. [UNCERTAIN: Ledoit-Wolf labeled under
testing in Brainstorm — verify availability in current release before using in connectivity
pipelines]

---

### Step 8: Configure and Run LCMV Beamformer

**Connectivity perspective:**
The LCMV beamformer has a fundamentally different leakage profile than minimum norm. The
beamformer weight vector for location i is designed to pass activity at i with unit gain
while suppressing activity from all other locations:

  W_i = (L_i' * C_D^-1 * L_i)^-1 * L_i' * C_D^-1

The beamformer output at location i is: s_i(t) = W_i' * d(t)

For connectivity between locations i and j, the cross-spectrum is:
  C_S(i,j,f) = W_i' * C_D(f) * W_j

Unlike minimum norm, beamformer weights W_i and W_j are derived from C_D, which reflects
the actual data statistics. This has two competing implications for connectivity:

1. **Advantage:** When sources at i and j are truly independent, LCMV provides better
   spatial separation than minimum norm, reducing leakage-induced false connectivity.
2. **Disadvantage (critical for epilepsy connectivity):** When sources at i and j are
   correlated — which is the definition of functional connectivity — the beamformer
   actively suppresses the correlation between them. The estimated connectivity:
   C_S(i,j) = W_i' * C_D * W_j will be attenuated relative to the true coupling, with
   the attenuation increasing as a function of the actual connectivity strength. This is
   the "correlated source problem" of beamformers and is most severe for:
   - Bilateral sources (interhemispheric connectivity)
   - Seizure networks with strong inter-regional coupling
   - Resting-state networks with high functional connectivity (default mode, sensorimotor)

**Unconstrained orientation for connectivity:**
The tutorial recommends unconstrained orientation for LCMV. For connectivity analysis, this
means connectivity is estimated between the norms S_i = sqrt(Sx^2 + Sy^2 + Sz^2) of
vectorial source estimates. Phase-based connectivity measures (PLV, PLI) on these norm time
series lose the sign information that is critical for phase calculation — the norm is always
positive, eliminating the negative half-cycle of oscillations. Connectivity of the complex
analytic signal of the norm still recovers envelope coupling (AEC), but phase connectivity
of unconstrained beamformer outputs requires specialized vector-based coherence formulations
not currently standard in Brainstorm. [EXPERT NOTE: This is an important limitation for
phase-based connectivity with unconstrained LCMV sources]

**Epilepsy network application:**
Research suggests that LCMV beamforming of gamma-band (30-80 Hz) and high-frequency
oscillation (HFO, 80-250 Hz) activity provides useful maps of putative seizure onset zones
in MEG data. The PNAI (Pseudo Neural Activity Index) output highlights regions with
elevated power relative to the noise floor. However, interpreting PNAI maps as connectivity
maps is incorrect — PNAI is a power measure at each location independently, not a measure
of coupling between locations. Source-space connectivity from beamformer outputs requires
computing cross-spectra or coherence between pairs of LCMV output time series, which
additionally suffers from the correlated source suppression described above.

---

## Key Connectivity Concepts Introduced

### Source Leakage (Spatial Spread / Crosstalk)

**Definition:** The phenomenon by which the inverse operator assigns activity recorded from
one true neural source to neighboring (or distant) vertices in the source estimate, causing
their time series to be correlated even without true neural coupling.

**Formula:** Leakage covariance = K_i * C_D * K_j' for source locations i, j.
Point-spread function of the inverse operator: PSF_i = K_i * L  (Nsources vector showing
how a unit dipole at i is spread across the source space after inverse and forward projection)

**Assumptions violated by leakage:** All connectivity measures assume that the time series
at each node represent activity from spatially distinct neural generators. Source leakage
violates this assumption.

**Limitations:** Leakage cannot be entirely eliminated by any linear inverse operator. It
can only be reduced by better spatial resolution (more sensors, MEG preferred over EEG),
tighter regularization (at the cost of noise sensitivity), or post-hoc correction methods
(orthogonalization for AEC; imaginary coherence / wPLI for phase-based measures).

**Epilepsy use:** In epilepsy network analysis, leakage from a hyperactive seizure onset zone
can inflate apparent connectivity of neighboring regions. This may cause regions that are
merely anatomically adjacent to, rather than functionally connected with, the SOZ to appear
as network hubs. Studies analyzing epileptic networks in source space should implement
leakage correction and verify results against SEEG ground truth where available.

---

### Source-Space Imaginary Coherence

**Definition:** Imaginary part of the coherence computed between source time series:
Im(C_ij(f)) = Im( S_ij(f) / sqrt(S_ii(f) * S_jj(f)) )
where S_ij(f) is the cross-spectral density at frequency f.

**Formula:**
C_ij(f) = S_ij(f) / sqrt(S_ii(f) * S_jj(f))
Im(C_ij(f)) — immune to zero-lag coupling from leakage

**Assumption:** Zero-lag coupling (the dominant artifact from source leakage and volume
conduction) contributes only to the real part of the coherence. Imaginary coherence discards
this zero-lag component, retaining only interactions with a non-zero phase lag.

**Limitation:** Imaginary coherence cannot detect genuine zero-lag coupling, which is
theoretically possible between closely synchronized neural populations. Additionally, source
leakage with non-zero temporal smearing (from regularization) contributes a small non-zero
imaginary coherence, so leakage is not completely eliminated. [CITATION NEEDED: Nolte et al.
2004 for imaginary coherence definition; Brookes et al. 2012 for source-space application]

---

### Amplitude Envelope Correlation (AEC) in Source Space

**Definition:** Pearson correlation between the amplitude envelopes of band-pass filtered
source time series, computed after Hilbert transform.

**Formula:**
AEC(i,j) = Pearson( |H{s_i(t)}|, |H{s_j(t)}| )
where H{} denotes the Hilbert transform.

**Source-space limitation:** AEC is particularly sensitive to source leakage because
amplitude envelopes of leaky sources are correlated by the shared sensor noise captured by
overlapping kernel rows K_i and K_j.

**Orthogonalization correction (Hipp et al., 2012):** [CITATION NEEDED: Hipp JF et al.
2012 NeuroImage "Large-scale cortical correlation structure of spontaneous oscillatory
activity"] Regressing out the instantaneous amplitude of source j from source i before
computing AEC substantially reduces leakage-induced AEC. This orthogonalization can be
applied symmetrically to produce a leakage-corrected AEC estimate.

---

### Point-Spread Function (PSF) as a Connectivity Quality Metric

**Definition:** The PSF of an inverse operator at location i is:
PSF_i = K_i * L
It describes how a unit current dipole at location i in the source space is reconstructed —
in an ideal (noise-free, full-rank) inverse, PSF_i would be a delta function at i. In
practice, it is a blurred function whose width reflects the spatial resolution and leakage
extent of the inverse operator.

**Relevance to connectivity:** Two source locations i and j will exhibit spurious connectivity
proportional to the overlap between PSF_i and PSF_j. Before interpreting connectivity between
any pair of regions, PSF overlap should be assessed. A rule of thumb (not validated as a
universal threshold): if the PSF of location i has substantial amplitude (> 10% of peak)
at location j, connectivity between i and j may be dominated by leakage rather than genuine
coupling. [EXPERT NOTE: PSF computation is not natively displayed in Brainstorm's standard
workflow; it requires custom scripting]

---

## Multimodal Connectivity Integration Notes

**Source estimation as the bridge between structural and functional connectivity:**

Structural connectivity from diffusion tractography (FA-weighted streamline counts between
cortical parcels) defines the anatomical substrate for functional coupling. Source-space
functional connectivity — coherence, PLV, AEC, or Granger causality between reconstructed
source time series — can be compared against this structural backbone. Research on healthy
subjects consistently shows that functional connectivity is strongest between structurally
connected regions, but the correspondence is imperfect (functional connectivity exists
between structurally unconnected regions via indirect polysynaptic pathways, and structural
connections do not guarantee functional coupling at any given moment).

For this comparison to be valid, both the functional connectivity matrix and the structural
connectivity matrix must be expressed in the same parcellation space. The most reliable
workflow is:
1. Parcellate source estimates into atlas ROIs (scouts in Brainstorm) before computing
   functional connectivity — this averages over spatial spread within each parcel, reducing
   leakage between parcels.
2. Compute structural connectivity between the same atlas parcels from tractography.
3. Regress structural connectivity against functional connectivity matrices to identify
   structure-function relationships.

**Algorithm-specific multimodal integration notes:**

- **Minimum norm + structural connectivity:** The spatial smoothing inherent in MN spreads
  activity within parcels, which is consistent with the assumption that within-parcel sources
  share common structural connections. AEC and coherence from parcellated MN time series are
  suitable for structure-function comparison.
- **LCMV + structural connectivity:** LCMV's correlated source suppression means that
  structurally connected (and therefore likely functionally coupled) regions may have their
  connectivity underestimated. Structure-function correlation using LCMV outputs may
  underperform relative to minimum norm for this reason.

**Graph-theoretic analysis of source-space networks:**

When source-space connectivity matrices are thresholded to create binary or weighted graphs,
leakage inflates local connectivity metrics (clustering coefficient, local efficiency) for
vertex-level analyses. Parcellated analyses with anatomically meaningful parcel sizes
(>10 mm diameter) substantially reduce this effect. For epilepsy network graph analysis:
- **Graph nodes:** Cortical parcels (atlas ROIs) or individual SEEG contacts projected to
  source space.
- **Graph edges:** Thresholded connectivity measure (coherence, wPLI, AEC) between node
  pairs.
- **Betweenness centrality** of putative SOZ nodes has been proposed as a marker of
  epileptogenic hub regions, but this is an active research hypothesis with variable
  replication across centers and datasets. [EXPERT NOTE: Hub hypothesis for SOZ
  identification is investigational — not validated for clinical use]
- **Small-world properties** of epileptic networks have been reported to differ from healthy
  controls, but effect sizes and replication are heterogeneous across studies.
  [CITATION NEEDED: Stam et al. and Bullmore & Sporns for general epileptic network
  graph theory; Liao et al. systematic review]

**Critical limitation statement for multimodal integration:**
Source reconstruction uncertainty propagates into all downstream analyses. Regions with
poor GoF (Step 6), deep location relative to sensors (depth bias in MN), or proximity to
strong artifact sources will have unreliable source time series. Functional and structural
connectivity results derived from such regions should be flagged as unreliable and excluded
from network-level conclusions. No currently validated method exists for propagating source
reconstruction uncertainty through to connectivity and graph theory statistics in routine
clinical research workflows. [EXPERT NOTE: This is an unsolved methodological problem in
source-space connectivity analysis]

---

## Summary of Connectivity-Relevant Limitations

| Aspect | Minimum Norm | LCMV Beamformer | Dipole Modeling |
|--------|-------------|-----------------|-----------------|
| Leakage to neighbors | High | Lower (for uncorrelated sources) | N/A (point source) |
| Correlated source handling | Handles well | Suppresses correlated sources | Cannot model multiple |
| Phase connectivity validity | Requires imaginary coherence or wPLI to mitigate leakage | Phase of norm loses sign information | Not suitable for network |
| AEC validity | Requires orthogonalization | Correlated source suppression biases AEC down | Not applicable |
| Granger/causal connectivity | Valid for single trials with sufficient length | Valid but correlated sources biased | Insufficient for networks |
| Graph theory at parcel level | Suitable with appropriate parcellation | Suitable with correlated source caveat | Not applicable |
| Deep source sensitivity | Biased toward superficial (MN) | Better depth sensitivity | Good for point sources |
| Epilepsy network suitability | Recommended for propagation analysis | Recommended for power/HFO localization | Limited to single-source questions |

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
All connectivity metrics derived from source estimates are research tools.
They do not by themselves diagnose epilepsy, localize seizure onset zones, or predict
surgical outcomes. All clinical interpretations require integration with full clinical
evaluation by qualified multidisciplinary teams.
