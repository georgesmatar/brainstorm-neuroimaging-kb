---
agent: epilepsy-clinician
source_tutorial: channelfile
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 4 — Channel File / MEG-MRI Coregistration

## Clinical Motivation

The channel file is the foundational data structure that anchors every electrophysiological
recording to its spatial context. In epilepsy research, this step determines whether the
recorded signals can be linked to specific brain regions with sufficient precision to inform
the clinical question at hand — whether that question is localizing an epileptic discharge,
characterizing a seizure onset zone, or building a network model of propagation.

This tutorial addresses a core challenge shared by all modalities used in pre-surgical
epilepsy evaluation: the problem of mapping electrical (or magnetic) signals back to anatomy.
Without accurate channel-to-anatomy mapping, downstream analyses — source localization,
connectivity, seizure onset zone estimation — lose their anatomical reference and become
uninterpretable in a surgical planning context.

The channel file is relevant at two distinct phases of the pre-surgical evaluation:

- **Phase I (non-invasive):** MEG and high-density scalp EEG require coregistration to MRI
  for source localization of interictal epileptiform discharges (IEDs) and ictal onset.
  MEG source imaging of IEDs is an established Phase I tool at specialized centers, providing
  complementary localization information alongside PET and ictal SPECT.
  [CITATION NEEDED: meta-analysis of MEG in pre-surgical epilepsy evaluation]

- **Phase II (invasive — SEEG/ECoG):** Intracranial electrode contacts are explicitly
  defined in the channel file through the IntraElectrodes field. Each electrode and each
  contact must be correctly labeled for the surgeon's electrode placement scheme to be
  reconstructable during post-implantation analysis. Misidentification of even a single
  contact can cause profound errors in seizure onset zone localization.

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**

---

## Step-by-Step Clinical Notes

### Step 1: Presentation of the Experiment

**Clinical relevance:** Understanding the acquisition paradigm is the first step in any
epilepsy recording review. In a clinical SEEG or scalp EEG long-term monitoring context, the
"paradigm" is not a controlled cognitive task but rather the ictal and interictal
electroclinical events captured during monitoring. The researcher must understand what events
are marked, what they represent (clinical seizure, subclinical discharge, aura, postictal
slowing), and how they were labeled by the clinical team.

**Pre-surgical evaluation phase:** Phase I (non-invasive) and Phase II (invasive), depending
on recording modality.

**Syndrome-specific notes:** For TLE (Temporal Lobe Epilepsy), long-term monitoring typically
captures mesial temporal IEDs and complex partial seizures of variable duration. For FLE
(Frontal Lobe Epilepsy), seizures may be brief (10-30 seconds), hypermotor, and may occur in
clusters, requiring dense event marking. For FCD (Focal Cortical Dysplasia), continuous
interictal discharge patterns (LFDS — low frequency, high amplitude, repetitive discharges)
may be characteristic and require careful event categorization in the channel metadata.
[CITATION NEEDED: FCD interictal discharge classification literature]

**Drug resistance context:** In drug-resistant epilepsy (DRE), defined per ILAE 2010 as
"failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug
schedules to achieve sustained seizure freedom," the pre-surgical evaluation typically involves
recording multiple spontaneous seizures across days or weeks. The channel file must therefore
accommodate long-duration recordings with multiple session runs, each linked separately in the
database — exactly as this tutorial demonstrates with two MEG runs. [RESEARCH CONTEXT ONLY]

---

### Step 2: Link Raw Files to Database

**Clinical relevance:** In clinical epilepsy research, recordings are often large (days of
continuous SEEG or scalp EEG at 2048 Hz or higher), and data management strategy is
non-trivial. The "Review raw file" approach — linking to the original file without copying —
is directly applicable to intracranial EEG research workflows where file sizes routinely
exceed 10-50 GB per patient. This approach also preserves the original clinical record,
which is important from a regulatory and institutional perspective.

**Pre-surgical evaluation phase:** Phase I and Phase II data management (research workflows).

