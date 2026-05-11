---
agent: eeg-seeg-expert
source_tutorial: timefrequency
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 24 — Time-Frequency Analysis

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Signal Processing Context

Time-frequency (TF) analysis is one of the most consequential tools in clinical EEG and SEEG research because the brain communicates through oscillations that are neither stationary nor narrowband. A raw EEG or SEEG trace viewed in the time domain reveals slow waves, sharp transients, and occasional spikes, but almost nothing about the frequency-specific dynamics that carry physiologically and clinically meaningful information: theta rhythms during memory encoding, beta rebound after movement, gamma bursts at seizure onset, high-frequency oscillations (HFOs) in epileptogenic tissue.

The fundamental challenge this tutorial addresses is the time-frequency uncertainty principle (formally, the Heisenberg-Gabor limit): you cannot simultaneously achieve perfect time resolution and perfect frequency resolution. A pure Fourier transform gives perfect frequency resolution but zero time resolution. A sample-by-sample instantaneous measurement gives perfect time resolution but no frequency resolution. Every method — Morlet wavelets, Short-Time Fourier Transform (STFT), Hilbert transform on filtered bands — represents a different operating point on this tradeoff. Choosing correctly for your scientific question is the first critical decision.

For epilepsy SEEG specifically, this tutorial is the entry point to HFO detection, seizure onset zone characterization through gamma-band dynamics, and network-level ERS/ERD analysis. [EXPERT NOTE: The methods described here are used in published research on epileptogenic zone localization, but their clinical predictive validity for surgical planning remains investigational. See RESEARCH ONLY disclaimer above.]

---

## Step-by-Step Expert Notes

### Step 1: Compute Time-Frequency Decomposition Using Morlet Wavelets

**What is actually happening (signal perspective):**

The complex Morlet wavelet is a complex exponential (sinusoid) multiplied by a Gaussian envelope. Mathematically it is psi(t, f) = exp(2*pi*i*fc*t) * exp(-t^2 / (2*sigma_t^2)), where fc is the central frequency and sigma_t controls the temporal spread of the Gaussian window. Convolving the signal x(t) with this wavelet at a given frequency f produces a complex-valued time series whose modulus gives the instantaneous amplitude and whose squared modulus gives instantaneous power at that frequency. Doing this across a range of frequencies produces the full TF power matrix P(t, f) = |TF(t, f)|^2.

[EXPERT NOTE: The key physical insight is that the Gaussian envelope in time corresponds to a Gaussian envelope in frequency (Fourier transform of a Gaussian is a Gaussian). This means wavelet convolution is equivalent to bandpass filtering with a Gaussian-shaped frequency response at each scale. The width of that Gaussian in frequency — the bandwidth — is inversely proportional to the temporal width of the wavelet. This is why you cannot have narrow bandwidth (good frequency resolution) and narrow temporal window (good time resolution) simultaneously.]

The parameter FWHM_tc (full width at half maximum of the Gaussian envelope in the time domain at a reference frequency fc) controls the time-frequency resolution tradeoff globally. A larger FWHM_tc gives better frequency resolution but worse time resolution. At any given frequency f, the effective temporal resolution scales as FWHM_tc * fc / f: the wavelet is stretched in time at lower frequencies, yielding coarser time resolution but finer frequency resolution. This is the natural multi-resolution property of wavelets that makes them well-suited to neural signals, which simultaneously contain slow delta oscillations (requiring frequency precision) and fast gamma events (requiring temporal precision).

**Common mistakes:**

1. Computing TF on the trial-averaged ERP and expecting to see induced gamma: this eliminates all activity that is not phase-locked to the stimulus. For non-phase-locked (induced) oscillations, TF must be computed on individual trials and then the power maps averaged. This is the single most common error in event-related spectral analysis (see Step 5).

2. Choosing frequency spacing without considering the analysis goal. Linear spacing wastes resolution at high frequencies and undersamples low frequencies. Logarithmic spacing provides equal resolution per octave, which matches the approximate frequency organization of neural oscillations. Grouped frequency bands (delta, theta, alpha, beta, gamma) are appropriate when band-specific power values are the endpoint and storage is a constraint.

3. Applying Morlet wavelets at frequencies where the wavelet is too wide relative to the epoch. At 1 Hz with a FWHM_tc of 3 seconds, the temporal extent of the wavelet is several seconds. If epochs are only 2 seconds long, the entire epoch is edge-contaminated at 1 Hz. Always verify that the epoch is long enough to accommodate the wavelet at the lowest frequency of interest.

**SEEG-specific notes:**

SEEG recordings from depth electrodes have substantially better signal-to-noise ratio than scalp EEG for high-frequency content because the electrode is directly in or adjacent to neural tissue. The 1/f power law is steeper for scalp EEG (more heavily dominated by low-frequency components) because high-frequency signals are attenuated by the volume-conducting skull and scalp. In SEEG, the raw TF map will already show more visible high-frequency energy before normalization, which can make the 1/f compensation appear less dramatic. However, ripple (80-250 Hz) and fast ripple (250-500 Hz) bands still require careful normalization because the power at these frequencies remains orders of magnitude lower than at 1-10 Hz even in depth recordings.

