# Technical Companion: Tutorial 18 — Colormaps

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Tutorial 16 (Averaging), Tutorial 17 (Explore Recordings), Tutorial 3 (Explore Anatomy); basic familiarity with scalar data visualization; introductory color science helpful but not required
> **Source:** [Brainstorm Tutorial 18 — Colormaps](https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps)
> **Medical disclaimer:** Research and education only. Not medical advice. Epilepsy diagnosis and surgical planning require qualified medical professionals.

---

## Overview

Tutorial 18 introduces colormap configuration in Brainstorm, a step that occupies an apparently mundane place in the analysis pipeline — after the data have been processed and before figures are exported — but that carries significant scientific and methodological weight. A colormap is the function that converts a scalar data value (source amplitude, coherence, FA, statistical t-score) into a display color. That conversion is the final transformation between a computed neural quantity and the visual judgment a researcher makes when interpreting an image. Because scientific interpretation of spatial patterns is dominated by visual pattern recognition, a non-linear or misapplied colormap does not merely look unappealing: it can suppress genuine signal, exaggerate noise, and produce apparent spatial structure that is entirely an artifact of the colormap rather than a feature of the data. This document provides the mathematical, perceptual, and neurophysiological foundations behind colormap design, explains the significance of the Global/Local/Custom amplitude mapping decision, describes the properties of the perceptually uniform colormaps now available in Brainstorm, and connects these decisions to their consequences in EEG, SEEG, MRI, and connectivity visualization for epilepsy research.

---

## Mathematical Foundations

### The Colormap Data Structure

**The problem:** How does Brainstorm convert a floating-point data value into a pixel color on screen?

**Mathematical formulation:**

A colormap is an N×3 matrix C where each row i is an RGB triple:

```
C[i] = [R_i, G_i, B_i],   R_i, G_i, B_i ∈ [0, 1],   i = 1, …, N
```

The scalar data value v is mapped to a colormap index k by:

```
k = round( (v - v_min) / (v_max - v_min) × (N - 1) ) + 1
```

The display color for value v is then C[k].

| Variable | Definition | Units/Range |
|---|---|---|
| v | Scalar data value to be displayed | Data-dependent (fT, µV, AU, etc.) |
| v_min | Minimum of the data-to-color mapping | Same as v |
| v_max | Maximum of the data-to-color mapping | Same as v |
| N | Number of discrete colors in the lookup table | Positive integer, typically 64–256 |
| k | Colormap row index for value v | Integer in [1, N] |
| C[k] | RGB triple assigned to color index k | [0,1]^3 |

**Derivation sketch:** The formula is a linear normalization: it maps the closed interval [v_min, v_max] onto the integer index range [1, N]. Values below v_min all map to index 1 (the first color); values above v_max all map to index N (the last color). This is a saturating piecewise linear function with clipping at both ends.

**Interpretation:** Any scalar field — neural source amplitude, connectivity strength, FA, statistical contrast — can be displayed spatially by applying this lookup to every map position. The displayed image faithfully represents the data only if (a) the colormap has perceptual uniformity (equal data differences produce equal perceived color differences) and (b) v_min and v_max are chosen to represent the scientifically meaningful range of the data.

---

### Brightness and Contrast as Linear Rescaling

**The problem:** How do the Brainstorm brightness and contrast sliders modify the color mapping?

**Mathematical formulation:**

Let b denote the brightness parameter (range −80 to +80, default 0) and c the contrast parameter (same range). The effective mapping bounds are modified as:

```
v_min' = v_min + b × (v_max - v_min) / 160
v_max' = v_max + b × (v_max - v_min) / 160

v_range = v_max' - v_min'
v_min'' = center(v') - v_range × (1 + c/80) / 2
v_max'' = center(v') + v_range × (1 + c/80) / 2
```

[UNCERTAIN: exact Brainstorm internal formula — the qualitative behavior (brightness shifts center, contrast scales range) is confirmed by the tutorial source, but the precise parametric form is not documented in the tutorial itself. The above is a representative formulation consistent with the described behavior.]

| Variable | Definition | Units/Range |
|---|---|---|
| b | Brightness parameter | −80 to +80 |
| c | Contrast parameter | −80 to +80 |
| v_min', v_max' | Brightness-adjusted bounds | Same as data |
| v_min'', v_max'' | Contrast-adjusted bounds after brightness | Same as data |

