---
agent: epilepsy-clinician
source_tutorial: artifactsfilter
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 10 — Power Spectrum and Frequency Filters

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**All content below is provided for research and educational purposes. Nothing here constitutes a clinical recommendation. Epilepsy diagnosis and treatment require evaluation by qualified neurologists and epileptologists operating within an accredited epilepsy program.**

---

## Clinical Motivation

Filtering is not a technical afterthought — it is an irreversible transformation of the signal that directly determines what a clinician or researcher can and cannot see. In epilepsy EEG and SEEG analysis, every filter choice carries clinical consequence.

The stakes are especially high in two areas:

**1. Interictal epileptiform discharge (IED) morphology.** Spikes, sharp waves, and spike-wave complexes occupy a broad frequency band (approximately 0.5–70 Hz for the main deflection, with harmonic energy extending higher). An inappropriately low high-pass cutoff will attenuate the slow wave component of a spike-wave complex; an overly aggressive low-pass will round spike peaks and reduce apparent amplitude, potentially causing a clinician or automated detector to miss or misclassify the discharge.

**2. High-frequency oscillations (HFOs) as biomarkers of the seizure onset zone (SOZ).** The ripple band (80–250 Hz) and fast ripple band (250–500 Hz) are the subject of intensive pre-surgical research. Filter settings in this range must be chosen with extreme care: both overly aggressive notch filtering and inappropriate low-pass cutoffs can suppress, distort, or — critically — create artifactual HFO-like waveforms that do not reflect genuine neural activity.

This tutorial fits into the pre-surgical evaluation workflow at the very earliest preprocessing stage. Before any connectivity analysis, source estimation, spike detection, or HFO analysis can be trusted, the frequency content of the recording must be understood and appropriately conditioned. The Power Spectral Density (PSD) step is the diagnostic instrument for that understanding.

---

## Step-by-Step Clinical Notes

### Step 1: Evaluate Noise Level Using Power Spectrum Density (Welch)

**Clinical relevance:** In clinical EEG practice, a technologist performing long-term monitoring reviews the raw signal visually and qualitatively assesses noise. In research pipelines — particularly those aimed at HFO detection or network connectivity analysis — this qualitative assessment is insufficient. Welch PSD analysis provides a quantitative, reproducible characterization of the recording's frequency content before any filtering decision is made.

For epilepsy research, the PSD at this stage is examined with the following clinical questions in mind:

- Is there power line contamination at 50 or 60 Hz (and harmonics) that will create false positives in the ripple band?
- Is there broadband high-frequency elevation (>80 Hz) consistent with muscle artifact that will contaminate HFO detection?
- Is there electrode noise (flat spectrum) or biological signal (1/f background)?
- For SEEG recordings specifically: are there impedance-related artifacts at individual contacts that require marking as bad channels before filtering?

**Pre-surgical evaluation phase:** Research preprocessing (applicable to both Phase I scalp EEG and Phase II SEEG/ECoG recordings). The PSD step is not part of clinical review workflows in most centers but is a standard component of research preprocessing pipelines.

**Syndrome-specific notes:**

- *TLE (Temporal Lobe Epilepsy):* Research on hippocampal fast ripples (250–500 Hz) as markers of the seizure onset zone requires high-quality PSD analysis to confirm the recording system can faithfully capture these frequencies and that the noise floor is below the expected HFO amplitude range. [CITATION NEEDED: Staba et al., on fast ripples in mesial TLE]
- *FLE (Frontal Lobe Epilepsy):* Frontal muscles are in close proximity to frontal electrodes. The PSD frequently shows elevated broadband power (>70 Hz) from muscle artifact. This is a critical confound when attempting to detect HFOs in frontal neocortical epilepsy, because muscle artifact and neural HFOs overlap spectrally.
- *FCD (Focal Cortical Dysplasia):* FCD is the most common pathology in MRI-negative drug-resistant epilepsy (DRE). HFOs recorded from FCD tissue are an active research area. PSD inspection is especially important here because SEEG contacts near FCD may record both pathological HFOs and elevated muscle/movement artifact from the same brain region. [CITATION NEEDED: Jacobs et al., on HFOs and FCD]

**Drug resistance context:** Research suggests that the rate of HFOs, particularly fast ripples, may differ between seizure onset zones and propagation zones in drug-resistant epilepsy. This is an investigational biomarker; no HFO-based metric has been validated for clinical use in DRE classification. [CITATION NEEDED: Zijlmans et al., HFO review] The ILAE 2010 definition of drug-resistant epilepsy — "failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules to achieve sustained seizure freedom" — is a clinical criterion applied by qualified neurologists, not derivable from EEG signal analysis.

