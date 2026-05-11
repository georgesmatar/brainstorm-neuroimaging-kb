---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile
tutorial_number: 4
tutorial_slug: channelfile
fetched_at: 2026-05-04T00:00:00
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/CoordinateSystems
    text: Coordinate systems / Brainstorm .pos files
extraction_quality: complete
extraction_notes: All sections extracted including channel file structure and useful functions. Authors and last-edited date preserved.
---

# Tutorial 4: Channel file / MEG-MRI coregistration

## Authors
Francois Tadel, Elizabeth Bock, Sylvain Baillet

## Overview
This tutorial covers sensor alignment with MRI and subject anatomy before analyzing MEG/EEG recordings. Topics include linking raw files to the database, automatic and manual registration, and channel file editing.

## Contents
1. License
2. Presentation of the experiment
3. Link the raw files to the database
4. Automatic registration
5. New files and folders
6. Review vs Import
7. Display the sensors
8. Sensor map
9. Manual registration
10. Multiple runs and head positions
11. Edit the channel file
12. On the hard drive
13. Additional documentation

## License
Dataset collected by MEG Unit Lab, McConnell Brain Imaging Center, Montreal Neurological Institute, McGill University, Canada. Released in the Public Domain. Authors request citation in publications: "Elizabeth Bock, Peter Donhauser, Francois Tadel and Sylvain Baillet" and reference to Brainstorm seminal publication.

## Presentation of the Experiment

### Experiment Details
- One subject, two 6-minute acquisition runs
- Binaural intra-aural earphone stimulation with eyes open viewing fixation cross
- Each run contains:
  - 200 regular beeps (440Hz)
  - 40 deviant beeps (554.4Hz, 4 semitones higher)
- Random inter-stimulus interval: 0.7s to 1.7s uniformly distributed
- Subject pressed button with right index finger detecting deviants
- Auditory stimuli generated with Matlab Psychophysics toolbox

### MEG Acquisition
- Acquisition at 2400Hz with CTF 275 system, subject in sitting position
- Recorded at Montreal Neurological Institute in December 2013
- Anti-aliasing low-pass filter at 600Hz, 3rd order gradient
- **Downsampled from 2400Hz to 600Hz** for tutorial accessibility

