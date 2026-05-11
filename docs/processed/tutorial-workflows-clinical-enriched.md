---
agent: epilepsy-clinician
source_tutorial: workflows
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 27 — Workflows

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**

---

## Clinical Motivation

Epilepsy research increasingly demands standardized, reproducible analysis pipelines. The Brainstorm Workflows tutorial addresses a challenge that sits at the heart of translating research findings toward clinical utility: how do you ensure that the same analysis is performed consistently — across subjects, across sessions, across sites — so that group-level inferences are statistically valid?

In the pre-surgical epilepsy evaluation context, this matters on two levels. First, within a single center, a reproducible pipeline ensures that decisions about seizure onset zone localization are not corrupted by ad hoc analysis choices. Second, in multi-center epilepsy research — which is essential for studying rare syndromes and large enough patient populations to power meaningful biomarker studies — workflow standardization is the prerequisite for valid data pooling.

This tutorial sits primarily in the research domain. It does not directly map to Phase I or Phase II pre-surgical evaluation as a clinical tool. However, the principles it teaches — correct statistical design for comparing patient and control populations, proper handling of amplitude normalization across subjects, and rigorous correction for multiple comparisons — are directly relevant to the evidence base that supports pre-surgical evaluation methods and to the emerging field of computational biomarkers of drug-resistant epilepsy.

The tutorial has particular relevance to:
- Group-level epilepsy studies comparing patients with drug-resistant focal epilepsy to healthy controls or seizure-free postoperative patients.
- Multicenter EEG/MEG epilepsy biomarker studies requiring cross-site comparability.
- Research on evoked response abnormalities in epilepsy syndromes using EEG and MEG.
- Investigational studies of epileptiform oscillations (gamma, high-frequency oscillations) at the group level.

[CONTENT GAP: The tutorial explicitly notes that resting-state and steady-state pipelines are not yet covered; these are arguably more relevant to epilepsy research than event-related paradigms.]

---

## Step-by-Step Clinical Notes

### Step 1: Define the Research Question

**Clinical relevance:** The mapping between research question and statistical design is as critical in epilepsy research as in any biomedical domain. A common failure mode in epilepsy group studies is applying a statistical test appropriate for one design to data collected under a different design — for example, using a between-subject test on data where each patient serves as their own control (pre- vs. post-treatment), or vice versa. This step's emphasis on explicitly choosing between A=B and Power(A)=Power(B) tests has direct bearing on how epilepsy studies are analyzed: the A=B test identifies when and where conditions differ, while the Power test identifies which condition is stronger — a clinically important distinction when asking, for example, whether seizure-onset regions show greater gamma power during a cognitive task than do non-onset regions.

**Pre-surgical evaluation phase:** Research only. The statistical design principles described here apply to research studies; they are not part of the clinical pre-surgical evaluation workflow, which does not use group statistics for individual patient decisions.

**Syndrome-specific notes:** Studies of Temporal Lobe Epilepsy (TLE) frequently use within-subject designs comparing ictal, interictal, and baseline conditions within each patient. Studies of Frontal Lobe Epilepsy (FLE) and MRI-negative epilepsy may require between-subject designs comparing patients to healthy controls when no clear within-subject contrast exists. Focal Cortical Dysplasia (FCD) research often involves very small patient samples, making statistical design choices especially consequential.

**Drug resistance context:** Research on EEG/MEG biomarkers of drug-resistant epilepsy (DRE) — defined per ILAE 2010 as failure of two adequate trials of appropriately chosen antiseizure medications — typically uses between-subject designs contrasting drug-resistant patients against drug-responsive patients or healthy controls. These studies are investigational; no EEG/MEG-derived biomarker of DRE has been validated for clinical use. [CITATION NEEDED: Review of EEG/MEG biomarkers of drug-resistant epilepsy]

**Multiple comparisons note:** FDR correction is the recommended approach when testing across many spatial and temporal points simultaneously, as in source-level epilepsy studies. Uncorrected results from whole-brain source analyses in epilepsy research should be interpreted with caution.

---

### Step 2: Common Preprocessing Pipeline