**Interpretation:** Brightness moves the center of the color mapping: positive brightness maps mid-range data values to brighter colors. Contrast widens or narrows the effective data range: positive contrast compresses the range, so that more data values saturate at the endpoint colors; negative contrast expands the range, spreading data differences across more of the colormap. For signed EEG data displayed with the [-max, max] symmetric range, inadvertent non-zero brightness will shift the apparent zero-crossing away from the neutral midpoint color, systematically misrepresenting the polarity of the signal.

---

### Global, Local, and Custom Maximum: Normalization Strategies

**The problem:** What values of v_min and v_max should be used?

**Mathematical formulation:**

Three strategies determine v_min and v_max:

```
Global:
  v_max = max|data(t, x)|  over all time points t and all spatial positions x in the file
  For [-max, max]:  v_min = -v_max,  v_max = +v_max
  For [min, max]:   v_min = min(data),  v_max = max(data)

Local:
  v_max(t) = max|data(t, x)|  for only the currently displayed time frame t
  v_min(t), v_max(t) recomputed at each frame

Custom:
  v_min = user-specified constant
  v_max = user-specified constant
  (Range option [-max,max] / [min,max] is ignored)
```

| Variable | Definition | Units/Range |
|---|---|---|
| data(t, x) | Data value at time t and spatial position x | Data-dependent |
| v_max | Maximum bound used in color lookup | Same as data |
| v_min | Minimum bound used in color lookup | Same as data |

**Derivation sketch:** Global maximum anchors the colormap to the full-file amplitude envelope. Under the [-max, max] symmetric option, Global ensures that the neutral midpoint color (white in a diverging colormap) always corresponds to zero amplitude regardless of time. Local maximum is an adaptive normalization that maximizes the visual contrast at every displayed instant by using the full colormap range for every frame.

**Interpretation:** The choice between Global and Local is not cosmetic — it determines whether amplitude comparisons across time points or conditions are visually valid. A concrete example from the connectivity enrichment file illustrates this: a channel pair with coherence 0.20 in a dataset where maximum coherence is 0.80 maps to the first quartile of the colormap under Global (a dark color, correctly representing moderate connectivity), but to the midpoint under Local (a mid-range color, incorrectly suggesting average connectivity even though the value is one-quarter of the maximum). This difference has direct consequences in epilepsy research where the key question is whether ictal activity is genuinely larger than interictal background.

---

### Perceptual Uniformity: The CIELAB Criterion

**The problem:** Why do some colormaps produce false spatial structure in neuroimaging data?

**Mathematical formulation:**

Human color perception is governed by three opponent channels: lightness L*, green-red a*, and blue-yellow b*. The CIELAB color space transforms the non-linear RGB cube into a space designed so that Euclidean distance approximates perceived color difference (ΔE):

```
ΔE = sqrt( (ΔL*)² + (Δa*)² + (Δb*)² )
```

A colormap is perceptually uniform if and only if equal increments along the colormap index produce equal ΔE. Formally, for a colormap parameterized by normalized position s ∈ [0, 1]:

```
d(ΔE) / ds = constant
```

The L* trajectory of the colormap — L*(s) as a function of colormap position — is the primary diagnostic: a monotonically linear L*(s) is the necessary (but not sufficient) condition for perceptual uniformity.

| Variable | Definition | Units/Range |
|---|---|---|
| L* | CIELAB lightness channel | [0, 100] |
| a* | CIELAB green-red channel | approximately [−128, +128] |
| b* | CIELAB blue-yellow channel | approximately [−128, +128] |
| ΔE | Perceived color difference (Delta-E) | Dimensionless; ΔE ≈ 1 is just-noticeable difference |
| s | Normalized colormap position | [0, 1] |

**Derivation sketch:** The CIELAB space is defined by applying a cube-root nonlinearity to the XYZ tristimulus values (themselves derived from linear RGB via a 3×3 matrix transform from the CIE 1931 standard observer). The opponent channels were designed to match the psychophysical opponent-process theory of color vision, in which cone signals are recombined into lightness, chromatic red-green, and chromatic yellow-blue channels at the retinal ganglion cell level. For a full derivation see Wyszecki and Stiles, "Color Science: Concepts and Methods," (Wiley, 2000) [CITATION NEEDED: full bibliographic entry].

**Interpretation:** The jet colormap has a highly non-linear L* trajectory — its lightness peaks in the cyan-green region (~L* = 80) and falls at both the blue end (~L* = 30) and the red end (~L* = 50). This means that equal data amplitude differences in the cyan-green range appear visually larger (higher ΔE) than the same differences in the blue range. In practice, this creates apparent sharp spatial boundaries and focal "hotspots" in topographic maps and source images at positions that correspond to the jet colormap's steep L* transitions, not to real features of the data.

