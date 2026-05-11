---
agent: epilepsy-clinician
source_tutorial: reviewraw
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 5 — Review Continuous Recordings

## Clinical Motivation

Visual review of raw electrophysiological recordings is the foundational act of clinical neurophysiology. Before any algorithm runs, before any connectivity metric is computed, a clinician or trained researcher must inspect the raw signal. This tutorial teaches that skill within the Brainstorm environment.

In the context of epilepsy, raw review is not a preliminary step — it is itself a diagnostic act. The identification of interictal epileptiform discharges (IEDs), seizure onset patterns, propagation sequences, and high-frequency oscillations (HFOs) during visual review directly informs the epileptogenic zone (EZ) hypothesis that guides the entire pre-surgical evaluation. For SEEG recordings, where up to 18 electrodes each carrying 8–18 contacts produce data streams exceeding 150 channels simultaneously, systematic and technically correct visual review is both challenging and irreplaceable.

The skills in this tutorial — switching between continuous and epoched display, selecting montages, adjusting amplitude scales, setting axis resolution, and applying transient visualization filters — map directly onto the daily practice of reviewing long-term EEG monitoring (LTM) and SEEG recordings in an epilepsy monitoring unit (EMU).

This tutorial fits within Phase I (non-invasive) and Phase II (invasive SEEG/ECoG) of pre-surgical evaluation. The same Brainstorm interface and principles apply to both scalp EEG and intracranial SEEG data, provided the appropriate channel file and montage are configured.

---

## Step-by-Step Clinical Notes

### Step 1: Open the Recordings

**Clinical relevance:** The act of opening a raw recording file — without modifying the underlying data — mirrors the clinical workflow of loading a recording for review in any commercial EEG review software (Natus Neuro, Persyst, Micromed SystemPlus, etc.). The "Link to Raw File" paradigm in Brainstorm is clinically important because it guarantees data integrity: the original recording is never altered during visual review. This is particularly critical for legal and regulatory reasons when recordings are part of a formal pre-surgical evaluation or medicolegal case.

In SEEG practice, the raw file is the medicolegal record of the implantation. Any modification of that file — even resampling or re-referencing — requires explicit documentation. Brainstorm's non-destructive linking model respects this principle.

**Pre-surgical evaluation phase:** Phase I and Phase II.

**Syndrome-specific notes:** Applicable across all focal epilepsy syndromes. For temporal lobe epilepsy (TLE) with hippocampal sclerosis (HS), the recording file will often contain characteristic anterior temporal IEDs visible even on scalp MEG or EEG. For frontal lobe epilepsy (FLE), seizures may be brief and nocturnal, requiring efficient navigation across many hours of recording. For focal cortical dysplasia (FCD), discharges may be subtle and restricted to a small cortical region, demanding careful montage and amplitude calibration.

**Drug resistance context:** [RESEARCH CONTEXT ONLY] In drug-resistant epilepsy (DRE), defined by ILAE 2010 as "failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules to achieve sustained seizure freedom," raw recording review is the first step in documenting seizure burden, IED frequency, and semiology — all of which contribute to the multidisciplinary team's determination of surgical candidacy. IED rate on intracranial recordings has been investigated as a potential biomarker of EZ extent; this remains investigational [CITATION NEEDED: IED rate as EZ biomarker, SEEG literature].

---

### Step 2: Navigate in Time

**Clinical relevance:** Long-term monitoring in the EMU typically spans 5–14 days of continuous recording. SEEG implantations often yield 7–21 days of intracranial data. A 10-day recording at 2048 Hz across 150 SEEG channels represents an extraordinary volume of data. Efficient time navigation — using keyboard shortcuts, epoch selectors, and absolute timestamp display — is not merely a software convenience; it determines how thoroughly a recording can be reviewed in the available clinical time.

In SEEG practice, clinicians typically prioritize: (1) review of all annotated clinical seizures, (2) review of subclinical electrographic seizures identified by automated detection, and (3) systematic sampling of interictal periods for IED identification. The ability to jump to absolute clock times (e.g., 02:47:13 when an alert nurse noted behavioral change) is clinically indispensable, which is why absolute time display (discussed in Step 7 implicitly via axis resolution) matters.

