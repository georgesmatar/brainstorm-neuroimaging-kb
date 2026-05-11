---
agent: eeg-seeg-expert
source_tutorial: eventmarkers
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 7 — Event Markers

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Signal Processing Context

Event markers are the connective tissue between raw electrophysiological recordings and
any downstream analysis. A continuous MEG, EEG, or SEEG recording by itself is a stream
of voltage samples; it is the event structure imposed on that stream — stimulus onsets,
response events, seizure markings, artifact annotations — that transforms it into a
scientifically interpretable dataset. Tutorial 7 addresses how Brainstorm represents,
creates, imports, and organizes event markers in continuous recordings.

From a signal processing perspective, this tutorial covers a deceptively important
problem: how do discrete time-stamped labels get placed accurately, stored reliably,
and consumed correctly by downstream processing steps (epoching, averaging, artifact
rejection)? Every inaccuracy in event timing, every mislabeled event, and every missed
artifact marker propagates forward through every subsequent analysis. In epilepsy
research, where seizure onset latency may be measured in tens of milliseconds and
interictal spike morphology is a primary research variable, the precision and
completeness of event annotation is not a bookkeeping detail — it is a fundamental
methodological requirement.

The tutorial uses an auditory evoked field (AEF) MEG dataset with pre-existing
stimulus trigger events (standard and deviant tones) and behavioral response events
(button presses). This experimental paradigm maps well to SEEG and scalp EEG
epilepsy datasets, where pre-existing clinical annotations (seizure onset labels from
the clinical monitoring system) occupy exactly the same structural position as the
AEF stimulus triggers.

---

## Step-by-Step Expert Notes

### Step 1: Lists of Events — Exploring Existing Markers

**What is actually happening (signal perspective):**
When Brainstorm opens a continuous recording link, it reads the event structure from
the data_0raw_*.mat file. These events may have originated from one of several physical
sources: (1) a dedicated trigger/stimulus channel in the raw recording (e.g., STI 101
in Elekta/NEUROMAG files, or UPPT001 in CTF .ds files), (2) digital event packets
embedded in the file header (as in Nihon Kohden .eeg or EDF+ annotations), or (3)
manual annotations added by previous users and saved to the database link.

[EXPERT NOTE: The CTF .ds format used in this tutorial stores trigger information
in dedicated digital channels (STI or trigger channels). Brainstorm reads these
at import time and converts them to the internal event structure. The physical
mechanism is a TTL (Transistor-Transistor Logic) pulse: the stimulation computer
asserts a 5V digital signal on one or more parallel port lines, encoding a decimal
event code as a binary pattern across those lines. Timing jitter on hardware TTL
triggers is typically sub-millisecond and is considered the gold standard for
event synchronization in MEG/EEG research.]

The three event groups in the tutorial dataset (standard: 200 events, deviant: 40,
button: 40) reflect a classic auditory oddball paradigm. The 5:1 ratio of standard
to deviant is the canonical oddball design and will produce the mismatch negativity
(MMN) component in the averaged ERP/ERF.

**Common mistakes:**
Assuming all events in a file were placed accurately at the true time of the
experimental event. In practice, trigger timing depends on the entire chain from
stimulus software to DAQ hardware to amplifier input. Psychtoolbox (used in this
tutorial) can introduce variable latency on non-real-time operating systems; this
is the subject of Tutorial 8 (StimDelays) and is a separate but directly related
problem.

**SEEG-specific notes:**
SEEG recordings from clinical long-term monitoring systems (e.g., Nihon Kohden,
Natus, Micromed) typically arrive with events annotated by the monitoring technician
or neurologist at the time of recording. These clinical annotations are embedded
in the file header as event labels and are read by Brainstorm at import. They are
structurally identical to the MEG stimulus events shown here but semantically very
different: they represent clinical judgments (seizure onset, seizure termination,
electrode adjustment) rather than controlled experimental stimuli. The same
interface used to navigate the 200 standard tone events is used to navigate 40
marked seizures across a 7-day SEEG recording.

**Epilepsy connection:**
In a presurgical SEEG workup, the equivalent of this step is the review of the
seizure inventory: how many seizures were recorded, what labels were applied by
the monitoring team, and which clinical event marks are available for analysis.
The event list interface in Brainstorm provides exactly this inventory view.