By contrast, viridis and magma were designed using the viscm tool to have monotonically increasing, nearly linear L* trajectories. The viscm tool numerically optimizes the colormap path in CIELAB space to minimize deviations from a constant ΔE/Δs while also satisfying colorblind safety constraints. [UNCERTAIN: exact optimization criterion used in the specific viridis/magma implementations bundled with Brainstorm]

---

### Custom Colormap Generation via RGB Interpolation

**The problem:** How does Brainstorm construct a custom colormap from user-specified key colors?

**Mathematical formulation:**

Given K key colors at positions p_1 < p_2 < … < p_K (normalized to [0, 1]) with associated RGB values [R_k, G_k, B_k], the colormap value at position s is:

```
For each channel c ∈ {R, G, B}:
  color_c(s) = interp1([p_1, …, p_K], [c_1, …, c_K], s, 'linear')
```

where `interp1(…, 'linear')` is piecewise linear interpolation, performed independently for each channel.

| Variable | Definition | Units/Range |
|---|---|---|
| K | Number of key color control points | Positive integer ≥ 2 |
| p_k | Normalized position of key color k | [0, 1] |
| c_k | Channel value (R, G, or B) at key color k | [0, 1] |
| s | Normalized colormap position | [0, 1] |

**Interpretation:** Linear RGB interpolation does not guarantee perceptual uniformity. Two colors equidistant in RGB space can produce very different perceived lightness increments, because the relationship between linear RGB values and L* is non-linear (governed by the cube-root transformation in CIELAB). A custom colormap created by specifying only two control points (e.g., blue and red) will pass through unsaturated purple at the midpoint — a perceptually indistinct region that may render the zero-crossing of a signed signal visually ambiguous. For diverging colormaps representing signed EEG or SEEG data, the center anchor color (white or light gray) should always be explicitly specified as a third key control point.

---

## Signal Processing and Neuroimaging Concepts

### Diverging vs. Sequential vs. Qualitative Colormaps

**What they are:**

- **Sequential colormaps** (viridis, magma, gray, bone): progress monotonically from a low-value endpoint color to a high-value endpoint color. No neutral midpoint. Appropriate for non-negative quantities where zero represents absence of signal (source power, coherence, FA, absolute amplitude).

- **Diverging colormaps** (rwb — red-white-blue; blue-white-red): have a neutral midpoint color (white) anchored at zero, with saturated colors at both extremes for positive and negative values. Appropriate for signed data with a meaningful zero crossing (raw EEG/SEEG recordings, signed source amplitude, statistical t-maps, group-difference maps).

- **Qualitative colormaps** (FreeSurfer LUT, custom discrete maps): use perceptually distinct, non-ordered hues for categorical data with no quantitative ordering (parcellation labels, electrode contact tissue-type labels). Not addressed by the colormap tutorial but important context for Brainstorm anatomy displays.

**Why Brainstorm implements per-data-type colormaps:** Brainstorm maintains independent colormap configurations for anatomy, EEG recordings, MEG recordings, source estimates, statistical maps, and time-frequency representations. This separation prevents colormap settings optimized for one data type (e.g., a sequential map for source amplitude) from being inappropriately applied to a fundamentally different data type (e.g., signed statistical contrasts) when both are visible simultaneously. Understanding which data type category governs a given figure is a prerequisite for predictable colormap control.

**Key parameters and their effect:**

| Parameter | Effect | Tradeoff |
|---|---|---|
| Colormap name | Determines the [Nx3] RGB lookup table; changes hue range, lightness trajectory, and diverging/sequential character | Perceptually uniform (viridis, magma) vs. intuitive rainbow (jet, Turbo); colorblind safety varies |
| Maximum method | Determines v_min and v_max | Global preserves amplitude comparisons; Local maximizes momentary contrast; Custom is most reproducible |
| Range option ([-max,max] vs. [min,max]) | Determines whether the neutral midpoint color anchors to zero | Use [-max,max] for signed data, [min,max] for non-negative data |
| Brightness | Shifts the center of the mapping | Risk of displacing zero-crossing from neutral color in signed data |
| Contrast | Scales the effective data range | High contrast suppresses extremes but loses discrimination in mid-range |
| Absolute values | Maps |data| rather than data | Discards polarity — appropriate only when sign carries no information |

