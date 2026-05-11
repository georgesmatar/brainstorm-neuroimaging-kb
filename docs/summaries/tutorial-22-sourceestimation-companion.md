# Technical Companion: Tutorial 22 — Source Estimation

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Linear algebra (matrix inversion, eigendecomposition), Fourier analysis and signal covariance, EEG/MEG recording principles (Tutorials 4–14), head model construction (Tutorial 20), noise covariance estimation (Tutorial 21), evoked response averaging (Tutorial 16)
> **Source:** [Brainstorm Tutorial 22 — Source Estimation](https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation)
> **Medical disclaimer:** Research and education only. Not medical advice. Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Overview

Source estimation — also called the electromagnetic inverse problem, electromagnetic source imaging (ESI), or EEG/MEG source imaging — is the computational step that maps scalp-recorded electrophysiological signals back to their brain-space generators. Tutorial 22 implements this step in Brainstorm through three algorithm families (minimum norm imaging, LCMV beamformer, and dipole modeling), each encoding a different prior assumption about how neural current is spatially distributed. The inverse problem is fundamentally ill-posed: an infinite number of distinct source configurations can produce any given pattern of sensor measurements, and regularization constraints must be imposed to select a unique solution. Every output of source estimation — a current density map, a dSPM z-score, an LCMV beamformer PNAI — is the result of encoding these constraints mathematically, not a direct readout of true neural activity. Understanding which constraint is physically and neurophysiologically appropriate for a given dataset is the most consequential methodological decision in the entire pipeline, with direct downstream consequences for all connectivity analysis, time-frequency mapping, and group statistics that depend on the resulting source time series.

---

## Mathematical Foundations

### The Electromagnetic Forward Problem and Lead Field Matrix

**The problem:** Before inversion can be attempted, the forward problem must be solved: given a known current dipole at a specific brain location, what voltage pattern does it produce at the sensors?

**Mathematical formulation:**

```
d = L * w + n
```

| Variable | Definition | Units/Range |
|---|---|---|
| d | Sensor data vector | [Nchannels x 1], volts (EEG) or Tesla (MEG) |
| L | Lead field matrix (gain matrix, forward matrix) | [Nchannels x Nsources], V/(A·m) |
| w | Source amplitude vector | [Nsources x 1], ampere-meters (A·m) |
| n | Measurement noise vector | [Nchannels x 1] |
| Nchannels | Number of sensors | Typically 19–306 for EEG/MEG |
| Nsources | Number of source locations | Typically 15,000 vertices for surface model |

Each column of L gives the sensor pattern (topography) produced by a unit dipole at one cortical vertex. L is computed from the head model (boundary element method or sphere model) and the electrode/sensor positions. For a standard 306-channel MEG system with 15,000 source vertices using constrained orientation, L is a 306 × 15,000 matrix. The system is severely underdetermined: with 15,000 unknowns and only 306 equations, an infinite number of source vectors w satisfy d = L * w exactly.

**Derivation sketch:** The forward model derives from the quasi-static approximation to Maxwell's equations, which is valid for neural signals (frequencies < 1 kHz, spatial scales < 10 cm). Under this approximation, the electric potential obeys the Poisson equation ∇·(σ ∇V) = -∇·J_p where σ is the tissue conductivity tensor and J_p is the primary current density. The BEM discretizes the volume conductor into piecewise homogeneous compartments (brain, skull, scalp) and solves for the potential on each boundary surface analytically, yielding L as a closed-form matrix.

---

### Minimum Norm Estimation (MN)

**The problem:** Select one specific source distribution from the infinite solution space by imposing minimum total energy.

**Mathematical formulation:**

```
Minimize: ||w||_2^2 = sum_i w_i^2

Subject to: L * w = d (data fit)

Closed-form solution:
w_MN = L' * (L * L' + lambda * C_n)^-1 * d

Equivalent form using imaging kernel:
w_MN = K * d

where K = (L' * C_n^-1 * L + lambda * I)^-1 * L' * C_n^-1
```

| Variable | Definition | Units/Range |
|---|---|---|
| w_MN | Minimum norm source estimate | [Nsources x 1], pA·m |
| K | Imaging kernel (linear inverse operator) | [Nsources x Nchannels] |
| C_n | Noise covariance matrix | [Nchannels x Nchannels] |
| lambda | Tikhonov regularization parameter | Scalar > 0; default corresponds to SNR_amplitude = 3 |
| I | Identity matrix | [Nsources x Nsources] |

**Derivation sketch:** The minimum norm problem is a constrained quadratic program. Using the method of Lagrange multipliers, minimizing ||w||^2 subject to Lw = d yields the dual solution w = L'μ where μ is the Lagrange multiplier vector satisfying (LL')μ = d. Adding noise covariance weighting (whitening) and Tikhonov regularization modifies this to the expression above. The equivalence between the two forms of K (primal and dual) follows from the Woodbury matrix identity.

**Interpretation:** The minimum norm estimate assigns source power to the configuration that explains the data using the smallest total energy. Because superficial sources project more strongly to the sensors than deep sources of the same true amplitude, superficial sources require less total energy to explain any given sensor pattern — creating a systematic depth bias. The MN solution is not sparse; all source vertices receive non-zero amplitude, with the majority of the energy concentrated near the sensors.

---

### dSPM: Dynamical Statistical Parametric Mapping

**The problem:** Make the MN source map interpretable as a statistical quantity (z-score) by normalizing for the depth-dependent noise amplification.

**Mathematical formulation:**

```
dSPM(v, t) = w_MN(v, t) / sigma_noise(v)

where sigma_noise(v) = sqrt( diag( K * C_n * K' )_v )
                     = sqrt( K_v * C_n * K_v' )
```

**For a single-trial dSPM map:**
```
Var[dSPM(v)] ≈ 1   (by construction)
```

