---
agent: epilepsy-clinician
source_tutorial: eventmarkers
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 7 — Event Markers

## Clinical Motivation

Event marking is the foundational act of clinical EEG interpretation. Before any analysis can
proceed — whether a simple spike count or a sophisticated connectivity characterization of the
epileptogenic network — a trained reviewer must define which moments in the recording are
clinically meaningful. This tutorial teaches the exact mechanics of that act within Brainstorm.

In clinical practice, epilepsy monitoring unit (EMU) recordings routinely span 5 to 14 days
of continuous video-EEG. A single patient admitted for pre-surgical evaluation may generate
hundreds of hours of raw signal. Efficient, reproducible event annotation is not a software
convenience: it is the gateway between raw electrophysiology and the clinical and research
conclusions that drive surgical decisions.

The event marking framework taught here — simple events for discrete time points, extended
events for duration-spanning phenomena, channel events for electrode-specific annotations,
and BAD segments for artifact exclusion — maps directly onto the annotation vocabulary used
by clinical neurophysiologists reviewing EMU recordings, SEEG recordings, or research
datasets from any acquisition platform.

**Where this fits in the pre-surgical evaluation workflow:**

- Phase I (non-invasive): scalp video-EEG is the primary data source. Technologists and
  neurophysiologists mark clinical seizure onsets, EEG seizure onsets, seizure offsets,
  interictal epileptiform discharges (IEDs), artifacts, state changes (wake/sleep), and
  clinical behaviors. These annotations drive seizure semiology analysis and localization.

- Phase II (invasive SEEG/ECoG): exactly the same annotation operations are performed on
  intracerebral recordings, but with far greater spatial resolution. An epileptologist will
  mark seizure onset zones (SOZ) on specific SEEG electrode contacts, propagation sequences,
  and high-frequency oscillations (HFOs) — all as channel events on individual channels.

This tutorial's Brainstorm mechanics are the research-context equivalent of that clinical
annotation workflow.

---

## Step-by-Step Clinical Notes

### Step 1: Lists of Events — Exploring Existing Markers

**Clinical relevance:** In a real EMU or SEEG recording, this step corresponds to the first
act of a neurophysiologist opening a long-term monitoring file: reviewing what annotations
already exist. Technologists and nurses place event markers in real time during monitoring —
push-button patient events, nursing notes about clinical behaviors, automated seizure detection
alerts, and time-locked video bookmarks. The clinician-reviewer then begins with this existing
annotation layer and supplements it with expert interpretation.

In research settings using archived EMU data, the inherited event structure may include
clinical annotations from the original monitoring but may lack the granularity needed for
research analysis (e.g., precise electrographic onset times rather than approximate clinical
onset times). Understanding how to read and navigate this inherited event list is the
prerequisite for all subsequent enrichment.

**Pre-surgical evaluation phase:** Phase I (scalp video-EEG review) and Phase II (SEEG/ECoG
review). Identical workflow at both phases; electrode count and spatial resolution differ.

**Syndrome-specific notes:**
- Temporal lobe epilepsy (TLE): seizure events may cluster during sleep transitions; reviewing
  the event list rapidly identifies whether the monitoring captured habitual events.
- Frontal lobe epilepsy (FLE): seizures are often brief (15-40 seconds), nocturnal, and
  hypermotor. An event list with many short nighttime events is a characteristic FLE pattern.
  [EXPERT NOTE: Brief FLE seizures can be missed by automated detectors tuned for longer TLE
  seizures; manual review of overnight pages is essential.]
- MRI-negative epilepsy: the event list is often the starting point for identifying subtle
  focal slowing or HFOs that require specialized analysis; without careful annotation, these
  signals are lost.

**Drug resistance context:** Not directly applicable to this step. However, the total seizure
burden visible in the event list — including IED frequency and seizure clustering patterns —
is part of the clinical data informing drug resistance assessment. Drug resistance classification
uses the ILAE 2010 definition: failure of adequate trials of two tolerated, appropriately chosen
antiseizure drug schedules to achieve sustained seizure freedom. The event list is never itself
a diagnostic tool for drug resistance; it is raw data requiring clinical interpretation.
[EXPERT NOTE: ILAE 2010 drug resistance criteria are clinical, not EEG-based.]

