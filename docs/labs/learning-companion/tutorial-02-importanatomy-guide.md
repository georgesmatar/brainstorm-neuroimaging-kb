# Tutorial 2: Import the Subject Anatomy — Practical Guide

> **Difficulty level:** Beginner
> **Estimated time:** 30–45 minutes (plus FreeSurfer preprocessing, which runs separately and takes 4–8 hours)
> **Prerequisites:** Tutorial 1 (Create a Protocol) completed; FreeSurfer recon-all output available for the subject; sample_introduction.zip downloaded and extracted outside Brainstorm directories
> **Source:** [Brainstorm Tutorial 2 — Import the Subject Anatomy](https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy)
> **Medical note:** This guide is for research and education only. Not medical advice. Epilepsy diagnosis and surgical planning require qualified medical professionals.

---

## What You Will Accomplish

By the end of this tutorial, Brainstorm will contain a complete anatomical record for your
subject: a 3D cortical surface mesh, a head surface, subcortical structure labels, a Subject
Coordinate System anchored to three physical landmarks on the head, and a spatial
normalization transform mapping the subject's brain into the MNI standard space. None of this
existed in Brainstorm before this tutorial. Every source estimation, forward model, and
connectivity analysis performed in later tutorials will build directly on what you create here.

## Why This Matters

Source-level neuroimaging — estimating where in the brain an electrical signal comes from —
is impossible without knowing the geometry of that brain. A voltage recorded at a scalp
electrode or a depth SEEG contact has no inherent location; it must be mapped into an
anatomical space before it can be interpreted. This tutorial establishes that anatomical space
for a specific individual. In epilepsy research, this step is what allows a suspicious spike
in an EEG recording to be placed on a precise gyrus, labeled as "left posterior insula," and
compared against a surgical electrode implanted in the same patient. Without individual
anatomy, that spatial precision collapses to a rough guess based on a population-average
template — an error that can exceed one centimeter and render seizure onset zone localization
unreliable.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 1: Create a new protocol (the protocol TutorialIntroduction must already exist)
- [ ] FreeSurfer recon-all pipeline run on the subject's T1 MRI (runs outside Brainstorm; takes 4–8 hours on research computing hardware)
- [ ] sample_introduction.zip downloaded and extracted to a folder outside any Brainstorm directory

**Key Terms** _(defined here so you do not need to stop and look them up)_

| Term | Plain-language definition |
|---|---|
| T1-weighted MRI | A standard brain MRI scan that shows strong contrast between white matter (bright), gray matter (medium), and CSF (dark). The source of all anatomical information in this tutorial. |
| FreeSurfer | Free software that reads a T1 MRI and automatically traces the brain's cortical surface, producing a 3D mesh and region labels. Brainstorm imports FreeSurfer's output, not the raw MRI directly. |
| recon-all | The FreeSurfer command that runs the full cortical reconstruction pipeline. It takes 4–8 hours per subject. |
| Cortex envelope | A triangulated mesh (a surface made of many small triangles) that traces the outer boundary of the brain's gray matter. This mesh becomes the "map" on which source activity is estimated. |
| Head surface | A mesh tracing the outer boundary of the entire head (scalp). Used to compute how electrical signals travel from brain sources to the scalp sensors. |
| Fiducial points | Three anatomical landmarks — nasion (between the eyes at the nose bridge) and the two preauricular points (one at each ear, just in front of the tragus) — used to define a coordinate system that links the MRI to the electrode positions. |
| Subject Coordinate System (SCS) | A 3D coordinate frame, unique to this subject, defined by the three fiducial points. All subsequent electrode positions and source estimates are expressed in this frame and can be converted to MRI coordinates using it. |
| Neuroimaging Coordinate System (NCS) | A coordinate system anchored to the anterior commissure, posterior commissure, and interhemispheric point. Used as an intermediate step for MNI normalization. |
| MNI normalization | A mathematical transformation that warps the subject's MRI into the MNI ICBM152 standard space — a reference brain built from 152 healthy adults — so results can be compared across subjects and with published literature. |
| maff8 | The specific MNI normalization algorithm embedded in Brainstorm. It uses SPM12's tissue probability maps and finds a 12-parameter affine (linear) transform. |
| ASEG parcellation | FreeSurfer's automatic labeling of subcortical brain structures (hippocampus, thalamus, amygdala, and others) in the MRI volume. |
| Cortex surface vertices | The individual points making up the cortical mesh. More vertices means finer spatial resolution but slower computation. The default is 15,000. |
| CAT12 | An alternative to FreeSurfer, built into SPM12 and available as a Brainstorm plugin, for cortical surface computation. |
| Mesh decimation | The process of mathematically reducing a high-resolution mesh (~336,000 vertices from FreeSurfer) down to the chosen vertex count (default 15,000) while preserving the shape and topology of the surface. |
| Anterior Commissure (AC) | A small white matter bundle visible at the midline on the MRI, used as an NCS landmark and auto-populated by MNI normalization. |

