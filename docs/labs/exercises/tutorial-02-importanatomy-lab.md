# Lab Notebook: Tutorial 2 — Import the Subject Anatomy

> **Estimated time:** 45–60 minutes (excluding FreeSurfer runtime)
> **Difficulty:** Beginner
> **Dataset required:** sample_introduction (Subject 1 FreeSurfer output)
> **Download:** Use the dataset from Tutorial 1: `sample_introduction.zip` — extract outside any Brainstorm directory
> **Medical disclaimer:** Research and education only. No output from this lab constitutes medical advice. Epilepsy diagnosis and surgical planning require qualified medical professionals.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Create a subject entry in a Brainstorm protocol and import a complete FreeSurfer anatomy folder with subcortical atlases.
2. Place all three SCS fiducial points (NAS, LPA, RPA) in the MRI Viewer at anatomically correct locations and explain what coordinate transform they define.
3. Run MNI normalization using the maff8 method and verify that MNI coordinates appear in the MRI Viewer and that the AC point is auto-placed at the anatomically correct location.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Protocol `TutorialIntroduction` exists from Tutorial 1 (visible in the database explorer)
- [ ] `sample_introduction.zip` is downloaded and **fully extracted** to a location outside any Brainstorm or MATLAB directory
- [ ] The extracted folder contains a FreeSurfer subject directory with subfolders: `mri/`, `surf/`, `label/`
- [ ] Confirm that `surf/lh.pial` and `surf/rh.pial` exist in the FreeSurfer folder and are non-zero in size (a zero-size pial file means recon-all did not complete successfully)
- [ ] Internet access is available (needed for the first MNI normalization run to download SPM12 tissue probability maps, ~5 MB)

---

## Exercises

### Exercise 2.1: Create a Subject and Import the FreeSurfer Anatomy

**Task:** Create a new subject entry in the TutorialIntroduction protocol and import the full FreeSurfer anatomy output, including the ASEG subcortical volume atlas, at the default cortex resolution of 15,000 vertices.

**Steps:**
1. In the Brainstorm main window, confirm you are on the **Anatomy** tab in the database explorer (top-left panel).
2. Right-click the **TutorialIntroduction** protocol folder and select **New subject**.
3. In the subject creation dialog, enter the subject name as specified in the tutorial dataset documentation. Leave all other fields at their defaults and click **OK**.
4. Confirm that the new subject folder appears under TutorialIntroduction in the database explorer. It should be empty at this point.
5. Right-click the **new subject folder** and select **Import anatomy folder**.
6. In the file format selector, choose **FreeSurfer + Volume atlases**. Do not choose plain "FreeSurfer" — that option omits subcortical structures.
7. Navigate to and select the root folder of the FreeSurfer output (the folder containing `mri/`, `surf/`, `label/` subfolders).
8. When the vertex count dialog appears, leave the value at **15000** and click **OK**.
9. Wait for the import to complete. A progress indicator appears in the Brainstorm command window. This step takes 2–5 minutes depending on hardware.

**Expected output:**
Expand the subject's anatomy folder in the database explorer. You should see the following entries:
- One MRI volume entry (T1, 256 × 256 × 256 voxels at 1 mm isotropic)
- At least two cortex surface entries labeled as low-resolution and high-resolution
- One head surface entry
- White matter and middle cortex surface entries
- A list of subcortical structure entries from the ASEG atlas: hippocampus (left and right), thalamus (left and right), amygdala (left and right), and several others

Right-click the low-resolution cortex entry and select **Display**. A 3D rendering of the brain's cortical surface appears in a separate figure window. The surface should be smooth and anatomically recognizable — a folded gray hemisphere without holes, tears, or inverted patches.

