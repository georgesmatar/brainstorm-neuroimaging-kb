---
agent: connectivity-expert
source_tutorial: eventmarkers
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 7 — Event Markers

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.

---

## Connectivity Analysis Context

Tutorial 7 teaches event marker creation, organization, and management in Brainstorm.
On its surface this is a bookkeeping and annotation task. From a connectivity analysis
perspective, however, this tutorial is the foundational gating step for virtually every
event-related connectivity measure in the entire pipeline. Every connectivity window,
every epoch definition, every condition contrast, and every artifact exclusion decision
begins with the event marker infrastructure described here.

The tutorial engages with connectivity concepts in three ways:

1. **Epoch boundary definition.** Event markers delineate the time windows passed to
   coherence, PLV, PAC, and Granger estimators. The precision and biological validity of
   those windows directly determines the validity of connectivity estimates.

2. **Condition labeling.** Event groups (standard, deviant, button in the tutorial's
   auditory experiment) create the multi-condition structure required for task-evoked versus
   resting-state connectivity contrasts.

3. **Artifact exclusion.** BAD segment markers prevent contaminated data from entering
   connectivity matrices, which are highly sensitive to high-amplitude transients and
   non-neural signals.

The tutorial does not itself compute any connectivity metric. It builds the annotation
scaffold on which all subsequent connectivity analyses rest.

---

## Step-by-Step Expert Notes

### Step 1: Lists of Events — Exploring Existing Markers

**Connectivity perspective.**
The event list (standard: 200, deviant: 40, button: 40) defines the trial structure of
the experiment. Each event group will become a separate condition in any subsequent
connectivity analysis. The ratio of trial counts matters: with 200 standard and 40 deviant
trials, a spectral coherence estimate computed over deviant trials has approximately
sqrt(200/40) = sqrt(5) ≈ 2.24 times greater variance than the same estimate over standard
trials, all else being equal. Connectivity estimators generally improve in stability with
more trials; 40 trials is workable for coherence but may be marginal for higher-variance
measures such as Granger causality or PAC.

[EXPERT NOTE: The minimum trial count for reliable connectivity estimation depends on the
measure and frequency band. For coherence in the gamma band (>40 Hz), 40 trials may be
insufficient without additional spectral averaging. For PDC/DTF with MVAR model orders
of 10-30, at least 50-100 trials per condition is a commonly cited informal rule of thumb.
No universal consensus exists on minimum trial counts. [CITATION NEEDED: systematic study
of connectivity estimate reliability vs. trial count]]

**Volume conduction / reference note.**
Not directly applicable at this annotation step. However, the event structure review stage
is the appropriate moment to confirm whether the recording uses a common reference, a
linked-mastoid reference, or a Laplacian derivation — because reference choice will
determine which phase-based connectivity metrics (PLV vs. PLI vs. wPLI) are most
appropriate downstream.

**Epilepsy network application.**
In epilepsy monitoring, the "event list" contains qualitatively different entries:
seizure onsets, seizure offsets, interictal discharge occurrences, clinical annotations
(e.g., aura, behavioral change), and stimulation triggers. Reviewing this list at the
start of analysis is directly analogous to a clinical reader surveying the full record
before beginning connectivity analysis. Research suggests [UNCERTAIN: replication
status varies across centers] that connectivity analyses restricted to interictal periods
defined by event markers can characterize the persistent epileptic network architecture
even in the absence of seizures.

**Graph theory integration.**
Not applicable at this step. Node and edge definitions in a graph-theoretic analysis
are determined by electrode placement (Tutorial 4) and connectivity computation (Tutorial 24),
not by event listing. However, the set of event groups identified here determines how many
separate connectivity graphs will be computed (one per condition).

---

### Step 2: Adding Events

**Connectivity perspective.**
Manually added events extend the set of trial types available for connectivity analysis.
The key connectivity principle engaged here is the distinction between:

- **Stimulus-locked connectivity:** connectivity computed in epochs time-locked to a
  stimulus marker (e.g., standard tone onset). Captures task-evoked synchrony. The epoch
  window choice — how many milliseconds pre- and post-event — determines what mixture of
  baseline and response-period connectivity is captured.

