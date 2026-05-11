# Technical Companion: Tutorial 13 — Artifact Cleaning with SSP

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Linear algebra (matrix operations, orthogonal projectors), basic signal processing (SVD/PCA, bandpass filtering), MEG/EEG recording physics, event markers in continuous recordings (Tutorial 12)
> **Source:** [Brainstorm Tutorial 13 — ArtifactsSsp](https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsSsp)
> **Medical disclaimer:** Research and education only. Not medical advice. Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Overview

Tutorial 13 addresses Signal-Space Projection (SSP): a linear spatial filtering method that identifies the sensor-space topographies of structured artifacts and removes them by orthogonal projection, leaving the data in a subspace from which those topographies have been subtracted. The artifacts targeted are the magnetocardiogram (cardiac) and the corneoretinal blink and saccade potentials (ocular). Both are orders of magnitude larger than cortical signals in MEG, and both are spatially coherent across sensors — a property that SSP exploits. The mathematical engine is Singular Value Decomposition (SVD) applied to a matrix built from artifact-epoch sensor data; the dominant left singular vector(s) define the artifact subspace and are packaged into an orthogonal projector that is stored in the Brainstorm channel file and applied non-destructively on every data read. For researchers in epilepsy MEG this is not optional preprocessing: retained cardiac artifacts mimic interictal spikes at temporal sensors, inflate low-frequency connectivity at heart-rate harmonics, and create phantom network hubs. This companion document traces the full mathematical derivation of SSP, explains its data-structure implementation in Brainstorm, and situates the method within source estimation, connectivity analysis, and pre-surgical MEG pipelines.

---

## Mathematical Foundations

### Singular Value Decomposition Applied to Artifact Epochs

**The problem:** A set of M artifact events (heartbeats or blinks) have been detected in the continuous recording. Each event provides a short multichannel time window. The goal is to extract the dominant spatial pattern shared across all these windows — the "signature" field topography of the artifact source — so that it can be removed from the full recording.

**Mathematical formulation:**

Concatenate all artifact-epoch sensor data into a single matrix:

```
A = [b_1 | b_2 | ... | b_M]
```

where each column block `b_m` is a matrix of dimensions `[Nsensors x Nsamples_per_window]`, yielding overall dimensions:

```
A ∈ R^{Nsensors × (Nsamples × M)}
```

Apply the economy (thin) SVD:

```
[U, S, V] = svd(A, 'econ')

A = U · S · V^T

U ∈ R^{Nsensors × r},  S ∈ R^{r × r} diagonal,  V ∈ R^{(Nsamples·M) × r}
r = min(Nsensors, Nsamples·M)
```

| Variable | Definition | Units/Range |
|---|---|---|
| A | Artifact data matrix; each column is one sensor-time sample from an artifact window | Same units as raw data (fT for MEG, µV for EEG) |
| U | Left singular vectors; columns are orthonormal sensor-space patterns | Unitless (normalized to unit norm) |
| S | Diagonal matrix of singular values, ordered S_11 ≥ S_22 ≥ ... ≥ 0 | Same units as A |
| V | Right singular vectors; columns are orthonormal time-course patterns | Unitless |
| r | Rank of the decomposition; equals min(Nsensors, Nsamples·M) | Integer |
| Nsensors | Number of recording channels used in the computation | Integer |
| Nsamples | Number of time samples per artifact window | Integer |
| M | Number of detected artifact events (heartbeats or blinks) | Integer |

**Derivation sketch:** SVD is the generalization of eigendecomposition to rectangular matrices. The columns of U are the left singular vectors, which span the column space of A. Because A is constructed from many realizations of the same physical artifact source (a quasi-periodic cardiac dipole or blink corneoretinal dipole), the cross-epoch covariance concentrates in the first one or two singular vectors. The ratio `S_11 / trace(S)` is the fraction of total artifact-epoch variance explained by U_1 alone; for clean cardiac SSP in MEG, this value typically exceeds 0.80–0.90. A low value (<0.6) indicates either poor event detection or contamination of the epoch matrix by non-artifact sources.

**Interpretation:** U_1 is the spatial fingerprint of the dominant artifact source. It is a vector of length Nsensors representing the relative amplitude and polarity of the artifact at each sensor position — the artifact's field topography.

---

### The Orthogonal Projector

**The problem:** Given the artifact topography U_1 (or a set of K topographies [U_1, ..., U_K] collected as columns of a matrix U), remove the contribution of these topographies from any sensor vector without altering signal components that lie outside the artifact subspace.

**Mathematical formulation:**

