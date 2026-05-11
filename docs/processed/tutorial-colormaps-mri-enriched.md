---
agent: mri-dti-expert
source_tutorial: colormaps
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 18 — Colormaps

## Structural Neuroimaging Context

Tutorial 18 teaches colormap configuration in Brainstorm. While the tutorial itself focuses on
EEG/MEG sensor-level and source-level display, colormap choices are equally consequential in
structural neuroimaging. Every quantitative MRI-derived overlay — cortical thickness, fractional
anisotropy (FA), mean diffusivity (MD), statistical t-maps projected onto cortical surfaces,
white matter tract density maps, and anatomical parcellation masks — depends critically on
colormap design for valid visual communication.

The colormap concepts introduced here (perceptual uniformity, Global vs. Local maximum, signed
vs. absolute mapping) apply directly to:

- FreeSurfer surface overlays (cortical thickness, sulcal depth, curvature)
- DTI/DWI parametric maps (FA, MD, AD, RD)
- Source amplitude maps on reconstructed cortical surfaces
- Statistical overlay maps (voxel-wise or vertex-wise group comparisons)
- CT-MRI coregistration validation displays
- Tractography density and connectivity strength maps

---

## Step-by-Step Expert Notes

### Step 1: Accessing Colormap Menus

**Neuroimaging perspective:** In structural MRI visualization, the concept of per-data-type
colormaps mirrors how dedicated neuroimaging tools operate. FSLView/FSLeyes maintains separate
colormaps for the anatomical underlay (typically gray) and each statistical overlay. ITK-SNAP
separates the grayscale anatomical volume from the segmentation label colormap. Brainstorm's
per-data-type colormap model (anatomy, sources, statistics, time-frequency) replicates this
principle: the anatomy colormap governs how the MRI volume or cortical surface appears, while
the sources colormap governs how estimated current density or power is displayed on that anatomy.

**Common mistakes:** Changing the anatomy colormap when intending to change the source overlay,
or vice versa. Because both overlays are visible simultaneously on the cortical surface, researchers
sometimes edit the wrong layer's colormap and produce confusing results.

**CT/MRI-specific considerations:** When Brainstorm displays the MRI volume in slice view or
overlays an MRI onto a cortical surface, the anatomy colormap (typically gray or bone) determines
how gray matter/white matter/CSF contrast appears. Applying a multi-hue colormap to anatomy
(for example, jet) is generally inappropriate — it introduces perceptual boundaries at arbitrary
intensity values that have no anatomical meaning and can simulate lesion-like artifacts.

**Epilepsy structural imaging connection:** When reviewing a patient's MRI alongside interictal
source maps in Brainstorm, the anatomy layer should always use a monochromatic, perceptually
monotonic colormap (gray, bone) so that any focal cortical dysplasia, heterotopia, or T2 signal
abnormality is not masked by colormap-induced contrast. The source overlay should use a
diverging or sequential colormap with an independently set range.

---

### Step 2: Configuring Standard Color Arrays

**Neuroimaging perspective:** The standard colormaps named here have established conventions in
structural neuroimaging:

- **gray / bone:** The universal choice for anatomical MRI underlays. Gray produces isotropic
  perceptual contrast appropriate for T1-weighted brain tissue (WM bright, GM intermediate, CSF dark).
  Bone adds a slight warm tint. Both are perceptually monotonic.

- **jet (rainbow):** Widely used in older neuroimaging literature but now strongly discouraged.
  The abrupt blue-cyan and yellow-red transitions in jet create perceptual discontinuities that
  do not correspond to real amplitude boundaries. In FA maps, jet makes the mid-FA range
  (approximately 0.3–0.5, corresponding to crossing-fiber regions) appear visually prominent
  relative to high-FA projection fibers, misleading the reader about fiber coherence.

