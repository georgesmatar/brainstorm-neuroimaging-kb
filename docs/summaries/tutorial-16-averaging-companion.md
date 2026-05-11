# Technical Companion: Tutorial 16 — Average Response

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Signal processing fundamentals (linear filtering, spectral analysis), basic statistics (mean, variance, standard error), EEG/MEG recording principles, auditory neuroscience (primary/secondary auditory cortex), Tutorial 14 (Bad Segments), Tutorial 15 (Epoching)
> **Source:** [Brainstorm Tutorial 16 — Averaging](https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging)
> **Medical disclaimer:** Research and education only. Not medical advice. Epilepsy diagnosis and surgical planning require qualified medical professionals.

---

## Overview

Tutorial 16 covers the computation and interpretation of evoked response averages — the arithmetic mean of time-locked epoch segments across repeated stimulus presentations. This is not merely a noise-reduction step: it is the primary operation that separates the brain's deterministic, phase-locked response to stimulation from the stochastic background of ongoing neural activity and measurement noise. The mathematical principle is the application of the central limit theorem to signal extraction: given that the evoked response is stationary across trials and the noise is zero-mean and independent across trials, averaging N trials improves the signal-to-noise ratio (SNR) by a factor of sqrt(N). The tutorial demonstrates this using an auditory oddball paradigm that elicits canonical ERP/ERF components (P50, N100, P200, MMN, P300), each reflecting a distinct stage of hierarchical auditory cortex processing.

Beyond the standard evoked potential workflow, this tutorial's computational framework underpins two analytically distinct but technically identical operations that are central to epilepsy neuroimaging: spike-triggered averaging of interictal epileptiform discharges in SEEG, and the construction of trial-balanced datasets for statistically valid cross-condition and cross-group comparisons. The choices made here — grouping strategy, trial count management, weighted versus unweighted averaging, standard error computation — propagate to every downstream analysis step, from source estimation (Tutorial 22) through connectivity analysis (Tutorials 24 and beyond). A poorly constructed average sets a quality ceiling that no subsequent algorithm can overcome.

---

## Mathematical Foundations

### Arithmetic Trial Averaging and SNR

**The problem:** The brain's evoked response to a stimulus is typically 1–10 microvolts in scalp EEG amplitude, buried within 20–100 microvolts of ongoing background neural activity and measurement noise. In any single trial, the evoked response cannot be distinguished from the noise. A method is needed to extract the signal without altering its temporal or amplitude characteristics.

**Mathematical formulation:**

```
ERP[t] = (1/N) * sum_{i=1}^{N} x_i[t]

where:
  x_i[t] = s[t] + n_i[t]     (signal plus noise, trial i)
  s[t]   = true evoked response (assumed stationary across trials)
  n_i[t] = noise at time t, trial i

After averaging:
  ERP[t] = s[t] + (1/N) * sum_{i=1}^{N} n_i[t]

Noise term variance:
  Var[(1/N) * sum n_i[t]] = (1/N^2) * sum Var[n_i[t]] = sigma_n^2 / N

Therefore:
  SNR_avg = SNR_single * sqrt(N)
```

| Variable | Definition | Units/Range |
|---|---|---|
| ERP[t] | Averaged evoked response at time t | microvolts (EEG) or femtotesla (MEG) |
| x_i[t] | Signal at time t in trial i | same as ERP |
| s[t] | True time-locked neural response | same as ERP |
| n_i[t] | Noise at time t in trial i | same as ERP |
| N | Number of averaged trials | integer, typically 30–300 |
| sigma_n^2 | Noise variance per trial | microvolts^2 or fT^2 |
| SNR_single | Signal-to-noise ratio in a single trial | dimensionless ratio |
| SNR_avg | Signal-to-noise ratio in the average | dimensionless, = SNR_single * sqrt(N) |

**Derivation sketch:** The key steps are: (1) decompose each trial as signal plus noise; (2) note that the signal term s[t] is invariant across trials and sums to N * s[t]; (3) apply the variance of a sum of independent zero-mean random variables, which is the sum of individual variances; (4) divide by N^2 (from the 1/N factor) to obtain sigma_n^2 / N; (5) take the ratio of signal amplitude to noise standard deviation to obtain the SNR proportional to sqrt(N).

**Interpretation:** Doubling SNR requires quadrupling the number of trials. The practical consequence is a sharply diminishing return: the improvement from 10 to 40 trials (factor of 2 in SNR) requires the same proportional investment as from 40 to 160 trials. In epilepsy cohorts where clean trial counts may be limited to 30–60 per condition due to high artifact rates, this SNR ceiling is a hard constraint on the precision of ERP amplitude estimates.

**Critical assumption:** The sqrt(N) improvement is a theoretical maximum valid only when noise is independent and identically distributed across trials. Correlated noise sources — cardiac artifacts occurring at a fixed latency relative to stimulus onset, stimulus-driven alpha phase resetting, postictal cortical suppression affecting specific trial blocks — violate the independence assumption and produce slower-than-predicted SNR gains or systematic biases in the average waveform.

