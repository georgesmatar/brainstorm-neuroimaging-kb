---
agent: epilepsy-clinician
source_tutorial: badchannels
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 11 — Bad Channels

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**

---

## Clinical Motivation

Bad channel identification may appear to be a purely technical preprocessing step, but in the
context of epilepsy research — and particularly SEEG-based pre-surgical evaluation research —
the decision of which electrode contacts to exclude has direct consequences for the validity of
any downstream analysis. The clinical question behind this tutorial is: which signals are
recording brain activity and which are recording noise?

In scalp EEG, the answer is usually straightforward: a broken electrode, poor scalp contact,
or persistent 60 Hz interference produces an obviously artifactual trace. In SEEG, the answer
is substantially more nuanced. An intracranial contact implanted near the seizure onset zone
(SOZ) may produce an unusual, high-amplitude, or spectrally abnormal signal precisely because
it is recording pathological brain activity — not because it is broken. Incorrectly excluding
this contact as "bad" can blind the analysis to the most clinically relevant signal in the
entire recording.

This tutorial therefore sits at the intersection of signal quality control and epilepsy
electrophysiology. Researchers using Brainstorm for SEEG connectivity analysis must approach
bad channel identification in epilepsy recordings with specific clinical knowledge that goes
well beyond the general MEG/EEG workflow the tutorial was designed around.

Within the pre-surgical evaluation workflow, this step is part of the data quality assurance
layer that precedes all Phase II invasive monitoring analysis. Any error here propagates through
source estimation, connectivity matrix computation, and ultimately any research inference about
the epileptogenic network.

---

## Step-by-Step Clinical Notes

### Step 1: Identifying Bad Channels

**Clinical relevance:** In SEEG epilepsy recordings, this step requires the analyst to
distinguish three categories of abnormal-appearing contacts that are easily confused:

1. Truly broken or failed contacts (hardware fault — should be excluded)
2. Contacts recording continuous interictal epileptiform discharges (IEDs) or high-frequency
   oscillations (HFOs) (pathological brain activity — should be retained)
3. Contacts heavily contaminated by ictal activity during a seizure segment being analyzed
   (context-dependent — may be retained for SOZ analysis, excluded for baseline connectivity)

[EXPERT NOTE: This three-way distinction is not described in the Brainstorm tutorial, which
is written for MEG/EEG. It is added here as essential clinical context for SEEG applications.]

The spectral profiles of these three categories can superficially overlap. A contact recording
continuous IEDs may show elevated broadband power that resembles a noisy contact. A contact
adjacent to a cortical dysplasia may show persistent gamma-band activity. The PSD inspection
recommended in Tutorial 10 (ArtifactsFilter) as a prerequisite is necessary but not sufficient
to distinguish these cases in SEEG — the analyst must simultaneously consult the clinical
channel labels (anatomical localization), the implantation plan, and the electroclinical
hypothesis about where the seizure onset zone is expected to lie.

**Pre-surgical evaluation phase:** Phase II (invasive monitoring — SEEG/ECoG research analysis).
Also applies to Phase I scalp EEG preprocessing, where the three-way distinction is less
critical but still relevant (scalp channels overlying an IED focus may appear noisier).

**Syndrome-specific notes:**
- TLE (Temporal Lobe Epilepsy): Mesiotemporal contacts (hippocampal, amygdala, parahippocampal)
  often show high-amplitude IEDs and may be flagged incorrectly as bad. These contacts are
  typically the most diagnostically critical in TLE evaluation.
- FCD (Focal Cortical Dysplasia): FCD contacts frequently generate continuous fast activity
  and HFOs (80-500 Hz) that produce unusual spectral signatures. [CITATION NEEDED: Frauscher
  et al., studies on HFO detection in FCD]
- FLE (Frontal Lobe Epilepsy): Rapid ictal propagation means contacts distant from the true
  SOZ may appear noisy during seizures; careful epoch-level review is needed.
- MRE (MRI-negative epilepsy): The diagnostic weight on SEEG contacts is highest in this group,
  making any premature exclusion of a contact particularly consequential.

**Drug resistance context:** In drug-resistant epilepsy (DRE), defined per ILAE 2010 as
"failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug
schedules to achieve sustained seizure freedom," SEEG is often the central diagnostic tool.
Research suggests that network-level biomarkers derived from SEEG connectivity may eventually
help characterize the epileptogenic zone in DRE [CITATION NEEDED: review of SEEG connectivity
in DRE]. The quality of those biomarkers depends entirely on correct bad channel identification
at this preprocessing step. This is investigational — no SEEG connectivity biomarker is
currently validated for clinical use in DRE classification.

