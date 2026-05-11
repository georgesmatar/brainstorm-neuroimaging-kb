---
agent: eeg-seeg-expert
source_tutorial: artifactsdetect
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 12 — Artifact Detection

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Signal Processing Context

Tutorial 12 addresses one of the most consequential steps in any EEG or MEG pipeline: the
systematic identification and marking of non-neural signal contamination before artifact removal
is performed. The tutorial covers physiological artifact detection (cardiac and ocular) as well
as generic threshold-based detection applicable to a wider class of transients.

From a signal processing perspective, artifact detection is fundamentally a binary classification
problem in continuous time: for each sample or epoch, a decision is made between "neural signal"
and "artifact." The sensitivity/specificity tradeoff is central to every algorithmic choice
described in this tutorial. The downstream consequence of this classification — SSP or ICA
cleaning — means that both false positives (incorrectly marked neural events) and false negatives
(missed artifacts) produce systematic errors in the cleaned signal.

For epilepsy datasets specifically, this classification problem is made substantially harder by
the fact that genuine pathological neural events (interictal discharges, seizure onset patterns,
high-frequency oscillations) may occupy the same amplitude and frequency space as common
artifacts. This tutorial uses MEG data as its working example, but the principles extend directly
to scalp EEG and SEEG depth recordings, with important modality-specific caveats addressed below.

---

## Step-by-Step Expert Notes

### Step 1: Visual Identification of Artifacts

**What is actually happening (signal perspective):**
Visual inspection is the gold standard against which all automated detection is evaluated. When
an experienced electrophysiologist identifies a blink artifact at ~20.8 s in the VEOG channel,
they are recognizing a characteristic morphological signature: a slow biphasic deflection
typically 100–400 ms in duration, with amplitude in the range of 50–200 microvolts in VEOG,
and a corresponding frontal field distribution across MEG sensors driven by the corneoretinal
dipole. The corneoretinal potential arises because the cornea is electrically positive relative
to the retina; eyelid closure moves this approximately +1 mV dipole downward, generating a
large potential field recorded by frontal EEG electrodes and a spatially distributed magnetic
field recorded by MEG gradiometers.

Heartbeat artifacts in MEG arise from two sources: the magnetohydrodynamic effect (blood flow
in the aorta during systole generates an electrical current in the magnetic field of the MEG
scanner) and direct cardiac electromagnetic fields from the heart muscle. The QRS complex —
specifically the R-peak — produces the largest field excursion and serves as the reliable
timing anchor for detection.

[EXPERT NOTE: In MEG, cardiac artifacts are often more prominent than in EEG because MEG is
more sensitive to deep sources, and the heart is a large, deep, rhythmically active electrical
source. In scalp EEG, cardiac artifact amplitude is typically 10–50 microvolts — smaller but
still clinically significant, particularly for montages with electrodes near the neck or temples.]

**Common mistakes:**
Beginners often skip or rush visual inspection and proceed directly to automated detection. This
is problematic because it removes the ability to detect when the reference channel (ECG or EOG)
itself is pathological. A poorly placed ECG electrode with high impedance may produce a noisy,
low-amplitude signal that the automated algorithm will fail to detect reliably. Similarly, a
VEOG electrode with poor contact produces baseline wander that can trigger excessive false
detections. Visual inspection before running automation prevents downstream failures.

**SEEG-specific notes:**
SEEG recordings typically do not include dedicated EOG or ECG channels as standard, though many
SEEG acquisition systems allow auxiliary channel recording. In SEEG datasets, cardiac artifact
appears as a periodic waveform on all depth electrodes, with amplitude varying by electrode
depth and proximity to cardiac structures. It is particularly prominent in mesial temporal
contacts near the hippocampus and parahippocampal gyrus, where the electrode trajectory passes
near vascular structures. Visual inspection should include reviewing contacts in different brain
regions to assess cardiac artifact distribution before deciding on a cleaning strategy.

**Epilepsy connection:**
In epilepsy EEG, visual inspection by a trained electroencephalographer before running
automated detection serves to identify whether any artifact type morphologically resembles
epileptiform activity in that specific patient. This patient-specific knowledge informs
threshold calibration in subsequent steps. Critically, this step identifies whether the ECG
channel is clean enough to serve as the reference for heartbeat detection — a failed ECG
channel means the automated detection will produce unreliable markers, and the SSP-based
cardiac cleaning will be compromised.

**Parameter tradeoffs:**
The 3-second page length recommended in the tutorial is appropriate for visualizing individual
blink and heartbeat events. For epilepsy datasets, longer page lengths (10–30 seconds) may be
preferable during initial review to assess the overall character of background activity, seizure
occurrence rate, and artifact distribution. Shorter pages are appropriate once a specific
artifact type is being characterized.

---

### Step 2: Detect Heartbeats

**What is actually happening (signal perspective):**
The heartbeat detection process applies a QRS detection algorithm to the ECG reference channel.
The expected yield for a 360-second recording at 77 bpm is 360 * 77/60 = 462 events, making
the 464 events reported by Brainstorm internally consistent.

