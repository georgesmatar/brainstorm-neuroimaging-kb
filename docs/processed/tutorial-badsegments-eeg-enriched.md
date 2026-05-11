---
agent: eeg-seeg-expert
source_tutorial: badsegments
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 14 — Additional Bad Segments

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Signal Processing Context

Tutorial 14 addresses one of the most consequential but least glamorous steps in any EEG or
SEEG preprocessing pipeline: the systematic identification and exclusion of time segments
corrupted by non-neural artifacts. The tutorial covers manual visual inspection, automated
amplitude/power-based detection, and the SSP-based correction pathway for persistent artifacts
such as eye saccades and SQUID jumps in MEG data.

From a signal processing standpoint, this tutorial sits at the boundary between raw data
quality control and all downstream quantitative analyses. Every connectivity metric, source
localization result, and statistical comparison depends on the assumption that the remaining
data samples reflect brain activity rather than movement, electrical interference, or equipment
malfunction. A single overlooked bad segment of one to two seconds can introduce systematic
bias into power spectral estimates, inflate or suppress coherence values between channels, and
generate spurious independent components during ICA or SSP decomposition.

For epilepsy datasets specifically — whether scalp EEG, intracranial ECoG, or SEEG depth
recordings — the stakes are higher than in typical evoked-potential studies. Ictal periods,
interictal epileptiform discharges, and high-frequency oscillations all appear as high-amplitude
or broadband events that overlap in time-frequency space with common artifact classes. The
decision of what to mark as bad versus what to preserve as a true signal of interest requires
electrophysiological judgment that no automated algorithm can fully replace.

---

## Step-by-Step Expert Notes

### Step 1: Manual Inspection of Recordings

**What is actually happening (signal perspective):**
The reviewer scrolls through the continuous raw recording in the Brainstorm time-series
viewer, visually parsing amplitude, morphology, and spatial distribution of signal
deflections across all channels simultaneously. The human visual system is being used as
a pattern-recognition engine to detect: (a) amplitude outliers relative to background
physiological noise floors; (b) morphologically anomalous waveforms (sharp rectangular
steps, spiky broadband bursts, smooth low-frequency swells); and (c) spatial patterns
that are inconsistent with known neural source topographies.

The tutorial recommendation to disable autoscale is critical from a signal processing
perspective. Autoscale normalizes the display to the peak amplitude within the current
viewing window. If a large artifact occupies part of the window, the background brain
signals will be compressed into the baseline, making the reviewer effectively blind to
moderate-amplitude contamination in adjacent time points. Maintaining a fixed voltage
scale allows consistent amplitude reference across the entire recording.

**Common mistakes:**
Beyond the autoscale error mentioned in the tutorial, a very common mistake is marking
too conservatively — accepting segments that contain subtle artifact because they "look
mostly okay." In MEG and scalp EEG, even partial contamination within a time window
biases power estimates upward in the affected frequency band. The correct approach is
to err toward rejection: mark the whole artifact plus a margin of at least 200-500 ms on
each side to capture ringing from adjacent filtering operations.

The opposite error is also possible: over-marking, particularly in epilepsy recordings,
where large-amplitude interictal spikes may be misidentified as artifact. Interictal
epileptiform discharges have a characteristic physiological morphology (sharp, asymmetric,
followed by a slow wave) and a reproducible scalp or depth topography. They are not bad
segments — they are the data of interest. [EXPERT NOTE: In epilepsy research, it is
standard practice to maintain separate annotation categories: "bad_artifact" for true
noise and "IED" or "spike" for interictal discharges. These serve completely different
purposes in downstream analysis.]

**SEEG-specific notes:**
In SEEG recordings, the visual inspection step has several additional complications not
present in scalp EEG or MEG.

