# Lab Notebook: Tutorial 3 — Display the Anatomy (ExploreAnatomy)

> **Estimated time:** 60–90 minutes
> **Difficulty:** Beginner
> **Dataset required:** Sample dataset from the Brainstorm introduction series (subject with FreeSurfer outputs)
> **Download:** Use the dataset from Tutorial 1: `sample_introduction.zip` — available at https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
> **Medical disclaimer:** Research and education only. No output from this lab constitutes medical advice. All references to epilepsy research are strictly educational and research context.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Configure the default cortex surface in Brainstorm and explain why surface resolution matters for source modeling.
2. Navigate a T1 MRI in both 2D slice view and 3D orthogonal view, identifying at least three named anatomical landmarks.
3. Retrieve SCS, MNI, and voxel coordinates for a named cortical location and explain what each coordinate system is used for.
4. Display and inspect the ASEG subcortical parcellation and 3D subcortical surface meshes, verifying correct hemispheric labeling.
5. Complete the MRI/surface registration check and evaluate whether the result passes the quality gate for downstream analysis.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide at https://neuroimage.usc.edu/brainstorm/Installation]
- [ ] Tutorial 1 protocol exists in the Brainstorm database explorer
- [ ] Tutorial 2 anatomy import is complete: your subject's anatomy folder contains both surface files (`tess_*.mat`) and at least one MRI file (`subjectimage_*.mat`)
- [ ] FreeSurfer reconstruction was completed successfully before Tutorial 2 import — if the anatomy folder is empty, return to Tutorial 2
- [ ] You can expand your subject's anatomy folder in the database explorer and see entries for `Cortex_15002V`, `Cortex_336002V`, and at least one `subjectimage_*.mat` file

---

## Exercises

### Exercise 3.1: Default Surface Configuration and Cortex Display

**Task:** Set the low-resolution cortex surface as the default for all downstream analyses, then display it in 3D and verify its properties.

**Steps:**
1. In the Brainstorm database explorer, click the arrow next to your subject name to expand the subject folder.
2. Click the arrow next to the anatomy folder to expand it. You should see a list of `tess_*.mat` surface files and at least one `subjectimage_*.mat` MRI file.
3. Identify the surface named `Cortex_15002V`. If you see only a surface labelled `Cortex` without a vertex count, hover over it to check its vertex count in the tooltip.
4. Right-click `Cortex_15002V` and select **Set as default**.
   - Menu path: `Right-click surface > Set as default`
5. Confirm the surface entry turns green in the database explorer. Green indicates the active default cortex surface.
6. Right-click `Cortex_15002V` again and select **Display**.
   - Menu path: `Right-click surface > Display`
7. In the 3D viewer that opens, locate the **Surface** panel. Ensure **Sulci** is toggled **On**.
8. Read the vertex count displayed at the bottom of the surface tab and write it in the space below.

   _Vertex count observed:_ ___________________

9. Rotate the surface by clicking and dragging. Identify the central sulcus (a prominent fold separating frontal from parietal cortex) — it should appear darker than surrounding gyral crowns.
10. Close the 3D viewer before proceeding.

**Expected output:**
The `Cortex_15002V` entry is displayed in green in the anatomy folder. The 3D viewer shows a cortical surface mesh with visible sulcal depth shading — darker regions in the folds (sulci) and brighter regions on the ridges (gyri). The vertex count at the bottom of the surface tab reads approximately 15,000 (the exact number may vary slightly depending on FreeSurfer reconstruction). The central sulcus, Sylvian fissure, and interhemispheric fissure are identifiable as darker channels in the mesh.

