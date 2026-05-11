---
agent: eeg-seeg-expert
source_tutorial: badchannels
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 11 — Bad Channels

## Signal Processing Context

Bad channel identification is the most consequential quality control step in any EEG or SEEG
preprocessing pipeline. Every downstream operation — filtering, common average re-referencing,
SSP/ICA decomposition, source estimation, and connectivity analysis — is corrupted when one or
more electrodes recording garbage data are silently included. The corrupting effect is not
uniform: some operations such as common average reference and ICA spread the bad channel's
energy to every other channel in the dataset, meaning a single undetected bad electrode can
systematically bias an entire seizure network analysis.

This tutorial covers the human-in-the-loop workflow for identifying and marking bad channels.
It is a prerequisite to Tutorial 12 (automated detection) and Tutorial 13 (SSP cleaning).
Understanding the manual workflow first is essential because automated methods produce false
positives and false negatives that always require human review in epilepsy datasets, where
pathological signals (spikes, ictal bursts, high-frequency oscillations) can mimic bad channel
signatures and vice versa.

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Step-by-Step Expert Notes

### Step 1: Identifying Bad Channels

**What is actually happening (signal perspective):**
At this step the analyst examines the raw signal from each channel using three
complementary views: time series traces, power spectral density (PSD), and 2D scalp or
depth electrode topography. Each view reveals different failure modes:

- The time series reveals transient artifacts (electrode pop, saturation clipping), sustained
  flat lines (dead contact, broken wire), and the characteristic broadband noise elevation
  of a high-impedance contact.
- The PSD reveals channels with elevated broadband noise floor (broken contact or amplifier
  saturation), missing 1/f slope (electrode in air or disconnected), narrowband artifacts
  (60 Hz or 50 Hz harmonics from a poorly shielded lead), or resonance peaks from a
  damaged cable.
- The topography reveals spatial outliers: contacts whose amplitude is dramatically different
  from all spatially neighboring contacts are almost certainly recording noise rather than
  biology.

**Common mistakes:**
The most common error is confusing a genuinely bad channel with a channel that is recording
authentic but unusual physiology. In scalp EEG, the T3/T7 and T4/T8 temporal electrodes
often show elevated muscle artifact in awake recordings — this does not make them bad channels;
it makes them noisy channels that may need artifact cleaning or selective trial rejection. In
SEEG, a contact situated at the seizure onset zone will show ictal bursts of very high
amplitude that, during an active seizure, look like a saturated amplifier — but the signal is
real. Marking the seizure onset contact as bad is a catastrophic error in surgical workup
contexts.

[EXPERT NOTE: A practical heuristic for distinguishing pathological signal from hardware noise
is to check whether the signal is physiologically plausible. A channel with very-high-amplitude
rhythmic burst activity correlated with clinically observed seizure onset is almost certainly
recording true ictal activity. A channel with random broadband noise uncorrelated with any
neighboring contact and with a flat or inverted PSD slope is almost certainly hardware noise.]

**SEEG-specific notes:**
SEEG depth electrode contacts have several failure modes not seen in scalp EEG:

1. Hemorrhage artifact: A small peri-electrode hemorrhage creates a conductive blood layer
   around the contact. This typically manifests as a sustained large-amplitude low-frequency
   drift (below 1 Hz) that progressively worsens over the first 24-48 hours post-implantation.
   The contact appears to have an unstable DC baseline. This is clinically significant because
   hemorrhage contacts may be near eloquent cortex, and their exclusion must be documented.
   [UNCERTAIN: whether hemorrhage artifact always produces this specific pattern; individual
   cases vary depending on hemorrhage volume and proximity.]

2. Electrode rejection reaction: Tissue reaction around a contact in the days after
   implantation causes progressive impedance increase and signal degradation. The PSD shows
   a rising noise floor and loss of physiological low-frequency content.

3. Short-circuit between adjacent contacts: If two physically adjacent contacts bridge
   through conductive fluid (CSF or blood), their signals become nearly identical (correlation
   approaching 1.0). Both contacts record the same mixed signal from both contact locations.
   Automated correlation-based bad channel detectors catch this, but visual inspection of the
   bipolar derivation (contact N minus contact N+1) reveals a flat line — the cleanest
   indicator of short-circuit.

4. Dead channel (open circuit): Broken wire or disconnected contact produces a flat-line or
   extremely low-amplitude trace with no physiological content. Easily identified visually.
   In SEEG systems with integrated impedance monitoring, impedance values above ~50 kOhm
   indicate open or high-resistance contacts. [UNCERTAIN: impedance threshold varies by
   manufacturer and electrode type; values here are approximate.]

