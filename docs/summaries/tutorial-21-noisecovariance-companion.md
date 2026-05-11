# Technical Companion: Tutorial 21 — Noise and Data Covariance Matrices

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Linear algebra (matrix operations, eigendecomposition), basic statistics (covariance, positive semi-definiteness), signal processing fundamentals (Nyquist, stationarity), Tutorial 20 (Head Model Computation)
> **Source:** [Brainstorm Tutorial 21 — Noise and Data Covariance Matrices](https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance)
> **Medical disclaimer:** Research and education only. Not medical advice. No output from this document constitutes clinical guidance.

---

## Overview

Tutorial 21 addresses the statistical characterization of sensor-level noise that makes all linear electromagnetic source estimation possible. At its core, the tutorial constructs two covariance matrices — one from a noise or baseline recording, one from the active brain signal window — and deposits them into the Brainstorm subject database where they will be consumed by every subsequent inverse solution. The noise covariance matrix enables the whitening transform that pre-conditions the ill-posed source reconstruction problem: without it, the inverse solver cannot distinguish genuine brain signal from sensor noise and defaults to amplifying the noisiest channels. The data covariance matrix provides the spatial fingerprint of the active brain signal required by beamformer spatial filters (LCMV, DICS). Both matrices are estimated using the same sample covariance formula, but they are applied at fundamentally different points in the inverse pipeline and serve different computational roles. Understanding why these matrices are necessary, how they are estimated, where estimation goes wrong, and what regularization does when estimation is imperfect is the intellectual foundation for all source imaging in EEG, MEG, and simultaneous scalp-intracranial recordings.

---

## Mathematical Foundations

### Sample Covariance Estimation

**The problem:** The inverse problem of electromagnetic source localization requires knowledge of the statistical properties of sensor noise so that observations can be appropriately weighted. A sensor that is ten times noisier than its neighbors should contribute ten times less to the source estimate. The noise covariance matrix encodes both per-channel noise levels and inter-channel noise correlations, providing the complete second-order statistical characterization of the noise process.

**Mathematical formulation:**

```
C_n = (1 / T_noise) * F_noise * F_noise'
```

where the DC offset must first be removed from each segment. For a single continuous segment, this is:

```
F_centered = F_noise - mean(F_noise, along time axis)
C_n = F_centered * F_centered' / T_noise
```

| Variable | Definition | Units/Range |
|---|---|---|
| C_n | Noise covariance matrix | [Nchannels x Nchannels], units of (signal unit)^2 |
| F_noise | Data matrix from noise or baseline segment | [Nchannels x T_noise] |
| T_noise | Number of time samples in noise segment | Integer >= N*(N+1)/2 |
| N | Number of channels | Integer (e.g., 64, 256, 306) |
| (i,j) entry of C_n | Cov(noise_i, noise_j) | Cross-channel covariance |
| Diagonal entries | Per-channel noise variances | Always >= 0 |

**Derivation sketch:** The sample covariance is the maximum likelihood estimator (MLE) of the population covariance under the assumption that the noise is drawn from a zero-mean multivariate Gaussian distribution. The estimator is unbiased when the sample mean is known; when the mean must also be estimated from data, the unbiased version divides by (T_noise - 1) rather than T_noise. For T_noise >> N, the distinction is negligible. The matrix C_n is symmetric by construction (since F * F' is always symmetric) and positive semi-definite (since x' * F * F' * x = ||F'x||^2 >= 0 for any vector x). It is strictly positive definite (full rank) if and only if the rows of F_noise span all N dimensions, which requires T_noise >= N.

**Interpretation:** The (i,j) entry of C_n is the expected product of noise on channel i and noise on channel j at the same time point. If two channels share a common noise source (e.g., both reference the same noisy electrode), their off-diagonal term will be large and positive. If noise on two channels is statistically independent, the off-diagonal term approaches zero as T_noise grows. The diagonal entries are the per-channel noise variances: how much each channel fluctuates around its mean during the noise period.

---

### Full-Rank Requirement and the Minimum Sample Count

**The problem:** Inverting the noise covariance (required for whitening) demands that C_n be full rank, i.e., that all N eigenvalues be positive. A rank-deficient C_n has one or more zero eigenvalues and cannot be inverted without regularization.

**Mathematical formulation:**

```
Rank(C_n) = min(N, T_noise)

Full rank condition: T_noise >= N

Theoretical minimum for unique estimation of all N*(N+1)/2 independent entries:
T_noise >= N*(N+1)/2
```

