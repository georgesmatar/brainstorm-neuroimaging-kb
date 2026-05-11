---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
tutorial_number: 23
tutorial_slug: scouts
fetched_at: 2026-05-04T00:00:00Z
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
    text: Tutorial 23: Scouts
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
    text: Source estimation
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency
    text: Time-frequency
extraction_quality: partial
extraction_notes: WebFetch returned a detailed extraction. Some inline UI image buttons, forum link URLs, and minor paragraph text may be incomplete. All procedural steps, parameter values, menu paths, and scout function definitions are preserved as returned.
---

# Tutorial 23: Scouts

**Authors:** Francois Tadel, Elizabeth Bock, Raymundo Cassani, John C Mosher, Richard Leahy, Sylvain Baillet

In Brainstorm terminology, a scout represents a region of interest (ROI) in the available source space.

## Contents

1. Hypothesis
2. Creating a scout
3. 3D display options
4. Scout function
5. Option: Absolute / relative
6. Multiple conditions
7. Other regions of interest
8. Multiple scouts
9. From the database explorer
10. Sign flip
11. Scout toolbar and menus
12. Scout region
13. On the hard drive
14. Additional documentation

---

## Hypothesis

Expected observations include:

- Bilateral response in the primary auditory cortex (P50, N100), in both experimental conditions (standard and deviant beeps)
- Bilateral activity in the inferior frontal gyrus and the auditory cortex corresponding to the detection of an abnormality (latency: 150–250 ms) for the deviant beeps only
- Decision making and motor preparation, for the deviant beeps only (after 300 ms)

---

## Creating a scout

The scouts are automatically saved in the surface file from which they are created, and they are loaded and automatically displayed each time the surface is loaded.

An atlas designates, in this context, a list of scouts.

### Steps to create first scout

- Open normalized standard average
- Go to first peak around 90 ms
- Switch to Scout tab, click first toolbar button (big cross)
- Click on 3D figure to place initial scout point
- Rename using double-click or Scout > Rename menu
- Letter codes shown (e.g., "LT" = left temporal lobe)

### Growing a scout

Most of the time, the aim of a scout is to extract the average activity over a larger region.

Scout size buttons:

- **[>]**: Add closest vertex
- **[<]**: Remove furthest vertex
- **[>>]**: Grow scout in all directions
- **[<<]**: Shrink scout in all directions
- **Constrained**: Only add vertices above threshold
- **Add vertex manually**: Use Select point button, click vertices
- **Remove vertex manually**: Hold SHIFT while clicking

Target: Grow scout A1L to **20 vertices** in non-constrained mode.

### Display time series

Select the scout in the list, click on the second button in the toolbar [Display scouts time series]. It displays the signal associated with this region for the entire time window (-100 ms to 500 ms).

---

## 3D display options

Toolbar buttons (right side of scouts list):

- [UNEXTRACTABLE: buttonLoad.gif] Load Atlas
- [UNEXTRACTABLE: buttonSave.gif] Save selected scouts
- [UNEXTRACTABLE: buttonSel.gif] Show all the scouts
- [UNEXTRACTABLE: buttonSel2.gif] Show only the selected scouts
- Hide all: Uncheck both buttons above
- [UNEXTRACTABLE: buttonContour.gif] Show / hide the contour line
- [UNEXTRACTABLE: buttonLabel.gif] Show / hide the scouts labels
- [UNEXTRACTABLE: buttonOpaque.gif] Scout patch: Opaque
- [UNEXTRACTABLE: buttonTransp.gif] Scout patch: Transparent
- [UNEXTRACTABLE: buttonNone.gif] Scout patch: None
- [UNEXTRACTABLE: buttonRegion.gif] Display region color instead of scout color
- [UNEXTRACTABLE: buttonMri.gif] Center MRI on scout

---

## Scout function

The signals are grouped together into one unique signal that is then used to represent the activity of the region of interest.

### Available scout functions

**Mean**: Average all the signals.

**PCA**: Take the first mode of the Principal Component Analysis decomposition of all the signals.

**Fast PCA**: Same as PCA function, but computes the first PCA decomposition based only on a subset of the strongest signals.

**Mean(norm)**: Average the absolute values of all the signals: mean(abs(signal))

**Max**: For each time point, get the maximum across all the vertices. Signed maximum: m = max(abs(signal)), scout = sign(signal(m)) * m

**Power**: Average the square of all the signals: mean(signal^2)

**RMS**: Square root of average the square of all the signals: sqrt(mean(signal^2))

