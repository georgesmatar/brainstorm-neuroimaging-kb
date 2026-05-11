# Technical Companion: Tutorial 5 — Review Continuous Recordings

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Basic digital signal processing concepts (sampling, Nyquist theorem, frequency bands); familiarity with EEG or MEG recording paradigms; completion of Tutorials 1–4 (protocol creation, anatomy import, anatomy exploration, channel file configuration)
> **Source:** [Brainstorm Tutorial 5 — Review Continuous Recordings](https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw)
> **Medical disclaimer:** Research and education only. Not medical advice. Epilepsy diagnosis and surgical planning require qualified medical professionals.

---

## Overview

Tutorial 5 introduces the foundational practice of raw-data visual inspection — the obligatory first step preceding every downstream analysis in any EEG, MEG, or SEEG pipeline. Working with a CTF MEG auditory evoked field dataset, the tutorial covers the full set of display controls that allow a researcher to navigate long recordings in time, toggle between epoched and continuous representations of physically contiguous data, select spatial subsets of sensors via montages, calibrate amplitude and time axes to clinically meaningful scales, and apply transient visualization filters that expose frequency-specific content without altering the source file. From a signal processing perspective, this tutorial is not about transforming data — it is about developing the perceptual and technical fluency needed to judge data quality, recognize artifact signatures, identify neurophysiological events of interest, and make decisions that will propagate through every subsequent processing and connectivity analysis step. Every choice made during raw review — which segments are clean, which channels are trustworthy, whether a discharge is ictal or artifactual — has direct consequences for the validity of all downstream outputs. The principles established here with MEG data transfer directly to scalp EEG and intracranial SEEG, the primary modalities used in epilepsy pre-surgical evaluation.

---

## Mathematical Foundations

### Sample Index Arithmetic

**The problem:** Converting between continuous time expressed in seconds and discrete sample indices stored in the recording array.

**Mathematical formulation:**
```
sample_index = round( t_seconds × f_s )
```

| Variable | Definition | Units/Range |
|---|---|---|
| sample_index | Integer position of the sample in the stored array | dimensionless (integer ≥ 0) |
| t_seconds | Time in seconds from the start of the recording | s |
| f_s | Sampling frequency of the acquisition system | Hz (e.g., 600 Hz for CTF MEG; 2048 Hz for many SEEG systems) |

**Derivation sketch:** Because samples are acquired at uniform intervals of 1/f_s seconds, the number of complete intervals between time 0 and time t is t × f_s. Rounding to the nearest integer handles sub-sample time requests.

**Interpretation:** For the CTF MEG dataset in this tutorial at 600 Hz, scrolling to t = 5.0 s reads samples starting at index 3000. For a typical SEEG recording at 2048 Hz and 150 channels, a 10-second display window requires reading 2048 × 10 × 150 = 3,072,000 floating-point values — approximately 12 MB per page if stored as 32-bit floats. This arithmetic motivates the lazy-loading architecture described below.

---

### Nyquist–Shannon Sampling Theorem

**The problem:** Determining the minimum sampling rate needed to faithfully represent signals in a target frequency band.

**Mathematical formulation:**
```
f_s ≥ 2 × f_max
```

| Variable | Definition | Units/Range |
|---|---|---|
| f_s | Sampling frequency | Hz |
| f_max | Highest frequency of interest in the signal | Hz |

**Derivation sketch:** A sinusoid at frequency f is uniquely determined by at least two samples per cycle (one at the positive peak, one at the negative peak). If f_s < 2 × f_max, sinusoids above the Nyquist frequency f_N = f_s / 2 will "fold back" into lower-frequency representations, producing aliasing that is indistinguishable from true low-frequency signal content.

**Interpretation:** For standard EEG review (up to 70 Hz), f_s = 256 Hz is sufficient. For gamma-band analysis (up to 150 Hz), f_s ≥ 300 Hz is required. For high-frequency oscillation (HFO) research targeting ripples (80–250 Hz) and fast ripples (250–500 Hz), a minimum of f_s = 1000 Hz is necessary, and 2048 Hz is the practical standard. Applying a visualization high-pass filter at 80 Hz to data acquired at 256 Hz will display aliased noise, not physiological HFOs — the aliased content was irreversibly created at acquisition time and cannot be recovered by any post-hoc filter.

---

### DC Offset Removal (Window-Mean Subtraction)

**The problem:** Raw MEG and EEG signals often contain slowly varying baseline offsets (amplifier drift, electrode polarization) that shift all trace values away from zero, consuming the vertical display range and making faster neural signals visually inaccessible.

**Mathematical formulation:**
```
x_display(t) = x(t) - (1/N) * Σ x(t_i)    for t_i in [t_start, t_end]
```

| Variable | Definition | Units/Range |
|---|---|---|
| x(t) | Raw signal value at time t | µV, fT, or other amplitude unit |
| x_display(t) | Display-corrected signal value | same as x(t) |
| N | Number of samples in the current display window | dimensionless (integer) |
| t_start, t_end | Boundaries of the current display window | s |