First, SEEG electrodes are implanted within brain tissue, white matter, and cerebrospinal
fluid. The impedance environment differs dramatically across contacts depending on their
anatomical position. Contacts sitting in CSF-filled sulci or ventricles will show
systematically higher noise floors than contacts embedded in gray matter. What appears as
an "amplitude outlier" may simply reflect the local recording environment, not artifact.
[EXPERT NOTE: Establishing per-contact baseline noise floors before manual review is
good practice for SEEG datasets. A contact that is consistently 3-5x noisier than its
neighbors throughout the recording is likely a bad channel, not generating intermittent
bad segments.]

Second, SEEG recordings in presurgical epilepsy monitoring are long — typically one to
three weeks of continuous recording. Exhaustive manual review of the entire recording is
not feasible. Clinical practice typically focuses manual review on periods of clinical
events (captured by the nursing log and patient call button), seizure detections from
monitoring software, and a random sample of interictal periods. [EXPERT NOTE: For
research use of long-term SEEG recordings, it is acceptable and often necessary to use
automated artifact detection as the primary screening tool, with manual review reserved
for ambiguous cases and validation of the automated output.]

Third, patient movement during SEEG monitoring generates distinctive movement artifacts.
Unlike scalp EEG where electrode movement creates local channel-specific artifact, SEEG
electrode leads are tethered to a head-mounted connector block. Patient repositioning
in bed, turning, sitting up, or ambulating creates a brief broadband burst across all or
most SEEG channels simultaneously. These movement artifacts are typically 0.5 to 3
seconds in duration and are often preceded or followed by cable noise. They are
unambiguously non-neural and must be marked as bad segments. Nursing intervention
artifacts — staff touching the patient, adjusting equipment, drawing blood — follow a
similar pattern and are often logged in the nursing notes.

[EXPERT NOTE: In SEEG ictal recordings, patient movement during a seizure (ictal
automatisms, tonic posturing, hypermotor behavior) is a major confound. The seizure
itself is the signal of interest, but the movement artifact it generates may overlap in
time with the ictal discharge. Proper handling requires careful inspection of individual
electrode contacts remote from movement-sensitive leads to disambiguate neural from
movement-related signals. This is a situation where marking the entire period as a bad
segment would be scientifically incorrect — the seizure data must be preserved.]

**Epilepsy connection:**
RESEARCH AND EDUCATION ONLY. Manual bad segment marking is the primary quality gate
before any seizure or interictal spike analysis. In epilepsy MEG or EEG studies, the
manual review step should specifically flag: (a) ictal periods that require separate
analysis, not simple rejection; (b) peri-ictal periods (typically 30 seconds before
and after clinical seizure onset) where postictal suppression or preictal changes may
be of research interest; (c) periods of electrode bridging or gel spread that create
artifactual coherence between nearby channels.

**Parameter tradeoffs:**
Wider display windows (15-20 seconds) allow faster review and better detection of
low-frequency contamination (movement, slow drift) but compress morphological detail.
Narrower windows (2-5 seconds) reveal high-frequency artifact structure and waveform
morphology but slow the review process by 5-10 fold. A practical workflow is to use
wide windows for the initial pass, then zoom in on any flagged region to confirm
morphology before marking.

---

### Step 2: Automatic Artifact Detection

**What is actually happening (signal perspective):**
The Brainstorm automatic detector operates by bandpass filtering the continuous recording
into two frequency bands — 1-7 Hz and 40-240 Hz — and then computing a measure of signal
power or amplitude envelope within each band as a function of time (at 1-second resolution).
Time points where this measure exceeds a threshold determined by the sensitivity parameter
are flagged as bad. [UNCERTAIN: the exact statistical formulation of the threshold — whether
it is based on standard deviations from the mean, percentiles, or another criterion — is not
specified in the tutorial source.]

The choice of these two bands is principled from an artifact physics standpoint. Movement
and eye artifacts occupy the 1-7 Hz band because: (a) gross body movement generates slow,
high-amplitude voltage sweeps across all channels; (b) eye movements (saccades, blinks) are
driven by the corneoretinal dipole, which produces large-amplitude, spatially distributed
deflections in the delta-theta range; (c) dental or metallic implant artifacts in MEG produce
low-frequency field distortions. The alpha band (8-12 Hz) is deliberately excluded from the
low-frequency detector to prevent rejection of occipital alpha oscillations — a genuine neural
signal — which would massively inflate the false positive rate in awake recordings.