[UNCERTAIN: The exact R-peak detection algorithm used by Brainstorm's Detect heartbeats process
is not specified in the tutorial source. Common approaches include: (1) amplitude thresholding
after bandpass filtering (10–40 Hz to enhance QRS morphology), (2) the Pan-Tompkins algorithm
(differentiation, squaring, moving window integration, and adaptive thresholding), and (3)
template matching against a prototype QRS waveform. The ECG-type frequency band of 10–40 Hz
used in the custom detection step (Step 7) suggests a bandpass-then-threshold approach is
employed, but this is not confirmed for the dedicated heartbeat detector.]

The ECG signal in a standard limb lead configuration shows: P wave (atrial depolarization,
50–150 ms before QRS), QRS complex (ventricular depolarization, ~80–120 ms duration, largest
amplitude, used for detection), T wave (ventricular repolarization, 200–400 ms after QRS). The
QRS R-peak is chosen as the timing marker because it is the highest-amplitude, sharpest feature
— most reliably detected even in moderately noisy recordings.

**Common mistakes:**
The most consequential mistake is using a saturated or noisy ECG channel. Saturation occurs
when the cardiac signal amplitude exceeds the ADC range of the recording system; the resulting
clipped waveform has altered morphology that detection algorithms handle poorly. Electrode pop
artifacts on the ECG channel create large transient signals that can be mis-detected as QRS
complexes, generating spurious cardiac event markers. The recommended verification step of
comparing detected count to expected count (bpm * recording duration / 60) is a necessary
sanity check: a count of 50 events for a 360-second recording at normal heart rate indicates
severe under-detection; a count of 2000 events indicates excessive false detections.

**SEEG-specific notes:**
When no dedicated ECG channel is available in a SEEG dataset, it is sometimes possible to use
a white-matter SEEG contact (electrically quiet, low local field potential amplitude) as a
proxy cardiac reference if the cardiac artifact is prominent on that contact. However, this
approach conflates neural signal with artifact and should be used cautiously. An alternative
is to compute the average cardiac waveform across multiple channels where cardiac periodicity
is strong, then use that as the reference template.

[EXPERT NOTE: Some SEEG systems (e.g., Micromed SD LTM, DeltaMed Coherence) include an
auxiliary ECG channel by default. Always check the recording system documentation and channel
list before concluding that no ECG reference is available. The channel may be labeled
differently (e.g., EKG, ECGL, Poly1) depending on site convention.]

**Epilepsy connection:**
Unremoved cardiac artifacts are a significant source of false positive interictal discharge
detections in automated spike detection algorithms. The cardiac artifact waveform, particularly
after propagation through a referential montage, can produce a sharp deflection with a
morphology that mimics an interictal spike or sharp wave. This is especially problematic in
temporal lobe epilepsy datasets where mesial temporal contacts are near vascular structures
and exhibit high-amplitude cardiac artifact. Systematic cardiac event marking is therefore
a prerequisite for both manual and automated interictal spike analysis.

**Parameter tradeoffs:**
Using a restricted time window rather than the full recording is appropriate when ECG quality
varies across the recording (e.g., after electrode repositioning). Detecting on only the clean
segment produces higher-quality event markers, though with reduced total event count. For SSP
computation, the minimum recommended event count is typically 30–50 events to produce a stable
spatial filter; with 464 events from 360 seconds, this tutorial's dataset is well-powered.

---

### Step 3: Detect Eye Blinks

**What is actually happening (signal perspective):**
The blink artifact is generated by the corneoretinal potential — a standing potential of
approximately 0.4–1.0 mV with the cornea positive relative to the retina. During a blink,
the eyelid sweeps downward, moving this dipole and changing the potential at electrodes placed
above and below the eye. The VEOG electrode configuration (one electrode above the eye, one
below or at the outer canthus) captures this as a large positive deflection when the eyelid
closes and returns to baseline as the eye reopens.

The blink waveform in VEOG has characteristic morphology: fast onset (eyelid closing, ~100 ms),
slower return to baseline (eyelid opening, ~200–300 ms), resulting in an asymmetric triangular
or bell-shaped waveform. Peak amplitude in VEOG is typically 50–200 microvolts for EEG systems
and the signal propagates to frontal MEG sensors through the electric field.

The frequency content of a blink is primarily in the 1–10 Hz range, explaining why the
tutorial's generic custom detection uses a 1.5–15 Hz bandpass before thresholding for EOG-type
artifacts. Filtering outside this band before detection would suppress the blink signal and
reduce detection sensitivity.

**Common mistakes:**
Using the HEOG channel instead of VEOG for blink detection is the canonical error described in
the tutorial. HEOG captures horizontal eye movements (saccades) rather than blinks, because the
HEOG electrode pair is placed at the outer canthi of both eyes. Saccades produce a
characteristic sharp step-like deflection that persists for the duration of the gaze shift,
morphologically distinct from the symmetric blink transient. While saccades are also artifacts
that should be cleaned, they require separate treatment because their spatial distribution
across scalp EEG differs from blinks.

