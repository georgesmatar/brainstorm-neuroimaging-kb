---
agent: eeg-seeg-expert
source_tutorial: explorerecordings
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 17 — Visual Exploration of Brainstorm Recordings

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Signal Processing Context

Tutorial 17 is fundamentally about data quality assessment and signal interpretation through
visual inspection. From an EEG/SEEG signal processing perspective, this is not a trivial
cosmetic step — it is the single most important quality gate in any preprocessing pipeline.
The experienced neurophysiologist's eye trained on topographic maps, 2D layout views, and
raw waveform morphology catches artifacts, misidentifies channels, and finds unexpected
signal patterns that automated pipelines miss entirely.

The tutorial operates on averaged EEG/MEG recordings, meaning the data has already passed
through epoching and trial averaging (Tutorials 15-16). At this stage, the signal processing
challenges shift from artifact removal to:

1. Verifying that averaging produced a physiologically plausible result with correct polarity,
   latency, and spatial distribution.
2. Detecting residual artifacts that survived averaging (e.g., alpha-band contamination in
   the baseline, muscle artifact bursts that were not properly rejected before averaging).
3. Characterizing the spatial and temporal signature of neural responses or epileptiform
   events for downstream source localization.

The tools covered here — topographic maps, 2D layout, time selection — form the visual
inspection toolkit every researcher must master before trusting any quantitative result.

---

## Step-by-Step Expert Notes

### Step 1: Display 2D/3D Sensor Topography

**What is actually happening (signal perspective):**
A topographic map is a spatial interpolation of scalar voltage or magnetic field values
measured at discrete sensor positions onto a continuous surface representation. For EEG,
these are electric potential differences (in microvolts) referenced to whatever common
reference scheme was applied upstream. For MEG, these are magnetic field components (in
femtotesla) or field gradients (fT/cm for planar gradiometers).

The interpolation between sensors is not trivial. Brainstorm uses a surface mesh and fits
a smooth function (typically a spherical spline or similar basis) to the observed sensor
values. The resulting map is only as trustworthy as the underlying sensor distribution —
sparse arrays (e.g., 19-channel clinical EEG) produce heavily interpolated maps where large
regions are inferred from few observations. High-density arrays (64, 128, 256+ channels)
produce more spatially faithful representations.

[EXPERT NOTE: The classic dipole field pattern on a topographic map — one maximum, one
minimum, separated by a zero-crossing isofield line — is the visual signature of a single
equivalent current dipole. Deviation from this pattern indicates either multiple simultaneously
active sources, significant noise, or a reference artifact. Learning to recognize the
canonical dipole pattern is a core EEG/MEG reading skill.]

**Common mistakes:**
The 2D disc projection flattens the spherical sensor array onto a plane using a polar
projection. This introduces substantial geometric distortion for sensors far from the vertex
(the projection center), particularly temporal and occipital sensors. Fronto-temporal
electrode distances appear compressed. The 2D sensor cap mode avoids this by preserving the
3D geometry folded into 2D. The 3D sensor cap is always the most geometrically faithful
representation and should be the primary display for publications.

Colormap scaling is the other major pitfall. If the colormap range is set automatically to
the peak values in the file, a single high-amplitude artifact can compress the entire
meaningful signal into a narrow band of similar colors. Always inspect the colormap range
relative to the expected physiological amplitudes (EEG: tens of microvolts; MEG: hundreds of
femtotesla for magnetometers).

**SEEG-specific notes:**
Sensor topography is not directly applicable to SEEG depth electrodes because SEEG contacts
sample local field potentials from deep brain structures, not a scalp surface. Attempting a
scalp-like topographic display of SEEG data is not clinically meaningful. SEEG visualization
in Brainstorm uses 3D electrode trajectory displays overlaid on MRI anatomy, not scalp
topography. This step is most relevant for scalp EEG and MEG in this tutorial's context.

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.]
For interictal epileptiform discharge (IED) analysis, the topographic map at the moment of
the IED peak reveals the scalp field distribution of the spike generator. A focal spike in
the left temporal region will produce a characteristic negative maximum over left temporal
electrodes (for EEG, using standard references) with a corresponding contralateral positive
field. This scalp distribution guides the hypothesis for source localization.

Critically, the topographic field at different time points within a spike (rising phase, peak,
falling phase, slow wave) often shows different distributions, reflecting either propagation
of activity or multiple overlapping generators. Examining the topography at multiple latencies
is more informative than looking only at the peak.