---

## Step-by-Step Instructions

---

### Step 1: Create a New Subject

**What you are doing:** Adding a named subject entry to your protocol so Brainstorm has a container to hold both anatomy and functional data.

**Why:** Brainstorm organizes everything by subject. A subject entry must exist before any MRI, surface, or EEG file can be imported. Creating a separate subject for each individual also ensures that anatomy and recordings from different people never get mixed together — a basic requirement for accurate source localization.

**Instructions:**
1. In the Brainstorm main window, make sure you are in the **anatomy view** of the database explorer (the tab at the top left of the database panel).
2. Right-click the **TutorialIntroduction** protocol folder in the database explorer.
   - _In Brainstorm:_ `Right-click protocol folder > New subject`
3. When the subject creation dialog opens, type the subject name exactly as specified in the tutorial dataset documentation.
4. Leave all other settings at their defaults for this tutorial.
5. Click **OK**.

> **Note for Apple trackpad users:** If right-click does not work on your trackpad, use an external two-button mouse. This is a known Java/MATLAB compatibility behavior on some macOS configurations.

**What you should see:** A new subject folder appears beneath the TutorialIntroduction protocol in the database explorer. The folder is empty — no files yet.

> **Common mistake:** Creating separate subject entries for the same person's different recording sessions (one for resting-state EEG, one for a seizure recording). This breaks the anatomical linkage — source estimates from the two sessions can no longer be spatially compared because they lack a shared coordinate system. All recordings from one individual should live under a single subject entry.

> **Verify your work:** The new subject folder is visible in the database explorer under TutorialIntroduction, in the anatomy view. If you do not see it, check that you right-clicked the correct protocol folder and not a subfolder.

---

### Step 2: Import the FreeSurfer Anatomy Folder

**What you are doing:** Pointing Brainstorm to the folder that FreeSurfer's recon-all pipeline produced and letting Brainstorm import the cortical surface mesh, head surface, MRI volume, and subcortical structure labels.

**Why:** Brainstorm cannot reconstruct a cortical surface from a raw MRI on its own during this tutorial step. FreeSurfer has already done that work — a multi-hour automated pipeline that traces the boundary between gray and white matter and between gray matter and CSF. Brainstorm imports that pre-computed result, downsamples the surface to a workable size, and stores it in the subject's anatomy folder. Every forward model and source estimate in later tutorials depends on this surface existing and being accurate.

**Instructions:**
1. Right-click the **subject folder** you just created in the database explorer.
   - _In Brainstorm:_ `Right-click subject folder > Import anatomy folder`
2. In the file format selector that appears, choose **FreeSurfer + Volume atlases**.
   - This option imports both the cortical surface and the ASEG subcortical parcellation (hippocampus, thalamus, amygdala, and others). For epilepsy research, always use this option.
   - _Parameter:_ Set **File format** to `FreeSurfer + Volume atlases` — this controls whether subcortical structures appear as labeled regions in your anatomy folder.
3. Navigate to and select the root folder of the FreeSurfer output for this subject (the folder that contains subfolders named `mri/`, `surf/`, `label/`, etc.).
4. In the vertex count dialog that appears, leave the default value.
   - _Parameter:_ Set **Cortex surface vertices** to `15000` — this controls the spatial resolution of the cortical mesh. The default of 15,000 balances computation speed against spatial detail; at this setting, adjacent vertices are approximately 3–4 mm apart on average.
5. Click **OK** and wait. Importing the full FreeSurfer folder with volume atlases takes several minutes. A progress bar appears in the Brainstorm command window.

**Understanding the vertex count parameter:**

| Vertex count | Approx. inter-vertex spacing | Best suited for |
|---|---|---|
| 5,000 | ~7–8 mm | Quick screening analyses only |
| 15,000 (default) | ~3–4 mm | Most EEG and MEG source estimation workflows |
| 75,000 | Near-native resolution | High-density EEG, MEG, high-resolution cortical mapping |

