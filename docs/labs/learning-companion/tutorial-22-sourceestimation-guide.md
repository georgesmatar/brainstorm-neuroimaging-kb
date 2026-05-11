# Tutorial 22: Source Estimation — Practical Guide

> **Difficulty level:** Intermediate
> **Estimated time:** 90–120 minutes
> **Prerequisites:** Tutorial 20 (Head Model Computation), Tutorial 21 (Noise and Data Covariance Matrices), Tutorial 16 (Averaging), Tutorial 15 (Epoching)
> **Source:** [Brainstorm Tutorial 22 — Source Estimation](https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation)
> **Medical note:** This guide is for research and education only. Not medical advice.

---

## What You Will Accomplish

By the end of this tutorial you will have computed source maps from EEG/MEG sensor recordings and projected them onto a 3D cortical surface model. Specifically, you will produce imaging kernels using the minimum norm and LCMV beamformer algorithms, display time-varying source amplitude on the cortical surface, normalize those maps to a baseline z-score, analyze single-trial source time series, evaluate how well your source model fits the recorded data, and configure the key parameters that control regularization and algorithm behavior. The source files you create here are the mandatory input to every downstream analysis in Brainstorm — scout extraction, time-frequency analysis, and functional connectivity estimation.

## Why This Matters

The scalp EEG or MEG recording you see in the sensor display is a spatial mixture of thousands of brain generators blurred together by the skull and head geometry. Without source estimation you cannot answer the question that drives epilepsy research: *where in the brain is this signal coming from?* This tutorial implements the mathematical step — the electromagnetic inverse problem — that converts sensor waveforms into a spatial map of brain current. In the context of pre-surgical epilepsy evaluation, this step is what allows researchers to generate a non-invasive spatial hypothesis about the seizure onset zone that can guide the placement of intracranial SEEG electrodes in Phase II evaluation. It is the indispensable bridge between scalp recordings and brain-space analysis.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 20: Head model computation (provides the lead field matrix)
- [ ] Tutorial 21: Noise and data covariance matrices (provides the noise covariance file)
- [ ] Tutorial 16: Averaging (provides the averaged ERP/ERF file)
- [ ] Tutorial 15: Epoching (provides the single-trial epoch files)

**Key Terms** _(defined here so you do not need to stop and look them up)_

| Term | Plain-language definition |
|---|---|
| Inverse problem | The challenge of working backward from scalp measurements to figure out which brain generators produced them. It has no unique solution — constraints must be imposed. |
| Minimum norm imaging (MN) | A source estimation method that finds the brain current distribution with the smallest total power that is still consistent with the measured sensor data. |
| dSPM | Dynamical Statistical Parametric Mapping: minimum norm estimate divided by its expected noise level, producing a z-score-like map. Partially corrects for depth bias. |
| sLORETA | A minimum norm variant with spatial smoothness normalization. Theoretically produces zero localization error for a single point source in noise-free data. |
| LCMV beamformer | Linearly Constrained Minimum Variance: a data-adaptive spatial filter that passes activity from one target location while suppressing activity from all others. Requires a data covariance matrix. |
| Imaging kernel | The linear inverse operator stored as a matrix [Nsources x Nchannels] that transforms sensor data into source amplitudes. Stored once; applied on demand to any epoch. |
| Lead field matrix (L) | The [Nchannels x Nsources] matrix computed from the head model; each column describes how a unit dipole at one cortical vertex would appear at every sensor. |
| Constrained orientation | Source dipoles fixed perpendicular to the cortical surface normal, reducing unknowns by a factor of three. |
| Loose orientation | Source model that allows some tangential dipole components (values 0.1–0.6) while still biasing toward the surface normal. |
| Unconstrained orientation | Three orthogonal dipoles per source vertex; the displayed value is the vector norm sqrt(Sx²+Sy²+Sz²). Recommended for LCMV. |
| Current density map | Source output in pA-m units representing the raw L2-minimum norm estimate. |
| PNAI | Pseudo Neural Activity Index: the LCMV output measure, a unitless z-score equivalent of source power normalized by noise. |
| Depth bias | The tendency of minimum norm to favor superficial sources over deep sources of equal true amplitude, because superficial sources need less total energy to explain the data. |
| Tikhonov regularization | Adding a small multiple of the identity matrix (lambda × I) to the normal equations to stabilize the inversion of a near-singular matrix. |
| Source leakage | The spreading of estimated activity from one true source location onto neighboring vertices due to the mathematical properties of the inverse operator. |
| Sign flip | A correction applied when averaging source time series across a cortical region that contains vertices with opposing normal directions, preventing their contributions from cancelling. |
| MIP | Maximum Intensity Projection: a display mode showing the maximum source value along a projection axis when overlaid on an MRI slice. |

