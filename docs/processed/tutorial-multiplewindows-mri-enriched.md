---
agent: mri-dti-expert
source_tutorial: multiplewindows
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 6 — Multiple Windows

## Structural Neuroimaging Context

Tutorial 6 focuses on the Brainstorm user interface for managing multiple simultaneously open
figure windows. From a pure MRI/structural standpoint this is predominantly a software workflow
tutorial rather than an imaging physics tutorial. However, the multi-window paradigm is
foundational to how a structural neuroimager actually uses Brainstorm in practice: nearly every
meaningful analysis session involves at least one anatomical MRI view open alongside one or more
signal-based windows. The ability to organize, synchronize, and compare those views without
confusion directly determines whether electrode-anatomy correspondence, source localization
overlays, and tractography result overlays are read correctly.

The concepts introduced here — layout modes, user setups, uniform amplitude scaling, and
rendering troubleshooting — carry concrete consequences for MRI-heavy workflows such as:

- Reviewing SEEG contact positions overlaid on a T1w MRI while simultaneously reading the raw
  intracranial LFP signal.
- Inspecting a source reconstruction result (e.g., a distributed MNE solution projected onto
  the cortical surface) next to the raw sensor time series that generated it.
- Comparing diffusion-derived tractography overlays from two hemispheres side by side.
- Navigating a 3D MRI volume slice viewer in synchrony with a time-frequency spectrogram.

[EXPERT NOTE: Brainstorm's multi-window system treats MRI viewers, surface renderings,
tractography displays, and signal figures as coordinate members of the same session. This
means the layout principles in Tutorial 6 apply equally whether the "figure" is a butterfly
EEG plot or a 3D cortical surface with a source activity map overlaid on it.]

---

## Step-by-Step Expert Notes

### Step 1: Understand General Window Organization

**Neuroimaging perspective:**
In structural neuroimaging sessions the typical screen setup places the Brainstorm control panel
on one side and populates the remaining space with a combination of anatomical viewers and signal
viewers. A common configuration during SEEG analysis includes: (1) a 3D MRI orthogonal viewer
showing the T1w volume with electrode contact positions, (2) a cortical surface rendering with
source activity, and (3) one or two time-series panels showing raw or filtered iEEG traces. All
three are live Brainstorm figure windows subject to the same layout management rules described
here.

Understanding that maximizing the Brainstorm panel disrupts automatic figure placement matters
precisely because anatomical 3D viewers benefit from larger screen real estate — they are
typically assigned proportionally more space by the Weighted layout (see Step 2). Disrupting
the layout forces the user to manually resize every anatomy window, which is time-consuming
when working with multiple MRI orientations.

**Common mistakes:**
Maximizing the Brainstorm window is especially disruptive when a 3D surface viewer is open:
the viewer either disappears behind the Brainstorm panel or collapses to an unusable size, and
users may incorrectly assume the source reconstruction has failed.

**CT/MRI-specific considerations:**
[UNCERTAIN: Tutorial 6 does not describe MRI-specific figure types in its examples; it uses MEG
and EOG as the demonstration modalities. The general layout system is stated to apply to all
figure types, but behavior of 3D anatomical viewers under each layout mode is not explicitly
documented in this tutorial.]

Orthogonal slice viewers for T1w/CT volumes are distinct figure objects in Brainstorm from
surface renderings. Both compete for desktop space in the same automatic layout pool, so
opening both simultaneously under Tiled layout gives each equal space regardless of content
complexity — which is rarely optimal for anatomy work where the 3D viewer benefits from
more pixels.

**Epilepsy structural imaging connection:**
In a presurgical SEEG workup the analyst typically needs to keep an MRI anatomy window open
at all times to verify that electrode contacts being reviewed in the signal window are correctly
localized to their expected gyral/sulcal positions. Accidental closure of the anatomy window
(through misuse of "Close all figures") or obscuring it with a maximized Brainstorm panel
represents a real source of localization confusion.

---

### Step 2: Explore Automatic Figure Positioning Layouts

**Neuroimaging perspective:**
The four layout modes have meaningfully different utility depending on whether MRI/anatomical
figures are included in the session:

- **Tiled layout:** Assigns equal screen area to every open figure. Appropriate when comparing
  two structural MRI volumes of equal importance (e.g., a pre-operative T1w and a post-operative
  T1w for surgical cavity localization, or two subjects' cortical surfaces in a group comparison).
  [EXPERT NOTE: Equal allocation is suboptimal for a mixed session containing both a large
  tractography 3D viewer and a compact time-series panel, because the tractography viewer
  needs far more pixels to render white matter pathways legibly.]

- **Weighted layout:** Assigns proportionally more space to figures containing more rendering
  complexity. This is the most practical layout for combined MRI-signal sessions because the
  3D cortical surface or MRI volume viewer naturally receives a larger window, while a simple
  scalp topography map or EOG trace receives a smaller allocation. This matches the cognitive
  workflow: the analyst spends more time in the anatomy window and needs it to be large enough
  to identify specific gyri, sulci, and contact positions.

- **Full area layout:** Each new figure expands to fill all available space, effectively hiding
  all previously open figures. This is useful during the MRI import and quality-check stage
  (FreeSurfer surface import in Tutorial 2/3) when you want to inspect a single anatomical
  surface without distraction, but it is counterproductive for simultaneous MRI-signal review.

- **None layout:** Manual placement. This is appropriate for expert users who have established
  a reproducible multi-panel MRI workflow and want to precisely control which quadrant of the
  screen each anatomical orientation (axial/coronal/sagittal) occupies alongside signal windows.
  Manual layout is common in SEEG contact localization workflows where the analyst needs axial,
  coronal, and sagittal CT slices open simultaneously with a contact list panel.

**Common mistakes:**
Selecting "None" layout before opening multiple MRI slice viewers leads to stacked windows
that are difficult to disentangle, since slice viewers do not self-title with their orientation
by default. [UNCERTAIN: Whether Brainstorm 3D MRI slice viewers automatically display their
orientation (axial/coronal/sagittal) in the figure title bar has not been confirmed from this
tutorial's source material.]

**Epilepsy structural imaging connection:**
The Weighted layout is strongly preferred during ictal source imaging review in epilepsy: the
source activity map on the cortical surface (the most diagnostic output) receives the largest
window, while auxiliary sensor topography maps and raw signal traces occupy smaller but still
visible panels. This arrangement lets the reviewer simultaneously assess whether the source
estimate is anatomically plausible (MRI window) and whether the underlying signal is artifact-
free (signal window) — a critical dual check before any clinical-research conclusion is drawn.

---

### Step 3: Open Multiple Views of the Same Data

**Neuroimaging perspective:**
The concept of multiple simultaneous views of the same underlying data is especially powerful
in structural neuroimaging contexts:

- **Multiple MRI orientations:** Opening axial, coronal, and sagittal slice views of the same
  T1w volume simultaneously allows rapid 3D navigation during electrode contact localization.
  In Brainstorm this is achieved through the MRI viewer's own triplanar display, but power users
  may prefer three independent figure windows for larger view area per plane.
  [UNCERTAIN: Whether Brainstorm supports three independent single-plane MRI figure windows for
  the same volume (as opposed to one triplanar viewer) is not confirmed in this tutorial.]

- **Same tractography with different thresholds:** In a diffusion MRI workflow, the analyst
  may wish to display the same fiber bundle with a high FA threshold in one window and a low FA
  threshold in another to assess which fibers survive stricter quality criteria. This requires
  the same "force a new figure via right-click" mechanism described in Tutorial 6 Step 3.

- **Bilateral comparison of cortical surfaces:** For epilepsy asymmetry analysis (e.g., comparing
  left vs. right hippocampal volume, cortical thickness asymmetry in FreeSurfer output), opening
  two cortical surface figures — one per hemisphere, each with the same color mapping — replicates
  in Brainstorm the kind of bilateral comparison normally done in FreeSurfer's tksurfer viewer.

**Common mistakes:**
When two surface figures show the same cortical surface with different source activity color maps,
users sometimes apply a property change (e.g., colormap range) intended for one figure to the
wrong figure. Tutorial 6 warns that clicking the title bar selects the figure object but does not
bring figure properties into focus — the click must land inside the figure content area. This is
particularly easy to get wrong with 3D MRI viewers because the title bar and the rendering
canvas border are visually close.

**CT/MRI-specific considerations:**
In CT-MRI coregistration workflows for SEEG electrode localization, a standard dual-window
setup shows the post-implantation CT in one figure and the pre-surgical T1w MRI in an adjacent
figure. The analyst visually cross-references electrode contact positions (visible as bright
hyperdense artifacts on CT) against the corresponding anatomical structures on MRI. This workflow
is entirely dependent on the multi-window organization principles in this tutorial — specifically,
the ability to have two independent views of two different datasets open simultaneously and
arranged for easy comparison.

[EXPERT NOTE: Note that Tutorial 6 states explicitly that two different continuous EEG/MEG
datasets cannot be reviewed simultaneously. This limitation does not necessarily extend to MRI
volume viewers, which are not continuous recording files. The constraint appears to be specific
to the "Link to Raw File" data type. MRI anatomy figures likely behave differently since they
are loaded as subject anatomy rather than as raw recordings. This distinction should be verified
against Tutorials 2 and 3.]

**Epilepsy structural imaging connection:**
Simultaneous bilateral montage review (Tutorial 6's stated clinical use case) mirrors the
simultaneous bilateral cortical surface display used in epilepsy research: when assessing whether
a seizure network is predominantly unilateral or bilateral, the structural analyst opens both
hemispheric surface views alongside the bilateral SEEG montage. The same multi-window
principles apply.

---

### Step 4: Save and Restore User Setups

**Neuroimaging perspective:**
User Setups are among the most practically valuable features for MRI-heavy workflows because
structural neuroimaging analyses involve highly stereotyped multi-panel configurations that are
reproduced across many subjects in a study. Common saved configurations in MRI/SEEG work include:

- **SEEG localization setup:** CT axial + CT coronal + CT sagittal + contact list panel.
- **Source imaging review setup:** 3D cortical surface (left) + 3D cortical surface (right) +
  time-frequency spectrogram + raw signal panel.
- **FreeSurfer QC setup:** Pial surface (left lateral) + pial surface (right lateral) +
  inflated surface (left) + inflated surface (right).
- **Tractography review setup:** 3D brain with fiber overlay + axial T1w slice + coronal T1w
  slice + FA map.

[EXPERT NOTE: These specific setup configurations are illustrative of real neuroimaging
workflows; they are not documented in Tutorial 6 itself, which uses only MEG and EOG as
examples. The principle — saving a named setup for reuse — is confirmed by the tutorial.]

Saving a User Setup before closing a session is especially important in multi-subject studies
where the same structural analysis is performed on 20-50 subjects sequentially. The alternative —
manually recreating the window arrangement for each subject — is a significant source of
workflow inefficiency and inconsistency.

**Common mistakes:**
The tutorial notes that applying a User Setup disables automatic layout (switches to None mode).
This has a specific MRI consequence: after applying a saved setup, any new MRI figure opened
(e.g., by double-clicking a new subject's anatomy) will not be automatically positioned. It will
appear at an arbitrary default position and size, potentially obscuring existing panels. Users
working through a cohort of SEEG subjects should be aware they need to manually position or
close and reopen figures when switching between subjects after loading a setup.

**Epilepsy structural imaging connection:**
Standardization of the review workspace across subjects is a methodological requirement in
multicenter epilepsy research. Using User Setups to enforce a consistent multi-panel layout
reduces the risk of a reviewer inadvertently spending more time examining one hemisphere or
one modality simply because its window happened to be larger on a given subject.

---

### Step 5: Apply Uniform Amplitude Scales

**Neuroimaging perspective:**
The uniform amplitude scale concept, while defined in Tutorial 6 for signal time-series,
has a direct structural imaging analogue in color mapping normalization across multiple MRI
surface figures.

When displaying quantitative MRI-derived metrics — cortical thickness maps, FA maps on the
surface, source power maps — across multiple simultaneously open figures, the color axis (the
MRI equivalent of the y-axis amplitude scale) must be normalized to the same range for
cross-figure comparisons to be valid. If figure A shows cortical thickness with a color axis
auto-scaled to 1.5–4.5 mm and figure B shows a different subject's thickness auto-scaled to
2.0–5.0 mm, a direct visual comparison will be systematically misleading.

[EXPERT NOTE: Brainstorm's Uniform amplitude scale button described in Tutorial 6 applies
specifically to time-series signal figures sharing the same signal units. For MRI surface
overlay figures (e.g., cortical thickness, source power), the color axis is controlled
separately via each figure's colormap settings. Whether a "uniform colormap range" equivalent
exists for MRI surface figures in Brainstorm is not addressed in this tutorial and should be
verified against Tutorial 18 (Colormaps) and Tutorial 22 (Source Estimation). The principle
of needing consistent scaling across figures is the same regardless of implementation.]

**CT/MRI-specific considerations:**
In diffusion MRI work, displaying FA maps from two subjects or two hemispheres side by side
with independent auto-scaling will make areas of similar FA appear to have different
intensities. Any structural asymmetry conclusion drawn from such a display would be
unreliable. The same logic applies to MD (mean diffusivity), radial diffusivity (RD), and
axial diffusivity (AD) maps.

**Epilepsy structural imaging connection:**
Pre- versus post-operative cortical thickness comparison, bilateral hippocampal volume
assessment, and group-level FCD probability map visualization all require consistent
cross-figure color scaling. Getting the scaling wrong at the visualization stage does not
affect the underlying numbers but can mislead the researcher interpreting the image, which
in an epilepsy structural imaging study could influence hypotheses about the epileptogenic
zone.

---

### Step 6: Troubleshoot Graphic Bugs

**Neuroimaging perspective:**
OpenGL rendering artifacts in Brainstorm have distinct manifestations in MRI/structural figures
compared to signal time-series figures, and the consequences of misinterpreting them are more
serious in the structural context:

- **Surface rendering artifacts:** Incorrect OpenGL behavior can produce triangulation errors,
  missing patches, or reversed normals in a cortical surface rendering. A researcher could
  incorrectly conclude that a FreeSurfer surface reconstruction has failed (a topology error)
  when in fact the surface is geometrically correct and only the rendering is faulty.
  [EXPERT NOTE: Distinguishing a genuine FreeSurfer surface topology error from an OpenGL
  rendering artifact requires inspection of the underlying mesh data (e.g., using FreeSurfer's
  own tksurfer or freeview viewer to view the same surface outside Brainstorm). If the
  surface appears normal in freeview but corrupted in Brainstorm, the problem is rendering,
  not reconstruction.]

- **Volume slice artifacts:** In MRI slice viewers, OpenGL issues can produce incorrect
  texture interpolation, causing slice images to appear blurred, streaked, or to show
  incorrect voxel intensities. A researcher who mistakes an OpenGL texture artifact for a
  genuine MRI acquisition artifact (e.g., susceptibility distortion, motion ghosting) may
  incorrectly flag a scan as unusable.

- **Colormap rendering errors:** Color scale rendering bugs (bands appearing in a continuous
  gradient, color reversals) can make a source localization overlay appear to peak in a
  different cortical region than it actually does. This is particularly dangerous in epilepsy
  source imaging where the displayed maximum of an ictal source map is used to generate
  hypotheses about the epileptogenic zone.

**Common mistakes:**
The tutorial identifies the key mistake as attributing graphic bugs to data quality issues.
In MRI work this is especially consequential: a researcher who incorrectly concludes that
a FreeSurfer surface has a topology error or that an MRI scan has a susceptibility artifact
may exclude a subject from analysis, reducing statistical power in an already small epilepsy
cohort.

**CT/MRI-specific considerations:**
CT volume viewers in Brainstorm use the same OpenGL rendering infrastructure as MRI viewers.
Hounsfield unit windowing artifacts produced by OpenGL bugs (e.g., incorrect contrast mapping
at the bone/brain boundary) could make electrode contacts appear at incorrect positions or
make skull boundaries appear thicker or thinner than they are, with downstream effects on BEM
head model accuracy.

Software OpenGL mode (or disabled hardware acceleration) is the recommended fallback on systems
where GPU drivers are unstable. The trade-off is slower rendering, which is more noticeable for
complex 3D objects (tractography fiber bundles, whole-brain cortical surfaces) than for simple
2D slice views.

**Epilepsy structural imaging connection:**
In SEEG electrode localization, where the analyst is deciding which contacts are within
specific gray matter structures (hippocampus, amygdala, insula, FCD lesion), any rendering
artifact that distorts the apparent position of electrode contacts relative to MRI anatomy
is a direct research quality threat. All rendering abnormalities in this context must be
resolved before localization decisions are made.

---

## Key Structural Imaging Concepts Introduced

**Weighted layout (MRI context):** The automatic window arrangement mode most appropriate for
combined MRI-signal sessions; assigns larger screen area to anatomically complex 3D viewers
relative to simpler signal panels, matching the visual demands of structural review.

**Tiled layout (MRI context):** Equal-area allocation; optimal for bilateral symmetric comparison
of two equivalent structural surfaces (e.g., left vs. right hemisphere) or two subjects' anatomy.

**User Setup (structural imaging context):** A saved named configuration of open figure windows
and their positions; enables reproducible multi-panel MRI workflows across a multi-subject
cohort, standardizing the review environment.

**Uniform amplitude scale (MRI analogue):** The principle that quantitative MRI surface overlays
(thickness, FA, source power) displayed across multiple figures must share a common color axis
range for cross-figure comparisons to be valid; implemented via colormap controls in Brainstorm
(see Tutorial 18).

**OpenGL rendering artifacts (structural imaging impact):** Hardware or driver-related rendering
errors that can mimic FreeSurfer surface topology errors, MRI acquisition artifacts, or incorrect
electrode contact positions in CT overlay views; must be excluded before anatomical or
localization conclusions are drawn.

**Multiple simultaneous MRI views:** The practice of opening axial, coronal, and sagittal slice
views, or multiple surface orientations, simultaneously within Brainstorm to support 3D anatomical
navigation during electrode localization or source imaging review.

---

## MRI Pitfalls for Epilepsy Datasets

**Rendering artifact vs. reconstruction error confusion:** OpenGL bugs producing visual
surface defects may be mistaken for FreeSurfer recon-all failures. Always verify suspected
surface errors using an independent viewer (FreeSurfer freeview) before concluding that
recon-all must be rerun. Rerunning recon-all on a large cohort due to misidentified rendering
artifacts wastes days of computation time.

**Colormap scale inconsistency across subjects:** When reviewing source localization or cortical
thickness maps for multiple subjects in the same session, auto-scaled colormaps will make
subjects with subtle pathology appear visually similar to subjects with marked pathology if
their value ranges happen to overlap. Always verify that colormap ranges are consistent
before making cross-subject comparisons.
[EXPERT NOTE: This is particularly important in MRI-negative epilepsy where the structural
abnormality (subtle FCD, mild hippocampal sclerosis) may produce only a 10-15% deviation
from normal cortical thickness — easily hidden by inappropriate color axis scaling.]

**CT-MRI dual-window confusion in SEEG localization:** When both a post-implantation CT and
a pre-surgical MRI are open simultaneously (as independent figures), it is easy to apply a
property change (e.g., brightness/contrast) intended for the CT window to the MRI window,
especially when clicking near figure borders. The title bar vs. content area click distinction
documented in Tutorial 6 Step 3 is directly relevant here.

**Layout disruption during cohort-level analysis:** When processing a cohort of 20+ epilepsy
subjects through a standardized structural analysis pipeline, inadvertent Brainstorm window
maximization or layout mode changes between subjects can result in an inconsistent review
environment, potentially introducing systematic perceptual biases in qualitative assessments
(e.g., FCD lesion rating, sulcal morphology evaluation).

**MRI-negative epilepsy and visualization demands:** In MRI-negative cases where the structural
abnormality is subtle or absent, the analyst is particularly dependent on a well-organized
multi-window display that co-registers quantitative maps (FreeSurfer cortical thickness, T2
signal intensity maps) with the anatomical T1w surface. Any rendering error or window
management error that disrupts this co-visualization is especially consequential because
there is no obvious gross lesion to serve as a landmark.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
CT and MRI data used in electrode localization for epilepsy surgery must be interpreted
by clinically certified specialists. All outputs from this document are for research
and educational purposes only.
