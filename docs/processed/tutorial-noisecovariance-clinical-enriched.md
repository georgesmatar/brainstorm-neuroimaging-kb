---
agent: epilepsy-clinician
source_tutorial: noisecovariance
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 21 — Noise and Data Covariance Matrices

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**

---

## Clinical Motivation

Noise and data covariance matrices sit at the foundation of every electromagnetic source imaging
pipeline. Before a clinician or researcher can meaningfully ask "where in the brain did this
seizure start?", the analysis software must have a valid statistical model of the recording
noise. Without that model, the inverse problem — estimating brain source activity from sensor
measurements — is mathematically ill-conditioned and its solution is unreliable.

In the context of pre-surgical epilepsy evaluation, this step matters for the following reasons:

**1. Non-invasive source localization (Phase I evaluation).** Scalp EEG source imaging (ESI) and
magnetoencephalography (MEG) source imaging are used in Phase I non-invasive pre-surgical
evaluation to non-invasively localize epileptiform activity. Their accuracy depends critically
on the quality of the noise covariance estimate. A corrupted noise model will bias source maps
away from the true seizure onset zone, potentially misleading the multidisciplinary team about
whether Phase II invasive recording (SEEG or ECoG) is indicated and, if so, which brain regions
to target with electrodes.

**2. Epilepsy-specific contamination problem.** In contrast to cognitive neuroscience paradigms
where a clean pre-stimulus baseline exists, epilepsy recordings present a specific challenge: the
patient's brain is pathologically hyperexcitable. Interictal epileptiform discharges (IEDs) —
spikes, sharp waves, and high-frequency oscillations — occur unpredictably throughout the
recording, including during segments intended as quiet "baseline" or "noise" windows. This is
not a minor technical nuisance; it is a systematic confound. IEDs are large-amplitude, spatially
structured events. If they appear in the noise covariance window, the algorithm interprets them
as part of the sensor noise model. The downstream consequence is whitening that inadvertently
suppresses epileptiform signal, reducing rather than enhancing sensitivity to the pathological
activity the researcher is trying to localize.

**3. SEEG interpretation support.** Even in Phase II SEEG recordings, source imaging of scalp EEG
acquired simultaneously (or from prior Phase I recordings) may be used to compare with
intracranial contact-level data. Noise covariance quality therefore has indirect relevance to
SEEG trajectory planning validation.

**4. Drug-resistant epilepsy (DRE) research context.** In patients with drug-resistant epilepsy —
defined by the ILAE 2010 criteria as failure of adequate trials of two tolerated, appropriately
chosen antiseizure drug schedules to achieve sustained seizure freedom — source imaging often
represents one of the few non-invasive tools available to characterize the epileptogenic network.
[CITATION NEEDED: Kwan P et al. (2010). Definition of drug resistant epilepsy. Epilepsia.] The
higher the IED burden (as seen in DRE), the greater the contamination risk for baseline windows,
making careful baseline selection even more critical in this population. All claims about source
imaging as a biomarker in DRE are investigational and not in clinical use.

This tutorial therefore occupies a foundational but clinically consequential position in the
Brainstorm analysis workflow: it is the step most likely to introduce systematic bias in
epilepsy-specific datasets if performed without epilepsy-aware judgment.

---

## Step-by-Step Clinical Notes

### Step 1: Compute Noise Covariance from Recordings

**Clinical relevance:** This step directly determines the fidelity of all subsequent source
localization results used in non-invasive seizure onset zone (SOZ) estimation. The noise
covariance matrix is used to whiten sensor data so that channels with higher background noise
contribute less to the source estimate. Errors here propagate irreversibly into every downstream
source map.

**Pre-surgical evaluation phase:** Phase I (non-invasive). This step is performed before
computing any inverse source model that will be used to localize ictal or interictal generators.

**Syndrome-specific notes:**