**Clinical relevance:** Preprocessing quality is the foundation of every downstream inference. In epilepsy EEG/MEG research, preprocessing has additional complexities compared to cognitive neuroscience studies: epileptiform discharges (interictal epileptiform discharges, IEDs; ictal activity) must be identified and either included as markers of interest or excluded as artifacts, depending on the research question. Bad segment identification (Tutorial 14) takes on extra importance because a researcher who inadvertently includes ictal segments in a resting-state analysis will produce severely confounded group-level results.

The principle that trial counts should be comparable across subjects in a group study directly affects epilepsy research design. Patients with frequent IEDs may have substantially fewer artifact-free segments than patients with rare IEDs or healthy controls. This can introduce systematic bias into group comparisons if not addressed by either matched sampling or statistical correction.

**Pre-surgical evaluation phase:** The preprocessing pipeline described here mirrors — in structure if not in exact software implementation — the preprocessing applied to long-term monitoring EEG in Phase I pre-surgical evaluation. Clinical LTM EEG preprocessing is performed by epileptologists and EEG technologists with neurophysiology expertise; the Brainstorm pipeline is for research purposes only.

**Syndrome-specific notes:** FLE is associated with brief, often nocturnal seizures with rapid propagation; preprocessing must handle high-amplitude motion artifacts from hypermotor semiology. TLE seizures typically have longer duration and more stereotyped morphology, simplifying event marking. Hemispheric epilepsy (Rasmussen encephalitis, porencephaly) may have continuous slowing and near-continuous epileptiform activity that requires careful segment selection.

**Drug resistance context:** Research on preprocessing for DRE studies must grapple with the fact that drug-resistant patients may have more frequent interictal epileptiform activity, potentially creating systematic differences between groups that are epilepsy-related but are not the biomarker of interest. Careful experimental design and analysis of confounds is required. [EXPERT NOTE: This is an active area of methodological debate in the epilepsy neuroimaging literature]

---

### Step 3: EEG Recordings — Averaging and Statistics

**Clinical relevance:** The standardized spatial positions of EEG electrodes in the international 10-20 system and its extensions is what makes multicenter EEG epilepsy research feasible at all. Because electrode Fz means the same scalp location in every laboratory, EEG data can be pooled across centers without the sensor-space ambiguity that plagues MEG (see Step 4). This is directly relevant to large multicenter epilepsy research consortia such as ENIGMA-Epilepsy [CITATION NEEDED: Whelan et al., 2018, ENIGMA-Epilepsy consortium] and to FDA-cleared EEG devices used in standardized epilepsy monitoring units.

The prohibition on using absolute values for sensor-level EEG averaging or contrasting is a methodologically important point: taking absolute values before averaging destroys the sign information that makes event-related potential (ERP) analysis interpretable. In epilepsy EEG research, the polarity of epileptiform discharges (surface-negative spike, surface-positive slow wave) carries physiological information about cortical layer involvement and source orientation.

**Pre-surgical evaluation phase:** Phase I. Standard 10-20 EEG is the foundational modality of Phase I pre-surgical evaluation. The statistical methods described here apply to research studies using Phase I data; clinical EEG interpretation for presurgical planning uses visual analysis by epileptologists, not group statistics.

**Syndrome-specific notes:** TLE EEG group studies often examine asymmetric temporal slowing, lateralized IEDs, and ictal onset patterns. FLE group EEG studies are complicated by frequent IED obscuration by muscle artifact, particularly in patients with nocturnal hypermotor seizures. Generalized epilepsy syndromes (Juvenile Myoclonic Epilepsy, Childhood Absence Epilepsy) are well-suited to EEG group studies given their high IED frequency and stereotyped morphology.

**Multicenter research note:** Cross-site EEG studies require standardization of amplifier characteristics, electrode impedance protocols, sampling rates, and reference electrode choices. Differences in clinical EEG system brands (e.g., Natus, Nihon Kohden, Micromed) can introduce systematic channel-level differences that confound group-level statistics even when electrode positions are nominally identical. [EXPERT NOTE: Harmonization preprocessing steps are often required; this is an active methodological challenge]

---

### Step 4: MEG Recordings — Averaging and Statistics