**[EXPERT NOTE: In clinical EEG practice (outpatient and inpatient monitoring), the recording bandpass is typically set by the amplifier hardware and clinical display software — not by post-hoc digital filtering in a research pipeline. The Brainstorm tutorial context is a research MEG/EEG dataset, not a clinical EEG system. SEEG recordings for clinical pre-surgical evaluation use dedicated amplifiers (e.g., Nihon Kohden, Natus, Micromed) with their own hardware filter characteristics that must be documented before any software filtering is applied.]**

---

### Step 2: Interpret the PSD — Identify Artifact Frequencies

**Clinical relevance:** Visual PSD inspection maps directly onto clinical EEG reviewing skills: the clinical reader mentally tracks frequency bands (delta, theta, alpha, beta, gamma) and identifies abnormal spectral features. The PSD viewer makes this explicit and quantitative.

For epilepsy research, the key spectral landmarks are:

| Frequency Band | Clinical/Research Relevance |
|---|---|
| 0.5–1 Hz | Slow wave component of spike-wave complexes; respiration and movement artifact |
| 1–4 Hz (delta) | Focal slowing — lateralizing sign in TLE; ictal DC shifts in SEEG |
| 4–8 Hz (theta) | Temporal lobe activity; hippocampal theta |
| 8–12 Hz (alpha) | Physiological rhythm — prominent peak expected in occipital channels |
| 13–30 Hz (beta) | Post-ictal suppression marker; benzodiazepine effect |
| 30–80 Hz (low gamma) | Ictal high-frequency activity; cognitive gamma |
| 80–250 Hz (ripple band) | HFO research band — pathological ripples at seizure onset zone [CITATION NEEDED] |
| 250–500 Hz (fast ripple band) | Fast ripples — most specific for epileptogenic tissue in research studies [CITATION NEEDED: Bragin et al.] |
| 50/60 Hz and harmonics | Power line artifact — must be identified and removed before HFO analysis |
| >200 Hz broadband elevation | Muscle/movement artifact — major confound for HFO detection |

**Pre-surgical evaluation phase:** Research only. The PSD display is not a standard clinical reporting tool in any pre-surgical evaluation phase, though PSD inspection may inform decisions about recording quality during Phase II SEEG monitoring.

**Syndrome-specific notes:** In MRI-negative epilepsy (the most diagnostically challenging syndrome group), SEEG is the definitive Phase II tool. PSD inspection of SEEG channels is critical because the signal-to-noise ratio for HFOs may be the primary evidence pointing toward the SOZ when structural imaging is uninformative.

**[EXPERT NOTE: The distinction between physiological HFOs (e.g., hippocampal sharp wave ripples during sleep, somatosensory ripples following median nerve stimulation) and pathological HFOs overlying epileptogenic tissue is one of the central unsolved problems in HFO research. PSD analysis alone cannot make this distinction — it requires examination of HFO rate, coupling to the phase of slower rhythms (phase-amplitude coupling), and SEEG contact localization relative to the hypothesized SOZ.]**

---

### Step 3: Apply a Notch Filter to Remove Power Line Harmonics

**Clinical relevance:** This is the most consequential filtering step for HFO research in epilepsy. The relationship between the notch filter and the ripple band (80–250 Hz) and fast ripple band (250–500 Hz) must be explicitly understood:

**North American recordings (60 Hz system):**
- Fundamental: 60 Hz — falls within the low gamma band, potentially overlapping with ictal gamma activity
- Second harmonic: 120 Hz — falls within the ripple band (80–250 Hz)
- Third harmonic: 180 Hz — falls within the ripple band
- Fourth harmonic: 240 Hz — upper edge of ripple band
- Fifth harmonic: 300 Hz — falls within the fast ripple band

**European recordings (50 Hz system):**
- Fundamental: 50 Hz — falls within the gamma band
- Second harmonic: 100 Hz — falls within the ripple band
- Third harmonic: 150 Hz — falls within the ripple band
- Fourth harmonic: 200 Hz — within the ripple band
- Fifth harmonic: 250 Hz — boundary of fast ripple band

This means that in any recording system, several power line harmonics fall directly within the HFO bands of greatest clinical research interest. The notch filter bandwidth and the choice between notch vs. band-stop vs. sinusoid removal are not merely technical preferences — they determine whether HFOs in those frequency ranges can be detected, and whether the filter itself introduces ringing artifacts that mimic HFOs.

