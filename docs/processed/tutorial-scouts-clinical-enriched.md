---
agent: epilepsy-clinician
source_tutorial: scouts
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 23 — Scouts

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**

---

## Clinical Motivation

The Scouts tutorial addresses one of the most consequential methodological choices in
epilepsy network research: how to reduce a source-reconstructed whole-brain signal — typically
comprising 10,000 to 20,000 cortical vertices — into a tractable set of meaningful, anatomically
anchored time series that can be submitted to network analysis.

In clinical epileptology, the concept of a region of interest (ROI) is inseparable from the
concept of an electroclinical hypothesis. Before implanting SEEG electrodes, the multidisciplinary
team formulates a hypothesis about which brain regions are involved in seizure generation and
early propagation. That hypothesis determines electrode targeting. In research using
non-invasive source imaging (EEG, MEG), scouts serve the analogous function: they instantiate
the researcher's hypothesis about which cortical nodes constitute the epileptic network.

Scout-based time series extraction is the gateway between source estimation and connectivity
analysis. Without scouts, connectivity calculations across all vertex pairs are computationally
intractable and neurobiologically uninterpretable. The careful definition, placement, and
aggregation of scouts therefore directly determines the quality of downstream network metrics,
including those used in research on seizure onset zone (SOZ) localization, propagation mapping,
and drug-resistant epilepsy (DRE) biomarker discovery.

This tutorial sits at the boundary between Phase I non-invasive evaluation tools and research
applications. The methods taught here are not in routine clinical use but are directly
motivated by clinical questions that remain incompletely answered: Where is the SOZ? What
network does it recruit? Does resecting the SOZ disconnect a pathological network?

---

## Step-by-Step Clinical Notes

### Step 1: Create a Scout on the Cortical Surface

**Clinical relevance:** In pre-surgical research, the initial seed placement on the cortical
surface corresponds to what a clinician calls "the target structure." When analyzing interictal
epileptiform discharges (IEDs) reconstructed through source imaging, a researcher places a seed
at the vertex of maximum amplitude in the estimated source map. This location is hypothesized
to be near, or within, the irritative zone — the cortical region generating interictal spikes
that surrounds (and often overlaps) the true SOZ.

Scout growth from that seed vertex defines the spatial extent of the putative irritative zone
node in the network model. The size and location of this scout directly influences all
subsequent connectivity estimates. In this sense, scout placement encodes an anatomical
hypothesis that must be driven by clinical rationale, not arbitrary GUI interaction.

**Pre-surgical evaluation phase:** Phase I non-invasive (research application of scalp
EEG/MEG source imaging); the scout framework is also applicable to Phase II analysis of
SEEG-derived source estimates, though SEEG more commonly uses contact-level analysis.

**Syndrome-specific notes:**
- Temporal Lobe Epilepsy (TLE): The hippocampus and amygdala are the most clinically relevant
  seed targets; however, their deep location means surface-based scouts may be less accurate
  than volume-based ROIs. Parahippocampal cortex, superior temporal gyrus, and temporal pole
  are surface-accessible targets of high clinical interest in TLE network analysis.
- Frontal Lobe Epilepsy (FLE): Seizures propagate extremely rapidly in frontal networks.
  Scout-based analysis of IED propagation sequences across frontal ROIs (supplementary motor
  area, anterior cingulate, orbitofrontal cortex, prefrontal cortex) can characterize the
  speed and direction of ictal spread, which is clinically relevant for SEEG targeting in FLE.
- Focal Cortical Dysplasia (FCD): The dysplastic cortex often generates high-frequency
  oscillations (HFOs) and persistent spiking. Scout-based source imaging studies have explored
  whether the highest-amplitude IED source vertex corresponds to the dysplastic lesion, with
  variable results depending on lesion extent and MRI visibility.
  [CITATION NEEDED: FCD source imaging accuracy meta-analysis]
- MRI-negative epilepsy: Scout-based connectivity analysis has been proposed as a method to
  identify the SOZ when structural MRI is unrevealing. This application is investigational.
  [CITATION NEEDED: MRI-negative EEG source imaging for SOZ localization]

