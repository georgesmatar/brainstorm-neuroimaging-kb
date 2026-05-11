---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
tutorial_number: 22
tutorial_slug: sourceestimation
fetched_at: 2026-05-04T00:00:00Z
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
    text: Tutorial 22: Source estimation
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance
    text: Noise covariance
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel
    text: Head model
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
    text: Scouts
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency
    text: Time-frequency
extraction_quality: partial
extraction_notes: WebFetch returned a detailed extraction covering all major sections. Some inline UI details and figure captions may be incomplete. All parameter names, formulas, menu paths, and procedural steps are preserved as returned.
---

# Tutorial 22: Source estimation

**Authors:** Francois Tadel, Elizabeth Bock, Rey R Ramirez, John C Mosher, Richard M Leahy, Sylvain Baillet

## Contents

1. Background
2. Source estimation options
3. Computing sources for an average
4. Display: Cortex surface
5. Recommended post-processing steps
6. Display: MRI Viewer
7. Display: MRI 3D
8. Sign of constrained maps
9. Unconstrained orientations
10. Standardization of source maps
11. Delete your experiments
12. Computing sources for single trials
13. Averaging in source space
14. Note for beginners
15. Averaging normalized values
16. Display: Contact sheets and movies
17. Model evaluation
18. Advanced options: Minimum norm
19. Advanced options: LCMV beamformer
20. Advanced options: Dipole modeling
21. Combining MEG+EEG for source estimation
22. On the hard drive
23. Additional documentation

---

## Background

[UNEXTRACTABLE: Background section paragraphs — full text not returned by WebFetch]

---

## Source estimation options

### Three source estimation approaches

1. **Minimum-norm (MN) imaging** estimates the amplitude of brain sources distributed across the brain or constrained to the cortex.

2. **Beamforming** features the well-studied linearly constrained minimum variance (LCMV) beamformer to estimate source activity through a spatial filtering procedure.

3. **Dipole modeling** adjusts the parameters of a single current dipole fitted to the sensor data at each point in time.

### MN imaging variants

- **Current Density Map**: Units scaled to pA-m; represents L2-minimum norm estimate of brain current consistent with MNE methodology.
- **dSPM**: Dynamical Statistical Parametric Mapping approach by Dale et al. (2000), based on the default MN option above and scaled with respect to the noise covariance. Results are z-scores (unitless).
- **sLORETA**: Standardized LOw Resolution brain Electromagnetic TomogrAphy approach proposed by Pascual-Marqui (2002). Output units: A-m.

### Dipole orientations

- **Constrained: Normal to cortex** — Available for surface grids only; kernel size [Nvertices x Nchannels]
- **Loose** — Surface grids only; includes tangential dipoles; recommended values 0.1–0.6; kernel size [3*Nvertices x Nchannels]
- **Unconstrained** — Surface and volume grids; 3 orthogonal dipoles per location; kernel size [3*Nvertices x Nchannels]

---

## Computing sources for an average

1. Right-click on average response
2. Select "Compute sources [2018]"
3. Choose options: Minimum norm imaging, Current density map, Constrained orientation

---

## Display: Cortex surface

### Surface Tab Controls

- Amplitude threshold (percentage of maximum)
- Min size (removes smaller clusters)
- Transparency (adjusts opacity)
- Smooth (increases smoothing kernel size in voxels)

---

## Recommended post-processing steps

Please be cautious not to interpret disconnected colored patches as distinct brain activations without further post processing. Suggestions include spatial smoothing, unconstrained models, or z-score transformation.

The absolute spatial resolution of MEG source mapping is limited (~5–10 mm, worse in EEG), although its relative resolution between experimental conditions, hence with post processing, can be much finer (1 mm or less).

---

## Display: MRI Viewer

Menu path: Right-click source file > Cortical activations > Display on MRI (MRI Viewer)

MIP (Maximum Intensity Projection) options:
- MIP Anatomy
- MIP Functional

---

## Display: MRI 3D

Menu path: Right-click source file > Cortical activations > Display on MRI (3D)

---

## Sign of constrained maps

A typical brain map will show stripes of positive and negative values, with sign changes around sulcal locations. This is another manifestation of the limited absolute spatial resolution of MEG/EEG source mapping.