**Pre-surgical evaluation phase:** Phase I and Phase II.

**Syndrome-specific notes:** For FLE, nocturnal hypermotor seizures are clustered and brief (often 5–30 seconds). Efficient navigation to nighttime segments is essential. For absence epilepsy or Lennox-Gastaut syndrome, generalized discharges are frequent and reviewing patterns across many hours is necessary to characterize the burden and morphology.

[EXPERT NOTE: In clinical SEEG review, the standard practice at most French and Italian SEEG centers is to review all seizures in full (onset to offset) before sampling interictal periods. The "onset pattern" — the first 5–10 seconds of ictal activity on the most involved contacts — is the highest-yield portion of any SEEG recording for EZ localization.]

---

### Step 3: Switch Epoched/Continuous Mode

**Clinical relevance:** This step has a direct clinical analog. Commercial EEG systems (particularly older CTF, Grass, and Natus systems) often store data in fixed-length pages (epochs) of 10 or 30 seconds. When reviewing for seizures that span page boundaries — a common occurrence in TLE where ictal discharges may evolve over 60–120 seconds — the artificial page break interrupts visual review and can cause the reviewer to miss the seizure onset or offset.

Continuous display mode removes this artifact of storage format, presenting the recording as the uninterrupted physiological event it represents. In SEEG, this is particularly important because SEEG seizures often begin subtly (low-amplitude fast activity) and evolve over 20–60 seconds before recruiting additional contacts — reviewing across page breaks introduces systematic blind spots in seizure onset identification.

**Pre-surgical evaluation phase:** Phase I and Phase II.

**Syndrome-specific notes:** Most directly relevant to TLE (longer seizures, clear onset-propagation sequences) and FLE (very short seizures that may begin and end within a single page, but whose high-frequency onset may straddle a page boundary). For FCD, the initial ictal discharge can be restricted to 1–3 SEEG contacts, and any display discontinuity may cause that critical onset segment to be missed.

[EXPERT NOTE: The CTF-specific storage format described in this tutorial is a technical artifact of one acquisition system. In clinical SEEG practice, Micromed SystemPlus, Deltamed Coherence, and Nihon Kohden systems each have their own epoch/continuous conventions. The principle — always verify display mode before reviewing seizure onset — generalizes across all platforms.]

---

### Step 4: Select Display Mode (Butterfly / Column)

**Clinical relevance:** The two display modes map directly onto recognized clinical reading paradigms.

Column (stacked) display is the universal standard for clinical EEG and SEEG reading. Each channel occupies a fixed vertical lane; the reader scans down the column and across time simultaneously, pattern-matching against internalized templates for spike morphology, seizure onset patterns, and artifact waveforms. The standard clinical EEG review layout at 10 mm/s or 30 mm/s is a column display.

Butterfly (overlay) display has no direct clinical equivalent in formal reporting but is valuable as a rapid screening tool. In SEEG, overlaying all contacts of a single electrode shaft in butterfly mode allows the reader to immediately identify which contacts show activity distinct from the background — this is a common informal technique for rapid seizure onset localization during SEEG review conferences.

**Pre-surgical evaluation phase:** Phase I and Phase II.

**Syndrome-specific notes:** For MRI-negative epilepsy (MRE), where the EZ may occupy only a few square centimeters and be sampled by only 2–4 SEEG contacts, butterfly display of those contacts can reveal subtle onset activity that would be visually diluted in a full column display.

---

### Step 5: Montage Selection

**Clinical relevance:** This is one of the most clinically consequential steps in the entire tutorial. Montage selection in SEEG is not merely an organizational convenience — it defines what the reader can and cannot see.

In scalp EEG clinical practice, standard montages include longitudinal bipolar ("double banana"), transverse bipolar, and average reference. Each montage emphasizes different spatial patterns. A spike that is prominent in the bipolar montage may be reduced or abolished in average reference if it is truly widespread, while a focal spike may be enhanced in average reference if the reference is distant.