Importantly, SEEG depth electrodes with platinum-iridium contacts have a flatter electrode impedance-frequency characteristic than scalp EEG electrodes, which means the frequency response extends further into the HFO range without the steep roll-off seen with gel-based scalp electrodes.

**Epilepsy connection:**

Morlet wavelet TF analysis is the most widely used method for characterizing ictal onset dynamics. The stereotyped progression from low-amplitude fast activity (often 60-120 Hz) at seizure onset — visible only in the TF representation — through evolving theta and delta rhythms during propagation, to post-ictal suppression, is a key signature used in research to identify the seizure onset zone (SOZ). [EXPERT NOTE: The relationship between the electrographic seizure onset zone and the surgical resection zone is complex and studied extensively in the literature, but TF characterization of seizure onset is a major research methodology.]

**Parameter tradeoffs:**

- Increasing FWHM_tc: better frequency resolution, poorer time resolution, larger edge effects, better low-SNR performance.
- Decreasing FWHM_tc: better time resolution, poorer frequency resolution, smaller edge effects, may miss closely spaced spectral peaks.
- Logarithmic vs. linear frequency spacing: logarithmic is strongly preferred for broadband analysis covering delta through gamma; linear is appropriate for narrow-band analysis (e.g., analyzing only the beta band).
- Power vs. Magnitude vs. None: Power (squared amplitude) is appropriate when variance explained is the quantity of interest. Magnitude (amplitude) is appropriate for connectivity analysis using amplitude coupling. None (complex coefficients) is needed for phase-based analyses (inter-trial coherence, phase synchrony) — see Tutorial 24 connectivity extensions.

---

### Step 2: Understand and Manage Edge Effects

**What is actually happening (signal perspective):**

When a finite-length signal is convolved with a wavelet, the edges of the signal must be padded (typically with zeros) to allow the convolution to proceed. This zero-padding is mathematically equivalent to assuming the signal had zero amplitude before and after the recorded segment. For a Gaussian-windowed wavelet, the influence zone of the zero-padding extends inward from each edge by approximately half the temporal width of the Gaussian at the frequency being analyzed. Specifically, the edge effect duration in seconds is:

FWHM_t(f) = FWHM_tc * fc / f / 2

At a low frequency of 1 Hz, if FWHM_tc = 3 s and fc = 1 Hz, the edge contamination zone extends 1.5 seconds inward from each edge. For an epoch of 3 seconds total length, the entire epoch is contaminated at this frequency. At 40 Hz, the contamination zone shrinks to about 37.5 milliseconds — negligible for most applications.

The practical implication is that epochs must be extended beyond the actual analysis window. If you want a clean TF analysis from 0 to 1 second, the epoch must begin well before 0 seconds and end well after 1 second, with the extension determined by the edge effect formula at your lowest frequency of interest.

[EXPERT NOTE: Some implementations use mirror padding (reflecting the signal at the edges) rather than zero padding, which substantially reduces edge artifacts because the signal is continuous at the boundary. Brainstorm uses zero padding and provides the TFmask field to flag affected points. Mirror padding is available in other toolboxes and may be worth considering when the lowest frequency of interest makes edge effects extend deep into the analysis window.]

**Common mistakes:**

1. Placing the baseline window too close to the epoch edge. If the edge effect at your lowest frequency extends 500 ms from the edge, any baseline window in that zone will have artificially suppressed power at low frequencies, corrupting the ERS/ERD normalization. The TFmask field in Brainstorm's timefreq files explicitly marks which time-frequency points are affected — users should verify their baseline window falls entirely within the unmasked region.

2. Ignoring edge effects entirely and reporting TF results that include edge-contaminated time points. In seizure analysis, this can produce a false apparent power suppression at the very beginning of the epoch, mimicking pre-ictal suppression of oscillations.

3. Computing TF with epochs that were trimmed to the exact analysis window of interest. Always acquire and retain an extended epoch.

**SEEG-specific notes:**

In SEEG ictal recordings, the recording epoch is typically defined around the seizure. The early pre-ictal period (before the first electrographic change) is often used as baseline. If the epoch begins only a few seconds before seizure onset, the edge effects at low frequencies (delta, theta) can contaminate the critical pre-ictal baseline period. Standard practice in SEEG ictal TF analysis is to include at least 30-60 seconds of pre-ictal recording and to verify the TFmask coverage at all frequencies of interest before selecting the baseline window.

**Epilepsy connection:**

Pre-ictal high-frequency activity is an active area of research. Some SEEG studies report HFO rate changes in the minutes before seizure onset as a potential biomarker of impending ictus. Edge effects at HFO frequencies (80-500 Hz) are small — the contamination zone at 80 Hz is less than 20 ms — so edge effects are not a practical concern for HFO analysis. However, for theta-band (4-8 Hz) and alpha-band (8-13 Hz) pre-ictal dynamics, edge effects can be significant and should be explicitly managed.