**For dSPM computed from an average of N trials:**
```
Var[dSPM(v)] ≈ 1/N
std[dSPM(v)] ≈ 1/sqrt(N)
```

| Variable | Definition | Units/Range |
|---|---|---|
| dSPM(v, t) | dSPM z-score at vertex v, time t | Dimensionless |
| w_MN(v, t) | MN source amplitude at vertex v, time t | pA·m |
| sigma_noise(v) | Expected noise standard deviation at vertex v | pA·m |
| K_v | Row v of the imaging kernel | [1 x Nchannels] |
| N | Number of averaged trials | Integer > 0 |

**Derivation sketch (Dale et al., 2000, Neuron):** The noise variance at each source vertex is the variance of K_v * noise, which equals K_v * C_n * K_v' (expectation of squared noise amplitude). Dividing the MN estimate by the square root of this quantity standardizes it to unit noise variance. The result at each vertex behaves as a z-statistic: values above ~3–4 indicate activity exceeding noise by 3–4 standard deviations. Crucially, the denominator sigma_noise(v) is larger for superficial sources (which have wider kernel rows K_v) than for deep sources, so normalization partially compensates for depth bias.

[CITATION NEEDED: Dale AM et al. (2000). Dynamic statistical parametric mapping: combining fMRI and MEG for high-resolution imaging of cortical activity. Neuron 26(1):55–67.]

---

### sLORETA: Standardized Low Resolution Electromagnetic Tomography

**The problem:** Achieve zero localization error for single point sources by applying a full resolution-matrix normalization.

**Mathematical formulation:**

```
sLORETA(v, t) = w_MN(v, t) / sqrt( R_vv )

where R = K * L  [Nsources x Nsources, resolution matrix]
R_vv = diagonal block [3x3] at vertex v (for unconstrained) or scalar (constrained)
```

| Variable | Definition | Units/Range |
|---|---|---|
| sLORETA(v, t) | sLORETA source estimate | A·m (ampere-meters) |
| R | Resolution matrix | [Nsources x Nsources] |
| R_vv | Resolution matrix element at vertex v | Scalar (constrained) |
| K | Imaging kernel | [Nsources x Nchannels] |
| L | Lead field matrix | [Nchannels x Nsources] |

**Key theoretical property:** In the noise-free case, sLORETA achieves zero localization error for single point sources (Pascual-Marqui, 2002). The resolution matrix R describes how a unit dipole at any one vertex is spread across the source space after applying the inverse followed by the forward operator (K * L). sLORETA normalizes by the diagonal of R, which is the self-spread factor at each vertex, ensuring that the maximum of the standardized map coincides exactly with the true source location for point sources.

**Practical limitation:** The zero-localization-error property holds only in noise-free conditions and for a single active source. With real noisy data and distributed or multiple sources, sLORETA produces spatially smoother maps than dSPM. The units are A·m rather than the dimensionless z-score of dSPM.

[CITATION NEEDED: Pascual-Marqui RD (2002). Standardized low-resolution brain electromagnetic tomography (sLORETA): technical details. Methods Find Exp Clin Pharmacol 24(Suppl D):5–12.]

---

### LCMV Beamformer

**The problem:** For each candidate source location, construct a data-adaptive spatial filter that passes activity from that location with unit gain while minimizing total output power (suppressing activity from all other locations).

**Mathematical formulation:**

```
Minimize: W(v)' * C_d * W(v)    [output power]

Subject to: W(v)' * L(v) = 1   [unit gain constraint at target location v]

Solution (scalar, constrained-orientation case):
W(v) = C_d^-1 * L(v) / ( L(v)' * C_d^-1 * L(v) )

Beamformer output time series:
s(v, t) = W(v)' * d(t)

Output power:
P(v) = W(v)' * C_d * W(v) = 1 / ( L(v)' * C_d^-1 * L(v) )

PNAI (Pseudo Neural Activity Index):
PNAI(v) = P_signal(v) / P_noise(v) = (W(v)' * C_d * W(v)) / (W(v)' * C_n * W(v))
```

| Variable | Definition | Units/Range |
|---|---|---|
| W(v) | Beamformer weight vector at location v | [Nchannels x 1] |
| C_d | Data covariance matrix | [Nchannels x Nchannels] |
| C_n | Noise covariance matrix | [Nchannels x Nchannels] |
| L(v) | Lead field vector at location v | [Nchannels x 1] |
| PNAI(v) | Pseudo Neural Activity Index | Dimensionless (z-score equivalent) |

**For unconstrained orientation (three dipole components per vertex):**
```
L(v) is [Nchannels x 3]; W(v) is [Nchannels x 3]
Source amplitude: S(v, t) = sqrt( Sx^2 + Sy^2 + Sz^2 )
```

**Derivation sketch:** The constrained optimization is solved using the method of Lagrange multipliers. The unconstrained minimum of W'*C_d*W is the zero vector; adding the unit-gain constraint L(v)'*W = 1 tilts the minimum toward the direction that passes activity from v. The solution W proportional to C_d^-1*L(v) is the direction in sensor space that maximally discriminates location v from all other locations weighted by the data covariance. This filter is data-adaptive: it uses C_d (the actual recording statistics) rather than only the noise model, enabling superior suppression of ongoing interference from other brain sources.

**Critical limitation — correlated sources:** If two source locations i and j have correlated activity (c_ij = Cov(s_i, s_j) / sqrt(Var(s_i)*Var(s_j)) > 0), the beamformer output at i is contaminated by suppression of j (and vice versa). The effective output power at location i becomes P(i) - c_ij * cross-term, meaning the beamformer actively attenuates the correlated component. For c_ij approaching 1 (perfect synchrony), the beamformer output approaches zero at both locations — a complete failure of reconstruction for strongly coupled sources.

---

### Tikhonov Regularization