**Critical concern — filter-induced false HFOs:** A fundamental problem in HFO research is that sharp transients in the EEG signal (including epileptic spikes themselves) produce ringing artifacts when passed through narrow-band filters. If a notch filter with a 2 Hz bandwidth is applied at 60 Hz, the filter's impulse response may produce a damped oscillation at 60 Hz following each spike transient. This ringing can appear as a burst of oscillatory activity at the notch frequency and its harmonics, mimicking a genuine HFO. Researchers have documented this phenomenon and proposed methods for distinguishing filter-induced from genuine HFOs. [CITATION NEEDED: Benar et al., on filter-induced HFOs; Fedele et al., on spike-triggered HFO artifact]

**[EXPERT NOTE: Some research centers apply notch filtering only when power line contamination is confirmed in the PSD and is large enough to interfere with analysis. An alternative approach is to apply band-pass filtering directly to the HFO band of interest (e.g., 80–500 Hz) using a linear-phase FIR filter with carefully characterized edge effects, avoiding notch filtering altogether. This approach avoids notch-related ringing but requires that power line harmonics within the HFO band are not large enough to dominate the signal. There is no universal consensus on the optimal denoising strategy for HFO research; practices vary substantially across centers. [UNCERTAIN: comparative validation studies of notch vs. band-pass-only approaches for HFO research are limited]]**

**Standard filter settings for epilepsy EEG review — ACNS context:** The American Clinical Neurophysiology Society (ACNS) publishes guidelines for clinical EEG recording and interpretation. For standard clinical EEG display, conventional filter settings are a high-pass (low frequency filter) of 1 Hz and a low-pass (high frequency filter) of 70 Hz, with a 60 Hz notch filter for North American recordings. These settings are optimized for visual review of spikes and seizure patterns, not for quantitative HFO analysis. [UNCERTAIN: specific ACNS guideline version and exact recommended default parameters — verify with current ACNS Critical Care EEG and Long-Term Monitoring guidelines]

