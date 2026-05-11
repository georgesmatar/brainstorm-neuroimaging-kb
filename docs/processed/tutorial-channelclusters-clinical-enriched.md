---
agent: epilepsy-clinician
source_tutorial: channelclusters
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 19 — Clusters of Sensors

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**

---

## Clinical Motivation

Channel clustering — the grouping of electrode contacts into functionally or anatomically meaningful sets — is a foundational organizational concept for pre-surgical epilepsy research using both scalp EEG and intracranial SEEG recordings. In the clinical pre-surgical evaluation workflow, a neurologist reviewing long-term monitoring data does not analyze each electrode contact in isolation. Instead, clinicians conceptually group contacts into anatomical regions: mesial temporal structures (hippocampus, amygdala, entorhinal cortex), lateral temporal neocortex, frontal operculum, insula, and so forth. The Brainstorm Channel Clusters feature operationalizes this clinical grouping practice in a computational pipeline.

For scalp EEG, channel clusters allow researchers to define sensor groupings corresponding to clinically relevant scalp regions (e.g., left temporal chain F7-T7-P7, or right frontopolar Fp2-F4-F8) and compare the aggregated signal behavior across conditions, epochs, or subjects. This mirrors the way clinical electroencephalographers read EEG in montages — longitudinal bipolar montages already implicitly create chains of electrodes that form regional summaries of cortical activity.

For intracranial SEEG, the clinical stakes are higher. An SEEG implantation typically involves 10 to 18 multi-contact depth electrodes, each bearing 8 to 18 contacts, yielding up to 200 or more individual recording channels. Organizing these contacts into anatomically defined clusters — seizure onset zone (SOZ), early propagation zone, late propagation zone, distant uninvolved cortex — is essential for the electroclinical analysis that drives surgical planning. The Channel Clusters tool in Brainstorm provides the infrastructure to define these groupings once and apply them systematically across all recorded seizures and interictal segments in a dataset.

This tutorial sits squarely within the Phase I to Phase II pre-surgical evaluation workflow, primarily supporting the analysis of recordings already acquired. It does not generate a clinical recommendation; it provides the data organizational layer that makes rigorous group-level analysis possible.

---

## Step-by-Step Clinical Notes

### Step 1: Open the Cluster Tab

**Clinical relevance:** This is a setup step with no direct clinical output, but the distinction it enforces is clinically important. The Cluster tab operates at the sensor level — it groups raw electrode contacts or scalp sensors. This is appropriate for SEEG contact-level analysis where the spatial resolution of the depth electrode is already at the millimeter scale of individual cortical layers and where source modeling is generally not applied (SEEG contacts are already intracranial). In contrast, the Scout tab operates in source space, which is the appropriate domain for scalp MEG/EEG where source reconstruction is needed to move from scalp potentials to cortical generators. Clinicians and researchers should be deliberate about which organizational level they are working at.

**Pre-surgical evaluation phase:** Phase I (scalp EEG) and Phase II (SEEG/ECoG) — applies to both, with different clinical implications at each phase.

**Syndrome-specific notes:** Applicable across all focal epilepsy syndromes. Particularly relevant for TLE (temporal lobe epilepsy), where mesial and lateral temporal contacts are routinely separated into distinct clusters to assess the mesial-versus-lateral onset pattern. Also relevant for FLE (frontal lobe epilepsy) given the rapid propagation that characterizes frontal seizures and the need to track spread across multiple electrode shafts simultaneously.

**Drug resistance context:** Not directly applicable at this setup step.

---

### Step 2: Create Clusters

**Clinical relevance:** The act of defining a cluster is a hypothesis-driven clinical decision. In SEEG analysis, cluster definition should reflect the electroclinical hypothesis developed during Phase I evaluation. Contacts are grouped based on:

1. Anatomical location (hippocampus contacts vs. amygdala contacts vs. entorhinal cortex contacts within the same electrode shaft, or across neighboring shafts).
2. Hypothesized role in the seizure network: seizure onset zone (SOZ), early propagation zone (EPZ), late propagation zone (LPZ), or distant non-involved region used as reference.
3. Semiology-guided groupings: in hypermotor frontal seizures, contacts in the supplementary motor area (SMA) and anterior cingulate may be grouped together based on the behavioral semiology, with separate clusters for orbitofrontal and dorsolateral prefrontal contacts.

The cluster function (default: Mean) produces a single summary time series per cluster. This is equivalent to a local field potential average across contacts in that anatomical zone. Clinically, this aggregation reduces noise and provides a more stable signal representative of the regional activity than any single contact alone — analogous to how a bipolar derivation between adjacent contacts highlights local gradients rather than common-mode signals.

