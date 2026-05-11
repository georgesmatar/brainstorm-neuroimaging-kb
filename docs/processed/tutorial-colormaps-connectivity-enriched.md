---
agent: connectivity-expert
source_tutorial: colormaps
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 18 — Colormaps

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.

---

## Connectivity Analysis Context

Tutorial 18 covers colormap configuration in Brainstorm. At first glance, colormaps are a purely
presentational concern. From a connectivity analysis standpoint, however, colormap selection is a
load-bearing scientific decision: it governs whether a reader can correctly interpret connectivity
matrices, graph-theoretic node maps, time-frequency power and coupling plots, and source-level
synchrony maps. Poorly chosen colormaps introduce perceptual artifacts that are indistinguishable
from real neural features, a problem with direct consequences for epilepsy network research where
the "signal" of interest — a high-connectivity hub or a phase-coupled oscillation — can occupy
only a narrow amplitude range within a large dynamic-range display.

This enrichment covers four connectivity-specific visualization contexts that are downstream of
Tutorial 18 colormap choices:

1. Connectivity matrices (coherence, PLV, wPLI, AEC, and similar pairwise measures)
2. Graph-theoretic node maps (degree, betweenness centrality, clustering coefficient)
3. Time-frequency representations (power spectra, PAC comodulograms, cross-frequency maps)
4. Source-level synchrony maps (spatial distribution of connectivity on cortical surfaces)

---

## Step-by-Step Expert Notes

### Step 1: Accessing Colormap Menus

**Connectivity perspective:** Brainstorm's per-data-type colormap architecture is directly
relevant to connectivity workflows because different connectivity outputs have fundamentally
different data ranges and statistical distributions:

- Coherence and PLV values are bounded on [0, 1], always non-negative, and typically
  right-skewed (most channel pairs have low coherence; a few have high).
- Directed measures such as Partial Directed Coherence (PDC) and Directed Transfer Function (DTF)
  are also bounded on [0, 1] per frequency bin but encode directional asymmetry.
- Granger causality F-statistics or log-likelihood ratios are non-negative but unbounded.
- Phase-Amplitude Coupling modulation indices (PAC-MI) are non-negative and typically very small
  in absolute terms (on the order of 10^-3 to 10^-2), so the colormap range must be set tightly.
- Graph-theoretic node metrics (betweenness centrality, degree, clustering coefficient) are
  non-negative scalars and may span several orders of magnitude across a network.

Because these data types differ so strongly in their statistical properties, accessing the
colormap through the per-figure popup — rather than the global Colormaps menu — is especially
important in connectivity workflows. A change made through the global menu risks overwriting
carefully tuned settings for a different connectivity measure type.

**Volume conduction / reference note:** Not directly applicable to colormap access, but worth
noting that when multiple figures are open simultaneously for volume-conduction-corrected measures
(e.g., imaginary coherence alongside raw coherence), the global colormap change will alter both
displays together, which may produce misleading side-by-side comparisons if the two measures have
different natural ranges.

**Epilepsy network application:** In epilepsy network analyses, researchers frequently need to
display ictal and interictal connectivity matrices from the same patient in adjacent figures for
comparison. The per-data-type colormap architecture means a single change to the "connectivity"
colormap type will apply to both simultaneously, which is desirable for within-modality
comparison and undesirable when ictal and interictal measures are on different scales.

**Graph theory integration:** Not applicable to this step.

---

### Step 2: Configuring Standard Color Arrays

**Connectivity perspective:** The choice of colormap name determines how readers perceive
connectivity strength. For connectivity matrices and brain network graphs, there are strong
scientific reasons to prefer specific colormap families:

**Sequential colormaps (viridis, magma)** are appropriate for non-negative, bounded connectivity
measures: coherence [0, 1], PLV [0, 1], wPLI [0, 1], AEC (Pearson r, typically reported as
absolute values in functional connectivity contexts). These measures have a meaningful zero
(no connectivity) and increase toward a maximum (perfect synchrony), matching the visual flow
of a sequential colormap from dark (low) to bright (high).

**Diverging colormaps (rwb — red-white-blue)** are appropriate for signed measures: raw Pearson
correlation of amplitude envelopes (AEC with sign retained, range [-1, +1]), Granger causality
asymmetry indices (GC(X→Y) - GC(Y→X)), or contrast statistics (group difference in coherence,
t-statistic maps). For these measures, the colormap midpoint (white in rwb) should be anchored
at zero, which requires using the [-max, max] range option described in Step 4.