[EXPERT NOTE: Saccade artifacts are systematically underappreciated in EEG/MEG epilepsy
studies. A horizontal saccade produces a dipolar field distribution across the scalp with
maximum amplitude at frontal temporal electrodes. This distribution overlaps with the typical
field of interictal discharges from orbitofrontal and anterior temporal epileptogenic zones,
creating a systematic confound in source analysis of these networks. The HEOG channel, if
recorded, should be used to mark saccade events separately from blink events, and ICA or SSP
components associated with saccades should be removed in addition to blink components.]

**SEEG-specific notes:**
SEEG recordings are much less affected by ocular artifacts than scalp EEG, because depth
electrodes record local field potentials from small tissue volumes at depth, and the ocular
dipole field decays rapidly with distance. Mesial frontal SEEG contacts (e.g., in cingulate
or supplementary motor area trajectories) may show residual ocular artifact, but it is
typically small compared to local neural signals. Ocular artifact removal is therefore rarely
a high priority for SEEG preprocessing, though it should still be verified on frontal contacts.

**Epilepsy connection:**
Blink artifacts are the leading cause of false frontal spike detections in automated scalp EEG
spike detection systems. The blink waveform — particularly its rapid onset phase — has an
amplitude and duration that falls within the range of frontal interictal discharges in frontal
lobe epilepsy. Automated spike detectors without pre-cleaned EOG artifacts systematically
over-report frontal interictal activity. This is especially problematic when a clinician or
researcher uses detection rate as a measure of frontal epileptic activity burden.

**Parameter tradeoffs:**
The 15 blink events detected in run #01 of the tutorial is a low count for a 360-second
recording (approximately one blink per 24 seconds, versus a typical adult spontaneous blink
rate of 10–20 per minute). This is consistent with the task-engaged, eyes-open MEG protocol
used in the auditory oddball paradigm, where subjects suppress blinking during stimulus
presentation. Lower blink rates produce fewer training events for SSP computation; if count
falls below approximately 20, consider whether SSP is adequately powered or whether ICA with
manual component identification is preferable.

---

### Step 4: Remove Simultaneous Blink and Heartbeat Events

**What is actually happening (signal perspective):**
When a blink and a heartbeat coincide within a 250 ms window, the MEG/EEG signal at those
time points is a superposition of both artifact waveforms. Including such composite events in
the training set for either the cardiac SSP component or the blink SSP component introduces
cross-contamination: the spatial filter computed from composite events will capture a mixture
of the cardiac and ocular field distributions rather than the pure cardiac or pure ocular
distribution. The resulting SSP projection matrix will be suboptimal, leaving residual artifact
of both types.

The 250 ms window choice is motivated by the temporal extent of the QRS artifact in MEG
(typically 100–200 ms) and the blink onset (typically 100–400 ms). Any cardiac event within
250 ms of a blink center is likely to co-occur with substantial blink-related field distortion.

The reduction from 465 to 456 cardiac events (loss of 9 events) is small, reflecting the
relatively low overlap probability between blinks (~15 events) and heartbeats (~464 events) in
a 360-second recording. With higher blink rates (as seen in anxious patients or those with dry
eyes), the loss could be substantially larger.

**Common mistakes:**
Skipping this step is the primary error. The consequence is subtle — cleaning will proceed, but
the SSP components will capture slightly mixed artifact topographies. This rarely causes
catastrophic failure but systematically degrades the quality of artifact removal, leaving small
residual artifacts that accumulate across repeated trials.

[EXPERT NOTE: The direction of removal matters. The tutorial removes cardiac events near blinks
(keeping blink events intact), not the reverse. This asymmetry is justified by two factors:
(1) blinks are less frequent and each event is more valuable to preserve, and (2) cardiac
events are far more numerous so the loss of a few near-blinks is statistically negligible for
SSP computation quality. Reversing the removal direction — removing blinks near cardiac events
— would be problematic because blink training sets are already small.]

**SEEG-specific notes:**
This step is specific to systems where both cardiac and ocular reference channels exist and
where SSP-style cleaning is planned. For SEEG recordings without EOG channels, this step is
not applicable. For hybrid SEEG + scalp EEG recordings (which are used in some presurgical
evaluation protocols), this step remains relevant for the scalp EEG channels.

**Epilepsy connection:**
The quality of the separation between cardiac and ocular artifact training sets directly affects
the quality of neural signal preservation after SSP cleaning. In epilepsy datasets, residual
cardiac artifact after suboptimal SSP cleaning can increase false positive interictal spike
rates. The 250 ms exclusion window is a conservative but appropriate choice for typical adult
heart rates; at higher heart rates (>100 bpm, as seen during seizures or post-ictal states),
the inter-beat interval shortens and the risk of cardiac-blink overlap increases.

---

### Step 5: Batch Processing Run #02