**Derivation sketch:** The window mean m = (1/N) Σ x(t_i) is a zero-order (constant) approximation to the low-frequency drift within the window. Subtracting m from every sample in the window shifts the mean to zero without altering the shape of any oscillation faster than the window duration.

**Interpretation:** DC offset removal is not equivalent to high-pass filtering. A high-pass filter with cutoff f_c attenuates all frequency content below f_c, including the DC component and low-frequency oscillations. Window-mean subtraction removes only the mean of the current window — it does not attenuate content above 0 Hz. Physiologically meaningful very slow signals (e.g., ictal DC shifts associated with some seizure onsets in intracranial recordings) survive DC offset removal but would be removed or distorted by an aggressive high-pass filter. The operation is window-dependent: the subtracted value changes with each page scroll, so the displayed amplitude of a signal at a fixed time point will differ depending on which window is currently displayed. This is a display-only effect and does not alter the data file.

---

### Visualization Filter: FIR Band-Pass Applied to a Windowed Segment

**The problem:** Exposing frequency-specific signal content during review without permanently altering the data file.

**Mathematical formulation (convolution):**
```
y[n] = Σ_{k=0}^{M} h[k] · x[n - k]
```

**For zero-phase (forward-backward) filtering:**
```
y = filtfilt(h, x_window)
```

| Variable | Definition | Units/Range |
|---|---|---|
| y[n] | Filtered output at sample n | same as input amplitude units |
| h[k] | FIR filter coefficients (impulse response), k = 0…M | dimensionless |
| x[n-k] | Input signal at sample n−k | µV, fT, etc. |
| M | Filter order (number of coefficients − 1) | dimensionless integer |
| x_window | Finite-length segment of signal within the current display window | array of samples |

**Derivation sketch:** An FIR filter computes each output sample as a weighted sum of M+1 consecutive input samples. The frequency response H(e^{jω}) of the filter is the discrete-time Fourier transform of the impulse response h[k]. By designing h[k] to approximate a desired magnitude response (e.g., bandpass 1–70 Hz), frequencies outside the passband are attenuated. The group delay of an M-th order linear-phase FIR filter is M/2 samples, meaning the output is delayed by M/2 samples relative to the input. Zero-phase filtfilt (applying the filter forward then backward) eliminates this delay at the cost of doubling the effective order, effectively doubling the settling length requirement.

**Interpretation:** Because the filter is applied to a finite window, only the central portion of the window is free of edge artifacts (filter ringing). For a 1 Hz high-pass FIR filter at 600 Hz sampling rate, M can be several hundred, meaning the edge artifact occupies the first and last 150–300 ms of a 1-second window. For reliable visualization, the display window should be at least 5–10 times the filter's group delay. Visualization filters in Brainstorm are re-applied from scratch at each page boundary; they do not persist across the boundary. The source data on disk is not modified. [UNCERTAIN: Whether Brainstorm uses filtfilt or causal FIR for the visualization filter; implementation details not confirmed in source material — see Brainstorm source code for authoritative answer.]

---

### Axis Resolution (Pixel-to-Physical Calibration)

**The problem:** Making the on-screen display metrically meaningful so that waveform morphology can be assessed at clinically standardized scales.

**Mathematical formulation:**
```
R_time  = T_window / W_pixels          (seconds per pixel, horizontal)
R_amp   = A_range  / H_pixels          (amplitude units per pixel, vertical)
```

| Variable | Definition | Units/Range |
|---|---|---|
| R_time | Time resolution of the display | s/pixel |
| T_window | Duration of the displayed time window | s |
| W_pixels | Width of the rendering area in pixels | pixels |
| R_amp | Amplitude resolution of the display | (µV or fT) / pixel |
| A_range | Full-scale amplitude range displayed | µV or fT |
| H_pixels | Height of the rendering area in pixels | pixels |

**Derivation sketch:** The display maps physical time onto horizontal pixels and physical amplitude onto vertical pixels via linear scaling. Specifying R_time and R_amp uniquely determines the required figure dimensions for a given window duration and amplitude range.

**Interpretation:** Clinical EEG standards specify 30 mm/s (time) and 7 µV/mm (amplitude) on paper. On a 96 DPI monitor, 30 mm/s ≈ 113 pixels/s; 7 µV/mm ≈ 26.7 µV/pixel. Setting equivalent pixel-based resolution in Brainstorm allows the display to be directly compared with clinical EEG recordings and interpreted by neurophysiologists using standard training-based pattern recognition. The axis resolution is not persistent: resizing the figure window or enabling auto-scale after setting resolution invalidates the calibration.

---

## Signal Processing and Neuroimaging Concepts

### Link to Raw File — Lazy-Loading Architecture

**What it is:** A `.mat` file in the Brainstorm database directory that stores only the header metadata extracted from the source recording file (channel count, sampling rate, recording duration, channel locations, event table). Signal samples are read from the source file on demand each time the user scrolls to a new time window. The source file is never modified.

**Why Brainstorm does it this way:** A CTF MEG recording session can produce several gigabytes of data. A 10-day SEEG recording at 2048 Hz across 150 channels produces approximately 250 GB. Loading the entire file into RAM is infeasible on most research workstations. Lazy loading allows Brainstorm to handle recordings of arbitrary duration while keeping memory usage proportional to the displayed window duration, not the total recording length.

