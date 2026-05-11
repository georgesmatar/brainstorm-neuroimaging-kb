---
agent: eeg-seeg-expert
source_tutorial: artifactsfilter
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 10 — Power Spectrum and Frequency Filters

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Signal Processing Context

Tutorial 10 introduces two foundational operations that appear in every serious EEG and SEEG
preprocessing pipeline: spectral inspection of raw data using Power Spectral Density (PSD)
estimation, and targeted removal of technical noise using digital filters. Although the
tutorial demonstrates these operations on a MEG dataset, every concept applies directly —
and in several respects applies with greater urgency — to scalp EEG and SEEG depth
electrode recordings used in epilepsy research.

The core challenge this tutorial addresses is the coexistence of meaningful neural signals
(interictal spikes, ripples, fast ripples, alpha rhythms) with broadband and narrowband
technical artifacts (power line harmonics, electrode noise, cable vibration). Filters are
not neutral transformations: every filter changes signal morphology, introduces transient
distortions at recording boundaries, and can suppress oscillations of genuine physiological
interest. The expert's job is to choose filter parameters deliberately, verify the result
spectrally, and understand what has been irreversibly discarded.

The tutorial's five steps — compute PSD, interpret peaks, apply notch filter, verify result,
clean database — encode a diagnostic-then-intervene philosophy that is correct practice.
Applying filters without first inspecting the spectrum is a common beginner error with
consequences that compound through every downstream analysis.

---

## Step-by-Step Expert Notes

### Step 1: Evaluate Noise Level Using Power Spectrum Density (Welch)

**What is actually happening (signal perspective):**
Welch's method divides the continuous recording into overlapping segments of fixed duration
(here 4 seconds, 50 % overlap), applies a Hamming taper to each segment to suppress spectral
leakage from the segment boundaries, computes the FFT of each tapered segment, squares it
to obtain power, and averages across all segments. The result is a stable estimate of how
signal power is distributed across frequency. The frequency resolution achieved is
delta_f = fs / 2^nextpow2(N_window), which for 4 s at 600 Hz gives approximately 0.146 Hz —
fine enough to resolve the fundamental powerline peak and to separate the 60, 120, and 180 Hz
harmonics cleanly. Increasing the window to 10 seconds would push resolution below 0.06 Hz
but would reduce the number of averaged segments and increase variance at high frequencies.

[EXPERT NOTE: The Hamming window has a main-lobe width of approximately 8 / (N * dt) Hz and
side-lobe attenuation of about 43 dB. For typical neural PSD work this is adequate. If you
need to resolve very closely spaced spectral peaks — for instance two independent 60 Hz
sources in a SEEG recording with slightly different frequencies — a longer-window Welch
estimate or a multitaper method (Slepian windows) would provide better frequency
concentration.]

**Common mistakes:**
The most frequent error at this step is running PSD only on the experimental epochs and not
on empty-room or impedance-check recordings. Noise recordings reveal the instrument noise
floor, which is necessary to interpret whether broadband power increases in subject data
represent neural activity or cable noise. A second common mistake is using too short a time
window for PSD (under 1 second), which smears narrowband peaks like the 60 Hz line across
several bins and makes them appear less prominent than they are — leading the analyst to
underestimate powerline contamination.

**SEEG-specific notes:**
In SEEG, the PSD step is even more diagnostically critical than in scalp EEG, because SEEG
depth electrodes sample from small tissue volumes and the signal-to-noise ratio varies
dramatically across contacts depending on electrode placement (white matter vs. grey matter,
proximity to cerebrospinal fluid, contact impedance). A SEEG PSD inspection should flag:
(a) flat-spectrum (dead) contacts where power at all frequencies is at the amplifier noise
floor, (b) contacts showing broadband elevated power consistent with a short circuit between
adjacent contacts, (c) high-impedance contacts showing excess 50/60 Hz pickup, and
(d) contacts positioned near scalp muscle showing broadband power above 100 Hz. Each of
these contact types requires different handling — dead contacts are marked as bad; shorted
pairs require bipolar re-referencing to cancel common-mode noise before any further analysis.

