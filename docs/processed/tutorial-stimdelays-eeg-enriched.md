---
agent: eeg-seeg-expert
source_tutorial: stimdelays
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 8 — Stimulation Delays

## Signal Processing Context

Stimulus timing accuracy sits at the foundation of every event-related potential (ERP) and
event-related connectivity analysis. The interval between "the computer said the stimulus
happened" and "the stimulus actually arrived at the sensory epithelium" is never zero, and
in most laboratory setups it is not even constant. This tutorial addresses one of the most
under-appreciated sources of ERP degradation: the difference between jittered delay and
constant delay, and the practical procedure of using a simultaneously recorded analog signal
(here, an audio channel) to replace the imprecise digital trigger with a trigger that is
locked to the true physical stimulus onset.

The signal processing challenges addressed here are universal across EEG, MEG, SEEG, and
ECoG recordings whenever a stimulation computer external to the amplifier generates trigger
pulses. The specific numbers (Delay #1 = ~12 ms, CTF anti-aliasing = 4 samples) are
hardware-specific to the CTF MEG system used in this tutorial, but the principles —
characterize all delay sources, distinguish jitter from constant offset, and use the
physically closest recording of the stimulus to define your time zero — apply to every
electrophysiology recording laboratory.

## Step-by-Step Expert Notes

### Step 1: Understanding the Three Delay Types

**What is actually happening (signal perspective):**
The digital trigger channel (UPPT001) fires at the moment the stimulation software writes a
pulse to the parallel port. From that moment, the sound must traverse the following
hardware chain before reaching the subject's cochlea: (1) the sound card's digital-to-analog
conversion and hardware output buffer, (2) travel time at the speed of sound from the speaker
or tube to the ear canal. Each stage contributes its own delay, and only some stages have
fixed, predictable latencies.

Delay #1 (11.5–12.8 ms, std = 0.3 ms) is jittered because operating system scheduling,
sound card buffer fill states, and software timer resolution all vary trial to trial. This
is the dangerous delay: because it varies, it cannot be subtracted post-hoc. Instead, each
trial's true onset time must be independently measured from the recorded audio waveform.

Delay #2 (4.8–5.0 ms, std = 0.08 ms) is the acoustic travel time from speaker to ear. At
the speed of sound (~343 m/s), 5 ms corresponds to approximately 1.7 m of air path length,
consistent with a tube or speaker-to-ear arrangement at arm's length inside an MEG shielded
room. Because this delay is nearly constant (std = 0.08 ms), it does not smear the ERP and
can simply be noted as a latency offset in the results section of a paper.

Delay #3 (1.67 ms = 4 samples at 2400 Hz) is introduced by the anti-aliasing low-pass
filter that the CTF system applies to all analog channels (MEG sensors, EEG, auxiliary
analog inputs) but not to digital channels (UPPT001, UDIO001). A linear-phase anti-aliasing
filter introduces a constant group delay proportional to filter order. [EXPERT NOTE: This
delay is specific to the CTF MEG hardware. Other acquisition systems may introduce different
and sometimes unknown analog-digital channel offsets. Researchers using non-CTF systems
should characterize this offset empirically, for example by simultaneously recording a square
wave on both a digital and an analog channel and measuring the sample-level offset.]

**Common mistakes:**
The most frequent mistake is treating all delay as equivalent. Researchers sometimes apply a
fixed subtraction to digital trigger timestamps without realizing that a jittered component
remains, effectively shifting all events by the mean delay while preserving the variance that
smears the ERP. The result is a slightly sharper zero-crossing on the time axis but no
improvement in ERP amplitude or latency precision.

A second common error is ignoring Delay #3 entirely when mixing digital and analog channels
in the same analysis. If you extract epochs from a digital trigger but your MEG or EEG signal
has an additional 1.67 ms constant shift, all latency measurements are systematically biased.
The bias is small relative to typical ERP latencies (N1 at ~100 ms, P3 at ~300 ms) but is
detectable and should be characterized.

**SEEG-specific notes:**
In SEEG recordings, the stimulation computer generating electrical stimulation pulses (for
single-pulse electrical stimulation, SPES, or cortico-cortical evoked potentials, CCEPs)
typically outputs a synchronization pulse to a digital channel of the neural amplifier at
the moment the pulse is commanded. However, the actual delivery of current at the electrode
tip is subject to its own hardware latency (relay switching time, current-source ramp-up).
[EXPERT NOTE: For SPES in SEEG, this latency is generally in the sub-millisecond range for
modern stimulators, but the massive stimulation artifact on nearby contacts (often saturating
the amplifier for 5–50 ms post-stimulus) dominates early-latency concerns rather than the
trigger timestamp per se.] [UNCERTAIN: Published characterization of stimulator-to-pulse
delivery latency for commonly used SEEG stimulators (e.g., Grass, Natus, Medtronic) is not
readily available in open literature; researchers should verify with their device manufacturer.]

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY — SEEG stimulation-based mapping is a clinical procedure
performed by qualified medical teams; the following is a research-context description only.]
Cortico-cortical evoked potential (CCEP) research uses SPES delivered through SEEG electrodes
to probe effective connectivity in the pre-surgical epilepsy evaluation context. The latency
of the N1 peak in CCEPs (typically 15–50 ms post-stimulus) is used in research to infer
white matter pathway conduction velocities. Even a 2 ms jitter in the trigger timestamp
would degrade N1 latency estimates by a meaningful fraction in short-latency connections.
Precise trigger timing is therefore not merely a quality-of-life improvement but a requirement
for valid latency-based connectivity inference.

