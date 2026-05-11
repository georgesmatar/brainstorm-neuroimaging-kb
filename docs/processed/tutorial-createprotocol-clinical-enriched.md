---
agent: epilepsy-clinician
source_tutorial: createprotocol
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 1 — Create a New Protocol

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Nothing in this document constitutes clinical advice or a clinical recommendation.**
**All references to epilepsy surgery, drug resistance, and outcome statistics are provided
for research and educational context only. Consult a qualified multidisciplinary epilepsy
team for all clinical decisions.**

---

## Clinical Motivation

Brainstorm Tutorial 1 is a software configuration tutorial with no data analysis content.
However, the decisions made at this stage — how to name a protocol, how to group subjects,
how to configure channel files, and how to manage backups — establish the entire data
architecture for what may become a large and long-running epilepsy research project.

In the context of pre-surgical epilepsy research, a single Brainstorm protocol may eventually
contain dozens of patients, each with multiple recording modalities: scalp EEG (long-term
monitoring), SEEG recordings from 10-18 depth electrodes (each with 8-18 contacts),
post-implantation CT for electrode localization, individual T1 MRI with cortical surface
reconstruction, and multiple recording sessions (pre-surgical, intraoperative, post-surgical
follow-up). Getting the organizational structure right at the outset is not merely a software
housekeeping task — it is a prerequisite for reproducible, shareable, and auditable research.

In drug-resistant epilepsy (DRE) research — defined by the ILAE 2010 criteria as failure of
adequate trials of two tolerated, appropriately chosen antiseizure drug schedules to achieve
sustained seizure freedom [CITATION NEEDED: Kwan et al., 2010, Lancet Neurology] — the
investigational pipeline typically involves large multi-patient cohorts, often recruited across
multiple centers, with the goal of identifying electrophysiological biomarkers of epileptogenic
network topology. None of these biomarkers are currently validated for clinical use; all should
be described as investigational. The Brainstorm protocol structure is where this research
infrastructure begins.

**Where this fits in the pre-surgical evaluation workflow:**
This tutorial is upstream of all evaluation phases. It is a prerequisite for Phase I
(non-invasive: scalp EEG, MRI, FDG-PET, neuropsychological testing) and Phase II
(invasive: SEEG or ECoG) data analysis in Brainstorm. No clinical data analysis can begin
until a coherent, well-organized protocol is in place.

---

## Step-by-Step Clinical Notes

### Step 1: Set Up Brainstorm Directory Structure

**Clinical relevance:**
In epilepsy research, the separation of the program directory (brainstorm3), the database
directory (brainstorm_db), and the user preferences directory (.brainstorm) has a direct
parallel to Good Clinical Practice (GCP) and Good Research Practice principles: source data
must be kept separate from analysis software and from user-specific configuration. This
separation protects the integrity of raw recordings — particularly critical when working with
de-identified SEEG data from patients who have undergone Phase II invasive evaluation.

Placing original raw EDF, CTF, or BrainVision recordings outside brainstorm_db, and only
importing copies or links into the database, means the original clinical recordings remain
untouched — a requirement for any research that may eventually support regulatory submission
or peer review.

**Pre-surgical evaluation phase:** Not applicable — foundational infrastructure step.

**Syndrome-specific notes:**
For SEEG-based studies of temporal lobe epilepsy (TLE) or frontal lobe epilepsy (FLE), raw
recordings from Phase II monitoring may be very large (weeks of continuous intracranial EEG
across 100-200 channels). The directory structure must account for this volume from the outset.
For focal cortical dysplasia (FCD) studies, which often involve MRI-negative patients requiring
the most comprehensive pre-surgical workup, keeping anatomy files (FreeSurfer outputs) and
functional recordings clearly separated is especially important because the FCD lesion
localization workflow depends on precise co-registration between these two data streams.

**Drug resistance context:** Not directly applicable at this step, but the structural decision
made here determines whether a future multi-patient DRE cohort analysis will be tractable.
[EXPERT NOTE: In published SEEG connectivity studies of DRE (e.g., using graph-theoretic
metrics or high-frequency oscillation detection), reproducibility has been limited partly by
poor data organization practices; a rigorous Brainstorm protocol structure directly mitigates
this risk.]

---

