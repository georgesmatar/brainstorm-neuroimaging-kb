# Tutorial 18: Colormaps — Structured Concepts

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps
**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet, Rana El Khoury Maroun
**Extracted:** 2026-05-04

---

## Overview

Tutorial 18 covers Brainstorm's colormap system for converting neural signal amplitudes to colors in sensor-array and cortical-surface visualizations. Topics include standard and custom color arrays, brightness/contrast adjustment, color mapping strategies (Global vs. Local vs. Custom bounds), and perceptually uniform colormaps (viridis, magma, Turbo).

**Core principle:** "When displaying signals on the sensor array or on the cortex surface, we need to convert the amplitude of the signals into colors." The choice of colormap and mapping bounds fundamentally affects what information is perceptually visible.

---

## Prerequisites

- Tutorial 3: Explore Anatomy (surface visualization context)
- Tutorial 16: Averaging (averaged data to visualize)
- Tutorial 17: Explore Recordings

---

## Steps with Ten Dimensions

### Step 1: Accessing Colormap Menus

| Dimension | Content |
|---|---|
| **What** | Access colormap settings via the main Colormaps menu or by right-clicking a specific figure for that data type's colormap popup. |
| **Why** | Brainstorm maintains separate colormaps per data type; figure-level popup ensures changes apply to all same-type figures and save to user preferences. |
| **Input** | Any open Brainstorm figure. |
| **Output** | Colormap settings panel; changes saved automatically to user preferences. |
| **Key Parameters** | Data type colormaps: anatomy, EEG, MEG, sources, stat, time, time-frequency. |
| **Common Mistakes** | Using main Colormaps menu when intending to change only one data type. |
| **Clinical Relevance** | Indirect — appropriate colormap selection is essential for correctly communicating neural activity patterns in epilepsy source imaging. |
| **Mathematical Basis** | N/A — UI configuration step. |
| **Limitations** | Colormap changes are global per data type; cannot have different colormaps for two MEG figures simultaneously. |
| **Related Concepts** | Data visualization, figure types, user preferences. |

---

### Step 2: Configuring Standard Color Arrays

| Dimension | Content |
|---|---|
| **What** | Select a named colormap (bone, gray, jet, rwb, viridis, magma, Turbo) and adjust brightness and contrast interactively. |
| **Why** | Different colormaps have different perceptual properties; the choice affects distinguishability of magnitudes and detection of spatial patterns. |
| **Input** | Currently active figure with its colormap. |
| **Output** | Updated figure rendering with chosen colormap and brightness/contrast settings. |
| **Key Parameters** | Colormap: bone/gray/jet/rwb/viridis/magma/Turbo; Brightness: 0 (range -80 to +80); Contrast: 0 (range -80 to +80); Click-drag colorbar: up/down = brightness, left/right = contrast. |
| **Common Mistakes** | Using 'jet' for quantitative comparisons — jet is not perceptually uniform and creates false perceptual boundaries. |
| **Clinical Relevance** | Indirect — non-perceptually-uniform colormaps (jet) can create apparent 'hotspots' in epilepsy source maps that are colormap artifacts rather than true high-amplitude regions. |
| **Mathematical Basis** | Colormap is an [Nx3] matrix; brightness shifts the lookup position; contrast scales the range of positions used. Each row is [R, G, B] on a 0-1 scale. |
| **Limitations** | Brightness/contrast adjustments more meaningful for single-tint colormaps (gray) than multi-hue colormaps (jet, rwb, hsv). |
| **Related Concepts** | Perceptual uniformity, color mapping, visualization artifacts, rainbow colormap problems. |

---

### Step 3: Creating Custom Color Arrays

