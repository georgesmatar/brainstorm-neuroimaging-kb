---
agent: epilepsy-clinician
source_tutorial: scripting
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 28 — Scripting

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**

---

## Clinical Motivation

Epilepsy surgery research has an unavoidable tension: the clinical questions that matter most —
who will become seizure-free, which network features distinguish drug-resistant from drug-responsive
patients, how should SEEG implantation be guided — require large, well-characterized patient cohorts
to produce statistically meaningful answers. Yet the neurophysiological signal processing pipelines
needed to address those questions are lengthy, multi-step, and easy to apply inconsistently when
operated manually through a graphical interface.

Brainstorm scripting resolves that tension. By encoding an entire analysis pipeline as a reproducible
MATLAB script, a research group can apply an identical sequence of preprocessing, source estimation,
connectivity computation, and statistical testing to every patient in a cohort, automatically and
without operator-to-operator variability. This is the computational foundation on which epilepsy
network biomarker research is built.

Within the pre-surgical evaluation workflow, scripting does not replace clinical judgment. The
multidisciplinary epilepsy team — epileptologists, neurosurgeons, neuropsychologists, and
neuroradiologists — still makes every consequential decision. What scripting enables is that the
quantitative evidence presented to that team is derived from a pipeline that is transparent,
documented, and replicable. This matters both for the integrity of clinical research and for the
long-term goal of translating research methods toward investigational tools that can complement
the clinical evaluation.

This tutorial is the culminating technical step of the entire Brainstorm series. Researchers who
reach Tutorial 28 are positioned to operationalize everything learned in Tutorials 1-27 at cohort
scale.

---

## Step-by-Step Clinical Notes

### Step 1: Start Brainstorm in Appropriate Mode

**Clinical relevance:** A typical multi-center epilepsy research cohort — such as a study examining
functional connectivity as a putative biomarker of drug-resistant epilepsy (DRE) — may involve
50-200 patients, each contributing hours of interictal SEEG or scalp EEG recordings across multiple
sessions. Processing this volume interactively through the Brainstorm GUI is not realistic. Headless
server mode (`brainstorm server`) and compiled Brainstorm with MATLAB Runtime allow the identical
pipeline to run on high-performance computing (HPC) clusters overnight or over a weekend, freeing
investigators to focus on clinical interpretation rather than data management.

**Pre-surgical evaluation phase:** Research infrastructure only. Scripted pipelines feed research
outputs that may inform Phase I or Phase II evaluation decisions, but the computational infrastructure
itself sits outside the clinical pathway.

**Syndrome-specific notes:** Cohort-scale scripting is particularly valuable in the following settings:

- MRI-negative focal epilepsy (MRE): these patients have the most complex and ambiguous pre-surgical
  workup; quantitative network analysis from large scripted pipelines may eventually provide
  complementary investigational evidence. [CITATION NEEDED: MRI-negative epilepsy outcome literature]
- Focal Cortical Dysplasia (FCD): FCD lesions can be subtle and heterogeneous; automated scripted
  analysis of large FCD cohorts supports systematic investigation of network signatures.
  [CITATION NEEDED: FCD connectivity research]
- Temporal Lobe Epilepsy (TLE) with hippocampal sclerosis: the largest and best-studied surgical
  cohort; most published connectivity biomarker research derives from TLE, making it the natural
  test case for a scripted pipeline.

**Drug resistance context:** Research on computational biomarkers of DRE relies entirely on large
cohorts analyzed with reproducible pipelines. Under the ILAE 2010 definition, drug-resistant
epilepsy is defined as "failure of adequate trials of two tolerated, appropriately chosen and used
antiseizure drug schedules (whether as monotherapy or in combination) to achieve sustained seizure
freedom" (Kwan et al., 2010, New England Journal of Medicine). Approximately 30% of people with
epilepsy meet this definition. Identifying who will become drug-resistant before it is clinically
apparent is an active area of investigational research — scripted pipelines are the computational
prerequisite. All such research is investigational and not in clinical use.

---