**Edge cases:**

- When an artifact (electrode pop, muscle burst) dominates the data, Global maximum anchors to the artifact amplitude and compresses all physiological activity into the bottom of the colormap. Pre-artifact-rejection is a prerequisite for using Global maximum meaningfully.

- For PAC Modulation Index comodulograms, the MI values are typically in the range 10⁻³ to 10⁻² — far below 1.0. Global maximum applied to an ictal epoch where MI is 10⁻¹ will compress all interictal MI variation into an undifferentiated dark region. Custom maximum set to the relevant physiological range is required.

- For structural connectivity matrices (tractography-derived streamline counts), the distribution is highly skewed: most parcel pairs have near-zero connectivity, a few have very high counts. Local or Global maximum in such a skewed distribution maps nearly all pairs to the dark region of the colormap. Log-scale display (Custom maximum with log-transformed data) is a common alternative.

---

### Global Field Power (GFP) as a Colormap Guide

**What it is:** GFP is the standard deviation of all sensor values at a given time point:

```
GFP(t) = sqrt( (1/M) × sum_{m=1}^{M} (V_m(t) - mean_m(V(t)))^2 )
```

where M is the number of sensors and V_m(t) is the signal at sensor m at time t.

**Why it matters for colormap setting:** GFP peaks correspond to moments when the scalp potential distribution has maximum spatial structure and maximum signal-to-noise ratio. These are the optimal time points for evaluating a topographic colormap display — not arbitrary time points where the data may be near zero (and a Global maximum colormap will appear nearly uniform). Displaying GFP via Extra > Show GFP in Brainstorm provides a reference-independent guide for selecting the time points at which the colormap will be most informative.

---

## Brainstorm Implementation Details

**Internal data organization:** Brainstorm stores colormap preferences in user preference files (not in the protocol folder itself). Colormap settings are therefore not transferred when a protocol is exported and re-imported on a different workstation. For multi-site or multi-user studies, colormap configurations must be explicitly documented and re-applied at each workstation.

**Per-data-type colormap categories recognized by Brainstorm:**

| Category name | Data types it governs |
|---|---|
| anatomy | MRI volumes, cortical surfaces, atlas overlays |
| EEG | Scalp EEG sensor recordings and topographies |
| MEG | MEG sensor recordings and topographies |
| sources | Source amplitude and power maps (Tutorial 22–23) |
| stat | Statistical maps (Tutorial 26) |
| time | Time axis displays |
| time-frequency | Spectrogram and PAC comodulogram displays (Tutorial 24) |

**Naming conventions:** Brainstorm's built-in colormap names (bone, gray, jet, rwb, viridis, viridis2, magma, Turbo) are passed to MATLAB's colormap system. Custom colormaps are stored under user-defined string names in Brainstorm preferences and persist across sessions on the same workstation.

**Interactive colorbar behavior:** The colorbar displayed on each figure is interactive: dragging up/down adjusts brightness, dragging left/right adjusts contrast. This provides fast exploratory adjustment but introduces risk of inadvertent settings changes. For publication figures, using the numerical Custom maximum interface rather than the drag interaction prevents reproducibility failures.

**Brainstorm scripting implications:** Colormap parameters can be controlled programmatically via Brainstorm scripting (Tutorial 28), enabling batch-consistent colormap settings across all subjects in a study. [CONTENT GAP: Specific MATLAB function calls for programmatic colormap control are not documented in this tutorial. Refer to Tutorial 28 and the Brainstorm scripting API documentation.]

**Double-click reset behavior:** Double-clicking on the colorbar in any figure resets the colormap for that data type to Brainstorm defaults. This is the fastest recovery mechanism after inadvertent changes but is also a destructive action if applied unintentionally during calibrated sessions.

---

## Limitations and Assumptions

### Color Lookup Table (Linear Normalization)

| Assumption | What it means | When it breaks |
|---|---|---|
| Linear scaling is appropriate | The mapping from data value to color index is linear; equal data intervals map to equal numbers of colormap steps | When data is log-normally distributed (e.g., power, connectivity matrices); a log transformation or Custom maximum with log-transformed data is more appropriate |
| N discrete steps are sufficient | The 64–256 rows of the lookup table provide adequate color resolution | Very large dynamic range data; Mach banding artifacts may appear at colormap step boundaries with small N |
| v_min and v_max are known a priori for Custom | Custom maximum requires the researcher to know the physiologically meaningful range | New data types or first-pass analyses where the expected range is unknown |

