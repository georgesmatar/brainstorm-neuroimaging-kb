---
agent: epilepsy-clinician
source_tutorial: epoching
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 15 — Import Epochs

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**

---

## Clinical Motivation

Epoching — the extraction of fixed-length time segments locked to discrete events — is one of the
most consequential methodological choices in any electrophysiological research pipeline. In epilepsy
research and pre-surgical evaluation, the event around which you epoch is rarely a simple
experimental stimulus. It may be an interictal epileptiform discharge (IED), a seizure onset
marker, an ictal SEEG signature, or an electrical stimulation pulse used for cortical mapping.
Each of these event types carries its own clinical rationale, its own required epoch length, and
its own trial-rejection logic.

Understanding the epoching step in clinical epilepsy research requires answering three questions:

1. What is the event of interest — interictal, ictal, or stimulation-driven?
2. How long must the epoch be to capture the clinically relevant response?
3. How is trial quality judged when the "artifact" may itself be the pathological signal of interest?

This tutorial (Brainstorm Tutorial 15) demonstrates epoching in the context of an auditory oddball
paradigm using MEG data — a normal cognitive neuroscience use case. The clinical extensions below
explain how the same Brainstorm workflow is adapted for epilepsy-specific scenarios, and where
the methodological stakes differ substantially from the tutorial's illustrative example.

This content sits primarily in the research domain. Epoching of SEEG or scalp EEG data for
pre-surgical evaluation requires clinical-grade review by qualified epileptologists and
neurophysiologists; Brainstorm-based analysis is investigational and would complement, not replace,
the standard clinical workflow.

---

## Step-by-Step Clinical Notes

### Step 1: Import Epochs into Database

**Clinical relevance:**
In an epilepsy research context, the event markers around which epochs are built are usually one
of the following:

- Interictal epileptiform discharges (IEDs / spikes): automatically or manually marked on
  continuous scalp EEG or SEEG recordings. IED-triggered epochs (typically -200 ms to +500 ms,
  or longer for slow-wave analysis) allow study of spike-and-wave morphology, propagation
  patterns, and network-level correlated activity across distant electrodes.
- Seizure onset events: marked by the reviewing clinician on long-term monitoring recordings.
  Ictal epochs require substantially longer windows — often -30 s to +60 s or more — and present
  fundamental analytical differences (non-stationarity, state transitions, electrode saturation).
- Electrical stimulation pulses: used in single-pulse electrical stimulation (SPES) protocols
  during Phase II SEEG evaluation. Each pulse is an event; the cortico-cortical evoked potential
  (CCEP) is the epoch of interest, typically -100 ms to +500 ms post-pulse, analogous to the
  tutorial's auditory oddball design. SPES-based CCEP mapping is an active area of research for
  identifying epileptic networks. [CITATION NEEDED: Valentin et al., CCEP methodology]
- Auditory, visual, or somatosensory stimuli: used in standard evoked potential studies in
  epilepsy patients to assess eloquent cortex proximity and cognitive function. The tutorial
  example most directly applies here.

The application of SSP/ICA projectors during epoch import is clinically important: in SEEG data,
cardiac artifact removal is critical because high-amplitude R-waves can contaminate individual
spike epochs, particularly in deep electrode contacts near vascular structures. However, the
researcher must verify that ICA components do not inadvertently capture and suppress
pathological epileptiform activity, since IEDs share spectral characteristics with certain
artifacts. [EXPERT NOTE: ICA-based artifact removal on IED-rich continuous recordings requires
careful component inspection by someone with both EEG signal processing and clinical EEG expertise]

DC offset removal using a pre-event baseline is straightforward for stimulus-locked paradigms.
For IED-triggered epochs, the baseline choice is more nuanced: a pre-spike baseline assumes
the cortex is in a "normal" state before the discharge, which may not hold if there is
high-frequency background oscillatory activity or if spikes cluster. Researchers should document
their baseline window choice and justify it in methods sections.

**Pre-surgical evaluation phase:** Phase II (SEEG-based CCEP and IED analysis); also Phase I
(scalp EEG spike-triggered averaging).

**Syndrome-specific notes:**
- TLE (Temporal Lobe Epilepsy): IED-triggered epoching in TLE often reveals hippocampal and
  parahippocampal source activation at spike onset, with propagation to ipsilateral temporal
  neocortex visible within 20-80 ms. Studies suggest [CITATION NEEDED: Alarcon et al., IED
  propagation TLE] that propagation delay patterns correlate with the extent of the seizure onset
  zone.