**Syndrome-specific notes:** Applicable across all epilepsy syndromes. Particularly
important for hemispheric epilepsy cases (e.g., Rasmussen encephalitis, porencephaly) where
continuous monitoring over several days is required to characterize the breadth of the
epileptic network before planning hemispherotomy.

**[EXPERT NOTE: In clinical SEEG centers, raw recordings are stored in vendor-specific formats
(Micromed TRC, Nihon Kohden EEG, EDF+, BrainVision). Brainstorm supports many of these
formats. The researcher must verify that the file format selected during import matches the
actual acquisition system — a common source of channel labeling errors in multi-center studies.]**

---

### Step 3: Automatic Registration — Fiducials

**Clinical relevance:** In MEG-based epilepsy source imaging, the accuracy of fiducial-based
coregistration sets a hard upper bound on source localization precision. A coregistration error
of 1 cm at the fiducial stage means that localized epileptic sources could be attributed to
the wrong gyrus or even the wrong lobe — a clinically consequential error if the result
informs electrode implantation planning.

For invasive recordings (SEEG, ECoG), the analogous step is post-implantation image
coregistration: the post-implantation CT (which shows electrode contacts clearly) must be
coregistered to the pre-implantation MRI (which shows anatomy). This CT-MRI coregistration
is the SEEG equivalent of the MEG-MRI fiducial alignment performed in this step. Both rely on
identifying corresponding anatomical landmarks and applying a rigid body transformation.

**Pre-surgical evaluation phase:** Phase I (MEG source imaging). The equivalent for Phase II
is post-implantation CT/MRI coregistration, performed by the neuroradiology team.

**Syndrome-specific notes:** MRI-negative epilepsy (MRE) requires the most precise
coregistration because the absence of a visible lesion means that source localization is the
primary anatomical guide. Any coregistration error directly degrades the informativeness of
the analysis. For mesial TLE with hippocampal sclerosis, the hippocampus is a large structure
and moderate coregistration error is more tolerable, though still suboptimal.

**[EXPERT NOTE: The three-fiducial rigid body alignment used here (Nasion, LPA, RPA) is
mathematically the minimum required for a unique 3D rigid body solution. The error is
dominated by the clinician's ability to identify the same anatomical points on both the
physical head and the MRI volume. Inter-rater variability in fiducial placement on MRI is
reported to be in the range of 3-8 mm. [CITATION NEEDED: fiducial placement reliability study]]**

---

### Step 4: Automatic Registration — Head Shape Refinement