**Epilepsy connection:**
The PSD is the first and most direct window onto whether a recording is suitable for
high-frequency oscillation (HFO) analysis. [RESEARCH AND EDUCATION ONLY — HFO analysis for
surgical planning is investigational and must not be used for clinical decision-making.]
For ripple-band (80-250 Hz) or fast-ripple-band (250-500 Hz) analysis, the PSD must show
a clean noise floor in those bands before filtering. Unresolved powerline harmonics at
120 and 180 Hz can produce spurious HFO detections, especially with automated detectors
that threshold on amplitude or line-length in the high-gamma band.

**Parameter tradeoffs:**
Increasing Welch window length improves frequency resolution but reduces the number of
averaged segments (variance rises). Decreasing overlap below 50 % reduces computation
but introduces more variance. For epilepsy data with ictal events, it is advisable to
compute the PSD separately on interictal and ictal segments; averaging across both
obscures the ictal broadband power increase and makes the interictal noise floor appear
higher than it is.

---

### Step 2: Interpret the PSD — Identify Artifact Frequencies

**What is actually happening (signal perspective):**
Neural signals exhibit a 1/f (pink noise) power spectrum: power decreases roughly as 1/f^beta
with beta between 1 and 3 for cortical LFP and scalp EEG. This produces the characteristic
downward slope when plotted on linear frequency axes, and a nearly linear decline on a
log-log axis. Any deviation from this background slope — a sharp peak, a plateau, a
broadband elevation — indicates a non-neural contributor. The examiner is looking for three
distinct spectral signatures: (1) narrowband sinusoidal peaks at powerline frequencies and
their harmonics; (2) broadband elevation above approximately 30-40 Hz indicating muscle
(electromyographic, EMG) contamination; and (3) low-frequency elevation below 1 Hz
indicating electrode movement, sweat drift, or respiration artifact.

[EXPERT NOTE: The 1/f background is physiologically meaningful — its slope (the spectral
exponent) reflects the excitation/inhibition balance of cortical circuits. Aggressive
filtering that flattens the low-frequency region (e.g., a high-pass cutoff above 1 Hz)
will shift the apparent spectral exponent and invalidate any downstream analysis that
relies on aperiodic slope, such as FOOOF/specparam analysis.]

**Common mistakes:**
The single most common error is confusing the alpha rhythm (~10 Hz peak, occipital
distribution) with a technical artifact. Alpha is a genuine neural oscillation that should
NOT be filtered out in standard preprocessing. Its frequency overlaps with nothing
technical. Conversely, a prominent peak at 10 Hz in frontal channels in a SEEG patient
who is also taking benzodiazepines may represent drug-induced beta/alpha — again, not
an artifact to remove. The second common error is missing the harmonic structure of
powerline noise. In North American recordings (60 Hz), the harmonics at 120 and 180 Hz
fall squarely in the gamma and high-gamma bands; in European recordings (50 Hz), the
harmonics at 100 and 150 Hz similarly contaminate the ripple band. Analysts who inspect
only up to 80 Hz will miss these harmonics.

**SEEG-specific notes:**
SEEG depth electrodes are particularly susceptible to cardiac pulsation artifact. This
appears as a narrow spectral peak at approximately 1-1.5 Hz (60-90 bpm) and harmonics
thereof, sometimes extending to 4-5 Hz. Because interictal spikes in epilepsy also
occur in the 1-4 Hz range, cardiac artifact in SEEG is a genuine confounder for
automated spike detectors. Identification on the PSD alone is insufficient; time-domain
inspection aligned to ECG R-peaks is needed to confirm and remove it.

[EXPERT NOTE: In micro-electrode SEEG recordings (Utah arrays, Behnke-Fried electrodes),
cable vibration from cardiac pulsation of nearby blood vessels can produce artifact
at cardiac frequency even when the electrode tip is far from a vessel. This is distinct
from true cardiac artifact and requires mechanical isolation or regression-based removal.]