**Caution regarding cluster size:** Averaging too many spatially dispersed contacts can mask the focal onset signature. A seizure that begins in a single hippocampal subfield will be diluted if the cluster includes entorhinal cortex, parahippocampal gyrus, and lateral temporal contacts simultaneously. Cluster definitions should be refined iteratively in response to the observed ictal patterns.

**Pre-surgical evaluation phase:** Phase II (primary application for SEEG contact clustering); Phase I (scalp EEG regional grouping).

**Syndrome-specific notes:**
- TLE with hippocampal sclerosis (HS): define separate clusters for ipsilateral mesial temporal (hippocampus + amygdala + entorhinal), ipsilateral lateral temporal, contralateral mesial temporal, and frontal reference. The lateralization ratio between ipsilateral and contralateral mesial temporal clusters is a research metric for seizure lateralization. [CITATION NEEDED: Lateral index metrics in TLE SEEG studies]
- FCD (Focal Cortical Dysplasia): the FCD lesion may be small, and only a subset of contacts on a given electrode shaft overlie the dysplastic tissue. Cluster definition must be precise, ideally guided by MRI co-registration showing the lesion boundary relative to each contact. [EXPERT NOTE: MRI-SEEG co-registration is performed prior to implantation analysis; the accuracy of co-registration directly affects the validity of anatomy-based cluster definitions]
- MRI-negative epilepsy: cluster definition is more challenging because anatomical landmarks for the SOZ are absent or subtle. In this context, cluster definitions may be revised iteratively as ictal patterns are reviewed — an initial hypothesis-driven clustering is tested, and contacts showing earliest discharge onset are re-clustered into a refined SOZ cluster. This iterative electroclinical reasoning is the core of Phase II SEEG analysis.
- FLE: rapid propagation means that the temporal boundaries between "onset" and "propagation" clusters may be on the order of tens to hundreds of milliseconds. Cluster design should anticipate this by keeping frontal subregional clusters small and anatomically specific.

**Drug resistance context:** Defining precise SOZ clusters is central to the surgical candidacy evaluation. Drug-resistant epilepsy (DRE), defined per ILAE 2010 criteria as failure of two or more adequate, appropriately chosen antiseizure medication trials, is the primary indication for pre-surgical evaluation. Research suggests that in DRE, the SOZ tends to exhibit specific electrographic signatures (e.g., high-frequency oscillations, ictal DC shifts) that may be quantifiable at the cluster level. However, SOZ cluster-based biomarkers of DRE severity remain investigational and are not validated for clinical use. [CITATION NEEDED: High-frequency oscillations as SOZ biomarkers in DRE — see Zijlmans et al., 2012, Clin Neurophysiol, for foundational work but clinical application remains research-stage]

---

### Step 3: Display Clusters

**Clinical relevance:** Visual comparison of cluster time series is the practical core of SEEG ictal analysis. The two overlay modes map directly to two different clinical questions:

- **Overlay: Cluster** (multiple clusters on one graph): This mode answers the question "How do different brain regions activate relative to each other during this seizure?" In SEEG, overlaying the SOZ cluster, EPZ cluster, and a contralateral reference cluster on a single time axis allows the clinician-researcher to visualize the latency of activation across the network. A consistently short latency between SOZ and EPZ clusters across multiple seizures supports a hypothesis of rapid local spread, which has surgical implications (wider resection margin may be needed). [CITATION NEEDED: Propagation latency as a predictor of surgical outcome in focal epilepsy]

- **Overlay: Files** (one cluster, multiple conditions/seizures): This mode answers "Is this cluster's behavior consistent across seizures, or is there variability?" Consistency of the SOZ cluster across all recorded seizures is a key criterion for surgical planning. Seizures that show variable onset zones across different cluster regions may indicate a multifocal or network-level disorder where focal resection is less likely to succeed. Research suggests that consistent SOZ localization correlates with better surgical outcomes [CITATION NEEDED: Consistency of SOZ localization and Engel outcomes — meta-analysis needed].

**Pre-surgical evaluation phase:** Phase II (SEEG display and interpretation); Phase I (scalp EEG regional pattern comparison across conditions).

**Syndrome-specific notes:** In TLE, visual comparison of mesial temporal vs. lateral temporal cluster waveforms ictal onset is used to assess whether onset is mesial-predominant (favors amygdalohippocampectomy) versus lateral-onset (may require broader temporal resection or suggest neocortical TLE). This distinction is directly relevant to surgical planning and expected outcomes.