- FLE (Frontal Lobe Epilepsy): rapid IED propagation (often <20 ms to contralateral frontal
  regions) creates challenging epoching conditions — baseline contamination is more likely because
  the pre-discharge interval may itself reflect abnormal build-up activity.
- FCD (Focal Cortical Dysplasia): IEDs in FCD patients may be continuous or nearly continuous
  over the dysplastic region, making clean pre-discharge baselines difficult to obtain. The
  "epileptiform-free" interictal interval may be very short. [EXPERT NOTE: in some FCD type II
  cases, the EEG/SEEG background is continuously abnormal over the lesion]
- MRI-negative epilepsy (MRE): IED-triggered averaging combined with source estimation is among
  the most valuable non-invasive tools for hypothesis generation about the irritative zone when
  MRI is normal. Careful trial selection and baseline choice are particularly important in this
  context because the yield of analysis depends on data quality. [CITATION NEEDED: Michel et al.,
  ESI in MRI-negative epilepsy]

**Drug resistance context:**
The ILAE 2010 definition of drug-resistant epilepsy (DRE) is: "failure of adequate trials of
two tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy
or in combination) to achieve sustained seizure freedom." Approximately 30% of people with
epilepsy develop DRE. [CITATION NEEDED: Kwan et al., 2010, Lancet Neurology]

Research in DRE uses IED-triggered epoching to investigate whether IED network properties
(propagation speed, spatial extent, inter-electrode coherence) differ between drug-responsive
and drug-resistant patients. This is investigational and not in clinical use. All such analyses
should be framed as hypothesis-generating or biomarker-discovery research, not as diagnostic
classifiers.

---

### Step 2: Review Individual Trials

**Clinical relevance:**
Manual trial-by-trial review takes on heightened clinical significance in epilepsy research
because the definition of "artifact" is context-dependent:

- In a standard evoked potential study in an epilepsy patient, a trial contaminated by an
  IED during the post-stimulus window is an artifact that should be rejected — because it
  confounds the stimulus-evoked response with a pathological discharge.
- In an IED-triggered epoching study, the IED itself is the signal of interest. Trials should
  be rejected if they contain muscle artifact, cardiac artifact, or electrode noise, but NOT
  simply because they contain spike morphology.
- In ictal epoching, trial selection is even more complex: the researcher must decide whether
  to include partial-onset epochs (where seizure onset is within the epoch window), epochs
  with early propagation artifacts, and epochs with electrode saturation.

Butterfly view is particularly powerful for SEEG data because the large number of channels
(typically 100-200 contacts across 10-15 electrodes) makes channel-by-channel review impractical.
The superimposed butterfly view allows rapid identification of which electrode shafts show
abnormal amplitude during any given trial.

[EXPERT NOTE: In clinical SEEG interpretation, trial-level artifact rejection decisions are
typically made by a trained neurophysiologist in direct communication with the epilepsy team.
Automated rejection thresholds (e.g., amplitude-based) should be validated against manual review
for each dataset.]

**Pre-surgical evaluation phase:** Phase II (SEEG data review); applicable also to Phase I
(long-term monitoring scalp EEG).

**Syndrome-specific notes:**
All focal epilepsy syndromes benefit from careful trial review. In Rasmussen encephalitis
and other hemispheric epilepsies, diffuse abnormalities may make clean trial selection
particularly difficult; researchers must document the proportion of rejected trials and
consider whether the remaining accepted trials are representative.

**Drug resistance context:** Not directly applicable at this step.

---

### Step 3: Raster Plot for Trial Overview

**Clinical relevance:**
The raster plot (all trials displayed as a 2D image, rows = trials, columns = time) is a
powerful tool for detecting systematic patterns in epilepsy research data that sequential
trial review may miss:

- IED propagation variability: in IED-triggered epoching, the raster plot across SEEG contacts
  can reveal whether early-onset channels show consistent lead timing relative to later-onset
  channels, or whether onset latency varies across trials. This trial-to-trial variability of
  propagation patterns is itself an active research topic in epilepsy network science.
  [CITATION NEEDED: relevant IED propagation variability literature]
- State-dependent responses: in patients with sleep-related epilepsy (e.g., FLE with nocturnal
  hypermotor seizures), auditory evoked potential amplitude and latency may differ systematically
  between wake and sleep epochs. The raster plot can reveal this if trials are sorted by
  recording time.
