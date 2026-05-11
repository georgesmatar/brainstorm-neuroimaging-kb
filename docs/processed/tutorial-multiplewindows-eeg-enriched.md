---
agent: eeg-seeg-expert
source_tutorial: multiplewindows
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 6 — Multiple Windows

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Signal Processing Context

Tutorial 6 is fundamentally a workflow and ergonomics tutorial, not a signal processing tutorial.
However, the choices it teaches — how to arrange multiple simultaneous views, how to assign
different montages to different windows, and how to enforce a shared amplitude axis — have direct
and non-trivial consequences for how signals are perceived, compared, and misinterpreted in
electrophysiological data review.

In EEG and SEEG practice, the spatial arrangement of the display is not a cosmetic choice.
A reviewer's ability to detect an interictal discharge, characterize its spatial propagation, or
compare ictal onset zones across two hemispheres depends critically on being able to see the
relevant channels at the right scale, at the right time, in the right montage — simultaneously.
The Brainstorm multiple-window framework is the interface through which these perceptual demands
are met. Expert commentary is therefore warranted on every step.

---

## Step-by-Step Expert Notes

### Step 1: Understand General Window Organization

**What is actually happening (signal perspective):**
Brainstorm reserves one screen region for its main control panel and allocates the remaining
desktop space to data figures. This is a deliberate design choice that mirrors the physical layout
of clinical EEG review stations, where a control strip occupies a narrow panel and the majority
of the screen area is devoted to signal traces. When Brainstorm is maximized, it absorbs the
space that data figures need, breaking the automatic tiling system.

**Common mistakes:**
Maximizing the Brainstorm window is the single most common setup error for new users. On
high-resolution monitors (4K or ultrawide), the effect is less disruptive because there is
sufficient residual space, but on standard 1080p laptops — which remain common in research
labs — maximizing the main window leaves figures stacking behind each other and creates the
false impression that figure operations have failed.

[EXPERT NOTE: In clinical EEG review, the analogous error is a reviewer collapsing the channel
list or reference panel to gain more trace area, then losing track of which channel group they
are viewing. Brainstorm's window model enforces a similar discipline: the control panel must
remain visible to orient the reviewer within the data hierarchy.]

**SEEG-specific notes:**
SEEG recordings routinely involve 100-200 channels organized into 10-20 electrodes, each with
8-18 contacts. A single scrolling window cannot meaningfully display this many channels
simultaneously. The multiple-window framework becomes essential: one window per electrode
shaft (or per hemisphere) is a common clinical-research practice. The Brainstorm desktop layout
must accommodate 4-8 simultaneous windows without overlap for this workflow to function.

**Epilepsy connection:**
Efficient screen organization directly affects seizure detection sensitivity. Multiple studies
on EEG reviewer performance [CITATION NEEDED: EEG reading performance and display parameters]
have shown that reviewers who can simultaneously see bilateral temporal, frontal, and central
channels detect more subtle ictal onset patterns than those who scroll through channels
sequentially. The window organization model enables this parallelism.

**Parameter tradeoffs:**
No numerical parameters here, but the tradeoff is resolution versus coverage: larger individual
windows give better waveform resolution but reduce the number of channels or modalities that
can be seen simultaneously.

---

### Step 2: Explore Automatic Figure Positioning Layouts

**What is actually happening (signal perspective):**
The four layout modes — Tiled, Weighted, Full area, None — determine how the available desktop
space is partitioned among open figures. This is entirely a display allocation algorithm with no
effect on the underlying signal data.

**Common mistakes:**
Using Full area layout during multi-channel SEEG review creates a sequential-viewing workflow
(one figure at a time, each filling the screen) rather than the parallel-comparison workflow
that SEEG interpretation demands. Full area is appropriate for single-modality review of long
recordings but is actively harmful for tasks requiring spatial propagation assessment.

Switching to None layout and then forgetting is a persistent source of confusion. The layout
persists across Brainstorm sessions [UNCERTAIN: whether layout preference survives application
restart across all Brainstorm versions], and a reviewer who left None active in a previous
session will encounter overlapping windows the next day.

**SEEG-specific notes:**
For SEEG, the Weighted layout is the most practical default: it assigns the most space to the
figure the reviewer last interacted with (the primary inspection window), while keeping
secondary windows (2D sensor cap, reference electrode trace, anatomical view) visible but
smaller. This matches the SEEG clinical workflow where the reviewer focuses on one shaft at a
time but needs spatial context from other views.