**Parameter tradeoffs:**
The three delay values reported in the tutorial (11.5–12.8 ms, 4.8–5.0 ms, 1.67 ms) are
specific to the CTF 275-channel MEG system at a particular sampling rate (2400 Hz) and a
particular audio delivery apparatus. Researchers using different systems should measure these
values empirically. Sampling rate changes Delay #3 proportionally (e.g., at 600 Hz,
4 samples = 6.67 ms — a much larger bias).

---

### Step 2: Evaluate the Delay Visually

**What is actually happening (signal perspective):**
Displaying UPPT001 and UADC001 simultaneously creates a temporal microscope focused on the
few-millisecond window where the physical stimulus onset can be localized. The UPPT001 signal
is a rectangular pulse: it transitions from 0 to a nonzero integer value instantaneously at
the trigger time (within one sample). The UADC001 audio signal shows the actual acoustic
waveform — for a pure tone stimulus, a sinusoidal oscillation that begins at the moment the
sound leaves the speaker cone (or headphone driver) and is captured by the microphone or
direct electrical tap.

The ~13 ms horizontal offset between the UPPT001 rising edge and the UADC001 envelope onset
is Delay #1 + any propagation path (approximately Delay #2 minus the microphone pickup delay,
which may itself have a small constant offset). Visual verification confirms that the delay
is real, that the audio channel cleanly captures stimulus onset, and that the signal-to-noise
ratio of the audio recording is sufficient for automated detection.

**Common mistakes:**
The tutorial explicitly warns that the 440 Hz tone is poorly represented on the UADC001
channel because the channel is sampled at 2400 Hz (only about 5.5 samples per cycle).
[EXPERT NOTE: The Nyquist theorem requires at least 2 samples per cycle for lossless
reconstruction; 5.5 samples is above this minimum but produces a waveform that looks
"jagged" rather than sinusoidal. This is an alias-free representation but a visually
imprecise one. Researchers using low sampling rate systems for audio trigger recording
should verify that their threshold-based onset detector still fires reliably on the
undersampled waveform.] A poorly sampled audio signal can appear to have an onset several
cycles later than the true onset, introducing a systematic detection error.

