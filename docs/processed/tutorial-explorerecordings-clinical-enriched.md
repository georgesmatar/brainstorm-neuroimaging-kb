---
agent: epilepsy-clinician
source_tutorial: explorerecordings
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 17 — Visual Exploration of Brainstorm Recordings

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**

---

## Clinical Motivation

Visual review of electrophysiological recordings is not merely a software skill — it is the
foundational clinical act of epilepsy diagnosis and pre-surgical evaluation. Before any
quantitative analysis, connectivity metric, or source localization is performed, a skilled
epileptologist reviews the raw or averaged recording to characterize the electroclinical
picture: seizure semiology, spike morphology, field distribution, and propagation patterns.

This tutorial teaches Brainstorm's visual exploration tools for averaged EEG and MEG
recordings. In the clinical context, the same principles govern long-term monitoring (LTM)
review for scalp EEG and Phase II intracranial review for SEEG or ECoG. The software
workflows are different, but the interpretive framework — spatial topography, temporal
pattern recognition, and selective segment extraction — is identical.

**Where this fits in the pre-surgical evaluation workflow:**

- **Phase I (non-invasive):** Scalp EEG visual review identifies interictal epileptiform
  discharges (IEDs), seizure onset, propagation, and post-ictal changes. Topographic maps
  show the scalp field distribution of spikes and sharp waves to support dipole source
  localization hypotheses.
- **Phase II (invasive SEEG/ECoG):** Visual review of intracranial recordings characterizes
  the seizure onset zone (SOZ), the irritative zone, and eloquent cortex functional responses.
  Time selection and export workflows (Step 4) are used to extract ictal onset epochs for
  quantitative analysis.
- **Research context:** Averaged evoked responses and topographic visualization are used in
  research studies examining cognitive function in epilepsy patients and drug effects on
  cortical excitability.

The visual exploration competency taught in this tutorial is prerequisite to all higher-level
Brainstorm analyses: source estimation (Tutorial 22), connectivity (Tutorial 24), and
statistical mapping (Tutorial 26). A researcher who cannot critically evaluate the raw
recording cannot interpret downstream quantitative outputs.

---

## Step-by-Step Clinical Notes

### Step 1: Display 2D/3D Sensor Topography

**Clinical relevance:** In epilepsy EEG, sensor topography is the first tool for
characterizing the field distribution of interictal epileptiform discharges (IEDs). The
spatial pattern of a spike on a scalp topographic map — the location of the voltage maximum,
the polarity reversal, and the field gradient — provides the first evidence about the likely
cortical generator region.

For example, a left temporal maximum of a surface-negative IED with a broad, relatively
smooth field suggests a left mesial temporal generator (consistent with TLE with hippocampal
sclerosis), whereas a focal, steep-gradient field maximum over the left parietal convexity
is more consistent with a neocortical FCD generator. These topographic inferences are
working hypotheses that guide Phase I interpretation — they are not definitive localizations
and must be corroborated by other modalities (MRI, PET, ictal EEG, MEG).

**Pre-surgical evaluation phase:** Phase I (non-invasive). Scalp topographic maps are a
standard output of long-term monitoring EEG analysis and MEG spike averaging studies.

**Syndrome-specific notes:**

- **TLE (Temporal Lobe Epilepsy):** IED topography typically shows a temporal maximum
  (anterior > posterior), often with contralateral spread in bitemporal TLE. Phase reversal
  at temporal electrodes (T7/T8, F7/F8 in the 10-20 system) is characteristic.
  [CITATION NEEDED: Bast et al., topography of temporal lobe IEDs, Epilepsia]
- **FLE (Frontal Lobe Epilepsy):** Frontal IEDs can show broad, bilateral, or even
  falsely temporal topographies due to rapid propagation. Topographic maps must be
  interpreted with caution; source modeling adds value.
  [EXPERT NOTE: FLE is one of the most diagnostically challenging syndromes at Phase I]
- **FCD (Focal Cortical Dysplasia):** High-amplitude, very focal IEDs with steep field
  gradients. FCD type II often produces the characteristic "DC shift" or high-frequency
  oscillation (HFO) signature visible in intracranial recordings; scalp topography may
  appear focal or misleadingly broad depending on FCD size and depth.
- **Hemispheric epilepsy:** Broad hemispheric fields are expected and often confirm clinical
  hypothesis rather than refining localization.