---

### Weighted Average

**The problem:** When combining averages that were computed from different numbers of good trials (different Leff values), the arithmetic mean of the averages gives equal weight to a file based on 100 trials and a file based on 10 trials, despite the factor-of-10 difference in statistical precision.

**Mathematical formulation:**

```
ERP_weighted[t] = sum_{k=1}^{K} ( Leff_k * ERP_k[t] ) / sum_{k=1}^{K} Leff_k

where K = number of input average files (runs, sessions, or subjects)
```

| Variable | Definition | Units/Range |
|---|---|---|
| ERP_weighted[t] | Weighted grand average at time t | microvolts or femtotesla |
| ERP_k[t] | Average from file k at time t | same |
| Leff_k | Effective trial count for file k | integer >= 1 |
| K | Number of input files being combined | integer >= 2 |

**Interpretation:** The weighted average is mathematically equivalent to treating each file as if it contained Leff_k individual trials and computing the unweighted arithmetic mean of all implied trials. Files representing more data contribute proportionally more to the combined estimate. This is the correct approach for combining within-subject averages across runs or sessions.

**When NOT to use weighted averaging:** Grand averaging across subjects in a group study. Here, the goal is to weight each subject equally regardless of their trial count — a deliberate design choice that treats every subject as contributing equally to the group estimate. Using Leff-weighted grand averaging across subjects would give disproportionate influence to subjects with more clean trials, which may correlate with disease severity, medication status, or cooperativeness, introducing systematic bias.

---

### Global Field Power (GFP)

**The problem:** The amplitude of any single EEG/MEG channel depends on the choice of reference electrode. A reference-independent measure of the overall strength of the evoked response is needed to objectively identify ERP component latencies and quantify response magnitude.

**Mathematical formulation:**

```
GFP[t] = sqrt( (1/M) * sum_{i=1}^{M} ( V_i[t] - V_mean[t] )^2 )

where:
  V_mean[t] = (1/M) * sum_{i=1}^{M} V_i[t]   (spatial mean at time t)
```

| Variable | Definition | Units/Range |
|---|---|---|
| GFP[t] | Global Field Power at time t | microvolts (EEG) or femtotesla (MEG) |
| V_i[t] | Voltage at sensor i at time t | microvolts or femtotesla |
| V_mean[t] | Spatial mean across all M sensors at time t | same |
| M | Number of sensors | integer (e.g., 64, 128, 306) |

**Derivation sketch:** GFP is the spatial standard deviation of the sensor array at each time point. Because it subtracts the spatial mean (equivalent to applying an average reference), it is reference-independent: adding any constant to all channels simultaneously does not change GFP.

**Interpretation:** GFP peaks identify moments where the evoked response has maximum spatial coherence — i.e., when sensor values are maximally spread around their spatial mean, reflecting a strong and spatially organized generator pattern. These peaks correspond well to canonical ERP component latencies (P50, N100, MMN, P300) and are used to define component timing objectively.

**MEG note:** For MEG, GFP is mathematically equivalent but the value and interpretation depend on the sensor array geometry (number and arrangement of magnetometers vs. gradiometers). [UNCERTAIN: the exact normalization convention for MEG GFP in Brainstorm has not been independently verified against the source code.]

---

### Standard Error of the Evoked Response

**The problem:** The average waveform alone does not convey how variable single-trial responses are. A measure of estimation uncertainty is needed to assess whether observed ERP amplitude differences between conditions exceed trial-to-trial noise.

**Mathematical formulation:**

```
SD[c, t] = sqrt( (1/(N-1)) * sum_{i=1}^{N} ( x_i[c, t] - ERP[c, t] )^2 )

SE[c, t] = SD[c, t] / sqrt(N)

where c = channel index, t = time point, N = number of good trials
```

| Variable | Definition | Units/Range |
|---|---|---|
| SD[c, t] | Across-trial standard deviation at channel c, time t | microvolts or femtotesla |
| SE[c, t] | Standard error of the mean at channel c, time t | same |
| x_i[c, t] | Single-trial amplitude at channel c, time t, trial i | same |
| ERP[c, t] | Evoked average at channel c, time t | same |
| N | Number of good trials | integer |

**Interpretation:** SE quantifies uncertainty in the estimated mean ERP, not the spread of single trials (that is SD). SE shrinks with more trials (SE = SD/sqrt(N)), providing a direct measure of how well the average represents the true evoked response. SE is the appropriate quantity for confidence intervals on ERP amplitude estimates and for power analysis when planning the number of trials needed.

**SNR mapping from stored SE:** Once SE is computed per channel per time point, a point-wise SNR map can be derived: SNR[c, t] = |ERP[c, t]| / SE[c, t]. High-SNR time-channel points are the most reliable inputs for subsequent connectivity and source analysis.