| Dimension | Content |
|---|---|
| **What** | Create a new named colormap by specifying key colors and interpolation count; MATLAB interpolates RGB values between control points. |
| **Why** | Custom colormaps allow institution-standard or publication-standard color schemes, or colormaps optimized for specific data properties. |
| **Input** | Open 2D sensor cap view; colormap popup menu. |
| **Output** | New named colormap saved in user preferences. |
| **Key Parameters** | Colormap name: user string; Color count: user integer; Key colors: control points for MATLAB interpolation. |
| **Common Mistakes** | Too few key colors creating harsh transitions; not testing on actual data before publication use. |
| **Clinical Relevance** | Indirect — custom colormaps may be needed to match clinical report standards for epilepsy source localization presentations. |
| **Mathematical Basis** | MATLAB linear RGB interpolation: color[i] = interp1(key_positions, key_colors, i/N, 'linear') for each RGB channel independently. |
| **Limitations** | Linear RGB interpolation does not guarantee perceptual uniformity; use viscm for perceptually uniform custom colormaps. |
| **Related Concepts** | Color interpolation, lookup table, viscm, perceptual uniformity. |

---

### Step 4: Color Mapping — Minimum/Maximum Bounds

| Dimension | Content |
|---|---|
| **What** | Configure how amplitude values map to colormap colors: choose Maximum method (Global/Local/Custom) and range symmetry ([-max,max] or [min,max]). |
| **Why** | The amplitude-to-color mapping fundamentally determines what information is visible; Global enables cross-time comparison while Local maximizes sensitivity at each time point. |
| **Input** | Active figure with data amplitude values. |
| **Output** | Updated figure with colors accurately representing data values per chosen mapping scheme. |
| **Key Parameters** | Maximum: Global (file extrema) / Local (current frame) / Custom (user-defined); Range: [-max,max] symmetrical or [min,max] asymmetrical; Absolute values: boolean. |
| **Common Mistakes** | Using Local maximum for cross-time or cross-condition amplitude comparisons; keeping Local when assessing relative magnitudes between conditions. |
| **Clinical Relevance** | In epilepsy source imaging, Global mapping ensures ictal discharge peaks appear as true maximum-amplitude events; Local mapping makes background activity equally prominent as ictal activity. |
| **Mathematical Basis** | color_index = round((value - minimum) / (maximum - minimum) * (N-1)) + 1. For [-max,max]: minimum = -max(|data|), maximum = max(|data|). |
| **Limitations** | "It is not because you see flashy colors that you necessarily have strong effects" — tutorial explicitly warns against over-interpreting Local maximum displays. |
| **Related Concepts** | Dynamic range, normalization, topographic maps, amplitude comparison. |

---

### Step 5: Colormap Management

| Dimension | Content |
|---|---|
| **What** | Manage colormap persistence, reset to defaults, and control colorbar display options. |
| **Why** | Persistent settings prevent reconfiguration each session; reset recovers from inadvertent changes; hiding colorbar is useful for publication multi-panel figures. |
| **Input** | Any active Brainstorm figure. |
| **Output** | Saved preferences; colorbar visibility; optional dedicated colormap management window. |
| **Key Parameters** | Reset: double-click colorbar OR Restore defaults menu; Display colorbar: boolean; Permanent menu: boolean. |
| **Common Mistakes** | Not knowing that double-clicking the colorbar is the fastest reset method. |
| **Clinical Relevance** | Indirect — consistent colormap settings across figures in research reports enforced through saved preferences. |
| **Mathematical Basis** | N/A — UI configuration step. |
| **Limitations** | User preferences are local to the workstation; shared workstations require re-configuration. |
| **Related Concepts** | User preferences, figure export, publication figures. |

---

### Step 6: Perceptually Uniform Colormaps — viridis, magma, Turbo

