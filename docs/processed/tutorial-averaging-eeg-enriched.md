---
agent: eeg-seeg-expert
source_tutorial: averaging
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 16 — Average Response

---

## Signal Processing Context

Tutorial 16 introduces signal averaging as the foundational noise-reduction strategy in EEG and MEG research. From a signal processing perspective, the tutorial addresses a central challenge: the brain's evoked electrical response to a stimulus is typically 1–10 microvolts in amplitude, while ongoing spontaneous EEG background noise ranges from 20–100 microvolts. The evoked response is buried in noise by a factor of 10:1 to 100:1 in single trials.

The solution — trial averaging — rests on a statistical assumption that has held across decades of human neurophysiology research: the brain's time-locked response to a repeated stimulus is approximately stationary across trials, while the background activity (ongoing oscillations, spontaneous firing, environmental noise) is uncorrelated with stimulus onset. Under these conditions, averaging N trials increases SNR by a factor of sqrt(N). This is not a Brainstorm-specific trick — it is the central principle underlying all evoked potential and evoked field research since the 1960s.

For epilepsy researchers, this tutorial provides the technical foundation for two distinct applications: (1) characterizing auditory, visual, or cognitive ERP/ERF responses in epilepsy patients compared to controls, and (2) spike-triggered averaging of interictal discharge networks in SEEG recordings. These applications share the same computational infrastructure but differ profoundly in their signal characteristics, epoch lengths, and clinical interpretation requirements.

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Epilepsy diagnosis and surgical decisions require qualified medical professionals.**

---

## Step-by-Step Expert Notes

### Step 1: Computing the Evoked Average

**What is actually happening (signal perspective):**
Each trial epoch contains the sum of two components: the true evoked response (signal) and background neural activity plus noise (noise). Assuming the noise is zero-mean and uncorrelated across trials, arithmetic averaging causes noise to sum to approximately zero while the signal (identical across all trials) adds coherently. After N trials, the signal amplitude stays constant while noise amplitude decreases proportionally to 1/sqrt(N), so the SNR ratio increases by sqrt(N).

This is a direct consequence of the Central Limit Theorem applied to the noise distribution. For example, averaging 100 trials improves SNR by a factor of 10 compared to a single trial. For MEG data, the same principle applies to magnetic field recordings in femtotesla units.

[EXPERT NOTE: The sqrt(N) SNR improvement is a theoretical maximum achieved only when noise is truly independent and identically distributed across trials. In practice, correlated noise sources — for example, cardiac artifacts that repeat at a rate unrelated to the stimulus, or alpha-band oscillations that may be phase-reset by the stimulus — violate the independence assumption and produce slower-than-theoretical SNR gains or systematic distortions in the average. Always inspect individual trials before committing to averaging.]

**Common mistakes:**
The most consequential mistake is averaging MEG data across runs where the participant's head position changed between runs. In MEG, sensors are fixed to the helmet; if the head moves by even a few millimeters, the same brain source projects to different sensor patterns in each run. Averaging sensor-space signals across runs with different head positions blurs the spatial topography of the evoked response and can produce artifactual amplitude reductions or shifts in component latency. Brainstorm's recommended workflow (average within each run first, then handle cross-run combination separately) mitigates this risk.

A second common mistake is forgetting that the arithmetic average destroys all information about trial-to-trial variability. If you are interested in whether the N100 amplitude grows larger across trials (habituation) or in single-trial ERP features for brain-computer interface applications, the average is not the correct output — you need the individual trials.

**SEEG-specific notes:**
For SEEG depth electrode recordings, averaging is most commonly applied in two contexts. First, when a patient performs a cognitive task with repeated stimuli, the same ERP averaging logic applies to intracranial recordings, producing extremely clean local field potentials with near-single-trial SNR due to the close proximity of SEEG contacts to the generating tissue (signal amplitude is 10–100 times higher than scalp EEG). Second, and more relevant to epilepsy, spike-triggered averaging uses detected interictal epileptiform discharges as the "events," aligning all epochs to the spike peak to reveal the consistent network pattern across channels. [CONTENT GAP: The tutorial does not describe the spike-triggered averaging workflow. See expert notes in the Epilepsy-Specific Pitfalls section below.]

