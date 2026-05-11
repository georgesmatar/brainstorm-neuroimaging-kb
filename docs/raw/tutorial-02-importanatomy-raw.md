---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy
tutorial_number: 2
tutorial_slug: importanatomy
fetched_at: 2026-05-04T00:00:00
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/CoordinateSystems
    text: CoordinateSystems page
  - url: https://neuroimage.usc.edu/brainstorm/Installation
    text: Installation page
extraction_quality: complete
extraction_notes: All sections extracted. Authors and last-edited date preserved.
---

# Tutorial 2: Import the Subject Anatomy

**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet, Chinmay Chinara

## Overview

Brainstorm organizes its database and processing workflow around anatomical information paired with MEG/EEG recordings, primarily to enable brain source estimation from neuroimaging data. The platform requires accurate spatial modeling of the head and sensors.

## Contents

1. Download
2. Create a new subject
3. Right-click doesn't work
4. Import the anatomy
5. Using the MRI Viewer
6. Fiducial points
7. Validation
8. Graphic bugs
9. MNI normalization
10. Alternatives

## Download

- Access the Download page and obtain **sample_introduction.zip**
- Extract to a folder separate from Brainstorm directories
- Keep original data files outside program and database folders

## Create a New Subject

1. Switch to anatomy view (first button above database explorer)
2. Right-click on TutorialIntroduction folder > New subject
   - Alternatively: File > New subject menu
3. Edit subject name and settings in the window
4. Keep default settings and click [Save]

## Right-Click Troubleshooting

If right-click menus don't appear:
- Connect standard external mouse with two buttons
- Some Apple pointing devices have compatibility issues with Java/Matlab
- Try adjusting trackpad configuration in system preferences

## Import the Anatomy

Brain source estimation requires three files:
- T1-weighted MRI volume
- Cortex envelope
- Head surface

Brainstorm cannot extract cortex from MRI; use external programs. Supported segmentation tools include FreeSurfer, BrainSuite, BrainVISA, CAT12, and CIVET. CAT12 is fully interfaced as a Brainstorm plugin; FreeSurfer is the reference standard.

### Import Process

1. Confirm anatomy view is active
2. Right-click subject folder > **Import anatomy folder**
   - File format: **FreeSurfer + Volume atlases**
   - Select folder: **sample_introduction/anatomy**
   - Click [Open]
3. Set cortex surface vertices: **15000** (default)
   - Represents balance between spatial accuracy and computation speed
4. Verify MRI views (axial/coronal/sagittal) are correct
5. Confirm marker position on left cheek

## Using the MRI Viewer

### Navigation
- Click MRI slices to move cursor
- Use sliders below views
- Mouse wheel scrolls through slices (after selecting view)
- MacBook: Two-finger up/down motion scrolls

### Zoom
- Use magnifying glass buttons at figure bottom
- Keyboard shortcuts: [+]/[-] or [CTRL]+mouse wheel

### Image Contrast
- Right-click and hold, move up/down on image

### Point Selection
- Position cursor and click corresponding [Set] button

### 3D Head Surface
- Click "View 3D head surface" button
- Computes and displays head surface
- Click surface to move cursor coordinates
- Floating fiducials appear if undefined

### Coordinate Systems Information
- Detailed on CoordinateSystems page

### Popup Operations (Right-Click)
- **Colormap**: Edit colormap settings
- **Anatomical atlas**: Select and toggle anatomical parcellations
- **Views**: Set predefined orientation
  - Apply MNI coordinates to all figures
  - Apply SCS coordinates to all figures
  - View in 3D orthogonal slices
- **Snapshots**: Save images or movies
- **Figure**: Change figure options or edit with Matlab tools

## Fiducial Points

Brainstorm uses reference points in MRI for file alignment.

### Required (Subject Coordinate System - SCS)
- **Nasion (NAS)**: MRI coordinates 127, 213, 139
- **Left ear (LPA)**: MRI coordinates 52, 113, 96
- **Right ear (RPA)**: MRI coordinates 202, 113, 91
- Used to register MEG/EEG sensors on MRI

### Optional (Neuroimaging Coordinate System - NCS)
- **Anterior commissure (AC)**: MRI coordinates 127, 119, 149
- **Posterior commissure (PC)**: MRI coordinates 128, 93, 141
- **Interhemispheric point (IH)**: MRI coordinates 131, 114, 206
- MNI normalization sets these automatically

For detailed instructions on locating these points, see the CoordinateSystems page.

### Manual Coordinate Entry
- Right-click figure > Edit fiducials positions > MRI coordinates
- Copy-paste known coordinates instead of pointing

## Validation

1. Click [Save] button at MRI Viewer bottom-right
2. FreeSurfer folder import resumes automatically
3. New files appear in database with 3D cortex and scalp visualization
4. Marker visible on left cheek as expected
5. Close all figures using toolbar button to clear memory

## Graphic Bugs

If cortex surface doesn't display through head surface or other 3D issues occur:

- Update graphics card drivers
- Upgrade Matlab version
- Run compiled Brainstorm version (see Installation)
- Disable OpenGL hardware acceleration: File > Edit preferences > Software or Disabled
- Send bug report to MathWorks
- Linux users with integrated/NVIDIA GPU: Verify NVIDIA is primary GPU (Ubuntu, Debian, Arch Linux documentation available)

## MNI Normalization

Normalized MNI coordinate system enables comparison with literature and other imaging modalities.

### Computing Transformation

Two options available:

1. In MRI Viewer: Click "**Click here to compute MNI normalization**"
2. In database explorer: Right-click MRI > **MNI normalization**

### Method Selection

Select **maff8**: Embedded in Brainstorm, doesn't require SPM12 installation. Requires automatic download of SPM12 Tissue Probability Maps. If offline, see Installation page instructions.

Based on affine co-registration with MNI ICBM152 template from SPM software (reference: Ashburner J, Friston KJ, "Unified segmentation," NeuroImage 2005).

### Results

- Normalization doesn't modify anatomy
- Saves transformation enabling Brainstorm-to-MNI coordinate conversion
- New information line appears in MRI Viewer
- Automatically sets AC, PC, IH points if undefined
- Verify correct positioning after computation

### MacOS Troubleshooting

Error: "**mexmaci64 cannot be opened because the developer cannot be verified**"

- Brainstorm forum: [Link provided]
- SPM12 website: [Link provided]
- FieldTrip website: [Link provided]

## Alternatives

### Poor Head Surface Quality
- Compute alternative with different properties

### No Individual Anatomy

If lacking individual MR scan or quality too low for FreeSurfer:
- **No anatomical data**: Use default anatomy
- **Digitized head shape available**: Warp default anatomy

### FreeSurfer Import Options

**Automated import**: Menu **Import anatomy folder (auto)**
- Computes linear MNI normalization first
- Uses default fiducials from MNI space
- Automatically uses 15000 cortex vertices
- No manual fiducial selection required

**FreeSurfer format options**:
- **FreeSurfer + Volume atlases**: Imports ASEG parcellation (slower, larger drive space)
- **FreeSurfer**: Basic import without volume atlases
- **FreeSurfer + cortical thickness**: Also imports thickness as source files

---

**Feedback**: Comments, bug reports, suggestions, questions accepted via email

*Last edited 2026-02-09 08:22:18*