**What is actually happening (signal perspective):**
The event counts for run #02 (cardiac: 472 events, blink: 19 events) are slightly higher than
run #01 (cardiac: 464, blink: 15). This reflects normal biological variability: small changes
in heart rate and blink frequency between recording runs are expected and do not indicate a
pipeline error. The consistent order of magnitude confirms the detection parameters are
appropriate for this recording system and subject.

**Common mistakes:**
Not performing a cross-run sanity check on event counts. A detection that produces zero events
or an order-of-magnitude different count in a second run from the same session and same subject
indicates a parameter or channel quality issue that must be resolved before proceeding.

**SEEG-specific notes:**
In SEEG epilepsy monitoring, recordings often span multiple days (72–168 hours for presurgical
evaluation). Batch processing with pipeline scripts is essential at this scale — manual
detection on multi-day recordings is not feasible. The Brainstorm pipeline editor approach
demonstrated here scales directly to such datasets.

[EXPERT NOTE: For multi-day SEEG recordings, artifact characteristics can shift over time due
to electrode movement, impedance changes, and patient posture changes. It is good practice to
split multi-day recordings into daily segments and verify detection counts within each segment
before applying a single global threshold. Drift in ECG quality is particularly common as
surface electrode adhesive degrades over 48–72 hours.]

---

### Step 6: Artifacts Classification by Shape Correlation

**What is actually happening (signal perspective):**
Shape correlation classification recognizes that even "homogeneous" artifact types exhibit
morphological variability. Eye blinks, for example, vary in amplitude (partial vs. full
blinks), asymmetry (unequal left/right eye closure), and duration depending on subject state
and oculomotor habits. Cardiac artifacts in MEG vary with respiration (respiratory
modulation of cardiac field amplitude), subject position, and heartbeat morphology variation
(e.g., ectopic beats, which have a different QRS morphology than sinus beats).

The correlation threshold of 0.8 is a moderate criterion. Events with pairwise waveform
correlation above 0.8 are treated as morphologically similar and grouped into the same
subcategory. The minimum category size of 5 events ensures that only morphologically coherent,
statistically meaningful groups are retained for SSP training. Categories with fewer than 5
events are deleted because they are insufficient to estimate a stable spatial component.

[UNCERTAIN: The tutorial notes the exact correlation metric is not specified. Pearson correlation
applied to the raw waveform within a fixed time window centered on the detected event is the
most likely implementation, but normalized cross-correlation or other similarity measures are
also plausible.]

**Common mistakes:**
Setting the correlation threshold too high (e.g., 0.95) can fragment what should be a single
artifact category into many small subcategories, most of which fall below the minimum count
threshold and are deleted. This reduces the effective training set size below what is needed
for reliable SSP. Setting it too low (e.g., 0.5) merges morphologically distinct events into
a single category, reducing the purity of the training set.

**SEEG-specific notes:**
For SEEG cardiac artifact classification, ectopic beats (premature ventricular contractions or
premature atrial contractions) produce visually distinct QRS morphologies. In a patient with
frequent ectopic beats, the shape classification step correctly separates sinus-rhythm cardiac
events from ectopic events into distinct categories, improving the quality of SSP training for
the dominant (sinus) morphology.

**Epilepsy connection:**
This step has an indirect but important epilepsy-specific implication. In patients with
asymmetric eye movements (e.g., due to a sixth nerve palsy, nystagmus, or habitual gaze
preference), blink artifacts may be systematically asymmetric across MEG channels. Shape
classification separates these asymmetric blinks from symmetric ones, and the SSP component
computed from the dominant symmetric category may not adequately clean asymmetric blinks.
Recognizing this limitation during this step prevents the false assumption that blink artifact
has been fully removed after SSP.

**Parameter tradeoffs:**
The interaction between correlation threshold and minimum category size creates a tradeoff:
lowering the threshold increases category membership (more events per category) but decreases
morphological purity; raising it increases purity but risks creating many small categories
that are deleted. For large blink counts (>100 events), a threshold of 0.85–0.9 is appropriate.
For small blink counts (15 events, as in this tutorial), a threshold of 0.75–0.8 is preferable
to avoid excessive fragmentation.

---

### Step 7: Custom Event Detection (Generic Threshold-Based)

**What is actually happening (signal perspective):**
The generic threshold-based detector implements a three-stage pipeline:

1. Band-pass filter the signal to the frequency band of interest (1.5–15 Hz for EOG-like
   artifacts; 10–40 Hz for ECG-like artifacts). This emphasizes signal components in the
   artifact's characteristic frequency range while suppressing DC drift, slow baseline wander,
   and high-frequency noise.

2. Compute the signal amplitude envelope or absolute value at each sample and compare against
   a threshold defined as N standard deviations above the mean absolute value. For EOG, 2 std
   is used (lower threshold, appropriate for frequent blink events). For ECG, 4 std is used
   (higher threshold, appropriate for less frequent but larger QRS peaks).

3. Apply a minimum inter-event interval (500 ms for ECG-type) to prevent the same physical
   event from generating multiple markers (double-detection within one artifact transient).