Higher vertex counts require substantially more memory and computation time in later tutorials (the forward model scales directly with vertex count).

**What you should see:** The subject's anatomy folder in the database explorer now contains multiple entries: the MRI volume, a cortex surface (low resolution), a cortex surface (high resolution), a head mask surface, white matter and middle cortex surfaces, and a list of subcortical structures from the ASEG atlas (thalamus, hippocampus, amygdala, and others). Right-clicking the cortex entry and selecting **Display** shows a 3D rendering of the brain surface.

> **Common mistake:** Choosing the plain **FreeSurfer** format instead of **FreeSurfer + Volume atlases**. This silently omits all subcortical parcellation data. For epilepsy research, the hippocampus, thalamus, and amygdala are critical structures — they are primary seizure onset zones and propagation nodes. Losing them at this step means they cannot be used as connectivity nodes in any later analysis. If you imported with the wrong format, delete the anatomy folder contents and re-import using the correct format.

> **Second common mistake:** Selecting a FreeSurfer folder where recon-all did not finish successfully. A partially completed FreeSurfer run may import without error messages but will produce a degraded or missing cortical surface. Before importing, verify that both `surf/lh.pial` and `surf/rh.pial` exist in the FreeSurfer folder and are non-zero in size.

> **Verify your work:** In the database explorer, expand the subject's anatomy folder. You should see: an MRI volume entry, at least two cortex surface entries (low and high resolution), a head surface entry, and a list of subcortical structure entries. If subcortical structures are absent, you imported with the plain FreeSurfer format rather than FreeSurfer + Volume atlases.

---

### Step 3: Set Fiducial Points in MRI Viewer

**What you are doing:** Opening the subject's MRI in the Brainstorm MRI Viewer and clicking on three specific anatomical landmarks to tell Brainstorm where the nasion and both ears are located on this subject's head.

**Why:** This is the step that links the MRI world to the electrode world. When EEG or MEG electrodes are recorded, their positions are measured in physical space — either digitized with a Polhemus device or extracted from a post-implant CT for SEEG. Those physical measurements need to be converted into MRI coordinates to place them on the brain. The three fiducial points you mark here define the mathematical transform that does that conversion. An error of even 5 mm in fiducial placement can shift source estimates by 1 cm or more — which in epilepsy research is the difference between assigning a spike to the correct sulcus or to the adjacent gyrus.

**Instructions:**
1. In the database explorer, right-click the MRI volume entry under the subject's anatomy folder.
   - _In Brainstorm:_ `Right-click MRI > Edit fiducials positions > MRI coordinates`
   - Alternatively, double-click the MRI to open it in the MRI Viewer first, then use the fiducial panel visible in the viewer.
2. The MRI Viewer opens showing three orthogonal slice views: axial (top-down), coronal (front-to-back), and sagittal (left-to-right).
3. Set the **Nasion (NAS):** Navigate to the point where the nasal bone meets the forehead — the slight depression at the root of the nose, visible as the junction between the nasal bridge and the forehead on the sagittal view.
   - For the tutorial dataset: MRI coordinates `127, 213, 139`
   - Click the **NAS** button in the fiducial panel and then click the correct location in the viewer, or type the coordinates directly.
4. Set the **Left Preauricular point (LPA):** Navigate to the point just in front of the left ear's tragus — the small cartilage flap at the entrance to the ear canal. The preauricular point is the notch between the tragus and the helix of the ear.
   - For the tutorial dataset: MRI coordinates `52, 113, 96`
   - Click the **LPA** button and then click the location.
5. Set the **Right Preauricular point (RPA):** Same anatomical definition on the right side.
   - For the tutorial dataset: MRI coordinates `202, 113, 91`
   - Click the **RPA** button and then click the location.
6. Verify each fiducial visually in all three slice views (axial, coronal, and sagittal) before saving. A point that looks correct in one view may be off-slice in another.
7. The NCS fiducials (AC, PC, IH) can be left for now — they will be auto-populated in Step 4.
8. Click **Save** to record the fiducial positions.

**What is happening mathematically:** The three points define a 3D coordinate frame. The origin sits midway between LPA and RPA. The x-axis points from that origin toward the nasion (forward). The y-axis runs perpendicular to x in the horizontal plane. The z-axis points upward. Brainstorm stores this as a 3x3 rotation matrix (R) and a 3x1 translation vector (T) in the subject's MRI file. Every electrode position imported later will be converted using this transform.