**SEEG-specific notes:**
In SEEG recordings, the analog of the audio channel is often a photodiode signal (for
visual stimulation paradigms) or the stimulus artifact channel itself (for SPES studies).
Photodiode signals are generally high quality for onset detection but may have their own
rise-time characteristics depending on the sensor type and the luminance step size.
[EXPERT NOTE: LCD and OLED displays used for visual stimulus delivery in SEEG/ECoG recordings
have non-zero pixel response times (typically 5–25 ms depending on display technology and
refresh rate settings). A photodiode placed on the corner of the screen captures the actual
photon output, but the onset time it measures includes the display's pixel rise time. For
studies requiring sub-millisecond visual onset precision, dedicated display timing hardware
(e.g., bits# or ViSaGe) or a direct screen refresh signal is preferable to a standard
photodiode alone.]

**Epilepsy connection:**
Visual inspection of stimulus timing channels before any automated processing is a data
quality practice that is particularly important in epilepsy recordings, where the recording
environment (intensive care unit, telemetry ward, operating room) may introduce unexpected
signal artifacts, loose connections, or ground loop noise on auxiliary channels that could
corrupt automated trigger detection.

**Parameter tradeoffs:**
The 0.200 s display window recommended in the tutorial is optimal for visualizing 10–15 ms
delays. For SEEG stimulation paradigms where the stimulation artifact itself may last
50–200 ms (amplifier saturation and recovery), the relevant display window must be expanded
accordingly to assess the full temporal structure of the evoked response.

---

### Step 3: Detect Analog Triggers — Standard Tones

**What is actually happening (signal perspective):**
The Brainstorm analog trigger detector implements a threshold-crossing algorithm:

    trigger at t_i  where  A(t_i) > X * std(A_{entire file})
                    and    t_i - t_{i-1} > min_isi

This is an envelope-crossing detector operating on the raw (or optionally bandpass-filtered)
signal. The key design choice is using the standard deviation of the entire file as the
threshold reference. This makes the threshold adaptive to recording quality: a file with
high ambient noise will have a high std and therefore a higher absolute threshold, providing
some protection against false detections from noise transients.

The "minimum duration between events" parameter serves two functions: it prevents the
detector from firing on every cycle of a low-frequency oscillation (e.g., detecting each
half-period of a 10 Hz signal as a separate event) and it enforces a minimum refractory
period reflecting the known interstimulus interval structure of the paradigm.

The "reference events" parameter is the most important parameter for paradigms with multiple
stimulus types. Without it, the detector would produce a single undifferentiated event list
covering all audio transients in the file — standard tones, deviant tones, and any other
acoustic events. By providing the existing digital "standard" events as reference, the search
window is restricted to the neighborhood of each standard trial, ensuring the corrected
trigger is assigned to the correct condition.

**Common mistakes:**
The most consequential mistake is setting the amplitude threshold too low. At X = 1 (one
standard deviation above the mean), random noise transients will generate spurious trigger
detections, producing a "standard_fix" group with more events than the original "standard"
group — a clear indication of false positives. Visual inspection of the corrected markers
overlaid on the audio waveform is mandatory before proceeding to epoching.

A subtler error is using the band-pass filter option when the audio signal already has a
clearly visible onset in the broadband recording. Applying a narrow bandpass centered on
the stimulus frequency (440 Hz) can sharpen the onset for some detection scenarios but
also introduces filter ringing that may cause the threshold-crossing to occur slightly
before or after the true envelope onset, depending on filter phase response.

[EXPERT NOTE: When the "Remove DC offset" option is necessary — as would be the case with
a photodiode signal connected through a pull-up resistor that holds the baseline at a high
DC voltage — it is important to recognize that the subtracted mean is the global file mean.
If the photodiode activates for a substantial fraction of the total recording duration,
the global mean will be elevated, potentially reducing the effective detection threshold
for true onset events while leaving baseline transients relatively unchanged. In this case,
a local baseline subtraction (e.g., using a 1-second running average) would be more robust.]

**SEEG-specific notes:**
In SEEG electrical stimulation paradigms, the "analog channel" used for trigger detection
is often the stimulation monitor output of the stimulator, not an audio or optical signal.
The stimulation monitor output is a scaled replica of the delivered current waveform.
For biphasic stimulation pulses (the standard for cortical safety in SEEG), the waveform
has a rapid initial phase, a brief interphase interval, and a charge-balancing return phase.
The correct onset to detect is the leading edge of the first phase. [EXPERT NOTE: The
stimulation artifact recorded by nearby SEEG contacts is not a reliable timing reference
because its onset time depends on the contact-to-contact distance and tissue impedance,
and it frequently saturates the amplifier input, making the precise onset undetectable.]

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY.]
For CCEP research in SEEG, trigger precision directly determines the quality of N1 and N2
peak latency estimates. The N1 component (15–50 ms) reflects monosynaptic or oligosynaptic
cortico-cortical conduction; the N2 (50–150 ms) likely reflects polysynaptic propagation.
A 2 ms trigger jitter produces 4 ms of latency uncertainty in N1 after averaging, which
represents 8–27% of the total N1 latency range — a clinically and scientifically meaningful
imprecision. Analog trigger detection from the stimulator monitor channel eliminates this
jitter source and is strongly recommended for CCEP latency analysis.