---

### Step 2: Selecting Sensors in the Display

**Clinical relevance:** Indirect for most epilepsy research workflows. However, the topographic
display used here was designed for MEG/EEG sensor caps. In SEEG, channels are arranged as linear
electrode arrays implanted along specific trajectories, not as a 2D scalp map. The topographic
display is less clinically intuitive for SEEG than for scalp EEG.

[EXPERT NOTE: For SEEG workflows in Brainstorm, channel selection is more commonly performed
in the time series view organized by anatomical trajectory (e.g., all contacts of a single
electrode together) rather than in a topographic projection. The anatomical grouping provides
clinical context that the topographic view does not.]

**Pre-surgical evaluation phase:** Phase I (scalp EEG) and Phase II (SEEG/ECoG).

**Syndrome-specific notes:** Not syndrome-specific at this step.

**Drug resistance context:** Not directly applicable at this step.

---

### Step 3: Marking Bad Channels

**Clinical relevance:** The formal marking of a SEEG contact as bad in Brainstorm (ChannelFlag
= -1) has the following downstream consequences that carry clinical research significance:

- The contact is excluded from functional connectivity computations (e.g., coherence,
  phase-locking value, transfer entropy). If the contact is adjacent to or within the SOZ,
  excluding it removes a potentially critical node from the connectivity graph.
- In source estimation workflows applied to SEEG data, the excluded contact does not contribute
  to the inverse solution, which may degrade spatial resolution in the area where the contact
  was implanted.
- Topographic interpolation of the bad contact for visualization purposes does NOT reconstruct
  real data — it is a display artifact. This distinction is important when reviewing
  visualizations in research reports.

[EXPERT NOTE: In clinical SEEG practice at epilepsy centers, electrode contacts that fail
post-implantation are documented in the operative report and excluded from formal clinical
interpretation by the reading epileptologist. The research database must mirror this clinical
documentation to maintain concordance between clinical and research records.]

A critical error in SEEG research analysis is marking a contact as bad based solely on its
unusual spectral profile without consulting the anatomical localization. An IED-rich contact
over the hippocampus in TLE, or an HFO-generating contact in an FCD lesion, produces an
unusual PSD — but that unusual PSD is the pathological signal of interest, not an artifact.

[UNCERTAIN: There is no published consensus threshold for when a SEEG contact's signal-to-noise
characteristics make it unsuitable for connectivity analysis versus valuable as a pathological
signal source. This distinction remains center-dependent and expert-dependent.]

**Pre-surgical evaluation phase:** Phase II (SEEG) for most clinically significant applications.
Phase I (scalp EEG) for surface recordings.

**Syndrome-specific notes:**
- Hippocampal sclerosis (HS) in TLE: mesiotemporal contacts may show both IEDs and artifactual
  signals; distinguishing them requires review by an experienced epileptologist, not automated
  spectral thresholding alone.
- Rasmussen encephalitis / hemispheric epilepsy: widespread cortical abnormality may cause
  many contacts to appear spectrally unusual; the threshold for excluding contacts should be
  conservative.

**Drug resistance context:** Research pipelines studying SEEG biomarkers of DRE must document
all excluded contacts with explicit rationale (hardware failure vs. pathological signal) in
methods sections. Failure to do so introduces unmeasurable bias into connectivity results.
This is a research methods quality standard, not a clinical recommendation.

---

### Step 4: Managing Bad Channels from the Database Explorer

**Clinical relevance:** Multi-session SEEG recordings — common in clinical practice where
patients are monitored for 7-14 days to capture multiple spontaneous seizures — present a
specific challenge: a contact may be functional during some recording sessions and fail during
others. Batch marking of bad channels across all sessions (using the folder-level database
operations described in this tutorial step) can inadvertently exclude data from sessions where
the contact was recording valid signals.

[EXPERT NOTE: In research practice, the recommended approach for multi-session SEEG datasets
is to document bad channel status per session, not per subject. A summary table in the research
database (contact ID, session date, failure status, rationale for exclusion) is good research
practice that enables reproducibility and audit.]

