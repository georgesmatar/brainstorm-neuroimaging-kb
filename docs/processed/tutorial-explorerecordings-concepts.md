# Tutorial 17: Visual Exploration of Brainstorm Recordings — Concepts

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings
**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet
**Extracted:** 2026-05-04

---

## Overview

Tutorial 17 covers Brainstorm's graphical and interactive tools for exploring averaged EEG/MEG recordings. It covers 2D and 3D sensor topography, the 2D layout view, magnetic field interpolation, time selection and export, snapshot/movie creation, and MATLAB figure editing.

**Prerequisites:** Tutorials 1-16; at minimum an averaged EEG/MEG recording in the Brainstorm database.

---

## Steps and Ten Dimensions

### Step 1 — Display 2D/3D Sensor Topography

| Dimension | Detail |
|---|---|
| What | Render sensor amplitude values as a spatial color map on 2D or 3D sensor-cap representations at a given time point. |
| Why | Provides spatial context for magnetic fields or electric potentials across the sensor array. |
| Input | Averaged or epoched EEG/MEG recording; channel locations registered. |
| Output | Interactive 3D sensor cap, 2D sensor cap, or 2D disc figure. |
| Key Parameters | Display mode (3D/2D cap/2D disc); contour lines (0-20); sensor markers (Ctrl+E). |
| Common Mistakes | 2D disc introduces geometric distortion; ignoring colormap scaling leads to misinterpretation. |
| Clinical Relevance | Topographic maps reveal spatial signatures of epileptiform discharges or evoked responses. |
| Math | Affine mapping of amplitude to colormap RGB; magnetic interpolation uses inverse+forward problem. |
| Limitations | Reflects mixed source contributions; spatial resolution limited by sensor density. |
| Related Concepts | colormap, sensor topography, 2D layout, magnetic interpolation, dipole. |

**Parameters:**

| Name | Default | Range | Notes |
|---|---|---|---|
| Contour lines | 0 | 0-20 | Iso-amplitude contour lines on map |
| Display mode | 3D sensor cap | 3D cap / 2D cap / 2D disc | Sensor position geometry |

---

### Step 2 — Use Magnetic Interpolation

| Dimension | Detail |
|---|---|
| What | Re-interpolate MEG fields onto a high-resolution virtual magnetometer surface using inverse/forward problems. |
| Why | Produces smoother topographies more faithfully representing the underlying electromagnetic field. |
| Input | MEG recording (Elekta-Neuromag or compatible). |
| Output | Smoothed topographic figure on virtual high-resolution surface. |
| Key Parameters | Interpolation method: magnetic (default) vs spatial. |
| Common Mistakes | Confusing the interpolated display with actual recorded sensor values. |
| Clinical Relevance | Smoother maps aid visual identification of field extrema linked to epileptogenic sources. |
| Math | Inverse problem estimates sources; forward problem re-computes field on denser virtual array. |
| Limitations | Adds computational assumptions; spatial interpolation avoids these assumptions. |
| Related Concepts | inverse problem, forward problem, MEG gradiometer, magnetometer. |

---

### Step 3 — Use 2D Layout View

| Dimension | Detail |
|---|---|
| What | Display each sensor's time series at its spatial location in a single combined figure. |
| Why | Simultaneous inspection of topographic patterns and waveform morphology. |
| Input | EEG/MEG recording; channel locations registered. |
| Output | 2D grid of mini time-series traces at sensor positions. |
| Key Parameters | Zoom (Ctrl+mouse wheel); time cursor (vertical line); zero line (horizontal). |
| Common Mistakes | Overlapping traces at low zoom with dense arrays; not using multi-file comparison. |
| Clinical Relevance | Shows propagation of interictal spikes or evoked responses across the scalp. |
| Math | N/A — UI configuration step; direct amplitude-vs-time plots. |
| Limitations | Cluttered with high-density arrays; does not reduce source ambiguity. |
| Related Concepts | sensor topography, time series, evoked response, 2D sensor cap. |

---

### Step 4 — Time Selection and Export

| Dimension | Detail |
|---|---|
| What | Click and drag to select a time window; export or average the selected segment. |
| Why | Extracts specific time windows for further analysis, storage, or external processing. |
| Input | Any open time-series figure with continuous or epoched recording. |
| Output | New database file, user file, or MATLAB workspace variable. |
| Key Parameters | Selection start/end (ms); options: Average time / Export to database / Export to file / Export to Matlab. |
| Common Mistakes | Exporting to file when intending to continue within Brainstorm; imprecise time bounds. |
| Clinical Relevance | Isolates specific components (N200, P300) or ictal onset windows. |
| Math | Temporal averaging: mean of amplitude across samples within selection window. |
| Limitations | Long or heterogeneous windows may obscure transient components. |
| Related Concepts | epoching, averaging, time window, export. |

