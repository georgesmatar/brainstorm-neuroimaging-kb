---
agent: eeg-seeg-expert
source_tutorial: epoching
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 15 — Import Epochs

---

## Signal Processing Context

Epoching is the boundary between continuous electrophysiological recording and
trial-based statistical analysis. From a signal processing perspective, it is far
more than a simple "cut and save" operation: every design decision made at this
stage — epoch length, baseline interval, DC offset method, trial rejection strategy
— has cascading consequences for every downstream analysis including averaging,
source estimation, and time-frequency decomposition.

This tutorial uses a scalp MEG/EEG auditory oddball paradigm as its vehicle, but
the principles apply without modification to SEEG depth electrode recordings, ECoG
grid data, and simultaneous multi-modal recordings. The MEG/EEG-specific aspects
(SSP projector application, DC offset removal) have direct parallels in SEEG
preprocessing, though with important differences described step by step below.

A critical signal processing reality that is not always stated explicitly: once you
import epochs with a given time window and baseline, you are locked into those
choices for the remainder of that analysis branch. Changing the epoch window requires
re-importing from the raw continuous recording. Careful design before importing saves
substantial rework.

---

## Step-by-Step Expert Notes

### Step 1: Import Epochs into Database

**What is actually happening (signal perspective):**

The epoch import operation performs several signal transformations simultaneously and
in a fixed order within Brainstorm. Understanding the order matters:

1. The continuous recording F_raw[channels x time] is read into memory.
2. Active SSP or ICA projectors are applied: F_projected = (I - V*V') * F_raw, where
   V is the matrix of spatial topographies to be removed. This is a linear projection
   that zeroes out signal variance along specific topographic directions. Crucially,
   this projection is applied to the full continuous signal before epoch cutting, which
   means the projection is mathematically equivalent regardless of epoch boundaries.
3. The signal is sliced into windows [t_event + t_pre, t_event + t_post] for each
   event marker.
4. DC offset removal is applied per epoch: for each channel, the mean across the
   baseline interval [t_baseline_start, t_baseline_end] is subtracted from all
   time points in that epoch.
5. Trials whose time windows overlap with previously-marked bad segments are
   automatically flagged as bad (red dot in the database explorer).

[EXPERT NOTE: The SSP projection is applied before epoching in Brainstorm, not
after. This means the projectors see the full continuous signal statistics, not
epoch-windowed statistics. This is the correct approach — projectors computed on
the continuous recording should also be applied to the continuous recording before
cutting.]

**Common mistakes:**

The most consequential mistake is importing epochs without applying SSP projectors,
then averaging, and later realizing the averages contain residual cardiac or blink
artifact. At that point the fix requires re-importing from raw, not just
re-averaging. Always verify that the SSP panel shows active projectors before
importing.

A subtler mistake involves the DC offset baseline interval. The tutorial uses
[-100, -1.7] ms — the -1.7 ms endpoint is not precisely zero because at 600 Hz
sampling, discrete sample times may not land exactly on integer millisecond values.
Using the wrong baseline endpoint (e.g., including t=0, the stimulus onset) can
contaminate the baseline with stimulus-related signal, inflating or deflating the
apparent response amplitude. For paradigms where the stimulus produces a very fast
neural response (e.g., brainstem auditory evoked potentials at ~1 ms latency), the
baseline must end strictly before the earliest expected response.

The "Create separate folder per epoch type" option interacts with channel files in a
non-obvious way. When two recording runs have different channel configurations (e.g.,
different bad channels excluded, or different channel sets recorded), merging their
epochs into a single folder with a shared channel file can create dimensionality
mismatches. Keeping all epochs in one folder works correctly only when the channel
file is consistent across all runs. [UNCERTAIN: exact error behavior when channel
files mismatch across separate folder types is not fully documented in the source.]

**SEEG-specific notes:**

SEEG recordings typically have many more electrode contacts than scalp EEG (often
100-200+ contacts for comprehensive coverage). The epoch import operation in
Brainstorm treats SEEG contacts identically to EEG channels — each contact occupies
one row of the F matrix. However, several SEEG-specific signal considerations apply:

- SEEG recordings are almost always analyzed in bipolar reference (adjacent contact
  subtraction: A2-A1, A3-A2, etc.) rather than common average or linked mastoid
  reference. In Brainstorm, the bipolar montage can be applied as a transformation
  at display time or by creating bipolar virtual channels prior to epoching. Applying
  bipolar reference before epoching means the epoched files contain bipolar signals
  directly, which simplifies downstream scripting.

- SEEG contacts positioned in white matter, ventricles, or at electrode tips outside
  brain tissue often show higher noise and should be marked bad (ChannelFlag = -1)
  before epoching. The ChannelFlag array in the output data_*.mat files preserves this
  bad-contact marking for downstream analyses.

- SEEG does not typically require SSP projectors for blink or cardiac artifact removal
  because depth electrodes are far from scalp surface sources. However, SEEG can show
  cardiac pulsation artifact (low-amplitude periodic artifact phase-locked to the ECG)
  and high-frequency noise on certain contact types. These are best handled by manual
  bad-channel marking rather than SSP, because SSP spatial projectors are not well-suited
  to depth electrode topographies.

- For interictal spike-triggered epoching in SEEG: the event markers should correspond
  to the time of the spike peak (or rise phase) on the channel showing earliest onset.
  The epoch window needs to extend far enough pre-spike to capture the pre-spike
  oscillation (often used as baseline) and far enough post-spike to capture the
  after-hyperpolarization and subsequent slow wave. Typical windows for spike-triggered
  SEEG epochs are [-500, +1000] ms or longer, depending on the intended analysis.
  [RESEARCH AND EDUCATION ONLY — interictal discharge analysis for surgical planning
  is investigational and must be conducted by qualified clinical teams.]

**Epilepsy connection:**

In epilepsy EEG/SEEG research, epoching serves three distinct purposes that each
impose different requirements on epoch design:

1. Evoked potential studies in epilepsy patients (e.g., auditory MMN or visual P300
   paradigms): epoch windows are similar to those in healthy subjects but must account
   for ictal and post-ictal state contamination. An epoch coinciding with a seizure
   or occurring within minutes of a seizure should be excluded — this requires either
   automated detection of ictal periods before epoching or post-hoc rejection. Bad
   segment marking (Tutorial 14) is the mechanism for this in Brainstorm.

2. Interictal spike-triggered epochs: epochs are centered on detected interictal
   epileptiform discharges rather than external stimuli. The "event" is an
   endogenous neural event. This inverts the logic of the evoked paradigm — there
   is no "baseline" in the traditional pre-stimulus sense, because the pre-spike
   period may itself contain the build-up of epileptic activity. The baseline choice
   for spike-triggered epochs is therefore contested in the literature: common choices
   are a period well before the spike (e.g., [-1000, -500] ms), a period from a
   matched non-spike epoch, or no baseline subtraction at all.
   [RESEARCH AND EDUCATION ONLY — clinical decisions about spike localization require
   qualified medical professionals.]

3. Ictal epochs: a single epoch capturing part or all of a seizure. These are
   necessarily long (seconds to minutes), which violates the fixed-length short-epoch
   assumption of most averaging frameworks. Ictal epochs are typically analyzed
   individually rather than averaged across seizures, because seizure morphology and
   duration vary substantially across events. [RESEARCH AND EDUCATION ONLY.]

**Parameter tradeoffs:**

- Longer baseline: better DC offset estimation (more samples, lower variance of mean
  estimate), but risk of including spontaneous epileptiform activity in the baseline
  window, which would distort baseline subtraction.

- Shorter baseline: cleaner for paradigms where only a narrow artifact-free pre-stimulus
  window is available (as in this tutorial with 100 ms), but noisier DC offset estimate
  (fewer samples).

- A baseline of 100 ms at a sampling rate of 600 Hz provides 60 samples per channel
  for baseline mean estimation. At 1000 Hz, the same 100 ms gives 100 samples. For
  SEEG at 2000 Hz, 200 samples. More samples = more stable baseline estimate.

---

### Step 2: Review Individual Trials

**What is actually happening (signal perspective):**

After automatic import and bad-segment-based rejection, a residual population of
epochs may still contain artifact that was not captured by the bad segment detector.
Manual review in butterfly view exploits the human visual system's ability to detect
amplitude outliers, unusual morphologies, and temporal patterns that do not fit the
expected inter-trial consistency.

Butterfly view superimposes all channels on the same amplitude axis. The key features
to look for are:

- Amplitude outliers: any channel exceeding the typical range by a large factor
  (e.g., 3-10x the median peak-to-peak amplitude across trials). These often indicate
  electrode pops, movement artifacts, or missed bad segments.

- Temporal outliers: a single time window within the epoch where almost all channels
  simultaneously deflect — this suggests a global artifact (e.g., a muscle burst from
  swallowing, or a cardiac spike that was not fully removed by SSP).

- Morphological inconsistency: for paradigms with a known expected response topography,
  an epoch where the polarity is reversed or the peak latency is shifted by >50 ms
  from the trial mean is suspicious.

[EXPERT NOTE: In MEG recordings, the cardiac SSP projector removes the dominant
cardiac artifact topographic pattern. However, residual cardiac artifact may remain
on trials where the cardiac cycle phase happens to produce an unusually large
amplitude. These trials appear as outliers in butterfly view with a periodic
morphology visible in the waveform. They should be rejected rather than retained.]

**Common mistakes:**

Reviewing only a subset of trials due to fatigue or time pressure is the most common
practical failure. For studies with hundreds of trials, full manual review is often
impractical; in those cases, automated rejection thresholds (amplitude-based) should
supplement manual review, not replace it. Brainstorm provides automatic trial
rejection tools for this purpose.

The Ctrl+B shortcut for trial rejection is easy to misfire. Accidentally rejecting a
clean trial and not noticing is more likely than accidentally accepting a bad one,
because the visual system is primed to look for problems. Always re-examine the trial
count per condition after review to verify that rejection rates are plausible (typically
5-20% in well-controlled EEG paradigms; higher in patients).

**SEEG-specific notes:**

SEEG recordings with 100-200 contacts produce butterfly views that are much denser
than scalp EEG. The standard approach is to review in bipolar montage (contact pairs)
rather than referential montage, which dramatically reduces common-mode noise and
makes localized artifacts more identifiable. A bipolar montage butterfly view allows
identification of which specific contact pair contains the artifact, which is essential
for marking the correct channel bad rather than rejecting the entire trial.

**Epilepsy connection:**

[RESEARCH AND EDUCATION ONLY — the following describes research analysis approaches,
not clinical diagnostic procedures.]

In epilepsy research datasets, the critical concern during manual trial review is
detecting epileptiform contamination of "control" epochs. For a patient with frequent
interictal discharges (e.g., several per minute), a 600 ms epoch has a meaningful
probability of containing an interictal spike on a subset of trials. These
spike-contaminated trials will distort the average evoked response, typically producing
asymmetric contamination of the averaged waveform that mimics an attenuated or
augmented component. The only reliable solution is visual inspection of individual
trials with attention to both the waveform morphology and the channel distribution
(epileptic spikes have a characteristic field distribution different from typical
evoked components).

---

### Step 3: Raster Plot for Trial Overview

**What is actually happening (signal perspective):**

The raster plot (Display as image) renders the trial x time matrix for a single
selected channel as a 2D color image. Each row is one trial, each column is one time
point, and color encodes the instantaneous amplitude value F[channel, trial, time].
The trial dimension is ordered sequentially as imported (i.e., in chronological order
of occurrence during the recording session).

This display exploits the visual system's sensitivity to 2D pattern detection.
Several classes of artifact produce recognizable patterns in raster plots:

- Horizontal bands: a single trial with anomalously high amplitude appears as a
  bright (or dark) horizontal stripe across the full time axis. This is the raster
  plot signature of amplitude outlier trials.

- Vertical bands: amplitude deflection at a specific time point across all or many
  trials. This is the signature of an event-locked artifact (e.g., an electrical
  pulse from the stimulus delivery system that contaminates all trials at t=0).

- Diagonal or drifting patterns: slow amplitude trends that change over the recording
  session (trials indexed by acquisition time). This indicates non-stationarity —
  the signal statistics change over the recording, often due to subject fatigue,
  electrode impedance changes, or alertness fluctuations.

- Random speckle within the pre-stimulus baseline: expected pattern — gaussian noise.
  Structured patterns in the baseline suggest contamination.

**Common mistakes:**

The most important limitation of raster plots is that they show only one sensor at a
time. An artifact that is localized to a sensor far from the one selected for display
will be completely invisible. For comprehensive raster-based QC, it is good practice
to examine raster plots from multiple sensor locations representing different brain
regions and different expected artifact topographies (e.g., frontal sensors for blink
artifact, temporal sensors for muscle artifact).

**SEEG-specific notes:**

Raster plots are particularly powerful for SEEG spike-triggered epochs because they
reveal trial-to-trial variation in the propagation pattern. [RESEARCH AND EDUCATION
ONLY.] For a contact in the seizure onset zone, spike-triggered epochs should show
a consistent, strong response across trials. For a contact in the propagation zone,
the response may appear in only a subset of trials (those where propagation occurred)
or with variable latency across trials. This trial-to-trial variability is
scientifically meaningful and would be completely obscured by averaging alone.

**Epilepsy connection:**

Raster plots for interictal spike-triggered SEEG epochs reveal the consistency and
reliability of epileptic discharges across events. High trial-to-trial consistency
(similar morphology, latency, amplitude across all rows) suggests a stable epileptic
network. Variable responses may indicate either multiple seizure networks, different
propagation patterns for different spikes, or poor spike detection (non-specific
events mixed with true spikes in the event list).

---

### Step 4: Epoch Length Considerations

**What is actually happening (signal perspective):**

Epoch length is a design variable with interactions across multiple signal processing
domains. The tutorial correctly identifies the main constraints; this section provides
the underlying physics of each.

**Filter edge effects:**

When a filter (FIR or IIR) processes a finite-length signal, the filter's impulse
response extends beyond the signal boundaries in a mathematically undefined way.
Brainstorm pads the signal before filtering, but the padding scheme (zero-padding,
mirror-padding, etc.) is an approximation. The result is that the first and last
N_filter_coefficients / (2 * sampling_rate) seconds of filtered output are
unreliable. For a typical bandpass filter with a 200-sample FIR kernel at 600 Hz,
this is approximately 333 ms of unreliable output at each end of the epoch.

This is why the tutorial recommends adding buffer time before and after the analysis
window of interest. If your analysis window is [-100, +500] ms but you apply a
10-30 Hz bandpass filter, you should import epochs of at least [-500, +1000] ms,
apply the filter, and then restrict your analysis to [-100, +500] ms using temporal
cropping. Brainstorm's import dialog applies filters to the continuous recording
before epoching (if pre-filtering is used), which sidesteps this issue for import-time
filtering. However, if you apply additional filters after import (e.g., in the
time-frequency pipeline), edge effects apply to each epoch individually.

**Morlet wavelet edge effects:**

The Morlet wavelet is a windowed sinusoid. For a wavelet tuned to frequency f with
a quality factor Q (number of cycles), the effective time window of the wavelet is
approximately T = Q / f seconds. The standard Brainstorm default is approximately
5-7 cycles. For f = 2 Hz with 5 cycles, T = 2.5 seconds. This means the
time-frequency estimate at 2 Hz is unreliable for the first and last 2.5 seconds of
any epoch. The tutorial's stated 500 ms discard at 2 Hz (T = 1/f) is the minimum
estimate; the actual reliable region may require discarding more, depending on the
number of cycles used.

[EXPERT NOTE: The number of wavelet cycles is a quality/temporal-resolution tradeoff.
More cycles = better frequency resolution but worse time resolution and larger edge
effects. For epilepsy HFO analysis (80-500 Hz), a short epoch of 500 ms is usually
sufficient because edge effects at high frequencies are tiny (at 80 Hz, T = 1/80 =
12.5 ms). The edge effect problem is severe only for low frequencies (< 10 Hz).]

**Hilbert transform edge effects:**

The Hilbert transform, used to compute instantaneous amplitude and phase from a
bandpass-filtered signal, also produces edge effects similar in magnitude to the
bandpass filter used before it. The Hilbert transform itself is instantaneous (no
additional temporal smearing beyond the filter), so the edge effects come from the
bandpass filter, not the Hilbert transform per se.

**Common mistakes:**

The most damaging mistake is planning a time-frequency analysis of low-frequency
activity (delta: 1-4 Hz, theta: 4-8 Hz) with epochs that are too short to accommodate
wavelet edge effects. A researcher who imports 600 ms epochs and then applies a Morlet
wavelet decomposition starting at 2 Hz will find that most of the time-frequency map
is contaminated by edge effects, leaving very little reliable data. The correct approach
is to import epochs that are several times the period of the lowest frequency of
interest longer than the analysis window on each side.

For theta (4 Hz minimum): add at least 250 ms buffer on each side (T = 1/4 Hz = 250 ms).
For delta (1 Hz minimum): add at least 1000 ms buffer on each side.
For HFO (80 Hz minimum): add at least 12.5 ms buffer (negligible for most epoch designs).

**SEEG-specific notes:**

SEEG recordings for epilepsy research often target low-frequency oscillations relevant
to seizure dynamics: theta rhythm in the hippocampus during seizure spread (4-8 Hz),
alpha oscillations (8-13 Hz), and slow ictal DC shifts (< 1 Hz). For any of these,
epoch design must be done with low-frequency edge effects explicitly accounted for.
SEEG for HFO analysis at 250-500 Hz requires sampling rates of at least 1000-2000 Hz
and epoch designs that preserve high-frequency content. [EXPERT NOTE: Some SEEG
amplifier systems band-limit the signal to < 300 Hz by default. Verify the hardware
low-pass cutoff before designing an HFO analysis epoch pipeline.]
[RESEARCH AND EDUCATION ONLY — HFO analysis for surgical planning is investigational.]

**Epilepsy connection:**

[RESEARCH AND EDUCATION ONLY.]

Epoch design for epilepsy research involves particular challenges:

- Ictal slow waves: seizures produce large-amplitude low-frequency (0.5-4 Hz) waves
  that require long epochs and low-frequency wavelet analysis. Edge effects at 1-2 Hz
  require hundreds of milliseconds of buffer, and ISI constraints are replaced by
  seizure duration constraints.

- Post-spike slow wave: interictal spikes are followed by a slow wave lasting
  300-800 ms. Epochs centered on the spike peak must extend at least 1000 ms post-spike
  to capture the full slow wave for spike morphology analysis. The 100 ms baseline
  used in this tutorial would be inadequate for spike-triggered analysis.

- Baseline contamination: in patients with frequent interictal activity, any epoch
  long enough to capture the full slow wave also has increased probability of containing
  another spike in the "baseline" period. This is a fundamental tension in
  spike-triggered epoch design that has no perfect solution.

**Parameter tradeoffs:**

| Parameter | Short epoch | Long epoch |
|---|---|---|
| Risk of capturing adjacent stimulus | Lower | Higher |
| Low-frequency TF analysis | Unreliable (edge effects) | Reliable |
| File size per trial | Small | Large |
| Baseline estimation stability | Fewer samples | More samples |
| Contamination by interictal spikes | Lower | Higher |
| Alignment with ISI constraints | More trials fit | Fewer trials fit |

---

### Step 5: File Structure on Hard Drive

**What is actually happening (signal perspective):**

The data_*.mat file structure is the in-memory representation of a single epoch
serialized to disk. Understanding the fields is essential for custom MATLAB scripting:

- F [Nchannels x Ntime]: the core data matrix. Units are Volts for EEG/SEEG, Tesla
  (or fT) for MEG, or the native units of the acquisition system. For averaged files,
  F contains the averaged waveform. For single trials, F contains the individual
  epoch. The matrix is channel-major (channels in rows, time in columns), which is
  the standard Brainstorm convention and also efficient for channel-wise operations
  in MATLAB.

- Leff (effective number of averages): for a single trial, Leff = 1. For an averaged
  file computed from N trials, Leff = N. This field enables weighted grand-averaging
  across sessions or subjects: when computing the grand average, each session's
  contribution to the mean is weighted by its Leff relative to the total. Without
  Leff, a session with 100 trials would be averaged the same as a session with 10
  trials, introducing systematic bias toward smaller-N sessions.

- ChannelFlag [Nchannels x 1]: stores bad channel information per epoch. For a
  single trial, this reflects the channel quality at the time of import. For SEEG
  data with many contacts, this field is important because different contacts may be
  bad on different trials (e.g., a contact that was good at the start of the session
  but developed noise later).

- BadTrials in brainstormstudy.mat: the separation of bad trial status from the
  individual trial files is an important architectural decision. It means that marking
  a trial as bad is a metadata operation (modifying a cell array in one file) rather
  than a data operation (modifying the trial file itself). This is both faster and
  safer — the original data is never modified by rejection operations.

**Common mistakes:**

Attempting to determine bad trial status by reading individual data_*.mat files is the
primary scripting mistake. The ChannelFlag field in data_*.mat reflects bad channels,
not bad trials. Bad trial status is only in brainstormstudy.mat. When writing custom
MATLAB scripts that process only good trials, the correct approach is:

1. Load brainstormstudy.mat to get the BadTrials cell array.
2. Compare trial filenames against BadTrials to identify good trials.
3. Load only good trial files.

Brainstorm's scripting API functions handle this automatically when used correctly,
but manual file-system access bypasses this logic.

**SEEG-specific notes:**

For SEEG datasets with bipolar montage applied before epoching, the F matrix contains
bipolar-referenced signals. The Nchannels dimension reflects the number of bipolar
channel pairs, not the number of physical electrode contacts. Brainstorm's channel
file for the SEEG bipolar montage stores the virtual bipolar channel definitions,
enabling correct mapping back to anatomy. Researchers who re-reference SEEG data
externally and re-import must ensure the channel file is updated to reflect the new
montage or downstream spatial analysis (source localization, contact-to-anatomy
mapping) will be incorrect.

**Epilepsy connection:**

The F field storing data in Volts is particularly important for SEEG researchers
comparing signal amplitudes across contacts, across patients, or across seizures.
Absolute amplitude comparisons require that all recordings are stored in consistent
units, which the Brainstorm convention ensures. In epilepsy research, the amplitude
of interictal spikes (typically 500-3000 microvolts peak-to-peak in bipolar SEEG),
the amplitude of HFOs (typically 20-100 microvolts in SEEG), and the amplitude of
ictal discharges (potentially saturating the amplifier at several millivolts) span
three orders of magnitude — correct unit handling is not trivial.
[RESEARCH AND EDUCATION ONLY.]

---

## Key Signal Processing Concepts Introduced

**Epoch (trial):** A finite-duration segment extracted from a continuous recording
at a specific time offset relative to an event marker. Epochs are the fundamental
unit of trial-based EEG/MEG/SEEG analysis. The epoch is always defined by three
numbers: event time, pre-event offset (negative), and post-event offset (positive).
The total epoch duration is (post - pre) seconds. Once extracted, each epoch exists
as an independent time series, and the information about what came before and after
in the continuous recording is discarded. This irreversibility makes epoch design
decisions consequential.

**DC offset removal (baseline correction):** For each channel independently, the
mean amplitude across a designated baseline interval [t_pre_start, t_pre_end] is
computed and subtracted from the entire epoch: F_corrected[ch, t] = F[ch, t] -
mean(F[ch, t_baseline]). This removes slow drifts and electrode offset potentials
that produce non-zero mean signal in the pre-stimulus period. The key assumption is
that the baseline interval contains no event-related activity — an assumption that
is frequently violated in epilepsy data. DC offset removal is mathematically a
high-pass filter operating at 1 / (epoch_length) Hz, but applied channel-by-channel
with the filter determined by baseline statistics rather than a global kernel.

**Leff (effective number of averages):** A scalar stored in every Brainstorm data
file indicating how many trials were combined to produce the file. For single-trial
epochs, Leff = 1. For averaged files, Leff = N_trials. Leff enables correct
weighted averaging when combining files from different runs or sessions: the
contribution of each file to the grand mean is proportional to its Leff. Without
tracking Leff, grand averaging across sessions with unequal trial counts would be
biased. Leff is also used to compute the standard error of the mean in averaged
files: SEM = SD / sqrt(Leff).

**ISI (inter-stimulus interval):** The time elapsed between the onset of one stimulus
and the onset of the next. ISI constrains the maximum useful post-stimulus epoch
length: if the epoch extends into the next stimulus period, the measured response
will be contaminated by activity evoked by the next stimulus. For jittered ISI
designs (common in EEG research to prevent temporal expectation), the minimum ISI
sets the hard constraint on maximum epoch length. In epilepsy research, interictal
spike ISI is variable and determined by the patient's discharge rate rather than
experimental design — this requires epoch design that accounts for the shortest
observed inter-spike interval in the recording.

**Edge effect:** Unreliable output produced by a filter, wavelet, or transform at
the temporal boundaries of a finite signal. For FIR bandpass filters, edge effects
extend approximately N_filter_taps / (2 * sampling_rate) seconds from each boundary.
For Morlet wavelets, edge effects extend approximately Q / (2 * f) seconds from each
boundary, where Q is the number of wavelet cycles and f is the center frequency.
Edge effects are not "errors" in the mathematical sense — they are a consequence of
the convolution theorem applied to finite signals. They must be accounted for in
epoch design by including buffer time outside the analysis window.

**SSP projection (applied at epoch import):** Signal Space Projection removes
specified artifact topographies from the data via orthogonal projection. Applied at
epoch import time, the projector P = I - V*V' (where V contains artifact topography
vectors) is applied to each sample of each epoch. The projected data lies in the
subspace orthogonal to the artifact topographies. The key insight for epilepsy
research is that if an epileptic discharge has spatial topography that overlaps with
an SSP component (e.g., a frontal spike topography overlapping with an ocular
projector), the SSP will partially remove the epileptic signal along with the
artifact. SSP projectors should be inspected carefully before application to epilepsy
data. [RESEARCH AND EDUCATION ONLY.]