**Parameter tradeoffs:**

The only parameter that directly controls edge effect duration is FWHM_tc (through the formula above). Reducing FWHM_tc reduces edge effects but worsens frequency resolution. There is no free parameter that eliminates edge effects entirely; the tradeoff is fundamental. Extending the epoch is the correct solution.

---

### Step 3: Normalize Time-Frequency Maps

**What is actually happening (signal perspective):**

Raw neural power spectra follow a 1/f (pink noise) distribution: power falls approximately as 1/f^alpha where alpha is typically 1-2 for EEG and SEEG. This means delta-band power (~1-4 Hz) is typically 100-1000 times larger than gamma-band power (30-100 Hz), and HFO power (80-500 Hz) is many orders of magnitude smaller still. On an unscaled TF map, the high-frequency content is invisible because the color scale is dominated by the low-frequency power. Normalization addresses this in two distinct ways.

Spectrum normalization (1/f compensation) divides the power at each frequency by the mean power at that frequency computed over the entire recording segment. This flattens the spectrum so that all frequencies are displayed on a comparable scale. It is appropriate for visualization and for identifying relative power changes across the TF plane, but it loses information about absolute power differences between frequency bands.

Baseline normalization (ERS/ERD) expresses power at each time-frequency point as a percent change or Z-score relative to a pre-defined baseline window. This approach directly quantifies event-related changes: ERS/ERD = (P_active - P_baseline) / P_baseline * 100. Positive values indicate power increases (synchronization); negative values indicate power decreases (desynchronization). Z-score normalization, Z = (P_active - mean_baseline) / std_baseline, additionally accounts for the variability of baseline power and is more robust when baseline power is noisy.

[EXPERT NOTE: The choice between percent change and Z-score normalization has practical implications for group analyses. Percent change is more interpretable (a 50% increase is intuitive) but has a skewed distribution that violates the normality assumptions of parametric statistics. Z-score normalization produces approximately normally distributed values and is generally preferred when parametric group-level statistics are applied to TF maps.]

**Common mistakes:**

1. Selecting a baseline window that overlaps with edge-affected time points (see Step 2) or with peri-event neural activity. The baseline must represent truly resting-state activity at the frequency of interest.

2. Computing spectrum normalization (1/f) when ERS/ERD is the intended quantity. Spectrum normalization does not express changes relative to an explicit pre-event baseline; it is a display normalization, not an event-related normalization. The two serve different purposes.

3. Using a baseline contaminated by interictal epileptiform discharges in SEEG data. If the pre-event period contains spikes or HFOs, the baseline power estimate is inflated, making all subsequent activity appear reduced (artifactual ERD). In epilepsy recordings, baseline selection must include inspection for interictal activity.

**SEEG-specific notes:**

In continuous SEEG recordings from patients with frequent interictal discharges, finding a clean baseline period can be genuinely difficult. Some researchers use a baseline from a distant brain region (reference site known not to be in the epileptogenic network) or from a resting-state segment identified by manual inspection. Automatic IED (interictal epileptiform discharge) detection before TF analysis and exclusion of IED-containing segments from baseline computation is good practice but rarely done systematically.

**Epilepsy connection:**

ERS and ERD in the context of epilepsy have well-characterized signatures:

- Beta band ERD (13-30 Hz) preceding voluntary movement is used in motor mapping during pre-surgical evaluation. Loss of this ERD pattern in a cortical region can indicate motor cortex involvement and affect surgical planning. [RESEARCH ONLY — clinical surgical decisions require full neurological evaluation by qualified teams.]
- Gamma band ERS (30-100 Hz) is consistently reported at seizure onset zones and in propagation networks in iEEG studies [EXPERT NOTE: multiple publications support this association in research settings, but its clinical predictive value is still investigational].
- Post-ictal generalized EEG suppression appears as dramatic broadband ERD lasting tens of seconds following seizure termination.
- Drug effects on spectral power are measurable: benzodiazepines produce prominent beta band ERS (spindle enhancement); this can be seen in sedated SEEG recordings and should be factored into interpretation.

**Parameter tradeoffs:**

- Percent change vs. Z-score: percent change is more interpretable; Z-score is more statistically appropriate for group analysis.
- Baseline duration: longer baselines provide more stable estimates of mean and variance but increase the risk of including heterogeneous brain states. 500-1000 ms baselines are common for event-related paradigms; 10-30 second baselines are used for seizure analysis.
- Baseline location: immediately pre-stimulus for cognitive paradigms; long pre-ictal segment for seizure analysis.

---

### Step 4: Compute TF Using the Hilbert Transform

**What is actually happening (signal perspective):**

The Hilbert transform approach is conceptually different from wavelet convolution but achieves a related goal. The procedure is: (1) apply a bandpass filter to the signal to isolate a specific frequency band; (2) compute the analytic signal z(t) = x_filtered(t) + i * H{x_filtered(t)}, where H denotes the Hilbert transform; (3) compute instantaneous amplitude as |z(t)| and instantaneous power as |z(t)|^2.