For a single artifact component:
```
P_perp = I - U_1 · U_1^T
```

For K orthonormal components (columns of U):
```
P_perp = I - U · U^T
```

Applied to the continuous sensor data vector b(t):
```
b_clean(t) = P_perp · b(t) = b(t) - U · (U^T · b(t))
```

| Variable | Definition | Units/Range |
|---|---|---|
| P_perp | Orthogonal projector onto the complement of the artifact subspace | Dimensionless matrix |
| I | Nsensors × Nsensors identity matrix | Dimensionless |
| U | Matrix of K selected artifact component vectors; columns are orthonormal | Dimensionless |
| U^T · b(t) | Instantaneous "loading" of the artifact topographies onto the sensor data at time t | Same units as b(t) |
| b(t) | Raw sensor data vector at time t | fT or fT/cm (MEG), µV (EEG) |
| b_clean(t) | Artifact-corrected sensor data vector | Same units as b(t) |

**Key algebraic properties of P_perp:**

Idempotence: `P_perp^2 = P_perp`

This means applying the projector twice is identical to applying it once — an essential property ensuring that the combined projector for multiple independently computed artifact types is equivalent to a single application of the concatenated projector matrix, provided the component vectors are orthonormal.

Symmetry: `P_perp^T = P_perp`

P_perp is an orthogonal projector (not merely an oblique one). The projection is onto a subspace defined by axes that are perpendicular in the Euclidean sensor-space metric.

Rank: `rank(P_perp) = Nsensors - K`

Each selected component reduces the effective rank of the projected data by one. This has direct consequences for source estimation (see below).

**Derivation sketch:** For a unit vector u_1, the projection of b onto u_1 is `(u_1^T b) u_1`. Subtracting this from b removes the component of b along u_1, leaving the residual in the (Nsensors-1)-dimensional hyperplane orthogonal to u_1. The matrix form I - u_1 u_1^T implements this simultaneously for all sensors. For multiple orthonormal columns U = [u_1, ..., u_K], the projector I - UU^T is the composition of K sequential rank-1 projections (commutative because the u_i are mutually orthonormal).

**Interpretation:** The term U^T · b(t) is a K-vector of instantaneous scalar "loadings" — how much of each artifact topography is present in the sensor configuration at time t. Subtracting U times these loadings removes exactly the artifact subspace contribution at that instant, regardless of the artifact waveform amplitude. The method is amplitude-agnostic: it removes the spatial direction, not a specific waveform amplitude.

---

### The Core Assumption: Noise Subspace Orthogonality

**Mathematical statement:**

SSP assumes that brain signal b_s(t) is orthogonal in sensor space to all K artifact topographies:

```
U_i^T · b_s(t) ≈ 0,  for all i = 1,...,K and all t
```

Under this assumption:
```
b_clean(t) = P_perp · (b_s(t) + b_artifact(t))
           = P_perp · b_s(t) + P_perp · b_artifact(t)
           ≈ b_s(t) + 0
```

where the second term vanishes because b_artifact(t) = U · c(t) for some amplitude vector c(t), and P_perp · U = (I - UU^T) · U = U - U(U^T U) = U - U·I = 0.

**When the assumption breaks:** Any brain source whose field topography has a non-zero component along U_i will be partially attenuated. The fractional signal loss for a source with topography l is:

```
||P_perp · l||^2 / ||l||^2 = 1 - ||U^T · l||^2 / ||l||^2
```

This is 1.0 (no loss) when l is exactly orthogonal to all artifact directions, and less than 1.0 when there is any geometric overlap. For deep MEG sources (mesial temporal, insular) whose field patterns geometrically overlap the bilateral-temporal cardiac artifact topography, the attenuation can be meaningful. This is the fundamental limitation of SSP relative to ICA.

---

### Combined Multi-Artifact Projector

**Mathematical formulation:**

When cardiac (K_c components) and blink (K_b components) SSP have been computed sequentially — with the cardiac projector active during blink epoch extraction — the combined effective projector is:

```
U_all = [U_cardiac | U_blink_1 | U_blink_2]   (column concatenation)
P_combined = I - U_all · U_all^T
```

This is valid (and the columns of U_all are mutually orthonormal) only if blink SSP was computed after applying cardiac SSP. If cardiac projectors were not active during blink epoch extraction, U_cardiac and U_blink may not be mutually orthonormal, and the product `U_all · U_all^T` does not correctly implement the intended joint projection — it will not be idempotent. This is the mathematical reason the sequential computation order is mandatory.

**Effective data rank after combined SSP:**