**Drug resistance context:** Research suggests that abnormal network topology around the SOZ
may be detectable through scout-based connectivity analysis in drug-resistant epilepsy.
[CITATION NEEDED: network topology in DRE] This is an investigational research area and does
not constitute a diagnostic method. Per ILAE 2010 criteria, drug resistance is defined as
"failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug
schedules (whether as monotherapy or in combination) to achieve sustained seizure freedom"
(Kwan et al., 2010. Definition of drug resistant epilepsy. Epilepsia). Scout-based network
analysis as a DRE biomarker is not in clinical use.

---

### Step 2: Select and Apply Scout Function

**Clinical relevance:** The choice of aggregation function is not merely a computational detail
— it determines what biological signal the scout time series represents. This choice matters
acutely in epilepsy research for two reasons.

First, IED waveforms are steep, short-duration events. The maximum absolute value of a scout
(Max function) is sensitive to the single vertex with the largest spike amplitude, which may
be a noise source. Mean averaging across vertices reduces this noise sensitivity but, without
sign flip correction, can attenuate the true spike amplitude through partial cancellation.
PCA extraction, which captures the dominant covariance mode across all scout vertices, is
generally recommended for connectivity analysis because it is robust to the sign ambiguity
inherent in constrained dipole source models.

Second, in research applying scout-based methods to ictal recordings, the aggregation
function affects whether the beginning of fast activity at seizure onset is captured
accurately — a critical issue for SOZ localization studies.

**Pre-surgical evaluation phase:** Phase I (research application). The choice of scout
function is a methodological decision that must be explicitly reported and justified in any
research publication using these methods.

**Syndrome-specific notes:**
- TLE: PCA or Mean(norm) functions are preferred for hippocampal-network connectivity studies
  because the temporal lobe scouts often span sulcal walls (superior temporal sulcus,
  collateral sulcus), making sign inconsistency common.
- FCD: Max function may be clinically informative for identifying the single vertex of highest
  spike amplitude, which some researchers hypothesize corresponds to the dysplastic core.
  [UNCERTAIN: this claim requires validation against histopathology-confirmed FCD cases]

**Drug resistance context:** The PCA function's ability to capture dominant modes of
synchronized activity across a cortical region has been proposed as a feature for characterizing
network hubs in DRE research. This is investigational only.

---

### Step 3: Display Scout Time Series and Compare Conditions

**Clinical relevance:** The tutorial demonstrates comparison of scout time series between
experimental conditions (standard vs. deviant auditory stimuli). In epilepsy research, the
exact analog is comparison of:
- Interictal versus ictal periods: Do scout time series in the hypothesized SOZ show
  pre-ictal changes in amplitude or spectral content that distinguish the pre-seizure state?
- Seizure onset versus propagation zones: Do scouts placed at different cortical regions
  show temporal ordering in ictal activation that is consistent with the hypothesized SOZ?
- Drug-on versus drug-off conditions: Does the network activity captured by scouts change
  with antiseizure medication administration? [CITATION NEEDED: ASM effects on network scouts]

Visual comparison of scout time series is a qualitative exploratory step. The mismatch
negativity (MMN) example in the tutorial — where deviant stimuli produce a stronger IFGL
response — is neurobiologically analogous to the way a patient's seizure network responds
differently to stimulation near versus far from the SOZ during SEEG stimulation mapping.

**Pre-surgical evaluation phase:** Phase I non-invasive (scalp EEG/MEG research);
Phase II (SEEG research using intracranial source estimates, experimental).

**Syndrome-specific notes:** Rapid propagation in FLE makes temporal ordering of scout
activation particularly valuable — studies report sub-100 ms intervals between frontal scout
activations during ictal spread. [CITATION NEEDED: FLE ictal propagation timing literature]

---

### Step 4: Define Multiple Anatomical Scouts

