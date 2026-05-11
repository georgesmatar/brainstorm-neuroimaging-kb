---
agent: epilepsy-clinician
source_tutorial: multiplewindows
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 6 — Multiple Windows

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**All outcome statistics, research findings, and clinical observations cited here are from
published literature or established clinical practice frameworks. They do not constitute
recommendations for individual patient management. Consult qualified epileptologists and
neurosurgeons for all clinical decisions.**

---

## Clinical Motivation

Multi-window visualization is not merely a software convenience — it is a direct analog to
the multi-panel display used every day in clinical epilepsy monitoring units (EMUs) and
SEEG reading rooms. When a neurologist reviews a long-term video-EEG or SEEG recording for
pre-surgical planning, the display typically includes: a scrolling time-series panel spanning
all implanted electrodes, a simultaneous video feed, an anatomical montage reference, and
often a 3D electrode localization view. The ability to replicate this multi-panel environment
inside Brainstorm is what allows researchers to approach clinical-grade data review workflows.

For pre-surgical epilepsy research, this tutorial addresses a foundational question: "How do I
look at the right data in the right way, all at once?" That question underpins every aspect of
seizure onset zone (SOZ) localization, interictal discharge mapping, and network analysis. No
matter how sophisticated the downstream connectivity metric, its value depends on the
researcher's ability to visually inspect the raw signal in context — comparing regions,
comparing time epochs, and correlating with anatomy.

This tutorial fits at the earliest phase of the pre-surgical evaluation research pipeline. It
enables the researcher to set up a review environment before any processing occurs — the
equivalent of configuring an EMU workstation before beginning a monitoring admission.

---

## Step-by-Step Clinical Notes

### Step 1: Understand General Window Organization

**Clinical relevance:** In clinical EMU practice, the neurologist's workstation is physically
arranged so the recording software occupies one side of the screen while figures and video
occupy the remainder. Brainstorm mirrors this spatial logic. Researchers reviewing SEEG data
from epilepsy patients benefit from understanding this layout model because disorganized
figure placement is a genuine source of missed findings — a discharge visible in one montage
view can be visually buried if the review environment is cluttered.

**Pre-surgical evaluation phase:** Phase I (non-invasive, scalp EEG) and Phase II (invasive,
SEEG/ECoG) review workflows both benefit from disciplined window management.

**Syndrome-specific notes:** This is non-syndrome-specific but is most practically relevant for
SEEG review in patients with drug-resistant focal epilepsy being evaluated for resective surgery
or laser ablation (temporal lobe epilepsy, frontal lobe epilepsy, focal cortical dysplasia).

**Drug resistance context:** [EXPERT NOTE: Drug-resistant epilepsy (DRE) by ILAE 2010 definition
requires failure of two adequate, appropriately chosen antiseizure drug trials. Approximately 30%
of people with epilepsy develop DRE. [CITATION NEEDED: Kwan et al., 2010, Epilepsia] The
complexity of DRE pre-surgical workup — often requiring Phase II SEEG with many electrodes and
long monitoring periods — makes efficient multi-panel review environments especially important for
researchers.]

---

### Step 2: Explore Automatic Figure Positioning Layouts

**Clinical relevance:** The Weighted layout — where the time-series window receives the most
screen space — mirrors the primary display used in clinical SEEG review. In practice, a
reviewing neurologist allocates the majority of monitor space to the scrolling SEEG traces,
with a smaller panel for anatomical reference or 3D electrode location. Tiled layout is more
appropriate when performing side-by-side comparison of two recording epochs (for example,
an interictal and an ictal segment from the same patient), which is a fundamental task in
SOZ identification.

**Pre-surgical evaluation phase:** Both Phase I (scalp EEG review) and Phase II (SEEG review).
In Phase II SEEG studies, the reviewing neurologist will typically examine multiple seizures
from the same patient to identify a consistent SOZ pattern across ictal events. Side-by-side
epoch comparison using Tiled layout directly supports this.

**Syndrome-specific notes:**
- Temporal lobe epilepsy (TLE): SEEG review typically prioritizes mesial temporal contacts
  (hippocampus, amygdala, entorhinal cortex). A Weighted layout with the main time-series
  panel showing mesial temporal channels, and a smaller panel showing lateral temporal or
  frontal contacts for propagation monitoring, reflects standard clinical practice.