The 40-240 Hz band targets muscle (EMG) activity and sensor-level noise. Scalp EMG from
temporal and frontal muscles is broadband but typically shows highest power above 30-40 Hz.
SQUID sensor noise and electrode cable artifacts in MEG are also predominantly high-frequency.

**Common mistakes:**
Running automatic detection before completing SSP cleaning for cardiac and blink artifacts
(from Tutorial 13) is the most impactful sequencing error. Residual cardiac artifacts produce
periodic QRS-complex deflections that are large, broadband, and will be flagged by both
detection bands, generating hundreds of false positive bad segments. This is the tutorial's
stated prerequisite ordering for a precise signal processing reason.

A second common mistake is treating detected events as confirmed bad segments without manual
verification. The tutorial authors explicitly state that detected markers are "suggestions, not
actual reality." At sensitivity level 3, both false positives (true neural events flagged as
artifact) and false negatives (artifact epochs not detected) will occur.

**SEEG-specific notes:**
The automatic detector as described targets MEG/scalp EEG artifact profiles. For SEEG data
used in Brainstorm, several modifications to the interpretation are necessary.

The 1-7 Hz band will detect movement artifacts effectively in SEEG. However, ictal onset
patterns — particularly low-amplitude fast activity (LAFA) at seizure onset, which is
pathophysiologically important — occur in the 10-80 Hz range, not the low-frequency band,
so the low-frequency detector does not carry the same ictal/artifact confusion risk.

The 40-240 Hz band in SEEG recordings overlaps substantially with the ripple (80-250 Hz)
and fast ripple (250-500 Hz) frequency ranges that are the subject of intense epilepsy
research interest. [EXPERT NOTE: In SEEG datasets being analyzed for high-frequency
oscillations, the 40-240 Hz automatic detector output must be reviewed against HFO
annotations. Any HFO-containing segment flagged by this detector must be preserved, not
rejected. The two annotation layers serve opposite purposes: HFO events are the signal
of interest; the artifact detector flag is a warning to inspect, not an instruction to
discard. This is a critical distinction for SEEG HFO research workflows.]

[EXPERT NOTE: HFO analysis requires sampling rates of at least 1000 Hz, and commonly
2000-4000 Hz for reliable fast ripple detection. If the SEEG dataset was recorded at
these high sampling rates, the 40-240 Hz band only captures the lower portion of the
HFO spectrum. Ripples extending to 250 Hz and fast ripples extending to 500 Hz may
partially escape this detection band, but the overlap region (80-240 Hz) still poses
the ictal/artifact disambiguation problem. HFO analysis is investigational and must be
labeled as such in any research publication.]

RESEARCH AND EDUCATION ONLY. HFO detection for epileptogenic zone identification is
currently investigational. No HFO-based analysis output from automated tools constitutes
a clinical recommendation.

**Epilepsy connection:**
The 40-240 Hz detection band directly conflicts with the HFO analysis band. This conflict
is manageable but requires explicit handling: either run HFO analysis before bad segment
marking and preserve any HFO-containing period, or run automatic detection with
conservative sensitivity (4 or 5) to minimize false rejection of high-frequency neural
events, followed by manual verification of every flagged segment.

For interictal analyses using scalp EEG in epilepsy (e.g., spike mapping, source
localization of IEDs), the automatic detector should be run after spike marking to ensure
that the 1-7 Hz detector does not flag the slow wave component of interictal spikes as
movement artifact. Interictal spike slow waves are in the 1-4 Hz range and can be
detected by the low-frequency band.