| Dimension | Content |
|---|---|
| **What** | Use new default colormaps (viridis, viridis2, magma, Turbo) designed with linear lightness and hue changes to avoid perceptual artifacts. |
| **Why** | Non-perceptually-uniform colormaps (jet, rainbow) create false visual boundaries and conceal data features; equal data differences should appear as equal visual differences. |
| **Input** | Any figure requiring colormap assignment. |
| **Output** | Visualization using perceptually uniform color encoding. |
| **Key Parameters** | viridis: blue-green-yellow sequential; magma: black-purple-orange-white; Turbo: Google's improved rainbow; all designed using viscm tool. |
| **Common Mistakes** | Continuing to use jet when perceptually uniform alternatives are available; jet creates false perceptual hotspots. |
| **Clinical Relevance** | Indirect — perceptually uniform colormaps ensure small amplitude differences in epileptic source maps are neither concealed nor exaggerated by colormap choice. |
| **Mathematical Basis** | Perceptual uniformity achieved by linear L* (lightness) progression in CIELAB color space; viscm tool optimizes to minimize perceptual non-linearities. [UNCERTAIN: exact optimization criterion for Brainstorm-specific implementations] |
| **Limitations** | Turbo is not fully colorblind-safe; viridis is colorblind-friendly. Some audiences find perceptually uniform colormaps less intuitive than jet/rainbow. |
| **Related Concepts** | Perceptual uniformity, CIELAB color space, viscm, jet colormap problems, colorblind accessibility. |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Colormap | An [Nx3] matrix where each row is an [R, G, B] triple (0-1 scale) mapping scalar values to display colors. | visualization |
| Global maximum | Color mapping mode using file-wide min/max; enables cross-time amplitude comparison. | visualization |
| Local maximum | Color mapping mode using current frame's min/max; maximizes contrast but prevents cross-time comparison. | visualization |
| Perceptual uniformity | Property of colormaps where equal data differences produce equal perceived color differences. | visualization |
| viridis | Perceptually uniform sequential colormap (blue-green-yellow) with linear lightness. | visualization |
| Turbo | Google's improved rainbow colormap; perceptually linear alternative to jet. | visualization |
| Brightness | Colormap adjustment shifting the center of the color array up or down. | visualization |
| Contrast | Colormap adjustment changing the distance between first and last colors. | visualization |
| Absolute values display | Colormap option mapping absolute value of data, constraining display to positive values. | visualization |
| viscm | Python tool for designing and evaluating perceptually uniform colormaps. | software |

---

## Menu Paths

- `Colormaps > [data type]` (main Brainstorm window)
- `Right-click figure > Colormap: MEG recordings`
- `Right-click figure > Colormap: MEG recordings > Colormap > New`
- `Right-click figure > Colormap: MEG recordings > Colormap > Delete`
- `Extra > Show GFP`
- `Colormap popup > Restore defaults`
- `Colormap popup > Display colorbar`
- `Colormap popup > Permanent menu`

---

## Parameters Table

| Parameter | Value | Range | Notes |
|---|---|---|---|
| Brightness | 0 | -80 to +80 | Positive = brighter; negative = darker |
| Contrast | 0 | -80 to +80 | Positive = higher contrast |
| Maximum method | Local (exploration) | Global / Local / Custom | Local easier but misleading for magnitudes |
| Range option | [-max, max] | [-max,max] / [min,max] | Ignored when Maximum = Custom |
| Color count (custom) | user-defined | positive integer | Lookup table size |

---

## External Tools

| Tool | Purpose | URL |
|---|---|---|
| viscm | Design and evaluate perceptually uniform colormaps | https://github.com/matplotlib/viscm |

---

## Concept Connections

| From | To | Relationship |
|---|---|---|
| Colormaps | Source estimation visualization (Tutorial 22) | enables |
| Colormaps | Time-frequency visualization (Tutorial 24) | enables |
| Global maximum | Local maximum | contrasts |
| jet colormap | viridis/Turbo | contrasts |
| Perceptual uniformity | viridis | is_a_type_of |
| Perceptual uniformity | Turbo | is_a_type_of |

---

## Clinical Connections

- Non-perceptually-uniform colormaps (jet) create false visual hotspots in epilepsy source maps that may mislead localization in research contexts.
- Global maximum mapping is essential when comparing ictal vs. interictal source amplitude; Local mapping falsely equates both.
- Consistent colormap settings across patient and control group figures are required for valid visual comparison in research publications.

---

## Uncertainty Flags and Content Gaps

- [UNCERTAIN: exact optimization criterion for Brainstorm's viridis/magma implementations]
- [UNCERTAIN: whether Turbo is fully colorblind-safe — source does not address colorblind accessibility explicitly]
- [CONTENT GAP: No guidance on which colormaps are recommended for specific data types (sources vs. time-frequency vs. statistics)]
- [CONTENT GAP: No discussion of colorblind accessibility for standard colormap options]

---

_Research and education only. Not medical advice._
