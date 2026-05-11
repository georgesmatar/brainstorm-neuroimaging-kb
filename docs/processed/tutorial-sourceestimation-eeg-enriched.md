---
agent: eeg-seeg-expert
source_tutorial: sourceestimation
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 22 — Source Estimation

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
---

## Signal Processing Context

Source estimation — also called the electromagnetic inverse problem — is the process of inferring
the spatial distribution of neural current generators inside the brain from measurements recorded
at the scalp or intracranial electrodes. This tutorial addresses the core computational challenge
of epilepsy and cognitive neuroscience: the sensor data is the result of a linear mixing process
determined by the head geometry and tissue conductivities (the forward model), and the task is
to undo that mixing.

The inverse problem is fundamentally ill-posed: there are infinitely many source configurations
that produce identical sensor measurements. Every algorithm described in this tutorial (minimum
norm, dSPM, sLORETA, LCMV beamformer) solves this underdetermined system by imposing different
mathematical constraints. Understanding which constraint is physically and neurophysiologically
appropriate for a given dataset — resting state vs. evoked, single source vs. distributed network,
superficial cortex vs. deep limbic structures — is the most consequential methodological decision
in source analysis. For epilepsy specifically, the wrong choice can displace the apparent
epileptogenic zone by centimeters.

[EXPERT NOTE: EEG source localization for seizure onset zone identification is substantially
harder than MEG due to skull conductivity smearing, making algorithm choice, head model quality,
and regularization even more impactful.]

## Step-by-Step Expert Notes

### Step 1: Choose Source Estimation Approach

**What is actually happening (signal perspective):**
The forward model produces a lead field matrix L (also called the gain matrix) of dimensions
[Nchannels x Nsources]. Each column of L describes how a unit dipole at one cortical vertex
projects onto every sensor. Source estimation inverts this system: given observed sensor data d,
find source amplitudes w such that L*w approximates d. The three algorithm families differ in
what additional constraint they use to make the solution unique.

Minimum norm (MN) imposes minimum total L2 energy: among all source distributions that fit the
data, choose the one with the smallest total power. This is a mathematically tractable convex
optimization solved in closed form, but the solution has a well-known depth bias: superficial
sources (those whose dipoles project strongly to many sensors) require less total energy to explain
the data than deep sources, so the algorithm systematically favors superficial reconstructions.

dSPM (Dale et al., 2000) rescales the MN estimate by a noise normalization factor derived from
the noise covariance matrix. The result is dimensionless and interpretable as a statistical
z-score: at each vertex, the estimate is divided by the expected standard deviation of that
vertex's reconstruction noise. This removes the depth bias in the noise floor (superficial
sources have larger noise amplitudes), making the z-score map more uniformly sensitive across
depth.

sLORETA (Pascual-Marqui, 2002) applies a related but distinct spatial normalization that produces
a measure with units A-m and provably zero localization error for single point sources in the
noise-free case. In practice with noisy EEG data, sLORETA produces spatially smoother maps than
dSPM. The smoothness is sometimes desirable for visualizing distributed networks but can obscure
closely spaced sources.

LCMV beamforming uses the observed data covariance C_d rather than a noise covariance model.
It designs a spatial filter W for each target location that passes activity from that location
with unit gain while minimizing total output power. The filter is data-adaptive: it exploits
the actual spatial statistics of ongoing brain activity. This makes LCMV particularly powerful
for oscillatory signals (gamma, beta, theta bands) in resting-state or ictal recordings, because
the data covariance captures the actual interference structure.

**Common mistakes:**
The most serious error is treating dSPM z-scores as raw current density values and averaging
them across subjects or trials without understanding the normalization. dSPM z-scores cannot be
averaged in the same way as current density maps because the denominator changes with noise level.
Averaging dSPM maps across N trials produces a map whose variance is 1/N, not 1 — see Step 4.
A second common mistake is applying MN to ictal data expecting it to localize the seizure onset
zone: during a seizure, many distributed generators are simultaneously active and correlated,
violating the implicit sparsity assumption of minimum norm.