### Perceptually Uniform Colormaps

| Assumption | What it means | When it breaks |
|---|---|---|
| Human vision follows CIELAB uniformity | ΔE in CIELAB approximates perceived color difference for all observers | Individual color vision variability; illumination conditions; display calibration differences |
| Display is properly calibrated | The RGB values in the colormap correspond to the intended CIELAB values only on a calibrated, gamma-corrected display | Uncalibrated monitors (common in lab environments); projection systems; screenshots printed on uncharacterized printers |
| Turbo is a sufficient jet replacement | Turbo provides approximately monotonic L* | Turbo is not fully colorblind-safe; see Colorblind Accessibility |

### Global Maximum

| Assumption | What it means | When it breaks |
|---|---|---|
| The maximum value in the file is a physiological signal | The global maximum anchors the colormap to the true maximum neural event | When large artifacts (muscle bursts, electrode pops, amplifier saturation) dominate; artifact rejection is a prerequisite |
| File-level maximum is stable | Adding epochs to the file does not drastically change v_max | Appending high-amplitude trials or outlier subjects to a group file |

**What to do when assumptions break:**

- Log-distributed data: apply a log transform to the data before display, or use Custom maximum anchored to the interquartile range rather than the absolute maximum.
- Uncalibrated display: publish colormap names with explicit RGB hex codes for each endpoint color so readers can reproduce the display on calibrated equipment.
- Artifact contamination: complete artifact rejection (Tutorial 12–14) before using Global maximum for any quantitative figure.
- Unknown physiological range: use Local maximum for initial exploration, then switch to Custom maximum once the expected range is established.

---

## Comparison with Alternatives

| Approach | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Brainstorm built-in colormaps (viridis, magma) | Perceptually uniform, colorblind-safe, integrated with data type system | Limited customization; not always intuitive to rainbow-accustomed audiences | Default for publication-quality source and connectivity figures |
| Jet / rainbow (legacy) | Intuitive "blue = cold, red = hot" heuristic familiar to broad audiences | Perceptually non-uniform; creates false spatial structure; not colorblind-safe | Should not be used for quantitative neuroimaging — legacy audiences only |
| Turbo (Google rainbow alternative) | More perceptually uniform than jet; retains rainbow hue progression | Not fully colorblind-safe; red-green deficiency viewers will misread it | Transitional presentations to rainbow-accustomed audiences; not for final publications |
| Custom RGB-interpolated colormap | Full control over hue range and midpoint; institution-standard matching | Not guaranteed perceptually uniform; requires viscm validation | Institution-specific publication standards; threshold-marking colormaps for EI maps |
| viscm-designed custom colormap | Numerically optimized perceptual uniformity; colorblind simulation included in design process | Requires Python/viscm setup outside Brainstorm; extra workflow step | High-priority publications; novel data types with non-standard ranges |
| FSLeyes / MRview colormaps | Mature tools with extensive anatomical colormap libraries | External tool; not integrated with Brainstorm's data pipeline | Structural MRI overlay visualization outside Brainstorm |

---

## Epilepsy Research Applications

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. All clinical claims require qualified specialists.**

### Ictal vs. Interictal Source Amplitude Comparison

When comparing source power maps during seizure onset versus interictal baseline, Global or Custom maximum is mandatory. Using Local maximum produces maps where interictal background and ictal discharge both fill the full colormap range, making both appear equally "prominent" and invalidating any visual comparison. For research validating source localization against SEEG-confirmed seizure onset zones, Custom maximum with pre-specified bounds (documented in the methods section) is the gold standard. [CITATION NEEDED: systematic review comparing EEG source imaging vs. SEEG concordance in epilepsy]

### Interictal Epileptiform Discharge (IED) Topographic Mapping

IED source maps require Global maximum so that the IED peak appears as the highest-amplitude event relative to background. For temporal lobe epilepsy (TLE) research, hippocampal source amplitude at IED peak compared to background under Global mapping provides a lateralization index. For frontal lobe epilepsy (FLE), rapidly propagating ictal frontal activity requires consistent amplitude mapping to distinguish true onset from propagation artifact.

### High-Frequency Oscillation (HFO) Power Maps

[EXPERT NOTE: HFO analysis is investigational — RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.]

