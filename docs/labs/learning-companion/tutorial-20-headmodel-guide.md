# Tutorial 20: Head Modeling — Practical Guide

> **Difficulty level:** Intermediate
> **Estimated time:** 60–90 minutes
> **Prerequisites:** Tutorial 1 (CreateProtocol), Tutorial 2 (ImportAnatomy), Tutorial 3 (ExploreAnatomy), Tutorial 4 (ChannelFile), Tutorials 5–19 (preprocessing pipeline including channel clusters). You must have a cortex surface imported into your Brainstorm database and MRI-sensor co-registration completed.
> **Source:** [Brainstorm Tutorial 20 — Head Modeling](https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel)
> **Medical note:** This guide is for research and education only. Not medical advice. Nothing here constitutes a clinical recommendation. Epilepsy diagnosis and surgical planning require evaluation by qualified multidisciplinary clinical teams.

---

## What You Will Accomplish

By the end of this tutorial you will have computed a head model (also called a forward model or leadfield matrix) for each of your recording runs, visually verified the sphere fits for the MEG forward model, and confirmed that the correct head model is set as the default in your Brainstorm database. Concretely, a new `headmodel_*.mat` file will appear in each run folder in the database explorer. That file contains the gain matrix — a numerical table that relates every possible brain source to every sensor — and is the required input for all source estimation steps that follow.

## Why This Matters

Sensor-level MEG and EEG data are spatially ambiguous. A deflection at an electrode labeled F3 does not mean the generator is located under F3; it means some combination of sources throughout the brain, smeared through the resistive medium of the skull and scalp, summates to produce that signal at F3. This process is called volume conduction, and without a mathematical model of it you cannot say where in the brain the signal came from. The head model encodes exactly that physics. Every source localization step in Brainstorm — and every connectivity analysis computed in source space — depends entirely on the quality of the head model computed in this tutorial. A poorly chosen or incorrectly computed head model does not generate obvious error messages; it silently degrades spatial accuracy, sometimes by several centimeters, in ways that cannot be recovered by any downstream algorithm.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 2: ImportAnatomy (a cortex surface must be in your database)
- [ ] Tutorial 4: ChannelFile (sensor positions must be digitized and co-registered to MRI)
- [ ] Tutorials 5–19: The full preprocessing pipeline including artifact rejection and epoching
- [ ] Tutorial 19: ChannelClusters (your database must be organized into run folders)

