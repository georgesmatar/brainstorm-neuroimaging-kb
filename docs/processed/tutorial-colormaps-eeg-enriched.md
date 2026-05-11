---
agent: eeg-seeg-expert
source_tutorial: colormaps
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 18 — Colormaps

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Signal Processing Context

Colormap selection is not a cosmetic concern — it is a data integrity issue. When neural
signal amplitudes are displayed on a sensor array or projected onto a cortical surface, the
visual encoding of those amplitudes can either faithfully represent the underlying signal or
introduce systematic perceptual distortions that lead researchers to draw false conclusions.

For EEG and SEEG data specifically, three signal processing challenges make colormap choice
critically important:

1. EEG and SEEG signals span a wide dynamic range. Scalp EEG typical amplitude is in the
   range of 10-100 microvolts for background and up to several hundred microvolts during
   epileptiform discharges. Cortical SEEG signals can be 5-10x larger. A colormap that is
   not perceptually linear will compress or expand different parts of this range unevenly,
   causing observers to overestimate small-amplitude regions or underestimate large ones.

2. Epilepsy research depends heavily on correctly identifying the spatial distribution of
   ictal and interictal activity. A colormap artifact that creates a false "hotspot" in a
   source map could be interpreted as evidence of an epileptogenic zone, when in reality it
   reflects a perceptual non-linearity in the colormap. This is not hypothetical — the jet
   colormap, historically the default in MATLAB and widely used in neuroimaging, is known
   to create exactly this class of false spatial structure.
   [EXPERT NOTE: See Borland & Taylor (2007), IEEE Computer Graphics & Applications, for the
   canonical description of jet's perceptual problems in scientific visualization.]

3. Time-frequency representations and HFO power maps amplify colormap problems because the
   data spans a very large amplitude range across frequency bands (low-frequency power is
   orders of magnitude larger than high-gamma or ripple-band power). Perceptually non-linear
   colormaps can make weak high-frequency structure invisible even when it is present.

---

## Step-by-Step Expert Notes

### Step 1: Accessing Colormap Menus

**What is actually happening (signal perspective):** Brainstorm maintains independent colormap
configurations for each data type category — EEG sensor recordings, MEG sensor recordings,
source-space activity, anatomy volumes and surfaces, statistical maps, and time-frequency
representations. This separation matters because each data type has fundamentally different
amplitude characteristics and interpretive requirements. A colormap optimized for raw MEG
recordings (bipolar, oscillating around zero, in femtotesla units) would be inappropriate
for a statistical F-map (unipolar, in F-statistic units) or for a source power map (always
positive, in units of source activity power).

**Common mistakes:** Using the main Colormaps menu rather than the figure-level right-click
popup when the intent is to change only the display for a specific data type in context.
The more common practical mistake, however, is failing to recognize which colormap category
applies to the current figure — for example, assuming that changing the "EEG" colormap will
affect source estimation figures (it will not; source figures use the "sources" colormap).

**SEEG-specific notes:** SEEG data in Brainstorm is typically handled as EEG-type recordings
when displayed as time-series or sensor-array views. When SEEG channels are projected to
source space, they use the "sources" colormap. When SEEG bipolar derivations are displayed
as a 2D layout (contact positions along electrode shafts), the EEG colormap applies. This
distinction matters because SEEG bipolar signals are signed (positive and negative) and
therefore benefit from diverging colormaps (e.g., rwb — red-white-blue) centered at zero,
while SEEG source power maps are positive-only and benefit from sequential colormaps (viridis,
magma).

**Epilepsy connection:** In epilepsy research workflows, the colormap type separation in
Brainstorm becomes important when overlaying ictal source maps on anatomy. The sources
colormap and the anatomy colormap must be configured independently so that the cortical
surface color (anatomy) does not interfere with the overlay of source activity colors.

**Parameter tradeoffs:** Per-type colormap separation means that workflow reproducibility
requires saving colormap configurations systematically — not just saving the protocol. Shared
workstations used by multiple researchers require explicit documentation of colormap settings
used for published figures.

---

### Step 2: Configuring Standard Color Arrays

**What is actually happening (signal perspective):** A colormap in Brainstorm is an [Nx3]
lookup table mapping a scalar data value (amplitude) to an [R, G, B] color triple. The
brightness parameter shifts the center of the lookup table — in perceptual terms, it changes
what data amplitude is mapped to the middle color of the scale. The contrast parameter changes
the effective range — higher contrast compresses more amplitude variation into the visible
color range, while lower contrast spreads it out. Together these two parameters perform a
linear rescaling of the data-to-color mapping before the fixed colormap is applied.

For EEG data, the physically meaningful mapping is the one that makes the zero-crossing of
the signal (zero amplitude) appear as the neutral color (white, in the rwb colormap). This
is automatic when the [-max, max] symmetric range is selected, but brightness and contrast
adjustments can offset this alignment. An inadvertent non-zero brightness setting can
systematically shift the apparent zero-crossing, making a signal that is actually symmetric
around zero appear to be predominantly positive or negative.

**Common mistakes:** The most consequential common mistake in EEG/SEEG visualization is
continuing to use the jet colormap for publications or research reports. The jet colormap
(blue-cyan-green-yellow-red) has a highly non-linear perceptual lightness profile — there is
a pronounced lightness peak in the cyan-green region and a trough in the blue and red
endpoints. This means that equal data amplitude differences in the cyan-green range appear
much more visually distinct than the same amplitude differences in the blue or red range.
In practice, this creates apparent spatial clusters in topographic EEG maps and source images
that are entirely artifacts of the colormap, not features of the data.

[EXPERT NOTE: For EEG topographic maps specifically, jet tends to create a false impression
of sharp spatial gradients at the cyan-to-green and green-to-yellow transitions. Because
scalp EEG source activity is spatially smooth (due to volume conduction), the apparent sharp
gradients produced by jet are physiologically implausible and should be treated as colormap
artifacts.]

**SEEG-specific notes:** For SEEG bipolar channel displays, a diverging colormap (rwb:
red-white-blue) is strongly preferred over rainbow colormaps. The SEEG bipolar derivation
computes the voltage difference between adjacent electrode contacts. This difference signal
is centered at zero for background activity and deflects positive or negative during focal
discharges. A diverging colormap naturally represents this: white = no differential activity,
red = positive deflection (current source at one contact), blue = negative deflection (current
sink). The rwb colormap used with the symmetric [-max, max] range is the appropriate default
for SEEG bipolar layouts.

**Epilepsy connection:** Ictal discharge detection in sensor-level displays relies on
recognizing spatial patterns of abnormal activity against a background of normal activity.
A perceptually uniform colormap ensures that the visual contrast between the epileptic focus
and surrounding normal tissue is proportional to the actual amplitude difference. A jet
colormap may suppress the visual salience of moderate-amplitude ictal activity in the
green-yellow range while exaggerating the salience of lower-amplitude background activity
in the cyan range.

**Parameter tradeoffs:** Increasing contrast (positive contrast slider) narrows the effective
data range mapped to the full colormap — values near the extremes are all mapped to the
endpoint colors, reducing the ability to distinguish between values in that range. For EEG
data with occasional large-amplitude artifacts, high contrast can be useful for suppressing
artifact-driven color extremes and making normal activity patterns more visible. However, for
source maps where the interest is in moderate activation differences across the cortex, high
contrast will compress those differences into a narrow color range and reduce discriminability.

---

### Step 3: Creating Custom Color Arrays

**What is actually happening (signal perspective):** Custom colormaps in Brainstorm use
MATLAB's linear RGB interpolation between user-defined key color control points. The
interpolation is performed independently for each of the three color channels (R, G, B).
This means the resulting colormap is not guaranteed to be perceptually uniform — the perceived
visual distance between adjacent colors depends on the combined change in all three channels
in a perceptually weighted space (approximately CIELAB), which linear RGB interpolation does
not optimize.

**Common mistakes:** Creating a custom colormap by specifying only two control points (e.g.,
blue at one end and red at the other) results in a colormap that passes through unsaturated
purple-gray in the middle. This middle region may be perceptually indistinct and poorly
differentiated from zero-amplitude signals. For diverging EEG colormaps (representing
positive and negative signal amplitudes), the zero-crossing color should be explicitly
specified as a third key control point — for example, [blue, white, red] rather than
[blue, red]. White at the center ensures the zero-crossing is visually distinct from both
positive and negative values.

**SEEG-specific notes:** For SEEG high-frequency oscillation (HFO) power maps, a custom
sequential colormap ranging from dark (low power) to bright (high power) can be useful.
However, the researcher must be cautious: linear RGB interpolation of a dark-to-light custom
colormap may not be perceptually linear across the full range. The recommended approach is
to use viridis or magma (which are already perceptually optimized) rather than creating a
custom alternative.
[EXPERT NOTE: HFO analysis for surgical planning is investigational and for research context
only. RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.]

**Epilepsy connection:** Some clinical epilepsy reporting standards at specific centers use
institution-defined color conventions for source imaging overlays (e.g., specific colors to
indicate the irritative zone vs. the ictal onset zone vs. the lesion). Custom colormaps in
Brainstorm allow researchers to match these conventions for research publications. However,
the perceptual limitations of linear RGB interpolation should be acknowledged when the colormap
is used for quantitative figures (not just schematic illustrations).

**Parameter tradeoffs:** More key color control points produce smoother transitions and
reduce harsh color banding, but may introduce unintended hues at intermediate values if the
control point colors are not chosen to produce a physiologically interpretable intermediate
gradient. Fewer control points with carefully chosen colors can produce a more interpretable
result. Testing the custom colormap on actual data — not just on a gradient test pattern —
before finalizing it for publication is essential.

---

### Step 4: Color Mapping — Minimum/Maximum Bounds

**What is actually happening (signal perspective):** The color lookup formula
`color_index = round((value - minimum) / (maximum - minimum) * (N-1)) + 1`
is a linear normalization: it maps the data range [minimum, maximum] to the colormap index
range [1, N]. The critical parameter is therefore not the colormap itself, but the choice
of minimum and maximum. Three strategies are available:

- **Global maximum:** minimum and maximum are the most extreme values across the entire
  recording file. This means the colormap's full dynamic range is anchored to the global
  amplitude extremes. Pre-stimulus or quiescent periods, whose amplitudes are much smaller
  than peak response periods, will map to the mid-color range and appear nearly uniform in
  color — correctly representing their low amplitude.

- **Local maximum:** minimum and maximum are recomputed for each displayed time frame using
  only that frame's data. This ensures that the full colormap range is always used at every
  time point, regardless of actual amplitude. It maximizes visual contrast at every instant
  but prevents any comparison of amplitudes across time points.

- **Custom maximum:** the user specifies exact bounds. This is the most reproducible option
  for published figures and for comparing across subjects, conditions, or sessions — the same
  bounds can be applied to all figures in a series.

**Common mistakes:** The most common and consequential mistake for epilepsy data is using
Local maximum when comparing ictal vs. interictal source maps. With Local maximum, a period
of low-amplitude background activity will appear just as colorfully saturated as a period of
high-amplitude ictal discharge. The impression that both periods show equally "strong" neural
activity is entirely a function of the display setting, not the data. The tutorial explicitly
warns: "it is not because you see flashy colors that you necessarily have strong effects."

[EXPERT NOTE: This misinterpretation risk is especially acute in SEEG source imaging research,
where the key scientific question is often whether a region shows higher activity during
seizure onset than during the interictal period. Using Local maximum for both maps makes this
comparison impossible and can create the false impression that broad cortical regions are
"active" during the interictal period at the same level as during seizure onset.]

**SEEG-specific notes:** For SEEG bipolar time-series displays, the [-max, max] symmetric
range ensures that the zero-crossing of the differential signal appears as the neutral color.
The [min, max] asymmetric range should be used only for strictly non-negative data — for
example, rectified envelope signals or computed power values — where zero has a specific
meaning as the lower bound of activity. Applying [min, max] range to a signed SEEG bipolar
signal will place the neutral color at a non-zero amplitude and distort the visual
representation of the zero-crossing.

**Epilepsy connection (RESEARCH AND EDUCATION ONLY — NOT MEDICAL ADVICE):** For research
comparing epileptic patients to controls, or for comparing pre-ictal, ictal, and post-ictal
periods within the same patient, Global or Custom maximum is the only valid choice. Using
Local maximum across conditions would conflate amplitude differences with colormap
normalization differences and invalidate any visual comparison.

For SEEG source imaging research aimed at characterizing epileptogenic network dynamics,
Custom maximum is the gold standard: the same bounds should be applied to all subjects, all
conditions, and all publication figures, and the bounds should be documented in the methods
section.

**Parameter tradeoffs:** Global maximum with the [-max, max] symmetric range means that the
colormap is anchored to whatever the single largest-amplitude event is in the entire file.
If that largest-amplitude event is an artifact (electrode pop, movement), the entire colormap
will be compressed around a tiny fraction of its range for all other time points. Pre-artifact
rejection is therefore a prerequisite for using Global maximum meaningfully. This highlights
the critical dependency: colormap settings are only interpretable after proper artifact
rejection has been completed.

---

### Step 5: Colormap Management — Saving, Resetting, Display Options

**What is actually happening (signal perspective):** This step is primarily a workflow
management step rather than a signal processing step. However, its signal processing
relevance lies in reproducibility: publication-quality neuroimaging figures require identical
colormap settings across all figures in the same figure panel. Brainstorm's auto-save to user
preferences provides within-session consistency, but does not automatically provide
cross-session, cross-workstation, or cross-user reproducibility.

**Common mistakes:** For research workflows, the most important mistake is not documenting
the specific colormap settings (colormap name, minimum, maximum, brightness, contrast) used
for published figures. Brainstorm saves these to user preferences automatically, but user
preferences can be changed by subsequent analyses. If the colormap configuration is needed
for revision figures months after original submission, it may no longer be recoverable from
Brainstorm's preference system alone.

**Epilepsy connection:** For multi-center epilepsy research studies where figures from
different centers must be compared, documented standardized colormap settings are a
methodological requirement. The ability to export colormap configurations (or to specify
them programmatically via Brainstorm scripting — see Tutorial 28) is relevant here.

**Parameter tradeoffs:** Hiding the colorbar is appropriate for contact sheets and movie
exports where the colorbar would occupy visual space needed for the data. However, for any
figure intended for publication or scientific communication, the colorbar must be present and
must include explicit minimum, maximum, and unit labels. A figure without a colorbar provides
no interpretable information about the absolute amplitude scale and should not appear in
research publications.

---

### Step 6: Perceptually Uniform Colormaps — viridis, magma, Turbo

**What is actually happening (signal perspective):** Perceptual uniformity means that the
colormap has a linear lightness (L*) trajectory in CIELAB color space. CIELAB is a color
space designed to approximate the perceptual uniformity of human vision: equal numerical
differences in L*, a*, and b* correspond to equal perceived color differences. A colormap
that is perceptually uniform in CIELAB will produce equal visual contrast for equal data
amplitude differences, regardless of where in the amplitude range those differences occur.

The jet colormap, by contrast, has a highly non-linear L* trajectory. Its lightness peaks
in the cyan-green region (where L* is high) and drops at both the blue and red ends (where
L* is lower). This means that amplitude differences in the cyan-green range appear visually
larger than the same amplitude differences in the blue or red range — a systematic perceptual
distortion.

[EXPERT NOTE: The viscm tool (https://github.com/matplotlib/viscm) provides a diagnostic
display showing the L* trajectory of any colormap along with a simulation of how the colormap
appears to dichromatic (colorblind) observers. This tool is the standard resource for
evaluating and designing perceptually uniform colormaps.]

The specific colormaps available in Brainstorm:

- **viridis (blue-green-yellow):** Monotonically increasing L*, colorblind-safe (safe for
  deuteranopia, protanopia, and tritanopia), designed by Smith and van der Walt for matplotlib.
  Appropriate for non-negative data where zero represents absence of signal (power maps,
  connectivity maps, statistical maps with only positive values).

- **magma (black-purple-orange-white):** Also monotonically increasing L*, colorblind-safe.
  Appropriate for non-negative data; the dark-to-bright progression makes it visually
  effective for display on both white and black backgrounds, and it is particularly well suited
  for HFO power maps where the high-amplitude HFO sites should appear as the brightest regions
  against a dark background. [EXPERT NOTE: HFO analysis is for research context only. RESEARCH
  AND EDUCATION ONLY. NOT MEDICAL ADVICE.]

- **Turbo:** Google's improved rainbow colormap. Unlike jet, Turbo has a roughly monotonic
  L* trajectory and provides more uniform perceptual spacing, while retaining the full hue
  range (blue-to-red) that many audiences find intuitive. However, Turbo is not fully
  colorblind-safe — it uses the full red-green spectrum and will be misread by
  deuteranopic/protanopic observers.
  [UNCERTAIN: exact colorblind safety characterization of Turbo as implemented in Brainstorm —
  source does not address this explicitly.]

- **rwb (red-white-blue) — diverging:** Not listed in Step 6 but relevant to this discussion.
  For EEG and SEEG signed data (raw recordings, source activity with both positive and negative
  values), a diverging colormap centered at white is the appropriate choice. The rwb colormap
  ensures that zero amplitude appears as white (neutral), positive amplitudes appear in
  progressively saturated red, and negative amplitudes appear in progressively saturated blue.
  This is the standard convention in EEG source imaging.

**Common mistakes:** Using viridis or magma for signed data (data with both positive and
negative values) is a mismatch: these are sequential colormaps that map the full color range
from one extreme to the other, with no neutral midpoint. Applied to signed EEG data with
Global [-max, max] range, the zero-crossing will appear as green (mid-viridis) rather than
as a visually neutral color. This obscures the physiologically important distinction between
excitation and inhibition (or current source and sink in the case of SEEG bipolar signals).
For signed data, a diverging colormap (rwb or a custom blue-white-red) is always preferred.

**SEEG-specific notes:** SEEG data analysis involves multiple data types requiring different
colormap strategies:

- Raw SEEG bipolar recordings: signed, use rwb (diverging, [-max,max] range)
- SEEG high-gamma power: non-negative, use viridis or magma (sequential)
- SEEG HFO detection maps: non-negative event rate or power, use magma (sequential, dark
  background makes high-HFO regions visually salient) — RESEARCH CONTEXT ONLY
- SEEG statistical contrast maps (e.g., ictal vs. interictal t-statistics): signed, use
  rwb or a diverging colormap centered at zero
- SEEG connectivity maps (e.g., coherence or phase-locking value): non-negative, range 0-1,
  use viridis

[EXPERT NOTE: The above recommendations are based on standard neuroimaging visualization
conventions, not from the Brainstorm tutorial itself, which does not provide data-type-specific
colormap guidance. This is an identified content gap in the source material.]

**Epilepsy connection (RESEARCH AND EDUCATION ONLY — NOT MEDICAL ADVICE):** In epilepsy
source imaging research, the choice between perceptually uniform and non-uniform colormaps
has a direct impact on the apparent spatial extent of the epileptogenic zone. A jet colormap
applied to a source activation map may produce sharp apparent spatial boundaries between
"active" and "inactive" cortex that are artifacts of the colormap's non-linear lightness
gradient, not true discontinuities in the underlying cortical activity distribution. Because
scalp EEG and even SEEG source estimates are spatially smooth due to volume conduction and
the spatial spread of cortical synchrony, sharp spatial boundaries visible only in jet but
not in viridis should be treated as colormap artifacts.

**Parameter tradeoffs:** Sequential perceptually uniform colormaps (viridis, magma) sacrifice
the intuitive red-hot / blue-cold interpretation that many audiences associate with rainbow
colormaps. For presentations to mixed scientific/clinical audiences, Turbo provides a
compromise — it retains rainbow-like hue variation while substantially improving perceptual
uniformity relative to jet. For publications in peer-reviewed neuroscience journals, viridis
or magma are the standard recommendations for non-negative data, and a clean diverging
colormap for signed data.

---

## Key Signal Processing Concepts Introduced

**Colormap (lookup table):** A colormap is an [Nx3] matrix mapping scalar data values to
RGB display colors. In EEG/SEEG, the scalar values are neural signal amplitudes (or power,
or statistics). The colormap does not transform the data — it transforms only the visual
representation. However, because scientific interpretation of spatial patterns relies heavily
on visual pattern recognition, colormap choice has a direct effect on what researchers believe
they observe in the data.

**Perceptual uniformity (CIELAB linearity):** A colormap is perceptually uniform if equal
numerical differences in data amplitude produce equal perceived visual differences regardless
of where in the amplitude range they occur. Perceptual uniformity is evaluated in CIELAB
color space by examining the L* (lightness) trajectory of the colormap. A monotonically
increasing, nearly linear L* trajectory is the primary criterion. Non-uniform colormaps (jet,
rainbow, hsv) create systematic perceptual distortions that can produce false spatial
structure in topographic maps and source images.

**Global vs. Local maximum normalization:** The normalization strategy determines the
relationship between data amplitude and color. Global normalization is anchored to the
full-recording amplitude range and preserves amplitude-ordering relationships across time
and conditions. Local normalization is anchored to each frame independently and maximizes
visual contrast at every instant, but destroys the ability to compare amplitudes across
frames. For epilepsy research comparing ictal and interictal source activity, Global or
Custom normalization is required.

**Diverging vs. sequential colormaps:** Diverging colormaps (rwb, blue-white-red) have a
neutral midpoint color (white) that corresponds to zero amplitude and diverge symmetrically
toward two distinct endpoint colors for positive and negative amplitudes. They are appropriate
for signed data (raw EEG/SEEG recordings, source activity with both polarities, statistical
contrasts). Sequential colormaps (viridis, magma) map a single endpoint color to low values
and a different endpoint color to high values, with no neutral midpoint. They are appropriate
for non-negative data (power, coherence, event rates).

**GFP (Global Field Power):** The standard deviation of all sensor values at a given time
point. GFP is reference-independent and provides a scalar summary of the instantaneous
amplitude of the scalp potential distribution. Peaks in the GFP correspond to moments of
maximal synchronized activity across the scalp and are used to identify the optimal time
points for topographic map display. In the Brainstorm colormap tutorial context, GFP is
displayed as an overlay on the time series to guide selection of time points for topographic
map visualization.

---

## Pitfalls Specific to Epilepsy Datasets

- Using the jet colormap for source imaging of epileptic activity creates false spatial
  hotspots and sharp apparent boundaries between the putative epileptogenic zone and
  surrounding cortex. These boundaries are colormap artifacts, not data features.
  RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.

- Using Local maximum normalization when comparing ictal source maps to interictal source
  maps makes both appear equally colorful, completely masking the amplitude difference that
  defines the ictal event. This is one of the most common visualization errors in epilepsy
  source imaging research.

- Applying a sequential colormap (viridis, magma) to signed source activity data (which
  has both positive and negative values) removes the visual representation of polarity.
  Current sources and sinks — which have opposite physiological interpretations — will appear
  as different shades of the same color family rather than as visually distinct warm and cool
  colors.

- Not standardizing colormap bounds (using Custom maximum with documented values) across
  subjects, conditions, and figure panels prevents any valid visual comparison and invalidates
  group-level visual summaries.

- Failing to complete artifact rejection before setting Global maximum means that the colormap
  range will be anchored to artifact amplitudes (electrode pops, movement artifacts, muscle
  bursts) rather than the physiological signal range. All physiological activity will then be
  compressed into a narrow middle portion of the colormap.

- For HFO power maps, non-perceptually-uniform colormaps (jet) will tend to suppress the
  visual salience of HFO events in the mid-amplitude (green) range and exaggerate events in
  the cyan range, regardless of their actual power. [EXPERT NOTE: HFO analysis is
  investigational — RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.]

- Turbo colormap, while superior to jet for general neuroimaging, is not safe for
  deuteranopic or protanopic observers. For publications or presentations where colorblind
  accessibility is a requirement, viridis or magma should be used for non-negative data.

- [CONTENT GAP: The Brainstorm tutorial does not provide data-type-specific colormap
  recommendations. Researchers should consult the neuroimaging visualization literature
  (e.g., Crameri et al. 2020, Nature Communications, for an overview of perceptually uniform
  colormaps in geoscience and applied sciences) for evidence-based colormap selection.]

---

## Expert Notes on Brainstorm Implementation

- Brainstorm's per-data-type colormap system is a well-designed feature that prevents
  cross-contamination of colormap settings between fundamentally different data representations
  (anatomy vs. source activity vs. statistics). Understanding which data type category applies
  to a given figure is necessary for predictable colormap control.

- The interactive colorbar (click-and-drag for brightness/contrast) is convenient for
  exploratory viewing but introduces a risk of inadvertent settings changes. For publication
  figures, the recommended workflow is to use Custom maximum with explicitly documented bounds,
  set numerically rather than via the drag interface.

- Brainstorm's inclusion of viridis, viridis2, magma, and Turbo represents an update to
  contemporary best practices in scientific colormap design. The remaining inclusion of jet
  in the standard list is a legacy accommodation for users accustomed to it — its continued
  availability should not be interpreted as an endorsement of its use for quantitative
  scientific figures.

- The absolute values display option (mapping |data| to colors) collapses the polarity
  dimension of the signal. For EEG/SEEG recordings where signal polarity carries physiological
  meaning (current source vs. sink; depolarization direction), this option should be used
  only with explicit awareness of the polarity information being discarded.

- For programmatic control of colormaps in batch processing and scripting (Tutorial 28),
  Brainstorm provides MATLAB functions to set colormap parameters systematically.
  [CONTENT GAP: Specific function names for programmatic colormap control are not documented
  in this tutorial — refer to Tutorial 28 and Brainstorm scripting documentation.]

- Global Field Power (GFP) displayed via Extra > Show GFP provides a reference-independent
  amplitude trace useful for identifying time points where the scalp potential distribution
  has maximum spatial structure. These GFP peak time points are the optimal instants for
  topographic map display and colormap evaluation, as they represent the moments of maximum
  signal-to-noise ratio in the scalp distribution.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All claims about epilepsy source imaging, HFO detection, or epileptogenic zone identification
in this document are for research and education context only and must not be used as the basis
for clinical diagnosis or surgical planning.