### Step 2: Start Brainstorm and Accept License

**Clinical relevance:**
The license acceptance step is a minor procedural note in the tutorial, but it carries a
non-trivial implication for research use: Brainstorm is licensed for research and educational
purposes. Researchers using Brainstorm in studies that will inform clinical care — even
indirectly — should be aware of the distinction between research use and clinical decision
support. Brainstorm is not FDA-cleared or CE-marked as a clinical decision support tool.

[EXPERT NOTE: Some academic medical centers have specific policies about the use of
research-grade software in clinical workflows. Researchers embedding Brainstorm analysis into
a pre-surgical evaluation pipeline should consult their institutional review board (IRB) and
relevant regulatory guidance.]

**Pre-surgical evaluation phase:** Not applicable — software initialization.

**Syndrome-specific notes:** Not syndrome-specific at this step.

**Drug resistance context:** Not applicable at this step.

---

### Step 3: Create a New Protocol

**Clinical relevance:**
This is the most consequential step in the tutorial from a research design perspective.
The two protocol-level decisions — default anatomy and default channel file policy — have
direct implications for SEEG-based epilepsy research.

**Anatomy decision (individual vs. template):**
For any study involving source reconstruction — localizing interictal epileptiform discharge
(IED) generators from scalp EEG, or confirming that SEEG contacts recorded at specific MNI
coordinates correspond to hypothesized epileptogenic structures — individual MRI anatomy is
essential. The ICBM152 template (default anatomy) is useful only for group-level
neuroimaging studies where individual MRI is not available, or for purely sensor-level
analyses. In the context of SEEG Phase II evaluation, every patient will have an individual
T1 MRI (for electrode planning) and post-implantation CT (for electrode localization); using
the template anatomy would be clinically inappropriate and scientifically invalid for
patient-level analysis.

[EXPERT NOTE: For SEEG electrode localization, the typical workflow in clinical research
centers is: T1 MRI pre-implantation + post-implantation CT, co-registered using tools such
as FieldTrip, Brainstorm, or iEEG.org pipelines, then projected onto individual cortical
surfaces. This workflow depends entirely on the individual anatomy being correctly configured
in the protocol.]

**Channel file decision (per-run vs. per-subject vs. global):**
For SEEG recordings, the per-run channel file policy is the most appropriate choice in most
research scenarios. SEEG electrode configurations are patient-specific; no two patients share
the same implantation schema. Even within a single patient, different recording sessions may
use different contact references or different amplifier configurations. A per-run channel file
ensures that each recording's unique spatial configuration is preserved and correctly linked
to source reconstruction.

For scalp EEG studies using standard 10-20 electrode placement, the per-subject channel file
may be acceptable if electrode positions are stable across recording sessions — but even here,
the per-run default is safer if impedance or electrode position changes between sessions are
possible.

[UNCERTAIN: The tutorial does not explicitly discuss SEEG-specific channel file organization
(e.g., depth electrode grouping by shaft label). Advanced SEEG channel file configuration may
require manual editing or scripting beyond the GUI workflow described here.]

**Pre-surgical evaluation phase:** Phase I and Phase II — protocol-level settings determine
how all subsequent analysis is structured.

**Syndrome-specific notes:**
- TLE: Individual anatomy with hippocampal segmentation is essential for correlating SEEG
  contacts with hippocampal sclerosis visible on MRI. Template anatomy is insufficient.
- FLE: Frontal lobe FCD lesions may be subtle or MRI-negative; source reconstruction
  accuracy depends critically on individual anatomy.
- Hemispheric epilepsy (Rasmussen, porencephaly): One hemisphere may have severely abnormal
  anatomy; ICBM152 template is contraindicated for individual-level analysis in these cases.
- FCD (MRI-negative): These patients require the most precise electrode-to-anatomy
  co-registration; individual anatomy is mandatory.

**Drug resistance context:** [RESEARCH CONTEXT ONLY] Multi-patient DRE cohort studies
comparing network topology across patients (e.g., graph-theoretic analysis of SEEG
functional connectivity) require a consistent protocol-level anatomy decision. If some
patients are analyzed with individual anatomy and others with the template, cross-patient
comparisons are methodologically compromised. This is an investigational research design
consideration, not a clinical recommendation.