---

### Step 2: Adding Events — Manual Annotation

**Clinical relevance:** Manual event annotation during EEG review is among the most consequential
acts in pre-surgical epilepsy evaluation. The neurophysiologist is, in effect, generating the
labeled dataset from which all downstream analyses derive their validity. Errors in annotation
propagate into every subsequent analysis: wrongly marked seizure onset times lead to incorrect
source localization results; missed IEDs lead to underestimates of IED burden.

In clinical EEG review, the following event types are routinely added manually:

1. **Electrographic seizure onset (ESO):** The earliest clear EEG change associated with the
   seizure, often distinct from the clinical onset. ESO localization is one of the primary
   goals of pre-surgical evaluation. In scalp EEG, ESO may be obscured by muscle artifact;
   in SEEG, ESO is typically identifiable to within one or two electrode contacts.
   [EXPERT NOTE: The distinction between ESO and clinical onset is critical — surgical
   outcomes research examines whether the resection includes the ESO territory.]

2. **Clinical seizure onset:** Time of first detectable behavioral or subjective change,
   often marked by the patient (push button), nurse, or reviewing clinician. In SEEG practice,
   the delay between ESO and clinical onset provides information about the extent of the
   SOZ and the speed of propagation to symptomatogenic cortex.

3. **Seizure offset:** Termination of the seizure, both clinical and electrographic. The
   post-ictal period following offset can have important localizing value (post-ictal
   suppression, post-ictal slowing).

4. **Interictal epileptiform discharges (IEDs):** Spikes, sharp waves, and spike-wave
   complexes occurring between seizures. IED distribution informs the irritative zone — a
   broader concept than the SOZ, though the two often overlap. IED burden and morphology
   differ by syndrome and across sleep-wake states.

5. **Clinical annotations:** Notes about patient behavior, posture, speech, automatisms —
   all linked to specific time points. These feed into seizure semiology analysis.

**Pre-surgical evaluation phase:** Phase I and Phase II. Manual annotation is a daily activity
in both phases.

**Syndrome-specific notes:**
- TLE: IEDs are classically anterior-temporal and independent bilateral discharges raise
  questions of bilaterality; careful per-side annotation is essential.
- FLE: rapid propagation means that the ictal EEG pattern may be bilaterally synchronous
  within seconds; the ESO annotation time must be precise.
- FCD: IEDs associated with focal cortical dysplasia may be very focal and high-amplitude
  on SEEG; careful channel-event annotation (Step 5 below) is required.

**Drug resistance context:** IED counts and seizure frequency from annotated events contribute
to research characterizing drug-resistant epilepsy, but these are investigational uses. IED
frequency as a standalone biomarker of drug resistance is not in clinical use.
[CITATION NEEDED: IED burden and drug resistance — investigational research context]

---

### Step 3: Extended Events — Duration-Spanning Annotations

**Clinical relevance:** Many of the most clinically important events in epilepsy recordings
span a finite time window rather than a single moment. Brainstorm's extended event type is the
correct tool for all of the following:

- **Seizure duration:** from ESO to electrographic offset. Seizure duration has clinical
  significance (status epilepticus threshold, post-ictal assessment) and research value
  (network engagement time).

- **Sleep stage annotation:** N1, N2, N3, and REM epochs are extended events. Sleep staging
  is important in epilepsy because seizure occurrence and IED rate vary substantially by sleep
  stage. Some epilepsies (FLE, Lennox-Gastaut) are strongly sleep-related.
  [EXPERT NOTE: Formal sleep staging uses standard AASM criteria and is performed by trained
  sleep technologists; automated staging in research pipelines should be validated against
  expert scoring for clinical datasets.]

- **Ictal and peri-ictal analysis windows:** When analyzing ictal connectivity or source
  localization, the researcher defines an analysis window spanning the ictal period. This
  window is an extended event.