**Drug resistance context:** Investigational — visual cluster analysis across multiple seizures may reveal patterns that predict drug response, but this is not established clinically.

---

### Step 4: Apply Clusters from Database Explorer

**Clinical relevance:** In pre-surgical SEEG monitoring, a patient typically undergoes recording of 3 to 10 or more habitual seizures before Phase II evaluation is complete. Each seizure is stored as a separate file or run in the database. The ability to apply a fixed cluster definition across all recorded seizures — without redefining clusters manually for each — ensures that comparisons across seizures are methodologically consistent. This is essential for:

1. Ictal onset consistency analysis: verifying that the same anatomical cluster activates first across all recorded seizures.
2. Interictal to ictal comparison: applying the same cluster definition to interictal segments to measure whether interictal activity in the SOZ cluster predicts seizure clustering or frequency.
3. Multi-night monitoring: SEEG implantations typically last 5 to 15 days. Batch cluster display across nights allows assessment of whether sleep stage, medication changes, or time from implantation affect the SOZ cluster signature.

**Pre-surgical evaluation phase:** Phase II (primary application across multiple recorded seizures).

**Syndrome-specific notes:** Applicable across all focal epilepsy syndromes. Particularly important for frontal lobe epilepsy, where seizures are often brief (10 to 30 seconds), frequent (multiple per night), and may occur in clusters, making batch review across many seizures essential.

**Drug resistance context:** Not directly applicable at this step, but the ability to analyze seizure consistency across a large number of events supports the characterization of seizure network stability, which is a research interest in DRE. [CITATION NEEDED: Seizure network stability in DRE as a research biomarker]

---

### Step 5: Extract Cluster Time Series (Process)

**Clinical relevance:** Saving cluster time series as matrix files moves the analysis from qualitative visual inspection to quantitative research-grade analysis. In the context of epilepsy research, extracted cluster time series serve several downstream analytical purposes:

1. **Quantitative onset latency analysis:** Computing the time from seizure onset in one cluster to activation in another cluster across many seizures, producing a distribution of propagation latencies. This type of analysis addresses research questions about network dynamics and cannot be performed reliably from visual inspection alone.

2. **Spectral and connectivity analysis:** Extracted cluster signals can be submitted to time-frequency analysis (Tutorial 24) or connectivity metric computation. In SEEG epilepsy research, cluster-level connectivity (rather than contact-level connectivity) reduces the dimensionality of the problem from potentially 200x200 connectivity matrices to a manageable 5x5 or 8x8 matrix representing inter-regional relationships. Research on effective and functional connectivity between epileptogenic and non-epileptogenic zones uses this approach. [CITATION NEEDED: SEEG connectivity in epilepsy — see Bartolomei et al., 2017, Brain, for epileptogenicity index work as a related approach]

3. **Statistical comparison across conditions:** Extracted matrices enable formal statistical testing of whether SOZ cluster activity differs significantly between interictal and preictal periods, or between medication-on and medication-off conditions in research protocols.

4. **Feature extraction for outcome prediction research:** Cluster-level features (spectral power, HFO rate, connectivity strength) extracted from pre-surgical SEEG have been studied as potential biomarkers of post-surgical outcome. This is strictly investigational. Research suggests certain network features may correlate with Engel outcome class, but no such biomarker has been validated for clinical use. [CITATION NEEDED: SEEG network biomarkers and surgical outcomes — investigational only]

**Pre-surgical evaluation phase:** Research analysis applied to Phase II recordings; also applicable to Phase I scalp EEG research.

**Syndrome-specific notes:**
- TLE: cluster extraction enables quantitative comparison of mesial temporal vs. lateral temporal onset patterns across all seizures, supporting or refuting the hypothesis of pure mesial TLE versus lateral or neocortical TLE.
- FCD: cluster extraction around the MRI-identified lesion zone versus adjacent cortex can quantify the spatial extent of abnormal activity, which has been studied as a predictor of the minimum resection margin needed for seizure freedom. [CITATION NEEDED: FCD resection margin and outcome — investigational]
- MRI-negative epilepsy: cluster-level analysis is arguably most valuable here, because the absence of a structural landmark makes quantitative electrographic evidence the primary basis for SOZ delineation.