[EXPERT NOTE: Clinical monitoring systems vary in their event annotation
conventions. Some use purely numeric codes; others use free-text labels. When
importing SEEG data from clinical systems into Brainstorm, the first quality
control step is verifying that all expected clinical annotations are present and
accurately labeled in the Brainstorm event list. Discrepancies between the
clinical report (e.g., "3 seizures on day 2") and the Brainstorm event count
indicate an import or format-conversion problem that must be resolved before
any analysis proceeds.]

**Parameter tradeoffs:**
Page duration of 3 seconds is appropriate for MEG/EEG auditory paradigm review
where inter-stimulus intervals are on the order of 0.5-1.5 seconds. For SEEG
epilepsy review, page durations of 10-30 seconds are standard to visualize the
low-frequency temporal structure of seizure evolution. For HFO screening, page
durations of 1-2 seconds at high zoom are required.

---

### Step 2: Adding Events

**What is actually happening (signal perspective):**
Manual event creation places a time-stamped label at the current cursor position.
The time is stored as round(t * sfreq) / sfreq, aligning the event to the nearest
sample boundary. This is correct behavior: because all subsequent analyses operate
on sample-indexed data, sub-sample event precision is meaningless. The stored time
in seconds is exactly reconstructible from the sample index as t = sample_index / sfreq.

[EXPERT NOTE: Sample alignment of event times is critical for epoching precision.
If events were stored at arbitrary floating-point times that do not correspond to
exact sample boundaries, the epoch extraction would need to interpolate between
samples to create a consistent time axis. By aligning to sample boundaries at
storage time, Brainstorm ensures that all epochs extracted relative to an event
have an identical number of samples and an identical time axis. This is a subtle
but important implementation detail.]

**Common mistakes:**
The most common mistake in manual event marking in EEG/SEEG analysis is
inconsistency in the annotation criterion. If one reviewer marks interictal
spikes at the peak of the discharge and another marks at the visible onset of
the initial deflection, the resulting event latencies will differ by 20-80 ms
and any spike-triggered average computed from the pooled data will be broadened
or obscured. Annotation protocols must pre-specify the exact morphological feature
being marked (onset of fast component, peak of spike, onset of slow wave).

[EXPERT NOTE: In epilepsy spike analysis, there are two defensible marking
conventions: (1) mark at the peak of the spike (easily reproducible across
reviewers but does not reflect the true neurophysiological onset), and (2) mark
at the visually estimated onset of the first deflection (closer to the
neurophysiological event but more variable between reviewers). Neither convention
is universally adopted; studies must document which convention was used to allow
comparison across datasets. This inter-rater reliability problem is a known
methodological limitation in interictal spike research.]

**SEEG-specific notes:**
In SEEG, manual event marking serves a distinct purpose compared to scalp EEG.
Because SEEG depth electrodes are placed at specific anatomical targets, a channel
event (Step 5) marking a discharge on contact B'3-B'4 carries anatomical
information (the tissue sampled between those two bipolar contacts) that a
whole-recording event does not. For SEEG spike and seizure onset analysis,
channel events should always be preferred over global events.

[EXPERT NOTE: High-frequency oscillations (HFOs: ripples 80-250 Hz, fast ripples
250-500 Hz) in SEEG are detected and marked as events — either automatically by
detection algorithms or manually during visual review of high-pass filtered traces.
Each HFO is ideally represented as a channel event (attached to the specific SEEG
contact where it was detected) and ideally as an extended event (with start and
end times spanning the oscillatory burst). RESEARCH AND EDUCATION ONLY — HFO
analysis for surgical planning is investigational and should not be used for
clinical decision-making without involvement of a qualified epileptologist.]

**Epilepsy connection:**
Manual event marking is the primary data entry method for interictal epileptiform
discharge (IED) analysis in research settings. A trained reviewer watching the
continuous SEEG trace uses keyboard shortcuts (see Step 6) to mark each IED as
it appears. The resulting event list becomes the input for spike-triggered
averaging, IED rate calculations (events per minute), IED topographic distribution
analysis, and IED-triggered connectivity analysis.