For group-level epilepsy connectivity studies comparing DRE patients to controls or to seizure-
free post-surgical patients, consistent bad channel handling across all subjects is a prerequisite
for valid group inference. Between-subject heterogeneity in excluded contacts introduces
systematic bias into group connectivity matrices that may be difficult to detect post-hoc.

**Pre-surgical evaluation phase:** Research data management — applies to both Phase I and
Phase II data in multi-session longitudinal research studies.

**Syndrome-specific notes:** Not syndrome-specific at this step, but the clinical stakes are
highest in MRI-negative epilepsy where SEEG is the sole source of SOZ evidence and every
contact carries diagnostic weight.

**Drug resistance context:** Not directly applicable at this step.

---

### Step 5: Bad Channels During Epoching and Averaging

**Clinical relevance:** In epilepsy EEG research using stimulus paradigms (e.g., evoked
potentials, auditory or visual event-related potentials used in cognitive profiling of DRE
patients, or cortico-cortical evoked potentials — CCEPs — elicited by direct electrical
stimulation of SEEG contacts), the trial-level propagation of bad channel status described
in this step has specific implications:

- Cortico-cortical evoked potential (CCEP) studies use single-pulse electrical stimulation
  through one SEEG contact and record responses across all others. If the stimulated contact
  is flagged as bad, its stimulation artifact may or may not be correctly handled depending
  on pipeline implementation. [UNCERTAIN: Brainstorm-specific CCEP pipeline handling of bad
  stimulation contacts is not described in this tutorial.]
- Cognitive ERP studies in DRE patients used to assess language lateralization or memory
  function may have variable bad channel rates across trials due to interictal spiking
  contaminating individual trials. The variable-N averaging described in this step handles
  this gracefully, but the analyst must verify that N_effective per channel does not fall
  below a threshold that renders the average statistically unreliable.

[EXPERT NOTE: A commonly applied minimum in EEG averaging is N >= 30 trials per condition
per channel for adequate signal-to-noise ratio in ERPs, though this varies by paradigm.
[CITATION NEEDED: general ERP methods reference]. Channels where bad channel marking has
reduced N_effective below this threshold should be treated with caution or excluded from
final analysis.]

**Pre-surgical evaluation phase:** Phase I (scalp EEG evoked responses) and Phase II (SEEG
direct stimulation / CCEP studies).

**Syndrome-specific notes:** IED contamination of individual trials is particularly common
in patients with high IED rates, including those with temporal lobe epilepsy, FCD, and
generalized epilepsies. Higher IED burden leads to more variable N_effective per channel
across the epoch set.

**Drug resistance context:** Research on cognitive impairment associated with DRE uses ERP
paradigms where these averaging considerations are directly applicable. Any published bad
channel rate should be reported in methods. [CITATION NEEDED: cognitive ERP studies in DRE]

---

### Step 6: Bad Channel Storage on the Hard Drive

**Clinical relevance:** The ChannelFlag field structure described in this step enables two
research practices with direct clinical research relevance:

1. Scripted audit pipelines: Large multi-site epilepsy research consortia (e.g., studies
   contributing to the HBP epilepsy dataset or similar multi-center SEEG repositories)
   require automated quality control pipelines. Reading ChannelFlag fields programmatically
   across all files enables automated generation of data quality reports — a prerequisite for
   reproducible, publishable connectivity research.