**Parameter tradeoffs:**
Threshold X: lower values increase sensitivity (catch weak onsets) but increase false
positive rate. Higher values reduce false positives but may miss stimuli with slow rise times.
For a clean audio signal with high SNR, X = 3 to 5 (three to five standard deviations) is
typically appropriate. For noisy recordings or low-amplitude analog signals, the band-pass
filter option and DC offset removal may be necessary prerequisites to reliable detection.
Min ISI: should be set between the stimulus duration and the shortest expected interstimulus
interval. Setting it too short risks multiple detections per stimulus; setting it too long
risks missing closely spaced stimuli in variable ISI paradigms.

---

### Step 4: Detect Analog Triggers — Deviant Tones

**What is actually happening (signal perspective):**
This step applies identical detection logic with the reference event group changed from
"standard" to "deviant". The deviant tones in an auditory oddball paradigm differ from
standard tones in frequency, duration, or intensity, producing an audio waveform with
different morphology on UADC001. If the paradigm uses a higher-frequency deviant tone
(e.g., 880 Hz vs. 440 Hz standard), the audio signal's oscillation frequency will be
visibly different, providing a secondary visual check that the correct event type has been
detected.

**Common mistakes:**
The most common error in multi-condition paradigms is using the same reference event group
for both conditions. This would assign all detections to whichever reference group was
specified, merging the two conditions' corrected triggers into a single event group —
a catastrophic confound for any subsequent condition-level comparison. Each condition
must be processed independently with its condition-specific reference events.

**Epilepsy connection:**
In epilepsy cognitive research, auditory oddball paradigms are used to study mismatch
negativity (MMN) and P300 components that may be altered in patients with temporal lobe
epilepsy or in patients taking antiepileptic medications. [RESEARCH AND EDUCATION ONLY —
ERP biomarkers of cognitive function in epilepsy are investigational; their clinical
interpretation requires qualified neuropsychological assessment.] Precise trigger correction
for both standard and deviant conditions is necessary to avoid introducing a latency artifact
that mimics or masks true MMN amplitude differences between conditions.

---

### Step 5: Cleanup and Rename Corrected Triggers

**What is actually happening (signal perspective):**
This is a data provenance step. The Brainstorm event structure is stored in the .mat file
associated with the raw recording. Overwriting the original trigger names with the corrected
names ensures that all downstream processes (epoching, averaging, source analysis) use the
corrected timing by default. However, it also means the original uncorrected timing is
discarded from the file, which is irreversible without the original raw recording.

