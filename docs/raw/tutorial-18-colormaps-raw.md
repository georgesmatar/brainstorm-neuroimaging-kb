---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps
tutorial_number: 18
tutorial_slug: colormaps
fetched_at: 2026-05-04T00:00:00
links_found:
  - url: https://github.com/matplotlib/viscm
    text: viscm
  - url: https://ai.googleblog.com/2019/08/turbo-improved-rainbow-colormap-for.html
    text: Turbo colormap source
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
    text: "1"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy
    text: "2"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy
    text: "3"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile
    text: "4"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw
    text: "5"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows
    text: "6"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers
    text: "7"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays
    text: "8"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor
    text: "9"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter
    text: "10"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels
    text: "11"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect
    text: "12"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsSsp
    text: "13"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments
    text: "14"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching
    text: "15"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging
    text: "16"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings
    text: "17"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters
    text: "19"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel
    text: "20"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance
    text: "21"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
    text: "22"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
    text: "23"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency
    text: "24"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Difference
    text: "25"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
    text: "26"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows
    text: "27"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
    text: "28"
extraction_quality: complete
extraction_notes: Full content extracted. Color array images and visual colormap examples not extractable.
---

# Tutorial 18: Colormaps

## Authors

Francois Tadel, Elizabeth Bock, Sylvain Baillet, Rana El Khoury Maroun

## Overview

"When displaying signals on the sensor array or on the cortex surface, we need to convert the amplitude of the signals into colors."

## Contents

1. Colormap menus
2. Standard color arrays
3. Custom color arrays
4. Color mapping
5. Colormap management
6. New default colormaps

## Colormap Menus

Brainstorm maintains multiple user-defined colormaps for: anatomy, EEG, MEG, sources, stat, time, and time-frequency data. Access via the Colormaps menu in the main window.

Users typically access colormap options through popup menus in specific figures:
- Right-click on figure → access "Colormap: MEG recordings" menu
- Changes apply to all similar figures
- Modifications save to user preferences automatically

## Standard Color Arrays

**Definition**: A colormap is an [Nx3] matrix where N represents available colors. Each color uses three values for red, green, and blue (0-1 scale in MATLAB).

### Colormap Components

**Colormap name**: Standard options include bone, gray, jet, rwb, and others. Selecting different names updates all similar-type figures.

**Brightness**: Moves the center of the color array up/down
- Example values: -80, 0, +80
- More applicable to single-tint colormaps (gray) than multi-color ones (rbw, jet, hsv)

**Contrast**: Changes distance between first and last colors
- Example values: -80, 0, +80

### Interactive Adjustment

Click directly on the color bar and hold:
- Move up/down → change brightness
- Move left/right → change contrast

## Custom Color Arrays

**Create new colormap**:
1. Open 2D sensor cap view for MEG sensors
2. Right-click → Colormap: MEG recordings > Colormap > New
3. Enter colormap name and desired color count

**Edit colors**:
- Each color represented by a small square
- Arrows in second row: select, delete (delete key), or edit (double-click)
- Click second row to add key colors
- MATLAB interpolates colors between key colors

**Delete custom colormap**: Use "Delete" menu option

## Color Mapping

After defining colors, establish how values map to them using minimum and maximum bounds.

### Absolute Values

Displays absolute value recordings instead of original values. Constrains color mapping to positive values only. Noted as "not very useful for exploring recordings: in EEG and MEG, the sign of the values is very important."

### Maximum Method Options

**Global**: Bounds set to extrema values in entire file
- Example: If min/max are [-200ft, +200ft] with rbw colormap: -200ft=blue, +200ft=red, 0ft=white
- Mapping identical across all time samples
- At t=0ms, topography may appear almost white due to low pre-response values

**Local**: Uses local min/max for current time frame and each figure
- Example: At t=0ms with extrema [-30ft, +30ft]: -30ft=blue, +30ft=red
- Easier to read but can be misleading about effect magnitude

**Custom**: Manually set min/max bounds (non-symmetrical allowed)
- Example: Setting [-40, +20] ft makes white correspond to ~-10ft

Recommendation: "You can usually keep the option Local when looking at recordings, it is easier to read. But keep in mind that it is not because you see flashy colors that you necessarily have strong effects."

### Range Options

**[-max, max]**: Symmetrical colorbar around absolute maximum value
- Example: At t=170ms with range [-220ft, +90ft], uses [-220ft, +220ft]

**[min, max]**: Uses real min and max values
- Useful for non-zero-centered data
- Example: At t=170ms, mapping [-220ft, +90ft] with white at non-zero position

[NOTE: Range option ignored when "Maximum: Custom" is selected]

## Colormap Management

Changes save automatically to user preferences and persist across sessions.

**Reset to defaults**:
- Double-click on color bar, OR
- Use "Restore defaults" menu

**Additional options**:
- **Display colorbar**: Hide color bar (useful for contact sheets and movies)
- **Permanent menu**: Open dedicated window for faster access

## New Default Colormaps

Recent updates addressed limitations in original colormaps: lack of linear lightness and perceptual uniformity. These issues can hide details or create false features in visualizations.

### New colormaps created:
- Multiple new default colormaps designed with linear lightness and hue changes
- viridis
- viridis2
- magma
- Turbo

**Tools used**: [viscm](https://github.com/matplotlib/viscm) tool for linear lightness and hue change design

**Reference**: colormap_optimization.pdf details the work

### Turbo Colormap - JET Alternative

New "Turbo" colormap created by Google as improved rainbow alternative to JET, providing perceptually linear results.

**Source**: https://ai.googleblog.com/2019/08/turbo-improved-rainbow-colormap-for.html