- **Temporal Lobe Epilepsy (TLE) with hippocampal sclerosis:** TLE patients typically show
  frequent anterior temporal IEDs. In a resting EEG segment chosen as the noise window, temporal
  channels (T7, T8, F7, F8 in 10-20 nomenclature; or anterior temporal SEEG contacts) may
  exhibit spike activity that inflates covariance in the temporal region of the sensor array.
  The noise model then falsely treats temporal signal variance as "noise", suppressing the very
  signal that identifies the epileptogenic focus.

- **Frontal Lobe Epilepsy (FLE):** FLE is characterized by rapid, poorly localized propagation
  and often nocturnal recordings. Baseline windows may be contaminated by sleep-related
  epileptiform events (sleep spindles are benign but sleep-stage IEDs are not). Care is needed
  to select only confirmed inter-spike, wakefulness or early N1 segments as baseline, verified
  by a trained EEG reviewer.

- **Focal Cortical Dysplasia (FCD):** FCD generates continuous or near-continuous high-frequency
  oscillations (HFOs) and periodic epileptiform activity in many patients. In FCD, there may be
  no truly "clean" baseline period in the broadband signal. Researchers working with FCD datasets
  should consider bandpass-filtered noise estimation or use of an empty-room/empty-cap recording
  where available, and should flag this limitation explicitly in publications.
  [CITATION NEEDED: Frauscher B et al. High-frequency oscillations. Epilepsia.]

- **MRI-negative epilepsy (MRE):** Source imaging has the highest clinical utility in MRE
  patients precisely because structural MRI cannot confirm the lesion. The pressure on source
  imaging accuracy is therefore greatest in MRE, and noise covariance quality is correspondingly
  more consequential. All MRE source imaging findings remain investigational.

**Drug resistance context (research framing only):** Patients with drug-resistant epilepsy tend
to have higher IED rates and more complex epileptiform patterns. Research suggests that IED
frequency correlates with network abnormality severity [CITATION NEEDED: topic — IED burden and
network topology in DRE]. This means baseline contamination is systematically worse in the
patients for whom source imaging is most needed. This is an unresolved methodological challenge
in the field; researchers should document their baseline selection protocol explicitly and test
sensitivity of results to the choice of noise window. This is investigational context only.

**Practical guidance for epilepsy recordings (research context):**

1. Visual review of the entire recording by a trained EEG reader before selecting any baseline
   window is strongly recommended in research protocols.
2. Automated IED detection can assist but should not replace visual review for baseline
   selection; false negatives (missed IEDs) silently contaminate the noise estimate.
3. The minimum sample requirement — N*(N+1)/2 samples where N is the number of channels — must
   be met after rejecting IED-contaminated segments. With a 64-channel EEG, this requires at
   least 2080 samples (approximately 8 seconds at 256 Hz). After rejecting IED epochs, this
   minimum may be difficult to achieve in high-IED-burden patients; researchers should document
   the actual number of clean samples used.
4. For MEG in epilepsy, empty-room recordings from the same session (immediately before or
   after the patient recording) are the preferred noise source, as they capture the scanner
   environment noise without patient-specific contamination. [UNCERTAIN: Brainstorm-specific
   guidance on MEG empty-room handling in epilepsy protocols was not fully extractable from
   source — verify with MEG center protocols.]
5. If no clean baseline can be identified, the identity matrix fallback ("No noise modeling" in
   Brainstorm) should be documented as a limitation, as it ignores the spatial noise structure
   of the sensor array and will treat all channels as equally noisy.

---

### Step 2: Compute Data Covariance

**Clinical relevance:** The data covariance matrix is required specifically by beamformer source
estimation methods, particularly the Linearly Constrained Minimum Variance (LCMV) beamformer.
Beamformers are of high interest in epilepsy research because they can operate on spontaneous
(non-averaged) data, making them suitable for localizing ictal and interictal activity without
requiring event averaging. The beamformer spatial filter uses the data covariance to
characterize how signals from each candidate brain location project onto the sensor array,
allowing it to focus attention on one region while suppressing contributions from all others.