**Clinical relevance:** The restriction against cross-subject MEG sensor-level averaging has an important clinical translation implication: MEG epilepsy studies cannot be compared across subjects or sites at the sensor level. This is why MEG epilepsy research has moved toward source-space analysis as the standard for group comparisons. MEG source localization of IEDs (magnetic source imaging, MSI) is used in some Phase I pre-surgical evaluations and is particularly valuable in MRI-negative epilepsy. [CITATION NEEDED: Stefan et al., MEG in presurgical epilepsy evaluation, meta-analysis]

The Elekta/MaxFilter head position correction mentioned in this step is relevant to multi-session MEG epilepsy studies where repeated recordings are obtained from the same patient; even with MaxFilter, cross-subject comparisons must be done in source space.

**Pre-surgical evaluation phase:** Phase I (MEG/MSI for IED source localization). MEG is available at specialized epilepsy centers and contributes to the Phase I non-invasive evaluation when scalp EEG is inconclusive. Source analysis is mandatory for valid inter-subject comparison.

**Syndrome-specific notes:** MEG is particularly valuable in MRI-negative focal epilepsy (often FCD), where it can provide source localization of IEDs to guide SEEG implantation hypotheses. In TLE, MEG IED dipole modeling shows good concordance with EEG seizure onset lateralization. [CITATION NEEDED: Findings on MEG vs. EEG concordance in TLE presurgical evaluation] In FLE, MEG IED localization can be challenging due to brief, high-frequency discharges.

**Drug resistance context:** [RESEARCH CONTEXT ONLY] MEG source imaging as a biomarker of DRE is investigational. Some research groups have examined whether MEG network measures differ between drug-responsive and drug-resistant patients, but these findings have not been validated for clinical use. [CITATION NEEDED: MEG network biomarkers of drug-resistant epilepsy]

---

### Step 5: Constrained Cortical Sources — Single Subject Average

**Clinical relevance:** The single-subject source map is the unit of analysis in MEG/EEG presurgical epilepsy research. In Phase I evaluation using MSI, the result for a given patient is precisely a source map of IED activity — the clinical analog of the research workflow described here. Z-score normalization relative to a baseline period is used in research to remove the amplitude variability that arises from inter-subject differences in anatomy, tissue conductivity, and electrode/sensor coupling. This normalization is essential for valid group comparison.

The caution about filtering before normalization with a short baseline (less than 200 timepoints) is clinically relevant: epilepsy recordings often have short interictal baseline periods because the patient has frequent IEDs, leaving little clean baseline for variance estimation. Researchers must carefully select baseline windows to avoid biasing Z-scores.

**Pre-surgical evaluation phase:** Research context for group studies; the single-subject source estimation workflow mirrors Phase I MSI analysis. Source estimation in individual patients is performed for clinical MSI in Phase I evaluation.

**Syndrome-specific notes:** For TLE, constrained source models aligned to individual anatomy are the most informative because the mesial temporal lobe structures (hippocampus, amygdala, entorhinal cortex) have well-characterized orientations that can be modeled with dipole or distributed approaches. For FLE, rapid propagation of ictal activity makes source modeling of individual time points particularly challenging. For FCD, the dysplastic cortex may have abnormal cytoarchitecture affecting the assumed dipole orientation, potentially invalidating constrained source models. [EXPERT NOTE: This is an area of active methodological investigation]

---

### Step 6: Constrained Cortical Sources — Group Analysis

**Clinical relevance:** The group-level source map is the principal output of population-level epilepsy neuroimaging research. When projected to a common template anatomy, group source maps allow researchers to ask: across a group of TLE patients, which cortical regions show abnormal evoked responses compared to healthy controls? This is the research question underlying studies of epilepsy network abnormalities, which are relevant (but not yet clinically validated) to understanding drug resistance and predicting surgical outcomes.

The requirement for rectification before group averaging — driven by sign ambiguity from cortical folding — is a methodological constraint that every epilepsy neuroimaging researcher must internalize. Failure to rectify produces systematic signal cancellation in group averages, potentially obscuring real epilepsy-related differences. Equal weighting of subjects in the group average ensures that patients with more trials do not disproportionately dominate the group result.