### Step 2: Generate Script Template from Process Pipeline

**Clinical relevance:** Before scripting a pipeline for a full cohort, researchers should validate
every analysis step on a representative single patient using the Brainstorm GUI. The pipeline
editor (Tutorial 9) serves as the validation environment. Once the pipeline produces clinically
plausible output on that reference case — correct seizure onset zone localization, plausible source
estimates, connectivity patterns consistent with known anatomy — the researcher uses "Generate .m
script" to capture the exact parameter configuration. This approach ensures that the automated
pipeline is not merely convenient but is verified against expert clinical expectation before scaling.

This step is analogous to a quality control practice in clinical laboratory medicine: a new assay
must be validated on known reference samples before it is used on a full patient batch. The same
principle applies here.

**Pre-surgical evaluation phase:** Research validation step. Must precede any large-scale cohort run.

**Syndrome-specific notes:** For TLE, the reference validation case should ideally be a patient
with clearly lateralized temporal onset, concordant MRI (hippocampal sclerosis), and known good
surgical outcome (Engel Class I at follow-up). See Surgery Outcome Evidence Base below for Engel
classification definitions. A pipeline that produces nonsensical connectivity patterns even on this
"easy" reference case should not be applied to a larger cohort.

**Drug resistance context:** Not directly applicable to this technical step.

---

### Step 3: Understand Script Structure (Header, Body, Footer)

**Clinical relevance:** The mandatory report structure — `bst_report('Start')` in the header,
`bst_report('Save')` and `bst_report('Export')` in the footer — generates an HTML audit trail for
every processing run. In clinical research, this audit trail is essential. If a result is later
questioned (different connectivity values for the same patient at different timepoints, unexpected
outliers, discrepancies between sites in a multi-center study), the HTML report documents exactly
what pipeline was applied, in what order, with what parameters, and on what date.

This is consistent with principles from the Enhancing Neuroimaging Genetics through Meta-Analysis
(ENIGMA) consortium and open-science standards now expected by high-impact journals in epilepsy
research (e.g., Brain, Epilepsia, NeuroImage Clinical). Reproducibility documentation of this kind
is increasingly required for publication and is becoming a de facto standard in computational
epilepsy research. [CITATION NEEDED: ENIGMA epilepsy papers and open-science neuroimaging standards]

**Pre-surgical evaluation phase:** Research infrastructure. Audit trails are essential for any
clinical research pipeline whose outputs might eventually be presented to a multidisciplinary team.

**Syndrome-specific notes:** Multi-center studies — for example, comparing connectivity metrics
across TLE patients from three surgical centers — require especially rigorous audit trails because
data acquisition parameters, SEEG electrode configurations, and preprocessing decisions may differ
subtly between sites. A standardized report structure is the minimum requirement for detecting
site-related confounds after the fact.

**Drug resistance context:** Investigational DRE biomarker research published in peer-reviewed
journals requires reproducible methods sections with sufficient detail for independent replication.
Script-generated HTML reports provide machine-readable documentation of parameters that would
otherwise require lengthy prose in a methods section.

---

### Step 4: Query and Modify the Database

**Clinical relevance:** In a multi-patient epilepsy research database, `bst_get()` is how a script
identifies which patient belongs to which diagnostic group (TLE vs. FLE vs. MRI-negative),
which recording session corresponds to pre-ictal vs. interictal vs. ictal data, and which electrode
contacts are within the seizure onset zone vs. propagation network vs. uninvolved tissue.

These distinctions are clinically critical. Mixing ictal with interictal data, or confusing seizure
onset contacts with propagation contacts, would invalidate connectivity analyses that depend on
precise spatiotemporal labeling. In a correctly structured Brainstorm protocol for an epilepsy
research study, the subject naming convention should encode the clinical metadata (e.g., patient ID,
syndrome, drug resistance status, surgical outcome if known) so that `bst_get('Subject', SubjectName)`
retrieves not just a database record but a clinically characterized entity.

**Pre-surgical evaluation phase:** Research database management — applies to both Phase I
(scalp EEG data) and Phase II (SEEG data) research cohorts.