HFOs in the ripple (80–250 Hz) and fast ripple (250–500 Hz) bands are low-amplitude events embedded in broadband background power. Non-perceptually-uniform colormaps (jet) will suppress the visual salience of HFO events in the mid-amplitude green range of the colormap while exaggerating lower-amplitude background activity in the cyan range. Magma (dark-to-bright, perceptually uniform) is the recommended colormap for HFO power maps: low-power background regions appear dark, high-power HFO sites appear bright, and the perceptual difference between them is proportional to the actual power difference. Custom maximum set to a physiologically meaningful HFO power range (not to the dataset maximum) is required.

### Cortical Dysplasia (FCD) Source Localization in MRI-Negative Epilepsy

In MRI-negative epilepsy, source imaging is often the primary (or only) localizing evidence for the seizure onset zone. In this context, false spatial hotspots introduced by jet colormap non-linearity are most dangerous — there is no structural image to cross-validate against. Perceptually uniform colormaps (viridis, magma) are strongly recommended for all source imaging figures in MRI-negative epilepsy research because the apparent focal maxima in the source map are scrutinized as hypotheses about the true epileptogenic zone. A colormap artifact cannot be distinguished from a genuine source focal maximum by visual inspection alone.

Borland D, Taylor RM. (2007). Rainbow color map (still) considered harmful. IEEE Computer Graphics and Applications. 27(2):14-17.

### Epileptogenicity Index Visualization

The Epileptogenicity Index (EI, Bartolomei et al.) is a time-frequency measure that quantifies how early and how strongly a region recruits ictal activity. [CITATION NEEDED: Bartolomei F et al., original EI paper, likely Bartolomei et al. 2008 or similar — VERIFY.] EI is normalized to approximately [0, 1] with a threshold commonly set at 0.4. A custom threshold-marking colormap that transitions perceptually from cool colors below the threshold to warm colors above the threshold makes the threshold-crossing visually unambiguous. This must be explicitly labeled as a visualization aid, not a diagnostic boundary.

### Drug-Resistant Epilepsy Research

ILAE 2010 defines drug-resistant epilepsy (DRE) as failure of adequate trials of two appropriately chosen antiseizure drugs to achieve sustained seizure freedom. Research on neuroimaging biomarkers of DRE — including source imaging amplitude markers and spectral power patterns — is investigational. Visualization standards for DRE biomarker research require: (a) perceptually uniform colormaps across all patient figures; (b) Custom maximum with pre-specified amplitude bounds referenced to a physiologically meaningful scale; (c) explicit reporting of colormap name, amplitude range, and normalization method in the methods section. These requirements are analogous to reporting MRI acquisition parameters — they are methodological prerequisites for reproducibility. [CITATION NEEDED: Kwan P et al., 2010. Epilepsia, for DRE definition; CITATION NEEDED: neuroimaging reproducibility standards for DRE biomarker studies]

### Ethics of Colormap Choice in Pre-Surgical Research Context

Source localization images generated in Brainstorm may be presented at multidisciplinary epilepsy surgery conferences in research contexts alongside MRI, FDG-PET, and SPECT findings. Colormap artifacts — apparent hotspots from jet colormap non-linearity, or false amplitude equivalences from Local maximum mapping — can influence the team's hypothesis about the seizure onset zone even when the images are presented as research context rather than clinical guidance. Researchers are advised to: (1) use perceptually uniform colormaps for all source and statistical maps; (2) use Global or Custom amplitude mapping for any comparison between events or conditions; (3) report colormap and amplitude mapping parameters explicitly; (4) be transparent with clinical team members about the research-only status of these visualizations.

---

## Connectivity Analysis Integration

The colormap decisions described in this tutorial are directly load-bearing for the connectivity analysis covered in Tutorial 24 (Time-Frequency) and its extensions:

**Connectivity matrix display:** Pairwise connectivity measures (coherence, PLV, wPLI, AEC) are visualized as N×N matrices where color encodes connectivity strength. The choice between Global and Local maximum has the same consequence as for sensor topography maps: Global preserves amplitude ordering across conditions and subjects; Local makes all matrices appear equally saturated. The color lookup formula applies identically, with v now representing a connectivity value and the matrix cell color determined by C[k].

**PAC comodulograms:** Phase-Amplitude Coupling Modulation Index values are non-negative and span a range several orders of magnitude smaller than [0, 1]. Custom maximum anchored to the expected physiological MI range (approximately 10⁻³ to 10⁻² for interictal SEEG, potentially one to two orders of magnitude higher for ictal epochs [UNCERTAIN: authoritative published range]) is required to produce interpretable comodulograms.

