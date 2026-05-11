---
agent: epilepsy-clinician
source_tutorial: timefrequency
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 24 — Time-Frequency Analysis

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**

---

## Clinical Motivation

Time-frequency (TF) analysis occupies a central position in the pre-surgical evaluation of
drug-resistant epilepsy (DRE). The clinical question it addresses is deceptively simple: *where
does the seizure start, and what does the brain look like in the moments before, during, and
after onset?* The answer is encoded not in the raw voltage trace — which is dominated by slow
components and artifact — but in the time-varying spectral content of the signal.

**Drug resistance context:** The ILAE 2010 definition of drug-resistant epilepsy is the
"failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug
schedules (whether as monotherapy or in combination) to achieve sustained seizure freedom."
Approximately 30% of people with epilepsy develop DRE [CITATION NEEDED: Kwan et al., 2010,
Epilepsia]. For these patients, resective surgery or neuromodulation may be the only path to
seizure freedom, and accurate localization of the seizure onset zone (SOZ) is the prerequisite
for any surgical intervention.

Time-frequency analysis contributes to pre-surgical evaluation at two distinct phases:

- **Phase I (non-invasive):** Scalp EEG recordings processed with TF methods can reveal
  interictal and ictal spectral signatures, particularly in the gamma band (30-100 Hz), that
  lateralize the epileptogenic zone when structural MRI is non-lesional. MEG source-level TF
  maps extend this capability with better spatial resolution than scalp EEG.

- **Phase II (invasive SEEG/ECoG):** This is where TF analysis is most powerful. SEEG
  electrodes placed millimeters from the epileptogenic cortex record high-frequency oscillations
  (HFOs, ripples 80-250 Hz, fast ripples 250-500 Hz) that are considered among the most
  specific biomarkers of epileptogenic tissue currently under investigation. Research suggests
  — but has not yet established in clinical guidelines — that complete resection of HFO-generating
  cortex correlates with better surgical outcomes. [CITATION NEEDED: meta-analyses on HFO and
  surgical outcome, e.g., Jacobs et al., 2012, Brain]

**Where this tutorial fits in the workflow:** Tutorial 24 provides the computational
infrastructure for all spectral biomarker analyses in the Brainstorm pipeline. It follows
source estimation (Tutorial 22) and scouts (Tutorial 23), meaning that TF analysis can now be
performed not just at sensors but at anatomically defined cortical locations — a critical
capability for network-level epilepsy research.

---

## Step-by-Step Clinical Notes

### Step 1: Compute Time-Frequency Decomposition Using Morlet Wavelets

**Clinical relevance:** The Morlet wavelet is the workhorse of epilepsy TF analysis because it
provides simultaneous time and frequency localization — essential for characterizing brief,
transient spectral events such as HFOs, ictal onset patterns, and interictal discharges. In
clinical SEEG interpretation, epileptologists visually identify HFOs on raw traces; Morlet
wavelet decomposition makes this detection quantitative, reproducible, and scalable to long
recordings with many electrode contacts.

The wavelet's time-frequency tradeoff (the Heisenberg uncertainty principle) has direct
clinical implications: at low frequencies (delta, theta: 1-8 Hz), the wavelet has poor time
resolution, which is acceptable because seizure onset at these frequencies evolves over seconds.
At high frequencies (HFO range: 80-500 Hz), the wavelet has excellent time resolution but poor
frequency resolution, which is acceptable because what matters clinically is *when* and *where*
HFOs occur, not their precise frequency.

**Pre-surgical evaluation phase:** Phase I (MEG/scalp EEG source-level) and Phase II (SEEG/ECoG).
The method is identical; what changes is the signal quality and the spatial resolution of the
underlying recording.

**Syndrome-specific notes:**
- *TLE (Temporal Lobe Epilepsy):* Morlet TF of hippocampal SEEG contacts typically shows a
  low-frequency (theta: 4-8 Hz) ictal rhythm at onset, followed by gamma synchronization
  spreading into neocortical temporal regions. Pre-ictal HFOs in the hippocampus and entorhinal
  cortex have been reported as early SOZ markers. [CITATION NEEDED: Jacobs et al., 2010, Annals of Neurology]
- *FLE (Frontal Lobe Epilepsy):* Frontal seizures often show rapid high-frequency (gamma/HFO)
  onset with minimal low-frequency buildup, making TF analysis particularly important because
  the onset pattern may be invisible in the raw trace without spectral decomposition.