**Parameter tradeoffs:**
Sensitivity 1 (most sensitive): maximizes detection rate, produces many false positives,
appropriate for initial exploration or very noisy datasets where any detected epoch will
be manually reviewed before rejection. Sensitivity 5 (most conservative): minimizes false
positives, misses moderate artifacts, appropriate when data quantity is limited and every
epoch is precious (e.g., rare seizure recordings, short presurgical SEEG). Sensitivity 3
(default): reasonable compromise for typical research MEG/EEG datasets with adequate
trial counts.

---

### Step 3: Marking Detected Events as Bad Segments

**What is actually happening (signal perspective):**
This step is a metadata operation: converting event timestamps from a neutral annotation
into a category that Brainstorm's epoching engine recognizes as an exclusion criterion.
The underlying signal data is not modified. The bad segment markers are stored alongside
the recording and are queried at epoch extraction time; any trial whose time window
overlaps with a bad segment marker by even one sample is excluded from analysis.

The naming convention (prefix "bad_") is the implementation mechanism in Brainstorm. This
is logically equivalent to a boolean exclusion mask over the time axis of the recording.

**Common mistakes:**
The most consequential error here is marking the wrong event group as bad, or failing to
mark the correct one. A related error is marking the unreviewed automatic detection output
directly as bad without manual inspection, which may discard HFO events, interictal
spikes, or seizure onset segments in epilepsy recordings.

A second error is forgetting to apply the bad segment designation before epoching. If the
event groups remain as neutral annotations (not prefixed with "bad_" and not marked via
the menu), the epoching step will include contaminated trials silently, with no warning
to the user.

**SEEG-specific notes:**
In long-term SEEG monitoring datasets, the cumulative volume of bad segments may be
substantial — particularly during nighttime recordings when patient movement is frequent,
during seizure clusters, or following nursing interventions. [EXPERT NOTE: It is good
practice to compute and report the percentage of the total recording marked as bad
segments in any SEEG research publication. Typical acceptable thresholds in the
literature vary but values above 30-40% of total recording time marked as bad should
prompt re-examination of the recording setup and electrode integrity. [CONTENT GAP: No
quantitative guidance on acceptable rejection percentages is provided in the tutorial
source.]]

Bad segment marking in SEEG also intersects with the distinction between bad channels
and bad segments: a bad channel is excluded for all time (electrode malfunction,
impedance failure, short-circuit between contacts, or anatomical placement outside brain
tissue); a bad segment is excluded for a specific time window while all channels are
otherwise good. These are orthogonal exclusion criteria. A channel can be good during
most of the recording but show a brief artifact at a specific time point — this would be
a bad segment on that specific channel, not a globally bad channel. [EXPERT NOTE:
Brainstorm's bad segment system as described in this tutorial applies the bad segment
to all channels simultaneously, rejecting the entire multi-channel epoch. For
channel-specific time-limited artifacts in SEEG (e.g., a single contact showing a
momentary impedance spike), the correct action may be to mark that contact as bad for
that time window only — a more granular operation than global bad segment marking.
[UNCERTAIN: whether Brainstorm supports channel-specific bad segment masks as opposed
to recording-wide bad segments; the tutorial does not specify this capability.]]

**Epilepsy connection:**
The bad segment exclusion propagates to every downstream analysis step. For connectivity
analyses in epilepsy research (coherence, phase-locking value, Granger causality), the
presence of artifact in even a small fraction of trials can create spurious connectivity
estimates that exceed true neural connectivity by an order of magnitude. The consistent
application of bad segment marking before any connectivity computation is a non-negotiable
data quality requirement.

---

### Step 4: Advanced Saccade SSP Projector Application

**What is actually happening (signal perspective):**
Signal Space Projection (SSP) for saccade artifacts follows the same mathematical
framework as for blink artifacts (Tutorial 13): the covariance matrix of the signal
during identified saccade events is computed, its principal eigenvector (first principal
component) is extracted, and a projection operator is constructed that removes any
signal variance aligned with that spatial direction from all subsequent data. The
projection is applied instantaneously to every time sample in the recording, not just to
identified artifact events.