**Parameter tradeoffs:**
The keyboard shortcut E enables rapid marking without menu interaction. For high-
density spike annotation sessions (e.g., reviewing a night of SEEG with hundreds
of IEDs per hour), this shortcut is essential. Using the right-click menu for each
spike would reduce annotation throughput by an order of magnitude and increase
reviewer fatigue.

---

### Step 3: Extended Events

**What is actually happening (signal processing perspective):**
Extended events store a [2 x N] matrix of times where row 0 is the start time and
row 1 is the end time of each event occurrence. This is the natural representation
for any phenomenon with temporal extent — seizures, sleep stages, artifact intervals,
interictal bursts, HFO envelopes.

The critical constraint noted in the tutorial — that simple and extended events
cannot be mixed within one group — has a clear signal processing rationale: downstream
analysis routines that iterate over events in a group need consistent dimensionality
in the times matrix. Mixing [1 x N] and [2 x N] representations in a single group
would require conditional logic in every consumer function and would create ambiguous
semantics (what is the "center" of a mixed group for epoch alignment purposes?).

**Common mistakes:**
A common mistake is creating a simple event (single time point) to mark a seizure
onset when the correct representation is an extended event spanning onset to
termination. This matters downstream: during epoching, a simple seizure onset event
generates a fixed-window epoch centered on onset, while an extended seizure event
can generate a variable-length epoch matching the true seizure duration. For ictal
connectivity analysis, variable-epoch extraction preserving the full seizure is
typically preferred.

[EXPERT NOTE: Seizure duration variability is large even within a single patient.
Focal seizures may last 30 seconds; secondarily generalized seizures may last 90
seconds or more. Using a fixed-epoch approach (e.g., always extract 60 seconds)
risks truncating long seizures or padding short ones with post-ictal noise. Extended
events preserve the true duration metadata and enable downstream tools to make
informed decisions about epoch length. This is particularly important for ictal
time-frequency analysis where the full seizure evolution from onset to termination
carries clinically relevant information.]

**SEEG-specific notes:**
In SEEG, extended events have several distinct use cases: (1) marking the full
ictal period from electrographic onset to termination for each recorded seizure;
(2) marking the seizure onset zone contacts as active during a defined time window;
(3) marking high-frequency oscillation bursts with their start and end; (4) marking
electrical stimulation artifact periods (if SEEG is combined with electrical
stimulation mapping). Each of these use cases benefits from the extended event
representation.

**Epilepsy connection:**
The extended BAD segment (Step 4) is the standard mechanism for marking ictal
periods that are to be excluded from interictal analyses. However, the same
extended event mechanism also enables the opposite: creating an event group
called "seizure" (not containing "BAD") with extended events spanning each ictal
period, then extracting those specific windows for ictal analysis. This dual use —
exclude vs. include — of the same extended event mechanism is fundamental to
epilepsy EEG/SEEG workflow design.

---

### Step 4: Bad Segments

**What is actually happening (signal perspective):**
BAD segment marking is the primary manual artifact rejection tool in Brainstorm.
Any event group whose name contains the string 'BAD' (case-sensitive) receives
the bad segment designation. Multiple BAD groups are allowed, enabling stratified
artifact classification. The BAD designation is consumed by epoching (Tutorial 15),
which flags any trial overlapping a BAD segment and excludes it from averaging
and analysis by default.

The naming convention (string match on 'BAD') is worth understanding as an
implementation choice. An alternative design would be a separate Boolean flag
on each event group. The string-matching approach offers more flexibility (any
name works as long as it contains 'BAD') but introduces a fragility: a group
named 'BAD_muscle_artifact' is treated identically to one named 'BAD_ictal'
from the perspective of trial rejection, even if the researcher intends them to
be treated differently in some analyses.

**Common mistakes:**
The most dangerous mistake is under-marking bad segments. In epilepsy datasets,
ictal and immediate peri-ictal periods contain profound electrode artifacts (high-
amplitude, broadband) that can contaminate subsequent epochs through several
mechanisms: (1) direct contamination if an epoch window overlaps the marked region;
(2) ICA decomposition contamination if the entire recording (including ictal
periods) is used to estimate ICA components; (3) baseline contamination if a
baseline period is not carefully verified as artifact-free.