**Epilepsy connection:**
In SEEG epilepsy recordings, every contact in or near the suspected seizure onset zone
carries information of potential surgical relevance. The decision to mark such a contact as
bad must be documented and justified, and ideally confirmed by the recording engineer and
clinical team.

[RESEARCH AND EDUCATION ONLY — decisions about which SEEG contacts to exclude during
surgical planning must involve qualified epileptologists and neurosurgeons.]

**Parameter tradeoffs:**
There is no single threshold for "bad." Amplitude-based criteria (e.g., peak-to-peak
amplitude > 5× the median across channels) work well for obvious outliers but fail for
channels with sustained low-amplitude noise or channels in epileptic tissue where ictal bursts
genuinely exceed this threshold. Correlation-based criteria (flagging channels with mean
inter-channel correlation below a threshold) work well for detecting isolated outliers in
dense electrode arrays but require careful parameterization when the recording contains
common-mode artifacts (e.g., cardiac artifact in SEEG where all contacts show the same
cardiac signal).

---

### Step 2: Selecting Sensors in the Display

**What is actually happening (signal perspective):**
This is a purely UI step, but the choice of which display to use for selection matters from
a signal perspective. Selecting channels in the 2D topography view allows spatial context:
you can see that a candidate bad channel is surrounded by normal-amplitude neighbors, which
strengthens the case for marking it bad. Selecting channels in the time series view allows
temporal context: you can verify that the bad signal is sustained throughout the recording,
not just present in one short segment.

**Common mistakes:**
Selecting channels that are visible in one display but have already been reviewed and
accepted in another. In Brainstorm, the time series and topography figures are linked — a
selection in one is reflected in the other — but only when they are synchronized. If figures
are desynchronized (e.g., viewing different time ranges), a channel that looks bad in one
time window may look good in another.

**Epilepsy connection:**
For SEEG recordings, the topographic display is typically replaced by a channel list ordered
by anatomical location (shaft by shaft, distal to proximal). Selecting adjacent contacts
together and comparing their signals is more informative than spatial topography for depth
electrodes, because the relevant comparison is between contacts on the same shaft and between
adjacent shafts, not a 2D scalp distribution.

---

### Step 3: Marking Bad Channels

**What is actually happening (signal perspective):**
Marking a channel as bad sets its ChannelFlag to -1 in the Brainstorm data file. This is a
non-destructive operation — the raw samples are retained on disk. The flag is read by every
subsequent analysis function, which then excludes the channel from computations. The channel
does not disappear from the file; it disappears from active analysis.

In the topographic display, Brainstorm interpolates the excluded channel's position from
neighboring good channels for visualization. This interpolation is for display only and does
not modify the data on disk. [UNCERTAIN: the exact interpolation method — likely spherical
spline interpolation as used in EEGLAB and MNE-Python, but this is not confirmed in the
Brainstorm source documentation.]

**Common mistakes:**

1. Marking a channel bad in only the currently displayed file. If the same electrode is
   broken throughout an entire recording session, every file from that session requires the
   same marking. Brainstorm's batch bad channel operations (Step 4) address this, but many
   users discover late in their pipeline that they forgot to propagate the marking.

2. Marking a channel bad because it contains epileptiform spikes. This is wrong. Spikes are
   signal, not noise. The correct approach for a channel dominated by epileptiform discharges
   is to keep it marked good, include it in preprocessing, and use it as a key channel in
   spike analysis. Only mark it bad if the signal is hardware noise (flat line, saturation,
   disconnected lead).

3. Forgetting that bad channel marking affects the common average reference calculation.
   If a bad channel is not excluded, its noise is included in the average reference, and the
   subtraction of that average from every channel distributes the noise across the entire
   montage. This is the most insidious form of bad-channel contamination in EEG data.

**SEEG-specific notes:**
In SEEG recordings processed with bipolar referencing (contact N minus contact N+1), a single
bad contact contaminates two bipolar channels — the one above and the one below. This must
be taken into account when counting the effective number of usable contacts in a shaft.

[EXPERT NOTE: In SEEG bipolar montage, if contact 3 on shaft A is bad, bipolar channels
A3-A2 and A4-A3 are both unreliable and should be marked bad as well. The raw contact A3 and
both bipolar channels should be documented as excluded.]