- **Response-locked connectivity:** epochs locked to the button-press event (the "button"
  group in this tutorial). Response-locked analysis captures the network state immediately
  preceding and following a motor decision, which may differ substantially from
  stimulus-locked windows.

- **Resting-state vs. task-evoked connectivity:** If an experimenter adds "eyes open" or
  "eyes closed" extended event markers, those define resting-state intervals. Connectivity
  measures computed over these intervals reflect baseline network architecture rather than
  stimulus-evoked changes. The mathematical framework (coherence, PLV, AEC) is identical;
  only the epoch selection changes. Resting-state connectivity is generally estimated over
  longer windows (tens of seconds to minutes), allowing spectral estimates at lower
  frequencies where longer time segments are required for adequate frequency resolution.

[EXPERT NOTE: Frequency resolution of a spectral connectivity estimate is 1/T where T is
the epoch duration in seconds. For delta-band (1-4 Hz) connectivity, a minimum epoch of
approximately 1 second is needed for 1 Hz resolution, but longer epochs of 4-10 seconds
are common in practice. This creates a fundamental tension with event-locked analysis:
short peri-stimulus windows improve temporal specificity but degrade spectral resolution.]

**Volume conduction / reference note.**
Manually marked events (e.g., interictal discharges visible on a specific channel) may
reflect a genuine local generator or a volume-conducted far-field signal. When these events
are later used to define epochs for connectivity analysis, the analyst must bear in mind
that apparent "coherence" between channels at the time of a discharge could reflect shared
volume-conducted activity rather than true network synchrony. Imaginary coherence (Im(Cxy))
and wPLI are preferable metrics precisely in these cases.

**Epilepsy network application.**
Manually marked interictal epileptiform discharges (IEDs) on SEEG or scalp EEG form their
own event group and enable IED-locked connectivity analysis. Research suggests that
connectivity patterns locked to IED events differ from background connectivity and may
reflect the epileptic network's transient activation. [CITATION NEEDED: IED-locked
connectivity studies, e.g., work from Bartolomei and colleagues on SEEG IED propagation]
[UNCERTAIN: whether IED-locked connectivity reliably identifies the seizure onset zone
across patient populations — results appear center- and methodology-dependent]

---

### Step 3: Extended Events

**Connectivity perspective.**
Extended events are the primary tool for defining analysis windows in connectivity research.
The two key use cases are:

1. **Ictal connectivity windows:** Extended events marking seizure onset to offset define
   the time series segments submitted to ictal connectivity analysis. Within-seizure
   connectivity estimates characterize seizure network recruitment and propagation.
   The stationarity assumption of most connectivity estimators (coherence, MVAR-based
   Granger, PDC) is severely violated during seizure onset, when signals transition
   from background to ictal activity. Time-varying connectivity methods (sliding-window
   coherence, wavelet-based PLV, Kalman-filter MVAR) are more appropriate for ictal
   data. [EXPERT NOTE: Sliding window analysis introduces a bias-variance trade-off:
   shorter windows improve temporal resolution but increase estimator variance. A common
   choice for gamma-band coherence during seizures is 0.5-1 second windows with 50%
   overlap, but this is empirical and not standardized.]

2. **Resting-state analysis windows:** Extended events marking artifact-free rest periods
   define long contiguous segments for resting-state functional connectivity. AEC
   (Amplitude Envelope Correlation) and broadband coherence are well-suited to these
   longer windows.

**Mathematical note on epoch definition.**
An extended event with onset t_start and offset t_end defines a data segment of length
T = t_end - t_start seconds. For an MVAR model of order p estimated from this segment
at sampling rate f_s, the number of data points available is N = T * f_s, and the number
of free parameters is p * n_channels^2 where n_channels is the number of simultaneously
modeled channels. The rule of thumb N > 10 * p * n_channels^2 is sometimes cited as a
minimum for stable MVAR estimation [UNCERTAIN: this rule has limited formal justification
and varies by author]. For 64-channel EEG at 1000 Hz with model order 20, this requires
T > 10 * 20 * 4096 / 1000 ≈ 819 seconds — clearly impractical for many ictal events.
This is why MVAR-based connectivity for high-density arrays is typically computed on
smaller ROI-level source estimates (scouts, from Tutorial 23) rather than sensor space.