- Frontal lobe epilepsy (FLE): Rapid seizure propagation is a hallmark of FLE. Tiled layout
  enabling simultaneous viewing of frontal and temporal windows allows researchers to track
  propagation timing — a key variable in SOZ vs. propagation zone distinction.
  [UNCERTAIN: Precise clinical display conventions for SEEG review vary by center and
  attending neurologist preference; no universal standard display layout has been established
  in published literature.]

**Drug resistance context:** Not directly applicable at this layout step, but efficient layout
configuration is prerequisite to the detailed waveform review that characterizes DRE workups.

---

### Step 3: Open Multiple Views of the Same Data

**Clinical relevance:** This step is the most clinically substantive in the tutorial. The
ability to open two independent time-series figures from the same recording, each with a
different montage, directly replicates the bilhemispheric comparative review used in
pre-surgical epilepsy evaluation.

In SEEG practice, the implanting neurologist designs an electrode array targeting structures
predicted by the electroclinical hypothesis. During review, the reader must simultaneously
monitor:
- The hypothesized SOZ (e.g., mesial temporal contacts in suspected TLE)
- Contralateral homologous regions (to assess lateralization)
- Frontal or parietal contacts (to assess propagation)
- Any contacts adjacent to eloquent cortex (for safety margins)

Simultaneously displaying these montages in separate windows — each independently scrollable
and scalable — allows the researcher to replicate this multi-region comparative analysis
within Brainstorm.

[EXPERT NOTE: In clinical SEEG reading rooms, dedicated EMU software (e.g., Natus NeuroWorks,
Persyst, or proprietary hospital systems) supports multi-panel synchronized playback with video.
Brainstorm does not currently replicate synchronized video playback, which is a key limitation
for full replication of clinical review workflows. Brainstorm's strength is in the downstream
computational analysis enabled after visual review identifies epochs of interest.]

**Comparing interictal vs. ictal windows:** Opening one figure showing an interictal epoch and
a second showing an ictal epoch (from the same file or saved event markers) provides visual
context for amplitude scaling, frequency content comparison, and propagation pattern
assessment. This is directly relevant to the distinction between the irritative zone
(where interictal discharges arise) and the SOZ (where ictal activity begins) — two
overlapping but non-identical regions that are central targets of pre-surgical evaluation.
[CITATION NEEDED: Rosenow and Luders, 2001, Brain — foundational paper distinguishing SOZ from
irritative zone, symptomatogenic zone, and eloquent cortex]

**Pre-surgical evaluation phase:** Phase I (scalp EEG long-term monitoring) and Phase II
(SEEG/ECoG invasive monitoring). Multi-view display is used in both phases but is most
analytically powerful in Phase II where electrode contacts are localized to specific anatomical
structures.

**Syndrome-specific notes:**
- Focal cortical dysplasia (FCD): FCD often produces high-frequency oscillations (HFOs) and
  continuous epileptiform activity. Comparing ictal and interictal windows in FCD patients
  may reveal that the "interictal" state is itself highly abnormal, making epoch distinction
  more challenging than in TLE.
  [UNCERTAIN: The degree to which FCD produces near-continuous ictal activity varies with
  FCD subtype (ILAE classification Type I, II, III) and may not be visually apparent on
  standard SEEG display scales without HFO-band filtering.]
- MRI-negative epilepsy: In patients without a structural lesion on MRI (MRE), multi-window
  comparison of several seizures is especially important to establish a consistent SOZ pattern
  across events, since anatomical guidance for electrode placement is limited.
  [EXPERT NOTE: MRE represents the highest-complexity tier of pre-surgical workup and often
  requires the most detailed SEEG analysis. Research on network biomarkers in MRE — including
  connectivity metrics computed from SEEG — is investigational and not in clinical use.]