---

## Step-by-Step Instructions

---

### Step 1: Choose Your Source Estimation Approach

**What you are doing:** Selecting one of three inverse algorithms — minimum norm imaging, LCMV beamformer, or dipole modeling — and configuring the measure and orientation options.

**Why:** Each algorithm makes fundamentally different assumptions about how brain sources are distributed. Choosing the wrong algorithm for your data type or research question can displace the apparent generator location by centimeters. In epilepsy research, this choice directly shapes which regions appear to be the seizure onset zone.

**Instructions:**

1. In the Brainstorm database panel, right-click the averaged response file you created in Tutorial 16.
2. Select `Compute sources [2018]` from the context menu. The source estimation dialog opens.
3. Select your algorithm. For this tutorial, start with **Minimum norm imaging**.
   - _Parameter:_ Set **Measure** to `dSPM` — this produces z-score normalized maps that are more interpretable than raw current density and partially corrects for depth bias.
   - _Parameter:_ Set **Orientation** to `Constrained: Normal to cortex` — this is the fastest and most common option for cortical surface models, fixing each dipole perpendicular to the local surface normal.
4. Note the algorithm options:
   - **Minimum norm / dSPM / sLORETA:** Best for unknown or distributed generators, including interictal epileptiform discharge (IED) mapping in MRI-negative epilepsy or focal cortical dysplasia.
   - **LCMV beamformer:** Best for oscillatory signals (gamma band, HFOs); requires a data covariance matrix computed in Tutorial 21. Use unconstrained orientation with LCMV (see Step 8).
   - **Dipole modeling:** Assumes a single point source; not appropriate when multiple generators are simultaneously active.
5. Do not click Run yet — proceed to Step 2 to configure the output mode first.

**What you should see:** The source estimation dialog showing three algorithm tabs (Minimum norm, LCMV beamformer, Dipole modeling), with Measure and Orientation dropdowns available for the selected algorithm.

> **Common mistake:** Selecting LCMV beamformer without first computing a data covariance matrix in Tutorial 21. LCMV cannot run without a data covariance file. If you skipped Tutorial 21, Brainstorm will either fail or fall back to a less optimal behavior. Also avoid applying plain minimum norm (current density map, not dSPM) to ictal data expecting it to localize the seizure onset zone — during a seizure, many distributed generators are simultaneously active, violating the sparsity assumption of MN.

> ✓ **Verify your work:** Confirm that the dialog shows the correct subject's head model and noise covariance file in the associated file fields. If either field is empty or shows the wrong file, close the dialog and verify that Tutorial 20 and Tutorial 21 were completed for this subject.

---

### Step 2: Compute Sources for an Averaged Response

**What you are doing:** Running the inverse algorithm on the averaged ERP/ERF file to produce a source map across the full cortical surface.

**Why:** The averaged response has much higher signal-to-noise ratio than any single trial (SNR improves as the square root of the number of averaged trials). Applying the inverse to the average gives the clearest possible view of where the consistent, stimulus-locked neural activity is located. This is the standard starting point before moving to single-trial analysis.

**Instructions:**

1. In the source estimation dialog from Step 1, locate the **Output mode** option.
2. Set **Output mode** to `Kernel only` — this is strongly preferred.
   - _Why kernel only?_ The imaging kernel [Nsources × Nchannels] is stored once. Source time courses are computed on the fly by multiplying the kernel by the data. For full results at 15,000 sources × 361 time samples, each file occupies approximately 45 MB. With kernel-only storage, the file is roughly 50 times smaller, and the same kernel can be applied to any number of single-trial epochs without recomputation.