The saccade artifact has a distinctive MEG topography driven by the ocular current dipole
rotating with horizontal eye displacement. In scalp EEG, horizontal saccades produce a
characteristic step deflection at the frontal electrodes, with opposite polarity at left
versus right frontal leads. The first principal component of the saccade covariance matrix
captures this topographic pattern.

The critical prerequisite — renaming events to "saccade" and reviewing them against the
HEOG channel before computing the SSP projector — ensures that the projector is estimated
from clean saccade events. If non-saccade events contaminate the covariance estimation
window (e.g., muscle bursts, SQUID jumps), the computed projector will capture a mixture
of artifact topographies rather than a pure saccade pattern, reducing its effectiveness
and potentially removing brain signals.

**Common mistakes:**
Including non-saccade events in the SSP training set is the primary technical error. A
saccade artifact in MEG has a specific signature: a step-function change in HEOG
amplitude coinciding with the broadband deflection in frontal MEG sensors. Any event
without a clear HEOG step is not a saccade and should not be included.

Over-application of SSP — using more than the first one or two components — removes
additional variance from the data, which may include genuine neural signals. The tutorial
recommends using only the first component for saccade correction, which is consistent
with the single dominant topography of the horizontal saccade artifact.

**SEEG-specific notes:**
SSP projectors for eye artifact removal are not used in SEEG recordings in the same way
as in scalp EEG or MEG. SEEG depth electrodes are placed intracranially and are not
directly affected by the surface potential changes from the corneoretinal dipole. Eye
movements do not produce the large-amplitude artifact in SEEG contacts that they produce
in scalp electrodes. [EXPERT NOTE: This is one of the advantages of SEEG over scalp EEG
for studying frontal lobe activity — the frontal electrode contamination from eye
movements that plagues scalp EEG is largely absent in SEEG depth recordings. However,
if a SEEG recording also includes simultaneous scalp reference electrodes, those surface
contacts will show eye artifact and should be handled accordingly.]

**Epilepsy connection:**
In epilepsy studies with limited trial counts — particularly for rare seizure events or
for evoked potential paradigms in patients with frequent movements — data preservation
through SSP correction is preferable to trial rejection. A well-estimated saccade SSP
projector can recover usable data from time segments that would otherwise require
rejection, effectively increasing the usable dataset size. This consideration is most
relevant for scalp EEG or MEG epilepsy studies, not for SEEG.

**Parameter tradeoffs:**
Using more SSP components increases artifact suppression at the cost of removing
additional neural signal variance. The tradeoff follows a diminishing returns curve:
the first component removes the dominant artifact direction; subsequent components
may capture residual artifact but also increasingly capture true neural activity. For
saccade correction, one component is typically sufficient. The verification step
(re-running artifact detection after SSP and confirming reduction in flagged events)
is the correct empirical approach to confirm the projection is working without
over-suppression.

---

### Step 5: Handling Elekta-Neuromag SQUID Jumps

**What is actually happening (signal perspective):**
A SQUID (Superconducting Quantum Interference Device) magnetometer operates by maintaining
a superconducting loop in a flux-locked loop. Occasionally, thermal or electrical
perturbations cause the flux-locked loop to jump by one or more flux quanta — producing
an instantaneous step-function change in the sensor output that is entirely
non-biological. The step amplitude is typically large (hundreds of femtotesla to several
picotesla) and the transition is nearly instantaneous (sub-millisecond), creating
broadband contamination across the entire recording bandwidth of the affected sensor.

The interaction with MaxFilter/SSS is the most clinically important aspect of SQUID
jumps for MEG epilepsy research. MaxFilter models the MEG field as a sum of spherical
harmonic basis functions (the internal and external signal subspaces). A step-function
artifact on one physical sensor propagates into all sensors after MaxFilter processing
because the reconstruction algorithm distributes the internal subspace signal back to
all sensor positions. A single unresolved SQUID jump can therefore corrupt the entire
sensor array, making post-MaxFilter correction very difficult or impossible.