In SEEG, the analogous montage choices are:
- **Monopolar (referential) montage**: Each contact referenced to a distant, uninvolved contact (e.g., an extracranial electrode or a white matter contact). Preserves absolute voltage, essential for identifying low-amplitude fast activity at seizure onset.
- **Bipolar montage**: Adjacent contacts on the same electrode shaft subtracted from each other. Maximizes spatial resolution, cancels widespread activity, and reveals the contacts immediately adjacent to a focal discharge. The most commonly used montage for SEEG seizure onset localization.
- **Local average reference (LAR)**: Each contact referenced to the average of its neighbors on the same shaft. Intermediate spatial resolution.

[EXPERT NOTE: In clinical SEEG practice, nearly all centers begin seizure review in a bipolar montage and confirm findings in monopolar. The bipolar montage is the standard for SEEG publications [CITATION NEEDED: standard SEEG methodology reference, e.g., Bancaud and Talairach tradition]. Brainstorm's montage editor (Tutorial MontageEditor, not covered in this tutorial) enables construction of custom bipolar SEEG montages — this is a critical capability for any SEEG research workflow.]

**Pre-surgical evaluation phase:** Phase II most critically; Phase I for scalp EEG.

**Syndrome-specific notes:** For TLE, standard montages emphasize anterior temporal and mesial temporal contacts (hippocampus, amygdala, entorhinal cortex). For FLE, frontal and premotor contacts are prioritized. For FCD in the parietal or occipital lobe, appropriate posterior montages are required.

---

### Step 6: Amplitude Scale Adjustment

**Clinical relevance:** Amplitude calibration is a standardized clinical requirement. The American Clinical Neurophysiology Society (ACNS) and International Federation of Clinical Neurophysiology (IFCN) specify standard display parameters for clinical EEG: 7 µV/mm amplitude scale, 30 mm/s paper speed equivalent. These standards exist specifically because waveform morphology — and therefore the diagnostic impression — changes systematically with scale.

An interictal epileptiform discharge (IED) consists of: (1) a sharp component (spike: 20–70 ms duration; or sharp wave: 70–200 ms duration), (2) obligatory after-going slow wave, and (3) field distribution across multiple channels. At incorrect amplitude scales, the spike may resemble a normal sharp transient, and the slow wave may be invisible. The visual diagnosis of an IED is fundamentally a scale-dependent judgment.

For SEEG, where signal amplitudes can range from a few microvolts (single-unit activity, not routinely reviewed) to several millivolts (large ictal discharges), amplitude calibration must be explicitly set for each review context:
- Interictal IED review: typically 300–500 µV full-scale on SEEG, equivalent to ~200 µV/cm
- Seizure onset fast activity review: 100–200 µV full-scale to resolve low-amplitude beta/gamma onset
- High-frequency oscillation (HFO) review: often 50–100 µV full-scale after high-pass filtering above 80 Hz

DC offset removal is particularly important for SEEG electrodes, which can exhibit significant DC drift due to electrode-tissue impedance changes, especially in the first 24–48 hours after implantation. Without DC offset removal, slow drifts dominate the display and obscure fast activity.

[EXPERT NOTE: SEEG electrodes (DIXI Medical, PMT, Ad-Tech) exhibit slow polarization potentials and ictal DC shifts that are physiologically meaningful but are typically removed for IED and HFO review to reduce display clutter. Whether to preserve or remove DC components depends on the research question. [UNCERTAIN: specific impedance characteristics vary by electrode manufacturer and are not standardized in the literature.]]

**Pre-surgical evaluation phase:** Phase I and Phase II.

**Syndrome-specific notes:** For HFO research in FCD and TLE, precise amplitude scaling at 80–500 Hz after high-pass filtering is essential. For generalized epilepsy syndromes, amplitude scaling for generalized spike-wave at 1–4 Hz requires a wider vertical range than focal SEEG review.

---

### Step 7: Set Axis Resolution

**Clinical relevance:** This step directly implements clinical EEG display standards within the Brainstorm research environment. The explicit setting of time-per-pixel and amplitude-per-pixel resolution reproduces the standardized display conditions under which clinicians have developed their diagnostic pattern recognition.

A critically important application of fixed axis resolution in epilepsy research is HFO detection. High-frequency oscillations — ripples (80–250 Hz) and fast ripples (250–500 Hz) — are proposed biomarkers of the EZ that have attracted intense research interest over the past two decades. [RESEARCH CONTEXT ONLY — HFOs as EZ biomarkers are investigational; CITATION NEEDED: Staba et al. (2002); Bragin et al. (1999); Jacobs et al. (2012)]

The morphological distinction between pathological HFOs (sharp oscillatory bursts superimposed on sharp waves or spikes) and artifactual high-frequency activity (muscle artifact, 60/50 Hz harmonics, electrode noise) depends on visual criteria that are heavily scale-dependent. Published HFO visual detection guidelines recommend specific display parameters: typically 200 ms time windows at 0.1–0.5 ms/pixel, and amplitude scales of 50–200 µV full-scale. Without reproducible axis resolution settings, visual HFO detection is not replicable.

[EXPERT NOTE: The IFCN HFO Consortium and the International League Against Epilepsy (ILAE) HFO Task Force have published guidelines for visual HFO detection [CITATION NEEDED: Zijlmans et al. (2017) Clinical neurophysiology; Frauscher et al. (2017) Brain]. These guidelines specify display parameters that can and should be implemented using Brainstorm's axis resolution feature for research consistency.]

**Pre-surgical evaluation phase:** Phase I and Phase II. Most critical for Phase II SEEG HFO research.

**Syndrome-specific notes:** HFO research is most developed in TLE (mesial temporal HFOs, particularly fast ripples in the hippocampus) and FCD (HFOs at the periphery of the dysplastic cortex). For MRI-negative epilepsy, HFOs may provide the only electrophysiological localizing sign [CITATION NEEDED: Worrell et al. (2008); Jacobs et al. (2010)].

**Drug resistance context:** [RESEARCH CONTEXT ONLY] HFO rate and spatial extent have been investigated as potential biomarkers of drug-resistant epilepsy and surgical outcome. Studies report associations between high HFO rates and poor surgical outcomes when HFO-generating tissue is not fully resected [CITATION NEEDED: Jacobs et al. (2012) Brain; Wu et al. (2010) Epilepsia]. These associations are research findings and are NOT currently part of clinical decision-making protocols at most centers. ILAE 2010 drug resistance definition applies: DRE requires failure of two appropriate ASM trials; HFO biomarker status does not modify this definition.

---

### Step 8: Visualization Filters

**Clinical relevance:** The transient visualization filter is one of the most powerful and most misused features in EEG review software. Its clinical relevance spans three distinct domains:

**1. Standard EEG review filters:**
The ACNS recommends reviewing clinical scalp EEG with a high-pass filter of 1 Hz (to remove slow drifts) and a notch filter at 50 or 60 Hz (to suppress power-line interference). These are applied as display filters without permanently altering the data. Brainstorm's visualization filter implements exactly this paradigm.

**2. Ictal onset pattern characterization:**
The initial ictal discharge in SEEG frequently takes the form of low-amplitude, high-frequency activity (LAHFA) in the beta or low-gamma band (15–40 Hz), often called the "low-amplitude fast activity" or "electrodecremental response." This pattern is most visible with a high-pass filter of 15–30 Hz and moderate low-pass of 80–100 Hz. [EXPERT NOTE: LAHFA at seizure onset in SEEG is associated with more favorable surgical outcomes in some series, though this relationship is not straightforward and is subject to active investigation [UNCERTAIN: outcome associations with specific ictal onset patterns remain contested in the literature; CITATION NEEDED: Perucca et al. (2014) Brain; Lagarde et al. (2019)]]

**3. High-frequency oscillation detection:**
To visually detect HFOs, a high-pass filter of 80 Hz (for ripples) or 250 Hz (for fast ripples) is applied in conjunction with narrow amplitude scaling (Step 7). This is the standard practice in SEEG HFO research. The critical distinction between pathological HFOs and artifacts requires:
- Pathological ripples: 80–250 Hz, 4–6 cycles, occurring on the negative phase of an IED or independently during sleep
- Pathological fast ripples: 250–500 Hz, typically 4–6 cycles, often visible only on 1–3 contacts
- Artifacts mimicking HFOs: electrode movement (broadband, typically coincident with patient movement), 50/60 Hz harmonics (perfectly regular, sinusoidal, not burst-shaped), muscle artifact (higher frequency, not contact-specific), electronic noise (persistent, not state-dependent)

[EXPERT NOTE: The visual distinction between pathological HFOs and artifacts is one of the most challenging tasks in clinical SEEG research. Inter-rater agreement for visual HFO detection ranges from modest to good (kappa 0.4–0.7 in published studies) [CITATION NEEDED: Zijlmans et al. (2012); Frauscher et al. (2017)]. Automated HFO detectors improve throughput but require visual validation of detected events. The combination of Brainstorm's visualization filters with manual event marking (Tutorial 7: EventMarkers) is the recommended workflow for HFO research.]

**Distinguishing pathological from artifactual high-frequency activity — a clinical framework:**

| Feature | Pathological HFO | Artifact |
|---|---|---|
| Spatial specificity | 1–4 contacts, anatomically coherent | Random contacts OR all contacts simultaneously |
| Temporal coupling | Coupled to IED or sleep slow-wave | Random or coupled to movement |
| Waveform | Oscillatory burst, 4–8 cycles | Variable; often non-oscillatory or perfectly sinusoidal |
| State dependence | Increased during NREM sleep | Often persistent across states (electronic noise) |
| Frequency stability | Narrow-band within session | Broadband (movement) or exactly 50/60 Hz (line noise) |
| Filter response | Resolves with correct high-pass | Persists at all filter settings (electronic noise) |

This table represents expert consensus based on published visual detection guidelines [CITATION NEEDED: Frauscher et al. (2017) Brain HFO Consortium guidelines].

**Pre-surgical evaluation phase:** Phase II most critically for HFO and ictal onset pattern work. Phase I for standard artifact suppression in scalp EEG review.

**Syndrome-specific notes:**
- TLE: Mesial temporal fast ripples (250–500 Hz) in the hippocampus and entorhinal cortex are the most studied HFOs in epilepsy research. Ripple rate during interictal NREM sleep is the most commonly reported measure.
- FCD: HFOs, particularly fast ripples, show strong spatial overlap with the dysplastic cortex on MRI. In MRI-negative cases, HFO localization may guide SEEG implantation strategy on repeat evaluation.
- FLE: Ictal onset patterns in FLE often include very brief (2–5 second) fast activity bursts; the short duration requires precise temporal navigation and narrow time-window display.

**Drug resistance context:** [RESEARCH CONTEXT ONLY] The use of HFO rate as a predictor of drug resistance is under active investigation. Some studies report higher HFO rates in DRE compared to non-DRE patients [CITATION NEEDED: Zijlmans et al. (2009)]. This relationship is investigational, not validated for clinical use, and does not modify ILAE 2010 drug resistance classification criteria.

---

## Surgery Outcome Evidence Base

**RESEARCH AND EDUCATION ONLY — NOT FOR CLINICAL DECISION-MAKING**

The visual review skills taught in this tutorial underpin the localization of the epileptogenic zone, which in turn determines resection boundaries and surgical outcomes. Research suggests the following associations (published statistics, not clinical guarantees):

**Temporal lobe epilepsy with hippocampal sclerosis:**
Surgery (anterior temporal lobectomy or selective amygdalohippocampectomy) in well-selected patients achieves Engel Class I outcomes (seizure freedom) in approximately 60–70% at 1-year follow-up and 50–60% at 5-year follow-up, with progressive attrition over longer follow-up periods.
- Engel Classification: Class I = seizure freedom (Ia: completely free; Ib: non-disabling auras only); Class II = worthwhile improvement; Class III = improvement doubtful; Class IV = no improvement or worsening.
- ILAE Outcome Scale: 1 = completely seizure free; 2 = up to 3 seizure days/year; 3 = ≥50% reduction; 4 = <50% reduction to 100% increase; 5 = >100% increase; 6 = death.
- [CITATION NEEDED: Wiebe et al. (2001) NEJM randomized controlled trial of TLE surgery; Engel et al. (2012) Epilepsia long-term outcomes meta-analysis]

**MRI-negative focal epilepsy:**
SEEG with HFO-guided resection has been reported to improve outcomes in MRI-negative cases, though the evidence base is smaller and more heterogeneous. Class I outcomes in MRI-negative surgical cases average approximately 50–55% in recent series, compared to 60–70% in MRI-positive cases.
- [CITATION NEEDED: Bien et al. (2009); Chassoux et al. (2012); meta-analyses of MRI-negative epilepsy surgery]

**HFO-guided resection:**
Several retrospective studies report that complete resection of the "HFO zone" (the cortical region generating the highest rates of interictal HFOs) is associated with better surgical outcomes compared to incomplete resection. However, prospective randomized evidence is lacking.
- [CITATION NEEDED: Jacobs et al. (2012) Brain; Wu et al. (2010) Epilepsia; van 't Klooster et al. (2015)]

**IMPORTANT CAVEAT:** All outcome statistics above are population-level research findings from published series. Individual patient outcomes depend on syndrome, patient selection, surgical technique, center experience, MRI lesion status, and many other factors. These statistics must NOT be used for individual patient counseling or surgical planning. Results vary significantly by center.

---

## Drug Resistance Research Context

Drug-resistant epilepsy (DRE) is defined by ILAE 2010 as: "Failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy or in combination) to achieve sustained seizure freedom." Approximately 30% of people with epilepsy develop DRE [CITATION NEEDED: Kwan et al. (2010) NEJM].

The raw recording review skills in this tutorial are relevant to DRE research in the following investigational contexts:

1. **IED rate as a DRE biomarker:** Interictal spike frequency and spatial distribution have been proposed as markers of epileptic network extent in DRE. Higher IED rates, particularly widespread bilateral IEDs in presumed focal epilepsy, may indicate a more distributed network that is less amenable to focal resection. [RESEARCH ONLY — CITATION NEEDED: Gelinas et al. (2016); Palmigiano et al. (2017)]

2. **HFO rate as a DRE biomarker:** As discussed above, HFO rates are under investigation as quantitative measures of EZ extent. Higher fast ripple rates on SEEG contacts within the eventual resection zone are associated with worse outcomes in some series. [RESEARCH ONLY — CITATION NEEDED: Jacobs et al. (2012)]

3. **Ictal onset pattern as a DRE predictor:** Specific onset patterns (LAHFA vs. spike-wave onset vs. theta onset) have been correlated with resection outcomes and potentially with ASM responsiveness. This work is investigational. [RESEARCH ONLY — UNCERTAIN: causal relationships between ictal onset pattern type and drug resistance are not established]

All DRE biomarker research above is investigational. None of these measures are in routine clinical use for DRE classification. The ILAE 2010 definition based on ASM trial outcomes remains the clinical standard.

---

## Ethics Note

**Data integrity:** Visual review of raw recordings carries an ethical obligation to avoid modifying the medicolegal record. The "Link to Raw File" paradigm — explicitly reviewing data without altering the source file — is consistent with ethical requirements for pre-surgical EEG/SEEG data management. Researchers working with clinical recordings must ensure appropriate institutional approvals, data de-identification, and chain-of-custody documentation.

**HFO research and clinical translation:** A specific ethical concern in HFO research is the risk of premature clinical translation. HFOs as EZ biomarkers have strong biological plausibility and promising retrospective associations with surgical outcomes, but prospective randomized evidence guiding HFO-based resection planning remains limited as of 2026. Researchers should communicate this uncertainty clearly when presenting HFO-based findings to clinical teams or patients. Presenting HFO localization as equivalent in evidence strength to ictal SEEG onset localization would be misleading and potentially harmful.

**Visual detection subjectivity:** Visual IED and HFO identification involves substantial inter-rater variability. In research publications, inter-rater agreement statistics (Cohen's kappa, intraclass correlation coefficient) must be reported. In clinical settings, major IED or seizure onset disagreements between reviewers should trigger multidisciplinary team discussion rather than unilateral decisions.

**Seizure freedom is not cure:** A key ethical communication principle — patients who achieve Engel Class I outcomes after surgery may remain at risk for late seizure recurrence, continued need for ASM, and ongoing neuropsychological challenges. Surgical outcome reporting must not conflate seizure freedom with cure. Epilepsy treatment is a lifelong process regardless of surgical outcome.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary by center, syndrome, patient selection, and surgical technique.**