---

### Step 4: Configure Backup Strategy

**Clinical relevance:**
In a research setting involving de-identified patient data from Phase II SEEG implantation,
data loss is not merely an inconvenience — it may be irrecoverable. SEEG recordings are
acquired during a clinical procedure that cannot be repeated. The intracranial electrode
placement represents significant risk and cost to the patient (reported complication rates
for SEEG: hemorrhage ~1%, infection ~1-2% [CITATION NEEDED: Cardinale et al., 2013,
Epilepsia; Mullin et al., 2016, Epilepsia]). Losing the processed analysis database means
losing the computational work built on data that came at a real patient cost.

Brainstorm has no undo function. All processed data exists only in the brainstorm_db
directory. A rigorous backup strategy — daily incremental backup, weekly full backup, with
off-site or cloud redundancy — should be treated as a non-negotiable research infrastructure
requirement, not an optional convenience.

[EXPERT NOTE: For studies involving patient-identifiable data (even de-identified per HIPAA
Safe Harbor, which retains some re-identification risk for rare epilepsy syndromes), backup
storage must comply with institutional data governance policies. Consult your institution's
research IT security team before implementing cloud backup of neuroimaging data.]

**Pre-surgical evaluation phase:** Not applicable — data safety infrastructure.

**Syndrome-specific notes:** Especially important for rare syndromes (Rasmussen encephalitis,
tuberous sclerosis complex, hypothalamic hamartoma) where multi-year datasets from small
cohorts are irreplaceable.

**Drug resistance context:** Long-running DRE biomarker studies may span multiple years
and multiple software versions. Backup strategy must include version-controlled snapshots
of the brainstorm_db at key analysis milestones.

---

### Step 5: Configure Temporary Folder

**Clinical relevance:**
SEEG datasets from Phase II monitoring are large. A single patient's continuous intracranial
EEG recording over a 1-2 week monitoring period, across 150-200 channels at 1000-2000 Hz
sampling rate, may occupy 50-200 GB of raw storage. Intermediate processing files (epoched
seizure clips, artifact-rejected segments, source-reconstructed time series) can expand this
further. The default temporary folder in the user's home directory may be subject to
institutional disk quotas that are far too small for this scale of data.

Redirecting the temporary folder to a high-capacity local or network drive with sufficient
space is a practical necessity for any serious SEEG analysis pipeline, not merely an
optimization.

**Pre-surgical evaluation phase:** Relevant to both Phase I (long-term scalp EEG) and
Phase II (intracranial SEEG) data processing.

**Syndrome-specific notes:**
- FLE: Nocturnal hypermotor seizures in FLE often require overnight recordings; long-duration
  recording files stress the tmp directory during import.
- Hemispheric epilepsy: High-density EEG or ECoG recordings from large grids are especially
  large; temporary folder sizing is critical.

**Drug resistance context:** Not directly applicable, but large DRE cohort studies with
many patients processed in batch will repeatedly stress the tmp folder during automated
pipelines. [EXPERT NOTE: Batch processing of DRE cohorts in Brainstorm scripting mode
(Tutorial 28) is where tmp folder management becomes most critical.]

---

### Step 6: Move or Export a Protocol

**Clinical relevance:**
Multi-site epilepsy research consortia — which are increasingly common for DRE biomarker
studies, where single-center cohorts are too small to achieve statistical power — require
data sharing between institutions. Brainstorm's protocol export/import workflow is the
mechanism by which a pre-processed, de-identified dataset can be shared.

However, the zip export approach has a documented size limitation (a few GB) that is
incompatible with large SEEG databases. For multi-center studies, the folder copy approach
(manual copy of brainstorm_db + File > Load protocol > Load from folder) is more practical.

[EXPERT NOTE: For formal multi-site research collaborations, protocol export should be
accompanied by a data use agreement (DUA), a de-identification certification (HIPAA Safe
Harbor or Expert Determination), and documentation of the Brainstorm version and parameter
settings used — all required for reproducible research and for any future regulatory or
peer-review audit trail.]