**Epilepsy connection:**
In temporal lobe epilepsy research, ERP averaging serves a dual role: it reveals whether auditory processing (N100, MMN) is intact — biomarkers of cortical function that may be disrupted by the seizure onset zone — and it provides a framework for spike-triggered averaging of interictal discharge networks that is directly relevant to epileptogenic zone delineation. [RESEARCH AND EDUCATION ONLY.]

**Parameter tradeoffs:**
The arithmetic average (Function parameter) is appropriate for standard evoked response analysis. Weighted average (using Leff values) should be used when combining averages across sessions or subjects with unequal trial counts, because it ensures that averages computed from more trials contribute proportionally more to the grand average. Using unweighted arithmetic mean of subject-level averages when subjects have very different trial counts can give disproportionate weight to data-poor subjects.

---

### Step 2: Grouping Options for Averaging

**What is actually happening (signal perspective):**
This step is not a signal processing step per se — it is a data partitioning decision that determines which trials are pooled together before averaging. However, the choice of partition has real signal processing consequences: pooling across conditions (wrong choice) creates a contaminated average that mixes the two stimulus-evoked responses; pooling across runs with different head positions (MEG, wrong choice) creates the blurred-topography artifact described in Step 1.

[EXPERT NOTE: "By trial group (folder)" is the correct default for within-subject, within-condition averaging because it respects the experimental design. The trial group label (e.g., "standard," "deviant") is the condition tag applied at epoching; the folder corresponds to the acquisition run. Choosing "By folder" instead would average all conditions within a folder together, which would be scientifically incorrect for a two-condition oddball paradigm.]

**Common mistakes:**
The most subtle grouping error is using "By subject" when "By trial group (subject average)" is needed. The former ignores condition labels and creates one average per subject containing all conditions mixed together. The latter creates one average per condition per subject. Always verify group membership by checking the output file count against expectations (number of subjects times number of conditions).

**Epilepsy connection:**
For multi-patient epilepsy group studies, the grand average options ("By trial group (grand average)") are used to compute population-level ERP responses across patients. This requires that all patients performed the same task, have the same event labels, and that conditions are directly comparable across patients — a non-trivial requirement when patients have different seizure onset zones, medication regimens, or cognitive impairments. [RESEARCH AND EDUCATION ONLY.]

**Parameter tradeoffs:**
Grand averaging across subjects should always use weighted averaging (with Leff) to account for inter-subject differences in clean trial counts. In epilepsy patient cohorts, trial counts are often substantially lower than in healthy controls due to frequent artifacts from interictal discharges occurring within epochs — making weighted averaging even more important.

---

### Step 3: Visual Exploration of Averaged Response

**What is actually happening (signal perspective):**
The butterfly view displays all channels simultaneously as overlaid time series. After averaging, each channel's trace represents the mean evoked response at that sensor location. Remaining channel-to-channel amplitude differences reflect the spatial topography of the evoked sources and the channel's position relative to those sources.

The 40 Hz low-pass filter applied during visualization (not during averaging itself — this is a display-only filter in the Filter tab) serves to remove residual high-frequency noise that survived averaging. After averaging 50–100 trials, low-frequency evoked components are cleanly resolved, but high-frequency fluctuations remain and can obscure peak identification. A 40 Hz low-pass is appropriate for visualizing standard ERP components (P50, N100, MMN, P300) because all of these components have dominant energy below 30 Hz.

[EXPERT NOTE: The 40 Hz low-pass applied during visualization does not alter the saved average file. This is an important distinction from offline filtering applied before epoching. If you later process the averages for source estimation or time-frequency analysis, the saved files contain the unfiltered data. Be aware that applying a low-pass filter after epoching and averaging, even for visualization, introduces edge effects and slight latency shifts that differ from zero-phase offline filtering applied to the continuous raw recording.]