**Pre-surgical evaluation phase:** Research only. Group maps do not inform individual patient decisions; they inform the evidence base used by multidisciplinary epilepsy teams.

**Syndrome-specific notes:** Template anatomy projection is particularly relevant in pediatric epilepsy research, where individual anatomy MRI may be of lower quality or unavailable. Age-appropriate templates (e.g., pediatric MRI atlases) are required for valid source projection in children. [EXPERT NOTE: Pediatric template selection is a methodological challenge; consult developmental neuroimaging literature]

**Multicenter research note:** Group source maps from multicenter studies require careful harmonization of source space definitions, atlas parcellations, and projection methods across centers. Differences in MRI acquisition protocols or head model construction methods can introduce systematic biases into cross-center group analyses. [CITATION NEEDED: Multicenter MEG/EEG source analysis harmonization methodology]

---

### Step 7: Constrained Cortical Sources — Statistics

**Clinical relevance:** The statistical tests described here — two-sample t-test, paired t-test, Chi2, and F-tests for power — are the tools used to generate the p-value maps that researchers cite when claiming that a particular cortical region is abnormal in epilepsy. The high sensitivity of the Chi2 test across the whole brain (noted as a risk of false positives in the tutorial) is particularly relevant in epilepsy research, where the epileptogenic network may involve multiple distributed cortical regions. An overly sensitive test that flags the entire cortex as significant provides no localizing value.

The distinction between within-subject and between-subject designs maps directly onto two important classes of epilepsy research questions. Within-subject designs (e.g., comparing ictal vs. interictal responses within each patient) test whether there is a brain-state-dependent difference in neural activity. Between-subject designs (e.g., comparing drug-resistant patients vs. drug-responsive patients) test whether there is a group-level difference associated with a clinical characteristic.

**Pre-surgical evaluation phase:** Research only. These statistical maps are research outputs; clinical presurgical evaluation uses individual patient data interpreted by experienced clinicians, not group statistics.

**Drug resistance context:** [RESEARCH CONTEXT ONLY] Between-subject group statistics are the primary tool for identifying candidate biomarkers of drug-resistant epilepsy (DRE). Per ILAE 2010 definition, DRE is "failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy or in combination) to achieve sustained seizure freedom." Research using the F-test to compare DRE patients against drug-responsive patients at source level is investigational. No source-level EEG/MEG statistical map has been validated as a clinical biomarker of DRE. [CITATION NEEDED: Review of EEG source imaging biomarkers of drug resistance]

**False positive risk:** The Chi2 test's noted sensitivity to produce false positives across the whole brain is an especially important caution in epilepsy biomarker research, where publication bias toward positive findings is known to inflate effect size estimates. [EXPERT NOTE: Pre-registration of analysis pipelines is increasingly recommended in epilepsy neuroimaging to mitigate this risk]

---

### Step 8: Unconstrained Cortical Sources

**Clinical relevance:** Unconstrained source models are particularly relevant in epilepsy research when individual anatomy MRI is unavailable or of insufficient quality for reliable cortex surface extraction — a common situation in retrospective multicenter studies or in patients with post-surgical anatomy. Using a template anatomy with unconstrained sources avoids the anatomical mismatch artifacts that would result from applying individual anatomy constraints to template-aligned source grids.

The tripling of Chi2 degrees of freedom (3*Nsubj) for unconstrained sources is a subtle but important point: using incorrect degrees of freedom would produce invalid p-values, potentially leading to false claims about group differences in epilepsy research.

**Pre-surgical evaluation phase:** Research only. Unconstrained source models may be used in Phase I MEG source analysis when individual anatomy constraints cannot be reliably established, but this is at the discretion of the clinical MEG analysis team.

**Syndrome-specific notes:** Patients with FCD or malformations of cortical development may have abnormal sulcal/gyral anatomy that makes constrained source orientation assumptions particularly unreliable. Unconstrained models are a reasonable alternative in this context, at the cost of losing directional information.

---

### Step 9: Regions of Interest (Scouts) — Statistics