[EXPERT NOTE: In research pipelines where reproducibility is critical, consider keeping the
original "standard" and "deviant" event groups under different names (e.g., "standard_orig",
"deviant_orig") rather than deleting them. This preserves the ability to compare corrected
and uncorrected results and to document the correction magnitude in the methods section of
a paper.]

**Common mistakes:**
Forgetting to save after renaming is listed as a failure mode in the source tutorial. In
Brainstorm's raw file model, the event structure is stored in a separate .mat metadata file
and is not written to disk automatically when modified in memory. A session crash or
accidental close without saving would silently lose all corrections, and the next session
would begin from the uncorrected digital triggers.

**Epilepsy connection:**
In epilepsy SEEG studies where dozens of stimulation conditions may be run in a single
recording session (different contact pairs, different current amplitudes, different
frequencies), the event cleanup step becomes substantially more complex. Clear and consistent
event naming conventions that encode the stimulating contact pair, current amplitude, and
condition type are essential for downstream condition-level analyses. [EXPERT NOTE: A naming
convention such as "A1-A2_1mA_fix" for corrected triggers from a specific contact pair and
amplitude is recommended over generic names like "stim_fix1" to prevent ambiguity in
multi-session, multi-patient datasets.]

---

### Step 6: Read Events from Digital Response Channel

**What is actually happening (signal perspective):**
Digital response channels like UDIO001 carry integer values where each bit corresponds to
one physical button. A button press causes a transition from 0 to 2^k (where k is the
button's bit position) or from one integer value to another if multiple buttons are held.
The "Read events from channel" function parses these integer-valued transitions to create
named event markers.

The button bouncing problem arises from the mechanical physics of switch contacts: when a
physical button is pressed, the spring-loaded contacts do not close cleanly in a single
transition but "bounce" — making and breaking contact multiple times in the first 1–20 ms
before settling in the closed state. This produces a burst of rapid transitions on the
digital channel, which the naive event detector would interpret as multiple button presses.
The "reject events shorter than X samples" option implements a minimum duration gate: only
transitions that persist for at least X samples are accepted as valid events.

A second artifact mentioned in the source is downsampling-induced bit-field corruption:
when a multi-button integer signal is downsampled, the interpolation can produce intermediate
integer values (e.g., 96 = 64 + 32) that appear as simultaneous activation of two buttons
at the transition moment, even if only one button was physically pressed. This is a subtle
artifact specific to integer-valued channels and is not present in floating-point analog
channels. [EXPERT NOTE: This artifact is a known issue in CTF MEG data that has been online-
downsampled from the hardware acquisition rate. The "reject events shorter than X samples"
mitigation works because these spurious combined-value states typically persist for only
one or two samples at the downsampling boundary.]

**Common mistakes:**
Setting the minimum event duration too long will miss legitimate rapid responses. Setting it
too short will admit button bounce artifacts. For most response boxes and button types,
button bounce duration is below 5 ms; setting the minimum duration to 10–20 ms (25–50
samples at 2400 Hz; 6–12 samples at 600 Hz after downsampling) provides adequate protection
without missing genuine fast responses.

**SEEG-specific notes:**
In SEEG stimulation studies, the response channel may carry not a patient button press but a
stimulator output monitor signal encoded as a digital event (e.g., a 1 kHz rectangular pulse
train synchronized to stimulator delivery). The same bit-field parsing logic applies, but
the "rejection duration" must be calibrated to the stimulation pulse width (typically
0.1–0.5 ms) rather than the button bounce duration. [UNCERTAIN: Whether Brainstorm's
"Read events from channel" function can reliably detect stimulation pulses of 0.1 ms
duration at typical SEEG sampling rates (1000–2048 Hz) without modification is not confirmed
in the tutorial source; researchers should test this empirically.]

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY.]
Response timing in epilepsy cognitive research carries clinical research relevance: prolonged
reaction times in visual or auditory tasks may reflect post-ictal slowing, medication effects,
or underlying network dysfunction in frontal or temporal structures. Precise response event
extraction from the digital channel, rather than from analyst-marked events, is necessary
for reliable millisecond-scale reaction time measurements in this context.