[EXPERT NOTE: For interictal analyses in epilepsy SEEG data, a conservative bad
segment marking strategy is strongly recommended. This means marking not just the
electrographic seizure itself but also a peri-ictal buffer: typically 30-120
seconds before seizure onset (pre-ictal period, which may contain evolving
interictal activity different from the true baseline interictal state) and
30-120 seconds after seizure termination (post-ictal suppression period). The
appropriate buffer duration is dataset- and patient-specific and should be
justified in methods sections. [CITATION NEEDED: standardized pre/post-ictal
exclusion periods for interictal SEEG analysis]]

**SEEG-specific notes:**
SEEG recordings typically contain several additional categories of bad segments
beyond scalp EEG: (1) electrical stimulation artifact from cortical mapping
(direct electrical stimulation produces high-amplitude, slow artifact that can
last several seconds); (2) lead repositioning artifacts when electrode bundles
are moved; (3) depth electrode ringing artifact caused by movement of the metal
contacts in the magnetic field (relevant if combined MEG/SEEG is attempted,
which is technically challenging); (4) noise bursts from broken or high-impedance
contacts. All of these require dedicated BAD group labels for tracking.

**Epilepsy connection:**
A critical design decision in any epilepsy SEEG analysis is whether ictal periods
should be marked as BAD (excluded from interictal analysis) or as their own named
event group (included in ictal analysis). These are not mutually exclusive: the
same time windows can be represented as both a BAD_ictal group (consumed by
interictal epoching) and a seizure group (consumed by ictal epoching). Brainstorm's
multiple-BAD-group design explicitly supports this dual-labeling approach.

---

### Step 5: Channel Events

**What is actually happening (signal perspective):**
Channel events attach an event to a specific channel or set of channels within the
recording, as opposed to the global recording timeline. Internally, each event
occurrence in the sFile.events.channels cell array can hold a list of channel names
associated with that time point. When no channel is associated, the event is
interpreted as global (affecting all channels).

This is one of the most clinically important features of Brainstorm's event system
for epilepsy work. In scalp EEG and SEEG, epileptiform discharges are typically
not global — they are focal phenomena visible on a subset of electrodes, and the
spatial distribution of that subset is part of the primary scientific and clinical
data.

**Common mistakes:**
A common mistake is creating global events for phenomena that should be channel
events. Marking "spike" as a global event when the spike is visible only on
contacts B'3 and B'4 discards the focal information. In a research dataset with
thousands of spikes across many contacts, this spatial information is the primary
signal: the map of which contacts show IEDs defines the putative irritative zone,
which is a key variable in epilepsy surgical outcome research.

[EXPERT NOTE: RESEARCH AND EDUCATION ONLY — The irritative zone (region showing
interictal epileptiform activity) is one of several electrophysiological zones
considered in presurgical evaluation. Its relationship to surgical outcome is
complex and not fully established. Marking spikes as channel events to preserve
spatial information is a methodologically sound practice for research, but
clinical decisions about surgical resection boundaries must be made by a qualified
epilepsy surgical team.]

**SEEG-specific notes:**
Channel events in SEEG take on additional meaning because of the bipolar reference
convention. SEEG is typically reviewed and annotated in bipolar montage (where each
trace represents the voltage difference between two adjacent contacts, e.g., B'3-B'4).
A channel event marked on the trace "B'3-B'4" represents a discharge in the tissue
between those two contacts. This anatomical specificity — which bipolar pair, and
therefore which brain region — is exactly the localization information needed for
seizure onset zone delineation.

[EXPERT NOTE: When marking SEEG channel events for HFO or spike analysis, the
analyst should document whether events are being marked in the bipolar or
monopolar reference montage. Events marked in bipolar montage and those marked
in monopolar montage will have different spatial interpretations. For example,
a spike appearing on bipolar pair B'3-B'4 but not B'2-B'3 or B'4-B'5 is highly
localized to the tissue between B'3 and B'4. The same spike in monopolar reference
would appear on both B'3 and B'4 channels with similar amplitude. Bipolar marking
generally provides superior spatial specificity for focal epilepsy.]