**SEEG recording filter requirements:** SEEG amplifiers used in clinical pre-surgical evaluation (e.g., Micromed SD LTM, Nihon Kohden) typically have hardware anti-aliasing filters and may have fixed hardware notch filters. The sampling rate for clinical SEEG is commonly 1024–2048 Hz in many centers, which is sufficient to capture the fast ripple band (250–500 Hz) provided the hardware anti-aliasing cutoff is set appropriately. [UNCERTAIN: specific hardware filter specifications vary by amplifier model and center configuration; always consult the manufacturer's documentation for the system in use]

**Pre-surgical evaluation phase:** Preprocessing step applicable to Phase II SEEG/ECoG recordings in the research context. In clinical review of SEEG, hardware or software notch filtering is typically applied by the clinical monitoring system.

**Syndrome-specific notes:**
- *TLE with hippocampal sclerosis:* Research suggests that fast ripples (250–500 Hz) recorded from sclerotic hippocampus may lateralize and localize the SOZ. Notch filter harmonics at 120, 180, 240 Hz must be removed cleanly to allow reliable ripple detection in this population. [CITATION NEEDED: Staba et al.]
- *FCD:* Fast ripples over FCD have been reported in multiple SEEG series. The spatial specificity of fast ripples for FCD tissue requires a signal processing pipeline in which filter-induced artifacts are carefully excluded. [CITATION NEEDED: Jacobs et al.]

---

### Step 4: Evaluate the Filter Effect by Re-Running PSD on Filtered Data

**Clinical relevance:** Verification that the notch filter removed the intended frequencies without introducing spectral distortion is not merely good research practice — it is a prerequisite for any subsequent HFO analysis. The concern is twofold:

1. Incomplete notch: if the power line peak is wider than the notch bandwidth (e.g., due to slight frequency instability), residual artifact may remain. PSD comparison confirms removal.

2. Over-suppression: if the notch bandwidth is too wide, neural activity in adjacent frequency bins is suppressed. For HFO analysis, this means that ripple band activity immediately adjacent to 120 Hz (e.g., 115–119 Hz or 121–125 Hz) may be attenuated. This is directly relevant to clinical research because ripple band HFOs span a continuum across the 80–250 Hz range, and any gap in spectral coverage due to filtering reduces sensitivity.

**Pre-surgical evaluation phase:** Research preprocessing quality control. Not a standard clinical reporting step.

**[EXPERT NOTE: In some published HFO research pipelines, the PSD of the filtered data is not reported. This is a quality control gap. Reviewers of HFO manuscripts should ask whether filter verification was performed and whether the filter bandwidth at each notch frequency was narrow enough to preserve HFO signal in adjacent bins.]**

---

### Step 5: Delete Original Unfiltered Files

**Clinical relevance:** This step has indirect but important implications for research data integrity. In clinical pre-surgical evaluation, raw SEEG recordings are part of the medical record and must be preserved according to institutional and legal requirements. In the Brainstorm research pipeline, the distinction between deleting the database index entry (which does not delete the original raw file) and permanently deleting raw data is critical.

**[EXPERT NOTE: In any research pipeline that may contribute to publication or clinical translation, a formal data management plan should specify which processing stages are archived, where raw data are stored, and how provenance is tracked. Simply deleting Brainstorm database entries without documentation of the pipeline applied violates good research practice. The FAIR principles (Findable, Accessible, Interoperable, Reusable) for scientific data recommend that raw data be preserved independently of any processed derivatives.]**

**Pre-surgical evaluation phase:** Not applicable to clinical data management; research pipeline housekeeping only.

---

## Surgery Outcome Evidence Base

This tutorial does not directly address surgery outcome prediction. However, the filtering pipeline established here is a prerequisite for any downstream analysis that does:

**HFO rate as a predictor of post-operative seizure freedom:** Multiple research groups have investigated whether the spatial distribution of HFOs — particularly fast ripples — predicts surgical outcome when HFO-generating tissue is resected. Studies by Jacobs et al. and others have reported that patients in whom the resected tissue included the highest-rate HFO regions had better seizure outcomes than those in whom HFO tissue was not resected. [CITATION NEEDED: Jacobs et al. (2010) Interictal high-frequency oscillations; Zijlmans et al. (2012) HFOs as biomarker of epileptic activity] These are research findings, not established clinical practice guidelines. Individual outcome varies by syndrome, center, patient selection, and surgical approach.

The Engel Classification is used to report seizure outcomes after epilepsy surgery:
- Class I: Seizure freedom (Ia: completely free; Ib: non-disabling auras only)
- Class II: Worthwhile improvement
- Class III: Worthwhile improvement doubtful
- Class IV: No improvement or worsening

The ILAE Outcome Scale is also commonly used:
- Grade 1: Completely seizure free
- Grade 2: 3 or fewer seizure days per year
- Grade 3: 50% or greater reduction in seizure days
- Grade 4: Less than 50% reduction to 100% increase in seizure days
- Grade 5: More than 100% increase in seizure days
- Grade 6: Death

**[RESEARCH CONTEXT ONLY: Outcome statistics are from published research; individual outcomes vary by center, patient selection, syndrome, and surgical technique. Seizure freedom is not equivalent to cure — epilepsy treatment is a lifelong process and outcomes must be interpreted within a multidisciplinary clinical framework.]**

---

## Drug Resistance Research Context

**ILAE 2010 Definition:** Drug-resistant epilepsy (DRE) is defined as "failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy or in combination) to achieve sustained seizure freedom." Approximately 30% of people with epilepsy develop DRE. [CITATION NEEDED: Kwan et al. (2010) Definition of drug resistant epilepsy. Epilepsia.]

**HFO filtering and DRE research:** Research suggests that HFO rate and distribution may differ between patients with drug-sensitive and drug-resistant epilepsy, and that HFOs may serve as biomarkers of epileptogenic network extent. This is entirely investigational. The filtering pipeline established in this tutorial is a foundational prerequisite for valid HFO research in DRE populations — but an improperly filtered signal can produce artifactual HFOs that mimic true pathological oscillations, leading to incorrect conclusions about network extent or DRE classification.

All claims about HFOs as biomarkers of DRE must be understood as research hypotheses under active investigation, not clinically validated tools. [UNCERTAIN: no HFO metric has received regulatory clearance as a clinical biomarker of drug resistance as of the knowledge cutoff date]

---

## HFO Band Filtering — Specific Guidance for Epilepsy Research

The following bandpass ranges are used in published HFO research. These are research conventions, not clinical standards, and vary across research groups:

| Band | Frequency Range | Clinical/Research Target |
|---|---|---|
| Ripple band | 80–250 Hz | Pathological ripples at SEEG contacts overlying SOZ |
| Fast ripple band | 250–500 Hz | Most specific for epileptogenic tissue; less common but more specific [CITATION NEEDED] |
| Combined HFO band | 80–500 Hz | Used in automated detectors; captures both subtypes |
| High gamma | 60–150 Hz | Functional mapping of eloquent cortex; overlaps with ripple band |

**Avoiding filter-induced false HFOs — practical guidance for researchers:**

1. Use linear-phase FIR filters (not IIR) for HFO band-pass filtering. IIR filters have nonlinear phase responses that can distort the temporal structure of genuine HFOs.

2. Examine filtered traces surrounding sharp spike transients. Ringing at the filter frequency following each spike is the signature of a filter-induced artifact. If ringing duration exceeds 25–50 ms or amplitude approaches background HFO amplitude, results should be interpreted with caution.

3. Apply notch filters narrowly. A 2 Hz bandwidth notch at 120 Hz removes only 120 +/- 1 Hz. A wider notch (e.g., 10 Hz) centered at 120 Hz removes 115–125 Hz, creating a gap in ripple band coverage that may cause an automated HFO detector to miss oscillations in that sub-band.

4. Verify filter effect by PSD comparison before and after filtering (as taught in Step 4 of this tutorial).

5. Consider sinusoid removal as an alternative to notch filtering for short epochs, to avoid introducing any filter ringing into spike-adjacent segments.

6. Report all filter parameters in publications: filter type (FIR/IIR), order, cutoff frequencies, transition band width, and edge effect duration.

[CITATION NEEDED: Benar et al. on filter artifact in HFO detection; Fedele et al. on methodology for HFO research pipelines]

---

## Ethics Note

**Research vs. clinical application:** The filtering pipeline described in this tutorial is presented in the context of MEG research data. When the same pipeline is applied to clinical SEEG recordings from pre-surgical epilepsy patients, several ethical considerations apply:

1. **Research use of clinical data:** Any use of patient SEEG recordings for research beyond their clinical purpose requires appropriate institutional ethics approval (IRB/REB) and patient informed consent. This applies even when the analysis is performed by the treating clinical team.

2. **Filter-induced artifacts and clinical decisions:** If a researcher applies a Brainstorm filtering pipeline to clinical SEEG data and the results are used (even informally) to guide clinical decisions about resection boundaries, this constitutes an unapproved clinical application of a research tool. Filter-induced false HFOs in particular could potentially lead to overestimation of the epileptogenic zone and overly aggressive resection.

3. **Transparency in methods reporting:** Published HFO studies that do not fully report filter parameters (type, order, bandwidth, edge effect handling) cannot be replicated or evaluated for filter-artifact risk. Incomplete methods reporting is an ongoing quality concern in the HFO literature. [CITATION NEEDED: Frauscher et al. on HFO research standards]

4. **Data preservation:** Raw SEEG recordings are part of the medical record in most jurisdictions. Researchers working with clinical data must ensure that preprocessing steps do not permanently alter or destroy original recordings. The Brainstorm tutorial's Step 5 (deleting unfiltered files) must be understood in the research dataset context only — it is not appropriate practice for clinical data.

---

## Summary: Filter Settings Reference for Epilepsy EEG/SEEG Research

| Purpose | High-pass | Low-pass | Notch | Notes |
|---|---|---|---|---|
| Clinical EEG display (ACNS-conventional) | 1 Hz | 70 Hz | 60 Hz (North America) / 50 Hz (Europe) | [UNCERTAIN: verify with current ACNS guidelines] |
| Spike detection and review | 1–5 Hz | 70–100 Hz | 60/50 Hz | Lower high-pass preserves slow wave; too low introduces movement artifact |
| Ripple band HFO analysis | 80 Hz | 250 Hz | 120, 180 Hz if needed | Verify filter does not ring at notch frequencies after spikes |
| Fast ripple band HFO analysis | 250 Hz | 500 Hz | 300 Hz if needed | Requires sampling rate >= 1000 Hz; hardware anti-aliasing critical |
| Combined HFO analysis | 80 Hz | 500 Hz | Multiple harmonics | Must verify filter artifact vs genuine HFO for each spike |
| Connectivity / source analysis | 1–2 Hz | 45–70 Hz | 60/50 Hz | Depends on frequency band of interest for connectivity measure |
| Sleep spindle / slow oscillation | 0.1–0.5 Hz | 30 Hz | 60/50 Hz | Very low high-pass; susceptible to movement artifact |

**[EXPERT NOTE: These ranges represent research conventions drawn from published literature; they are not standardized clinical parameters. Individual research protocols should be designed with input from both epileptologists and signal processing experts and should be validated for the specific recording hardware and patient population in use.]**

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary by center, syndrome, and patient selection.**
**HFO analysis is investigational and not validated for clinical use.**