**Data sharing for SEEG research:**
The Brain Initiative and NIMH have funded several SEEG data sharing repositories (e.g.,
OpenNeuro, IEEG.org). Brainstorm protocols exported in a structured, well-documented format
are more readily convertable to BIDS-iEEG format for public deposition.
[CONTENT GAP: No guidance in Tutorial 1 on how to organize a Brainstorm protocol to
facilitate downstream BIDS-iEEG export. This gap is significant for open science compliance.]

**Pre-surgical evaluation phase:** Relevant to all phases when data is shared across sites.

**Syndrome-specific notes:** Multi-center collaboration is especially important for rare
syndromes (e.g., Rasmussen encephalitis, tuberous sclerosis complex, FIRES — Febrile
Infection-Related Epilepsy Syndrome) where no single center has sufficient cases for
powered statistical analysis.

**Drug resistance context:** [RESEARCH CONTEXT ONLY] Investigational DRE biomarker studies
using SEEG connectivity metrics require large, well-characterized cohorts. Protocol portability
directly enables the multi-center recruitment that makes such studies feasible. This remains
entirely in the research domain; no biomarker derived from such studies is currently validated
for clinical classification of drug resistance.

---

## Multi-Patient Study Design Considerations for Epilepsy Research

Beyond the six tutorial steps, the protocol creation decision has additional implications for
multi-patient SEEG study design that are not explicitly addressed in the tutorial:

**One protocol per study vs. one protocol per patient:**
[UNCERTAIN: The tutorial does not provide guidance on this design choice.]
In practice, epilepsy researchers use different approaches:
- One protocol per patient: Cleanest for clinical research where each patient is an
  independent unit; simplifies per-patient backup and data transfer; but makes cross-patient
  group analysis more cumbersome (requires loading multiple protocols or exporting to a
  combined analysis protocol).
- One protocol per study cohort: Enables direct cross-patient comparison within Brainstorm
  (averaging, statistics, connectivity group analysis); but the database grows large and any
  corruption affects the entire cohort.
- Hybrid: Individual per-patient protocols for raw data; a separate group protocol for
  aggregated processed data.

[EXPERT NOTE: There is no universally accepted standard for Brainstorm protocol organization
in SEEG research. The choice depends on study scale, computational infrastructure, and
whether the primary analysis is patient-level or group-level. Centers with large epilepsy
surgery programs often develop institution-specific conventions.]

**Naming conventions:**
[CONTENT GAP: No guidance in Tutorial 1 on protocol or subject naming conventions.]
For multi-site studies, a standardized naming convention (e.g., SITE-PATIENTID-YEAR or
BIDS-style sub-XXX) is essential for traceability. Patient identifiers in protocol or subject
names must be anonymized per applicable data protection regulations (HIPAA in the US,
GDPR in the EU).

**Session organization within a subject:**
SEEG monitoring may span multiple recording sessions over 1-2 weeks: baseline interictal
periods, spontaneous seizures, stimulation sessions (for functional mapping), and post-ictal
periods. Each session corresponds to a Brainstorm sub-folder. A clear, consistent sub-folder
naming convention (e.g., DAY1_BASELINE, SEIZURE_001, STIM_MOTOR) supports both within-patient
analysis and cross-patient harmonization.

---

## Surgery Outcome Evidence Base

Tutorial 1 does not address surgery outcomes directly. The protocol and data organization
infrastructure created in this tutorial is, however, a prerequisite for any computational
analysis that might eventually inform outcome research.

For reference, the outcome scales used in published epilepsy surgery research are:

**Engel Classification:**
- Class I: Seizure freedom (Ia: completely free; Ib: non-disabling simple partial seizures only)
- Class II: Worthwhile improvement (>90% reduction)
- Class III: Worthwhile improvement doubtful (50-90% reduction)
- Class IV: No worthwhile improvement (<50% reduction or worse)

**ILAE Outcome Scale:**
- 1: Completely seizure free, no auras
- 2: Only auras, no other seizures; or 1-3 seizure days per year
- 3: >=50% reduction in seizure days
- 4: <50% reduction to 100% increase in seizure days
- 5: >100% increase in seizure days
- 6: Death related to epilepsy

Published outcome benchmarks (for research context only; individual results vary by center,
patient selection, syndrome, and technique):
- Temporal lobe surgery with unilateral hippocampal sclerosis: approximately 60-70% Class I
  (Engel) at 1 year. [CITATION NEEDED: Wiebe et al., 2001, NEJM; Engel et al., 2012, JAMA]