**Parameter tradeoffs:**
Contour lines (range 0-20): zero contour lines is cleaner for presentations; 5-10 contour
lines aid precise localization of maxima and minima. Contour lines drawn through the zero
crossing identify the approximate boundary between positive and negative field regions, which
is a useful reference for dipole orientation assessment.

---

### Step 2: Use Magnetic Interpolation

**What is actually happening (signal perspective):**
This step is specific to MEG and represents a particularly elegant signal processing approach.
MEG Elekta-Neuromag systems combine two sensor types at each location: one magnetometer
(measuring the field component perpendicular to the helmet surface) and two planar gradiometers
(measuring the spatial gradient of the field along two perpendicular directions). These three
sensor types have fundamentally different spatial sensitivities: magnetometers are sensitive to
deep sources but pick up more environmental noise, while gradiometers preferentially detect
superficial cortical sources and reject far-field noise.

Displaying magnetometers and gradiometers in the same topographic map requires combining
apples and oranges (different units, different spatial weighting functions). The magnetic
interpolation approach sidesteps this by: (1) using the recorded data from all sensor types
to estimate underlying neural currents (inverse step) and then (2) re-projecting what an
idealized grid of pure magnetometers at high density would have recorded (forward step). The
result is a single, interpretable magnetic field map that combines information from all sensor
types.

[EXPERT NOTE: This approach is mathematically equivalent to using the signal subspace from
the recorded sensor array to reconstruct the field at arbitrary virtual sensor locations. It
is related to the concept of "virtual sensors" or "virtual channels" used in beamformer
source analysis. The interpolated map is not a raw recording — it is a model-derived
reconstruction, and its validity depends on the accuracy of the head model and the quality
of the data used in the inverse step.]

**Common mistakes:**
The most critical mistake is treating the interpolated field as if it were raw recorded data.
If a channel is bad and has been removed or zeroed, the inverse step can partially compensate,
but artifacts on remaining channels will be amplified in unexpected ways. Inspect raw channel
data for bad channels and mark them before relying on magnetic interpolation for interpretation.

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.]
For MEG-based spike mapping in the pre-surgical epilepsy workup (research context), the
magnetic interpolation provides a cleaner field map that is closer to the true electromagnetic
field distribution. The field extrema locations on the interpolated map can be used as
initial estimates for equivalent current dipole fitting, which is a standard technique in
MEG spike analysis. However, all such analyses remain investigational tools and do not
directly determine surgical targets.

[UNCERTAIN: system-specific magnetic interpolation behavior on non-Neuromag systems — as
flagged in the source concepts]

---

### Step 3: Use 2D Layout View

**What is actually happening (signal perspective):**
The 2D layout is the closest analog to the traditional paper EEG recording strip that
neurophysiologists have used for decades, except that the traces are arranged spatially rather
than in sequential rows. Each mini-trace shows the full time series for one sensor at a
spatial position corresponding to that sensor's location on the scalp (or a stylized 2D
projection thereof).

This view reveals two kinds of information simultaneously: temporal waveform morphology
(what the signal looks like over time at each sensor) and spatial distribution (which sensors
show the same or different waveforms). A skilled reader can estimate the propagation velocity
of a signal across the scalp by noting timing differences in waveform peaks across spatially
adjacent sensors.

[EXPERT NOTE: In standard 10-20 system scalp EEG with 19-64 channels, the 2D layout is the
workhorse display for interictal spike reading. Experienced readers recognize characteristic
spike morphologies by their combination of amplitude envelope, sharpness, duration (spikes
proper are 70-200 ms; sharp waves are 200-1000 ms), and polarity at spatially coherent
electrode groups. This gestalt reading is difficult to automate reliably, which is why human
expert inspection remains essential in any EEG preprocessing pipeline.]

**Common mistakes:**
Overlapping traces is the primary usability failure with dense arrays. With 256 channels on a
standard screen resolution, individual traces are unreadable. The solution is either to zoom
into a spatial sub-region (focusing on the area of interest), or to use channel clusters
(Tutorial 19) to display only a selected subset. Do not attempt to interpret 256-channel 2D
layouts at default zoom — the visual information is effectively destroyed.

The zero line (horizontal gray line in each mini-trace) is critical for polarity assessment.
A deflection above the zero line is positive; below is negative. Polarity reversal across
adjacent electrodes is the hallmark of a dipolar source passing through the region between
those electrodes. If zero lines are not visible or the gain is set incorrectly, polarity
reversal cannot be identified.