- **State changes:** Periods of drowsiness, activation procedures (hyperventilation,
  photic stimulation), and medication changes that affect the recording can be marked as
  extended events to allow state-stratified analysis.

The key technical constraint — that a group cannot mix simple and extended events — maps
onto a useful clinical annotation discipline: keep seizure onset markers (simple events) in
a separate group from seizure duration windows (extended events). This separation allows
independent navigation of onset times and extraction of full seizure epochs.

**Pre-surgical evaluation phase:** Phase I and Phase II.

**Syndrome-specific notes:**
- TLE: typical seizure duration 60-120 seconds; extended event annotation captures the full
  ictal and post-ictal periods for network analysis.
- Status epilepticus monitoring: the entire ictal period may span hours; extended event
  annotation with precise start/end times is essential for treatment response assessment.
  [UNCERTAIN: Status epilepticus monitoring protocols vary considerably by center and may
  not follow the same annotation conventions described here]

---

### Step 4: Bad Segments — Artifact Management in Epilepsy Recordings

**Clinical relevance:** Epilepsy monitoring recordings are among the most artifact-contaminated
datasets in clinical neurophysiology. Sources of artifact that are especially prevalent in the
EMU context include:

- **Ictal motor artifact:** Generalized tonic-clonic seizures and hypermotor frontal seizures
  produce massive electromyographic and movement artifact that can completely obscure the EEG.
  Paradoxically, the most clinically important part of the recording (the seizure itself) is
  often the most artifact-contaminated.

- **Electrode artifact:** In SEEG, individual electrode contacts can develop impedance issues
  or noise; in scalp EEG, lead-off artifacts are common in long-term monitoring.

- **Environmental interference:** EMU environments include infusion pumps, call bells, and
  nurse workstations; 50/60 Hz interference and medical equipment artifacts are routine.

- **Post-ictal state:** The immediate post-ictal period may show high-amplitude slow activity
  or suppression; while clinically meaningful, this can interfere with analyses targeting
  background or interictal activity.

A critical clinical-research decision point: should ictal segments be marked as BAD (excluded
from all analyses) or as a dedicated ictal event group (analyzed separately)? The correct
answer depends on the research question:

- For interictal connectivity or background analyses: mark ictal and peri-ictal periods as
  BAD to prevent contamination.
- For ictal network analysis: mark ictal periods as a named extended event group (e.g.,
  "SEIZURE") and mark only non-informative artifact windows within the seizure as BAD.

[EXPERT NOTE: In clinical SEEG recordings, it is common practice to maintain three parallel
annotation layers: (1) clinical event types, (2) bad segments due to artifact, and (3) state
annotations. Mixing these into a single event list reduces analytical flexibility downstream.]

**Pre-surgical evaluation phase:** Phase I and Phase II. Artifact management is more nuanced
in Phase II (SEEG) because the high-amplitude intracranial signals and depth-electrode-specific
artifacts differ from scalp EEG.

**Syndrome-specific notes:**
- Hypermotor FLE seizures: nearly always associated with severe motion artifact on scalp
  EEG; only SEEG recording can capture the ictal onset pattern reliably during the seizure.
- Generalized epilepsies: bilateral synchronous artifact during absence or myoclonic jerks
  requires careful distinction between ictal signal and artifact.

---

### Step 5: Channel Events — Electrode-Level Annotation in SEEG

**Clinical relevance:** Channel events are the single most important feature of this tutorial
for SEEG-based pre-surgical evaluation research. The entire goal of SEEG Phase II evaluation
is to identify which specific electrode contacts are involved in seizure initiation and early
propagation — and this identification happens through channel-level annotation.

**Seizure Onset Zone (SOZ) marking:** The epileptologist reviewing SEEG recordings annotates
the first contact(s) showing ictal discharge as channel events. This creates a spatially
explicit record of the SOZ that can be related to the electrode implantation atlas, the MRI,
and the planned resection. In Brainstorm research workflows, SOZ contacts identified by
channel events feed into:
- Connectivity analyses comparing SOZ vs. non-SOZ channels
- Source-space projections of seizure onset activity
- Network analyses of the epileptogenic zone

