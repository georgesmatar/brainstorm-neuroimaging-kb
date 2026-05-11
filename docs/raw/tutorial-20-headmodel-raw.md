---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel
tutorial_number: 20
tutorial_slug: headmodel
fetched_at: 2026-05-04T00:00:00
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/TutBem
    text: BEM with OpenMEEG
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/TutVolSource
    text: Volume source estimation
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Duneuro
    text: FEM head model
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewForward
    text: Forward Modeling - Qualitative Leadfield comparison
  - url: http://neuroimage.usc.edu/paperspdf/IEEEBME99.pdf
    text: EEG and MEG - Forward solutions for inverse methods
  - url: http://neuroimage.usc.edu/paperspdf/Phantom_Ver2.pdf
    text: A study of dipole localization accuracy for MEG and EEG using a human skull phantom
  - url: http://neuroimage.usc.edu/paperspdf/PMB99.pdf
    text: A sensor-weighted overlapping-sphere head model and exhaustive head model comparison for MEG
  - url: http://www.biomedical-engineering-online.com/content/9/1/45
    text: "OpenMEEG: opensource software for quasistatic bioelectromagnetics"
  - url: http://www.canada-meg-consortium.org/EN/MegBaillet5
    text: Electromagnetic neural source imaging
  - url: http://neuroimage.usc.edu/forums/showthread.php?1295
    text: Forum - Sensor modeling
  - url: http://neuroimage.usc.edu/forums/showthread.php?1525#post6718
    text: Forum - EEG reference
  - url: http://neuroimage.usc.edu/forums/showthread.php?1774
    text: Forum - EEG and default anatomy
  - url: http://neuroimage.usc.edu/forums/showthread.php?1878
    text: Forum - Mixed head models indices
  - url: http://neuroimage.usc.edu/forums/showthread.php?1837
    text: Forum - Gain matrix units for EEG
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
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps
    text: "18"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters
    text: "19"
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
extraction_notes: Full content extracted. Figures and interactive elements not extractable.
---

# Tutorial 20: Head modeling

**Authors:** Francois Tadel, Elizabeth Bock, John C Mosher, Richard Leahy, Sylvain Baillet

**Last edited:** 2026-01-29 08:17:03 by TakfarinasMedani

## Contents

1. Why estimate sources?
2. The origins of MEG/EEG signals
3. Source models
4. Forward model
5. Computation
6. Forward Modeling: Qualitative Leadfield comparison
7. Database explorer
8. On the hard drive
9. Additional documentation

## Why estimate sources?

Source reconstruction from MEG/EEG involves determining "which regions of the brain involved in a specific stimulus response or behavior" through source estimation.

**Key benefits:**
- Identifies and maps brain regions involved in stimulus responses
- Improves anatomical resolution beyond sensor pattern interpretation
- Achieves sub-centimeter localization accuracy under ideal conditions
- Provides spatial deconvolution of sensor data, discriminating between overlapping brain regions

**MEG-specific advantages:**
- Addresses head positioning variability (unlike EEG where electrodes attach to head)
- "The same MEG sensors may pick up signals from different parts of the brain" between acquisition runs

**Sensor technology considerations:**
- MEG manufacturers use different sensor types (magnetometers, gradiometers)
- EEG uses primarily one sensor type (electrodes measuring Volts)

**When source modeling may not be required:**
- Measuring signal latencies over broad regions
- Global signal properties across all or sensor clusters
- Questions not dependent on anatomical localization

## The Origins of MEG/EEG Signals

**Source:** Matti Hamalainen, 2007

**Primary signal generators:**
- Postsynaptic activity of cortical pyramidal neuron ensembles
- Cells demonstrate "elongated shapes" and "grouped in large assemblies"
- Oriented "approximately normal to the cortex"

**Modeling approach:**
- Mesoscopic scale representation using electric dipoles along cortical mantle
- Primary and volume currents create electrical potential differences and magnetic fields

**Detection methods:**
- EEG: Electrodes on skin measure potential differences
- MEG: Sensitive magnetic detectors measure magnetic fields

**Extended sensitivity:**
- Growing evidence indicates MEG/EEG sensitivity to "deeper, cortical and subcortical structures," including brain nuclei and cerebellum
- Brainstorm features advanced models of these structures

## Source Models

### Dipole Fitting vs Distributed Models

**Dipole fitting methods:**
- Estimate position and amplitude of one to few equivalent current dipoles (ECD)
- Over relatively short time windows
- Adequate when small number of expected brain regions active (ideally one)
- Most suitable for early post-stimulus latencies
- Sensitive to initial conditions

**Distributed models:**
- Fixed location dipoles sampling entire brain volume or cortical surface
- Estimate amplitude of large dipole number in fixed grid at each time point
- Less user-dependent
- Generalize across experimental conditions
- Enable time-resolved image processing (group statistics, spatial segmentation, ROI use, fMRI correspondence)

