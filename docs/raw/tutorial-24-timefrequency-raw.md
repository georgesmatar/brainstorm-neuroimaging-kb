---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency
tutorial_number: 24
tutorial_slug: timefrequency
fetched_at: 2026-05-04T00:00:00Z
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency
    text: Tutorial 24: Time-frequency
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
    text: Scouts
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
    text: Source estimation
extraction_quality: partial
extraction_notes: WebFetch returned a moderately detailed extraction. Some sections (e.g., Display shortcuts, detailed process option parameters, full normalization steps) were summarized rather than extracted verbatim. Core definitions, formulas, recommendations, and file structure are preserved as returned.
---

# Tutorial 24: Time-frequency

**Authors:** [UNEXTRACTABLE: Author list not returned by WebFetch]

## Contents

1. Introduction
2. Morlet wavelets
3. Edge effects
4. Simulation
5. Process options
6. Display: Time-frequency map
7. Display: Mouse and keyboard shortcuts
8. Display: Power spectrum and time series
9. Normalized time-frequency maps
10. Tuning the wavelet parameters
11. Hilbert transform
12. MEG recordings: Single trials
13. Display: All channels
14. Display: Topography
15. Scouts
16. Full cortical maps
17. Unconstrained sources
18. Getting rid of the edge effects
19. On the hard drive
20. Additional documentation

---

## Introduction

The tutorial explains how to compute time-frequency decomposition of MEG/EEG recordings using complex Morlet wavelets and Hilbert transforms.

The challenge addressed: oscillations at certain frequencies have lower amplitudes than slower signal components, making them difficult to observe in the time domain.

---

## Morlet wavelets

Complex Morlet wavelets feature "a sinusoid weighted by a Gaussian kernel" and capture local oscillatory components.

They provide variable time-frequency resolution:
- Low frequencies: high frequency resolution but poor time resolution
- High frequencies: poor frequency resolution but high time resolution

---

## Edge effects

Wavelet coefficients are weaker at signal edges due to zero padding during convolution.

### Formula

```
FWHM_t = FWHM_tc × fc / f / 2
```

Where:
- FWHM_t = duration of edge effects in seconds at frequency of interest
- FWHM_tc = full width at half maximum in time (wavelet parameter)
- fc = central frequency of the wavelet
- f = frequency of interest

Edge effects span FWHM_t seconds at your frequency of interest.

---

## Simulation

[UNEXTRACTABLE: Simulation section details — not returned by WebFetch]

---

## Process options

Time-frequency process options include:

- **Time definition**: Same as input or grouped in time bands
- **Frequency definition**: Linear, logarithmic, or grouped
- **Morlet wavelet parameters**: Central frequency, time resolution
- **Compute measure choices**: Power, magnitude, none

---

## Display: Time-frequency map

[UNEXTRACTABLE: Detailed display steps and screenshots — not fully returned by WebFetch]

Includes frequency slider for navigating the map.

---

## Display: Mouse and keyboard shortcuts

- Left-click: selection
- Mouse wheel: zoom
- Right-click: panning

[UNEXTRACTABLE: Full keyboard shortcut list — not returned by WebFetch]

---

## Display: Power spectrum and time series

[UNEXTRACTABLE: Power spectrum and time series display details — not returned by WebFetch]

---

## Normalized time-frequency maps

### Normalization methods

1. **Spectrum normalization** (1/f compensation)
2. **Baseline normalization** using ERS/ERD (event-related synchronization/desynchronization)

---

## Tuning the wavelet parameters

[UNEXTRACTABLE: Parameter tuning guidance details — not returned by WebFetch]

---

## Hilbert transform

Filters signals in frequency bands then extracts the envelope using the Hilbert transform. Uses band-pass filters with 60 dB stop-band attenuation.

---

## MEG recordings: Single trials

[UNEXTRACTABLE: Single-trial MEG processing details — not returned by WebFetch]

### Key recommendation

Compute average of individual trial time-frequency maps, not time-frequency of averaged trials.

---

## Display: All channels

[UNEXTRACTABLE: All-channels display details — not returned by WebFetch]

---

## Display: Topography

[UNEXTRACTABLE: Topography display details — not returned by WebFetch]

---

## Scouts

Scout-based computation uses regions of interest for time-frequency analysis.

[UNEXTRACTABLE: Scout-specific TF analysis steps — not returned by WebFetch]

---

## Full cortical maps

Uses storage optimization for full cortical map time-frequency computation.

[UNEXTRACTABLE: Full cortical maps computation steps — not returned by WebFetch]

---

## Unconstrained sources

For unconstrained source orientations: power is summed across the three orientations.

[UNEXTRACTABLE: Unconstrained source TF details — not returned by WebFetch]

---

## Getting rid of the edge effects

Select baseline windows carefully considering edge effects at different frequencies.

Recommendation: Extend epochs beyond analysis window to manage edge effects.

[UNEXTRACTABLE: Detailed edge effect removal steps — not returned by WebFetch]

---

## On the hard drive

### File structure: timefreq_*.mat

| Field | Description |
|---|---|
| TF | Time-frequency matrix |
| TFmask | Mask for edge effects |
| Std | Standard deviation if averaged |
| Time | Time vector |
| Freqs | Frequency information |
| RowNames | Row names |
| Measure | Measurement type |
| Method | Processing method |
| History | Processing history |

---

## Additional documentation

### Referenced article

- Bertrand O and Tallon-Baudry C (2000): on oscillatory gamma activity in object representation.

[UNEXTRACTABLE: Additional documentation links — full list not returned by WebFetch]