The mathematical formulation is:
- Filter x(t) through bandpass H(f) to obtain x_f(t)
- Compute threshold T = N * std(x_f(t))
- Mark event at local maximum of |x_f(t)| where |x_f(t)| > T
- Enforce minimum inter-event interval (refractory period)

This approach is essentially a matched filter followed by an adaptive threshold, where the
bandpass filter acts as an approximate matched filter for the artifact's spectral profile.

**Common mistakes:**
The two-sided failure mode is the central challenge of threshold detection:

*Too low a threshold (false positive excess):* At 2 std threshold on a Gaussian signal, 5% of
all samples will exceed the threshold by chance alone. This is appropriate for frequent events
(blinks occur every few seconds), but choosing 2 std for infrequent events (heartbeats, electrode
pops) produces excessive false detections. The 4 std threshold for ECG-type events is calibrated
to this reality: at 4 std, only 0.006% of samples exceed the threshold by chance.

*Too high a threshold (false negative excess):* Setting an excessive threshold for EOG detection
(e.g., 5 std) will miss partial or small-amplitude blinks, producing an incomplete training
set for SSP computation and leaving residual blink artifact after cleaning.

A common specific mistake is using the EOG frequency band (1.5–15 Hz) for ECG detection. This
band includes the low-frequency component of the QRS complex but also passes the slow baseline
drift, making the 4 std threshold much harder to calibrate properly.

**SEEG-specific notes:**
Generic threshold detection has direct applications in SEEG for detecting two important artifact
types not addressed by dedicated Brainstorm processes:

*Electrode movement artifacts:* Physical movement of SEEG electrodes (coughing, repositioning,
strong limb movements) produces large, broadband transient signals across many contacts
simultaneously. Detecting these with a 0.1–50 Hz bandpass and a conservative 5–6 std threshold,
followed by marking the affected epoch as a bad segment, is appropriate. The key signature
distinguishing electrode movement from seizure onset is simultaneous involvement of all contacts
on an electrode (the entire shaft moves), whereas seizure onset typically starts on one or a
few contacts before propagating.

*Cable artifacts (movement-induced cable displacement):* Cable sway introduces a sinusoidal
or low-frequency artifact at the frequency of cable oscillation (typically 0.5–5 Hz). This
can be mistaken for a slow wave or ictal rhythm. Detection using a 0.5–3 Hz bandpass and
amplitude threshold, combined with visual verification of simultaneity across all contacts
of the same cable bundle, allows reliable identification.

[EXPERT NOTE: SEEG recordings from prolonged monitoring (72+ hours) accumulate a variety of
unique artifact types not well represented in standard EEG artifact taxonomies. These include:
(1) electrode impedance drift artifacts (slow baseline drift on individual contacts as impedance
increases over days), (2) CSF pulsation artifacts on contacts situated in CSF-filled sulci
(periodic, frequency-matched to respiration), (3) radio-frequency interference from hospital
telemetry equipment appearing as high-frequency narrowband noise, and (4) electromagnetic
interference from MRI trolleys passing nearby. Each requires adaptation of the frequency band
and threshold parameters for reliable detection.]

**Epilepsy connection:**
Custom threshold detection can theoretically be adapted for automated interictal spike detection
by using a frequency band of 5–70 Hz (capturing the sharp component of spike-wave complexes)
and a threshold of 3–4 std. However, the tutorial correctly notes that purpose-built spike
detection tools are preferred for this application. Purpose-built spike detectors incorporate
morphological constraints (duration 20–200 ms, followed by slow wave, sharpness measured by
second derivative) that substantially reduce false positive rates compared to simple threshold
detection.

[EXPERT NOTE: A critical and frequently overlooked issue specific to epilepsy datasets: if
threshold-based detection is applied to a channel that contains frequent interictal spikes,
the standard deviation used as the threshold basis is inflated by the spike amplitudes
themselves. This makes the threshold artificially high, causing the detector to miss smaller
spikes. Using the median absolute deviation (MAD) as the threshold basis — as Brainstorm does
for some detection modes — is more robust because MAD is insensitive to the outlier spike
values. The relationship between MAD and standard deviation for Gaussian noise is:
std ≈ 1.4826 * MAD.]

**Parameter tradeoffs:**
The frequency band choice is the most consequential parameter:
- Narrow band (e.g., 10–40 Hz for cardiac) increases specificity by excluding artifacts with
  different spectral profiles, but reduces sensitivity for artifacts with energy outside the
  band (e.g., high-amplitude low-frequency drift contaminates threshold estimation).
- Wide band (e.g., 1–100 Hz) captures artifacts with broad spectral content (electrode pops,
  movement) but also captures brain signal, increasing false positive rates.
- Muscle burst detection requires a high-frequency band (100–200 Hz) where muscle artifact
  energy is concentrated and background EEG power is low, giving the best signal-to-noise ratio
  for muscle-versus-neural discrimination.

---

### Step 8: Troubleshooting Failed Detection