**Brainstorm strategy:** Promotes distributed source models

### Source Constraints

**Source space definition:**
- Default: "Cortex surface, where signal-to-noise and sensitivity is maximum"
- Alternative: More complete models including subcortical structures and cerebellum

**Default vertex count:** 15,000 vertices (downsampled cortex surface)

**Empirical justification:** "This balances the adequate geometrical sampling of cortical folds with the volume of data to be analyzed"

**Constraints:**
- Smaller vertex count oversimplifies brain shape
- More vertices create larger data volumes without necessarily improving spatial resolution
- May cause CPU and memory issues

### Orientation Constraints

**Unconstrained approach:**
- Three orthogonal dipoles assigned to each cortex vertex
- Accounts for arbitrary local current directions
- Total: 45,000 dipoles (3 × 15,000 vertices)

**Constrained approach:**
- One dipole per vertex, perpendicular to cortical surface
- Reduces total to 15,000 dipoles
- Easier to process and visualize
- May bias results when individual anatomy unavailable

**Workflow note:** Orientation constraint offered as inverse model option; hard decision deferred from forward model computation

### Whole-brain Model

**Volume source space:**
- Uses entire brain volume as source space
- Represents dipole locations sampling entire brain
- Useful when subcortical areas and cerebellum are regions of interest
- Drawback: Results impractical to review

## Forward Model

**Definition:** "The process of modeling how data values can be obtained outside of the head with MEG/EEG from electrical current dipoles in the brain is called forward modeling or solving a forward problem."

**Terminology:**
- Head model
- Forward model
- Leadfield matrix
- Gain matrix

**Matrix representation:**
- Output: [Nsensors x Nsources]
- Relates activity of 45,000 sources to sensor data
- Tutorial uses unconstrained orientation model

**Head tissue considerations:**
- White and grey matter
- Cerebrospinal fluid (CSF)
- Skull bone
- Skin

### Available Methods for MEG Forward Modeling

**Single sphere:**
- Head geometry simplified as single sphere
- Homogeneous electromagnetic properties

**Overlapping spheres:**
- Refines single sphere by fitting one local sphere under each sensor

**OpenMEEG BEM:**
- Symmetric Boundary Element Method
- From open-source software OpenMEEG
- Described in advanced tutorial: https://neuroimage.usc.edu/brainstorm/Tutorials/TutBem

**DUNEuro FEM:**
- Finite Element Method
- From open-source software DUNEuro
- Described in advanced tutorial: https://neuroimage.usc.edu/brainstorm/Tutorials/Duneuro

### Models Recommended for Each Modality

**MEG: Overlapping spheres**
- Rationale: "Magnetic fields are less sensitive to heterogeneity of tissue in the brain, skull and scalp than are the scalp potentials measured in EEG"
- Locally fitted spheres achieve reasonable accuracy versus complex BEM methods
- References: [Leahy 1998], [Huang 1999]

**EEG: OpenMEEG BEM**
- Rationale: "EEG measures differential electric potentials on the scalp surface it depends on the effects of volume conduction"
- Very sensitive to conductivity variations in tissue near sources, skull, and scalp
- Realistic head model integrates tissue properties correctly
- Alternative: Berg's three-layer sphere if OpenMEEG unavailable

**sEEG/ECoG:** OpenMEEG BEM (only available option)

## Computation

**Head model dependency:** "The forward models depend on the anatomy of the subject and characteristics of EEG/MEG sensors"

**Access method:** "right-clicking over channel files in the Brainstorm data tree"

### Step 1: Computing Head Model for Run#01

**Menu path:** Right-click on channel file or folder > **Compute head model**

**Default options:**
- Source space = **Cortex**
- Forward model = **Overlapping spheres**

**Output:** New file appears in database, saved in same folder as channel file

**Required for:** EEG/MEG source estimation (following tutorial steps)

### Step 2: Verification - Check Spheres

**Menu path:** Right-click on head model file > **Check spheres**

**Display information:**
- Shows estimated spheres for head model computation
- Current sensor marker displayed in red
- Sphere shows local inner skull shape estimation

**Navigation:** Use left/right arrows to cycle through sensors

### Inner Skull Surface Note

**Overlapping-sphere method requirement:** In principle requires inner skull surface

**Brainstorm alternative:** "If not available, a pseudo-innerskull surface is estimated by Brainstorm using a dilated version of the cortex envelope"

### Step 3: Computing Head Model for Run#02

**Rationale:** "We now have two different acquisition runs with two different relative positions of the head and of the sensors. We now need to compute two different head models (one per head/sensor location set)."

**Menu path:** Right-click on channel file > **Compute head model**

## Forward Modeling: Qualitative Leadfield Comparison

**Resource:** Expanded comparison page available at https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewForward

**Content:** Qualitative comparison of forward model solutions across different scenarios

## Database Explorer

