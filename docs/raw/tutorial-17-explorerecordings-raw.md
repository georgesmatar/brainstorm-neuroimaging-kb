---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings
tutorial_number: 17
tutorial_slug: explorerecordings
fetched_at: 2026-05-04T00:00:00
links_found:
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
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps
    text: "18"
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
extraction_notes: Full content extracted. Images and interactive figures not extractable.
---

# Tutorial 17: Visual exploration of Brainstorm Recordings

## Overview

This tutorial demonstrates Brainstorm's graphical representation and interactive exploration options for evoked responses, including spatial sensor maps, temporal averages, and methods for capturing and saving visualizations.

## Main Content Sections

### 2D/3D Topography

Sensor values at specific time points can be represented on a surface, with amplitude values assigned colors via colormaps. This "sensor topography" shows spatial distribution of magnetic fields or electric potentials.

**Display options:**
- **3D sensor cap**: Real 3D positions of sensors
- **2D sensor cap**: Sensors projected on 2D plane with realistic distribution
- **2D disc**: Sensors projected on sphere, displayed as flat disc (sometimes distorted)

Access via: Right-click on file > MEG > select desired menu option

**Additional features:**
- Add sensor markers and labels via: Right-click > Channels > "Display sensors/labels" (Ctrl+E)
- Adjust contour lines: Right-click > Contour lines > 0-20
- For EEG/sEEG/ECoG: Additional "3D Electrode" representation mode available

### Magnetic Interpolation

By default, MEG views re-interpolate recorded fields for smoother displays using inverse and forward problems to reconstruct magnetic fields on high-resolution virtual magnetometer surfaces.

On Elekta-Neuromag systems, this converts planar gradiometer topographies to magnetometer topographies. The "No magnetic interpolation" menu offers the same views using spatial interpolation between sensors instead.

### 2D Layout

Represents spatial information (values positioned at actual sensor locations) and temporal information (signal around current time) in a single figure.

**Features:**
- Light gray lines indicate zero amplitude (horizontal) and current time (vertical)
- Zoom controls at bottom-right corner
- Keyboard shortcuts: **Ctrl+mouse wheel** (zoom in/out), **Shift+mouse wheel** (alternative zoom)
- Multi-sensor selection: **Right-click and move mouse** to enlarge selection rectangle
- Compare multiple files: Select multiple files > right-click > 2DLayout

### Display as Image

Shows time series information with sensor values represented by colors instead of lines.

### Time Selection

Click and drag on white area of time series figure to create transparent blue selection rectangle.

**Right-click options within selection:**
- **Set current time**: Move time cursor to right-click location (shortcut: Shift+Click)
- **Set selection manually**: Type beginning and end times in milliseconds
- **Average time**: Average over selected window, save as new database file
- **Export to database**: Extract recordings and save in new file
- **Export to file**: Save to user-defined file (not in database)
- **Export to Matlab**: Export selection as variable in Matlab workspace

### Snapshots

**Operating system methods:**
- **Windows/Linux**: Press PrintScreen key; Alt+PrintScreen copies only selected figure
- **MacOS**: Multiple options available

**Snapshot menu options** (available via right-click on figures):
- **Save as image**: Save figure without title bar and borders; many formats available
- **Open as image**: Capture figure and open as image for visual comparison
- **Open as figure**: Copy as new Matlab figure with interactivity
- **Contact sheet and movies**: See next section
- **Export to database**: Save recordings as new database entry
- **Export to file**: Save time series in exchange file formats
- **Export to Matlab**: Export structure to Matlab workspace variable
- **Save as SSP projector**: Create SSP projector removing current topography
- **Save surface**: Save surface with current modifiers applied

### Movie Studio

**Movie options:**
- **Movie (horizontal/vertical)**: Rotate 3D scene spatially
- **Movie (time): Selected figure**: Create .avi movies showing evolution of selected figure
  - Movie dimensions depend on figure size on screen; resize before using
  - Use zoom and panning to allow space for time stamp at bottom-left
  - Keep figure visible during rendering
- **Movie (time): All figures**: Capture all open figures simultaneously
  - Arrange figures as desired before creating movie

### Contact Sheets

Large image representing many time frames of same figure.

**Recommendations:**
- Reduce figure size to prevent excessively large final image
- Zoom in, move, and hide colorbar if desired
- Keep figure visible during capture
- Resulting image displayed in viewer with zoom (menu or wheel), move (click+move), and save (File > Save as) capabilities

### Edit the Figures

All figures editable via Figure popup menu.

**Options:**
- "**Matlab controls**" and "**Plot edit toolbar**": Provides all Matlab environment tools
- "**Edit plot**" button: Edit graphic properties; unselect to restore regular Brainstorm interactivity

## Mouse Shortcuts

**Scroll:**
- Mouse wheel: Zoom in/out
- Ctrl+mouse wheel: Change displayed time window length (2D Layout) or vertical zoom (time series)

**Click:**
- Left click+move: Rotate (3D) or select (time)
- Middle click+move: Pan in zoomed figure
- Left click+right click+move: Pan in zoomed figure
- Shift+left click: Force set current time, ignoring line clicks (time series)
- Right click+move: Vertical zoom (time series) or select sensors (2D topography)
- Right click: Popup menu
- Double-click: Restore initial view

**Click on specific elements:**
- Click on line: Select sensor
- Shift+click on line: Select sensor and unselect all others (2D topography)
- Click on colorbar+move: Change contrast (up/down) and brightness (left/right)

## Keyboard Shortcuts

**Navigation:**
- Arrows (Left, Right, PageUp, PageDown): Move in time

**Sensor management:**
- Delete: Mark selected sensors as bad
- Shift+Delete: Mark non-selected sensors as bad (keeps only selected)
- Escape: Unselect all sensors
- Shift+Escape: Set all bad sensors as good

**View controls:**
- Enter: View time series for selected sensors
- Ctrl+A: Show axis on 3D figures (X,Y,Z)
- Ctrl+B: Set trial as bad
- Ctrl+D: Dock/undock figure in Matlab's figures list
- Ctrl+E: Show sensor markers and labels (E=Electrode) or add event marker
- Ctrl+F: Copy figure, remove callbacks, detach from Brainstorm management
- Ctrl+I: Save figure as image
- Ctrl+J: Open figure as image
- Ctrl+R: Open Time series view (R=Recordings)
- Ctrl+S: Open Sources view (S=Sources)
- Ctrl+T: Open 2D sensor cap view (T=Topography)

**Montage and views:**
- Shift+letter: Change selected montage
- F1, F2, F3 (with/without Shift): Call database navigator (F1=subject, F2=condition, F3=file)
- 1-0 (number keys): Set pre-defined 3D view
- +/-: Increase/decrease channel gain (vertical zoom for time series)
- =: Apply view to all figures
- *: Apply montage to all figures

**MacOS-specific:**
- PageDown: Fn+DOWN
- PageUp: Fn+UP
- F1: Fn+F1
- Mouse wheel: Two-finger up/down on MacBook trackpad

## Graphic Bugs

If graphic problems occur with OpenGL:

**Solutions:**
- Update graphics card drivers
- Upgrade Matlab version
- Run compiled version of Brainstorm
- Turn off OpenGL hardware acceleration: Menu File > Edit preferences > Software or Disabled
- Send bug report to Mathworks

## Tutorial Navigation

Part of sequential tutorials: [1-28 tutorials listed with links to each]

**Current position:** Tutorial 17 (ExploreRecordings)

---

**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet

**Last edited:** 2019-03-14 23:59:12