**SEEG-specific notes:**
When SEEG depth electrode recordings are available, source estimation can in principle be applied
to intracranial data, but the geometry is fundamentally different from scalp EEG. The lead field
for SEEG contacts is highly focal — each contact samples a small tissue volume within ~1-2 mm.
Conventional minimum norm on SEEG data is rarely used; instead, SEEG is analyzed with bipolar
referencing and direct inspection of contact-by-contact voltage. However, combining scalp EEG
source estimates with SEEG contact positions for spatial validation is a legitimate and important
use case: the SEEG implantation, which covers only the hypothesized seizure onset zone, can
confirm or refute the scalp EEG source estimate within that region.

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY — not medical advice]
Algorithm choice directly affects the spatial bias of the epileptogenic zone estimate. The depth
bias of plain minimum norm is clinically important: hippocampal, insular, and orbitofrontal
sources — common in temporal lobe and frontal lobe epilepsy — are systematically underestimated
in amplitude and displaced toward the cortical surface. dSPM partially corrects the depth bias
in the noise dimension. LCMV beamforming is less biased toward superficial sources in high-SNR
conditions but fails for correlated sources — a fundamental problem for seizures where the
onset zone and propagation territories are strongly correlated by definition.

**Parameter tradeoffs:**
- Constrained orientation reduces the problem dimensionality by 3x and is appropriate when the
  cortical surface normal is a good model of the predominant generator orientation (pyramidal
  neurons in gyral crowns and sulcal walls). It fails for deep grey matter structures where the
  normal vector is not well defined.
- Loose orientation (values 0.1-0.6) is a compromise: it allows some tangential components
  while still biasing toward the surface normal. The value 0.2 is commonly used in MEG pipelines.
  Higher values approach unconstrained and increase the problem size and reconstruction blur.
- Unconstrained orientation triples the number of unknowns but is necessary for deep sources
  and for LCMV beamforming, where fixing the orientation can produce severe suppression artifacts.

---

### Step 2: Compute Sources for an Averaged Response

