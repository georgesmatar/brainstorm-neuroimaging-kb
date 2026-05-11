# Technical Companion: Tutorial 17 — Visual Exploration of Brainstorm Recordings

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Basic EEG/MEG signal theory; Tutorial 15 (Epoching); Tutorial 16 (Averaging); familiarity with the Brainstorm database protocol structure; elementary linear algebra (vectors and matrices)
> **Source:** [Brainstorm Tutorial 17 — ExploreRecordings](https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings)
> **Medical disclaimer:** Research and education only. Not medical advice. All clinical claims are investigational and must not be used for clinical decision-making.

---

## Overview

Tutorial 17 presents the visual exploration toolkit of Brainstorm applied to averaged EEG and MEG recordings. On the surface, this looks like a set of display preferences; in practice it is the primary quality-assurance gate of any neuroimaging pipeline. Every topographic map, 2D layout trace, and exported time segment encodes computational and neurophysiological assumptions that propagate invisibly into every downstream analysis — source localization, connectivity estimation, and statistical testing. This companion document explains what those assumptions are, what the mathematics behind each display mode entails, where those assumptions break, and how the skills developed here connect to the larger arc of electromagnetic neuroimaging research, with particular attention to epilepsy. The core analytical objects are: (1) the sensor topography, a spatial projection of the electromagnetic field produced by cortical sources onto the sensor surface; (2) the 2D layout, a combined spatial-temporal trace display; (3) magnetic interpolation, a physics-based field reconstruction using the forward and inverse electromagnetic problems; and (4) time-window selection, a segmentation operation whose statistical properties determine the reliability of every connectivity metric computed downstream.

---

## Mathematical Foundations

### Sensor Topography: The Lead Field Equation

**The problem:** Recorded EEG or MEG signals are a spatially mixed projection of many simultaneously active neural sources onto a finite sensor array. Displaying those signals as a spatial map requires understanding how the mixing occurs and what the map therefore represents.

**Mathematical formulation:**

```
V(t) = L · s(t) + n(t)
```

| Variable | Definition | Units / Range |
|---|---|---|
| V(t) | N-dimensional sensor measurement vector at time t | microvolts (EEG); femtotesla (MEG magnetometers); fT/cm (gradiometers) |
| L | N x M lead field matrix (forward operator) | microvolts/nAm (EEG); fT/nAm (MEG) |
| s(t) | M-dimensional source activity vector at time t | nanoampere-meters (nAm) |
| n(t) | N-dimensional sensor noise vector | same units as V |
| N | number of sensors | integer, typically 19 to 306 |
| M | number of source dipoles | integer, typically 10^3 to 10^4 for distributed models |

**Derivation sketch:** The lead field L is computed from Maxwell's equations for quasi-static electromagnetic fields in a volume conductor model of the head. Each column L_j of L gives the signal that would be observed at all N sensors if source j alone were active with unit amplitude. Because the quasi-static approximation holds for neurophysiological frequencies (below approximately 1 kHz), no wave propagation term is required. For EEG, the potential field obeys the Laplace equation (∇²φ = 0) in each conducting compartment, with boundary conditions at each tissue interface. For MEG, the magnetic field outside the head is given by the Biot-Savart law. Practical computation uses boundary element methods (BEM) on MRI-derived surfaces.

**Interpretation:** The sensor topography V(t) at any time point is a linear superposition of the lead fields of all active sources, weighted by their current moments. A single active dipole with moment s_j produces V(t) = L_j · s_j — the topographic pattern of column j of the lead field, scaled by the dipole amplitude. This is the mathematical basis for the "dipolar pattern" visible on clean topographic maps: one maximum, one minimum, smooth saddle between, with the axis joining the extrema perpendicular to the dipole orientation.

---

### Spatial Interpolation for Topographic Display

**The problem:** Sensor positions are discrete points. Displaying a continuous color map requires estimating values between sensors, which involves assumptions about the smoothness of the underlying field.

**Mathematical formulation (spherical spline interpolation):**

```
V(θ, φ) = c₀ + Σᵢ cᵢ · g(cos(dᵢ(θ,φ)))
```

| Variable | Definition | Units / Range |
|---|---|---|
| V(θ, φ) | Estimated field value at spherical coordinate (θ, φ) | microvolts or fT |
| c₀ | Constant offset term | same units as V |
| cᵢ | Spline weight for sensor i, solved via linear system | same units as V |
| g(·) | Legendre polynomial series basis function | dimensionless |
| dᵢ(θ, φ) | Angular distance from sensor i to evaluation point | radians |