**Correlating with 3D electrode positions:** While Tutorial 6 uses MEG and EOG data for
demonstration, the same multi-window approach applies directly to SEEG data. The clinical
research workflow would include: one window showing SEEG time-series traces, and a second
window showing the 3D anatomical reconstruction with implanted electrode positions
(localized via post-implantation CT co-registered to pre-implantation MRI). This
simultaneously grounds each channel's signal in its anatomical location — a fundamental
requirement for SEEG interpretation.
[CONTENT GAP: Tutorial 6 does not demonstrate SEEG-specific multi-window workflows with
3D electrode localization. This capability is covered in later Brainstorm SEEG tutorials.]

---

### Step 4: Save and Restore User Setups

**Clinical relevance:** In a research environment where multiple patients' SEEG datasets are
reviewed using the same analytical framework, the User Setup feature provides a standardized
starting configuration. A researcher analyzing a cohort of TLE patients for a connectivity
study would benefit from a saved setup that opens: (1) a full SEEG time-series panel,
(2) a 3D electrode position view, and (3) a time-frequency or source map panel — every time
a new patient dataset is opened.

This standardization reduces operator variability, which is relevant to research
reproducibility. [EXPERT NOTE: Operator variability in manual SOZ identification from SEEG
is a known limitation of clinical and research practice. Standardizing the review environment
does not eliminate this variability but reduces one source of it.]

**Pre-surgical evaluation phase:** Research workflow standardization across Phase I and Phase II
datasets in a cohort study.

**Syndrome-specific notes:** Not syndrome-specific. Particularly valuable in multi-center
research collaborations where different sites use the same Brainstorm setup to review
harmonized datasets.

---

### Step 5: Apply Uniform Amplitude Scales

**Clinical relevance:** Amplitude comparison across time windows or between patients is a
meaningful clinical research variable in epilepsy. Uniform amplitude scaling enables:

1. **Pre- vs. post-treatment amplitude comparison:** Comparing ictal amplitude before and after
   antiseizure medication change can provide an indirect measure of treatment response.
   [UNCERTAIN: Ictal amplitude as a biomarker of antiseizure medication efficacy is not
   established as a validated clinical measure; this is a research observation only.]

2. **Interictal vs. ictal amplitude comparison:** Establishing the amplitude ratio of ictal
   discharges to interictal background is part of SEEG SOZ characterization in some research
   frameworks.
   [CITATION NEEDED: Quantitative SEEG amplitude analysis for SOZ characterization]

3. **Cross-patient cohort analysis:** When comparing averaged signal amplitudes across patient
   groups (e.g., surgical successes vs. failures), uniform scaling ensures visual comparisons
   are not artifacts of independent auto-scaling.

**Pre-surgical evaluation phase:** Relevant to Phase II SEEG analysis and post-surgical follow-up
recording comparison (research context).

**Syndrome-specific notes:** In TLE with hippocampal sclerosis (HS), ictal onset in the
sclerotic hippocampus often shows characteristic low-amplitude fast activity followed by
progressive amplitude increase. Uniform scaling that accommodates the initial low-amplitude
phase may help a researcher visually identify this pattern compared to the contralateral
non-sclerotic hippocampus.
[CITATION NEEDED: Bartolomei et al. on SEEG ictal patterns in TLE with HS]

**Drug resistance context:** Amplitude-based markers of DRE are investigational. No
amplitude measure derived from SEEG has been validated as a standalone biomarker of drug
resistance per ILAE 2010 criteria. All amplitude-based analyses in DRE research are
framed as exploratory. [ILAE 2010 definition: "Failure of adequate trials of two tolerated,
appropriately chosen and used antiseizure drug schedules (whether as monotherapy or in
combination) to achieve sustained seizure freedom." — Kwan et al., 2010, Epilepsia
[CITATION NEEDED: confirm full citation]]

---

### Step 6: Troubleshoot Graphic Bugs

**Clinical relevance:** Rendering artifacts that misrepresent waveform morphology are
a patient safety concern in clinical contexts and a data integrity concern in research.
A spike that appears "notched" or a seizure onset that appears "flat" due to a rendering
bug could lead a researcher to incorrect conclusions about the nature of the discharge.

[EXPERT NOTE: In a pure clinical review environment, EMU software is validated and
vendor-supported. Brainstorm is a research tool; rendering issues require the researcher
to verify findings by also reviewing data in a validated clinical platform when the data
has patient-level significance.]

