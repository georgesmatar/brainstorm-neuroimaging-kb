# Tutorial 22 — Source Estimation

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
**Medical Disclaimer:** This content is for research and education only. No output constitutes medical advice.
**Extraction Quality:** partial

## Steps

### Step 1: Choose source estimation approach
- **What:** Select one of three algorithms: minimum-norm imaging, LCMV beamformer, or dipole modeling.
- **Why:** Each algorithm makes different assumptions about source distribution; wrong choice yields misleading results.
- **Key Parameters:** Method: Minimum norm | LCMV | Dipole; Measure: Current density map | dSPM | sLORETA; Orientation: Constrained | Loose (0.1-0.6) | Unconstrained.
- **Mathematical Basis:** MN minimizes `||w||^2` subject to `Lw = d`; dSPM normalizes by noise covariance; LCMV: `W = (C_d^-1 * L) / (L' * C_d^-1 * L)`.
- **Common Mistakes:** Using LCMV without data covariance matrix; applying dipole modeling when multiple simultaneous sources are active.
- **Clinical Relevance:** In epilepsy, algorithm choice affects ability to localize seizure onset zone; beamforming resolves deep limbic sources.
- **Limitations:** MN has depth bias toward superficial sources; LCMV suppresses correlated sources; dipole cannot handle distributed generators.

### Step 2: Compute sources for an averaged response
- **What:** Run selected inverse algorithm on averaged ERP/ERF file to produce source map across cortical surface.
- **Why:** Averaged responses have higher SNR, suitable for characterizing spatial pattern of evoked activity.
- **Key Parameters:** Output mode: Kernel only (preferred) vs. Full results (~45 MB per file).
- **Mathematical Basis:** `source_amplitude = ImagingKernel * recordings_data`; `ImagingKernel = (L' * C_n^-1 * L + lambda * I)^-1 * L' * C_n^-1`.
- **Common Mistakes:** Selecting 'Full results' for large datasets wastes disk space.

### Step 3: Display source maps on cortex surface
- **What:** Visualize source amplitude values projected onto 3D cortical surface mesh with adjustable threshold, smoothing, transparency.
- **Why:** Spatial visualization allows identification of active brain regions and evaluation of reconstruction quality.
- **Key Parameters:** Amplitude threshold: percentage of maximum; Min size: user-defined cluster size; Smooth: kernel size; Transparency: 0-100%.
- **Common Mistakes:** Interpreting disconnected colored patches as distinct activations; ~5-10 mm absolute spatial resolution limits localization precision.
- **Clinical Relevance:** Surface maps directly visualize candidate epileptogenic zones; comparison with SEEG positions supports surgical planning research.

### Step 4: Standardize source maps with baseline normalization
- **What:** Apply Z-score or other baseline normalization to source maps for cross-subject comparison.
- **Why:** Raw current density values not directly comparable; normalization enables group-level analysis.
- **Key Parameters:** Baseline interval: [-100, -1.7] ms; Normalization type: Z-score | Percent change | ERS/ERD.
- **Mathematical Basis:** `Z-score = (x - mean_baseline) / std_baseline`; for averaged dSPM: variance = 1/N.
- **Common Mistakes:** Averaging Z-score maps across trials — average current density first, then normalize.
- **Clinical Relevance:** Z-scored maps enable comparison of interictal spike propagation across patients.

### Step 5: Compute sources for single trials
- **What:** Apply shared imaging kernel to each single trial, then average in source space.
- **Why:** Averaging in source space allows trial-by-trial source analysis.
- **Mathematical Basis:** `Source(t) = ImagingKernel * Data(t)` applied trial-by-trial.
- **Clinical Relevance:** Single-trial source analysis essential for connectivity estimation in epilepsy.

### Step 6: Evaluate source model quality
- **What:** Simulate scalp recordings from estimated source maps and compute residuals.
- **Why:** Large residuals indicate model mismatch or poor reconstruction.
- **Mathematical Basis:** `Residual = recordings - (L * source_estimates)`.