**What is actually happening (signal perspective):**
Detection failures fall into two categories with distinct causes and remedies:

*Zero detections:* The threshold is too high relative to the signal, or the reference channel
lacks the target signal. For ECG at 4 std: if the ECG electrode is displaced and signal
amplitude drops by a factor of 10, the z-score of the QRS peak falls from, e.g., 8 std to
0.8 std — below the threshold. Reducing the threshold does not help if the signal is absent;
the channel must be verified. For blinks at 2 std: if the VEOG electrode has very high
impedance, the signal is attenuated by the input impedance of the amplifier.

*Excessive detections (order of magnitude too many):* The threshold is too low, or the
reference channel contains large-amplitude noise that triggers false detections. Common cause
for ECG: cable noise at ECG lead frequencies (10–40 Hz) with amplitude comparable to QRS
peaks. Increasing threshold from 4 to 6 std, or applying a narrower band (15–35 Hz) to
exclude cable noise, typically resolves this.

**Common mistakes:**
Applying the same threshold adjustment without first visually inspecting the reference channel.
If the ECG channel shows a flat line, saturation, or random noise, threshold adjustment will
not produce valid detections regardless of the value chosen. The correct sequence is:
(1) visualize the reference channel, (2) assess whether the target waveform (QRS, blink) is
present and identifiable, (3) adjust threshold only if the target waveform is present but not
being detected.

**Epilepsy connection:**
In epilepsy monitoring, particularly during prolonged SEEG/EEG recordings, ECG electrode
quality degrades over days. Periodic verification of ECG and EOG channel quality at the start
of each day's processing is important. A detection failure discovered late in the pipeline
(after SSP computation) requires going back to the detection step and reprocessing all
downstream steps.

---

### Step 9: Other Detection Processes

**What is actually happening (signal perspective):**
The tutorial briefly describes a family of supplementary detection processes:

*Peak-to-peak amplitude detection for bad channels:* Computes max(x) - min(x) within a sliding
window. For a channel with normal EEG activity, this value has a predictable distribution.
Channels with vastly elevated peak-to-peak values (typically > 5× the median across channels)
are flagged as potentially bad. The caution about this method in the tutorial source is
well-founded: amplitude statistics are highly sensitive to the presence of epileptic spikes,
which legitimately elevate single-channel peak-to-peak values without the channel being bad.

*Gradient threshold detection:* The first temporal derivative of the signal (|dx/dt|) is
maximized by abrupt signal transitions. This is the signature of electrode pop artifacts, which
are rectangular step functions in the time domain. A large |dx/dt| at a single time point,
followed by a signal at a different DC level, is pathognomonic for an electrode pop.

*Analog trigger detection:* Extracts timing events from a hardware trigger channel, typically
a photodiode signal or parallel port strobe from a stimulus delivery system. This is used for
stimulus-synchronized epoching, not artifact detection per se, but is included in the
detection toolkit because triggers are recorded as analog channels in some systems.

*Movement detection:* In MEG systems with head position tracking (e.g., continuous HPI in CTF
systems), the head position and orientation can be monitored throughout the recording. Large
head movements (typically >1 cm displacement) are flagged as movement events. This is relevant
for epilepsy because seizures frequently involve head and body movement, causing large
correlated artifacts across all channels simultaneously.

**SEEG-specific notes:**
Peak-to-peak and gradient detection are the most relevant supplementary methods for SEEG, where
they serve to identify:
- Dead channels (peak-to-peak amplitude near zero, indicating disconnected or short-circuited
  contacts)