**The jet colormap problem for connectivity matrices:** The jet (rainbow) colormap creates
perceptual banding — artificial sharp color boundaries that do not correspond to data
boundaries — at approximately 25%, 50%, and 75% of the data range. In a coherence matrix where
the interesting range may span only 0.1 to 0.4 (low but non-trivial synchrony), these artificial
boundaries can make moderate-coherence channel pairs appear categorically different from one
another when they are not. This directly undermines the detection of genuine network structure.
Research suggests [CITATION NEEDED: perceptual uniformity in neuroimaging colormaps] that
published connectivity results using jet may have overstated the visual salience of network hubs.

**Volume conduction / reference note:** Volume conduction affects raw coherence and PLV by
inflating apparent connectivity at zero phase lag. The coloring problem compounds this: if jet
is used and the volume conduction artifact concentrates in the mid-range of the display, the
artificial perceptual boundaries of jet may make volume-conduction-inflated values appear
categorically distinct from true long-range connectivity values, leading to spurious "network
structure." Imaginary coherence and wPLI, which suppress zero-lag coupling, narrow the dynamic
range of displayed values (because artifactual zero-lag inflation is removed), making perceptual
uniformity even more critical for the remaining small dynamic range.

**Epilepsy network application:** Research suggests that in epilepsy source connectivity studies,
the epileptic network may show coherence elevations of only 0.05 to 0.15 above background
[UNCERTAIN: specific numerical range depends on frequency band, contact spacing, and patient
population]. Such small elevation spans are highly vulnerable to rainbow colormap banding
artifacts. Using viridis or magma ensures that this narrow but clinically meaningful range is
represented with equal visual weight per unit of connectivity change.

**Graph theory integration:** For graph-theoretic node maps displayed on cortical surfaces, the
colormap encodes a node metric (e.g., betweenness centrality). Because betweenness centrality
distributions are typically highly skewed (a few hub nodes dominate), the effective dynamic
range is compressed at the low end. A perceptually uniform sequential colormap (viridis, magma)
will represent the hub-vs-non-hub contrast more faithfully than jet, where the hubs may happen
to land on a bright yellow or cyan band regardless of their actual quantitative difference from
moderate-centrality nodes.

---

### Step 3: Creating Custom Color Arrays

**Connectivity perspective:** Custom colormaps are warranted in several connectivity-specific
scenarios:

**PAC comodulograms:** Phase-Amplitude Coupling is visualized as a 2D matrix where rows are
phase-frequency bins and columns are amplitude-frequency bins, with cell color encoding the
Modulation Index (MI). PAC MI values are non-negative and extremely small in absolute terms.
A custom colormap that uses 64 or more discrete steps concentrated in the expected MI range
(e.g., 0 to 0.01) provides better discrimination than a generic colormap scaled to [0, 1].
[EXPERT NOTE: Squeezing the full colormap range to [0, 0.01] using the Custom Maximum method
is preferable to creating a custom colormap for this purpose, but awareness of the numerical
range is essential regardless.]

**Epileptogenicity Index maps:** The Epileptogenicity Index (EI, Bartolomei et al.)
[CITATION NEEDED: Bartolomei F et al., original EI paper] is a non-negative measure, typically
normalized to [0, 1] or [0, 2] depending on implementation, with a threshold (commonly 0.4)
distinguishing epileptogenic from non-epileptogenic regions. A custom diverging colormap that
places a perceptual boundary precisely at the threshold value — for example transitioning from
cool colors below threshold to warm colors above — can make the threshold-crossing visually
unambiguous. This must be explicitly labeled as a visualization aid rather than a diagnostic
boundary, as the EI threshold is investigational.

**Connectivity asymmetry maps:** For directed connectivity displayed as asymmetry
(GC(X→Y) - GC(Y→X) per node pair), a custom three-color diverging map (blue = net receiver,
white = symmetric, red = net driver) with anchor at zero can clarify the directionality pattern
of the putative seizure onset zone. [EXPERT NOTE: Interpreting Granger causal asymmetry as
identifying seizure drivers is investigational and has not been validated for clinical use.]

**Volume conduction / reference note:** Custom colormaps do not mitigate volume conduction
artifacts. If a custom colormap is designed to highlight specific connectivity ranges, and those
ranges happen to be contaminated by volume conduction, the custom colormap will enhance, not
suppress, the artifact.

**Epilepsy network application:** Custom colormaps for EI threshold visualization should be
explicitly documented in publication methods sections, as the choice of colormap threshold
position can influence reader interpretation of which regions are "epileptogenic."