**High-frequency oscillation (HFO) marking:** HFOs — ripples (80-250 Hz) and fast ripples
(250-500 Hz) — are a proposed biomarker of epileptogenic tissue. HFO marking is performed
as channel events on specific SEEG contacts where visual or detector-assisted review identifies
HFO activity. This is an active research area; HFO-guided resection strategies are under
investigation but are not yet standard clinical practice.

[EXPERT NOTE: HFO detection and marking is highly operator-dependent and equipment-dependent.
Automated HFO detectors have high false-positive rates; expert visual validation of automated
detections remains the standard in research settings. See review literature for detection
criteria and interrater reliability data.]
[CITATION NEEDED: HFO as biomarker of epileptogenic tissue — see Jacobs et al. and Zijlmans
et al. review papers for context; specific citation details to be verified]

**Interictal discharge propagation mapping:** Individual IEDs can propagate rapidly across
SEEG contacts. Marking the sequence of contact involvement as channel events — or as a series
of simple channel events with relative timing — allows propagation network analysis. This
approach is investigational; it generates hypotheses about the irritative zone extent and
connectivity, but outcome prediction from these analyses requires prospective validation.

[DISCLAIMER: RESEARCH AND EDUCATION ONLY. Channel-event-based SOZ localization in research
pipelines does not replace the multidisciplinary epilepsy team review required for clinical
surgical decision-making. Research findings from connectivity analyses of SEEG data must
not be used as standalone clinical recommendations.]

**Pre-surgical evaluation phase:** Phase II (SEEG/ECoG) primarily. Channel events are also
used in Phase I scalp EEG for field distribution analysis (marking which scalp channels
show phase reversal for dipole localization), but this application is less systematic.

**Syndrome-specific notes:**
- MRI-negative FCD: channel events marking subtle rhythmic discharge onsets and HFOs on
  specific contacts may provide the only localizing information when structural MRI and
  FDG-PET are non-contributory. This is the clinical scenario where SEEG channel-level
  annotation delivers the greatest diagnostic value.
- TLE with hippocampal sclerosis: SOZ annotation typically localizes to hippocampal contacts
  (depth electrode contacts in the mesial temporal structures); the spatial specificity of
  channel events allows precise hippocampal vs. neocortical onset distinction.
- Rasmussen encephalitis and hemispheric epilepsy: channel events may span an entire
  hemisphere; annotation patterns showing progressive hemispheric involvement support
  the diagnosis.

---

### Step 6: Custom Keyboard Shortcuts — Efficient Long-Recording Annotation

**Clinical relevance:** A standard long-term monitoring admission generates 120-336 hours of
continuous EEG. Even at high-speed review (common practice: 30-60 seconds per page at
10-15 mm/second paper speed equivalent), reviewing a full admission requires many hours.
Custom keyboard shortcuts reduce the cognitive load and time cost of annotation.

The full-page mode — assigning a key to mark a 30-second epoch — directly mirrors standard
sleep scoring workflows used in clinical polysomnography. The same approach applied to
epilepsy monitoring allows rapid annotation of:
- Awake vs. sleep epochs (for state-stratified IED analysis)
- Artifact-contaminated pages (rapid BAD-segment creation)
- Periods of medication administration or behavioral changes

[EXPERT NOTE: In centers with large research datasets, consistent annotation shortcut
configurations across all analysts on a project are essential for inter-rater reliability.
Documenting the shortcut configuration used is a component of research methods reporting.]

**Pre-surgical evaluation phase:** Phase I (long-term scalp EEG review) and Phase II
(SEEG review, which is typically shorter in duration but denser in clinically relevant events).

**Syndrome-specific notes:** Sleep-related epilepsies (FLE, NFLE, Lennox-Gastaut) benefit
most from efficient sleep staging annotation, making the full-page shortcut mode particularly
valuable for these datasets.

---

### Step 7: Saving Modifications — Data Stewardship and Reproducibility