**Clinical relevance:** Head shape refinement using Iterative Closest Point (ICP) is the
computational analog of using radiological landmarks beyond simple fiducials to improve
registration accuracy. In clinical neuronavigation (used during SEEG implantation to guide
the neurosurgeon's robot or stereotactic frame), surface-based registration similarly uses
the patient's actual head geometry to refine landmark-based initial alignment.

The improvement from ~1 cm fiducial error to sub-centimeter accuracy through head shape
fitting is clinically meaningful. For MEG source imaging used to guide SEEG implantation
trajectory planning, a localization error that shifts the apparent source from one bank of
the superior temporal sulcus to another could misdirect electrode placement.

**Pre-surgical evaluation phase:** Phase I (non-invasive MEG source imaging).

**Syndrome-specific notes:** For MRI-negative FLE, where MEG source imaging may be the
only positive localizing finding from Phase I evaluation, maximizing coregistration accuracy
through head shape refinement is particularly important. Research reports suggest MEG
localizes the irritative zone in approximately 70-80% of FCD cases.
[CITATION NEEDED: MEG in MRI-negative FCD outcome study]

**[EXPERT NOTE: The "percentage of head points to ignore" parameter (default 0%) becomes
clinically relevant when subjects have undergone prior surgery (craniotomy, cranioplasty) or
have unusual head geometry (post-resection patients being re-evaluated). In these cases,
surface-matching can be biased by the altered anatomy. Researchers should test several
exclusion percentages and assess fit quality visually.]**

**Drug resistance context:** Many patients undergoing Phase I evaluation for SEEG candidacy
have drug-resistant epilepsy by ILAE 2010 criteria. The precision of MEG source imaging in
this population directly influences the quality of the electroclinical hypothesis that guides
SEEG electrode placement. [RESEARCH CONTEXT ONLY — not a clinical recommendation]

---

### Step 5: Display Sensors

**Clinical relevance:** Visual verification of electrode-anatomy alignment is a critical
quality gate in both MEG research and intracranial EEG. In SEEG post-implantation analysis,
the equivalent step is rendering electrode contacts on the reconstructed brain surface and
visually confirming that each contact is assigned to the correct anatomical structure (e.g.,
contact A1 is in the amygdala, A2-A4 are in the hippocampal head). Errors in this visual
verification propagate silently through all downstream analyses.

For MEG, the clinical warning sign is the same as described in the tutorial: the helmet
surface intersecting the head surface indicates a fundamental coregistration failure that
invalidates all subsequent source localization.

**Pre-surgical evaluation phase:** Phase I quality control gate; applies in spirit to Phase
II electrode localization verification as well.

**Syndrome-specific notes:** For SEEG in limbic epilepsies (TLE, limbic network epilepsy),
correct anatomical assignment of contacts in the mesial structures (amygdala, hippocampus,
entorhinal cortex, parahippocampal gyrus) is especially important because the seizure onset
zone and early propagation zone are often separated by only millimeters.

---

### Step 6: Manual Registration

**Clinical relevance:** Manual correction of coregistration is analogous to the neuroradiologist
or epileptologist manually adjusting electrode localizations when automated algorithms place
a contact incorrectly relative to visible anatomy on post-implantation MRI. This step
acknowledges the irreducible role of human expert review in quality-controlling automated
registration outputs.

**Pre-surgical evaluation phase:** Phase I (MEG) and Phase II (SEEG contact localization
review).

**[EXPERT NOTE: In SEEG contact localization workflows, manual correction of automatically
detected contact positions is routinely required for contacts near the cortical surface, in
regions of susceptibility artifact, or near the electrode tip where partial volume effects
degrade automated detection. The same principle applies here: automation sets an initial
estimate, expert review corrects systematic errors.]**

---

### Step 7: Multiple Runs and Head Positions

**Clinical relevance:** This step addresses a fundamental challenge in epilepsy monitoring:
recordings are extended over time, and the patient's position — and therefore the relationship
between recording electrodes and brain anatomy — may change. For scalp EEG and MEG, electrode
drift or patient movement between sessions creates exactly the multi-run head position problem
described here.

In SEEG and ECoG recordings, electrodes are rigidly fixed to the skull and do not move between
recording sessions. This is one of the key advantages of intracranial recordings: the
channel-to-anatomy mapping established at implantation remains valid for the duration of the
monitoring period (typically 1-3 weeks). [EXPERT NOTE: Electrode migration is a rare but
documented complication of SEEG that should be suspected if recording characteristics change
abruptly during monitoring.]

For MEG-based longitudinal research (e.g., tracking IED burden before and after medication
changes), multi-session head position handling becomes important and the framework in this
step applies directly.

**Pre-surgical evaluation phase:** Phase I (multi-session MEG or EEG monitoring).

**Syndrome-specific notes:** For DRE patients undergoing long-term video-EEG monitoring in
preparation for Phase II invasive evaluation, the channel file for each monitoring day must
correctly represent electrode positions. Cap replacement between sessions (e.g., when cap is
removed for bathing) introduces repositioning errors directly analogous to the run-to-run
head position differences discussed here.

---

### Step 8: Edit Channel File

**Clinical relevance:** This is the most directly clinically relevant step for intracranial
EEG research. The channel file edit interface is where SEEG and ECoG electrode organization
is defined within Brainstorm. The following clinical context applies:

#### SEEG Electrode Implantation Schemes and Channel Labeling

In clinical SEEG practice, depth electrodes are labeled with a letter (or letters) designating
the electrode shaft (A, B, C, ..., or anatomically named labels such as "Am" for amygdala,
"Hi" for hippocampus) and a number designating the contact position along the shaft (1, 2, 3,
..., with 1 typically at the deepest/most mesial contact). Standard clinical labeling uses
these letter-number combinations: A1, A2, A3, ..., B1, B2, ..., etc.

[EXPERT NOTE: Labeling conventions vary significantly by center. Some European centers
(particularly French centers following the Talairach SEEG tradition) use single letters with
numbers. Some North American centers use anatomical abbreviations. Multi-center research
requires explicit harmonization of labeling schemes. There is no universal standard enforced
by a governing body as of 2026.]

In Brainstorm, each SEEG electrode shaft corresponds to one "group" in the channel file. All
contacts on the same shaft share the same group label. This group assignment is configured in
the Edit Channel File interface described in this tutorial step, and it determines how
Brainstorm renders the electrode in 3D views and how it organizes contacts for connectivity
analysis through the IntraElectrodes structure.

#### SEEG Electrode Types

Clinical SEEG uses several electrode designs, each with implications for the channel file:

- **Dixi Medical / MICRODEEP (common in European centers):** 5-18 contacts per electrode,
  2.3 mm diameter, contact length 2 mm, inter-contact distance 1.5 mm (center-to-center 3.5
  mm). Up to 18 contacts per shaft.
  [UNCERTAIN: exact specifications vary by electrode model and year; verify with current
  manufacturer specifications]

- **Ad-Tech / PMT (common in North American centers):** Variable contact count and spacing;
  available in both depth and subdural (strip/grid) configurations.
  [UNCERTAIN: specifications should be verified with current manufacturer documentation]

- **sEEG contacts in Brainstorm:** Modeled as point contacts at specified 3D coordinates
  derived from post-implantation CT coregistered to pre-implantation MRI. Contact positions
  are stored in the channel file Loc field; electrode geometry (number of contacts, spacing)
  is stored in the IntraElectrodes field.

#### ECoG Strip and Grid Electrode Placement

ECoG (electrocorticography) using subdural strips and grids represents a different Phase II
approach from SEEG. Key differences for the channel file:

- **Strips:** Linear arrays of 4-8 contacts placed through burr holes or along the edge of
  a craniotomy. Used to sample sulcal or basal surfaces.
- **Grids:** Rectangular arrays (typically 4x8, 8x8, or 8x16 contacts) placed over exposed
  cortex through craniotomy. Used for detailed mapping of neocortical areas and eloquent
  cortex.
- **Channel labeling:** Grid contacts are typically labeled as row-column (e.g., Grid 1-1,
  Grid 1-2, ...) or sequentially (LG1, LG2, ...). Strip contacts are labeled sequentially
  per strip (LS1-1, LS1-2, ...).
- **Brainstorm handling:** ECoG contacts are represented as ECOG channel type in the channel
  file, with 3D coordinates reflecting the post-implantation localization on the cortical
  surface.

[EXPERT NOTE: SEEG and ECoG are not interchangeable. SEEG samples deeper structures with
less invasive implantation and no craniotomy, but has sparser spatial coverage. ECoG provides
dense surface coverage and enables intraoperative mapping but requires craniotomy, limiting
the geographic range that can be sampled. The choice between modalities is driven by the
pre-implantation electroclinical hypothesis and is a multidisciplinary team decision.]

#### Bad Channel Marking in Epilepsy Recordings

Channel type and quality classification in intracranial EEG has specific clinical implications:

- **Dead contacts:** Contacts outside brain tissue (in bone, dura, or extradural space)
  show no physiological signal. These must be identified and excluded. In clinical practice,
  post-implantation CT is used to identify contacts in or near the skull. In the Brainstorm
  channel file, these are typically reclassified as type "Other" or explicitly marked bad.

- **Reference artifacts:** SEEG recordings using a monopolar montage referenced to a scalp
  or intracranial reference electrode may show reference contamination. If the reference
  contact itself lies within epileptic tissue, widespread artifactual activity can be
  introduced across all channels. Identifying reference-related artifacts requires careful
  review of which channel type is assigned to the reference electrode.

- **Seizure-onset contacts:** Paradoxically, contacts showing the earliest and most dramatic
  ictal activity are often the most clinically informative, but they may also show waveform
  morphologies (high-frequency oscillations, fast ripples, ictal baseline shifts) that
  automated artifact detection might flag. Researchers must ensure that bad channel marking
  algorithms are not systematically removing the most epileptically active contacts.
  [CITATION NEEDED: HFO detection and bad channel interaction literature]

- **Stimulation artifact:** SEEG contacts used for electrical stimulation (cortico-cortical
  evoked potentials, single-pulse electrical stimulation for functional mapping) show large
  stimulation artifacts on the stimulating contacts and on nearby contacts. These contacts
  should be marked as bad or excluded from analysis during stimulation periods.

**Pre-surgical evaluation phase:** Phase II (SEEG/ECoG channel organization); Phase I
(scalp EEG channel type correction).

**Syndrome-specific notes:**

- TLE: Mesial temporal contacts (amygdala, hippocampus, entorhinal cortex) require careful
  group labeling as they constitute the key seizure onset candidates. In unilateral TLE with
  hippocampal sclerosis, the expected seizure onset contacts should be in the ipsilateral
  mesial temporal group.

- FCD: FCD contacts may show continuous interictal discharge patterns that superficially
  resemble noise or artifact. Contacts showing LFDS (low-frequency, high-amplitude discharge
  superimposed on a flat background) must NOT be automatically excluded as bad.
  [CITATION NEEDED: FCD electrophysiological signature literature]

- FLE: Rapid seizure propagation in frontal lobe epilepsy means that the "onset" contact and
  "early propagation" contacts may be only milliseconds apart. Correct contact labeling and
  grouping is necessary to track propagation sequences.

- MRI-negative epilepsy (MRE): With no lesion to anchor the hypothesis, every channel must
  be reviewed for signal quality. The richness of the interictal and ictal signal landscape
  may be the only guide to the seizure onset zone.

**Drug resistance context:** In DRE patients proceeding to Phase II SEEG evaluation, the
channel file is the index connecting each recorded signal to its anatomical location. The
clinical value of the entire SEEG implantation — a neurosurgical procedure with real risk —
depends on the accuracy and completeness of this mapping. [RESEARCH CONTEXT ONLY —
individual clinical decisions must involve the full multidisciplinary team]

---

## Surgery Outcome Evidence Base

The channel file itself does not directly generate outcome predictions. However, it is the
prerequisite data structure for all analyses that do contribute to surgical planning evidence:

**MEG source localization in pre-surgical evaluation:**
Research suggests that MEG source imaging of interictal epileptiform discharges (IEDs) is
concordant with the seizure onset zone in 70-90% of cases with a visible MRI lesion.
[CITATION NEEDED: systematic review of MEG concordance with seizure onset zone]
In MRI-negative cases, concordance rates are lower, and MEG is most valuable when concordant
with other non-invasive modalities (PET, SPECT, neuropsychological testing).
[CITATION NEEDED: MEG in MRI-negative epilepsy outcome studies]

**Accuracy of SEEG contact localization:**
The precision of post-implantation CT-MRI coregistration (the Phase II equivalent of the
channel file MEG-MRI coregistration in this tutorial) directly affects the quality of seizure
onset zone localization. Sub-millimeter contact localization is achievable with current
clinical workflows using dedicated coregistration software.
[CITATION NEEDED: SEEG contact localization accuracy benchmarking study]

**Surgery outcome scales used in this research context:**

The Engel Classification is the most widely used surgical outcome scale:
- Class I: Seizure freedom (Ia: completely free; Ib: non-disabling auras only)
- Class II: Worthwhile improvement
- Class III: Worthwhile improvement doubtful
- Class IV: No improvement or worsening

The ILAE Outcome Scale provides a complementary framework:
- Grade 1: Completely seizure free, no auras
- Grade 2: Only auras; no other seizures
- Grade 3: 1-3 seizure days per year; +/- auras
- Grade 4: 4 seizure days per year to 50% reduction from baseline; +/- auras
- Grade 5: Less than 50% reduction to 100% increase in seizure days; +/- auras
- Grade 6: More than 100% increase in seizure days; +/- auras

For temporal lobe surgery with unilateral hippocampal sclerosis: approximately 60-70% Class I
outcomes at 1-2 year follow-up in published surgical series. For neocortical focal epilepsy:
approximately 50-55% Class I outcomes; lower in MRI-negative cases.
[CITATION NEEDED: Wiebe et al. (2001) NEJM TLE surgery RCT; Jobst and Cascino (2015) meta-analysis]

**RESEARCH AND EDUCATION ONLY. These statistics are from published research; individual
outcomes vary by center, patient selection, syndrome, and surgical technique. Seizure freedom
after surgery does not constitute a cure — epilepsy management is a lifelong process.**

---

## Drug Resistance Research Context

The ILAE 2010 definition of drug-resistant epilepsy (DRE):
"Failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug
schedules (whether as monotherapy or in combination) to achieve sustained seizure freedom."
Approximately 30% of people with epilepsy develop DRE. [CITATION NEEDED: Kwan et al. (2010).
Drug-resistant epilepsy. NEJM.]

**Research on channel file quality as a contributor to DRE outcome prediction:**
The quality of channel file organization — correct electrode grouping, accurate contact
localization, proper exclusion of bad contacts — is a foundational prerequisite for any
research attempting to identify biomarkers of DRE using intracranial EEG. Studies examining
network topology, high-frequency oscillation rates, or connectivity patterns as biomarkers of
the seizure onset zone all depend on accurate channel-to-anatomy mapping.
[RESEARCH CONTEXT ONLY — these biomarker approaches are investigational and not in clinical use]

**[EXPERT NOTE: The association between HFO (high-frequency oscillation) rates measured on
individual SEEG contacts and surgical outcome is an active research area. Studies report
higher HFO rates at contacts within the seizure onset zone and correlate complete resection of
HFO-generating contacts with better surgical outcomes. This research depends entirely on
correct contact labeling in the channel file. [CITATION NEEDED: HFO and surgical outcome
meta-analysis, e.g., Frauscher et al. or Jacobs et al.]]**

---

## Ethics Note

**Channel file as a clinical record:** In a research context using clinical SEEG or EEG
data, the channel file encodes the precise anatomical targeting decisions made by the clinical
team during electrode implantation. Researchers must understand that this data represents the
output of a clinical procedure performed on a patient with drug-resistant epilepsy, often
under general anesthesia, with real procedural risk. The respect owed to this data includes
accurate documentation, secure storage, appropriate de-identification, and use consistent
with the patient's informed consent.

**De-identification:** The fiducial-based coregistration and head shape fitting described in
this tutorial use head surface geometry that may be quasi-unique to an individual, raising
re-identification risks. Defaced MRIs (mentioned in the tutorial) address this concern for
imaging data but do not affect the channel file itself. Researchers should follow institutional
policies on de-identification of neuroimaging and electrophysiology data.

**Research vs. clinical use:** Any analysis conducted using the Brainstorm channel file
framework and described in this enrichment document is research-grade. The outputs of
MEG source imaging, SEEG connectivity analysis, or HFO detection in Brainstorm are not
clinically validated decision-support tools and must not be used as the basis for clinical
decisions without appropriate validation, regulatory approval, and clinical oversight.

**SEEG implantation risk disclosure:** SEEG implantation carries an approximately 1-2%
risk of clinically significant hemorrhage and a less than 1% risk of permanent neurological
deficit in published series.
[CITATION NEEDED: Mullin et al. (2016). Stereoelectroencephalography. Epilepsia — complication
rate meta-analysis]
This context is relevant because the research analyses enabled by the channel file ultimately
inform whether a patient's epilepsy is amenable to surgery — a life-altering decision.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary significantly.**
**The ILAE 2010 drug resistance definition applies to clinical classification by treating neurologists.**