**All**: Do not apply any operation on the scouts signals, returns all the signals.

[NOTE: The function selected here is ignored when running a process with a scout function option.]

---

## Option: Absolute / relative

Most of the time we are interested in visualizing the absolute values of the scouts time series, to compare the activation level in different conditions or subjects.

### Constrained dipoles

**Absolute**: abs(ScoutFunc(sources))

**Relative**: ScoutFunc(sources)

### Unconstrained dipoles

**Absolute**: Returns one time series: sqrt( ScoutFunc(Sx)² + ScoutFunc(Sy)² + ScoutFunc(Sz)² )

**Relative**: Returns three time series: A1L1=ScoutFunc(Sx), A1L2=ScoutFunc(Sy), A1L3=ScoutFunc(Sz)

[NOTE: This relative/absolute selection is a display option, it is not saved in the scouts themselves.]

---

## Multiple conditions

Steps to compare conditions:

1. Open normalized sources for deviant and standard conditions
2. Select scout A1L
3. Click Display scouts time series
4. Use "Uniform amplitude scale" checkbox to configure multiple axes
5. Select "Overlay: Files" option
6. Click Display again

Key observation: The Z-score value for the standard condition is a lot higher than the deviant condition because of the number of trials used for computing the two averages.

---

## Other regions of interest

### Setup instructions