**Common mistakes:**
The most critical error is applying MaxFilter to data that contains unresolved SQUID
jumps without first marking the affected channel as bad or the affected time period as
a bad segment. This sequencing error is irreversible — once the SQUID jump has been
spread by MaxFilter across all channels, there is no clean way to remove it from the
MaxFilter output. The correct workflow is: detect SQUID jumps → mark affected channel
or time period as bad → apply MaxFilter → proceed with remaining preprocessing.

Attempting SSP-based SQUID jump removal in Brainstorm may not be possible, as the
tutorial notes this capability was available in MNE-Python but not Brainstorm at the
time of writing. [VERSION - VERIFY CURRENT RELEASE] Users should confirm whether
current Brainstorm versions have added this functionality before attempting the
SSP approach.

**SEEG-specific notes:**
SQUID jump artifacts are specific to MEG superconducting sensor technology and do not
occur in SEEG recordings. SEEG uses standard bioamplifier technology operating at room
temperature, which does not have SQUID electronics and therefore cannot generate this
class of artifact. The analogous SEEG-specific channel artifacts are: (a) electrode
impedance spikes producing brief, large-amplitude transients on a single contact;
(b) short-circuit between adjacent contacts due to CSF bridging, producing artifactual
coherence; (c) broken wire in the electrode cable producing flat-line or oscillatory
noise on one or more contacts.

[EXPERT NOTE: SEEG electrode short-circuits between adjacent contacts are particularly
insidious because they create a false appearance of high coherence between those
contacts, which can mimic or mask true local synchrony. Any pair of adjacent SEEG
contacts showing coherence values near 1.0 across a broad frequency range should be
inspected for short-circuit artifact before the coherence result is interpreted
neurophysiologically.]

**Epilepsy connection:**
SQUID jump artifacts are most relevant to MEG-based epilepsy presurgical evaluation
studies. MEG is used in some epilepsy centers to non-invasively localize interictal
spike sources, supplementing or replacing invasive SEEG in some patients. In this
clinical research context, SQUID jumps occurring during interictal spike events could
either mask the spike or create a false spike-like topography after MaxFilter
processing, potentially misleading source localization results. RESEARCH AND EDUCATION
ONLY — MEG spike source localization for surgical planning is a research tool and
clinical decisions must be made by qualified medical teams.

---

## Key Signal Processing Concepts Introduced

**Bad segment** — A time interval marked as containing non-neural artifact in a continuous
recording. Implemented in Brainstorm through event markers with the "bad_" prefix or via
menu designation. All trials overlapping with a bad segment are excluded from epoching,
averaging, and other analyses. Distinguished from bad channels (which are excluded for the
entire recording duration) by their temporal specificity. The bad segment system applies
globally across all channels by default [UNCERTAIN: whether per-channel bad segment masks
are supported in Brainstorm].

**SQUID jump** — A step-function baseline artifact in MEG superconducting sensor recordings
caused by a flux quantum transition in the SQUID electronics. Produces instantaneous large-
amplitude steps that contaminate the entire frequency spectrum of the affected sensor.
Critically dangerous when MaxFilter/SSS processing is applied to data containing unresolved
SQUID jumps, as SSS distributes the artifact across the entire sensor array.

**Signal Space Projection (SSP)** — A spatial filtering technique that identifies the dominant
topographic pattern of an artifact class (via PCA of the artifact covariance matrix) and
removes that pattern from the data by projecting the signal onto the orthogonal subspace.
SSP is linear, fast, and effective when the artifact has a stable, reproducible spatial
topography. The risk is that it may suppress brain signals sharing topographic overlap with
the artifact. For epilepsy data, the concern is that a strong epileptiform discharge
topography might partially overlap with an artifact direction captured in an SSP projector,
causing partial signal distortion.