2. Reproducibility and methods reporting: The ChannelFlag field provides a machine-readable
   record of every excluded contact. A research pipeline that logs the ChannelFlag values for
   all subjects at the time of analysis produces an auditable record that can be reported in
   the methods section of a publication ("N contacts excluded per subject, range X-Y, reasons:
   hardware failure N=Z, pathological signal retained N=W").

[EXPERT NOTE: The distinction in this step between raw data files (requiring updates to both
mat.ChannelFlag and mat.F.channelflag) and epoch files (requiring only mat.ChannelFlag) is a
software implementation detail, but mishandling it in a scripting pipeline can silently produce
incorrect bad channel status that is never visible in the GUI — a subtle data integrity risk
in automated large-scale research workflows.]

**Pre-surgical evaluation phase:** Research data infrastructure — applies across Phase I and
Phase II.

**Syndrome-specific notes:** Not syndrome-specific. The data integrity risk described above
is universal across epilepsy research pipelines.

**Drug resistance context:** Scripted quality control pipelines are especially important in
DRE research where large cohorts are needed to achieve statistical power for biomarker
discovery. Data quality documentation is a prerequisite for peer review in this field.

---

## SEEG Electrode Failure Patterns Post-Implantation: Clinical Context

[EXPERT NOTE: The following section describes SEEG-specific hardware failure patterns not
covered in the Brainstorm tutorial, provided as essential clinical context for researchers
applying this tutorial to SEEG data.]

SEEG electrodes are implanted semi-rigidly through small burr holes under stereotactic
guidance. Post-implantation electrode failure can occur through several mechanisms:

**Immediate failures (within 24-48 hours of implantation):**
- Microhemorrhage along the electrode trajectory causing impedance changes
- Air along the electrode shaft producing capacitive coupling artifacts
- Suboptimal brain contact at the electrode tip if the target anatomy shifted slightly
- Lead fracture during insertion (rare with modern electrodes)

**Delayed failures (during the monitoring period):**
- Progressive impedance increase due to gliotic response around contacts
- Patient movement causing micromotion at the skull entry point
- Connector corrosion or mechanical stress at the head connector
- Fluid ingress into connector assemblies during extended monitoring (7-14 days)

**Pattern recognition for SEEG bad contacts:**
- Contacts with very high impedance typically show flat or near-flat signals
- Contacts with open-circuit failure show rail-to-rail noise (signal at amplifier limits)
- Contacts with intermittent connectivity show burst-type artifacts that can mimic
  ictal discharges — one of the most dangerous failure modes for clinical misinterpretation
- Reference electrode failure causes all contacts to appear simultaneously noisy
  (system-level problem, not individual contact failure)

[UNCERTAIN: Published rates of SEEG contact failure requiring exclusion vary by center,
electrode brand, and monitoring duration. Typical exclusion rates of 2-8% of contacts per
patient have been reported informally, but systematic published data are limited.]
[CITATION NEEDED: systematic study of SEEG electrode failure rates and failure mode
characterization]

The distinction between an intermittently failing contact (burst-type artifact) and a contact
recording genuine ictal activity is one of the most demanding interpretive challenges in SEEG
data review. Both appear as sudden-onset high-amplitude events. Criteria that favor artifact
include: signal reaching amplifier saturation, instantaneous onset without physiological
build-up, absence of after-discharge or evolution in frequency, simultaneous occurrence in
physically distant contacts suggesting a common-mode artifact, and absence of clinical
correlate. These criteria are applied by the clinical epileptologist reviewing the monitoring,
not by automated software.

---

## The Critical Risk: Excluding Pathological Channels vs. Broken Channels

This is the central clinical tension in applying Tutorial 11 to SEEG epilepsy research.

**Why the risk is serious:** If a contact recording pathological activity (IEDs, HFOs, ictal
onset) is incorrectly marked as bad and excluded:

- Connectivity analyses will show a hole in the network graph at the location of the excluded
  contact
- The node corresponding to the SOZ may be absent from the connectivity matrix
- Any inference about which brain region is the hub of the epileptogenic network will be
  systematically biased
- If the research results influence future implantation strategies or are used to train
  machine learning models, the bias propagates into those downstream applications

**Why the opposite risk also exists:** If a genuinely broken contact is retained and its
artifactual signal is included in connectivity analysis:

- The connectivity matrix will contain spurious edges between the broken contact and all
  other contacts that happen to share the artifact's spectral characteristics
- These spurious edges may appear to implicate brain regions in the epileptogenic network
  that have no actual pathological role
- Source estimation using the broken contact will produce spurious source activations

**Research recommendation:** In SEEG connectivity research publications, methods sections
should explicitly state:
1. Criteria used to distinguish hardware-failure bad contacts from pathological-signal contacts
2. Number and anatomical location of contacts excluded per subject
3. Whether the SOZ contacts, as defined by the clinical SEEG team, were retained or excluded
4. Whether a clinical epileptologist reviewed the bad channel decisions independently of the
   signal processing analyst

[EXPERT NOTE: The involvement of a clinical epileptologist in bad channel review for SEEG
research datasets is a quality standard that strengthens research validity but is not
universally practiced. Centers vary in their approach.]

---

## Clinical Documentation of Excluded Channels in Research Reports

In published SEEG research, bad channel reporting practices vary widely. Recommended minimum
reporting standards (reflecting good research practice, not a regulatory requirement) include:

- **Subject-level summary:** Mean and range of excluded contacts per subject as a percentage
  of total implanted contacts
- **Anatomical summary:** Whether any excluded contacts were within the clinically defined
  seizure onset zone, irritative zone, or eloquent cortex mapping targets
- **Exclusion rationale:** Explicit categorization of each excluded contact (hardware failure,
  stimulation artifact, reference failure, other)
- **Software field:** Report that ChannelFlag = -1 was used in Brainstorm (or equivalent
  in other software) to exclude contacts, and that raw data was preserved (not deleted)
- **Reproducibility:** Confirmation that bad channel lists are archived and available with
  the dataset

[CITATION NEEDED: published SEEG data sharing and reporting standards — e.g., any BIDS-iEEG
reporting guideline reference]

[EXPERT NOTE: The BIDS (Brain Imaging Data Structure) iEEG extension includes provisions for
documenting electrode status, which provides a community standard for this type of reporting.
Brainstorm's ChannelFlag data should be exported to BIDS-compatible channels.tsv format for
shared datasets.]

---

## Surgery Outcome Evidence Base

Bad channel identification does not directly predict surgery outcomes and is not a biomarker
in itself. However, the quality of bad channel management affects the validity of connectivity
analyses that are being studied as potential outcome biomarkers.

Research suggests that pre-surgical SEEG connectivity patterns may be associated with post-
surgical outcomes in focal epilepsy, but this remains investigational:

[CITATION NEEDED: Proix et al. or similar — SEEG-based network models and surgery outcome]
[CITATION NEEDED: meta-analysis of connectivity biomarkers in pre-surgical epilepsy evaluation]

**RESEARCH AND EDUCATION ONLY.** No connectivity analysis derived from SEEG data has been
validated as a clinical predictor of surgery outcome for individual patients. Results from
published research vary by center, patient selection, epilepsy syndrome, and surgical technique.
Seizure freedom (Engel Class I, defined as completely seizure free or non-disabling auras only;
or ILAE Outcome Scale 1, defined as completely seizure free) is the target endpoint in
published outcome studies, but achieving seizure freedom does not constitute cure — epilepsy
treatment is a lifelong process requiring ongoing clinical management.

---

## Drug Resistance Research Context

The ILAE 2010 definition of drug-resistant epilepsy (DRE) is: "Failure of adequate trials of
two tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy
or in combination) to achieve sustained seizure freedom." [CITATION NEEDED: Kwan et al. 2010,
Lancet Neurology]