```
Effective rank = Nsensors - (K_c + K_b + K_other)
```

where K_other counts any additional custom projectors. For MEG (275 sensors, typically K_c=1, K_b=2): effective rank = 272. For EEG (64 channels, K_c=1, K_b=2): effective rank = 61.

---

### Generic SSP: Frequency-Band Pre-filtering

**The problem:** Standard SSP estimations may include variance from brain signals (particularly alpha oscillations at 8–12 Hz) in the artifact epoch windows. Pre-filtering concentrates the SVD on the artifact's spectral content.

**Mathematical formulation:**

Let `H_{[f1,f2]}` be a linear bandpass filter operator for the frequency range [f1, f2] Hz. The filtered artifact matrix is:

```
A_filtered = H_{[f1,f2]} · A
```

SVD is applied to A_filtered to obtain U_filtered. The resulting projector U_filtered is then applied to broadband (unfiltered) data:

```
b_clean(t) = (I - U_filtered · U_filtered^T) · b(t)
```

**Critical consequence:** The projector removes the spatial direction U_filtered from the data at ALL frequencies, not only in the [f1, f2] band. The frequency band selection determines which signal content drives the SVD decomposition, but the spatial projector operates on broadband data. Including alpha (8–12 Hz) in the filter band when targeting eye blinks incorporates alpha spatial patterns into U_filtered, and the resulting projector will remove alpha-band connectivity from the entire recording — not just from blink events.

**Recommended bands:**
- Cardiac artifact: broadband or [1, 40] Hz; the QRS is a broadband transient
- Blink artifact: [1.5, 9] Hz to exclude alpha (10 Hz period ≈ 100 ms; blink window ±200 ms contains 2 alpha cycles)
- Blink artifact when alpha contamination suspected: [1.5, 9] Hz (per tutorial recommendation)

---

### Average Method vs. PCA Method

**Average method:**
```
U_avg = mean_m { b(t_peak_m) }    (average of all artifact-peak sensor vectors)
```

This is equivalent to SSP with a single component equal to the event-average sensor topography. It is appropriate when M is very small (< ~20 events) because SVD is numerically unstable with few observations. For M > ~100, PCA is always preferable because it captures more of the artifact variance structure.

---

## Signal Processing Concepts

### Signal-Space Projection: What It Is and Where It Comes From

**What it is:** SSP is a linear spatial filter that projects data onto the complement of an artifact subspace. It was systematized for MEG by Tesche et al. (1995) and Uusitalo and Ilmoniemi (1997), and formalized in the MNE software reference manual by Matti Hämäläinen. The key insight is that structured artifacts occupy a low-dimensional subspace of sensor space, and that this subspace can be identified from artifact-epoch data without requiring a source model.

**Why Brainstorm does it this way:** The on-the-fly application architecture — storing projectors in the channel file rather than modifying raw data — provides reversibility. Any analysis step that reads a raw file applies the current projector set from the channel file, so modifying the channel file projectors instantly changes how the data is read everywhere in the pipeline. This supports iterative refinement and preserves the original recording for reanalysis.

**Key parameters and their effects:**

| Parameter | Effect | Tradeoff |
|---|---|---|
| Number of components selected (K) | Each additional component removes one rank from data; better artifact suppression | Increased signal distortion risk; more degrees of freedom consumed |
| Cardiac event window width | Narrow (±40 ms): concentrates QRS variance in U_1; Wide (±80 ms): tolerates QRS detection jitter but includes more brain signal | Narrow preferred when detector timing is accurate |
| Blink event window width | Narrow (±100 ms): less alpha contamination; Wide (±200 ms): captures full blink waveform | Default ±200 ms appropriate for most adult recordings |
| Frequency band (Generic SSP) | Limits which signal content drives SVD; [1.5, 9] Hz recommended for blinks | Capping at 9 Hz protects alpha-band brain signals |
| Method (PCA vs. Average) | PCA: better for large M; multi-component artifact | Average: robust for small M; single spatial mode only |

**Edge cases:**

- Bradycardia or arrhythmia: QRS detection may miss beats or insert false events. The SVD quality metric `S_11/trace(S)` will be lower. Solution: review ECG channel before running SSP.
- High interictal discharge rate: In patients spiking >10/minute, cardiac epochs will often contain IED activity. The IED topography leaks into the projector. Solution: detect IEDs first and exclude cardiac events coinciding with spikes.
- Subject movement (MEG): Head position changes alter the cardiac field topography at sensors. A projector computed before movement may not clean data after movement. Solution: compute run-specific projectors.
- Small sensor arrays (32–64 channel EEG): Relative rank reduction is large (K/Nsensors can reach 5–15%). Source estimation is disproportionately degraded. Solution: minimize K; prefer ICA for EEG.