**SEEG-specific notes:**
For SEEG, the 2D layout concept does not map cleanly onto a scalp topography because depth
electrodes are arranged in 3D space along implanted trajectories, not on a surface. SEEG
visualization more naturally uses a "per-trajectory" display where each shaft of electrodes
(with its 5-18 contacts) is displayed as a sequential column, allowing the reader to see
activity propagation along the shaft depth. Brainstorm's standard 2D layout is better suited
for scalp EEG/MEG; SEEG typically requires custom montage setups. [EXPERT NOTE: When using
Brainstorm with SEEG data, a bipolar montage display (contact N minus contact N+1 along each
shaft) is strongly preferred over a referential display, as it localizes signal to the tissue
between adjacent contacts and removes common-mode noise.]

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.]
The 2D layout is the primary tool for visual identification of interictal epileptiform
discharges in averaged data. When examining spike-triggered averages, the 2D layout
simultaneously reveals the spike morphology at the putative focus (sharp, high-amplitude
deflection) and the propagation pattern at more distant electrodes (lower amplitude, later
peak, often reversed polarity). The spatial coherence of the response across the array
provides immediate evidence about whether the activity is focal or generalized.

**Parameter tradeoffs:**
Zoom level (Ctrl+mouse wheel) controls both temporal and amplitude axes simultaneously in
the default configuration. Zooming in on time reveals fine waveform structure (sharp rising
phases, notches, polyspikes) but compresses the spatial overview. Zooming on amplitude
(Shift+mouse wheel) prevents clipping of large deflections without changing the time axis.
Using both zoom controls independently is essential for careful spike characterization.

---

### Step 4: Time Selection and Export

**What is actually happening (signal perspective):**
Time selection is a windowing operation. When the user drags to select a window and chooses
"Average time," Brainstorm computes the mean of the amplitude values across all time samples
within the window, producing a single scalar value per channel. This is equivalent to computing
a mean reference potential (for EEG) or mean field (for MEG) integrated over the selected
interval.

When "Export to database" is used, the selected segment is saved as a new recording file that
can be used for subsequent analysis steps. This is conceptually similar to epoching (Tutorial
15), but performed interactively on an already-processed file rather than on continuous raw
data.

**Common mistakes:**
Averaging over long windows that span multiple signal components (e.g., selecting 0-500 ms
and averaging, when the data contains both an N100 and a P300) destroys the component
structure — the result is a spatial map reflecting the weighted mixture of all components
within the window, which is rarely interpretable. For component-specific analysis, select
narrow windows centered on the peak of each component (typically ±20-30 ms around the peak).

For epilepsy applications, selecting and averaging a window that includes both the spike and
the following slow wave will mix two physiologically distinct events that reflect different
mechanisms (rapid discharge vs. cortical inhibition/depression).

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.]
For quantitative analysis of interictal spike topography, extracting the peak latency window
(a 10-20 ms window centered on the spike peak) and exporting it to the database creates a
spatial snapshot file that can be directly used for equivalent current dipole fitting or for
seeding source estimation. This workflow — spike-triggered averaging followed by peak window
extraction — is a standard first step in MEG/EEG spike dipole analysis in the pre-surgical
epilepsy workup (research context only).

---

### Step 5: Capture Snapshots and Create Movies

**What is actually happening (signal perspective):**
From a signal processing perspective this step is documentation infrastructure, but the
choice of what to capture and at what temporal resolution encodes decisions about what the
researcher considers scientifically meaningful.

Contact sheets (multiple time frames in one image) are particularly valuable for documenting
the temporal evolution of a topographic field across the duration of a neural event. A contact
sheet covering the rising phase, peak, and falling phase of an ERP component or interictal
spike provides a visual proof that the spatial field evolved coherently, which supports the
interpretation of a single dominant source rather than a superposition of independent sources.

Time-evolution movies serve the same function dynamically and are increasingly expected in
supplementary materials for publications involving spatial-temporal neural dynamics.

**Common mistakes:**
The most common mistake for epilepsy data is creating movies or contact sheets at a time
resolution that does not adequately sample rapid events. A spike with a 10 ms rise time will
be entirely missed if the contact sheet samples every 50 ms. Match the sampling interval in
the contact sheet to the temporal scale of the events of interest: for spikes, use 2-5 ms
steps; for slow waves, 20-50 ms steps may be appropriate.

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.]
Contact sheets from spike-triggered averages showing the evolving topography from spike onset
through the slow wave are standard figures in MEG epilepsy research publications. They provide
a visual summary of the spatial-temporal dynamics of the epileptiform event that supports
source analysis results.