**Epilepsy connection:**
In epilepsy connectivity analysis, spurious edges in a functional connectivity matrix are
the most dangerous artifact. A bad channel retained in the analysis will show anomalously
high or low connectivity with every other channel, creating ghost network edges or suppressing
real edges. In graph-theoretic analyses of epileptic networks, this can artificially inflate
node degree, betweenness centrality, or hub metrics for channels near the seizure onset zone
— leading to incorrect conclusions about network topology.

[RESEARCH AND EDUCATION ONLY — connectivity-based surgical planning is investigational.
Do not use for clinical decision-making without qualified medical team oversight.]

**Parameter tradeoffs:**
The ChannelFlag = -1 assignment is binary. There is no partial exclusion or weighting in the
standard Brainstorm workflow. For research pipelines requiring probabilistic bad channel
handling, scripted approaches using the mat.ChannelFlag field directly (Step 6) can implement
custom weighting schemes, but this is outside standard Brainstorm GUI functionality.

---

### Step 4: Managing Bad Channels from the Database Explorer

**What is actually happening (signal perspective):**
This step is about consistency across a recording session. In clinical EEG and SEEG, a
recording session typically consists of multiple continuous files (e.g., one per day of
monitoring, or one per clinical event of interest). Hardware faults that produce bad channels
are usually persistent: a broken wire stays broken, a high-impedance contact stays
high-impedance. Therefore, a bad channel in file 1 of a session is almost certainly bad in
files 2 through N.

**Common mistakes:**
The most common mistake is checking bad channels file by file rather than auditing at the
session level. Brainstorm's "View all bad channels" right-click option in the database
explorer shows a summary — this should be reviewed before any group-level analysis.

**Epilepsy connection:**
Long-term SEEG monitoring for epilepsy typically spans 7-14 days with continuous or
semi-continuous recording. A database folder may contain hundreds of files. Batch bad channel
operations are not optional in this context — they are the only practical approach.

[EXPERT NOTE: For large SEEG datasets, scripted bad channel management using
bst_get/bst_set functions and the mat.ChannelFlag field (as documented in Step 6) is more
reliable than GUI-based batch operations for ensuring consistency across hundreds of files.]

---

### Step 5: Bad Channels During Epoching and Averaging

**What is actually happening (signal perspective):**
When continuous recordings are cut into epochs (time-locked to stimulus events or spike
markers), each epoch inherits the bad channel flags from the continuous file at the time of
the epoch. This means that if a channel was marked bad after epoching rather than before,
the bad channel flags are NOT automatically propagated to the already-extracted epochs —
they must be re-applied.

During averaging, Brainstorm computes each channel's average only over the trials where that
channel was marked good:

```
avg(ch) = sum(x_k | ChannelFlag_k(ch) = 1) / count(k | ChannelFlag_k(ch) = 1)
```

This means different channels may be averaged over different numbers of trials. The effective
N per channel is not a single number for the dataset — it is a vector. This has statistical
consequences: channels with lower effective N have higher variance in their average, making
direct amplitude comparisons across channels unreliable in datasets with heterogeneous bad
channel distributions.

**Common mistakes:**
Assuming that a trial containing a bad channel is excluded in its entirety from the average.
It is not. Only the bad channel is excluded from that trial's contribution to the channel-
specific average. All other channels in that trial contribute normally. This is the correct
behavior for maximizing statistical power, but it means the analyst must report effective N
per channel rather than a single N for the entire dataset.

**SEEG-specific notes:**
For spike-triggered averaging in SEEG epilepsy data, the above behavior means that if the
channel recording the most reliable spikes (the reference channel for triggering) is marked
bad, it still participates in timing the average trigger — but it does not contribute to
the averaged waveform itself. This is a subtle inconsistency that can be avoided by ensuring
the trigger channel is marked good for all epochs being averaged.

**Epilepsy connection:**
Interictal spike-triggered averages are a common analysis in SEEG workups. The effective N
per channel directly affects the noise level in the averaged spike waveform. Channels with
few good trials produce noisy averages that may be misinterpreted as showing complex
waveform morphology when the complexity is actually noise.

**Parameter tradeoffs:**
Longer continuous recordings have more opportunities for intermittent bad channel events
(electrode pops, brief saturation events). In this case, bad channel marking at the epoch
level (marking a channel bad in some epochs but not others) is more precise than session-
level marking but is extremely labor-intensive to apply manually in large datasets.

---

### Step 6: Bad Channel Storage on the Hard Drive