---

### Cardiac Artifact: Neurophysiology and Sensor Physics

The magnetocardiogram (MCG) is the magnetic field produced by ventricular myocardial depolarization during the QRS complex. The cardiac current dipole is located in the thorax, external to the MEG sensor helmet. Its magnetic field decays approximately as 1/r^3 (near-dipole regime) over the ~0.5–1 m distance to the MEG sensors. In CTF MEG systems with axial gradiometers, the MCG produces a characteristic bilateral temporal pattern because temporal sensors are geometrically positioned to detect the tangential components of the cardiac dipole field.

In scalp EEG, the cardiac artifact is conducted electrostatically through neck, scalp, and skull tissue — a different (lower-SNR) pathway. The EEG cardiac artifact is smaller relative to brain signals than in MEG, and its morphology is site-dependent.

In SEEG, cardiac artifact is primarily mechanical: heartbeat-driven CSF pulsation displaces electrode contacts, producing a slow (0.5–3 Hz) rhythmic oscillation. SSP is ineffective for SEEG cardiac artifact because the mechanism is mechanical, not electromagnetic; bipolar re-referencing is the appropriate mitigation.

---

### Ocular Artifact: Neurophysiology and Sensor Physics

The corneoretinal potential arises from the metabolic asymmetry between corneal epithelium and retinal pigment epithelium: the cornea sits at approximately +0.4–1.0 mV relative to the retina [UNCERTAIN: exact magnitude varies across literature]. This potential forms a stable biological dipole along the antero-posterior axis of the eye.

A blink produces a transient as the eyelid sweeps across the cornea: the slow potential (~100–400 ms duration, ~50–200 µV in VEOG) is generated by redistribution of the corneoretinal current through the eyelid tissue. Horizontal saccades produce a step-like shift as the corneoretinal dipole vector rotates in the horizontal plane.

The corneoretinal source is located inside the scalp surface but outside the inner skull — within the BEM volume's outer shell but not its innermost shell. Standard three-shell BEM models (inner skull, outer skull, scalp) do not include orbital compartments and therefore cannot forward-model the blink artifact source. SSP sidesteps this modeling problem by using empirical sensor topographies (from observed blink epochs) rather than a biophysical model.

---

## Brainstorm Implementation Details

**ChannelMat.Projector data structure:**

Projectors are stored in the `.mat` channel file as a MATLAB structure array `ChannelMat.Projector` with the following fields per projector entry:

| Field | Type | Content |
|---|---|---|
| Components | double [Nsensors × Ncomponents] | Columns are U vectors from SVD |
| CompMask | binary [1 × Ncomponents] | 1 = selected for application, 0 = deselected |
| Status | integer | 0 = category inactive; 1 = active (applied on-the-fly); 2 = permanently applied |
| Comment | string | Descriptive label (e.g., 'SSP: Heartbeats') |
| SingularValues | double [1 × Ncomponents] | Singular values S_ii for quality assessment |

**On-the-fly projection pipeline:**

On every file read, Brainstorm's reading function:
1. Loads `ChannelMat.Projector`
2. Selects entries with `Status == 1`; within each, selects columns where `CompMask == 1`
3. Assembles `U_all = [U_1 | U_2 | ... ]` from all selected component columns
4. Constructs `P_combined = I - U_all · U_all^T`
5. Multiplies each data block by `P_combined` as it is read from disk

This means the raw file is never modified. Every change to the channel file's projector set is immediately reflected in all subsequent reads.

**Status=2 caution:** Status=2 (permanently applied) marks the projector as already incorporated into the stored data file. This should only be set if the raw file itself has been physically modified to contain pre-projected data. Setting Status=2 without modifying the file creates a metadata–data inconsistency.

**Scripting and batch pipelines:**

In scripted Brainstorm pipelines (Tutorial 28), SSP projectors are applied via the `process_ssp` function family. The channel file must be correctly linked to the raw file being processed. When multiple raw files share a channel file, calling `process_ssp` on one file updates the shared channel file — affecting all linked files. For run-specific projectors, separate channel files per run are required, achieved in Brainstorm by "Duplicate channel file" before processing each run.

**Rank awareness in downstream steps:**