| Variable | Definition | Units/Range |
|---|---|---|
| N | Number of channels | Integer |
| T_noise | Number of noise samples | Integer |
| N*(N+1)/2 | Number of unique entries in the upper triangle of C_n | Grows quadratically with N |

**Derivation sketch:** A symmetric N x N matrix has N*(N+1)/2 unique entries (N diagonal + N*(N-1)/2 upper-triangle off-diagonal). Each time sample provides N observations. To estimate all unique entries without mathematical degeneracy, one needs at least N*(N+1)/2 samples. This is the theoretical minimum; practical stability requires several multiples of this minimum because the sample covariance estimator has high variance when sample count is close to this floor.

**Practical implications:**

| Array size | Theoretical minimum | Recommended minimum |
|---|---|---|
| 64-channel EEG | 2,080 samples (2.1 s at 1 kHz) | 10,000–30,000 samples (10–30 s) |
| 128-channel EEG | 8,256 samples (8.3 s at 1 kHz) | 30,000–60,000 samples |
| 256-channel EEG | 32,896 samples (32.9 s at 1 kHz) | 60,000–120,000 samples |
| 306-channel MEG | 47,121 samples (47.1 s at 1 kHz) | 90,000–180,000 samples |
| 150-contact SEEG | 11,325 samples (11.3 s at 1 kHz) | 60,000 samples (60 s) |

---

### The Whitening Transform

**The problem:** Sensor arrays have heterogeneous noise levels. A minimum-norm source estimator that does not account for this heterogeneity will amplify noisy channels, producing source estimates dominated by noise rather than signal. Whitening transforms the data into a space where noise is isotropic (identity-distributed), allowing the inverse solver to apply a uniform regularization.

**Mathematical formulation:**

```
Whitened data:    F_white = C_n^{-1/2} * F
Whitened lead field:  L_white = C_n^{-1/2} * L

After whitening, the noise covariance of F_white is:
Cov(F_white) = C_n^{-1/2} * C_n * C_n^{-1/2} = I_N
```

| Variable | Definition | Units/Range |
|---|---|---|
| C_n^{-1/2} | Inverse square root of noise covariance (whitening matrix) | [N x N] |
| F | Original sensor data matrix | [N x T] |
| F_white | Whitened data matrix | [N x T], noise covariance = I |
| L | Lead field matrix from BEM head model | [N x 3*Ndipoles] |
| L_white | Whitened lead field | [N x 3*Ndipoles] |
| I_N | N x N identity matrix | Diagonal = 1, off-diagonal = 0 |

**Derivation sketch:** The matrix square root C_n^{1/2} is obtained from the eigendecomposition C_n = U * D * U', where U is the orthogonal matrix of eigenvectors and D is the diagonal matrix of eigenvalues. Then C_n^{1/2} = U * D^{1/2} * U', and C_n^{-1/2} = U * D^{-1/2} * U'. The inverse square root is well-defined only when all eigenvalues in D are strictly positive, which is why rank deficiency (zero or near-zero eigenvalues) requires regularization before the whitening can be applied.

**Geometric interpretation:** Whitening is equivalent to a change of basis into the noise eigenvector space, followed by normalization by the noise standard deviation along each eigenvector direction. In this transformed space, all noise directions are equally represented (unit variance, no cross-correlations). A minimum-norm estimator applied in the whitened space produces an estimate where equal-energy sources at different brain locations receive equal prior probability, rather than sources beneath noisier sensors being artificially suppressed.

---

### Tikhonov Regularization of the Covariance Matrix

**The problem:** When the sample covariance is ill-conditioned (eigenvalues spanning many orders of magnitude), direct inversion amplifies the smallest eigenvalues enormously, introducing large estimation errors. Regularization adds a controlled amount of "artificial noise" to stabilize inversion at the cost of some spatial resolution.

**Mathematical formulation:**

```
Tikhonov (diagonal loading) regularization:

C_n_reg = C_n + alpha * (trace(C_n) / N) * I_N

where:
  alpha = regularization fraction (e.g., 0.1 = 10%)
  trace(C_n) / N = mean eigenvalue (mean per-channel variance)

The regularized inverse:
C_n_reg^{-1} = (C_n + alpha * lambda_mean * I)^{-1}
```

| Variable | Definition | Units/Range |
|---|---|---|
| alpha | Regularization fraction | [0, 1]; typically 0.01–0.10 in Brainstorm |
| trace(C_n) | Sum of diagonal entries = sum of all eigenvalues | Same units as diagonal entries |
| lambda_mean | Mean eigenvalue = trace(C_n)/N | Mean per-channel noise variance |
| I_N | N x N identity matrix | — |