**Key parameters and their effect:**
- Source file path stored in the `.mat` link: if the source file is moved or renamed, the link becomes invalid and must be re-created. This is structurally identical to broken symlinks in a FreeSurfer `subjects/` directory.
- Channel type selection at display time: determines which amplitude calibration and display units apply. Mixing EEG and SEEG channels (amplitude ranges typically differ by one order of magnitude) in the same display produces a misleading mixed-amplitude view.

**Edge cases:** EDF+ files can contain genuine discontinuities (marked with the EDF annotation signal). Brainstorm must parse these discontinuities to avoid bridging non-contiguous segments. If discontinuities are not handled, apparent continuity across a gap creates a false signal transition.

---

### Epoched vs. Continuous File Representation

**What it is:** A recording stored as a sequence of fixed-length data blocks (epochs) that are physiologically contiguous — the last sample of block N is adjacent in time to the first sample of block N+1. The CTF MEG system historically stored continuous acquisitions in 1-second fixed-length epochs because its real-time hardware was originally designed for event-related paradigms. The epoch boundaries have no neurophysiological meaning in this context.

**Why Brainstorm does it this way:** Brainstorm toggles between viewing the file as discrete epochs (where navigation jumps between blocks) and as a continuous stream (where navigation is sample-by-sample) by changing a metadata flag in the `.mat` link file. No signal processing occurs; no data is moved. This toggle exists because the same file storage format is used for both genuinely discontinuous event-related recordings (where epoch boundaries represent inter-stimulus intervals) and for continuous monitoring recordings that were internally chunked for hardware reasons.

**Key parameters and their effect:**
- The switch applies only to the Brainstorm database link, not to the source `.ds` file. The source file is never modified.
- The switch should be applied to all files in the study simultaneously. Failing to switch all files creates an inconsistency: some files navigate as continuous while others have page breaks, making cross-file comparisons unreliable.

**Edge cases:** If there are genuine gaps between stored epochs (e.g., the operator paused and restarted acquisition), the "continuous" re-interpretation will concatenate non-contiguous segments. The discontinuity creates a sharp signal edge that produces broadband spectral artifacts if the file is subsequently filtered. Always verify that epoch boundaries are genuinely contiguous before applying this switch by examining the signal amplitude and morphology at suspected boundary locations.

---

### CTF Third-Order Gradient Compensation

**What it is:** An active noise-cancellation algorithm used by CTF MEG systems to attenuate spatially uniform environmental magnetic interference. A set of reference SQUID sensors positioned far from the brain (outside the MEG helmet) measures environmental magnetic noise. A spatial weighting function combining primary and reference sensor signals is computed such that the environmental noise is subtracted from the primary sensor outputs while the local brain signal, which has a different spatial gradient pattern, is preserved.

**Why Brainstorm does it this way:** CTF MEG data contains compensation tables in the `.ds` file header. When Brainstorm reads a CTF file, it automatically applies the stored compensation coefficients by default. The result is a gradiometer-like spatial differentiation: signals whose spatial gradient is approximately uniform across the array (far-field environmental noise) are attenuated, while signals with a localized spatial pattern (near-field brain sources) are preserved.