**Drug resistance context:** Cluster time series extraction is a prerequisite step for any computational biomarker analysis of DRE. Research studies examining whether interictal network measures predict drug resistance or surgical candidacy rely on this type of data reduction. All such applications remain investigational per ILAE 2010 drug resistance definition standards — the definition itself (failure of two adequate ASM trials) is clinical, not electrographic, and cannot be supplanted by signal-based biomarkers with current evidence.

---

### Step 6: Import Clusters via Process

**Clinical relevance:** Standardization across subjects is a prerequisite for any multi-subject epilepsy research study. In a research cohort studying, for example, whether SEEG connectivity patterns in the default mode network differ between patients who achieve Engel Class I outcomes versus those who do not, all subjects must have identically defined cluster groupings for the comparison to be valid. The Import Clusters process directly supports this requirement.

Clinically, standardized electrode groupings also facilitate multi-center research, where different epilepsy centers contribute SEEG data to a shared analysis. Defining a common cluster schema (e.g., "mesial temporal," "lateral temporal," "frontal operculum," "insular") and importing it across all subjects from all centers ensures that inter-site comparisons are not confounded by inconsistent channel grouping decisions.

**Pre-surgical evaluation phase:** Research infrastructure supporting both Phase I and Phase II data pooling across subjects and centers.

**Syndrome-specific notes:** Critical for multi-subject FCD studies, where the lesion location varies across subjects but a standardized anatomical cluster schema (based on atlas parcellations) allows group-level analysis despite heterogeneous lesion placement.

**Drug resistance context:** Multi-subject cluster standardization is necessary for research studies seeking SEEG biomarkers of DRE. Inconsistent cluster definitions across subjects would introduce uncontrolled variance that could obscure true biomarker effects.

---

### Step 7: Scripting with db_set_clusters

**Clinical relevance:** Large-scale epilepsy research increasingly requires fully automated pipelines capable of processing dozens to hundreds of subjects without manual GUI interaction. The `db_set_clusters` function enables this automation, making it possible to:

1. Programmatically define anatomically-guided cluster schemas derived from atlas-based parcellations or MRI-SEEG co-registration outputs.
2. Apply clusters identically across an entire multicenter cohort in a single script execution.
3. Integrate cluster definition into a reproducible analysis pipeline, which is a requirement for publication in high-quality epilepsy research journals and for compliance with FAIR (Findable, Accessible, Interoperable, Reusable) data principles.

For SEEG-based epilepsy research, scripted cluster management reduces operator variability — a significant source of inconsistency when manual cluster definition is repeated across many seizures and subjects by different team members.

**Pre-surgical evaluation phase:** Research infrastructure — not a direct clinical evaluation step, but enables the computational analyses that support Phase II interpretation at scale.

**Syndrome-specific notes:** Scripted cluster management is particularly valuable for rare epilepsy syndromes (e.g., Rasmussen encephalitis, focal cortical dysplasia type IIb) where small published cohorts make every subject critical. Ensuring that cluster definitions are programmatically reproducible across all subjects in a rare syndrome cohort maximizes the statistical validity of any group-level finding.

**Drug resistance context:** Fully automated, reproducible cluster pipelines are required for any serious research into DRE biomarkers. The ILAE 2010 definition of drug resistance is a clinical determination, but computational research on SEEG features that correlate with DRE status requires exactly this kind of standardized, automated data organization.

---

## Surgery Outcome Evidence Base

The Channel Clusters tutorial does not directly address surgery outcome prediction. However, the analytical framework it supports — organized, anatomically-meaningful grouping of SEEG contacts — is a prerequisite for the quantitative analyses that have been studied in relation to surgical outcomes.

**Temporal lobe epilepsy (TLE) outcomes:** Resective surgery for TLE with unilateral hippocampal sclerosis achieves approximately 60–70% Engel Class I outcomes (seizure freedom) at one year post-surgery in published series. At longer follow-up (5 years), rates are somewhat lower. [CITATION NEEDED: Spencer & Huh, 2008, Lancet Neurology, TLE surgery outcomes meta-analysis; Wiebe et al., 2001, NEJM, randomized trial of temporal lobe surgery]

**Engel Classification (defined):** Class I = seizure freedom (Ia: completely free; Ib: non-disabling simple partial seizures only); Class II = worthwhile improvement; Class III = improvement doubtful; Class IV = no worthwhile improvement. [Engel J Jr, 1987]

**ILAE Outcome Scale (defined):** 1 = completely seizure free and no auras; 2 = only auras, no other seizures; 3 = 1–3 seizure days per year with or without auras; 4 = 4 seizure days per year to 50% reduction from baseline; 5 = less than 50% reduction to 100% increase; 6 = more than 100% increase. [CITATION NEEDED: Wieser et al., 2001, Epilepsia, ILAE Commission report on outcome scales]