- Clustering of bad trials: if artifact-contaminated trials cluster in time (e.g., all in the
  first 10 minutes due to electrode settling after SEEG implantation), the raster plot reveals
  this pattern immediately, informing decisions about which recording segments to include.
- Habituation and sensitization effects: in CCEP studies during SEEG (Phase II), response
  amplitude to repeated electrical stimulation pulses may habituate over time. The raster plot
  on a single SEEG contact can reveal this trend.

**Pre-surgical evaluation phase:** Phase II (SEEG multi-trial analysis); Phase I (scalp EEG
IED series analysis).

**Syndrome-specific notes:**
TLE research using spike-triggered raster plots: studies have explored whether within-session
variability in hippocampal spike morphology correlates with seizure likelihood in the following
hours. This is investigational. [CITATION NEEDED: relevant IED variability literature in TLE]

**Drug resistance context:** Not directly applicable at this step.

---

### Step 4: Epoch Length Considerations

**Clinical relevance:**
Epoch length choice is arguably the most clinically consequential methodological decision in
this tutorial, because it determines what clinical phenomena can be observed and analyzed.

**Ictal versus interictal epoch length requirements differ fundamentally:**

For interictal epochs (IED-triggered):
- Spike-and-wave complex: typically complete within 200-500 ms post-spike peak. A window of
  -200 ms to +500 ms captures spike, wave, and early post-discharge activity.
- Post-discharge slow wave: may extend 500-1500 ms. Studies of the post-spike slow wave as a
  marker of seizure threshold require longer windows (up to -200 ms to +2000 ms).
  [CITATION NEEDED: post-spike slow wave and seizure threshold literature]
- High-frequency oscillations (HFOs) co-occurring with IEDs: the HFO is typically embedded
  within the spike itself (ripples 80-250 Hz, fast ripples 250-500 Hz). Epoch length for
  HFO analysis does not need to be long, but the epoch's sampling rate must be sufficient
  (>1000 Hz, ideally >2000 Hz for fast ripples).
- Network-level IED propagation: if interest is in remote propagation of IED activity to
  distant cortical areas, the epoch must be long enough to capture delayed activation at
  those sites, which may occur 50-300 ms after the primary spike.

For ictal epochs (seizure-locked):
- Seizure onset characterization: typically -30 s to +10 s around the marked onset, but the
  choice of the onset marker itself introduces uncertainty (first EEG change? First clinical
  sign? SEEG low-voltage fast activity onset?).
- Full seizure analysis: may require epochs of 60-300 s. These are not "epochs" in the
  conventional evoked-response sense; they require continuous segment analysis rather than
  trial averaging.
- Peri-ictal HFO bursts: shorter windows (-500 ms to +2000 ms) around individual ictal
  discharge events within a seizure.

For CCEP epochs (stimulation-triggered, Phase II SEEG):
- N1 response (early, 10-50 ms): requires high temporal resolution.
- N2 response (late, 100-300 ms): requires window extending at least to +500 ms.
- Delayed cortico-cortical propagation: some studies examine responses up to +1000 ms.
  [CITATION NEEDED: Keller et al., CCEP methodology and timing]

**Edge effect implications for epilepsy analyses:**
The Morlet wavelet edge effect (unreliable region = 1/f seconds from epoch edges at frequency f)
is particularly consequential for epilepsy research because:
- Delta band analysis (1-4 Hz): requires discarding 250-1000 ms from each epoch edge. A 600 ms
  epoch contains NO reliable delta-band time-frequency information.
- Theta band (4-8 Hz): requires discarding 125-250 ms from each edge.
- This means that for slow-activity analysis relevant to post-ictal states, sleep-related
  epilepsy, or spreading depolarization, epoch windows of at minimum 3-4 seconds are needed
  even before accounting for the analysis window of interest.

[EXPERT NOTE: SEEG recording systems often have hardware high-pass filters at 0.1-0.5 Hz.
This limits very-low-frequency analysis regardless of epoch length. Verify hardware filter
settings before planning low-frequency analyses.]

**Pre-surgical evaluation phase:** Research analysis (Phase I and Phase II data, investigational
pipelines).

**Syndrome-specific notes:**
- TLE: post-ictal delta slowing (1-3 Hz) ipsilateral to the seizure onset zone is a well-known
  clinical sign on scalp EEG. Capturing this in an analysis pipeline requires multi-second
  post-ictal epochs and appropriate filter settings.
