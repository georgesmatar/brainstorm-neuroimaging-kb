---
agent: eeg-seeg-expert
source_tutorial: reviewraw
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 5 — Review Continuous Recordings

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Signal Processing Context

Tutorial 5 introduces the foundational skill of raw-data visual inspection — the step that
precedes every downstream analysis. Before any filter is applied permanently, before bad
channels are rejected, before ICA or SSP are run, a trained observer must look at the raw
signal and form a mental model of its quality. This tutorial uses a CTF MEG dataset, but the
principles it establishes transfer directly to scalp EEG and SEEG depth recordings.

The central signal processing challenge at this stage is separating neurophysiological signal
from the four dominant contaminating sources: cardiac artifact, ocular artifact (blinks and
saccades), muscle artifact, and powerline noise. Each has a characteristic spatial topography
and frequency signature. Recognizing them on sight is a skill that takes deliberate practice,
and Brainstorm's display tools — butterfly view, column view, montage selection, on-the-fly
filters, and amplitude scaling — are the instruments used to develop and exercise that skill.

A secondary challenge specific to CTF MEG (and to any acquisition system that internally
chunks its recording) is the distinction between a file stored as contiguous fixed-length
epochs and a genuinely discontinuous recording. Misidentifying these leads to broken event
timelines and incorrect epoch extraction downstream.

For SEEG datasets, additional noise sources emerge that have no scalp EEG equivalent:
microphonic noise from electrode leads moving inside the skull, cardiac pulsation artifact
transmitted through cerebrovascular structures, and the frequent occurrence of dead contacts
caused by impedance failures at individual electrode contacts. These must be identified during
raw review before any re-referencing or connectivity analysis is attempted.

---

## Step-by-Step Expert Notes

### Step 1: Open the Recordings

**What is actually happening (signal perspective):**
Opening the "Link to Raw File" does not load the full recording into RAM. Brainstorm reads
only the file header, which contains the channel count, sampling rate, recording duration,
event table, and channel metadata. The signal samples are read from disk on demand as the user
scrolls through time. This lazy-loading architecture is critical for long-duration recordings
(overnight EEG, ictal monitoring) where loading the entire file would exhaust system memory.

When you select "MEG" from the right-click menu, Brainstorm renders only MEG channels. This
is not just cosmetic filtering — it determines which channel type's amplitude calibration
factors and display units are applied. For a combined EEG+SEEG recording, selecting "EEG"
versus "SEEG" channels separately is important because their amplitude ranges differ by
roughly one order of magnitude (EEG: tens of microvolts; SEEG cortical: tens to hundreds of
microvolts with larger ictal discharges).

**Common mistakes:**
Maximizing the Brainstorm main window (as the tutorial warns) forces all Brainstorm figure
windows to tile inside the main window and can cause the time-series window to be assigned a
very small pixel area, making waveform inspection impractical. Working with Brainstorm in a
non-maximized state and letting figure windows float is standard practice.

For multi-epoch files, double-clicking opens a single epoch rather than the continuous
recording, and the user does not see events that span epoch boundaries. This is a real
clinical problem: a seizure onset that straddles a 1-second epoch boundary will appear
truncated and its onset morphology will be uninterpretable.

**SEEG-specific notes:**
SEEG recordings in Brainstorm are typically imported as EEG-type channels, sometimes with a
custom channel type label. It is important to verify in the channel file that SEEG contacts
are typed correctly; otherwise the bipolar montage editor cannot auto-generate contact pairs.
[EXPERT NOTE: When importing SEEG data from Micromed (.trc) or Nihon Kohden (.eeg/.21e)
formats, verify that Brainstorm has parsed the electrode contact naming scheme correctly
(e.g., A1-A16, B1-B16). Incorrect parsing results in montage generation errors later.]

**Epilepsy connection:**
For epilepsy monitoring units, the raw file opening step is where the reviewer confirms that
the recording covers the clinical period of interest (pre-ictal, ictal, post-ictal), that all
expected channels are present, and that the recording duration matches the clinical log. These
checks are performed visually at this step before any automated analysis.

**Parameter tradeoffs:**
Channel type selection at file opening has no effect on the stored data. It is a display
decision. However, choosing to open all channel types simultaneously (if Brainstorm permits
this for a given format) produces a mixed-amplitude display that is nearly unreadable without
per-type amplitude normalization.

---

### Step 2: Navigate in Time