**Derivation sketch:** The trace-normalized regularization ensures that the added term scales with the average channel noise level rather than being an absolute constant. This makes the regularization adaptive to the amplitude of the data. The condition number of C_n_reg is bounded above by (lambda_max + alpha*lambda_mean) / (lambda_min + alpha*lambda_mean), which is substantially smaller than the condition number of C_n when lambda_min is near zero. The cost is that the smallest eigenvectors (the ones that provided the most noise-whitening power for correlated noise sources) are blended with the identity, partially losing their spatial noise-discrimination ability.

**Ledoit-Wolf shrinkage:** An analytically optimal regularization that minimizes the mean squared error between the sample covariance and the true population covariance, under Gaussian assumptions. The shrinkage parameter is set analytically from the data rather than by user choice. [CITATION NEEDED: Ledoit O, Wolf M. (2004). A well-conditioned estimator for large-dimensional covariance matrices. Journal of Multivariate Analysis.]

**Important note for Brainstorm users:** Brainstorm stores the raw (unregularized) sample covariance in the noisecov_*.mat file. Regularization is applied in the source estimation step (Tutorial 22) via the "Regularize noise covariance" parameter. The raw covariance and the regularization fraction are logically separate.

---

### LCMV Beamformer Spatial Filter

**The problem:** Unlike minimum-norm methods that require only the noise covariance, the LCMV (Linearly Constrained Minimum Variance) beamformer needs both the noise covariance (for stability) and the data covariance (for spatial filter design). The beamformer constructs an optimal spatial filter for each source location that maximizes the signal-to-noise ratio from that location while minimizing total output variance.

**Mathematical formulation:**

```
Data covariance:
C_d = F_active * F_active' / T_active

LCMV spatial filter weight vector for source at location r with lead field l(r):
W(r) = [l(r)' * C_d^{-1} * l(r)]^{-1} * l(r)' * C_d^{-1}

LCMV source time series:
s(r, t) = W(r) * F(t)

Neural Activity Index (normalized beamformer power):
NAI(r) = power(s(r)) / noise_power(r)
       = [l(r)' * C_d^{-1} * l(r)]^{-1} / [l(r)' * C_n^{-1} * l(r)]^{-1}
```

| Variable | Definition | Units/Range |
|---|---|---|
| C_d | Data covariance matrix | [N x N], units (signal unit)^2 |
| F_active | Data matrix from active signal window | [N x T_active] |
| l(r) | Lead field vector for source at location r | [N x 1], computed from BEM |
| W(r) | LCMV spatial filter weight vector | [1 x N] |
| s(r, t) | Estimated source time series at location r | Scalar time series |
| NAI(r) | Neural Activity Index at r | Dimensionless; > 1 indicates signal |