- FLE: rapid seizure spread means ictal epochs often show bilateral involvement within seconds.
  Short ictal epochs (10-30 s) may be adequate for onset characterization.
- FCD: IED morphology in FCD can include fast oscillations superimposed on slow waves,
  requiring both long epochs (for the slow component) and high sampling rate (for the fast
  component) simultaneously.

**Drug resistance context:**
Research on HFOs as biomarkers of DRE — including ripples and fast ripples co-occurring with
IEDs — requires epoch designs that capture both the IED (macroscopic, slow) and the HFO
(microscopic, fast) simultaneously. This requires careful planning of epoch length, sampling
rate, and filter settings. Such research is investigational; HFO rate and spatial distribution
are not currently validated clinical biomarkers for surgical decision-making, though research
is active. [CITATION NEEDED: Zijlmans et al., HFO review; Frauscher et al., HFO clinical
validation]

---

### Step 5: File Structure on Hard Drive

**Clinical relevance:**
For epilepsy research applications, understanding the Brainstorm file structure is essential
for several reasons:

- Large-scale IED datasets: a patient with frequent IEDs may have thousands of marked events
  per night of SEEG recording. Each imported epoch becomes a data_*.mat file. Efficient
  scripting (Tutorial 28) to process these is necessary; manual GUI review of thousands of
  trials is not feasible.
- Multi-session SEEG recordings: SEEG implants remain in place for 7-21 days typically.
  Epochs from different recording sessions may need to be combined or compared. The Leff
  field (effective number of averages) enables weighted averaging across sessions in Brainstorm.
- Bad trial documentation for clinical research records: in any research involving human
  subjects with epilepsy, the bad trial list and the criteria for trial rejection must be
  documented and reproducible. Knowing that bad trial status is stored in brainstormstudy.mat
  (not in individual trial files) is essential for archiving and auditing analysis decisions.
- SEEG-specific channel management: in SEEG, the ChannelFlag field (-1 for bad channels)
  maps to individual electrode contacts, not scalp electrode positions. A contact may be
  flagged bad because it is in or adjacent to the seizure onset zone and is therefore
  consistently saturated during ictal recordings — or because the contact is at a gray-white
  matter interface with poor signal quality. Documenting which contacts were flagged bad and
  why is an important part of the research record.

**Pre-surgical evaluation phase:** Research pipeline infrastructure — applicable to all phases
when Brainstorm is used as the analysis environment.

**Syndrome-specific notes:**
Not syndrome-specific. Applies equally to all patient populations and electrode types (scalp
EEG, ECoG, SEEG).

**Drug resistance context:** Not directly applicable at this step. Indirectly relevant to
large-scale DRE research pipelines requiring scripted analysis of multi-session, multi-patient
datasets.

---

## Ictal vs. Interictal Epoch Strategies: Extended Clinical Discussion

The distinction between ictal and interictal epoch strategies is fundamental to epilepsy
research and is not addressed in the tutorial (which uses a cognitive neuroscience paradigm).
The following summarizes the key differences:

### Interictal Epoch Strategy

Goal: characterize the irritative zone (the region generating IEDs), study IED network
propagation, and investigate IED-associated cognitive effects.

Event markers: IED peaks (spike peaks), manually or semi-automatically marked. IED detection
can be automated (template matching, machine learning-based), but detected spikes should be
reviewed by someone with clinical EEG expertise. Automated detectors have variable false
positive rates depending on the recording quality and the patient's spike morphology.

Epoch window: typically -200 to +500 ms for spike morphology; -200 ms to +1500 ms or more
for slow-wave and network analyses; -500 ms to +100 ms for pre-spike "build-up" analyses.

Trial selection: reject trials with muscle artifact, cardiac artifact overlapping the spike
peak (particularly important in temporal and parietal contacts near vascular structures in
SEEG), and electrode noise. Do NOT reject trials simply because they show high amplitude
epileptiform activity — that is the signal of interest.

Averaging: spike-triggered averaging across many IEDs (typically 30-100 minimum for reliable
estimates, though some analyses require more) [CITATION NEEDED: minimum trial count for
reliable IED-triggered averages] reveals the mean network activation pattern associated with
the discharge. Results are sensitive to the selection criteria and the quality of the event
marker placement.

### Ictal Epoch Strategy

Goal: characterize the seizure onset zone (SOZ), study seizure propagation networks, and
investigate seizure termination mechanisms.