- **rwb (red-white-blue) / diverging colormaps:** Appropriate for signed data (values that range
  from negative to positive with a meaningful zero crossing), such as:
  - T-statistic maps (positive = increase, negative = decrease vs. baseline)
  - Source amplitude maps with sign preserved
  - Cortical thickness asymmetry maps (positive = left thicker, negative = right thicker)
  - Seed-based structural connectivity difference maps

- **viridis, magma, Turbo:** See Step 6.

**Common mistakes:**

1. Using jet on FA maps: produces false perceptual hotspots in crossing-fiber regions that appear
   to have high FA when they actually have intermediate FA.
2. Using a sequential colormap (viridis) on signed statistical maps: hides the direction of
   effects because both positive and negative values map to the same hue progression.
3. Using a diverging colormap (rwb) on absolute-value maps (FA, MD): makes 0 appear as the
   midpoint color (neutral) even though FA = 0 (isotropic diffusion) has a specific anatomical
   meaning, and the most common FA values in white matter (0.3–0.8) land on one side only.

**CT/MRI-specific considerations:** CT Hounsfield units span approximately −1000 HU (air) to
+3000 HU (dense cortical bone, electrode contacts). A linear gray colormap with appropriately
set window/level (equivalent to Brainstorm's Custom maximum with brightness/contrast) is standard
for CT display. Applying non-monotonic colormaps to CT data creates confusing isocontour-like
artifacts that resemble pathology.

**Tractography notes:** Diffusion MRI color-by-direction maps (directionally encoded color, DEC)
use a fixed RGB convention: R = left-right, G = anterior-posterior, B = superior-inferior. This
is a fixed colormap built into MRtrix3 and FSL that is independent of Brainstorm's colormap
system. When Brainstorm displays tractography-derived connectivity strength as a scalar overlay
on surfaces, the standard colormap rules apply.

**Epilepsy structural imaging connection:** Brightness/contrast adjustment is directly analogous
to MRI window/level adjustment used when reviewing epilepsy MRI for subtle FCD. A neuroradiologist
narrows the window around gray matter to maximize GM/WM contrast, revealing blurring of the
GM/WM junction that characterizes FCD Type II. In Brainstorm's source display on FreeSurfer
surfaces, adjusting brightness/contrast can reveal low-amplitude activity that would otherwise
be invisible against the background.

---

### Step 3: Creating Custom Color Arrays

**Neuroimaging perspective:** Custom colormaps in neuroimaging serve several legitimate purposes:

1. **Parcellation label colormaps:** FreeSurfer parcellations (Desikan-Killiany with 68 cortical
   labels, Destrieux with 148 labels) use fixed discrete color tables (`FreeSurferColorLUT.txt`)
   where each anatomical region is assigned a specific RGB triple. These are custom qualitative
   colormaps, not sequential or diverging. Brainstorm imports FreeSurfer atlases and uses these
   label colors when displaying parcellation overlays.

2. **Diverging colormaps for asymmetry maps:** When computing cortical thickness asymmetry
   (left minus right, normalized), a custom diverging colormap centered at zero with equal
   saturation on both sides correctly represents the symmetric nature of the data.

3. **Connectivity strength colormaps:** When displaying white matter connectivity matrices or
   structural connectivity edge weights on brain surfaces, custom colormaps calibrated to the
   range of connectivity values (e.g., normalized streamline counts from 0 to maximum) can
   highlight inter-network connections more clearly than default options.

**Common mistakes:** Creating a custom colormap by specifying only two key colors (e.g., white
at 0, red at maximum) produces a linear sequential map that has no neutral midpoint. When applied
to signed data (e.g., cortical thickness deviation from group mean), values at zero (normal
thickness) will appear midway through the ramp rather than at a visually neutral midpoint.

**CT/MRI-specific considerations:** SEEG electrode contact labeling in Brainstorm may use
custom discrete colormaps to distinguish contacts within different brain regions (gray matter
contacts vs. white matter contacts vs. CSF contacts vs. out-of-brain contacts). This requires
a qualitative colormap with perceptually distinct, non-ordered hues — not a sequential ramp.

**Mathematical basis (expert extension):** The linear RGB interpolation used by MATLAB
(and Brainstorm) for custom colormap generation has a known limitation: it does not
account for the non-linearity of human color perception. Two colors that are equidistant
in RGB space may appear to differ in lightness by very different amounts to a human observer.
The CIELAB color space (used by viscm) was specifically designed so that Euclidean distance
in CIELAB corresponds to perceived color difference. For structural neuroimaging publications,
colormaps should ideally be validated with viscm or a similar tool before use.

---

### Step 4: Color Mapping — Minimum/Maximum Bounds

**Neuroimaging perspective:** The Global vs. Local maximum distinction in Brainstorm corresponds
directly to the display normalization problem in structural MRI:

**Global maximum** in the MRI context corresponds to:
- Using a fixed FA range (0 to 1) when comparing FA maps across subjects or time points
  (e.g., pre- and post-treatment diffusion MRI in epilepsy research)
- Using a fixed t-statistic range (e.g., −5 to +5) when comparing statistical maps across
  brain regions or across group comparisons
- Using a fixed cortical thickness range (e.g., 1.5 to 4.5 mm) when comparing FreeSurfer
  output across patients vs. controls

Without a fixed global range, inter-subject or inter-condition amplitude comparisons are
meaningless because each map fills the full colormap range regardless of actual values.

**Local maximum** in the MRI context corresponds to:
- Windowing each individual brain's T1 MRI to its own maximum tissue signal — appropriate
  for qualitative anatomical review but inappropriate for quantitative comparisons
- Auto-scaling each subject's FA map to 0–max(FA) — this makes a subject with globally
  reduced FA (e.g., due to white matter pathology) appear indistinguishable from a healthy
  control, concealing clinically relevant [EXPERT NOTE: research-relevant] group differences

**The [-max, max] vs. [min, max] range option** in structural MRI terms:

- **[-max, max] symmetric:** Required for any signed overlay (t-maps, asymmetry maps, source
  amplitude with sign). The color midpoint (white or neutral) anchors to zero, which is the
  meaningful null. FreeSurfer's statistical overlay viewer (`tksurfer`) uses this by default
  for t-maps. Brainstorm mirrors this behavior for signed source estimates.

- **[min, max] asymmetric:** Appropriate for strictly non-negative quantities: FA (0–1), MD
  (0–∞), cortical thickness (>0), or absolute-value source amplitude. Using symmetric mapping
  on FA data would anchor the midpoint at 0.5, making FA values of 0.3 (moderate anisotropy,
  typical of association fibers) appear as below-neutral, which is misleading.

**Common mistakes:**

1. Displaying a group-difference FA map (which is signed: positive = patient > control)
   with [min, max] asymmetric mapping: the zero-crossing disappears and the display implies
   all differences are in one direction.
2. Displaying absolute-value source amplitude with [-max, max] symmetric mapping and "absolute
   values" enabled simultaneously: the mapping redundantly applies symmetry to data that is
   already constrained to be positive, wasting half the colormap range.

**CT/MRI-specific considerations:** In CT-MRI coregistration validation, the CT overlay on MRI
should use a Custom fixed window/level (analogous to Custom maximum in Brainstorm) anchored to
electrode contact Hounsfield values (typically 2000–3000 HU for tungsten/iridium contacts).
Using Local maximum would automatically expand to fill the colormap range, making the contacts
appear at the same visual intensity as bone, hiding the ability to distinguish contact tips from
shaft metal.

**Tractography notes:** Tractography-derived connectivity matrices (NxN, where N is the number
of parcels) typically have a very skewed distribution: most parcel pairs have near-zero
connectivity, while a few pairs (homologous contralateral regions, adjacent parcels) have very
high connectivity. Local maximum mapping on such a matrix is especially misleading because it
makes weak connections appear as visually prominent as strong ones. Global maximum or log-scale
mapping (Custom with logarithmic normalization) is preferred for structural connectivity matrices.

**Epilepsy structural imaging connection:** In SEEG-guided epilepsy research, when overlaying
source reconstructions onto MRI to identify the seizure onset zone:
- Global maximum with [-max, max] enables comparison of ictal discharge amplitude vs. interictal
  baseline on the same scale — essential for validating that the "hotspot" is truly ictal.
- Local maximum would make pre-ictal, ictal, and post-ictal periods appear equally colorful,
  concealing the amplitude hierarchy that is central to identifying the epileptogenic zone.
- Custom maximum with a manually set range (e.g., 0–500 pA/m²) enables comparison across
  patients in a group study [EXPERT NOTE: units depend on source model and normalization applied].

---

### Step 5: Colormap Management — Saving, Resetting, Display Options

**Neuroimaging perspective:** Colormap persistence is critical in multi-session structural
neuroimaging analysis workflows. A typical FreeSurfer-based epilepsy study involves:

1. Importing individual patient MRI and FreeSurfer output into Brainstorm
2. Importing SEEG electrode positions coregistered to the patient MRI
3. Computing source estimates on the individual cortical surface
4. Projecting sources to MNI/fsaverage space for group comparison

At each stage, consistent colormaps (fixed FA range, fixed source amplitude range, fixed
statistical threshold) are required to produce figures that can be compared across patients
and across pipeline stages. Saved colormap preferences enforce this consistency without
requiring manual re-configuration at each session.

**Common mistakes:** Resetting colormaps to defaults mid-project, losing carefully calibrated
ranges that ensured cross-subject comparability. The double-click reset is convenient but
destructive if applied inadvertently.

**Epilepsy structural imaging connection:** For multi-patient epilepsy cohort studies, a
project-level colormap configuration document should accompany the data analysis protocol,
specifying the exact colormap name, maximum method (Custom), and value range for each data
type displayed. This ensures that figures from different patients are directly visually
comparable in publications and in surgical planning review meetings (research context only;
clinical decisions require qualified specialists).

---

### Step 6: Perceptually Uniform Colormaps — viridis, magma, Turbo

**Neuroimaging perspective:** The shift from jet to perceptually uniform colormaps represents
one of the most important recent advances in neuroimaging data communication. The specific
consequences for structural neuroimaging are well-documented in the literature:

**Jet on FA maps:** The jet colormap transitions from blue (low FA) through cyan, green, yellow
to red (high FA). The cyan-to-green and yellow-to-red transitions have abrupt perceptual jumps
that create visual "edges" in FA maps at approximately FA = 0.3 and FA = 0.7. These edges can
falsely suggest tract boundaries or lesion borders that do not exist in the underlying data.
[CITATION NEEDED: Lim et al. or Borland & Taylor 2007 on rainbow colormap artifacts in
medical imaging]

**viridis on FA maps:** viridis (blue-green-yellow) provides a monotonically increasing lightness
progression through the FA range 0–1. Low-FA regions (crossing fibers, gray matter) appear dark;
high-FA regions (corpus callosum, corticospinal tract) appear bright. The perceptual distance
between FA = 0.3 and FA = 0.4 appears the same as between FA = 0.6 and FA = 0.7, which is
mathematically correct and clinically [EXPERT NOTE: research-relevantly] meaningful.

**magma on source amplitude maps:** magma (black-purple-orange-white) is well-suited for
absolute source amplitude maps (zero = black, maximum = white) because the luminance progression
from dark to light mirrors the natural "bright = active" convention. It is particularly effective
for highlight-on-anatomy displays where the source map is overlaid semi-transparently on a gray
MRI surface.

**Turbo for time-frequency and connectivity maps:** Turbo preserves the intuitive rainbow
ordering (blue = low, red = high) that many clinicians expect, while correcting the perceptual
non-linearities of jet. It is suitable as a compromise colormap when audiences familiar with jet
are being transitioned to better practice, but it should be noted that Turbo is not fully safe
for red-green color vision deficiency (deuteranopia/protanopia). [UNCERTAIN: exact colorblind
safety profile for Turbo in Brainstorm's specific implementation]

**CIELAB perceptual uniformity — technical detail:** Human color perception is governed by
opponent processes: lightness (L*), green-red (a*), and blue-yellow (b*). The CIELAB color
space transforms the non-linear RGB cube into a space where equal Euclidean distances
correspond to equal perceived color differences. Perceptually uniform colormaps are designed so
that the path through CIELAB space traced by the colormap has a constant arc-length per unit
data value. The viscm tool achieves this through numerical optimization of the colormap's
CIELAB trajectory. [UNCERTAIN: exact optimization criterion used for Brainstorm's specific
viridis/magma implementations]

**Surface rendering context:** FreeSurfer cortical surfaces rendered in Brainstorm display
curvature (sulci dark, gyri bright) as a grayscale underlay, with data overlays rendered as
semi-transparent color maps on top. Perceptually uniform colormaps maintain their effectiveness
when blended with the grayscale curvature underlay because their lightness progression is
designed to be readable across varying background intensities. Rainbow/jet colormaps lose
discriminability when blended with grayscale backgrounds because some hue bands (cyan, yellow)
are intrinsically bright and "blow out" against gray, while others (blue) are dark.

**Colorblind accessibility in neuroimaging:** Approximately 8% of males and 0.5% of females
have red-green color vision deficiency. For epilepsy research publications where source maps
or FA maps are presented:

- viridis: safe for deuteranopia and protanopia (designed with colorblind simulation)
- magma: safe for deuteranopia and protanopia
- Turbo: not fully safe; red and green endpoints are used, which are indistinguishable in
  red-green color blindness [UNCERTAIN: needs verification against Turbo's published colorblind
  simulation data]
- jet: not safe; the red-green transition is the primary perceptual driver in jet

**Tractography notes:** In MRtrix3 and FSL, tractography streamline rendering uses a
directionally encoded color (DEC) scheme (R/G/B = L-R/A-P/S-I orientation) that is
fundamentally a qualitative orientation colormap, separate from any scalar colormap. When
Brainstorm imports fiber bundle connectivity metrics (e.g., streamline count between parcels,
mean FA along tract) and displays them as scalar surface overlays, the perceptually uniform
colormaps discussed here apply. For multi-bundle displays where each tract needs a distinct
color, a qualitative categorical colormap (distinct hues, equal lightness) is preferable to
any sequential colormap.

**Epilepsy structural imaging connection:** In MRI-negative epilepsy, where the seizure onset
zone cannot be identified from a structural lesion, quantitative surface metrics (cortical
thickness, sulcal depth asymmetry, morphological complexity index from FreeSurfer) are
displayed as overlays on the inflated cortical surface to identify subtle abnormalities. Using
viridis or magma for these overlays instead of jet is especially important in this context
because the perceptual artifacts introduced by jet (false boundaries, inflated hotspots) could
lead to a false hypothesis about the location of a subtle cortical dysplasia in the research
context. [EXPERT NOTE: All structural MRI interpretation for epilepsy surgery planning requires
qualified neuroradiologists and neurosurgeons; this note concerns research data display only.]

---

## Key Structural Imaging Concepts Introduced

**Colormap (neuroimaging context):** A lookup table that maps scalar values (MRI signal
intensity, FA, cortical thickness, source amplitude) to display colors. The choice of colormap
is a data communication decision with direct consequences for what features are visible.

**Perceptual uniformity:** A property of colormaps where equal numerical differences in the
data produce equal perceived color differences in the display. Achieved by designing the
colormap to have linear lightness (L*) progression in CIELAB color space. Essential for
quantitative overlay maps in structural neuroimaging.

**Global vs. Local maximum (structural MRI analog: window/level):** In CT/MRI display, window
width and window level set the mapping from Hounsfield units (CT) or signal intensity (MRI) to
the gray scale. This is directly equivalent to Brainstorm's Global/Custom maximum with
brightness/contrast. Local maximum is equivalent to auto-windowing, which is appropriate for
anatomical review but invalidates quantitative comparison.

**Diverging colormap:** A colormap with a neutral midpoint (white, gray) and saturated colors
at both extremes, appropriate for signed data with a meaningful zero crossing. Examples: rwb
(red-white-blue), bwr. Used for t-maps, asymmetry maps, signed source estimates.

**Sequential colormap:** A colormap that progresses from dark to light (or from one hue to
another) in one direction, appropriate for non-negative quantities. Examples: viridis, magma,
gray. Used for FA, MD, absolute source amplitude, cortical thickness.

**Qualitative colormap:** A colormap with perceptually distinct, unordered hues for categorical
data. Used for parcellation labels (FreeSurfer LUT), contact location labels, tissue class
labels.

**Directionally encoded color (DEC) map:** A fixed RGB colormap specific to diffusion MRI
where R = left-right, G = anterior-posterior, B = superior-inferior fiber orientation. Not
configurable in Brainstorm; standard output of MRtrix3/FSL.

**FreeSurfer surface curvature underlay:** Grayscale map of mean curvature displayed on
FreeSurfer inflated or pial surfaces (sulci dark, gyri bright). Used as background over which
data colormaps are overlaid in Brainstorm's cortical surface view.

**viscm:** A Python tool for designing and evaluating perceptually uniform colormaps, available
at https://github.com/matplotlib/viscm. It simulates colorblind views and displays the CIELAB
trajectory of candidate colormaps.

---

## MRI Pitfalls for Epilepsy Datasets

**1. Jet colormap creating false FCD localization in source maps.**
When jet is used on a source amplitude map displayed on a FreeSurfer surface, the perceptual
boundaries at mid-amplitude values can create apparent "hotspots" in regions of intermediate
source amplitude. In MRI-negative epilepsy, where researchers are looking for any subtle
indication of the seizure onset zone, these jet-induced artifacts can be mistaken for true
high-amplitude source foci. Always use viridis or magma for source amplitude overlays.

**2. Local maximum obscuring ictal-interictal amplitude differences.**
When comparing ictal source maps and interictal source maps on cortical surfaces, using Local
maximum on each map independently makes both appear equally colorful and saturated, concealing
the fact that ictal source amplitude may be 10–100x higher than interictal. Use Global or
Custom maximum with the same scale on both maps.

**3. Inappropriate symmetric mapping on absolute-value metrics.**
FA maps, absolute-value source amplitude maps, and cortical thickness maps are all non-negative.
Applying a symmetric [-max, max] mapping to these quantities anchors the neutral midpoint at
zero, which is correct, but then half the colormap range maps to the empty region below zero,
reducing effective color resolution. Use [min, max] or [0, max] Custom mapping for non-negative
quantities.

**4. Colormap inconsistency across a patient cohort.**
In a multi-patient SEEG study, if each patient's source map is displayed with a different
colormap scale (even if both use viridis), the visual comparison across patients is invalid.
Brainstorm's saved colormap preferences enforce consistency — but only within one workstation
session. Document the exact Custom maximum value used for each data type in the study protocol.

**5. CT overlay colormap masking electrode contacts.**
When displaying the post-implantation CT registered to the pre-surgical MRI in Brainstorm, the
CT's Hounsfield unit range must be manually windowed (Custom maximum) to make electrode contacts
visible. Using Local or Global maximum will auto-scale to the full HU range of the CT, making
contacts appear at the same visual intensity as cortical bone and losing the ability to precisely
localize contact positions on the MRI anatomy.

**6. Colorblind inaccessibility in research publication figures.**
Epilepsy research publications must be accessible to readers with color vision deficiency.
Using jet or Turbo for the primary source/FA overlay in figures risks excluding 8% of male
readers from correctly interpreting the quantitative data. Viridis is the recommended default.

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI and CT interpretation, including cortical surface overlays for epilepsy source localization,
requires qualified neuroradiologists and neurosurgeons. No output of this document constitutes
clinical guidance.