- *FCD (Focal Cortical Dysplasia):* FCD tissue generates pathological HFOs interictally at
  very high rates. Research — investigational, not in clinical guidelines — suggests that the
  spatial extent of HFO-generating cortex may better define the true epileptogenic zone than
  the visually apparent SOZ on raw SEEG. [CITATION NEEDED: Jacobs et al., 2012, Brain]
- *MRI-negative epilepsy:* In this population, which requires the most sophisticated workup,
  spectral biomarkers from source-level TF maps of MEG or SEEG may be the only localizing
  evidence available. TF analysis is most clinically valuable here.

**Drug resistance context:** Research on HFO rate as a biomarker of DRE severity is
investigational. Studies report correlations between interictal HFO rates and the number of
failed antiseizure medications, but this is not a validated clinical tool and should not
influence prescribing decisions. [UNCERTAIN: DRE-HFO correlation is reported in small series;
no large prospective validation as of knowledge cutoff]

---

### Step 2: Understand and Manage Edge Effects

**Clinical relevance:** Edge effects are not merely a technical nuisance — they can produce
false apparent suppression of pre-ictal spectral activity at epoch boundaries, leading to
incorrect conclusions about the timing of SOZ activation. In SEEG research, a common analysis
paradigm clips epochs starting 10-30 seconds before clinical seizure onset (as marked by
the epileptologist) and ending at offset. If the epoch is not extended sufficiently before
the analysis window, edge effects at low frequencies will contaminate the pre-ictal baseline,
making the SOZ appear less active pre-ictally than it truly is.

**Pre-surgical evaluation phase:** Phase II (SEEG/ECoG). Scalp EEG epochs are typically long
enough that edge effects are not a practical issue for frequencies above 1 Hz, but SEEG
analysis of brief interictal events (spikes, HFOs lasting 20-100 ms) requires careful edge
management at the HFO frequency range.

**Syndrome-specific notes:** In TLE with hippocampal sclerosis, pre-ictal gamma activity
(30-80 Hz) in the 5-30 seconds before clinical onset is a research finding of interest. Edge
effects at gamma frequencies have relatively short duration (the formula FWHM_t = FWHM_tc * fc / f / 2
shows edge effects shrink at higher frequencies), so this is manageable with epoch extension
of 2-5 seconds at gamma. At theta frequencies, edge effects are much longer and demand
proportionally extended epochs.

**Drug resistance context:** Not directly applicable to this step.

---

### Step 3: Normalize Time-Frequency Maps

**Clinical relevance:** The 1/f spectral structure of neural signals means that a raw TF map
will show HFOs as vanishingly small features compared to the dominant low-frequency components.
This is why normalization is a prerequisite for clinical interpretation of TF maps: it places
all frequencies on a comparable scale and reveals the relative activation pattern that the
clinician needs to interpret.

ERS/ERD (Event-Related Synchronization / Event-Related Desynchronization) normalization is
particularly important in the epilepsy context because it expresses ictal and pre-ictal spectral
changes relative to a stable interictal baseline — the natural comparison of interest. For
example:

- Beta-band (13-30 Hz) ERD (power decrease) at ictal onset in motor cortex is a reliable
  correlate of the seizure engaging that region; its lateralization can supplement functional
  MRI for eloquent cortex mapping in pre-surgical evaluation.
- Gamma-band (30-100 Hz) ERS (power increase) marks the spread of ictal activity from the SOZ
  into adjacent cortex and can delineate the extent of the epileptogenic network.
- HFO-band (80-500 Hz) ERS at seizure onset is among the most spatially specific spectral
  markers of the SOZ in research series.

**Pre-surgical evaluation phase:** Phase I (MEG/scalp EEG, for lateralization and broad
localization) and Phase II (SEEG/ECoG, for precise SOZ delineation).

**Syndrome-specific notes:**
- In *MRI-negative FLE*, gamma-band ERS maps from MEG or SEEG may provide the only positive
  localizing evidence for surgical planning. [CITATION NEEDED: Dalal et al., 2008, NeuroImage]
- In *TLE*, beta ERD during automated temporal lobe seizures is a consistent finding and can
  distinguish temporal from extra-temporal onset in ambiguous cases. [CITATION NEEDED]

**Drug resistance context:** ERS/ERD normalization enables cross-patient comparison of spectral
dynamics in DRE cohorts — a prerequisite for group-level research on spectral biomarkers.
All such research is investigational and not validated for individual clinical use.

**Important limitation:** The normalization baseline must be free of pathological activity. In
patients with very frequent interictal discharges (common in severe DRE, FCD, and infantile
spasms), identifying a clean baseline window may be clinically challenging and requires
epileptologist review of the raw traces before selecting the normalization window.