**Clinical relevance:** This step is the direct computational instantiation of the
"epileptic network" concept that drives modern surgical planning. The multidisciplinary team's
SEEG implantation strategy is driven by the same logic: target multiple anatomically defined
regions simultaneously to characterize the network, not just the single SOZ node.

The specific scouts defined in the tutorial (A1L, A1R, IFGL, M1L) correspond to nodes in the
auditory-frontal-motor network. In TLE research, the equivalent set might include:
hippocampus/parahippocampal cortex, anterior temporal cortex, insula, orbitofrontal cortex,
and cingulate cortex — the canonical TLE propagation network based on SEEG literature.
[CITATION NEEDED: TLE network SEEG atlas literature, e.g., Bartolomei group, Marseille]

For FLE, multi-scout analysis targeting the supplementary motor area, anterior cingulate,
and prefrontal cortex captures the rapid frontal propagation that makes FLE challenging
to localize with scalp EEG alone.

The requirement for consistent scout size across regions is methodologically important: if
scout sizes differ, differences in connectivity metrics between scouts may reflect region
size rather than biological differences in network hub strength.

**Pre-surgical evaluation phase:** Phase I non-invasive (research); design principle also
applies to Phase II SEEG contact selection for connectivity analysis.

**Syndrome-specific notes:**
- TLE with hippocampal sclerosis (HS): Multi-scout analysis including contralateral hippocampal
  cortex is important — bilateral temporal lobe scouts allow characterization of
  lateralization, which is the key presurgical question in TLE. Studies using
  asymmetry indices derived from bilateral hippocampal scouts have been investigated as
  lateralization biomarkers. [CITATION NEEDED: MEG/EEG source asymmetry in TLE lateralization]
- Hemispheric epilepsy (Rasmussen encephalitis, extensive porencephaly): Multi-scout
  analysis across hemispheres can characterize the degree of contralateral network involvement,
  which is relevant to hemispherotomy candidacy assessment in research settings.
  [CITATION NEEDED: hemispheric scouts in Rasmussen research]

**Drug resistance context:** Research on hub nodes in DRE networks proposes that the SOZ
and its immediate propagation partners form a densely interconnected subnetwork detectable
through multi-scout connectivity analysis. This is investigational. [CITATION NEEDED:
network hub analysis in DRE, e.g., Khambhati et al. or similar]

---

### Step 5: Handle Sign Flip for Scouts Spanning Sulci

**Clinical relevance:** This step addresses a biophysical reality of direct clinical
significance in epilepsy source imaging: seizure generators and cortical dysplasias
frequently reside within sulcal walls, not on the gyral crowns where source localization
accuracy is highest.

In FCD Type II and III, the dysplastic cortex is disproportionately distributed within
sulcal fundi and walls, particularly in the frontal lobe. When a scout is placed to cover
a region spanning a sulcus — as would be required to capture the full extent of a
perilesional irritative zone — vertices on the opposing sulcal walls have antiparallel
normals. Without sign flip correction, the mean scout function underestimates the true
spike amplitude through partial cancellation, introducing a systematic error that would
bias connectivity estimates toward underdetecting the pathological node.

Accurate sign flip implementation is therefore a prerequisite for reliable scout-based
analysis of sulcal epileptic generators. Researchers should report the number of flipped
sources per scout as a quality metric indicating the sulcal geometry of the ROI.

**Pre-surgical evaluation phase:** Phase I non-invasive (signal processing quality step for
all scout-based analysis). Relevant to Phase II SEEG research only if source estimation
is applied to intracranial recordings.

**Syndrome-specific notes:**
- FCD: Highest clinical importance given sulcal predilection of dysplastic tissue.
- TLE: Superior temporal sulcus scouts for auditory cortex analysis and collateral sulcus
  scouts for parahippocampal cortex both require sign flip correction.
- FLE: Cingulate sulcus, central sulcus (motor), and inferior frontal sulcus scouts are
  all sulcus-spanning regions where sign flip is critical.

---

### Step 6: Manage Atlases and Scout Collections