**Syndrome-specific notes:** SEEG-based studies require particularly careful database organization
because electrode configurations differ across patients (no two SEEG implantations are identical;
this is a defining characteristic of the SEEG approach). [EXPERT NOTE: SEEG strategy varies
significantly by center; no single universal electrode configuration exists.] Scripts must handle
this heterogeneity explicitly — iterating over contacts, verifying anatomical localization of each
electrode, and applying analysis only to contacts within regions of interest.

**Drug resistance context:** For DRE biomarker research, accurate patient labeling within the
database is paramount. The ILAE 2010 DRE definition requires confirmed failure of at least two
appropriate ASM trials; patients who are misclassified as drug-resistant (e.g., due to non-adherence
or inappropriate drug selection rather than true pharmacoresistance) will contaminate the dataset
and produce false biomarker signals. Script-based database queries enforce the patient labeling
that was defined at study design time.

---

### Step 5: Understand File Structure Variables

**Clinical relevance:** In an epilepsy cohort pipeline, the `sFiles` structure returned by each
processing step determines what data flows into the next step. Errors in file structure navigation
— using the wrong `iStudy`, selecting files from the wrong condition, confusing `'raw'` with
`'data'` FileType — can cause a script to silently process the wrong data for a patient. In a
manual GUI workflow, the researcher sees the file being processed; in a scripted batch, errors of
this kind may go unnoticed until downstream results are examined.

This concern is not merely theoretical. Misidentified seizure files or mislabeled electrode
contacts have been cited as sources of error in published SEEG studies, particularly in centers
that process large volumes of data. [CITATION NEEDED: SEEG data quality literature] Rigorous
use of `sFiles.SubjectName`, `sFiles.Condition`, and `sFiles.FileType` as runtime checks (e.g.,
`assert(strcmp(sFiles.SubjectName, expected_subject))`) is a recommended engineering practice
for clinical research scripts.

**Pre-surgical evaluation phase:** Applies at all phases where scripted analysis is used.

**Syndrome-specific notes:** FLE is clinically characterized by rapid seizure propagation and
brief ictal epochs; `sFiles.FileType` verification is especially important when the pipeline
alternates between epoched ictal data (`'data'`) and continuous interictal recordings (`'raw'`),
as is common in FLE analysis.

**Drug resistance context:** Not directly applicable to this technical step.

---

### Step 6: Follow Naming Conventions

**Clinical relevance:** Naming conventions are a human factors issue with direct implications for
research safety. A script that confuses `iSubject` (an index) with `sSubject` (a structure) may
process data from the wrong patient. In a cohort of 100 patients, this error would be difficult
to detect without systematic output review. The Brainstorm convention — `s` for structures,
`i` for indices, `n` for counts — makes such confusions visually apparent during code review.

Code review is increasingly expected in clinical research software pipelines. The European
Medicines Agency (EMA) and FDA have issued guidance on software used in clinical research contexts;
while Brainstorm research scripts do not typically fall under regulated software frameworks, the
underlying principle of documented, reviewable, traceable code applies. [CITATION NEEDED:
regulatory guidance on clinical research software]

**Pre-surgical evaluation phase:** Research code quality — indirect but important.

**Syndrome-specific notes:** Not syndrome-specific.

**Drug resistance context:** Reproducible, clearly written code is a prerequisite for any DRE
biomarker research that aims for independent replication at another center. Code that follows
consistent conventions is far more likely to be correctly re-implemented or validated.

---

### Step 7: Implement Advanced Script Features (Looping, Parallel Processing, QC)

**Clinical relevance:** This step represents the translation of a validated single-patient pipeline
into a cohort-scale research instrument. The specific features most relevant to epilepsy clinical
research are:

**Subject looping:** A for-loop over a patient list — where each patient record includes clinical
metadata (syndrome, drug resistance status, surgical outcome, implantation scheme) — is the engine
of all cohort-level epilepsy connectivity research. Studies reporting connectivity differences
between TLE subtypes, or between drug-resistant and drug-responsive patients, are entirely dependent
on this construct.