---

### Step 4: Compute TF Using Hilbert Transform

**Clinical relevance:** The Hilbert transform method with bandpass filtering is the preferred
approach for computing HFO power envelopes in epilepsy research because it provides sharper
frequency band boundaries (60 dB stop-band attenuation) than Morlet wavelets. This matters
clinically because HFO detection requires separating physiological ripples (80-250 Hz) from
fast ripples (250-500 Hz), and contamination between bands produces spurious HFO classifications.

The Hilbert approach is also computationally efficient for long-duration SEEG recordings
(hours to days in monitoring units), where wavelet decomposition across broad frequency ranges
becomes memory-intensive.

**Pre-surgical evaluation phase:** Phase II (SEEG/ECoG), primarily. The signal-to-noise ratio
of scalp EEG is insufficient for reliable HFO detection above approximately 80 Hz in most
patients, making Hilbert HFO analysis most useful with intracranial recordings.

**HFO clinical research context — RESEARCH FRAMING, NOT CLINICAL GUIDELINES:**

High-frequency oscillations are classified as:
- *Ripples (80-250 Hz):* Occur in normal hippocampus and neocortex; context-dependent;
  also generated pathologically by epileptogenic tissue. Distinction between physiological
  and pathological ripples requires spatial and temporal context interpretation.
- *Fast ripples (250-500 Hz):* Largely considered pathological when occurring outside
  hippocampus; strong association with epileptogenic tissue in published research.
  [CITATION NEEDED: Staba et al., 2002, Journal of Neurophysiology]

Research suggests — investigational status — that:
1. Interictal HFO rates are higher in the SOZ than in non-SOZ contacts in most published SEEG series.
2. Resection of high-HFO-rate cortex correlates with better surgical outcomes in retrospective studies.
3. Fast ripples may be more specific for the epileptogenic zone than ripples alone.
[CITATION NEEDED: Jacobs et al., 2012, Brain; Zijlmans et al., 2012, Annals of Neurology]

These findings are investigational. HFO detection is not yet a validated biomarker in clinical
surgical planning guidelines as of the knowledge cutoff. No algorithm — including Hilbert-based
HFO power mapping in Brainstorm — should replace epileptologist review and multidisciplinary
team decision-making.

**Syndrome-specific notes:**
- *TLE with hippocampal sclerosis:* Highest-rate HFO contacts typically localize to the
  sclerotic hippocampus, concordant with structural MRI and clinical semiology.
- *FCD:* HFOs may extend beyond the MRI-visible dysplastic cortex; research suggests HFO
  mapping may better define true resection boundaries than MRI alone. [INVESTIGATIONAL]
- *MRI-negative epilepsy:* HFO mapping is most clinically impactful here, as it provides
  localizing evidence independent of structural imaging. [INVESTIGATIONAL]

---

### Step 5: Process Single Trials for Induced Activity

**Clinical relevance:** This is perhaps the most important methodological point for epilepsy
researchers to understand. Ictal and interictal gamma-band and HFO activity is *induced* —
it is not phase-locked to any stimulus or to the seizure onset marker. If TF analysis is
computed on the time-domain average of multiple seizures before spectral decomposition, all
induced (non-phase-locked) components are cancelled by the averaging process, leaving only
phase-locked (evoked) components. The result severely underestimates gamma and HFO activity
at the SOZ.

Correct procedure: compute TF decomposition for each individual seizure epoch, then average
the TF power maps across seizures. This preserves both evoked and induced spectral components
and is the standard approach in published SEEG HFO research.

**Pre-surgical evaluation phase:** Phase I (MEG seizure recordings) and Phase II (SEEG/ECoG
seizure recordings). The principle applies to both interictal epochs (averaged IED-triggered
TF maps) and ictal epochs (averaged seizure TF maps).

**Syndrome-specific notes:**
- In *FLE*, seizure semiology can be stereotyped but the onset EEG pattern variable; single-trial
  TF maps reveal the consistent high-frequency signature at the SOZ across seizures with
  variable appearance in the time domain.
- In *TLE*, ictal theta rhythm at onset is largely evoked (phase-locked to onset); the
  superimposed gamma activity is induced. Single-trial TF averaging is required to detect
  both components simultaneously.

**Drug resistance context:** In DRE cohorts where multiple seizures are recorded during
pre-surgical SEEG implantation, single-trial TF averaging across all recorded seizures improves
signal-to-noise for SOZ characterization — a research benefit relevant to patients with few
or variable seizures during the implantation period.