**Drug resistance context:** The spatial distribution and abundance of IEDs on scalp EEG
have been proposed as research-level biomarkers of drug-resistant epilepsy (DRE, defined
as failure of adequate trials of two appropriately chosen and used antiseizure drug schedules
to achieve sustained seizure freedom [Kwan et al., 2010, NEJM]). Studies report that
multifocal IED distributions are associated with worse surgical outcomes and DRE, but these
are investigational findings not in routine clinical use.
[CITATION NEEDED: Kwan P et al. (2010). Definition of drug resistant epilepsy. Epilepsia. 51(6):1069-1077.]

---

### Step 2: Use Magnetic Interpolation

**Clinical relevance:** In MEG-based epilepsy evaluation, the smoothed, interpolated field
map improves the identification of field extrema corresponding to interictal spike generators.
MEG is particularly sensitive to neocortical sources (tangential dipoles) and is a valuable
Phase I tool in MRI-negative focal epilepsy where scalp EEG localization is ambiguous.

MEG spike averaging followed by topographic field mapping is a component of the
non-invasive pre-surgical workup at centers with MEG capability. The magnetic field
distribution of an averaged spike provides dipole location estimates that can be
co-registered with MRI to form an electroclinical hypothesis guiding SEEG electrode
placement.

**Pre-surgical evaluation phase:** Phase I. MEG is not universally available; its use is
most impactful in MRI-negative focal epilepsy and in pediatric patients where scalp EEG
is less localizing.
[CITATION NEEDED: Knowlton RC et al. (2006). Multimodality imaging for improved detection of
epileptogenic foci in malformations of cortical development. Neurology.]

**Syndrome-specific notes:**

- **MRI-negative epilepsy (MRE):** MEG with interpolated field mapping provides localizing
  information when structural MRI is unrevealing. Research series report that MEG-guided
  SEEG can improve resection rates and outcomes in MRE.
  [CITATION NEEDED: meta-analyses of MEG in MRI-negative epilepsy surgery]
- **FCD:** MEG is reported to be more sensitive than scalp EEG for detecting subtle FCD
  generators, particularly in deep sulcal locations.
  [CITATION NEEDED: Murakami H et al., MEG in FCD, Epilepsia]
- **TLE:** MEG adds less diagnostic value over scalp EEG in clear-cut mesial TLE with
  hippocampal sclerosis, where MRI findings are usually sufficient for Phase I lateralization.

**Drug resistance context:** MEG spike clustering and topographic pattern analysis are being
investigated as research-level biomarkers for DRE and surgical candidacy, but are not
validated clinical tools. [EXPERT NOTE: All MEG-based DRE biomarker claims are investigational.]

---

### Step 3: Use 2D Layout View

**Clinical relevance:** The 2D Layout view — displaying each sensor's time series at its
spatial location — replicates the interpretive framework that clinical electroencephalographers
use when reading EEG in longitudinal bipolar or referential montages. The ability to see
both the waveform morphology at each electrode and its spatial relationship to neighboring
electrodes simultaneously is central to identifying:

1. **Interictal epileptiform discharges:** Spike-and-wave morphology, field distribution
   (which electrodes are involved), phase polarity.
2. **Ictal onset patterns:** Rhythmic activity emerging from a focal region and propagating
   across the layout over time — the visual signature of evolving seizure activity.
3. **Propagation pathways:** How activity spreads from onset zone to neighboring or remote
   regions, informing network structure hypotheses.

In the SEEG context, an analogous layout (contacts arranged by electrode trajectory) allows
the reviewer to trace seizure onset from deep to superficial contacts along a single
trajectory, or across trajectories targeting different structures.

**Pre-surgical evaluation phase:** Phase I (scalp EEG). Phase II (intracranial, in SEEG-
compatible viewers outside Brainstorm). The skill of spatial-temporal pattern recognition
from multi-channel layouts is directly transferable.

**Syndrome-specific notes:**

- **TLE:** In the 2D layout of a seizure, ictal onset typically appears as rhythmic theta or
  alpha activity at anterior temporal sensors (F7/F8, T7/T8), with gradual spread toward
  central and contralateral temporal sensors.
- **FLE:** Rapid spread from frontal to temporal and parietal regions within seconds; the
  2D layout shows "flooding" of the scalp activity quickly, making precise onset
  identification from scalp EEG difficult. This is a major reason FLE frequently requires
  Phase II investigation.
- **Absence epilepsy (generalized):** Bilaterally synchronous, symmetric 3-Hz spike-and-wave
  in the 2D layout — the clearest example of a generalized signature that can be appreciated
  immediately from the spatial layout.

**Drug resistance context:** Not directly applicable to this visualization step.

---

