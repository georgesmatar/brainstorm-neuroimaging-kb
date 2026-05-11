---
agent: epilepsy-clinician
source_tutorial: averaging
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 16 — Average Response

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**

---

## Clinical Motivation

Signal averaging is one of the oldest and most clinically grounded techniques in clinical neurophysiology. Its direct application in routine clinical practice — the visual evoked potential (VEP), the brainstem auditory evoked response (BAER/ABR), and the somatosensory evoked potential (SSEP) — has established it as a trusted method for probing neural pathway integrity for decades. In the epilepsy context, averaging serves several distinct research and investigational purposes that go well beyond classical clinical evoked potential testing.

**Where this fits in the pre-surgical evaluation workflow:**

In Phase I (non-invasive) evaluation, averaged evoked responses can help characterize the functional integrity of cortical regions under scrutiny — particularly auditory cortex in temporal lobe epilepsy (TLE) — and document cognitive impairment that guides neuropsychological assessment. In Phase II (invasive SEEG/ECoG), spike-triggered averaging is a specialized derivative of the same mathematical principle: it defines the spatial network recruited during each interictal epileptiform discharge (IED), contributing to epileptogenic zone (EZ) hypothesis formation.

The auditory oddball paradigm demonstrated in this tutorial (standard vs. deviant tones, producing the MMN and P300 components) is particularly well suited to epilepsy research because it requires no overt behavioral response, can be administered during drowsiness, and probes automatic auditory memory and cognitive processing — functions frequently impaired in epilepsy patients, especially those with TLE or frequent subclinical seizures.

**Key clinical research questions this tutorial addresses:**

1. Is auditory cortex function lateralized or impaired ipsilateral to the seizure onset zone?
2. Are cognitive ERP markers (P300, MMN) abnormal in a given epilepsy patient, and do they correlate with seizure frequency or antiseizure medication burden?
3. Can spike-triggered averaging (the same computational method applied to IED timestamps) map the network of interictal discharge propagation?
4. For group-level epilepsy research: are ERP differences between patients and controls statistically valid given unequal trial counts and heterogeneous recording quality?

---

## Step-by-Step Clinical Notes

### Step 1: Computing the Evoked Average

**Clinical relevance:** The arithmetic average across repeated trials is the foundation of all evoked potential analysis. In clinical neurophysiology, the same principle underlies VEP, BAER, and SSEP testing performed routinely in epilepsy patients. In research, the same operation applied to SEEG recordings with IED timestamps produces spike-triggered averages, which reveal which electrode contacts participate in each interictal discharge and at what latency — information directly relevant to epileptogenic network mapping.

**Pre-surgical evaluation phase:** Phase I (scalp EEG evoked potentials, MEG); Phase II (SEEG spike-triggered averaging — research context only, not standard clinical workflow).

