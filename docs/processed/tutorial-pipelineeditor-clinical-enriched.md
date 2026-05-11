---
agent: epilepsy-clinician
source_tutorial: pipelineeditor
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 9 — Select Files and Run Processes (Pipeline Editor)

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**

---

## Clinical Motivation

The Pipeline Editor tutorial addresses a foundational methodological requirement in epilepsy
research: the ability to apply identical, reproducible processing chains to large collections
of recordings, across patients, sessions, and centres. This capability sits at the intersection
of software engineering and clinical research rigour.

In the pre-surgical evaluation workflow, reproducibility is not merely a scientific virtue — it
is a precondition for any finding to be generalisable and publishable. When a research group
claims that a connectivity biomarker distinguishes drug-resistant epilepsy from drug-responsive
epilepsy [CITATION NEEDED: biomarker literature on drug-resistant epilepsy], the claim is only
credible if the same preprocessing pipeline was applied consistently to all subjects. A pipeline
that was manually re-configured for each patient introduces operator-dependent variability that
can mimic or mask true biological signal.

This tutorial is most relevant to:

1. Multi-centre SEEG epilepsy cohort studies requiring standardised preprocessing across sites.
2. Automated seizure detection and characterisation pipelines applied to long-term monitoring data.
3. Interictal epileptiform discharge (IED) quantification studies used in pre-surgical planning
   research, where batch processing of overnight recordings is the norm.
4. Drug resistance biomarker research (investigational, not in clinical use) where cohort-level
   processing consistency is mandatory.

In the pre-surgical evaluation framework, this tutorial's tools map primarily to the research
infrastructure layer supporting Phase I (non-invasive) and Phase II (invasive SEEG) data
analysis, rather than to a specific clinical evaluation step.

---

## Step-by-Step Clinical Notes

### Step 1: Selecting Files to Process

**Clinical relevance:** In multi-session epilepsy monitoring, a single patient may accumulate
dozens of recording files across days of long-term video-EEG or SEEG monitoring. Batch file
selection allows the researcher to apply the same analysis — for example, spectral power
estimation during the ictal period versus the interictal baseline — to all sessions
simultaneously. This is essential for computing patient-level averages and for comparing across
patients in a cohort.

**Pre-surgical evaluation phase:** Research infrastructure for both Phase I (scalp EEG long-term
monitoring) and Phase II (SEEG implantation recordings).

**Syndrome-specific notes:** Temporal lobe epilepsy (TLE) studies frequently involve overnight
recordings with multiple seizures; batch selection enables systematic extraction of all ictal
epochs. Frontal lobe epilepsy (FLE), with its characteristic nocturnal hypermotor seizures and
rapid propagation patterns, similarly benefits from automated extraction of short seizure epochs
from long continuous recordings. For MRI-negative epilepsy — the syndrome where connectivity
analysis is arguably most valuable — cohort sizes must be larger to achieve statistical power,
making batch processing an operational necessity.

**Drug resistance context:** Research on biomarkers distinguishing drug-resistant epilepsy (DRE,
defined per ILAE 2010 as failure of two adequate trials of appropriately chosen antiseizure drug
schedules to achieve sustained seizure freedom) from drug-responsive epilepsy requires
processing large cohorts uniformly. [EXPERT NOTE: No EEG-based biomarker of DRE is currently
validated for clinical use; all such research is investigational.]

---

### Step 2: Filter by Name

**Clinical relevance:** In a well-structured Brainstorm database for an epilepsy study, file
names typically encode clinically meaningful metadata: patient identifier, recording condition
(ictal, interictal, post-ictal), electrode configuration, and session date. The Filter by Name
function allows researchers to isolate, for example, all ictal recordings from a specific
hemisphere or all baseline recordings from a specific pre-surgical evaluation phase, without
manual file-by-file selection.

**Pre-surgical evaluation phase:** Research infrastructure; applies across Phase I and Phase II
datasets.

