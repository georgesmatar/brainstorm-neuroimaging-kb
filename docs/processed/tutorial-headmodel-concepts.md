# Tutorial 20: Head Modeling — Structured Concept Summary

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel
**Tutorial number:** 20
**Authors:** Francois Tadel, Elizabeth Bock, John C Mosher, Richard Leahy, Sylvain Baillet
**Last edited:** 2026-01-29
**Extracted:** 2026-05-04

---

## Overview

This tutorial explains the forward problem in MEG/EEG: computing the gain matrix (leadfield matrix) that maps brain source activity to sensor measurements. It covers why source estimation is needed, the biophysical origins of MEG/EEG signals, source model types, forward model computation methods, and the internal structure of the resulting headmodel files.

The key prerequisite for all source estimation (Tutorials 21-23) is a correctly computed head model.

---

## Prerequisites

- Tutorials 1-19 (full preprocessing pipeline through channel clusters)
- Cortex surface imported into Brainstorm database
- MRI co-registration completed
- Understanding of MEG/EEG sensor types

---

## Major Steps with Ten-Dimensions Analysis

### Step 1: Understand Why Source Estimation is Needed

| Dimension | Detail |
|---|---|
| **What** | Establishes that sensor data is spatially ambiguous and that source estimation localizes brain regions |
| **Why** | MEG head position variability makes direct sensor comparisons unreliable across runs; source space provides anatomically interpretable results |
| **Input** | Conceptual knowledge |
| **Output** | Informed decision about whether to model sources |
| **Parameters** | None |
| **Common Mistakes** | Applying source modeling when the question only requires global signal properties or latency measurements |
| **Clinical Relevance** | Epilepsy source localization depends on accurate forward modeling for research-level zone delineation |
| **Mathematical Basis** | Sub-centimeter localization under ideal conditions via spatial deconvolution of sensor data |
| **Limitations** | Adds computational cost and anatomical assumptions |
| **Related Concepts** | Source estimation, spatial resolution, sensor ambiguity, anatomical localization |

---

### Step 2: Understand Signal Origins and Source Models

| Dimension | Detail |
|---|---|
| **What** | Reviews biophysical basis (pyramidal neuron ensembles, electric dipoles) and model types (dipole fitting vs. distributed) |
| **Why** | Model choice must match the research question; Brainstorm promotes distributed models for generalizability |
| **Input** | Conceptual knowledge |
| **Output** | Understanding of cortex surface source space (15,000 vertices default), orientation constraints, volume source space |
| **Parameters** | vertex_count = 15,000; unconstrained = 45,000 dipoles; constrained = 15,000 dipoles |
| **Common Mistakes** | Too few vertices oversimplifies geometry; too many causes CPU/memory issues |
| **Clinical Relevance** | Distributed models enable time-resolved cortical imaging for epilepsy research |
| **Mathematical Basis** | ECD model: pyramidal neuron ensembles represented as current dipoles normal to cortex |
| **Limitations** | Constrained models may bias results when individual anatomy is unavailable |
| **Related Concepts** | ECD, cortex surface, orientation constraint, volume source space |

---

### Step 3: Understand the Forward Model (Gain Matrix)

| Dimension | Detail |
|---|---|
| **What** | Reviews the gain matrix structure G = [Nsensors x Nsources] that maps source activity to sensor measurements |
| **Why** | All source estimation methods require the forward model; without it, the inverse problem cannot be solved |
| **Input** | Subject anatomy, sensor positions |
| **Output** | Conceptual understanding: M = G * J (sensor data = gain matrix times source activity) |
| **Parameters** | gain_matrix_dimensions = [Nsensors x 3*Nvertices] |
| **Common Mistakes** | Confusing the synonyms: head model = forward model = leadfield matrix = gain matrix |
| **Clinical Relevance** | Forward model accuracy determines spatial precision of epilepsy source localization |
| **Mathematical Basis** | Forward problem: M = G * J; G encodes volume conduction physics through head tissues (grey/white matter, CSF, skull, skin) |
| **Limitations** | Tissue conductivity assumptions degrade accuracy when individual head segmentation is unavailable |
| **Related Concepts** | Leadfield matrix, volume conduction, inverse problem, head tissues |

---

### Step 4: Compute Head Model for Run#01

| Dimension | Detail |
|---|---|
| **What** | Right-click on channel file or folder > Compute head model; default = Overlapping spheres on Cortex source space |
| **Why** | Generates the gain matrix required for source estimation; must be specific to each run's head-sensor geometry |
| **Input** | Channel file (sensor positions), cortex surface, MRI co-registration |
| **Output** | headmodel_*.mat file in the database with Gain matrix and metadata |
| **Parameters** | source_space = Cortex; method = Overlapping spheres (MEG default) |
| **Common Mistakes** | Using overlapping spheres for EEG (inaccurate for scalp potentials); failing to compute separate models per run |
| **Clinical Relevance** | Required before any source-level epilepsy localization in MEG/EEG research |
| **Mathematical Basis** | Overlapping spheres fits one local sphere per sensor approximating inner skull curvature |
| **Limitations** | Overlapping spheres ignores tissue conductivity heterogeneity; unsuitable for EEG |
| **Related Concepts** | Overlapping spheres, OpenMEEG BEM, DUNEuro FEM, channel file, cortex surface |