**Epilepsy connection:**
Broadband high-frequency power excess in temporal channels on scalp EEG is almost always
muscle artifact, not neural HFOs. The scalp filters EMG signals only partially, and
temporal and frontotemporal electrodes overlie the temporalis muscle. For epilepsy
research, this is a critical distinction: an apparent broadband power increase over the
seizure onset zone during an interictal recording is far more likely to be EMG than true
pathological gamma. SEEG bypasses the skull and scalp and therefore has much lower
muscle contamination, which is one of its major advantages for HFO research.

---

### Step 3: Apply a Notch Filter to Remove Power Line Harmonics

**What is actually happening (signal perspective):**
Brainstorm implements the notch filter as a 2nd-order IIR (Infinite Impulse Response)
band-stop filter applied using MATLAB's filtfilt function. The filtfilt approach performs
the filtering twice: once forward in time and once backward, then combines the two passes.
This eliminates the phase delay that a single-pass IIR filter would introduce, producing
zero net phase distortion — critical for preserving the shape and latency of neural
transients such as interictal spikes. The cost is that the effective filter order is
doubled (4th order in terms of magnitude response), which extends the transient (edge
effect) duration relative to a single-pass filter of the same order.

The 3-dB bandwidth of 2 Hz means the filter attenuates frequencies within 1 Hz of each
target frequency by at least 3 dB. This is a deliberately narrow notch: it removes 59-61,
119-121, and 179-181 Hz while leaving adjacent frequencies essentially unaffected.

**FIR versus IIR for notch filtering — the design choice:**
[EXPERT NOTE: The choice of IIR for notch filtering in Brainstorm is appropriate but
not universal. FIR notch filters (e.g., via windowed sinc or Parks-McClellan design)
achieve the same frequency selectivity with guaranteed linear phase across all frequencies,
at the cost of much higher filter order (more coefficients needed to achieve sharp notch
with FIR). For a 2 Hz notch at 60 Hz with a 600 Hz sampling rate, a Kaiser-window FIR
notch would require on the order of 300-600 coefficients, producing edge effects of
300-600 samples (0.5-1 second at 600 Hz). The IIR filtfilt approach achieves comparable
notch performance with far fewer coefficients (2nd order IIR becomes 4th order effective
with filtfilt), but IIR filters are not guaranteed to be stable across all parameter
choices. Brainstorm's 2 Hz bandwidth appears to be a conservative default that avoids
instability. If notch bandwidth is reduced much below 1 Hz for a 2nd-order IIR, numerical
instability (coefficient quantization errors) can cause the filter to fail or produce
ringing artifacts.]

**Zero-phase filtering and its importance for spike morphology:**
Zero-phase filtering is not merely a convenience. For epilepsy research, the exact timing
and morphology of interictal spikes and ictal discharges determines source localization
accuracy, propagation delay measurements, and connectivity inference. A single-pass IIR
notch at 60 Hz would introduce approximately 90 degrees of phase delay at 60 Hz and
varying phase delay at adjacent frequencies, effectively time-warping the signal in a
frequency-dependent way. Zero-phase filtfilt eliminates this: the resulting time series
is correctly aligned in time.

[EXPERT NOTE: Zero-phase filtering with filtfilt is non-causal — it uses future samples
to compute the output at each time point. This is perfectly valid for offline analysis
of stored recordings but cannot be applied in real-time systems. For online seizure
detection or brain-computer interface (BCI) applications, causal IIR filters must be
used instead, and their group delay must be explicitly accounted for in any latency
measurement.]