**Recommended colormap by connectivity measure type:**

| Measure | Data range | Recommended colormap | Range option |
|---|---|---|---|
| Coherence | [0, 1] | viridis or magma | [min, max] with Global or Custom |
| PLV | [0, 1] | viridis or magma | [min, max] with Global or Custom |
| wPLI | [0, 1] | viridis | [min, max]; narrower effective range than PLV |
| Imaginary coherence | [0, 1] | viridis | [min, max] |
| AEC (absolute value) | [0, 1] | viridis | [min, max] |
| AEC (signed Pearson r) | [−1, +1] | rwb diverging | [-max, max] |
| Granger causality | [0, ∞) | magma with Custom max | [min, max] |
| PAC MI | [0, ~0.01] | magma with Custom max | [min, max] |
| EI (Bartolomei) | [0, ~1] | magma or custom threshold | [min, max] |
| Betweenness centrality | [0, ∞) | magma with Custom max | [min, max] |
| T-statistic (group contrast) | Symmetric | rwb diverging | [-max, max] |

**Functional-structural overlay:** Structural connectivity (FA-weighted tractography edge weights) and functional connectivity (coherence) occupy the same [0, 1] numerical range but encode different phenomena. Using the same colormap and scale for both creates a false impression of correspondence. Best practice is to use distinct colormaps (e.g., viridis for functional, magma for structural) with explicitly labeled separate colorbars.

**Volume conduction interaction:** Volume conduction inflates coherence and PLV for nearby electrode pairs toward 1.0. If Global maximum is used and these volume-conduction-inflated pairs drive v_max, the remaining dynamic range of the colormap is compressed into lower values, making genuine long-range connectivity differences visually indistinguishable. This is a strong argument for using imaginary coherence or wPLI (which suppress zero-lag coupling) before applying Global maximum to connectivity matrix displays.

---

## Learning Path

**To understand this more deeply:**