[EXPERT NOTE: The Tiled layout is directly analogous to the traditional paper EEG format where
all channels are displayed simultaneously in equal-height horizontal lanes. The cognitive
familiarity of this layout for trained electroencephalographers is a legitimate reason to prefer
it even when Weighted might be algorithmically optimal for screen real estate.]

**Epilepsy connection:**
For ictal onset localization in SEEG, the Tiled layout across multiple channel-group windows
allows the reviewer to track propagation in real time by watching which window first shows
high-frequency rhythmic discharge. This is the computerized equivalent of the classic "fan
spread" propagation pattern seen on paper SEEG tracings.

**Parameter tradeoffs:**
Tiled: equal space per figure — optimal when all views are equally important.
Weighted: proportional space — optimal when one primary view dominates the workflow.
Full area: maximum trace resolution — optimal for single-view detailed inspection.
None: manual control — optimal for irregular or specialized display arrangements.

---

### Step 3: Open Multiple Views of the Same Data

**What is actually happening (signal perspective):**
Right-clicking and selecting "Display time series" on the same raw file creates a second figure
object pointing to the same underlying data buffer. Both figures read from the same memory
representation; no data is duplicated. Each figure maintains its own display state: channel
selection, montage, amplitude scale, and time window center. The time cursor, however, is
synchronized across all figures for the same file [UNCERTAIN: whether time synchronization
applies across all figure types including 2D sensor cap in all Brainstorm versions].

This is the key insight: two windows, one dataset, independent montages, synchronized time axis.

**Common mistakes:**
Double-clicking when a figure already exists does not create a new view — it brings the existing
figure to the foreground. This is confusing because the visual result (a figure appearing on
screen) looks the same whether a new figure was created or an existing one was raised. The
reviewer must check the figure title bar or the figure count to confirm a new view was opened.

Clicking on the window title bar rather than inside the figure area when attempting to select
a specific figure for montage changes is a common secondary error. Many Brainstorm operations
apply to the "selected" (focused) figure, and clicking the title bar may not register the
correct selection in all window managers.

**SEEG-specific notes:**
The most clinically meaningful application of multiple views in SEEG is the simultaneous
display of referential (monopolar) and bipolar montages for the same electrode shaft. The
referential montage reveals absolute voltage at each contact and is useful for identifying
reference contamination (a contact near an active discharge can corrupt all referential
channels). The bipolar montage cancels the common reference and localizes signals to the
tissue between adjacent contacts, which is the standard for SEEG interpretation of ictal onset.

[EXPERT NOTE: The bipolar SEEG montage (contact N minus contact N+1 along the same shaft)
acts as a spatial high-pass filter along the electrode axis. A discharge that appears on all
contacts in the referential montage may cancel almost completely in the bipolar view if it
is far-field (e.g., a scalp muscle artifact), while a focal discharge involving only one or
two contacts will survive the subtraction with high amplitude. Seeing both views simultaneously
is therefore diagnostically essential for distinguishing local from distant sources.]

**Epilepsy connection:**
In epilepsy surgery workup, the question of ictal onset lateralization — left versus right
temporal lobe, for example — requires comparing bilateral montages simultaneously. Brainstorm's
ability to show, for instance, a left temporal group (contacts LA1-LA8) in one window and a
right temporal group (RA1-RA8) in a second window, both time-synchronized, directly supports
this lateralization task.