---

## Pitfalls Specific to Epilepsy Datasets

- **Interictal spike contamination of baselines:** When the patient has frequent
  interictal discharges, the pre-stimulus baseline period of any epoch may contain
  a spike or its aftermath. DC offset computed on a spike-containing baseline will
  be incorrect, shifting the entire epoch. For patients with >1 spike per 10 seconds
  and a 100 ms baseline, the probability of baseline contamination is low but non-zero.
  For patients with >1 spike per second, it is a near-certainty on a meaningful
  fraction of trials. Visual inspection of baseline activity on each trial is
  essential for high-rate spike patients.

- **Seizure state contamination:** Epochs recorded during or immediately after a
  seizure are physiologically different from interictal epochs even if the bad segment
  detector did not flag them. Post-ictal depression can suppress normal evoked responses
  for minutes after a seizure. If the recording session contains seizures, carefully
  mark bad segments covering the ictal and early post-ictal period (at minimum 5
  minutes after seizure end for scalp EEG studies, longer for SEEG studies monitoring
  post-ictal re-synchronization). [RESEARCH AND EDUCATION ONLY.]

- **SSP projector overlap with epileptic field distributions:** Frontal IEDs in frontal
  lobe epilepsy have spatial topographies similar to ocular artifacts on scalp EEG
  (both project strongly to frontal electrodes). An SSP projector computed for blink
  artifact may subtract significant frontal IED signal along with the blink. For
  epilepsy EEG studies focused on frontal IEDs, consider using ICA with careful
  component inspection instead of SSP, or verify that SSP projectors do not match
  the IED topography. [RESEARCH AND EDUCATION ONLY.]