**Epilepsy connection:**
Channel events enable construction of the IED spatial distribution map — which
contacts show spikes, how often, and with what morphology. This is a foundational
step in SEEG-based irritative zone delineation for epilepsy surgery research.
[RESEARCH AND EDUCATION ONLY — Surgical planning must involve a qualified
multidisciplinary epilepsy team.]

---

### Step 6: Custom Keyboard Shortcuts

**What is actually happening (signal perspective):**
This step implements configurable hotkeys (keys 1-9) that create events of a
specified type (simple, extended, or full-page) in a specified event group. The
full-page mode is particularly interesting: it creates an extended event spanning
the entire currently displayed page (typically 30 seconds) and automatically
advances to the next page, enabling rapid sequential annotation of long recordings
without manual scrolling.

**Common mistakes:**
The full-page advance mode can lead to annotation gaps if the reviewer's attention
lapses between pages. For sleep staging workflows where every 30-second page must
be labeled, the reviewer must maintain an unbroken review session or risk leaving
pages unmarked. A post-annotation completeness check (verifying that the entire
recording is covered by exactly one sleep stage event per page) is essential
quality control.

**Epilepsy connection:**
For interictal spike counting in epilepsy SEEG research, keyboard shortcuts are
essential. A typical night of monitoring at a hospital may yield 6-8 hours of
SEEG data. If an analyst is manually marking every visible IED, the throughput
requirement is high. Pre-configuring keys 1-5 for different spike morphologies
(e.g., 1=sharp wave, 2=spike, 3=spike-wave, 4=polyspike, 5=HFO) enables rapid
and consistent annotation without menu interaction.

[EXPERT NOTE: For inter-rater reliability studies of SEEG spike marking, all
raters should use identical keyboard shortcut configurations to prevent category
naming inconsistencies. If rater A uses key 1 for "spike" and rater B uses key 1
for "sharp_wave", the resulting event groups will have incompatible labels even
if both raters marked the same morphological features. Standardizing the annotation
interface is part of standardizing the annotation protocol.]

**Parameter tradeoffs:**
The 3 shortcut type options (Simple, Full page, Extended) map to three distinct
neurophysiological use cases. Simple events are for instantaneous events (spike
peaks, seizure onsets, response button presses). Extended events are for
duration-defined phenomena (HFO bursts, seizures, artifact intervals). Full-page
events are for categorical classification of non-overlapping temporal blocks
(sleep stages, behavioral states, recording quality ratings).

---

### Step 7: Saving Modifications

**What is actually happening (signal perspective):**
Brainstorm's non-destructive design means that no modification to event markers,
bad channel flags, or signal processing parameters (filters, projectors) is ever
written to the original raw recording file. All modifications are stored in the
database link file (data_0raw_*.mat). This is architecturally correct for
research workflows where the raw data is the ground truth and all derived
annotations should be separately versioned and auditable.

[EXPERT NOTE: The non-destructive annotation design has an important implication
for multi-site research and data sharing: the original raw recording (e.g., the
.ds directory for CTF data) can be shared with collaborators without any
modification, while the Brainstorm annotation (data_0raw_*.mat) can be shared
separately or kept locally. However, this also means that annotations are not
automatically visible in other analysis software that reads the raw file directly.
If a collaborator opens the same .ds file in a different MEG analysis package,
they will not see the Brainstorm event annotations unless those events were also
written back to the original file, which Brainstorm does not do by default.]

**Common mistakes:**
Not saving frequently during long annotation sessions. Brainstorm prompts to save
when closing, but a crash or accidental close during a multi-hour annotation
session can lose significant work. For SEEG epilepsy datasets where a single
annotation session may involve marking hundreds of IEDs across 8 hours of data,
regular manual saves (File > Save modifications) are essential.

**Epilepsy connection:**
Research reproducibility requires that event annotations be preserved and versioned.
In a multicenter epilepsy research study, the annotation file (data_0raw_*.mat
containing the event structure) is effectively a primary research data product —
as important as the raw recording itself. It should be treated with the same data
management rigor: backed up, version-controlled, and documented with provenance
information (who annotated, when, using what protocol).

---

## Key Signal Processing Concepts Introduced