**Quality control checks within the loop:** Each iteration should verify that the output sFiles
structure is non-empty (confirming that the process completed without error), that output file types
match expectations, and that any numerical outputs (e.g., connectivity matrix values) fall within
physiologically plausible ranges. This in-loop QC mirrors the quality control step in Phase I
pre-surgical evaluation, where each EEG recording is reviewed for technical quality before clinical
interpretation.

**Email reporting:** `bst_report('Email', ...)` allows the principal investigator or study
coordinator to be notified when an overnight batch completes. In multi-center studies with tight
submission deadlines, automated notification reduces turnaround time and ensures that data quality
issues are identified promptly.

**HPC cluster execution:** Large multi-center epilepsy network studies — for example, the
International Consortium for Health Outcomes Measurement (ICHOM) epilepsy dataset or a federated
analysis across Level 4 epilepsy centers — generate data volumes that are only tractable on HPC
infrastructure. [CITATION NEEDED: multi-center epilepsy computational neuroimaging studies]
Compiled Brainstorm with MATLAB Runtime enables cluster execution without requiring full MATLAB
licenses on each cluster node.

**Pre-surgical evaluation phase:** Research pipeline execution — supports Phase I and Phase II
data analysis at cohort scale.

**Syndrome-specific notes:**

- TLE: The largest surgical cohort globally; multi-center TLE connectivity studies have sufficient
  sample sizes to detect modest effect sizes. Scripted batch analysis of TLE SEEG and scalp EEG
  data is the most mature application of this tutorial's content.
- FCD: FCD cohort analysis is technically more demanding because lesion heterogeneity requires
  patient-specific region-of-interest definitions; scripts must accommodate per-patient anatomical
  labeling. [CITATION NEEDED: FCD surgical outcome meta-analyses]
- MRI-negative epilepsy (MRE): These patients are the highest-priority target for advanced
  computational analysis because conventional imaging provides no hypothesis. Scripted connectivity
  pipelines applied to large MRE cohorts represent one investigational strategy for identifying
  network-based epileptogenic zone markers. All such work is research-stage. [CITATION NEEDED:
  MRI-negative epilepsy connectivity research]

**Drug resistance context:** All published research on computational biomarkers of DRE —
including graph-theoretic network metrics, high-frequency oscillation rates, and source connectivity
patterns — is produced using scripted batch pipelines of the kind described in this tutorial.
This work is investigational. Research suggests that certain network topology measures (e.g.,
hub nodes, clustering coefficient, path length) differ between drug-resistant and drug-responsive
patients in group-level analyses, but no individual-level biomarker has been validated for clinical
use. [CITATION NEEDED: DRE network biomarker reviews, e.g., Bernhardt et al. or van Diessen et al.]
The ILAE 2010 DRE definition (failure of two adequate ASM trials) must govern patient classification
in any such study.

---

## Surgery Outcome Evidence Base

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Results vary by center, patient selection,
syndrome, and surgical technique.**

The Engel Classification is the most widely used surgical outcome scale:
- Class I: Seizure freedom (Ia: completely free; Ib: non-disabling simple partial seizures only)
- Class II: Worthwhile improvement (rare disabling seizures)
- Class III: Worthwhile improvement doubtful
- Class IV: No improvement or worse

The ILAE Outcome Scale:
- Scale 1: Completely seizure-free, no auras
- Scale 2: Seizure-free but with auras; or only 1-3 seizure days per year
- Scale 3: Greater than or equal to 50% reduction in seizure days
- Scale 4: Less than 50% reduction to 100% increase in seizure days
- Scale 5: Greater than 100% increase in seizure days
- Scale 6: Death related to epilepsy

Scripted connectivity analysis pipelines contribute to the evidence base for outcome prediction
research in the following ways:

Temporal lobe epilepsy surgery (unilateral hippocampal sclerosis): approximately 60-70% of
patients achieve Engel Class I outcomes at one year post-surgery in published series. Studies have
investigated whether pre-surgical interictal connectivity metrics can identify patients within this
group who will achieve seizure freedom versus those who will not. Results are preliminary and
heterogeneous across centers. [CITATION NEEDED: Engel et al.; Wiebe et al., NEJM 2001; meta-analyses
by de Tisi et al.]

Neocortical focal epilepsy surgery: approximately 50-55% Engel Class I outcomes, lower in
MRI-negative patients. Scripted analysis pipelines are the method by which researchers have
attempted to identify network-based predictors of these outcomes in MRI-negative subgroups.
[CITATION NEEDED: Jobst & Cascino, Neurology 2015; outcome meta-analyses]

Do not conflate seizure freedom with cure. Epilepsy is a chronic condition requiring lifelong
management even after successful surgery. Post-surgical seizure recurrence rates increase over
time in all published series. [CITATION NEEDED: long-term surgical outcome follow-up studies]

---

## Drug Resistance Research Context

**INVESTIGATIONAL ONLY. All claims below describe published research, not clinical tools.**

The ILAE 2010 drug resistance definition (Kwan et al., 2010, New England Journal of Medicine) is
the reference standard for patient classification in DRE biomarker studies. Scripted Brainstorm
pipelines applied to DRE cohorts have been used to investigate:

1. Interictal functional connectivity differences between DRE and drug-responsive patients, using
   metrics such as phase-locking value, coherence, and graph-theoretic measures derived from
   scalp EEG or SEEG. [CITATION NEEDED: van Diessen et al.; Lopes da Silva reviews]

2. High-frequency oscillation (HFO) rates and their relationship to seizure onset zone extent,
   which in turn correlates with surgical outcome. Automated HFO detection scripts applied to
   large SEEG cohorts are an active area of development. [CITATION NEEDED: Frauscher et al.;
   Zijlmans et al.]

3. Network topology metrics (hub disruption index, clustering coefficient asymmetry, small-world
   coefficient changes) as putative biomarkers of epileptogenic network extent. These remain
   investigational. [CITATION NEEDED: Bernhardt et al.; Bullmore & Sporns, Nature Reviews Neuroscience]

None of these approaches has achieved prospective validation as a clinical decision-support tool.
All require replication in independent cohorts. Scripted Brainstorm pipelines are the computational
substrate for generating the reproducible results needed for that replication.

---

## Ethics Note

**Data privacy and patient anonymization:** Scripted batch pipelines process identifiable patient
data (EEG/SEEG recordings linked to clinical metadata). Any script that handles patient data must
comply with applicable data protection legislation (GDPR in Europe, HIPAA in the US, provincial
health privacy laws in Canada). Patient identifiers must be removed or pseudonymized before data
enters a research pipeline. The Brainstorm database naming convention for subjects should use
research IDs, never patient names or health record numbers.

**Multi-center data sharing:** Federated analysis — where scripts are applied at each site and
only summary statistics are shared — is often preferable to centralizing raw patient data. This
reduces privacy risk and regulatory burden while still enabling cohort-scale research. [CITATION
NEEDED: federated neuroimaging analysis frameworks]

**Research integrity:** Scripted pipelines, by their nature, create the possibility of analyzing
the same data multiple times with minor parameter variations (p-hacking). Pre-registration of
analysis pipelines (e.g., via the Open Science Framework) before data collection, and strict
adherence to the pre-registered script, is the recommended practice for any clinical research that
will inform treatment decisions or be submitted for regulatory review. [CITATION NEEDED: open
science epilepsy neuroimaging standards]

**Research vs. clinical use:** Nothing produced by a scripted Brainstorm pipeline constitutes a
clinical recommendation. The outputs of these pipelines are research findings that must be
interpreted by qualified epileptologists and neurosurgeons in the context of the full clinical
picture, including seizure semiology, EEG interpretation, MRI findings, neuropsychological
evaluation, and the multidisciplinary team's consensus judgment. This boundary must be clearly
communicated to any clinical collaborator who receives quantitative outputs from a research pipeline.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