**Screenshot checkpoint:** Take a screenshot of the 3D cortex surface with sulcal shading visible and save it as `lab-03-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| No green highlight appears after "Set as default" | Another surface of a different type (e.g., scalp, inner skull) was right-clicked instead of the cortex | Right-click specifically the entry labelled `Cortex_15002V`; anatomy folders contain multiple surface types |
| The anatomy folder is empty or contains no `tess_*.mat` files | Tutorial 2 import was not completed successfully or FreeSurfer outputs were not found at import time | Return to Tutorial 2 and repeat the FreeSurfer import; verify the FreeSurfer `surf/` folder exists in the subject directory |
| Surface renders as a featureless gray blob with no sulcal shading | Sulci toggle is off in the Surface panel | Open the Surface panel and toggle **Sulci** to On |
| Vertex count at tab bottom shows approximately 336,000 | The high-resolution surface `Cortex_336002V` was displayed instead of `Cortex_15002V` | Close the viewer, verify which surface is highlighted in green, and re-display `Cortex_15002V` |

---

### Exercise 3.2: MRI Navigation in 2D and 3D

**Task:** Open the T1 MRI in both the 2D MRI Viewer and the 3D orthogonal slice display. Navigate to three named anatomical landmarks and record their approximate slice positions.

**Steps:**

**Part A — 2D MRI Viewer:**
1. In the anatomy folder, right-click the `subjectimage_*.mat` MRI file and select **Display > MRI Viewer**.
   - Menu path: `Right-click MRI > Display > MRI Viewer`
2. Three slice planes appear: axial (top-down), coronal (front-to-back), and sagittal (side-to-side).
3. Click in the center of the axial view. The crosshair moves and the other two views update automatically.
4. Verify neurological orientation: in the axial view, the left hemisphere should appear on the left side of the image. If you are uncertain, look for an asymmetric structure — the Sylvian fissure is typically slightly more horizontal on the left in right-handed individuals.
5. Navigate to find each of the following structures and record which plane showed it most clearly:

   | Landmark | Best plane (axial / coronal / sagittal) | Appearance |
   |---|---|---|
   | Corpus callosum | | Bright white band |
   | Lateral ventricles | | Dark C-shaped regions |
   | Basal ganglia | | Gray matter flanking internal capsule |

6. Hover the cursor over the center of the brain. Read the coordinate values from the status bar.

   _SCS coordinates at crosshair center (meters):_ x = ___ , y = ___ , z = ___
   _MNI coordinates at crosshair center (mm):_ x = ___ , y = ___ , z = ___

**Part B — 3D Orthogonal Slices:**
1. Right-click the `subjectimage_*.mat` file and select **Display > 3D orthogonal slices**.
   - Menu path: `Right-click MRI > Display > 3D orthogonal slices`
2. Press **[x]** on your keyboard and observe which slice plane moves.
3. Press **[y]** and observe which plane moves.
4. Press **[z]** and observe which plane moves.
5. Rotate the entire 3D view by clicking and dragging.

   _Which key controls the sagittal (left-right) plane?_ ___

**Expected output:**
Part A: Three orthogonal slice planes display the T1 MRI in a 2D layout. Gray matter appears as medium-intensity gray, white matter as brighter gray, and CSF in sulci and ventricles as dark. The status bar updates with SCS (in meters) and MNI (in millimeters) coordinates as the cursor moves. The three landmark structures listed above are identifiable in the views described.

Part B: Three colored rectangular planes intersect in 3D space. Each keyboard key ([x], [y], [z]) steps a different slice plane. Rotating the 3D view with the mouse reorients the display while maintaining the three intersecting planes.

**Screenshot checkpoint:** Take a screenshot of the 3D orthogonal slice display (Part B) showing all three intersecting planes and save it as `lab-03-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| MRI Viewer opens but left hemisphere appears on the right side | MRI was imported in radiological orientation, or display convention was changed | Check the display convention setting; Brainstorm defaults to neurological (left = left); if consistently flipped, the MRI voxel orientation may need to be verified against the original NIfTI header |
| Status bar shows no coordinate values when hovering | Cursor is outside the MRI volume boundaries | Click first inside one of the three slice views to set a valid crosshair position, then hover |
| 3D orthogonal display opens but only one or two planes are visible | The Resect panel sliders may have moved planes outside the brain | Locate the Resect panel and reset sagittal, coronal, and axial sliders to center positions |
| Pressing [x], [y], [z] does not move any slice | The 3D viewer window does not have keyboard focus | Click once inside the 3D viewer window, then try the keyboard shortcuts again |