Sources on opposite sides of a sulcus are oriented in opposite directions by default. Source mapping shows they have opposite signs, meaning that the respective neural currents are estimated as flowing in the same direction.

---

## Unconstrained orientations

For unconstrained/loose orientations: Brainstorm displays the norm of the vectorial sum of the three orientations at each vertex.

```
S = sqrt(Sx² + Sy² + Sz²)
```

This results in only positive values displayed over the source map.

---

## Standardization of source maps

### Standardization process

1. Select source files
2. Run "Standardize > Baseline normalization"
3. Define baseline interval: [-100, -1.7] ms
4. Choose Z-score transformation option
5. Uncheck "Use absolute values" to preserve sign

### When to use non-standardized current density maps

- Computing imaging kernels shared across single trials
- Averaging across MEG/EEG runs
- Deriving spectral, time-frequency, or connectivity measures

### When to use standardized maps

- Trial average source maps (ERP/ERF)
- Group analysis of source maps

---

## Computing sources for single trials

[UNEXTRACTABLE: Detailed single-trial source computation steps — full text not returned by WebFetch]

---

## Averaging in source space

1. Drag averages to Process1 tab
2. Press [Process sources] button
3. Run "Average > Average files"
4. Select "By trial group (subject average)"
5. Choose "Arithmetic average" function
6. Check "Weighted average" option

---

## Note for beginners

[UNEXTRACTABLE: Beginner note full text — not returned by WebFetch]

---

## Averaging normalized values

Averaging normalized source maps within a single subject requires more attention than averaging current density maps. Since averaging reduces variance, the resulting source maps will have a different statistical distribution than the nominal distribution of the individual maps.

For dSPM: An averaged dSPM map has variance equal to 1/N (and thus standard deviation equal to 1/sqrt(N)).

For Z-score: When computing averages at the subject level: Always avoid averaging Z-score maps. Average the current density maps, then normalize.

---

## Display: Contact sheets and movies

Menu paths:
- `Snapshot > Time contact sheet: Figure`
- `Snapshot > Movie (time): All figures`

---

## Model evaluation

One way to evaluate the accuracy of the source reconstruction is to simulate recordings using the estimated source maps.

Menu path: Right-click source file > Model evaluation > Simulate recordings

Process: Compute an error measure from the residuals (recordings - simulated).

---

## Advanced options: Minimum norm

### Noise covariance regularization options

- Regularize noise covariance (L2 norm, default 0.1)
- Median eigenvalue (stabilizes small eigenvalues)
- Diagonal noise covariance (zeros cross-covariances)
- No covariance regularization
- Automatic shrinkage (Ledoit-Wolf method, under testing)

### Signal-to-Noise Ratio

The signal covariance matrix is "whitened" by the noise covariance matrix, such that the whitened eigenspectrum has elements in terms of SNR (power). We find the mean of this spectrum, then take the square root to yield the average SNR (amplitude). The default in MNE and in Brainstorm is '3', i.e. the average SNR (power) is 9.

### Output modes

**Kernel only:** Saves only the linear inverse operator. The multiplication with the recordings is done on the fly by Brainstorm in a transparent way. Always select this option when possible.

**Full results:** Saves in one big matrix the values of all the sources (15,000) for all the time samples (361). Size approximately 45 MB for 600 ms recordings.

---

## Advanced options: LCMV beamformer

**Measure:** Pseudo Neural Activity Index (PNAI), named after the definition of the Neural Activity Index (NAI). Results are unitless z-score equivalents.

### Requirements

- Data covariance matrix
- Noise covariance matrix (can use identity matrix if unavailable)
- Recommended dipole orientation: unconstrained
- Data covariance regularization: median eigenvalue recommended

### Limitation

Pre-whitening with the noise covariance matrix has not yet been implemented for the LCMV beamformer, and only the data covariance is used in the current version.

---

## Advanced options: Dipole modeling

Dipole modeling fits a single dipole at each potential source location to produce a dipole scanning map. Recommends using subsequent "dipole scanning" process to optimize orientation. This function does not fit multiple simultaneous dipoles.

---

## Combining MEG+EEG for source estimation