**Powerline harmonics and why all three must be notched:**
The 60 Hz fundamental (North America) or 50 Hz fundamental (Europe) arises from the AC
power supply. Harmonics arise because the power waveform is not a perfect sinusoid:
nonlinear loads in the recording environment (fluorescent lights, switching power
supplies, motors) generate distortion products at integer multiples of the fundamental.
The amplitude of harmonics typically decreases with harmonic number but not always:
it is not unusual for the 3rd harmonic (180 Hz in North America; 150 Hz in Europe)
to exceed the 2nd harmonic in some recording environments due to resonances in the
building wiring. This is why the tutorial applies three separate notches (60, 120, 180 Hz)
rather than just one.

[EXPERT NOTE: In some hospital environments, especially older buildings with three-phase
power and fluorescent ballasts, harmonics at 5th (300 Hz) and 7th (420 Hz) order can
also be significant. For HFO analysis requiring clean spectra above 200 Hz, it is
worth inspecting the PSD up to the Nyquist frequency and notching any harmonic that
protrudes more than 3 dB above the local noise floor.]

**SEEG-specific notes:**
SEEG depth electrodes, particularly platinum-iridium contacts with low surface area,
are highly susceptible to capacitive coupling of powerline noise from nearby medical
equipment (infusion pumps, ventilators, EEG amplifiers themselves). The amplitude of
powerline artifact varies across contacts and often is largest on contacts nearest to
equipment cables. This creates a spatially heterogeneous notch requirement: some contacts
may be clean while others show prominent 50/60 Hz peaks. Applying a uniform notch to
all contacts regardless of need is conservative but correct practice, since the cost
(2 Hz of suppressed bandwidth per harmonic) is small compared to the risk of leaving
artifacts that contaminate connectivity or HFO analyses on the affected contacts.

**Epilepsy connection:**
The clinical connection is direct and often under-appreciated. In epilepsy SEEG monitoring
for presurgical evaluation, the 120 Hz (2nd harmonic, North American) and 150 Hz (3rd
harmonic, European) powerline components fall precisely in the ripple band (80-250 Hz).
[RESEARCH AND EDUCATION ONLY.] An unnotched 120 Hz peak can produce false positive
detections with any amplitude-threshold or wavelet-based HFO detector. Conversely, an
overly wide notch (e.g., 10 Hz bandwidth) centered at 120 Hz would suppress genuine
ripples in the 115-125 Hz range, producing false negative HFO suppression. The 2 Hz
bandwidth default in Brainstorm represents a reasonable trade-off for standard clinical
research use, but analysts planning HFO studies should verify that the notch does not
encroach on their ripple detection band.

**Parameter tradeoffs:**
- Narrower bandwidth (< 1 Hz): Sharper notch, minimal ripple-band interference, but
  higher risk of IIR filter instability and longer ring-down time.
- Wider bandwidth (> 4 Hz): More robust noise removal if the powerline frequency drifts
  (rare but possible in unstable power environments), but sacrifices adjacent frequencies.
- Processing in blocks vs. entire file: Brainstorm's default (process in blocks) is
  memory-efficient but introduces additional edge effects at each block boundary.
  [UNCERTAIN: exact block size used by Brainstorm's notch implementation is not specified
  in the tutorial source.]

---

### Step 4: Evaluate the Filter Effect by Re-Running PSD on Filtered Data

**What is actually happening (signal perspective):**
This is a verification step, not a new processing step. The goal is to confirm that the
spectral peaks at 60, 120, and 180 Hz have been suppressed to the noise floor, and to
check that no spectral distortion has been introduced in adjacent frequency bands. The
tutorial notes that edge effects (transient_notch markers) appear at the beginning of
each file, reflecting the IIR filter impulse response decaying to negligible amplitude.
These transient segments must be excluded from any subsequent analysis that requires
artifact-free data.

[EXPERT NOTE: The edge effect for a 2nd-order IIR notch filter (4th order effective
after filtfilt) applied at 60 Hz with 2 Hz bandwidth is short — on the order of a few
hundred milliseconds in a 600 Hz recording. However, for SEEG datasets with high-pass
filtering also applied (see bandpass discussion below), the edge effect of the high-pass
filter dominates and can extend to several seconds for low cutoff frequencies (e.g.,
0.1 Hz high-pass at 2048 Hz SEEG sampling rate).]