---

### Exercise 3.3: Coordinate Retrieval and Verification

**Task:** Use the "Get coordinates" function to record the coordinates of a named cortical location in all three coordinate systems, then verify the location by opening the MRI viewer at that voxel.

**Steps:**
1. With the `Cortex_15002V` surface open in the 3D viewer (re-display it from Exercise 3.1 if you closed it), right-click a point on the cortex in the region of the left precentral gyrus (frontal cortex, just anterior to the central sulcus).
   - Menu path: `Right-click surface > Get coordinates`
2. A yellow cross appears at the clicked location.
3. Read and record the three coordinate values from the panel that appears:

   _SCS coordinates (meters):_ x = ___ , y = ___ , z = ___
   _MNI coordinates (mm):_ x = ___ , y = ___ , z = ___
   _Voxel coordinates (integer indices):_ x = ___ , y = ___ , z = ___

4. Click the **[View/MRI]** button in the coordinates panel.
5. The MRI viewer opens with the crosshair at the voxel you clicked.
6. Confirm that the crosshair is positioned in the cortical gray matter ribbon of the frontal lobe (not in white matter, not in CSF).
7. Now click a different location on the cortex — choose a point in the right inferior temporal gyrus. Record its MNI coordinates.

   _MNI coordinates of right inferior temporal gyrus point (mm):_ x = ___ , y = ___ , z = ___

8. Based on MNI convention: the x-coordinate should be positive for the right hemisphere. Verify this is true for your recorded value.

   _Is the MNI x-coordinate positive (right hemisphere)?_ Yes / No

**Expected output:**
A yellow cross appears on the surface at the clicked location. The coordinate panel displays three numerical rows: SCS values in meters (typically in the range ±0.1 m), MNI values in millimeters (x near 0 for midline structures, increasingly positive or negative for lateral structures), and voxel indices as positive integers. Clicking [View/MRI] opens the MRI viewer with the crosshair positioned inside the cortical gray matter ribbon — you should see the crosshair sitting in the gray band between white matter (bright) and CSF-filled sulci (dark). For a left precentral gyrus location, the MNI y-coordinate should be near 0 (the central sulcus runs approximately at MNI y = 0) and the x-coordinate should be negative (left hemisphere convention in MNI space).

