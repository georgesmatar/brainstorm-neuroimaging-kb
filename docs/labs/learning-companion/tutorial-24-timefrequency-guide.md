# Tutorial 24: Time-Frequency Analysis — Practical Guide

> **Difficulty level:** Intermediate
> **Estimated time:** 90–120 minutes
> **Prerequisites:** Tutorial 22 (Source Estimation), Tutorial 23 (Scouts), Tutorial 15 (Epoching), Tutorial 16 (Averaging), basic familiarity with Fourier analysis and oscillatory brain signals
> **Source:** [Brainstorm Tutorial 24 — Time-Frequency](https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency)
> **Medical note:** This guide is for research and education only. Not medical advice.

---

## What You Will Accomplish

By the end of this tutorial you will have produced time-frequency (TF) power maps from EEG or MEG recordings using two distinct methods: Morlet wavelet decomposition and the Hilbert transform. You will understand how to normalize those maps for cross-condition comparison, how to handle the edge artifacts that appear at epoch boundaries, how to correctly process single trials so that non-phase-locked (induced) oscillatory activity is preserved, and how to extend TF analysis from individual sensor channels to anatomically defined cortical scouts and full cortical surface maps. The concrete output is one or more `timefreq_*.mat` files in your Brainstorm database, along with normalized TF displays that reveal the time-varying spectral structure of your recordings.

## Why This Matters

The brain communicates through oscillations, but those oscillations are largely invisible in a raw time-domain EEG or MEG trace because slow components and transient artifacts dominate the display scale. Time-frequency analysis unmasks the frequency-specific dynamics that carry physiologically and clinically meaningful information: alpha suppression during visual processing, beta rebound after movement, gamma bursts at seizure onset, high-frequency oscillations in epileptogenic tissue. Without TF decomposition, the spectral structure of the signal is inaccessible and the most informative biomarkers for epilepsy research — ripples (80–250 Hz) and fast ripples (250–500 Hz) — remain invisible. This tutorial is the computational foundation on which all frequency-domain connectivity analysis in Brainstorm depends: coherence, phase-locking values, amplitude envelope correlation, and cross-frequency coupling all require the TF decomposition methods introduced here.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 22: Source Estimation (to perform TF analysis in source space)
- [ ] Tutorial 23: Scouts (to compute scout-level TF maps)
- [ ] Tutorial 15: Epoching (to have single-trial files available)
- [ ] Tutorial 16: Averaging (to understand evoked responses)