**Derivation sketch:** The LCMV filter is derived by solving the constrained optimization: minimize W'*C_d*W (total output variance) subject to W'*l(r) = 1 (unit gain constraint — pass activity from location r without distortion). Using Lagrange multipliers, the unconstrained minimum of the Lagrangian W'*C_d*W - lambda*(W'*l(r) - 1) with respect to W yields W = C_d^{-1}*l(r)*lambda, and substituting the constraint gives lambda = [l(r)'*C_d^{-1}*l(r)]^{-1}, producing the formula above.

**Source correlation problem:** LCMV beamformers assume that source activity at different locations is uncorrelated. When two spatially separated brain sources have correlated time series (as commonly occurs in epilepsy with synchronized interictal discharges or propagating seizures), the beamformer spatial filter partially cancels both sources rather than localizing them independently. This is a fundamental limitation of all beamformer methods and is particularly consequential in epilepsy, where synchrony is pathognomonic. [CITATION NEEDED: Van Veen BD et al. (1997). Localization of brain electrical activity via linearly constrained minimum variance spatial filtering. IEEE Transactions on Biomedical Engineering.]

---

### DICS Beamformer and the Cross-Spectral Density Matrix

**The problem:** For oscillatory activity, the frequency-domain analog of LCMV — the Dynamic Imaging of Coherent Sources (DICS) beamformer — provides better-resolved spatial filters for narrowband signals and directly enables frequency-specific connectivity analysis.

**Mathematical formulation:**

```
Cross-spectral density matrix at frequency f:
C_d(f) = E[X(f) * X(f)^H]

where X(f) = DFT(F_active) is the [N x 1] Fourier coefficient vector at frequency f,
and ^H denotes conjugate transpose.

DICS spatial filter at frequency f:
W(r, f) = [l(r)' * C_d(f)^{-1} * l(r)]^{-1} * l(r)' * C_d(f)^{-1}

Imaginary coherence between sources at r1 and r2:
iCoh(r1, r2, f) = Im(s(r1,f) * conj(s(r2,f))) / sqrt(|s(r1,f)|^2 * |s(r2,f)|^2)
```

| Variable | Definition | Units/Range |
|---|---|---|
| X(f) | Complex Fourier coefficient at frequency f | [N x 1] complex vector |
| C_d(f) | Cross-spectral density matrix at frequency f | [N x N] complex Hermitian matrix |
| ^H | Conjugate transpose | — |
| iCoh | Imaginary coherence | [-1, 1]; immune to zero-lag volume conduction |

**Interpretation:** The imaginary coherence discards the real part of the cross-spectrum, which contains zero-lag contributions from volume conduction, and retains only the non-zero-lag phase relationship that is attributable to genuine time-lagged neural interactions. This property makes iCoh an important connectivity metric for scalp EEG, where volume conduction inflates zero-lag coherence artifactually.

---

## Signal Processing and Neuroimaging Concepts

### Noise Stationarity

**What it is:** A stochastic process is stationary if its statistical properties (mean, variance, covariance structure) do not change over time. The sample covariance estimator assumes that the data used to estimate C_n is a realization of a stationary process.

**Why Brainstorm does it this way:** Brainstorm estimates a single noise covariance matrix per subject, implicitly assuming that the noise statistics are stable across the entire recording session. This is a necessary simplification: computing a time-varying noise covariance would require a fundamentally different inverse framework.

**Key parameters and their effect:**
- Block-by-block baseline correction: removes the mean separately from each discontinuous segment, reducing the influence of DC drift on the off-diagonal covariance structure.
- Global baseline correction: removes one grand mean from the entire window; appropriate when the window is a single continuous segment with stable DC.

**Edge cases:** In SEEG recordings over multiple days post-implantation, electrode impedances drift as tissue reaction evolves. In epilepsy patients with strongly state-dependent activity (e.g., dramatically different noise during sleep vs. wakefulness), a single C_n estimated from a short rest window may not represent the noise during the task recording. Researchers should consider serial C_n estimation across sessions and test sensitivity of source maps to this choice.

---

### IED Contamination and Its Effect on the Covariance Matrix

**What it is:** An interictal epileptiform discharge (IED) is a large-amplitude, spatially structured transient event. When present in the noise window, it contributes its outer product F_IED * F_IED' to the sum that forms C_n, inflating the covariance entries for channels overlying the discharge generator.

**Quantitative illustration:** Consider a 10-second baseline (T = 10,000 samples at 1 kHz). A single 150 ms IED (150 samples) of amplitude A occupying channels over the epileptogenic zone contributes a rank-1 term proportional to A^2 * 150 / 10,000 = 0.015 * A^2 to C_n. If A is 10 times the background noise standard deviation (a conservative estimate for interictal spikes), this term contributes 100 * 0.015 = 1.5 times the background variance to the affected channels — potentially doubling the apparent noise variance for the channels most relevant to epileptogenic zone localization.

**Downstream consequence:** Inflated noise variance in epileptogenic-zone channels causes the whitening matrix C_n^{-1/2} to downweight those channels. The inverse solver then reconstructs sources primarily from unaffected channels, shifting the estimated source away from the epileptogenic zone. This is a systematic, not random, error: it biases every source map in the same direction and produces no warning message.

**Mitigation:**
1. Visual inspection of the baseline window before covariance computation.
2. Automated IED detection (MNI detector, EEGLAB FASTER, or custom algorithms) followed by expert review.
3. Marking detected IEDs as bad segments, which Brainstorm excludes from covariance estimation.
4. If insufficient clean data remains after IED rejection, consider diagonal regularization or the identity matrix fallback with explicit documentation of the limitation.

---

### Reference Scheme Consistency

**What it is:** The reference montage (average reference, linked mastoids, bipolar, etc.) determines the spatial structure of the data and therefore the off-diagonal structure of the covariance matrix.

**Why it matters:** A covariance matrix computed on monopolar SEEG data is structurally different from one computed on bipolar SEEG data, because bipolar derivation subtracts adjacent contacts and eliminates common-mode signals. If C_n is estimated on one reference scheme and source estimation is run on another, the whitening step applies an incompatible transformation, silently degrading inverse solution quality.

**Rule:** The reference scheme must be identical between C_n estimation and source estimation. For scalp EEG beamformer connectivity, average reference is standard; this should be applied before both covariance steps.

---

### Rank Deficiency, Condition Number, and Numerical Stability

**What it is:** The condition number of a matrix is the ratio of its largest to smallest eigenvalue. A well-conditioned matrix has a condition number close to 1; an ill-conditioned matrix has a very large condition number, meaning that small errors in the data propagate into large errors in the inversion.

**Practical consequence:** A noise covariance estimated from T_noise < N samples will be rank-deficient (minimum eigenvalue = 0, condition number = infinity). Even with T_noise > N, if T_noise is only modestly above N, the condition number may be so large that direct inversion produces numerically unstable whitening. Regularization reduces the condition number at the cost of introducing a bias toward spatially uniform noise (the identity matrix component).

**For epilepsy datasets:** High-channel-count SEEG implants combined with limited clean baseline availability create the worst-case scenario for condition number. When the available clean window barely exceeds the minimum sample count, the condition number will be large, and the amount of regularization required in Tutorial 22 will need to be correspondingly increased. This tradeoff between stability and spatial resolution should be explicitly reported in publications.

---

## Brainstorm Implementation Details

**File structure:** Both the noise covariance (noisecov_*.mat) and data covariance (ndatacov_*.mat) are stored as MATLAB .mat files with the following internal fields:
- The covariance matrix itself: [N x N] double-precision floating point
- The fourth moment matrix: [N x N] higher-order statistic characterizing non-Gaussianity of the noise distribution
- Sample count (NoiseSamples): integer recording how many time samples contributed to the estimate
- Subject and condition metadata linking the file to the correct database node

The fourth moment matrix stores E[(n_i^2)(n_j^2)] - E[n_i^2]*E[n_j^2], characterizing kurtosis across channel pairs. This is relevant for advanced non-Gaussian noise models. [UNCERTAIN: the extent to which current Brainstorm inverse solvers actively exploit the fourth moment versus storing it for future use is not fully documented in the source tutorial.]

**Database linkage:** The noise covariance is linked at the subject level, meaning it is shared across all conditions and recordings under that subject node. If noise conditions differ substantially across recording sessions (different day, different electrode impedances, different environmental noise), researchers should create separate subject nodes per session in the Brainstorm database rather than sharing a single C_n.

**Regularization location in pipeline:** Brainstorm applies regularization to C_n during the source estimation step (Tutorial 22), not during C_n computation. The noisecov_*.mat file always stores the raw sample covariance. The "Regularize noise covariance" parameter in Tutorial 22's inverse solver interface (expressed as a fraction of the mean eigenvalue, e.g., 0.1 = 10% of mean eigenvalue added to diagonal) is where regularization is controlled. Users working with short or contaminated baselines should increase this fraction accordingly.

**Pipeline scripting implications:** In Brainstorm scripting (Tutorial 28), the process_noisecov function accepts a list of channel files and a data file, extracts the time window, computes C_n = F*F'/T, and writes the noisecov_*.mat file. The same function handles data covariance estimation with different parameter flags. When building automated pipelines for multi-subject epilepsy studies, the baseline window selection (start time, end time, bad segment list) must be specified per-subject because epilepsy patients have patient-specific IED patterns and variable clean baseline availability.

---

## Limitations and Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| Noise stationarity | C_n estimated from baseline represents noise during the task recording | Multi-day SEEG, changing electrode impedances, state-dependent noise (sleep vs. wake), post-ictal periods |
| Independence of noise and signal | The baseline window contains no brain activity of interest | IEDs in baseline window; post-ictal suppression; near-continuous HFOs in FCD |
| Sufficient sample count | T_noise >= N*(N+1)/2 ensures full-rank estimation | Short baselines, high IED burden reducing usable clean data, high-density arrays |
| Consistent reference scheme | Same montage used for C_n and for source estimation | SEEG reference switching between sessions; EEG re-referencing applied inconsistently |
| Gaussian noise distribution | MLE optimality of sample covariance | Biological noise sources (muscle, cardiac, respiratory) are strongly non-Gaussian; outlier events inflate covariance |
| Head model accuracy | C_n is consumed via the lead field; BEM errors propagate into source estimates | Skull segmentation errors (frontal sinuses), SEEG post-implantation edema, brain shift |
| Single covariance for all time | One C_n matrix characterizes all of the recording | Epilepsy non-stationarity, changing brain states, prolonged recordings |

**What to do when assumptions break:**
- Stationarity violated: estimate separate C_n per recording session or brain state; test sensitivity of source maps to C_n choice.
- IED contamination unavoidable: use diagonal regularization (alpha 0.1–0.3), document explicitly, treat source maps as having increased localization uncertainty.
- Insufficient clean data: apply Ledoit-Wolf shrinkage or increase Tikhonov alpha; report the number of clean samples used alongside the minimum requirement.
- Non-Gaussian noise: consider robust covariance estimators (minimum covariance determinant) for offline pipelines; note this is not currently a GUI option in Brainstorm.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Sample covariance (Brainstorm default) | Unbiased; captures full spatial noise structure; computationally simple | Requires T >= N*(N+1)/2 samples; sensitive to outliers/IEDs; poor for high N relative to T | When clean baseline is long relative to channel count |
| Identity matrix (No noise modeling) | Always available; zero computation; no contamination risk | Assumes equal, uncorrelated noise on all channels (almost never true); degrades source localization for any heterogeneous array | Last resort only; document as limitation |
| Tikhonov-regularized sample covariance | Numerically stable inversion; controllable tradeoff between resolution and stability | Introduces bias toward spatially uniform noise; optimal alpha not analytically determined | Short baselines; high channel count; post hoc adjustment feasible |
| Ledoit-Wolf shrinkage estimator | Analytically optimal regularization; no user-set parameter | Assumes Gaussian noise; computationally heavier | Large-scale MEG/EEG studies where automation is needed |
| Diagonal covariance (per-channel variance only) | Robust to off-diagonal estimation error; stable even with short baselines | Ignores cross-channel noise correlations (reference noise, common amplifier noise) | When correlated noise sources are known to be absent |
| Robust covariance estimator (Minimum Covariance Determinant) | Resistant to outliers and IED contamination | Computationally expensive; not currently available as Brainstorm GUI option | High-IED-burden recordings processed offline with custom MATLAB scripts |
| MEG empty-room recording | Captures true environmental noise without biological contamination | Not applicable to scalp EEG or SEEG (no analogue to empty room for biological tissue) | MEG recordings only; standard gold standard for MEG C_n |

---

## Epilepsy Research Applications

**Non-invasive seizure onset zone localization (Phase I evaluation).** EEG source imaging and MEG source imaging are deployed in Phase I pre-surgical evaluation to non-invasively identify the seizure onset zone before committing to invasive monitoring. Research studies report that concordance between source imaging results and the final resection zone correlates with better surgical outcomes. [CITATION NEEDED: Systematic review of ESI/MEG concordance with surgical outcome and Engel classification — specify journal and year.] All such applications are investigational.

**Ictal LCMV beamforming.** When the data covariance is estimated from the ictal recording window, the LCMV spatial filter adapts to the spatial pattern of seizure activity. Research groups report that ictal beamformer power maps can identify the ictal onset zone in temporal lobe epilepsy with accuracy comparable to or exceeding dipole fitting. [CITATION NEEDED: LCMV beamformer ictal source imaging in temporal lobe epilepsy — specify paper.] Seizures must be sufficiently long (minimum 30 seconds of rhythmic ictal activity) for a stable C_d estimate; short seizures and rapidly evolving ictal patterns remain problematic.

**Interictal spike source imaging.** The data covariance computed from interictal spike windows captures the spatial signature of IED generators. Research in temporal lobe epilepsy reports beamformer spike source imaging concordant with MRI-confirmed hippocampal sclerosis in the majority of cases. [CITATION NEEDED: Beamformer source imaging vs. hippocampal sclerosis concordance in TLE.] For this application, the data covariance must be estimated from the spike window while the noise covariance comes from a separate IED-free baseline — the two windows must not overlap.

**Resting-state epileptic network mapping.** For drug-resistant epilepsy (DRE), defined by the ILAE 2010 criteria as failure of adequate trials of two tolerated, appropriately chosen antiseizure drug schedules [Kwan P et al. (2010). Definition of drug resistant epilepsy. Epilepsia.], source imaging of resting-state networks using LCMV or DICS beamformers is under investigation as a tool for characterizing the epileptogenic network. [CITATION NEEDED: Resting-state beamformer connectivity in DRE patients — specify paper.] These analyses are investigational. The data covariance for resting-state analysis should be estimated from prolonged IED-free rest (60–120 seconds preferred); in DRE patients with high IED burden this may require extensive baseline screening.

**Multimodal integration with DTI tractography.** Source-space beamformer power maps and pairwise connectivity estimates derived from C_n and C_d can be registered to DTI white matter tract atlases to investigate structure-function coupling in the epileptogenic network. Research combining beamformer-derived ictal functional connectivity with diffusion-MRI structural connectivity is investigating improved SOZ localization accuracy in DRE. [CITATION NEEDED: Multimodal beamformer + tractography epilepsy localization studies.] All such approaches are investigational and preliminary; results have not been replicated in multi-centre prospective trials as of 2026.

**Focal Cortical Dysplasia (FCD) — specific challenge.** FCD generates continuous or near-continuous HFOs and periodic epileptiform activity. In severe FCD, there may be no truly clean baseline. Researchers working with FCD datasets should consider narrowband C_n estimation from frequency bands known to be artifact-free, use of empty-room MEG recording where MEG is available, and explicit documentation of the noise estimation limitations. [CITATION NEEDED: Frauscher B et al. High-frequency oscillations in focal cortical dysplasia. Epilepsia.]

**MRI-negative epilepsy — heightened methodological standards.** In patients without a visible lesion on MRI, there is no structural imaging anchor to detect that a noise covariance error has produced an artifactual source map. The quality standards for noise covariance estimation are therefore most consequential precisely in these patients. Pre-specification of the baseline selection protocol, documentation of clean sample count, and sensitivity analyses with alternative noise windows are minimum methodological standards for MRI-negative epilepsy source imaging studies.

---

## Connectivity Analysis Integration

The noise and data covariance matrices computed in Tutorial 21 are the direct upstream inputs to every beamformer-based connectivity analysis in the Brainstorm pipeline. The integration operates at three levels:

**Level 1 — Whitening for MNE-family connectivity.** The noise covariance whitens the data before minimum-norm source estimation (Tutorial 22). Source-level time series extracted at scout locations (Tutorial 23) are then used to compute pairwise connectivity metrics (Tutorial 24 time-frequency, or dedicated connectivity pipeline). The quality of these source-level time series depends on C_n quality.

**Level 2 — Beamformer spatial filter for LCMV/DICS connectivity.** Both C_n and C_d are consumed by the LCMV beamformer to produce source-space time series with maximized spatial resolution. Pairwise connectivity (coherence, phase-locking value, weighted phase-lag index, amplitude envelope correlation) between LCMV source time series at atlas-defined nodes constitutes a functional connectivity graph. Every edge weight in this graph inherits the quality of C_n and C_d. Biased covariances produce spatially structured connectivity errors, not random noise — they systematically inflate or deflate coherence in specific brain regions with similar lead-field topographies.

**Level 3 — Graph-theoretic epilepsy network analysis.** Connectivity graphs derived from beamformer source time series can be analyzed with graph-theoretic methods (degree, clustering coefficient, path length, betweenness centrality) to characterize the epileptogenic network. The hub hypothesis in epilepsy posits that the seizure onset zone functions as a betweenness-centrality hub. Hub detection is only as reliable as the underlying spatial filters — making C_n and C_d quality directly relevant to the validity of network-level conclusions about the SOZ. A biased C_d systematically distorts degree distributions and may produce false-positive hub identification in regions with high lead-field similarity to the true SOZ.

---

## Learning Path

**To understand this more deeply:**

- Study: Linear algebra — eigendecomposition, matrix inverses, condition number, positive definiteness. A thorough treatment in the neuroimaging context is provided in [CITATION NEEDED: Golub GH, Van Loan CF. Matrix Computations. Johns Hopkins University Press.]
- Study: The theory of ill-posed inverse problems and Tikhonov regularization. [CITATION NEEDED: Tikhonov AN, Arsenin VY. Solutions of Ill-Posed Problems. V.H. Winston and Sons.]
- Read: Hämäläinen MS, Ilmoniemi RJ. (1994). Interpreting magnetic fields of the brain: minimum norm estimates. Medical & Biological Engineering & Computing. — foundational MNE derivation.
- Read: Van Veen BD, van Drongelen W, Yuchtman M, Suzuki A. (1997). Localization of brain electrical activity via linearly constrained minimum variance spatial filtering. IEEE Transactions on Biomedical Engineering. — LCMV beamformer derivation.
- Read: Gross J et al. (2001). Dynamic imaging of coherent sources: studying neural interactions in the human brain. PNAS. — DICS beamformer derivation.
- Read: Ledoit O, Wolf M. (2004). A well-conditioned estimator for large-dimensional covariance matrices. Journal of Multivariate Analysis. — optimal shrinkage regularization.
- Read: Baillet S, Mosher JC, Leahy RM. (2001). Electromagnetic brain mapping. IEEE Signal Processing Magazine. — comprehensive review connecting head models, covariance, and inverse methods.
- Practice: Compute the noise covariance on the same dataset using three different baseline windows (with IEDs included, with IEDs excluded, and using the identity matrix). Visualize the covariance matrices as images and compare the resulting source maps from Tutorial 22 to understand how each choice propagates into source localization.
- Practice: For a 64-channel EEG dataset, compute the noise covariance from baselines of increasing duration (1 s, 5 s, 10 s, 30 s) and compare the condition number and the resulting source map spatial resolution to develop intuition for the stability-resolution tradeoff.

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Noise covariance matrix | statistics | Square [N x N] matrix encoding the statistical covariance of sensor noise, estimated as C_n = F_noise * F_noise' / T_noise. Diagonal entries are per-channel noise variances; off-diagonal entries describe correlated noise between channel pairs. Used to whiten sensor data before source estimation. | whitening, sample covariance, regularization, inverse problem | intermediate |
| Data covariance matrix | statistics | Square [N x N] matrix encoding the spatial covariance of active brain signal, estimated from the recording window of interest. Required by beamformer source methods (LCMV, DICS); describes how brain-generated signals project across the sensor array. | LCMV beamformer, DICS beamformer, spatial filter, noise covariance matrix | intermediate |
| Whitening transform | algorithm | Pre-multiplication of sensor data and lead field by the inverse square root of the noise covariance: F_white = C_n^{-1/2} * F. After whitening, the noise covariance of the transformed data equals the identity matrix, placing all sensors on a common noise scale before inverse solving. | noise covariance matrix, minimum norm estimate, preconditioning | intermediate |
| LCMV beamformer | algorithm | Linearly Constrained Minimum Variance spatial filter that estimates source time series by solving: minimize W'*C_d*W subject to W'*l(r)=1. The optimal filter is W(r) = [l(r)'*C_d^{-1}*l(r)]^{-1} * l(r)'*C_d^{-1}. Requires both data and noise covariance matrices. | data covariance matrix, spatial filter, source estimation, DICS beamformer | advanced |
| DICS beamformer | algorithm | Dynamic Imaging of Coherent Sources: frequency-domain beamformer that applies the LCMV filter principle to the cross-spectral density matrix C_d(f) = E[X(f)*X(f)^H]. Enables frequency-specific source localization and connectivity mapping, particularly via imaginary coherence. | cross-spectral density, LCMV beamformer, imaginary coherence, connectivity | advanced |
| Tikhonov regularization | algorithm | Diagonal loading regularization applied to an ill-conditioned covariance matrix before inversion: C_reg = C + alpha*(trace(C)/N)*I. Stabilizes inversion at the cost of biasing toward spatially uniform noise. Alpha is the regularization fraction, set in Brainstorm's source estimation interface. | condition number, rank deficiency, noise covariance matrix | advanced |
| Rank deficiency | statistics | A covariance matrix is rank-deficient when it has one or more zero eigenvalues, arising when sample count T < N (number of channels). Rank-deficient matrices cannot be inverted without regularization. Minimum sample count for full rank: N*(N+1)/2. | noise covariance matrix, regularization, condition number | intermediate |
| Fourth moment matrix | statistics | Higher-order statistical matrix stored in Brainstorm's noisecov_*.mat file alongside the covariance. Characterizes the kurtosis (departure from Gaussianity) of the noise distribution across channel pairs. Relevant for non-Gaussian noise models. | noise covariance matrix, kurtosis, noisecov_*.mat | advanced |
| Interictal epileptiform discharge (IED) | clinical | Spike or sharp wave occurring in EEG/SEEG between seizures, generated by abnormally synchronized neurons near the epileptogenic zone. IED contamination of the noise baseline inflates covariance entries for channels overlying the generator, systematically biasing inverse solutions away from the epileptogenic zone. | epileptogenic zone, seizure onset zone, noise covariance matrix, baseline contamination | intermediate |
| Sample covariance estimator | statistics | Maximum likelihood estimator of the population covariance under Gaussian assumptions: C = F*F'/T where F is the zero-mean data matrix and T is sample count. Unbiased for known mean; slightly biased when mean is estimated from data (bias-corrected version divides by T-1). | noise covariance matrix, data covariance matrix, positive semi-definite | intermediate |
| Neural Activity Index (NAI) | algorithm | Normalized beamformer output power: NAI(r) = [l(r)'*C_d^{-1}*l(r)]^{-1} / [l(r)'*C_n^{-1}*l(r)]^{-1}. Ratio of signal power to noise power at each source location; values > 1 indicate greater signal than noise. Used to produce beamformer source maps. | LCMV beamformer, data covariance matrix, noise covariance matrix | advanced |
| Cross-spectral density matrix | statistics | Frequency-domain analog of the data covariance: C_d(f) = E[X(f)*X(f)^H], where X(f) is the Fourier transform of the data and ^H is conjugate transpose. Contains complex-valued entries encoding both coherence magnitude and phase relationships between sensors at frequency f. | DICS beamformer, imaginary coherence, data covariance matrix | advanced |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 21 — Noise and Data Covariance Matrices](https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance)_