**Syndrome-specific notes:**
- Temporal lobe epilepsy (TLE): auditory evoked responses are the most relevant, given proximity of auditory cortex (Heschl's gyrus, superior temporal plane) to typical TLE seizure onset zones. N100 amplitude asymmetry ipsilateral to the hippocampus has been investigated as a lateralizing marker. [CITATION NEEDED: N100 lateralization in TLE]
- Frontal lobe epilepsy (FLE): P300 components, which reflect prefrontal and parietal contributions to executive function and working memory, may be abnormal given frontal lobe involvement. Averaging quality in FLE research is often limited by frequent nocturnal seizures and high IED rates contaminating recordings.
- Focal cortical dysplasia (FCD): FCD lesions within or adjacent to auditory or visual cortex may produce abnormal evoked responses with altered latency, amplitude, or topography. This remains investigational. [CITATION NEEDED: FCD and evoked potential abnormalities]

**Drug resistance context:** Research has investigated whether ERP abnormalities, particularly P300 latency prolongation and MMN amplitude reduction, correlate with drug-resistant epilepsy (DRE) severity. Per ILAE 2010 criteria, DRE is defined as "failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy or in combination) to achieve sustained seizure freedom." ERP markers as biomarkers of DRE are investigational and not validated for clinical use. [CITATION NEEDED: ERP biomarkers in DRE]

---

### Step 2: Grouping Options for Averaging

**Clinical relevance:** The choice of grouping level directly determines the scientific question being answered. In epilepsy group research, correct grouping is essential:
- Within-subject, within-condition averaging (by trial group, per folder) is needed to produce clean individual-level ERPs for lateralization analysis or for source estimation (Tutorial 22).
- Subject-level averages across conditions enable within-patient comparisons (e.g., deviant vs. standard condition) relevant to cognitive assessment.
- Grand averages across patient groups require careful thought about patient heterogeneity: TLE patients with hippocampal sclerosis differ from TLE patients without; pooling them in a grand average without stratification can obscure clinically meaningful subgroup differences.

**Pre-surgical evaluation phase:** Research only — grand average group analyses are not part of routine Phase I or Phase II clinical workflow.

**Syndrome-specific notes:** For multicenter epilepsy ERP research, grand averaging across patients requires harmonized stimulus parameters, matched recording conditions, and careful documentation of antiseizure medication status at time of recording, as ASMs (particularly GABAergic agents such as benzodiazepines, phenobarbital, and valproate) are known to alter ERP amplitudes and latencies. [CITATION NEEDED: ASM effects on ERP components]

**Drug resistance context:** When comparing ERP grand averages between drug-responsive and drug-resistant patient groups, trial count balancing (Step 6) is essential. DRE patients typically have more artifact contamination due to higher seizure frequency, resulting in fewer clean trials — a design confound that must be controlled. This is a methodological consideration, not a clinical one.

---

### Step 3: Visual Exploration of Averaged Response

**Clinical relevance:** Visual inspection of the averaged waveform is the epilepsy researcher's first quality gate. In clinical neurophysiology, an experienced neurophysiologist reviews the evoked potential tracing for morphology, amplitude, and latency before issuing a report. In research, the same inspection confirms that:
1. The preprocessing pipeline produced a clean signal (not dominated by residual artifacts).
2. Expected ERP components are present with plausible latencies.
3. No systematic artifact (e.g., stimulus artifact, eye movement artifact in temporal channels) is masquerading as an ERP component.

The 40 Hz low-pass filter applied for visualization is appropriate for major auditory ERP components (P50, N100, P200, MMN, P300), all of which are broadband low-frequency deflections. Note that gamma-band responses (30-80 Hz), which are of particular interest in focal cortical areas including potential seizure onset zones, are removed by this filter. For gamma analysis, separate time-frequency analysis (Tutorial 24) without this filter would be required.

**Pre-surgical evaluation phase:** Phase I (MEG/EEG evoked potential quality control); research context for SEEG averages.

**Syndrome-specific notes:**
- In MRI-negative epilepsy (where Phase II SEEG is most critical), MEG source modeling of averaged evoked responses can occasionally reveal subtle functional abnormalities co-localizing with interictal discharge generators. This is investigational and center-dependent. [CITATION NEEDED: MEG evoked potentials in MRI-negative epilepsy]
- Global Field Power (GFP) peaks in the averaged response reflect moments of maximum spatially coherent activation. In epilepsy patients, high-amplitude GFP deflections occurring outside the expected stimulus-locked window may indicate contamination by IEDs — an important artifact to recognize.

---

### Step 4: Interpreting ERP Components

**Clinical relevance:** Each canonical ERP component has a distinct clinical research significance in the epilepsy context. These components are not currently used as stand-alone clinical diagnostic tests for epilepsy, but they are established research tools for characterizing the functional consequences of epilepsy and its treatment.

**Pre-surgical evaluation phase:** Research only — ERP components are not part of standard Phase I clinical evaluation, though cognitive assessment (neuropsychological testing) is standard. ERP data can complement neuropsychological battery findings in research settings.

**Syndrome-specific notes and component-by-component clinical context:**

**N100 (~95-100 ms): Auditory cortex integrity marker**
The N100 reflects early cortical processing in primary and secondary auditory cortex (Heschl's gyrus, planum temporale). In TLE, research has investigated N100 amplitude asymmetry as a non-invasive lateralizing marker. Studies report that N100 amplitude may be reduced ipsilateral to the seizure onset zone in mesial TLE with hippocampal sclerosis, though findings are inconsistent across centers. [CITATION NEEDED: N100 lateralization in mesial TLE] This is investigational — N100 lateralization is not used in clinical pre-surgical workup as a standalone test. The multidisciplinary team uses scalp EEG, MRI, FDG-PET, neuropsychology, and (when indicated) SEEG for lateralization.

**MMN (~200-250 ms): Automatic auditory deviance detection**
The mismatch negativity reflects the auditory system's ability to detect a change in a repetitive sound sequence without conscious attention. It is generated largely in superior temporal cortex, often with frontal contributions. Reduced MMN amplitude has been reported in:
- Schizophrenia (well-replicated, moderate to large effect sizes)
- Temporal lobe epilepsy, particularly when the seizure onset zone involves superior temporal structures [CITATION NEEDED: MMN in TLE]
- After prolonged febrile seizures (experimental models) [CITATION NEEDED]

Because the MMN does not require attention or behavioral response, it can be elicited during drowsiness and in patients who cannot follow instructions — making it particularly useful in pediatric epilepsy research and in patients with cognitive impairment.

**P300 (~300 ms): Cognitive processing speed and working memory**
The P300 component (specifically P3b in target detection paradigms) reflects attentional resource allocation, context updating, and working memory processes, with generators spanning prefrontal, parietal, and hippocampal structures. Its clinical research relevance in epilepsy includes:
- P300 latency is prolonged in patients with frequent subclinical seizures and in those with high antiseizure medication loads. [CITATION NEEDED: P300 latency and subclinical seizures]
- P300 latency prolongation and amplitude reduction correlate with verbal memory deficits in TLE, relevant to pre-surgical cognitive risk assessment. [CITATION NEEDED: P300 and verbal memory in TLE]
- P300 is poorly captured by MEG (as noted in the tutorial) due to its predominantly radial source geometry; EEG is the appropriate modality for P300 research.

**P50 (~50 ms): Sensory gating**
The P50 component is used in research on sensory gating — the brain's ability to suppress responses to repeated identical stimuli. P50 suppression is impaired in schizophrenia and has been investigated in epilepsy, particularly in patients with frontal lobe seizures, but the literature is limited. [CITATION NEEDED: P50 gating in epilepsy]

**Drug resistance context:** Cognitive ERP abnormalities (prolonged P300 latency, reduced MMN amplitude) are observed more consistently in patients with drug-resistant epilepsy, possibly reflecting cumulative effects of seizures, antiseizure medications, and underlying network disruption. This is a research observation and does not meet the ILAE 2010 definition of a validated DRE biomarker. Research on ERP measures as biomarkers of DRE severity is ongoing and investigational.

---

### Step 5: Handling Bad Channels in Averages

**Clinical relevance:** In SEEG recordings, individual electrode contacts frequently have variable noise levels across trials due to:
- Proximity to blood vessels (microhemorrhage artifact at implantation site)
- Electrode migration over the implantation period
- Electrical interference from adjacent contacts
- Biological noise from adjacent epileptic tissue generating high-amplitude IEDs

The Brainstorm approach — treating a channel as good in the average if it is good in at least one trial — is pragmatic but means that SNR varies across contacts in the average. For SEEG spike-triggered averages, a contact that is bad in many trials (perhaps because it sits within the seizure onset zone and generates high-amplitude IEDs that contaminate baseline) may have a systematically lower effective N than a distant contact. This asymmetric SNR must be recognized when interpreting spatial amplitude gradients in SEEG averages.

**Pre-surgical evaluation phase:** Phase II (SEEG-specific consideration); also Phase I for EEG/MEG with variable channel quality.

**Syndrome-specific notes:** In patients with frequent IEDs (particularly in mesial TLE or FCD), individual trials are more likely to contain IED contamination on specific channels, increasing per-channel bad trial rates. Spike detection and bad-segment marking (Tutorial 14) are particularly important in this population before averaging.

---

### Step 6: Selecting Equal Numbers of Trials

**Clinical relevance:** Unequal trial counts between patient groups or between conditions within a patient are a pervasive problem in epilepsy ERP research. Drug-resistant epilepsy patients typically yield fewer clean trials than drug-responsive patients or healthy controls, because:
- Higher baseline IED rates contaminate more trials
- Post-ictal cognitive fatigue reduces attention and increases movement artifacts
- Antiseizure medication polypharmacy may cause drowsiness, producing sleep spindles and slow waves that contaminate recordings

Without trial count balancing, statistical comparisons between DRE patients and controls risk confounding artifact rejection rate with condition differences. The uniformly distributed trial selection method in Brainstorm provides a principled approach to this problem.

**Pre-surgical evaluation phase:** Research methodology consideration applicable to any phase where group comparisons are performed.

**Drug resistance context:** Trial count imbalance between DRE and non-DRE groups is a methodological confound in ERP biomarker research for drug resistance. Failure to balance trial counts, or to report effective trial counts per group, is a common source of non-reproducibility in this literature. Researchers using averaged responses as candidate DRE biomarkers should report trial counts per patient per condition and demonstrate that group differences survive trial-count balancing. This is investigational methodology, not clinical practice.

---

### Step 7: Standard Error Computation and Display

**Clinical relevance:** Standard error bands around the average waveform provide a visual index of response reliability. In epilepsy research, high trial-to-trial variability (wide standard error bands) may reflect:
- Ongoing epileptic activity producing variable baseline fluctuations
- Post-ictal state variability if recordings include post-ictal periods
- Attentional variability common in epilepsy patients, particularly those with frontal lobe involvement

From a clinical research perspective, standard error computation is prerequisite to any valid comparison of ERP amplitude between conditions or between patient groups. Reporting averages without variability measures is insufficient for research purposes.

**Pre-surgical evaluation phase:** Research methodology; not a Phase I or Phase II clinical workflow step.

**Syndrome-specific notes:** In FLE patients, trial-to-trial variability in P300 may be particularly high due to the frontal lobe's role in sustained attention. This means larger trial counts are needed to achieve stable averages, which may be difficult in patients with high seizure frequency.

---

## Surgery Outcome Evidence Base

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Outcome statistics are from published research; individual results vary by center, patient selection, syndrome, and surgical technique.**

Evoked potential averaging does not directly predict surgery outcome in the current clinical standard of care. However, research has investigated pre-surgical ERP measures as correlates of post-surgical cognitive outcomes, which is distinct from seizure freedom:

**Temporal lobe surgery and cognitive outcomes:**
Temporal lobe resection for drug-resistant TLE achieves approximately 60-70% Engel Class I outcomes (seizure freedom) at one year in carefully selected patients with unilateral hippocampal sclerosis.

Engel Classification (defined):
- Class I: Seizure freedom or only non-disabling auras
- Class II: Worthwhile improvement (>90% reduction)
- Class III: Worthwhile improvement doubtful
- Class IV: No worthwhile improvement

[CITATION NEEDED: meta-analysis of temporal lobe surgery outcomes, e.g., Tellez-Zenteno et al.]

Pre-surgical N100 and P300 measures have been investigated as predictors of post-surgical verbal memory decline, which occurs in approximately 30-50% of dominant hemisphere temporal lobe resections. [CITATION NEEDED: ERP predictors of post-surgical memory decline in TLE] This is an active area of investigational research, not a clinically validated predictive test.

**Important caveat:** Seizure freedom (Engel I / ILAE outcome scale 1-2) should not be equated with cure. Epilepsy treatment is a lifelong process; recurrence rates increase over time, and antiseizure medications are often continued even after surgery. Cognitive, psychiatric, and quality-of-life outcomes are distinct from seizure outcomes and require separate assessment.

ILAE Outcome Scale (defined):
- 1: Completely seizure free, no auras
- 2: Only auras; no other seizures
- 3: 1-3 seizure days per year; significant improvement
- 4: <50% reduction to 100% increase in seizure days
- 5: >100% increase in seizure days
- 6: Death related to epilepsy

---

## Drug Resistance Research Context

**RESEARCH AND EDUCATION ONLY. All claims here are investigational.**

Drug-resistant epilepsy (DRE) is defined by ILAE 2010 (Kwan et al., 2010. Definition of drug resistant epilepsy: Consensus proposal by the ad hoc Task Force of the ILAE Commission on Therapeutic Strategies. Epilepsia, 51(6):1069-1077.) as "failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy or in combination) to achieve sustained seizure freedom." Approximately 30% of people with epilepsy develop DRE.

Research has proposed ERP-based markers as candidate biomarkers of DRE and its cognitive consequences:

1. **P300 latency and amplitude as DRE severity markers:** Multiple small studies report prolonged P300 latency and reduced amplitude in DRE patients compared to drug-responsive patients and controls. These findings likely reflect the cumulative network disruption caused by recurrent seizures and chronic antiseizure medication exposure. [CITATION NEEDED: P300 in DRE vs. drug-responsive epilepsy]

2. **MMN as a marker of auditory cortex involvement in TLE:** MMN amplitude reduction in mesial TLE may reflect disrupted superior temporal gyrus function in the hemisphere containing the seizure onset zone. Its value as a lateralizing biomarker in DRE evaluation is investigational. [CITATION NEEDED: MMN lateralization in drug-resistant TLE]

3. **Spike-triggered averaging for epileptogenic network mapping:** In SEEG recordings, applying the arithmetic averaging procedure (the same Brainstorm operation demonstrated in this tutorial) time-locked to individual IED peaks rather than to external stimuli produces a spike-triggered average. This reveals the spatial distribution of IED propagation across the SEEG electrode array with millisecond temporal resolution. This technique is used in research to characterize the epileptogenic network and has been proposed as a tool for refining the epileptogenic zone hypothesis in Phase II evaluation. [CITATION NEEDED: spike-triggered averaging for EZ mapping in SEEG] It is not a standardized clinical protocol; its use and interpretation vary by center.

All ERP-based DRE biomarker research is at the investigational stage. None of these measures has been validated in prospective clinical trials sufficient for clinical decision-making.

---

## Ethics Note

**Research versus clinical use of ERP data in epilepsy:**

When averaged evoked responses are collected as part of a research protocol from epilepsy patients undergoing pre-surgical evaluation, researchers must ensure that:

1. Informed consent distinguishes research data collection from clinical diagnostic procedures. Patients must understand that ERP findings from research protocols will not influence their clinical care unless explicitly established by the treating team.

2. Data collected during Phase II SEEG implantation (e.g., spike-triggered averages) is particularly sensitive, as it is obtained from a medically vulnerable population during invasive monitoring. Research use of this data requires IRB/ethics committee approval and appropriate data governance.

3. Group-level ERP findings in DRE research must not be extrapolated to individual clinical decisions. Population-level statistics (e.g., "P300 latency is prolonged in DRE patients as a group") do not provide sufficient positive or negative predictive value to guide individual treatment decisions.

4. Publication of ERP biomarker research for DRE should follow CONSORT or STROBE reporting guidelines and explicitly state that findings are investigational, pending prospective validation.

5. Antiseizure medication status must be reported in all ERP research publications, as most commonly used ASMs (particularly benzodiazepines, valproate, carbamazepine, and levetiracetam) affect ERP amplitudes and latencies in ways that can confound between-group comparisons. [CITATION NEEDED: systematic review of ASM effects on ERPs]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