**Screenshot checkpoint:** Take a screenshot showing both the yellow cross on the cortex surface and the coordinate panel with all three coordinate values visible. Save it as `lab-03-exercise-3-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Right-clicking the surface opens a generic context menu without "Get coordinates" | The surface is not the active object in the 3D viewer, or you right-clicked empty space rather than the mesh | Click directly on the surface mesh (the cursor should change when hovering over the mesh), then right-click |
| Clicking [View/MRI] produces no response or an error | The `tess2mri_interp` matrix has not been computed yet | Run the MRI/surface registration check first (Exercise 3.5), which computes this matrix; then retry coordinate retrieval |
| MNI x-coordinate is positive for a clearly left-hemisphere location | Left-right orientation may be reversed in the imported surfaces | Note this discrepancy and verify the hemisphere labeling via the ASEG overlay in Exercise 3.4 — if hippocampus labeling is also flipped, the import may have a laterality error |
| Voxel coordinates appear as floating-point rather than integers | Normal in some Brainstorm versions — the displayed values are the nearest voxel | This is not an error; integer indices are the nearest grid position |

---

### Exercise 3.4: Subcortical Structures — ASEG and 3D Meshes

**Task:** Display the ASEG subcortical parcellation as a colored overlay on the MRI, verify correct hemispheric labeling of the hippocampi, then display the subcortical surface meshes and isolate the hippocampus in 3D.

**Steps:**

**Part A — ASEG Volume Parcellation:**
1. In the anatomy folder, locate the ASEG volume file. It is typically named `subjectimage_aseg.mat` or appears with "aseg" in the name, or may be listed as a volume parcellation entry.
2. Right-click the ASEG file and select **Anatomical atlas**.
   - Menu path: `Right-click volume parcellation > Anatomical atlas`
3. The MRI viewer opens with the T1 in the background and a colored overlay on subcortical structures.
4. Move the cursor slowly over the colored regions and read the structure name in the top-right corner of the viewer.
5. Navigate to the coronal plane and scroll to the mid-brain level. Identify the hippocampi.
6. Hover over the hippocampal region on each side and record the structure names displayed:

   _Left hippocampal region label:_ ___________________
   _Right hippocampal region label:_ ___________________

7. Verify that the left label reads "Left-Hippocampus" and the right reads "Right-Hippocampus". If they are swapped, record this as a potential laterality error.

**Part B — 3D Subcortical Surface Meshes:**
1. In the anatomy folder, locate the subcortical surface file (typically contains multiple structure labels including hippocampus, amygdala, thalamus — it is a single surface file containing approximately 17 labeled structures).
2. Right-click the subcortical surface file and select **Display**.
   - Menu path: `Right-click surface > Display`
3. The 3D viewer opens showing all subcortical structures as colored meshes simultaneously.
4. At the bottom of the Surface tab, click the **[Struct]** button to activate the Structures atlas.
5. In the structures list, click "Left Hippocampus" to isolate it. Click again to toggle it off.
6. Isolate "Right Hippocampus". Compare its shape to the left.
7. Record your observations:

   _Does the left hippocampus have an elongated, curved shape?_ Yes / No
   _Does the right hippocampus appear symmetric to the left in overall size?_ Yes / No / Unclear

**Expected output:**
Part A: The MRI viewer shows the T1 brain with a colorful overlay covering subcortical structures. Moving the cursor over colored regions updates the structure name in real time. The left hippocampal region is labeled "Left-Hippocampus" and the right is labeled "Right-Hippocampus", confirming correct hemispheric labeling. The hippocampi appear as curved structures in the mesial temporal lobe on the coronal view.

Part B: The 3D viewer shows multiple colored surface meshes corresponding to bilateral subcortical structures. Clicking [Struct] and selecting "Left Hippocampus" isolates that structure as a single elongated curved mesh. Both hippocampi should show a similar seahorse-like curved shape; gross asymmetry in size or shape may reflect pathology or a segmentation error.

**Screenshot checkpoint:** Take a screenshot of the isolated left hippocampus in 3D (Part B) and save it as `lab-03-exercise-4-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| ASEG file is not visible in the anatomy folder | The ASEG was not imported during Tutorial 2, or the anatomy folder was imported without subcortical volumes | Return to Tutorial 2 and reimport the anatomy with the ASEG option enabled; alternatively check the Brainstorm Tutorial 2 page for the correct import settings |
| "Anatomical atlas" option does not appear in the right-click menu | The selected file is a cortical surface (`tess_*.mat`) rather than a volume parcellation | Locate specifically the volume file with "aseg" in its name, not one of the surface mesh files |
| The [Struct] button does not appear at the bottom of the Surface tab | The surface file opened is the cortex surface, not the subcortical surface file | Close this viewer, return to the anatomy folder, and right-click the surface file that contains subcortical structures (it typically has "subcortical" or a list of structure names in its tooltip) |
| Left and right hippocampus labels appear swapped in the ASEG overlay | Possible laterality error in MRI import or FreeSurfer reconstruction | Note this explicitly and verify against the original MRI orientation; do not proceed with any lateralized analysis until the laterality issue is resolved |