- **Over-rejection of trials in low-trial-count epilepsy datasets:** Epilepsy patients
  may not tolerate long paradigms, may have frequent artifacts from movement, and may
  have frequent bad segments from IEDs. The result can be very few usable trials per
  condition — sometimes fewer than 20. Averaged evoked responses with fewer than ~30
  trials per condition have low signal-to-noise ratio and high trial-to-trial
  variability. Report trial counts per condition transparently and consider whether the
  remaining trial count supports the statistical conclusions.
  [CONTENT GAP: The tutorial does not provide guidance on minimum trial counts for
  reliable averaging in different EEG analysis contexts.]

- **SEEG bipolar montage before vs. after epoching:** The choice of when to apply
  bipolar re-referencing (before epoching in continuous data, or after epoching as
  a per-epoch operation) is mathematically equivalent for stationary reference
  electrodes. However, if any reference contact is marked bad on some trials but not
  others, the behavior differs. Applying bipolar reference before epoching uses the
  continuous data for all contacts including potentially noisy ones. Applying after
  epoching allows contact-by-contact quality assessment per trial before re-referencing.
  For SEEG data with variable contact quality, epoch-by-epoch assessment of contact
  quality before re-referencing is the more rigorous approach.

- **HFO preservation during epoching:** Epoching itself does not affect HFO content
  — the F matrix contains the raw amplitudes at the original sampling rate. However,
  if any filtering was applied during or before import (e.g., anti-aliasing, power
  line notch), and if that filtering inadvertently attenuated frequencies above 80 Hz,
  HFOs will not be present in the epoched data. Verify that the recording chain
  preserves bandwidth to at least 500 Hz before attempting HFO analysis on epoched
  SEEG data. Sampling rates below 1000 Hz are insufficient for fast ripple (250-500 Hz)
  analysis.
  [RESEARCH AND EDUCATION ONLY — HFO analysis is investigational.]