**Clinical relevance:** Standardized atlas-based parcellations are the methodological
foundation for any research aspiring to compare epilepsy networks across patients, centers,
or studies. The import of FreeSurfer Desikan-Killiany or Destrieux parcellations into
Brainstorm's atlas framework enables group-level analyses that are not possible with
purely operator-defined scouts.

In clinical research, atlas-based analysis matters for three reasons:

First, reproducibility: operator-defined scouts introduce variability between analysts.
Atlas-based ROIs are reproducible given the same FreeSurfer parcellation.

Second, cross-subject comparability: when comparing epilepsy patients' networks to healthy
controls, or comparing different patient subgroups (e.g., seizure-free vs. not seizure-free
post-surgery), shared atlas labels ensure that "temporal pole" means the same anatomical
region in every subject.

Third, the atlas framework is the basis for building a "patient-specific epileptic network
fingerprint" — a research concept in which each patient's connectivity profile across atlas
nodes is characterized and potentially used for surgical outcome prediction in research
settings. This application is investigational. [CITATION NEEDED: atlas-based network
fingerprinting for surgery outcome prediction research]

The SEEG implantation strategy parallels atlas-based thinking: the clinical team identifies
anatomical targets (atlas-level decisions) and then individualizes electrode trajectories to
those targets based on each patient's anatomy. Atlas scouts in Brainstorm serve the same
dual function — standardized anatomical targeting individualized to the patient's
reconstructed cortical surface.

**Pre-surgical evaluation phase:** Phase I non-invasive (for group research studies using
standardized atlas parcellations). The atlas import capability enables the kind of large
cohort studies needed to validate source imaging-based SOZ localization methods for
eventual clinical translation — which has not yet occurred.

**Syndrome-specific notes:**
- MRI-negative epilepsy: Atlas-based analysis is particularly important because without a
  visible MRI lesion, operator-defined scout placement has no anatomical anchor. Atlas-based
  connectivity analysis provides the unbiased exploration of which network nodes show
  abnormal connectivity, which can then inform SEEG targeting hypotheses.
  [CITATION NEEDED: atlas-based connectivity in MRI-negative epilepsy for SEEG planning]
- TLE: The Desikan-Killiany atlas includes entorhinal cortex, parahippocampal gyrus, fusiform
  gyrus, and inferior temporal gyrus — all nodes in the mesial temporal propagation network
  relevant to TLE surgical planning research.

**Drug resistance context:** Group-level atlas-based connectivity comparisons between
drug-resistant and drug-responsive patients are an active area of DRE biomarker research.
This approach is investigational and not in clinical use. Per ILAE 2010, DRE is clinically
defined as failure of two adequate antiseizure drug trials; network biomarkers derived from
atlas-based scout analysis are not part of clinical DRE classification.

---

## Surgery Outcome Evidence Base

Scout-based connectivity analysis is used in research contexts to investigate whether
pre-surgical network features predict post-surgical outcomes. The following summarizes
the evidence base with appropriate hedging.

Research in epilepsy surgery outcome prediction using connectivity and network analysis
has grown substantially. Studies report that:

- Source-level connectivity between the hypothesized SOZ and the resected tissue correlates
  with outcomes in some case series. [CITATION NEEDED: source connectivity and Engel outcome
  prediction research]

- Graph-theoretic properties (hub strength, clustering coefficient) of atlas-based networks
  derived from pre-surgical MEG/EEG source analysis have been investigated as outcome
  predictors in small-to-medium cohorts. [CITATION NEEDED: graph theory epilepsy surgery
  outcome, e.g., Englot et al., Bartolomei et al.]

**Engel Classification** (used throughout outcome research): Class I = seizure freedom
(Ia: completely free; Ib: non-disabling auras only), Class II = worthwhile improvement,
Class III = worthwhile improvement doubtful, Class IV = no improvement or worse.

**ILAE Outcome Scale**: 1 = completely seizure free; 2 = up to 3 seizure days/year;
3 = 50% or greater seizure reduction; 4 = less than 50% reduction to 100% increase;
5 = greater than 100% increase; 6 = death.