**Pre-surgical evaluation phase:** Phase I (non-invasive) — research application. Beamformer
source imaging is used in research studies of epileptogenic network localization. It is not
currently standard of care but is employed in specialist academic epilepsy centers.
[EXPERT NOTE: Clinical translation of MEG/EEG beamforming for epilepsy SOZ localization is
center-dependent; no universal clinical standard exists as of 2026.]

**Syndrome-specific notes:**

- **TLE:** Beamformer analysis of interictal spike periods can produce "spike source imaging"
  maps that research studies report are concordant with MRI-confirmed hippocampal sclerosis in
  a majority of cases. [CITATION NEEDED: Beamformer source imaging in TLE concordance studies.]
  The data covariance window should ideally span multiple IED events to ensure stable
  representation of the epileptiform pattern, while the noise covariance must be drawn from a
  separate IED-free window.

- **FLE and FCD:** Rapid propagation of FLE seizures means that ictal data covariance
  integrates activity from both onset and propagation zones, which may lead to multi-focal
  apparent source distributions. Researchers should distinguish onset-window versus
  propagation-window data covariance to separately characterize initiation and spread.

- **Non-stationarity in epilepsy:** Epileptic brain activity is inherently non-stationary.
  The data covariance matrix is estimated under the assumption that the signal statistics are
  approximately stationary across the window. This assumption is violated during seizures (which
  evolve rapidly) and during inter-seizure periods with fluctuating IED rates. Researchers
  should test sensitivity of beamformer outputs to the choice of data window and acknowledge
  this limitation explicitly. This is investigational context only.

**Drug resistance context (research framing only):** Research on beamformer source imaging as
a tool for SOZ localization in drug-resistant epilepsy is active. Studies report varying degrees
of concordance with intracranial EEG findings. [CITATION NEEDED: Comprehensive systematic
review of non-invasive source imaging accuracy vs. SEEG in DRE.] All such findings are
investigational and should not be used to make clinical resection decisions without corroboration
from a full multidisciplinary pre-surgical evaluation. The ILAE 2010 definition of drug
resistance (failure of two adequate ASM trials) is the appropriate frame for identifying the
patient population to whom this research applies.

---

### Step 3: Select Noise Covariance Modeling Option

**Clinical relevance:** The selection made at this step determines the quality of whitening
applied to EEG/MEG data before source estimation. This is a configuration decision that affects
all subsequent source localization outputs.

**Pre-surgical evaluation phase:** Phase I (non-invasive) — foundational preprocessing.

**Syndrome-specific notes:** The preferred option in any epilepsy research protocol is "Compute
from recordings" using a manually reviewed, IED-free baseline segment. The identity matrix
fallback ("No noise modeling") should be documented as a limitation whenever it is necessary
due to absence of clean baseline data. For MEG in epilepsy, empty-room import from the same
recording session is the appropriate choice where available.

**Practical guidance:** The choice of noise modeling option should be pre-specified in the
research protocol before data analysis and should not be adjusted post-hoc based on the
appearance of source maps. Post-hoc selection of noise windows to obtain more "plausible"
source results is a form of researcher degrees of freedom that reduces reproducibility.
[CITATION NEEDED: Methodological standards for EEG source imaging in epilepsy research.]

---

## Surgery Outcome Evidence Base

Noise covariance computation is a preprocessing step and does not directly predict surgical
outcomes. However, it is a prerequisite for EEG source imaging (ESI) and MEG source imaging,
which are used in Phase I non-invasive pre-surgical evaluation. The clinical literature on
source imaging accuracy and its relationship to surgical outcome includes the following relevant
research context:

- Research studies report that concordance between non-invasive ESI/MEG source imaging and
  the final resection zone is associated with better Engel Class outcomes.
  [CITATION NEEDED: Engel J Jr. Classification of epileptic seizures and epilepsies. Epilepsia.
  Engel Class I = seizure freedom or near-freedom; Class II = worthwhile improvement; Class III
  = doubtful improvement; Class IV = no improvement.]
  [CITATION NEEDED: Systematic review of ESI/MEG concordance with surgical outcome — specify
  journal and year.]