The Hilbert transform of a narrowband signal produces its 90-degree phase-shifted version (the quadrature component). When combined with the original signal, this forms the analytic signal, which has no negative-frequency components. The instantaneous amplitude extracted from the analytic signal modulus represents the envelope of the filtered signal — how strong the oscillation at that frequency band is at each moment in time.

The critical distinction from wavelets is in frequency selectivity. The bandpass filter applied before the Hilbert transform can be designed with very sharp frequency cutoffs (the tutorial states 60 dB stop-band attenuation). This means the frequency band boundaries are precise and there is minimal spectral leakage between bands. In contrast, the Morlet wavelet has a Gaussian frequency profile with gradual roll-off; adjacent frequencies overlap. For analyses where strict frequency band isolation matters — for example, avoiding contamination of the gamma band by high-amplitude beta oscillations during a seizure — the Hilbert approach with a steep bandpass filter is preferable.

[EXPERT NOTE: The 60 dB stop-band attenuation mentioned in the tutorial corresponds to the filter suppressing out-of-band signals by a factor of 1000 in amplitude. This is achieved by a high-order FIR or IIR filter. The price is filter delay (group delay), which is substantial for high-order FIR filters at low frequencies. Zero-phase filtering (forward-backward application) eliminates the delay but doubles the effective filter order and requires the entire signal to be available — not applicable to real-time or online processing.]

**Common mistakes:**

1. Applying the Hilbert transform to a broadband signal (before bandpass filtering). The Hilbert transform of a broadband signal does not yield a meaningful instantaneous amplitude — the narrow-band assumption is violated. The filtering step is mandatory.

2. Using the Hilbert method with a wide bandpass filter and expecting the instantaneous frequency estimate to be stable. Instantaneous frequency (computed from the derivative of the instantaneous phase) is only meaningful for narrowband signals. Wide-band filtering produces highly variable instantaneous frequency values that are physiologically uninterpretable.

3. Applying high-order filters to short epochs. A 4th-order IIR filter at 80 Hz may have negligible edge effects, but a high-order FIR designed for 60 dB attenuation at 80 Hz could have an impulse response extending dozens of milliseconds, contaminating the beginning and end of short epochs.

**SEEG-specific notes:**

For HFO detection in SEEG, the Hilbert approach is arguably more appropriate than Morlet wavelets because: (a) the frequency boundaries of ripple (80-250 Hz) and fast ripple (250-500 Hz) sub-bands need to be precise to avoid misclassification; (b) HFO detection algorithms based on envelope thresholding work directly with the instantaneous amplitude output of the Hilbert method; (c) the narrow-band assumption is more valid for HFOs than for broadband gamma, since individual HFO events are relatively narrowband transients.

[EXPERT NOTE: The sampling rate requirement for HFO analysis deserves explicit emphasis. Ripple analysis (80-250 Hz) requires a minimum sampling rate of 500 Hz (Nyquist criterion), with 1000-2000 Hz recommended to avoid aliasing of high-amplitude low-frequency signals into the ripple band. Fast ripple analysis (250-500 Hz) requires at minimum 1000 Hz, with 2000-4000 Hz recommended in practice. Many legacy SEEG systems recorded at 256 or 512 Hz, which is inadequate for fast ripple analysis. Always verify sampling rate before any HFO analysis.]

**Epilepsy connection:**

[RESEARCH AND EDUCATION ONLY — HFO analysis for surgical planning is investigational]

HFO detection using the Hilbert envelope is an active research area with the following workflow: (1) bandpass filter SEEG to ripple (80-250 Hz) or fast ripple (250-500 Hz) band; (2) compute Hilbert envelope; (3) threshold the envelope at a multiple of the baseline RMS (typically 3-5 SD above mean); (4) apply duration and oscillation count criteria to distinguish true HFOs from artifacts; (5) compute HFO rates per electrode contact per minute; (6) map rates across the electrode implantation scheme to identify high-rate contacts.

High-rate contacts that localize to the eventual resection zone in patients who achieve seizure freedom are considered to be biomarkers of the epileptogenic zone in research. [CITATION NEEDED: Staba et al., Engel et al., and multiple subsequent groups have published on this relationship, but no specific study is cited in the tutorial source.]

A critical practical problem is muscle artifact at SEEG contacts near the skull base (temporal, frontal) which produces high-amplitude broadband noise in the HFO frequency range. The Hilbert envelope will detect these as apparent HFOs unless explicit artifact rejection is applied. Rejection criteria include: (a) examining the raw waveform to confirm oscillatory morphology; (b) checking for simultaneous events on distant, non-anatomically connected channels (suggests artifact); (c) examining the power spectrum of the candidate event for a narrowband peak vs. broadband noise.

**Parameter tradeoffs:**