**Parameter tradeoffs:**
The event name assigned to transitions (in this tutorial: "64", corresponding to the decimal
value of the bit that fired) is automatically derived from the integer channel value. Renaming
these events to semantically meaningful names (e.g., "button_right") before analysis reduces
the risk of misinterpretation in downstream steps.

---

### Step 7: Final Delay Assessment

**What is actually happening (signal perspective):**
After analog trigger correction, the remaining latency offset is:

    residual = Delay_2 - over_compensation = 4.9 ms - 3.3 ms = 1.6 ms

Delay #3 (anti-aliasing filter offset) has been eliminated because the corrected trigger is
now derived from the UADC001 analog channel rather than the UPPT001 digital channel; both
the trigger and the MEG/EEG signals are now on the analog-channel timeline, so their relative
timing is unaffected by the digital-analog offset.

The over-compensation of 3.3 ms arises because the threshold-crossing detector fires not
at the true envelope onset but at the moment the signal amplitude first exceeds the detection
threshold. For a sinusoidal tone with a gradual amplitude rise, the threshold crossing occurs
slightly after the true onset (the first non-zero sample of the audio signal). This systematic
offset is constant across trials (because the stimulus onset ramp shape is reproducible),
converting what was a jittered Delay #1 into a constant residual — a successful correction.

**Common mistakes:**
The 1.6 ms residual is small relative to typical ERP component latencies (N1 ~100 ms,
P300 ~300 ms) and is accepted without further correction in this tutorial. However, for
research questions specifically about absolute latency (e.g., comparing N1 latency between
recordings made at different sites with different hardware), a 1.6 ms systematic offset
across all participants from one site would produce a spurious group difference.
[EXPERT NOTE: In multi-site EEG/MEG studies, each site should independently characterize
and document its hardware delay chain, including any residual offsets after analog trigger
correction, and these should be reported as supplementary methods in any publication
presenting latency measures.]

**SEEG-specific notes:**
For CCEP latency studies in SEEG, a 1.6 ms residual constant offset is non-trivial for
short-latency N1 responses (15–50 ms). If the research question involves comparing N1
latencies between patient groups or between hemispheres within a patient, this systematic
offset should be explicitly accounted for either by correcting it or by reporting it as a
measurement uncertainty.

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY.]
For high-frequency oscillation (HFO) timing studies where the temporal relationship between
a stimulus and the emergence of an HFO response is of interest, even sub-millisecond trigger
precision may matter. HFO bursts (ripples: 80–250 Hz; fast ripples: 250–500 Hz) have
durations of 20–100 ms and may be time-locked to stimulation in SPES paradigms. A 1.6 ms
jitter-free but offset-carrying trigger is acceptable for this purpose, but the constant
offset should be noted. [EXPERT NOTE: HFO analysis in the context of SPES/CCEP studies is
entirely investigational research; any interpretation regarding epileptogenic zone localization
from stimulus-evoked HFOs requires replication and specialized expertise and is NOT suitable
for direct clinical application without a qualified epilepsy surgery team.]

**Parameter tradeoffs:**
Whether to correct the residual 1.6 ms constant delay depends on the analysis. For
component latency measurements at standard ERP scales (>50 ms), the offset is negligible.
For cross-modal comparisons, multi-site studies, or high-frequency response analyses, the
offset should be explicitly characterized and potentially corrected by shifting the event
timestamps by the measured residual.

---

## Key Signal Processing Concepts Introduced

**Trigger jitter** — Trial-to-trial variability in the delay between a stimulus command and
the actual physical stimulus onset. Jitter cannot be corrected by a single fixed time shift;
it must be measured independently on each trial using a direct recording of the stimulus
(audio, photodiode, stimulator monitor). Its effect on the averaged ERP is amplitude
reduction and temporal smearing proportional to the jitter standard deviation relative to
the ERP component duration.