---

### Exercise 3.5: MRI/Surface Registration Check — Quality Gate

**Task:** Run the MRI/surface registration check on the default cortex surface, scroll systematically through the resulting overlay, and document whether the registration passes or requires investigation.

**Steps:**
1. In the anatomy folder, right-click `Cortex_15002V` and select **MRI Registration > Check MRI/surface registration**.
   - Menu path: `Right-click surface > MRI Registration > Check MRI/surface registration`
2. Brainstorm computes the `tess2mri_interp` sparse interpolation matrix. A progress bar or brief pause may appear. Wait for it to complete.
3. The MRI viewer opens showing the T1 in all three slice planes with yellow lines overlaid representing the cortical surface projected onto the MRI volume.
4. Systematically scroll through all three planes. For each plane, assess where the yellow lines fall relative to the gray matter/CSF boundary:

   | Plane | Yellow lines follow gray matter boundary? | Largest observed deviation |
   |---|---|---|
   | Axial | Yes / Mostly / No | Approximately ___ mm |
   | Coronal | Yes / Mostly / No | Approximately ___ mm |
   | Sagittal | Yes / Mostly / No | Approximately ___ mm |

5. Pay particular attention to the inferior temporal lobe and orbitofrontal cortex — these regions are the most common locations for FreeSurfer registration problems.
6. Based on your inspection, determine your registration verdict:

   _Registration verdict:_ Passes (lines within ~1–2 mm throughout) / Requires investigation (consistent offset in one region) / Fails (systematic offset throughout or mirror flip)

7. If you observe that the yellow lines fall consistently inside the brain (rather than along the outer gray matter boundary), this suggests the surface is tracking the white matter boundary rather than the pial boundary — note this.

**Expected output:**
The MRI viewer displays yellow lines closely following the outer boundary of cortical gray matter (the gray/CSF boundary visible on the T1) in all three slice planes. Deviations should be small — ideally within approximately 1–2 mm throughout the whole brain. The lines may deviate slightly more in the inferior temporal and orbitofrontal regions. A passing result means there is no visible systematic offset, no region where the lines jump clearly into white matter or CSF, and no evidence of a mirror flip. A `tess2mri_interp` entry is now cached in the `Cortex_15002V.mat` file and will be reused by downstream steps.

**Screenshot checkpoint:** Take a screenshot of the coronal slice plane showing the yellow lines overlaid on the MRI and save it as `lab-03-exercise-5-{your-initials}.png`. The screenshot should show at least the mid-brain coronal level with yellow lines visible.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Yellow lines are displaced consistently inward from the cortical surface by several millimeters everywhere | The fiducial points (nasion, LPA, RPA) were placed inaccurately during Tutorial 2, producing a systematic SCS transformation error | Return to Tutorial 2, reposition the fiducials, and re-run the registration check; even a few millimeter fiducial error can produce this offset |
| Yellow lines appear on only one hemisphere | The left-right orientation of the surface import was flipped, causing a mirror registration | This is a critical error; do not proceed — revisit the FreeSurfer import in Tutorial 2 and verify the hemisphere assignment |
| No yellow lines appear at all after the computation completes | `tess2mri_interp` computation may have failed silently, or the MRI viewer opened on a slice position outside the brain | Scroll all three planes toward the center of the brain; if still no lines, right-click the surface and check if MRI Registration options are available |
| Yellow lines appear correct at the center of each plane but drift off at the periphery | Normal in many reconstructions — FreeSurfer surface accuracy can degrade at the temporal poles, orbitofrontal cortex, and occipital poles | Document the regions of deviation; deviations limited to these regions do not necessarily fail the quality gate, but should be noted for downstream analyses targeting those areas |
| The "Check MRI/surface registration" option is greyed out | The surface type may not be cortex, or the MRI file is not present in the same anatomy folder | Confirm you are right-clicking a cortex-type surface and that the anatomy folder contains both a surface and an MRI file |