- Filter order (steepness): higher order = sharper cutoff = less spectral leakage between bands but longer impulse response, more edge contamination, greater computational cost.
- Bandpass bandwidth: narrower bands give more specific frequency information but require longer signals to contain enough oscillation cycles. For ripple detection (80-250 Hz), the 170 Hz bandwidth is wide enough to contain at least one full oscillation cycle in a 6 ms window.
- Envelope smoothing: many HFO detection algorithms smooth the Hilbert envelope with a short moving average before thresholding to reduce false detections from noise spikes.

---

### Step 5: Process Single Trials for Induced Activity

**What is actually happening (signal perspective):**

This step addresses a fundamental conceptual distinction in neural electrophysiology. Stimulus-related brain responses can be divided into two categories based on their phase relationship with the stimulus across trials:

Evoked (phase-locked) activity: the response appears at a consistent latency and with a consistent polarity on every trial. When multiple trials are averaged in the time domain, the evoked response accumulates (amplitude grows with the number of trials) while random noise cancels (amplitude shrinks as 1/sqrt(N)). The classical ERP/ERF is entirely composed of evoked activity. TF analysis of the trial-averaged signal captures only evoked oscillations.

Induced (non-phase-locked) activity: oscillations that are reliably modulated by the stimulus in power but whose phase varies randomly across trials. When trial-averaged, these cancel out completely and are invisible. The only way to detect them is to compute TF power on individual trials and then average the power maps: Average TF power = mean_trials(|TF_trial(t,f)|^2). The difference between this and |mean_trials(TF_trial(t,f))|^2 (TF of the trial average) captures the induced component exclusively.

[EXPERT NOTE: Total TF power = Evoked TF power + Induced TF power. Evoked TF power = |mean_trials(TF_trial(t,f))|^2. Induced TF power = mean_trials(|TF_trial(t,f)|^2) - |mean_trials(TF_trial(t,f))|^2. This decomposition is theoretically exact in the limit of many trials. In practice, with finite trial counts, there is some contamination of the induced estimate by evoked activity, particularly at short latencies where the evoked response is large.]

**Common mistakes:**

1. The most common error: computing wavelet TF on the trial-averaged ERP and expecting to see gamma-band activity. The averaged ERP retains only evoked (phase-locked) activity. Stimulus-induced gamma, which is typically 30-80 Hz and begins 100-300 ms post-stimulus, is almost entirely non-phase-locked and is completely absent in TF maps of the trial average.

2. Confusing total induced power with the isolated induced component. Simply averaging single-trial TF power maps gives total power (evoked + induced). To isolate the induced component, the evoked component must be subtracted as described above.

3. Applying single-trial TF averaging when the number of trials is insufficient. Single-trial TF maps are noisy; the SNR improvement from averaging scales as sqrt(N) for the power estimate. With fewer than 20-30 trials, single-trial TF averages will be noisy. Sufficient trial counts are needed, especially for high-frequency bands where SNR is lower.

**SEEG-specific notes:**

In SEEG seizure recordings, the concept of "trials" maps to repeated seizures (if multiple are recorded from the same patient with the same electrode implantation). Averaging TF maps across multiple seizures from the same patient produces more stable estimates of the stereotyped ictal spectral dynamics and can reveal subtle frequency-band progressions that are obscured in single-seizure analyses.

For interictal spike analysis, spikes are treated as events and TF maps can be computed around each spike (spike-triggered TF analysis). The non-phase-locked gamma activity associated with spikes — often representing co-occurring HFO events — is only visible in the single-trial TF average, not in the TF of the spike-triggered average.

**Epilepsy connection:**

Ictal gamma activity (30-100 Hz) is now recognized as a reliable marker of the seizure onset zone in SEEG recordings, and it is predominantly induced (non-phase-locked) relative to seizure onset. Computing TF on the single seizure is fine for individual characterization, but comparing across patients or seizures requires careful alignment and the understanding that the "trial" for each seizure is a single observation.

Interictal induced gamma co-occurring with spikes has been studied as a potential marker of the irritative zone. [CITATION NEEDED: relevant published studies exist but are not cited in the source tutorial.]

**Parameter tradeoffs:**

- Number of trials: more trials = better SNR for induced component = larger storage requirement. There is no universally correct trial count; it depends on the signal amplitude and frequency band.
- Single-trial vs. averaged: single-trial analysis can reveal trial-to-trial variability in spectral dynamics (useful for studying seizure evolution or cognitive variability) but requires subsequent statistical analysis rather than visual inspection.

---

### Step 6: Apply TF Analysis to Scouts and Full Cortical Maps

**What is actually happening (signal perspective):**

Steps 1-5 describe TF analysis at the sensor level (EEG/MEG channels or SEEG contacts). This step extends TF computation to the source space, either as ROI-based analysis (scouts) or as full cortical surface maps. Source-level TF analysis offers a major advantage: it separates overlapping sensor-level signals that originate from different brain regions (the unmixing achieved by source estimation), enabling spatially resolved spectral analysis of specific anatomical structures.

For scout-based analysis, the representative time series for each ROI (computed during the Scouts step, Tutorial 23) is treated exactly like a sensor-level signal: Morlet convolution or Hilbert envelope is applied to produce a TF map for each scout. This is computationally efficient and produces a manageable number of TF maps (one per scout).