**What is actually happening (signal perspective):**
Time navigation triggers disk reads of the signal samples covering the new display window.
The relationship between time and sample index is: sample_index = round(time_s ×
sampling_frequency_Hz). For a CTF MEG dataset sampled at 600 Hz, each second of display
requires reading 600 samples × 274 channels = 164,400 floating-point values. For a typical
SEEG recording with 150 contacts at 2048 Hz, a 10-second display window requires 150 × 2048
× 10 = 3,072,000 values — roughly 12 MB per page scroll if stored as 32-bit floats.

[EXPERT NOTE: Sampling rate is the single most consequential acquisition parameter for
downstream analysis. The Nyquist theorem requires a sampling rate at least twice the highest
frequency of interest. For standard EEG (up to 70 Hz), 256 Hz is sufficient. For gamma-band
analysis (70-150 Hz), 512 Hz is needed. For high-frequency oscillation (HFO) analysis
targeting ripples (80-250 Hz) and fast ripples (250-500 Hz), a minimum of 1000 Hz is
required, and 2048 Hz is recommended. Attempting HFO analysis on data sampled at 256 Hz is
not technically possible — the signals of interest are aliased out of existence during
acquisition.]

**Common mistakes:**
Clicking directly on a signal trace in column mode selects that channel (highlights it) rather
than repositioning the time cursor. This is a UI behavior that confuses users accustomed to
clinical EEG review software where clicking the trace always moves the cursor. The distinction
matters during epilepsy review because accidentally selecting and deselecting channels can
interrupt the visual flow of spike review.

**SEEG-specific notes:**
Long-duration SEEG recordings (3-10 days of continuous monitoring) present navigation
challenges that brief MEG experiments do not. Efficient navigation requires good event
markers: seizure annotations, medication administration times, sleep-wake transitions. Without
a well-annotated event table, navigating a 7-day SEEG recording to find interictal spikes is
a days-long manual task. [EXPERT NOTE: In clinical practice, the neurology team provides a
seizure log with approximate times; the EEG technologist then refines event markers by
navigating to each annotated time and identifying the electrographic onset.]

**Epilepsy connection:**
The tutorial's note that 3 seconds is a recommended review window duration is clinically
grounded. A 3-second page duration at standard EEG scale (30 mm/s) corresponds to 90 mm of
horizontal trace — similar to the traditional paper EEG strip width. This makes the display
perceptually compatible with trained readers' prior experience. For HFO inspection, shorter
windows (0.5-1 second) at expanded amplitude scale are needed to resolve individual oscillation
cycles.

**Parameter tradeoffs:**
Longer display windows (e.g., 10-30 seconds) are useful for detecting slow rhythms (delta,
theta) and for confirming that a suspected discharge is isolated rather than part of a
prolonged run. Shorter windows (0.5-2 seconds) provide amplitude resolution needed to assess
spike morphology and polarity. The display window duration should be matched to the
electrophysiological phenomenon under investigation.

---

### Step 3: Switch Epoched/Continuous Mode

**What is actually happening (signal perspective):**
No signal samples are transformed by this operation. Brainstorm changes a metadata flag in
its .mat database link file, instructing the file reader to treat epoch boundaries as
transparent — to read across them as if they did not exist. The underlying CTF .ds file on
disk is not modified.

The CTF MEG system stores its recordings as contiguous fixed-length epochs (often 1 second
each) because its acquisition hardware was originally designed for event-related paradigms.
For resting-state, sleep, or ictal recordings, this internal structure is an artifact of the
hardware architecture and has no physiological meaning. The samples at the boundary between
epoch N and epoch N+1 are contiguous in time, and the signal amplitude at the last sample of
epoch N should smoothly connect to the first sample of epoch N+1 (within physiological limits).

[EXPERT NOTE: Not all epoch-stored files should be treated as continuous. If there are gaps
(even 1-sample gaps) between the stored epochs — which can happen if the operator paused and
restarted acquisition — then the "continuous" re-interpretation will concatenate non-contiguous
segments and create artificial discontinuities in the signal. A discontinuity in the time
series creates a sharp edge that will generate broadband spectral artifacts if the file is
subsequently filtered. Always verify that epoch boundaries are genuinely contiguous before
applying this switch.]