---

### Step 6: Edit Figures with MATLAB Tools

**What is actually happening (signal perspective):**
This step has no signal processing content — it is a figure rendering customization step.
However, figure presentation quality directly affects how scientific results are interpreted
by reviewers and readers.

**Common mistakes:**
The critical failure mode is attempting Brainstorm-specific interactions (clicking to advance
the time cursor, right-clicking for context menus, dragging time selections) while MATLAB's
"Edit plot" mode is active. In Edit plot mode, MATLAB intercepts all mouse events for its
own property editor, and Brainstorm callbacks are disabled. The figure appears responsive
but produces unexpected behavior — clicking may move axis labels rather than advancing
the time point.

**Expert note on figure quality for EEG publications:**
[EXPERT NOTE: For EEG/MEG topographic figures submitted to peer-reviewed journals, the
following are commonly expected: (1) colorbar with explicit units (microvolts for EEG,
femtotesla for MEG magnetometers, fT/cm for gradiometers); (2) sensor position markers
visible; (3) scale bar or amplitude reference; (4) time point labeled in the figure caption
or on the map itself. These elements are not automatically present in Brainstorm default
figures and require either the MATLAB editing step described here or post-processing in
vector graphics software.]

---

## Key Signal Processing Concepts Introduced

**Sensor topography** — A spatial representation of EEG or MEG amplitude values interpolated
across a continuous surface from discrete sensor measurements. The interpolation method
determines how faithfully the map represents the true electromagnetic field distribution
between sensors. For EEG, values are electric potentials relative to the applied reference;
the map therefore reflects the choice of reference scheme as much as it reflects neural
activity. A common average reference produces a map where the mean across all electrodes is
zero, which physically implies that the net charge is zero — a reasonable approximation when
the reference electrodes are uniformly distributed. A linked-mastoid reference produces
systematically different topographies, with all activity appearing relative to the assumed-
neutral mastoid pair.

**2D Layout** — A combined spatial-temporal display in which each sensor's time series is
rendered as a mini-trace positioned at the sensor's spatial location. This view inherits all
the properties of the underlying reference scheme and filtering that were applied upstream.
It is the EEG neurophysiologist's primary reading view and should be used for quality
inspection of any averaged dataset before proceeding to source analysis.

**Magnetic interpolation** — A Brainstorm method specific to MEG that uses the forward and
inverse electromagnetic problems to reconstruct what a high-density array of virtual
magnetometers would have recorded, given the actual multi-type sensor array recording.
This produces a unified, smooth magnetic field map that combines information from
magnetometers and planar gradiometers without requiring the user to manually combine them.
The validity of the result depends on the head model used in the inverse step and is subject
to the assumptions of that model.

**Contact sheet** — A composite figure containing topographic maps (or other figure types)
sampled at multiple time points, arranged as a grid of panels. For EEG/MEG, the most useful
contact sheets cover the temporal evolution of a neural event from pre-stimulus baseline
through all major components, enabling rapid visual assessment of spatial-temporal dynamics.

**SSP projector** — A Signal Space Projection operator computed from a topographic pattern
(e.g., an artifact or neural component identified from a topographic map) that can be saved
and applied to remove that pattern from recordings. In the context of Tutorial 17, a SSP
projector can be saved directly from a topographic map display. This workflow allows
manual identification of artifact topographies that were not captured by automated methods
in Tutorials 12-13. Note that SSP operates by projecting out an entire spatial dimension
from the data — any neural signal with a topography similar to the removed pattern will
also be attenuated. In epilepsy data, spike topographies must not be mistakenly removed
as artifacts via SSP.

---

## Pitfalls Specific to Epilepsy Datasets

- **Spike peak amplitude can saturate the colormap.** Interictal spikes can reach 200-500
  microvolts in scalp EEG, far exceeding typical evoked response amplitudes (5-20 uV). If
  the colormap is auto-scaled to the spike peak, the evoked response components in the same
  figure will be invisible. Use fixed colormap ranges appropriate to each event type.

- **The topographic map at the spike peak may not reflect the generator.** The peak amplitude
  occurs during the period of maximum source activity, but the precise location of the field
  extremum can be shifted from the true generator by contributions from the reference
  electrode, superimposed background activity, and volume conduction effects. Examining
  topographies at the rising slope (10-30% of peak amplitude on the ascending phase) often
  provides a cleaner dipolar pattern that is more representative of the primary generator.

