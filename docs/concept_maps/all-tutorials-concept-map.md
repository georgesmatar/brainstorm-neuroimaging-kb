# Brainstorm All-Tutorials Cross-Concept Map

Generated: 2026-05-06  
Source: 28 tutorial concept JSON files in `docs/processed/`  
Coverage: Tutorials T1–T28 (AllIntroduction series)

---

## Hub Concepts (Appear in 5+ Tutorials)

| Concept | Tutorials |
|---|---|
| SSP projectors | T1, T4, T13, T14, T15, T17 |
| Source estimation | T2, T3, T20, T21, T22, T23, T24, T25, T26, T27 |
| Scouts / ROI | T3, T22, T23, T24, T25, T26, T27 |
| Epoching | T7, T8, T14, T15, T16, T17 |
| Bad channels / Bad segments | T11, T12, T13, T14, T15, T16 |
| Time-frequency analysis | T15, T22, T23, T24, T25, T26, T27 |
| Connectivity analysis | T3, T4, T14, T22, T23, T24, T25, T26 |
| Head model / Forward model | T3, T4, T20, T21, T22 |
| Noise covariance | T10, T20, T21, T22 |
| Z-score normalization | T22, T25, T26, T27 |
| Event markers | T7, T8, T15 |
| MNI normalization | T2, T27 |
| FreeSurfer parcellation | T2, T3, T23 |
| Pipeline editor | T9, T27, T28 |
| Channel file | T1, T4, T11, T17 |

---

## Cross-Tutorial Concept Map

> Relationship types: `prerequisite` = B requires A first | `enables` = A makes B possible | `contrasts` = A and B are alternatives | `is_a_type_of` = A is a subtype of B | `requires` = A depends on B | `uses` = A applies B