**Screenshot checkpoint:** With the 3D cortex display open, take a screenshot showing the Brainstorm database explorer (anatomy folder expanded with all entries visible) alongside the 3D cortex rendering. Save as `lab-02-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Subcortical structures (hippocampus, thalamus, amygdala) are absent from the anatomy folder after import | FreeSurfer format was selected instead of FreeSurfer + Volume atlases | Delete the anatomy folder contents, right-click the subject folder, choose Import anatomy folder again, and this time select FreeSurfer + Volume atlases |
| Import completes but the cortex surface appears as a sphere or has large holes | The FreeSurfer recon-all pipeline did not complete successfully; `lh.pial` or `rh.pial` is missing or zero-size | Verify both `surf/lh.pial` and `surf/rh.pial` exist and are non-zero; if not, the FreeSurfer run must be re-executed on the raw MRI |
| Progress bar freezes and no anatomy appears | Wrong folder selected — the import folder must be the FreeSurfer root, not a subfolder like `surf/` or `mri/` | Cancel the import, right-click the subject folder, choose Import anatomy folder, and select the parent folder that contains `mri/`, `surf/`, and `label/` as direct subfolders |
| "Insufficient disk space" or silent failure during ASEG import | The ASEG volume atlas is large; disk may be nearly full | Free disk space and re-import; the full import with Volume atlases requires several hundred MB of temporary storage |

---

### Exercise 2.2: Set Fiducial Points in the MRI Viewer

**Task:** Open the subject's MRI in the Brainstorm MRI Viewer and place the three SCS fiducial markers — nasion (NAS), left preauricular (LPA), and right preauricular (RPA) — at the anatomically correct locations using the coordinates provided for the tutorial dataset.

**Steps:**
1. In the database explorer, right-click the **MRI volume entry** under the subject's anatomy folder.
2. Select **Edit fiducials positions > MRI coordinates** (alternatively: double-click the MRI to open the MRI Viewer, then use the fiducial panel on the right side of the viewer).
3. The MRI Viewer opens showing three orthogonal slice views: axial (top-down), coronal (front-to-back), and sagittal (left-to-right).
4. Set the **NAS (nasion)** point: type coordinates `127, 213, 139` into the NAS field, or navigate to the nose-bridge junction in the sagittal and coronal views and click **Set NAS**. The target is the bony junction between the nasal bone and the frontal bone — not the soft tissue tip of the nose.
5. Set the **LPA (left preauricular)** point: type coordinates `52, 113, 96` into the LPA field, or navigate to the notch just in front of the left tragus in the coronal and axial views and click **Set LPA**. The target is the notch anterior to the small cartilage flap at the ear canal entrance — not the canal itself.
6. Set the **RPA (right preauricular)** point: type coordinates `202, 113, 91` into the RPA field. Same anatomical definition on the right side.
7. After placing all three fiducials, visually verify each point in **all three slice views** (axial, coronal, sagittal). A point can look correct in one view but be displaced in another.
8. Leave the NCS fiducials (AC, PC, IH) blank — they will be auto-populated in Exercise 2.3.
9. Click **Save**.

**Expected output:**
After saving, colored fiducial markers appear at the three locations in the MRI Viewer:
- NAS marker is visible at the nose-bridge level on the sagittal and coronal slices — it should not be at the nasal tip, which is more anterior.
- LPA and RPA markers appear at approximately the same height (z-coordinate) in the axial slice view, roughly symmetric left-to-right.
- The Brainstorm command window displays a confirmation message that fiducials were saved.

**Screenshot checkpoint:** With the MRI Viewer open after saving, capture a screenshot showing the coronal slice with both ear markers visible. Save as `lab-02-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| LPA and RPA appear at very different heights in the axial view (z-coordinates differ by more than ~10 mm) without obvious anatomical reason | One or both preauricular points are misplaced — a common error is placing the point in the ear canal rather than just anterior to the tragus | Re-examine both placements in the coronal and sagittal views; the correct preauricular point is at the notch between the tragus and helix, not inside the visible dark circle of the ear canal |
| Clicking in the MRI Viewer moves the slice view but does not place a fiducial | A fiducial button (NAS, LPA, or RPA) was not selected before clicking | Click the NAS, LPA, or RPA button in the fiducial panel first, then click the target location in the image |
| MRI Viewer opens but appears blank or black | OpenGL rendering issue on the current hardware/driver | In Brainstorm: File > Edit preferences > change the rendering option; on Windows, try disabling hardware OpenGL [UNVERIFIED: confirm exact menu path in current Brainstorm release] |
| Saved fiducials are not visible after reopening the MRI Viewer | Save was not completed before closing | Re-open the fiducial editor and re-place all three points, then click Save before closing |

