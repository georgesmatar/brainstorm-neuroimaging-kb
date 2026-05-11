# Lab Notebook: Tutorial 20 — Head Modeling (Forward Model / Leadfield Matrix)

> **Estimated time:** 75–100 minutes
> **Difficulty:** Intermediate
> **Dataset required:** Brainstorm tutorial dataset (sample_introduction)
> **Download:** Use the dataset from Tutorial 1: sample_introduction.zip (https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol)
> **Medical disclaimer:** Research and education only. Nothing in this lab constitutes medical advice. Epilepsy diagnosis and surgical planning require evaluation by qualified multidisciplinary clinical teams including epileptologists, neurosurgeons, neuropsychologists, and neuroradiologists.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Compute a head model (leadfield / gain matrix) for two separate MEG recording runs using the overlapping-spheres method and confirm that each run folder contains its own `headmodel_*.mat` file highlighted in green.
2. Visually verify sphere-fitting quality by cycling through sensors in the Check Spheres figure and identify what a problematic sphere looks like.
3. Inspect the internal structure of a `headmodel_*.mat` file and correctly read and interpret the `Gain`, `GridLoc`, `GridOrient`, and `MEGMethod` fields.
4. Explain why overlapping spheres is appropriate for MEG but not for EEG, and identify the correct alternative method for EEG/sEEG/ECoG data.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists in the Brainstorm database explorer
- [ ] MRI anatomy is imported: Tutorial 2 (ImportAnatomy) outputs are present — a cortex surface file must exist under the subject's anatomy folder
- [ ] Sensor positions are co-registered to MRI: Tutorial 4 (ChannelFile) co-registration is complete
- [ ] Preprocessing pipeline is complete through Tutorial 19 (ChannelClusters) — two run folders (Run#01 and Run#02) must be visible in the database explorer, each with a channel file
- [ ] Dataset file accessible: `sample_introduction.zip` (extracted to your local Brainstorm database)

---

## Exercises

### Exercise 20.1: Compute Head Models for Both Runs

**Task:** Compute the overlapping-spheres MEG head model for Run#01, then repeat the computation for Run#02. Verify that each run folder contains its own separate head model file highlighted in green.

**Steps:**

1. In the Brainstorm database explorer, expand your subject folder until you can see the Run#01 folder and the channel file inside it.
2. Right-click on the channel file inside Run#01.
   - Menu path: `Right-click on channel file > Compute head model`
3. The head model computation dialog opens. Set the following parameters exactly:
   - **Source space:** `Cortex` (default — do not change)
   - **MEG forward model method:** `Overlapping spheres`
   - **EEG forward model method:** Leave as-is (not applicable if dataset is MEG-only)
4. Click OK. Watch the Brainstorm console output at the bottom of the screen for progress messages.
5. Wait for the computation to finish. For overlapping spheres, this typically takes under 30 seconds.
6. Locate Run#02 in the database explorer and repeat Steps 2–5 for Run#02 using identical parameter choices.
7. After both computations finish, examine both run folders in the database explorer.

**Expected output:**
Inside the Run#01 folder, a new entry named `headmodel_surf_os_meg` (or a name containing `os_meg`) appears highlighted in green — this indicates it is the default head model for Run#01. Inside the Run#02 folder, a separate `headmodel_surf_os_meg` entry also appears highlighted in green. The two files are in different folders and are listed as independent entries. If you expand both folders simultaneously, you can see that Run#01 and Run#02 each have their own head model file — they are not the same file.

**Screenshot checkpoint:** Take a screenshot of the database explorer showing both the Run#01 folder and the Run#02 folder open simultaneously, with both green-highlighted head model entries visible. Save it as `lab-20-exercise-1-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| "Compute head model" menu item is greyed out or does not appear | The channel file does not exist or co-registration from Tutorial 4 was not completed | Return to Tutorial 4 (ChannelFile) and re-run the MRI-sensor co-registration step; verify that the channel file entry is visible in the run folder before proceeding |
| Head model computation fails with an error about missing anatomy | The cortex surface was not imported in Tutorial 2 (ImportAnatomy) or is not associated with the correct subject | Return to Tutorial 2 and confirm that a cortex surface file appears under the subject's anatomy folder in the database explorer |
| Computation finishes but no new file appears in the database explorer | Brainstorm database view is stale | Right-click anywhere in the database explorer and choose "Reload" or close and reopen the protocol |
| Only one head model file appears and it is shared by both runs | The wrong folder was right-clicked — both computations may have been triggered from Run#01's channel file | Delete the duplicate, navigate explicitly to Run#02's channel file (not Run#01's), and rerun the computation |

---

### Exercise 20.2: Verify Sphere Fits with the Check Spheres Visualization

**Task:** Open the sphere-fitting verification figure for the Run#01 head model, cycle through sensors in the temporal, frontal, and parietal regions, and document whether all sphere centers lie inside the head.

**Steps:**

1. In the database explorer, right-click on the green-highlighted head model file inside the Run#01 folder.
   - Menu path: `Right-click on headmodel file > Check spheres`
2. A figure opens. You will see colored spheres overlaid on a head outline. The currently selected sensor is marked in red.
3. Use the left and right arrow keys to cycle through sensors one by one.
4. For each sensor you examine, observe:
   - Does the sphere center lie inside the head, near the inner skull surface?
   - Is the sphere radius plausible (roughly matching the local skull curvature)?
   - Do neighboring sensors have similar sphere sizes, with no dramatic outlier?
5. Cycle through at minimum: 10 temporal sensors, 10 frontal sensors, and 10 parietal sensors.
6. In the table below, record what you find:

| Sensor region examined | All sphere centers inside head? (Y/N) | Any obvious outliers? (Y/N) | Notes |
|---|---|---|---|
| Temporal (left) | | | |
| Temporal (right) | | | |
| Frontal | | | |
| Parietal | | | |

**Expected output:**
For a correctly processed dataset with accurate MRI segmentation and co-registration, all sphere centers should be located inside the head, near the inner skull surface. Sphere radii should vary smoothly across the sensor array, with no sphere appearing dramatically larger or smaller than its neighbors. The figure should show a dense cluster of overlapping spheres that together approximate the inner skull geometry from the outside. If you find a sphere whose center is outside the skull, or a sphere with a radius that is 2–3 times larger than its neighbors, this is a red flag that requires investigation before proceeding.

**Screenshot checkpoint:** Take a screenshot of the Check Spheres figure with a temporal sensor selected (red marker). Save it as `lab-20-exercise-2-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| One or more sphere centers appear outside the head, especially over temporal regions | Skull stripping error during MRI processing — temporal muscle (similar MRI intensity to brain) was included in the brain mask | Inspect the inner skull surface in the MRI viewer; if temporal muscle is included, the MRI must be re-processed with corrected skull stripping before recomputing the head model |
| "Check spheres" option does not appear in the right-click menu | The head model was computed with OpenMEEG BEM (not overlapping spheres), which does not use local sphere fitting | Verify the computation method: right-click on the head model file > File > View file contents > check the MEGMethod field; if it is not `os_meg`, the Check Spheres option is unavailable |
| The Check Spheres figure is blank or does not open | The head model file is corrupted or the display driver cannot render 3D graphics | Try closing and reopening Brainstorm; if the problem persists, delete the head model file and recompute it from Step 1 |
| Spheres are extremely small (near zero radius) over the vertex of the head | Sensors at the top of the helmet have very few local inner-skull surface points to fit | This is normal for top-of-head sensors in MEG — the effect on source localization is minimal because few brain sources have primary projections to vertex sensors |

---

### Exercise 20.3: Inspect the Gain Matrix File Structure

**Task:** Open the internal file contents of the Run#01 head model and verify that the `Gain`, `GridLoc`, `GridOrient`, `MEGMethod`, and `HeadModelType` fields are present and have the correct dimensions.

**Steps:**

1. Right-click on the green-highlighted head model file inside the Run#01 folder.
   - Menu path: `Right-click on headmodel file > File > View file contents`
2. The MATLAB variable viewer opens, showing the structure fields of the `headmodel` variable.
3. Locate each field listed below and record the values you observe:

| Field name | Expected value | Observed value |
|---|---|---|
| `MEGMethod` | `os_meg` | |
| `HeadModelType` | `surface` | |
| `Gain` first dimension (rows) | Number of MEG sensors in dataset | |
| `Gain` second dimension (columns) | Approximately 3 × number of cortex vertices (e.g., ~45,006 for ~15,002 vertices [APPROX]) | |
| `GridLoc` dimensions | [Nvertices x 3] | |
| `GridOrient` dimensions | [Nvertices x 3] (or empty for volume models) | |

4. Click on the `Gain` field to expand it and confirm it is a numerical matrix (not empty and not all zeros).
5. Close the variable viewer when done.

**Expected output:**
The variable viewer shows a MATLAB structure with at minimum the fields: `Gain`, `GridLoc`, `GridOrient`, `MEGMethod`, `HeadModelType`, `SurfaceFile`, and `Comment`. The `MEGMethod` field reads `os_meg`. The `HeadModelType` field reads `surface`. The `Gain` matrix has a first dimension equal to the number of sensors in your recording (for CTF MEG datasets, typically 275 sensors [UNVERIFIED: verify against your actual dataset]) and a second dimension approximately 3 times the vertex count of your cortex surface (for the tutorial dataset, approximately 45,006 columns [APPROX — depends on subject-specific downsampling]). The `GridOrient` field is non-empty, containing the surface normals for each vertex.

**Screenshot checkpoint:** Take a screenshot of the MATLAB variable viewer showing the field list and the dimensions of the `Gain` field. Save it as `lab-20-exercise-3-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| `Gain` field shows dimensions where the second dimension is equal to Nvertices (not 3 × Nvertices) | The orientation constraint was applied during computation — this is an unconstrained gain matrix that has already been reduced | This is not an error; it means the constrained model was selected; verify by checking `HeadModelType` and the computation dialog choices |
| `GridOrient` field is empty | A volume source model was used instead of a cortex surface model | Volume models do not have cortex surface normals; if you intended to use a cortex surface model, delete the head model and recompute with `Source space: Cortex` |
| `MEGMethod` field reads `meg_sphere` instead of `os_meg` | Single sphere method was used instead of overlapping spheres | Delete the head model file and recompute, ensuring you select "Overlapping spheres" (not "Single sphere") in the computation dialog |
| Variable viewer shows an empty structure or fields with zero-length arrays | Head model computation was interrupted or failed silently | Delete the corrupted file from the database explorer, check the Brainstorm console for error messages, and recompute |

---

### Exercise 20.4: Parameter Exploration — Source Space Type

**Task:** Compute a second head model for Run#01 using the `Volume` source space instead of the default `Cortex` source space. Compare the `GridLoc` dimensions and `HeadModelType` field between the two head models. Then set the `Cortex` model back as the default.

**Steps:**

1. Right-click on the channel file in Run#01.
   - Menu path: `Right-click on channel file > Compute head model`
2. In the dialog, change **Source space** from `Cortex` to `Volume`. Leave the MEG forward model method as `Overlapping spheres`.
3. Click OK and wait for computation.
4. A second head model file now appears in the Run#01 folder (it may not be highlighted green immediately — Brainstorm may auto-set it as the new default).
5. Right-click on the volume head model and select `File > View file contents`. Record the `GridLoc` dimensions and the `HeadModelType` value.
6. Right-click on the original cortex-surface head model and select `File > View file contents`. Record its `GridLoc` dimensions and `HeadModelType` for comparison.
7. Open the `Gain` field of each file. Note whether the number of columns differs between the two models.
8. Once you have recorded both sets of values, right-click on the cortex-surface head model and select `Set as default head model` to restore it as the green-highlighted default.

**Question to answer:** Why does the volume source model have a different `GridLoc` size than the cortex surface model, and what does this imply about which brain structures each model can and cannot localize? Write your answer in 2–3 sentences in the space below.

_Your answer:_
> ___

**Expected observation:** The volume head model's `GridLoc` matrix has more rows than the cortex surface model (because dipoles fill the entire brain volume, not just the cortex surface). The `HeadModelType` field reads `volume` for the new file and `surface` for the original. The `Gain` matrix second dimension is correspondingly larger for the volume model (3 × number of volume grid points). The `GridOrient` field is empty for the volume model — volume dipoles have no surface normal to constrain their orientation.

**Explanation hint:** If the relationship between source space type and GridLoc size was unclear, re-read the "Understand Signal Origins and Source Model Choices" section in `docs/labs/learning-companion/tutorial-20-headmodel-guide.md` and the definition of `volume source space` in the key terms table.

---

### Exercise 20.5: Epilepsy Context — Forward Model Choice for Mesial Temporal Lobe Epilepsy Research

**Task:** Imagine you are setting up a source localization pipeline for a research study examining interictal spike generators in a patient with drug-resistant mesial temporal lobe epilepsy (MTLE) who has undergone both MEG and high-density EEG recording. You have FreeSurfer-derived anatomy including cortex surface, inner skull, outer skull, and scalp surfaces for this patient.

Answer the following questions in writing:

**Part A:** For the MEG data from this patient, which forward model method would you use, and why? (1–2 sentences)

_Your answer:_
> ___

**Part B:** For the high-density EEG data from this patient, which forward model method would you use, and why is the MEG default method explicitly wrong for this modality? (2–3 sentences)

_Your answer:_
> ___

**Part C:** This patient's suspected seizure onset zone involves the hippocampus — a structure that lies below the cortical surface, in the mesial temporal region. Which source space type would you select and why? What would you miss if you used only the cortex surface model? (2–3 sentences)

_Your answer:_
> ___

**Model answers:**

Part A: For MEG data, overlapping spheres is the appropriate default choice. It approximates the inner skull curvature locally beneath each sensor and is computationally fast; magnetic fields pass through the skull without the conductivity distortion that makes skull geometry critical for EEG, so this approximation is valid.

Part B: For high-density EEG, OpenMEEG BEM is required. Overlapping spheres does not model skull conductivity — and the skull's high electrical resistance is the dominant physical factor determining scalp potential distributions. Applying overlapping spheres to EEG would systematically mislocalize sources because scalp potentials are strongly shaped by variations in skull thickness that the overlapping-spheres model ignores entirely.

Part C: A volume or mixed source space would be necessary. The hippocampus and amygdala lie off the cortical surface mesh, so a cortex-surface-only model would not include dipoles at those anatomical locations. Using a cortex-only model for MTLE research would mean that the most likely generators of interictal spikes — mesial temporal structures — have no representation in the source grid, making it mathematically impossible to localize activity there regardless of the quality of the forward model or the inverse solver.

---

## Reflection Questions

Answer each in 2–5 sentences. These are for your own understanding — write in your own words without copying from the guide.

1. **The forward equation is M = G x J.** You have just computed G (the gain matrix). You have recorded M (the sensor data from Tutorial 5 onward). What does J represent, and why can you not simply compute J = G^(-1) x M to solve for the source activity directly? What property of G makes direct inversion either impossible or unreliable?

2. **You computed separate head models for Run#01 and Run#02 even though they use the same subject anatomy.** A colleague argues this is unnecessary duplication — "the brain is the same, so why recompute?" Write a principled counter-argument that explains exactly what changes between runs and why that change requires a new gain matrix computation.

3. **The Check Spheres verification step revealed no visible problems, yet the source localization from this dataset might still be inaccurate.** Describe at least two sources of forward model error that are not detectable by looking at sphere positions, and explain how each one would affect the quality of a source estimate used in epilepsy research.

4. **For sEEG recordings from intracranial electrode implants, the only available forward model method in Brainstorm is OpenMEEG BEM.** Why is neither overlapping spheres nor a single-sphere model appropriate for sEEG, even in principle? Consider where the sEEG electrodes are located relative to the tissue compartments that these models do and do not represent.

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what the gain matrix G is, what its dimensions mean, and why it has 3 × Nvertices columns for an unconstrained model: ___/5
- [ ] I understand why overlapping spheres is appropriate for MEG but not for EEG, and I can explain this without consulting any notes: ___/5
- [ ] I could reproduce both head model computations and the sphere verification on a new dataset from scratch: ___/5
- [ ] I understand why a separate head model is needed for each MEG recording run and can explain the mathematical reason: ___/5
- [ ] I understand how forward model choice (cortex vs. volume source space; overlapping spheres vs. BEM) affects epilepsy source localization research: ___/5
- [ ] I know what to look for in the Check Spheres figure and what a problematic result looks like: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-20-headmodel-guide.md`
- The technical companion: `docs/summaries/tutorial-20-headmodel-companion.md` [CONTENT GAP: companion file may not yet exist — if absent, re-read the Key Terms table and Step-by-Step sections of the guide]
- Specifically the sections: "Why This Matters" (for the gain matrix rationale), "Step 4: Compute the Head Model for Run#01" (for method choice), and "Step 5: Verify the Head Model — Check Spheres" (for quality verification)

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| `headmodel_surf_os_meg` for Run#01 | Run#01 folder in Brainstorm database explorer (highlighted green) | The gain matrix G relating all cortex dipoles to all MEG sensors during Run#01's specific head position |
| `headmodel_surf_os_meg` for Run#02 | Run#02 folder in Brainstorm database explorer (highlighted green) | The gain matrix G for Run#02's head position — mathematically distinct from Run#01's even though the same anatomy is used |
| Check Spheres screenshot | `lab-20-exercise-2-{your-initials}.png` | Visual verification that the overlapping-spheres fitting is geometrically reasonable for this subject's inner skull surface |
| Variable viewer screenshot | `lab-20-exercise-3-{your-initials}.png` | Documentation of confirmed field names and matrix dimensions in the headmodel file |
| Completed field observation table (Exercise 20.3) | This lab notebook | Record of the actual numerical dimensions observed, for methods reporting |

These outputs will be used in **Tutorial 21 — Noise Covariance** as inputs for computing the noise covariance matrix, which together with the head model is the second required input for all minimum-norm and beamformer inverse solutions. Without the green-highlighted head model files produced in this lab, Tutorial 21's source estimation steps cannot proceed.

---

_Research and education only. Not medical advice. Nothing in this lab notebook constitutes a clinical recommendation. Epilepsy diagnosis and surgical planning require evaluation by qualified multidisciplinary teams including epileptologists, neurosurgeons, neuropsychologists, and neuroradiologists._

_Source: [Brainstorm Tutorial 20 — Head Modeling](https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel)_
