---
agent: epilepsy-clinician
source_tutorial: artifactsdetect
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 12 — Artifact Detection

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**

---

## Clinical Motivation

Artifact detection is not a housekeeping step. In epilepsy research and pre-surgical evaluation pipelines, the decision of what constitutes an artifact versus a genuine epileptic signal is one of the most consequential choices an analyst makes. Errors in either direction carry real costs:

- **False artifact marking** (labeling an epileptic spike or seizure-onset discharge as artifact) removes clinically meaningful signal from the analysis. In an automated pipeline, this can systematically suppress ictal or interictal activity — the very events the study is designed to detect.
- **Missed artifact** (leaving cardiac, ocular, or movement contamination in the data) introduces spurious signal that can be misinterpreted as epileptiform discharge or, in connectivity analyses, as false functional coupling between brain regions.

In the pre-surgical evaluation context, these errors are not merely statistical inconveniences. They affect seizure onset zone localization, network characterization, and ultimately — through downstream analyses — the clinical hypothesis that guides an invasive SEEG implantation strategy.

This tutorial covers automated detection of cardiac (ECG) and ocular (EOG) artifacts in MEG recordings, with a generalizable threshold-based framework. The principles extend directly to scalp EEG epilepsy monitoring and SEEG recordings.

**Where this fits in pre-surgical evaluation:** This step belongs to the data cleaning phase that precedes all quantitative analyses. It is relevant to both Phase I (non-invasive: scalp EEG long-term monitoring, MEG source analysis) and to post-hoc processing of Phase II SEEG recordings for connectivity and network analysis.

---

## Step-by-Step Clinical Notes

### Step 1: Visual Identification of Artifacts

**Clinical relevance:** Before any algorithm runs, the clinician or researcher must establish ground truth by visual inspection. This is not optional in epilepsy recordings. The fundamental challenge in epilepsy EEG and SEEG is that normal artifact morphologies — particularly cardiac artifacts — can closely resemble epileptic sharp waves and spikes in certain electrode configurations.

Cardiac artifact in scalp EEG appears as a broad, rhythmically recurring positive or negative deflection, most prominent over temporal and posterior electrodes. In SEEG recordings with deep mesial temporal electrodes (e.g., amygdala, hippocampus contacts), the cardiac field is particularly strong due to proximity to major vascular structures. The QRS-locked artifact can appear as a sharp, spike-like waveform on individual contacts — morphologically similar to hippocampal interictal epileptiform discharges (IEDs). An experienced epileptologist distinguishes these by their strict time-locking to the ECG channel, their field distribution across contacts, and the absence of after-going slow wave. Automated detectors that operate without ECG reference are at risk of conflating the two.

[EXPERT NOTE: In SEEG recordings from mesial temporal structures, cardiac artifact amplitude can reach 100–500 microvolts on individual contacts, which is within the amplitude range of genuine interictal spikes. Visual review with simultaneous ECG display is essential before interpreting any sharp-wave activity on deep temporal contacts.]

**Pre-surgical evaluation phase:** Phase I and Phase II (applicable to both scalp EEG and SEEG).

**Syndrome-specific notes:** Most critical in TLE (Temporal Lobe Epilepsy) with mesial involvement, where hippocampal and amygdala contacts are in close proximity to cardiac field sources. Also relevant in FLE (Frontal Lobe Epilepsy) for ocular artifact discrimination, as frontal lobe spikes and blink artifacts both produce large frontal field distributions.

**Drug resistance context:** Not directly applicable at this step.

---

### Step 2: Detect Heartbeats

**Clinical relevance:** Automated cardiac event detection using the ECG reference channel is a prerequisite for SSP (Signal Space Projection) or ICA-based cardiac artifact cleaning — the standard approach in MEG/EEG epilepsy studies. The quality of downstream spike detection and source localization depends on the completeness and accuracy of this detection step.

The critical clinical concern here is the **false positive artifact mark near genuine epileptic events.** If an epileptic discharge happens to coincide with a cardiac cycle — which is statistically probable in patients with frequent interictal discharges — the artifact removal step may attenuate or distort the genuine spike waveform. This is particularly problematic in patients with high IED rates (>1 spike/min), which are common in drug-resistant TLE.