**Syndrome-specific notes:** In SEEG studies, electrode labels often encode the targeted
anatomical structure (e.g., "AMYG", "HIPP", "OFC"). Name filtering can therefore serve as a
proxy for structure-targeted file selection when applied at the contact or montage level.
[UNCERTAIN: whether Brainstorm file naming conventions in practice consistently encode anatomical
targets; this depends on the research group's data management protocol.]

**Drug resistance context:** When comparing interictal network topology between DRE and
non-DRE patients (investigational research only), name-based filtering enables systematic
separation of these groups if the naming convention encodes drug resistance status.

---

### Step 3: Selecting and Ordering Processes

**Clinical relevance:** The order of signal processing steps in epilepsy research is not
arbitrary — it has direct consequences for data validity. Filtering must precede epoching to
avoid edge effects contaminating short seizure epochs. Artifact rejection must precede source
estimation to prevent muscle or cardiac artifacts from propagating into source-space connectivity
measures. Re-referencing must be appropriate for the electrode configuration: average reference
for high-density scalp EEG, bipolar montage for SEEG contacts within an electrode shaft.

[EXPERT NOTE: In SEEG analysis, the choice of reference montage — monopolar (reference to a
distant electrode), bipolar (adjacent contacts), or common average — substantially affects
connectivity estimates and must be decided a priori based on the research question, not
post hoc. This is a source of methodological heterogeneity across published SEEG studies.]

Incorrect process ordering is one of the most common sources of methodological error in
trainee-level neuroimaging research. The pipeline editor's sequential, explicit ordering makes
such errors detectable and correctable.

**Pre-surgical evaluation phase:** Phase I and Phase II processing infrastructure; the specific
process sequence differs between scalp EEG (Phase I) and SEEG (Phase II) pipelines.

**Syndrome-specific notes:** For focal cortical dysplasia (FCD), where the epileptogenic zone
may produce subtle, high-frequency oscillatory discharges (HFOs, typically 80-500 Hz), the
preprocessing pipeline must preserve high-frequency content by using appropriate filter cutoffs
and avoiding aggressive downsampling. A generic pipeline designed for auditory evoked potential
analysis would destroy this signal. [CITATION NEEDED: HFO detection methodology in FCD; Jacobs
et al. and Worrell group publications.]

---

### Step 4: Saving and Loading Pipelines

**Clinical relevance:** Pipeline saving is a direct operationalisation of the methodological
transparency principle required for publication in peer-reviewed clinical neuroscience journals.
When a research group publishes findings from an epilepsy surgery outcome cohort, reviewers and
replication studies require that the exact processing chain be documented and reproducible.
A saved Brainstorm pipeline (.mat file) constitutes a machine-readable record of every
processing step and its parameters.

In the context of multi-centre epilepsy research consortia — such as those studying surgical
outcome prediction or drug resistance biomarkers — pipeline standardisation across sites is a
prerequisite for data pooling. Without a shared, loadable pipeline definition, each site's
local implementation will drift, introducing systematic between-site variability that confounds
group comparisons.

[EXPERT NOTE: Major epilepsy research networks (e.g., the Human Epilepsy Project, various SEEG
consortia) have increasingly adopted shared analysis pipelines as a quality standard.
Brainstorm's pipeline save/load function directly supports this approach, though SEEG-specific
pipeline standards are not yet universally adopted across centres.]
[UNCERTAIN: whether any published multi-centre epilepsy study has explicitly used Brainstorm
pipeline files as the mechanism for cross-site standardisation; this requires literature
verification.]

**Pre-surgical evaluation phase:** Research infrastructure; applies to any phase where
Brainstorm is used for analysis.

**Drug resistance context:** Any research programme seeking to validate a DRE biomarker across
multiple sites must use a shared, version-controlled pipeline. Pipeline saving in Brainstorm
is a necessary (though not sufficient) technical mechanism for this requirement.

---

### Step 5: Automatic Script Generation

**Clinical relevance:** For large cohort studies — for example, a 50-patient SEEG cohort with
five seizures per patient and 10 interictal epochs per patient — manual pipeline execution
through the GUI becomes impractical. Automated Matlab script generation enables server-side
batch processing, overnight runs, and integration with high-performance computing environments.

In a research context supporting pre-surgical evaluation, automated scripts enable:
- Systematic re-analysis when a methodological parameter must be changed (e.g., filter cutoff
  revised after reviewer feedback).
- Longitudinal re-processing as new patients are added to a growing cohort.
- Integration with study management systems that track processing status per patient.

[EXPERT NOTE: Script-based pipelines should be version-controlled (e.g., Git) alongside the
analysis plan. A pipeline script without version control is not reproducible in practice because
it can be silently modified. This is standard software engineering practice that epilepsy
research groups adopting automated pipelines should implement.]

**Pre-surgical evaluation phase:** Research infrastructure; particularly relevant for Phase II
SEEG cohort studies where data volume is large.

**Syndrome-specific notes:** Automated processing is especially important for MRI-negative
epilepsy cohorts, where larger sample sizes are required to achieve adequate statistical power
for detecting group-level differences in connectivity or source localisation accuracy.

---

### Step 6: Report Viewer

**Clinical relevance:** In any neuroimaging study supporting a clinical research question, the
report viewer serves as the audit trail for computational quality assurance. Warnings generated
during pipeline execution — for example, excessive bad channel counts, epochs rejected due to
artifact amplitude thresholds, or missing input files — are clinically significant because they
indicate which data contributed to and which was excluded from the analysis.

From a research governance perspective, the HTML report constitutes a processing log that should
be archived with the study data. If a pipeline reports a high rejection rate for a specific
patient's session, this is a data quality issue that may affect the validity of that patient's
contribution to group-level findings.

[EXPERT NOTE: In pre-surgical SEEG research, sessions with high artifact rates may reflect
patient movement, post-ictal behaviour, or technical issues with specific electrode contacts.
These factors often correlate with clinical state and may introduce confounds if not tracked
and accounted for in the analysis.]

**Pre-surgical evaluation phase:** Quality assurance layer for both Phase I and Phase II
processing.

**Drug resistance context:** In drug resistance biomarker research (investigational), unexplained
variability in processing outcomes between DRE and non-DRE groups could reflect differential
data quality rather than biological signal. Report auditing is a necessary safeguard against
this confound.

---

### Step 7: Advanced Database Search

**Clinical relevance:** A well-populated Brainstorm database for an epilepsy study may contain
thousands of files representing multiple patients, sessions, conditions, and processing stages.
Advanced structured search enables the researcher to systematically retrieve files meeting
specific criteria — for example, all source-space reconstructions from ictal epochs in patients
with left temporal seizure onset — without manual inspection.

This capability becomes operationally critical in research contexts where the clinical question
requires comparison across specific, precisely defined file subsets. For SEEG analysis, where
each patient has a unique electrode configuration and each electrode may have dozens of contacts,
structured search is the practical alternative to exhaustive manual browsing.

**Pre-surgical evaluation phase:** Research infrastructure for Phase II SEEG data management.

**Syndrome-specific notes:** In TLE with hippocampal sclerosis (the most common surgical
syndrome), a database may contain recordings from the same patient across multiple visit types:
pre-operative SEEG, intraoperative ECoG, and post-operative follow-up EEG. Structured search
enables retrieval of specific visit types for longitudinal outcome analysis.

---

### Step 8: Controlling Output File Names with Tags

**Clinical relevance:** In epilepsy research involving multiple processing conditions — for
example, comparison of connectivity estimates using different frequency bands, different
reference montages, or different artifact rejection thresholds — unambiguous file naming is
essential to prevent analysis errors. Tagging output files with condition-specific labels
directly prevents the catastrophic error of mixing files from incompatible processing conditions
in a group-level statistical analysis.

In a clinical research context, this is analogous to specimen labelling in a pathology
laboratory: the label must uniquely identify the processing history of the sample to ensure
correct interpretation. An unlabelled or ambiguously labelled result cannot be reliably
interpreted.

**Pre-surgical evaluation phase:** File management for any phase; most consequential in complex
multi-condition SEEG analysis pipelines.

---

## SEEG Pipeline Design for Seizure Analysis — Clinical Framework

The following describes the conceptual structure of an SEEG preprocessing pipeline for seizure
analysis research. This is a research framework, not a validated clinical protocol.

**Typical SEEG seizure analysis pipeline stages (conceptual):**

1. Data import and channel labelling (with anatomical assignment to target structures).
2. Reference montage selection — monopolar, bipolar, or common average.
   [EXPERT NOTE: Bipolar montage attenuates common-mode noise and is frequently preferred for
   SEEG; it changes the spatial sensitivity of each virtual channel. This choice must be
   documented and justified in publications.]
3. Notch filter for power-line interference (50 Hz Europe / 60 Hz North America).
4. Band-pass filtering appropriate to the frequency range of interest.
   For high-frequency oscillation (HFO) research: upper cutoff must be substantially above
   the HFO band (>500 Hz); for ictal low-frequency activity: 0.5-70 Hz typical.
5. Bad channel and bad segment marking (automated or manual).
6. Epoch extraction around seizure onset markers.
7. Baseline definition and normalisation (interictal period, matched duration).
8. Source estimation (if applicable; less common in SEEG than scalp EEG due to already
   high spatial resolution of depth contacts).
9. Connectivity estimation (phase-based or amplitude-based; frequency-specific).
10. Statistical comparison (seizure onset zone versus propagation zone versus non-involved areas).

Each of these stages corresponds to one or more Brainstorm pipeline steps. The Pipeline Editor
(Tutorial 9) is the technical mechanism by which this sequence is assembled, documented, and
executed reproducibly.

[CITATION NEEDED: Standardised SEEG analysis protocols; Bartolomei group (Marseille), Frauscher
group, and Engel group publications on SEEG methodology.]

---

## Standardised Preprocessing for Multi-Centre Epilepsy Studies

Multi-centre epilepsy research introduces unique methodological challenges beyond those of
single-centre studies:

1. **Hardware heterogeneity.** Different centres use different SEEG electrode manufacturers
   (DIXI, Ad-Tech, PMT), amplifiers (Micromed, Natus, Nihon Kohden), and sampling rates.
   A shared pipeline must accommodate this variability through resampling and format
   harmonisation steps. [UNCERTAIN: whether Brainstorm's pipeline editor fully handles all
   these manufacturer formats without custom preprocessing outside Brainstorm; verify with
   current software documentation.]

2. **Electrode configuration variability.** SEEG implantation strategy varies substantially
   across centres and across patients within a centre, reflecting the individualised
   electroclinical hypothesis driving implantation. No two patients have identical electrode
   configurations. A shared pipeline must therefore operate at the level of anatomically
   labelled contacts rather than assuming fixed channel counts or positions.
   [EXPERT NOTE: This is a fundamental difference between SEEG analysis and scalp EEG analysis;
   SEEG pipeline design must account for per-patient anatomical heterogeneity.]

3. **Seizure semiology and syndrome heterogeneity.** Multi-centre cohorts necessarily include
   patients with diverse epilepsy syndromes. Subgroup analyses by syndrome require the name
   filtering and database search capabilities described in this tutorial.

4. **Regulatory and ethics framework.** Multi-centre data sharing for research requires
   harmonised IRB/ethics approvals and data anonymisation procedures. Pipeline automation
   must not inadvertently include identifying information in output file names or report logs.

---

## Surgery Outcome Evidence Base

The Pipeline Editor tutorial does not directly address surgery outcome prediction. However,
the research infrastructure it provides — reproducible batch processing — is a prerequisite for
any study that generates outcome-relevant findings.

Studies on connectivity-based outcome prediction in epilepsy surgery have reported that
patients with more localised pre-ictal connectivity changes in the seizure onset zone show
better post-surgical outcomes. [CITATION NEEDED: connectivity and surgical outcome literature;
Khambhati et al., Englot et al., and related publications.]

**IMPORTANT RESEARCH CONTEXT:** These findings are from published research studies and have
not been validated as clinical decision-support tools. Surgery outcome prediction requires
full multidisciplinary team evaluation. Results vary by centre, patient selection, syndrome,
electrode coverage, and surgical technique. Seizure freedom following surgery (Engel Class I:
completely seizure free or non-disabling auras only; ILAE Scale 1: completely seizure free)
does not constitute cure — epilepsy treatment requires lifelong neurological follow-up.

Published benchmark outcomes for reference (research context only):
- Temporal lobe surgery for unilateral hippocampal sclerosis: approximately 60-70% Engel Class I
  at one year in published series. [CITATION NEEDED: meta-analysis; Wiebe et al. 2001 NEJM
  randomised trial; subsequent meta-analyses.]
- Neocortical focal epilepsy surgery: approximately 50-55% Engel Class I; lower in MRI-negative
  cases. [CITATION NEEDED: meta-analyses of neocortical epilepsy surgery outcomes.]

These figures are from published research; individual outcomes vary by centre, patient selection,
syndrome, and technique.

---

## Drug Resistance Research Context

Drug-resistant epilepsy (DRE) is defined by the ILAE 2010 criteria as failure of adequate trials
of two tolerated, appropriately chosen and used antiseizure drug schedules (whether as
monotherapy or in combination) to achieve sustained seizure freedom (Kwan et al., 2010.
Definition of drug resistant epilepsy. Epilepsia).

Approximately 30% of people with epilepsy develop DRE. [CITATION NEEDED: epidemiological
figure; Kwan & Brodie 2000 NEJM, and subsequent replication studies.]

Research on computational biomarkers for DRE — including network topology measures derived
from EEG and SEEG connectivity analysis — is investigational. No such biomarker has been
validated for clinical use. The Pipeline Editor's batch processing capability is relevant to
this research area because:

1. DRE biomarker studies require large cohorts processed with identical pipelines to achieve
   adequate statistical power.
2. Cross-centre replication — essential for biomarker validation — requires shared, loadable
   pipeline definitions.
3. Longitudinal tracking of network changes during medication trials requires consistent
   re-application of the same pipeline to serial recordings.

All DRE biomarker research content in this workspace is investigational and must not be
interpreted as clinically validated.

---

## Ethics Note

**Automated pipeline processing of epilepsy research data raises several ethical considerations:**

1. **Data anonymisation in automated workflows.** When pipelines are run in batch mode across
   large cohorts, there is a risk that patient identifiers propagate into output file names,
   report logs, or metadata fields. Automated pipeline design must include anonymisation steps
   or verify that the database was anonymised at import.

2. **Reproducibility as an ethical obligation.** In clinical research, irreproducible findings
   can propagate through the literature and influence clinical practice before replication
   failure is detected. Pipeline saving and script generation, as described in this tutorial,
   are technical mechanisms that support the ethical obligation of reproducibility in
   neuroimaging research.

3. **Transparency about processing choices.** In research supporting pre-surgical evaluation,
   the processing pipeline is a methodological choice that affects findings. Published studies
   must document pipeline parameters with sufficient detail for replication. Saved Brainstorm
   pipeline files or generated scripts provide this documentation.

4. **Research versus clinical use boundary.** The outputs of automated research pipelines —
   connectivity maps, IED rates, source localisation results — are research findings, not
   clinical reports. The boundary between research analysis and clinical recommendation must
   be maintained explicitly and communicated clearly to clinical teams and patients.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
**Drug resistance biomarker content is investigational and not validated for clinical use.**