**Constant delay** — A fixed, reproducible offset between trigger timestamp and physical
stimulus. Unlike jitter, a constant delay does not degrade the shape of the averaged ERP
(every trial is equally shifted) but biases all absolute latency measurements. It can be
corrected by subtracting a measured fixed value from all trigger timestamps, or by noting
it in the methods and interpreting latencies accordingly.

**Anti-aliasing filter group delay** — Every linear-phase low-pass filter introduces a
constant delay equal to half the filter length (in samples). In CTF MEG systems, analog
channels are filtered before sampling, introducing a 4-sample delay absent from digital
channels. This creates a systematic timing difference between the two channel types that must
be accounted for when comparing events recorded on digital channels to responses recorded
on analog channels. [EXPERT NOTE: The 4-sample value is specific to CTF hardware. For other
acquisition systems, the analog-digital offset should be measured empirically by injecting
a simultaneous step pulse on both channel types and measuring the sample-level offset.]

**Threshold-crossing trigger detection** — An algorithm that marks an event at the first
sample where a signal amplitude exceeds a criterion expressed as a multiple of the signal's
standard deviation. The detected time is the crossing time, which for gradual-onset signals
(sinusoids, ramp stimuli) occurs later than the true onset by an amount that depends on the
signal rise time and the threshold height. This "over-detection delay" is constant and
reproducible for a given stimulus type, converting random jitter into a constant offset that
can be noted or corrected.

**Photodiode visual trigger correction** — An optical sensor, typically placed in the corner
of the stimulus display screen, that converts screen luminance changes to a voltage recorded
on an auxiliary analog channel of the amplifier. The photodiode signal provides a direct
measurement of when photons left the screen, eliminating display rendering latency and
operating system timer jitter from the trigger timing chain. It does not eliminate the
pixel rise time of the display technology itself (typically 5–25 ms for LCD). [EXPERT NOTE:
For submillisecond visual onset precision, purpose-built display controllers with direct
pixel clock access are required; standard photodiode plus consumer monitor combinations
achieve approximately 1–5 ms precision after analog trigger correction.]

**Button bouncing** — Mechanical oscillation of electrical contacts during switch closure,
producing a burst of rapid open-close transitions on a digital channel in the first 1–20 ms
after a genuine button press. Mitigation requires a minimum-duration gate in the event
detection algorithm that rejects transitions shorter than the expected bounce duration while
preserving genuine events.

**SEEG stimulation artifact** — A large-amplitude transient contaminating all nearby SEEG
contacts for 5–200 ms following each electrical stimulation pulse, caused by amplifier
saturation and recovery. [RESEARCH AND EDUCATION ONLY.] The stimulation artifact itself
cannot be used for trigger timing because its onset time on each contact depends on
electrode-to-electrode distance and tissue impedance; only a direct stimulator synchronization
output provides reliable timing.

---

## Pitfalls Specific to Epilepsy Datasets

- **Ictal audio contamination**: In recordings made during prolonged video-EEG monitoring,
  audio channels may record patient vocalizations, personnel conversation, and monitoring
  alarm sounds, all of which can trigger false positive event detections if the detection
  threshold is set too low. Visual inspection of all detected events is non-negotiable.

- **Stimulation artifacts as false audio triggers**: In SEEG stimulation sessions where
  electrical stimulation is delivered while MEG or EEG is simultaneously recorded, the
  switching transient of the stimulator may couple electromagnetically to the audio channel
  or auxiliary analog inputs, producing spurious trigger detections at each stimulation
  onset. This is particularly dangerous because the spurious detections would be time-locked
  to the true stimulation, appearing as consistent events rather than random noise.