**Volume conduction / reference note.**
For ictal extended events, high-amplitude rhythmic activity during seizures can produce
apparent coherence between distant electrodes via volume conduction that is unrelated to
network connectivity. This is a particular concern for scalp EEG ictal recordings.
Imaginary coherence and wPLI remain the safest choices.

**Epilepsy network application.**
The Epileptogenicity Index (EI, Bartolomei et al.) is computed from ictal time-frequency
representations within extended event windows. [CITATION NEEDED: Bartolomei F et al.,
original EI paper] The EI quantifies how early and how strongly a region activates during
seizure onset. Extended event markers for ictal segments are the prerequisite for EI
computation. Studies report that nodes with highest EI correspond to putative seizure
onset zones, though this remains an investigational research finding. [UNCERTAIN: EI has
been validated primarily in the Marseille group's patient cohort; replication data from
independent centers is limited as of knowledge cutoff]

---

### Step 4: Bad Segments

**Connectivity perspective.**
BAD segment exclusion is arguably the single most connectivity-critical step in this
tutorial. Connectivity measures are quadratic (products of complex spectra, products of
envelopes, or products of MVAR model terms) and therefore scale as the square of signal
amplitude. A single high-amplitude artifact — muscle burst, electrode pop, movement —
can corrupt the entire connectivity matrix for the epoch containing it, and potentially
for adjacent epochs through spectral leakage.

Specific failure modes when BAD segments are not properly marked:

- **Coherence inflation:** A shared artifact (e.g., a movement artifact affecting all
  channels simultaneously) produces spurious coherence across all channel pairs at all
  frequencies, because the shared transient dominates the cross-spectral density Sxy(f).

- **PLV inflation:** High-amplitude artifacts lock the instantaneous phase estimate,
  artificially inflating PLV even between anatomically unrelated channels.

- **Granger causality bias:** Non-stationary artifact segments violate the stationarity
  assumption of VAR models. The resulting model will be misspecified, producing spurious
  directed connectivity estimates.

- **PAC spurious coupling:** High-frequency broadband power increases (muscle artifact,
  electrode noise) spuriously inflate the amplitude of the "high-frequency" signal in PAC
  estimates, producing false phase-amplitude coupling.

[EXPERT NOTE: Even with careful BAD segment marking, it is good practice to inspect the
distribution of epoch-level connectivity estimates (e.g., trial-by-trial coherence) and
reject statistical outliers before computing condition-level averages. A single missed
artifact can distort a group-level connectivity result.]

**Epilepsy network application.**
In epilepsy research, BAD segment management requires particular care because:

1. Ictal periods are simultaneously the most scientifically interesting segments AND
   the most artifact-contaminated (muscle, electrode saturation, movement). Researchers
   must decide whether ictal segments are BAD (excluded from interictal analysis) or
   form their own event group (used for ictal-specific connectivity analysis).

2. Peri-ictal periods (within ~30-60 seconds of seizure onset or offset) show altered
   connectivity that may or may not reflect true network changes versus post-ictal
   suppression artifacts. Marking these as BAD is conservative; analyzing them separately
   is an alternative approach. [UNCERTAIN: no consensus on optimal peri-ictal exclusion
   window; practices vary widely across published studies]

3. High-frequency oscillation (HFO) detection — a common epilepsy network research goal —
   is very sensitive to muscle artifact in the same frequency range (80-500 Hz). BAD
   segments during movement or EMG contamination are critical to HFO analyses.

---

### Step 5: Channel Events

**Connectivity perspective.**
Channel-level events provide a spatially specific annotation that has direct implications
for network analysis. When a discharge is marked on channel X, this information can be
used to:

1. Define **seed-based connectivity analyses:** compute connectivity between the marked
   channel (the seed) and all other channels, characterizing the network of which it is
   part. This is a standard approach in epilepsy network research.

2. Identify **potential hub nodes:** channels with frequent channel-event annotations
   (many discharges) may be candidates for high-betweenness centrality or high-degree
   nodes in the epileptic network graph. [EXPERT NOTE: This is a hypothesis-generating
   heuristic, not a validated method. Discharge frequency on a channel does not directly
   equate to graph-theoretic hub status, which is computed from connectivity matrices
   not from event counts.]