- Open normalized average source files (standard and deviant)
- Add average recordings for deviant and standard conditions (Run#01)
- Smooth cortical surface at 70%
- For each region: navigate to time point, adjust amplitude threshold, identify area, click center, grow scout, rename
- Grow all regions to **20 vertices**

### Regions defined

**A1L**: Left primary auditory cortex (Heschl gyrus)
- The most visible region in both conditions
- Active during P50, N100, MMN, P200, P300
- Standard condition, t=90 ms, amplitude threshold=50%

**A1R**: Right primary auditory cortex (Heschl gyrus)
- Response less obvious than A1L
- Possible explanations: earplug adjustment, hearing impairment, stronger left response, source orientation
- Deviant condition, t=90 ms, amplitude threshold=50%

**IFGL**: Left inferior frontal gyrus (Brodmann area 44)
- Involved in the auditory processing, particularly while processing irregularities
- Can use "Brodmann-thresh" atlas for identification
- Deviant condition, t=130 ms, amplitude threshold=30%

**M1L**: Left motor cortex
- Subject taps with right index on deviant presentation
- The motor cortex responds at very early latencies together with the auditory cortex, in both conditions (50 ms and 100 ms)
- 170 ms peak in standard: inhibition (no motor response needed)
- 230 ms peak in deviant: motor preparation
- 350 ms: motor task begins
- Deviant condition, t=440 ms, amplitude threshold=25%

---

## Multiple scouts (advanced)

Steps:

1. Close everything
2. Open two normalized average source files (standard and deviant)
3. Select A1L and IFGL scouts simultaneously
4. Select "Overlay:Scouts", unselect "Overlay:Files", choose Absolute values
5. Click Display scouts time series

Observation: In both conditions, we observe similar early responses (P50 and N100), then it diverges. In the deviant condition, we observe a pattern A1-IFG-A1 that is absent in the standard condition.

---

## From the database explorer (advanced)

Once they are created, you can directly display the scouts time series from the database explorer.

Steps:

1. Close everything
2. Select "Overlay:Files", unselect "Overlay:Scouts"
3. Select two average recordings in Run#01 folder
4. Right-click > Scouts time series

If no scout is currently loaded in the Scout tab, it shows all the scouts available in the surface. If a surface is loaded, and at least one scout selected in the Scout tab, this popup menu would display only the selected scouts.

---

## Sign flip (advanced)

If the region is large enough to include vertices with normals in opposite directions, averaging the source values may cancel out the activity.

A mechanism was added in the scout calculation, to flip the sign of sources with opposite directions before the averaging. We start by finding the dominant orientation of the scout, then flip the sign of the values that are not in the same direction (scalar product of the orientations < 0).

Message displayed: `_BST> Flipped the sign of 7 sources._`

---

## Scout toolbar and menus (advanced)

### Menu: Atlas

**New atlas**:
- Empty atlas: Create new empty atlas
- Copy atlas: Duplicate atlas and scouts
- Copy selected scouts: Create new atlas with only selected scouts
- Source model options: Create "Source model" atlas for modeling constraints on merged regions
- Volume scouts: Create volume atlas for 3D scouts

**From subject anatomy**: Import as surface or volume scouts the ROIs defined in one of the volume parcellations available in the subject's anatomy.

**Load atlas**: Load ROIs or parcellation from FreeSurfer or BrainSuite

**Rename atlas**: Change atlas display name

**Delete atlas**: Delete atlas and all contained scouts

**Add scouts to atlas**: Load ROIs/parcellation and add to current atlas

**Subdivide atlas**: Splits all the scouts of the current atlas in smaller ROIs.

**Subdivide selected scouts**: Same, processes only selected scouts

**Surface clustering**: Create a parcellation of the cortex surface and saves it as a new atlas. Only the 'Homogeneous parcellation' clustering is currently available.

**Save modifications**: Force current modifications to be saved to cortex surface

**Undo all modifications**: Restore the atlas the way it was the last time the surface was loaded.

### Menu: Scout

**New: coordinates**: Create a new scout starting from the vertex that is the closest to the specified coordinates.

**Add vertices**: The user can select some points on the cortex surface and add them to the scout.

**Edit in MRI**: Open an interface to edit the selected scout as a 3D ROI, slice by slice.

**Set function**: Set scout function for selected scouts

**Set region**: Set cortical region for selected scouts

**Rename**: Rename selected scout (shortcut: double-click)

**Set color**: Change display color of selected scout

**Delete**: Delete selected scouts (shortcut: Delete key)

**Merge**: Join two or more selected scouts

**Duplicate**: Duplicate selected scouts

**Difference**: With two scouts A and B selected, this menu removes the vertices included in scout A from scout B, or vice versa.

**Intersect**: With two or more scouts selected, this menu creates a new scout with the vertices that are common for all the selected scouts.

**Export to Matlab**: Export the structures of the selected scouts to the Matlab environment and makes them accessible from the command window.

**Import from Matlab**: Import manually modified scout structures from Matlab command window

**Project to**: Project selected scout on another surface in database

**Project to: Contralateral hemisphere**: Transfer scouts defined on one hemisphere to the other hemisphere. This feature is only available with FreeSurfer.

**Edit surface**: Create a new surface containing only the desired parts (remove or keep only the selected scouts).

**Export as MRI mask**: Create a MRI mask/parcellation using selected scouts (all scouts are used if none is selected).

### Menu: Sources

**Correlation with sensor**: Create a new scout with all the sources that are strongly correlated with a given sensor.

**Expand with correlation**: Computes the correlation between the values for the scout's seed (first point) and all the other sources.

**Maximal value (new scout)**: Find the vertex with the maximal intensity at the current time, and create a scout centered on it.

**Maximal value (selected scout)**: Move the scout's seed to the source that has the maximum amplitude in the scout, at the current time.

**Simulate recordings**: Multiply the selected scouts with the forward model. Simulate the scalp data that would be recorded if only the selected cortex region was activated.

---

## Scout region (advanced)

A brain region in Brainstorm is following a hierarchy with three levels: hemisphere / lobe / sub-region.

The region for a scout can be set with the Scout > Set region menus, and is encoded in a string that contains at least 2 characters: 'HLxxx'.

- H = hemisphere (L, R, U)
- L = lobe (F, PF, C, P, T, O, L, U)
- xxx = sub-region name (optional)
- U = "Undefined"

When set, the region string is shown before the scout name in the list, representing only the defined levels.

---

## On the hard drive (advanced)

The scouts are saved in the surface file on which they have been defined.

Access via: Right-click selected cortex surface > View file contents

### File structure

**iAtlas**: Index of currently selected atlas for this surface

**Atlas**: Array of structures, each entry is one menu in Scout tab dropdown

- **Name**: Atlas label (reserved names: "User scouts", "Structures", "Source model")
- **Scouts**: Array of structures, one per scout
  - **Vertices**: Array of indices of scout member vertices
  - **Seed**: Index of central/most relevant point
  - **Color**: [r,b,g] color array, values 0–1
  - **Label**: Display name (must be unique in atlas)
  - **Function**: Scout function {'Mean', 'PCA', 'FastPCA', 'Mean_norm', 'Max', 'Power', 'All'}
  - **Region**: Code name for anatomical region
  - **Handles**: Graphic handles if displayed (empty in file)

### Useful functions

- `bst_scout_value`: Combine multiple signals into one
- `process_extract_scout`: Process "Extract > Scouts time series"
- `view_scouts`: Compute scouts time series and display in new figure

---

## Additional documentation

Forum topics referenced:
- Scout coordinates
- Coordinates of max value from scout
- Importing other FreeSurfer atlases

---

Last edited 2025-03-11 16:02:04 by RaymundoCassani