**MaxFilter/SSS (Signal Space Separation)** — Elekta Neuromag's proprietary algorithm
for MEG data. Models the measured field as a sum of spherical harmonics originating inside
versus outside the sensor array and retains only the internal component. Highly effective
for removing environmental magnetic noise and motion artifacts. Critically sensitive to
unresolved sensor-level artifacts (including SQUID jumps) because the spherical harmonic
decomposition distributes all sensor signals across the entire internal subspace.

**Eye saccade artifact** — A horizontal eye movement artifact arising from the corneoretinal
dipole, producing a step-function change in recordings at frontal scalp EEG electrodes and
in MEG sensors sensitive to the ocular current. Appears predominantly in the 1-7 Hz band.
Distinct from blink artifacts (which are vertical eye movements and produce a different
scalp topography) and from smooth pursuit eye movements (slower, more sinusoidal).

**Sensitivity parameter** — The threshold control for Brainstorm's automatic artifact
detector, ranging from 1 (most sensitive, highest false positive rate) to 5 (most
conservative, highest false negative rate). The underlying metric is a power or amplitude
measure in the detection frequency band; the sensitivity parameter scales the rejection
threshold relative to some measure of the background signal level. [UNCERTAIN: exact
scaling formula not documented in the tutorial source.]

**High-frequency oscillations (HFOs)** — [RESEARCH AND EDUCATION ONLY] Transient
oscillatory events in the 80-500 Hz range recorded from intracranial electrodes (SEEG, ECoG).
Ripples (80-250 Hz) and fast ripples (250-500 Hz) have been proposed as biomarkers of
epileptogenic tissue in the research context. HFO detection requires sampling rates of at
least 1000 Hz, careful avoidance of aggressive high-cut filtering, and systematic rejection
of false positives including muscle artifact (which is broadband and can mimic HFOs on scalp
EEG). HFO-based surgical planning is investigational. [CITATION NEEDED: specific
performance metrics for HFO-based epileptogenic zone prediction in prospective SEEG studies]

---

## Pitfalls Specific to Epilepsy Datasets

- **Confusing interictal spikes with artifacts during manual review.** Interictal epileptiform
  discharges have large amplitudes and broadband spectral content that can visually resemble
  muscle or movement artifacts. Confirming the morphology (sharp component + slow wave),
  consistent topography across events, and physiological propagation pattern distinguishes
  IEDs from artifacts. Marking IEDs as bad segments discards the primary data of interest.

- **Marking ictal onset segments as bad.** Seizure onset is often accompanied by patient
  movement, EMG artifact, and cable noise. These artifacts are real, but they co-occur with
  the most scientifically important data in the recording. Ictal periods require a separate
  analysis strategy, not simple bad segment rejection. RESEARCH AND EDUCATION ONLY.

- **Applying the 40-240 Hz automatic detector to SEEG HFO data without HFO pre-annotation.**
  This will flag true HFO events as bad segments. The correct workflow is to complete HFO
  annotation before running the automatic detector, and to compare the two outputs before
  any data is rejected.

- **Failing to account for postictal suppression as artifact.** Postictal EEG suppression
  is a genuine neural state (global reduction in cortical activity after seizure) that
  produces very low-amplitude signals. This can be mistaken for a flat-line artifact
  (dead channel or amplifier saturation). The temporal context (following a seizure) and
  the gradual recovery distinguish postictal suppression from equipment failure.

- **Not reporting rejection statistics.** Any SEEG or EEG study should report the percentage
  of the recording excluded as bad segments and the criteria used for rejection. Failure to
  report this creates irreproducibility and potentially inflates apparent data quality.
  [CONTENT GAP: Tutorial does not provide quantitative guidance on acceptable rejection rates.]

- **Confusing bad channels with bad segments in SEEG.** A SEEG contact that consistently
  shows elevated noise should be marked as a bad channel and excluded for the full recording.
  A SEEG contact that shows good signal quality for most of the recording but has a brief
  artifact window should have only that window marked as a bad segment. Applying a bad channel
  designation to a transiently noisy contact wastes usable data from that contact for all
  other time periods.