**Key Terms** _(defined here so you don't need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Complex Morlet wavelet | A sinusoid multiplied by a Gaussian window, used to extract oscillatory power at a specific frequency from a signal while retaining time information. Its key property is that it automatically provides better time resolution at high frequencies and better frequency resolution at low frequencies. |
| FWHM (Full Width at Half Maximum) | The temporal width of the Gaussian envelope of a Morlet wavelet measured at half its peak height. The parameter FWHM_tc controls how wide (in time) the wavelet is at a reference frequency fc. Larger FWHM_tc means better frequency resolution but worse time resolution. |
| Edge effects | Artifacts that appear at the start and end of an epoch in wavelet-transformed data because the algorithm must treat the signal as zero outside the recorded window. They make TF values unreliable in a zone whose duration grows as frequency decreases. |
| TFmask | A binary field stored inside every Brainstorm timefreq file that marks which time-frequency points are affected by edge effects and should not be used for analysis. |
| Induced activity | Oscillatory brain responses that reliably increase or decrease in power following a stimulus but whose exact timing (phase) varies randomly across trials. They vanish if you average the time-domain signal before computing TF. |
| Evoked activity | Brain responses that occur at a consistent latency and polarity on every trial — the classic ERP/ERF. These survive time-domain averaging and are visible in TF maps of the trial average. |
| ERS (Event-Related Synchronization) | An increase in oscillatory power relative to a baseline, expressed as a positive percent change. Interpreted as increased neural synchrony at that frequency. |
| ERD (Event-Related Desynchronization) | A decrease in oscillatory power relative to a baseline, expressed as a negative percent change. The classic example is beta-band power decrease before voluntary movement. |
| Hilbert transform | A mathematical operation that, when applied to a bandpass-filtered signal, produces the instantaneous amplitude (envelope) of the oscillation in that frequency band. Requires bandpass filtering first; gives sharper frequency band boundaries than wavelets. |
| High-frequency oscillations (HFOs) | Oscillatory brain activity in the 80–500 Hz range, subdivided into ripples (80–250 Hz) and fast ripples (250–500 Hz). Considered biomarkers of epileptogenic tissue in published research — their clinical utility for surgical planning is investigational. |
| 1/f noise | The natural spectral shape of neural signals in which power decreases approximately inversely with frequency. Makes low-frequency content appear to dominate a raw TF map; normalization corrects for this. |
| Analytic signal | The complex signal produced by combining a real bandpass-filtered signal with its Hilbert-transformed version. Its modulus gives instantaneous amplitude; its angle gives instantaneous phase. |
| Inter-trial coherence (ITC) | A measure of phase consistency at a single electrode across trials at a given time-frequency point. High ITC indicates evoked (phase-locked) activity; it is not a between-electrode connectivity measure. |

---

## Step-by-Step Instructions

---

### Step 1: Compute Time-Frequency Decomposition Using Morlet Wavelets

**What you are doing:** Convolving your EEG or MEG recordings with complex Morlet wavelets across a defined range of frequencies to produce a matrix of power values at every time point and every frequency of interest.

**Why:** Oscillatory activity at specific frequencies has much lower amplitude than slow signal components and is essentially invisible in the time domain. The Morlet wavelet extracts frequency-specific power while preserving its moment-to-moment timing — giving you a map of "which frequency was active and when."

**Instructions:**
1. In the Brainstorm Process menu, locate the time-frequency section.
   - _In Brainstorm:_ `Process menu > Time-frequency > Morlet wavelets`
2. Select your input files. For sensor-level analysis, select averaged or single-trial EEG/MEG recordings. For source-level analysis, select source time-series files or scout time-series files.
3. Set the **Time definition** parameter.
   - Leaving it as the same time axis as the input file gives full time resolution.
   - Selecting grouped time bands reduces output file size when you only need band-average power.
4. Set the **Frequency definition** parameter.
   - _Parameter:_ Use **logarithmic** spacing for broadband analysis covering delta through gamma — this gives equal resolution per octave, matching how neural oscillations are organized.
   - _Parameter:_ Use **linear** spacing if you are analyzing a narrow band (e.g., only the beta band, 13–30 Hz).
   - _Parameter:_ Use **grouped** frequency bands (delta, theta, alpha, beta, gamma) when you only need band-average power values and storage is a concern.
5. Set the **Morlet central frequency (fc)** and **FWHM_tc** parameters. These control the time-frequency resolution tradeoff: a larger FWHM_tc gives sharper frequency resolution but coarser time resolution, and the effective temporal resolution at any frequency f scales as FWHM_tc * fc / f.
6. Set **Compute measure** to `Power` for standard analysis (yields squared amplitude). Select `None` (complex coefficients) if you plan downstream phase-based connectivity analysis such as PLV or coherence — complex coefficients cannot be recovered from stored power.
7. Run the process. Brainstorm creates a `timefreq_*.mat` file in your subject's database folder.

**What you should see:** A new item labeled `timefreq_*` appears in your subject's folder in the Brainstorm database tree. Right-clicking it and selecting `Display time-frequency map` opens a color-coded TF map. Raw (unnormalized) maps will show the spectrum dominated by low-frequency power (the 1/f effect) — high-frequency bands will appear very dark. This is expected and will be corrected in Step 3.

> **Common mistake:** Computing TF decomposition on the trial-averaged ERP/ERF file and expecting to see gamma-band activity. The trial-average retains only phase-locked (evoked) components; any induced oscillations — including stimulus-related gamma bursts — are cancelled by the averaging process and will be completely absent from the TF map. If gamma or HFO activity is your target, work with single-trial files (see Step 5).

> **Verify your work:** Confirm that a `timefreq_*.mat` file has appeared in the database. Open the TF display and verify that the frequency axis spans the range you specified, and that the time axis matches your epoch duration. The TF display's mouse wheel zooms in; the frequency slider navigates the frequency axis.

---

### Step 2: Understand and Manage Edge Effects

**What you are doing:** Identifying and avoiding the unreliable time-frequency values that appear at the start and end of every epoch because the wavelet convolution must treat the signal as zero outside the recorded window.

**Why:** When the wavelet is centered near an epoch boundary, part of it "hangs over" into zero-padded territory. The resulting TF coefficients in this region are artificially attenuated — they appear to show suppressed power even when real neural activity was present. Reporting results from edge-contaminated regions leads to false conclusions.

**Instructions:**
1. Calculate the edge effect duration at your lowest frequency of interest using the formula:
   - FWHM_t(f) = FWHM_tc × fc / f / 2 (result in seconds)
   - Example: if FWHM_tc = 3 s and fc = 1 Hz and your lowest frequency is 5 Hz, the edge zone extends (3 × 1 / 5 / 2) = 0.3 seconds inward from each epoch boundary.
   - At lower frequencies (e.g., 1 Hz), edge zones extend further: (3 × 1 / 1 / 2) = 1.5 seconds from each edge.
2. Compare this duration to the length of your epoch. If edge zones from each end overlap, the entire epoch is contaminated at that frequency. You must either exclude that frequency from analysis or use longer epochs.
3. Plan your analysis window and baseline window to fall entirely within the edge-free zone.
4. After computing TF, inspect the **TFmask** field in your timefreq file. Brainstorm automatically flags edge-affected time-frequency points in this binary matrix. Your baseline window and analysis window must fall entirely within the unmasked (valid) region.
5. When designing your recording or epoch extraction protocol, always include temporal padding beyond your intended analysis window — enough extra time at each edge to accommodate the full edge effect at the lowest frequency of interest.

**What you should see:** When you display the TF map, edge-affected regions near the epoch start and end may appear as a darkened or differently colored fringe at low frequencies, particularly at the bottom of the frequency axis. The TFmask field marks these points explicitly in the file.

> **Common mistake:** Placing the baseline window too close to an epoch boundary. If the edge effect at your lowest frequency extends 500 ms from each edge, any baseline window in that zone will contain artificially suppressed low-frequency power. This corrupts the ERS/ERD normalization in Step 3 and can produce false apparent desynchronization throughout the analysis period. Always verify that your chosen baseline window falls inside the valid (unmasked) zone.

> **Verify your work:** Use the edge effect formula to calculate the minimum safe distance from each epoch boundary for your lowest frequency of interest. Confirm that both your baseline window and your analysis window begin and end at least that many seconds away from the epoch edges.

---

### Step 3: Normalize Time-Frequency Maps

**What you are doing:** Applying either 1/f compensation (spectrum normalization) or baseline normalization (ERS/ERD) to make the TF map interpretable and comparable across conditions or subjects.

**Why:** Raw neural power spectra follow a 1/f distribution — delta-band power is typically 100–1000 times larger than gamma-band power, making high-frequency content invisible on a shared color scale. Normalization either flattens this spectral gradient (spectrum normalization) or expresses each time-frequency point as a percent change or Z-score relative to a pre-event baseline (ERS/ERD normalization).

**Instructions:**

**Option A — Spectrum normalization (1/f compensation):**
1. In the Brainstorm Process menu, find the normalization option for TF files.
2. Select **Spectrum normalization**. This divides the power at each frequency by the mean power at that frequency across the entire recording segment, flattening the 1/f slope.
3. Use this method when you want to visualize the full TF map without reference to a specific baseline period, or when comparing the relative distribution of power across frequencies.

**Option B — Baseline normalization (ERS/ERD):**
1. Define a baseline window that falls entirely within the edge-free zone (verified in Step 2) and represents a stable resting state free of task-related or pathological activity. In epilepsy recordings, this baseline must be inspected for interictal epileptiform discharges (IEDs) — even a single spike in the baseline window inflates the baseline power estimate and corrupts all subsequent ERS/ERD values.
2. Select **ERS/ERD normalization** (percent change) or **Z-score normalization**.
   - _Parameter:_ Percent change: (P_active − P_baseline) / P_baseline × 100. Positive values = ERS (power increase); negative values = ERD (power decrease). Intuitive to interpret; distributional properties may not be ideal for group statistics.
   - _Parameter:_ Z-score: (P_active − mean_baseline) / std_baseline. More appropriate when applying parametric group-level statistics because it produces approximately normally distributed values.
3. Run the normalization. The output TF map now shows event-related power changes relative to baseline rather than absolute power.

**What you should see:** After spectrum normalization, the TF map should display approximately equal color intensity across all frequencies — the dominance of low-frequency power should be visually eliminated. After ERS/ERD normalization, pre-stimulus baseline should appear as a flat neutral zone, with positive (warm) values indicating power increases and negative (cool) values indicating power decreases after the event.

> **Common mistake:** Using spectrum normalization when ERS/ERD is the intended quantity. Spectrum normalization does not express changes relative to a pre-event baseline — it is a display normalization that reveals the relative spectral profile but loses information about when power changed. If you want to know how oscillatory power changed after a stimulus or seizure onset, you need ERS/ERD normalization with an explicitly defined baseline period, not spectrum normalization.

> **Verify your work:** After ERS/ERD normalization, check that your baseline window shows values close to zero throughout (indicating stable normalization). If the baseline region shows large positive or negative values, the baseline window may overlap with edge artifacts, with event-related activity, or with pathological discharges. Re-inspect and reselect the baseline window.

---

### Step 4: Compute TF Using the Hilbert Transform

**What you are doing:** Bandpass-filtering your signal to a defined frequency band and then applying the Hilbert transform to extract the instantaneous amplitude (envelope) of oscillations in that band.

**Why:** The Hilbert method provides sharper frequency band boundaries than Morlet wavelets (60 dB stop-band attenuation versus the gradual Gaussian roll-off of wavelets). When strict separation between adjacent frequency bands is required — for example, distinguishing ripples (80–250 Hz) from fast ripples (250–500 Hz) in high-frequency oscillation analysis — the Hilbert approach with a steep bandpass filter is preferable because it prevents power from one band leaking into adjacent bands.

**Instructions:**
1. In the Brainstorm Process menu, find the Hilbert transform option.
   - _In Brainstorm:_ `Process menu > Time-frequency > Hilbert transform`
2. Define your frequency bands. For each band you specify start and stop frequencies; Brainstorm applies a bandpass filter at those boundaries before computing the Hilbert transform.
   - For HFO analysis: ripple band 80–250 Hz; fast ripple band 250–500 Hz.
   - For classical bands: delta 0.5–4 Hz; theta 4–8 Hz; alpha 8–13 Hz; beta 13–30 Hz; gamma 30–80 Hz.
3. Verify that your recording's sampling rate is sufficient for the frequency bands you select. Ripple analysis requires a minimum of 500 Hz sampling rate (Nyquist criterion), with 1000–2000 Hz recommended. Fast ripple analysis requires a minimum of 1000 Hz, with 2000–4000 Hz recommended. Recordings sampled at 256 or 512 Hz are not suitable for HFO analysis.
4. The output is a band-limited power envelope time series for each defined frequency band — how strong the oscillation at that band is at each moment in time.
5. Select `Power` as the measure to store the squared envelope. Select `None` to store the full analytic signal (needed for phase-based connectivity downstream).

**What you should see:** One TF map per defined frequency band appears in your database. Each map shows a single horizontal band at that frequency with a smooth power envelope varying in time. Because the Hilbert method extracts the signal envelope rather than a full TF plane, the maps look fundamentally different from a Morlet TF map — they show the band's amplitude fluctuating over time rather than a continuous frequency-by-time matrix.

> **Common mistake:** Applying the Hilbert transform without first bandpass-filtering the signal, or using a bandpass filter that is too wide. The Hilbert transform is mathematically valid only for narrowband signals. If you apply it to a broadband signal, or use a filter spanning several octaves, the resulting instantaneous amplitude is not a meaningful measure of any specific oscillation. The bandpass filtering step before Hilbert is mandatory, not optional.

> **Verify your work:** Confirm that a separate TF output file exists for each frequency band you defined. Open one and confirm that the time axis matches your epoch and the frequency axis shows only the single band you specified. If you are doing HFO analysis, confirm that your recording's sampling rate (visible in the file properties) meets the minimum requirement for your highest frequency band.

---

### Step 5: Process Single Trials to Preserve Induced Activity

**What you are doing:** Computing TF decomposition separately on each individual trial and then averaging the resulting power maps across trials — rather than averaging the time-domain signals first and then computing TF on the average.

**Why:** Induced oscillations — those that increase reliably in power after a stimulus but at a variable phase on each trial — cancel completely when you average time-domain signals. If you compute TF on the trial-averaged ERP, the average itself contains only phase-locked (evoked) components, and all induced activity is already gone before TF analysis begins. The correct order is: TF on each trial individually, then average the power maps. This preserves both evoked and induced components in the final averaged TF map.

The mathematical distinction is:

- **Correct for induced activity:** mean_trials(|TF_trial(t,f)|²) — average of per-trial power
- **Retains evoked only:** |mean_trials(TF_trial(t,f))|² — TF of the trial average

**Instructions:**
1. Ensure your database contains individual trial files (from Tutorial 15 epoching), not only the grand average.
2. Select all individual trial files as input to the TF process (Morlet or Hilbert, as appropriate).
3. Run the TF process with the parameters defined in Steps 1 or 4. Each trial produces its own `timefreq_*.mat` file.
4. After TF computation on all trials, average the resulting TF power maps:
   - _In Brainstorm:_ `Process menu > Average > Average files`
   - Select all per-trial timefreq files as input.
   - The output is a single averaged TF map reflecting both evoked and induced power.
5. Optional — to isolate the induced component only: compute TF on the trial-averaged ERP separately (this gives evoked TF power), then subtract it from the single-trial average TF power map using the difference process (see Tutorial 25).

**What you should see:** The averaged single-trial TF map contains more power in the gamma band (and at HFO frequencies if applicable) than the TF map of the trial average. Specifically, time-frequency regions that reflect induced activity — such as stimulus-related gamma bursts — will appear as warm-colored power increases in the single-trial average that are absent or much weaker in the TF map of the trial-averaged ERP.

> **Common mistake:** Running TF analysis on the trial-averaged ERP file and expecting to see gamma or HFO activity. This is the most common error in event-related spectral analysis. It will produce a TF map that looks plausible but is missing all induced components. For any oscillatory phenomenon that is not strictly phase-locked to the stimulus — including ictal gamma activity in epilepsy — single-trial TF averaging is the only correct approach.

> **Verify your work:** If you have enough trials, compute TF on the trial average and on the single-trial average and display both. The single-trial average should show visibly more power in the gamma band. If the two maps look identical, re-check whether you mistakenly ran TF on the same averaged file for both steps.

---

### Step 6: Apply TF Analysis to Scouts and Full Cortical Maps

**What you are doing:** Extending TF computation from individual EEG/MEG sensor channels to the source space, either as a TF map for each cortical scout (anatomically defined region of interest) or as a TF map at every vertex of the full cortical surface.

**Why:** Sensor-level TF maps tell you about oscillatory activity at electrodes, which each mix contributions from multiple brain regions. Source-level TF maps localize oscillatory activity to specific anatomical locations, enabling network-level spectral analysis. For example, a gamma burst visible on multiple temporal electrodes can be mapped to its likely cortical origin — the hippocampus, the fusiform gyrus, or the superior temporal sulcus — only after source reconstruction and scout-level TF analysis.

**Instructions:**

**For scout-level TF:**
1. Ensure you have source files and a set of defined scouts in Brainstorm (completed in Tutorial 23).
2. Select the scout time-series files (or source files from which scout time series can be extracted) as input to the TF process.
3. Run the Morlet or Hilbert TF process with your chosen parameters. Each scout produces one TF map.
4. The output is one `timefreq_*.mat` file per scout, containing the time-frequency representation of that anatomical region's activity.

**For full cortical map TF:**
1. Select the source time-series files for all cortical vertices as input.
2. Before running, activate storage optimization in the process options to reduce output file size. Full cortical TF maps can be extremely large — a cortical surface with 15,000 vertices, 1000 time points, and 100 frequency bins requires approximately 12 GB of storage per file at full resolution. Use frequency-band grouping and time downsampling unless millisecond precision at specific frequencies is essential.
3. For **unconstrained source models** (where each vertex has three orientation components), Brainstorm computes total power by summing power across the three orientation components:
   - _Parameter:_ Total power = |TF_x(t,f)|² + |TF_y(t,f)|² + |TF_z(t,f)|²
   - This orientation-invariant power measure is the correct quantity to use when source orientation is not known in advance.
4. Right-click resulting cortical TF map files and display them on the cortical surface to see the spatial distribution of oscillatory power.

**What you should see:** For scout-level TF, one TF display per scout opens, labeled with the scout's anatomical name. For full cortical maps, the TF power at a selected frequency can be displayed as a color map on the 3D cortical surface — brighter regions indicate stronger oscillatory power at that frequency band.

> **Common mistake:** Computing full cortical TF maps without enabling storage optimization. The resulting files may be too large to store or load, and Brainstorm may become unresponsive. For any full-cortex TF computation, always check your storage options first and use frequency-band grouping rather than continuous TF unless you have a specific reason to need full resolution everywhere.

> **Verify your work:** For scout-level TF, confirm that one TF file appears per scout and that each can be displayed individually. For full cortical maps, confirm that the file appears in the database and that displaying it at a specific frequency shows a spatially varying color map on the cortical surface — uniform flat color would indicate a problem with the computation or display settings.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:
- [ ] At least one `timefreq_*.mat` file from Morlet wavelet decomposition, viewable as a TF map display in Brainstorm
- [ ] At least one `timefreq_*.mat` file from Hilbert transform analysis, showing per-band power envelopes
- [ ] A normalized TF map (ERS/ERD or spectrum normalization) with visually balanced power across frequencies
- [ ] A single-trial averaged TF power map (computed by averaging per-trial TF outputs, not by computing TF on the trial average)
- [ ] At least one scout-level or full-cortical TF map from source-space TF analysis

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency) and compare step-by-step. The most common global mistake in this tutorial is computing TF on the trial-averaged ERP instead of on individual trials, which silently discards all induced oscillatory activity and produces a result that looks plausible but is scientifically incorrect.