- **Leff miscounting due to rejected trials:** When trials are rejected and a
  subsequent averaging step is run, Brainstorm correctly excludes bad trials and
  sets Leff to the number of good trials included. However, custom MATLAB scripts
  that bypass Brainstorm's averaging API and directly load and average data_*.mat
  files must separately load brainstormstudy.mat, identify bad trials, exclude them,
  and set Leff correctly. Failure to do so produces incorrect grand-average weights
  when combining across sessions.

---

## Expert Notes on Brainstorm Implementation

**Application order within epoch import:** Brainstorm applies SSP projectors to the
continuous recording and then cuts epochs, which is mathematically correct. Some other
software packages (e.g., older versions of EEGLAB) apply projectors after epoching,
which produces subtly different results because the projector's spatial covariance
estimation is based on epoch-length data segments rather than the full continuous
recording.

**DC offset removal vs. high-pass filtering:** The tutorial's "Remove DC Offset"
option is a baseline subtraction (mean of pre-stimulus interval subtracted per epoch),
which is distinct from high-pass filtering. High-pass filtering attenuates
frequencies below the cutoff across the full continuous recording. Baseline subtraction
is applied per epoch and removes the epoch-specific mean. For typical ERP analysis,
both operations together (high-pass filter to remove slow drifts before epoching, then
baseline subtraction to remove residual per-epoch offset) are more robust than either
alone. Brainstorm allows both to be applied in the epoch import step.