3. Click **Run** (or the equivalent button in your Brainstorm version).
4. Wait for computation to complete. For constrained orientation the kernel has dimensions [Nvertices × Nchannels]; for unconstrained/loose it is [3×Nvertices × Nchannels].

**What you should see:** A new file appears in your subject's database entry under the averaged response, labelled with the algorithm name (e.g., `MN: dSPM(avg)` or similar). The file icon differs from raw recording files.

> **Common mistake:** Selecting `Full results` for large datasets. For a study with 20 subjects and 5 conditions, full results mode generates approximately 4.5 GB before any group analysis. Use kernel-only unless you have a specific reason to store the full source matrix (for example, if interactive visualization overhead becomes prohibitive during exploration of many files simultaneously).

> ✓ **Verify your work:** Right-click the new source file and select `File > View file contents`. Confirm that the file contains an `ImagingKernel` field (not `ImageGridAmp`). The kernel dimensions should be [Nvertices × Nchannels] for constrained orientation. If you see `ImageGridAmp`, you ran in full results mode.

---

### Step 3: Display Source Maps on the Cortical Surface

**What you are doing:** Visualizing the computed source amplitude values as a color overlay on the 3D cortical surface mesh, and adjusting threshold and smoothing parameters to produce an interpretable display.

**Why:** A table of 15,000 numbers is not interpretable. Projecting source amplitudes onto the anatomical cortical surface reveals which brain regions are active at each moment in time and allows you to evaluate whether the reconstruction is anatomically plausible.

**Instructions:**

1. Right-click the source file you computed in Step 2.
2. Select `Cortical activations > Display on cortex`. A 3D surface window opens with a color-coded source amplitude overlay.
3. Use the time slider at the bottom of the figure to move through time and observe how the activation pattern changes.
4. Adjust the display parameters:
   - _Parameter:_ **Amplitude threshold** (percentage of maximum) — set this to hide sources below a fraction of the peak value. A threshold of about 30–50% of maximum is a reasonable starting point. Too low produces a noisy "salt-and-pepper" appearance across the whole cortex (because the minimum norm solution assigns non-zero amplitude to every vertex). Too high hides genuine moderate-amplitude activations.
   - _Parameter:_ **Min size** — removes isolated patches smaller than a specified cluster size. A single-vertex activated patch is likely noise, not a real generator.
   - _Parameter:_ **Smooth** — applies spatial smoothing (Gaussian kernel, size in millimeters of geodesic surface distance) to improve visual clarity. Note that smoothing applied at this stage also widens the apparent source extent; if you later use these source files for connectivity analysis, document whether smoothing was applied.
   - _Parameter:_ **Transparency** — adjusts the opacity of the overlay for combined anatomy-source viewing.
5. To view the source map overlaid directly on MRI slices, right-click the source file and select `Cortical activations > Display on MRI (MRI Viewer)` or `Display on MRI (3D)`.
6. To generate a snapshot across all time points, use `Snapshot > Time contact sheet: Figure` or `Snapshot > Movie (time): All figures`.

**What you should see:** A 3D brain surface with colored patches indicating source amplitude, changing as you move the time slider. The colored regions should be spatially contiguous (not randomly scattered single vertices), and their anatomical location should be consistent with the known generators of the stimulus type used (for example, auditory stimuli should produce bilateral superior temporal activity around 100 ms post-stimulus).

> **Common mistake:** Interpreting disconnected colored patches as distinct independent brain activations. The absolute spatial resolution of MEG source estimation is approximately 5–10 mm; EEG resolution is worse due to skull conductivity smearing. Two patches within this distance cannot be resolved as separate generators. Also do not interpret the spatial extent of an activation blob as the true areal extent of neural activation — the minimum norm point-spread function is typically 10–20 mm FWHM, and spatial smoothing adds to this.