**What you should see:** After saving, fiducial marker indicators appear at the three locations you selected in the MRI Viewer. The nasion marker should appear at the nose bridge on the sagittal view. The ear markers should appear symmetrically at the preauricular notches on the coronal and axial views. A small crosshair or colored dot marks each point.

> **Common mistake:** Placing the preauricular points at the center of the ear canal (the dark circular void visible in axial and coronal slices) rather than just anterior to the tragus. The ear canal opening is typically 5–10 mm posterior and slightly inferior to the correct preauricular point. Placing the fiducial in the ear canal introduces a rotational error in the SCS that shifts source estimates in the temporal lobes — the most epileptically relevant region — by the largest amount. Always use the notch anterior to the tragus, not the canal itself.
>
> The second most common error is placing the nasion at the tip of the nose rather than the bony nasofrontal junction at the nose bridge. The nasal tip can be 10–20 mm anterior to the true nasion, introducing a systematic forward shift in the entire coordinate frame.

> **Verify your work:** In the MRI Viewer, confirm that each fiducial marker is visible and anatomically plausible in all three slice views. The nasion marker should be at the nose bridge (not the tip). Both ear markers should be at approximately the same height in the axial view and symmetrically placed. If one ear marker appears substantially higher or more posterior than the other without anatomical reason, re-examine that placement.

---

### Step 4: Compute MNI Normalization

**What you are doing:** Running an algorithm that computes the transformation between this subject's MRI and the MNI ICBM152 standard brain template, so that source localization results can be reported in a universally understood coordinate system.

**Why:** Different subjects have different brain sizes and shapes. When you want to say that a seizure onset zone is "in the left posterior insula," you need a common spatial reference that other researchers can compare against. MNI coordinates provide that reference — they are the standard language of neuroimaging literature. Without MNI normalization, source results are trapped in this subject's personal coordinate system and cannot be compared to any published atlas, any other patient, or any group analysis.

**Instructions:**
1. In the database explorer, right-click the MRI volume entry under the subject's anatomy folder.
   - _In Brainstorm:_ `Right-click MRI > MNI normalization`
2. When the method selection dialog appears, confirm that **maff8** is selected.
   - _Parameter:_ Set **Normalization method** to `maff8` — this is Brainstorm's built-in affine normalization using SPM12's tissue probability maps. It computes a 12-parameter linear transformation (translation, rotation, scaling, and shear in each dimension).
3. Click **OK**. Brainstorm will download the required SPM12 tissue probability maps on first use (~5 MB, requires internet access). Subsequent runs use the cached download.
4. The normalization runs automatically and takes approximately 1–2 minutes.
5. After completion, the MRI Viewer reopens (or updates). Navigate to the anterior commissure to verify automatic placement of the AC, PC, and IH points.

**Understanding the affine vs. non-linear distinction:**

The maff8 method is affine (linear): it can rescale, rotate, and shear the brain globally, but it cannot warp local regions independently. This is adequate for most epilepsy source research — MNI coordinates in the literature are reported to 5–10 mm precision, comfortably within affine accuracy for typical brain anatomy. For subjects with large structural abnormalities (significant focal cortical dysplasia, post-surgical cavities, large porencephalic cysts), the affine normalization may be less accurate near the abnormality. The alternative SPM12 segment method (non-linear) produces better alignment in those cases but requires SPM12 installation and takes longer to run.

**What you should see:** After normalization completes, a new line of information appears in the MRI Viewer displaying MNI coordinates that update as you move the cursor through the brain. The AC (anterior commissure), PC (posterior commissure), and IH (interhemispheric) points are automatically filled in and should appear at anatomically correct locations: AC at the midline just anterior to the third ventricle, PC at the posterior wall of the third ventricle, IH on the corpus callosum surface in the midline.

> **Common mistake:** Running MNI normalization without internet access when the SPM12 tissue probability maps have not yet been downloaded. The process may fail silently or produce a degraded result. Ensure you have internet access on first use, or pre-download the maps using Brainstorm's plugin manager while connected.
>
> A second common mistake is accepting the automatically placed AC and PC points without visual verification. On brains with unusually large ventricles, significant atrophy, or post-operative changes — all of which occur in epilepsy patients — the auto-placement can be inaccurate. Always zoom in on the AC and PC locations in the sagittal MRI slice and confirm they sit at the correct midline white matter structures.