---

### Step 6: Apply TF Analysis to Scouts and Full Cortical Maps

**Clinical relevance:** Scout-based and full cortical TF maps represent the transition from
sensor-level (electrode-based) analysis to anatomically meaningful, spatially localized
spectral maps. This step is what enables epilepsy researchers to generate the "HFO maps" and
"ictal gamma maps" that are beginning to appear in pre-surgical evaluation research.

For SEEG, where electrodes sample sparsely (8-18 electrodes, each with 8-18 contacts,
covering perhaps 5-10% of the cortex), scout-based TF analysis organizes the spectral data
by anatomical structure (hippocampus, amygdala, insula, cingulate, etc.) and enables
comparison across the sampled network. For MEG source-level data, full cortical TF maps
provide whole-brain coverage at limited spatial resolution (~1 cm).

**Pre-surgical evaluation phase:**
- *Cortical TF maps from MEG:* Phase I, non-invasive whole-brain coverage.
- *Scout TF maps from SEEG sources:* Phase II, high-resolution sparse sampling.

**Syndrome-specific notes:**
- *Hemispheric epilepsy (Rasmussen encephalitis, porencephaly):* Full cortical TF maps from
  MEG can visualize the hemisphere-wide spectral asymmetry — higher interictal gamma power
  in the affected hemisphere — that supports the surgical decision for hemispherotomy.
  [CITATION NEEDED]
- *TLE:* Scout TF maps organized by mesial temporal structures (hippocampus, entorhinal,
  parahippocampal gyrus, amygdala) provide a network-level view of how ictal activity
  propagates through the temporal lobe, informing the extent of resection.
- *MRI-negative neocortical epilepsy:* Full cortical gamma and HFO maps from MEG are among
  the few non-invasive tools that can suggest a candidate region for SEEG electrode placement,
  thereby guiding the Phase II implantation strategy.

**SEEG implantation strategy context:** When MEG source-level TF maps show a focus of elevated
interictal gamma power in a specific gyrus, this information enters the multidisciplinary team's
electroclinical hypothesis and may justify targeting SEEG electrodes to that region. The decision
to implant is made by the neurosurgery-neurology team, weighing the hypothesis against vascular
anatomy (from MRI angiography) and proximity to eloquent cortex (from fMRI/TMS). The TF map
is one input among many.

---

## Cross-Frequency Coupling in Epileptogenesis

**Clinical research context — INVESTIGATIONAL:**

A particularly important application of time-frequency methods not explicitly covered in the
tutorial but directly relevant to epilepsy research is phase-amplitude cross-frequency coupling
(CFC), specifically theta-phase to gamma-amplitude and delta-phase to HFO-amplitude coupling.

Research suggests that pathological CFC — where the phase of a slow oscillation modulates the
amplitude of a fast oscillation — is elevated in epileptogenic tissue compared to normal cortex.
In FCD and hippocampal sclerosis, delta-phase/HFO-amplitude coupling has been proposed as a
marker of the epileptogenic zone that outperforms simple HFO rate in some series.
[CITATION NEEDED: Frauscher et al., 2018, Epilepsia; Weiss et al., 2016, Journal of Neuroscience]

This is relevant to Brainstorm TF analysis because:
1. The complex TF coefficients (returned when "Measure = None" is selected) contain the phase
   information needed to compute CFC.
2. The Hilbert transform provides instantaneous phase and amplitude per band, enabling modulation
   index computation.

CFC analysis is entirely investigational. It is not part of any validated clinical protocol
and should not influence surgical decisions outside of research contexts with appropriate
ethical oversight.

---

## Surgery Outcome Evidence Base

**RESEARCH AND EDUCATION ONLY. All statistics cited below are from published peer-reviewed
research. Individual outcomes vary by center, syndrome, patient selection, and technique.**

The following outcome statistics are relevant context for researchers using TF analysis as part
of pre-surgical evaluation pipelines:

**Temporal lobe surgery for unilateral hippocampal sclerosis:**
- Approximately 60-70% of patients achieve Engel Class I outcome (seizure freedom) at 1-2 years.

*Engel Classification (defined here for first use):*
- Class I: Seizure freedom (Ia: completely free; Ib: non-disabling simple partial seizures only)
- Class II: Worthwhile improvement (rare disabling seizures)
- Class III: Worthwhile improvement doubtful
- Class IV: No improvement or worsening