**What is actually happening (signal perspective):**
Brainstorm stores bad channel flags in the MATLAB .mat file structure for each data file.
For imported epoch files, only mat.ChannelFlag needs to be updated. For raw continuous
recordings linked via the raw file import mechanism, both mat.ChannelFlag and
mat.F.channelflag must be updated — the second field is part of the raw file descriptor
structure (mat.F is a Brainstorm sFile structure) that carries metadata about the raw file
independently of any single loaded epoch.

This dual-field requirement is a software architecture detail specific to how Brainstorm
manages raw vs. imported data. Updating only mat.ChannelFlag for a raw file leaves the raw
file descriptor inconsistent, which can cause bad channel flags to be silently ignored or
overwritten when the file is next accessed from the raw file browser.

**Common mistakes:**
In scripted pipelines, accessing mat.ChannelFlag without realizing the file is a raw-linked
file and that mat.F.channelflag also needs updating. The symptom is that bad channel markings
appear to be saved but are reset the next time the file is opened.

**Epilepsy connection:**
Scripted quality control pipelines for large epilepsy datasets — which may process thousands
of files across multiple subjects — must handle both raw and imported files correctly. A
pipeline that silently fails to propagate bad channel flags to the raw file descriptor will
produce inconsistent preprocessing results that are very difficult to diagnose after the fact.

[EXPERT NOTE: Best practice for scripted SEEG pipelines is to call Brainstorm's
db_set_channel_bad function or equivalent bst API functions rather than directly manipulating
.mat fields. These functions handle the raw vs. imported distinction internally and are less
likely to become inconsistent as the Brainstorm codebase evolves. [UNCERTAIN: exact function
names may vary across Brainstorm versions; verify against current API documentation.]]

---

## Key Signal Processing Concepts Introduced

**Bad channel** — A sensor recording a signal that is dominated by hardware noise,
disconnection, or persistent artifact rather than biological signal of interest. In EEG,
manifestations include flat lines (open circuit), extremely high broadband noise (poor
contact, broken cable), 50/60 Hz dominated signal (unshielded lead), or signal saturated at
amplifier limits. In SEEG depth electrodes, additional causes include peri-electrode
hemorrhage (low-frequency drift), tissue reaction (progressive impedance increase), and
short-circuit between adjacent contacts (signals with correlation approaching 1.0). The
critical distinction from channels recording genuine pathological signals (epileptic spikes,
ictal bursts, HFOs) is that bad channel signals lack physiological structure — they do not
correlate spatially or temporally with neighboring contacts in a meaningful way.

**ChannelFlag** — A per-channel integer stored in each Brainstorm data file. Value 1 indicates
a channel is considered good and will be included in analyses. Value -1 indicates bad and
triggers exclusion from all downstream processing: filtering output, SSP/ICA decomposition,
common average reference calculation, source estimation, and connectivity analysis. The flag
is non-destructive — raw samples are retained. For raw continuous files, the flag must be
stored in two locations (mat.ChannelFlag and mat.F.channelflag).