Event markers: seizure onset, clinically defined by the reviewing epileptologist. In SEEG,
this is typically the first sustained rhythmic discharge or the first low-voltage fast activity
on the electrode contacts identifying the SOZ. The choice of onset marker is inherently
subjective and center-dependent. [EXPERT NOTE: inter-rater variability in SEEG seizure onset
marking is an active methodological problem in the field]

Epoch window: for onset characterization, -30 s to +30 s around the onset marker is common.
For full seizure analysis, the entire seizure must be captured, which may require continuous
segment analysis rather than fixed-length epochs. Ictal epochs are not averaged in the
conventional evoked-potential sense — each seizure is typically analyzed individually or
compared across seizures of the same patient.

Trial selection: seizures of the same semiology and same SEEG onset pattern ("seizure cluster
analysis"). Seizures with different onset patterns may represent distinct seizure types and
should not be averaged together without clinical guidance.

Important distinction from interictal epoching: ictal data is fundamentally non-stationary.
Spectral and connectivity analyses must account for this. Many standard analysis assumptions
(stationarity, linearity) are violated during ictal recordings.

### Trial Selection in Pre-Surgical Evaluation: Specific Considerations

In the context of Phase II SEEG evaluation, trial selection is not merely a data quality
decision — it has direct implications for clinical interpretation:

- SOZ characterization: only seizures of the patient's habitual semiology (the seizure type
  being targeted by surgery) should be included. Non-habitual seizures or subclinical seizures
  may have different onset patterns and should be analyzed separately or excluded.
- CCEP (cortico-cortical evoked potential) trials: individual SPES pulses delivered to each
  electrode pair. Trials are excluded if the stimulation artifact is too large (amplifier
  saturation), if the patient reports pain or had a clinical response during stimulation,
  or if a seizure was induced. The remaining trials are averaged to produce the CCEP for each
  stimulation site. [CITATION NEEDED: Keller et al., SPES/CCEP methodology in SEEG]
- Connectivity analyses: trial selection for connectivity analysis (coherence, Granger
  causality, phase-amplitude coupling) is particularly sensitive because including
  artifactual trials can produce spurious connectivity estimates. In epilepsy research, this
  is a recognized source of false positive "connectivity" findings.
  [CITATION NEEDED: connectivity artifact review in SEEG]

---

## Surgery Outcome Evidence Base

This tutorial does not directly address surgery outcome prediction. However, the downstream
analyses enabled by properly epoched data — source estimation (Tutorial 22), time-frequency
analysis (Tutorial 24), connectivity analysis — are part of the investigational pipeline for
SOZ localization, which in turn informs surgical planning.

Published research on the clinical utility of IED source estimation for SOZ localization:
- Electric source imaging (ESI) of IEDs provides concordant localization with the SOZ in
  approximately 70-90% of TLE cases and 50-70% of neocortical focal epilepsy cases in
  published series. [CITATION NEEDED: comprehensive ESI meta-analysis, e.g., Zumsteg & Wieser
  or Michel & Brunet reviews]. These statistics reflect research populations and expert centers;
  results vary substantially with data quality, IED selection, and analysis method.
- CCEP-based network mapping in SEEG has been proposed as a method for identifying the
  epileptic network independent of waiting for spontaneous seizures. Research is ongoing and
  results are investigational. [CITATION NEEDED: David et al., Keller et al., CCEP-SOZ
  concordance]
- HFO rate in interictal SEEG epochs, computed from HFO-triggered or IED-triggered epochs,
  has been proposed as a biomarker for the SOZ and for post-surgical outcome. Studies report
  that resection of HFO-generating tissue is associated with better surgical outcomes in
  some series. [CITATION NEEDED: Zijlmans et al., van 't Klooster et al., HFO resection
  and outcome]. This is not currently a validated clinical standard; it remains investigational.

**Engel Classification (defined here as first use):**
Class I = worthwhile improvement (seizure freedom); Ia: completely free of seizures and
disabling auras; Ib: only non-disabling simple partial seizures; Ic: some disabling seizures
after surgery, but free of disabling seizures for at least 2 years; Id: generalized convulsions
with AED discontinuation only.
Class II = rare disabling seizures ("almost worthwhile improvement").
Class III = worthwhile improvement doubtful.
Class IV = no worthwhile improvement.

**ILAE Outcome Scale (defined here as first use):**
1 = completely seizure free, no auras; 2 = only auras, no other seizures;
3 = 1-3 seizure days per year, with or without auras; 4 = 4 seizure days per year to 50%
reduction from baseline; 5 = less than 50% reduction from baseline; 6 = more than 100%
increase from baseline (or death related to epilepsy).