---

### Step 5 — Capture Snapshots and Create Movies

| Dimension | Detail |
|---|---|
| What | Save figures as static images, contact sheets, or AVI movies of temporal evolution. |
| Why | Documentation, publication, presentations, and sharing of analysis results. |
| Input | One or more open Brainstorm figures. |
| Output | Image files, AVI movies, or MATLAB figure copies. |
| Key Parameters | Movie type (rotation / time evolution); Ctrl+I (save image); Ctrl+J (open as image). |
| Common Mistakes | Improper figure sizing before movie; colorbar not hidden for contact sheets; figure hidden during rendering. |
| Clinical Relevance | Indirect — reporting and publication of neuroimaging findings. |
| Math | N/A — UI export step. |
| Limitations | Movie resolution depends on screen figure size; no vector-format export. |
| Related Concepts | contact sheet, visualization, export, AVI. |

---

### Step 6 — Edit Figures with MATLAB Tools

| Dimension | Detail |
|---|---|
| What | Access MATLAB's native plot-editing toolbar within a Brainstorm figure to modify graphic properties. |
| Why | Fine-grained visual adjustments beyond Brainstorm defaults for publication quality. |
| Input | Any open Brainstorm figure. |
| Output | Modified figure with custom appearance. |
| Key Parameters | Matlab controls; Plot edit toolbar; Edit plot button toggle. |
| Common Mistakes | Forgetting to deactivate Edit plot mode before resuming Brainstorm-specific interactions. |
| Clinical Relevance | Indirect — improves research output presentation quality. |
| Math | N/A — UI configuration step. |
| Limitations | MATLAB editing mode disables Brainstorm mouse callbacks until deselected. |
| Related Concepts | visualization, MATLAB, figure export. |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Sensor topography | Spatial map displaying EEG/MEG amplitude values as colors at sensor positions. | visualization |
| 2D Layout | Brainstorm figure placing each sensor's time-series trace at its spatial location. | visualization |
| Magnetic interpolation | Method using inverse/forward problems to reconstruct MEG fields on a virtual high-resolution surface. | algorithm |
| Contact sheet | Composite image of many time frames of the same figure. | visualization |
| SSP projector | Signal Space Projection operator that removes a specific topographic component from recordings. | algorithm |
| 2D disc | Sensor display mode projecting sensors onto a sphere shown as a flat disc; may distort geometry. | visualization |

---

## Menu Paths

- `Right-click on file > MEG > 3D sensor cap`
- `Right-click on file > MEG > 2D sensor cap`
- `Right-click on file > MEG > 2D disc`
- `Right-click > Channels > Display sensors/labels` (Ctrl+E)
- `Right-click > Contour lines > [0-20]`
- `Right-click > Snapshot > Save as image` (Ctrl+I)
- `Right-click > Snapshot > Open as image` (Ctrl+J)
- `Right-click > Snapshot > Open as figure`
- `Right-click > Snapshot > Contact sheet and movies`
- `Right-click > Snapshot > Export to database`
- `Right-click > Snapshot > Export to file`
- `Right-click > Snapshot > Export to Matlab`
- `Right-click > Snapshot > Save as SSP projector`
- `File > Edit preferences > Software` (OpenGL fallback)

---

## Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| Ctrl+E | Show sensor markers and labels |
| Ctrl+I | Save figure as image |
| Ctrl+J | Open figure as image |
| Ctrl+R | Open time series view |
| Ctrl+S | Open sources view |
| Ctrl+T | Open 2D sensor cap view |
| Ctrl+A | Show X/Y/Z axis on 3D figures |
| Ctrl+B | Set trial as bad |
| Ctrl+F | Detach figure from Brainstorm |
| Arrows | Move in time |
| Delete | Mark selected sensors as bad |
| Shift+Delete | Mark non-selected sensors as bad |
| +/- | Increase/decrease channel gain |

---

## Concept Connections

| From | To | Relationship |
|---|---|---|
| Sensor topography | Colormap | requires |
| Magnetic interpolation | Forward problem | uses |
| Magnetic interpolation | Inverse problem | uses |
| 2D Layout | Sensor topography | is_a_type_of |
| Time selection | Epoching | enables |
| SSP projector | Artifact removal | enables |

---

## Uncertainty Flags

- [UNCERTAIN: exact list of image export formats not specified in source]
- [UNCERTAIN: system-specific magnetic interpolation behavior on non-Neuromag systems]
- [UNCERTAIN: whether newer Brainstorm versions support additional movie formats beyond .avi]

## Content Gaps

- [CONTENT GAP: No description of Display as Image mode beyond a one-line mention]
- [CONTENT GAP: OpenGL troubleshooting steps beyond listed workarounds not detailed]

---

_Research and education only. Not medical advice._