> **Verify your work:** After normalization, open the MRI Viewer and move the cursor to the center of the brain. MNI coordinate values (three numbers, typically in the range of -100 to +100 mm) should appear in the viewer's coordinate display. Navigate to the anterior commissure (a small round bright structure at the midline on the sagittal slice, just above the floor of the third ventricle) and confirm the MNI y-coordinate is close to 0 mm — the MNI origin is defined near the AC. If no MNI coordinates appear at all, the normalization did not complete successfully and must be re-run.

---

## Checkpoint: You Have Completed This Tutorial

After all four steps you should have produced:

- [ ] A subject entry in the TutorialIntroduction protocol, visible in the database explorer
- [ ] An MRI volume (T1, FreeSurfer-conformed, 256x256x256 at 1 mm isotropic) in the anatomy folder
- [ ] A low-resolution cortex surface mesh (15,000 vertices) and a high-resolution version
- [ ] A head surface mesh
- [ ] White matter and mid-cortex surface meshes
- [ ] A set of subcortical structure meshes (hippocampus, thalamus, amygdala, and others) from the ASEG atlas
- [ ] Three fiducial markers (NAS, LPA, RPA) visible in the MRI Viewer at anatomically correct locations
- [ ] MNI coordinates displaying in the MRI Viewer when the cursor is moved through the brain
- [ ] AC, PC, and IH points auto-populated in the MRI Viewer at anatomically plausible locations

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy) and compare step-by-step. The most common global issue is importing with the plain **FreeSurfer** format instead of **FreeSurfer + Volume atlases**, which causes subcortical structures to be absent. The second most common issue is a failed or incomplete FreeSurfer recon-all run — if the cortex surface is missing or appears abnormal in the 3D viewer, verify that the FreeSurfer pipeline completed without errors before re-importing.

---

## How This Connects to Epilepsy Research

Every tool used in epilepsy source imaging research — SEEG electrode localization, interictal spike mapping, high-frequency oscillation source estimation, seizure onset zone mapping, and connectivity-based surgical outcome prediction — operates on the anatomical framework built in this tutorial. When a clinician-researcher asks "which brain region is generating this seizure pattern?", the answer comes from a pipeline that traces backward from electrode voltages through a forward model, through the cortical mesh, and into an anatomical atlas. The cortical mesh vertex count you chose here sets the spatial ceiling on that answer; the fiducials you placed here set the accuracy with which electrodes are registered to that mesh; and the MNI normalization you computed here is what allows your results to be reported in coordinates that other researchers and clinicians can look up in an atlas. For SEEG patients specifically, the pre-implant T1 MRI imported here is also the anatomical reference to which the post-implant CT is registered — meaning every label that says "this electrode contact is in the hippocampus" depends directly on the quality of this tutorial's outputs. For focal cortical dysplasia, hippocampal sclerosis, and MRI-negative epilepsy, individual subject anatomy is not optional: a group template introduces systematic localization errors precisely in the structurally abnormal regions that are most clinically important.

**Important:** All source localization and connectivity results described above are research and investigational applications. They are not validated clinical tools for surgical decision-making. Individual patient outcomes depend on full multidisciplinary clinical evaluation.

## What Comes Next

Tutorial 3 — **Explore the Anatomy** builds on the MRI, surfaces, and atlases you created here by teaching you how to visualize and inspect the anatomical data in Brainstorm's 3D viewer. You will navigate the cortical surface, examine the subcortical structures, and verify the quality of the FreeSurfer reconstruction before any functional data is added.

---

## Coordinate System Reference Card

The transforms established in this tutorial form a chain that all later analyses depend on:

```
MRI voxel space
    |
    | (fiducial points: NAS, LPA, RPA)  <-- Step 3
    v
Subject Coordinate System (SCS)
    |
    | (channel file import: Tutorial 4)
    v
Sensor space / SEEG contact space

MRI voxel space
    |
    | (maff8 normalization)  <-- Step 4
    v
MNI ICBM152 standard space
```

Each arrow is a potential source of spatial error. The SCS transform accuracy is set entirely
by how precisely you placed the fiducials in Step 3. The MNI normalization accuracy depends on
MRI quality and brain morphology. These errors are independent of each other and both propagate
into downstream source localization results.

---

_Research and education only. Not medical advice. Epilepsy diagnosis and surgical decisions
require qualified medical professionals. Source:
[Brainstorm Tutorial 2 — Import the Subject Anatomy](https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy)_