RESEARCH CONTEXT ONLY. Surgical outcomes depend on syndrome, center volume, patient selection,
imaging findings, and surgical technique. Individual outcomes cannot be predicted from
published series statistics. Seizure freedom is not equivalent to cure; epilepsy requires
ongoing clinical management.

---

## Drug Resistance Research Context

Properly designed epoching pipelines are the foundation for investigational DRE biomarker
research. The following research areas use event-locked epoching in DRE patients:

- IED network extent as a DRE biomarker: research suggests that wider IED propagation networks
  (more electrodes involved in the IED-triggered average) may correlate with drug resistance.
  [CITATION NEEDED: relevant IED network and DRE literature]. This is investigational.
- Cognitive effects of IEDs ("transient cognitive impairment," TCI): well-established phenomenon
  where IEDs briefly suppress cognitive performance. Studied by combining IED-triggered epoching
  with behavioral task performance data. This is an active research area with implications for
  understanding the functional burden of DRE. [CITATION NEEDED: Binnie et al., TCI literature]
- Response to ASM in IED rate and morphology: some studies use IED-triggered epoching before
  and after ASM changes to investigate pharmacodynamic effects at the network level. This is
  investigational.
- HFO as DRE biomarker: described above under Surgery Outcome Evidence Base.

All DRE biomarker research using epoched electrophysiological data must be framed as
investigational. ILAE 2010 drug resistance definition applies to clinical classification;
biomarker research does not substitute for clinical ASM trial evaluation by a qualified
neurologist.

---

## Ethics Note

Several ethical considerations are specific to epilepsy research using epoched electrophysiological
data:

**Patient data sensitivity:** EEG and SEEG recordings from epilepsy patients contain highly
sensitive medical information, including seizure patterns that could reveal the location and
severity of a disabling condition. Data handling must comply with applicable regulations
(HIPAA, GDPR, local IRB requirements). De-identification of SEEG data is non-trivial because
electrode implantation coordinates, combined with neuroimaging, could theoretically allow
re-identification.

**Informed consent for secondary analyses:** patients typically consent to clinical SEEG
evaluation for surgical planning. Use of clinically acquired SEEG data for research analyses
(including connectivity and HFO analyses) requires separate IRB-approved research consent
unless covered by the original consent protocol.

**Clinical data vs. research data:** epochs extracted from clinical SEEG recordings for
the purpose of pre-surgical evaluation are clinical data. Epochs extracted from the same
recordings for the purpose of DRE biomarker research are research data. The distinction
must be maintained and documented. Research analyses must not influence clinical decision-making
unless validated through appropriate regulatory pathways.

**Trial rejection decisions in clinical research:** the decision to reject or accept a trial
in epilepsy research has downstream consequences for the conclusions drawn. Trial rejection
criteria must be pre-specified, documented, and applied consistently. Post-hoc trial rejection
based on the outcome of the analysis is a form of bias that should be guarded against.

**Representation in research:** people with drug-resistant epilepsy who undergo SEEG evaluation
represent a highly selected population. Research findings from SEEG cohorts may not generalize
to the broader population of people with epilepsy. This limitation must be stated explicitly
in any publication or report.

---

## Content Gaps Identified

[CONTENT GAP: No guidance in Tutorial 15 on minimum number of IED trials needed for
reliable spike-triggered averaging. Published guidance varies by analysis type; this warrants
a dedicated note in clinical epilepsy adaptations.]

[CONTENT GAP: No description of how SEEG or LFP data epoching differs from MEG/EEG epoching
in Brainstorm — specifically, whether referencing scheme (bipolar vs. common average reference)
should be applied before or after epoch import, and how this interacts with the DC offset
removal step.]

[CONTENT GAP: No guidance on ictal epoch handling in Brainstorm — the tutorial covers only
stimulus-locked and by extension IED-locked epochs. Ictal continuous-segment analysis requires
a different Brainstorm workflow (continuous file analysis rather than epoch import).]

[CONTENT GAP: No guidance on CCEP/SPES epoch import in Brainstorm — specifically, handling
of the large stimulation artifact that typically saturates amplifiers for 5-50 ms post-pulse
and must be excised or interpolated before epoch analysis.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
**All biomarker and DRE research claims are investigational and not validated for clinical use.**