---

### Exercise 3.6: Parameter Exploration — Surface Smooth (Inflation)

**Task:** Change the **Smooth** parameter on the displayed cortex surface from `0` (no inflation) to `50`, observe the effect, then return it to `0` and explain why the default must be used for spatial analysis.

**Instructions:**
1. Display `Cortex_15002V` in the 3D viewer (right-click > Display).
2. Locate the **Smooth** slider in the Surface panel.
3. With Smooth set to `0`, take a mental note of the visible sulcal depth and the apparent distance between adjacent gyral crowns.
4. Drag the **Smooth** slider to `50`. Observe the surface shape.
5. Note in the space below what changes and what disappears:

   _What happens to the sulcal folds at Smooth = 50?_ ___________________
   _Does the surface file on disk change when you move this slider?_ Yes / No

6. Return the slider to `0`.

**Question to answer:** A colleague argues that an inflated view (Smooth = 50) is useful for confirming that an electrode contact lies on a gyral crown rather than inside a sulcus. Explain in 2–3 sentences why this argument is incorrect and what the correct visualization approach is.

_Your answer:_
> ___

**Expected observation:** At Smooth = 50 the cortical surface inflates — the sulcal folds flatten out and the surface appears more spherical. The darker sulcal shading is compressed and gyral crowns and sulcal depths appear to be spatially much closer together than they actually are. The surface file on disk does not change — this is a display-only transformation. At Smooth = 0 the true sulcal geometry is visible.

**Explanation hint:** If the spatial distortion of inflation was not obvious, re-read the "Surface Display and Visualization Controls" section in `docs/labs/learning-companion/tutorial-03-exploreanatomy-guide.md` and compare the Smooth = 0 and Smooth = 50 vertex positions for a specific landmark sulcus.

---

### Exercise 3.7: Epilepsy Context — SEEG Contact Localization

**Task:** Imagine you are a researcher who has just received a post-implantation CT co-registered to this subject's pre-surgical MRI. You need to determine which anatomical structure each SEEG contact is recording from. Using what you practiced in Exercises 3.3 and 3.4, describe the complete workflow you would follow to assign anatomical labels to contacts in the mesial temporal lobe.

**Specific scenario:** Two contacts on a mesial temporal electrode are visible on the CT. Contact A is in the anterior mesial temporal region and Contact B is approximately 5 mm posterior to it. You need to determine whether each contact is in the hippocampus, amygdala, or entorhinal cortex.

**Your answer — describe the step-by-step workflow:**
> ___

**Model answer:** Display the subcortical surface meshes (Exercise 3.4, Part B) and overlay the post-implantation CT or the contact coordinates in the same 3D viewer. For each contact position, use "Get coordinates" (Exercise 3.3) to retrieve the MNI coordinates of the contact. Cross-reference those MNI coordinates against the ASEG overlay (Exercise 3.4, Part A) by navigating the MRI viewer to the voxel position — the structure label displayed when hovering confirms the ASEG assignment. Because the hippocampal-amygdala boundary is uncertain in ASEG (approximately 1–2 mm boundary precision), also inspect the contact position visually against the isolated hippocampus and amygdala 3D meshes to confirm which structure the contact sits within. Contact A in the anterior mesial temporal region is more likely to be in the amygdala or hippocampal head; Contact B 5 mm posterior is more likely in the hippocampal body. Record MNI coordinates for both contacts for group-level comparison with other subjects. Note: research context only — all contact labeling requires expert neuroradiological and clinical review.

---

## Reflection Questions

Answer each in 2–5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. **Why is it scientifically important that the default cortex surface is set to `Cortex_15002V` rather than `Cortex_336002V`, even though the higher-resolution surface has more anatomical detail?** Consider both the forward model computation and the physical resolution limit of scalp EEG.

