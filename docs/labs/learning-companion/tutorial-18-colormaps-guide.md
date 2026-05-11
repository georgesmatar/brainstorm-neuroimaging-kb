# Tutorial 18: Colormaps — Practical Guide

> **Difficulty level:** Beginner
> **Estimated time:** 30–45 minutes
> **Prerequisites:** Tutorial 16 (Averaging), Tutorial 17 (Explore Recordings), Tutorial 3 (Explore Anatomy)
> **Source:** [Brainstorm Tutorial 18 — Colormaps](https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps)
> **Medical note:** This guide is for research and education only. Not medical advice.

---

## What You Will Accomplish

By the end of this tutorial you will be able to control every aspect of how Brainstorm maps
data amplitude values to colors. You will know how to select standard and perceptually uniform
colormaps, adjust brightness and contrast, create a custom color array, configure minimum and
maximum amplitude bounds (Global, Local, and Custom), manage saved preferences, and show or
hide the colorbar. Every figure you produce from this point forward — sensor topographies,
source maps, time-frequency representations, statistical overlays — will have a colormap you
chose deliberately rather than one that was selected by default.

## Why This Matters

Colormaps are not decoration. They are the final transformation between a computed neural
quantity and the visual judgment a researcher draws from it. An inappropriate colormap can
suppress genuine signal, create apparent "hotspots" where none exist in the data, and prevent
any meaningful comparison of amplitude across time points or subjects. In epilepsy neuroimaging
research, where source localization maps are compiled to characterize the putative seizure onset
zone, a colormap artifact that mimics a focal source maximum is not merely aesthetically
unfortunate — it introduces a systematic bias into the scientific argument. This tutorial teaches
you to make deliberate, defensible colormap choices and to understand why each choice matters.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 16: Averaging — produces averaged data to display as sensor topographies
- [ ] Tutorial 17: Explore Recordings — familiarity with opening and viewing figures in Brainstorm
- [ ] Tutorial 3: Explore Anatomy — familiarity with cortical surface views in Brainstorm