- Study: CIELAB color space, opponent-process color vision theory, Weber-Fechner perceptual law
- Study: Perceptual uniformity in scientific visualization — Crameri F et al. (2020). The misuse of colour in science communication. Nature Communications. 11:5444.
- Study: Rainbow colormap problems — Borland D, Taylor RM. (2007). Rainbow color map (still) considered harmful. IEEE Computer Graphics and Applications. 27(2):14-17.
- Read: viscm tool documentation (https://github.com/matplotlib/viscm) for hands-on evaluation of any colormap's L* trajectory and colorblind simulation
- Read: Smith NA, van der Walt S. (2015). A Better Default Colormap for Matplotlib. SciPy 2015 Conference Proceedings. [Describes the design of viridis — CITATION NEEDED: full reference]
- Practice: Apply viridis and jet to the same source amplitude map in Brainstorm and compare spatial features; use viscm to visualize the L* trajectory of each
- Practice: Compare Global maximum and Local maximum display of the same evoked response at a pre-stimulus baseline time point and at the response peak
- Connect: Tutorial 22 (Source Estimation) — colormaps govern how estimated source amplitude maps are displayed on cortical surfaces
- Connect: Tutorial 24 (Time-Frequency) — colormaps govern spectrogram and PAC comodulogram display
- Connect: Tutorial 26 (Statistics) — the stat colormap category governs how statistical thresholding maps are displayed
- Connect: Tutorial 28 (Scripting) — programmatic colormap control enables reproducible batch figure generation

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Colormap | visualization | An N×3 matrix where each row is an [R, G, B] color triple in [0, 1], used to map scalar data values to display colors via a linear lookup. The colormap is the final transform between computed data and visual judgment. | perceptual uniformity, color lookup table, sequential colormap, diverging colormap | beginner |
| Perceptual uniformity | visualization | A property of colormaps where equal numerical differences in data value produce equal perceived color differences regardless of where in the data range those differences occur. Achieved by designing the colormap to have linear lightness (L*) progression in CIELAB color space. | CIELAB, viridis, magma, jet, viscm | intermediate |
| CIELAB color space | visualization | A color space (L*, a*, b*) designed so that Euclidean distance approximates perceived color difference (ΔE). L* encodes lightness (0=black, 100=white), a* encodes green-red opposition, b* encodes blue-yellow opposition. Used as the standard for evaluating and designing perceptually uniform colormaps. | perceptual uniformity, ΔE, viscm | advanced |
| Global maximum | visualization | A Brainstorm color mapping mode where v_min and v_max are set to the minimum and maximum values across the entire data file, enabling consistent amplitude comparisons across all time points and conditions. | Local maximum, Custom maximum, normalization | beginner |
| Local maximum | visualization | A Brainstorm color mapping mode where v_min and v_max are recomputed from the current display frame only. Maximizes visual contrast at every instant but prevents amplitude comparisons across frames. Explicitly noted as potentially misleading in the Brainstorm tutorial. | Global maximum, Custom maximum, colormap artifacts | beginner |
| Custom maximum | visualization | A Brainstorm color mapping mode where v_min and v_max are explicitly specified by the user. The most reproducible option for publication figures and cross-subject comparisons. | Global maximum, Local maximum | beginner |
| Sequential colormap | visualization | A colormap that progresses monotonically from one endpoint color to another with no neutral midpoint. Appropriate for non-negative data (source power, FA, coherence, absolute amplitude). Examples in Brainstorm: viridis, magma, gray. | diverging colormap, viridis, magma | beginner |
| Diverging colormap | visualization | A colormap with a neutral midpoint color (typically white) anchored at zero data value, and saturated colors at both extremes for positive and negative values. Appropriate for signed data with a meaningful zero crossing. Examples in Brainstorm: rwb (red-white-blue). | sequential colormap, rwb, signed data | beginner |
| viridis | visualization | A perceptually uniform sequential colormap (blue-green-yellow) designed by Smith and van der Walt using the viscm tool. Has monotonically increasing L* in CIELAB and is colorblind-safe for deuteranopia and protanopia. Default recommendation for non-negative neuroimaging data. | magma, perceptual uniformity, colorblind safety | beginner |
| magma | visualization | A perceptually uniform sequential colormap (black-purple-orange-white) with monotonically increasing lightness. Colorblind-safe. Well-suited for absolute source amplitude and HFO power overlays because the luminance progression mirrors the "bright = active" convention. | viridis, perceptual uniformity, HFO | beginner |
| Turbo | visualization | Google's improved rainbow colormap, designed as a perceptually more linear alternative to jet. Retains the full blue-to-red hue range for audiences familiar with rainbow colormaps, but is not fully colorblind-safe. | jet, perceptual uniformity, colorblind safety | intermediate |
| jet colormap | visualization | A legacy rainbow colormap (blue-cyan-green-yellow-red) with a highly non-linear L* trajectory in CIELAB. The steep lightness transitions at blue-cyan and yellow-red positions create false perceptual boundaries and hotspots in topographic and source maps. Strongly discouraged for quantitative neuroimaging. | perceptual uniformity, Turbo, viridis, false hotspot | beginner |
| viscm | software | A Python tool for designing and evaluating perceptually uniform colormaps. Displays the L* trajectory of any colormap and simulates its appearance under different types of colorblindness. Available at https://github.com/matplotlib/viscm. Used in the design of viridis and magma. | viridis, magma, CIELAB, perceptual uniformity | intermediate |
| Global Field Power (GFP) | signal | The standard deviation of all sensor values at a given time point: GFP(t) = sqrt((1/M) × Σ(V_m(t) − mean)²). Reference-independent; peaks correspond to moments of maximal synchronized scalp activity and are optimal time points for evaluating topographic colormap displays. | ERP, topographic map, reference electrode | intermediate |
| Color lookup table | visualization | Synonym for colormap in the Brainstorm context. An N×3 matrix indexed by a normalized data value, returning an RGB color triple. Brainstorm performs color lookup as: k = round((v − v_min)/(v_max − v_min) × (N−1)) + 1; display color = C[k]. | colormap, normalization, N | beginner |
| Colorblind accessibility | visualization | The property of a colormap (or figure design) that allows correct interpretation by observers with color vision deficiency. Approximately 8% of males and 0.5% of females have red-green deficiency (deuteranopia/protanopia). viridis and magma are colorblind-safe; Turbo and jet are not. | viridis, magma, CIELAB, deuteranopia | beginner |
| Epileptogenicity Index (EI) | connectivity | A time-frequency measure quantifying how early and strongly a brain region recruits ictal activity. Developed by Bartolomei et al. [CITATION NEEDED]. Normalized to approximately [0, 1] with an empirical threshold (commonly 0.4) distinguishing epileptogenic from non-epileptogenic regions. Investigational research tool. | PAC, source estimation, seizure onset zone, SEEG | advanced |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 18 — Colormaps](https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps)_