Global Field Power (GFP) is the standard deviation of all sensor values at each time point. It is reference-independent for EEG (because adding a constant to all channels shifts their mean but not their standard deviation). For MEG, GFP depends on sensor geometry because the field distribution integrates differently across different gradiometer/magnetometer configurations. GFP peaks identify time points where the evoked response has maximum spatial coherence across sensors — these correspond well to canonical ERP component latencies.

**Common mistakes:**
A frequent visualization mistake is interpreting amplitude differences between sensors in butterfly view as reflecting true source amplitude differences. The apparent amplitude at any sensor is the projection of all underlying sources onto that sensor's geometry — sensors far from the primary source will appear to have smaller responses, not because the source is weaker there, but because of projection geometry. Topographic maps should always accompany butterfly views for spatial interpretation.

**SEEG-specific notes:**
For SEEG data averaged in Brainstorm, butterfly view shows all bipolar contact pairs simultaneously. Because SEEG signals are inherently local (recording from tissue between two adjacent contacts, typically 3–5 mm apart), GFP computed across all SEEG channels has a different interpretation than for scalp EEG: it reflects the aggregate local activation across all sampled brain regions, not a spatially coherent scalp topography. SEEG averages should be interpreted contact-by-contact rather than as a whole-scalp distribution.

**Epilepsy connection:**
When inspecting averaged responses in epilepsy patients, event markers in the average file (the "Keep all event markers" option from Step 1) can flag whether any artifact categories (blinks, muscle bursts, interictal spikes) survived the trial rejection process and contributed to the average. If spike events appear within the averaged epoch window, those trials should have been rejected. Residual spike contamination in ERP averages produces distortions that can be mistaken for genuine cognitive ERP components.

**Parameter tradeoffs:**
Lowering the display low-pass filter below 40 Hz (e.g., to 20 Hz) produces smoother, more readable traces for long-latency components (MMN, P300) but eliminates the P50 and N100 fine structure. Raising it above 40 Hz preserves gamma-band components but introduces more noise visually. For high-frequency oscillation (HFO) analysis on SEEG averages, no low-pass filter should be applied during visualization; the display must extend to the full recording bandwidth (250–1000 Hz). [EXPERT NOTE: HFO analysis on SEEG averages is investigational and requires sampling rates of at least 1000 Hz with no pre-averaging low-pass filtering below the HFO band. RESEARCH AND EDUCATION ONLY.]

---

### Step 4: Interpreting ERP Components

**What is actually happening (signal perspective):**
ERP components (P50, N100, P200, MMN, P300) are named by polarity (P = positive, N = negative at midline/vertex electrodes in standard 10-20 EEG) and nominal latency in milliseconds. Each component reflects a different stage of auditory stimulus processing generated by different neural populations.

