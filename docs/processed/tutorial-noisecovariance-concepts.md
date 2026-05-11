# Tutorial 21 — Noise and Data Covariance Matrices

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance
**Medical Disclaimer:** This content is for research and education only. No output constitutes medical advice.
**Extraction Quality:** partial

## Steps

### Step 1: Compute noise covariance from recordings
- **What:** Estimates noise covariance matrix from baseline or empty-room recordings: `NoiseCov = F * F' / Nsamples`.
- **Why:** Source estimation algorithms require a noise model to weight channels and regularize the inverse problem.
- **Input:** Baseline segment or dedicated noise recording; requires at least N*(N+1)/2 samples where N = number of sensors.
- **Output:** noisecov_*.mat file containing noise covariance matrix, fourth moment matrix, and sample count.
- **Key Parameters:** Baseline correction: Block by block or Global; Minimum samples: N*(N+1)/2.
- **Common Mistakes:** Too few samples → rank-deficient covariance matrix; noise data collected different day introduces non-stationarity.
- **Clinical Relevance:** In epilepsy, interictal spikes or ictal activity in baseline window will corrupt the noise estimate and degrade source localization.
- **Mathematical Basis:** `NoiseCov = F * F' / Nsamples` where F is [Nchannels × Nsamples] data matrix.
- **Limitations:** [UNCERTAIN: MEG-specific and EEG-specific guidance sections not fully extracted]; identity matrix fallback loses spatial noise structure.

### Step 2: Compute data covariance
- **What:** Estimates data covariance matrix from the active signal window (evoked response or spontaneous data).
- **Why:** Required by beamformer (LCMV) methods; describes spatial covariance of brain signal used to design spatial filters.
- **Input:** Active signal window: minimum 500 ms for evoked responses, minimum 30 s for spontaneous data.
- **Output:** ndatacov_*.mat file with same structure as noise covariance.
- **Key Parameters:** Evoked window minimum: 500 ms; Spontaneous window minimum: 30 s.
- **Mathematical Basis:** LCMV filter: `W = (C_d^-1 * L) / (L' * C_d^-1 * L)` where C_d is data covariance and L is lead field.
- **Clinical Relevance:** In epilepsy beamformer analysis, data covariance captures ictal/interictal signal spread enabling seizure focus localization.

### Step 3: Select noise covariance modeling option
- **What:** Choose from: Compute from recordings, No noise modeling, Import from file, or Import from Matlab.
- **Why:** Different situations require different noise models; wrong choice can ignore noise structure entirely.
- **Key Parameters:** Option: "Compute from recordings" (preferred).
- **Common Mistakes:** 'No noise modeling' uses identity matrix ignoring sensor-specific noise levels; recommended only as last resort.

## Key Concepts

| Term | Definition |
|---|---|
| Noise covariance matrix | [Nchannels × Nchannels] matrix encoding statistical covariance of sensor noise |
| Data covariance matrix | Square matrix encoding spatial covariance of active brain signal for beamforming |
| Whitening | Transformation by inverse square root of noise covariance to normalize noise across sensors |
| Fourth moment matrix | Higher-order statistical moment stored alongside covariance for advanced noise modeling |
| Baseline correction | Removal of DC offset before covariance estimation, block-by-block or globally |

## Parameters

| Parameter | Value | Notes |
|---|---|---|
| NoiseCov formula | F * F' / Nsamples | Sample covariance estimator |
| Minimum samples | N*(N+1)/2 | Statistical minimum where N = number of channels |
| Evoked data covariance window | 500 ms minimum | Minimum for stable evoked data covariance |
| Spontaneous data covariance window | 30 s minimum | Minimum for stable resting-state data covariance |

## Menu Paths

- Right-click subject node > Noise covariance > Compute from recordings
- Right-click subject node > Noise covariance > No noise modeling
- Right-click subject node > Noise covariance > Import from file
- Right-click subject node > Noise covariance > Import from Matlab

## Clinical Connections

- Interictal spike contamination of baseline segments degrades noise covariance estimates and corrupts epileptic focus localization
- Resting-state EEG considerations for noise estimation relevant to drug-resistant epilepsy connectivity studies
- [CONTENT GAP: Epilepsy-specific noise covariance section UNEXTRACTABLE from source]

## Mathematical Concepts

- Sample covariance: `NoiseCov = F * F' / Nsamples`
- Minimum samples for full-rank matrix: `N*(N+1)/2`
- LCMV beamformer data covariance: `W = C_d^-1 * L * (L' * C_d^-1 * L)^-1`
- Whitening transform using inverse noise covariance

## Content Gaps

- [CONTENT GAP: MEG-specific noise covariance estimation guidance UNEXTRACTABLE]
- [CONTENT GAP: EEG-specific noise covariance estimation guidance UNEXTRACTABLE]
- [CONTENT GAP: Epilepsy-specific noise covariance considerations UNEXTRACTABLE]
- [CONTENT GAP: Resting-state EEG subsection UNEXTRACTABLE]