- **SEEG short-circuit artifact mimicking high coherence.** Adjacent SEEG contacts bridged by
  CSF or having a wiring fault will show near-unity coherence across all frequencies. This
  must be identified during bad segment/bad channel review and is not a connectivity result.

- **Saccade SSP contamination of epileptiform spike topographies.** If interictal spikes have
  a frontal topography (common in frontal lobe epilepsy), the spatial pattern of spikes may
  partially overlap with the frontal distribution of saccade artifacts. A saccade SSP
  projector computed without carefully excluding spike events from the training data may
  partially suppress the spike signal. Always verify that IED events are not included in
  SSP training windows.

- **Movement artifact during SEEG seizures (SEEG-specific).** Ictal motor manifestations
  (tonic, clonic, or hypermotor behaviors) generate simultaneous movement artifact across
  all SEEG channels. This movement artifact occupies the same time window as the ictal
  discharge and cannot be removed by simply marking the entire window as bad. Careful
  inspection of channels remote from movement-sensitive contact locations is needed to
  identify true ictal signal in the presence of simultaneous movement artifact.

---

## Expert Notes on Brainstorm Implementation

**Naming convention dependency:** The "bad_" prefix naming convention is a software-level
implementation decision in Brainstorm. It means that any event group renamed to start with
"bad_" (e.g., "bad_muscle", "bad_movement", "bad_saccade") is automatically treated as a bad
segment marker without additional menu steps. This is convenient but requires strict naming
discipline in research workflows — a typographic error (e.g., "Bad_" with capital B) may
not be recognized, leaving contaminated data silently included in analysis.
[UNCERTAIN: whether Brainstorm's bad segment detection is case-sensitive for the "bad_"
prefix; the tutorial does not specify.]

**1-second time resolution of automatic detection:** The automatic detector produces markers
with 1-second granularity. This means that a 100 ms muscle burst will generate a 1-second
bad segment, excluding 900 ms of potentially clean data. For datasets with limited data
(e.g., rare seizure recordings), manually trimming automatically detected bad segments to
the actual artifact duration using the visual review step is worth the time investment.

**Sequential workflow dependency:** Brainstorm's tutorial sequence (SSP for cardiac and blinks
in Tutorial 13, then automatic detection in Tutorial 14) is not arbitrary. The statistical
properties of the automatic detector (power thresholds in the 1-7 Hz and 40-240 Hz bands)
are calibrated against a post-SSP signal. Running detection on uncleaned data changes the
effective sensitivity in unpredictable ways because large residual cardiac or blink artifacts
dominate the band power estimates and shift the threshold calculation.

**SEEG data in Brainstorm:** The tutorial is written primarily for MEG data from Elekta-Neuromag
systems. Brainstorm supports SEEG data import from multiple commercial systems (Micromed TRC,
Nihon Kohden NK, Natus, etc.). The bad segment marking workflow applies identically to SEEG
data, but the artifact classes to look for are fundamentally different from MEG (no SQUID
jumps, no SSS propagation concerns, different movement artifact profiles, HFO analysis
considerations). Users applying this tutorial workflow to SEEG data should treat the MEG-
specific content (SQUID jumps, MaxFilter) as not applicable while retaining the general
framework of manual review, automated detection, review before marking, and naming convention.

**Interaction with epoching (Tutorial 15):** Bad segments marked in Tutorial 14 are consumed
by the epoching step in Tutorial 15. The epoching algorithm queries the bad segment marker
list and rejects any trial whose time window overlaps with a bad segment marker by any amount.
This means that a bad segment at the edge of a trial time window will still cause that trial's
rejection. Researchers working with brief epochs (e.g., 1-second IED-centered epochs) near bad
segment boundaries should be aware that the epoching rejection criterion is overlap-based, not
coverage-fraction-based — a 10 ms overlap is treated identically to complete overlap.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
HFO analysis for epileptogenic zone identification is investigational.
All claims about seizure localization or surgical outcomes are in a research context only.