Approximately 30% of people with epilepsy develop DRE. [CITATION NEEDED: Kwan et al. 2010]
SEEG is commonly used in pre-surgical evaluation of DRE patients who have failed Phase I
non-invasive evaluation or who have discordant non-invasive findings.

Research on SEEG-derived connectivity biomarkers for DRE is investigational. Bad channel
management quality directly affects the validity of any such biomarker derivation. This is
explicitly a research context — no SEEG connectivity metric is currently used clinically to
classify or diagnose drug resistance.

---

## Ethics Note

Several ethical considerations are relevant to bad channel identification in epilepsy SEEG
research:

**Patient data integrity:** The decision to exclude a SEEG contact as bad affects what
conclusions can be drawn from that patient's data. Given that SEEG implantation carries a
small but real procedural risk (estimated hemorrhage rate ~1-2% per electrode [CITATION
NEEDED]), patients accept that risk in exchange for clinical benefit. Excluding contacts that
are providing valid data reduces the clinical and research return on that risk without the
patient's knowledge or consent.

**Clinical-research concordance:** If the research analysis excludes contacts that the
clinical team used to localize the SOZ, the research results may be discordant with the
clinical interpretation. This discordance should be clearly documented and should not be
used to second-guess the clinical team's interpretation without formal multidisciplinary
review.

**Automation and accountability:** Automated bad channel detection (discussed in Tutorial 12)
applied without expert review to SEEG data carries the risk of systematic exclusion of
pathological contacts. Research pipelines that use automated methods must include a human
review step by a qualified electrophysiologist or epileptologist, and this review step must
be documented in publications.

**Data sharing:** If SEEG research datasets are shared (e.g., via OpenNeuro or similar
repositories), the bad channel lists must be shared with the data. Sharing data without bad
channel documentation makes the data difficult to re-analyze correctly and may lead other
researchers to incorrect conclusions.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
**Drug resistance and surgery outcome biomarkers derived from SEEG connectivity are investigational and not in clinical use.**