3. Enable **channel pair-level connectivity windows:** if two channels both have event
   markers at similar latencies, the co-occurrence of channel events can be analyzed as
   a measure of functional coupling. However, manual co-occurrence analysis is not the
   same as quantitative connectivity estimation and should not be treated as equivalent.

**Volume conduction / reference note.**
Channel events marking discharges are particularly susceptible to a volume conduction
interpretation error: a discharge generator in one brain region may produce apparent
channel events on multiple nearby electrodes due to field spread, not due to multiple
independent generators. In SEEG, volume conduction is more spatially limited than in
scalp EEG (due to the insulating properties of bone and CSF), making channel-level
annotations more reliably indicative of local generators. [UNCERTAIN: the spatial spread
of SEEG signals depends heavily on electrode impedance, tissue properties, and generator
depth — a precise statement requires patient-specific information]

**Epilepsy network application.**
Channel events on SEEG recordings are the standard clinical and research tool for marking:
- Interictal epileptiform discharges (IEDs)
- High-frequency oscillations (HFOs: ripples 80-250 Hz, fast ripples 250-500 Hz)
- Seizure onset on individual contacts
- Early propagation events on non-onset contacts

Research suggests that contacts with frequent HFOs and IEDs, marked as channel events,
overlap substantially with the seizure onset zone as defined by ictal recordings.
[CITATION NEEDED: Jacobs et al. on HFO and SOZ; Staba et al. on ripples]
These annotations directly seed the connectivity-based SOZ localization pipeline:
contacts with frequent channel events become candidate "hub" nodes in graph analyses.
[EXPERT NOTE: The hub hypothesis of epilepsy — that SOZ nodes have elevated betweenness
centrality or degree in the inter-ictal network — has mixed support across studies.
Some groups report hub-like properties of SOZ nodes; others find the opposite (SOZ nodes
as peripherally connected). This inconsistency may reflect differences in connectivity
measure, frequency band, and patient population. Treat hub hypothesis claims as
investigational.]

---

### Step 6: Custom Keyboard Shortcuts

**Connectivity perspective.**
This step is primarily an annotation efficiency tool. Its indirect relevance to
connectivity analysis is twofold:

1. **Inter-rater reliability:** Rapid keyboard-based annotation reduces the cognitive load
   on the annotator, potentially improving consistency. For connectivity research, the
   reproducibility of event annotations across raters is a known but understudied source
   of variability. [UNCERTAIN: inter-rater reliability of manual EEG event marking and
   its propagated effect on connectivity estimates has not been formally characterized in
   the literature to the author's knowledge]

2. **Full-page mode and long-window connectivity:** Full-page mode creates non-overlapping
   30-second extended events, which is directly useful for defining long resting-state
   windows for AEC or low-frequency coherence analysis. A 30-second window yields 1/30 ≈
   0.033 Hz frequency resolution — adequate for delta and above, but not for infra-slow
   oscillations below ~0.05 Hz.

**Epilepsy network application.**
In long-term epilepsy monitoring unit (EMU) recordings of many hours, efficient keyboard
annotation is essential. The resulting dense event structure enables quantitative analyses
of IED rate over time, circadian variation in network connectivity, and pre-ictal
connectivity changes relative to seizure onset events.

---

### Step 7: Saving Modifications

**Connectivity perspective.**
Saving event annotations to the database link file (data_0raw_*.mat) is a pipeline
integrity requirement for connectivity analysis. Unsaved annotations that are later lost
can:

- Remove all epoch boundary definitions, making re-analysis impossible without repeating
  the full annotation.
- Remove BAD segment definitions, silently allowing artifact-contaminated data into
  connectivity matrices in future analysis sessions.
- Create irreproducibility: if connectivity results were computed on an annotated version
  of the file that was subsequently lost, the exact analysis cannot be reproduced.

[EXPERT NOTE: For reproducible connectivity research, it is strongly recommended to export
event annotations to an external file (File > Export all events) in addition to saving
to the database link. This creates a human-readable, format-independent backup and
enables sharing annotations between analysis platforms (e.g., importing into MNE-Python
or EEGLAB for cross-software validation).]

**Epilepsy network application.**
Long-term preservation of epilepsy monitoring annotations is a practical research
requirement: clinical re-analysis, second-opinion review, and multi-site data sharing
all depend on annotation integrity. Non-destructive storage in the database link (without
modifying the original .ds file) is consistent with good data stewardship practices.

---

## Key Connectivity Concepts Introduced

| Concept | Formula / Definition | Limitations | Epilepsy Use |
|---|---|---|---|
| Event-locked connectivity window | Epoch [t_event + t_pre, t_event + t_post] submitted to connectivity estimator | Window length determines frequency resolution (delta_f = 1/T); short windows improve temporal specificity but reduce spectral resolution | IED-locked, seizure-locked, HFO-locked connectivity analysis |
| Resting-state vs task-evoked connectivity | Same connectivity estimator (e.g., coherence, AEC) applied to rest-period vs peri-stimulus epochs | Assumes stationarity within the epoch; resting state often requires longer windows | Interictal resting-state connectivity graphs; comparison to task-modulated connectivity |
| BAD segment exclusion | Epochs overlapping BAD events are excluded from connectivity computation | If BAD marking is incomplete, artifact-driven spurious connectivity enters the matrix silently | Excluding ictal/peri-ictal periods from interictal connectivity analysis |
| Seed-based connectivity | Connectivity between one designated seed node (channel with frequent events) and all others | Seed choice is post-hoc and can be biased by the annotator's prior hypothesis about the SOZ | IED or HFO-marked contacts as seeds for epileptic network characterization |
| Epoch stationarity assumption | Most connectivity estimators assume signal statistics (mean, variance, spectral density) are constant within the epoch | Violated during seizure evolution, IED propagation, and state transitions | Critical limitation for ictal connectivity; motivates time-varying methods |
| Trial count and estimator variance | Variance of coherence estimate scales approximately as (1 - C^2)^2 / N_epochs | Low trial counts (e.g., 40 deviant trials) produce noisier connectivity estimates | Rare seizure types or low-frequency IED rates limit trial counts for reliable estimation |

---

## Multimodal Connectivity Integration Notes

### Functional-Structural Connectivity Integration

Event markers defined in Tutorial 7 ultimately feed functional connectivity matrices
(Tutorial 24 in the pipeline). Those functional matrices can be directly compared to
structural connectivity derived from diffusion MRI tractography (outside Brainstorm's
core tutorials, but within scope of the workspace's long-term objectives). Specifically:

- **Structural-functional coupling:** A positive correlation between FA-weighted structural
  connectivity and task-evoked functional coherence is expected in many frequency bands.
  Regions connected by large white matter tracts tend to show stronger coherence.
  Deviations from this expected coupling (high functional connectivity between structurally
  disconnected regions) may indicate common-driver effects or volume conduction artifacts.

- **Epileptic network overlay:** Channel events marking IEDs and HFOs, combined with
  tractography-defined structural networks, enable the identification of which structural
  pathways carry epileptic activity. Research suggests [UNCERTAIN: replication limited]
  that structural connectivity along the SOZ-to-propagation-zone pathway is elevated
  compared to equivalent non-epileptic pathways.

### HED Tags and Multi-Study Meta-Analysis

HED (Hierarchical Event Descriptors) tags, introduced in this tutorial and applied via
CTagger, enable cross-study and cross-site meta-analyses of event-related connectivity.
When event markers carry standardized HED annotations, connectivity epochs can be pooled
across independently acquired datasets sharing equivalent experimental events. This is
particularly relevant for multi-center epilepsy research collaborations.

[EXPERT NOTE: HED tags are a promising standard but adoption in connectivity research
is still emerging as of 2026. Most published connectivity studies use study-specific event
coding rather than HED. The infrastructure built in this tutorial step is forward-looking.]

### Temporal Precision and Connectivity Bias

Event times are stored as round(t * sfreq) / sfreq — aligned to the nearest sample. For
connectivity analyses using narrow temporal windows (e.g., 200 ms peri-IED epochs), the
sampling frequency determines the maximum jitter of the epoch center relative to the true
biological event. At 1000 Hz, maximum jitter is 0.5 ms — negligible. At 250 Hz (common
for long-term monitoring), maximum jitter is 2 ms, which remains small relative to most
connectivity epoch lengths but could matter for very early sub-millisecond neural
synchrony analyses.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
Clinical decisions regarding epilepsy diagnosis, seizure onset zone localization, and
surgical candidacy require full clinical evaluation by qualified multidisciplinary teams.