**Graph theory integration:** The graph is defined as: nodes = cortical parcels or electrode
contacts; edges = pairwise connectivity measure (coherence, PLV, etc.) above a threshold;
node color = node-level graph metric (degree, betweenness centrality, clustering coefficient).
Custom colormaps for node color should be validated against the actual distribution of the metric
in the specific dataset, since graph metric distributions depend on network density (threshold
choice) and are not fixed across datasets.

---

### Step 4: Color Mapping — Minimum/Maximum Bounds

**Connectivity perspective:** The choice between Global, Local, and Custom maximum methods maps
directly onto fundamental questions in connectivity analysis:

**Global maximum for connectivity matrices:** When comparing connectivity matrices across two
conditions (e.g., ictal vs. interictal, or pre-seizure vs. baseline), Global maximum across
the combined dataset is mandatory. Using Local maximum would rescale each matrix to its own
range, making a low-connectivity interictal matrix appear visually indistinguishable from a
high-connectivity ictal matrix. This is equivalent to the misleading normalization problem in
fMRI connectivity where within-condition z-scoring obscures between-condition differences.

**Custom maximum for PAC:** For PAC Modulation Index comodulograms, Custom maximum is strongly
recommended because the expected MI range is data-dependent and typically far below 1.0. The
default [0, 1] range used by Local or Global settings will compress all PAC signal into the
bottom few percent of the colormap, rendering the comodulogram nearly uniform in color.
[EXPERT NOTE: Typical PAC MI values in human EEG/SEEG during interictal periods are on the
order of 10^-3 to 10^-2. Ictal PAC MI values may be one to two orders of magnitude higher.
These are approximate figures; actual values depend heavily on recording modality, epoch length,
and frequency resolution. [UNCERTAIN: authoritative published range for ictal vs. interictal
PAC MI in SEEG]]

**Symmetrical vs. asymmetrical range for signed connectivity measures:**
- Coherence: always use [min, max] with min = 0, since coherence is non-negative.
- PLV, wPLI, AEC (absolute): use [min, max] with min = 0.
- Pearson AEC (signed): use [-max, max] to center white at zero.
- Granger causality asymmetry index: use [-max, max] to center white at zero, enabling
  visual discrimination of net drivers (positive values, warm colors) from net receivers
  (negative values, cool colors).
- PDC/DTF normalized values: use [0, 1] with Global maximum across the frequency range of
  interest for within-subject comparison, or Custom maximum for cross-subject comparison.

**Formula context:** The color lookup formula from the tutorial:

```
color_index = round((value - minimum) / (maximum - minimum) * (N-1)) + 1
```

For a connectivity matrix with coherence values in [0.05, 0.35] and a Local maximum applied,
minimum = 0.05 and maximum = 0.35. A channel pair with coherence 0.20 maps to color index
round((0.20 - 0.05) / (0.35 - 0.05) * (N-1)) + 1 = round(0.5 * (N-1)) + 1, which is the
colormap midpoint. With Global maximum across a dataset where maximum coherence is 0.80,
the same 0.20 value maps to round((0.20 - 0) / 0.80 * (N-1)) + 1 = round(0.25 * (N-1)) + 1,
which is the first quartile of the colormap — a much darker color. This illustrates concretely
why Local and Global give qualitatively different impressions of the same connectivity value.

**Volume conduction / reference note:** Volume conduction inflates coherence and PLV toward 1.0
for nearby electrode pairs. If Global maximum is used and several nearby pairs have near-unity
coherence due to volume conduction, the remaining dynamic range of the colormap is compressed
into the lower coherence values, making genuine long-range connectivity differences visually
indistinguishable. This is a strong argument for either: (a) using imaginary coherence or wPLI
(which suppress zero-lag volume conduction), or (b) using Custom maximum set below the
volume-conduction-inflated ceiling.

**Epilepsy network application:** Studies investigating ictal network evolution over time require
Global maximum across the entire ictal recording, so that the ramping-up of synchrony during
seizure propagation is visually represented as a progression through the colormap rather than
as a static "always maximal" display. Local maximum during ictal analysis would make pre-ictal
and ictal connectivity matrices appear equally colorful, obscuring the connectivity surge that
may characterize seizure onset zone activity.

**Graph theory integration:** When displaying time-evolving graphs (e.g., pre-ictal to ictal
changes in betweenness centrality at each node), Global maximum across all time windows is
required for valid visual comparison of hub emergence or hub dissolution over the seizure
timeline.

---

### Step 5: Colormap Management — Saving, Resetting, Display Options