---

### Exercise 2.3: Compute MNI Normalization and Verify the Result

**Task:** Run MNI normalization on the subject's MRI using the maff8 method, then verify the result by (a) confirming that MNI coordinates appear in the viewer, and (b) navigating to the anterior commissure and checking that its MNI y-coordinate is close to 0 mm.

**Steps:**
1. In the database explorer, right-click the **MRI volume entry** under the subject's anatomy folder.
2. Select **MNI normalization**.
3. When the method selection dialog appears, confirm that **maff8** is selected. Do not change it. Click **OK**.
4. If this is the first time maff8 runs on this computer, Brainstorm downloads the SPM12 tissue probability maps (~5 MB). Ensure internet access. The download happens once and is cached for all future runs.
5. Wait 1–2 minutes for the normalization to complete. The Brainstorm command window shows progress.
6. After completion, the MRI Viewer opens or refreshes. Move your mouse cursor through different regions of the brain. Confirm that a line of MNI coordinate values (three numbers, each typically between -100 and +100 mm) appears in the viewer's coordinate display alongside the MRI voxel coordinates.
7. Navigate to the **anterior commissure (AC)**: on the sagittal midline slice, find the small, round, bright white-matter structure just above the floor of the third ventricle, at approximately the level of the cerebral peduncles. The MNI ICBM152 coordinate system places its origin near this structure, so the MNI y-coordinate at the AC should be close to **0 mm** (expected range: approximately -2 to +4 mm).
8. Confirm that the AC, PC, and IH points have been auto-populated in the fiducial panel (NCS section). They should appear at anatomically plausible locations: AC just anterior to the third ventricle midline, PC at the posterior wall of the third ventricle, IH on the corpus callosum surface.

**Expected output:**
- The MRI Viewer displays two coordinate readouts as you move the cursor: MRI voxel coordinates AND MNI millimeter coordinates.
- At the anterior commissure location (sagittal midline, just above the third ventricle floor), the MNI coordinates should be approximately: x ≈ 0, y ≈ 0 to +2, z ≈ 0 to -4.
- The AC, PC, and IH fields in the fiducial panel (NCS section) contain numerical values — they are no longer blank.
- The Brainstorm command window shows a completion message for the normalization, with no error text.

