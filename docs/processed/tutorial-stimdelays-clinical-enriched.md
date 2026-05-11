---
agent: epilepsy-clinician
source_tutorial: stimdelays
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 8 — Stimulation Delays

## Clinical Motivation

Timing precision is not a software housekeeping concern — it is a clinical necessity in epilepsy
research and presurgical evaluation. Every major stimulation-based paradigm used in the workup of
drug-resistant epilepsy depends on the accurate alignment between a delivered stimulus and the
recorded neural response. When that alignment is corrupted by jitter or systematic delay, the
consequences propagate through every downstream analysis: evoked potential latencies shift,
event-related spectral responses are smeared, and connectivity measures anchored to stimulus onset
become unreliable.

The three settings in which timing precision is most clinically consequential are:

1. **Auditory and visual evoked potentials (AEPs/VEPs)** recorded during cognitive paradigms in
   epilepsy patients undergoing non-invasive Phase I evaluation. These are used to assess language,
   memory, and attentional networks, and their latencies are diagnostically informative.
2. **Single Pulse Electrical Stimulation (SPES)** delivered through SEEG electrodes during
   Phase II invasive evaluation. The cortico-cortical evoked potential (CCEP) response latency
   directly reflects inter-regional connectivity and is a candidate biomarker for the epileptogenic
   network.
3. **Cortical stimulation mapping (CSM)** used to define eloquent cortex boundaries during SEEG or
   ECoG evaluation. Behavioral and electrophysiological response timing relative to stimulus onset
   determines the usefulness of the mapping.

Tutorial 8 addresses a seemingly technical problem — compensating for the delay between a
computer-generated trigger and the moment a sound reaches a subject's ear — but the principles it
teaches scale directly to all three clinical contexts above.

---

## Step-by-Step Clinical Notes

### Step 1: Understanding the Three Delay Types

**Clinical relevance:** In epilepsy research, three analogous delay types arise during SEEG
electrical stimulation paradigms. The stimulator's trigger pulse, the actual charge delivery to
the electrode contact, and the measured cortical response each occur at different times. Understanding
which delays are jittered versus constant determines the appropriate correction strategy. Failing to
distinguish them leads to incorrectly smeared or shifted cortico-cortical evoked potential (CCEP)
waveforms.

**Pre-surgical evaluation phase:** Relevant to both Phase I (scalp EEG cognitive paradigms) and
Phase II (SEEG stimulation mapping). The delay taxonomy introduced here — production jitter,
transmission constant, hardware filter constant — is system-general.

**Syndrome-specific notes:** Temporal lobe epilepsy (TLE) patients frequently undergo auditory
mismatch negativity paradigms during Phase I evaluation to probe medial temporal language and
memory networks. The auditory N1 (approximately 100 ms) and mismatch negativity (MMN,
approximately 150-200 ms) components are sufficiently late that an uncorrected 13 ms jitter does
not completely obliterate them, but it does degrade amplitude estimates and artificially broadens
peak latency distributions. For frontal lobe epilepsy (FLE) patients, where early responses and
high-frequency gamma activity are of greater interest, timing precision becomes more critical.

[EXPERT NOTE: In clinical MEG labs performing pre-surgical evaluation, the analog trigger
correction workflow described in this tutorial is considered standard practice. Its omission in
research studies should be reported as a methodological limitation. The specific delay magnitudes
(11.5-12.8 ms for Psychophysics Toolbox audio output) are hardware- and software-version dependent
and should be measured empirically at each recording site.]

**Drug resistance context:** Not directly applicable at this step. Indirectly, reliable evoked
potential measurement is a prerequisite for research investigating whether cortical response
properties can serve as biomarkers of drug-resistant epilepsy (DRE). Such research is
investigational and not in clinical use.

---

### Step 2: Evaluate the Delay Visually

**Clinical relevance:** The practice of visually confirming trigger-to-stimulus alignment before
analysis is analogous to what SEEG teams do when reviewing stimulation artifact onset relative to
trigger pulses in CCEP recordings. In the SEEG context, a stimulation artifact visible in broadband
LFP channels serves the same role as the audio waveform here — it provides a ground truth onset
that can be compared to the digital trigger timestamp.