2. **In Exercise 3.3 you recorded three coordinate values for the same point — SCS, MNI, and voxel coordinates. If someone gave you only the voxel coordinates from this subject and asked you to compare that brain location to findings from a different subject, what would fail and why?** What coordinate system would you need instead?

3. **In Exercise 3.5, why is it not sufficient to inspect only the center of the MRI volume when checking the MRI/surface registration?** Name two specific brain regions where registration quality should be verified and explain why those regions are particularly vulnerable to errors.

4. **The ASEG subcortical parcellation assigns each brain voxel to a labeled structure using a probabilistic atlas. Given that the hippocampal-amygdala boundary has approximately 1–2 mm uncertainty in this atlas, what practical consequence does this have for a researcher using ASEG labels to determine whether a SEEG contact is in the hippocampus or amygdala?** What additional step could partially compensate for this uncertainty?

5. **You have now built the anatomical foundation that all subsequent tutorials will use. What would happen to Tutorial 20 (head model computation) and Tutorial 22 (source estimation) if the MRI/surface registration check in Exercise 3.5 had revealed a 5 mm systematic offset but you proceeded anyway?**

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why setting the default cortex surface matters for all downstream source modeling: ___/5
- [ ] I can navigate a T1 MRI in both 2D and 3D and identify named anatomical landmarks: ___/5
- [ ] I understand the difference between SCS, MNI, and voxel coordinates and when to use each: ___/5
- [ ] I can run the MRI/surface registration check and evaluate whether it passes: ___/5
- [ ] I understand how this anatomical pipeline connects to SEEG electrode localization in epilepsy research: ___/5
- [ ] I know what a registration failure looks like and how to diagnose its likely cause: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-03-exploreanatomy-guide.md`
- The technical companion: `docs/summaries/tutorial-03-exploreanatomy-companion.md` [UNVERIFIED: companion file may not yet exist — generate with the `generate-technical-companion` command if absent]
- Specifically the section: **MRI/Surface Registration Check** for any score below 3 on the registration items; **Step 5: Get Coordinates** for coordinate system confusion; **Step 1: Anatomy Folder and Default Surfaces** for surface resolution questions

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| `Cortex_15002V` set as default | Brainstorm database — subject anatomy folder (displayed in green) | The spatial scaffold for all subsequent source model computations |
| `tess2mri_interp` matrix (cached) | Stored inside `Cortex_15002V.mat` in the Brainstorm database | Sparse interpolation matrix mapping surface vertices to MRI voxels — required for source visualization and SEEG contact localization |
| Coordinate records from Exercise 3.3 | Your lab notebook (hand-recorded) | SCS, MNI, and voxel coordinates for named cortical locations — practice data for multi-subject comparison workflows |
| `lab-03-exercise-1-{initials}.png` | Your local screenshots folder | Cortex surface with sulcal shading — confirms correct FreeSurfer import |
| `lab-03-exercise-2-{initials}.png` | Your local screenshots folder | 3D orthogonal MRI slice display — confirms MRI import and 3D navigation |
| `lab-03-exercise-3-{initials}.png` | Your local screenshots folder | Coordinate retrieval panel with yellow cross on cortex |
| `lab-03-exercise-4-{initials}.png` | Your local screenshots folder | Isolated left hippocampus 3D mesh — confirms subcortical surface import |
| `lab-03-exercise-5-{initials}.png` | Your local screenshots folder | MRI/surface registration check — your quality gate documentation |

These outputs will be used in **Tutorial 4 — Channel File** as inputs for coregistering EEG or SEEG sensor positions to the subject coordinate system (SCS) you verified in this tutorial. The default cortex surface set in Exercise 3.1 will be the reference surface for that coregistration, and the `tess2mri_interp` matrix computed in Exercise 3.5 will be reused when source estimates are projected onto the MRI in Tutorial 22.

---
_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 3 — ExploreAnatomy](https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy)_