**Key Terms** _(defined here so you don't need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Colormap | An [Nx3] matrix where each row is an [R, G, B] color triple on a 0-to-1 scale. Brainstorm uses this lookup table to convert a scalar data value (amplitude, power, statistic) into a display color. |
| Global maximum | A color mapping mode in which the colormap's minimum and maximum bounds are set to the most extreme values across the entire recording file. This makes amplitude comparisons across time points valid. |
| Local maximum | A color mapping mode in which colormap bounds are recomputed for each individual time frame. Visual contrast is always maximized but amplitude comparison across frames is impossible. |
| Perceptual uniformity | A property of a colormap where equal differences in data amplitude produce equal perceived color differences, regardless of where in the amplitude range those differences occur. |
| viridis | A perceptually uniform sequential colormap (blue-green-yellow) designed with linear lightness progression. Colorblind-safe. |
| Turbo | Google's improved rainbow colormap. More perceptually uniform than jet. Not fully colorblind-safe. |
| Brightness | A colormap slider that shifts the center of the color array up or down, changing which amplitude value appears as the mid-scale color. Default value: 0. Range: -80 to +80. |
| Contrast | A colormap slider that changes the distance between the first and last colors in the array, compressing or expanding the range of distinguishable values. Default value: 0. Range: -80 to +80. |
| Absolute values display | A colormap option that maps the absolute value of data to colors, discarding polarity information and constraining the display to positive values only. |
| GFP (Global Field Power) | The standard deviation of all sensor values at a given time point. A reference-independent measure of instantaneous response strength. Peaks in GFP identify optimal moments for topographic map inspection. |
| viscm | A Python tool for designing and evaluating perceptually uniform colormaps by analyzing lightness and hue progression in CIELAB color space. Available at https://github.com/matplotlib/viscm. |

---

## Step-by-Step Instructions

---

### Step 1: Accessing Colormap Menus

**What you are doing:** Opening the colormap settings panel for a specific data type, either
through the main Colormaps menu in Brainstorm's toolbar or by right-clicking directly on an
open figure.

**Why:** Brainstorm maintains independent colormaps for each data type — anatomy, EEG, MEG,
sources, statistics, time-frequency. Accessing the colormap through the figure's right-click
popup ensures your changes apply to all figures of the same type without inadvertently altering
colormap settings for unrelated data types.

**Instructions:**

1. Make sure you have at least one figure open in Brainstorm (for example, the averaged MEG
   topography from Tutorial 16).
2. **Method A — via right-click (recommended):** Right-click anywhere on the open figure.
   In the popup menu, select **Colormap: MEG recordings** (or whichever data type the figure
   displays). This opens the colormap settings panel for that specific type.
   - _In Brainstorm:_ `Right-click figure > Colormap: MEG recordings`
3. **Method B — via main menu:** From the top menu bar, select `Colormaps` and then choose
   the data type you want to configure.
   - _In Brainstorm:_ `Colormaps > [data type]`
4. Observe the panel that opens: it contains the colormap name selector, brightness and
   contrast sliders, the maximum method options, and the range option.

**What you should see:** A colormap settings popup appears. The current colormap name is
shown, along with sliders for brightness and contrast and a group of options for the
maximum method (Global / Local / Custom).

> **Common mistake:** Using Method B (the main Colormaps menu) when you intend to change
> only one data type. The main menu applies changes broadly. A more subtle mistake is
> assuming that changing the EEG colormap will affect source estimation figures — it will
> not, because source figures use the "sources" colormap, which is a separate independent
> setting.

> ✓ **Verify your work:** Right-click on a MEG figure and confirm you see "Colormap: MEG
> recordings" in the popup. Right-click on an anatomy surface and confirm you see a different
> entry such as "Colormap: Anatomy" — this confirms the per-data-type separation is working.

---

### Step 2: Configuring Standard Color Arrays

**What you are doing:** Selecting a named colormap from the list of standard options (bone,
gray, jet, rwb, viridis, magma, Turbo, and others) and optionally adjusting brightness and
contrast using sliders or by clicking and dragging on the colorbar.

**Why:** Different colormaps have fundamentally different perceptual properties. The colormap
you choose determines whether equal amplitude differences in your data produce equal visual
differences on screen. A poor choice can compress important detail into a region of the color
scale that looks nearly uniform while exaggerating unimportant variation elsewhere.

**Instructions:**

1. With the colormap panel open (from Step 1), locate the colormap name dropdown or list.
2. Select a colormap name. Start with **gray** (a perceptually monotonic single-hue ramp) to
   see what your data looks like without any hue effects. Then try **rwb** (red-white-blue,
   a diverging colormap appropriate for signed EEG/MEG data where zero should appear as white).
   - _Parameter:_ Set **Colormap name** to `rwb` for standard MEG/EEG sensor recordings that
     oscillate around zero — this makes zero amplitude appear as white, positive amplitudes
     as progressively saturated red, and negative amplitudes as progressively saturated blue.
3. To adjust brightness, use the slider labeled **Brightness** or click and drag the colorbar
   up and down.
   - _Parameter:_ Set **Brightness** to `0` as your starting point (default). Positive values
     move the color center upward; negative values move it downward.
4. To adjust contrast, use the **Contrast** slider or drag the colorbar left and right.
   - _Parameter:_ Set **Contrast** to `0` as your starting point (default). Increasing contrast
     narrows the effective data range mapped to the full colormap.
5. Observe the figure update in real time as you change settings.

**What you should see:** The figure's colors change immediately when you select a new colormap
name. With **gray**, the figure appears in shades of gray with brighter regions at higher
amplitude. With **rwb** and a symmetric range, positive peaks appear red and negative troughs
appear blue, with white at zero.

> **Common mistake:** Using the **jet** colormap for quantitative research figures. Jet (the
> blue-cyan-green-yellow-red rainbow) is not perceptually uniform. It has a pronounced lightness
> peak in the cyan-green range, which means the same amplitude difference in that range appears
> far more visually striking than the same difference in the blue or red range. In epilepsy
> source maps this creates apparent focal "hotspots" that are artifacts of the colormap rather
> than features of the data. For research purposes, prefer **viridis**, **magma**, or **rwb**
> depending on data type (see Step 6).

> ✓ **Verify your work:** Select **rwb** as the colormap and observe the figure. At a time
> point with a clear positive peak (e.g., the N20 or P100 component), the peak region should
> appear saturated red and the opposite polarity region should appear saturated blue. The
> background at near-zero amplitude should appear white or very pale. If the colors look
> reversed, check whether the range option is set to **[-max, max]** (see Step 4).

---

### Step 3: Creating Custom Color Arrays

**What you are doing:** Building a new named colormap from scratch by specifying key control
point colors and the number of interpolated steps. Brainstorm uses MATLAB's linear RGB
interpolation between those control points to generate the full lookup table.

**Why:** Sometimes you need a colormap that matches an institutional standard for research
presentations, or a colormap calibrated to the specific properties of a particular data type.
Custom colormaps give you that control. Understanding how they are built also helps you
anticipate their limitations — linear RGB interpolation does not guarantee perceptual uniformity.

**Instructions:**

1. Open a 2D sensor cap view (for example, the averaged MEG topography from Tutorial 16).
2. Right-click the figure and open the colormap popup for MEG recordings.
3. Find the option to create a new colormap. The menu path is:
   - _In Brainstorm:_ `Right-click figure > Colormap: MEG recordings > Colormap > New`
4. When prompted, enter a name for your new colormap (for example, `my_diverging`).
5. Specify key control point colors. For a diverging EEG colormap, specify at least three
   control points: a cool color (blue) at the negative extreme, white at the midpoint (zero),
   and a warm color (red) at the positive extreme.
   - _Parameter:_ **Key colors** — choose your control point RGB values carefully. Always
     include an explicit midpoint color for diverging maps. Two endpoints without a midpoint
     will produce a transition through unsaturated purple-gray at the center, which is
     perceptually indistinct.
   - _Parameter:_ **Color count** — set the number of discrete steps (e.g., 64 or 128).
     More steps produce smoother transitions. Fewer steps produce visible banding.
6. Confirm the creation. The new colormap name will appear in the colormap list and can be
   selected from the dropdown.
7. To delete a custom colormap, use:
   - _In Brainstorm:_ `Right-click figure > Colormap: MEG recordings > Colormap > Delete`

**What you should see:** The new colormap name appears in the colormap name list. Selecting
it updates the figure to display colors using your custom lookup table.

> **Common mistake:** Specifying only two key control points (for example, blue at one end
> and red at the other) for a colormap intended to show signed data. With only two endpoints,
> MATLAB's linear RGB interpolation passes through an unsaturated purple-gray at the center.
> This midpoint is perceptually ambiguous — it does not clearly signal "zero amplitude" to the
> reader. Always add an explicit white key color at the midpoint for any diverging colormap
> intended to represent signed data.

> ✓ **Verify your work:** Apply your new colormap to the MEG figure and inspect the center
> of the color scale (the color corresponding to near-zero amplitude). It should match the
> midpoint color you specified. If the midpoint looks muddy or ambiguous, re-create the
> colormap with an explicit white control point at the center position.

---

### Step 4: Color Mapping — Minimum and Maximum Bounds

**What you are doing:** Configuring how Brainstorm maps data amplitude values to positions in
the colormap by choosing the method for determining the minimum and maximum bounds: Global
(extrema of the entire file), Local (min/max of each individual time frame), or Custom
(manually entered bounds). Also choosing between symmetric range [-max, max] and asymmetric
range [min, max].

**Why:** The choice of amplitude mapping determines the relationship between color and actual
data value. This is the most scientifically consequential colormap decision you will make.
Global mapping preserves amplitude ordering across time and conditions; Local mapping destroys
it. The symmetric versus asymmetric range choice determines whether zero is visually
represented as the neutral center of the color scale.

**Instructions:**

1. With the colormap popup open for your MEG figure, locate the **Maximum method** selector.
2. Select **Global** to anchor the colormap to the minimum and maximum values across the entire
   recording file. The figure will update — at time points with low amplitude (for example,
   the pre-stimulus baseline), the figure will appear nearly uniform and pale. This is correct:
   it faithfully represents that those time points have low amplitude.
   - _Parameter:_ Set **Maximum method** to `Global` for any analysis where comparing amplitude
     across time points or conditions matters.
3. Select **Local** and observe the change. Every time frame now appears fully colorful and
   saturated regardless of its actual amplitude. The baseline looks just as vivid as the peak
   response.
   - _Parameter:_ Set **Maximum method** to `Local` only for exploratory viewing where you want
     to maximize visual contrast at every instant, and when you are not making any judgments
     about relative amplitude.
4. Select **Custom** and enter explicit minimum and maximum values in the fields provided. This
   is the most reproducible option for publication figures.
   - _Parameter:_ Set **Maximum method** to `Custom` and enter specific bounds (for example,
     `-220` and `+220` femtotesla for MEG) — this makes your colormap settings fully
     reproducible and independent of the data values.
5. Find the **Range** option and toggle between **[-max, max]** and **[min, max]**:
   - Select **[-max, max]** (symmetric) for signed EEG/MEG data that oscillates around zero.
     This places the neutral color at zero. For Global mapping, the bounds become [-extremum, +extremum].
   - Select **[min, max]** (asymmetric) for strictly non-negative data such as power maps or
     absolute-value source amplitude. The neutral color is not anchored at zero.
   - Note: the Range option is ignored when Maximum method is set to Custom (Custom allows
     non-symmetric bounds directly).
6. Enable or disable the **Absolute values** toggle to display |data| instead of signed data.
   This constrains the mapping to positive values only and discards polarity information.

**What you should see:** With **Global** mapping and a pre-stimulus baseline visible: the
pre-stimulus period appears nearly white or a uniform pale color, while the peak response time
point shows the full color range. With **Local** mapping: both the baseline and the peak
appear equally saturated with color. This visual difference illustrates exactly why Global is
required when amplitude comparison matters.

> **Common mistake:** Using **Local** maximum when comparing amplitude across time points,
> conditions, or subjects. The Brainstorm tutorial explicitly states: "it is not because you
> see flashy colors that you necessarily have strong effects." With Local maximum, a period of
> low-amplitude background activity looks just as colorful as a high-amplitude ictal discharge,
> making any visual comparison of relative magnitudes meaningless. For any analysis involving
> amplitude comparisons, use Global or Custom.

> ✓ **Verify your work:** Switch between Global and Local and observe the pre-stimulus baseline
> period. With Global, the baseline should appear pale (low amplitude correctly shown). With
> Local, the baseline should appear vivid and saturated (misleadingly, because Local rescales
> each frame). If both appear equally saturated regardless of the setting, check that you have
> opened a figure that contains genuine low-amplitude and high-amplitude time periods.

---

### Step 5: Colormap Management — Saving, Resetting, and Display Options

**What you are doing:** Learning how Brainstorm saves colormap settings to user preferences
automatically, how to reset to defaults quickly, and how to control colorbar visibility and
open a permanent colormap management window.

**Why:** Consistent colormap settings across multiple figures, sessions, and subjects are a
methodological requirement for reproducible research. Auto-save protects your calibrated
settings within a session. The reset mechanism provides recovery from accidental changes. The
colorbar visibility toggle is needed for contact sheet and movie exports where colorbar space
competes with data area.

**Instructions:**

1. Make any intentional change to the colormap settings (for example, set Maximum method to
   Custom with specific bounds for your dataset).
2. Brainstorm saves these settings to your user preferences automatically — you do not need
   to click a Save button. The settings will persist when you re-open Brainstorm.
3. To reset a colormap to its default settings, **double-click the colorbar** in the figure.
   This is the fastest reset method. Alternatively:
   - _In Brainstorm:_ `Colormap popup > Restore defaults`
4. To hide the colorbar from the figure (for contact sheet or movie export):
   - _In Brainstorm:_ `Colormap popup > Display colorbar` — uncheck this option to hide the
     colorbar. Re-check to restore it.
5. To keep the colormap panel permanently visible for repeated adjustments:
   - _In Brainstorm:_ `Colormap popup > Permanent menu` — this opens a dedicated window that
     stays open regardless of which figure is active.

**What you should see:** After double-clicking the colorbar, the colormap resets to Brainstorm's
built-in default settings and the figure updates. The "Display colorbar" toggle removes the
color scale bar from the figure border. The "Permanent menu" option opens a standalone
colormap panel that persists on screen.

> **Common mistake:** Not knowing how to recover from an accidentally changed colormap. If
> you drag the colorbar and inadvertently change brightness or contrast, the fastest recovery
> is to double-click the colorbar. For research workflows, document your Custom maximum values
> in your analysis notes before beginning a session — Brainstorm saves preferences
> automatically, but preferences can be overwritten by subsequent sessions, and you will want
> to know the exact values you used for publication figures months later.

> ✓ **Verify your work:** Change the brightness slider to a non-zero value. Then double-click
> the colorbar. The brightness should return to 0 and the figure should update to the default
> appearance. If the double-click does not reset, try the `Colormap popup > Restore defaults`
> menu option instead.

---

### Step 6: Perceptually Uniform Colormaps — viridis, magma, and Turbo

**What you are doing:** Selecting one of Brainstorm's perceptually uniform colormaps (viridis,
viridis2, magma, Turbo) and understanding why these are scientifically preferable to the older
jet/rainbow colormap for quantitative neuroimaging figures.