**Clinical relevance:** In pre-surgical evaluation research, the annotation file is a primary
research data artifact. It represents hours of expert neurophysiologist time and encodes
clinical judgments that are the foundation of all subsequent analyses. Proper saving and
version management of annotation files is a research integrity issue.

Brainstorm's non-destructive annotation model — storing all events in the database link file
while leaving the original raw recording untouched — is appropriate for research settings
because it allows:

1. Multiple analysts to independently annotate the same recording (inter-rater reliability
   studies require this).
2. Annotation revisions without data loss.
3. Traceability: the original recording remains unmodified, satisfying data provenance
   requirements.

[EXPERT NOTE: For clinical data shared across institutions or used in multi-center research,
the exported event file (File > Export all events) should be archived alongside the raw
data. The database-internal .mat annotation file alone is not portable without the
Brainstorm database structure.]

The notes field on individual events (Right-click event > Edit notes) is underutilized but
clinically important: it allows free-text clinical observations to be embedded directly in
the annotation (e.g., "patient reported aura — epigastric rising sensation", "nurse noted
right hand automatisms", "HFO confirmed on filtered display"). This capability transforms
the event file from a simple timestamp list into a structured clinical observation record.

**Pre-surgical evaluation phase:** Applies to all phases and all annotation sessions.

---

## Video-EEG Event Synchronization for Pre-Surgical Evaluation

A dimension not explicitly addressed in the Brainstorm tutorial but critical in clinical
practice is the synchronization between EEG event markers and video recordings.

In clinical EMU practice, video and EEG are acquired on a synchronized system with a shared
time base. Event markers in the EEG file are directly linked to video timestamps, allowing
the reviewing neurophysiologist to observe both the electrographic and behavioral (semiological)
correlates of every marked event simultaneously.

In research workflows using archived clinical data in Brainstorm:

- Video timestamps, if available, should be preserved as event notes or a parallel event
  group to maintain the video-EEG linkage.
- Semiological annotations (ictal behavior sequence descriptions) are best recorded as
  notes on the clinical onset marker.
- The temporal sequence of semiological features — the "seizure semiology" — provides
  independent localizing information that complements the EEG channel-event SOZ annotation.

[UNCERTAIN: Brainstorm does not natively integrate video display; video-EEG synchronization
in a Brainstorm research workflow requires external video review synchronized manually or
via timestamp comparison. This workflow is not described in the tutorial source material.]

[EXPERT NOTE: In SEEG Phase II evaluation, the video semiology often evolves over the first
10-30 seconds of the seizure as activity propagates from the SOZ through the symptomatogenic
network. Precise channel-event annotation of the propagation sequence, combined with the
video semiology timeline, constitutes the core of SEEG interpretation.]

---

## HFO Detection and Event Marking: Research Context

High-frequency oscillations have been proposed as a biomarker of the epileptogenic zone since
the early work of Bragin, Engel, and colleagues in the 1990s-2000s. The current research
landscape includes:

- **Ripples (80-250 Hz):** Occur in both normal and pathological tissue; field distribution
  and coupling to slow waves are used to distinguish physiological from pathological ripples.
- **Fast ripples (250-500 Hz):** More strongly associated with epileptogenic tissue in most
  published series; rarely observed in normal hippocampus in humans.
- **HFO-guided resection:** Retrospective and some prospective studies suggest that including
  HFO-generating tissue in the resection is associated with better seizure outcomes.

[CITATION NEEDED: HFO-guided resection outcomes — Jacobs J et al. (2010) and subsequent
series; specific citations to be verified from primary literature]

All of the above is investigational. HFO-guided resection is not standard practice at most
centers as of the knowledge cutoff date of this document. HFO marking in Brainstorm as
channel events represents the first step in any research pipeline investigating this approach.

**RESEARCH CONTEXT ONLY — HFO analysis is not in routine clinical use for surgical planning.
Individual patient outcomes vary. All outcome statistics require citation verification.**

---

## Surgery Outcome Evidence Base

The event annotation steps described in this tutorial are upstream of, not directly predictive
of, surgical outcomes. However, the quality and accuracy of event annotation determines the
validity of all downstream analyses that are studied in relation to outcomes.

Key published research contexts where event annotation quality is outcome-relevant:

- **SOZ localization accuracy and surgical outcomes:** Studies examining whether SEEG-defined
  SOZ contacts were included in the resection correlate resection completeness with Engel
  classification outcomes. Engel Class I (seizure freedom) rates for SEEG-guided surgery
  depend critically on accurate SOZ identification.
  [CITATION NEEDED: SEEG-guided resection outcomes — see Cardinale et al. and Rheims et al.
  series for context; specific citations to be verified]

- **IED zone resection and outcomes:** Several studies suggest that resecting the IED zone
  (requiring accurate IED channel-event annotation) correlates with better outcomes in some
  syndromes. This is investigational.
  [CITATION NEEDED: IED-guided resection — investigational, citation needed]

- **Engel Classification:** Class I = seizure freedom (Ia: completely free; Ib: non-disabling
  auras only); Class II = worthwhile improvement; Class III = worthwhile improvement doubtful;
  Class IV = no improvement.

- **ILAE Outcome Scale:** 1 = completely seizure free; 2 = up to 3 seizure days/year; 3 = at
  least 50% reduction in seizure days; 4 = less than 50% reduction to 100% increase; 5 = more
  than 100% increase; 6 = death.

[DISCLAIMER: Seizure freedom is not equivalent to cure. Epilepsy requires lifelong management.
Outcomes vary substantially by syndrome, patient selection, center experience, and surgical
technique. Published outcome statistics reflect selected series and may not generalize to
individual patients. All outcome data must be interpreted by qualified epileptologists in the
context of individual clinical evaluation.]

---

## Drug Resistance Research Context

ILAE 2010 Drug Resistance Definition (for reference when interpreting annotated datasets):
"Failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug
schedules (whether as monotherapy or in combination) to achieve sustained seizure freedom."
[Kwan P et al. (2010). Definition of drug resistant epilepsy. Epilepsia. CITATION TO BE VERIFIED]

Approximately 30% of people with epilepsy develop drug-resistant epilepsy (DRE).
[CITATION NEEDED: prevalence estimate — Kwan et al. 2010 or subsequent population studies]

Event-annotated SEEG and scalp EEG data contribute to DRE research through:

- IED frequency and distribution as candidate biomarkers (investigational, not clinical)
- Seizure clustering patterns and their relationship to treatment response (investigational)
- Network analyses derived from annotated events, examined for features distinguishing
  drug-resistant from drug-sensitive epilepsy (investigational)

All such applications are research-only. The ILAE 2010 drug resistance criteria are applied
clinically by neurologists based on medication history, not on EEG annotation features.

---

## Ethics Note

Event annotation of clinical epilepsy recordings raises specific ethical considerations
relevant to researchers using this tutorial's skills:

1. **Clinical data vs. research data:** Annotated clinical EEG files from EMU admissions are
   identifiable health information. Any use in a research pipeline must comply with applicable
   data governance regulations (HIPAA in the US, PIPEDA/provincial health privacy laws in
   Canada, GDPR in Europe). De-identification of metadata does not de-identify the EEG signal
   itself; clinical event annotations may contain protected health information in notes fields.

2. **Annotation quality and downstream harm:** In a research-to-clinical translation context,
   poorly annotated datasets produce unreliable models. Researchers applying event-annotation-
   derived results to clinical questions must acknowledge the annotation quality limitations
   of their dataset.

3. **Inter-rater reliability:** Single-annotator event labels carry individual bias. Research
   papers reporting SOZ localization from annotated SEEG data should document inter-rater
   reliability coefficients where feasible.
   [EXPERT NOTE: Inter-rater reliability for IED marking is moderate even among experts;
   for HFOs it is lower. This is a known limitation of event-annotation-based research.]

4. **Annotator identity:** In clinical data archives, the original annotating neurophysiologist's
   identity and experience level are relevant to research validity but may not be accessible
   to researchers using de-identified datasets. This should be acknowledged as a limitation.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research series; individual results vary substantially.**
**All HFO, IED, and SOZ research applications described here are investigational.**