- Neocortical focal epilepsy with visible lesion: approximately 50-55% Class I.
  [CITATION NEEDED: meta-analyses, e.g., Englot et al., 2012]
- MRI-negative neocortical epilepsy: lower Class I rates, approximately 30-40%.
  [CITATION NEEDED: topic — MRI-negative surgery outcomes]

**RESEARCH CONTEXT ONLY. Outcome statistics are from published research series and vary
substantially across centers and patient populations. Seizure freedom after surgery does not
mean cure; epilepsy management is a lifelong process, and antiseizure medications are
typically continued for at least 2 years post-operatively in seizure-free patients.**

---

## Drug Resistance Research Context

The ILAE 2010 definition of drug-resistant epilepsy (DRE) — failure of adequate trials of
two tolerated, appropriately chosen and used antiseizure drug schedules (whether as
monotherapy or in combination) to achieve sustained seizure freedom [CITATION NEEDED:
Kwan et al., 2010, Lancet Neurology] — applies to approximately 30% of people with epilepsy.

Research using Brainstorm connectivity analysis to investigate DRE biomarkers (e.g., network
topology differences between drug-responsive and drug-resistant patients, high-frequency
oscillation burden, ictal propagation patterns) is an active area. All such research is
investigational. No SEEG connectivity metric, network measure, or Brainstorm-derived
feature is currently validated as a clinical biomarker of drug resistance. Researchers
using Brainstorm for DRE studies must clearly label their outputs as investigational and
must not use them to guide clinical drug management decisions.

The protocol organization established in Tutorial 1 determines whether a DRE research
cohort is analyzable at scale. A poorly organized protocol, with inconsistent subject naming,
mixed anatomy configurations, or undocumented channel file decisions, will undermine the
reproducibility of any DRE biomarker findings.

---

## Ethics Note

**De-identification:**
SEEG recordings imported into a Brainstorm protocol should be de-identified prior to import,
in compliance with applicable regulations (HIPAA, GDPR, institutional policy). The Brainstorm
subject name field should never contain a patient's real name, date of birth, or medical
record number. Consider using a coded study ID system with a separate, access-controlled
linkage file maintained outside brainstorm_db.

**Informed consent:**
Research use of SEEG recordings — even de-identified — typically requires IRB approval and
patient informed consent for research use distinct from clinical care. The fact that SEEG
was clinically indicated does not automatically authorize research use of the recordings.

**Data minimization:**
Only import into the Brainstorm protocol the data necessary for the specific research
question. Retaining complete raw clinical recordings beyond what is scientifically necessary
increases both storage burden and privacy risk.

**Transparency about research vs. clinical use:**
Brainstorm is a research tool. Any analysis conducted in Brainstorm should be clearly labeled
as research output, not clinical output, in any publication, presentation, or communication
to patients or referring clinicians. The fact that an analysis was performed on clinical data
does not make its output a clinical recommendation.

[EXPERT NOTE: Several published guidelines address the ethics of using intracranial EEG
data for research, including the International League Against Epilepsy (ILAE) Task Force
reports on SEEG and the IEEE Standards Association working groups on neural data sharing.
Researchers are encouraged to consult these resources when designing SEEG research protocols.]

---

## Content Gaps Identified

[CONTENT GAP: No explicit instructions in Tutorial 1 on how to handle BIDS-format datasets
at the protocol level. BIDS-iEEG is an increasingly required format for data publication;
Brainstorm researchers should be aware that protocol organization decisions may affect
downstream BIDS export.]

[CONTENT GAP: No guidance on recommended protocol naming conventions for multi-session
epilepsy studies or multi-site research consortia.]

[CONTENT GAP: No discussion of how to organize a protocol for a mixed-modality epilepsy
study (e.g., subjects with both scalp EEG and SEEG recordings in different sessions).]

[CONTENT GAP: No guidance on regulatory or ethical requirements for storing de-identified
patient neuroimaging data in a Brainstorm database.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary substantially.**
**Drug resistance biomarker research using Brainstorm is investigational and not validated
for clinical use.**

---

CLINICAL ENRICHMENT: docs/processed/tutorial-createprotocol-clinical-enriched.md