- For temporal lobe epilepsy surgery with unilateral hippocampal sclerosis, approximately 60-70%
  of patients achieve Engel Class I outcomes at one year. This figure is from published
  meta-analyses and varies by center, patient selection, and surgical technique.
  [CITATION NEEDED: Josephson CB et al. or equivalent meta-analysis of TLE surgery outcomes.]

- For neocortical focal epilepsy (including FCD), approximately 50-55% achieve Engel Class I
  outcomes; the rate is lower in MRI-negative cases. [CITATION NEEDED: Meta-analysis of
  neocortical epilepsy surgery outcomes.]

These statistics are from published research and do not apply to individual patients. The
multidisciplinary epilepsy surgery team integrates source imaging with all other Phase I and
Phase II data before recommending any surgical intervention. Source imaging alone is never
sufficient to determine surgical candidacy or resection boundaries.

---

## Drug Resistance Research Context

In drug-resistant epilepsy (DRE), defined by the ILAE 2010 criteria as failure of adequate
trials of two tolerated, appropriately chosen and used antiseizure drug schedules (whether as
monotherapy or in combination) to achieve sustained seizure freedom [Kwan P et al., Epilepsia
2010], non-invasive source imaging plays a research role in characterizing the epileptogenic
network.

The following points are investigational and not in clinical use:

- EEG/MEG source imaging using noise-covariance-based inverse methods (MNE, beamformers,
  dipole fitting) is under investigation as a Phase I tool to characterize network topology in
  DRE and to guide SEEG electrode placement. [CITATION NEEDED: relevant SEEG planning + ESI
  studies.]
- The quality of the noise covariance estimate is a primary technical determinant of source
  imaging accuracy. In DRE patients with high IED burden, noise covariance estimation is
  systematically more difficult, creating a methodological challenge that researchers must
  address explicitly.
- Network metrics derived from source-level connectivity (e.g., graph-theoretic measures of
  the epileptogenic network) have been proposed as potential biomarkers for DRE and surgical
  outcomes. [CITATION NEEDED: Bullmore E, Sporns O network analysis in epilepsy.] All such
  proposals are investigational.
- Seizure freedom following resection (Engel Class I or ILAE Outcome Scale score 1 = completely
  seizure free) should not be described as a "cure"; epilepsy is a chronic condition and
  long-term follow-up with ongoing medical management is standard practice even after successful
  surgery.

---

## Ethics Note

**Baseline selection and researcher degrees of freedom.** In epilepsy research using source
imaging, the selection of the noise covariance window involves subjective judgment (which
segments are IED-free?) that can influence the direction of results. Researchers should
pre-specify baseline selection criteria in their analysis protocols before examining source maps,
document the total duration of clean baseline accepted versus rejected, and report sensitivity
analyses with alternative baseline windows. This promotes reproducibility and prevents
unconscious optimization of results toward expected findings.

**Generalizability limitations.** Noise covariance estimation protocols validated in healthy-
subject MEG/EEG studies may not transfer directly to epilepsy datasets. Researchers should not
assume that standard Brainstorm default settings are appropriate for epilepsy recordings without
epilepsy-specific validation. Published protocols specific to epilepsy source imaging should be
consulted and cited.

**Research versus clinical use.** Source imaging outputs produced using the methods in this
tutorial are for research and education purposes only. They must not be used as the sole basis
for clinical decisions, including SEEG electrode placement, resection planning, or determination
of surgical candidacy. Such decisions require full multidisciplinary evaluation by qualified
neurologists, neurosurgeons, and neuropsychologists.

**Data quality documentation.** When noise covariance estimates are compromised (e.g., due to
high IED burden requiring rejection of most baseline data, or use of the identity matrix
fallback), this limitation must be documented in any publication or research report. Failure to
document noise covariance quality risks misleading readers about the reliability of source
localization results.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