- Saturated channels (peak-to-peak amplitude at or near the ADC maximum, typically fixed at
  the amplifier's input range limit)
- Short-circuit between adjacent contacts (identical signals on two contacts, detectable by
  near-perfect cross-correlation)

[EXPERT NOTE: Short-circuit between adjacent SEEG contacts is a serious data quality issue that
is underdiagnosed in published SEEG studies. It occurs when blood, CSF, or electrode gel
creates a conductive bridge between two contacts on the same electrode shaft. The result is
that both contacts record an average of their local fields, with the contact spacing effectively
becoming zero. This eliminates the spatial resolution of the bipolar montage at that location.
Detection: compute the correlation coefficient between adjacent contact pairs across the
recording; pairs with r > 0.98 should be flagged for manual inspection.]

**Epilepsy connection:**
Amplitude and gradient thresholding must be calibrated carefully in epilepsy recordings because
the pathological signals of interest — epileptic spikes (sharp morphology, high amplitude),
fast ripples (high-frequency, high-amplitude), and ictal discharges (sustained high-amplitude
rhythmic activity) — all produce large amplitude and gradient values. A threshold calibrated
to flag "normal" amplitude excursions as artifacts will systematically mis-classify epileptic
activity as artifact and remove it from the analysis.

[RESEARCH AND EDUCATION ONLY — the identification and quantification of pathological signals
such as high-frequency oscillations and ictal onset patterns for surgical planning purposes
is investigational and must be interpreted by qualified epileptologists. This commentary is
for research and education only.]

The standard approach in epilepsy preprocessing is to apply artifact detection conservatively
(high thresholds), then verify flagged segments visually before marking them as bad. The
alternative — applying low thresholds and then filtering out flagged segments algorithmically —
risks systematic removal of genuine epileptic events from the analysis.

---

## Key Signal Processing Concepts Introduced

**EOG (Electrooculogram):** A DC-coupled recording of the standing corneoretinal potential
and its changes with eye movement. The VEOG (vertical EOG) captures blinks as a large positive
deflection (100–400 ms duration, 50–200 microvolts amplitude) corresponding to eyelid closure
sweeping the corneoretinal dipole downward. The HEOG (horizontal EOG) captures saccades as
step-like deflections corresponding to lateral gaze shifts. The two are generated by the same
corneoretinal potential but measured along orthogonal axes.

**ECG (Electrocardiogram) and QRS Complex:** The ECG records cardiac electrical activity
through skin surface electrodes. The QRS complex — the largest and sharpest deflection in the
ECG waveform, lasting ~80–120 ms — corresponds to rapid ventricular depolarization and serves
as the timing reference for heartbeat event marking. QRS amplitude and morphology vary with
electrode placement, subject position, and cardiac rhythm; ectopic beats (PVCs, PACs) produce
altered QRS morphologies that complicate automated detection.

**Threshold-Based Artifact Detection:** A detection strategy that marks time points or epochs
where a signal feature (amplitude, envelope, peak-to-peak, gradient) exceeds a threshold
defined in units of standard deviations or absolute amplitude. The fundamental sensitivity/
specificity tradeoff is governed by the threshold: lower values detect more events (higher
sensitivity, lower specificity) and higher values detect fewer (lower sensitivity, higher
specificity). The optimal threshold depends on artifact frequency relative to the signal of
interest.

**Median Absolute Deviation (MAD):** A robust estimator of signal spread defined as
MAD = median(|x_i - median(x)|). Unlike standard deviation, MAD is insensitive to outliers
because the median is used rather than the mean. For epilepsy signals containing large-amplitude
spikes, MAD provides a more reliable estimate of background noise level than standard deviation,
which is inflated by spike amplitudes. MAD can be converted to a standard-deviation-equivalent
by multiplying by 1.4826 under Gaussian assumptions.

**Peak-to-Peak Amplitude:** The difference between the maximum and minimum signal values within
a time window (max(x) - min(x)). Simple to compute but sensitive to individual outlier samples;
a single sample spike in an otherwise clean channel can produce a very large peak-to-peak value.
For artifact detection in epilepsy recordings, peak-to-peak is most reliable for identifying
saturated channels (where the value is clamped at the ADC ceiling) and dead channels (where
the value is near zero).

**Signal Gradient (Rate of Change):** The first temporal derivative of the signal, approximated
as |x(t+1) - x(t)| / dt. Electrode pop artifacts — abrupt jumps in the DC baseline due to
electrode displacement or impedance changes — produce very large gradient values at the jump
onset. Because neural signals change smoothly (maximum neural signal rise rate is limited by
dendritic time constants and conduction velocities), large gradient values are reliable
indicators of artifactual signal discontinuities.

**Shape Correlation Classification:** A post-detection step that groups detected events by
waveform similarity. Events are compared pairwise using a correlation metric; those exceeding
a similarity threshold are placed in the same morphological category. This step serves to
separate morphologically distinct artifact subtypes (e.g., full vs. partial blinks, sinus vs.
ectopic heartbeats) for independent treatment, and to identify and discard atypical events
(e.g., mis-detections, composite events) that would contaminate SSP training data.

**Bipolar Montage (SEEG-specific concept):** Adjacent SEEG contacts on the same electrode
shaft are differenced (contact A minus contact B) to create bipolar channels. This differencing
eliminates common-mode signals that are identical on adjacent contacts — including cardiac
artifact, powerline noise, and cable artifacts — while preserving signals that differ between
contacts (i.e., local field potentials from the tissue between the two contacts). The spatial
resolution of a bipolar SEEG channel is approximately the inter-contact distance (typically
3.5–5 mm for standard depth electrodes). Artifact detection on SEEG data should be performed
on bipolar-referenced channels to avoid being dominated by common-mode noise.

---

## Pitfalls Specific to Epilepsy Datasets

- **Threshold calibration is pathology-dependent.** Standard artifact detection thresholds
  calibrated on healthy control recordings are not directly applicable to epilepsy datasets.
  Epileptic spikes, seizure discharges, and HFOs inflate amplitude statistics (mean, standard
  deviation), causing thresholds defined in standard-deviation units to underperform. Use MAD-
  based thresholds and calibrate on artifact-free, interictal-spike-free baseline segments.

- **Cardiac artifact mimics interictal spikes in referential montages.** The temporal ECG
  morphology, after propagation through a common-average reference EEG montage, can produce a
  sharp deflection with 20–80 ms duration — morphologically indistinguishable from an interictal
  spike in temporal electrodes. Systematic cardiac event marking and SSP/ICA cleaning is not
  optional in epilepsy EEG studies.

- **Blink artifacts produce false frontal spike detections.** The rapid onset of the blink
  waveform in frontal EEG channels is the leading cause of false positive frontal interictal
  discharge detection in automated spike detection systems. VEOG-based blink detection and
  cleaning is essential for frontal lobe epilepsy studies.

- **Muscle artifacts simulate HFOs on scalp EEG.** High-frequency muscle activity (80–300 Hz)
  is the most important false positive source for scalp-EEG HFO detection. Because the muscle
  frequency band overlaps with the HFO (ripple: 80–250 Hz; fast ripple: 250–500 Hz) frequency
  range, visual verification of candidate HFO events is mandatory. Temporal and frontotemporal
  electrodes are most susceptible. [RESEARCH AND EDUCATION ONLY — HFO analysis is investigational.]

- **ICA on epilepsy data requires careful component inspection.** Unlike routine EEG/MEG
  recording, epilepsy datasets may contain ICA components representing genuine epileptic
  discharges rather than artifacts. An ICA component with a dipolar scalp topography over the
  suspected epileptogenic zone and a time course containing spike-wave events should not be
  rejected without expert electrophysiological review. Automatic component rejection based
  solely on topographic criteria (e.g., frontal = eye, temporal = cardiac) is inappropriate
  for epilepsy data.

- **SEEG electrode movement artifacts during seizures.** Tonic-clonic and focal tonic seizures
  are accompanied by vigorous muscle activity and body movement that physically displaces SEEG
  electrodes and cables. The resulting artifacts can completely saturate all contacts during
  the period of maximal motor activity, obscuring the seizure's later evolution. Threshold-
  based artifact flagging of this post-ictal saturation period must be done with awareness
  that the preceding ictal period may be contained within the same epoch.

- **Dead channels in SEEG are not always obvious.** A dead SEEG contact recording only noise
  (due to contact breakage or disconnection) may have amplitude statistics within the normal
  range if the noise floor of the system is comparable to background neural activity. Visual
  inspection of the power spectral density (PSD) — specifically, the absence of any 1/f
  neural noise floor and the absence of network oscillations at alpha or beta frequencies —
  is more reliable than amplitude thresholding alone for identifying dead contacts.

- **Simultaneous artifact-seizure co-occurrence during EEG monitoring.** In prolonged epilepsy
  monitoring, seizures can occur at any time, including during periods of high artifact burden
  (patient moving, eating, etc.). Automated artifact detection that marks long continuous
  segments as bad will inadvertently exclude seizures from analysis. Review of all flagged
  bad segments is essential before removing them from an epilepsy dataset.

---

## Expert Notes on Brainstorm Implementation

**Heartbeat and blink detection as prerequisites for SSP:** Brainstorm's SSP workflow (Tutorial
13) requires artifact event markers as input. The markers produced in this tutorial feed
directly into the SSP computation in the next tutorial. The quality of the detection output
here therefore determines the quality of the subsequent cleaning step; there is no way to
compensate for poor artifact markers at the SSP stage.