**Connectivity perspective:** For multi-subject or multi-session connectivity studies, saved
colormap preferences enforce visual consistency across all figures, which is a prerequisite for
valid side-by-side comparisons in publications. Specifically:

- If two subjects' connectivity matrices are presented side-by-side with different colormap
  scales (due to inadvertent Local maximum being applied to one), a reader will incorrectly
  infer that one subject has higher connectivity than the other.
- Custom maximum values used for PAC comodulograms should be documented in the methods section
  since they directly affect the visual interpretation of coupling strength.
- Hiding the colorbar (for contact sheets and movie exports) is acceptable only if the scale
  is explicitly reported in the figure caption or methods section.

**Epilepsy network application:** Consistent saved colormap settings are particularly important
when presenting connectivity data for multiple patients in a research cohort, as inter-patient
visual comparisons are only valid when the color scale is identical.

**Graph theory integration:** Not applicable to this step beyond general consistency requirements.

---

### Step 6: Perceptually Uniform Colormaps — viridis, magma, Turbo

**Connectivity perspective:** Perceptual uniformity is not merely an aesthetic preference — it
is a scientific validity requirement for connectivity visualization. The underlying reason:

Perceptual uniformity means that a connectivity difference of 0.05 in coherence is represented
by the same perceived color difference whether the underlying coherence is 0.10 (low) or 0.50
(moderate). Non-uniform colormaps (jet) violate this: a 0.05 coherence change near the
blue-cyan transition (~0.25 range) appears far more dramatic than the same 0.05 change near
the green region (~0.50 range). This creates false impressions of where in the connectivity
matrix the most "significant" changes are occurring.

**Colormap recommendations by connectivity measure type:**

| Measure | Data range | Recommended colormap | Rationale |
|---|---|---|---|
| Coherence | [0, 1] | viridis or magma | Sequential, perceptually uniform |
| PLV | [0, 1] | viridis or magma | Sequential, perceptually uniform |
| wPLI | [0, 1] | viridis or magma | Sequential; note wPLI may have smaller effective range than PLV |
| Imaginary coherence | [0, 1] | viridis | Sequential; typically lower range than raw coherence |
| AEC (absolute) | [0, 1] | viridis | Sequential |
| AEC (signed) | [-1, +1] | rwb with [-max,max] | Diverging; center white at zero |
| Granger causality | [0, ∞) | magma with Custom max | Sequential; highly right-skewed |
| PDC / DTF | [0, 1] | viridis | Sequential |
| PAC MI | [0, ~0.01] | magma with Custom max | Sequential; extremely compressed range |
| EI (Bartolomei) | [0, ~1] | magma or custom threshold | Sequential; consider threshold-marked custom map |
| Betweenness centrality | [0, ∞) | magma with Custom max | Sequential; hub nodes drive upper range |
| T-statistic (group contrast) | symmetric | rwb with [-max,max] | Diverging |

**Colorblind accessibility in connectivity research:** viridis is colorblind-safe (verified for
deuteranopia and protanopia). Turbo is not fully colorblind-safe, and its use in connectivity
matrices intended for publication should be considered carefully. The rwb (red-white-blue)
diverging colormap used for signed connectivity measures is not colorblind-safe and should be
supplemented with explicit numerical annotations or alternative encodings in published figures.
[CONTENT GAP: Brainstorm does not appear to offer a colorblind-safe diverging colormap
equivalent to the ColorBrewer RdBu scheme; this may require a custom colormap.]