### Step 7: Configure advanced minimum norm options
- **What:** Set regularization strategy, SNR parameter, and output mode for the minimum norm operator.
- **Key Parameters:** Regularization: L2 norm (default 0.1); SNR amplitude: 3 (default); Output: Kernel only.
- **Mathematical Basis:** Whitened eigenspectrum in SNR units; regularized inverse: `(L'*C_n^-1*L + lambda*I)^-1`.
- **Clinical Relevance:** Regularization choice affects depth sensitivity — important for deep epileptic foci such as hippocampal sources.

### Step 8: Configure and run LCMV beamformer
- **What:** Compute linearly constrained minimum variance spatial filters using data covariance matrix.
- **Key Parameters:** Measure: PNAI; Orientation: Unconstrained (recommended); Data covariance regularization: Median eigenvalue.
- **Mathematical Basis:** `LCMV filter: W = C_d^-1 * L * (L' * C_d^-1 * L)^-1`; `NAI = W' * C_d * W / (W' * C_n * W)`.
- **Clinical Relevance:** LCMV used for localizing gamma-band activity at seizure onset zones in epilepsy surgery planning research.
- **Limitations:** Biased toward suppressing correlated sources; pre-whitening with noise covariance not yet implemented.

## Key Concepts

| Term | Definition |
|---|---|
| Minimum norm imaging (MN) | Source estimation finding minimum total power (L2 norm) current distribution |
| dSPM | Dynamical Statistical Parametric Mapping: MN normalized by noise covariance → z-scores |
| sLORETA | Source estimate with spatial smoothness normalization in A-m units |
| LCMV beamformer | Linearly Constrained Minimum Variance spatial filter using data covariance |
| Imaging kernel | Linear inverse operator [Nsources × Nchannels] transforming sensor data to source amplitudes |
| Constrained orientation | Dipole orientation fixed normal to cortical surface |
| PNAI | Pseudo Neural Activity Index: LCMV output measure, unitless z-score equivalent |

## Parameters

| Parameter | Value | Notes |
|---|---|---|
| L2 regularization | 0.1 | Default fraction |
| SNR (amplitude) | 3 | Corresponds to power SNR = 9; MNE default |
| MEG absolute spatial resolution | 5-10 mm | Worse for EEG |
| Baseline interval | [-100, -1.7] ms | Pre-stimulus window for normalization |
| Loose orientation range | 0.1-0.6 | Recommended range |
| Full results size | ~45 MB | For 15,000 sources × 361 time samples [APPROX] |

## Menu Paths

- Right-click average response > Compute sources [2018]
- Right-click source file > Cortical activations > Display on cortex
- Right-click source file > Cortical activations > Display on MRI (MRI Viewer)
- Right-click source file > Model evaluation > Simulate recordings
- Process menu > Standardize > Baseline normalization
- Process menu > Sources > Spatial smoothing

## Clinical Connections

- Minimum norm localizes interictal spike generators for presurgical evaluation (research only)
- LCMV beamforming identifies gamma-band seizure onset zones
- Z-scored maps enable inter-patient comparison of epileptic network topographies
- Depth bias of minimum norm may underestimate deep sources (hippocampus, insula) — relevant for temporal lobe epilepsy

## Mathematical Concepts

- L2 minimum norm: `argmin ||w||^2 subject to Lw = d`
- dSPM: `source_zscore = source / sqrt(diag(ImagingKernel * NoiseCov * ImagingKernel'))`
- LCMV: `W = C_d^-1 * L * (L' * C_d^-1 * L)^-1`
- Unconstrained source norm: `S = sqrt(Sx^2 + Sy^2 + Sz^2)`
- Tikhonov regularization: `(L'*C_n^-1*L + lambda*I)^-1`
- SNR power = (SNR amplitude)^2; default amplitude SNR=3, power SNR=9

## Uncertainty Flags

- [UNCERTAIN: Ledoit-Wolf shrinkage labeled under testing — may change in future versions]
- [UNCERTAIN: LCMV pre-whitening limitation may be resolved in newer Brainstorm versions]