For full cortical maps, TF is computed at every vertex on the cortical surface. With tens of thousands of vertices and potentially thousands of time-frequency points, these files can be extremely large. Brainstorm provides storage optimization options to reduce output size (e.g., by computing only frequency-band averages rather than continuous TF).

For unconstrained source models (where each vertex has three orthogonal orientation components), power is computed as the sum across orientations: P_total(t,f) = |TF_x(t,f)|^2 + |TF_y(t,f)|^2 + |TF_z(t,f)|^2. This orientation-invariant power measure is insensitive to the arbitrary orientation of source dipoles and is the correct quantity to use when the source orientation is not constrained.

**Common mistakes:**

1. Computing TF on full cortical maps without storage optimization. A cortical surface with 15,000 vertices, 1000 time points, and 100 frequency bins produces 1.5 billion floating-point values — approximately 12 GB per file. Storage optimization (e.g., reducing to frequency bands and downsampled time) is mandatory for full cortical TF maps.

2. Applying constrained source TF analysis when the source orientation is uncertain (e.g., after minimum norm estimation without orientation constraint). The single-orientation TF map from an unconstrained source is meaningless unless the orientation is fixed; use orientation-summed power instead.

3. Mixing scout TF maps from different source models or normalization schemes without verifying consistency. Scout time series from dSPM vs. MNE vs. LCMV beamformer have different units and SNR properties; their TF maps should not be directly compared without normalization.

**SEEG-specific notes:**

In SEEG, "source analysis" typically refers not to distributed cortical source estimation but to the bipolar montage as a spatial filter: each bipolar pair (contact A minus contact B) represents the activity of the tissue between the two contacts. In this context, "scout-based TF" maps naturally to contact-pair-based TF: each bipolar channel gets its own TF map, and the collection of TF maps across all contacts constitutes the spatial TF representation of the SEEG implantation.

Full cortical TF mapping from SEEG using source estimation methods (e.g., sLORETA from SEEG) is an active research direction but is technically demanding and not yet standard practice. The primary approach in SEEG epilepsy research remains contact-by-contact TF analysis with anatomical labeling of contacts based on post-implantation imaging.

**Epilepsy connection:**

Spatial mapping of HFOs across the cortical surface is a powerful tool for identifying the distribution of the epileptogenic zone. In SEEG, this is achieved by computing HFO rates at each contact and mapping those rates onto the 3D anatomy. In source-space cortical TF mapping, the equivalent would be computing ripple/fast ripple power at each cortical vertex and displaying the resulting spatial map on the reconstructed cortical surface.

[RESEARCH AND EDUCATION ONLY — Spatial HFO mapping for surgical planning is investigational. Its role in predicting surgical outcomes requires qualified medical evaluation and should not be used as the sole criterion for resection boundaries.]

**Parameter tradeoffs:**

- Scout vs. full cortical: scouts are computationally efficient and interpretable; full cortical maps are data-rich but storage-intensive. Choose based on whether the spatial extent of the phenomenon of interest is constrained to known ROIs (scouts) or potentially diffuse (full maps).
- Orientation constraint: constrained sources (one TF per vertex) vs. unconstrained (three TF per vertex, summed to scalar power). Use constrained when source orientation is reliably estimated; use unconstrained power otherwise.
- Storage optimization: frequency band grouping reduces temporal resolution but dramatically reduces file size. For HFO analysis requiring millisecond precision, do not use coarse time grouping.

---

## Key Signal Processing Concepts Introduced

**Complex Morlet wavelet** — A complex sinusoid (exp(2*pi*i*f*t)) multiplied by a Gaussian envelope (exp(-t^2 / (2*sigma_t^2))). The key property is that the Fourier transform of a Gaussian is a Gaussian: the wavelet has a Gaussian frequency profile centered at f. The ratio f / sigma_f = fc / sigma_tc is constant across scales, meaning the wavelet has a fixed number of cycles at every frequency — this constant-Q property is the defining feature of wavelet analysis and gives it its multi-resolution character. Frequency resolution improves (bandwidth narrows) at lower frequencies; time resolution improves at higher frequencies. [EXPERT NOTE: The Morlet wavelet is the optimal time-frequency atom in the sense that it achieves the minimum time-bandwidth product (the Heisenberg uncertainty limit) among all real-valued wavelets.]

**Heisenberg-Gabor uncertainty principle** — The fundamental constraint that time resolution (Delta_t) and frequency resolution (Delta_f) cannot simultaneously be made arbitrarily small: Delta_t * Delta_f >= 1/(4*pi). This is not a limitation of current technology but a mathematical truth that applies to any time-frequency representation. All TF methods operate on this constraint; they differ in how they trade time resolution against frequency resolution at different frequencies. The Morlet wavelet achieves the theoretical minimum time-bandwidth product.