**Mathematical basis of perceptual uniformity in CIELAB color space:** The CIELAB (L*a*b*)
color space is designed so that Euclidean distance between two color coordinates corresponds
to perceived color difference (Delta-E). A colormap has perceptual uniformity if and only if
equal increments along the colormap index produce equal Delta-E distances. viridis and magma
were designed using the viscm tool (https://github.com/matplotlib/viscm) to minimize
non-uniformity of Delta-E along the colormap path. Jet has highly variable Delta-E per step,
with peaks near the blue-cyan and yellow-red transitions — precisely where it introduces false
perceptual features.

**Volume conduction / reference note:** Perceptually uniform colormaps do not suppress volume
conduction artifacts in the data, but they ensure that volume-conduction-inflated connectivity
values near zero phase lag are not additionally visually exaggerated by colormap non-uniformity.
When imaginary coherence or wPLI is used (which suppresses zero-lag artifacts), the resulting
connectivity maps typically have a narrower dynamic range. Perceptually uniform colormaps are
especially important in this case because small but genuine connectivity differences must be
distinguishable within a compressed range.

**Epilepsy network application:** Research suggests [CITATION NEEDED: systematic comparison of
colormap choices in epilepsy network visualization] that the choice of jet vs. viridis in
epilepsy source connectivity maps can alter the perceived location and extent of the
"high-connectivity hub" region, potentially shifting the apparent seizure onset zone estimate by
several centimeters on a cortical surface display. This underscores that colormap selection in
epilepsy network research is not cosmetic — it is a methodological choice with potential
consequences for research conclusions. [EXPERT NOTE: This concern is theoretical; a systematic
published comparison specific to epilepsy network maps has not been confirmed in this review
— it requires verification.]

---

## Key Connectivity Concepts Introduced

| Metric / Concept | Formula or Definition | Limitations | Epilepsy network use |
|---|---|---|---|
| Coherence | Cxy(f) = |Sxy(f)|² / (Sxx(f)·Syy(f)); range [0,1] | Volume conduction inflates; common reference inflates; linear only | Interictal and ictal network mapping; SOZ connectivity profiles |
| Imaginary coherence | Im(Cxy(f)); immune to zero-lag coupling | Underestimates genuine synchrony at near-zero phase lag | Volume-conduction-robust connectivity maps in scalp EEG epilepsy |
| PLV | PLV = |⟨e^{i(φx(t)-φy(t))}⟩_t|; range [0,1] | Volume conduction problem; common reference problem | Seizure-phase synchrony; propagation network mapping |
| wPLI | Weighted phase lag index; weights by |Im(Cxy)|; range [0,1] | Less biased than PLI but still affected by indirect pathways | Robust synchrony in scalp EEG; ictal propagation |
| PAC / Modulation Index | Tort MI = KL-divergence of phase-binned amplitude; range [0, ~0.01] in typical EEG | Sensitive to artifact; requires long epochs; artifact PAC can mimic genuine coupling | Theta/gamma and theta/HFO PAC may mark epileptogenic tissue [CITATION NEEDED] |
| Betweenness centrality | BC(v) = sum over s≠v≠t of (shortest paths through v) / (total shortest paths s→t) | Depends on edge threshold; sensitive to network density | Hub hypothesis: SOZ nodes show elevated betweenness centrality [EXPERT NOTE: investigational] |
| Epileptogenicity Index (EI) | Time-frequency measure of how early and strongly a region recruits ictal activity (Bartolomei et al.) [CITATION NEEDED: original paper] | Threshold choice is empirical; validated in specific center; replication variable | Highest EI nodes are putative SOZ; colormap threshold visualization aids interpretation |
| Perceptual uniformity | Equal data differences → equal perceived color differences; linear L* in CIELAB space | Does not address data quality; does not suppress artifacts | Ensures connectivity matrix features are not perceptual artifacts of colormap choice |

---

## Multimodal Connectivity Integration Notes

Colormap configuration becomes especially critical when functional and structural connectivity
are displayed together for the same patient or cohort:

**Functional-structural overlay:** Structural connectivity (tractography-based, FA-weighted edge
weights) and functional connectivity (coherence, PLV) can be displayed as separate matrices or
overlaid on the same cortical surface. Because FA values [0, 1] and coherence values [0, 1]
occupy the same numerical range but encode different phenomena, using the same colormap and
scale for both creates a false impression of correspondence. Best practice is to use distinct
colormaps (e.g., viridis for functional, magma for structural) with explicitly labeled separate
colorbars.

**Graph metric comparison across modalities:** When comparing betweenness centrality derived from
functional connectivity networks (MEG coherence) with betweenness centrality derived from
structural connectivity networks (diffusion tractography), the numerical ranges of centrality
values may differ substantially because structural and functional graphs have different density
distributions. Using Global maximum across both networks would compress whichever has the lower
hub centrality into an undifferentiated dark color. Custom maximum per modality, with explicit
documentation of the scale values, is the recommended approach.

**Time-frequency connectivity maps:** PAC comodulograms and cross-frequency coherence maps
(Tutorial 24) require careful custom colormap scaling because: (a) the MI range is extremely
small in absolute terms; (b) baseline PAC and ictal PAC may differ by one to two orders of
magnitude; (c) if Global maximum is applied across ictal and interictal epochs together, the
interictal comodulogram will appear uniformly dark, obscuring any baseline coupling structure.
The recommended approach is to use separate Custom maximum values for interictal and ictal
epochs, document both scales explicitly, and compare them quantitatively rather than visually.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All epilepsy network claims are investigational research findings and require integration
with full clinical evaluation by qualified teams before any clinical use.