**TTL trigger pulse (Transistor-Transistor Logic):** A digital electrical signal
used to communicate event timing between experimental control computers and
recording amplifiers. A TTL pulse is a rapid transition from 0V (low) to 5V (high)
and back, lasting typically 1-100 ms. The rising edge of the pulse defines the
event time. Hardware TTL triggers have sub-millisecond timing precision and are
the standard mechanism for inserting stimulus event markers into MEG and EEG
recordings from controlled experimental paradigms. [EXPERT NOTE: Software-based
triggers sent via USB or network interfaces have much higher and more variable
latency than hardware TTL, often 5-50 ms with unpredictable jitter. This is the
motivation for the stim delay correction covered in Tutorial 8.]

**Trigger channel:** A dedicated channel in the recording that carries digital
event codes encoded as TTL pulse patterns. In CTF MEG systems, this is typically
the UPPT001 channel. In Elekta/NEUROMAG systems, it is STI 101 or STI 014. In
BioSemi BDF recordings, trigger channels are labeled EXT or STATUS. Brainstorm
reads these channels at import and converts the encoded digital values into named
event groups. The event code (the decimal value represented by the binary
combination of active trigger lines at the time of the pulse) is decoded by
Brainstorm to determine which event group each pulse belongs to.

**Event jitter:** Variability in the time difference between the true onset of a
stimulus (e.g., the first air compression of an auditory tone) and the trigger
pulse that marks that stimulus in the recording. Sources of jitter include: sound
card latency (if the audio is output through a consumer sound card), operating
system scheduling variability (if the trigger is sent by software on a non-real-
time OS), cable propagation delays, and amplifier input latency. Jitter directly
broadens event-related average waveforms, reducing peak amplitude and temporal
resolution. [EXPERT NOTE: For auditory EEG studies, sound card latency can be
10-40 ms with jitter of several milliseconds. Psychtoolbox provides tools to
measure and correct this latency (see Tutorial 8), but residual jitter that
cannot be corrected will always be present. For stimulus-response studies where
latency precision of less than 1 ms is required, dedicated real-time hardware
trigger systems (e.g., using a photodiode monitoring the screen, or a piezoelectric
microphone monitoring the speaker) should be used instead of software triggers.]

**Photodiode trigger:** A light sensor attached to the recording amplifier's
trigger input that converts changes in screen luminance into TTL pulses. Because
the photodiode directly measures the physical stimulus (the light flash) rather
than the software command to produce it, photodiode triggers eliminate software
latency and provide sub-millisecond timing accuracy for visual stimuli. This is
the gold standard approach for visual evoked potential (VEP) research where
precise stimulus onset timing is required.

**Non-destructive annotation:** A data management design principle where all
analysis modifications (event markers, bad channel flags, filter settings) are
stored in separate metadata files rather than altering the original recording.
Brainstorm implements this via the database link file architecture. This preserves
the raw data integrity and enables multiple independent annotation passes on the
same recording without risk of data corruption.

**Sample-aligned event storage:** The practice of aligning event times to the
nearest sample boundary by computing t_stored = round(t * sfreq) / sfreq. This
ensures that the event time is exactly representable as an integer sample index,
preventing floating-point rounding inconsistencies in epoch extraction.