Cross-modality calculations — the fusion between MEG and EEG data to yield a joint source map — are very sensitive to covariance calculations and head model approximations.

Recommendation: compute each source map separately and then combine them visually or quantitatively.

As of Spring of 2018, we have also elected to NOT account for cross-covariances between different sensor types.

---

## On the hard drive

### Mandatory fields in source files

| Field | Description |
|---|---|
| ImagingKernel | Linear inverse operator [Nsources x Nchannels] |
| ImageGridAmp | Full source time series [Nsources x Ntime] |
| Time | [1 x Ntime] sample values in seconds |
| nComponents | 1=Constrained, 3=Unconstrained, 0=Mixed |
| Function | 'mn', 'mnp', 'dspm', 'dspm2018', 'sloreta', 'lcmv', etc. |
| HeadModelType | 'surface', 'volume', 'mixed' |
| HeadModelFile | Relative path to head model |
| SurfaceFile | Relative path to cortex surface |
| GridLoc | [Nvertices x 3] source positions (empty for surface models) |
| GridOrient | [Nvertices x 3] normal direction (empty for volume/unconstrained) |
| GoodChannel | [1 x Nchannels] indices used for source estimation |
| DataFile | Relative path to recordings file |
| Comment | Display string |

### Optional fields

| Field | Description |
|---|---|
| Options | Inverse calculation parameters |
| Whitener | Noise covariance whitener |
| DataWhitener | Data covariance whitener |
| SourceDecompVa | [3 x Nsources] SVD vectors (unconstrained only) |
| SourceDecompSa | [3 x Nvertices] SVD singular values (unconstrained only) |
| Std | Number of trials for averaged files |
| DisplayUnits | Force specific display units |
| ChannelFlag | [Nchannels x 1] channel status |
| Leff | Effective number of averages |

### Useful functions

- `in_bst_results(ResultsFile, LoadFull, FieldsList)`
- `in_bst(FileName, TimeBounds, LoadFull)`
- `bst_process('LoadInputFile', FileName, Target, TimeWindow, OPTIONS)`

---

## Additional documentation

### Related tutorials

- Volume source estimation
- Deep cerebral structures
- Computing and displaying dipoles
- Dipole fitting with FieldTrip
- Maximum Entropy on the Mean (MEM)

### Filter Tab note

Note that opening the source maps can be very long because of the filters for visualization. Check in the Filter tab, you may have a filter applied with the option 'Filter all results' selected.

[NOTE: Brainstorm's online filters do not affect the z-transformed source maps. Using the Filter tab and applying a bandpass filter will update the display of all sensor time series and source maps on display, except the z-transformed maps.]

### References

- Baillet S, Mosher JC, Leahy RM: "Electromagnetic brain mapping," IEEE SP MAG 2001
- Dale AM, Liu AK, Fischl BR, et al.: "Dynamic statistical parametric mapping: combining fMRI and MEG for high-resolution imaging of cortical activity," Neuron 2000 Apr, 26(1):55-67
- Pascual-Marqui RD: "Standardized low-resolution brain electromagnetic tomography (sLORETA): technical details," Methods Find Exp Clin Pharmacol 2002, 24 Suppl D:5-12
- Jaiswal A, et al.: "Comparison of beamformer implementations for MEG source localization," NeuroImage. 2020 Aug 1, 216:116797
- Westner BU, et al.: "A unified view on beamformers for M/EEG source reconstruction," NeuroImage. 2022 Feb 1;246:118789

---

## Menu paths summary

- Right-click source file > Cortical activations > Display on cortex
- Right-click source file > Cortical activations > Display on MRI (MRI Viewer)
- Right-click source file > Cortical activations > Display on MRI (3D)
- Right-click average response > Compute sources [2018]
- Right-click source file > Model evaluation > Simulate recordings
- Right-click source file > File > View file contents
- Right-click source file > File > View file history
- Snapshot > Time contact sheet: Figure
- Snapshot > Movie (time): All figures
- Process menu: Sources > Spatial smoothing
- Process menu: Sources > Scale averaged dSPM
- Process menu: Sources > Downsample to atlas
- Process menu: Standardize > Baseline normalization
- Process menu: Pre-process > Band-pass filter
- Process menu: Average > Average files