Brainstorm propagates projector information forward into source estimation (Tutorial 22) and noise covariance computation (Tutorial 21). The noise covariance matrix computed from SSP-projected data will be rank-deficient by K (the number of active projectors). Source estimation algorithms in Brainstorm use the projected data and the same projectors applied consistently, ensuring that the effective lead field `L_projected = P_perp · L` is used. [UNCERTAIN: Whether Brainstorm's noise normalization (dSPM, sLORETA) explicitly adjusts for SSP-induced rank reduction in its denominator estimate requires verification against Brainstorm source code.]

---

## Limitations and Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| Artifact topography stationarity | The field pattern U_1 of the cardiac or ocular artifact is the same throughout the recording | Subject movement (MEG), electrode displacement, or large heart rate changes alter the topography; projector becomes less effective and may remove brain signal along a shifted direction |
| Noise subspace orthogonality | Brain signals are geometrically perpendicular to artifact topographies in sensor space | Deep brain sources (mesial temporal, insular) have partial geometric overlap with the bilateral-temporal MCG topography; their signals are partially attenuated |
| Artifact-only content in event windows | The epoch matrix A contains only artifact activity, not brain signals | High interictal discharge rate: IED topography leaks into U_1 or U_2; ictal segments in recording: ictal broadband power contaminates all components |
| Rank reduction is negligible | Removing K dimensions out of Nsensors is a small perturbation | Small sensor arrays (32–64 EEG channels): K/Nsensors ≥ 5% degrades source estimation and connectivity; each component counts |
| Sequential projectors are mutually orthonormal | Blink SSP computed after applying cardiac SSP produces vectors orthonormal to cardiac vectors | If "Compute using existing SSP projectors" is not checked on the second computation, the projectors may not be mutually orthonormal and the combined projector is not correctly idempotent |
| Single dominant artifact mode | The artifact variance is concentrated in U_1 (for cardiac) or U_1+U_2 (for blink/saccade) | Variable cardiac axis (some patients), strong ambient noise, or multiple simultaneous artifact types may require more components; selecting too many increases signal loss |

**What to do when assumptions break:**

- Stationarity failure: compute separate SSP projectors per recording segment or per run; use smaller windows around artifact peaks.
- Orthogonality failure: document the affected sources; compare source estimates with and without SSP applied to specific regions of concern; consider ICA for datasets where topography overlap is severe.
- Contaminated epoch matrix: exclude cardiac events that coincide with detected IEDs; mark ictal segments as bad before SSP computation.
- Small arrays: minimize K; use ICA instead; report effective rank in methods.
- Mutual orthonormality failure: always use "Compute using existing SSP projectors" when computing each successive artifact type.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| SSP (Signal-Space Projection) | Computationally fast; deterministic; no convergence issues; excellent for stable artifact topographies (cardiac in MEG); on-the-fly non-destructive | Requires noise subspace orthogonality (often violated for deep sources); removes entire spatial direction at all times, not just during artifact events; rank reduction affects source estimation | MEG cardiac artifact; environmental noise; batch/automated pipelines; high sensor count MEG (150–300+ channels) |
| ICA (Independent Component Analysis) | Separates by statistical independence (weaker assumption than orthogonality); handles overlapping topographies; separable variable-amplitude artifacts | Computationally expensive; non-deterministic (random initialization); requires manual component inspection; can fail on short recordings; risk of removing epileptic components | Scalp EEG blink and muscle artifacts; artifacts with variable topographies; when SSP fails due to overlap |
| Bandpass filtering | Simple; preserves all spatial dimensions; no rank reduction | Cannot separate artifact from brain signals in same frequency band; cardiac artifact overlaps broadband; not spatially selective | High-frequency artifact isolation only (powerline); not suitable for cardiac or blink removal |
| Segment rejection (bad segments, Tutorial 14) | No signal distortion; preserves unaffected segments | Discards data; fails when artifact rate is high (frequent cardiac/blink events); reduces available epochs; inefficient for continuous recordings | When artifacts are rare and isolated; when projector-based methods produce unsatisfactory topographic cleaning |
| Template subtraction (e.g., OBS for EEG-fMRI) | Can handle BCG artifact in EEG-fMRI where topography is complex | Requires clean artifact templates; may introduce template residuals; not implemented in standard Brainstorm workflow for MEG | EEG-fMRI ballistocardiogram artifact [CITATION NEEDED: Allen et al., 1998, NeuroImage] |
| Bipolar re-referencing (SEEG) | Eliminates common-mode artifacts including cardiac pulsation; standard in SEEG clinical practice | Reduces number of independent signals; changes spatial interpretation | SEEG depth recordings; cardiac pulsation artifact |

---

## Epilepsy Research Applications

**Research and education only. Not medical advice.**

SSP artifact removal is a foundational, mandatory step in any MEG-based epilepsy research pipeline. Its position in the workflow — before spike detection, source localization, and connectivity analysis — means that errors in SSP propagate into every downstream conclusion.

**Spike detection and SSP:** The QRS complex at left-temporal CTF MEG sensors produces sharp deflections of 100–300 fT/cm amplitude and 20–50 ms duration that are indistinguishable from interictal epileptiform discharges (IEDs) to automated spike detectors. Without cardiac SSP, any temporal lobe spike detection will include false positives at the cardiac rate (~60/min), potentially inflating IED counts and biasing source localization toward temporal cortex. [EXPERT NOTE: In temporal lobe epilepsy evaluations, where MEG spike localization most directly informs surgical planning, this false-positive risk is especially consequential.]

**SSP and the spike-QRS coincidence problem:** When an IED occurs within ±40 ms of a QRS complex (a stochastic but inevitable event in long recordings), the cardiac epoch matrix A will contain the IED topography. This leaks into U_1 or U_2, causing the projector to partially suppress future IEDs with similar topography. Practical mitigation: apply automated IED detection before SSP computation; exclude cardiac event windows that coincide with detected spikes.

**MEG-based pre-surgical evaluation:** Research suggests that MEG spike localization concordant with other Phase I modalities (MRI, FDG-PET, scalp EEG) is associated with favorable surgical outcomes in MRI-negative focal epilepsy. [CITATION NEEDED: Knowlton et al., 2009 — confirm specific citation before formal use.] SSP artifact quality directly determines whether reported spike foci are reliable enough to inform implantation hypotheses. In MRI-negative epilepsy, where MEG provides the primary non-invasive localizing evidence, SSP parameter decisions carry the highest methodological stakes.

**Low-frequency connectivity in epilepsy research:** Delta-band (0.5–4 Hz) and theta-band (4–8 Hz) MEG connectivity is of interest in epilepsy network research for characterizing slow pathological synchrony. The cardiac fundamental (~1 Hz) and its harmonics fall directly in the delta band; without cardiac SSP, these frequencies contain artifact-driven spurious coherence that mimics genuine network coupling. Cardiac SSP is mandatory before any delta-band connectivity analysis. [EXPERT NOTE: After single-component cardiac SSP, residual cardiac harmonics may remain if the MCG has multiple spatial modes. Examine coherence spectra at the heart rate and its harmonics post-SSP as a quality check.]

**Graph-theoretic epilepsy networks:** In network analyses computing graph metrics (hub degree, clustering, betweenness centrality), retained cardiac artifact inflates the degree of bilateral temporal sensor nodes — creating phantom hub structure that could be misinterpreted as evidence of temporal network pathology. Cardiac SSP flattens this artifact-driven hub structure. [EXPERT NOTE: No published benchmark study has directly quantified the effect of SSP component count on graph-level epilepsy network metrics in a controlled dataset. This methodological gap in the field implies that reported hub topographies in MEG epilepsy connectivity papers should be interpreted with caution unless SSP preprocessing is documented.]

**Frontal lobe epilepsy and blink SSP:** Frontal IEDs share spatial proximity with blink artifact topographies. Research (qualitative) suggests that SSP blink rejection in frontal epilepsy carries higher risk of attenuating epileptiform components than in temporal lobe cases. Expert review of blink SSP component topographies is strongly recommended when the putative seizure onset zone is frontal. [UNCERTAIN: Empirical data comparing SSP and ICA for frontal epilepsy connectivity pipelines is limited in the published literature.]

**Pediatric epilepsy MEG:** Children have larger artifact amplitudes relative to cortical signals due to smaller head size and closer cardiac proximity to sensors. Blink amplitude in pediatric recordings is typically 1.5–3 times larger relative to cortical signal than in adults [UNCERTAIN: no single normative reference confirmed]. This amplifies both the need for SSP and the risk from excessive rank reduction. Pediatric MEG centers may employ ICA or custom band-limited SSP for young children. [EXPERT NOTE: For patients undergoing hemispherotomy evaluation, asymmetric brain anatomy may produce asymmetric cardiac SSP component topographies; expert review is essential.]

**High-frequency oscillations (HFOs) and SSP:** Cardiac artifacts have spectral energy extending into the gamma band; residual cardiac artifact could produce spurious HFO-like events if not adequately suppressed. [UNCERTAIN: The specific contribution of residual cardiac artifact to false-positive MEG HFO detection has not been extensively characterized in the published literature.] Standard cardiac SSP (computed from QRS epoch windows) should substantially reduce broadband cardiac contamination, but this should be verified by examining HFO candidate events for periodicity matching the cardiac rate.

---

## Connectivity Analysis Integration

SSP is a prerequisite — not a connectivity method itself — but it shapes the output of every connectivity metric downstream.

**Modification of sensor covariance structure:** SSP introduces structured zeros into the sensor covariance matrix: the directions U_i are removed entirely from the data's linear span. All connectivity metrics computed from cross-sensor covariance (coherence, PLV, PLI, wPLI, AEC) will reflect this modified structure. This is generally desirable (artifact-driven synchrony removed) but the specific directions removed should be documented.

**Spurious connectivity removed by cardiac SSP:** The MCG produces a spatially correlated field across bilateral temporal sensors, inflating coherence and PLV at heart-rate harmonics (~1, 2 Hz). This phantom connectivity can be mistaken for genuine delta-band temporal network coupling. Cardiac SSP substantially eliminates this artifact-driven synchrony.

**Spurious connectivity removed by blink SSP:** Blink artifacts create transient correlated fields across frontal sensors, inflating short-latency PLV in the frontal network. Saccade artifacts produce rapid transient synchronization events that inflate dynamic connectivity in sliding-window analyses. Blink and saccade SSP stabilizes graph metrics across time windows.

**Imaginary coherence as partial mitigation:** Because cardiac and blink artifacts arrive at near-zero phase lag across sensors, they contribute primarily to the real part of the cross-spectrum. Imaginary coherence (Im(Cxy)) is therefore partially resistant to artifact inflation. However, saccade artifacts can produce transient phase-shifted patterns, so imaginary coherence does not provide complete protection; SSP blink and saccade removal remains advisable.

**Beamformer source reconstruction and SSP rank:** Beamformer (LCMV, SAM) and minimum-norm solutions for source-level connectivity time series depend on the sensor covariance matrix rank. With K active SSP projectors, the effective covariance rank drops from Nsensors to Nsensors - K. Beamformer regularization should account for this rank deficiency. In Brainstorm, noise covariance computed in Tutorial 21 from SSP-projected data maintains internal consistency with the projectors applied to the analysis data in Tutorial 22.

**Cross-session connectivity comparisons:** If SSP projectors differ between recording sessions (different cardiac event counts, different blink counts, or different selected components), the effective rank reduction and spatial directions removed differ between sessions. This introduces a structured confound in within-subject longitudinal connectivity studies. Standardizing the number and direction of SSP projectors across sessions, or using a fixed projector derived from a reference session, is recommended where feasible.

**Alpha-band connectivity:** The warning against including 8–12 Hz in the blink SSP frequency band is directly a connectivity warning. A projector estimated with alpha content removes alpha-band coherence from the entire recording, suppressing genuine 8–12 Hz inter-regional synchrony that is a primary connectivity measure in resting-state studies.

---

## Learning Path

**To understand this more deeply:**

- Study: Linear algebra — orthogonal projectors, SVD, idempotent matrices. A solid reference is Strang (2016). *Introduction to Linear Algebra.* Wellesley-Cambridge Press.
- Study: Principal Component Analysis and its relationship to SVD. Jolliffe (2002). *Principal Component Analysis.* Springer. [CITATION NEEDED: confirm edition]
- Read: The original SSP formalization for MEG: Uusitalo, M.A. & Ilmoniemi, R.J. (1997). Signal-space projection method for separating MEG or EEG into components. *Medical & Biological Engineering & Computing*, 35(2), 135–140.
- Read: MNE-Python SSP documentation and Hämäläinen MNE reference manual for the implementation-level perspective.
- Read: ICA comparison for artifact removal — Vigário, R. et al. (2000). Independent component approach to the analysis of EEG and MEG recordings. *IEEE Transactions on Biomedical Engineering*, 47(5), 589–593. [CITATION NEEDED: verify details]
- Read: For EEG-fMRI BCG artifact — Allen, P.J. et al. (1998). Identification of EEG events in the MR scanner. *NeuroImage*, 8(3), 229–239. [CITATION NEEDED: verify details]
- Practice: Compute SSP for a dataset with a known strong cardiac artifact; compare S_11/trace(S) across different window widths; plot the difference between pre- and post-SSP source estimates on the MRI surface to observe where signal is attenuated.
- Practice: Compute and examine the combined projector matrix P_combined = I - U_all U_all^T: verify idempotence (P_combined^2 = P_combined); examine its eigenspectrum (should be K zeros and Nsensors-K ones).

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Signal-Space Projection (SSP) | algorithm | A linear spatial filtering method that identifies artifact field topographies via SVD of artifact-epoch data, then projects all sensor recordings onto the subspace orthogonal to those topographies using P_perp = I - UU^T. Preserves brain signals that are geometrically orthogonal to artifact directions. | PCA, SVD, orthogonal projector, noise subspace, ICA | intermediate |
| Orthogonal projector | algorithm | A matrix P satisfying P^2 = P (idempotence) and P^T = P (symmetry). In SSP, P_perp = I - UU^T projects sensor data onto the complement of the artifact subspace spanned by columns of U. Each component column in U reduces the effective data rank by one. | SSP, SVD, rank reduction | intermediate |
| Magnetocardiogram (MCG) | signal | The magnetic field generated by ventricular myocardial depolarization during the cardiac QRS complex, detected by MEG sensors. The source is external to the BEM head volume; in CTF MEG it produces a bilateral temporal field pattern 10–50 times larger than typical interictal epileptiform discharges. | cardiac artifact, QRS complex, SSP, MEG | beginner |
| Corneoretinal potential | signal | The standing electrical dipole between the cornea (+0.4 to +1.0 mV relative to retina) that serves as the source of blink and saccade artifacts in EEG and MEG. The dipole rotates with eye movements, producing field changes at scalp sensors conducted through the BEM head volume. | blink artifact, saccade, EOG, SSP | intermediate |
| Noise subspace orthogonality | algorithm | The core assumption of SSP: that brain signals are geometrically orthogonal in sensor space to artifact topographies, so that projecting out the artifact subspace does not attenuate neural signals. Violated when deep brain sources produce field topographies geometrically similar to the artifact pattern. | SSP, signal-space projection, artifact subspace | advanced |
| Artifact subspace | algorithm | The low-dimensional linear subspace of sensor space spanned by the dominant artifact field topography vectors U_i identified via SVD of artifact-epoch data. SSP removes sensor signal components lying in this subspace. | SVD, SSP, noise subspace, rank reduction | intermediate |
| On-the-fly projection | software | An architecture in which data transformation is applied dynamically during file reading rather than permanently modifying the stored file. In Brainstorm, SSP projectors in the channel file (ChannelMat.Projector) are applied each time a raw file is read, preserving the original data and enabling iterative refinement. | SSP, ChannelMat.Projector, CompMask | beginner |
| ChannelMat.Projector | software | The MATLAB structure array within a Brainstorm channel file (.mat) that stores SSP and other spatial projectors. Fields include Components [Nsensors x Ncomponents], CompMask (binary selector), Status (0/1/2), Comment, and SingularValues. Controls which projectors are applied on-the-fly during data reading. | SSP, on-the-fly projection, CompMask, Status | intermediate |
| CompMask | software | A binary array in ChannelMat.Projector indicating which individual SSP component vectors within a projector entry are selected (1) for application during data reading. Allows selective activation of individual PCA components within a computed projector set. | ChannelMat.Projector, SSP, on-the-fly projection | intermediate |
| Rank reduction (SSP) | algorithm | The decrease in effective rank of the sensor data space caused by applying K SSP projector components. After SSP, effective rank = Nsensors - K. Affects noise covariance estimation, regularization of source inversion methods, and beamformer solutions. More consequential for low-density EEG than for high-channel MEG. | SSP, beamformer, minimum-norm, noise covariance | advanced |
| Ballistocardiogram (BCG) | signal | An induction artifact in simultaneous EEG-fMRI recordings caused by periodic head motion in the static MRI magnetic field (B0), producing voltages in EEG leads via Faraday induction. Distinct from the MCG in MEG; scales with B0 field strength and lead geometry. SSP applied to BCG-epoch windows is a common suppression strategy. | cardiac artifact, EEG-fMRI, SSP, MRI | advanced |
| Effective lead field (after SSP) | algorithm | The BEM-derived lead field matrix L [Nsensors x 3*Nsources] after SSP projection: L_projected = P_perp · L. Brain sources whose sensor topographies overlap with the artifact subspace will have reduced apparent amplitudes in the projected lead field, biasing source localization. | lead field, BEM, SSP, source estimation | advanced |
| Saccade artifact | signal | An artifact in MEG/EEG caused by rapid ballistic eye movement (saccade), which rotates the corneoretinal dipole vector and produces a step-like field change at sensors. In MEG, saccades produce a lateralized frontal topography captured as component #2 of blink-epoch SSP. | corneoretinal potential, blink artifact, SSP, EOG | beginner |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 13 — ArtifactsSsp](https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsSsp)_