**Common mistakes:**
Analysts frequently skip the post-filter PSD check and proceed directly to epoching
and ICA. This is problematic because filter failures — particularly IIR instability at
extreme parameter settings, or incorrect frequency units entered by the user — are
invisible in the time domain but obvious in the PSD. A post-filter PSD check takes
less than a minute and provides definitive confirmation that the filter operated as
intended.

**Epilepsy connection:**
The time-domain inspection of edge effects (the tutorial points to sensor BR2 showing
60 Hz oscillations at the file boundary) is directly relevant to epilepsy analysis:
if the recording begins during or shortly after a seizure, the edge-effect transient
will overlap with postictal signal, making it impossible to distinguish filter artifact
from genuine postictal slow waves. The correct practice is to add the transient_notch
event as a bad segment before epoching, so that no epoch overlapping the boundary edge
effect is included in analysis.

---

### Step 5: Delete Original Unfiltered Files

**What is actually happening (signal perspective):**
This is a database hygiene step. The key signal processing insight is that Brainstorm
separates the database management file (.bst) from the original raw data file (.ds
for CTF MEG, .edf for EEG, .TRC for Micromed SEEG, etc.). Deleting a Brainstorm
database folder removes the pipeline metadata and the processed copy of the data, but
the original acquisition file on disk is untouched. This architecture allows non-destructive
preprocessing: filtered data is always a new derivative, never an overwrite of the raw
acquisition.

[EXPERT NOTE: This raw-data-preservation design is a fundamental principle of good
preprocessing practice, formalized in BIDS (Brain Imaging Data Structure) as the
derivatives/ folder concept. For epilepsy research involving potentially re-analyzable
long-term monitoring data, ensuring that original raw files are never modified or
overwritten is not merely good practice — it is a data integrity requirement for any
study that may inform surgical decisions. Always maintain the original acquisition files
in a read-only archive before beginning any Brainstorm processing.]

**SEEG-specific notes:**
SEEG long-term monitoring files can be extremely large (hundreds of gigabytes for
multi-day video-SEEG). Deleting Brainstorm database folders for unfiltered long-term
recordings may be advisable to conserve disk space, but only after verifying that (a)
the original raw files are intact and accessible, and (b) the filtered derivative files
have been fully verified. For SEEG datasets used in presurgical evaluation,
[RESEARCH AND EDUCATION ONLY] the data management plan should specify retention
periods and access controls consistent with local ethics and data protection requirements.

---

## Bandpass Filter Expert Notes

Although the tutorial primarily demonstrates the notch filter, it introduces the bandpass
filter concept and specifies its Brainstorm implementation. The following expert commentary
covers bandpass design tradeoffs not fully elaborated in the tutorial.

**FIR bandpass design in Brainstorm:**
Brainstorm uses a Kaiser-window FIR bandpass filter designed via MATLAB's kaiserord and
fir1 functions. FIR filters have the following properties critical for EEG/SEEG:

1. Guaranteed linear phase (constant group delay across all passband frequencies). This
   means all frequencies within the passband are delayed by the same number of samples —
   the filter does not time-warp the signal. After delay compensation (shifting the output
   backward by M = filter_order/2 samples), the result is zero-phase.

2. Unconditional stability. FIR filters have no feedback loops, so they cannot become
   unstable regardless of parameter choice. IIR filters can become unstable if the
   order is too high or the cutoff is too close to DC or Nyquist.

3. Higher filter order requirement. Achieving a sharp transition band with FIR requires
   many more coefficients than IIR. For a high-pass at 0.1 Hz with 60 dB stopband
   attenuation and 15% transition width at a 1000 Hz SEEG sampling rate, the FIR filter
   order can exceed 30,000 coefficients, producing edge effects of 15 seconds or more.