[EXPERT NOTE: No published standard exists for how to handle the overlap between cardiac artifact cleaning windows and genuine interictal discharge timestamps. The practical recommendation in epilepsy MEG literature is to inspect SSP-cleaned data visually around known IED events to confirm that spike morphology has not been degraded. This is an investigational best practice, not a validated clinical standard.]

The reported detection rate (77 bpm average, 464 events in 360 seconds) provides an internal sanity check. In a resting adult, expected heart rate is 60–100 bpm; values outside this range during a research recording should prompt manual review of the ECG channel for signal quality issues.

**Pre-surgical evaluation phase:** Phase I (MEG, scalp EEG). Phase II (SEEG post-processing for connectivity analysis — cardiac artifact is less prominent in SEEG due to common-reference configurations but remains detectable, particularly on contacts near vascular structures).

**Syndrome-specific notes:** All focal epilepsy syndromes. High-IED-rate syndromes (mesial TLE, Rasmussen encephalitis) carry the greatest risk of overlap between artifact detection windows and genuine epileptic events.

**Drug resistance context:** Not directly applicable at this step, but high IED rate is a feature of drug-resistant epilepsy (DRE). Under the ILAE 2010 definition, DRE is defined as "failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules to achieve sustained seizure freedom." High IED burden in DRE patients increases the probability of artifact-IED temporal overlap, which is an investigational concern rather than an established clinical problem.

---

### Step 3: Detect Eye Blinks

**Clinical relevance:** Ocular artifact is a major confound in frontal lobe epilepsy research. The blink artifact distribution — large amplitude, frontal maximum, bilateral — closely resembles the scalp field of a genuinely bifrontal or frontal-dominant spike discharge. In automated spike detection systems that rely on amplitude thresholding or topographic templates, blink artifacts are among the most common sources of false positive IED detections.

[EXPERT NOTE: Published studies on automated IED detection report false positive rates that vary widely (10–60% depending on algorithm and patient population). A substantial proportion of false positives in frontal montages are blink artifacts. [CITATION NEEDED: systematic review of automated IED detection performance, e.g., Barkmeier et al. or Jing et al.] This is an active area of research and the figures are not standardized across centers.]

In clinical EEG long-term monitoring for pre-surgical evaluation, technologists are trained to prompt patients to close their eyes or blink during inter-trial periods to allow manual artifact identification. In unattended overnight recordings, blink artifact contamination is unavoidable and automated detection is the only scalable approach.

The VEOG vs. HEOG distinction is clinically important: HEOG captures lateral saccades, not blinks. Using HEOG as the blink reference channel would produce a systematically biased detection — missing vertical blink events and potentially flagging horizontal eye movements instead. [UNCERTAIN: Brainstorm source documentation does not specify whether HEOG is offered as an alternative in the blink detection dialog; the tutorial specifies VEOG.]

**Pre-surgical evaluation phase:** Phase I (scalp EEG, MEG). Not typically applicable to Phase II SEEG (no ocular artifact in deep brain electrodes, though scalp EOG channels may still be recorded concurrently in combined SEEG-scalp EEG setups).

**Syndrome-specific notes:** Most critical in FLE. Also relevant in occipital lobe epilepsy (OLE), where the distinction between occipital spikes and saccade-related artifacts requires careful HEOG/VEOG analysis.

---

### Step 4: Remove Simultaneous Blink and Heartbeat Events

**Clinical relevance:** This step is an algorithmic hygiene measure with indirect clinical significance. Composite artifact events — where a blink and a cardiac event co-occur within 250 ms — create waveforms that do not belong cleanly to either artifact class. Including them in SSP training data produces spatial filters that are contaminated mixtures, potentially degrading the cleaning of both artifact types.