**Event marker reuse across runs:** The "Transfer events" menu path (listed under
Artifacts > Synchronize > Transfer events) allows artifact markers from one run to be applied
to another. This is useful when reference channel quality is higher in one run and the detected
events from that run can be used as a template for cleaning another run recorded in the same
session. This feature should be used cautiously and only when the recording conditions (heart
rate, electrode contact) were stable across runs.

**Pipeline editor and batch processing:** The pipeline approach demonstrated in Step 5 (applying
the detection sequence to run #02) scales to large multi-session epilepsy datasets. Brainstorm
scripts allow artifact detection to be run non-interactively across hundreds of recording files,
which is essential for research-scale epilepsy databases.

**Bad segment marking versus artifact event marking:** The tutorial distinguishes between
artifact event markers (point events used as training data for SSP/ICA) and bad segment
annotations (continuous periods to be excluded from analysis, covered in Tutorial 14). Artifact
events detected in this tutorial feed into SSP cleaning rather than exclusion. This design
choice reflects the assumption that the recorded artifact is correctable by subspace projection.
When artifacts are not correctable (saturation, electrode disconnection, cable noise at
saturation level), bad segment marking (Tutorial 14) is the appropriate tool.

**Peak-to-peak bad channel detection limitations:** The tutorial source explicitly cautions
that peak-to-peak amplitude is not always a reliable quality marker. For epilepsy recordings,
this caution is doubly important: a channel with frequent high-amplitude interictal spikes will
score as "bad" by peak-to-peak criteria even though it is recording the most clinically
relevant signal in the dataset. PSD-based quality assessment (identifying the characteristic
1/f neural noise floor, network oscillations, and powerline harmonics) is a more reliable
channel quality metric for epilepsy data.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All signal processing content above is for research and education purposes.
HFO analysis referenced above is investigational and not validated for clinical use.