**Clinical relevance:** Scout-based analysis is the bridge between whole-brain statistical maps and hypothesis-driven analysis of specific epileptogenic networks. Rather than testing every cortical point, a researcher can pre-specify scouts corresponding to regions identified in the clinical hypothesis — for example, left hippocampus and left temporal neocortex in a TLE patient — and test these regions specifically. This approach has greater statistical power (fewer comparisons) but requires that the region selection be pre-specified and clinically motivated to avoid circular reasoning.

The sign ambiguity problem within scouts reflects a fundamental limitation of EEG/MEG source imaging: even within a region of interest, opposing sources on adjacent gyral and sulcal surfaces can partially cancel at the sensor level. PCA-based scout summarization is a principled approach to this problem that is more robust than simple mean averaging across source points.

**Pre-surgical evaluation phase:** Research context. In clinical MSI analysis, individual source dipole clusters (not statistical scout comparisons) are the output used by the presurgical team.

**Syndrome-specific notes:** For TLE research, scouts covering mesial temporal structures (hippocampus, amygdala, parahippocampal gyrus) and lateral temporal neocortex are the most clinically relevant regions. For FLE, scouts should cover the motor and premotor cortex, supplementary motor area, and cingulate cortex. For MRI-negative epilepsy, scout selection must be driven by the electroclinical hypothesis rather than an MRI lesion, making the a priori choice of scouts more difficult and more dependent on prior clinical knowledge.

---

### Step 10: Time-Frequency Maps — Averaging and Statistics

**Clinical relevance:** Time-frequency analysis is particularly important for epilepsy because the hallmark pathological signals of epilepsy — interictal epileptiform discharges, ictal onset patterns, and high-frequency oscillations (HFOs) — have characteristic spectral signatures. IEDs are dominated by low-to-mid-frequency energy (delta through beta); ripple-band HFOs (80-250 Hz) and fast ripples (250-500 Hz) are investigational biomarkers of the seizure onset zone. [CITATION NEEDED: Engel et al., HFO review; Staba and Bragin HFO biomarker literature]

The use of magnitude (square root of power) rather than raw power before averaging and statistical testing is an important methodological choice. Since power scales as amplitude squared, the distribution of power values is often non-Gaussian and heavily right-skewed; taking the square root brings it closer to Gaussian, improving the validity of parametric t-tests. This matters in epilepsy research because gamma and HFO power in seizure-onset regions can be extremely high relative to baseline, producing non-Gaussian distributions that violate parametric test assumptions.

ERD/ERS normalization (Event-Related Desynchronization/Synchronization — a baseline normalization expressing time-frequency changes as a percentage relative to a pre-stimulus baseline) and Z-score normalization are both used in epilepsy time-frequency research. ERD/ERS is commonly used in studies of mu rhythm desynchronization during motor tasks in patients with epilepsy affecting motor cortex. Z-score normalization is more common in whole-brain source-level time-frequency comparisons.

**Pre-surgical evaluation phase:** Phase I (research context) and research only. Time-frequency analysis of scalp EEG is used in Phase I evaluation for seizure onset characterization, but the group statistical workflow described here is for research studies.

**Syndrome-specific notes:** TLE research frequently examines theta oscillation abnormalities (hippocampal theta) and gamma power during memory encoding. FLE research examines beta desynchronization during motor planning. HFO analysis, which requires high-frequency EEG or SEEG recordings and is especially relevant to FCD, is not explicitly covered in this tutorial but would use the same time-frequency workflow principles.

**Drug resistance context:** [RESEARCH CONTEXT ONLY] HFOs are an active investigational biomarker of the seizure onset zone and potentially of drug resistance. Studies report that regions generating ripples and fast ripples on SEEG correspond to the seizure onset zone in a substantial proportion of patients, and that resection of HFO-generating regions correlates with better surgical outcomes. [CITATION NEEDED: Zijlmans et al., HFO review, Clinical Neurophysiology; Frauscher et al., HFO atlas] These findings are investigational; HFO analysis is not a validated clinical biomarker. Results vary by center, analysis method, and patient selection.

---

## Presurgical Evaluation Pipeline Standardization

**Why pipeline standardization matters for clinical translation:**