**Topographic interpolation** — The estimation of the signal at a marked-bad sensor location
from the signals at neighboring sensors, used in Brainstorm for visualization of the scalp
field map. In practice this is likely spherical spline interpolation (the same method used
in EEGLAB's eeg_interp), which fits a smooth surface through the good-channel values and
evaluates it at the bad-channel location. [UNCERTAIN: exact interpolation method not
confirmed from Brainstorm source documentation.] This interpolated value is displayed in
topography maps and video rendering but does NOT replace the excluded channel's data for
any computation.

**Variable trial count per channel** — In Brainstorm's averaging engine, each channel's
evoked average is computed using only the trials where that channel carried a good (ChannelFlag
= 1) flag. The result is that the effective number of trials (N_effective) contributing to
the average varies channel by channel. Channels with lower N_effective have higher variance
in their average waveform. This is statistically correct behavior that maximizes data
retention, but it means channels cannot be directly compared on amplitude if their N_effective
values differ substantially.

**Impact on common average reference (CAR)** — Common average referencing subtracts the
mean signal across all electrodes at each time point. When a bad channel is included in this
mean, its noise contributes to the reference and is then subtracted from every other channel,
distributing the noise across the entire montage. This is one of the most important reasons
to mark bad channels before applying CAR: a single saturated electrode can inject high-
amplitude artifacts into every other channel via the average reference subtraction.
[EXPERT NOTE: This effect is proportional to 1/N where N is the total number of channels
— in dense 256-channel EEG the impact of one bad channel is small; in a 16-contact SEEG
shaft the impact is much larger.]

**SSP projectors and bad channels** — Signal Space Projection (SSP) computes artifact
topographies from segments of data known to be dominated by the artifact of interest (e.g.,
ECG beats, eye blinks). If bad channels are included during SSP projector computation, the
projector topography may capture the bad channel's noise as part of the "artifact" pattern,
causing the projector to remove a spatial direction that includes contributions from both
the artifact and the bad channel's noise. Worse, if the bad channel's noise happens to be
spatially similar to an epileptic spike topography, the projector will suppress that spike
pattern across all data. Bad channels must be marked before SSP projectors are computed.

---

## Pitfalls Specific to Epilepsy Datasets

- Misidentifying ictal or interictal channels as bad. High-amplitude epileptic spikes and
  ictal bursts can produce signals that look like amplifier saturation or electrode pop when
  viewed briefly. Always verify by examining the full recording including the inter-ictal
  period: a truly bad channel is bad throughout; an ictal channel is normal-appearing
  between events.

- Marking SEEG contacts near the seizure onset zone as bad based on their unusual signal
  characteristics (sustained ictal activity, continuous HFOs). These are the most
  clinically important contacts and must be retained.
  [RESEARCH AND EDUCATION ONLY — contact exclusion decisions in surgical workup involve
  qualified medical teams.]

- Using amplitude-based automated bad channel detection (Tutorial 12) without first
  reviewing ictal periods. If seizures are present in the recording, amplitude thresholds
  will flag ictal contacts as bad.

- Forgetting that common average reference amplifies bad channel contamination. In SEEG
  where electrode counts are low (typically 10-18 contacts per shaft, 8-16 shafts = 80-250
  total contacts), each bad channel has greater proportional weight in the average reference
  than in dense scalp EEG.

- In SEEG bipolar montage: failing to mark both bipolar channels that share a bad raw
  contact. Contact N being bad makes both bipolar channels (N-1 minus N) and (N minus N+1)
  unreliable.

- Short-circuit between adjacent SEEG contacts is often missed in time series inspection
  because the two contacts show plausible-looking signals — only the bipolar difference
  (which should be flat or near-zero) reveals the problem.

- Bad channel flags not propagating to all session files when marking is done on a single
  file. In multi-day SEEG monitoring, this produces inconsistent preprocessing across the
  session.

- Scripted pipelines for raw files that update mat.ChannelFlag but not mat.F.channelflag,
  causing bad channel markings to be silently reset on next file access.

- ICA decomposition computed before bad channel exclusion: bad channels create large-
  variance independent components that dominate the decomposition, reducing the number of
  components available to capture genuine artifact topographies. Alternatively, the bad
  channel's noise may be mixed across multiple components, making it impossible to remove
  cleanly.

---

## Expert Notes on Brainstorm Implementation

**ChannelFlag dual-storage for raw files:** The raw file architecture in Brainstorm stores
channel metadata in both the top-level mat.ChannelFlag array and the embedded raw file
descriptor at mat.F.channelflag. This is not intuitive and is a common source of scripting
errors. When in doubt, use Brainstorm's db_* API functions rather than direct .mat field
manipulation.

**Topographic display interpolation:** Marked-bad channels are interpolated for display in
2D and 3D topography figures. The interpolation is display-only and does not modify any
data file. The method is not fully documented in the tutorial source. [UNCERTAIN: interpolation
method is unconfirmed; likely spherical spline but verify in Brainstorm source code.]

**Batch marking via folder right-click:** Brainstorm supports recursive bad channel operations
on entire subject or condition folders. This is essential for SEEG datasets with many files.
However, it applies uniformly — there is no preview of per-file differences before applying.
Review bad channel summaries using "View all bad channels" before applying batch operations.

**Relationship to SSP projector computation:** Tutorial 13 (ArtifactsSsp) depends on
correct bad channel marking from this tutorial. SSP projectors are computed from the good-
channel subspace; bad channels included in projector computation corrupt the projector
topography. The correct order is always: (1) mark bad channels, (2) compute SSP projectors,
(3) apply projectors and review.

**Relationship to common average reference:** If common average referencing is applied as
a re-referencing step before bad channel marking, the noise from all electrodes (including
those that will later be marked bad) has already been injected into every channel via the
reference subtraction. The reference step should always follow bad channel identification.

**Relationship to source estimation:** Source estimation algorithms (minimum norm, beamformer)
are highly sensitive to bad channels, particularly when using a noise covariance matrix
computed from the same data. A bad channel will dominate the noise covariance, distorting
the regularization and producing incorrect source maps. Bad channels must be marked before
noise covariance computation.

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All claims about seizures, surgical planning, or drug-resistant epilepsy carry this disclaimer.