[EXPERT NOTE: The filter-before-epoch rule exists precisely because of edge effects.
Filtering continuous data before epoching places the edge effects at the very beginning
and end of the recording, far from the events of interest. If you filter after epoching,
each epoch gets its own set of edge effects — potentially contaminating the first and
last several hundred milliseconds of every single epoch. For short epochs (< 2 seconds),
the edge effects from a well-designed 0.1 Hz high-pass FIR can corrupt the entire epoch.
Always filter continuous data first, then epoch. This is not optional.]

**High-pass filter cutoff choice and the DC drift problem:**
A high-pass filter at 0.1-1 Hz removes electrode drift, DC offset, and very slow
physiological artifacts (respiration, galvanic skin response). However:

- Cutoff above 1 Hz risks suppressing or distorting interictal spike slow waves (the
  after-wave following the spike). SEEG interictal discharges frequently include
  prominent slow-wave components between 0.3 and 2 Hz; a 1 Hz high-pass filter will
  reduce their amplitude and alter their shape.
- Cutoff above 2 Hz is inappropriate for any analysis of slow cortical potentials,
  readiness potentials, or infraslow oscillations.
- For HFO analysis, high-pass at 80 Hz (ripple band) or 250 Hz (fast ripple band)
  is applied after the broadband notch filter, as a separate targeted high-pass.

[EXPERT NOTE: There is an ongoing debate in the field about whether high-pass filtering
at 0.3 Hz (the clinical EEG standard) is appropriate for research EEG. A 0.3 Hz
high-pass introduces significant distortion of spike morphology in epilepsy recordings —
the sharp negative peak is preserved but the following slow wave is substantially
attenuated. For automated spike detection that relies on spike morphology, using
0.1 Hz or even 0.05 Hz high-pass is preferable even though this retains more drift
artifact. [CITATION NEEDED: comparative study of high-pass cutoff effects on spike
detector performance in SEEG]]

**Low-pass filter cutoff choice and the muscle artifact problem:**
Setting the low-pass cutoff below 70 Hz removes muscle artifact effectively, but this
choice eliminates the gamma band (30-80 Hz) and the entire HFO range. The decision
must be made deliberately:

- For visual evoked potential (VEP) or auditory evoked potential (AEP) studies:
  low-pass at 100-200 Hz is standard, preserving early cortical components while
  reducing high-frequency noise.
- For epilepsy interictal spike analysis: low-pass at 70-100 Hz is common for spike
  detection; retains spike morphology while reducing high-frequency artifact.
- For HFO analysis: NO low-pass filter should be applied before HFO detection.
  [RESEARCH AND EDUCATION ONLY.] The sampling rate must be at least 1000 Hz (ideally
  2000+ Hz), and the only spectral manipulation before HFO analysis should be a
  narrow notch at powerline harmonics.

---

## Key Signal Processing Concepts Introduced

**Power Spectral Density (PSD):** A function that describes the distribution of signal
power across frequency, expressed in units of V²/Hz (or equivalent physical units). For
neural signals it captures both the 1/f aperiodic background and superimposed narrowband
oscillations. The Welch estimate averages periodograms across overlapping segments to
reduce variance, at the cost of smearing very brief transient events across multiple
frequency bins. PSD is the fundamental tool for identifying which frequency bands require
filtering and which contain genuine neural activity of interest.

**Welch's method:** A variance-reduction technique for PSD estimation. Each overlapping
segment is tapered to reduce spectral leakage, converted to the frequency domain via FFT,
and squared. Averaging K segments reduces PSD variance by a factor of K relative to a
single-segment periodogram. The frequency resolution is limited by segment duration, not
total recording duration. The 50 % overlap default is a compromise between independence
of segments (which requires zero overlap) and variance reduction (which favors maximum
overlap).