| # | From Concept | Relationship | To Concept | Source Tutorial |
|---|---|---|---|---|
| 1 | Protocol creation | prerequisite | Anatomy import | T1 → T2 |
| 2 | Channel file | prerequisite | SSP projector application | T1 → T13 |
| 3 | Subject/Protocol structure | prerequisite | All downstream analysis | T1 → T2–T28 |
| 4 | Fiducial points (SCS) | prerequisite | SCS coordinate system | T2 |
| 5 | FreeSurfer mesh | prerequisite | Source estimation | T2 → T22 |
| 6 | MNI normalization | prerequisite | Group-level connectivity analysis | T2 → T26, T27 |
| 7 | Anatomy import | prerequisite | Head model computation | T2 → T20 |
| 8 | Default cortex surface | prerequisite | Head model computation | T3 → T20 |
| 9 | Surface parcellation (atlas) | enables | Connectivity node definition | T3 → T23, T24 |
| 10 | MRI/surface registration | enables | Source estimation accuracy | T3 → T22 |
| 11 | MEG-MRI coregistration | prerequisite | Head model computation | T4 → T20 |
| 12 | Channel file | prerequisite | Source estimation | T4 → T22 |
| 13 | SEEG channel groups | enables | iEEG connectivity analysis | T4 → T24, T26 |
| 14 | Visualization filter | contrasts | Process1 tab filter | T5 → T10 |
| 15 | Axis resolution (raw viewer) | enables | Epilepsy spike detection | T5 → T7, T12 |
| 16 | Multiple views | enables | Montage configuration | T6 → T4 |
| 17 | Event markers | prerequisite | Epoching | T7 → T15 |
| 18 | BAD segments (manual) | enables | Artifact rejection pipeline | T7 → T14 |
| 19 | Channel events | enables | SEEG spike marking | T7 → T12 |
| 20 | Corrected trigger latency | prerequisite | Accurate epoching | T8 → T15 |
| 21 | Stimulus jitter | contrasts | Clean ERP signal quality | T8 → T16 |
| 22 | Pipeline editor | enables | Automatic script generation | T9 → T28 |
| 23 | Pipeline saving | enables | Reproducible batch analysis | T9 → T27, T28 |
| 24 | PSD evaluation | prerequisite | Notch filter application | T10 → T10 |
| 25 | FIR filter | enables | Zero-phase filtering | T10 |
| 26 | Notch filter | contrasts | Power line artifact | T10 |
| 27 | Frequency filtering | prerequisite | Artifact detection | T10 → T12 |
| 28 | Bad channel marking | prerequisite | SSP projector training | T11 → T13 |
| 29 | Bad channel marking | prerequisite | Source estimation validity | T11 → T22 |
| 30 | ChannelFlag | enables | Clean trial averaging | T11 → T16 |
| 31 | Artifact detection (auto) | prerequisite | SSP projector computation | T12 → T13 |
| 32 | Artifact shape classification | enables | SSP training data purity | T12 → T13 |
| 33 | Cardiac SSP | prerequisite | Blink SSP (sequential cleaning) | T13 |
| 34 | SSP projectors | enables | Clean epoching | T13 → T15 |
| 35 | SSP projectors | enables | Valid source estimation | T13 → T22 |
| 36 | PCA decomposition | contrasts | ICA decomposition | T13 |
| 37 | SSP projectors (T13) | prerequisite | Automatic artifact detection loop | T13 → T14 |
| 38 | Bad segments | prerequisite | Epoching (trial rejection) | T14 → T15 |
| 39 | Bad segments | prerequisite | Connectivity analysis validity | T14 → T24, T26 |
| 40 | Bad segments (T14) | enables | Bad trial flagging | T14 → T15 |
| 41 | SSP projectors (T13) | prerequisite | Epoch import | T13 → T15 |
| 42 | Epochs | prerequisite | Trial averaging | T15 → T16 |
| 43 | Epoch length | enables | Time-frequency resolution | T15 → T24 |
| 44 | Averaging | enables | Sensor-level source estimation | T16 → T22 |
| 45 | Averaging | enables | Time-frequency on averaged ERP | T16 → T24 |
| 46 | Trial count balancing | prerequisite | Valid statistical comparisons | T16 → T26 |
| 47 | Magnetic field interpolation | uses | Forward problem solution | T17 → T20 |
| 48 | Magnetic field interpolation | uses | Inverse problem solution | T17 → T22 |
| 49 | Colormaps | enables | Source estimation visualization | T18 → T22 |
| 50 | Colormaps | enables | Time-frequency map visualization | T18 → T24 |
| 51 | Global maximum normalization | contrasts | Local maximum normalization | T18 |
| 52 | Channel cluster | contrasts | Scout (source-level ROI) | T19 → T23 |
| 53 | Cluster time series extraction | enables | Cluster-level statistics | T19 → T26 |
| 54 | Forward model (head model) | prerequisite | Source estimation (inverse) | T20 → T22 |
| 55 | OpenMEEG BEM | is_a_type_of | EEG forward modeling method | T20 |
| 56 | Head model | enables | Noise covariance interpretation | T20 → T21 |
| 57 | Cortex surface | enables | Source space definition | T20 → T22 |
| 58 | Noise covariance matrix | prerequisite | Minimum norm source estimation | T21 → T22 |
| 59 | Data covariance matrix | prerequisite | LCMV beamformer | T21 → T22 |
| 60 | Head model (T20) | prerequisite | Noise covariance computation | T20 → T21 |
| 61 | Head model | prerequisite | Source estimation | T20 → T22 |
| 62 | Noise covariance | prerequisite | Source estimation | T21 → T22 |
| 63 | Source estimation | enables | Scout analysis | T22 → T23 |
| 64 | Source estimation | enables | Connectivity analysis | T22 → T24, T26 |
| 65 | dSPM | contrasts | sLORETA | T22 |
| 66 | Minimum norm estimate | contrasts | LCMV beamformer | T22 |
| 67 | Z-score normalization (sources) | prerequisite | Group-level source comparison | T22 → T27 |
| 68 | Scouts | prerequisite | Scout time series extraction | T23 |
| 69 | Scouts | enables | Time-frequency analysis on ROI | T23 → T24 |
| 70 | Scouts | enables | ROI-level connectivity analysis | T23 → T24, T26 |
| 71 | FreeSurfer parcellation | enables | Atlas-based scout import | T23 |
| 72 | Time-frequency (TF) maps | enables | Connectivity analysis | T24 → T26 |
| 73 | Morlet wavelet | contrasts | Hilbert transform | T24 |
| 74 | HFO detection | enables | Epileptogenic zone mapping | T24 → T26 |
| 75 | Scouts + TF analysis | enables | Power envelope connectivity | T23+T24 → T26 |
| 76 | A-B difference map | enables | Statistical t-test | T25 → T26 |
| 77 | Z-score normalization | prerequisite | Group-level condition comparison | T25 → T27 |
| 78 | Process2 tab | enables | Two-condition contrast pipeline | T25 → T26 |
| 79 | Source-level statistics | enables | Epileptogenic zone localization | T26 |
| 80 | Scout-based statistics | enables | Connectivity significance testing | T26 |
| 81 | Cluster-based correction | prerequisite | FieldTrip statistics integration | T26 |
| 82 | Rectified source maps | prerequisite | Nonparametric statistical tests | T26 → T27 |
| 83 | FDR correction | enables | Multiple comparisons correction | T26 |
| 84 | First-level statistic | prerequisite | Second-level (group) statistic | T27 |
| 85 | Sign ambiguity (sources) | enables | Rectification step | T27 |
| 86 | Z-score normalization | prerequisite | Rectification | T27 |
| 87 | Template anatomy | enables | Group analysis across subjects | T27 |
| 88 | bst_process() function | enables | bst_report() generation | T28 |
| 89 | Pipeline editor (T9) | prerequisite | MATLAB script generation | T9 → T28 |
| 90 | Server mode (bst_server) | prerequisite | MATLAB Runtime deployment | T28 |
| 91 | MATLAB scripting | enables | Automated batch pipelines | T28 → T9, T27 |
| 92 | Anatomy import (T2) | prerequisite | Surface parcellation (T3) | T2 → T3 |
| 93 | Surface parcellation (T3) | prerequisite | Scout definition (T23) | T3 → T23 |
| 94 | Event markers (T7) | prerequisite | Stimulus delay correction (T8) | T7 → T8 |
| 95 | Artifact filtering (T10) | prerequisite | Artifact detection (T12) | T10 → T12 |
| 96 | Artifact detection (T12) | prerequisite | Bad segment marking (T14) | T12 → T14 |
| 97 | Bad channels (T11) | prerequisite | Bad segments (T14) | T11 → T14 |
| 98 | Averaging (T16) | prerequisite | Condition difference (T25) | T16 → T25 |
| 99 | Condition difference (T25) | prerequisite | Statistics (T26) | T25 → T26 |
| 100 | Statistics (T26) | prerequisite | Workflow documentation (T27) | T26 → T27 |