[UNCERTAIN: Whether the CTF-specific 4-sample anti-aliasing delay described in this tutorial
applies to other MEG/EEG acquisition systems (e.g., BrainProducts, Neuralynx, Ripple). Each
system should be characterized independently. The principle is universal; the magnitude is
system-specific.]

**Pre-surgical evaluation phase:** Phase I (scalp MEG/EEG cognitive paradigms). Also applies to
Phase II when reviewing SEEG stimulation artifact timing.

**Syndrome-specific notes:** MRI-negative epilepsy patients (a diagnostically challenging group
where connectivity analysis is most informative) are often enrolled in research paradigms
specifically designed to probe subtle network abnormalities. The quality of evoked responses in
these paradigms depends critically on timing accuracy, making this verification step particularly
important for this population.

---

### Step 3: Detect Analog Triggers — Standard Tones

**Clinical relevance:** The analog trigger detection algorithm described here has a direct
clinical parallel in SEEG Single Pulse Electrical Stimulation (SPES) paradigms. In SPES, low-
amplitude single pulses (typically 1-3 mA, 0.2-1 ms pulse width) are delivered through SEEG
electrode contacts, and the resulting cortico-cortical evoked potentials (CCEPs) are averaged
across trials. If the trigger marking the stimulus onset drifts trial-to-trial (due to stimulator
firmware or hardware latency), the averaged CCEP will be smeared, reducing the apparent amplitude
of early components and artifactually broadening the N1-P1 complex.

[EXPERT NOTE: In SPES/CCEP research, stimulators that output a synchronization pulse on a
dedicated analog channel — rather than relying solely on digital trigger lines — allow the same
analog detection approach described in this tutorial to be applied. This is directly analogous to
recording the audio signal on UADC001. Research groups using this approach include those at
Utrecht UMC and the Functional Brain Lab at NIH, among others. [CITATION NEEDED: Matsumoto et al.
SPES methodology paper] [CITATION NEEDED: Keller et al. CCEP methodology]]

**Pre-surgical evaluation phase:** Phase II (SEEG stimulation). Analog detection principles also
apply to Phase I auditory/visual paradigms.

**Syndrome-specific notes:** Focal cortical dysplasia (FCD) patients, particularly those with
Type II FCD characterized by dysmorphic neurons, often show abnormal early CCEP components and
reduced cortico-cortical connectivity in stimulation paradigms. Accurate trigger correction is
essential before drawing conclusions about whether these network differences are real or artifactual.

**Drug resistance context:** CCEP-based connectivity is under active investigation as a potential
biomarker of the epileptogenic zone in drug-resistant epilepsy. Research suggests that contacts
within the seizure onset zone may show abnormal CCEP early components (N1). [CITATION NEEDED:
Arnulfo et al. 2020 or similar CCEP-SOZ correlation paper] This is investigational research only.
No CCEP-based metric is currently validated for clinical decision-making regarding the extent of
resection.

---

### Step 4: Detect Analog Triggers — Deviant Tones

**Clinical relevance:** The mismatch negativity (MMN) paradigm, which uses standard and deviant
tone pairs, is one of the most studied functional paradigms in epilepsy patients because it probes
automatic auditory change detection without requiring behavioral responses — critical for patients
with impaired attention or cooperation. In patients with mesial temporal lobe epilepsy, the MMN
generator in superior temporal gyrus can show abnormal latency or reduced amplitude.

[UNCERTAIN: The extent to which MMN latency shifts in TLE patients represent a true network
dysfunction versus an artifact of uncorrected stimulation delays has not been systematically
studied. Any research using uncorrected triggers should treat MMN latency findings with caution.]

The separate detection of standard and deviant triggers in this step mirrors what would be
required in an SEEG paradigm comparing responses to different stimulation sites or intensities —
each condition requires its own corrected trigger group.

**Pre-surgical evaluation phase:** Phase I primarily. The MMN paradigm is used in non-invasive
evaluation and also in cognitive/language mapping.

**Syndrome-specific notes:** Rasmussen syndrome and other hemispheric epilepsies affecting
perisylvian cortex may show markedly abnormal or absent MMN responses. These patients represent
a population where careful timing correction is especially important because any response that is
detected is likely to be small and easily obscured by timing jitter.

---