**Common mistakes:**
The tutorial explicitly notes that the switch must be applied to all relevant files in the
study. For an epilepsy dataset with multiple recording runs (AEF#01, AEF#02, Noise), failing
to switch all files means that some files will still show epoch boundaries as navigation
breakpoints during review, making cross-file consistency impossible.

**SEEG-specific notes:**
SEEG recordings from Micromed, Nihon Kohden, and most clinical systems are stored as true
continuous recordings and do not have this epoch-switch issue. However, some SEEG data
exported from clinical databases (e.g., exported from the clinical viewer as fixed-length
segments) may arrive in Brainstorm looking like contiguous epochs. The same logic applies:
verify contiguity before switching.

**Epilepsy connection:**
This step is particularly critical for ictal recording review. A seizure that begins in the
final second of epoch N and continues through epoch N+1 will appear to stop and restart if
the file remains in epoch mode. This creates a false impression of multiple brief seizures
rather than one prolonged ictal event. For accurate seizure duration measurement and ictal
phase classification (onset, propagation, offset), continuous mode is required.

---

### Step 4: Select Display Mode (Butterfly / Column)

**What is actually happening (signal perspective):**
Both modes display identical signal values; only the rendering geometry differs. In butterfly
mode all traces are drawn on the same Y-axis, which means amplitude calibration applies
uniformly. A channel with a cardiac artifact (amplitude 5-10 times higher than brain signal)
will visually dominate the butterfly display, making it immediately visible as an outlier.
In column mode each trace gets its own vertical lane with independent offset positioning,
which makes individual waveform morphology readable but obscures cross-channel amplitude
relationships.

**Common mistakes:**
Attempting to read channel labels in butterfly mode with 274 MEG sensors is practically
impossible. The pedagogical value of butterfly mode for large sensor arrays is specifically
to identify amplitude outliers by their visual dominance, not to read individual channels.
A channel with electrode pop artifact (a sudden rectangular jump to rail voltage) will appear
as a vertical line that extends far beyond all other traces in butterfly mode — a highly
specific visual signature.

**SEEG-specific notes:**
For SEEG data, butterfly mode is useful for a different purpose than MEG: it reveals the
absolute amplitude range across all contacts simultaneously. In a typical SEEG recording,
contacts located within or near the seizure onset zone will show large ictal discharges while
contacts in distant structures show only small background activity. In butterfly mode, this
difference creates a characteristic "tall spike" superimposed on a flat floor — a quick
visual screen for identifying the most active contacts.

[EXPERT NOTE: In SEEG practice, clinicians routinely use both a "birds-eye" view (butterfly
equivalent) to identify active contacts and a channel-by-channel view (column equivalent)
to characterize discharge morphology. Brainstorm's two modes reproduce this workflow.]

**Epilepsy connection:**
Column display is the standard layout for clinical EEG reading because each channel occupies
a dedicated vertical position and channel labels can be read against the corresponding trace.
Clinical EEG montages (longitudinal bipolar, transverse bipolar, referential) are all designed
for column display. Butterfly display is primarily a quality-control tool at this tutorial's
stage, not the layout used for clinical interpretation.

**Parameter tradeoffs:**
The number of channels that can be usefully displayed in column mode is practically limited
to 30-40 channels per screen at standard clinical EEG scale. For SEEG recordings with 150-200
contacts, systematic review requires montage-based partitioning into sets of 30-40 contacts
per page, analogous to clinical EEG page layout conventions.

---

### Step 5: Montage Selection

**What is actually happening (signal perspective):**
A Brainstorm "montage" at this tutorial stage is purely a channel index selection and
grouping mechanism. The selected channels are extracted from the full data matrix and
displayed. No signal transformation (re-referencing, subtraction) occurs for the simple
named-group montages described here (e.g., CTF LT for left temporal sensors).

This is importantly different from an EEG re-referencing montage. A bipolar EEG montage (e.g.,
Fp1-F3, F3-C3, C3-P3) computes the difference between adjacent electrodes. This requires
actual signal subtraction and changes the measured quantity from "voltage at electrode X
relative to reference" to "voltage difference between electrodes X and Y." The Montage Editor
(deferred to a separate tutorial) implements this class of montage.

**Common mistakes:**
The tutorial correctly identifies that users confuse Brainstorm "display montage" (channel
grouping) with EEG "reference montage" (re-referencing scheme). This confusion has downstream
consequences: a user who believes they are viewing a bipolar montage but is actually viewing a
referential display will make incorrect judgments about spike polarity, field spread, and
source localization.

**SEEG-specific notes:**
[EXPERT NOTE: SEEG interpretation is almost always performed using a bipolar montage. The
bipolar SEEG montage subtracts adjacent contacts within the same electrode shaft (e.g.,
A2-A1, A3-A2, A4-A3). This eliminates common-mode noise (powerline, cardiac artifacts that
appear on both contacts simultaneously) and localizes the signal to the tissue volume between
the two contacts — typically 3-5 mm. This localization property is what makes SEEG clinically
valuable for precise epileptogenic zone mapping. Viewing SEEG in referential montage (contact
versus a common reference) is appropriate for initial artifact screening but will make the
data appear noisier and will not represent the standard clinical interpretation format.]

The bipolar SEEG montage must be created in the Montage Editor before it is available in the
drop-down menu. The standard naming convention follows the electrode label and contact numbers
(e.g., "A bipolar" covering contacts A1-A2 through A15-A16).

**Epilepsy connection:**
Region-specific montage review is the standard clinical approach to epilepsy spike localization.
A clinician reviewing a patient's pre-surgical SEEG will systematically display each electrode
shaft's bipolar traces, identify contacts showing interictal spikes, and build a spatial map
of spike-generating tissue. This workflow depends on well-organized, consistently named
montage groups.

**Parameter tradeoffs:**
Displaying fewer channels per screen (e.g., a single electrode shaft of 16 contacts) allows
finer amplitude calibration per contact and better temporal resolution of spike morphology.
Displaying many channels simultaneously (all contacts across all shafts) sacrifices amplitude
resolution but allows cross-regional synchrony to be assessed at a glance.

---

### Step 6: Amplitude Scale Adjustment

**What is actually happening (signal perspective):**
The gain buttons multiply the displayed amplitude by a constant factor. This does not modify
the data — it scales the pixels-per-unit mapping of the Y axis. Auto-scale (AS) sets the
display range to fit the maximum absolute value in the currently visible window. DC offset
removal subtracts the mean of each channel's signal over the displayed time window before
rendering.

The DC offset removal operation is: x_display(t) = x(t) - (1/N) * sum(x) over the window.
This removes any constant or very slowly varying baseline shift. For unfiltered MEG or EEG
data recorded without a high-pass filter, slow drifts (below 0.5 Hz) can shift the entire
trace by tens of microvolts (EEG) or hundreds of femtoteslas (MEG), consuming the vertical
display range and making faster signals invisible. DC offset removal corrects this for display
purposes without altering the file on disk.

[EXPERT NOTE: DC offset removal in the display context is not equivalent to high-pass
filtering. High-pass filtering removes specific frequency content from the signal (below the
cutoff frequency) and changes the signal's spectral content permanently if applied as a
processing step. DC offset removal only subtracts the window mean — it is a linear detrending
with zero filter order. For epilepsy data, this distinction matters: very slow ictal onset
patterns (e.g., the DC shift that can precede some seizure onsets in certain intracranial
recording paradigms) would survive DC offset removal but would be attenuated or eliminated by
aggressive high-pass filtering. [CITATION NEEDED: DC shift ictal onset intracranial EEG]]

**Common mistakes:**
Leaving Auto-scale enabled during scrolling is the single most common display error made by
new users of any EEG software. When the display window moves to a segment containing a large
artifact (eye blink, electrode pop), Auto-scale rescales the entire display to fit the
artifact, making all other channels appear flat. The user then sees what looks like "sudden
silence" in all channels — which is actually just extreme gain compression around the
artifact. Disabling AS and setting a fixed gain is mandatory for reliable artifact scanning.

Enabling the Flip Y axis option inverts all waveforms. EEG convention in North America
displays negative voltages upward (negative-up convention); European convention and many
MEG systems use positive-up. Flipping without noting this can lead to incorrect polarity
judgments about spike orientation, which matters for dipole source estimation.

**SEEG-specific notes:**
SEEG recordings have a very different amplitude range from scalp EEG. Scalp EEG background
activity is typically 10-50 µV peak-to-peak. SEEG background is 50-200 µV. SEEG ictal
discharges can reach 1-5 mV. A fixed gain optimized for background activity will clip during
ictal events unless auto-scale or a very large fixed range is used. The practical approach is
to set a moderately large fixed range (e.g., 500 µV full scale) for ictal review and a
smaller range (e.g., 150 µV full scale) for interictal spike review.

**Epilepsy connection:**
Clinical EEG amplitude standards (7 µV/mm on paper; equivalent digital settings) were
established to make epileptiform transients visually conspicuous. Epileptic spikes have
amplitudes of roughly 50-200 µV on scalp EEG and are typically 70-200 ms in duration. At
7 µV/mm and 30 mm/s, a 100 µV spike is approximately 14 mm tall and 3 mm wide — large enough
to be unambiguous but small enough that adjacent channel traces do not overlap. Deviating from
these calibrations, even for display purposes, can cause reviewers to miss low-amplitude spikes
or to misclassify artifact as epileptiform activity.

**Parameter tradeoffs:**
Larger display gain increases sensitivity to low-amplitude discharges but causes high-amplitude
events (artifacts, seizures) to clip visually. Smaller gain compresses the amplitude dimension
and can hide low-voltage activity. The clinical solution is to use standardized gain settings
and to manually adjust only when inspecting specific events in detail, always returning to the
standard calibration afterward.

---

### Step 7: Set Axis Resolution

**What is actually happening (signal perspective):**
Setting axis resolution explicitly specifies the mapping between physical display units
(pixels) and signal units (time in seconds, amplitude in µV or fT). This is a calibration
step that makes the on-screen display metrically meaningful. At the correct settings, a ruler
held to the screen would measure spike durations and amplitudes in clinically interpretable
units.

The mathematical relationship is: time_per_pixel = displayed_duration / figure_width_pixels,
and amplitude_per_pixel = displayed_amplitude_range / figure_height_pixels. The dialog box
allows specifying these values directly. Brainstorm then resizes or rescales the figure to
achieve the requested resolution.

[EXPERT NOTE: The reason this step matters for epilepsy review is that spike morphology —
the characteristic sharp wave followed by a slow wave, the sharpness of the peak, the
presence of a notch on the ascending limb — is resolution-dependent. Too compressed a time
scale makes spikes look like slow waves. Too expanded a scale makes low-frequency oscillations
look like fast transients. Clinical EEG training is built around recognizing waveform shapes
at a specific standard scale, and reproducing that scale in digital software is not optional
for experienced reviewers who rely on shape recognition.]

**Common mistakes:**
Resizing the figure window after setting axis resolution destroys the calibrated resolution
because the same number of pixels now spans a different physical area. In practice, the axis
resolution dialog must be re-applied after any window resize. Some users set resolution and
immediately resize to see more, then wonder why measurements are off.

**Epilepsy connection:**
International clinical EEG standards specify 30 mm/s (time) and 7 µV/mm (amplitude) as the
baseline display settings for routine EEG review. Research software like Brainstorm does not
enforce these by default. Explicitly setting the equivalent pixel-based resolution is how
researchers ensure their visual review is compatible with clinical EEG reading conventions.
This is particularly important when preparing EEG figures for publications or case
presentations that will be reviewed by clinical neurophysiologists.

**Parameter tradeoffs:**
Some research applications require different scales. HFO review at 80-500 Hz requires a time
expansion of roughly 0.2 s/screen (equivalent to 150 mm/s or faster) to resolve individual
oscillation cycles. EEG sleep staging requires a compressed time scale (60-90 s/screen) to
recognize sleep architecture patterns. The axis resolution dialog accommodates all these use
cases, but the user must consciously choose and document the scale used for each type of
review.

---

### Step 8: Visualization Filters

**What is actually happening (signal perspective):**
Visualization filters apply a digital filter to the signal samples in the current display
window before rendering. The original data on disk is not altered. The filter is applied
fresh each time the display window changes (each page scroll). This means the filter is
re-initialized at each page boundary, which has implications for edge artifacts.

For FIR (finite impulse response) filters, the filter has a finite impulse response length
determined by the filter order. If the display window is shorter than the filter's group
delay (which grows with filter order), the filter will not have enough samples to reach
steady state before the displayed segment ends. The result is edge distortion — the first and
last portions of the displayed window will show filter ringing rather than the true signal.

[EXPERT NOTE: The practical implication is that visualization filters should be used with a
display window significantly longer than the filter's settling time. For a standard 1 Hz
high-pass FIR filter with a transition band and reasonable ripple, the group delay can be
200-500 ms. Displaying only 500 ms of data with a 1 Hz high-pass filter will produce
distorted waveforms at both edges, potentially making the middle of the window the only
reliable portion. For epilepsy spike review with high-pass filtering, a minimum window of
3-5 seconds is recommended.]

The Brainstorm visualization filter is applied in zero-phase mode (forward-backward filtering
using filtfilt) when operating on a finite time window. Zero-phase filtering eliminates phase
distortion but doubles the effective filter order and increases the settling time requirement.
[UNCERTAIN: Whether Brainstorm uses filtfilt or causal filtering for the visualization filter;
the tutorial describes it generically as a digital filter — implementation details not
confirmed in source material.]

**Common mistakes:**
The tutorial's warning about persistent filters is critically important. If a user sets a
high-pass filter at 80 Hz to inspect gamma-band activity, then closes the filter panel and
continues reviewing the file, the display still shows 80 Hz high-pass filtered data. All
activity below 80 Hz — including alpha, beta, and low-gamma, as well as epileptic spikes —
is invisible. The user may navigate through ictal activity without recognizing it. Explicitly
disabling all visualization filters after each inspection session is mandatory practice.

Confusing visualization filters with permanent Process1 filters is a consequential error that
appears in multiple tutorial warnings. Processing steps applied via Process1 (bandpass,
notch, etc.) are written to new files in the database and permanently alter the signal values.
Visualization filters leave the source file unchanged. Performing spike review on a
visualization-filtered display and then reporting those results as if they were from filtered
data is a documentation error.

**SEEG-specific notes:**
For SEEG data, notch filtering at powerline frequency (50 Hz in Europe, 60 Hz in North America)
is nearly always required in the visualization filter because most clinical SEEG systems are
not as well shielded from powerline interference as MEG systems. The 50/60 Hz harmonic also
appears commonly: 100/120 Hz, 150/180 Hz. For HFO analysis in SEEG, all powerline harmonics
up to the highest frequency of interest must be notch-filtered to prevent false HFO detections.

[EXPERT NOTE: In some SEEG recording environments, particularly operating rooms or ICU
settings, powerline noise can be severe enough that 50/60 Hz dominates the signal spectrum.
Visually, this appears as a rapid sinusoidal oscillation superimposed on all channels at
equal amplitude and phase — a pattern highly distinct from biological signals which vary
across contacts. In butterfly mode, powerline artifact appears as a single very regular
sinusoid because all channels are affected identically. Contacts affected by powerline noise
alone (no biological content) should be visually distinguishable from contacts showing
biological activity modulated by powerline artifact.]

The gamma band (30-100 Hz) and high-gamma band (80-150 Hz) are of particular interest in
SEEG epilepsy research because high-frequency activity has been shown to be a biomarker of
cortical function and, in some studies, of epileptogenic tissue. Using the visualization
high-pass filter set to 80 Hz allows a quick screen for contacts showing persistent high-
frequency activity, which can guide the selection of contacts for detailed HFO analysis.
[RESEARCH AND EDUCATION ONLY — HFO analysis for surgical planning is investigational and
must not be used for clinical decision-making without the oversight of a qualified epilepsy
surgical team.]

**Epilepsy connection:**
The combination of visualization filters recommended for initial epilepsy EEG review is:
high-pass 1 Hz (removes slow drift), low-pass 70 Hz (removes muscle artifact), notch 50 or
60 Hz (removes powerline). This is the digital equivalent of standard clinical EEG filter
settings. After initial review, a second pass with high-pass 1 Hz and low-pass 500 Hz (no
low-pass at 70 Hz) with notch at powerline harmonics is used to assess HFO content, provided
the sampling rate is sufficient (≥1000 Hz).

**Parameter tradeoffs:**
High-pass cutoff: Lower cutoff (0.1-0.5 Hz) preserves slow cortical potentials and ictal DC
shifts but allows more movement and drift artifacts. Higher cutoff (1-3 Hz) removes most
drift artifacts but may attenuate or distort slow wave components of spike-and-wave complexes.

Low-pass cutoff: Lower cutoff (35-70 Hz) removes muscle artifact and reveals clean brain
signal but eliminates gamma and HFO content. Higher cutoff (150-500 Hz) preserves HFO
content but requires careful muscle artifact rejection because EMG activity extends from
10 Hz to above 500 Hz and directly overlaps with HFO frequencies.

Notch filter: Narrow notch (±2 Hz around 50/60 Hz) removes powerline with minimal effect
on adjacent frequencies. Broad notch (±10 Hz) more robustly removes harmonically distorted
powerline but eliminates gamma-band content around 50/60 Hz and its harmonics.

---

## Key Signal Processing Concepts Introduced

**Link to Raw File (lazy-loaded header reference):**
A Brainstorm database entry that stores only the file header (channel info, sampling rate,
duration, event table) extracted from the source recording file. Signal samples are read from
the source file on demand during display or processing. This architecture enables Brainstorm
to handle recordings of arbitrary duration without RAM limitations and ensures the original
acquisition file is never modified by display or analysis operations.

**Visualization filter (transient display-only filtering):**
A digital bandpass or notch filter applied to signal samples before screen rendering. The
filter is re-applied from scratch on each display window and does not alter the data file.
Because it operates on a finite window of data, edge artifacts are possible if the window
duration is insufficient relative to the filter's settling time. Must not be confused with
permanent processing filters (Process1 tab) that create new filtered data files.

**DC offset removal (window-mean subtraction):**
Subtraction of the temporal mean computed across the current display window from each
channel's signal values. Eliminates constant offsets and very slow drifts for display
purposes. Not equivalent to high-pass filtering: it removes the DC component of the
displayed window only and does not filter low-frequency content beyond the mean. Particularly
useful when reviewing unfiltered raw data where slow drifts would otherwise consume the
vertical display range.

**Butterfly display (superimposed multi-channel plot):**
A visualization mode in which all selected channels are rendered on the same Y-axis. The
resulting display resembles a "butterfly" because many traces overlap. Amplitude outliers
(artifact channels, seizure onset zone contacts in SEEG) appear visually dominant. Useful
for rapid quality screening and for identifying anomalous channels, but unreadable for
individual channel morphology assessment in large sensor arrays.

**Continuous versus epoched file representation:**
A recording can be stored physically as a sequence of fixed-length blocks (epochs) while
being physiologically continuous. Brainstorm can toggle between viewing such a file as
discrete epochs or as a continuous recording by changing a metadata flag. True epoch files
(with inter-stimulus intervals, randomized inter-trial periods) must remain epoched.
Continuous MEG/EEG monitoring files stored in epoched blocks for hardware reasons should
be switched to continuous mode before event-based navigation or ictal review.

**MEG CTF 3rd-order gradient compensation:**
A noise-reduction algorithm specific to CTF MEG systems. Environmental magnetic noise is
measured by reference sensors (superconducting coils positioned far from the brain) and
subtracted from the primary sensors using a spatial weighting function. The result is a
gradiometer-like spatial differentiation that attenuates far-field noise while preserving
near-field brain signals. For SEEG and EEG users, the relevant analogy is bipolar
re-referencing, which similarly attenuates common-mode noise shared between two nearby
electrodes. [EXPERT NOTE: CTF compensation can be applied at three "orders" (1st, 2nd, 3rd),
with higher order providing greater noise rejection but requiring more reference sensors.
3rd-order compensation is standard for research MEG.]

**Axis resolution (explicit pixel-metric calibration):**
The explicit assignment of a physical-to-pixel mapping for both time (horizontal) and
amplitude (vertical) axes. Setting standard clinical axis resolution (equivalent to 30 mm/s,
7 µV/mm) in Brainstorm allows digital EEG displays to be compared directly with clinical
recordings and interpreted by neurophysiologists using standard training-based shape
recognition.

---

## Pitfalls Specific to Epilepsy Datasets

- **Persistent visualization filters:** Navigating through ictal or interictal activity with
  an active high-frequency visualization filter (e.g., 80 Hz high-pass) will make all
  epileptic spikes and slow waves invisible. Always verify filter settings are cleared before
  spike or seizure review.

- **Auto-scale during artifact-heavy scrolling:** A recording with frequent eye blinks or
  electrode pops will cause Auto-scale to compress the display at every artifact, effectively
  hiding all other activity. Disable Auto-scale and use a fixed gain for systematic epilepsy
  data review.

- **Epoch mode hiding seizure morphology:** A seizure that straddles an epoch boundary in
  a CTF-style epoched file will appear as two truncated segments unless the file is switched
  to continuous mode. This creates false impressions of seizure count and duration.

- **Bipolar montage not applied for SEEG:** Reviewing SEEG in referential montage inflates
  apparent noise, makes distant-reference artifacts visible on all contacts equally, and does
  not represent the clinical standard. Bipolar montage is required for SEEG interpretation.
  [EXPERT NOTE: A common error is to interpret referential SEEG as showing "widespread
  involvement" when the widespread activity is actually a common-mode artifact eliminated by
  bipolar re-referencing.]

- **Axis scale not standardized:** Reviewers trained on clinical EEG who switch between
  non-standard and standard scale settings within a session will make inconsistent morphology
  judgments. Epileptic spike versus artifact distinctions are partly based on spike duration
  (70-200 ms at 30 mm/s) — at an expanded time scale, slow artifacts look sharp; at a
  compressed scale, spikes look slow.

- **Confusing visualization filters with processed data:** Results described based on
  visualization-filtered display are not equivalent to results from processed (permanently
  filtered) data. If spike counts or HFO detections are based on what was seen in the
  visualization-filtered display, the analysis pipeline must apply identical permanent
  filtering before automated detection steps.

- **Ignoring sampling rate mismatch for HFO work:** A dataset sampled at 256 Hz that is
  imported and reviewed in Brainstorm with a visualization high-pass filter at 80 Hz will
  appear to show high-frequency content, but this content is aliased noise — it does not
  represent physiological HFOs. The sampling rate must be confirmed before any high-frequency
  analysis. [RESEARCH AND EDUCATION ONLY — HFO analysis is investigational.]

- **Dead channels appearing as flat lines:** In SEEG recordings, a contact with broken
  impedance will show a completely flat line. This can be confused with a channel in a
  quiescent brain region showing very low amplitude activity. The distinction: a flat line
  is exactly zero (or exactly the reference value) with no fluctuation whatsoever. A biologically
  quiet contact will still show low-amplitude background noise (a few µV). Flat-line contacts
  must be marked as bad before any analysis.

- **Cardiac artifact in SEEG:** Contacts located near vascular structures (e.g., contacts
  adjacent to middle cerebral artery territory or near the basilar artery in deep targets)
  can show prominent periodic artifacts at the cardiac rate, especially in bipolar montage
  where the two contacts are not equidistant from the vessel. This artifact has ECG-like
  morphology (sharp deflection followed by return) and repeats at 60-80 bpm. It can be
  distinguished from an epileptic discharge by its strict periodicity and its simultaneity
  with the ECG channel. Misidentifying cardiac artifact as periodic epileptiform discharges
  is a documented source of false positives in SEEG interpretation. [RESEARCH AND EDUCATION
  ONLY — clinical SEEG interpretation requires qualified epileptologists.]

---

## Expert Notes on Brainstorm Implementation

**File format implications for raw review:**
The tutorial's primary dataset is CTF MEG in .ds format. In practice, epilepsy researchers
using Brainstorm will more commonly work with EDF/EDF+ files from scalp EEG systems and
TRC (Micromed) or NK (Nihon Kohden) files from SEEG. All of these formats support the same
lazy-loading link approach. However, EDF+ files can contain discontinuous segments (marked
with the EDF annotation signal), and Brainstorm must correctly parse these discontinuities
to avoid creating spurious bridging of non-contiguous recordings.

**Visualization filter persistence between sessions:**
[UNCERTAIN: Whether Brainstorm visualization filter settings are saved between software
sessions or reset to off at each startup. The tutorial warns that filters persist until
Brainstorm restarts, implying session-level but not cross-session persistence.] Users should
adopt a habit of checking the Filter tab state at the beginning of every review session.

**CTF compensation application:**
For CTF MEG data, Brainstorm applies CTF 3rd-order gradient compensation by default when the
.ds file contains the compensation tables. This compensation should be verified as active
before any source localization, because the forward model assumes the gradiometer configuration
used during the compensation. For EEG or SEEG data, this step is irrelevant.

**Montage editor and SEEG bipolar:**
The bipolar SEEG montage required for proper SEEG interpretation is created in the Montage
Editor (accessible via the Montage drop-down menu > Edit montages). Brainstorm can
semi-automatically generate bipolar montages from electrode contact naming conventions if
the contact names follow standard patterns (e.g., A1, A2, ... A16). Verifying that the
auto-generated bipolar pairs are correct before using the montage for review is mandatory
— a contact naming parsing error can silently create non-adjacent bipolar pairs that are
physiologically meaningless. [UNCERTAIN: Exact menu path for SEEG bipolar montage
auto-generation in current Brainstorm version — verify against current documentation.]

**Performance with long SEEG files:**
Brainstorm's lazy-loading architecture handles large files well for scrolling, but applying
visualization filters to long display windows (>30 s) with many channels (>150 SEEG contacts)
can be slow. For routine SEEG review, limiting the display window to 10-20 seconds and using
a fast-response filter order (lower order, wider transition bands) is practical.

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
Seizure localization and epilepsy surgery outcomes depend on comprehensive clinical evaluation
by qualified neurologists, neurosurgeons, and neurophysiologists — they cannot be determined
from signal processing output alone.