The 250 ms exclusion window is a parameter choice, not a physiologically derived constant. [UNCERTAIN: The tutorial does not cite a source for the 250 ms value; it appears to be a reasonable practical choice but the optimal window has not been systematically validated in published literature to the author's knowledge.]

In patients with autonomically driven blink-heart coupling (e.g., patients with autonomic seizures or post-ictal bradycardia), the simultaneous event rate may be higher than in a healthy volunteer, leading to more aggressive removal of cardiac events. This could reduce the number of cardiac events available for SSP computation below the recommended minimum. Analysts should verify the post-removal event count is sufficient.

**Pre-surgical evaluation phase:** Phase I (MEG, scalp EEG processing).

**Syndrome-specific notes:** Consider in patients with autonomic seizures (e.g., Panayiotopoulos syndrome, insular epilepsy) where ictal and post-ictal heart rate changes may alter the blink-cardiac co-occurrence rate during monitoring.

---

### Step 5: Batch Processing Across Recording Runs

**Clinical relevance:** Methodological consistency across runs is a quality standard in epilepsy research. Pre-surgical EEG studies typically involve multi-day recordings. If artifact detection parameters drift between runs — even subtly — the resulting cleaned datasets are not comparable, introducing systematic bias into any across-run analysis (e.g., IED rate comparison between sleep and wakefulness, or between pre- and post-medication states).

For SEEG recordings used in connectivity analyses, inconsistent artifact handling across electrode arrays or recording sessions can produce spurious apparent changes in functional connectivity that are actually cleaning artifacts rather than genuine brain network differences.

**Pre-surgical evaluation phase:** Applicable to all multi-session Phase I and Phase II recordings.

**Syndrome-specific notes:** Particularly important in frontal lobe epilepsy with nocturnal predominance, where artifact characteristics (muscle tone, movement) may differ substantially between daytime and overnight recording runs.

---

### Step 6: Artifact Classification by Shape Correlation

**Clinical relevance:** Not all blink events have identical morphology, and not all cardiac artifacts have an identical waveform shape. Morphological variability in artifact events can arise from:

- Changes in electrode impedance over a long recording session
- Patient movement altering the electrode-skin contact
- Changes in cardiac axis during position changes
- In SEEG: hardware resets or amplifier saturation events that produce non-physiological waveforms

Shape-based classification separates the homogeneous majority from the atypical minority. For epilepsy research, this has a secondary benefit: atypical events that do not cluster with the main artifact morphology may occasionally represent genuine epileptic events that were mis-detected by the amplitude-threshold algorithm. These outliers warrant visual inspection before being discarded.

[EXPERT NOTE: The 0.8 correlation threshold for event clustering is a default that may require adjustment in epilepsy recordings. A lower threshold groups more heterogeneous events together (reducing false negatives in artifact classification); a higher threshold is more selective. The optimal threshold for epilepsy recordings is not established in published literature. [CITATION NEEDED: validation of shape correlation thresholds for artifact classification in clinical EEG/MEG]]

**Pre-surgical evaluation phase:** Phase I (MEG, scalp EEG post-processing).

**Syndrome-specific notes:** Relevant in FCD (Focal Cortical Dysplasia), where IEDs can have variable morphology and may be inadvertently clustered with artifact categories if frequency-band overlap exists.

---

### Step 7: Custom Event Detection (Generic Threshold-Based)

**Clinical relevance:** The generic threshold-based detector is the most clinically ambiguous tool in this tutorial because it operates on the same mathematical principles as many automated IED (interictal epileptiform discharge) detectors. The critical distinction is the frequency band and threshold selection:

**Artifact detection** typically uses:
- EOG-like artifacts: 1.5–15 Hz, threshold 2 x std
- ECG-like artifacts: 10–40 Hz, threshold 4 x std

**IED detection** (purpose-built, not covered in this tutorial) typically uses:
- Spike frequency band: 20–70 Hz (or broader, up to 0.5–100 Hz depending on the system)
- Thresholds calibrated to spike amplitude relative to background

The frequency bands overlap. A poorly configured custom detector with a threshold of 2 x std across a broad band (e.g., 1–100 Hz) in a SEEG recording would flag both artifact and genuine epileptic spikes indiscriminately. This is the fundamental challenge of automated detection in epilepsy recordings.

**False positive artifact marking near seizure onset** is a clinically significant risk. At seizure onset, SEEG signals undergo characteristic changes: high-frequency oscillations (HFOs, 80–250 Hz), low-voltage fast activity (LVFA, >13 Hz), or rhythmic sharp activity. Many of these features would trigger a generic amplitude- or gradient-threshold detector. If the seizure onset period is automatically flagged as an artifact segment and excluded from analysis, the most clinically informative portion of the recording is discarded.

[EXPERT NOTE: This is a recognized problem in automated SEEG processing pipelines. The solution used in some research centers is to run artifact detection only outside of manually marked seizure periods, or to use seizure-specific detection algorithms that explicitly exclude the peri-ictal window from artifact marking. No universally accepted protocol exists for this; it represents an active methodological challenge in the field. [CITATION NEEDED: review of automated seizure onset detection vs. artifact detection disambiguation in SEEG]]

**Pre-surgical evaluation phase:** Phase I and Phase II (with caveats as above for Phase II SEEG).

**Syndrome-specific notes:**
- **FLE:** High-amplitude muscle artifact during nocturnal hypermotor seizures overlaps spectrally with both ictal HFO and high-gamma activity. Custom threshold detection must be calibrated carefully or run only on inter-ictal segments.
- **TLE:** Ictal onset in mesial TLE often features low-amplitude fast activity that may not trigger amplitude detectors, reducing false-positive seizure-flagging risk but also making ictal detection unreliable by this method alone.
- **MRI-negative epilepsy (MRE):** The most sophisticated workup population. HFOs are a key biomarker under investigation. Any artifact detector that operates in the HFO band (80–500 Hz) must be evaluated against the risk of suppressing genuine HFO events. [CITATION NEEDED: Jacobs et al. on HFO detection challenges in MRE]

---

### Step 8: Troubleshooting Failed Detection

**Clinical relevance:** Detection failure in epilepsy recordings is more common than in healthy-subject MEG studies because:

1. **Patient movement during seizures** produces large-amplitude transient artifacts that can saturate amplifiers and corrupt the ECG or EOG reference channels. A saturated ECG channel will yield zero or aberrant heartbeat detections.
2. **Electrode displacement** during a seizure — particularly in agitated patients or those with hypermotor seizures — can produce contact loss on the reference channel.
3. **Ictal tachycardia** (common in temporal lobe seizures) alters the inter-beat interval and may cause the QRS detection algorithm to miss events if it assumes a fixed rate range.

[EXPERT NOTE: In ictal SEEG recordings, cardiac artifacts during the peri-ictal period may have different morphology and amplitude than interictal baseline, because ictal tachycardia changes the QRS waveform shape and because patient movement alters the electrode-body geometry. Artifact detection parameters calibrated on interictal baseline segments may not transfer reliably to peri-ictal segments. This is an investigational concern without a published standard solution.]

When automated detection fails, manual event marking (Tutorial 7: EventMarkers) is the fallback. In clinical long-term monitoring units, technologists perform manual artifact marking as standard practice — automated tools augment, not replace, human review.

**Clinical reporting of artifact rejection rates:** In research publications using EEG or SEEG data from epilepsy patients, the artifact rejection rate (proportion of recording time or events excluded due to artifact) should be reported. Unusually high rejection rates (e.g., >30% of recording time) should be noted as a potential source of selection bias, because artifacts cluster peri-ictally, and artifact-driven exclusion may systematically remove the most clinically relevant segments. [UNCERTAIN: No published consensus threshold exists for "acceptable" artifact rejection rates in epilepsy SEEG studies; reporting conventions vary by journal and field.]

**Pre-surgical evaluation phase:** Phase I and Phase II.

---

### Step 9: Other Detection Processes (Amplitude, Gradient, Movement)

**Clinical relevance:** Peak-to-peak and gradient threshold detection methods are used in SEEG pipelines for multiple purposes:

1. **Detecting electrode pops** (abrupt high-amplitude transients from electrode contact failure): gradient detection is well-suited to these events because they have an extremely steep onset slope.
2. **Detecting patient movement during SEEG telemetry:** movement creates broad-band artifact across multiple contacts, often with characteristic temporal patterns.
3. **SEEG artifact patterns from patient movement during seizures:** Seizures in SEEG patients — particularly in FLE or supplementary motor area epilepsy — may involve vigorous motor activity. This produces large-amplitude, broad-spectrum movement artifact that can obscure ictal onset. Movement artifact in SEEG has a distinctive appearance: it typically affects multiple contacts simultaneously across different electrode shafts (not following anatomical depth or proximity patterns), lacks the initial high-frequency low-voltage fast activity of true ictal onset, and does not evolve with the stereotyped spatiotemporal progression of a genuine seizure. Nevertheless, it can be very difficult to distinguish from ictal activity in individual patients.

[EXPERT NOTE: In Phase II SEEG monitoring, artifact rejection must be applied with particular caution because the purpose of the recording is to capture the seizure. Overly aggressive artifact rejection — especially during the ictal period — can render the recording uninterpretable for seizure onset zone localization. The decision of whether to include artifact-contaminated ictal segments in the analysis should involve the reviewing epileptologist, not be automated.]

The source documentation notes that peak-to-peak bad channel detection is "not always a reliable quality marker." This caution is clinically important: in an epilepsy patient, a genuinely abnormal channel (with high-amplitude epileptic activity) will appear "bad" by amplitude metrics but should not be excluded — it may carry the seizure onset signal.

**Pre-surgical evaluation phase:** Phase I and Phase II (with the cautions above for Phase II ictal recordings).

**Syndrome-specific notes:**
- **Hemispheric epilepsy (Rasmussen, porencephaly):** Progressive encephalitis in Rasmussen's causes ongoing high-amplitude activity that may chronically trigger amplitude-based artifact detectors. Threshold calibration must account for disease-related signal elevation.
- **FCD:** Subtle MRI abnormalities are accompanied by subtle EEG/SEEG changes; artifact detectors with low thresholds may produce high false-positive rates in FCD patients with low-amplitude IEDs.

---

## Surgery Outcome Evidence Base

Artifact detection as a processing step does not directly predict surgery outcomes. However, the quality of artifact cleaning affects the accuracy of all downstream analyses — source localization, connectivity, spike mapping — that inform pre-surgical hypothesis generation.

Studies on MEG-based spike source localization for pre-surgical evaluation report variable sensitivity and specificity, with outcomes dependent heavily on data quality and artifact rejection procedures. [CITATION NEEDED: systematic review of MEG spike localization in pre-surgical epilepsy evaluation, e.g., Englot et al. or Stefan et al.]

**RESEARCH AND EDUCATION ONLY. Outcome statistics are from published research; individual results vary by center, patient selection, and syndrome.**

---

## Drug Resistance Research Context

Artifact detection methodology is not itself a biomarker of drug resistance. However, it is a prerequisite step for the pipeline steps that do engage drug resistance research questions, including:

- Interictal epileptiform discharge (IED) rate quantification (higher IED rates are associated with DRE, though this is investigational and not clinically validated for individual patients) [CITATION NEEDED: Kwan and Brodie (2010) on clinical features of DRE]
- High-frequency oscillation (HFO) detection, which requires artifact-free high-frequency signal (above 80 Hz) — a band that overlaps with muscle artifact
- Functional connectivity analysis of the epileptic network

Under the **ILAE 2010 definition of drug-resistant epilepsy**: "failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy or in combination) to achieve sustained seizure freedom." Research on EEG/SEEG biomarkers of DRE — including network topology, IED burden, and HFO rates — is investigational. These biomarkers are not validated for individual clinical decision-making and are not in clinical use for DRE classification. [CITATION NEEDED: Kwan et al., 2010, Epilepsia]

Accurate artifact detection is particularly important in DRE research pipelines because DRE patients often have:
- More frequent seizures, increasing the proportion of peri-ictal recording time
- Greater medication burden, which can alter artifact characteristics (e.g., cardiac rate, muscle tone)
- More movement during seizures (if hypermotor seizures are present)

All of these factors increase artifact burden and the complexity of artifact-epileptic signal discrimination.

---

## Ethics Note

**Automation and clinical oversight:** Automated artifact detection is a research and processing tool. In any epilepsy research study using patient data, automated artifact rejection decisions should be audited by a qualified reviewer — a neurophysiologist or epileptologist with SEEG/EEG expertise. Fully automated pipelines without human review of artifact decisions risk systematic exclusion of peri-ictal data, which is the most clinically significant portion of a pre-surgical recording.

**Artifact rejection reporting in research:** Failure to report artifact rejection rates and methods is a source of reproducibility problems in EEG/SEEG research. Publications should state: (1) which artifact types were detected, (2) what algorithm and parameters were used, (3) what proportion of recording time or events were rejected, and (4) whether peri-ictal segments were treated differently from interictal segments. [UNCERTAIN: These reporting standards are recommended by methodological best-practice guidelines but are not uniformly enforced by journals at this time.]

**Patient-level decisions:** No automated artifact detection output — including event markers, bad channel flags, or rejected segment counts — should be used to make clinical decisions about surgery candidacy, seizure onset zone localization, or antiseizure medication changes. These decisions require full clinical evaluation by a multidisciplinary epilepsy team including epileptology, neurosurgery, neuropsychology, and neuroradiology.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