[RESEARCH AND EDUCATION ONLY — Ictal onset localization for surgical planning requires
expert interpretation by a qualified epileptologist and multidisciplinary surgical team.
Nothing in Brainstorm's visualization output constitutes a surgical recommendation.]

**Parameter tradeoffs:**
The number of simultaneously useful windows is limited by available screen real estate and
cognitive load. Beyond 4-6 simultaneous windows, the traces become too small to identify
individual waveforms. For SEEG with 150+ channels, a practical approach is 6-8 windows of
approximately 15-20 channels each, covering one electrode shaft or anatomical region per window.

---

### Step 4: Save and Restore User Setups

**What is actually happening (signal perspective):**
A user setup stores the configuration of which types of figures are open (time series, 2D cap,
spectrum, etc.), which channel groups or montages are assigned to each figure, and the spatial
arrangement of those figures on the desktop. It does not store the specific file being viewed;
the setup is applied to whatever file is currently selected, creating the same display
configuration for a new dataset.

**Common mistakes:**
The key limitation is that applying a user setup switches the layout mode to None, disabling
automatic arrangement. A reviewer who saves a setup while in Weighted layout will find that
after applying the setup the windows do not auto-rearrange if new figures are subsequently
opened. This is a source of confusion in collaborative labs where some users rely on automatic
layout and others use saved setups.

**SEEG-specific notes:**
[EXPERT NOTE: In clinical SEEG review centers, standardized display setups are not merely
a convenience — they are a quality control tool. When two reviewers examine the same recording
with the same montage arrangement and scale, their disagreements reflect genuine interpretive
differences rather than display artifacts. Brainstorm user setups support this inter-rater
standardization for research purposes.]

For SEEG, a well-designed user setup might include: one window per cerebral lobe (frontal,
temporal, parietal, occipital) with anatomically appropriate channel groups, a 2D cap or
3D depth electrode view for spatial context, and a reference electrode monitor window.
Saving this as a named setup (e.g., "SEEG_standard_review") allows any lab member to apply
the same configuration to any SEEG file in the protocol.

**Epilepsy connection:**
Standardized display setups are relevant to research reproducibility in epilepsy EEG studies.
If annotators of ictal and interictal events use different display configurations, their
annotations may be systematically biased toward the channel groups visible in their preferred
view. User setups help enforce annotation consistency across a study cohort.

**Parameter tradeoffs:**
The tradeoff is between standardization and flexibility. A saved setup that works optimally for
a 15-electrode SEEG recording will be suboptimal for a 6-electrode recording from a different
patient. Multiple named setups covering different recording configurations are therefore
preferable to a single universal setup in labs studying heterogeneous patient cohorts.

---

### Step 5: Apply Uniform Amplitude Scales

**What is actually happening (signal perspective):**
Each Brainstorm time-series figure independently auto-scales its y-axis to the range of the
signal it is displaying unless uniform scale is enforced. Auto-scaling maximizes the visible
detail in each individual window but makes direct amplitude comparison between windows
impossible — a 50 µV spike in one window and a 200 µV spike in another may appear identical
in height if their individual scales differ by a factor of four.

The uniform amplitude scale option forces all open figures displaying signals with the same
physical units (e.g., all EEG figures in µV, or all MEG figures in fT) to share the same y-axis
range. The scale is typically set by the figure with the largest amplitude range, causing smaller
signals to appear appropriately smaller in the shared scale context.

**Common mistakes:**
The most dangerous error is comparing figures with different signal units under uniform scale.
MEG signals are measured in femtotesla (fT), EEG in microvolts (µV), and SEEG in microvolts
but with a different dynamic range than scalp EEG. Enabling uniform scale across
heterogeneous modalities produces a meaningless shared axis and may make one modality appear
pathologically silent (near-zero amplitude relative to the other's scale) or pathologically
large.

[EXPERT NOTE: Typical amplitude ranges by modality for reference:
- Scalp EEG background: 20-100 µV; interictal spikes: 100-300 µV; ictal: up to 500-1000 µV
- SEEG depth contacts: background 50-200 µV; local spikes: 200-1000 µV; ictal: up to 2-5 mV
- MEG: background 100-500 fT; evoked responses: 50-200 fT
These ranges are approximate and vary significantly with electrode type, placement, and
pathology. [APPROX] [CITATION NEEDED: SEEG amplitude normative ranges]]

**SEEG-specific notes:**
Within SEEG (all channels in µV from depth electrodes), uniform amplitude scale is extremely
useful for propagation analysis: when ictal activity begins in one electrode shaft and spreads
to another, the reviewer can immediately see whether the spreading discharge is larger, smaller,
or equal in amplitude to the onset zone discharge. Amplitude attenuation with propagation
distance is an expected physiological pattern that uniform scaling makes directly visible.

**Epilepsy connection:**
Amplitude comparisons are relevant in several epilepsy research contexts:
1. Pre- vs. post-medication comparison: assessing whether antiseizure drug titration reduces
   spike amplitude (which may correlate with reduced epileptogenicity, though this relationship
   is not firmly established) [CITATION NEEDED: spike amplitude as biomarker of epileptogenicity].
2. Pre- vs. post-surgical comparison: assessing residual epileptiform activity after resection.
3. Inter-hemispheric comparison: detecting asymmetric suppression that may indicate structural
   abnormality.

[RESEARCH AND EDUCATION ONLY — Amplitude comparisons in the above contexts are research
observations and do not constitute clinical diagnoses or surgical outcome predictions.]

**Parameter tradeoffs:**
Uniform scale reduces visible detail in the lower-amplitude figures. For recordings with
high-amplitude ictal segments open simultaneously with low-amplitude interictal background
segments, the ictal scale will compress the interictal background into a nearly flat line,
masking subtle interictal features. The solution is to use uniform scale selectively — enable
it only when direct amplitude comparison is the explicit goal, and disable it for general
waveform inspection.

---

### Step 6: Troubleshoot Graphic Bugs

**What is actually happening (signal perspective):**
OpenGL is the graphics pipeline that MATLAB uses to render 2D and 3D figures. Hardware OpenGL
delegates rendering to the GPU and its driver. When the GPU driver has bugs (common with
integrated Intel GPUs on laptops, and with some NVIDIA driver versions), the rendered output
may show incorrect colors, missing trace segments, aliased lines, or flickering. These are
rendering artifacts — the underlying signal data is unchanged.

**Common mistakes:**
The critical error is attributing a rendering artifact to a signal quality problem. A
hardware-accelerated OpenGL bug may cause a channel trace to appear clipped, flat, or
duplicated in a way that resembles an electrode pop, a dead channel, or a saturation artifact.
A reviewer who acts on this false appearance — marking a channel as bad, excluding a segment,
or flagging an apparent abnormality — introduces an error into the analysis pipeline that
propagates through all downstream steps.

[EXPERT NOTE: The correct protocol when encountering an apparent signal abnormality that seems
too geometrically regular or spatially inconsistent (e.g., only visible in one window but not
others showing the same data) is to first disable hardware OpenGL and re-examine the data before
concluding that the data contains an artifact. Software OpenGL rendering is slower but faithful
to the underlying data matrix.]

**SEEG-specific notes:**
SEEG recordings with high channel counts (100-200 channels) place more rendering demand on
the graphics pipeline than typical 64-channel EEG. Graphics bugs are therefore more likely to
manifest in SEEG review sessions on hardware with marginal GPU capabilities. Institutions
acquiring SEEG data for research purposes should consider dedicated workstations with validated
GPU configurations [UNCERTAIN: whether Brainstorm publishes a validated GPU hardware list].

**Epilepsy connection:**
Indirect but not trivial. In research contexts where spike detection or seizure annotation is
performed visually using Brainstorm, rendering artifacts that are mistaken for signal events
introduce false positives into the annotation database. Depending on the downstream analysis
(connectivity, source imaging, machine learning classification), this contamination can
meaningfully bias results.

**Parameter tradeoffs:**
Software OpenGL mode eliminates GPU driver bugs but slows rendering. On high-channel-count
SEEG files, software rendering may make real-time scrolling sluggish. The practical compromise
is to use hardware OpenGL by default, switch to software when a rendering anomaly is suspected,
and if the anomaly disappears in software mode, treat it as a rendering artifact rather than
a signal feature.

---

## Key Signal Processing Concepts Introduced

**Montage (display montage):** A montage is a re-referencing and channel-grouping scheme
applied at the display level without modifying the stored data. In EEG, common montages
include the longitudinal bipolar ("double banana"), transverse bipolar, common average
reference, and linked mastoids. In SEEG, the standard clinical display montage is bipolar
(contact N minus contact N+1 within the same shaft), which localizes signals to the tissue
between adjacent contacts and rejects far-field contamination. Brainstorm montages in
Tutorial 6 are applied per-figure, meaning different windows can display the same raw data
under different montages simultaneously — a powerful feature for ictal onset localization.

**Uniform amplitude scale:** A display constraint that forces all figures sharing the same
signal units to use the same y-axis range. Enables valid amplitude comparison across windows
but sacrifices per-window detail when amplitude ranges differ substantially. Must not be
applied across modalities with different physical units.

**Time synchronization across figures:** When multiple Brainstorm figures display the same
raw file, the time cursor position is linked: scrolling one window advances all windows to
the same time point. This is the electrophysiological equivalent of a synchronized multi-track
recording display and is essential for propagation analysis, where the reviewer needs to see
the exact time of discharge onset in each channel group simultaneously.

[EXPERT NOTE: Time synchronization is a feature that distinguishes true multi-window review
from simply opening multiple independent copies of a viewer. In clinical SEEG systems
(e.g., Micromed SystemPLUS, Natus Xltek), synchronized scrolling across montage panels is
a standard feature. Brainstorm replicates this capability within a research software framework.]

**User setup (display configuration):** A stored snapshot of the types of figures open, their
montage assignments, and their spatial arrangement on the desktop. In EEG/SEEG research, user
setups serve as standardization tools that enforce inter-reviewer consistency in display
conditions, supporting reproducible annotation and analysis.

---

## Pitfalls Specific to Epilepsy Datasets

- **Referential montage contamination in SEEG:** When reviewing SEEG in a referential montage
  (all contacts referenced to a common electrode), an active ictal contact in the reference
  will inject the discharge into every channel simultaneously, creating a global spike pattern
  that mimics diffuse onset. Always verify referential findings with a bipolar montage in a
  second window before concluding on ictal onset zone.

- **Scale mismatch between interictal and ictal windows:** Opening a pre-seizure baseline
  window and an ictal window simultaneously with uniform amplitude scale will compress the
  baseline traces to near-zero visibility. For epilepsy data with large ictal amplitude,
  uniform scale should be used selectively and only for the comparison of interest.

- **Montage-dependent spike visibility:** An interictal spike that is clearly visible in a
  bipolar temporal chain montage may be nearly invisible in a common-average montage if the
  spike is widespread and the average is contaminated by the spike itself. Reviewing spike
  rate from a single montage will systematically undercount events whose topographies cancel
  in that reference scheme. Multiple simultaneous montage views reduce this bias.

- **False channels from rendering bugs mistaken for real spikes:** As noted in Step 6, hardware
  OpenGL artifacts can produce sharp transients that resemble epileptiform spikes. Before
  annotating an event, confirm it is visible in software OpenGL mode or in raw numerical data.

- **Cognitive overload from too many simultaneous windows:** More windows is not always better.
  Beyond 6-8 windows on a standard monitor, individual traces become too small to resolve
  spike morphology. Reviewers may miss subtle events in densely packed small windows.
  [EXPERT NOTE: The optimal channel density for human spike detection has been studied in the
  context of paper EEG (traditionally 10-12 channels per page width) but has not been formally
  validated for digital multi-window display paradigms. [CITATION NEEDED]]

- **User setup rigidity in heterogeneous cohorts:** A saved user setup optimized for one
  electrode implantation scheme will display incorrect channel groups for a patient with a
  different implantation. In multi-patient research studies, setups should be named by
  implantation type and verified before applying to each new subject.

- **Overlooking the 2D sensor cap when available:** For scalp EEG, opening a 2D sensor cap
  alongside the time-series window provides immediate topographic context for each event.
  Reviewers who use time-series-only layouts may correctly identify that a spike is present
  but fail to characterize its topography — information that is relevant for source
  lateralization and localization.

---

## Expert Notes on Brainstorm Implementation

**Right-click versus double-click for second window creation:** Brainstorm's distinction
between double-click (focus existing) and right-click (create new) is consistent with the
broader Brainstorm UI philosophy where double-click applies the default action to existing
objects. New users coming from file-browser paradigms (where double-click opens a new
instance) are routinely surprised by this behavior. The right-click menu for raw files offers
channel-type-specific display options (MEG, EEG, EOG, ECG, etc.) which also serve as filters
— opening "MEG > Display time series" shows only MEG channels, while "EOG > Display time
series" shows only eye channels, enabling rapid separation of physiological artifact monitors
from neural signal channels.

**CTF dataset in the tutorial:** The tutorial uses a CTF (.ds) MEG dataset, which means the
channel count is high (typically 275 channels in full CTF MEG systems) and the signal types
include MEG gradiometers and reference channels. The multiple-window framework for MEG data
follows the same principles as for EEG/SEEG but the 2D sensor cap view is particularly
informative for MEG because MEG topographies have a characteristic dipolar spatial pattern
that immediately identifies the source orientation. [UNCERTAIN: exact channel count of the
specific CTF dataset used in this tutorial — the tutorial text does not explicitly state this.]

**Synchronization scope:** [UNCERTAIN: whether Brainstorm's time cursor synchronization extends
across figures for different files (e.g., a pre-ictal recording and an ictal recording from
the same patient opened as separate raw files), or only across figures for the same raw file.
The tutorial text implies synchronization is per-file. This distinction matters for research
workflows comparing recordings from different sessions.]

**OpenGL and SEEG channel count:** Brainstorm's rendering performance with SEEG datasets
(100-200 channels) may vary substantially between hardware OpenGL and software OpenGL modes.
Researchers performing SEEG analysis should benchmark rendering speed in both modes on their
specific hardware before adopting a default. The compiled Brainstorm version (not requiring
a MATLAB license) may offer better rendering performance in some configurations because it
uses a pre-optimized MATLAB runtime. [UNCERTAIN: whether compiled Brainstorm rendering
performance differs from MATLAB-based Brainstorm on identical hardware.]

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All references to ictal onset, epileptogenic zone, or surgical planning are in a
research and education context exclusively.