- **P50 (~50 ms):** Generated in primary auditory cortex (Heschl's gyrus, Brodmann areas 41/42). Reflects early sensory gating. In the auditory oddball paradigm, P50 appears for both standard and deviant stimuli because it precedes cognitive processing.
- **N100 (~95–100 ms):** Generated in superior temporal gyrus and secondary auditory cortex. The dominant early auditory response. The MEG equivalent (N100m or M100) has strong correspondence because the tangentially-oriented auditory cortex generators project well to MEG sensors. Amplitude reflects auditory cortex responsiveness.
- **P200 (~170 ms):** Less well-characterized source. Reflects continued sensory processing. Tends to be stronger for standard stimuli, possibly because the standard-specific processing history modulates the response.
- **MMN (~230 ms, deviant only):** Mismatch Negativity. Generated primarily in superior temporal plane (auditory cortex) with additional frontal contributions. Reflects automatic change detection by a predictive auditory memory system. The MMN is computed as the difference wave: deviant minus standard ERP. It does not require active attention and persists even during sleep, making it a valuable clinical research tool for assessing auditory cortex function in unresponsive or cognitively impaired patients.
- **P300 (~300 ms, deviant only):** Generated by a distributed network including parietal cortex and hippocampus. Reflects cognitive processes: attention, context updating, decision-making. The P300 has poor MEG correspondence because many of its generators are radially oriented (which are invisible to MEG but detectable by EEG). This is a key example of the complementary sensitivity of EEG and MEG.

[EXPERT NOTE: The EEG polarity convention (positive up or positive down) varies between research traditions. Brainstorm uses positive-up convention by default for EEG displays. MEG displays follow magnetic field conventions. Always confirm the polarity convention when comparing ERP literature across laboratories.]

**Common mistakes:**
Comparing ERP amplitudes between conditions without setting a common amplitude scale (the [=] button) produces visually misleading differences. A 100 nAm response in both conditions looks identical on properly scaled axes but can appear dramatically different if each panel auto-scales independently. This is an especially common error in presentations and publications and should be caught during data quality review.

A subtler mistake: the tutorial notes that event markers in averages flag artifacts. If the average file contains "blink" or "muscle" event markers within the epoch window, those trials should have been rejected before averaging. Their presence does not mean the average is contaminated — it means those event types occurred during those trials, and whether the trial was excluded depends on whether it was tagged as bad before averaging.

**SEEG-specific notes:**
For SEEG recordings during auditory oddball tasks in epilepsy patients (a research paradigm used in some centers for cognitive mapping), intracranial ERP components can be recorded directly from auditory cortex (Heschl's gyrus contacts), hippocampus (relevant to P300/memory encoding), and frontal lobe (MMN frontal component). Latencies and amplitudes may differ from scalp EEG because SEEG records local field potentials from the tissue immediately surrounding the contacts, not volume-conducted signals from distant generators.

**Epilepsy connection:**
MMN amplitude is reduced in temporal lobe epilepsy patients, particularly when the seizure onset zone involves the superior temporal plane. N100 amplitude may be reduced or delayed ipsilateral to mesial temporal sclerosis. P300 latency prolongation correlates with cognitive impairment severity and has been proposed as a noninvasive biomarker of subclinical seizure burden. [RESEARCH AND EDUCATION ONLY — these relationships are established in the research literature but should not be used for individual clinical decisions without qualified medical evaluation.]

**Parameter tradeoffs:**
The tutorial emphasizes visual, qualitative component identification rather than formal peak-picking algorithms. In research practice, component amplitudes and latencies are typically measured by automated peak detection within predefined time windows (e.g., N100 = most negative sample between 80–130 ms), with manual verification. Using visual inspection alone introduces measurer bias, particularly for the MMN which is computed from the deviant-minus-standard difference wave rather than the deviant average alone.

---

### Step 5: Handling Bad Channels in Averages

**What is actually happening (signal perspective):**
Brainstorm computes each channel's average independently, using only the trials in which that channel was marked as good. This means different channels can have different effective trial counts (Ni) contributing to their averages. The file-level Leff is set to Nmax = max(Ni) across all channels, which represents the highest trial count used for any channel in the file.

The consequence is asymmetric SNR across channels: a channel good in all 80 trials has sqrt(80) times the single-trial SNR, while a channel good in only 20 trials has sqrt(20) times the single-trial SNR. The ratio of their SNRs is sqrt(80/20) = 2. This 2-fold SNR difference can manifest as apparently lower amplitude in the noisy channel, which could be misinterpreted as a topographic feature of the response rather than a data quality artifact.

[EXPERT NOTE: This asymmetric-SNR property of Brainstorm's averaging behavior is scientifically valid (it uses all available data) but requires user awareness when interpreting topographic amplitude maps from averages. If a focal amplitude reduction in the topography corresponds to a channel that was frequently bad in individual trials, the reduction may reflect SNR differences rather than a genuine source topography feature. Always check the trial counts per channel before interpreting topographic maps from averages.]

**Common mistakes:**
Not being aware that Leff in the average file header reflects the maximum good-trial count across channels, not the count for every channel. If you later use this average in weighted grand averaging, the weighting will be based on Nmax, which may overestimate the effective information content for the bad channels.

**SEEG-specific notes:**
In SEEG recordings, individual contacts may have systematically high noise across all trials due to contact impedance issues, proximity to bone or air cavities, or placement in CSF pools rather than grey matter. For these contacts, the average will be computed from very few (or zero) good trials, producing unreliable averages. Before interpreting SEEG averages, always inspect the per-channel trial counts and treat channels with fewer than approximately 20 good trials with caution. [CONTENT GAP: No published consensus exists on minimum SEEG trial count for reliable spike-triggered averaging.]

**Epilepsy connection:**
In epilepsy research using evoked responses during interictal recording, a channel may be marked bad in a trial not because of electrode failure, but because an interictal spike occurred during that epoch. This creates a systematic bias: channels closest to the seizure onset zone tend to have more frequent interictal discharges, more rejected trials, and therefore lower effective trial counts and lower SNR in the average. This could produce artifactual amplitude reductions at seizure-onset-zone channels that mimic genuine N100 or MMN amplitude decreases. [RESEARCH AND EDUCATION ONLY.]

---

### Step 6: Selecting Equal Numbers of Trials

**What is actually happening (signal perspective):**
Trial count directly determines SNR via the sqrt(N) rule. If the deviant condition has 80 trials and the standard condition has 200 trials, the deviant average has sqrt(80/200) = 0.63 times the SNR of the standard average. Any amplitude difference between conditions is then partly confounded by this SNR asymmetry — a smaller deviant average amplitude could reflect fewer trials rather than a weaker neural response.

The "Select uniform number of trials" process addresses this by randomly (or systematically) subsampling the larger condition down to match the smaller one. The subsampling algorithm options have different statistical properties: random subsampling is unbiased but introduces stochastic variability (different seeds give different results); uniformly distributed subsampling (round(linspace(1, Nf, Ns))) is deterministic and covers the full temporal range of the recording, avoiding biases from learning effects, fatigue, or alertness changes over time.

[EXPERT NOTE: Uniformly distributed trial selection is generally preferable to random selection for most ERP research because it better samples the full recording session. This minimizes bias from temporal stationarity violations — for example, if alpha power increases over the session (drowsiness), uniform selection prevents all selected trials from being drawn from the early alert phase. However, if the session contains a specific artifact-free period and you want to select only from that period, manual selection or First/Last selection may be more appropriate.]

**Common mistakes:**
The tutorial explicitly flags the most common mistake: running the trial selection process without immediately connecting it to an averaging step in the pipeline. The selection process only flags trials — it does not average them. In Brainstorm's process pipeline, the selection output must flow directly into the averaging process. Forgetting to add the average step means the selection is discarded.

A second common mistake is setting the target trial count manually (not using 0 for auto-minimum) without checking the actual distribution of good trial counts across conditions and runs. If one run for one condition has only 30 good trials, manually setting 50 trials will fail for that condition.

**Epilepsy connection:**
In epilepsy patient cohorts, trial count imbalance between conditions is often severe because interictal discharges occur unpredictably and can cause large fractions of epochs to be rejected in some conditions but not others. For example, if the seizure onset zone is in temporal lobe and the auditory oddball paradigm produces N100 responses in the same region, temporal lobe interictal activity may corrupt more N100-relevant epochs than frontal lobe conditions. Balancing trial counts is essential before making any between-condition amplitude comparisons in these datasets. [RESEARCH AND EDUCATION ONLY.]

**Parameter tradeoffs:**
The cost of trial count balancing is statistical power: discarding good trials reduces SNR by sqrt(discarded/total). If the standard condition has 200 trials and the deviant has 50, balancing to 50 trials reduces the standard's SNR to sqrt(50/200) = 0.5 of its maximum, quadrupling the variance of the standard average. In small epilepsy cohorts where every trial is precious, this tradeoff may be unacceptable. In such cases, consider reporting unbalanced results with explicit documentation of trial count differences rather than discarding data.

---

### Step 7: Standard Error Computation and Display

**What is actually happening (signal perspective):**
The standard error (SE) stored in the average file's Std field quantifies how variable the single-trial responses are around the mean. Mathematically, SE = SD / sqrt(N), where SD is the across-trial standard deviation and N is the trial count. The SE is smaller when (a) more trials are available (averaging is more effective) or (b) single-trial responses are more consistent.

In Brainstorm's display, the grey shaded region around the butterfly traces shows the maximum SE across all sensors at each time point. This is a conservative representation — the widest band corresponds to the most variable sensor. For per-channel SE inspection, individual channels must be selected.

[EXPERT NOTE: Standard error, not standard deviation, is the appropriate measure for quantifying uncertainty in the estimated mean ERP. The standard deviation describes the spread of single trials (which is large and expected for EEG data), while the SE describes uncertainty in the mean estimate (which decreases with more trials). When comparing ERP amplitude between conditions, SE-based confidence intervals or t-tests on trial-level amplitudes are statistically appropriate. Reporting SD bands around ERP means is a common but technically incorrect practice found in older ERP literature.]

**Common mistakes:**
Interpreting overlapping SE bands in butterfly view as evidence that two conditions are not statistically different requires caution. SE bands in butterfly view reflect within-condition variability, not the correlation between conditions. If the same subjects contributed to both conditions (within-subject design, which is the case for the auditory oddball paradigm), the conditions are correlated at the subject level, and paired statistics have substantially more power than the SE band comparison would suggest. Overlapping SE bands do not rule out a significant paired t-test.

**SEEG-specific notes:**
For SEEG spike-triggered averages, the SE across spikes can be very small (tight SE bands) even with only 20–30 spikes, because interictal discharges from a given focus tend to be morphologically stereotyped — the same source generating similar waveforms on each occurrence. Narrow SE bands in a spike-triggered SEEG average are therefore expected and do not by themselves validate that the average represents a "clean" epileptic discharge rather than an artifact. Always verify by inspecting individual spike trials before interpreting the average.

**Epilepsy connection:**
SE computation and display is particularly valuable when comparing ERP amplitudes between epilepsy patients and controls, or between pre- and post-surgical recordings. Wide SE bands indicate high trial-to-trial variability, which in epilepsy patients may reflect intermittent subclinical seizure activity, medication state fluctuations, or postictal cognitive effects — all of which are clinically meaningful but confound standard ERP interpretation. [RESEARCH AND EDUCATION ONLY.]

**Parameter tradeoffs:**
The choice between "Arithmetic average + Standard error" and "Arithmetic average + Standard deviation" as the output function determines what is stored in the Std field and displayed as the shaded band. For most research purposes, standard error is preferable because it scales with trial count and reflects estimation uncertainty. Standard deviation is appropriate when the goal is to characterize single-trial variability (e.g., for power analysis or single-trial classification tasks).

---

## Key Signal Processing Concepts Introduced

**Evoked response / Evoked potential / Evoked field**
The time-locked average brain electrical (ERP) or magnetic (ERF) response to a repeated stimulus. The fundamental assumption is stationarity: the true neural response is identical across trials, and only the noise varies. Violations of this assumption — response adaptation, habituation, learning, attention fluctuations, or state-dependent amplitude modulation — reduce the validity of the average as a representation of any individual trial's response. In epilepsy research, stationarity may be violated by postictal cognitive suppression affecting some trials but not others.

**SNR improvement by sqrt(N)**
The theoretical rate of SNR increase with trial averaging, derived from the Central Limit Theorem applied to zero-mean independent noise. The sqrt(N) law means that quadrupling trial count doubles SNR. In practice, SNR gains plateau when the noise floor is dominated by biological sources (e.g., cardiac or muscle artifacts) that are not eliminated by averaging. This plateau is typically reached around 100–200 trials for scalp EEG, but may be reached sooner in SEEG recordings where the close-proximity signal is already high.

**Global Field Power (GFP)**
The spatial standard deviation of sensor values at each time point. GFP is reference-independent for EEG because it computes deviations from the spatial mean rather than from any single reference channel. GFP peaks correspond to moments of maximum spatial coherence in the evoked response and are used to objectively define ERP component latencies without reference electrode bias. For MEG, GFP computation is mathematically equivalent but the interpretation depends on sensor array geometry. [UNCERTAIN: the exact normalization convention for MEG GFP in Brainstorm has not been independently verified from the source code.]

**Leff (effective number of averages)**
The trial count associated with an averaged file, used as a weight in subsequent weighted averaging operations. Leff ensures that when combining averages computed from different numbers of trials (e.g., two runs of an experiment, or two sessions), the contribution of each average to the combined output is proportional to its statistical precision. Using unweighted arithmetic mean of averages with different Leff values is equivalent to pretending both averages were based on equal data — a bias that is small when Leff values are similar but becomes large when one condition has far fewer clean trials.

**Weighted average**
An averaging scheme where each input file's contribution is scaled by its Leff value: mean = sum(Leff_i * x_i) / sum(Leff_i). This is equivalent to treating each input as if it were Leff_i individual trials and computing the arithmetic mean of all implied trials. Weighted averaging should be used for cross-run or cross-session averaging (within a subject), where different runs may have different numbers of clean trials. It should NOT be used for grand averaging across subjects (between subjects), where the goal is to weight each subject equally regardless of trial count.

**Mismatch Negativity (MMN)**
An ERP component appearing approximately 150–250 ms after an unexpected deviant stimulus embedded in a sequence of standard stimuli (the auditory oddball paradigm). The MMN is generated primarily in the superior temporal plane (bilateral auditory cortex) with additional contributions from frontal cortex. Crucially, the MMN does not require active attention — it can be elicited even in sleeping, anesthetized, or unconscious participants. This makes it a research tool for probing auditory cortex function in patients who cannot follow task instructions, including some epilepsy patients. The MMN is computed as the difference wave (deviant minus standard), not from the deviant average alone. [EXPERT NOTE: The MMN in the deviant average is contaminated by the standard ERP response; only the difference wave isolates the mismatch-specific neural activity.]

---

## Pitfalls Specific to Epilepsy Datasets

- **Interictal discharge contamination of epochs:** In epilepsy patients recorded during task performance, interictal spikes may occur within trial epochs. If these are not detected and rejected before averaging, they distort ERP waveforms — particularly at channels overlying the seizure onset zone. The resulting distortion can resemble genuine ERP components (sharp deflections at latencies that match the post-stimulus window) but represents epileptiform, not cognitive, activity.

- **Asymmetric trial rejection between conditions:** If interictal discharges are more frequent during certain conditions (e.g., if the auditory stimuli partially suppress or facilitate spiking), trial rejection rates will differ between conditions. This creates confounded comparisons: a smaller N100 in the deviant condition might reflect fewer clean trials rather than smaller auditory cortex activation.

- **Seizure onset zone ipsilateral to auditory cortex:** In temporal lobe epilepsy patients, the seizure onset zone is often in or adjacent to the auditory cortex (superior temporal gyrus/Heschl's gyrus). N100 and MMN responses from this region may be reduced or delayed not as a primary effect of the epilepsy, but as a secondary effect of the structural lesion (mesial temporal sclerosis, focal cortical dysplasia) or the postictal state of nearby cortex. Attributing ERP amplitude changes to "epilepsy" without controlling for structural substrate is a common interpretive error. [RESEARCH AND EDUCATION ONLY.]

- **Post-ictal recording:** If a patient had a seizure close to the recording session, postictal cognitive suppression will reduce P300 amplitude and prolong latency across all conditions, confounding between-patient comparisons. Recording sessions should document time-since-last-seizure and this should be included as a covariate in group analyses.

- **Spike-triggered averaging: morphology variability:** Interictal discharges from a given focus are not perfectly stereotyped — spike morphology, amplitude, and propagation pattern vary across occurrences. Averaging spikes without first clustering them by morphology may produce a "mean spike" that does not correspond to any individual spike's network pattern. Morphology-based spike clustering before averaged averaging is preferable for characterizing spike propagation networks in SEEG. [CONTENT GAP: Brainstorm does not currently provide automated spike morphology clustering; external tools are required.] [RESEARCH AND EDUCATION ONLY.]

- **Averaging across multiple seizure types:** Epilepsy patients may have multiple interictal discharge types (focal vs. propagated, involving different networks). Averaging across all discharge types without type-sorting will produce an uninterpretable composite. Spike sorting by anatomical distribution (which SEEG contacts are involved) is a prerequisite for meaningful spike-triggered averaging.

- **Minimum trial count for stable SEEG averages:** [CONTENT GAP: No published consensus exists on minimum interictal spike count needed for a stable spike-triggered SEEG average. In evoked response research, 30–50 trials are typically cited as a minimum for reliable ERP estimation. For interictal spikes, which have higher amplitude and more stereotyped morphology, fewer events may suffice, but this has not been rigorously established in the literature. [CITATION NEEDED: minimum spike count for stable SEEG averages].] Use trial count as a quality flag and interpret averages based on fewer than 20 events with caution.

---

## Expert Notes on Brainstorm Implementation

**Leff field and weighted averaging:** Brainstorm stores Leff in each average file's metadata. When performing grand averaging across sessions or subjects, always verify that the "Weighted average" option correctly reads Leff from input files. Manually created or imported files may not have valid Leff fields, causing weighting to default to equal weighting.

**Display filter vs. processing filter distinction:** The 40 Hz low-pass filter applied in the Filter tab during visualization is a display-only operation — it does not modify the saved average file. This is a feature, not a limitation: the saved file retains full bandwidth for downstream analyses (source estimation, time-frequency). However, users accustomed to other software (EEGLAB, FieldTrip) may expect visualization filters to reflect the actual data state. Always check whether a filter shown in the display header is display-only or was applied during processing.

**Standard error vs. standard deviation storage:** The Std field in the output average file stores whichever quantity was selected during averaging (SE or SD). Brainstorm's process pipeline does not re-label the field based on which was selected. Users combining averages from different sessions should ensure the same function was used throughout. Mixing SE from one session with SD from another in a weighted grand average would produce uninterpretable results.

**Event markers in averages:** The "Keep all event markers" option during averaging copies event markers from individual trials into the average file. This is useful for quality control — it allows post-hoc inspection of which event types occurred within the averaged epoch window. However, it does not mean those events contaminated the average; it only means those events occurred in good trials. The trial was included in the average because it was not marked bad, regardless of what events it contained.

**MEG cross-run averaging in sensor space:** Brainstorm warns against averaging MEG sensor-space data across runs with different head positions. The recommended workflow is: (1) average within each run in sensor space, (2) compute source estimates for each run's average, (3) average source estimates across runs. Source space is anatomy-referenced and therefore invariant to head position. This workflow requires that source estimation (Tutorial 22) be completed before cross-run combination.

**GFP display toggle:** GFP is hidden by default in butterfly view and must be toggled via Extra > Show GFP. GFP should be examined for every average as a quality metric — a flat GFP indicates no consistent spatial structure in the evoked response (possible averaging failure or data quality problem), while multiple narrow GFP peaks correspond to the expected ERP component sequence.

---

## Pitfalls Summary Table

| Pitfall | Stage | Consequence | Mitigation |
|---|---|---|---|
| Interictal spike in epoch | Pre-averaging | ERP distortion at SOZ channels | Spike detection and rejection before averaging |
| MEG cross-run sensor average | Averaging | Topographic blurring | Average within run; combine in source space |
| Unbalanced trial counts | Averaging | Confounded condition comparison | Select uniform trial counts before averaging |
| No weighted average for cross-session | Grand averaging | Bias toward data-poor sessions | Use weighted average with Leff |
| 40 Hz display filter confused with processing filter | Visualization | Incorrect assumptions about downstream data | Confirm filter type in file header |
| Post-ictal recording | Data collection | P300 amplitude/latency confound | Document time-since-last-seizure; use as covariate |
| Mixed spike morphologies | Spike-triggered averaging | Uninterpretable composite average | Cluster spikes by morphology before averaging |

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All claims about seizure onset zones, surgical outcomes, or drug resistance are for research and education purposes only.
No output from this document should be used for individual patient management.