**Why:** Perceptual uniformity means that the colormap has a linear lightness (L*) progression
in CIELAB color space — a color space where equal numerical differences correspond to equal
perceived differences. Jet lacks this property: its lightness peaks in the cyan-green region
and drops at both endpoints, causing the same amplitude difference to appear dramatically
different depending on where in the range it occurs. This is not just a matter of aesthetics;
it creates false visual structure in your data.

**Instructions:**

1. With any figure open, open the colormap popup (right-click the figure).
2. Select **jet** from the colormap list and examine the figure. Note any apparent sharp
   color boundaries or bright patches.
3. Now select **viridis**. Observe how the figure changes: the color transitions are smooth
   and no artificial sharp boundaries appear.
   - _Parameter:_ **viridis** — blue-green-yellow sequential. Appropriate for non-negative
     data (power maps, connectivity maps, absolute source amplitude, statistical maps with
     only positive values). Colorblind-safe.
4. Select **magma**. Observe the black-purple-orange-white progression.
   - _Parameter:_ **magma** — black-purple-orange-white sequential. Appropriate for
     non-negative data. Particularly effective for source amplitude overlays on gray anatomy
     surfaces because the dark-to-bright progression reads naturally as "inactive-to-active."
     Colorblind-safe.
5. Select **Turbo**. Compare it to jet — Turbo retains a full rainbow hue range but with
   substantially improved perceptual linearity.
   - _Parameter:_ **Turbo** — Google's improved rainbow colormap. A compromise for audiences
     familiar with jet colormaps. More perceptually uniform than jet but not fully
     colorblind-safe (it uses the full red-green spectrum).