*ILAE Outcome Scale (defined here for first use):*
- 1: Completely seizure free, no auras
- 2: Only auras; no other seizures
- 3: 1-3 seizure days per year; +/- auras
- 4: 4 seizure days/year to 50% reduction from baseline; +/- auras
- 5: Less than 50% reduction from baseline to 100% increase; +/- auras
- 6: More than 100% increase in seizure days; +/- auras

[CITATION NEEDED: Wiebe et al., 2001, NEJM (TLE RCT); de Tisi et al., 2011, Lancet (long-term TLE outcomes)]

**Neocortical focal epilepsy (MRI-positive):**
- Approximately 50-55% Engel Class I at 2 years. Lower if MRI-negative (~35-45%).
[CITATION NEEDED: meta-analyses, e.g., Englot et al., 2012, Journal of Neurosurgery]

**HFO-guided resection — investigational:**
Research suggests that patients in whom the resected cortex has higher HFO rates than
preserved cortex have better outcomes than those in whom high-HFO cortex is preserved.
However, prospective randomized evidence is lacking. Current SEEG centers vary widely in
whether HFO mapping influences surgical planning. [CITATION NEEDED: Jacobs et al., 2012, Brain]

Seizure freedom achieved through surgery does not constitute a cure. Epilepsy is a lifelong
condition requiring continued neurological follow-up, medication management decisions,
driving and lifestyle counseling, and long-term outcome monitoring regardless of post-surgical
seizure status.

---

## Drug Resistance Research Context

Time-frequency analysis is used in several active research programs investigating DRE biomarkers.
All of the following are investigational and not in clinical use:

1. **HFO rate as a DRE severity biomarker:** Research reports that interictal HFO rates
   correlate with the number of failed antiseizure medications in small case series.
   [CITATION NEEDED; small series, no prospective validation]

2. **Spectral entropy as a DRE biomarker:** TF-derived measures of spectral irregularity have
   been proposed as markers distinguishing drug-responsive from drug-resistant networks.
   [CITATION NEEDED; computational research stage]

3. **ERS/ERD cross-patient comparison:** Normalization-enabled spectral maps allow group-level
   comparison of ictal network dynamics between DRE patients with good versus poor surgical
   outcomes — a research paradigm for identifying spectral predictors of outcome.

The ILAE 2010 drug resistance definition applies throughout: failure of two adequate,
tolerated ASM trials. Research biomarkers derived from TF analysis do not replace this
clinical definition and are not validated for individual DRE diagnosis or prognosis.

---

## Ethics Note

**Informed consent for SEEG research:** When Brainstorm TF analysis is applied to clinical
SEEG data collected during a patient's pre-surgical evaluation, researchers must ensure:
- Explicit consent for research use of clinical recordings, separate from clinical care consent.
- Institutional ethics board approval for retrospective or prospective use of SEEG data.
- Clear separation between research findings and clinical decisions — an HFO map generated
  by a research algorithm must not influence surgical planning unless it has been prospectively
  validated and approved by the clinical team.

**Algorithmic transparency:** TF-derived HFO detection algorithms vary in their sensitivity
and specificity for pathological versus physiological HFOs. Researchers should clearly report
which algorithm, parameters, and normalization method were used, as results are not
interchangeable across methods.

**Equitable access:** Advanced pre-surgical evaluation including SEEG and TF-based HFO mapping
is available only at specialized epilepsy surgery centers. Approximately 50% of surgical
candidates never receive referral for evaluation [CITATION NEEDED: Berg et al., 2003, Epilepsy
and Behavior]. Computational research that improves the efficiency and accuracy of non-invasive
pre-surgical evaluation (Phase I) could improve equity of access by reducing unnecessary
invasive evaluation.

---

## Summary of Clinical Value by Evaluation Phase

| TF Analysis Step | Phase I (Non-invasive) | Phase II (Invasive SEEG) |
|---|---|---|
| Morlet wavelet decomposition | MEG gamma source maps for SOZ hypothesis | SEEG HFO and ictal onset characterization |
| Edge effect management | Routine for MEG seizure epochs | Critical for brief SEEG HFO epochs |
| ERS/ERD normalization | Beta ERD lateralization; gamma ERS localization | Ictal network delineation |
| Hilbert HFO power | Not applicable (SNR insufficient at scalp) | Primary tool for HFO rate mapping |
| Single-trial TF averaging | MEG seizure-by-seizure spectral maps | SEEG seizure-by-seizure HFO maps |
| Cortical TF maps / scouts | Whole-brain MEG ictal gamma maps | Network-level SEEG spectral analysis |

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary by center, syndrome, and patient selection.**
**All HFO and cross-frequency coupling biomarker content is investigational and not validated for clinical use.**