**Short-Time Fourier Transform (STFT)** — [EXPERT NOTE: Not explicitly discussed in the tutorial but closely related.] The STFT applies a fixed-duration window to the signal and computes the Fourier transform within that window, sliding it across time. Unlike the Morlet wavelet, the window duration is fixed regardless of frequency, so the STFT has uniform time and frequency resolution across all frequencies. This makes it less optimal for neural signals, which have slow rhythms requiring frequency precision and fast events requiring temporal precision. The spectrogram (squared STFT modulus) is the STFT analog of the wavelet power map.

**Induced vs. evoked activity** — Two complementary components of stimulus-related neural responses. Evoked activity is phase-consistent across trials (the ERP/ERF); induced activity has stimulus-modulated power but variable phase. This distinction has deep physiological implications: evoked responses may reflect feed-forward stimulus processing, while induced gamma oscillations are often associated with feedback, attention, and local cortical processing. For epilepsy research, interictal spikes are evoked in the sense that they have consistent waveform morphology; the gamma activity co-occurring with spikes is largely induced.

**Event-Related Synchronization / Desynchronization (ERS/ERD)** — ERS is an increase in oscillatory power relative to baseline (positive percent change), interpreted as increased synchrony among a neural population in that frequency band. ERD is a decrease (negative percent change), interpreted as desynchronization. The neuroscientific interpretation requires caution: increased power does not necessarily reflect increased neuronal firing; it can reflect phase-locking among neurons that maintain their average firing rate. The canonical examples are: alpha ERD during visual processing (visual cortex desynchronization during active processing), beta ERD before voluntary movement (motor cortex preparation), and gamma ERS during sensory processing (local cortical activation).

**1/f (pink) noise in neural signals** — The power spectral density of EEG and SEEG follows approximately P(f) proportional to 1/f^alpha with alpha typically between 1 and 3. This reflects the self-similar, scale-free dynamics of cortical networks. The 1/f slope (also called the spectral exponent) is biologically informative: steeper slopes are associated with more inhibition-dominated states; flatter slopes can indicate hyperexcitability. [EXPERT NOTE: Changes in the 1/f spectral exponent have been studied as a biomarker of cognitive states, development, and neurological conditions including epilepsy, but this is not addressed in the present tutorial.] For visualization purposes, the 1/f scaling must be removed before displaying TF maps or comparing power across frequency bands.

**Analytic signal and Hilbert transform** — For a real narrowband signal x(t), the Hilbert transform H{x(t)} produces the quadrature component: a 90-degree phase-shifted version of x(t). The analytic signal z(t) = x(t) + i*H{x(t)} is the complex signal whose real part is x(t) and whose imaginary part is H{x(t)}. The instantaneous amplitude |z(t)| gives the envelope of the oscillation. The instantaneous phase angle(z(t)) gives the instantaneous phase. The instantaneous frequency is the time-derivative of the instantaneous phase. These quantities are well-defined only for narrowband signals, making the bandpass filtering step prior to Hilbert transform non-negotiable.

**High-Frequency Oscillations (HFOs)** — [RESEARCH AND EDUCATION ONLY] Oscillatory events in the 80-500 Hz range recorded from intracranial electrodes. Ripples (80-250 Hz) are observed in both normal and pathological brain tissue; fast ripples (250-500 Hz) are more strongly associated with epileptogenic tissue in published research. HFOs in the hippocampus can be physiological (sharp-wave ripples supporting memory consolidation); HFOs in the neocortex at sites outside the hippocampal-entorhinal system are more likely to be pathological in epilepsy patients. [CITATION NEEDED: Staba, Bragin, Engel groups; multiple publications from 2002 onward.] HFO detection requires: sampling rate ≥1000 Hz; anti-aliasing filter above the Nyquist frequency; explicit rejection of muscle artifact false positives; automated detection validated against visual inspection. [RESEARCH AND EDUCATION ONLY — clinical application requires qualified medical evaluation.]

---

## Pitfalls Specific to Epilepsy Datasets

- **TF on averaged ictal EEG**: If multiple seizures are available, computing TF on the seizure average (after temporal alignment) preserves only the phase-locked onset components and discards the variable-latency induced gamma that characterizes the SOZ. Single-trial TF averaging is required.

- **Baseline contaminated by interictal discharges**: In patients with frequent IEDs, any baseline period of even a few seconds is likely to contain at least one spike. ERS/ERD normalization using an IED-contaminated baseline inflates baseline power estimates, producing artifactual ERD in the post-event period. IEDs must be identified and excluded from the baseline computation.

- **Inadequate sampling rate for HFO analysis**: Recordings sampled at 256 or 512 Hz, common in older clinical systems, are unsuitable for ripple analysis and completely unsuitable for fast ripple analysis. Always verify Fs before any high-frequency analysis.

- **Muscle artifact mimicking HFOs on scalp EEG**: The broad-spectrum nature of EMG artifact (20-300+ Hz) produces apparent power in the ripple band on temporal scalp EEG electrodes. Scalp EEG is generally not considered a reliable modality for HFO detection without careful spatial filtering or independent component analysis. SEEG is the appropriate modality.