Research findings can only support clinical practice if they are reproducible. A finding that seizure-onset zones show significantly elevated gamma power in one research group's MEG analysis means little if the result cannot be reproduced in another center using a different preprocessing pipeline or a different statistical test. The Brainstorm Workflows tutorial, by establishing explicit decision rules for every choice in the analysis pipeline (which test to use, whether to rectify, how to weight averages), provides a foundation for reproducible epilepsy neuroimaging research.

Standardized workflows are essential for:

1. Multicenter epilepsy consortia (e.g., ENIGMA-Epilepsy, HBP Epilepsy group, EpiLink) that pool data across centers. Without pipeline standardization, the dominant source of variance in the pooled dataset may be methodological rather than biological.

2. Biomarker validation studies, which require that the same analysis is applied to a derivation cohort and an independent validation cohort. If the pipeline was adjusted post hoc to fit the derivation data, any apparent biomarker is likely to be an artifact.

3. Clinical implementation research, where the goal is to establish a pipeline that could eventually be run prospectively as part of Phase I pre-surgical evaluation. This requires a completely specified, reproducible workflow that can be audited.

[EXPERT NOTE: The gap between research reproducibility and clinical-grade pipeline validation is substantial. Clinical-grade software for epilepsy presurgical evaluation must meet regulatory requirements (FDA 510(k) or CE Mark in the EU) that research-grade Brainstorm analysis does not. Brainstorm is a research tool; its outputs should not be used directly for clinical decisions.]

---

## Surgery Outcome Evidence Base

[RESEARCH CONTEXT ONLY — RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.]

The workflows described in this tutorial are not directly used for surgical outcome prediction. However, the group-level statistical analyses they enable are used in research studies examining which preoperative biomarkers correlate with surgical outcomes.

Published research on MEG/EEG-derived presurgical biomarkers and outcomes (all hedged as investigational):

- Studies using MEG IED source localization as a contributor to Phase I evaluation report that MEG provides additional localizing information in approximately 10-30% of cases where it is performed, and may influence the Phase I-to-Phase II decision in MRI-negative cases. [CITATION NEEDED: Meta-analysis of MEG in presurgical epilepsy evaluation, e.g., Englot et al. or Stefan et al.]

- Temporal lobe surgery for unilateral hippocampal sclerosis achieves approximately 60-70% Engel Class I outcomes (completely seizure free or non-disabling auras only) at one year in published series. Engel Class I is defined as: Ia = completely seizure free; Ib = non-disabling simple partial seizures only. These figures vary substantially by center, patient selection, and surgical technique. [CITATION NEEDED: Wiebe et al., 2001, NEJM (RCT); Helmstaedter and Kurthen, meta-analysis]

- Neocortical focal epilepsy surgery achieves approximately 50-55% Engel Class I at one year, with lower rates (approximately 35-40%) in MRI-negative patients. [CITATION NEEDED: Jobst and Cascino, 2015, JAMA; meta-analyses of FCD surgery outcomes]

- No group-level EEG or MEG statistical map has been prospectively validated as a predictor of individual surgical outcome. Research suggests associations between preoperative EEG/MEG source localization concordance with the resection zone and better outcomes, but these associations are not sufficiently precise to guide individual decisions. [CITATION NEEDED: Concordance studies in MEG presurgical evaluation]

ILAE Outcome Scale (for completeness): 1 = completely seizure free; 2 = seizure days per year 3 or fewer; 3 = 50% or greater reduction in seizure days; 4 = less than 50% reduction to 100% increase; 5 = greater than 100% increase; 6 = death.

Individual surgical outcomes depend on epilepsy syndrome, surgical technique, center experience, patient age at surgery, duration of epilepsy, and multiple other factors. The statistics above are population-level estimates from published research and cannot be applied to predict individual patient outcomes.

---

## Drug Resistance Research Context

[RESEARCH CONTEXT ONLY — INVESTIGATIONAL — NOT CLINICALLY VALIDATED]

Drug-resistant epilepsy (DRE) is defined per ILAE 2010 as "failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy or in combination) to achieve sustained seizure freedom." Approximately 30% of people with epilepsy develop DRE. [CITATION NEEDED: Kwan et al., 2010, NEJM]

The workflows described in this tutorial are the analytical foundation for EEG/MEG-based DRE biomarker research. Relevant investigational research directions include:

- Between-subject group comparisons (Step 7 F-test workflow) comparing DRE patients to drug-responsive patients using source-level statistics. Research has examined interictal network connectivity, IED source patterns, and oscillatory abnormalities as potential group-level differences. [CITATION NEEDED: EEG/MEG biomarker reviews in drug-resistant epilepsy]

- Time-frequency group analyses (Step 10 workflow) comparing oscillatory profiles in drug-resistant vs. drug-responsive patients. HFOs, gamma oscillations, and pathological low-frequency oscillations have been investigated as candidate biomarkers. All findings are investigational.

- Resting-state connectivity analyses (explicitly noted as NOT covered by this tutorial) are an active area of DRE biomarker research. The absence of a standardized resting-state workflow in Brainstorm is a significant content gap for DRE research applications.

None of these biomarkers have been validated for clinical use. Applying them to individual patients for drug resistance classification or treatment decisions is not supported by current evidence and should not be done outside validated prospective research protocols.

---

## Multicenter Epilepsy Research Workflow Considerations

The workflow principles in Tutorial 27 are most powerful in the context of multicenter epilepsy research, which is the dominant paradigm for achieving the sample sizes needed to study rare syndromes and to validate biomarkers. Key considerations not explicitly addressed by the tutorial but relevant to clinical translation:

**Harmonization:** Different centers may use different EEG or MEG systems, different preprocessing software, and different analysis parameter choices. Before applying the Brainstorm workflow across centers, a harmonization protocol must be established specifying: amplifier settings, electrode systems, preprocessing steps, artifact rejection thresholds, and source estimation parameters. [EXPERT NOTE: Harmonization is a major methodological challenge; deviations from the protocol at any center can introduce systematic biases]

**Data governance:** Multicenter epilepsy research requires ethics approval at each participating center, data sharing agreements compliant with patient privacy regulations (HIPAA in the US, GDPR in Europe), and data use agreements. The workflow described in Brainstorm assumes that this governance infrastructure is already in place.

**Reproducibility documentation:** For research findings to be credible and for clinical translation to be possible, the complete workflow must be documented and made available to reviewers. The use of a standardized tool like Brainstorm, combined with the explicit decision rules taught in Tutorial 27, supports this goal. Brainstorm scripting (Tutorial 28) can generate reproducible analysis pipelines that can be shared and audited.

**Pediatric-specific considerations:** Many epilepsy syndromes requiring presurgical evaluation occur in childhood. Pediatric EEG/MEG research requires age-appropriate templates, normative databases, and awareness that brain electrical activity matures substantially between infancy and adolescence. The workflow in Tutorial 27 does not specifically address pediatric considerations. [CONTENT GAP: Pediatric normative database requirements for group source analysis]

---

## Ethics Note

**Research vs. clinical use:** The statistical workflows described in Tutorial 27 are research tools. They produce group-level inferences that are appropriate for generating and testing scientific hypotheses. They are not validated for individual patient decision-making. Applying group statistical thresholds to individual patient data to make clinical decisions (e.g., deciding whether to proceed from Phase I to Phase II evaluation based on a research-derived p-value threshold) would be ethically inappropriate without explicit validation in a prospective clinical study.

**Transparency in biomarker research:** The recognition in this tutorial that the Chi2 test has a high false positive rate across the whole brain is ethically important. Epilepsy biomarker research has been affected by publication bias and inflated effect size estimates from underpowered studies. Researchers using Brainstorm group statistical workflows should pre-register their analysis pipelines, use appropriate multiple comparisons correction, and report effect sizes in addition to p-values.

**Conflict of interest:** Research on computational biomarkers of epilepsy surgical outcomes or drug resistance, when conducted by groups with a commercial interest in those biomarkers, requires careful independent validation before clinical uptake. The epilepsy research community benefits from independent replication of findings before they influence clinical practice.

**Patient consent for research data use:** EEG and MEG data used in the group analyses described here contain sensitive patient information. Appropriate informed consent must be obtained for research data use, distinct from consent for clinical evaluation. This is a regulatory and ethical requirement, not optional.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
**No output from this document constitutes a clinical recommendation.**
