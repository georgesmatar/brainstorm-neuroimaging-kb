---
agent: mri-dti-expert
source_tutorial: stimdelays
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 8 — Stimulation Delays

## Structural Neuroimaging Context

Tutorial 8 focuses on characterizing and correcting the temporal gap between a digital
trigger timestamp and the moment a stimulus actually reaches the subject's sensory cortex.
At first glance this is a pure electrophysiology topic. However, timing precision is equally
critical in any MRI-compatible stimulus delivery setup, and the delay taxonomy introduced
here (jittered production delay, constant transmission delay, hardware filter delay) maps
directly onto problems encountered in simultaneous EEG-fMRI paradigms, MRI-compatible
auditory delivery systems, and MRI scanner trigger synchronization.

This enrichment annotates each tutorial step with the corresponding MRI-environment
considerations that a structural/multimodal neuroimager must understand before deploying the
same paradigm inside a scanner bore.

---

## Step-by-Step Expert Notes

### Step 1: Understanding the Three Delay Types

**Neuroimaging perspective:**
The three-delay taxonomy described in the MEG context has direct analogues in MRI environments.

- **Delay #1 equivalent (MRI-compatible sound delivery):** Inside the scanner bore, standard
  headphones are replaced by pneumatic or piezoelectric MRI-compatible systems (e.g., Sensimetrics
  insert earphones, OptoAcoustics FOMRI). Pneumatic systems route sound through a long plastic
  tube (typically 1.5-6 m). The acoustic transit time through that tube adds a constant but
  substantial delay on the order of 4-18 ms depending on tube length, on top of whatever
  software production delay exists. [EXPERT NOTE: Pneumatic tube delay = tube_length_m /
  speed_of_sound_m_per_s; at 340 m/s and 6 m tube length this is approximately 17.6 ms,
  comparable to the entire Delay #1 range observed in this MEG tutorial.] This delay is
  constant (not jittered) but must be measured per setup and documented.

- **Delay #1 equivalent (visual stimuli in MRI):** MRI-compatible visual systems use either
  back-projection screens with mirrors, fiber-optic goggles, or MRI-compatible LCD goggles
  (e.g., VisuaStim, NordicNeuroLab). Each introduces a display-dependent onset delay and,
  critically, a variable frame-rate jitter of up to one video frame (8.3 ms at 120 Hz, 16.7 ms
  at 60 Hz). [UNCERTAIN: exact jitter values vary substantially across goggle models and driver
  configurations; manufacturers' specifications should be verified against photodiode
  measurements for each scanner room.]

- **Delay #3 equivalent (MRI gradient trigger delays):** MRI scanners can output a TTL pulse
  at the start of each TR (repetition time) via a trigger interface. This pulse is used to
  synchronize stimulus delivery with slice acquisition, but the pulse itself is subject to
  scanner-model-specific delays relative to the actual RF excitation pulse. [UNCERTAIN: the
  exact trigger-to-RF offset depends on scanner vendor, sequence type, and firmware version;
  verified empirical measurement is required for each site.]

**Common mistakes:**
Researchers deploying a paradigm previously validated in an MEG or EEG lab often import
timing parameters directly without remeasuring in the MRI environment. Every element of the
signal chain changes inside the bore: cables must be filtered, audio systems change, response
boxes are fiber-optic or pneumatic. Delay values measured outside the scanner are not
transferable.

**Epilepsy structural imaging connection:**
In presurgical epilepsy evaluation, simultaneous EEG-fMRI is used to identify the hemodynamic
correlate of interictal epileptiform discharges (IEDs). The hemodynamic response function (HRF)
peaks approximately 5-6 s after the neural event, so millisecond trigger precision seems
irrelevant. However, jittered triggers that blur trial alignment will degrade the general linear
model (GLM) fit and reduce sensitivity for detecting subtle IED-related BOLD activations,
particularly when IED rate is low. Constant delays in the IED trigger channel (e.g., from the
EEG amplifier itself) must be characterized and documented, even if not corrected, so that
latency estimates in the BOLD model are valid.

---

### Step 2: Evaluate the Delay Visually

**Neuroimaging perspective:**
In MRI-compatible paradigms, the equivalent of this visual inspection step is performed
outside the scanner with an oscilloscope or a high-speed photodiode/microphone placed at
the subject position. The audio signal recorded through the scanner's coil cable pickup or
through an external microphone placed at ear level can be used exactly as the UADC001 channel
is used here — as a ground-truth reference for actual stimulus onset.

[EXPERT NOTE: Some MEG/MRI sites add a dedicated calibration run at the start of each session
specifically to measure the current-day delay in the complete stimulus chain. This is best
practice for any latency-critical paradigm. The Brainstorm analog trigger detection pipeline
described in this tutorial is directly applicable to such calibration runs.]

**CT/MRI-specific considerations:**
MRI scanner rooms impose radiofrequency (RF) shielding requirements on all cables passing
through the penetration panel. Audio signals carried on unshielded cables will pick up
gradient-induced artifacts at the TR rate, which can corrupt the audio onset waveform used
for trigger detection. Shielded cables and RF filters are mandatory. If the UADC001 equivalent
in an fMRI session shows rhythmic artifact at TR frequency, the visual inspection of delay
used in this tutorial step will be contaminated and trigger detection thresholds must be set
above the artifact envelope.

**Common mistakes:**
Using a 200 ms display window (as recommended by the tutorial) is appropriate for ms-scale
MEG delays. In simultaneous EEG-fMRI, gradient artifacts have amplitude orders of magnitude
larger than the audio signal and occur at TR intervals (e.g., every 2000 ms). The display
window must be expanded to TR scale to appreciate artifact morphology and ensure threshold
detection falls outside the artifact period.

---

### Step 3: Detect Analog Triggers — Standard Tones

**Neuroimaging perspective:**
The threshold-based analog trigger detection algorithm described here — trigger when
amplitude > X * std(entire_file) — requires re-evaluation in MRI environments where the
"entire file" standard deviation is dominated by gradient artifacts rather than the audio
signal variance. [EXPERT NOTE: In simultaneous EEG-fMRI recordings, standard deviation of
any analog channel computed over the full session will reflect gradient artifact power, not
background noise. The threshold multiplier X must be calibrated differently, or the std
should be estimated only from artifact-free windows (e.g., inter-TR intervals or after
gradient artifact removal).]

**TR synchronization in simultaneous EEG-fMRI:**
In sparse or clustered acquisition fMRI paradigms used for auditory studies, stimuli are
delivered during the silent gap between acquisitions to avoid acoustic scanner noise masking.
In this case the audio channel is relatively clean during stimulus delivery, and the tutorial's
analog trigger detection applies with minimal modification. In continuous acquisition (standard
EPI), gradient artifacts are present throughout and the audio channel is contaminated at all
timepoints. Gradient artifact removal (e.g., average artifact subtraction, Allen method;
[CITATION NEEDED: Allen PJ et al. 2000, NeuroImage]) is a prerequisite before analog trigger
detection can be applied reliably.

**MRI scanner trigger pulse as reference event:**
The "reference events" parameter in Brainstorm's analog trigger detection (here: the 'standard'
digital event group) can be populated from the MRI scanner TTL trigger pulses rather than from
a stimulation computer output. This is particularly useful when the stimulus computer and
scanner are synchronized via the scanner trigger rather than a shared clock. [UNCERTAIN: exact
Brainstorm menu path for importing scanner TR triggers as reference events — verify in current
Brainstorm release.]