**Multiple head models management:**
- One model displayed in green (default)
- Others in black
- Default model used for all following computation steps (source estimation)

**Changing default:** Double-click another head model file OR right-click > Set as default head model

**Batching capabilities:**
- Use database explorer for batching head model computation
- Available at multiple database explorer levels and instances
- Same forward model type obtained recursively across all contained folders

## On the Hard Drive

**File access:** Right-click on head model entry > File > View file contents

### Structure of Head Model Files: headmodel_*.mat

**Modality-specific method fields:**

| Field | Description |
|---|---|
| MEGMethod | Type of forward model for MEG sensors ('os_meg', 'meg_sphere', 'openmeeg' or empty) |
| EEGMethod | Type for EEG sensors ('eeg_3sphereberg', 'openmeeg' or empty) |
| ECOGMethod | Type for ECoG sensors ('openmeeg' or empty) |
| SEEGMethod | Type for sEEG sensors ('openmeeg' or empty) |
| NIRSMethod | Type for NIRS sensors |

**Core data fields:**

| Field | Description |
|---|---|
| Gain | Leadfield matrix [Nsensors x Nsources] (equivalent to [Nsensors x 3*Nvertices]) |
| Comment | String displayed in database explorer |
| HeadModelType | Source space type ('surface', 'volume', 'mixed') |
| GridLoc | [Nvertices x 3], (x,y,z) positions of source points grid. For surface models: copy of 'Vertices' matrix from cortex surface file |
| GridOrient | [Nvertices x 3], normal surface directions for each vertex point. Copy of 'VertNormals' matrix from cortex surface. Empty for volume head models |
| GridAtlas | For mixed models, copy of "Source model options" atlas structure used |
| SurfaceFile | Relative path to cortex surface file |
| Param | For surface models, describes estimated sphere per sensor (Center/Radius) |
| History | Date and method description for head model computation |

### Gain Matrix Details

**Importance:** "The Gain matrix is the most important piece of information in the structure"

**Storage organization:** Stores leadfields for 3 orthogonal orientations (x,y,z) at each grid point

**Column ordering:** [**p1**_x, **p1**_y, **p1**_z, p2_x, p2_y, p2_z ...]

**Tutorial dataset example:** 15,002 sources = 45,006 gain matrix columns

### Converting to Orientation-Constrained Model

**Export step:** Right-click > File > **Export to Matlab**

**Matlab command:**
```matlab
> Gain_constrained = bst_gain_orient(HeadModel.Gain, HeadModel.GridOrient);
```

**Output dimensions:** Three times smaller [Nsensors x Nvertices] (one source orientation per location)

### Useful Functions

- **in_bst_headmodel(HeadModelFile, ApplyOrient, FieldsList):** Read head model file contents
- **bst_gain_orient(Gain, GridOrient):** Apply orientation constraints

## Additional Documentation

### Articles

**Mosher, Leahy RM, Lewis PS**
EEG and MEG: Forward solutions for inverse methods
IEEE Trans Biomedical Eng, 46(3):245-259, Mar 1999
http://neuroimage.usc.edu/paperspdf/IEEEBME99.pdf

**Leahy RM, Mosher JC, Spencer ME, Huang MX, Lewine JD (1998)**
A study of dipole localization accuracy for MEG and EEG using a human skull phantom
Electroencephalography and Clinical Neurophysiology, 107(2):159-73
http://neuroimage.usc.edu/paperspdf/Phantom_Ver2.pdf

**Huang MX, Mosher JC, Leahy RM (1999)**
A sensor-weighted overlapping-sphere head model and exhaustive head model comparison for MEG
Phys Med Biol, 44:423-440
http://neuroimage.usc.edu/paperspdf/PMB99.pdf

**Gramfort A, Papadopoulo T, Olivi E, Clerc M**
OpenMEEG: opensource software for quasistatic bioelectromagnetics
BioMedical Engineering OnLine 45:9, 2010
http://www.biomedical-engineering-online.com/content/9/1/45

### Tutorials and Forum Discussions

- Tutorial: BEM with OpenMEEG — https://neuroimage.usc.edu/brainstorm/Tutorials/TutBem
- Tutorial: Volume source estimation — https://neuroimage.usc.edu/brainstorm/Tutorials/TutVolSource
- External documentation: Electromagnetic neural source imaging — http://www.canada-meg-consortium.org/EN/MegBaillet5
- Forum: Sensor modeling — http://neuroimage.usc.edu/forums/showthread.php?1295
- Forum: EEG reference — http://neuroimage.usc.edu/forums/showthread.php?1525#post6718
- Forum: EEG and default anatomy — http://neuroimage.usc.edu/forums/showthread.php?1774
- Forum: Mixed head models indices — http://neuroimage.usc.edu/forums/showthread.php?1878
- Forum: Gain matrix units for EEG — http://neuroimage.usc.edu/forums/showthread.php?1837