---

### Uniformly Distributed Trial Selection

**The problem:** When different conditions or groups have different numbers of clean trials, SNR is unequal across conditions. Condition A with N_A trials has SNR proportional to sqrt(N_A), while condition B with N_B trials has SNR proportional to sqrt(N_B). Amplitude differences between averages are confounded by this SNR inequality.

**Mathematical formulation:**

```
Selected trial indices (uniformly distributed):
  idx = round( linspace(1, N_total, N_target) )

where:
  N_total  = total number of good trials in the condition
  N_target = target trial count (set to min across conditions, or user-defined)
  linspace(1, N_total, N_target) = N_target equally spaced values from 1 to N_total
  round(...)  = nearest integer

Random selection:
  idx = randperm(N_total, N_target)   (random sample without replacement)
```

| Variable | Definition | Units/Range |
|---|---|---|
| N_total | Total good trial count in condition | integer |
| N_target | Target balanced trial count | integer, = min(N_total across conditions) when set to 0 |
| idx | Selected trial indices | integer vector of length N_target |
| linspace | Linearly spaced sequence | N_target values between 1 and N_total |

**Interpretation:** Uniformly distributed selection samples trials throughout the full recording session, avoiding the temporal sampling biases introduced by selecting only the first or last N_target trials. This is preferable when stationarity violations exist across the session (e.g., alpha power increase due to drowsiness, or habituation of the auditory response). Random selection is unbiased but stochastic: different seeds yield different results and different SNR estimates, introducing variability in the downstream analysis.

---

## Signal Processing and Neuroimaging Concepts

### What Averaging Preserves and Destroys

**What it is:** Averaging is a linear time-domain filter that passes the phase-locked component of the signal while attenuating the non-phase-locked component. This distinction has profound implications for connectivity analysis.

**Phase-locked (evoked) component:** Any neural activity that occurs with a consistent latency and polarity relative to stimulus onset across trials. This component survives and is amplified (in SNR terms) by averaging. Classical ERP components (N100, MMN, P300) are phase-locked.

**Non-phase-locked (induced) component:** Neural oscillations whose phase is not consistent across trials — for example, stimulus-induced gamma-band power increases that occur at variable latencies. These are attenuated by averaging in proportion to their across-trial phase variance. A gamma oscillation that occurs 100–300 ms post-stimulus but with random phase across trials will be almost completely cancelled. Induced activity requires single-trial analysis methods (time-frequency decomposition on individual epochs; Tutorial 24).

**Connectivity implication:** Coherence, Phase-Locking Value (PLV), and Amplitude Envelope Correlation (AEC) computed on the averaged file measure properties of the evoked connectivity, not resting-state or induced functional connectivity. Computing Granger causality or PDC on an averaged file confounds the evoked propagation sequence with directional coupling — methodologically inappropriate. Connectivity metrics for epilepsy network analysis must be computed on single-trial data, not the trial average.

**Key parameters and their effect:**
- Number of trials N: controls the attenuation of non-phase-locked components (~1/sqrt(N) amplitude attenuation for random-phase oscillations)
- Trial stationarity: if the evoked response adapts across trials (habituation, learning), the average represents an aggregate rather than a canonical response, and early/late trial averages will differ
- Epoch length: longer epochs include more pre- and post-stimulus neural activity and can reveal later cognitive components (P300, late positive component) but also include more background noise