**Tractography notes:**
Not directly applicable to this step. However, for diffusion MRI paradigms requiring
simultaneous EEG or EMG recording (e.g., simultaneous DWI-EEG for sleep spindle-tractography
correlations), the same trigger correction principles apply: the DWI volume acquisition trigger
from the scanner must be aligned to the EEG timeline using a measured, not assumed, delay.
[UNCERTAIN: simultaneous DWI-EEG is technically demanding and rarely reported; specific
delay values are not available from standard references.]

**Epilepsy structural imaging connection:**
In ictal EEG-fMRI studies (patient recorded during habitual seizures in the scanner), accurate
seizure onset trigger marking is essential for HRF modeling. The EEG amplifier's own output
delay (the equivalent of Delay #1 in this tutorial) must be characterized. Some EEG-fMRI
amplifiers (e.g., BrainProducts MR+) introduce a fixed digitization delay of 10-20 ms relative
to the scanner trigger. [UNCERTAIN: exact delay values are amplifier-firmware-version-dependent;
manufacturers' specifications should be verified at each site.]

---

### Step 4: Detect Analog Triggers — Deviant Tones

**Neuroimaging perspective:**
The use of separate reference event groups for different stimulus conditions (standard vs.
deviant) has a direct parallel in fMRI event-related designs where different trial types must
be labeled independently in the GLM design matrix. In Brainstorm's EEG-fMRI context, the
corrected trigger groups ('standard_fix', 'deviant_fix') created by this workflow become
regressors in the BOLD model. Mislabeled conditions produce incorrect contrast maps.

**CT/MRI-specific considerations:**
In simultaneous EEG-fMRI, the deviant stimulus may be acoustically different (different
frequency, intensity, or duration). MRI-compatible audio systems do not always deliver
frequency-specific signals with equal fidelity; the frequency response of pneumatic tubes
attenuates high frequencies and can distort the waveform morphology that the analog trigger
detector uses to identify the stimulus type. The "Enable classification" option in Brainstorm's
analog trigger detection (which attempts to classify event types based on signal morphology
near the trigger) may be less reliable for MRI-compatible audio delivery compared to standard
headphones, because frequency-dependent tube distortion alters the morphology used for
classification. [UNCERTAIN: no published benchmarks found for Brainstorm's classification
accuracy under pneumatic tube signal distortion.]

---

### Step 5: Cleanup and Rename Corrected Triggers

**Neuroimaging perspective:**
This data hygiene step is especially important in multimodal MRI pipelines. In combined
EEG-fMRI analysis, the event file created here (with standardized names 'standard' and
'deviant') will be read by both EEG analysis software (Brainstorm) and fMRI analysis software
(SPM, FSL, nilearn). Consistent event naming across modalities prevents mismatch errors
in multimodal integration. [EXPERT NOTE: Some EEG-fMRI analysis pipelines require event files
in BIDS-compatible TSV format (onset, duration, trial_type columns). The Brainstorm event
structure can be exported to TSV using scripting (Tutorial 28) for interoperability with
BIDS fMRI workflows.]

---

### Step 6: Read Events from Digital Response Channel

**Neuroimaging perspective:**
In the MRI scanner environment, standard response button boxes communicate with the stimulus
computer via fiber-optic or optical-isolation interfaces to avoid electrical connections that
would violate RF safety requirements. These interfaces introduce their own latency, typically
0-5 ms for optical isolation but potentially longer for USB-to-serial conversion chains.
[UNCERTAIN: exact latency values are device-specific; vendors' specifications and empirical
measurement are both required.]

**Button bouncing in MRI:**
The button bounce problem described in this tutorial step is compounded in MRI environments
because the response box cable runs along the bore and may pick up gradient-induced spikes
that mimic button press transitions. The "Reject events shorter than X samples" parameter
(used here to eliminate button bounce) will also reject these gradient-contaminated spurious
events if they are short. Setting the threshold appropriately requires knowledge of the
gradient artifact duration in the response channel, which depends on TR, slice timing, and
RF pulse shapes. [EXPERT NOTE: This is a non-trivial tuning problem; the safe approach is
to inspect the response channel visually at TR timescale before setting the rejection
threshold.]

**Epilepsy structural imaging connection:**
In functional mapping sessions inside the MRI scanner (e.g., language lateralization fMRI
before epilepsy surgery), accurate reaction time measurement via button press is used to
assess task performance and identify blocks with poor compliance. The digital channel parsing
technique described in this tutorial step is directly applicable to fMRI response logging.

---

### Step 7: Final Delay Assessment

**Neuroimaging perspective:**
The residual 1.6 ms constant delay judged acceptable in this MEG tutorial would also be
acceptable in any EEG-fMRI paradigm analyzed at standard ERP timescales (ERP components
range from P1 ~100 ms to late cognition >500 ms). However, for analyses of gamma-band
(>30 Hz) evoked responses or high-frequency oscillations (HFOs, >80 Hz), where cycle
lengths are 12-33 ms, even a 1.6 ms residual can represent a significant phase offset.
[EXPERT NOTE: The decision criterion for acceptable residual delay should be: residual_ms /
cycle_length_ms < 0.1 (i.e., less than 10% of the shortest relevant cycle). For HFO analysis
at 100 Hz (10 ms cycle), the 1.6 ms residual represents 16% of the cycle — marginal and
worth correcting if HFO phase alignment is scientifically important.]

**TR synchronization and the zero-lag assumption:**
Some structural connectivity metrics derived from EEG source imaging depend on assumptions
about zero-lag relationships between brain regions. Uncompensated constant delays between
electrodes recorded on different hardware channels (e.g., analog MEG vs. digital ECG) can
create spurious apparent lags in connectivity analyses. The delay characterization workflow
in this tutorial is a prerequisite to any such analysis.

**MRI scanner gradient timing as a reference standard:**
In simultaneous EEG-fMRI, the MRI scanner's gradient timing can serve as a highly stable
timing reference (scanner clocks are extremely stable, typically <1 ppm drift). The EEG
clock, by contrast, is a free-running crystal oscillator that can drift relative to the
scanner. [EXPERT NOTE: Over a 30-minute fMRI session, a 20 ppm EEG clock drift produces
a 36 ms cumulative desynchronization relative to the scanner timeline. This manifests as
a slowly increasing offset between scanner-derived event timestamps and EEG-derived event
timestamps. Periodic re-synchronization using TR trigger pulses and the analog trigger
correction workflow from this tutorial is the standard remedy. [UNCERTAIN: the 20 ppm drift
figure is a plausible order-of-magnitude estimate based on typical crystal oscillator
specifications; actual drift for specific amplifiers requires empirical measurement.]]

---

## Key Structural Imaging Concepts Introduced

**MRI-compatible stimulus delivery (pneumatic audio):** Sound is conducted through a plastic
tube from an amplifier outside the scanner room to insert earphones in the bore. The acoustic
transit time (~4-18 ms depending on tube length) adds a constant delay analogous to Delay #2
in this tutorial. Tube frequency response is low-pass, attenuating frequencies above
approximately 2-4 kHz and distorting waveform morphology.

**MRI-compatible visual stimulus delivery:** Back-projection screens, fiber-optic goggles,
or LCD goggles inside the bore. Each introduces a device-specific onset delay and a jitter
up to one video frame (8.3-16.7 ms). Photodiode-based trigger correction (mentioned in the
tutorial) is the standard mitigation.

**Scanner TR trigger pulse:** A TTL signal output by the MRI scanner at the start of each
volume acquisition. Used to synchronize stimulus delivery, EEG recording clocks, and
physiological monitoring. Subject to a scanner-model-specific delay relative to the actual
RF excitation event; requires empirical calibration.

**Gradient artifact (simultaneous EEG-fMRI):** Large-amplitude electromagnetic interference
induced in EEG electrode leads by rapidly switching magnetic field gradients. Occurs at TR
periodicity. Amplitude is typically 100-1000x the EEG signal amplitude. Must be removed before
standard EEG processing (including analog trigger detection) can be applied.

**EEG clock drift (simultaneous EEG-fMRI):** Gradual desynchronization between the EEG
amplifier's internal clock and the MRI scanner's highly stable gradient timing clock.
Cumulative over long sessions. Corrected by periodically re-anchoring EEG event timestamps
to scanner TR trigger pulses.

**Simultaneous EEG-fMRI (general):** Acquisition of EEG and BOLD fMRI signals concurrently,
allowing direct mapping between electrophysiological events (IEDs, seizures, cognitive
responses) and hemodynamic (BOLD) responses. Requires MRI-compatible EEG hardware, gradient
artifact removal, and careful trigger synchronization of the type described in this tutorial.

**Sparse/clustered fMRI acquisition:** An fMRI acquisition strategy that introduces silent
gaps between volume acquisitions to allow presentation of auditory stimuli without acoustic
masking from scanner noise. Simplifies analog trigger detection on the audio channel by
reducing gradient artifact contamination during stimulus delivery windows.

---

## MRI Pitfalls for Epilepsy Datasets

**Gradient artifact masking audio channel:** In continuous EPI acquisition (standard for
clinical fMRI), the analog audio channel carries large gradient artifacts throughout the
session. Applying the tutorial's threshold detection (threshold = X * std(entire_file)) without
first removing gradient artifacts will produce a grossly inflated std estimate and will either
miss all audio events (threshold too high) or detect every gradient spike as a trigger
(threshold too low after std inflation). Gradient artifact subtraction must precede analog
trigger detection.

**Pneumatic tube delay not documented:** In multicenter epilepsy research studies, different
sites use different MRI-compatible audio delivery systems with different tube lengths. If tube
delay is not measured at each site and documented in the BIDS sidecar files, pooled latency
analyses across sites will have a spurious inter-site delay confound on the order of 5-15 ms.

**EEG amplifier delay in ictal EEG-fMRI:** Epilepsy EEG-fMRI sessions often use the EEG
spike onset as the event of interest for BOLD modeling. The EEG amplifier introduces a
fixed digitization delay relative to the scanner trigger. If this delay is not characterized
and the spike timestamp is taken directly from the EEG file without correction, the BOLD
regressor will be misaligned by a constant offset, reducing sensitivity and potentially
causing false-negative maps in MRI-negative epilepsy patients where BOLD signals are already
near the detection threshold.

**Video frame jitter in visual mapping fMRI (language/motor):** In presurgical functional MRI
for epilepsy surgery planning, visual stimulus delivery via LCD goggles with one-frame jitter
(16.7 ms at 60 Hz) degrades visual evoked potential (VEP) amplitudes if EEG is recorded
simultaneously. The analog trigger correction workflow in this tutorial is directly applicable:
a photodiode taped inside the goggle lens, recording on an analog channel, enables per-trial
jitter correction identical to the audio correction described in Steps 3-4.

**Clock drift in long ictal sessions:** Spontaneous seizure EEG-fMRI sessions can require
patients to remain in the scanner for 30-90 minutes awaiting an event. Over this duration,
EEG clock drift can accumulate to 36-108 ms (assuming 20 ppm [UNCERTAIN: see Step 7 note]).
For seizure onset latency mapping (identifying which region seizes first), this drift magnitude
is scientifically significant and must be corrected using TR trigger re-anchoring.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
Stimulus timing analysis for clinical functional mapping must be performed within a validated
clinical workflow by qualified specialists.