- **ICA and SSP interactions with corrected triggers**: If artifact removal (ICA or SSP) is
  applied after trigger correction but before epoching, artifact components derived from the
  continuous data include contributions from all time points. If the patient had seizures or
  frequent interictal spikes during the recording, ICA components may represent epileptic
  discharges rather than noise. Rejecting such components removes genuine neural signal.
  [EXPERT NOTE: Trigger correction steps should be completed before ICA decomposition in the
  pipeline, so that the corrected events are available as context when evaluating which ICA
  components to reject.]

- **Residual delay accumulation across pipeline stages**: In complex multi-step pipelines,
  small timing offsets (1–2 ms) can accumulate across stages if each stage adds its own
  uncharacterized offset. A full delay budget — documenting every timing-modifying operation
  from trigger generation to epoched data — is essential for studies reporting absolute
  latency values.

- **SEEG downsampling artifacts in digital channels**: CTF MEG data recorded at hardware rate
  and then online-downsampled may exhibit the bit-field corruption artifact described in
  Step 6 on response and stimulation channels. This artifact is specific to multi-bit digital
  channels and does not affect analog channels. Researchers using downsampled CTF SEEG data
  should verify their event channels independently against the hardware-rate original.
  [UNCERTAIN: Whether the CTF downsampling artifact affects all hardware configurations or
  only specific combinations of channel count and decimation factor is not fully documented
  in the tutorial source.]

- **HFO analysis and trigger precision**: For research investigating stimulus-locked HFOs in
  SEEG (e.g., ripples or fast ripples evoked by SPES), jitter in the trigger timestamp acts
  as a high-frequency smearing function on the averaged time-frequency representation.
  A jitter standard deviation of 0.3 ms (as in Delay #1) corresponds to a smearing bandwidth
  of approximately 1/0.3 ms = 3.3 kHz — far broader than the HFO band, meaning the smearing
  effect on HFO analysis is minimal. However, constant offsets (Delay #2 = 4.9 ms) would
  place the apparent stimulus onset 4.9 ms earlier in the averaged response, which could
  shift perceived HFO onset times into the putative stimulation artifact window. [EXPERT NOTE:
  HFO analysis in the context of SPES/CCEP is investigational research — see medical
  disclaimer below.]

---

## Expert Notes on Brainstorm Implementation

- The "Detect analog triggers" function in Brainstorm operates on the full continuous
  raw recording, not on epochs. This is correct behavior: threshold-based detection requires
  the global signal statistics (mean and std) to be computed from the entire file to set a
  consistent threshold. Applying the detector to pre-epoched data would recalculate std on
  a short window, making the threshold unstable.

- The "reference events" parameter is implemented by restricting detection to a temporal
  window around existing events (the window half-width is not specified in the tutorial
  source [CONTENT GAP: reference event search window size not specified]). This means the
  function is sensitive to the timing accuracy of the reference events themselves — if the
  original digital trigger was so imprecise that the true audio onset falls outside the
  search window, the corrected trigger will be missed entirely. This is unlikely for the
  11.5–12.8 ms delays reported here but could be problematic for systems with larger or
  more variable delays.

- The ".mat" file that stores Brainstorm events for CTF ".ds" recordings is a companion
  metadata file, separate from the raw binary data. This architecture means event corrections
  do not modify the original raw data (preserving the raw recording's integrity) but also
  means the corrections are lost if the .mat file is deleted or not included in a data
  archive. Researchers should ensure that Brainstorm database backups include the .mat
  event files alongside the .ds directories.

- Brainstorm's "Read events from channel" function for digital channels (Step 6) does not
  appear to support exporting the raw integer time series of the digital channel for external
  inspection before event extraction [UNCERTAIN: confirmed behavior for Brainstorm version
  current as of 2026]. Researchers who need to verify the raw integer values should use the
  "Display time series" option from the right-click menu before running the event extraction.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions, including SEEG implantation, cortical stimulation
mapping, surgical resection planning, and interpretation of evoked potentials for clinical
purposes, require qualified medical professionals with appropriate training and institutional
oversight. Nothing in this document constitutes a clinical recommendation.