**Screenshot checkpoint:** With the MRI Viewer showing MNI coordinates, navigate to the anterior commissure on the sagittal slice and take a screenshot. The MNI coordinate readout must be visible in the screenshot. Save as `lab-02-exercise-3-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| MNI normalization fails with a download error or hangs at 0% | No internet access; SPM12 tissue probability maps cannot be downloaded | Connect to the internet and re-run; or pre-download the maps using Brainstorm's plugin manager while connected, then run offline |
| MNI coordinates appear in the viewer but the AC auto-placement is far from the midline or inside a ventricle | The subject's brain has unusual morphology (large ventricles, post-surgical changes, or strong atrophy) causing the affine fit to be locally inaccurate | Manually correct the AC, PC, and IH coordinates in the fiducial panel by navigating to the correct anatomical location and clicking Set; for severely abnormal anatomy, consider the SPM12 segment method (non-linear) instead of maff8 |
| No MNI coordinate readout appears after normalization completes | Normalization did not finish successfully despite no visible error | Check the Brainstorm command window for warnings; re-run MNI normalization; if the problem persists on macOS, the system may have blocked a required mexmaci64 binary — check System Preferences > Security & Privacy for a blocked file from Brainstorm |
| macOS security dialog blocks the normalization | macOS blocked the SPM mexmaci64 file | Open System Preferences > Security & Privacy and click Allow for the blocked Brainstorm/SPM file, then re-run normalization [UNVERIFIED: exact dialog text depends on macOS version] |

---

### Exercise 2.4: Parameter Exploration — Vertex Count Effect

**Task:** Change the cortex surface vertex count from the default `15000` to `5000`. Re-import the FreeSurfer anatomy (you can import to a second temporary subject created just for this exercise). Compare the two cortex surface meshes side by side and describe what changes.

**Instructions:**
1. Right-click the TutorialIntroduction protocol and create a second subject named something like `Subject01_LowRes`.
2. Right-click the new subject folder and select **Import anatomy folder**.
3. Select **FreeSurfer + Volume atlases** and navigate to the same FreeSurfer folder used in Exercise 2.1.
4. In the vertex count dialog, change the value from `15000` to **`5000`** and click **OK**.
5. After import completes, right-click the low-resolution cortex entry in the new subject and select **Display**. Note the visual appearance of the surface (smoothness, sulcal detail).
6. Open the original Subject01 cortex display (Exercise 2.1) in another figure window.
7. Compare the two surfaces: look at how well sulci (grooves) and gyri (ridges) are represented, and whether fine anatomical features are preserved or smoothed away.

**Question to answer:** Why does reducing the vertex count from 15,000 to 5,000 reduce the spatial resolution of the cortex mesh, and what practical consequence does this have for EEG source localization in epilepsy research?

Write your answer in 2–3 sentences in the space below.

_Your answer:_
> ___

**Expected observation:** The 5,000-vertex surface looks noticeably smoother — sulcal folding is reduced and some fine gyral features are merged or eliminated. Individual sulci that are clearly distinct at 15,000 vertices appear as a single blurred depression at 5,000 vertices. The inter-vertex spacing increases from approximately 3–4 mm to approximately 7–8 mm, meaning two brain sources located 5 mm apart would be assigned to the same vertex and become indistinguishable.

**Explanation hint:** If the relationship between vertex count and spatial resolution was not clear, re-read the "Understanding the vertex count parameter" table in `docs/labs/learning-companion/tutorial-02-importanatomy-guide.md` and the step 2 entry in `docs/processed/tutorial-importanatomy-concepts.json`.

---

### Exercise 2.5: Epilepsy Context

**Task:** You are preparing to analyze interictal SEEG data from a patient with drug-resistant temporal lobe epilepsy. The patient's post-implant CT shows electrode contacts in the hippocampus, amygdala, and parahippocampal gyrus. During anatomy import for this patient, a colleague suggests using the plain **FreeSurfer** format (not FreeSurfer + Volume atlases) to save time, arguing that the cortical surface is all that matters for EEG source analysis.

Explain why this shortcut would be a significant problem for the specific analysis this patient needs. Which structures would be lost, and how would that affect the ability to interpret the SEEG data?

**Your answer:**
> ___

**Model answer:** The plain FreeSurfer format omits the ASEG subcortical parcellation, which means the hippocampus, amygdala, and parahippocampal structures are not imported as labeled anatomical regions in Brainstorm. For this patient, whose SEEG electrodes are specifically placed in those structures, losing the subcortical atlas means the contacts cannot be anatomically labeled during electrode localization — the system would not know which contact is "hippocampus" versus "amygdala." Because temporal lobe epilepsy most commonly involves hippocampal or amygdalar seizure onset, the inability to label contacts in these structures would critically undermine seizure onset zone localization. The FreeSurfer + Volume atlases format must be used for any patient with mesial temporal, thalamic, or other deep-structure involvement.

---

## Reflection Questions

Answer each in 2–5 sentences. These questions require conceptual understanding — write in your own words without copying from the guide.

1. **Coordinate systems and error propagation:** The fiducial points you placed in Exercise 2.2 define a mathematical transformation (a rotation matrix R and a translation vector T). If you had placed the left preauricular point 8 mm inside the ear canal instead of at the correct preauricular notch, describe qualitatively how this error would propagate into later source estimation. Which brain regions would be most affected, and why?

2. **Why individual anatomy matters in epilepsy:** A researcher argues that for a group study of 20 epilepsy patients, it would be faster to use a single MNI template brain rather than importing and processing individual FreeSurfer anatomy for each patient. Under what anatomical conditions does this shortcut introduce the largest errors, and why are those conditions particularly common in drug-resistant epilepsy populations?

3. **Affine vs. non-linear normalization:** The maff8 method computes a 12-parameter affine (linear) transformation. Describe one clinical scenario involving an epilepsy patient where the affine normalization is likely to be inadequate, and explain what property of the affine model causes it to fail in that scenario.

4. **Pipeline readiness:** At the end of this tutorial, you have a cortex mesh, a head surface, fiducials, and MNI normalization. What specific piece of information is still missing before Brainstorm can place EEG or SEEG electrodes onto this subject's brain surface, and which tutorial provides that missing piece?

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why each step is necessary, not just what it does: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch: ___/5
- [ ] I understand how this analysis fits into epilepsy research: ___/5
- [ ] I know what can go wrong at each step and how to detect it: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-02-importanatomy-guide.md`
- The technical companion: `docs/summaries/tutorial-02-importanatomy-companion.md`
- Specifically the section: **"What is happening mathematically"** (under Step 3) for coordinate system questions, and **"Understanding the affine vs. non-linear distinction"** (under Step 4) for MNI normalization questions.

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| Subject anatomy folder | Brainstorm database explorer > TutorialIntroduction > Subject01 | Container for all anatomical data for this subject |
| T1 MRI volume (256 × 256 × 256) | Subject anatomy folder > MRI entry | Structural reference for all surface and coordinate operations |
| Low-resolution cortex mesh (15,000 vertices) | Subject anatomy folder > Cortex_15000V | Source space for EEG/MEG source estimation in later tutorials |
| High-resolution cortex mesh | Subject anatomy folder > Cortex high-res entry | Used to generate forward models when finer resolution is required |
| Head surface mesh | Subject anatomy folder > Scalp entry | Required for forward model computation (BEM) and sensor co-registration |
| ASEG subcortical structures | Subject anatomy folder > individual structure entries | Labeled hippocampus, thalamus, amygdala, and others used as connectivity nodes |
| SCS fiducial markers (NAS, LPA, RPA) | Stored in the MRI .mat file | Define the Subject Coordinate System that links MRI to electrode space |
| MNI normalization transform | Stored in the MRI .mat file | Enables reporting of source results in standard MNI coordinates |
| Screenshot: Exercise 2.1 | `lab-02-exercise-1-{your-initials}.png` | Anatomy folder contents and 3D cortex display |
| Screenshot: Exercise 2.2 | `lab-02-exercise-2-{your-initials}.png` | Coronal slice with LPA and RPA fiducial markers visible |
| Screenshot: Exercise 2.3 | `lab-02-exercise-3-{your-initials}.png` | MRI Viewer with MNI coordinate readout at the anterior commissure |

These outputs will be used in **Tutorial 3 — Explore the Anatomy** as the anatomical dataset for 3D visualization, surface inspection, and atlas navigation. Tutorial 4 — Channel File will use the SCS fiducials established here to register EEG electrode positions onto this subject's brain.

---
_Research and education only. Not medical advice. Epilepsy diagnosis and surgical decisions require qualified medical professionals. Source: [Brainstorm Tutorial 2 — Import the Subject Anatomy](https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy)_