### Recorded Channels (340 total)
- 1 Stim channel (UPPT001, #1)
- 1 Audio signal (UADC001, #316)
- 1 Response channel (UDIO001, #2)
- 26 MEG reference sensors (#5-#30)
- 274 MEG axial gradiometers (#31-#304)
- 2 EEG electrodes: Cz, Pz (#305-#306)
- 1 ECG bipolar (#307)
- 2 EOG bipolar: vertical #308, horizontal #309
- 12 Head tracking channels: Nasion XYZ, Left XYZ, Right XYZ, Error N/L/R (#317-#328)
- 20 Unused channels (#3, #4, #310-#315, #329-340)

### Datasets
- **S01_AEF_20131218_01_600Hz.ds**: Run #1, 360s, 200 standard + 40 deviants
- **S01_AEF_20131218_02_600Hz.ds**: Run #2, 360s, 200 standard + 40 deviants
- **S01_Noise_20131218_02_600Hz.ds**: Empty room recordings, 30s long

### Average Reaction Times
- Run #1: 515ms +/- 108ms
- Run #2: 596ms +/- 134ms

### Head Shape and Fiducial Points
- 3D digitization using Polhemus Fastrak device driven by Brainstorm (S01_20131218_01.pos)
- Output file contains:
  - Center positions of CTF coils
  - Anatomical reference positions: Nasion and connections tragus/helix
  - Approximately 150 head points on hard parts of head (no soft tissues)

## Link the Raw Files to the Database

### Steps
1. Switch to "functional data" view
2. Right-click on subject folder > **Review raw file**
   - Select file format: "MEG/EEG: CTF (*.ds...)"
   - Select all .ds folders in: sample_introduction/data
3. Refine registration: **YES**
4. Percentage of head points to ignore: **0**

## Automatic Registration

Registration occurs in two steps using fiducial points followed by head shape refinement.

### Step 1: Fiducials
Registration based on three reference points defining Subject Coordinate System (SCS):
- **Nasion**
- **Left ear** (LPA)
- **Right ear** (RPA)

These points were marked in MRI viewer previously and digitized before MEG acquisition using tracking device (Polhemus FastTrak or Patriot). Position saved in dataset.

**Registration Limitations:**
- Approximate results only
- Potential error of 1cm or more due to:
  - Tracking system imprecision
  - Difficulty identifying points on MRI
  - Imprecise point definition
- Quality error propagates through source analysis

### Step 2: Head Shape
- Two head shape versions exist:
  - MRI version (grey surface)
  - Polhemus digitizer version at MEG/EEG acquisition (green dots)
- Iterative algorithm finds better fit between head shapes, improving NAS/LPA/RPA registration
- Technique significantly improves MRI-MEG/EEG sensor registration

**Tolerance Process:**
If percentage of head points to ignore exceeds zero:
1. Fit performed with all points
2. Head points most distant to cortex removed
3. Fit executed again with remaining points

**Visual Verification:**
- Yellow surface represents MEG helmet
- If grey head surface intersects yellow helmet surface, registration is incorrect
- Distance window reported between scalp and head points serves as verification reference

### Defaced Volumes
For defaced MRI images (de-identified), remove head points below nasion before automatic registration to prevent bias.

## New Files and Folders

### Created Folder Structure
Three new folders representing MEG datasets:
- **S01_AEF_20131218_01_600Hz**: Subject01, Auditory Evoked Field, 18-Dec-2013, run #01
- **S01_AEF_20131218_02_600Hz**: Subject01, Auditory Evoked Field, 18-Dec-2013, run #02
- **S01_Noise_20131218_02_600Hz**: Subject01, Noise recordings

All downsampled from 2400Hz to 600Hz.

### Contents of Each Folder
- **Channel file**: Defines channel types, names, sensor positions, head shape, and acquisition details. Total data channels indicated in parenthesis (340).
- **Link to raw file**: Connection to original file. Meta-data (sampling rate, number of samples, event markers, acquisition details) copied to link. MEG/EEG recordings not copied; values read directly from .ds folder.

## Review vs Import

### Review Raw File
- Creates link to original continuous data file
- Reads header and sensor information
- Does not copy recordings to database
- Most artifact cleaning performed using links

### Import MEG/EEG
- Extracts segments (epochs) from external file
- Saves copies in Brainstorm database
- Use after full pre-processing
- For already epoched or averaged files

## Display the Sensors

Right-click on CTF channels file display menu options:

### Display Options
- **CTF Helmet**: Inner surface of MEG helmet
- **CTF coils (MEG)**: MEG head coils, axial gradiometers, coils close to head
  - Small squares approximate sensor shape in forward model
- **CTF coils (ALL)**: All MEG sensors including reference magnetometers and gradiometers
  - Red segment represents coil orientation
- **MEG**: Small white dots, selectable by clicking
- **ECG / EOG**: Menu available but not recommended
- **Misc**: EEG electrode positions (Cz, Pz)

Use **[Close all]** button to close figures when complete.

## Sensor Map
CTF system sensor names map available. Click image for larger version.

[UNEXTRACTABLE: CTF sensor map image]

## Manual Registration

If automatic alignment fails or digitization issues occurred, manually realign sensors. Right-click on channel file > **MRI Registration**:

### Options
- **Check**: Display information verifying registration
- **Edit**: Manual MEG helmet movement relative to head
  - Right-click+move up/down applies operation
  - Refines headshape alignment with digitized points
  - **IMPORTANT**: Cannot correct poor subject positioning in helmet
- **Refine using head points**: Runs automatic registration described earlier

### Head Point Distance
- Right-click figure > Channels > **Color head points by distance** (CTRL+H)
- Colorbar shows millimeters distance of each point to scalp
- Computed by bst_surfdist.m

[NOTE: Check registration scalp/sensors but no changes needed for tutorial.]

## Multiple Runs and Head Positions

Subject movement between runs changes MEG sensor position relative to head surface. Head localization coils detected and position updated at beginning of each run.

### Head Movement Analysis
- Two AEF runs acquired successively with position estimated at each run start
- Visual displacement evaluation: select both run channel files > right-click > Display sensors > MEG

### Grouping Trials from Multiple Runs

Three options for handling subject movements:

**Method 1: Separate Processing with Source-Level Averaging**
- Most accurate option
- Requires more work, computation time, storage

**Method 2: Ignore Movements**
- Acceptable if displacements minimal (less than 1cm)
- Faster processing, easier manipulation

**Method 3: Co-register MEG Runs**
- Process: Standardize > Co-register MEG runs
- Good for displacements under 2cm
- **Warning**: Not fully evaluated, use at own risk
- Does not work correctly with different SSP projectors for multiple runs

**For This Tutorial:** Method 1 illustrated; runs not co-registered.

## Edit the Channel File

Display table with all channel information. Right-click on channel file > **Edit channel file**:

### Channel Properties
- **Index**: Channel position in data matrix, editable for reordering
- **Name**: Channel name from acquisition device
- **Type**: Information type recorded
  - Options: MEG, EEG, EOG, ECG, EMG, Stim, Other, "Delete"
  - Change type if incorrectly classified (e.g., EOG saved as EEG)
  - Select "(Delete)" to remove channel
- **Group**: Sub-group definition for same-type channels
  - SEEG/ECOG: Each group represents depth electrode or grid
  - MEG/EEG: Not used
- **Comment**: Additional channel description
  - Do not edit MEG sensor information if populated
- **Loc**: Sensor position (x,y,z) in SCS coordinates
  - One column per coil and integration point
  - Do not modify from interface
- **Orient**: MEG coil orientation (x,y,z) in SCS coordinates
  - One column per Loc column
- **Weight**: Multiplication factor when multiple coils or integration points exist

### Editing Multiple Channels
Select multiple sensors, right-click to edit type or comment simultaneously.

Close without saving modifications.

## On the Hard Drive

Additional channel file fields accessible via File menu:
- **View file contents**
- **Export to Matlab**

### Channel File Structure (channel_*.mat)

- **Comment**: String displayed in Brainstorm database explorer
- **MegRefCoef**: Noise compensation matrix for CTF and 4D MEG recordings
- **Projector**: SSP/ICA projectors for artifact cleaning
- **TransfMeg / TransfMegLabel**: Transformations applied to MEG sensor positions
- **TransfEeg / TransfEegLabel**: Transformations applied to EEG electrode positions
- **HeadPoints**: Extra head points digitized with tracking system
- **Channel**: Array defining each channel individually
- **Clusters**: Channel cluster definitions with fields:
  - **Sensors**: Cell-array of channel names
  - **Label**: Cluster name string
  - **Color**: RGB values between 0 and 1 [R,G,B]
  - **Function**: Cluster function name (default: 'Mean')
- **History**: Operations performed on file via Brainstorm
  - View with File > View file history
- **IntraElectrodes**: iEEG device definition

### Useful Functions

#### Import Functions
- /toolbox/io/**import_channel.m**: Read channel file, save to database
- /toolbox/io/**in_channel_*.m**: Low-level format reading functions
- /toolbox/io/**in_bst_channel.m**: Read database-saved channel file

#### Manipulation Functions
- /toolbox/sensors/**channel_*.m**: Channel file manipulation routines
- /toolbox/gui/**view_channels**(ChannelFile, Modality, ...): Display sensors in 3D figure

## Additional Documentation

### Tutorials
- Coordinate systems / Brainstorm .pos files
- Polhemus headshape vs. vitamin E markers (Forum)
- Match known EEG locations to MRI image (Forum)
- Flipping EEG sensors left-right (Forum)
- Flipping MEG sensors left-right (Forum)
- Import SEEG/ECOG contact positions (Forum posts #2206, #1958, #2357)

---

**Page Information**
- Last edited 2023-03-16 11:39:23 by FrancoisTadel
- Powered by MoinMoin Wiki software
- Written in Python
- GPL licensed
- Valid HTML 4.01

**Feedback Section**
Comments, bug reports, suggestions, questions welcome. Email address field provided for responses.
