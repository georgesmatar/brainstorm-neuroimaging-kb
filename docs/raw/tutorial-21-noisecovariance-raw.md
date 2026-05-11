---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance
tutorial_number: 21
tutorial_slug: noisecovariance
fetched_at: 2026-05-04T00:00:00Z
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance
    text: Tutorial 21: Noise and data covariance matrices
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
    text: Source estimation
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel
    text: Head model
extraction_quality: partial
extraction_notes: WebFetch returned a summarized extraction. Some inline details, exact figure captions, and exhaustive link lists may be incomplete. Core instructional content, parameter values, and menu paths are preserved as returned.
---

# Tutorial 21: Noise and data covariance matrices

**Authors:** Francois Tadel, Elizabeth Bock, John C Mosher, Richard Leahy, Sylvain Baillet

## Contents

1. Noise covariance
2. Variations on how to estimate sample noise covariance
3. Recommendations
4. Data covariance
5. On the hard drive
6. Additional documentation

---

## Noise covariance

Modeling and measuring certain characteristics of the noise contaminating the data is beneficial to source estimation.

### Right-click menu options for noise covariance

- Compute from recordings
- No noise modeling
- Import from file
- Import from Matlab

### Baseline correction options

- Block by block
- Global

### Formula

```
NoiseCov = F * F' / Nsamples
```

### Minimum sample requirement

At least N*(N+1)/2 samples, where N is the number of sensors.

---

## Variations on how to estimate sample noise covariance

### The case of MEG

[UNEXTRACTABLE: Detailed MEG-specific noise covariance estimation content — full paragraph text not returned by WebFetch]

### The case of EEG

[UNEXTRACTABLE: Detailed EEG-specific noise covariance estimation content — full paragraph text not returned by WebFetch]

#### EEG in resting-state conditions

[UNEXTRACTABLE: Detailed resting-state EEG subsection content — full paragraph text not returned by WebFetch]

#### Epilepsy

[UNEXTRACTABLE: Epilepsy-specific noise covariance considerations — full paragraph text not returned by WebFetch]

---

## Recommendations

We encourage the use of noise recordings collected the same day as the subject's recordings (if possible just before the session).

---

## Data covariance

### Data covariance windows

- Evoked responses: minimum 500 ms
- Spontaneous data: minimum 30 s

---

## On the hard drive

### Structure of the noise/data covariance files: noisecov_*.mat / ndatacov_*.mat

Fields:

- **Comment**: Display string
- **NoiseCov**: Covariance matrix
- **FourthMoment**: Fourth moment matrix
- **nSamples**: Number of samples used

### Related functions

- `process_noisecov.m`
- `bst_noisecov.m`
- `panel_noisecov.m`

---

## Additional documentation

[UNEXTRACTABLE: Additional documentation links — full list not returned by WebFetch]