**Edge cases:**
- When N is very small (< 10 trials), the average is dominated by any single outlier trial; the sqrt(N) rule implies very poor noise cancellation
- When alpha-phase resetting occurs (the stimulus resets the alpha oscillation's phase across trials), the alpha oscillation becomes partially phase-locked and survives averaging, producing apparent slow components that are not purely stimulus-driven but represent phase-reset oscillations — a known confound in ERP research [CITATION NEEDED: Makeig et al. (2002). Dynamic brain sources of visual evoked responses. Science.]

---

### Grouping Strategies: Signal Processing and Scientific Consequences

**What it is:** The grouping parameter defines the partition of the trial set before computing each average. This is a data management decision with direct scientific consequences.

**Why Brainstorm does it this way:** Brainstorm uses folder structure and trial group labels (inherited from epoching) to implement the grouping hierarchy. The recommended "By trial group (folder)" option respects both the experimental condition (trial group label, e.g., "standard" vs. "deviant") and the acquisition run (folder). This is the minimum grouping needed to preserve experimental design validity.

**Key parameters and their effect:**

| Grouping option | Scientific level | Appropriate use case |
|---|---|---|
| By trial group (folder) | Run x condition | Within-run, within-condition — default for ERP analysis |
| By trial group (subject average) | Subject x condition | Combining runs within subject; use weighted average |
| By trial group (grand average) | Group x condition | Group-level analysis; use weighted average; requires matched conditions |
| By subject | Subject (all conditions) | Collapses conditions — scientifically valid only if conditions should be combined |
| Everything | Single grand average | Exploratory only; should not be used to compare conditions |

**Edge cases:** For MEG, averaging across runs in sensor space is only valid if the subject's head position was stable across runs. Brainstorm specifically warns against sensor-space cross-run averaging for MEG. The correct workflow for MEG is: (1) average within each run in sensor space; (2) compute source estimates for each run; (3) average source estimates in source space, which is anatomy-referenced and invariant to head position.

---

### Handling Bad Channels: Asymmetric SNR

**What it is:** When a channel is marked bad in some but not all trials, Brainstorm computes that channel's average using only the trials where it was good. The file-level Leff is set to the maximum good-trial count across all channels.

**Why Brainstorm does it this way:** This policy maximizes data usage — no channel is discarded entirely unless it is bad in all trials. The alternative (discarding any trial where any channel is bad) would waste large amounts of data in recordings with heterogeneous bad-channel distributions.

**Consequence:** Different channels in the same average file may have different effective N values and therefore different SNRs. A channel good in all 80 trials has sqrt(80/20) = 2 times the SNR of a channel good in only 20 trials. This asymmetric SNR produces an apparent amplitude reduction at noisy channels that can be misinterpreted as a topographic feature of the evoked response.

**Epilepsy-specific consequence:** In epilepsy patients, channels closest to the seizure onset zone (SOZ) tend to have more interictal discharge contamination and therefore more bad-trial assignments. This creates a systematic spatial bias: SOZ-adjacent channels have lower SNR, potentially masking or attenuating evoked response amplitude specifically at the anatomical region of interest.

**Edge cases:** In SEEG, individual contacts may be systematically bad (high impedance, proximity to blood vessels) rather than occasionally bad, resulting in near-zero effective N for those contacts. Contacts with fewer than approximately 20 good trials should be treated with caution in amplitude and source interpretations.

---

### ERP Components: Neurophysiological Basis

**What it is:** ERP/ERF components are stereotyped deflections in the averaged waveform identified by polarity (P = positive, N = negative at midline EEG) and nominal peak latency in milliseconds. Each component reflects distinct neural populations and processing stages.

**Anatomical generator summary:**

| Component | Latency | Generator (approximate) | MEG visibility | EEG visibility |
|---|---|---|---|---|
| P50 | ~50 ms | Primary auditory cortex (Heschl's gyrus, BA 41/42) | Moderate | Moderate |
| N100 / M100 | ~95–100 ms | Superior temporal plane (BA 41/42, BA 22) | High (tangential dipole) | High |
| P200 | ~170 ms | Auditory association cortex (planum temporale, STS) | Moderate | Moderate |
| MMN | ~200–250 ms | Superior temporal plane + inferior frontal cortex | Moderate (bilateral) | High (bilateral) |
| P300 | ~300 ms | Parieto-frontal + hippocampus | Low (radial sources) | High |

**P300 MEG/EEG dissociation:** The P300's poor MEG visibility is not a measurement failure but a consequence of MEG physics. MEG is insensitive to radially oriented dipoles (those on gyral crowns, perpendicular to the scalp surface), which are common for P300 generators in parietal cortex. EEG detects both radial and tangential dipoles and therefore captures P300 more fully. This is a canonical example of how EEG and MEG provide complementary, not redundant, information.

**MMN as attention-independent marker:** The MMN does not require active attention to the stimuli — it is an automatic deviance detection response. It persists during sleep, drowsiness, and (in reduced form) under sedation. This makes it particularly valuable for probing auditory cortex function in epilepsy patients who cannot reliably follow task instructions or who have cognitive impairment reducing attention capacity.

**Computation of the MMN:** The MMN is typically not read from the deviant average alone. The deviant average contains both the standard ERP response (common to both conditions) and the mismatch-specific component. The pure MMN is isolated as the difference wave: MMN = deviant ERP − standard ERP. The difference wave cancels the shared P50 and N100 components, leaving the mismatch-specific deflection. Interpreting the raw deviant average as "the MMN" is a common and consequential error.

---

## Brainstorm Implementation Details

**Internal data structures:** Averaged files are stored as `data_*.mat` files within the subject's Brainstorm protocol folder, alongside individual epoch files. The key fields in the averaged `.mat` structure include:
- `F` [Nchannels x Ntime]: the averaged waveform values
- `Std` [Nchannels x Ntime]: standard error or standard deviation (whichever was selected during averaging), or empty if not computed
- `ChannelFlag` [Nchannels x 1]: +1 for good, -1 for bad (channel is bad in average only if bad in ALL contributing trials)
- `Leff`: effective trial count — the maximum good-trial count across all channels
- `Comment`: human-readable label including the trial count, e.g., "Avg: deviant (47)"

**Leff field and weighted averaging:** Brainstorm stores Leff in each average file's metadata. When performing grand averaging across sessions or subjects, always verify that the "Weighted average" option correctly reads Leff from input files. Manually created or externally imported files may not have valid Leff fields, causing weighting to default to equal weighting silently.

**Display filter vs. processing filter distinction:** The 40 Hz low-pass filter applied in the Filter tab during butterfly view visualization is a display-only operation. It does not modify the saved `.mat` file. The saved file retains the full recording bandwidth for downstream analyses (source estimation, time-frequency). Users who expect visualization filters to reflect the true data state — as they do in some other EEG software — may incorrectly assume that the saved average is low-passed.

**Standard error vs. standard deviation storage:** The `Std` field stores whichever quantity was selected (SE or SD). Brainstorm does not re-label the field to indicate which was computed. This distinction must be tracked by the user across the analysis pipeline. Mixing SE from one session with SD from another in a weighted grand average would produce uninterpretable combined variability values.

**Event markers in averages:** The "Keep all event markers" option copies event markers from individual contributing trials into the average file. This enables post-hoc quality inspection (which event types occurred within the epoch window), but it does not mean those events contaminated the average — trials are included or excluded based solely on their bad-trial flag, not on what events they contain.

**Intra-subject folder:** When averaging processes combine data across multiple acquisition runs within one subject, Brainstorm creates an "Intra-subject" folder as the storage location for the output. This is a software convention, not an analysis parameter, but understanding it prevents confusion when navigating the Brainstorm protocol folder tree.

**Pipeline scripting implications:** The "Select uniform number of trials" process only flags files; it does not average them. In batch scripting, this process must be immediately followed in the pipeline by the averaging process. Omitting the averaging step after selection discards the selection result. This is the most common scripting error for this workflow.

---

## Limitations and Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| Stationarity of the evoked response across trials | The true neural response s[t] is identical on every trial | Habituation, fatigue, learning, alertness changes; postictal suppression in some trials but not others |
| Independence of noise across trials | Noise on trial i is uncorrelated with noise on trial j | Cardiac artifact at fixed-phase relative to stimulus; alpha phase reset by the stimulus; within-trial temporal autocorrelation |
| Zero-mean noise | The noise averages to zero with sufficient trials | Systematic artifacts (slow drift, consistent muscle activity) that are time-locked to the stimulus or to the trial timing |
| Phase-locking of the response | The evoked component has consistent phase (polarity and latency) across trials | High inter-trial latency jitter; variable onset time (jitter smears and attenuates components) |
| Uniform head position across MEG runs | All trials have the same sensor-to-brain geometry | Head movement between runs; cross-run sensor-space averaging then blurs the spatial topography |
| Channels with more good trials have the same spatial sampling | All channels sample their intended brain region equally well | High artifact rate concentrated at specific channels (e.g., SOZ-adjacent channels), producing spatially structured SNR asymmetry |
| Trial selection is unbiased | The selected subset is representative of all trials | Systematic artifact clustering (all artifacts in early trials); selecting only "first N" trials |

**What to do when assumptions break:**
- Habituation / non-stationarity: inspect early vs. late trial sub-averages separately; report the temporal structure of the response
- Correlated noise / cardiac artifact: apply ICA or SSP before averaging (Tutorial 13); if physiological signal is time-locked to the stimulus, consider partial artifact correction
- Latency jitter: use latency-corrected averaging (align to individual peak rather than stimulus onset); acknowledge that component amplitude may be underestimated if jitter is large
- MEG head movement: average within each run; apply head position correction (MaxFilter or equivalent) before cross-run combination; or perform source estimation per-run and average in source space

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| **Arithmetic trial averaging** (this tutorial) | Computationally simple; well-established; maximally suppresses non-phase-locked noise; Brainstorm native | Destroys induced activity; assumes stationarity; requires many trials; sensitive to outlier trials | Standard ERP/ERF analysis with phase-locked components of interest; clinical research on auditory, visual, cognitive responses |
| **Single-trial analysis (no averaging)** | Preserves all neural dynamics; enables connectivity analysis; captures trial-to-trial variability | Requires artifact rejection at single-trial level; computationally expensive; SNR is limited by single-trial noise | Brain-computer interfaces; connectivity analysis; time-frequency analysis of induced activity (Tutorial 24); when trial-to-trial variability is the target |
| **Median averaging** | Robust to outlier trials (single high-amplitude artifacts); preserves median of the distribution | Less efficient noise suppression than mean for Gaussian noise; not standard in ERP literature | When spike artifacts or other extreme outliers contaminate a minority of trials and trial rejection alone is insufficient |
| **Jackknife (leave-one-out) averaging** | Provides component latency estimates with lower variance than peak-picking on the average; standard for N100 latency in MMN paradigms | More computationally intensive; requires specific jackknife-corrected statistics | When precise component latency estimation is needed with small N; standard for measuring MMN and N100 latency differences |
| **Bootstrap averaging** | Provides confidence intervals around the average without parametric assumptions | Computationally expensive for large datasets; not needed when trial counts are high | Non-parametric confidence intervals for ERP components; useful in small-N clinical populations |
| **Weighted averaging (with Leff)** | Correctly accounts for unequal trial counts; reduces bias in cross-run and cross-session combination | Requires accurate Leff metadata; should not be used for cross-subject grand averaging | Combining averages across runs or sessions within a subject; corrects for unequal trial counts at sub-subject level |

---

## Epilepsy Research Applications

**1. Auditory cortex lateralization in temporal lobe epilepsy**

Research has investigated N100 amplitude asymmetry as a non-invasive functional lateralizing marker in mesial TLE. The seizure onset zone is often in or adjacent to auditory cortex (superior temporal gyrus, Heschl's gyrus), and structural changes (hippocampal sclerosis, cortical atrophy) may suppress ipsilateral auditory cortex responses. Reports of reduced N100 amplitude ipsilateral to the SOZ have been published, though findings are inconsistent across centers. [CITATION NEEDED: systematic review of N100 lateralization in mesial TLE] This is investigational; N100 lateralization is not currently part of standardized Phase I pre-surgical evaluation.

**2. MMN amplitude as a marker of auditory cortex dysfunction**

MMN amplitude is reduced in temporal lobe epilepsy when the seizure onset zone involves the superior temporal plane. Because the MMN is generated without active attention, it can be collected in patients with cognitive impairment or limited cooperation. The frontal contribution to MMN may also be disrupted in patients with frontal lobe epilepsy, though the primary generator is auditory cortex. [CITATION NEEDED: MMN in temporal lobe epilepsy — specific references]

**3. P300 latency as a cognitive biomarker**

P300 latency prolongation is observed in epilepsy patients with frequent subclinical seizures and with high antiseizure medication (ASM) load. P300 latency and amplitude reduction correlate with verbal memory deficits in TLE, which are relevant to pre-surgical cognitive risk assessment for dominant temporal lobe resection. Important confounds include: most ASMs affect P300 (particularly benzodiazepines, valproate, carbamazepine, and levetiracetam); post-ictal state; and seizure recency. [CITATION NEEDED: P300 and verbal memory in TLE; CITATION NEEDED: systematic review of ASM effects on ERP components] P300 latency is not validated for clinical use as a standalone test.

**4. Spike-triggered averaging for epileptogenic network mapping (SEEG)**

The averaging framework described in this tutorial is directly reused in SEEG research for spike-triggered averaging: instead of using a stimulus timestamp as the averaging trigger, the peak of each detected interictal epileptiform discharge (IED) at a reference contact is used as the event. The resulting average reveals the spatial propagation pattern of IED activity across the full implanted electrode array with millisecond temporal resolution.

Technical requirements for spike-triggered averaging not covered in Tutorial 16:
- Spike detection at the reference contact (threshold-based, derivative-based, or template matching)
- Selection of the "cleanest" contact as reference (typically the contact with the largest-amplitude, most isolated IED morphology)
- Morphological spike clustering before averaging, to avoid conflating multiple discharge types
- Rejection window for closely spaced spikes (overlapping epochs)

The resulting spike-triggered average is an implicit directed connectivity measure: contacts with waveform deflections earlier than the reference trigger latency are putative upstream nodes; contacts with later deflections are downstream propagation targets. [CITATION NEEDED: systematic comparison of spike-triggered averaging vs. ictal seizure onset zone in SEEG]

This technique is investigational. Spike-triggered averaging should not be used as a standalone SOZ localizer. It requires integration with ictal recordings, clinical semiology, MRI, and the full pre-surgical evaluation. IED propagation networks and ictal networks can differ substantially.

**5. Interictal discharge contamination: a systematic bias in epilepsy ERP research**

A critical methodological issue specific to epilepsy populations: interictal discharges that contaminate task-related epochs create a systematic bias. Channels closest to the SOZ tend to have more IED contamination, generating more rejected trials and lower effective SNR in those channels' averages. This spatial bias can produce apparent amplitude reductions specifically at SOZ-adjacent channels, potentially mimicking genuine N100 or MMN amplitude asymmetry. Without careful separation of IED-contaminated trial rejection from standard artifact rejection, this confound is invisible.

**6. Drug-resistant epilepsy cohort methodology**

Trial count imbalance between drug-resistant epilepsy (DRE) patients and healthy controls is a pervasive confound in ERP biomarker research. DRE patients typically yield fewer clean trials due to: higher baseline IED rates contaminating epochs; post-ictal cognitive fatigue increasing motor artifacts; and polypharmacy-related drowsiness producing sleep-type EEG activity. Without trial count balancing (Step 6 of Tutorial 16), statistical comparisons between DRE patients and controls risk attributing SNR-driven amplitude differences to genuine neurophysiological group differences.

ILAE 2010 definition of drug-resistant epilepsy (for research context): "failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy or in combination) to achieve sustained seizure freedom" (Kwan et al., 2010. Epilepsia, 51(6):1069–1077).

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. All epilepsy research applications described here are investigational. Clinical decisions regarding seizure onset zone localization, surgical planning, and drug resistance classification require qualified epileptologists, neurophysiologists, and neurosurgeons working within established multidisciplinary pre-surgical evaluation frameworks.**

---

## Connectivity Analysis Integration

**Averaging as the quality gateway to connectivity analysis:**

The averaged evoked response is not directly used in most functional connectivity analyses — resting-state or single-trial connectivity methods bypass the average entirely. However, the averaging tutorial occupies a foundational position in the source-space connectivity pipeline through source estimation:

```
Tutorial 16 (Averaging)
    --> Tutorial 22 (Source Estimation): projects averaged ERP to cortical nodes
    --> Tutorial 24 (Time-Frequency): extracts spectral features from source time courses
    --> Connectivity metrics (PLV, AEC, coherence, PDC) between source nodes
    --> DTI tractography: structural connectivity matrix (SC) for comparison with FC
```

The SNR of the average determines the noise floor of the source estimate: a low-trial-count, artifact-contaminated average produces noisy source waveforms, which produce high-variance connectivity estimates for all edges involving the affected cortical region.

**What averaging preserves vs. destroys for connectivity:**

Averaging preserves the phase-locked evoked component and systematically cancels non-phase-locked induced activity. The induced component — carrier of most broadband functional connectivity information (gamma coherence, alpha AEC, beta PLV) — must be analyzed in single-trial data. Connectivity researchers must be explicit about whether they are analyzing:
- Evoked connectivity (from averages or from averaged single-trial connectivity matrices at phase-locked windows)
- Induced connectivity (from single-trial time-frequency data, bypassing averaging)

**GFP peaks as optimal connectivity windows:**

GFP peaks identify time points where the evoked response has maximum spatial coherence. These are the optimal windows for computing instantaneous connectivity metrics (PLV, coherence) from the evoked response, because at these moments the SNR for phase estimation is highest. Connectivity computed in narrow windows around GFP peaks is more interpretable than connectivity averaged over the full epoch.

**Spike-triggered averaging as a connectivity tool:**

Spike-triggered averaging in SEEG is the bridge between the averaging framework and epilepsy network connectivity analysis. The temporal sequence of channel activations in a spike-triggered average is an implicit directed connectivity measure: it reveals which contacts lead and which follow in the IED propagation network. This temporal order can be formalized as a directed graph, with contacts as nodes and directed edges defined by propagation delay and amplitude. Betweenness centrality of this graph identifies putative network hubs, though the hub hypothesis of epileptic networks requires validation against ictal recordings and surgical outcomes.

**PLV finite-sample bias in connectivity comparisons:**

Comparing connectivity between conditions requires matched trial counts, both for the averaging step and for the connectivity estimation step. PLV is positively biased for small N (PLV > 0 even for uncoupled signals due to finite-sample effects). Coherence standard error is inversely proportional to the square root of the number of spectral samples (tapers or trial count). Trial count balancing from Tutorial 16 is therefore a prerequisite for valid connectivity comparisons, not just a concern for ERP amplitude analysis.

---

## Learning Path

**To understand this more deeply:**

- Study: Central limit theorem and its application to signal estimation; see any introductory statistics text
- Study: Theory of evoked potentials and the stationarity assumption in ERP analysis
- Read: Luck SJ (2014). An Introduction to the Event-Related Potential Technique, 2nd edition. MIT Press. — the standard reference for ERP methodology
- Read: Makeig S, Westerfield M, Jung TP, et al. (2002). Dynamic brain sources of visual evoked responses. Science, 295(5555):690–694. — on the phase-reset interpretation of ERP components
- Read: Thomas DG, Towey JF, Patel MV (2004). The influence of unequal numbers of trials on comparisons of average event-related potentials. Psychophysiology, 41(1):6–9. (http://www.ncbi.nlm.nih.gov/pubmed/15525568) — on trial count imbalance effects
- Read: Kwan P, Arzimanoglou A, Berg AT, et al. (2010). Definition of drug resistant epilepsy: Consensus proposal by the ad hoc Task Force of the ILAE Commission on Therapeutic Strategies. Epilepsia, 51(6):1069–1077. — ILAE definition of drug-resistant epilepsy
- Study: MEG physics — why tangential vs. radial dipole orientation determines MEG vs. EEG sensitivity (explains N100 vs. P300 MEG visibility)
- Study: Volume conduction and BEM physics — understanding the relationship between sensor-space and source-space in EEG/MEG
- Practice: Compute the arithmetic average manually for a small synthetic dataset (e.g., 10 trials) and verify the sqrt(N) SNR improvement formula
- Practice: Compute the difference wave (deviant minus standard ERP) and identify the MMN component; compare the difference wave approach with interpreting the raw deviant average

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Evoked response (ERP/ERF) | signal | The average neural signal time-locked to a repeated stimulus, computed across trials to cancel random noise. The ERP (event-related potential) is the EEG version; the ERF (event-related field) is the MEG equivalent. The average encodes the phase-locked component of the brain response while attenuating induced oscillations. | averaging, SNR, trial, epoch, phase-locked | beginner |
| Global Field Power (GFP) | signal | The spatial standard deviation of all sensor values at each time point in an EEG or MEG recording. GFP is reference-independent for EEG. GFP peaks identify moments of maximum spatial coherence in the evoked response and are used to define ERP component latencies objectively. Formula: GFP[t] = sqrt(mean_i((V_i[t] - mean(V[t]))^2)). | ERP, reference electrode, butterfly view, topography | intermediate |
| Mismatch Negativity (MMN) | signal | An ERP component appearing approximately 150–250 ms after an unexpected (deviant) auditory stimulus embedded in a sequence of standard stimuli. Generated primarily in superior temporal cortex with frontal contributions. Does not require active attention. Computed as the difference wave: deviant ERP minus standard ERP. | auditory oddball paradigm, ERP, deviant, standard, difference wave | intermediate |
| N100 (M100 in MEG) | signal | A negative ERP deflection peaking approximately 95–100 ms after an auditory stimulus. Reflects activation of primary and secondary auditory cortex (Heschl's gyrus, superior temporal gyrus). A strong MEG generator due to the tangential orientation of auditory cortex. Standard validation target for MEG source imaging accuracy. | ERP, auditory evoked potential, Heschl's gyrus, MEG, source estimation | beginner |
| P300 | signal | A positive ERP deflection peaking approximately 300 ms after a target or deviant stimulus. Reflects attention, context updating, and working memory. Generated by a distributed parieto-frontal network including hippocampus. Has poor MEG correspondence due to radially oriented generators. P300 latency prolongation is a research biomarker of cognitive slowing in epilepsy. | ERP, oddball paradigm, cognitive, working memory, radial dipole | beginner |
| Leff (effective number of averages) | statistics | The trial count associated with an averaged file in Brainstorm. Used as the weight in subsequent weighted averaging operations. Set to the maximum good-trial count across all channels in the file. Ensures that files representing more trials contribute proportionally more to grand averages. | weighted average, averaging, trial count, grand average | intermediate |
| Weighted average | algorithm | An averaging scheme where each input file's contribution is scaled by its Leff value: mean = sum(Leff_i * x_i) / sum(Leff_i). Appropriate for combining averages across runs or sessions within a subject. Should NOT be used for grand averaging across subjects, where equal subject weighting is typically desired. | Leff, grand average, trial count, SNR | intermediate |
| Phase-locked component | signal | The portion of the neural response that has a consistent phase (polarity and latency) relative to stimulus onset across trials. This component survives trial averaging. Contrasts with the induced (non-phase-locked) component, which is attenuated by averaging. | evoked response, induced response, averaging, ERP | intermediate |
| Induced response | signal | Neural activity that is not phase-locked to the stimulus — typically oscillatory activity whose power increases after a stimulus but whose phase is variable across trials. Induced activity is attenuated by trial averaging. Requires single-trial time-frequency analysis to characterize. Carries information about functional connectivity and gamma-band processing. | phase-locked, averaging, time-frequency, gamma, connectivity | intermediate |
| Spike-triggered averaging | algorithm | Application of the trial averaging framework to interictal epileptiform discharge events: epochs are aligned to detected spike peaks at a reference SEEG contact and averaged to reveal the consistent propagation pattern across the electrode array. An implicit directed connectivity measure for mapping the IED network. | averaging, IED, SEEG, SOZ, connectivity, epilepsy | advanced |
| Auditory oddball paradigm | signal | An experimental paradigm in which a sequence of standard stimuli (e.g., a tone at 1000 Hz) is interspersed with infrequent deviant stimuli (e.g., a tone at 1200 Hz). Standard stimuli produce the N100 and P200; deviants additionally produce the MMN (~230 ms) and P300 (~300 ms). Requires no active attention for MMN elicitation. | MMN, P300, N100, ERP, auditory, standard, deviant | beginner |
| Intra-subject folder | software | A Brainstorm database folder automatically created to store results from processes that combine data from multiple acquisition runs within one subject (e.g., subject-level averages). Distinguished from individual run folders in the protocol tree. | Brainstorm, averaging, subject, run, folder | beginner |
| Standard error (SE) of ERP | statistics | The standard deviation of single-trial responses divided by sqrt(N), where N is the trial count. SE quantifies uncertainty in the estimated mean ERP, shrinking with more trials. Stored in the Std field of Brainstorm average files. Contrasts with standard deviation (SD), which characterizes single-trial variability. Formula: SE[c,t] = SD[c,t] / sqrt(N). | averaging, standard deviation, SNR, trial count, confidence interval | intermediate |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 16 — Averaging](https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging)_