**Bad trial storage architecture:** The separation of bad trial status (in
brainstormstudy.mat) from trial data (in data_*.mat files) is a deliberate design
choice enabling non-destructive trial rejection. Accepting a previously rejected trial
is simply a metadata update, not a data restoration operation. This design also means
that the bad trial list can be reset, updated, or shared independently of the data
files — useful for multi-rater reliability studies where different raters apply
different rejection criteria to the same dataset.

**Raster plot (Display as image):** Brainstorm's image display computes the trial
x time matrix on-the-fly from the individual data_*.mat files. It does not load all
trials into memory simultaneously for large datasets (SEEG with 200 contacts x 200
trials x 1000 time points would require substantial RAM), so the display may be
computed progressively. For scripting purposes, the equivalent operation in MATLAB
would be to load all good trials, extract the channel of interest, and call imagesc()
on the resulting [Ntrials x Ntime] matrix.

**F matrix units:** Brainstorm stores all EEG/SEEG data in Volts (not microvolts or
millivolts). When writing custom scripts that report or plot amplitudes, convert to
microvolts (multiply by 1e6) for display. Standard SEEG amplitude references for
interictal spikes are typically in the range of 100-3000 microvolts (bipolar), so
F values in the range of 1e-4 to 3e-3 Volts are expected. Values consistently at
or below noise floor (~1e-7 V for SEEG) suggest a dead channel that should be marked
bad.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**

Epilepsy diagnosis, interictal discharge localization, surgical candidacy evaluation,
and treatment decisions require evaluation by a qualified medical team including
epileptologists, neurosurgeons, and clinical neurophysiologists. No output of this
enrichment document constitutes clinical guidance or diagnostic support.