**Zero-phase filtering (filtfilt):** A non-causal offline filtering technique in which
the filter is applied once in the forward direction and once in the reverse direction,
then the two outputs are combined. The net phase response is zero at all frequencies —
the output waveform is perfectly time-aligned with the input. This is essential for
preserving the latency and morphology of neural transients. It cannot be applied in
real-time; only in offline analysis of stored recordings.

**IIR vs. FIR filter design:** IIR filters use feedback (recursive) equations and achieve
sharp frequency selectivity with low filter order, at the cost of nonlinear phase response
(corrected for offline use by filtfilt). FIR filters use feedforward-only equations,
guarantee linear phase and unconditional stability, but require much higher order to
achieve equivalent frequency selectivity, producing longer edge effects. Brainstorm uses
IIR for notch/band-stop and FIR (Kaiser window) for bandpass operations.

**Edge effects (transient artifacts):** The unreliable signal segment at the beginning
and end of any filtered time series, caused by the filter's impulse response extending
beyond the available data. For FIR filters, the edge effect duration equals half the
filter order (in samples). For IIR filters applied with filtfilt, the effective edge
duration is determined by the 99th-percentile energy point of the impulse response.
Edge effects must be excluded from all subsequent analysis by marking them as bad segments.

**Powerline artifact and harmonics:** The AC power supply generates a strong sinusoidal
field at the supply frequency (50 Hz in Europe, 60 Hz in North America). Nonlinear
electrical loads distort this sinusoid, generating harmonics at 2×, 3×, 4×, ... the
fundamental. In research EEG and SEEG amplifiers, powerline artifact couples
capacitively from power cables and ground loops into electrode leads. All harmonics
must be identified from the PSD and notched individually; the tutorial addresses the
fundamental and the 2nd and 3rd harmonics (60, 120, 180 Hz).

**Filter-before-epoch rule:** Digital filters must be applied to continuous recordings
before dividing the data into analysis epochs. Applying filters to already-epoched data
places edge effects at the boundaries of every epoch, which may be coincident with the
neural events of interest (stimulus onset, spike peak, seizure onset). Filtering
continuous data first confines edge effects to the very beginning and end of the
recording, far from analysis windows.

**Spectral leakage:** The artifactual spread of power from one frequency bin into
adjacent bins when computing the FFT of a finite-duration segment with nonzero values
at the segment boundaries. Tapering windows (Hamming, Hanning, Kaiser) reduce leakage
by smoothly bringing signal amplitude to zero at each segment edge, at the cost of
slightly reduced frequency resolution.

---

## Pitfalls Specific to Epilepsy Datasets

- Notching at 120 Hz (North American) or 150 Hz (European) removes frequencies that
  overlap with the ripple band (80-250 Hz). For any HFO analysis study, the notch
  bandwidth must be kept as narrow as computationally stable (1-2 Hz) and its effect
  on HFO detection sensitivity must be explicitly validated. [RESEARCH AND EDUCATION ONLY.]

- High-pass filtering above 0.3 Hz distorts interictal spike slow-wave morphology. For
  automated spike detection pipelines, use 0.1 Hz or lower high-pass cutoffs and accept
  the resulting drift artifact, managing it by detrending individual epochs rather than
  by broadening the high-pass cutoff.

- Applying a low-pass filter below 80 Hz before HFO detection eliminates all ripple-band
  activity. If the broadband preprocessing pipeline applies a 70 Hz low-pass, a separate
  HFO-specific processing branch starting from the raw (or notch-only filtered) data
  must be maintained.

- Muscle artifact in temporal channels of scalp EEG has a broadband spectrum resembling
  genuine high-gamma neural activity. PSD inspection alone cannot differentiate them;
  time-domain inspection and topographic analysis (SEEG contacts do not overlie muscle)
  are required.

- Filtering short ictal epochs (< 5 seconds) with a low high-pass cutoff (0.1 Hz)
  using a FIR filter can produce edge effects that extend across the entire epoch.
  For ictal segments, either use a higher high-pass cutoff (1 Hz) or apply the filter
  to the full continuous recording before epoch extraction.