**Neocortical focal epilepsy:** Outcomes are generally lower than for TLE with HS, approximately 50–55% Engel Class I, and lower still for MRI-negative cases (approximately 30–40%). [CITATION NEEDED: Téllez-Zenteno et al., 2010, Brain, meta-analysis of focal epilepsy surgery outcomes]

**Research on SEEG-based network metrics and outcomes:** Studies have examined whether pre-surgical SEEG connectivity and network metrics predict post-surgical outcomes. The epileptogenicity index (EI), developed by Bartolomei and colleagues, quantifies the involvement of each SEEG electrode in the seizure onset using a signal-processing measure applied at the contact level — cluster-based organization of contacts is implicit in how the EI is interpreted across anatomical zones. Research reports that higher EI values in the resected zone correlate with better seizure outcomes, but this is investigational and not in routine clinical use. [CITATION NEEDED: Bartolomei et al., 2017, Brain, "Defining epileptogenic networks"; investigational status confirmed]

**IMPORTANT:** All outcome statistics cited here are from published research literature. Individual patient outcomes vary by center, patient selection criteria, syndrome, imaging findings, extent of resection, and surgical technique. These statistics must not be used to predict individual patient outcomes.

---

## Drug Resistance Research Context

Drug-resistant epilepsy (DRE) is defined by the ILAE 2010 criteria as failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy or in combination) to achieve sustained seizure freedom. Approximately 30% of people with epilepsy develop DRE. [CITATION NEEDED: Kwan et al., 2010, NEJM, "Drug-resistant epilepsy"]

Channel cluster analysis is relevant to DRE research in the following investigational contexts:

1. **Interictal network characterization in DRE:** Research has examined whether interictal SEEG connectivity patterns, measured across anatomically defined electrode clusters, differ between patients who subsequently achieve seizure freedom after surgery versus those who do not. These are investigational biomarkers. [CITATION NEEDED: Studies of interictal connectivity and DRE — topic active in research literature, specific citations require verification]

2. **High-frequency oscillation (HFO) mapping:** HFOs (ripples 80–250 Hz; fast ripples 250–500 Hz) recorded from SEEG contacts have been studied as markers of the epileptogenic zone. Cluster-level HFO rate analysis — comparing rates between SOZ clusters and non-SOZ clusters — is a common approach in research pipelines. The clinical utility of HFOs for guiding resection is under active investigation. [CITATION NEEDED: Zijlmans et al., 2012, Clinical Neurophysiology; Frauscher et al., 2017, Brain — HFO research; clinical translation is investigational]

3. **Propagation network stability as a DRE biomarker:** The hypothesis that DRE involves abnormally stable and widespread seizure propagation networks (reflected in consistent early activation of multiple clusters beyond the SOZ) is under investigation. Cluster-based analysis of propagation latency and spatial extent across many seizures is the methodological basis for this research.

All DRE biomarker research based on SEEG cluster analysis is investigational. No cluster-based electrographic biomarker has been validated for clinical classification of drug resistance or for predicting drug response to a specific antiseizure medication.

---

## Ethics Note

**Research vs. clinical use boundary:** The Channel Clusters tool, and the analyses it supports, are research instruments. In the clinical pre-surgical evaluation workflow, SEEG interpretation is performed by trained clinical neurophysiologists and epileptologists using the full clinical context (seizure semiology, neuroimaging, neuropsychological testing, prior EEG). Computational cluster analysis is a research supplement to — not a replacement for — this multidisciplinary clinical process.

**Anonymization in multi-subject studies:** When cluster definitions and extracted cluster time series are shared across centers or published as part of research datasets, patient data must be appropriately de-identified in accordance with applicable data protection regulations (HIPAA, GDPR, or equivalent). SEEG electrode coordinates, when combined with individual MRI anatomy, can constitute identifying information.

**Informed consent for research use:** Patients undergoing SEEG implantation for clinical pre-surgical evaluation should provide separate informed consent for any research use of their intracranial recordings, including the computational analyses enabled by tools such as Brainstorm's cluster pipeline.

**Surgical outcome claims:** Any claims connecting cluster-based analysis features to surgical outcomes must be clearly framed as research findings from published studies. These findings must not be communicated to patients or families as predictors of individual surgical outcome. The decision to proceed to resective surgery, and the expected outcome of that surgery, is determined by the multidisciplinary epilepsy team based on the totality of the pre-surgical evaluation.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