- **SEEG reference contamination**: If SEEG is referenced to a scalp electrode or a skull-mounted reference, low-frequency cardiac and movement artifacts can contaminate all SEEG channels uniformly. Common-average referencing or bipolar re-referencing is essential before TF analysis of SEEG. The bipolar montage (A-B between adjacent contacts on the same shaft) further localizes the signal to the tissue between contacts and rejects common-mode noise.

- **Short-circuit between adjacent SEEG contacts**: Contacts touching CSF-filled sulci can have lower impedance between them than contacts within tissue, producing artifactual synchrony and attenuated TF power on affected bipolar pairs. Impedance checks at implantation and subsequent monitoring are part of SEEG quality control.

- **Drug effects on spectral content**: Anti-epileptic drugs, sedatives, and anesthetics substantially alter EEG spectral content. Benzodiazepines increase beta power (ERS); propofol and barbiturates increase frontal slow wave activity. TF maps from medicated recordings may reflect drug effects rather than endogenous neural dynamics. Drug timing and dosage should be documented and factored into interpretation.

- **Seizure evolution within epoch**: For long seizures analyzed with Morlet wavelets, the seizure may occupy most of the epoch, leaving insufficient baseline for normalization. Extending epochs is not always possible if the inter-seizure interval is short. Solutions include: using a distant recording session as baseline; using a contralateral reference region's power as the baseline estimate; reporting absolute power rather than ERS/ERD when no suitable baseline exists.

- **Phase-locking index inflation with few trials**: Inter-trial coherence (ITC), a measure of phase-locking across trials, is biased upward with few trials. For ictal recordings where only one seizure is available, ITC is undefined. Be cautious when reporting phase-locking measures with fewer than 20-30 trials.

- **1/f slope changes masquerading as band-specific effects**: If the 1/f spectral exponent changes between conditions (e.g., between ictal and interictal states), this produces apparent changes in all frequency bands simultaneously. A true band-specific effect should be localized in frequency; a broadband shift that affects all frequencies equally may reflect a change in the overall excitation-inhibition balance rather than a specific oscillatory mechanism.

---

## Expert Notes on Brainstorm Implementation

**TFmask field**: Brainstorm stores a binary matrix TFmask in every timefreq file that flags edge-effect-contaminated time-frequency points. This is an important quality feature that is not universally available in other toolboxes. Users should check that their baseline window and analysis window fall within the unmasked region before proceeding with normalization or group analysis.

**Measure types in timefreq files**: The Measure field indicates whether the stored matrix contains Power (|TF|^2), Magnitude (|TF|), or the complex coefficients (None). Complex coefficients are needed for phase-based connectivity measures (phase synchrony, imaginary coherence) and occupy twice the storage of real-valued power. Converting back from complex to power is trivial; recovering the complex signal from stored power is impossible. If there is any chance that phase-based analysis will be needed downstream, store complex coefficients and compute power from them as needed.

**Unconstrained source power summation**: The formula P_total = |TF_x|^2 + |TF_y|^2 + |TF_z|^2 is correct for total power in unconstrained source models. This is the Frobenius norm squared of the three-component source vector at each time-frequency point. It is orientation-invariant and directly comparable across vertices regardless of source orientation. [EXPERT NOTE: This is not equivalent to computing the TF of the norm of the source time series before squaring; |sqrt(x^2+y^2+z^2)|^2 at each time point and then applying TF is computationally equivalent only when the three components oscillate coherently, which is not generally true. Summing the individual power maps is the correct approach.]

**Frequency spacing recommendations for epilepsy**: For broadband SEEG analysis covering delta through HFO range:
- Use logarithmic spacing for delta-through-gamma (1-100 Hz): equal octave resolution, computationally efficient.
- Use linear spacing for HFO bands (80-250 Hz ripple, 250-500 Hz fast ripple): equal Hz spacing ensures uniform detection sensitivity across the HFO range.
- Do not use grouped frequency bands when temporal dynamics within bands are important (e.g., when tracking how power evolves at 100 Hz vs. 150 Hz during seizure evolution).

**Pipeline considerations for single-trial TF**: When running TF on many single-trial files through the Brainstorm pipeline editor (Tutorial 9), each trial produces its own timefreq file. Averaging these files requires a subsequent averaging step (Process > Average > Average files). The pipeline order must be: [TF on individual trials] -> [Average TF maps]. The reverse (average time series -> TF) produces a fundamentally different and incorrect result for induced activity analysis.

**Storage considerations for cortical TF maps**: Full cortical TF maps at high temporal and frequency resolution are typically too large for routine storage. For HFO mapping of the full cortex, consider: (1) computing HFO power in frequency bands (ripple, fast ripple) rather than continuous TF; (2) downsampling time to 10-20 ms bins after confirming HFO events are detectable at that resolution; (3) storing only contact-level SEEG TF maps rather than source-projected cortical maps unless source localization is the specific goal.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All claims about HFO biomarkers, seizure onset zone identification, and surgical planning
are presented in a research and educational context only.