---

## Full Pipeline Dependency Chain

```
T1 (Protocol)
  └─► T2 (Anatomy Import)
        └─► T3 (Explore Anatomy)
              └─► T20 (Head Model)
                    └─► T21 (Noise Covariance)
                          └─► T22 (Source Estimation)
                                └─► T23 (Scouts)
                                      └─► T24 (Time-Frequency)
                                            └─► T25 (Difference)
                                                  └─► T26 (Statistics)
                                                        └─► T27 (Workflows)
                                                              └─► T28 (Scripting)

T4 (Channel File) ──────────────────────────────────────► T20 (Head Model)
T5 (Review Raw) ──► T7 (Events) ──► T8 (Stim Delays) ──► T15 (Epoching)
T10 (Filter) ──► T11 (Bad Ch) ──► T12 (Detect) ──► T13 (SSP) ──► T14 (Bad Seg) ──► T15
T15 (Epoching) ──► T16 (Averaging) ──────────────────────► T22 (Source Estimation)
T9 (Pipeline Editor) ──────────────────────────────────────► T28 (Scripting)
T18 (Colormaps) / T19 (Clusters) ──► visualization & T23/T26
```

---

## Key Cross-Tutorial Relationships by Domain

### Preprocessing Chain (T5–T16)
- Raw review → Event marking → Stimulus correction → Filtering → Bad channel detection → Artifact detection → SSP cleaning → Bad segment marking → Epoching → Averaging

### Source Analysis Chain (T2–T27)
- Anatomy import → Surface exploration → Channel registration → Head model → Noise covariance → Source estimation → Scouts → Time-frequency → Difference → Statistics → Workflows

### Epilepsy-Specific Connections
- SEEG channel groups (T4) → iEEG connectivity analysis (T24)
- HFO detection (T24) → Epileptogenic zone mapping (T26)
- Source-level statistics (T26) → Epileptogenic zone localization
- Axis resolution in raw viewer (T5) → Epilepsy spike detection (T7, T12)

### Scripting/Automation
- Pipeline editor (T9) → Script generation (T28)
- bst_process() → bst_report() (T28)
- Server mode → MATLAB Runtime batch processing (T28)

---

*Sources: All 28 tutorial concept JSON files in `docs/processed/`. Connections marked T# → T# indicate explicit cross-tutorial references found in concept_connections arrays or step descriptions.*