**Derivation sketch:** The interpolation minimizes a combination of fit error at sensor positions and a smoothness penalty on the interpolated surface, yielding a linear system in the spline weights c_i. The choice of the spline order determines the effective smoothness of the interpolated field. This method is physically motivated because smooth potentials on a sphere correspond to truncated spherical harmonic expansions, which are exact solutions to the Laplace equation on a spherical surface. The method was introduced for EEG topographic mapping by Perrin et al. (1989) [CITATION NEEDED: Perrin F et al. (1989). Spherical splines for scalp potential and current density mapping. Electroencephalography and Clinical Neurophysiology. 72(2):184-187.]

**Interpretation:** The interpolated map fills the visual gaps between sensor positions but does not recover spatial frequencies higher than those supported by the sensor density. With 19-channel clinical EEG, the spatial Nyquist limit corresponds to approximately 10-15 cm inter-electrode spacing — any neural source with a scalp projection narrower than this will be spatially aliased or averaged out.

---

### Magnetic Interpolation: Inverse-Forward Field Reconstruction

**The problem:** MEG systems combine multiple sensor types (magnetometers and planar gradiometers) with different units, spatial sensitivities, and noise characteristics. Displaying a single interpretable field map requires combining them in a physically principled way.

**Mathematical formulation (two-step reconstruction):**

```
Step 1 (Inverse): s_est(t) = W · V(t)
Step 2 (Forward): V_dense(t) = L_dense · s_est(t)
```

Substituting:

```
V_dense(t) = L_dense · W · V(t) = H · V(t)
```

| Variable | Definition | Units / Range |
|---|---|---|
| W | M x N inverse operator (e.g., minimum-norm, LCMV beamformer) | nAm / sensor_unit |
| s_est(t) | Estimated source activity vector | nAm |
| L_dense | N_dense x M lead field for a high-density virtual magnetometer surface | fT/nAm |
| V_dense(t) | Reconstructed field on dense virtual surface | femtotesla |
| H | N_dense x N overall interpolation matrix | dimensionless (ratio of fT units) |

**Derivation sketch:** The matrix H = L_dense · W is computed once, given the BEM head model and the choice of inverse operator. It is a spatial filter that maps recorded sensor data to a high-resolution virtual surface. The validity of the result depends on the ill-posedness of the inverse problem and the regularization embedded in W. Common choices for W include minimum-norm with Tikhonov regularization (λ chosen by L-curve or cross-validation) and signal-space separation (SSS), which is more commonly used for Neuromag-specific noise reduction.

**Interpretation:** The interpolated map is a model-derived reconstruction, not a raw measurement. Its apparent smoothness reflects the regularization assumptions, not a genuine increase in spatial resolution. The method is physically superior to simple spatial interpolation because it respects Maxwell's equations and can combine information across all sensor types, but it introduces inverse-problem assumptions that must be acknowledged.