**Method selection guide:**
| Modality | Recommended Method | Rationale |
|---|---|---|
| MEG | Overlapping spheres | Magnetic fields less sensitive to tissue conductivity heterogeneity |
| EEG | OpenMEEG BEM | Scalp potentials highly sensitive to volume conduction effects |
| sEEG/ECoG | OpenMEEG BEM | Only available option |

---

### Step 5: Verify Head Model — Check Spheres

| Dimension | Detail |
|---|---|
| **What** | Right-click head model > Check spheres: visual inspection of locally fitted spheres per sensor |
| **Why** | Confirms sphere fitting is reasonable; detects issues with inner skull surface or sensor positions |
| **Input** | Computed head model file |
| **Output** | Figure with sensor marker in red; cycle through sensors with arrow keys |
| **Parameters** | None |
| **Common Mistakes** | Skipping verification; sphere fitting errors are not always obvious |
| **Clinical Relevance** | Indirect — ensures forward model validity before research localization |
| **Mathematical Basis** | Each sensor has a locally fitted sphere (center, radius) approximating inner skull curvature |
| **Limitations** | When no inner skull surface is available, Brainstorm uses dilated cortex envelope as approximation |
| **Related Concepts** | Overlapping spheres, inner skull surface, pseudo-inner skull |

---

### Step 6: Compute Head Model for Run#02

| Dimension | Detail |
|---|---|
| **What** | Computes a second head model for Run#02 which has a different head-sensor position than Run#01 |
| **Why** | MEG sensors are fixed in device space; head position changes between runs, requiring a separate gain matrix per run |
| **Input** | Channel file for Run#02 with its own sensor positions |
| **Output** | Second headmodel_*.mat file specific to Run#02 |
| **Parameters** | Same method options as Step 4 |
| **Common Mistakes** | Using one head model for all runs — introduces systematic localization errors in MEG |
| **Clinical Relevance** | Multi-run MEG epilepsy studies require per-run head models |
| **Mathematical Basis** | G depends on both source positions (in brain/MRI coordinates) and sensor positions (in device coordinates); different transforms require recomputation |
| **Limitations** | Requires accurate head position recording for each run |
| **Related Concepts** | Head position, MEG runs, channel file, gain matrix |

---

### Step 7: Manage Head Models in Database Explorer

| Dimension | Detail |
|---|---|
| **What** | Sets one head model as the default (shown in green); changes default via double-click or right-click > Set as default |
| **Why** | Brainstorm uses the default head model for all downstream source estimation; wrong default causes analysis errors |
| **Input** | Multiple head model files |
| **Output** | One head model marked as default (green) |
| **Parameters** | None |
| **Common Mistakes** | Leaving the wrong model as default |
| **Clinical Relevance** | Indirect — ensures correct model propagates through the source estimation pipeline |
| **Mathematical Basis** | N/A — database management step |
| **Limitations** | Batch computation applies same forward model type recursively to all folders |
| **Related Concepts** | Database explorer, default head model, source estimation |

---

### Step 8: Inspect Head Model File Structure