### Step 4: Time Selection and Export

**Clinical relevance:** In pre-surgical EEG analysis, the ability to precisely select and
isolate a time window is central to quantitative epilepsy research workflows. Specific
clinical-research applications include:

1. **Isolating ictal onset epochs:** The first 1-5 seconds after electrographic seizure onset
   are the most informative window for seizure onset zone characterization. Exporting this
   epoch enables quantitative analysis (spectral power, connectivity) on the most relevant
   segment.
2. **Isolating interictal epochs:** Background periods free of IEDs are required as
   comparison windows for connectivity and network analyses.
3. **Spike averaging:** Selecting windows around individual IEDs for time-locked averaging
   (as performed in Tutorial 16) to improve signal-to-noise for topographic and dipole
   analysis.
4. **High-frequency oscillation (HFO) extraction:** In intracranial recordings, brief
   time windows (50-500 ms) around candidate HFO events are exported for expert review
   and quantitative validation.

In the ILAE framework for pre-surgical evaluation, ictal onset zone definition requires
careful review and annotation of multiple seizures, with quantitative concordance analysis
across seizures. The time selection and export workflow in Brainstorm is the research
analogue of this clinical process.

**Pre-surgical evaluation phase:** Phase I (scalp EEG epoch extraction for quantitative
analysis) and Phase II (intracranial epoch extraction — though typically performed in
dedicated SEEG review software before importing to Brainstorm).

**Syndrome-specific notes:**

- **TLE:** Ictal onset window selection is relatively straightforward due to focal, slow
  build-up pattern. Exporting the first 5-10 seconds for spectral analysis is a common
  research paradigm.
- **FLE and FCD:** Rapid, brief seizures may require very short onset windows (1-3 seconds).
  Precise temporal boundary selection is critical.
- **MRE:** Time selection for HFO-rich epochs is particularly valuable; research suggests
  HFO rate and spatial distribution within the SOZ predict surgical outcome.
  [CITATION NEEDED: Zijlmans M et al. (2012). High-frequency oscillations as a new biomarker
  in epilepsy. Annals of Neurology. 71(2):169-178.]

**Drug resistance context:** Quantitative analysis of exported epochs — spectral power,
synchrony, HFO rates — are active research areas for DRE biomarker identification. These are
investigational tools, not validated clinical biomarkers (ILAE 2010 DRE definition applies
formal drug trial criteria, not electrophysiological measures).

---

### Step 5: Capture Snapshots and Create Movies

**Clinical relevance:** While primarily a documentation and publication tool, snapshot and
movie capture serves several functions in epilepsy research workflows:

1. **MDT (Multidisciplinary Team) case presentations:** Contact sheets showing the temporal
   evolution of topographic maps during a seizure can be presented at the epilepsy surgery
   conference as visual evidence for localization hypotheses.
2. **Publication and scientific communication:** Ictal onset topography figures with
   contact-sheet evolution are standard components of case reports and research articles
   on epilepsy localization.
3. **Patient communication:** Time-evolution movies of scalp activity can be used
   (with caution and appropriate context) to illustrate seizure network concepts to patients
   and families in the context of surgical counseling. [EXPERT NOTE: Patient communication
   about surgery uses many modalities; EEG movies alone are insufficient and must be
   contextualized by the clinical team.]

**Pre-surgical evaluation phase:** Applies across Phase I and Phase II as a reporting and
communication tool.

**Syndrome-specific notes:** Not syndrome-specific. Applicable to any epilepsy type where
topographic visualization adds interpretive value.

---

### Step 6: Edit Figures with Matlab Tools

**Clinical relevance:** Indirect. Publication-quality figures require precise labeling and
formatting, particularly when reporting localization findings in epilepsy surgery outcome
studies. Correctly labeled topographic maps with time stamps and amplitude scales are
necessary for peer review of pre-surgical evaluation research.

**Pre-surgical evaluation phase:** Not directly part of clinical workflow; relevant to
research reporting.

**Syndrome-specific notes:** Not syndrome-specific.

---

## Surgery Outcome Evidence Base

**RESEARCH AND EDUCATION ONLY. Individual outcomes vary by center, patient selection,
syndrome, and surgical technique.**

The visual exploration workflow described in this tutorial supports Phase I EEG analysis,
which contributes to the multidisciplinary decision on surgical candidacy. Published research
on surgery outcomes stratified by EEG findings includes:

- **TLE with hippocampal sclerosis (HS):** When scalp EEG lateralizes to the MRI-confirmed
  HS hemisphere, concordant Phase I data is sufficient for surgical planning at many centers.
  Engel Class I outcomes (Engel Classification: Class I = seizure freedom; Ia = completely
  seizure free; Ib = non-disabling auras only) are reported at approximately 60-70% at 1
  year in this subgroup.
  [CITATION NEEDED: Wiebe S et al. (2001). A randomized, controlled trial of surgery for
  temporal-lobe epilepsy. NEJM. 345(5):311-318.]
  [CITATION NEEDED: Engel J Jr et al. (2003). Early surgical therapy for drug-resistant
  temporal lobe epilepsy: a randomized trial. JAMA.]

- **MRI-negative focal epilepsy:** Phase I EEG must be concordant with FDG-PET, MEG,
  and SPECT; even then, Phase II (SEEG) is almost always required. Engel Class I outcomes
  approximately 50-55% in well-selected MRI-negative cases.
  [CITATION NEEDED: meta-analyses of MRI-negative focal epilepsy surgery outcomes]

- **ILAE Outcome Scale** (used alongside Engel Classification in modern series):
  ILAE Scale 1 = completely seizure free; 2 = up to 3 seizure days/year; 3 = 50% or greater
  reduction; 4 = less than 50% reduction to 100% increase; 5 = greater than 100% increase;
  6 = death.

Visual EEG analysis alone does not predict surgical outcome — it is one component of a
multidisciplinary pre-surgical evaluation. Seizure freedom is not synonymous with cure;
epilepsy management is a lifelong process requiring ongoing medical care.

---

## Drug Resistance Research Context

Drug-resistant epilepsy (DRE) is defined by the ILAE 2010 criteria as failure of adequate
trials of two tolerated, appropriately chosen and used antiseizure drug schedules (whether
as monotherapy or in combination) to achieve sustained seizure freedom. [Kwan P et al. (2010).
Definition of drug resistant epilepsy: consensus proposal by the ad hoc Task Force of the
ILAE Commission on Therapeutic Strategies. Epilepsia. 51(6):1069-1077.]

Approximately 30% of people with epilepsy develop DRE and become candidates for surgical
evaluation. [CITATION NEEDED: Kwan and Brodie, NEJM 2000, initial epidemiological data]

Visual recording exploration contributes to DRE research in the following investigational
ways (all research-only, not validated clinical tools):

- **IED rate and distribution quantification:** Studies have investigated whether high IED
  burden or multifocal distribution predicts DRE or poor surgical outcome. These are
  research-level biomarkers.
  [CITATION NEEDED: topic: IED burden as DRE biomarker]
- **Ictal onset pattern classification:** Whether the scalp ictal onset pattern (focal vs.
  regional vs. hemispheric) predicts surgical candidacy and outcome is an active research
  question, particularly for neocortical epilepsies.
  [CITATION NEEDED: topic: ictal EEG pattern and surgery outcome]
- **HFO identification:** High-frequency oscillations identified on visual or semi-automated
  review of intracranial recordings are a research biomarker for the SOZ and potentially
  for predicting seizure-freedom after resection. Not in routine clinical use as a stand-
  alone decision tool.
  [CITATION NEEDED: Zijlmans M et al. (2012). High-frequency oscillations as a new biomarker
  in epilepsy. Annals of Neurology. 71(2):169-178.]

All claims about electrophysiological DRE biomarkers are investigational. The ILAE 2010
DRE definition is based solely on formal antiseizure drug trial history, not EEG findings.

---

## Ethics Note

**Visual interpretation is observer-dependent and carries significant clinical weight.**
EEG interpretation has known inter-rater variability, including for IED identification,
seizure onset localization, and ictal versus artifact distinction. In a research context
using Brainstorm:

- Automated or semi-automated topographic analysis outputs must not be presented as
  clinical EEG interpretations.
- Topographic maps and contact sheets should carry clear labeling indicating they are
  research visualizations derived from averaged data, not raw clinical EEG.
- Researchers sharing visualizations in publications or educational materials should
  clearly distinguish between scalp sensor-level findings (which can be misleading due
  to volume conduction) and source-level findings.
- Any application of Brainstorm-generated EEG visualizations to clinical decision support
  requires full clinical validation, regulatory review, and oversight by qualified
  neurologists — none of which is provided or implied by this tutorial.

The use of seizure recordings for research requires informed patient consent under
appropriate institutional ethics review. De-identification of EEG recordings does not
fully eliminate re-identification risk for patients with rare or distinctive epilepsy
syndromes.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
**Drug resistance biomarker claims are investigational and not validated for clinical use.**