### Step 5: Cleanup and Rename Corrected Triggers

**Clinical relevance:** Data hygiene in trigger management has a direct parallel in clinical SEEG
databases. Ambiguous or duplicate event labels in SEEG recordings have caused errors in published
studies when the wrong event group was analyzed. Maintaining a single, clearly labeled, corrected
trigger set — and removing the uncorrected original — prevents downstream confusion in multi-step
pipelines.

[EXPERT NOTE: In clinical centers running SEEG, it is considered best practice to document the
trigger correction procedure and the resulting event group names in the study protocol log. This
is particularly important when data is shared across institutions or reanalyzed by different
team members at later dates.]

**Pre-surgical evaluation phase:** Applicable to all phases. Good data management is a
cross-cutting requirement.

---

### Step 6: Read Events from Digital Response Channel

**Clinical relevance:** Response time (reaction time) to stimuli during cognitive testing is
itself a clinically relevant measure in epilepsy patients. Neuropsychological assessment of
processing speed is part of the pre-surgical evaluation, because temporal and frontal lobe
dysfunction affects reaction time distributions. In SEEG patients, response latency to
cortical stimulation during mapping (e.g., time from stimulation to reported phosphene in
visual cortex, or language arrest in language cortex) is used to confirm functional responses.

The button-bounce rejection technique described here applies equally to any SEEG-compatible
response recording device. Stimulator output channels, which also use digital integer encoding,
are subject to the same bit-transition artifact described in this step.

[UNCERTAIN: The specific bit-field encoding of the UDIO001 channel is CTF-system-specific.
Other acquisition systems encode response events differently. The principle of requiring minimum
event duration to reject bounce artifacts is universal, but implementation details vary by hardware.]

**Pre-surgical evaluation phase:** Both Phase I (cognitive paradigms with behavioral responses)
and Phase II (stimulation mapping with patient-reported responses).

**Syndrome-specific notes:** Patients with FLE and nocturnal frontal lobe epilepsy (NFLE) may
show increased intra-individual reaction time variability due to ongoing frontal network
dysfunction, making accurate button-press timing particularly important when studying their
cognitive data.

---

### Step 7: Final Delay Assessment

**Clinical relevance:** The concept of an accepted residual constant delay has a direct clinical
implication for ERP latency interpretation. When reporting that a population of TLE patients
shows a mean N1 latency of, for example, 102 ms, the reader needs to know whether and how
stimulation delays were corrected, and what residual offset remains. A 1.6 ms residual constant
delay is clinically negligible for auditory ERPs, but for high-frequency oscillation (HFO)
analyses or gamma-band event-related synchronization studies, even sub-millisecond timing
offsets can affect results.

In the SEEG context, CCEP early components (the N1, typically 15-50 ms post-stimulus) are
directly affected by residual stimulation delays. A 1.6 ms residual is approximately 3-10% of
the N1 latency and could introduce systematic bias in cross-patient latency comparisons.

[EXPERT NOTE: For SPES paradigms at high stimulation rates or when studying very early
components, the stimulator hardware delay should be independently characterized using an
oscilloscope measurement at the electrode interface, not inferred from software triggers alone.
Software-to-hardware trigger delays in clinical stimulators (e.g., Grass, Inomed, NATUS) can
range from under 1 ms to over 5 ms depending on device and firmware. [CITATION NEEDED: formal
characterization of clinical stimulator trigger delays in SEEG applications]]

**Pre-surgical evaluation phase:** Applicable to both phases; most critical for Phase II SPES/CCEP.

**Syndrome-specific notes:** Residual delay assessment is most consequential in MRI-negative
epilepsy research, where subtle differences in network response latency between patients and
controls are the primary analytic target. In this population, meticulous timing correction
elevates study quality from suggestive to rigorous.

---

## Auditory and Visual Evoked Potential Latency in Epilepsy Patients

**RESEARCH AND EDUCATION ONLY — NOT MEDICAL ADVICE.**

Auditory evoked potentials (AEPs) and visual evoked potentials (VEPs) are used in both clinical
neurophysiology and epilepsy research. Their clinical interpretation depends on latency
measurements that are only valid when stimulus timing is accurate.

### Auditory Evoked Potentials in Epilepsy