**Key parameters and their effect:**
- Compensation order (1st, 2nd, 3rd): Higher orders use more reference sensors and more complex spatial weighting, providing greater noise rejection. 3rd-order compensation is standard for research MEG. [UNCERTAIN: specific attenuation values for the tutorial dataset's magnetically shielded room are not stated in the source material.]
- For EEG and SEEG data, CTF compensation is not applicable — these modalities use electrode-based noise rejection strategies (common average reference, bipolar derivation).

**Edge cases:** The forward model used for source localization must match the compensation applied to the data. If compensation is applied during data acquisition but the forward model is computed for the uncompensated (raw gradiometer) configuration, source localization accuracy degrades. Verifying that the head model and data compensation state are consistent is a prerequisite for any source analysis following this tutorial.

---

### Butterfly vs. Column Display Modes

**What it is:** Two rendering geometries for multi-channel time-series data. Butterfly mode superimposes all selected channel traces on the same Y-axis (all traces share a common amplitude scale). Column mode assigns each channel its own vertical lane with a fixed vertical offset between lanes. No signal processing occurs in either mode — only the rendering geometry differs.

**Why Brainstorm does it this way:** The two modes serve distinct purposes. Butterfly mode collapses the spatial dimension to reveal the amplitude envelope of the full sensor array. A single channel with an artifact of anomalously large amplitude will visually dominate the butterfly display, immediately flagging it as an outlier without requiring the user to scroll through every channel individually. Column mode restores channel identity and makes individual waveform morphology readable — the format used for clinical EEG and SEEG interpretation.

**Key parameters and their effect:**
- Number of channels displayed: butterfly mode is practical for up to several hundred channels because only the amplitude envelope matters, not individual labels. Column mode is readable for approximately 30–50 channels per screen at standard EEG scale; larger channel counts require montage partitioning.
- Amplitude scale: in butterfly mode, the single common scale is set by the largest-amplitude trace present; in column mode, each lane is relatively positioned so the common scale applies to waveform shape comparisons.

**Edge cases:** In butterfly mode, a channel with powerline artifact appears as a highly regular sinusoid superimposed on the background — because all other channels also show powerline to some degree, the artifact channel appears at larger amplitude but not as a structurally distinct waveform. The distinction between a biological outlier and a high-amplitude artifact may require switching to column mode with that channel individually examined.

---

### Montage — Channel Grouping vs. Re-Referencing

**What it is:** In this tutorial's context, a Brainstorm montage is a named channel index selection that filters the display to a spatial subset of sensors (e.g., CTF LT selects left temporal MEG sensors). No signal arithmetic is performed — the selected channel signals are displayed as-is. This is fundamentally different from an EEG re-referencing montage (bipolar, average, Laplacian), which computes new signal values by subtracting channel pairs or weighted sums.

**Why Brainstorm does it this way:** Region-specific channel groups reduce the display from 274 MEG channels to a manageable subset for systematic regional review. The full montage editor (a separate tutorial) implements re-referencing montages that do transform the signals. Separating simple grouping from re-referencing prevents users from inadvertently applying arithmetic to signals when they only intend to filter the view.

**Key parameters and their effect:**
- Named groups (e.g., CTF LT, CTF RF): anatomically labeled based on sensor proximity to cortical regions. The correspondence between a regional label and the underlying anatomy depends on the subject's head size and shape — the label is a population-level approximation, not an individual-subject co-registration.
- Bipolar SEEG montages: require the Montage Editor; subtract adjacent contacts on the same electrode shaft, reducing common-mode noise and spatially localizing the signal to the tissue volume between the two contacts (approximately 3–5 mm).

**Edge cases:** Confusing a display-grouping montage with a re-referencing montage is a source of interpretation errors. A user who believes they are viewing a bipolar SEEG display but is actually viewing a referential display will make incorrect judgments about spike polarity, field spread, and the spatial specificity of discharges. The reference strategy used must always be documented explicitly.

---

## Brainstorm Implementation Details

**Link to Raw File `.mat` structure:** The link file stores the file path to the source `.ds` directory, the channel description matrix (`ChannelMat`), sampling frequency, recording duration, and the event table. When Brainstorm reads a time window, it uses this metadata to compute the file offset and request the exact byte range needed for the displayed channels and time points. The source file bytes are read directly without copying to the database folder.

**Epoched/continuous flag:** The `.mat` link file contains a field (approximately `Epochs` or equivalent) that Brainstorm checks to determine whether to expose epoch navigation controls or continuous scrolling. The "Switch epoched/continuous" menu action writes a new value to this field and re-saves the `.mat` file. The source `.ds` directory is not touched.

**Visualization filter persistence:** [UNCERTAIN: Whether visualization filter settings are saved between Brainstorm software sessions or reset to off at each startup. The tutorial source implies session-level but not cross-session persistence.] Checking the Filter tab state at the beginning of each review session is a safe practice regardless of persistence behavior.

**CTF compensation in the pipeline:** Brainstorm applies CTF 3rd-order gradient compensation by default when loading `.ds` files that contain compensation tables. The compensated data is not written to a new file — compensation is applied on-the-fly during data reads. This means the raw data on disk remains in the uncompensated state, and the forward model for source localization must account for the compensation applied.

**Data type separation:** Opening a CTF `.ds` file by right-clicking and selecting "MEG" opens only MEG channels with MEG amplitude calibration. Selecting "EOG" or "ECG" opens those channel types with appropriate gain settings. This separation is not merely cosmetic — it applies the correct calibration scale, which affects the amplitude range in which waveforms are displayed and compared.

---

## Limitations and Assumptions

### DC Offset Removal

| Assumption | What it means | When it breaks |
|---|---|---|
| Drift is slower than signals of interest | Subtracting the window mean does not distort neural signals | Fails when very slow ictal DC shifts (< 0.5 Hz) are physiologically meaningful — these are eliminated along with the drift |
| Window is representative of the drift level | The mean computed over the display window is a valid estimate of the background offset | Fails when the window contains a seizure or large artifact that shifts the mean and causes the "baseline correction" to distort the surrounding signal |
| Window-independence of interpretation | A signal at a fixed time point has a fixed true amplitude | Fails visually when comparing apparent amplitudes across different display windows — the subtracted value differs |

**What to do when assumptions break:** For recordings where slow physiological signals are of interest (DC shifts, ultraslow oscillations), disable DC offset removal and use a very mild high-pass filter (0.01–0.1 Hz) applied as a permanent processing step, not a visualization convenience.

---

### Visualization Filter Applied to Windowed Data

| Assumption | What it means | When it breaks |
|---|---|---|
| Window is long enough for filter settling | Central portion of the window is free of edge transients | Fails when window duration is comparable to filter group delay (e.g., 1 Hz high-pass filter on a 1-second window) |
| Filter parameters match analysis intent | The displayed filtered signal represents the frequency band of interest | Fails when filter settings persist from a prior inspection session and the user does not notice |
| Display filter matches permanent filter | Visual findings can be reported as if the data were filtered | This assumption is always false — visualization filters are never equivalent to permanent processing filters |

**What to do when assumptions break:** For windows shorter than approximately 5× the filter's settling time, interpret edge regions with caution or increase the window duration. Always explicitly apply permanent filters via Process1 before any quantitative analysis, and document filter parameters in the methods section.

---

### Epoched-to-Continuous Switch

| Assumption | What it means | When it breaks |
|---|---|---|
| Epochs are genuinely contiguous | Last sample of epoch N is adjacent in time to first sample of epoch N+1 | Fails when the acquisition was paused and restarted between epochs, creating a true gap |
| No signal discontinuity at epoch boundaries | Signal amplitude can transition smoothly across boundaries | Fails when the subject performed a spontaneous movement or when a seizure began and ended within a single epoch |
| Switch applies to all study files | All files in the same study use the same continuity mode | Fails when the switch is applied to only one file out of several in the study |

**What to do when assumptions break:** Inspect the raw signal near suspect epoch boundaries at high amplitude gain. A genuine discontinuity appears as an abrupt step change or reset to baseline at the boundary. For files with genuine gaps, leave the file in epoched mode and treat each epoch as an independent segment.

---

### CTF Compensation

| Assumption | What it means | When it breaks |
|---|---|---|
| Environmental noise is spatially uniform | The same noise waveform appears on all sensors and can be represented by reference sensors | Fails for spatially localized interference sources (e.g., a metal object close to the MEG helmet) |
| Reference sensors are noise-only | Reference sensors measure no brain signal | Fails if a reference sensor is positioned too close to a large superficial brain source |
| Head model matches compensation state | Forward model was computed for the compensated sensor configuration | Fails if a mismatch between data compensation and model configuration is not detected before source localization |

**What to do when assumptions break:** For spatially non-uniform interference, CTF compensation will be incomplete and residual correlated noise will remain across sensors. Additional signal-space projection (SSP) or independent component analysis (ICA) may be needed (Tutorials 13 and related).

---

## Comparison with Alternatives

| Method / Tool | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Brainstorm raw viewer (this tutorial) | Integrated with full analysis pipeline; handles MEG, EEG, SEEG; lazy-loading for large files; visualization filters are transient (non-destructive) | Research software without enforced clinical display standards; axis resolution not persistent after figure resize | Unified MEG/EEG/SEEG pipeline; source modeling downstream |
| Clinical EEG review software (Natus Neuro, Persyst, Micromed SystemPlus) | Enforced clinical standards (30 mm/s, 7 µV/mm default); certified for clinical reporting; seizure detection algorithms embedded; medicolegal audit trail | Not integrated with source modeling or connectivity analysis; not open source | Clinical reporting, pre-surgical evaluation documentation, medicolegal records |
| EEGLAB (MATLAB) | Mature ICA toolbox; large plugin ecosystem; widely used in cognitive EEG research | Less specialized for epilepsy; no built-in MEG CTF compensation; SEEG workflows require custom extensions | Cognitive EEG research; ICA-heavy preprocessing pipelines |
| MNE-Python | Python-based; broad format support; strong community; reproducible scripting | Steeper scripting learning curve for new users; visualization less interactive than Brainstorm GUI | Batch processing; reproducible research workflows; Python-fluent teams |
| FieldTrip (MATLAB) | Extensive MEG analysis capabilities; flexible data structures; strong source analysis | No dedicated GUI; requires MATLAB scripting for all operations | MEG beamforming and advanced source analyses; MATLAB-fluent teams |

---

## Epilepsy Research Applications

### Phase I Pre-Surgical Evaluation (Non-Invasive)

Raw review of scalp EEG or MEG recordings in Phase I is the step at which interictal epileptiform discharges (IEDs) and clinical seizures are identified for source localization. For MEG, IEDs are typically identified during raw review, then averaged across hundreds of events to produce a time-averaged evoked response suitable for equivalent current dipole (ECD) fitting or minimum norm source imaging. The raw review skills in this tutorial — montage selection, amplitude calibration, axis resolution — directly determine the quality and completeness of the IED catalogue that feeds MEG source localization.

Standard clinical MEG amplitude displays for interictal discharge detection are set to resolve spikes of 50–200 fT amplitude in MEG and 50–200 µV in scalp EEG. The axis resolution dialog (CTRL+O) enables researchers to match these clinical standards within Brainstorm. [CITATION NEEDED: ACNS guidelines for clinical MEG display standards.]

### Phase II Pre-Surgical Evaluation (Invasive SEEG/ECoG)

In SEEG practice, raw review is itself a primary analytical act. The identification of ictal onset patterns, propagation sequences, and interictal HFO-generating contacts during systematic visual review constitutes the largest portion of the work in a Phase II evaluation. Key dependencies on Tutorial 5 skills:

- **Bipolar montage for SEEG:** SEEG review requires a bipolar derivation montage. The Brainstorm Montage Editor (not covered in Tutorial 5 but essential context) generates bipolar contact pairs automatically from electrode naming conventions. All SEEG review must be performed in bipolar montage for clinical-standard interpretation.
- **Axis resolution for HFO research:** Published guidelines from the IFCN HFO Consortium recommend specific display parameters for visual HFO detection: approximately 200 ms time windows, amplitude scales of 50–200 µV full-scale after high-pass filtering at 80 Hz. Reproducing these conditions using Brainstorm's axis resolution and visualization filter features is how researchers implement guideline-consistent HFO review. [CITATION NEEDED: Zijlmans et al. (2017) Clinical Neurophysiology; Frauscher et al. (2017) Brain — HFO Consortium guidelines.]
- **Ictal onset pattern characterization:** Low-amplitude fast activity (LAHFA) at seizure onset in SEEG, a pattern associated with favorable surgical outcomes in some series, is typically visible only with a 15–30 Hz high-pass visualization filter at appropriately compressed amplitude scale. [CITATION NEEDED: Perucca et al. (2014) Brain; Lagarde et al. (2019).] [UNCERTAIN: causal relationships between ictal onset pattern type and surgical outcome remain contested — this is an active research question.]

### HFO Research as an Epileptogenic Zone Biomarker

High-frequency oscillations — ripples (80–250 Hz) and fast ripples (250–500 Hz) — are proposed biomarkers of the epileptogenic zone. Several retrospective studies report associations between high HFO rates and poor outcomes when HFO-generating tissue is not resected. [CITATION NEEDED: Staba et al. (2002); Bragin et al. (1999); Jacobs et al. (2012) Brain; Wu et al. (2010) Epilepsia; van 't Klooster et al. (2015).] HFO detection using Brainstorm's visualization filters at 80 Hz and 250 Hz high-pass is the entry point for this research. The critical visual distinction between pathological HFOs and artifacts rests on spatial specificity (1–4 contacts), temporal coupling to IEDs or sleep slow-waves, oscillatory burst morphology (4–8 cycles), and state-dependence (increased during NREM sleep).

**RESEARCH AND EDUCATION ONLY — HFO analysis for surgical planning is investigational and must not be used for clinical decision-making without the oversight of a qualified epilepsy surgical team.**

### Drug-Resistant Epilepsy (DRE) Research Context

DRE is defined by ILAE 2010 as failure of two adequate trials of appropriately chosen antiseizure medications. [CITATION NEEDED: Kwan et al. (2010) New England Journal of Medicine.] Approximately 30% of people with epilepsy develop DRE. Raw review in DRE research contexts includes:

- **IED rate quantification:** Interictal spike frequency and spatial distribution are under investigation as biomarkers of epileptic network extent. [RESEARCH ONLY — CITATION NEEDED: Gelinas et al. (2016); Palmigiano et al. (2017).]
- **HFO rate as a DRE marker:** HFO rates measured during SEEG are associated with EZ extent and surgical outcome in some series. [RESEARCH ONLY — investigational, not for clinical use.]

All DRE biomarker research described here is investigational. ILAE 2010 criteria based on ASM trial outcomes remain the clinical standard.

---

## Connectivity Analysis Integration

Tutorial 5 does not compute any connectivity metric, but it establishes the data quality conditions that all connectivity estimates require. Every connectivity decision downstream depends on what was and was not identified as artifact during raw review.

### Stationarity and Connectivity

Most connectivity metrics — coherence, PLV, PLI, wPLI, Granger causality, MVAR-derived PDC and DTF — assume that the signal's statistical properties are constant (stationary) over the analysis window. During raw review, the analyst must visually assess whether signal amplitude, frequency content, and variance are approximately stable across the recording. Segments showing state transitions (sleep-wake, ictal, post-ictal), progressive electrode drift, or sustained artifact must be excluded before connectivity computation.

### Recording Length Requirements

The minimum artifact-free recording duration needed for a reliable connectivity estimate is frequency-dependent. Approximate minimums (from the connectivity methods literature; [UNCERTAIN: these values vary with SNR and estimator — treat as minimums, not guarantees]):

| Connectivity metric | Band | Minimum artifact-free duration |
|---|---|---|
| Coherence | Delta (1–4 Hz) | 60–120 s |
| Coherence | Alpha (8–12 Hz) | 20–60 s |
| Coherence | Beta (13–30 Hz) | 10–30 s |
| Coherence | Gamma (30–80 Hz) | 5–15 s |
| PLV / wPLI | Any band | Similar to coherence for same band |
| Granger / MVAR | Broadband | 10–30 s minimum |
| PAC (theta-gamma) | Coupled bands | 30–60 s minimum |
| AEC (amplitude envelope) | Any band | 20–60 s |

The 1-second default display epoch in Tutorial 5 is insufficient for low-frequency connectivity estimation. Systematic review of long segments, enabled by the navigation tools in this tutorial, is the mechanism for identifying and aggregating sufficient artifact-free data.

### Reference Choice and Coherence Bias

The montage (reference) strategy used for EEG and SEEG has direct consequences for coherence estimates:
- **Common reference:** Introduces shared signal to all channels; inflates coherence across all pairs.
- **Average reference:** Introduces −1/(N−1) correlation bias; direction depends on N and true field configuration.
- **Laplacian:** Spatially high-pass filters; reduces far-field coherence but also reduces sensitivity to distant coupling.
- **Bipolar (SEEG):** Eliminates most common-mode noise; coherence between bipolar pairs is more spatially specific than monopolar coherence.

Reference-robust connectivity metrics (imaginary coherence, wPLI) should be used as sensitivity checks for any coherence result, regardless of reference choice.

### Artifact Contamination of Connectivity Metrics

| Artifact type | Visual signature in raw review | Connectivity metric most affected |
|---|---|---|
| Muscle (EMG) | High-frequency broadband bursts, frontal/temporal | Gamma coherence, PAC (HF amplitude), Granger model inflation |
| Eye movement | Large-amplitude slow deflection, frontal | Delta coherence, low-frequency PLV |
| Cardiac artifact | Regular ~1 Hz large deflection, all channels | Coherence and PLV at cardiac frequency and harmonics |
| Power-line (50/60 Hz) | Regular sinusoidal at high gain | Narrow-band coherence at notch frequency |
| Electrode movement | Abrupt step in one channel | MVAR model corruption, betweenness centrality inflation |
| Head movement (MEG) | Correlated broadband deflection across many sensors | Global coherence, spurious network hubs |
| Epileptic spike | Sharp transient + slow wave, focal | PAC (spike morphology mimics theta-gamma coupling), coherence spread |
| Sleep state transition | Sustained background frequency change | Non-stationarity across all metrics; requires segmentation |

---

## Learning Path

**To understand this more deeply:**

- Study: Digital signal processing fundamentals — sampling, aliasing, FIR filter design, and spectral estimation (Welch's method, multitaper methods)
  - Read: Proakis, J.G. and Manolakis, D.G. (2006). *Digital Signal Processing: Principles, Algorithms, and Applications*. 4th ed. Prentice Hall. [foundational DSP textbook]
  - Read: Percival, D.B. and Walden, A.T. (1993). *Spectral Analysis for Physical Applications: Multitaper and Conventional Univariate Techniques*. Cambridge University Press. [CITATION NEEDED: verify edition]

- Study: Clinical EEG interpretation and epileptiform discharge morphology
  - Read: Niedermeyer, E. and da Silva, F.L. (2004). *Electroencephalography: Basic Principles, Clinical Applications, and Related Fields*. 5th ed. Lippincott Williams & Wilkins. [CITATION NEEDED: verify current edition]
  - Read: Rosenow, F. and Luders, H.O. (2001). Presurgical evaluation of epilepsy. *Brain*, 124(9), 1683–1700. [CITATION NEEDED: verify citation details]

- Study: SEEG methodology and bipolar montage interpretation
  - Read: Bancaud, J. and Talairach, J. (1973). Methodology of stereo-EEG exploration and surgical intervention in epilepsy. *Revue d'Oto-Neuro-Ophtalmologie*, 45(4), 315–328. [CITATION NEEDED: foundational SEEG methodology reference]
  - Read: Seeck, M. et al. (2017). The standardized EEG electrode array of the IFCN. *Clinical Neurophysiology*, 128(10), 2070–2077.

- Study: HFO biology and detection methodology
  - Read: Zijlmans, M. et al. (2017). Changing concepts in HFO research. *Clinical Neurophysiology*, 128(1), 106–114. [CITATION NEEDED: verify citation details]
  - Read: Frauscher, B. et al. (2017). High-frequency oscillations in the normal human brain. *Brain*, 140(10), 2529–2540. [CITATION NEEDED: verify citation details]

- Study: Connectivity analysis methods and their assumptions
  - Read: Bastos, A.M. and Schoffelen, J.M. (2016). A tutorial review of functional connectivity analysis methods and their interpretational pitfalls. *Frontiers in Systems Neuroscience*, 9, 175.
  - Read: Nolte, G. et al. (2004). Identifying true brain interaction from EEG data using the imaginary part of coherency. *Clinical Neurophysiology*, 115(10), 2292–2307.

- Practice: Systematic review of a long clinical-style EEG or SEEG recording using all display modes, testing each visualization filter band in sequence, documenting artifact types found in each band, and verifying filter removal before proceeding to the next step.

---

## Glossary Contributions

New terms for master glossary (to be merged into `docs/glossary/master-glossary.md`):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Link to Raw File | software | A `.mat` file in the Brainstorm database storing only header metadata (channel info, sampling rate, duration, events) extracted from a source recording. Signal samples are read from the source file on demand; the source is never modified. | Lazy loading, epoched file, continuous file | beginner |
| Epoched file | signal | A recording organized as discrete fixed-length time blocks. May represent genuinely event-related trials with inter-trial gaps, or may be a continuous recording internally chunked by the acquisition hardware for technical reasons. | Continuous file, CTF MEG, epoch boundary | beginner |
| Continuous file | signal | A recording or display mode in which the data is treated as an uninterrupted time series. In Brainstorm, a file stored as contiguous hardware epochs can be toggled to continuous display mode without altering the source data. | Epoched file, link to raw file | beginner |
| Butterfly display | visualization | A rendering mode in which all selected channel traces are superimposed on a single Y-axis. Amplitude outliers visually dominate; useful for rapid quality screening and artifact detection. Unreadable for individual channel morphology in large sensor arrays. | Column display, montage, amplitude scale | beginner |
| Column display | visualization | A rendering mode in which each channel trace occupies a dedicated vertical lane with a fixed offset. Standard layout for clinical EEG and SEEG review. Readable for individual channel morphology and label identification. | Butterfly display, montage | beginner |
| Visualization filter | algorithm | A digital band-pass or notch filter applied transiently to signal samples before screen rendering. The filter is re-applied from scratch at each display window; the source data file is not altered. Must not be confused with permanent processing filters (Process1). | FIR filter, notch filter, Process1, edge artifact | intermediate |
| DC offset removal | algorithm | Subtraction of the temporal mean of each channel's signal within the current display window, removing constant offsets and very slow drifts for visualization purposes. Window-dependent and not equivalent to high-pass filtering. | High-pass filter, baseline correction, visualization filter | intermediate |
| Axis resolution | visualization | Explicit specification of the time-per-pixel and amplitude-per-pixel display mapping, making the on-screen display metrically calibrated. Standard clinical EEG settings are equivalent to 30 mm/s and 7 µV/mm. | Amplitude scale, clinical EEG standards, HFO detection | intermediate |
| CTF compensation | algorithm | A noise-cancellation algorithm used in CTF MEG systems. Environmental magnetic interference measured by reference sensors is spatially weighted and subtracted from primary sensors, attenuating far-field uniform noise while preserving near-field brain signals. Analogous to bipolar re-referencing in SEEG. | MEG axial gradiometer, reference sensors, magnetically shielded room | advanced |
| MEG axial gradiometer | signal | A magnetometer sensor type measuring the first spatial gradient of the magnetic field. Used in CTF MEG systems. More sensitive to local sources than magnetometers, less sensitive to distant interference. | CTF compensation, SQUID, MEG | intermediate |
| HLU (Head Localizing Unit) | signal | CTF MEG channels recording the x, y, z displacement of three head-position coils (nasion, LPA, RPA) relative to the sensor array. Used to detect head movement and validate MEG-to-MRI co-registration accuracy. | FitErr, head position coils, MEG-MRI coregistration | intermediate |
| FitErr | signal | A CTF MEG channel recording the fitting error for head-position coil localization. Elevated FitErr (typically > 5%) indicates unreliable head position estimation, degrading MEG-to-MRI registration accuracy. | HLU, head position coils, CTF MEG | intermediate |
| Montage (display grouping) | software | In Brainstorm Tutorial 5 context, a named selection and grouping of channels used to display a spatial subset of sensors. Distinct from re-referencing montages (bipolar, average) that apply signal arithmetic. | Montage editor, bipolar montage, channel selection | beginner |
| Bipolar SEEG montage | signal | A derivation strategy for SEEG in which adjacent contacts on the same electrode shaft are subtracted from each other. Eliminates common-mode noise, localizes the signal to the 3–5 mm tissue volume between contact pairs, and is the standard format for clinical SEEG interpretation. | Montage, SEEG, re-referencing, volume conduction | intermediate |
| High-frequency oscillation (HFO) | signal | Transient oscillatory bursts at ripple (80–250 Hz) or fast ripple (250–500 Hz) frequencies recorded in epileptic tissue. Proposed as biomarkers of the epileptogenic zone. Detection requires intracranial recording (SEEG/ECoG) or, for large superficial sources, MEG. | Ripple, fast ripple, epileptogenic zone, SEEG, visualization filter | advanced |
| Stationarity | signal | The property of a stochastic process in which statistical parameters (mean, variance, autocorrelation) do not change over time. Required by most connectivity metrics (coherence, PLV, Granger causality). Violation by seizure activity, state transitions, or artifacts invalidates connectivity estimates. | Coherence, PLV, Granger causality, non-stationarity | advanced |
| Interictal epileptiform discharge (IED) | clinical | A transient EEG or SEEG waveform consisting of a sharp component (spike: 20–70 ms; or sharp wave: 70–200 ms) followed by an obligatory slow wave, arising between seizures (interictally) from irritative epileptic tissue. Identification during raw review guides source localization. | Spike, sharp wave, epileptogenic zone, IED averaging | intermediate |
| Drug-resistant epilepsy (DRE) | clinical | Defined by ILAE 2010 as failure of adequate trials of two tolerated, appropriately chosen antiseizure medication schedules. Affects approximately 30% of people with epilepsy. Raw recording review is the entry point for SEEG-based pre-surgical evaluation in DRE. | ILAE definition, pre-surgical evaluation, SEEG, epileptogenic zone | beginner |
| Lazy loading | software | An architectural strategy in which data is read from disk only when needed for display or processing, rather than loaded into memory in full at program start. Enables handling of recordings of arbitrary duration on memory-constrained systems. | Link to raw file, sampling frequency, RAM | intermediate |
| Magnetically shielded room (MSR) | anatomy | A mu-metal and aluminum enclosure housing a MEG scanner, designed to attenuate external magnetic interference across the DC–1 kHz frequency range using Faraday cage and high-permeability shielding principles. Residual interference at 50/60 Hz typically requires a notch filter. | CTF compensation, MEG, notch filter, Faraday cage | intermediate |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 5 — Review Continuous Recordings](https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw)_