> ✓ **Verify your work:** At the expected peak latency of your stimulus response (for example, ~100 ms for an auditory N100), confirm that the source map shows a peak in the anatomically expected region (superior temporal gyrus / Heschl's gyrus for auditory stimuli). If the peak appears in a completely unexpected location (e.g., occipital cortex for an auditory stimulus), revisit the co-registration, channel file, and head model from earlier tutorials.

---

### Step 4: Standardize Source Maps with Baseline Normalization

**What you are doing:** Applying Z-score normalization to the source maps using a pre-stimulus baseline interval, so that each vertex's amplitude is expressed in units of standard deviations above or below its own baseline level.

**Why:** Raw current density values in pA-m are not directly comparable across subjects (they vary with electrode impedance, recording gain, and head model quality). Z-score normalization puts every subject on a common scale, enabling group-level analysis, inter-patient comparisons in epilepsy cohort studies, and statistical inference. Without this step, averaging source maps across subjects mixes subjects with very different raw amplitudes.

**Instructions:**

1. In the Brainstorm Process panel, select your source file (or files if processing a group).
2. Navigate to `Process > Standardize > Baseline normalization`.
3. Configure the normalization parameters:
   - _Parameter:_ **Baseline interval** — set to `[-100, -1.7] ms` (or your pre-stimulus window). This should be a period free of evoked activity and, critically for epilepsy data, free of interictal spikes or other pathological signals.
   - _Parameter:_ **Normalization type** — select `Z-score`. This computes Z(v,t) = (A(v,t) − mean_baseline(v)) / std_baseline(v) at each vertex v and time point t.
   - _Parameter:_ **Use absolute values** — leave unchecked if you want to preserve the sign of the source amplitude (relevant for constrained orientation maps).
4. Run the process. New source files with Z-score values replace the raw current density amplitudes.

**Important note on dSPM and averaging order:** If you are using dSPM maps, the correct workflow for group analysis is: (1) average current density maps across trials first, then (2) apply normalization to the result — or apply dSPM to the trial average and then apply the sqrt(N) correction via `Process > Sources > Scale averaged dSPM`. Do not average dSPM maps directly across trials and treat the result as equivalent to dSPM applied to the averaged data. These are mathematically different operations with different noise properties.

**What you should see:** New source files appear in the database labelled with the normalization type (e.g., `MN: dSPM(avg) | Z-score`). When displayed on the cortex, the color scale is now in z-score units rather than pA-m, and baseline periods should appear near zero.

> **Common mistake:** Using a baseline window that contains interictal spikes or other pathological activity. If the baseline standard deviation is inflated by epileptiform discharges, the z-score of subsequent activity will be suppressed, making real activations appear weaker than they are. In patients with continuous spike-wave activity or very frequent IEDs, finding a clean baseline window may require careful inspection and may be impossible in some recording segments.

> ✓ **Verify your work:** Display the normalized source map and move the time slider to the baseline interval. Vertex values in the baseline should fluctuate around zero. If the baseline shows large systematic z-scores (values well above 2 in magnitude) across widespread cortex, the baseline window likely contains pathological activity and must be redefined.

---

### Step 5: Compute Sources for Single Trials and Average in Source Space

**What you are doing:** Applying the pre-computed imaging kernel separately to each single-trial epoch, then averaging the resulting source time series in source space.

**Why:** Averaging in sensor space before applying the kernel (what Step 2 did) and applying the kernel to each trial then averaging are mathematically identical for simple arithmetic averaging. But computing per-trial source time series first preserves trial-to-trial variability in source amplitude and phase — information that is completely erased by sensor-space averaging. Per-trial source time series are the required input for induced oscillation analysis, functional connectivity measures (coherence, PLV, Granger causality), and trial-by-trial variability studies. If you only ever work with the averaged source file, you lose the ability to characterize the network dynamics of epileptic activity.

**Instructions:**

1. In the Brainstorm database, select all your single-trial epoch files (from Tutorial 15).
2. In the Process panel, navigate to `Process > Sources` — confirm that the imaging kernel computed in Step 2 is available and linked to these trials (it should be automatically inherited from the same subject/condition).
3. Apply the imaging kernel to the single trials. Brainstorm handles this through the kernel-only storage: the source time course for each trial is computed as source(t) = ImagingKernel × data(t) on the fly.
4. To average the resulting source files in source space, navigate to `Process > Average > Average files`.
   - _Parameter:_ **Average type** — set to `By trial group (subject average)`.
   - _Parameter:_ **Average function** — set to `Arithmetic average`.
   - _Parameter:_ **Weighted average** — set to `true` to weight by the number of valid trials per condition.
5. Run the process.

**What you should see:** Per-trial source files appear in the database (one per epoch), plus an averaged source file computed from those per-trial source estimates. The averaged result should be numerically identical to the averaged source file computed in Step 2 (because kernel application and averaging commute for arithmetic means). If the values differ substantially, check whether different regularization settings were used.

> **Common mistake:** Computing time-frequency decompositions or connectivity measures on the averaged source map instead of single trials. The averaged source map represents only the evoked (phase-locked) component. Induced oscillations — neural activity that occurs on every trial but at variable phase relative to the stimulus — are completely eliminated by averaging. Connectivity measures computed from an averaged source map are correlating deterministic templates, not neural coupling.

> ✓ **Verify your work:** Compare the single-trial average source file (computed in this step) to the averaged source file computed in Step 2. Display both on the cortex at the same time point and confirm they show the same spatial pattern and similar amplitude values. Small numerical differences are expected from rounding; large differences indicate a configuration mismatch.

---

### Step 6: Evaluate Source Model Quality

**What you are doing:** Simulating scalp recordings from your estimated source maps and computing the residual — the difference between the original recorded data and what the source model predicts the sensors would have measured.

**Why:** The inverse problem is ill-posed: many source configurations can fit the same scalp data. A good residual analysis is not proof of correct localization, but a large residual (poor goodness of fit) is clear evidence that the source model is *not* capturing the recorded activity — which means your source maps should not be trusted. In epilepsy patients who may have skull defects, post-surgical anatomy, or deep generators not represented in a cortical surface model, residual evaluation is especially important.

**Instructions:**

1. Right-click the source file computed in Step 2.
2. Select `Model evaluation > Simulate recordings`. Brainstorm projects the source estimates back through the lead field: simulated_data = L × source_estimates.
3. The residual is computed as: residual = original_data − simulated_data.
4. Examine the residual recording alongside the original. A good fit means the residual should look like noise — no structured peaks or consistent topographies at the latencies where the original had clear evoked responses.
5. To view the source file's processing history and confirm which head model and covariance files were used, right-click the source file and select `File > View file history`.

**Goodness-of-fit reference:** GoF = 1 − (||residual||² / ||original data||²). Values below 80–85% indicate the model is missing a substantial portion of the recorded activity. Note that GoF thresholds are not formally standardized; 80–85% is a commonly cited informal guideline. [EXPERT NOTE: No validated universal cutoff exists — use as a relative diagnostic tool, not an absolute pass/fail criterion.]

**What you should see:** A simulated recording file appears in the database alongside the original. When both are displayed, the simulated version should closely match the original at evoked response peaks, with the residual showing low-amplitude, unstructured noise.

> **Common mistake:** Evaluating model fit only on the averaged response and concluding the model is adequate for single-trial analysis. The averaged response suppresses noise but also suppresses trial-to-trial variability. A model that fits the average well may perform poorly on individual trials with different source configurations. Additionally, a perfect fit to an auditory evoked response does not validate the model for ictal data — auditory cortex generators are superficial and well-captured by standard head models, whereas hippocampal ictal sources are deep and may produce large residuals.

> ✓ **Verify your work:** At the peak latency of the evoked response, inspect the residual waveform at the electrode with the largest original amplitude. The residual at that electrode and latency should be substantially smaller (less than 20% of original amplitude for a high-SNR average). If the residual shows a clear peak at the same latency as the original response, the source model is systematically missing that generator.

---

### Step 7: Configure Advanced Minimum Norm Options

**What you are doing:** Setting the regularization strategy, SNR parameter, and output mode for the minimum norm inverse operator.

**Why:** The inverse problem is mathematically unstable without regularization. The noise covariance matrix estimated from finite data has small or near-zero eigenvalues; inverting it without regularization amplifies those components catastrophically, producing source maps dominated by numerical noise rather than signal. The regularization parameter controls the fundamental trade-off between faithfully fitting the data and producing a stable, interpretable source map.

**Instructions:**

1. Open the source estimation dialog again (right-click averaged response > `Compute sources [2018]`).
2. Select the **Minimum norm imaging** tab and locate the advanced options.
3. Configure regularization:
   - _Parameter:_ **Regularization method** — default is `Regularize noise covariance (L2 norm)`. This adds lambda × I to the whitened normal equations, imposing a floor on eigenvalues.
   - _Parameter:_ **Regularization value (lambda)** — default is `0.1`. This means eigenvalues smaller than 10% of the maximum are regularized, equivalent to assuming a maximum source SNR power of 10 (SNR amplitude ≈ 3.16).
   - _Parameter:_ **SNR (amplitude)** — default is `3`. This is not independently measured — it is a re-expression of the regularization parameter. SNR power = SNR amplitude² = 9. This default is consistent with the MNE-Python software default. For high-amplitude epileptic spikes (SNR much greater than 3), you may reduce lambda or increase SNR to get sharper maps; validate by checking residuals (Step 6). For noisy ictal recordings, use a lower SNR setting (e.g., 1–2).
   - Avoid `No covariance regularization` unless your noise covariance is guaranteed to be full rank. A rank-deficient noise covariance — which occurs when the number of samples used to estimate it is less than the number of channels, or when channels are linearly dependent — will produce a catastrophically unstable inverse.
   - `Ledoit-Wolf shrinkage` is theoretically optimal for small-sample covariance estimation but is labeled as under testing in Brainstorm. Use with caution. [UNCERTAIN: implementation status may change in newer Brainstorm versions]
4. Set **Output mode** to `Kernel only` (same reasoning as Step 2).
5. Click **Run**.

**What you should see:** A new source file appears with updated regularization settings noted in the file comment. The source maps should be stable — spatially smooth without obvious noise-driven patches at latencies outside the evoked response.

> **Common mistake:** Using `No covariance regularization` with a noise covariance matrix estimated from a short baseline. In epilepsy recordings where baseline-free periods are rare, the noise covariance may be estimated from only a few seconds of data, making it poorly conditioned. The result is source maps dominated by amplified noise channels rather than signal. Always use at least the default L2 regularization.

> ✓ **Verify your work:** Compute source maps with the default SNR=3 and then again with SNR=1. Display both on the cortex at the evoked response peak. The SNR=1 map (stronger regularization) should be spatially smoother and more diffuse; the SNR=3 map should show a more focal peak. If the two maps look essentially identical, the regularization is not having the expected effect — check that the noise covariance file is correctly assigned.

---

### Step 8: Configure and Run the LCMV Beamformer

**What you are doing:** Computing linearly constrained minimum variance spatial filters using the data covariance matrix to estimate source power across the cortex, producing a PNAI map.

**Why:** The LCMV beamformer uses the actual spatial statistics of your recordings (the data covariance) rather than only the noise covariance. This makes it particularly sensitive to oscillatory generators — gamma-band and high-frequency oscillatory activity associated with epileptic foci — that may be underdetected by minimum norm due to depth bias. The beamformer designs a separate spatial filter for each location, so it can in principle provide better spatial specificity than MN for spatially independent sources.

**Instructions:**

1. In the source estimation dialog, select the **LCMV beamformer** tab.
2. Verify that the data covariance file computed in Tutorial 21 appears in the associated file field. This is required — LCMV cannot run without a data covariance.
3. Configure LCMV parameters:
   - _Parameter:_ **Measure** — set to `PNAI` (Pseudo Neural Activity Index). This normalizes source power by the estimated noise power at the same location, producing a dimensionless z-score equivalent that compensates for depth-dependent noise amplification.
   - _Parameter:_ **Orientation** — set to `Unconstrained (recommended)`. For LCMV, fixing the dipole orientation to the surface normal can cause severe suppression artifacts if the actual source has a significant tangential component (which is common for generators in sulcal walls). Unconstrained orientation uses three components per vertex and takes the vector norm.
   - _Parameter:_ **Data covariance regularization** — use `Median eigenvalue (recommended)`. This stabilizes small eigenvalues of the data covariance matrix, which is particularly important when the data covariance is estimated from relatively short or non-stationary EEG segments.
4. Click **Run**.

**What you should see:** A new source file appears labelled as LCMV PNAI. When displayed on the cortex, the PNAI map shows regions with elevated power relative to the noise floor. The spatial pattern will differ from the minimum norm dSPM map — beamformer maps tend to show sharper, more focal peaks for spatially independent sources.

> **Common mistake:** Using constrained orientation for LCMV. The unit-gain constraint that defines the beamformer filter is orientation-specific. If the true source has a tangential component but the filter assumes a normal orientation, the filter will not achieve unit gain for the actual source, and the output power will be attenuated or spatially displaced. Always use unconstrained orientation for LCMV. A second critical mistake is applying LCMV to ictal data from patients with bilateral or widespread seizure onset: LCMV beamformers suppress correlated sources. If two regions are simultaneously active with correlated signals — as happens during ictal synchrony — the beamformer may suppress both and produce a spurious source at an intermediate location.

> ✓ **Verify your work:** Display the LCMV PNAI map on the cortex. Compare it spatially with the dSPM minimum norm map from Step 2 at the same time point. They will not be identical — that is expected, because they use different mathematical constraints. Confirm that the LCMV map does not show a uniform activation across all cortex (which would indicate regularization failure or a very poorly conditioned data covariance). If the map is uniformly colored, re-examine whether the data covariance was computed from enough time samples (at minimum, approximately 10–20 times the number of channels in terms of samples).

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:
- [ ] A minimum norm source file (kernel-only mode) linked to the averaged response — `ImagingKernel` field confirmed in file contents
- [ ] A Z-score normalized source file derived from the minimum norm result
- [ ] Per-trial source files with source time series for each single epoch
- [ ] An averaged source file computed in source space from the per-trial source files
- [ ] Simulated recordings and a residual evaluation confirming goodness of fit
- [ ] A minimum norm source file with explicitly configured regularization parameters (SNR, lambda)
- [ ] An LCMV beamformer PNAI source file with unconstrained orientation
- [ ] Visual confirmation: source amplitude displayed as a color overlay on the 3D cortical surface at the evoked response peak latency

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation) and compare step by step. The most common global issue is a missing or mismatched noise covariance file from Tutorial 21 — if the noise covariance is not correctly linked, the imaging kernel cannot be computed and source estimation will fail or produce nonsensical maps.