- **Polarity conventions differ between EEG and SEEG.** In scalp EEG, the convention is
  negative-up (a negative deflection plots above the zero line in most display systems,
  though Brainstorm may use positive-up — verify the convention in use). In SEEG with
  bipolar montage, polarity interpretation depends on the orientation of the contact pair
  relative to the discharge generator. Do not assume the same polarity conventions apply
  across modalities without verifying the specific display settings.

- **Residual artifacts in averaged data are harder to recognize.** After averaging, random
  noise is reduced by the square root of the number of trials, but systematic artifacts
  (those time-locked to the trigger) are not attenuated. Muscle artifact time-locked to
  stimulus onset, blink artifact associated with anticipatory responses, and stimulus
  artifact from electrical stimulation (relevant in evoked potential studies) all survive
  averaging and can masquerade as neural responses in topographic displays.

- **SSP projector creation from epileptiform topography is dangerous.** Tutorial 17 includes
  a menu option to save a topographic map as an SSP projector. If this is accidentally
  applied to a spike topography rather than an artifact topography, the genuine epileptiform
  signal will be removed from the data. Never create SSP projectors from maps that were
  generated at a spike peak time point unless the specific goal is to study residual activity
  after removing the primary spike component.

- **2D disc distortion affects temporal lobe channels.** For temporal lobe epilepsy — the
  most common form of drug-resistant focal epilepsy — the electrodes of greatest clinical
  interest (F7/F8, T3/T4, T5/T6 in 10-20 notation, or their 10-10 equivalents) are precisely
  those most distorted by the 2D disc projection. Always use the 3D sensor cap or 2D sensor
  cap projection for temporal lobe data.
  [RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.]

- **Contact sheet temporal sampling must match the event timescale.** Spikes have rise
  times of 5-20 ms; slow waves unfold over 200-800 ms. A single contact sheet temporal
  spacing cannot faithfully represent both. Create separate contact sheets for the spike
  phase and the slow wave phase, using appropriate sampling intervals for each.

---

## Expert Notes on Brainstorm Implementation

**Colormap and reference interaction:** The topographic maps in Brainstorm display values
relative to the reference applied during preprocessing. Changing the reference scheme
(e.g., via the "Re-reference" function) will change the topographic map even if no new neural
data is added. This is not a bug — it reflects the physical fact that EEG measures potential
differences, not absolute potentials. When comparing topographic maps across studies or
conditions, always verify that the same reference scheme was applied to all datasets.

**Keyboard shortcut workflow for data quality assessment:** The shortcuts Ctrl+T (2D sensor
cap), Ctrl+R (time series), Ctrl+S (sources), and the arrow keys for time navigation support
an efficient quality-checking workflow. A recommended protocol: (1) open in 2D layout (Ctrl+T)
and scroll through the time series for obvious artifacts; (2) advance to the peak of the
response or event and view the 3D topographic map; (3) add 5-10 contour lines to identify
field extrema; (4) verify polarity is consistent with expected generator location; (5) extract
a contact sheet spanning the full event duration for documentation.

**Bad channel marking during exploration:** The Delete key marks selected sensors as bad
directly from the topographic display. If a sensor shows a topographic value that is clearly
anomalous (isolated hot spot with no neighboring support, inverted polarity compared to
surrounding cluster), it should be marked bad and the topography recalculated. Brainstorm
interpolates bad channels for display purposes but excludes them from quantitative analysis
steps, which is the correct behavior.

**OpenGL rendering and topography quality:** The note about OpenGL fallback in File > Edit
preferences is relevant for systems with limited GPU support. OpenGL acceleration affects
the smoothness of 3D sensor cap rendering and movie creation. On systems where OpenGL
fails, the software rendering fallback produces correct results but may be substantially
slower for time-evolution movies on dense arrays.

**Magnetic interpolation is MEG-only:** There is no equivalent for scalp EEG in Brainstorm's
Tutorial 17 workflow. EEG topography uses direct spatial interpolation of the electrode
values. For SEEG, topographic display in the traditional sense is not applicable; 3D electrode
contact displays on MRI are used instead.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All claims about epilepsy surgery, drug resistance, and pre-surgical planning in this
document are for research and education purposes only and must not be used for clinical
decision-making.