**The problem:** The matrix (L'*C_n^-1*L) in the MN inverse is rank-deficient or near-singular when the system is underdetermined, causing numerical instability.

**Mathematical formulation:**

```
Regularized inverse:
K_lambda = (L' * C_n^-1 * L + lambda * I)^-1 * L' * C_n^-1

Relation to SNR parameter:
lambda = 1 / SNR_power = 1 / SNR_amplitude^2

Default: SNR_amplitude = 3 → SNR_power = 9 → lambda ≈ 0.111
```

| Variable | Definition | Units/Range |
|---|---|---|
| lambda | Tikhonov regularization parameter | Scalar; default 0.1 (10% of maximum eigenvalue) |
| SNR_amplitude | Assumed amplitude signal-to-noise ratio | Default 3; consistent with MNE-Python default |
| SNR_power | Assumed power SNR = SNR_amplitude^2 | Default 9 |

**Interpretation:** Adding lambda*I to the matrix being inverted sets a floor on all eigenvalues at lambda*maximum_eigenvalue. Any noise pattern whose eigenvalue is below this floor is regularized away. The Tikhonov parameter is equivalent to an assumption about the ratio of source signal power to noise power: larger lambda assumes lower SNR, producing smoother but potentially less accurate source maps. For epileptic spikes with high SNR (often 10–50 times noise floor), the default lambda = 0.1 / SNR = 3 over-regularizes and may blur the source estimate.

**Regularization of the noise covariance matrix itself:**

Brainstorm provides several strategies for regularizing C_n before it enters the inverse:

| Method | Formula | When to use |
|---|---|---|
| L2 norm (default, 0.1) | C_n_reg = C_n + 0.1 * max(eig(C_n)) * I | Standard; most robust |
| Median eigenvalue | C_n_reg = C_n + median(eig(C_n)) * I | Adaptive to spectrum shape |
| Diagonal | C_n_reg = diag(diag(C_n)) | Assumes uncorrelated noise |
| Ledoit-Wolf | Optimal shrinkage estimator | Short baseline, high channel count [UNCERTAIN: under testing] |
| None | C_n_reg = C_n | Only if C_n is full-rank |

---

### Baseline Normalization in Source Space

**The problem:** Raw current density values in pA·m are not comparable across subjects, sessions, or recording conditions. Normalize to a pre-event baseline.

**Mathematical formulation:**

```
Z-score normalization:
Z(v, t) = (A(v, t) - mu_baseline(v)) / sigma_baseline(v)

where:
mu_baseline(v) = mean over t in [t1, t2] of A(v, t)
sigma_baseline(v) = std over t in [t1, t2] of A(v, t)

For dSPM of averaged (N trials) data:
Var[dSPM(v)] = 1/N, std = 1/sqrt(N)
→ Scale averaged dSPM by 1/sqrt(N) before group comparison
```

| Variable | Definition | Units/Range |
|---|---|---|
| Z(v, t) | Z-scored source amplitude | Dimensionless |
| A(v, t) | Source amplitude (current density or dSPM) | pA·m or dimensionless |
| mu_baseline(v) | Baseline mean at vertex v | Same units as A |
| sigma_baseline(v) | Baseline standard deviation at vertex v | Same units as A |
| [t1, t2] | Baseline time window | Seconds; default [-100, -1.7] ms |
| N | Number of averaged trials | Integer |

---

### Source Model Goodness of Fit

**The problem:** Quantify how well the estimated sources, when projected back through the forward model, reproduce the original sensor measurements.

**Mathematical formulation:**

```
Simulated data:    d_sim = L * w   (forward projection of source estimates)
Residual:          r = d - d_sim = d - L * K * d = d * (I - L*K)

Goodness of Fit:   GoF = 1 - ||r||_F^2 / ||d||_F^2
                        = 1 - ||d*(I - L*K)||_F^2 / ||d||_F^2
```

| Variable | Definition | Units/Range |
|---|---|---|
| d_sim | Simulated sensor data from source estimates | [Nchannels x Ntime] |
| r | Residual (unexplained sensor data) | [Nchannels x Ntime] |
| GoF | Goodness of fit fraction | [0, 1]; informal threshold ~0.80–0.85 [EXPERT NOTE: not a validated standard] |
| ||·||_F | Frobenius norm | Scalar |

---

## Signal Processing and Neuroimaging Concepts

### The Ill-Posed Inverse Problem

**What it is:** The EEG/MEG forward problem (given source configuration, compute sensor data) has a unique solution determined by physics. The inverse problem (given sensor data, recover source configuration) does not: infinitely many source distributions produce identical sensor measurements.

**Why Brainstorm does it this way:** Every algorithm (MN, dSPM, sLORETA, LCMV) solves the ill-posed problem by embedding a different prior belief about the source distribution as a mathematical constraint. MN assumes sources are spatially smooth and have minimum total energy. LCMV assumes sources are spatially localized and uncorrelated. Dipole fitting assumes a small number of point sources. None of these assumptions is universally correct; all are useful approximations under specific conditions.

**Key parameters and their effect:**
- Regularization (lambda): controls the trade-off between data fit and constraint enforcement
- SNR: determines the effective lambda value; higher SNR = sharper but noisier maps
- Source orientation model: constraining orientation reduces unknowns but may miss tangential generators
- Source space type (surface vs. volume): determines which anatomical structures can be reconstructed

**Edge cases:** When two sources are very close together (< ~10 mm for MEG), the lead field columns L(v1) and L(v2) are nearly identical, making them indistinguishable. Any inverse method will spread the estimated activity across both vertices without being able to assign it correctly to either.

---

### Imaging Kernel: Architecture and Implications

**What it is:** The imaging kernel K = (L'*C_n^-1*L + lambda*I)^-1 * L'*C_n^-1 is a matrix of dimensions [Nsources x Nchannels] that linearly transforms sensor data into source amplitudes. It is computed once from the head model and noise covariance and then applied to any data epoch sharing the same channel configuration and head position.

**Why Brainstorm stores it separately:** Because K is linear and time-invariant, K * mean(data) = mean(K * data). The averaged source map and the average of per-trial source maps are mathematically identical. This means:
1. Only one kernel needs to be computed and stored per analysis configuration
2. Per-trial source time series are obtained by K * d_k(t) for each trial k on demand
3. The kernel-only storage mode (ImagingKernel field, dimensions [Nsources x Nchannels]) is approximately 50x smaller than full source result storage (ImageGridAmp field, dimensions [Nsources x Ntime])

**Key parameters and their effect:**
- Kernel size (constrained): [Nvertices x Nchannels]; ~36 MB for 15,000 vertices, 306 channels
- Kernel size (unconstrained/loose): [3*Nvertices x Nchannels]; three times larger
- Full results size: ~45 MB per file for 600 ms at 15,000 sources, 361 time samples [APPROX]

**Edge cases:** The kernel is invalidated if the head model changes (re-registered electrodes, different BEM surfaces) or if the noise covariance is recomputed from a different baseline. Applying a kernel computed from one recording session to data from a session with different electrode positions produces systematically biased source maps.

---

### Depth Bias

**What it is:** The systematic tendency of minimum norm imaging to assign more reconstructed power to superficial cortical sources than to deep sources of equal true amplitude.

**Physical mechanism:** A superficial source (close to sensors) produces large sensor amplitudes per unit source current; a deep source of the same current produces smaller sensor amplitudes. To explain the same measured data, the minimum norm prior (minimize total source energy) selects the superficial explanation because it requires less total energy. The bias is proportional to the distance between the source and the sensor array.

**Normalization corrections:**
- dSPM divides by sigma_noise(v), which is larger for superficial sources, partially equalizing depth sensitivity in the z-score domain
- sLORETA divides by R_vv (resolution matrix diagonal), which more completely corrects depth bias for isolated point sources
- Depth-weighted minimum norm (not the Brainstorm default) adds a depth compensation term to the L2 prior

**Clinical significance for epilepsy:** Hippocampus, amygdala, insula, and orbitofrontal cortex — frequent epilepsy onset zones — are all structures poorly recovered by plain minimum norm. Source maps showing apparent lateral temporal or frontal activity may in fact reflect deep mesial generators displaced toward the surface by depth bias. Always use dSPM or sLORETA rather than raw current density maps when interpreting epilepsy source maps.

---

### Source Orientation Models

**What it is:** The number and direction of current dipole components at each source vertex.

**Constrained (normal to cortex):**
- Single dipole per vertex, oriented perpendicular to the local cortical surface
- Biologically justified by pyramidal neuron columnar organization (apical dendrites perpendicular to cortex)
- Reduces unknowns by factor 3 (from 3*Nvertices to Nvertices)
- Fails for deep grey matter where surface normal is undefined, and for LCMV where orientation mismatch causes filter failure

**Loose (0.1–0.6):**
- Three dipoles per vertex; tangential components weighted by the loose parameter relative to the normal component
- Compromise between constrained and unconstrained; typical value 0.2 for MEG pipelines
- Problem size 3*Nvertices; slower computation

**Unconstrained:**
- Three orthogonal dipoles per vertex; displayed as vector norm S(v,t) = sqrt(Sx^2 + Sy^2 + Sz^2)
- Required for LCMV to avoid orientation-mismatch filter suppression
- Phase information is lost after computing the norm (norm is always positive)
- Recommended for LCMV beamforming; optional for minimum norm

---

### Source Leakage and Its Connectivity Consequences

**What it is:** The spreading of reconstructed source power from a true generator to neighboring (and distant) vertices by the inverse operator.

**Formula:**
```
Source covariance (MN): C_S = K * C_D * K'
Point-Spread Function at vertex i: PSF_i = K_i * L   [Nsources x 1]
Leakage between i and j: proportional to K_i * C_D * K_j'
```

**Effect on connectivity:** Two source vertices i and j will exhibit spurious non-zero cross-correlation even if their underlying neural activity is independent, because their kernel rows K_i and K_j both project onto overlapping sensor subsets. This leakage-induced connectivity is zero-lag (instantaneous) and mimics volume conduction at the source level. Leakage-corrected measures are required for valid connectivity analysis:
- Imaginary coherence / wPLI: immune to zero-lag spurious connectivity
- AEC with orthogonalization (Hipp et al., 2012 [CITATION NEEDED]): removes instantaneous leakage from amplitude envelopes
- Larger parcellation reduces leakage by averaging within anatomically defined regions

**Key parameter — regularization lambda:** Larger lambda produces wider point-spread functions and therefore greater leakage between neighboring source estimates.

---

## Brainstorm Implementation Details

### Source File Structure (.mat)

The Brainstorm source file contains two alternative representations:

**Kernel-only mode** (ImagingKernel):
- Field `ImagingKernel`: [Nsources x Nchannels] double matrix
- Source time courses computed on demand as: `source_amp = ImagingKernel * data`
- Preferred for all standard workflows; ~50x smaller than full results
- References head model file, surface file, and original data file by path

**Full results mode** (ImageGridAmp):
- Field `ImageGridAmp`: [Nsources x Ntime] double matrix
- Pre-computed source amplitudes for every time sample
- Only preferable when on-the-fly multiplication overhead is prohibitive (e.g., iterative interactive batch visualization)
- Approximate size: ~45 MB for 15,000 sources × 361 samples (600 ms recording) [APPROX]

**Additional fields common to both modes:**
- `GridLoc`: [Nsources x 3] Cartesian coordinates of source vertices in MRI coordinates
- `GridOrient`: [Nsources x 3] unit normal vectors (constrained model) or empty (unconstrained)
- `Comment`: descriptive string built from algorithm, measure, orientation, and regularization settings
- `History`: cell array of processing steps applied (critical for reproducibility)

### Brainstorm-Specific Naming Conventions

Source file comments encode the full analysis configuration:
- `"MN: MEG(Constr) 2018"` — Minimum norm, MEG, constrained orientation, computed 2018
- `"dSPM: EEG(Unconstr)"` — dSPM, EEG, unconstrained
- `"LCMV: MEG(Unconstr) PNAI"` — LCMV beamformer, unconstrained, PNAI output

### Scale Averaged dSPM Process

When dSPM is computed from an averaged ERP/ERF (N trials averaged before applying the inverse), the noise variance of the resulting dSPM map is 1/N rather than 1. The Brainstorm process `Process > Sources > Scale averaged dSPM` divides all dSPM values by sqrt(N), restoring single-trial noise scale. This correction is mandatory before comparing dSPM maps computed from averages with different trial counts.

Formula:
```
Corrected dSPM = dSPM_averaged / sqrt(N)
```

This correction must be applied before group-level analysis combining subjects with different numbers of valid trials.

### Pipeline Scripting Implications

In Brainstorm scripting (Tutorial 28), source estimation operates on output data filenames from Tutorial 21 (noisecov_*.mat, ndatacov_*.mat). The scripting function `bst_process('CallProcess', 'process_inverse_2018', ...)` accepts the following critical parameter fields:
- `InverseMeasure`: 'minimum_norm' | 'dspm2018' | 'sloreta' | 'lcmv'
- `SourceOrient`: 'fixed' | 'loose' | 'free'
- `ComputeKernel`: 1 (kernel only) | 0 (full results)
- `Loose`: value 0.1–0.6 if SourceOrient = 'loose'
- `SNR`: amplitude SNR value (default 3)

---

## Limitations and Assumptions

### Minimum Norm / dSPM / sLORETA

| Assumption | What it means | When it breaks |
|---|---|---|
| L2 minimum total source energy | Source distribution has minimum aggregate power | Concentrated, high-amplitude focal generators (e.g., large spike) are under-represented; distributed or deep sources are attenuated |
| Noise is Gaussian and stationary | Noise covariance C_n accurately characterizes all non-signal variance | During muscle artifact, ictal high-frequency activity, or electrode noise; violated in post-ictal states |
| Head model is accurate | Lead field L correctly describes sensor-source relationships | Post-surgical skull defects, metallic implants, incorrect electrode positions, skull conductivity anomalies |
| Sources are on the cortical surface | Generators are at white-gray matter boundary | Deep sources (hippocampus, thalamus, brainstem) are not represented; systematic mislocalization for mesial temporal epilepsy |
| Source geometry is fixed across trials | Same imaging kernel applies to all epochs | Head movement between sessions, pediatric head growth, changing electrode positions |
| Baseline is free of pathological activity | Normalization statistics are valid | Continuous spiking, subclinical seizures, high interictal discharge rates |

**What to do when assumptions break:**
- Deep sources: use volumetric source grid or hybrid model; apply depth-weighted MN variants; consider LCMV for oscillatory components
- Poor head model: re-examine BEM surfaces for topology errors; evaluate residuals (GoF < 80–85% warrants investigation); use individualized head model for post-surgical patients
- Non-stationary noise: re-estimate C_n from a noise epoch closer in time to the analysis window; use diagonal regularization as fallback
- Multiple spike types: cluster IEDs by scalp topography before averaging; analyze each cluster separately

### LCMV Beamformer

| Assumption | What it means | When it breaks |
|---|---|---|
| Spatially uncorrelated sources | No two generators have correlated activity time courses | Epileptic synchrony between bilateral or propagating sources (the fundamental epilepsy problem) |
| Data covariance is stable across analysis window | C_d computed during the window of interest represents a single brain state | Mixed ictal/non-ictal windows; non-stationary seizure propagation |
| Sufficient data for stable C_d estimation | At least 3–6 seconds of data at typical MEG sampling rates | Brief interictal events; short ictal onset windows |
| Orientation model matches true generators | For unconstrained: all orientation components contribute equally | Strongly oriented sources; constrained orientation ignores tangential components |

**What to do when assumptions break:**
- Correlated sources: use minimum norm methods; consider beamformer only for early-onset pre-propagation window
- Unstable C_d: use longer windows; apply median eigenvalue regularization; consider whether LCMV is the appropriate tool
- Insufficient data: minimum norm (which uses C_n from pre-task baseline) is more robust for short-window analysis

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer |
|---|---|---|---|
| Minimum Norm (MN) | Handles distributed sources; no data covariance required; robust to correlated sources; simple parameter (SNR) | Depth bias; all sources non-zero (not sparse); resolution ~10–20 mm PSF | Unknown or distributed generator; robust group analysis; evoked responses |
| dSPM | MN + partial depth correction; z-score output for group comparison; well-validated | Normalization interacts with trial averaging; not in native units | Statistical inference on source maps; multi-subject studies; interictal spike mapping |
| sLORETA | Zero localization error for single point sources (noise-free); units A·m | Spatially smoother than dSPM; over-smooths multiple sources | High-confidence single-source hypothesis; peak localization of IEDs |
| LCMV Beamformer | Data-adaptive; better spatial resolution for uncorrelated sources; depth sensitivity with good C_d | Suppresses correlated sources; requires stable data covariance; phase of norm not interpretable | Oscillatory/resting-state mapping; HFO localization; non-ictal gamma-band analysis |
| Dipole Modeling (equivalent current dipole) | Simple interpretation; classic clinical tool; matches BESA/CURRY workflows | Cannot handle distributed generators; overfits to single or few sources | Educational benchmarking; single strong focal IED with known generator |
| MNE-Python MNE/dSPM | Reference open-source implementation; same mathematical formulation as Brainstorm | Separate software ecosystem; Brainstorm GUI integration not available | Cross-validation of Brainstorm results; Python-based pipelines |
| FieldTrip dipole fitting | Alternative implementation; integrated with FieldTrip connectivity tools | Separate ecosystem; less automated GUI | Dipole validation; FieldTrip-based downstream analyses |
| sICAR / PCA-based decomposition | Data-driven; no head model required for decomposition step | Does not produce cortical surface maps natively; limited spatial specificity | Artifact separation; independent component analysis |

---

## Epilepsy Research Applications

**Research and education only. Not medical advice. All clinical decisions require qualified epileptologists and neurosurgeons.**

### Interictal Epileptiform Discharge (IED) Source Mapping

IED source mapping is the most established application of EEG/MEG source estimation in epilepsy research. The pipeline mirrors the evoked response pipeline in the tutorial: IEDs are marked as events, epoched around the spike peak (typically ±100 ms), averaged to improve SNR, and submitted to the inverse operator. The resulting source map localizes the peak of the averaged irritative zone.

Research reports suggest ESI of IEDs shows spatial concordance with the seizure onset zone (SOZ) in approximately 60–80% of temporal lobe epilepsy cases and somewhat lower concordance in extra-temporal epilepsy, with variation across studies by algorithm, patient selection, and reference standard.
[CITATION NEEDED: Plummer et al. (2019). Clin Neurophysiol or equivalent systematic review of ESI concordance with SOZ]

**Algorithm guidance for IED mapping:**
- dSPM is preferred over raw current density for interictal maps (depth correction, z-score interpretability)
- sLORETA is an alternative when a single focal source is strongly hypothesized
- Constrained orientation is appropriate for neocortical generators; loose or unconstrained for deep or amygdaloid generators
- SNR parameter should be increased (5–10) for high-amplitude IEDs compared to the auditory evoked response default of 3

### Single-Trial IED Propagation Analysis

Averaging IEDs assumes all events share the same generator. When IED topography varies across events — common in patients with multiple seizure onset zones, dual pathology, or IEDs that propagate variably — averaging blurs the source map. Single-trial source analysis (Step 5 of the tutorial) applies the imaging kernel to each IED epoch individually, enabling:
- Spatial clustering of IEDs by source location
- Temporal tracking of propagation across IED peak latencies
- Trial-by-trial correlation of source amplitude with behavioral or pharmacological variables

Research has shown that single-trial IED source variability encodes information about propagation direction and speed that is invisible in the averaged map.
[CITATION NEEDED: single-trial IED propagation analysis, e.g., Mégevand et al. Epilepsia or equivalent]

### Temporal Lobe Epilepsy and Depth Bias

Temporal lobe epilepsy (TLE) with hippocampal sclerosis presents a fundamental challenge for surface-based minimum norm imaging: the hippocampus, amygdala, and entorhinal cortex are not represented on the cortical surface source model. Source maps in TLE using standard minimum norm will show activity displaced toward the lateral temporal cortex or temporal pole, not in the true mesial generator territory. Researchers must:
1. Acknowledge this systematic mislocalization in all TLE source imaging studies
2. Consider a volumetric source grid or hybrid surface+subcortical model for mesial temporal generators
3. Use LCMV beamforming with data covariance estimated from the IED period as an alternative with better depth sensitivity
4. Validate source maps against available SEEG recordings when possible

### HFO Mapping with LCMV Beamformer

High-frequency oscillations (HFOs: ripples 80–250 Hz, fast ripples 250–500 Hz) are among the most specific biomarkers of the SOZ identified in the current research literature. MEG-based LCMV beamforming can identify gamma/HFO spatial distributions from scalp recordings. The data covariance C_d is computed from bandpass-filtered data in the HFO frequency range during an interictal segment with known HFO activity. The beamformer output PNAI map then highlights regions with elevated HFO-band power relative to the noise floor.

Research suggests that resecting the HFO-generating zone correlates with better surgical outcomes (Engel Class I), but this relationship is not deterministic and remains under active investigation.
[CITATION NEEDED: Zijlmans et al. (2017) or equivalent MEG beamformer HFO mapping in epilepsy]

**Important limitation:** PNAI maps from LCMV beamforming are power maps at each location independently, not connectivity maps. They show where oscillatory power is elevated but not how epileptic regions are coupled. Do not interpret PNAI maps as evidence for network connectivity.

### MRI-Negative Epilepsy

In MRI-negative focal epilepsy, ESI is the primary non-invasive spatial tool for generating localization hypotheses. Source maps showing focal maxima over structurally normal cortex are not automatically false positives — they may reflect genuine generators in radiologically invisible focal cortical dysplasia (FCD type I or type IIa). Research reports ESI concordance with SEEG-defined SOZ in approximately 50–70% of MRI-negative cases.
[CITATION NEEDED: Stefan et al. (2003) Brain or Téllez-Zenteno et al. (2010) equivalent for MRI-negative ESI]

When ESI maps and cortical thickness maps from FreeSurfer are examined in parallel, co-localization of source maxima with subtle cortical thickening or blurring of the gray-white junction boundary provides convergent structural-functional evidence for FCD even in MRI-negative cases.

### Regularization Choice for Ictal vs. Interictal Data

The default SNR amplitude = 3 is calibrated for averaged evoked responses with moderate SNR. Epilepsy-specific considerations:
- **Interictal spikes (high SNR, often 10–50x noise floor):** Increase SNR parameter (e.g., 5–10) or reduce lambda to produce sharper source maps. Validate with residual evaluation (GoF should remain >80%)
- **Ictal data (lower SNR due to artifact, distributed activity):** Use default or lower SNR (1–2) and expect broader source maps; interpret with awareness that ictal muscle artifact violates head model assumptions
- **Resting state (background EEG):** Default SNR = 3 appropriate for detecting subtle departures from baseline

### Surgery Outcome Research Context

ESI is evaluated as a presurgical tool in the Phase I non-invasive evaluation. The standard of care is multimodal concordance — ESI, PET hypometabolism, ictal SPECT, and scalp EEG evaluated together by a multidisciplinary team. No single modality, including ESI, guides surgical decisions in isolation.

When ESI localizes within the eventual resection zone, research suggests seizure-free outcomes (Engel Class I) are more likely, but this relationship is probabilistic and population-level, not deterministic for individual patients.
[CITATION NEEDED: systematic review of ESI-resection concordance and Engel outcomes]

---

## Connectivity Analysis Integration

Source estimation (Tutorial 22) is the indispensable prerequisite for all source-space connectivity analysis. The imaging kernel computed here feeds directly into:

- **Tutorial 23 (Scouts):** Cortical parcellation of source time series into anatomically defined ROIs; reduces 15,000-vertex space to tractable atlas-level connectivity nodes; sign flip correction required before region averaging
- **Tutorial 24 (Time-Frequency Analysis):** Single-trial source time series required for computing spectrograms of induced (non-phase-locked) activity in source space; averaging before TF eliminates induced components
- **Functional connectivity pipelines (coherence, PLV, wPLI, AEC, Granger causality):** All require single-trial source time series from Step 5 of this tutorial; the averaged source map from Steps 2–4 is inappropriate as connectivity input

**Critical warning for connectivity analysis:** The imaging kernel K introduces a fixed spatial covariance structure C_S = K * C_D * K' into all source estimates. This means:
1. Connectivity between nearby source vertices is inflated by leakage (kernel overlap)
2. The magnitude of leakage-induced spurious connectivity is proportional to the regularization parameter lambda
3. Leakage-robust measures (imaginary coherence, wPLI) or post-hoc corrections (AEC orthogonalization) are required before interpreting source-space connectivity

**Algorithm-connectivity matching:**

| Inverse method | Recommended connectivity approach | Key limitation |
|---|---|---|
| MN/dSPM | Parcellated imaginary coherence or wPLI; AEC with orthogonalization | Leakage between nearby vertices; use parcels not vertices |
| LCMV | Coherence or AEC between separated beamformer outputs | Correlated source suppression biases connectivity toward zero for coupled regions |
| Either method | Granger causality / MVAR on single-trial concatenated source series | Requires long single-trial segments; model order selection |

**Structural-functional connectivity integration:**
Source-space functional connectivity can be compared against diffusion tractography-derived structural connectivity (fractional anisotropy-weighted streamline counts between atlas parcels). Both matrices must use the same parcellation space (e.g., Desikan-Killiany atlas from FreeSurfer). The correspondence between structural and functional connectivity is imperfect at the individual level: polysynaptic functional coupling exists between structurally unconnected regions, and structural connections do not guarantee moment-to-moment functional coupling.

---

## Learning Path

**To understand this more deeply:**

- Study: Linear algebra foundations — matrix inversion, Woodbury identity, eigendecomposition, condition numbers (any standard linear algebra text)
- Study: Regularization theory — Tikhonov regularization, bias-variance tradeoff (Hansen P (1998). Rank-Deficient and Discrete Ill-Posed Problems. SIAM.)
- Study: EEG/MEG signal generation physics — quasi-static Maxwell equations, BEM forward model derivation (Hamalainen M et al. (1993). Magnetoencephalography — theory, instrumentation, and applications to noninvasive studies of the working human brain. Rev Mod Phys 65:413–497.)
- Read: Dale AM et al. (2000). Dynamic statistical parametric mapping: combining fMRI and MEG for high-resolution imaging of cortical activity. Neuron 26(1):55–67. [dSPM original paper]
- Read: Pascual-Marqui RD (2002). Standardized low-resolution brain electromagnetic tomography (sLORETA). Methods Find Exp Clin Pharmacol 24(Suppl D):5–12. [sLORETA original paper]
- Read: Van Veen BD et al. (1997). Localization of brain electrical activity via linearly constrained minimum variance spatial filtering. IEEE Trans Biomed Eng 44(9):867–880. [LCMV beamformer original paper]
- Read: Baillet S et al. (2001). Electromagnetic brain mapping. IEEE Signal Process Mag 18(6):14–30. [Comprehensive inverse problem review — CITATION NEEDED: verify exact reference]
- Read: Grech R et al. (2008). Review on solving the inverse problem in EEG source analysis. J NeuroEng Rehabil 5:25. [Comparative review of inverse methods — CITATION NEEDED: verify exact reference]
- Practice: Apply MN, dSPM, and LCMV to the same interictal spike dataset and compare source maps; note which algorithm produces deeper activation for temporal sources
- Practice: Vary the SNR/lambda parameter from 1 to 10 and observe the effect on spatial extent and peak amplitude of source maps
- Practice: Compute residuals for each configuration and plot GoF as a function of SNR

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Electromagnetic inverse problem | algorithm | The problem of inferring brain current generator distributions from EEG/MEG sensor measurements; fundamentally ill-posed because infinitely many source configurations produce identical sensor data. | forward model, lead field matrix, regularization, ill-posed | intermediate |
| Lead field matrix | algorithm | Matrix L of dimensions [Nchannels x Nsources] whose columns describe the sensor topography produced by a unit dipole at each source vertex; computed from the BEM head model and electrode positions. Also called gain matrix or forward matrix. | BEM head model, forward model, imaging kernel | intermediate |
| Imaging kernel | algorithm | The linear inverse operator K = (L'*C_n^-1*L + lambda*I)^-1 * L'*C_n^-1, dimensions [Nsources x Nchannels], that transforms sensor data into source amplitudes; stored in Brainstorm as ImagingKernel field to enable on-the-fly source computation. | minimum norm, lead field matrix, regularization | intermediate |
| Minimum norm estimation (MN) | algorithm | Source estimation method that finds the current distribution with minimum L2-norm (minimum total energy) consistent with observed sensor data; solves the ill-posed inverse problem with a smoothness prior; produces current density maps in pA·m. | dSPM, sLORETA, depth bias, imaging kernel | intermediate |
| dSPM | algorithm | Dynamical Statistical Parametric Mapping: MN estimate normalized vertex-by-vertex by the expected noise standard deviation sqrt(K_v*C_n*K_v'), producing dimensionless z-score source maps that partially correct for depth bias. (Dale et al., 2000, Neuron) | minimum norm, noise covariance, depth bias, z-score | intermediate |
| sLORETA | algorithm | Standardized Low Resolution Electromagnetic Tomography: MN estimate normalized by the resolution matrix diagonal R_vv, achieving zero localization error for single point sources in noise-free conditions; produces A·m units and spatially smoother maps than dSPM. (Pascual-Marqui, 2002) | minimum norm, dSPM, resolution matrix, depth bias | advanced |
| LCMV beamformer | algorithm | Linearly Constrained Minimum Variance spatial filter: data-adaptive spatial filter W(v) = C_d^-1*L(v)/(L(v)'*C_d^-1*L(v)) that passes activity from target location v with unit gain while minimizing total output power; uses data covariance rather than noise covariance; fails for correlated sources. | data covariance, PNAI, correlated source suppression, spatial filter | advanced |
| PNAI | statistics | Pseudo Neural Activity Index: LCMV beamformer output measure computed as (W'*C_d*W)/(W'*C_n*W); a z-score equivalent of source power normalized by noise power at each location; the "Pseudo" prefix distinguishes it from the theoretically derived NAI. | LCMV beamformer, NAI, beamformer | advanced |
| Tikhonov regularization | algorithm | Method for stabilizing the ill-posed inverse problem by adding lambda*I to the matrix being inverted: K = (L'*C_n^-1*L + lambda*I)^-1*L'*C_n^-1; lambda sets a floor on eigenvalues, preventing amplification of noise components below lambda*maximum_eigenvalue. | regularization, SNR parameter, imaging kernel, eigenspectrum | intermediate |
| Depth bias | algorithm | Systematic tendency of minimum norm imaging to assign more reconstructed power to superficial cortical sources than to deep sources of equal true amplitude; arises because superficial sources require less total energy to explain measured sensor data; clinically significant for hippocampal, insular, and orbital sources in epilepsy. | minimum norm, dSPM, sLORETA, source estimation | intermediate |
| Source leakage | connectivity | Spreading of reconstructed source activity from a true neural generator to neighboring or distant vertices by the inverse operator; causes spurious zero-lag correlations between source time series; quantified by the point-spread function PSF_i = K_i*L; requires imaginary coherence or AEC orthogonalization for valid connectivity. | imaging kernel, point-spread function, imaginary coherence, wPLI | advanced |
| Point-spread function (PSF) | algorithm | PSF_i = K_i * L: vector showing how a unit current dipole at location i is reconstructed after applying the inverse operator and projecting back through the forward model; ideal PSF is a delta function at i; in practice, a spatially blurred function whose width indicates leakage extent and spatial resolution. | source leakage, imaging kernel, lead field matrix | advanced |
| Constrained orientation | algorithm | Source dipole orientation fixed to be normal to the local cortical surface; biologically justified by pyramidal neuron columnar organization; reduces inverse problem unknowns by factor 3; fails for deep grey matter and for LCMV beamformer orientation-sensitive filtering. | cortical surface, source estimation, dipole orientation | beginner |
| Unconstrained orientation | algorithm | Three orthogonal current dipole components per source vertex; source amplitude displayed as vector norm S = sqrt(Sx^2+Sy^2+Sz^2); required for LCMV beamforming; triples problem size; phase information lost after norm computation. | LCMV beamformer, constrained orientation, loose orientation | intermediate |
| Loose orientation | algorithm | Source model with three dipole components per vertex but tangential components weighted by a loose parameter (0.1–0.6) relative to the surface-normal component; compromise between constrained and unconstrained; common value 0.2 for MEG pipelines. | constrained orientation, unconstrained orientation, source estimation | intermediate |
| Goodness of fit (GoF) | statistics | GoF = 1 - ||d - L*K*d||_F^2 / ||d||_F^2: fraction of sensor data variance explained by forward projection of source estimates; informal threshold ~80–85% for acceptable model quality; poor GoF indicates head model inaccuracy, missing deep sources, or source space mismatch. | residuals, forward model, source estimation | intermediate |
| Electromagnetic source imaging (ESI) | clinical | Application of EEG/MEG inverse methods to localize epileptic generators; used in Phase I pre-surgical evaluation to map the irritative zone from interictal epileptiform discharges; concordance with SOZ ~60–80% in TLE; research tool, not a standalone clinical diagnostic. | inverse problem, interictal epileptiform discharge, seizure onset zone, pre-surgical evaluation | intermediate |
| Interictal epileptiform discharge (IED) | clinical | Transient epileptic spike or spike-wave complex occurring between seizures; the primary signal analyzed in ESI for presurgical evaluation; generated by pathological hyperexcitability in the irritative zone surrounding the seizure onset zone. | seizure onset zone, irritative zone, spike-triggered averaging | beginner |
| Correlated source suppression | algorithm | Fundamental limitation of LCMV beamforming: when two neural generators have correlated activity, the beamformer interprets their cross-covariance as evidence for a combined source and suppresses both individual generators; most severe for epileptic synchrony and resting-state networks with high functional connectivity. | LCMV beamformer, functional connectivity, epileptic synchrony | advanced |
| Scale averaged dSPM | algorithm | Brainstorm process that divides averaged dSPM maps by sqrt(N) to restore single-trial noise variance scale; required because dSPM of an N-trial average has variance 1/N rather than 1; mandatory before comparing dSPM maps with different trial counts. | dSPM, averaging, normalization | intermediate |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 22 — Source Estimation](https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation)_