---

## How This Connects to Epilepsy Research

Time-frequency analysis is the primary computational method for characterizing the spectral structure of epileptic activity at every stage of pre-surgical evaluation. In Phase I (non-invasive), MEG source-level TF maps can reveal interictal gamma-band power increases over specific cortical regions, providing a spatial hypothesis for electrode implantation in patients with non-lesional MRI. In Phase II (invasive SEEG/ECoG), Morlet wavelet TF maps of ictal recordings reveal the characteristic progression of low-amplitude fast activity (often 60–120 Hz) at seizure onset that is the primary spectral signature of the seizure onset zone — a feature that is invisible in the raw voltage trace but immediately apparent in the TF display. The Hilbert transform method enables high-frequency oscillation (HFO) detection in ripple (80–250 Hz) and fast ripple (250–500 Hz) bands, which published research proposes as biomarkers of epileptogenic tissue; complete resection of high-HFO-rate cortex has been associated with better surgical outcomes in retrospective studies, though this relationship is investigational and not yet part of clinical guidelines. Importantly, the distinction between induced and evoked activity is not merely academic in epilepsy research: ictal gamma and HFO activity are largely non-phase-locked (induced) relative to seizure onset, meaning that any analysis that averages seizure recordings in the time domain before computing TF will systematically underestimate the spectral activity at the seizure onset zone. The normalization methods introduced here (ERS/ERD) also enable the cross-patient comparisons of spectral dynamics that are prerequisite for group-level research on drug-resistant epilepsy cohorts. All of these applications are investigational research uses and do not constitute medical advice; surgical planning requires full multidisciplinary team evaluation by qualified epileptologists and neurosurgeons.

## What Comes Next

Tutorial 25 — **Difference** builds on the TF power maps you created here by showing how to compute and display the difference between two TF maps (for example, the single-trial averaged TF map minus the TF map of the trial average, which isolates the induced component), enabling direct comparison of spectral responses between conditions or between patient groups.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 24 — Time-Frequency](https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency)_