---

## How This Connects to Epilepsy Research

Source estimation is the methodological foundation of all non-invasive electromagnetic source imaging (ESI) in epilepsy. In Phase I pre-surgical evaluation, researchers apply the imaging kernel computed in this tutorial to averaged interictal epileptiform discharge (IED) waveforms to identify the irritative zone — the brain territory generating abnormal spikes between seizures. Studies report that ESI of IEDs shows concordance with the surgically confirmed seizure onset zone in approximately 60–80% of temporal lobe epilepsy patients, with lower concordance in extra-temporal cases. The algorithm matters: minimum norm depth bias can displace hippocampal or insular sources toward superficial cortex, making dSPM or sLORETA preferable to raw current density maps when deep limbic onset is suspected. LCMV beamforming is used in research to map gamma-band and high-frequency oscillatory activity, which are candidate biomarkers of the seizure onset zone, particularly in patients with infrequent or ambiguous scalp IEDs. The single-trial imaging kernel (Step 5) is the direct input to all subsequent connectivity tutorials: each IED or seizure is treated as a single trial, the kernel is applied sample-by-sample to generate source time series, and functional connectivity between brain regions is estimated from those time series to characterize the epileptic network. This network characterization is the basis of investigational research into surgery outcome prediction and drug-resistant epilepsy classification — neither of which is validated for individual clinical use.

**RESEARCH AND EDUCATION ONLY. Not medical advice. Consult qualified epileptologists and neurosurgeons for all clinical decisions. Outcome statistics cited here are from published research; individual results vary by center, syndrome, and patient selection.**

## What Comes Next

Tutorial 23 — **Scouts** builds on the imaging kernel and source files you created here by defining anatomical regions of interest (cortical parcels) on the surface, extracting representative source time series for each region, and applying sign-flip correction before any region-averaging. Scouts are the anatomical parcellation step that reduces 15,000 vertex-level source time series to a tractable number of region-level signals suitable for connectivity analysis.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 22 — Source Estimation](https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation)_