**HED (Hierarchical Event Descriptors):** A standardized, machine-readable
vocabulary for describing experimental events in a way that is both human-
interpretable and interoperable across different analysis tools and datasets.
HED tags annotate the semantic content of an event (e.g., "Sensory/Auditory/Pure-tone,
Participant-response/Button-press/Left") rather than just its label. HED is part
of the BIDS (Brain Imaging Data Structure) specification for EEG/MEG data.
[UNCERTAIN: extent to which HED tags are currently supported in downstream
Brainstorm analysis functions beyond display and export]

---

## Pitfalls Specific to Epilepsy Datasets

- **Ictal period contamination of interictal analyses:** If seizure periods are
  not marked as BAD before epoching, ictal activity will be included in interictal
  analyses. High-amplitude ictal discharges will dominate ICA decompositions,
  inflate connectivity estimates, and corrupt averaged waveforms.

- **Peri-ictal buffer omission:** Marking only the electrographic seizure and
  neglecting the pre-ictal and post-ictal periods leaves altered neural states in
  the "interictal" pool. Pre-ictal and post-ictal EEG/SEEG look different from
  true baseline interictal activity and will confound group comparisons.

- **Global events for focal discharges:** Marking SEEG spikes as global events
  rather than channel events discards the essential spatial localization
  information. Every SEEG spike should be a channel event.

- **Inconsistent annotation criterion across reviewers:** Without a pre-specified
  marking protocol (mark at peak vs. mark at onset), pooled annotations from
  multiple reviewers produce artificially broadened spike-triggered averages.

- **Forgetting to save:** Long annotation sessions that end in a crash lose all
  unmarked events. Save frequently using File > Save modifications.

- **Mixing event conventions from clinical and research systems:** Clinical
  monitoring systems (Natus, Nihon Kohden) use their own event labeling conventions.
  When these are imported into Brainstorm, the event labels may not match the
  research team's labeling schema. A translation step (renaming groups) must be
  performed and documented before any quantitative analysis.

- **Using HFO detection results as events without reviewing false positives:**
  Automated HFO detectors have non-trivial false positive rates, particularly on
  scalp EEG where muscle artifact can mimic the frequency and morphology of ripples.
  All automatically detected HFO events should be manually reviewed before being
  used as epoch definitions. [RESEARCH AND EDUCATION ONLY — HFO-based surgical
  planning is investigational.]

- **Treating all BAD groups identically in custom analysis scripts:** While
  Brainstorm's built-in tools treat all BAD-named groups identically, a custom
  MATLAB analysis script iterating over events may not. Scripts must either
  explicitly exclude all BAD groups or handle them conditionally per group name.

- **Annotation drift in long recording sessions:** During multi-hour manual SEEG
  annotation sessions, reviewer fatigue leads to gradual criterion drift — spikes
  that would have been marked in the first hour are missed in the fourth hour. For
  research applications, annotation sessions should be limited in duration and
  inter- and intra-rater reliability should be quantified.

---

## Expert Notes on Brainstorm Implementation

**Event storage architecture:** The sFile.events structure is an array of structs,
one per event group. Each struct contains: label (group name), color (RGB for
display), epochs (trial indices if the file is already epoched), times ([1xN] or
[2xN] depending on type), reactTimes (reaction times for response events), select
(display toggle), channels (cell array of channel name lists per occurrence), and
notes (free-text annotations per occurrence). This structure is passed by reference
to all I/O functions that read or modify events.

**Trigger channel reading:** File > Read events from channel invokes the trigger
channel reading pipeline. Brainstorm analyzes the digital channel values over time
and identifies state transitions (rising edges of TTL pulses). Each unique code
value becomes a separate event group. The threshold for detecting state transitions
[UNCERTAIN: exact threshold logic in Brainstorm's trigger channel parser — likely
based on absolute value change exceeding a defined threshold relative to the
channel's range] determines sensitivity to noisy trigger channels.

**Analog trigger detection:** File > Detect analog triggers addresses the case
where stimuli are recorded not via TTL digital pulses but via an analog signal
(e.g., a photodiode output, a microphone signal, or a speaker monitor signal)
on a regular recording channel. The detection algorithm finds threshold crossings
in the analog channel and converts them to events. This is the correct approach
for datasets where hardware TTL synchronization was not available or was unreliable.

**Event import from file:** File > Add events from file allows importing events
from external annotation files. [CONTENT GAP: the specific file formats supported
by this function (e.g., CSV, EDF+ annotations, custom text formats) are not
enumerated in the tutorial source. Clinical SEEG annotation files from major
monitoring systems are typically exported in proprietary text or CSV formats;
compatibility with Brainstorm's import function must be verified per system.]

**Non-destructive design constraint:** Because events are stored in the database
link file rather than the raw recording, event annotations created in Brainstorm
are not visible when the raw file is opened in other software (e.g., EEGlab,
Fieldtrip, or the clinical monitoring software). When a research workflow requires
interoperability across tools, events should be exported (File > Export all events)
to a format readable by the target tool, and the export step should be documented
in the methods.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
Event marker annotation practices described here are for research methodology
education. Clinical EEG and SEEG interpretation must be performed by board-
certified neurophysiologists and epileptologists.