**Pre-surgical evaluation phase:** Applicable at all phases as a data quality prerequisite.

---

## Surgery Outcome Evidence Base

This tutorial does not directly address surgical outcome prediction. However, the multi-window
review environment it enables is a prerequisite step for the analyses that research studies
link to surgical outcomes — specifically, accurate SOZ localization from SEEG data.

Published research on SEEG-guided surgical outcomes:
- Temporal lobe surgery with hippocampal sclerosis: approximately 60-70% Engel Class I
  (seizure freedom) outcomes at 1-2 years follow-up in published series.
  [CITATION NEEDED: Engel et al., meta-analysis; specific citation to be verified]
- Neocortical focal epilepsy (including FCD): approximately 50-55% Engel Class I outcomes,
  lower in MRI-negative cases.
  [CITATION NEEDED: Jobst and Cascino, 2015, Mayo Clinic Proceedings — or comparable meta-analysis]
- SEEG-guided surgery in MRI-negative epilepsy: variable outcomes, with some series reporting
  40-50% seizure freedom depending on SOZ localization confidence.
  [CITATION NEEDED: Cardinale et al. or equivalent SEEG outcome series]

**Engel Classification (defined):**
- Class I: Seizure freedom (Ia: completely free; Ib: non-disabling auras only)
- Class II: Worthwhile improvement
- Class III: Worthwhile improvement doubtful
- Class IV: No improvement or worsening

**ILAE Outcome Scale (defined):**
- 1: Completely seizure free
- 2: Up to 3 seizure days per year
- 3: 50% or greater reduction in seizure days
- 4: Less than 50% reduction to 100% increase
- 5: Greater than 100% increase
- 6: Death

**IMPORTANT:** Seizure freedom following surgery is not synonymous with cure. Epilepsy
treatment is a lifelong process. Many post-surgical patients require ongoing antiseizure
medication and neurological follow-up regardless of seizure outcomes.

**RESEARCH CONTEXT ONLY — outcomes vary by center, patient selection, syndrome, surgical
technique, and follow-up duration. No outcome estimate derived from published research should
be applied to individual patient prognosis.**

---

## Drug Resistance Research Context

Tutorial 6 does not directly address drug resistance biomarkers. The multi-window environment
it establishes is, however, foundational for the SEEG data review that feeds into DRE research
workflows. Relevant research framing:

- Network topology markers of DRE (e.g., graph-theoretic measures of functional connectivity)
  are under active investigation. [CITATION NEEDED: comprehensive review of DRE network biomarkers]
- Visual inspection of SEEG in DRE patients, enabled by multi-window display, is the starting
  point for identifying electrode contacts and time epochs to include in connectivity analyses.
- All biomarker research using SEEG in DRE is investigational. No connectivity or amplitude
  measure has been validated for clinical classification of drug resistance per ILAE 2010
  criteria. All such analyses are framed as research only.

---

## Ethics Note

Multi-window visualization of SEEG data in Brainstorm raises several ethical considerations
for researchers:

1. **Patient data privacy:** SEEG datasets contain highly sensitive neurological and
   potentially identifiable information. Multi-window workflows that facilitate export or
   screenshot of SEEG figures must be conducted under appropriate IRB/ethics approval with
   de-identification protocols in place.

2. **Research vs. clinical use boundary:** The multi-window layout in Brainstorm may visually
   resemble a clinical EMU review environment, but Brainstorm is not a validated clinical
   device. Researchers must not use Brainstorm-based reviews as the sole basis for clinical
   recommendations. Findings from Brainstorm analysis should be correlated with clinical
   readings performed on validated clinical systems.

3. **Operator training:** The ease with which multi-window environments can be configured
   does not substitute for formal training in SEEG interpretation. Researchers without
   clinical EEG/SEEG training should interpret waveform findings in collaboration with
   qualified epileptologists.

4. **Reproducibility:** Saved User Setups reduce variability but do not eliminate subjectivity
   in visual analysis. Research protocols should document display settings (amplitude scale,
   montage, filter settings) used during data review to support reproducibility.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
**All drug resistance biomarker content is investigational and not in clinical use.**