Published outcome benchmarks for comparison in research:
- Temporal lobe surgery for unilateral hippocampal sclerosis: approximately 60-70% Engel
  Class I at 1 year. [CITATION NEEDED: meta-analysis TLE-HS surgery outcomes]
- Neocortical focal epilepsy: approximately 50-55% Engel Class I; lower if MRI-negative.
  [CITATION NEEDED: neocortical epilepsy surgery outcome meta-analysis]

**IMPORTANT:** No scout-based connectivity method has been validated in a prospective
clinical study as a predictor of individual patient surgical outcome. All published work
is retrospective, often small-sample, and center-specific. Results vary by syndrome,
patient selection, and analytical methodology. Seizure freedom after surgery does not
equal cure — epilepsy is a lifelong condition requiring ongoing medical management.

---

## Drug Resistance Research Context

The ILAE 2010 definition of drug-resistant epilepsy: "Failure of adequate trials of two
tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy
or in combination) to achieve sustained seizure freedom." Approximately 30% of people with
epilepsy develop DRE. [CITATION NEEDED: Kwan et al., 2010. Definition of drug resistant
epilepsy. Epilepsia.]

Scout-based network analysis as a DRE research tool is motivated by the following
investigational hypotheses:

1. Drug-resistant epileptic networks may show abnormal hub structure detectable through
   atlas-based connectivity analysis that distinguishes them from drug-responsive networks.
   [CITATION NEEDED: network hub abnormalities in DRE]

2. The spatial extent of the irritative zone — operationalized in research as the set of
   scouts showing pathological connectivity — may be larger in DRE than in drug-responsive
   epilepsy, reflecting greater network entrainment.
   [CITATION NEEDED: irritative zone extent and drug resistance]

3. PCA-based scout extraction may capture synchronized activity modes across the irritative
   zone that are quantitatively different in DRE versus drug-responsive patients.
   [UNCERTAIN: this specific hypothesis requires prospective validation]

All of the above are investigational research hypotheses. None are in clinical use for
DRE classification. DRE determination in clinical practice is based on the ILAE 2010
clinical criteria applied by the treating epileptologist, not on network metrics.

---

## Ethics Note

Several ethical considerations are relevant to scout-based source imaging analysis
in the epilepsy context:

**Operator dependence and reproducibility:** Manual scout placement on source maps
introduces operator-dependent variability. When scout-based analysis is used in research
contexts that may influence clinical decisions (e.g., informing SEEG targeting hypotheses),
the subjective nature of scout placement must be disclosed. Atlas-based parcellations
should be preferred for any research with potential clinical translation implications.

**False precision:** Scout-based source imaging provides spatial precision that may
exceed the actual localization accuracy of the underlying source estimation method.
Researchers and clinicians reviewing research outputs must be cautious not to overinterpret
the apparent spatial precision of scout-derived metrics. The true localization uncertainty
of scalp EEG/MEG source estimation is on the order of centimeters, not millimeters.
[CITATION NEEDED: EEG/MEG source localization accuracy benchmarks]

**Clinical translation gap:** The gap between scout-based connectivity research findings
and validated clinical tools is substantial. Researchers using these methods have an
ethical obligation to clearly label their work as investigational and to avoid overstating
the clinical readiness of their methods in publications, presentations, and communications
with patients or clinical teams.

**Patient data privacy:** Multi-patient atlas-based analyses require careful data governance
to ensure that individual patient network profiles cannot be used for re-identification.
This is particularly relevant in rare epilepsy syndrome cohorts where patient numbers are small.

**Informed consent for research use of clinical data:** When source imaging analysis of
clinical EEG or MEG data is performed as part of a research protocol (rather than the
clinical evaluation itself), separate informed consent for research use of the data is
required. Clinical teams and researchers should maintain clear separation between
clinically indicated evaluations and research analyses performed on the same data.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
**Drug resistance classification requires clinical evaluation per ILAE 2010 criteria.**