[UNCERTAIN: the specific inverse operator used by Brainstorm's magnetic interpolation display is not fully documented in the tutorial source; this description follows the general principle stated in the concepts file.]

---

### Temporal Windowing and Mean Computation

**The problem:** A researcher wishes to extract the spatial pattern of neural activity during a specific time interval, collapsing temporal information into a single scalar per sensor.

**Mathematical formulation:**

```
V̄ = (1 / (t₂ - t₁)) · ∫_{t₁}^{t₂} V(t) dt  ≈  (1/K) · Σₖ V(tₖ)
```

| Variable | Definition | Units / Range |
|---|---|---|
| V̄ | Mean sensor vector over the selected window | same as V(t) |
| t₁, t₂ | Start and end of the selected time window | seconds or milliseconds |
| K | Number of discrete time samples in the window | integer; K = (t₂ - t₁) · f_s |
| f_s | Sampling rate | Hz, typically 256 to 2048 Hz |
| V(tₖ) | Sensor vector at sample k | microvolts or fT |

**Interpretation:** The mean is a low-variance estimate of the spatial source configuration active during the window, provided the configuration is stationary over that window. If multiple distinct neural events occur within the window (e.g., a spike followed by a slow wave), the mean reflects a superposition that corresponds to no single meaningful source state. Window selection is therefore not a neutral administrative step but an implicit hypothesis about the stationarity of the neural process being analyzed.

**Spectral resolution implications:** For downstream connectivity analysis on exported time windows, the frequency resolution achievable is delta_f = 1/T Hz, where T is the window duration in seconds. A window of 500 ms gives 2 Hz resolution; a window of 1 second gives 1 Hz resolution. This determines whether narrow-band analyses (e.g., separating alpha at 8-13 Hz from beta at 13-30 Hz) are feasible with the exported segment.

---

## Signal Processing and Neuroimaging Concepts

### Sensor Topography

**What it is:** A spatial visualization of the electromagnetic field measured at discrete sensor positions, rendered as a continuous color map on a surface representation of the sensor array. For EEG, the quantity displayed is electric potential in microvolts relative to the applied reference. For MEG, it is magnetic field strength in femtotesla (magnetometers) or field gradient in fT/cm (planar gradiometers).

**Why Brainstorm does it this way:** Brainstorm renders sensor topography on a mesh fitted to the actual 3D sensor positions (3D sensor cap mode), which preserves the true geometry of the sensor array as registered to the MRI-derived head surface. Alternative display modes (2D sensor cap, 2D disc) project this 3D geometry onto a plane using different projection schemes, introducing geometric distortions of varying severity.

**Key parameters and their effect:**

- **Display mode (3D sensor cap vs. 2D sensor cap vs. 2D disc):** The 3D sensor cap is geometrically faithful and best for publications. The 2D sensor cap preserves sensor neighborhood relationships while flattening to a plane. The 2D disc uses polar projection, which compresses the periphery and is unsuitable for quantitative lateralization of temporal or occipital sources.
- **Contour lines (0-20):** Iso-amplitude lines that aid visual identification of field extrema and zero-crossing lines. Zero contours identify the boundary between positive and negative field regions, which bisects the equivalent dipole axis. Five to ten contour lines are a practical default; zero lines is cleaner for presentations.
- **Colormap range:** If auto-scaled to file maximum, a single high-amplitude artifact will compress meaningful activity into a narrow color range. Fix the colormap range to expected physiological amplitudes (EEG: ±20-50 microvolts for averaged evoked responses; MEG magnetometers: ±100-300 fT for typical auditory responses).

**Edge cases:** A topographic map with a single large-amplitude channel isolated from its neighbors almost always indicates a bad channel or electrode artifact rather than a genuine focal source. A bilaterally symmetric broad activation at short latency (less than 10 ms after an electrical stimulus) is likely a stimulus artifact. The reference electrode location can produce a spurious apparent source — if the reference carries activity, it will appear as an inverted field pattern at the reference position.

---

### 2D Layout View

**What it is:** A Brainstorm figure mode that displays each sensor's time-series trace positioned at its spatial location on a 2D map. The result combines temporal waveform information at each sensor with spatial proximity information between sensors, allowing the analyst to simultaneously assess waveform morphology and spatial distribution without switching views.

**Why Brainstorm does it this way:** This is the digital equivalent of the traditional multi-channel EEG strip chart, adapted to preserve topographic intuition. It is the primary quality-inspection view for clinical neurophysiologists and the most information-dense display available in sensor-space analysis.

**Key parameters and their effect:**

- **Temporal zoom (Ctrl+scroll):** Expands or compresses both time and amplitude axes simultaneously. Useful for inspecting fine waveform structure but compresses the spatial overview.
- **Amplitude zoom (Shift+scroll):** Scales only the amplitude axis, preventing clipping of large deflections without changing temporal resolution.
- **Zero line visibility:** The horizontal baseline in each mini-trace is essential for polarity assessment. Polarity reversal across adjacent electrodes identifies the location of a dipolar source axis.

**Edge cases:** With more than approximately 128 channels at default zoom, individual traces become too narrow to read on standard monitors. In this case, focus on a spatial sub-region (using channel clusters, Tutorial 19) or zoom into the area of interest. The 2D layout inherits the reference scheme and all upstream filter settings — what appears as a "natural" waveform is already shaped by those processing choices.

---

### Magnetic Interpolation

**What it is:** A Brainstorm method specific to MEG that reconstructs the magnetic field on a high-density virtual magnetometer surface using the electromagnetic forward and inverse problems. This produces a single interpretable field map that combines information from magnetometers and planar gradiometers, which measure different components of the magnetic field.

**Why Brainstorm does it this way:** Elekta-Neuromag MEG systems have 306 sensors at 102 locations — one magnetometer and two orthogonal planar gradiometers at each location. These sensor types have fundamentally different spatial sensitivities (magnetometers detect deep sources better; gradiometers preferentially detect superficial sources and reject far-field noise). Directly overlaying them on the same topographic color scale is physically meaningless because their units differ and their spatial weighting functions differ. The magnetic interpolation approach resolves this by projecting all sensor types through the electromagnetic model to a common virtual magnetometer surface.

**Key parameters and their effect:**

- **Interpolation method:** Magnetic (physics-based, default) vs. spatial (distance-weighted, no electromagnetic model). Magnetic is more accurate for MEG field display; spatial is faster and does not require a valid head model.
- **Head model quality:** The BEM inner skull surface underlying the forward step in magnetic interpolation must be derived from a well-processed T1w MRI. Skull-stripping errors propagate directly into the forward model.

**Edge cases:** On non-Neuromag MEG systems (CTF, 4D/BTi), which use only magnetometers or radial gradiometers, the motivation for magnetic interpolation is weaker because there is no multi-sensor-type mixing problem. The applicability of Brainstorm's magnetic interpolation on such systems should be verified. [UNCERTAIN: system-specific behavior on non-Neuromag systems as noted in source.]

---

### Volume Conduction and Its Consequences for Visualization

**What it is:** Volume conduction is the passive spread of electrical currents through the conductive tissues of the head — brain, cerebrospinal fluid, skull, and scalp. Because tissues are conductive, any active current source in the brain immediately produces potential fields across the entire head surface, with the skull acting as a low-conductivity barrier that attenuates and spatially blurs the field.

**Quantitative context:** The electrical conductivity ratio between skull and brain tissue is approximately 1:33 (skull approximately 0.01 S/m; brain approximately 0.33 S/m). This large ratio causes the skull to act as a spatial low-pass filter on the potential field, spreading the apparent source over an area approximately 2-4 times larger than the actual cortical patch. MEG does not suffer this distortion because magnetic fields pass through biological tissue without attenuation.

**Consequences for topographic interpretation:** The topographic maximum of an EEG potential map is not located directly above the cortical generator. For a tangentially oriented source (sulcal wall), the scalp maximum is laterally displaced from the source. For a radially oriented source (gyral crown), the scalp maximum is approximately above the source, but depth-dependent spreading means that deep sources produce broad, low-amplitude topographies. Source localization — requiring a BEM head model and an inverse solution — is necessary to convert topographic patterns into anatomical coordinates.

**Consequences for connectivity analysis:** Volume conduction creates zero-lag correlations between sensors that are not separated by the skull. Any pairwise synchrony metric (coherence, PLV) computed at the sensor level will be inflated by this passive coupling, particularly between adjacent electrodes. Mitigation strategies include: imaginary coherence (uses only Im(C_xy(f)), which is zero for zero-lag coupling); Phase Lag Index (PLI); and source-level projection before connectivity computation.

---

### Common Reference Artifact

**What it is:** All EEG recordings measure potential differences relative to a reference electrode or reference scheme. If the reference electrode carries neural or artifact signal, that signal appears with inverted polarity at all other electrodes — a reference artifact that can masquerade as a spatially distributed neural source.

**Reference options and their topographic implications:**

- **Linked-mastoid reference:** Ties both mastoid electrodes together as reference. Convenient but introduces a bias toward activity ipsilateral to the dominant mastoid. Temporal lobe sources appear asymmetric in ways that reflect reference contamination rather than true lateralization.
- **Average reference:** Sets the mean of all electrode potentials to zero at each time point. Physically justified if electrodes are uniformly distributed over the entire head surface. Produces topographic maps where positive and negative fields sum to zero, which is a meaningful constraint. However, if coverage is incomplete (no inferior temporal or basal coverage), the average is biased.
- **Laplacian (current source density):** Computes the second spatial derivative of the potential field, which emphasizes local sources and attenuates spatially broad components. Removes much of the reference dependency but requires dense electrode coverage (at minimum 64 channels) for reliable computation.

In Brainstorm topographic maps, the displayed field pattern reflects the chosen reference. Visual comparison of topographies across conditions or subjects is only valid if the same reference scheme was applied consistently to all datasets.

---

### SSP Projectors and Their Relationship to Topography

**What it is:** A Signal Space Projection (SSP) operator is a linear projection matrix that removes a specific topographic component from the data by projecting the data onto the subspace orthogonal to that component. In Tutorial 17, a SSP projector can be saved directly from a topographic map using the right-click context menu.

**Mathematical formulation:**

```
V_clean(t) = (I - P) · V(t)
```

where:

```
P = u · uᵀ    (for a single spatial component u)
```

| Variable | Definition |
|---|---|
| V_clean(t) | Sensor data with the projected component removed |
| I | N x N identity matrix |
| P | N x N projection matrix onto the component to remove |
| u | Unit vector of the spatial topographic pattern to remove (N-dimensional) |

**Critical warning:** SSP removes any data component with spatial topography correlated with u, regardless of whether that component is artifact or signal. If u is set from the topographic map at the peak of an interictal spike, the SSP will remove epileptiform activity from the recording. This is the opposite of the intended artifact-removal purpose. Never construct SSP projectors from topographic snapshots at spike peak time points unless the explicit goal is studying residual activity after primary-spike removal.

---

## Brainstorm Implementation Details

**Data structures:** Averaged recordings in the Brainstorm protocol folder are stored as `.mat` files within a subject's data directory (e.g., `brainstorm_db/ProtocolName/data/SubjectName/ConditionName/data_average_YYYYMMDD_HHMM.mat`). Each `.mat` file contains the field `F` (N_channels x N_timesamples matrix of sensor values), `Time` (time vector in seconds), `ChannelFlag` (good/bad indicator per channel), and metadata fields for the recording type and history. The topographic map reads directly from `F` at the selected time sample.

**Colormap-reference interaction:** Brainstorm's topographic display uses the values stored in `F`, which encode the processed data including the reference scheme applied during preprocessing. Brainstorm does not automatically display the reference scheme on the figure; the analyst must know what reference was applied upstream. Changing the reference scheme via Brainstorm's re-referencing tools modifies `F` and will change the topographic map.

**Bad channel handling:** Channels flagged as bad in `ChannelFlag` are excluded from topographic interpolation and rendered differently (typically as grey dots or with reduced opacity). The interpolation algorithm fills in bad channel positions using the surrounding sensor values. This fill is for display only — bad channels are excluded from quantitative steps.

**OpenGL rendering:** The 3D sensor cap and time-evolution movies use OpenGL for hardware-accelerated rendering. On systems without adequate OpenGL support, Brainstorm falls back to software rendering via `File > Edit preferences`. Software rendering produces correct results but is substantially slower for movies on dense arrays. This is a computational performance issue, not an accuracy concern.

**Keyboard shortcuts for quality-inspection workflows:** Ctrl+I saves the current figure as an image; Ctrl+J opens it as an image (useful for copying figures without printing to a file). Arrow keys advance or retreat the time cursor. The Delete key marks the currently selected sensor as bad. These shortcuts support an efficient quality-inspection loop: display 2D layout, advance through time to identify artifacts, mark bad channels, switch to topographic view, inspect field pattern, advance to next time point of interest.

---

## Limitations and Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| Single dominant source at display time | The dipolar field interpretation assumes one or a few coherent sources dominate the signal at the displayed time point | Breaks during complex ictal discharges with multiple simultaneous generators; during generalized bursts; during background activity with multiple overlapping oscillations |
| Reference-free display | The topographic map is interpreted as reflecting neural sources only | Breaks whenever the reference electrode has non-zero signal (active reference, reference electrode over a focal source, poor reference impedance) |
| Accurate sensor co-registration | Sensor positions in the 3D display are correctly registered to the head surface | Breaks when digitization was performed with hair compression, poor fiducial identification, or no individual MRI — co-registration errors above 5 mm RMS will visibly distort the 3D sensor cap appearance |
| Stationarity over the selected window | Mean computation assumes the source configuration is constant during the time window | Breaks for any window spanning multiple events, state transitions, or seizure onset; typical window lengths for ERP components: 10-30 ms around the peak |
| BEM head model validity (for magnetic interpolation) | The inner skull surface accurately represents the electrical/magnetic boundary | Breaks with skull stripping errors in FreeSurfer (particularly at the temporal squama), in patients with skull defects (craniotomy, cranioplasty), or in subjects with very thick calvariae |
| Spatial interpolation faithfulness | The interpolated map accurately represents the field between sensors | Breaks for sparse sensor arrays (19-channel clinical EEG); sensors more than approximately 5-6 cm apart produce regions of interpolation that can have errors of 20-40% of peak amplitude |
| No systematic artifacts in averaged data | Averaging is assumed to have cancelled random noise while preserving the signal of interest | Breaks for time-locked artifacts (stimulus electrical artifact, blink time-locked to anticipatory response, muscle activity time-locked to movement-related potentials) — these survive averaging and appear in topographic maps as if they were neural sources |

**What to do when assumptions break:**

- For reference artifact: re-reference to average reference or compute Laplacian before interpreting topography.
- For co-registration error: re-run digitization co-registration, use more head shape points in ICP alignment, or fall back to a standard template head model with appropriate uncertainty acknowledgment.
- For bad BEM: visually inspect FreeSurfer surfaces before any forward modeling; apply manual corrections or use a template skull if individual reconstruction has failed.
- For multi-source mixtures: do not interpret the topographic map at a single time point; instead, examine topographies at multiple latencies or proceed directly to source estimation.
- For time-locked artifacts: identify the artifact signature (topographic pattern, frequency content) and apply SSP or ICA to remove it before averaging again.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Sensor topography (Brainstorm) | Interactive, integrated with forward/inverse models; preserves 3D geometry; linked to database files for downstream analysis | Sensor-level mixing; reference-dependent; limited to available sensor density | Routine quality inspection; pre-surgical spike characterization; evoked response visualization |
| EEGLab/ERPLAB topographic display | Widely used in cognitive EEG research; extensive plugin ecosystem; EEGLAB format is broadly supported | Less integrated with structural MRI and source modeling; topographic interpolation options more limited by default | Cognitive ERP studies; labs without MEG; when EEGLAB data pipeline is already established |
| Cartool topographic mapping (STEN) | Purpose-built for clinical EEG topographic analysis; strong in TLE and spike analysis; free for research | Less general-purpose; fewer connectivity analysis tools; smaller user base | Clinical EEG topographic analysis in epilepsy research; when STEN-specific metrics (GFP, topographic dissimilarity) are needed |
| FieldTrip sensor-level visualization | Flexible, script-based, highly customizable; strong for MEG (Neuromag, CTF) | No GUI; requires MATLAB scripting expertise; steeper learning curve | MEG-heavy pipelines with custom preprocessing needs; publication-grade figure customization via scripting |
| MNE-Python (open source) | Python ecosystem; reproducible scripting; growing for MEG/EEG; good documentation | Python dependency; less integration with Brainstorm's source modeling pipeline | Open-source Python pipelines; cross-platform use; when MATLAB license is unavailable |
| Current source density (CSD/Laplacian) | Reference-free; enhanced spatial resolution; reduces volume conduction effects | Requires dense arrays (at minimum 64 channels); amplifies high-spatial-frequency noise; derived quantity, not a direct measurement | Re-referencing strategy when studying local cortical sources; reducing volume conduction before sensor-level connectivity analysis |

---

## Epilepsy Research Applications

**Note: All content in this section is for research and education only. Not medical advice. Individual results vary. No statement here should be used for clinical decision-making.**

### Phase I Pre-Surgical Evaluation

Topographic visualization of averaged interictal epileptiform discharges (IEDs) is a standard component of the non-invasive pre-surgical workup for drug-resistant focal epilepsy. The scalp field distribution of the averaged spike provides lateralizing information (which hemisphere) and limited localizing information (which lobe) that guides the electroclinical hypothesis prior to Phase II invasive recording.

The expected topographic patterns vary by syndrome:

- **Mesial temporal lobe epilepsy (mTLE) with hippocampal sclerosis:** A diffuse, anteriorly predominant field maximum over the temporal electrodes of the affected hemisphere (T7/T8, F7/F8 in 10-20 nomenclature). The mesial temporal generator is deep and has closed-field geometry, producing broader and lower-amplitude scalp topographies than neocortical generators. Concordance with MRI-confirmed hippocampal sclerosis and concordant ictal EEG is sufficient for Phase I lateralization at many centers. [CITATION NEEDED: Wiebe S et al. (2001). A randomized, controlled trial of surgery for temporal-lobe epilepsy. NEJM. 345(5):311-318.]
- **Neocortical FCD (focal cortical dysplasia):** High-amplitude, more focal IEDs with steeper field gradients, reflecting a compact, well-oriented cortical generator. FCD type IIb lesions often produce very high-amplitude, rapid-discharge IEDs. The topographic peak can suggest the lobar location of the FCD. [CITATION NEEDED: Murakami H et al. MEG detection of FCD, Epilepsia.]
- **Frontal lobe epilepsy (FLE):** Frontal IEDs can produce broad, bilateral, or misleadingly temporal topographies due to rapid propagation through frontal white matter and the corpus callosum. Topographic maps of frontal IEDs are diagnostically less specific than temporal IEDs and require source modeling for useful localization.
- **Generalized epilepsies (e.g., absence, juvenile myoclonic):** Bilaterally synchronous, maximally frontal-central spike-wave topographies. The spatial symmetry and frontal predominance are diagnostic features. No lateralized topography is expected; any asymmetry in the topographic map may indicate focality that changes the syndrome classification.

### MEG Spike Mapping in MRI-Negative Epilepsy

MEG is particularly valuable when structural MRI is unrevealing (the MRI-negative case, estimated at 20-30% of drug-resistant focal epilepsy referred for surgical evaluation [CITATION NEEDED: systematic review]). The magnetic interpolation display provides a physically motivated field map that, when combined with equivalent current dipole fitting, can provide a spatial hypothesis for the seizure onset zone to guide SEEG electrode placement. [CITATION NEEDED: Knowlton RC et al. (2006). Multimodality imaging for improved detection of epileptogenic foci in malformations of cortical development. Neurology.]

A critical caveat from the MRI perspective: a diffuse or non-focal MEG spike topography in an MRI-negative patient does not rule out focal epilepsy. It may reflect a generator that is small, deep, or unfavorably oriented for MEG (radially oriented sources are MEG-silent). Source modeling is required; topographic visual inspection is insufficient.

### IED Topographic Features as Research Biomarkers

The topographic distribution of IEDs has been investigated as a research-level biomarker for surgical outcome and drug resistance:

- **Multifocal or widespread IED distribution** (involving multiple non-contiguous scalp regions) is associated in research studies with more extensive epileptic networks and poorer surgical outcomes. However, these associations are not validated as clinical decision tools. [CITATION NEEDED: topic: IED topography and surgical outcome]
- **IED topographic concordance with ictal EEG** (both pointing to the same hemisphere and lobe) strengthens the Phase I hypothesis for surgical candidacy.
- **Topography at the spike rising slope** (examined at 10-30% of peak amplitude on the ascending phase) often provides a cleaner dipolar pattern more representative of the primary generator than the peak topography, where propagated activity contaminates the field.

### High-Frequency Oscillations and Time Selection

In intracranial recordings, time selection is used to isolate brief windows (50-500 ms) containing candidate high-frequency oscillations (HFOs: ripples 80-250 Hz; fast ripples 250-500 Hz) for expert review and quantitative analysis. HFO rate and spatial distribution within the SOZ are being investigated as biomarkers for surgical outcome prediction. [CITATION NEEDED: Zijlmans M et al. (2012). High-frequency oscillations as a new biomarker in epilepsy. Annals of Neurology. 71(2):169-178.]

### Drug Resistance Definition (ILAE 2010)

Drug-resistant epilepsy (DRE) is defined by the ILAE 2010 criteria as failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules to achieve sustained seizure freedom. [Kwan P et al. (2010). Definition of drug resistant epilepsy: consensus proposal by the ad hoc Task Force of the ILAE Commission on Therapeutic Strategies. Epilepsia. 51(6):1069-1077.] EEG topographic findings are not part of this definition. Approximately 30% of people with epilepsy develop DRE and become candidates for surgical evaluation.

---

## Connectivity Analysis Integration

Tutorial 17 operates entirely at the sensor level and computes no connectivity metrics directly. However, the decisions made here propagate into every downstream connectivity analysis in the following ways:

**Topographic inspection guides window selection.** The time windows exported from Tutorial 17 become the input epochs for coherence, PLV, Granger causality, and directed coherence analyses (covered in Tutorial 24 and beyond). The stationarity and artifact-freedom of those windows determines the validity of connectivity estimates. A window containing a movement artifact will produce a spurious row and column in the connectivity matrix.

**Volume conduction visibility informs metric choice.** If the topographic map shows spatially smooth, broad activation consistent with a single dominant source, sensor-level coherence values between nearby electrodes will be dominated by volume conduction rather than genuine functional coupling. The appropriate downstream metric in this case is imaginary coherence (Im(C_xy(f))) or weighted Phase Lag Index (wPLI), which are insensitive to zero-lag volume conduction coupling.

**2D layout propagation patterns motivate directed connectivity.** Visual lead-lag relationships between channel waveforms in the 2D layout are the qualitative precursors to Granger causality, partial directed coherence (PDC), and directed transfer function (DTF) analyses. These measures formally test the statistical significance of the information flow that the analyst identifies visually. Brainstorm implements Granger causality and PDC in later tutorials.

**Dipolar field identification initiates source projection.** The clean dipolar topographic patterns visible for well-averaged evoked responses or spike-triggered averages motivate source localization (Tutorials 20-23). Source-level time series (scouts, Tutorial 23) become the nodes of a connectivity network with substantially reduced volume conduction contamination compared to sensor-level nodes. The path is: topographic inspection (Tutorial 17) → source estimation (Tutorials 20-23) → source-level connectivity (Tutorial 24).

**Graph construction context:** Once functional connectivity is computed, the connectivity matrix becomes an adjacency matrix of a brain network graph. Nodes are sensor positions or cortical regions; edge weights are coherence, PLV, or directed measures; graph theory metrics (degree, betweenness centrality, clustering coefficient, characteristic path length, small-world index) characterize network topology. The quality of topographic visual inspection in Tutorial 17 is the foundational data-quality step on which all graph metrics depend.

---

## Learning Path

**To understand this more deeply:**

- **Study:** The electromagnetic forward problem for EEG and MEG — how the lead field L is computed from Maxwell's equations and BEM head models. This is foundational for interpreting what topographic maps represent.
  - Read: Hämäläinen MS et al. (1993). Magnetoencephalography — theory, instrumentation, and applications to noninvasive studies of the working human brain. Reviews of Modern Physics. 65(2):413-497.

- **Study:** Spherical spline interpolation for EEG topographic mapping.
  - Read: [CITATION NEEDED: Perrin F et al. (1989). Spherical splines for scalp potential and current density mapping. Electroencephalography and Clinical Neurophysiology. 72(2):184-187.]

- **Study:** Volume conduction and its effects on EEG connectivity measures.
  - Read: Nunez PL, Srinivasan R. (2006). Electric Fields of the Brain: The Neurophysics of EEG. 2nd ed. Oxford University Press.

- **Study:** The Signal Space Projection (SSP) method and its relationship to artifact removal.
  - Read: Uusitalo MA, Ilmoniemi RJ. (1997). Signal-space projection method for separating MEG or EEG into components. Medical and Biological Engineering and Computing. 35(2):135-140.

- **Study:** Imaginary coherence and Phase Lag Index as volume-conduction-resistant connectivity metrics.
  - Read: Nolte G et al. (2004). Identifying true brain interaction from EEG data using the imaginary part of coherence. Clinical Neurophysiology. 115(10):2292-2307.

- **Study:** MEG in pre-surgical epilepsy evaluation.
  - Read: [CITATION NEEDED: Knowlton RC. (2008). The role of FDG-PET, ictal SPECT, and MEG in the epilepsy surgery evaluation. Epilepsy and Behavior. 13(Suppl 1):S18-S26.]

- **Practice:** Apply the full quality-inspection workflow described in the keyboard shortcut section (2D layout → advance to event peak → 3D topographic map → add contour lines → extract contact sheet) to a publicly available averaged ERP dataset (e.g., the Brainstorm auditory evoked response tutorial dataset).

- **Next tutorials:** Tutorial 20 (Head Model) explains how the BEM lead field L is computed. Tutorial 22 (Source Estimation) explains how the inverse operator W is constructed. Tutorial 24 (Time-Frequency Analysis) introduces the connectivity metrics that depend on the time windows selected here.

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Sensor topography | visualization | A spatial color map displaying EEG or MEG amplitude values interpolated across a continuous sensor-array surface at a given time point. Reflects the volume-conducted projection of cortical source activity and is reference-dependent for EEG. | lead field, volume conduction, colormap, sensor co-registration | beginner |
| Lead field matrix | algorithm | The N-sensor by M-source matrix L whose column j gives the sensor signal that would be produced by source j alone with unit amplitude. Computed from Maxwell's equations using a BEM head model. Foundational to both forward modeling and interpretation of sensor topographies. | BEM, forward problem, source estimation | intermediate |
| Magnetic interpolation | algorithm | A Brainstorm method for MEG that reconstructs the magnetic field on a high-density virtual magnetometer surface by applying an inverse operator to estimate sources and then a forward operator to re-project. Produces a smooth, unified field map from multi-type MEG sensors. | forward problem, inverse problem, BEM, MEG gradiometer, virtual sensor | advanced |
| 2D Layout | visualization | A Brainstorm figure type that renders each sensor's time-series trace at its spatial position on a 2D projection of the sensor array, combining temporal waveform morphology and spatial topology in a single view. | sensor topography, time series, montage, polarity reversal | beginner |
| Volume conduction | signal | The passive spread of electrical currents through the conductive tissues of the head (brain, CSF, skull, scalp), causing any active cortical source to produce measurable potentials at all scalp electrodes. Creates zero-lag inter-electrode correlations that inflate sensor-level connectivity metrics. | skull conductivity, common reference, imaginary coherence, PLI | intermediate |
| Contact sheet | visualization | A composite image containing topographic maps or other Brainstorm figures sampled at multiple time points and arranged as a grid of panels. Used for documenting the spatiotemporal evolution of neural events and as a standard figure type in MEG epilepsy research publications. | sensor topography, time-evolution movie, AVI | beginner |
| SSP projector | algorithm | A Signal Space Projection operator P = u*u' that removes a specific topographic component u from sensor data by projecting the data onto the orthogonal complement subspace. Used for artifact removal; must not be applied to epileptiform topographies without specific intent. | artifact removal, spatial filter, ICA, topographic component | intermediate |
| Common reference artifact | signal | A systematic EEG artifact arising when the reference electrode carries neural or artifact signal, causing that signal to appear inverted at all other electrodes. Visible in topographic maps as a spurious apparent source at the reference site. Mitigated by average reference, linked-mastoid reference checks, or Laplacian re-referencing. | reference electrode, average reference, Laplacian, volume conduction | intermediate |
| 2D disc projection | visualization | A Brainstorm sensor display mode that projects the spherical sensor array onto a flat disc using polar projection. Introduces geometric distortion for sensors far from the projection center (vertex), particularly temporal and occipital sensors. Not recommended for epilepsy lateralization of temporal sources. | sensor topography, 2D sensor cap, 3D sensor cap, 10-20 system | beginner |
| Equivalent current dipole (ECD) | algorithm | A single-point model of a cortical source represented as a current moment vector (location, orientation, amplitude). A clean dipolar topographic pattern (one maximum, one minimum, smooth saddle) is the surface signature of a single ECD. Deviations indicate multiple sources, noise, or reference artifact. | dipole fitting, topographic map, forward problem, lead field | intermediate |
| Spectral resolution | signal | The minimum frequency difference resolvable in a spectral analysis, equal to delta_f = 1/T Hz for a time window of length T seconds. Determines whether narrow frequency bands can be separated in connectivity analyses. Shorter windows give poorer spectral resolution and are more likely to satisfy stationarity requirements. | coherence, PLV, time window, connectivity | intermediate |
| Interictal epileptiform discharge (IED) | clinical | A transient EEG pattern between seizures consisting of a spike (duration 70-200 ms) or sharp wave (200-1000 ms) followed by a slow wave. Topographic distribution of IEDs guides pre-surgical lateralization and source localization hypotheses. Not itself diagnostic of seizure onset zone without corroborating evidence. | spike, slow wave, irritative zone, seizure onset zone, topographic map | intermediate |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 17 — ExploreRecordings](https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings)_