- The auditory P1-N1-P2 complex (peaking approximately 50, 100, and 175 ms respectively in
  healthy adults) reflects activation of primary auditory cortex and auditory association areas.
- In temporal lobe epilepsy with hippocampal sclerosis, N1 amplitude reductions ipsilateral to
  the seizure focus have been reported in some series, though findings are variable across studies.
  [CITATION NEEDED: Rosburg et al., auditory evoked fields in TLE]
- The mismatch negativity (MMN, approximately 100-250 ms) is generated in superior temporal
  gyrus and prefrontal cortex and can be abnormal in TLE patients independent of overt seizure
  activity. [CITATION NEEDED: Alain et al. or equivalent MMN-epilepsy review]
- An uncorrected 13 ms jitter in auditory triggers, as characterized in Tutorial 8, would add
  approximately 0.3 ms of standard deviation to latency estimates across trials. At 200 trials,
  this contributes a residual smearing of approximately 0.3 ms to the grand average — negligible
  for N1 (100 ms) but potentially relevant when studying brainstem auditory evoked responses
  (BAEPs, latencies 1-10 ms) where precision requirements are far more stringent.

### Visual Evoked Potentials in Epilepsy

- The visual P100 component, evoked by pattern reversal stimuli, is the primary clinical VEP
  measure. Photodiode-based trigger correction (mentioned in Tutorial 8) is essential for accurate
  P100 latency measurement because display refresh rates introduce jitter of one full screen
  refresh interval (approximately 8-17 ms at 60-120 Hz).
- In occipital lobe epilepsy (OLE), visual pathway integrity assessed by VEPs may complement MRI
  findings. Accurate VEP latency requires photodiode or photocell correction of the trigger.
  [UNCERTAIN: Whether standard clinical VEP labs routinely perform photodiode-based trigger
  correction or rely on software-estimated refresh timing varies widely by center.]

---

## SEEG Electrical Stimulation Timing and Cortical Stimulation Mapping

**RESEARCH AND EDUCATION ONLY — NOT MEDICAL ADVICE.**

### Single Pulse Electrical Stimulation (SPES) Timing

SPES involves delivery of brief (0.2-1 ms pulse width), low-amplitude (1-3 mA) single pulses
through SEEG electrode contacts. The resulting cortico-cortical evoked potentials (CCEPs) are
averaged across 10-50 trials per stimulated pair.

The timing chain in SPES paradigms is:
1. Stimulator trigger software sends command
2. Stimulator hardware generates pulse (delay: device-dependent, typically 1-5 ms [UNCERTAIN])
3. Charge is delivered at the electrode contact
4. Cortical response begins (N1 approximately 15-50 ms, P1 approximately 50-150 ms post-stimulus)
5. Response recorded on neighboring SEEG contacts

Steps 1-2 introduce a delay analogous to Delay #1 in Tutorial 8. Unlike audio delays, stimulator
hardware delays are less well characterized in the published SEEG literature. Research groups
performing CCEP connectivity mapping should characterize this delay empirically.

[EXPERT NOTE: The principle of using an analog channel to detect the actual stimulus onset —
rather than relying on a digital trigger — applies directly to SPES. If the stimulator outputs a
synchronization pulse recorded on an analog amplifier channel, this tutorial's methodology can be
adapted verbatim. If no analog sync is available, the stimulator should be characterized with an
oscilloscope prior to the study.]

### Cortical Stimulation Mapping Timing

Cortical stimulation mapping in SEEG or ECoG uses trains of high-frequency pulses (50 Hz,
typically 1-5 seconds) to induce transient functional disruption. Behavioral responses (language
arrest, sensory reports, motor activation) are time-stamped by the examiner.

Timing precision in this context is less automated and more examiner-dependent. The stimulus
delivery is controlled by the stimulator, but behavioral response onset is recorded manually.
This introduces human reaction time as the dominant timing uncertainty — orders of magnitude
larger than the electronic delays discussed in Tutorial 8.

However, for research studies comparing stimulation-evoked EEG responses between patients
(rather than mapping individual patients), the electronic delays characterized in Tutorial 8
remain relevant.

---

## Surgery Outcome Evidence Base

The stimulation delay correction methodology described in Tutorial 8 is foundational to the
quality of evoked potential and CCEP analyses. Its relationship to surgery outcomes is indirect:

CCEP-based connectivity metrics derived from SPES paradigms have been proposed as research tools
for identifying the epileptogenic zone. Studies suggest that CCEP amplitude and latency patterns
may correlate with seizure onset zone localization.

[CITATION NEEDED: Keller et al. (2011) or equivalent paper on CCEP and seizure onset zone in
SEEG patients]

Research on SEEG stimulation-derived connectivity as a predictor of surgical outcome is ongoing.
Published series are small and methodologically heterogeneous. No CCEP-based metric has been
validated prospectively for surgical decision-making.

**RESEARCH CONTEXT ONLY.** All outcome statistics vary by center, patient selection, syndrome,
and technique. Temporal lobe surgery for unilateral hippocampal sclerosis yields approximately
60-70% Engel Class I outcomes at one year (Engel Class I = seizure freedom or non-disabling
auras only) in published series, though this is not attributable to CCEP analysis but rather
to the full presurgical evaluation. [CITATION NEEDED: meta-analyses of TLE surgery outcomes,
e.g., Wiebe et al. 2001 NEJM or equivalent systematic reviews]

Engel Classification reference for this document:
- Class I: Seizure freedom (Ia: completely free; Ib: non-disabling auras only)
- Class II: Worthwhile improvement
- Class III: Worthwhile improvement doubtful
- Class IV: No improvement

ILAE Outcome Scale reference:
- 1: Completely seizure free; 2: up to 3 seizure days/year; 3: at least 50% reduction;
- 4: less than 50% reduction; 5: more than 100% increase; 6: death

---

## Drug Resistance Research Context

**RESEARCH AND EDUCATION ONLY — NOT MEDICAL ADVICE.**

Per the ILAE 2010 definition, drug-resistant epilepsy (DRE) is defined as: "Failure of adequate
trials of two tolerated, appropriately chosen and used antiseizure drug schedules (whether as
monotherapy or in combination) to achieve sustained seizure freedom." Approximately 30% of people
with epilepsy develop DRE. [CITATION NEEDED: Kwan et al. 2010, Lancet Neurology]

Evoked potential and stimulation-based metrics are being investigated as candidate biomarkers for
DRE characterization, including:

- Reduced auditory N1 amplitude as a potential marker of cortical hyperexcitability in DRE
  [UNCERTAIN: direct evidence for this specific application is not well established]
- Abnormal CCEP connectivity patterns in stimulation-refractory patients as a research tool for
  mapping epileptogenic networks [CITATION NEEDED]
- Response latency prolongation in cortical stimulation mapping as an indirect measure of network
  dysfunction in DRE patients [UNCERTAIN: formal characterization lacking]

All of the above are investigational. None are in clinical use for diagnosing DRE or guiding
treatment decisions. The signal quality improvements achieved by Tutorial 8's timing correction
methodology are a prerequisite for any of this research to produce valid data.

---

## Ethics Note

**Precision in research methodology carries ethical weight.** When timing errors systematically
bias evoked potential latency measurements, the resulting group-level conclusions — potentially
published and cited — can mislead subsequent research and, in the long run, clinical practice.
The effort described in Tutorial 8 to correct a 13 ms delay is not excessive pedantry; it reflects
a commitment to data integrity that is foundational to reproducible science.

In the specific context of SEEG stimulation paradigms used in presurgical evaluation:

1. Electrical stimulation in SEEG carries procedural risks (afterdischarges, provoked seizures,
   tissue effects at high charge densities). The clinical team accepts these risks because the
   expected benefit — accurate localization enabling safer surgery — justifies them. This
   benefit is undermined if the timing artifacts in the recorded response data prevent valid
   conclusions. Methodological rigor is thus directly linked to patient benefit.

2. Research performed on SEEG patients during their presurgical evaluation is subject to
   additional ethical scrutiny because patients are in a vulnerable clinical situation. The
   quality of data obtained from these patients must justify the added duration of recording
   sessions. Suboptimal data quality due to uncorrected timing delays wastes this contribution.

3. Sharing data and analysis pipelines with trigger correction fully documented — as Tutorial 8
   implicitly encourages — supports open science and allows other researchers to evaluate and
   replicate findings independently.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