**What is actually happening (signal perspective):**
For minimum norm, the imaging kernel K = (L' * C_n^-1 * L + lambda * I)^-1 * L' * C_n^-1
is computed once from the head model (L), the noise covariance (C_n), and the regularization
parameter (lambda). This kernel is then applied to the data matrix to produce source time series:
source_amplitude(t) = K * data(t). Crucially, K is linear and time-invariant, so applying K
to the trial average is exactly the same as averaging the per-trial source estimates. This
is why the kernel-only output mode is computationally efficient: storing K once [Nsources x
Nchannels] and multiplying on-the-fly avoids storing large per-trial source matrices.

The averaged ERP has signal-to-noise ratio that improves as sqrt(N) with the number of averaged
trials, assuming that the noise is zero-mean and independent across trials. The imaging kernel
applied to a high-SNR average produces a cleaner source map than the same kernel applied to a
single noisy trial.

**Common mistakes:**
Selecting "Full results" for large datasets generates approximately 45 MB per file (15,000
sources x 361 time samples at double precision). For a study with 20 subjects and 5 conditions,
this is 4.5 GB before any group analysis. The kernel-only mode avoids this by storing only
the [Nsources x Nchannels] matrix (~50x smaller) and reconstructing source time courses on
demand. The only situation where full results are preferable is when the on-the-fly multiplication
overhead becomes prohibitive during iterative interactive visualization of many source files.

**Epilepsy connection:**
For interictal spike source analysis, the averaging approach requires that spikes be detected
and epoched consistently. Spike-triggered averaging of EEG produces clean source maps at the
spike peak, but the averaging assumes consistent spike morphology and generator location across
events. If spike morphology varies across events — for example if multiple seizure onset zones
produce spikes with different topographies — then averaging will blur the source maps and
underestimate the peak amplitude of each individual generator. Single-trial source analysis
(Step 5) is therefore essential for evaluating within-subject variability of epileptiform
discharges.

**Parameter tradeoffs:**
The output dimensionality scales differently with orientation model:
- Constrained: K is [Nvertices x Nchannels]
- Unconstrained/loose: K is [3*Nvertices x Nchannels], three times larger in memory

For a typical 15,000-vertex cortical mesh and 306-channel MEG, the constrained kernel is
approximately 15,000 x 306 doubles = 36 MB; unconstrained is 108 MB.

---

### Step 3: Display Source Maps on Cortex Surface

**What is actually happening (signal perspective):**
The color map overlaid on the cortical mesh represents source amplitude at each vertex at a
given moment in time. The amplitude threshold slider hides vertices below a fraction of the
maximum value, which is important because the MN solution is dense (all sources are non-zero)
and very low-amplitude sources distributed across the cortex represent noise reconstruction,
not real activity. Setting the threshold too low produces the characteristic "salt-and-pepper"
appearance of noise; too high hides real but moderate-amplitude activations.

The "Min size" parameter removes isolated activated patches smaller than a specified cluster
size. This exploits the fact that real neural generators, captured by a spatially smoothed
minimum norm solution, produce spatially contiguous activation patches. Isolated single-vertex
activations above threshold are more likely to be noise.

**Common mistakes:**
The ~5-10 mm absolute spatial resolution of MEG source estimation, and worse for EEG due to
skull conductivity smearing, means that adjacent anatomical structures within this distance
cannot be resolved as separate generators. Visualizing two separate colored patches 5 mm apart
and concluding that they represent two independent generators is not justified. The relative
resolution between two conditions in the same subject can be substantially better than the
absolute localization accuracy, because systematic errors (depth bias, head model error) cancel
when comparing differences.

**SEEG-specific notes:**
When source maps are displayed for a patient with an SEEG implant, the cortical surface
visualization can be combined with the SEEG electrode positions imported in earlier tutorials.
This overlay allows direct comparison of where scalp EEG source estimation predicts activity
and where SEEG contacts actually measure it. Such comparisons are a standard validation
approach in epilepsy research and have been used to assess the sensitivity and specificity of
EEG source localization for detecting seizure onset zones in regions covered by SEEG.
[RESEARCH AND EDUCATION ONLY — not medical advice]

**Epilepsy connection:**
The amplitude threshold is particularly important for ictal source maps. During a seizure,
the source maps may show multiple simultaneously activated regions reflecting both the onset
zone and propagation pathways. Setting a high threshold to show only the most intense activation
may miss propagation; setting it low produces a complex map that is difficult to interpret.
Examining source maps at multiple time points across the seizure evolution (using the time
contact sheet snapshot function) reveals the propagation sequence, which is more informative
than a single time-point map for understanding the ictal network.

---

### Step 4: Standardize Source Maps with Baseline Normalization

**What is actually happening (signal perspective):**
Z-score normalization transforms the source amplitude at each vertex and time point from raw
units (pA-m for current density) to units of standard deviations above or below the baseline
mean: Z(v, t) = (A(v,t) - mean_baseline(v)) / std_baseline(v). The baseline mean and standard
deviation are computed separately for each vertex across the baseline time window. This
normalization is applied after the inverse solution and is entirely in source space.

For dSPM maps specifically, the normalization properties of the measure interact with averaging
in a non-obvious way. A single-trial dSPM map has, by construction, noise variance of
approximately 1 (the noise covariance normalization ensures this). When N trials are averaged
before computing dSPM (i.e., dSPM applied to the averaged ERP), the averaged data has noise
variance 1/N, so the dSPM z-scores are scaled by sqrt(N) relative to single-trial maps. If
instead per-trial dSPM maps are averaged, the variance of the average is also 1/N but by a
different path. The "Scale averaged dSPM" process in Brainstorm corrects for this by rescaling
by 1/sqrt(N).

**Common mistakes:**
The most common error is averaging dSPM or sLORETA maps directly across trials and treating
the result as equivalent to applying the measure to the averaged data. These are mathematically
different operations with different noise properties. The correct workflow for group analysis
is: (1) average current density maps across trials (or apply the kernel to the averaged data),
(2) apply normalization to the result. Alternatively, compute dSPM of the trial average and
then apply the sqrt(N) correction.

A second error applies specifically to epilepsy: the baseline window must be free of
epileptiform activity. If the baseline contains interictal spikes, the baseline standard
deviation is inflated, suppressing the z-score of subsequent activity. In continuous
epileptic encephalopathies or patients with very frequent spikes, finding a clean baseline
window may require careful inspection of the raw data and may be impossible in some recording
segments.

**Epilepsy connection:**
Z-scored source maps are particularly valuable for multi-patient epilepsy cohort studies where
raw current density amplitudes vary with electrode impedance, recording gain settings, and
head model quality. Normalizing to a pre-stimulus or interictal baseline enables meaningful
comparison of source maps across patients to identify consistent network topographies associated
with specific seizure types. However, this requires that the baseline period is clinically
equivalent across patients — a non-trivial requirement when patients have different seizure
frequencies and interictal discharge rates.
[RESEARCH AND EDUCATION ONLY — not medical advice]

---

### Step 5: Compute Sources for Single Trials and Average in Source Space

**What is actually happening (signal perspective):**
Because the imaging kernel K is a linear operator, the operations "average then apply K" and
"apply K then average" are mathematically identical for the arithmetic mean: K * mean(data) =
mean(K * data). This means that for simple averaging, it makes no difference whether source
estimation is done on the averaged data or on single trials that are subsequently averaged.
The computational advantage of the kernel-only approach is that K is computed once and applied
to each trial independently, enabling per-trial source time series that preserve trial-by-trial
variability.

Per-trial source time series are the required input for:
- Induced (non-phase-locked) activity: time-frequency decomposition of single-trial source
  signals reveals oscillations that are present on each trial but not phase-locked to the
  stimulus. Averaging before TF analysis eliminates induced activity.
- Connectivity analysis: functional connectivity measures (coherence, phase-locking value,
  Granger causality) require single-trial source time series as input; connectivity of averaged
  responses is meaningless.
- Trial-by-trial variability analysis: examining how source amplitude or latency varies with
  behavior, pharmacology, or seizure state.

**Epilepsy connection:**
For seizure connectivity analysis — characterizing the epileptic network from ictal EEG —
single-trial source estimation is mandatory. Each seizure is a single "trial" with a potentially
unique propagation pattern. The imaging kernel computed from the average noise covariance can
be applied to the ictal recording sample-by-sample to produce a continuous source time series
across the entire seizure, from which seizure propagation maps can be derived. However, this
approach assumes that the head model remains valid during the seizure, which may be violated
if ictal activity produces large-amplitude artifacts or muscle contamination that distorts the
lead field properties.

**Parameter tradeoffs:**
Computing and storing per-trial source files for large SEEG or high-density EEG studies
generates substantial data. For 100 epochs, 15,000 sources, and 1 second at 1000 Hz, full
source results would occupy approximately 12 GB. The kernel-only approach stores the kernel
once and reconstructs each trial on demand, but connectivity pipelines typically need to hold
multiple trial source time series in memory simultaneously. This memory constraint often
necessitates downsampling to a coarser source space (atlas parcels) before connectivity
analysis — see Tutorial 23 (Scouts).

---

### Step 6: Evaluate Source Model Quality

**What is actually happening (signal perspective):**
Model evaluation computes "simulated recordings" by projecting the source estimates back through
the forward model: simulated_data = L * source_estimates. The residual is then
residual = original_data - simulated_data. A good source model should explain most of the
observed data variance, with residuals dominated by noise rather than structured activity.

The relative residual power (residual variance / original variance) is a standard goodness-of-fit
metric. For averaged evoked responses with high SNR, values below 10-20% are generally
acceptable. Higher residuals indicate that the source model cannot account for the observed
sensor patterns, which can result from: inappropriate head model geometry, skull defects (such
as burr holes from prior surgery) that invalidate the standard conductivity assumptions,
reference electrode artifacts, or genuinely deep sources that are poorly captured by the surface
source model.

**Common mistakes:**
Ignoring model evaluation is particularly risky when analyzing epilepsy patients who may have:
skull defects from prior surgery, metallic implants affecting the head model, or skull
conductivity anomalies. A perfect fit to an averaged auditory evoked response does not validate
the model for ictal data: the evoked response is generated by superficial auditory cortex
sources that are well-captured by standard head models, whereas ictal activity from deep limbic
structures may produce poor forward model fit.

**SEEG-specific notes:**
For simultaneous scalp EEG + SEEG recordings, an important variant of model evaluation is to
use SEEG measurements as ground truth: after computing scalp EEG source estimates, examine
whether the source amplitudes at vertices near each SEEG contact are correlated with the actual
SEEG measurements at those contacts. This provides a direct empirical validation of the source
localization in the spatial regions covered by the SEEG implantation.
[RESEARCH AND EDUCATION ONLY — not medical advice]

---

### Step 7: Configure Advanced Minimum Norm Options

**What is actually happening (signal perspective):**
Regularization is the mechanism by which the ill-posed inverse problem is made numerically
stable. The noise covariance matrix C_n estimated from a finite data sample has small or near-zero
eigenvalues corresponding to noise patterns with very low measured power. Without regularization,
inverting C_n amplifies these low-eigenvalue components catastrophically, producing source
estimates dominated by numerical noise rather than signal.

The Tikhonov (L2) regularization adds lambda * I to the whitened normal equations, effectively
imposing a floor on the eigenvalues at the level lambda * maximum_eigenvalue. The default value
lambda = 0.1 means that eigenvalues smaller than 10% of the maximum are regularized away.
This is equivalent to assuming the source signal-to-noise power ratio is at most 1/lambda = 10,
or SNR amplitude = sqrt(10) ≈ 3.16, which is the origin of the default SNR=3 setting.

The SNR parameter is therefore not an independently measured quantity but a regularization
parameter disguised as an interpretable physical quantity. When the actual recording SNR is
much higher than 3 (e.g., high-amplitude ictal spikes), the default regularization is too
strong and will blur the source estimate; reducing lambda (or equivalently increasing SNR)
will produce sharper but noisier source maps. When SNR is lower (e.g., very noisy background
EEG), stronger regularization (lower SNR setting) is appropriate.

The Ledoit-Wolf shrinkage estimator is a data-adaptive regularization method that estimates
the optimal shrinkage coefficient from the data itself, avoiding the need to choose lambda
manually. It is labeled as under testing in Brainstorm and should be used with caution.
[UNCERTAIN: Ledoit-Wolf implementation status may change in newer Brainstorm versions]

**Common mistakes:**
Using "No covariance regularization" is dangerous when the noise covariance matrix is
rank-deficient. This occurs when: the number of samples used to estimate C_n is less than
the number of channels; channels are linearly dependent (e.g., after a common average reference);
or bad channels have been set to zero. A rank-deficient C_n cannot be inverted, and even a
near-rank-deficient C_n will amplify specific noise patterns by orders of magnitude.

**Epilepsy connection:**
The regularization lambda directly affects the depth sensitivity of the source estimate, which
is critical for epilepsy: temporal lobe epilepsy with hippocampal onset requires the algorithm
to assign energy to deep sources against the L2 prior that favors superficial distributions.
Stronger regularization (larger lambda) produces smoother, more superficial source maps and
reduces sensitivity to deep generators. Some researchers advocate using depth-weighted minimum
norm (augmenting the L2 prior with a depth compensation term) specifically for epilepsy source
localization to partially overcome the depth bias. This is not the Brainstorm default but is
available through the source model weight options.
[RESEARCH AND EDUCATION ONLY — not medical advice]

**Parameter tradeoffs:**
- L2 regularization (default 0.1): simple, fast, interpretable via SNR parameter. Sensitive
  to the quality of the noise covariance estimate.
- Median eigenvalue regularization: sets the regularization to the median eigenvalue of the
  covariance matrix. More adaptive to the data but less theoretically grounded for optimal
  source estimation.
- Diagonal regularization: uses only the diagonal of C_n (treating noise as uncorrelated across
  channels). Fast and robust but discards spatial noise correlations that could improve localization.
- Ledoit-Wolf: theoretically optimal shrinkage but under testing; use with caution.

---

### Step 8: Configure and Run LCMV Beamformer

**What is actually happening (signal perspective):**
The LCMV beamformer constructs a spatial filter W(v) for each candidate source location v. The
filter minimizes the total output power W'*C_d*W subject to the constraint that the gain from
location v is unity: W'*L(v) = 1 (in the scalar, constrained-orientation case). The solution
is W(v) = C_d^-1 * L(v) / (L(v)' * C_d^-1 * L(v)). The filter output power at location v
is W(v)' * C_d * W(v), which represents the estimated source power after suppressing all other
locations.

The PNAI (Pseudo Neural Activity Index) normalizes the source power by the noise power at
the same location: PNAI = (W'*C_d*W) / (W'*C_n*W). This is analogous to the dSPM
normalization for minimum norm. The "Pseudo" prefix distinguishes it from the true NAI which
uses a more rigorous noise model; in practice, PNAI is widely used and provides a reasonable
depth-compensated beamformer output.

The data covariance matrix C_d is the critical input distinguishing LCMV from minimum norm.
C_d captures the actual spatial correlations of brain activity across channels during the
analysis window (typically the entire trial or a specific frequency band of interest after
bandpass filtering). For broadband data including seizure activity, C_d encodes the spatial
structure of all ongoing generators. For narrowband data (e.g., 30-90 Hz gamma), C_d encodes
the gamma-band source structure specifically.

**Common mistakes:**
LCMV beamformers fundamentally assume that simultaneously active sources are spatially
uncorrelated (the "non-correlated sources" assumption). If two sources have identical or
mirror-image activity time series — as happens frequently during epileptic synchrony between
the two temporal lobes or between the onset zone and a propagation territory — the data
covariance has contributions from their cross-covariance. The beamformer interprets this
as evidence for a "combined" source at an intermediate location and suppresses both real
sources. This is the principal reason LCMV is not recommended for ictal analysis where
bilateral or distributed synchronous generators are expected.

Using the default constrained orientation for LCMV is a common mistake. The LCMV filter
is particularly sensitive to orientation mismatch: if the actual source has a tangential
component but the filter assumes a normal orientation, the unit-gain constraint is not satisfied
for the actual source, and the output power will be attenuated. Using unconstrained orientation
(three dipole components per vertex, combining with vector norm S = sqrt(Sx^2+Sy^2+Sz^2))
is the recommended setting for LCMV and avoids this orientation mismatch issue.

**SEEG-specific notes:**
LCMV beamforming is rarely applied to SEEG data directly because the SEEG contacts sample
the brain sparsely and non-uniformly, violating the broad spatial coverage assumption that
makes beamforming well-conditioned. Its use in the context of SEEG studies is typically
as a scalp EEG or MEG analysis tool whose results are then compared against the SEEG
measurements for validation.

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY — not medical advice]
The practical role of LCMV beamforming in epilepsy research is primarily for localizing
high-frequency oscillatory activity in the gamma band (30-90 Hz) during interictal periods
or early ictal onset, where the data covariance is dominated by a spatially focal generator
before widespread propagation occurs. Computing C_d from a short window around the onset of
electrographic seizure activity, before propagation has engaged distant cortex, provides a
data covariance that reflects primarily the onset zone generator. This "pre-ictal beamforming"
approach has been explored in the literature as a method for SOZ localization
[CITATION NEEDED: beamformer SOZ localization validation studies].

The data covariance regularization (median eigenvalue recommended) is particularly important
for interictal data where C_d is estimated from relatively short segments of non-stationary
EEG. Under-regularized C_d leads to beamformer maps dominated by channels with the highest
noise rather than by true source locations.

---

## Key Signal Processing Concepts Introduced

**Ill-posed inverse problem** — The EEG/MEG forward problem (brain sources -> sensor data)
is unique and well-defined; the inverse problem (sensor data -> brain sources) is not. For a
typical 306-channel MEG system with 15,000 cortical vertices and 3 orientations per vertex,
the system is underdetermined by a factor of ~150. Regularization constraints are required to
select one specific solution from the infinite solution space. Every source estimation algorithm
embeds a different prior assumption about the expected source distribution, and these assumptions
determine the solution.

**Depth bias** — Minimum norm solutions systematically assign more reconstruction power to
superficial cortical sources than to deep sources producing the same measured field amplitude.
The physical reason is that a superficial source close to the sensors projects with high
amplitude to many channels; the same measured field could be explained by a much weaker
superficial source or a much stronger deep source, and the L2 minimum norm prior selects the
superficial explanation. dSPM partially corrects this in the statistical sense by normalizing
by the depth-dependent noise amplification factor, but it does not eliminate the underlying
geometric bias. Depth weighting (adding a depth compensation term to the L2 prior) is a
separate method not covered in this tutorial.

**Tikhonov regularization** — A method for stabilizing underdetermined linear systems by
adding lambda * I to the matrix being inverted. In source estimation: the normal equations
involve inverting (L'*C_n^-1*L), which is rank-deficient or near-singular. Adding lambda*I
ensures that all eigenvalues are at least lambda, preventing catastrophic amplification of
low-eigenvalue noise components. The regularization parameter lambda controls the tradeoff
between data fit (fidelity to measurements) and smoothness/sparsity of the source estimate.
Small lambda: high fidelity, noisy sources. Large lambda: smooth sources, poor data fit.

**Lead field matrix (L, gain matrix)** — The [Nchannels x Nsources] matrix whose columns
describe the sensor topography produced by a unit dipole at each source location. The lead
field is computed from the head model (geometry + conductivities) and is the fundamental
link between the source space and the sensor space. All linear inverse methods (MN, dSPM,
sLORETA, LCMV) use L as their primary input along with a covariance matrix.

**Data covariance vs. noise covariance** — These are two distinct matrices with different
physical meanings. The noise covariance C_n characterizes the spatial structure of measurement
noise in the absence of brain signals, typically estimated from empty-room recordings (MEG)
or pre-task resting periods (EEG). The data covariance C_d characterizes the spatial structure
of the actual recordings during the period of interest, including both brain signals and noise.
Minimum norm uses only C_n (to whiten the noise); LCMV uses C_d (to design the spatial filter).

**Imaging kernel (linear inverse operator)** — The matrix K = (L'*C_n^-1*L + lambda*I)^-1
* L'*C_n^-1 of dimensions [Nsources x Nchannels] that, when multiplied with the sensor data
vector, produces the source amplitude vector. The imaging kernel is a linear transformation
from sensor space to source space. Because it is linear and time-invariant, it can be stored
once and applied to any number of data epochs. Brainstorm stores K as the "ImagingKernel"
field in the source .mat file, enabling the kernel-only output mode.

**sLORETA (Standardized Low Resolution Electromagnetic Tomography)** — The Pascual-Marqui
(2002) inverse method that, unlike plain MN and dSPM, has the theoretical property of zero
localization error for single point sources in noise-free conditions. sLORETA achieves this
by normalizing the MN estimate by the full [3x3] resolution matrix at each vertex rather than
just the diagonal noise covariance element. The resulting maps are spatially smoother than dSPM
and have units of A-m rather than the dimensionless z-score of dSPM. In practice with real
noisy data, the zero-localization-error property does not hold, but sLORETA remains less
depth-biased than plain MN.

**LCMV beamformer (Linearly Constrained Minimum Variance)** — A data-adaptive spatial
filtering method that constructs a separate filter for each candidate source location. The
filter minimizes total output power (minimizes variance of filter output) subject to the
constraint that the gain from the target location is unity. The result is a filter that passes
activity from the target location while suppressing activity from all other locations. The key
input is the data covariance matrix estimated during the period of interest. LCMV is powerful
for oscillatory and resting-state data but has a fundamental limitation for correlated sources:
if two sources have correlated activity (as in epileptic synchrony), the beamformer output
is biased and may suppress or displace both sources.

---

## Pitfalls Specific to Epilepsy Datasets

- **Depth bias for common epilepsy generators:** Hippocampal, insular, and orbitofrontal
  cortex — all frequent epilepsy onset zones — are deep structures poorly recovered by plain
  minimum norm. Always use dSPM or sLORETA for epilepsy, not raw current density maps, when
  interpreting the spatial pattern of estimated activity. Consider depth-weighted minimum norm
  variants for datasets where deep source localization is the primary goal.
  [RESEARCH AND EDUCATION ONLY]

- **Interictal spike averaging requires consistent topography:** Spike-triggered averaging
  assumes that all spikes in the epoch set are generated by the same source configuration.
  In patients with multiple seizure onset zones or spike propagation that changes over time,
  averaging will produce blurred source maps that do not accurately represent any individual
  discharge. Always inspect single-spike source maps before interpreting the average.

- **Contaminated baselines invalidate normalization:** If the baseline window used for
  Z-score normalization or dSPM correction contains epileptiform activity, the normalization
  statistics are invalid. This is particularly problematic for patients with continuous spike-
  wave activity or high interictal discharge rates. A brief asymptomatic period may be
  unavailable in some EEG segments.

- **LCMV and ictal synchrony:** LCMV beamforming applied to ictal data will suppress or
  mislocalize correlated bilateral generators. Do not use LCMV to localize seizure onset zones
  when the ictal EEG shows widespread or bilateral onset. Reserve LCMV for focal early-onset
  recordings or interictal gamma-band analysis.

- **Regularization and deep foci:** The default L2 regularization (lambda=0.1, SNR=3) may
  be too strong for high-amplitude ictal spikes, producing artificially broad source
  distributions. Consider reducing lambda for ictal source maps with high SNR, but validate
  by computing residuals (Step 6) to confirm the solution still fits the data.

- **Skull defects and post-surgical patients:** Patients with prior epilepsy surgery, skull
  defects from craniotomy, or implanted hardware (vagus nerve stimulator, responsive
  neurostimulation device) violate the standard three-sphere or BEM head model assumptions.
  Source estimation in these patients requires individualized head models that incorporate the
  skull defect geometry and should be interpreted with additional caution.
  [RESEARCH AND EDUCATION ONLY]

- **EEG spatial resolution fundamentally limits localization precision:** EEG source
  localization has absolute spatial resolution of 1-2 cm, substantially worse than the 5-10 mm
  quoted for MEG. Skull conductivity smearing makes it difficult to distinguish sources within
  the same sulcus or between adjacent gyri. Claims of millimeter-precision EEG source
  localization for surgical planning are not supported by the current literature.
  [RESEARCH AND EDUCATION ONLY — not medical advice]

- **Sign flip artifact in region averaging:** When averaging source time series across a
  cortical region (scout) that includes vertices with opposing surface normal directions,
  positive and negative source values cancel, producing artificially attenuated mean activity.
  The sign flip correction (Tutorial 23, Scouts) must be applied before region-of-interest
  analyses of source data.

---

## Expert Notes on Brainstorm Implementation

**Kernel-only storage:** Brainstorm's "Kernel only" output mode is architecturally
important. The ImagingKernel field [Nsources x Nchannels] is stored in the source .mat file,
and source time courses are computed by matrix multiplication at visualization or analysis
time. This design trades CPU time for disk space and enables efficient single-trial source
analysis without storing large per-trial source matrices. The multiplication is performed using
optimized MATLAB matrix operations (typically BLAS-accelerated) and is fast for individual
file access. For large batch analyses with many files, the on-the-fly multiplication adds
cumulative computation time.

**Source file structure:** The Brainstorm source .mat file contains either ImagingKernel
(kernel-only mode) or ImageGridAmp [Nsources x Ntime] (full results mode). Additional fields
include the GridLoc (source positions), GridOrient (source orientations), and references to the
head model and surface files. The file history and comment fields record all processing steps
applied, which is important for reproducibility.

**Scale averaged dSPM process:** Brainstorm provides a specific process ("Sources > Scale
averaged dSPM") to correct the variance scaling issue that arises when dSPM is computed from
averaged data. This correction divides the dSPM map by sqrt(N) where N is the number of
averaged trials, restoring the single-trial noise variance scale. This process must be applied
before comparing dSPM maps computed from averages with different numbers of trials.

**Spatial smoothing process:** The "Sources > Spatial smoothing" process applies a Gaussian
kernel on the cortical surface mesh to smooth the source map. The smoothing kernel size is
specified in millimeters of geodesic distance on the surface. Spatial smoothing reduces
noise-driven spatial variability but decreases spatial resolution. It is applied after source
estimation and before visualization or group analysis. The optimal smoothing level is a
tradeoff between visual clarity and spatial specificity; typical values are 3-8 mm FWHM.

**Downsample to atlas:** The "Sources > Downsample to atlas" process reduces the vertex-level
source time series to a smaller number of anatomical parcels (atlas regions). This is essential
for connectivity analysis where maintaining 15,000 time series is computationally intractable.
The parcel time series is typically computed as the mean or first principal component of the
vertices within the parcel after sign flip correction.

**LCMV data covariance estimation window:** The data covariance for LCMV should be estimated
from a recording window that is long enough (at least 10-20x the number of channels in terms
of time samples) to produce a stable covariance estimate. For 306-channel MEG, this requires
at least ~3000-6000 time samples (3-6 seconds at 1000 Hz). For analysis of brief ictal events,
the available window may be insufficient for stable covariance estimation, which argues for
using minimum norm rather than LCMV in these cases.

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All signal processing analyses described here are for research and educational purposes.
Clinical applications must be performed under the supervision of qualified medical teams.