6. For signed data (raw EEG/MEG recordings, source estimates with both positive and negative
   values), return to **rwb** (red-white-blue), a diverging colormap. Confirm that the range
   is set to **[-max, max]** so that white anchors at zero.

**What you should see:** When switching from jet to viridis on the same figure, the apparent
sharp spatial boundaries that were visible with jet should smooth out or disappear. The
underlying data has not changed — only the visual representation. Any features that vanish
when switching from jet to viridis were colormap artifacts; any features that persist are more
likely to be real data features.

> **Common mistake:** Using viridis or magma on signed data (data with both positive and
> negative values). These are sequential colormaps with no neutral midpoint. Applied to a
> signed EEG signal with Global [-max, max] range, the zero-crossing will appear as green
> (the mid-viridis color) rather than as a visually neutral white. This hides the
> physiologically important distinction between positive and negative signal polarities.
> For signed data, always use a diverging colormap such as **rwb**.

> ✓ **Verify your work:** Apply **viridis** to your MEG figure with Global [-max, max]
> range, then apply **magma** to the same figure. In both cases the figure should show smooth
> color gradients with no harsh discontinuities. Now apply **jet** to the same figure — you
> should be able to see apparent sharp boundaries appear in the map that were not visible with
> viridis or magma. These are the perceptual artifacts introduced by jet's non-linear
> lightness profile.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:

- [ ] Confirmed that Brainstorm maintains independent colormaps per data type by right-clicking
      different figure types and observing different colormap category names
- [ ] Successfully changed a figure's colormap to at least three different named colormaps
      (for example: gray, rwb, viridis) and observed the visual effect of each
- [ ] Created at least one custom colormap with an explicit midpoint control point color
- [ ] Observed the difference between Global and Local maximum mapping on the same figure at
      a low-amplitude time point (baseline should appear pale with Global, vivid with Local)
- [ ] Successfully reset a colormap to defaults using the double-click colorbar method
- [ ] Applied viridis or magma to a figure and compared the result to jet, observing the
      presence or absence of perceptual boundary artifacts

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps)
and compare step-by-step. The most common global issue is that figures are not open when
attempting to access colormap settings — colormap menus are only accessible when at least one
figure of the corresponding type is already displayed.

---

## How This Connects to Epilepsy Research

Colormap configuration sits at the intersection of data integrity and scientific credibility in
epilepsy neuroimaging research. When researchers use Brainstorm to produce source localization
maps from interictal epileptiform discharges, ictal source power maps, or high-frequency
oscillation detection overlays, those maps are sometimes presented at multidisciplinary epilepsy
surgery conferences alongside MRI, PET, SPECT, and electrophysiology findings. The persuasiveness
of a source map — whether it appears to show a focal "hotspot" or a diffuse field — is directly
shaped by the colormap and amplitude mapping settings. A jet colormap applied to an ictal source
map can create sharp apparent boundaries and false focal maxima that have no counterpart in the
underlying data, potentially influencing the team's hypothesis about the seizure onset zone even
when the image is nominally presented as research context only. Using Global or Custom maximum
mapping — rather than Local — is essential when comparing ictal and interictal source maps side
by side, because Local maximum makes both periods appear equally colorful regardless of actual
amplitude, completely masking the amplitude hierarchy that defines ictal activity. The adoption
of perceptually uniform colormaps (viridis, magma) and rigorous amplitude mapping (Global or
Custom, with explicitly documented bounds and the colormap name reported in methods sections)
is a methodological requirement for reproducible epilepsy neuroimaging research.

---

## What Comes Next

Tutorial 19 — **Channel Clusters** builds on your ability to work with sensor data displays
by introducing spatial grouping of channels for visualization and analysis, using the figure
views you have now learned to configure with deliberate colormap settings.

When you later reach Tutorial 22 (Source Estimation) and Tutorial 24 (Time-Frequency Analysis),
you will be producing exactly the source amplitude maps and power spectra where the colormap
principles from this tutorial become most consequential. The habits you build here — choosing
perceptually uniform colormaps, using Global or Custom amplitude bounds, documenting your
settings — will directly determine the scientific integrity of those outputs.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 18 — Colormaps](https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps)_