- In SEEG, contacts at the brain-skull interface or in sulcal white matter can exhibit
  a mixture of recording quality profiles within a single electrode shaft. The PSD must
  be inspected contact-by-contact, not just electrode-by-electrode.

- Cardiac pulsation artifact in SEEG appears as a 1-2 Hz spectral peak with harmonics
  extending to 4-6 Hz. It is spatially non-uniform (strongest near basal ganglia and
  mesial temporal structures adjacent to major vessels) and can confound both automated
  spike detectors and low-frequency connectivity analyses. It cannot be removed by
  simple high-pass filtering above 1 Hz without also suppressing genuine slow interictal
  activity.

- Power line artifact amplitude is not stationary: it can vary across a long-term
  monitoring session as equipment is added or removed from the patient's room. A
  notch filter designed on a snippet of the recording may be appropriate for that
  segment but inadequate for others. When analyzing days-long SEEG monitoring, inspect
  PSD across multiple time windows distributed across the recording.

- The tutorial's filter evaluation step (Step 4) must include time-domain inspection,
  not just PSD comparison. IIR filter instability, when it occurs, manifests as a
  growing oscillation in the time domain that is obvious in the raw viewer but may
  appear only as a broadband power increase in the PSD.

---

## Expert Notes on Brainstorm Implementation

**IIR notch via filtfilt:** Brainstorm's notch filter is implemented as a 2nd-order IIR
band-stop applied with MATLAB's filtfilt. The reference cited in the tutorial (Mitra &
Kuo, Digital Signal Processing) reflects the standard biquad notch design. The filtfilt
double-pass makes the effective filter 4th-order in magnitude response, producing
approximately -40 dB notch depth for a 2 Hz bandwidth. This is adequate for suppressing
powerline peaks that are typically 20-40 dB above the neural noise floor.

**FIR bandpass via Kaiser window:** The Kaiser window allows explicit control of the
trade-off between transition band width and stopband attenuation via the beta parameter
computed by kaiserord. Brainstorm uses 60 dB default stopband attenuation with 15%
transition width (or 50% for high-pass below 5 Hz, to limit filter order growth).
[UNCERTAIN: whether Brainstorm automatically adjusts the transition width for very low
cutoff frequencies in SEEG data at high sampling rates (e.g., 2048 Hz with 0.1 Hz
high-pass), or whether the user must manually specify the transition width]

**Block processing vs. full-file processing:** The notch filter's block-processing mode
(recommended by the tutorial for memory efficiency) introduces additional edge effects
at each block boundary. For most recordings these boundaries fall in artifact-free
periods and the transient is short; however, for SEEG recordings where ictal events
can occur at any time, block boundaries may fall during seizures or interictal spikes.
Brainstorm marks each block boundary transition with a transient event, but the user
must verify that these markers are added as bad segments if they overlap with
analysis-critical time windows.

**Sinusoid removal as an alternative:** The tutorial mentions sinusoid removal as a
time-domain alternative to notch filtering, noting it is best suited to short epoch-length
segments rather than continuous files. [CONTENT GAP: Tutorial does not specify whether
sinusoid removal is available in Brainstorm for continuous raw files or only for imported
epochs.] For epilepsy researchers, this distinction matters: if sinusoid removal can
only be applied post-epoching, the filter-before-epoch rule prevents its use as a
preprocessing step for continuous monitoring data.

**PSD file format (timefreq_psd_*.mat):** The TF matrix [Nsignals x Ntime x Nfreq] with
Ntime = 1 for standard PSD (not time-frequency) is a Brainstorm internal format. Exporting
to MATLAB via "File > Export to Matlab" produces the full structure including the Freqs
vector and channel labels, enabling custom spectral analysis scripts to operate on
Brainstorm-computed PSDs without recomputing from raw data.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All statements about HFO analysis and its potential relationship to epileptogenic tissue
localization are investigational, for research purposes only, and must not be used to
guide clinical or surgical decisions.