| Dimension | Detail |
|---|---|
| **What** | Right-click > File > View file contents to examine headmodel_*.mat internal MATLAB structure |
| **Why** | Understanding file structure enables scripting, debugging, and programmatic access to the gain matrix |
| **Input** | Head model file in database |
| **Output** | MATLAB variable viewer showing Gain, GridLoc, GridOrient, MEGMethod, EEGMethod, etc. |
| **Parameters** | Gain = [Nsensors x 3*Nvertices]; GridLoc = [Nvertices x 3]; GridOrient = [Nvertices x 3] |
| **Common Mistakes** | Misinterpreting column ordering: [p1_x, p1_y, p1_z, p2_x, ...] |
| **Clinical Relevance** | Programmatic Gain matrix access enables custom source estimation for research |
| **Mathematical Basis** | Tutorial: 15,002 sources = 45,006 gain matrix columns. Column order: [p1_x, p1_y, p1_z, p2_x, p2_y, p2_z, ...] |
| **Limitations** | Direct file manipulation outside Brainstorm APIs risks database corruption |
| **Related Concepts** | Gain matrix, MATLAB .mat, in_bst_headmodel, bst_gain_orient |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Forward model | Mathematical process mapping brain source activity to sensor signals; also: head model, leadfield, gain matrix | algorithm |
| Leadfield / Gain matrix | G = [Nsensors x Nsources] encoding each source's contribution to each sensor | algorithm |
| Overlapping spheres | MEG forward model fitting one local sphere per sensor to approximate inner skull curvature | algorithm |
| OpenMEEG BEM | Boundary Element Method using tissue surface boundaries; recommended for EEG/sEEG/ECoG | software |
| DUNEuro FEM | Finite Element Method on volumetric mesh; more accurate, more expensive | software |
| Equivalent current dipole (ECD) | Point model of aggregate neuronal ensemble activity as a single current vector | signal |
| Distributed source model | Fixed-grid source model estimating amplitude at each location simultaneously | algorithm |
| Constrained orientation | One dipole per vertex, perpendicular to cortical surface; 15,000 unknowns | algorithm |
| Unconstrained orientation | Three orthogonal dipoles per vertex; 45,000 unknowns | algorithm |
| Volume source space | Source model using entire brain volume, not just cortical surface | algorithm |
| Volume conduction | Spread of brain electric currents through head tissues to surface electrodes | signal |
| GridLoc | headmodel field: [Nvertices x 3] source grid (x,y,z) positions | format |
| GridOrient | headmodel field: [Nvertices x 3] normal surface directions per vertex | format |
| bst_gain_orient | MATLAB function reducing Gain from [Nsensors x 3*Nvertices] to [Nsensors x Nvertices] | software |
| in_bst_headmodel | MATLAB function for reading head model file contents | software |

---

## Menu Paths

- `Right-click on channel file > Compute head model`
- `Right-click on folder in database explorer > Compute head model`
- `Right-click on head model file > Check spheres`
- `Right-click on head model file > File > View file contents`
- `Right-click on head model file > File > Export to Matlab`
- `Double-click on head model file` (or `Right-click > Set as default head model`)

---

## Parameters Table

| Parameter | Default | Range | Notes |
|---|---|---|---|
| source_space | Cortex | Cortex \| Volume \| Mixed | Where dipoles are placed |
| forward_model_method | Overlapping spheres | Single sphere \| Overlapping spheres \| OpenMEEG BEM \| DUNEuro FEM | MEG default; BEM for EEG/sEEG/ECoG |
| default_vertex_count | 15,000 | Smaller oversimplifies; larger causes memory issues | Downsampled cortex surface |
| unconstrained_dipoles | 45,000 | = 3 x Nvertices | For unconstrained orientation model |
| constrained_dipoles | 15,000 | = 1 x Nvertices | For constrained orientation model |
| MEGMethod | os_meg | os_meg \| meg_sphere \| openmeeg \| empty | Stored in headmodel file |
| EEGMethod | openmeeg | eeg_3sphereberg \| openmeeg \| empty | Stored in headmodel file |
| SEEGMethod | openmeeg | openmeeg \| empty | Only option for sEEG |

---

## External Tools

| Tool | Purpose |
|---|---|
| OpenMEEG | Open-source software implementing BEM for EEG/sEEG/ECoG forward modeling |
| DUNEuro | Open-source software implementing FEM for realistic volumetric head models |

---

## Key References (from source)

- Mosher, Leahy, Lewis (1999). EEG and MEG: Forward solutions for inverse methods. IEEE Trans Biomed Eng 46(3):245-259.
- Leahy et al. (1998). Dipole localization accuracy for MEG and EEG using a human skull phantom. EEG Clin Neurophysiol 107(2):159-73.
- Huang, Mosher, Leahy (1999). Sensor-weighted overlapping-sphere head model for MEG. Phys Med Biol 44:423-440.
- Gramfort et al. (2010). OpenMEEG: opensource software for quasistatic bioelectromagnetics. BioMed Eng Online 45:9.

---

## Concept Connections

| From | To | Relationship |
|---|---|---|
| Forward model | Source estimation | prerequisite |
| Overlapping spheres | MEG forward modeling | is_a_type_of |
| OpenMEEG BEM | EEG/sEEG forward modeling | is_a_type_of |
| DUNEuro FEM | OpenMEEG BEM | contrasts |
| Constrained orientation | Unconstrained orientation | contrasts |
| Gain matrix | Leadfield matrix | is_a_type_of |
| Head model computation | Noise covariance (Tutorial 21) | enables |
| Cortex surface | Source space | enables |
| bst_gain_orient | Constrained orientation | enables |

---

## Content Gaps

- [CONTENT GAP: OpenMEEG BEM computation steps in separate TutBem tutorial]
- [CONTENT GAP: DUNEuro FEM details in separate Duneuro tutorial]
- [CONTENT GAP: Mixed head model configuration not detailed in this tutorial]

---

_Research and education only. Not medical advice._