**Key Terms** _(defined here so you do not need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Forward model | The mathematical process of computing how MEG/EEG signals at sensors arise from current sources inside the brain. Also called head model, leadfield matrix, or gain matrix — all four names refer to the same thing. |
| Leadfield matrix (Gain matrix) | A table G of dimensions [number of sensors x number of sources] where each column contains the sensor signal pattern that would be produced if one tiny dipole at one source location fired with unit amplitude. |
| Volume conduction | The spreading of electric currents from brain sources through brain tissue, CSF, skull, and scalp to reach recording electrodes. This spreading is the physics that makes EEG spatially blurred and requires a forward model to undo. |
| Equivalent current dipole (ECD) | A mathematical model representing the summed electrical activity of a neuronal ensemble as a single current arrow (location + direction + strength) in space. |
| Distributed source model | A source model that places dipoles on a large fixed grid (the cortex surface or a volume) and estimates the amplitude at each location simultaneously, rather than fitting a small number of free dipoles. |
| Constrained orientation | A source model constraint that fixes each cortical dipole perpendicular to the local cortical surface, reducing unknowns from 3 per vertex to 1. Biologically motivated by the orientation of pyramidal neuron apical dendrites. |
| Unconstrained orientation | A source model that allows each cortical vertex to have three orthogonal dipoles (x, y, z), totaling 3 times as many unknowns as constrained. |
| Overlapping spheres | A MEG-specific forward modeling method that fits one local sphere beneath each sensor to approximate the inner skull curvature. Fast and sufficiently accurate for MEG; not appropriate for EEG. |
| OpenMEEG BEM | A Boundary Element Method forward model from the open-source OpenMEEG software that explicitly models tissue conductivity boundaries (brain, skull, scalp). Required for EEG, sEEG, and ECoG. |
| DUNEuro FEM | A Finite Element Method forward model that models the entire head volume including anisotropic tissue properties. Most accurate but most computationally expensive; supported in Brainstorm via the DUNEuro software. |
| Volume source space | A source model that places dipoles throughout the entire brain volume on a regular 3D grid, capturing deep sources that lie off the cortical surface. |
| GridLoc | A field inside the Brainstorm `headmodel_*.mat` file containing the (x, y, z) coordinates of every source grid point. |
| GridOrient | A field inside the `headmodel_*.mat` file containing the surface normal direction at each cortical vertex, encoding the preferred dipole orientation for constrained models. |
| bst_gain_orient | A Brainstorm MATLAB function that applies the orientation constraint to the gain matrix, reducing it from [Nsensors x 3*Nvertices] to [Nsensors x Nvertices]. |
| in_bst_headmodel | A Brainstorm MATLAB function for reading the contents of a headmodel file programmatically. |
| Spatial leakage | A consequence of the inverse problem: the source estimate for one location picks up signal from neighboring locations because their leadfield columns are similar. An accurate forward model minimizes (but cannot eliminate) this effect. |

---

## Step-by-Step Instructions

### Step 1: Understand Why Source Estimation Is Needed

**What you are doing:** Building the conceptual foundation before touching any software — deciding whether your research question requires source estimation at all.

**Why:** The forward model computation is non-trivial. It adds anatomical assumptions and computational cost. If your research question is about global signal latency or sensor-level event-related potentials, you may not need it. If your research question involves anatomical localization of brain activity, you cannot proceed without it.

**Instructions:**
1. Ask yourself: does my analysis require knowing *where* in the brain a signal comes from?
   - If yes, you need source estimation — and therefore a head model.
   - If no (for example, you only care about timing across sensors), source estimation may be unnecessary for this analysis.
2. Recognize the core spatial ambiguity of MEG/EEG: a voltage at an electrode labeled F3 does not mean the generator is under F3. Volume conduction spreads source signals broadly across the entire sensor array.
3. Understand that MEG adds an extra complication: the sensor array is fixed in the scanner, while the subject's head can move between recording runs. Even a few millimeters of head movement changes which sensor pattern a given brain source produces. This is why each run needs its own head model.

**What you should see:** No visual output — this is a conceptual step. You should leave it with a clear decision that source estimation is appropriate for your research question.

> **Common mistake:** Treating the spatial peak of a scalp EEG topography as the source location. The scalp maximum of a spike is determined by the combination of source location, source orientation, the geometry of the skull, and even the reference electrode. A source on the mesial temporal surface can produce a scalp maximum at frontal electrodes due to volume conduction through CSF. Never localize a source by eye from a scalp topography map.

> **Verify your work:** You can articulate why source estimation is needed for your research question, and you understand that the head model is the mathematical bridge that makes it possible.

---

### Step 2: Understand Signal Origins and Source Model Choices

**What you are doing:** Deciding what type of source model is appropriate before computing the head model, because the gain matrix dimensions depend on this choice.

**Why:** Two key decisions — the source space type and the orientation constraint — determine the size and structure of the gain matrix. These choices must be made before computation begins and are difficult to change afterward without recomputing.

**Instructions:**
1. Understand what generates MEG/EEG signals: synchronized postsynaptic currents of pyramidal neuron ensembles. These neurons are oriented perpendicular to the cortical surface. This is the biophysical basis for the constrained orientation model.
2. Choose your **source space type:**
   - _Cortex surface (default):_ Dipoles are placed on the ~15,000-vertex downsampled cortex surface derived from FreeSurfer. This is appropriate for most cortical analyses.
   - _Volume:_ Dipoles fill the entire brain volume on a 3D grid. Necessary for deep generators such as hippocampus, thalamus, or subcortical heterotopia that lie off the cortical surface.
   - _Mixed:_ Combines cortex surface with subcortical volume regions.
   - _Parameter:_ **source_space** = `Cortex` (default)
3. Choose your **orientation constraint:**
   - _Constrained (1 dipole per vertex, normal to surface):_ 15,000 unknowns total. Simpler inverse problem, more stable solutions. Appropriate when individual MRI anatomy is available.
   - _Unconstrained (3 dipoles per vertex, x/y/z):_ 45,000 unknowns total (3 × 15,000). Captures orientation variability but harder to interpret; requires collapsing to a scalar for connectivity analysis.
   - _Parameter:_ **orientation_constraint** — choose based on your analysis needs
4. Accept the default **vertex count** of 15,000 for most analyses. This gives approximately 5–7 mm mean spacing between source points and is appropriate for whole-cortex analysis. Do not inflate this number without a specific reason: more vertices increase data volume without improving accuracy if the sensor count does not support higher resolution.

**What you should see:** No visual output — this is still a conceptual and parameter-planning step.

> **Common mistake:** Using a cortical surface source space when studying mesial temporal lobe epilepsy with hippocampal involvement. The hippocampus, amygdala, and entorhinal cortex may lie off or below the cortical surface mesh. If these structures are the suspected generators, a volume or mixed source space is required. Using a cortex-only model for such a case will fail to include the relevant tissue in the solution.

> **Verify your work:** You have decided on a source space type and orientation constraint appropriate for your research question, and you understand how these choices affect the dimensions of the gain matrix that will be computed.

---

### Step 3: Understand the Forward Model (Leadfield Matrix)

**What you are doing:** Understanding the mathematical structure of what you are about to compute, so you can interpret its outputs and recognize when something has gone wrong.

**Why:** The gain matrix G is the single most important numerical object in the source estimation pipeline. Every source localization method in Brainstorm — minimum norm, beamformer, LORETA, dipole fitting — either directly uses G or inverts a regularized version of it. Understanding its structure prevents errors when working with it programmatically.

**Instructions:**
1. Learn the forward problem equation: **M = G x J**
   - M = sensor data matrix [Nsensors x Ntimepoints]
   - G = gain matrix [Nsensors x Nsources], also called the leadfield matrix or head model
   - J = source activity matrix [Nsources x Ntimepoints]
   - Each column of G is the sensor pattern produced by one unit-amplitude dipole at one source location.
2. Understand that G encodes the physics of volume conduction — how currents spread through brain, CSF, skull, and scalp to reach sensors. Computing G requires solving Maxwell's equations for each of the tens of thousands of source columns.
3. Note the quasi-static approximation: at EEG/MEG frequencies (below ~1 kHz), volume conduction is effectively instantaneous. This means the same gain matrix applies at 1 Hz, 100 Hz, and 500 Hz. You compute G once and reuse it for all frequency analyses.
4. Understand the terminology: "head model," "forward model," "leadfield matrix," and "gain matrix" all refer to the same computed object stored in the `headmodel_*.mat` file. Different software packages use different terms for the same thing.

**What you should see:** No visual output — this is the last conceptual preparation step before hands-on computation.

> **Common mistake:** Confusing the terms head model, forward model, leadfield matrix, and gain matrix and treating them as four different things. They are the same mathematical object computed by the same step, stored in the same file. In some other software (FieldTrip, MNE-Python) the conductor geometry model and the computed leadfield are stored as separate objects; in Brainstorm they are unified in the `headmodel_*.mat` file.

> **Verify your work:** You can write out the equation M = G x J, define each symbol, and explain why G has dimensions [Nsensors x Nsources].

---

### Step 4: Compute the Head Model for Run#01

**What you are doing:** Running the actual forward model computation in Brainstorm for the first recording run, producing the leadfield matrix file.

**Why:** Each run may have a different head-to-sensor geometry (MEG head positioning varies between acquisitions). A separate head model per run ensures that brain sources are correctly projected to the sensor positions that were actually in use during that run.

**Instructions:**
1. In the Brainstorm database explorer, locate the folder for Run#01.
2. Right-click on the channel file (or on the Run#01 folder itself).
   - _In Brainstorm:_ `Right-click on channel file > Compute head model`
3. A dialog box will appear. Configure the following parameters:
   - **Source space:** Set to `Cortex` (default) unless you have a specific reason to use Volume or Mixed.
   - **MEG forward model method:** Set to `Overlapping spheres` — this is the default for MEG and is appropriate for MEG data.
     - _Parameter:_ **forward_model_method** = `Overlapping spheres` for MEG
   - **EEG forward model method:** If your data includes EEG electrodes, set this to `OpenMEEG BEM` — NOT overlapping spheres. This is a critical distinction.
     - _Parameter:_ **forward_model_method** = `OpenMEEG BEM` for EEG, sEEG, or ECoG
4. Click OK to run the computation. For overlapping spheres, this takes seconds. For OpenMEEG BEM, expect minutes to tens of minutes depending on surface mesh size.
5. Watch the Brainstorm console for progress messages and any error or warning output.

**What you should see:** A new item titled `headmodel_surf_os_meg.mat` (or similar, depending on your method choices) appears inside the Run#01 folder in the database explorer. The item is highlighted in green, indicating it is now the default head model for this run.

> **Common mistake:** Using overlapping spheres for EEG data. This is the most frequent and consequential forward modeling error. Overlapping spheres does not include a skull conductivity compartment — it treats the skull as electromagnetically transparent, which is a valid approximation for MEG (magnetic fields pass through skull without attenuation) but completely wrong for EEG (scalp potentials are dominated by the skull's high resistance). Applying overlapping spheres to EEG will systematically mislocalize sources, particularly in temporal and frontal regions where skull thickness varies most. The resulting source maps will look plausible but will be spatially biased in ways that cannot be corrected afterward.

> **Verify your work:** Open the database explorer and confirm that a `headmodel_*.mat` file now appears inside the Run#01 folder, highlighted in green as the default. Right-click on it and choose `File > View file contents` to confirm that the `MEGMethod` field shows `os_meg` (for overlapping spheres) and that the `Gain` field exists.

---

### Step 5: Verify the Head Model — Check Spheres

**What you are doing:** Visually inspecting the local spheres fitted to the inner skull surface beneath each MEG sensor to confirm that the overlapping-spheres forward model is geometrically reasonable.

**Why:** Sphere fitting failures are invisible in the final source map — the source map will simply show an incorrect localization with no warning. Visual inspection is the only way to catch problems before they propagate into all downstream source estimates. A sphere whose center is displaced far outside the head, or whose radius is implausibly large or small, is a red flag.

**Instructions:**
1. In the database explorer, right-click on the newly created head model file.
   - _In Brainstorm:_ `Right-click on headmodel file > Check spheres`
2. A figure opens showing the fitted spheres. The current sensor is marked in red.
3. Use the arrow keys to cycle through sensors one by one.
4. For each sensor, check:
   - The sphere center should be located inside the head, near the inner skull surface.
   - Sphere radii should be consistent across neighboring sensors — no dramatic outliers.
   - No sphere center should appear outside or far above the skull surface.
5. Pay particular attention to temporal and frontal sensors, where skull stripping errors during MRI processing are most common and where sphere fitting failures have the highest impact on epilepsy research.
6. If you find outlier spheres: the underlying problem is usually an inaccurate inner skull surface (often caused by temporal muscle being incorrectly included in the brain mask during FreeSurfer processing), a co-registration error between MRI and sensor positions, or sensors in the wrong coordinate frame. Fix the underlying problem rather than accepting poor fits.

**What you should see:** A figure displaying colored spheres beneath each sensor that form a smooth, internally consistent distribution near the inner skull surface. The red-marked current sensor's sphere should visually correspond to the local skull curvature at that sensor's position.

> **Common mistake:** Skipping this step because the head model computed without errors. Sphere fitting failures are not detected during computation — they only appear in this visual check. Errors over temporal sensors are especially easy to miss because the temporal skull region is where FreeSurfer skull stripping most commonly fails (temporal muscle has similar MRI intensity to brain and may be included in the brain mask). For temporal lobe epilepsy research in particular, verify the temporal sensor sphere fits carefully.

> **Verify your work:** You have cycled through at least the temporal, frontal, and parietal sensor regions and found no obviously displaced or implausibly sized spheres. All sphere centers are located inside the head.

---

### Step 6: Compute the Head Model for Run#02

**What you are doing:** Repeating the head model computation for the second recording run, which has a different head-to-sensor geometry than Run#01.

**Why:** In MEG, the sensor array is fixed inside the scanner dewar while the subject's head position changes between runs. Even a few millimeters of head movement between runs changes the mathematical relationship between brain sources and sensor measurements, making the Run#01 head model incorrect for Run#02 data. Using a single head model for multiple runs with different head positions introduces a systematic localization error — potentially shifting apparent source locations by a distance equal to the inter-run head movement.

**Instructions:**
1. In the database explorer, locate the folder for Run#02.
2. Right-click on the Run#02 channel file.
   - _In Brainstorm:_ `Right-click on channel file > Compute head model`
3. In the dialog, apply identical method choices as for Run#01:
   - **MEG forward model method:** `Overlapping spheres`
   - **Source space:** `Cortex` (same anatomy as Run#01)
4. Click OK and wait for the computation to complete.
5. The same anatomy (cortex surface, inner skull) is reused from the database. Only the gain matrix is recomputed using Run#02's channel file, which contains the run-specific head-to-device transformation matrix.

**What you should see:** A second `headmodel_*.mat` file appears inside the Run#02 folder, highlighted in green as the default for that run. The Run#01 folder still has its own separate head model unchanged.

> **Common mistake:** Using the Run#01 head model for Run#02 by manually copying files or applying batch scripts carelessly. If Run#02 data is analyzed with Run#01's gain matrix and head movement between runs was 5–10 mm (common in clinical populations, including patients with epilepsy who may be uncomfortable or medicated), the resulting source maps will be systematically shifted. In epilepsy research, this could place an apparent source location in a different gyrus from the true one — a clinically meaningful error in research interpretation.

> **Verify your work:** Both the Run#01 and Run#02 folders each show their own separate `headmodel_*.mat` file in the database explorer. Confirm they are listed as separate files in separate folders, not shared.

---

### Step 7: Manage Head Models in the Database Explorer

**What you are doing:** Setting the correct head model as the default (marked green in Brainstorm) in each run folder, so that all downstream source estimation steps automatically use the appropriate forward model.

**Why:** Brainstorm uses the green-highlighted (default) head model whenever an inverse solution is computed for a recording folder. If the wrong model is left as the default — for example, a preliminary test model computed with incorrect sensor positions, or a single-sphere model left over from an exploratory step — all subsequent source maps for that folder will be built on an incorrect forward model. The source maps will appear plausible and will not generate any error messages. The only protection is explicit management of which model is default.

**Instructions:**
1. In the database explorer, examine each run folder. The current default head model is highlighted in green. Others are shown in black.
2. To change the default: double-click on the head model you want to set as default, OR right-click on it and select `Set as default head model`.
   - _In Brainstorm:_ `Right-click on headmodel file > Set as default head model`
3. Confirm that the correct model for each run is now green.
4. If you use the batch computation option to compute head models across multiple folders at once: be aware that this applies the same forward model method to all folders. If your database contains both MEG and EEG recording folders, verify after batch computation that EEG folders received an OpenMEEG BEM model (not overlapping spheres). Check the `EEGMethod` field in the file contents of each head model to confirm.

**What you should see:** In each run folder, exactly one `headmodel_*.mat` file is highlighted in green. No run folder has a black-highlighted head model as its only option (which would indicate no default is set).

> **Common mistake:** Running a batch computation with overlapping spheres selected on a database that contains EEG recording folders. The batch will apply overlapping spheres to EEG data, producing an inappropriate forward model without any warning. After any batch computation, verify the method fields in the resulting head model files.

> **Verify your work:** Every run folder has exactly one green-highlighted head model file. You have confirmed (by right-clicking and viewing file contents) that the `MEGMethod` field shows `os_meg` and the `EEGMethod` field shows `openmeeg` (if EEG data are present).

---

### Step 8: Inspect the Head Model File on the Hard Drive

**What you are doing:** Examining the internal structure of the `headmodel_*.mat` file to understand what has been computed and to prepare for programmatic access if needed.

**Why:** Understanding the file structure allows you to use Brainstorm's MATLAB API functions to access the gain matrix directly, to write custom source estimation algorithms, to debug unexpected results, and to correctly report methods in research publications. The gain matrix's column ordering is a non-obvious detail that causes errors if misunderstood.

**Instructions:**
1. Right-click on any head model file in the database explorer.
   - _In Brainstorm:_ `Right-click on headmodel file > File > View file contents`
2. The MATLAB variable viewer opens. Locate and note the following fields:
   - **`Gain`** — dimensions [Nsensors x 3*Nvertices]: the leadfield matrix. This is the most important field. Each triplet of consecutive columns (x, y, z) corresponds to one source vertex.
     - Column ordering: `[v1_x, v1_y, v1_z, v2_x, v2_y, v2_z, ...]` — orientations are interleaved by vertex, not grouped by orientation.
   - **`GridLoc`** — dimensions [Nvertices x 3]: the (x, y, z) MRI-space coordinates of every source grid point. These are in subject-specific MRI space, NOT in MNI standard space.
   - **`GridOrient`** — dimensions [Nvertices x 3]: the surface normal (preferred dipole direction) at each cortical vertex. Empty for volume source models.
   - **`MEGMethod`** — string, typically `os_meg` for overlapping spheres.
   - **`EEGMethod`** — string, typically `openmeeg` for OpenMEEG BEM.
   - **`SEEGMethod`** — string, `openmeeg` (the only available option for sEEG in Brainstorm).
   - **`HeadModelType`** — string, `surface` | `volume` | `mixed`.
3. To access the gain matrix programmatically in MATLAB, use:
   ```
   HeadModel = in_bst_headmodel(HeadModelFile);
   Gain = HeadModel.Gain;  % [Nsensors x 3*Nvertices]
   ```
4. To apply the orientation constraint and reduce dimensions:
   ```
   Gain_constrained = bst_gain_orient(Gain, GridOrient);  % [Nsensors x Nvertices]
   ```

**What you should see:** The MATLAB variable viewer displays the `headmodel` structure with all the fields listed above. For the tutorial dataset with approximately 15,002 vertices and an unconstrained model, the `Gain` field has approximately 45,006 columns [APPROX — tutorial dataset; exact column count depends on the subject-specific vertex count].

> **Common mistake:** Misinterpreting the column ordering of the Gain matrix when writing custom inverse solvers. A frequent error is assuming that the first Nvertices columns contain all x-orientation dipoles, the next Nvertices contain all y-orientations, and the final Nvertices contain all z-orientations. The actual ordering interleaves orientations vertex by vertex: (x, y, z for vertex 1), then (x, y, z for vertex 2), and so on. Writing a beamformer or minimum-norm implementation without checking this convention will produce a leadfield with scrambled source-orientation associations that is very difficult to detect because the resulting source maps will still look spatially smooth and plausible.

> **Verify your work:** The `Gain` field is visible in the file viewer. Its first dimension matches your sensor count. Its second dimension is 3 times your vertex count (for an unconstrained model). The `MEGMethod` field reads `os_meg`. If your data include EEG, the `EEGMethod` field reads `openmeeg`.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:

- [ ] A `headmodel_*.mat` file inside the Run#01 folder, highlighted green as the default
- [ ] A separate `headmodel_*.mat` file inside the Run#02 folder, highlighted green as the default
- [ ] Visual confirmation (via Check Spheres) that the overlapping-sphere fits are geometrically reasonable
- [ ] Confirmed file contents showing the `Gain`, `GridLoc`, `GridOrient`, `MEGMethod`, and `HeadModelType` fields
- [ ] Verified that the correct head model method was applied per modality (overlapping spheres for MEG; OpenMEEG BEM for EEG/sEEG/ECoG if present)

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel) and compare step by step. The most common global issue is that a co-registration step was skipped in an earlier tutorial — if MRI anatomy and sensor positions are not registered to the same coordinate system, the head model computation will either fail or produce a gain matrix that does not correspond to your actual recording geometry. Return to Tutorial 4 (ChannelFile) and verify that the co-registration was completed correctly.

---

## How This Connects to Epilepsy Research

In drug-resistant epilepsy research, the head model is the critical link between non-invasive recordings and anatomically meaningful source localization. During Phase I pre-surgical evaluation, MEG magnetic source imaging (MSI) and high-density EEG source analysis are used to generate a hypothesis about the seizure onset zone (SOZ) — the brain region whose removal or disconnection might render a patient seizure-free. Both modalities require solving the electromagnetic inverse problem, which is impossible without a forward model. Research suggests that the spatial accuracy of source localization — which is bounded above by the accuracy of the gain matrix — can influence whether MEG and EEG results are concordant with intracranial recording findings and with surgical outcomes. Studies have consistently found that forward model errors (from poor MRI segmentation, inaccurate co-registration, or an inappropriate method choice such as overlapping spheres for EEG data) are among the top contributors to localization variability in epilepsy source imaging research. For sEEG, the forward model enables research pipelines that project intracranial recordings back to cortical space, mapping local field potentials to anatomical parcels for network analysis. The tutorial's emphasis on computing separate head models per run is particularly important for multi-session epilepsy MEG studies that pool interictal spikes across recording days — head position variation between sessions of even 5–10 mm (realistic in pediatric patients who may move during recordings) introduces systematic localization bias if a single head model is used. This research is investigational and does not constitute clinical advice; all source localization findings must be interpreted within a multidisciplinary epilepsy team evaluation.

## What Comes Next

Tutorial 21 — **Noise Covariance** builds on the `headmodel_*.mat` files you created here by computing the noise covariance matrix from empty-room or baseline recordings, which is the second required input for all minimum-norm and beamformer source estimation methods. Without both the head model (Tutorial 20) and the noise covariance (Tutorial 21), no source estimation can proceed.

---

_Research and education only. Not medical advice. Nothing in this guide constitutes a clinical recommendation. Epilepsy diagnosis and surgical planning require evaluation by qualified multidisciplinary teams including epileptologists, neurosurgeons, neuropsychologists, and neuroradiologists._

_Source: [Brainstorm Tutorial 20 — Head Modeling](https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel)_
