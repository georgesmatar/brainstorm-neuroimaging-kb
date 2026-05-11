# Tutorial 3: Display the Anatomy — Practical Guide

> **Difficulty level:** Beginner
> **Estimated time:** 45–60 minutes
> **Prerequisites:** Tutorial 1 (Create Protocol), Tutorial 2 (Import Anatomy), FreeSurfer segmentation completed and imported into Brainstorm
> **Source:** [Brainstorm Tutorial 3 — ExploreAnatomy](https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy)
> **Medical note:** This guide is for research and education only. Not medical advice.

---

## What You Will Accomplish

By the end of this tutorial you will be able to open and navigate your subject's T1 MRI in both 2D and 3D within Brainstorm, display the cortical surface meshes produced by FreeSurfer, view labeled subcortical structures such as the hippocampus and amygdala, retrieve the coordinates of any brain location in three different coordinate systems simultaneously, and verify that the MRI and cortical surfaces are correctly aligned. You will also configure which cortical surface is used by default in all future analysis steps.

## Why This Matters

Every analysis step that follows in the Brainstorm pipeline — head model computation, source estimation, connectivity analysis, and SEEG electrode localization — depends on a correctly configured and spatially accurate anatomical model. The cortex surface you set as default here defines where neural generators are allowed to exist in all subsequent source localization. The coordinate systems you verify here are the backbone of SEEG contact labeling: a millimeter error introduced at this stage propagates silently into every downstream result. This tutorial is the quality control gate that must be passed before any electrophysiological analysis is meaningful.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 1: Create Protocol — your Brainstorm database and subject folder must exist
- [ ] Tutorial 2: Import Anatomy — FreeSurfer surfaces and MRI must be imported into your subject's anatomy folder

**Key Terms** _(defined here so you do not need to stop and look them up)_

| Term | Plain-language definition |
|---|---|
| MRI Viewer | Brainstorm's built-in viewer for displaying T1-weighted MRI volumes in axial, coronal, and sagittal slice orientations. |
| Maximum Intensity Projection (MIP) | A display mode that shows the brightest value found across all slices in each viewing direction, useful for highlighting bright structures but not for routine anatomy inspection. |
| Subject Coordinate System (SCS) | A coordinate frame defined by three anatomical landmarks — nasion and the two pre-auricular points — that aligns MRI and sensor data within Brainstorm. All distances in SCS are in meters and are physically meaningful. |
| MNI Coordinate System (NCS) | A standardized brain coordinate space defined by the Montreal Neurological Institute. Coordinates are in millimeters and enable comparison of brain locations across subjects and published studies. |
| Pial Surface | The outer boundary of cortical gray matter, sitting between the cortex and the CSF. This is the preferred surface for EEG/MEG source modeling because it sits where cortical neurons are. |
| White Matter Surface | The inner boundary of cortical gray matter, sitting between gray matter and white matter. An alternative source space that places generators deeper than the pial surface. |
| Mid Surface | A surface at the geometric midpoint between the white matter and pial surfaces, sometimes used as a compromise between the two. |
| ASEG | FreeSurfer's automatic subcortical segmentation: a labeled volume that assigns each brain voxel to one of approximately 45 subcortical structures. |
| Desikan-Killiany Atlas | A widely used cortical parcellation dividing each hemisphere into 34 labeled gyral regions (68 total). The standard choice for most connectivity analyses. |
| Destrieux Atlas | A finer cortical parcellation with 74 regions per hemisphere (148 total), including separate labels for sulcal walls. Preferred when contacts or sources may lie within sulci. |
| DKT Atlas | Desikan-Killiany-Tourville atlas, a refined version of the Desikan-Killiany atlas used in some FreeSurfer versions. |
| Tesselation | The process of representing a 3D surface as a mesh of triangular faces, each defined by three vertex points. |
| SulciMap | A per-vertex indicator of whether each surface point lies in a sulcus (fold) or on a gyral crown. Sulci appear darker in Brainstorm's display. |
| tess2mri_interp | A sparse mathematical matrix that maps between MRI voxels and surface vertices. Computed during the registration check and used throughout the pipeline to overlay source estimates on the MRI. |
| VertConn | A sparse adjacency matrix encoding which surface vertices are neighbors of each other in the mesh. |
| subjectimage_*.mat | Brainstorm's internal file format for storing MRI volumes, including coordinate transformations and metadata. |
| tess_*.mat | Brainstorm's internal file format for storing surface meshes, including atlas labels, curvature, and registration data. |
| Neurological orientation | MRI display convention where the left side of the image corresponds to the left hemisphere — the convention used in research and in Brainstorm by default. |
| Radiological orientation | MRI display convention where the left side of the image corresponds to the right hemisphere, as seen by a clinician facing the patient. Used in clinical PACS systems. |
| Scout | A region of interest defined on a brain surface or volume, used in later tutorials to extract time-series or statistics from source maps. |

---

## Step-by-Step Instructions

---

### Step 1: Anatomy Folder and Default Surfaces

**What you are doing:** Inspect the anatomy folder contents and set the correct default cortex surface for all downstream analysis steps.

**Why:** The default cortex surface is the physical scaffold on which all future source models are built. Choosing the wrong surface — or the wrong resolution — changes which locations in the brain are treated as candidate neural generators and can make subsequent computations prohibitively slow. This choice is not cosmetic: it affects science.

**Instructions:**
1. In the Brainstorm database explorer, expand your subject folder by clicking the arrow next to the subject name.
2. Expand the anatomy folder. You will see a list of surfaces (tess_*.mat files) and at least one MRI file (subjectimage_*.mat).
3. Look for surfaces with names indicating their resolution, such as `Cortex_15002V` (approximately 15,000 vertices) and `Cortex_336002V` (approximately 336,000 vertices). Both come from FreeSurfer's cortical reconstruction.
4. Right-click `Cortex_15002V` and select **Set as default**.
   - _In Brainstorm:_ `Right-click surface > Set as default`
   - _Parameter:_ Set **Default cortex surface** to `Cortex_15002V (low-resolution pial)` — this low-resolution default balances anatomical accuracy with computation speed. High-density EEG (64–128 channels) cannot resolve sources more finely than approximately 1–2 cm, making the extra vertices in high-resolution surfaces physically meaningless for the inverse problem.
5. Verify that the default cortex surface is displayed in green in the database explorer.

**What you should see:** The `Cortex_15002V` entry is highlighted in green in the anatomy folder, indicating it is the active default cortex surface.

> **Common mistake:** Setting the high-resolution surface (`Cortex_336002V`, approximately 336,000 vertices) as the default because it appears to offer more anatomical detail. This forces Brainstorm to compute a lead-field matrix with ~336,000 columns, which is computationally intractable with most solvers on standard hardware. For standard EEG/MEG source modeling the 15,000-vertex surface is the appropriate choice. Reserve high-resolution surfaces for visualization and, for SEEG work, for visual inspection of electrode contact positions relative to sulcal anatomy.

> **Verify your work:** Right-click the `Cortex_15002V` surface and select **Display**. A 3D window should open showing the cortex mesh. The vertex and face counts displayed at the bottom of the surface tab should be approximately 15,000 vertices. Close the window before proceeding.

---

**Connect to Epilepsy Research:** The cortical surface set as default here defines where seizure generators can be localized in all non-invasive source analyses. For mesial temporal lobe epilepsy (mTLE), neither the pial nor white matter cortical surface can represent hippocampal sources — deep structures require the subcortical surface meshes you will configure in Steps 6 and 7. For focal cortical dysplasia (FCD), the sulcal anatomy visible on this surface helps identify abnormally shaped or simplified gyral patterns. Note: research use only — all epilepsy source localization must be interpreted by qualified epileptologists.

---

### Step 2: MRI Viewer — 2D Slice Navigation

**What you are doing:** Open the T1 MRI in a 2D slice viewer and navigate through axial, coronal, and sagittal planes.

**Why:** You must verify that the MRI imported into Brainstorm is correct and of sufficient quality before any anatomy-dependent analysis proceeds. Poor MRI quality or a left-right orientation error introduced at this stage propagates into every downstream step.

**Instructions:**
1. In the anatomy folder, right-click the MRI file (subjectimage_*.mat) and select **Display > MRI Viewer**.
   - _In Brainstorm:_ `Right-click MRI > Display > MRI Viewer`
2. Three slice views appear: axial (top-down), coronal (front-to-back), and sagittal (side-to-side). Click anywhere on a slice to move the crosshair to that position; the other slices update automatically.
3. Verify orientation: in neurological convention (Brainstorm's default), the left hemisphere appears on the left side of the axial view. If you know which hemisphere should be dominant or which side has a known feature (such as a lesion or asymmetric structure), confirm this now.
   - _Parameter:_ **Display orientation** should be set to `Neurological` — left brain appears on the left, matching the subject's own perspective.
4. To toggle MIP mode: right-click the MRI in the database and select **MIP Anatomy**.
   - _Parameter:_ **MIP Anatomy** is `Off by default` — leave it off for routine anatomy inspection. Turn it on only to highlight hyperintense structures like bone or bright lesions.
5. Hover the cursor over the slices. The status bar displays the cursor position in SCS and MNI coordinates.

**What you should see:** Three orthogonal slice planes displaying the T1 MRI with a white crosshair at the intersection. Gray matter appears as medium intensity, white matter appears brighter, and CSF-filled sulci and ventricles appear dark. The coordinate readout in the status bar updates as you move the cursor.

> **Common mistake:** Confusing neurological and radiological orientation. Brainstorm defaults to neurological convention (left = left), but clinical MRI viewers (PACS systems) often display in radiological convention (left = right). If you compare your Brainstorm display to a clinical report without checking the convention, you may record coordinates that are systematically mirrored. Always identify an asymmetric landmark — for example, the Sylvian fissure is slightly more horizontal on the left in most right-handed individuals — before annotating any coordinates.

> **Verify your work:** Move the crosshair to approximately the center of the brain. You should be able to identify the corpus callosum as a bright band in the sagittal view, the lateral ventricles as dark C-shaped regions in the coronal view, and the basal ganglia as gray matter structures flanking the internal capsule in the axial view.

---

**Connect to Epilepsy Research:** The coronal plane is the standard orientation for assessing hippocampal volume asymmetry and internal architecture — key findings in hippocampal sclerosis (HS), the most common structural cause of drug-resistant mesial temporal lobe epilepsy. T1 MRI can also reveal subtle cortical thickening, gray-white junction blurring, and the transmantle sign associated with focal cortical dysplasia (FCD). These findings require formal neuroradiological interpretation; the Brainstorm viewer is a quality control and research tool, not a clinical diagnostic instrument.

---

### Step 3: MRI in 3D — Orthogonal Slice Display

**What you are doing:** Display the MRI as three interactive orthogonal planes in a shared 3D space, allowing simultaneous inspection of all three orientations.

**Why:** Three-dimensional visualization lets you understand the spatial relationship between brain structures across all three planes at once — a qualitatively different and richer view than sequential 2D slices. This is also the most efficient way to verify that fiducial points and electrode coordinates are anatomically plausible in three dimensions simultaneously.

**Instructions:**
1. Right-click the MRI file in the anatomy folder and select **Display > 3D orthogonal slices**.
   - _In Brainstorm:_ `Right-click MRI > Display > 3D orthogonal slices`
2. A 3D viewer opens with three colored intersecting plane sections through the MRI volume.
3. Rotate the 3D view by clicking and dragging.
4. To move the sagittal (left-right) slice: press **[x]** and scroll, or use the **Resect** panel sliders.
   - _Parameter:_ **Resect panel** starts at the center of the volume — use the sagittal (x), coronal (y), and axial (z) sliders to reposition slices to any brain region of interest.
5. To adjust transparency of the slices: use the **Transparency** slider in the display panel.
   - _Parameter:_ **Transparency** defaults to opaque (0%) — keep it opaque for verifying tissue boundaries; increase to 50–80% only when overlaying surface meshes.

**What you should see:** Three colored rectangular planes intersecting in 3D space, showing the MRI brain interior. You can rotate the entire 3D view and reposition each plane independently. The intersection line of all three planes marks the current crosshair position.

> **Common mistake:** Treating the 3D slice display as a surface rendering of the cortex. The slices display raw MRI voxel intensity values — they do not show the reconstructed cortical surface mesh. You will overlay the surface on the MRI in Step 8, which is where you will see the relationship between the volume and the surface.

> **Verify your work:** Press [x], [y], and [z] sequentially while watching the display. Each key should step the corresponding slice plane, moving the view through the brain in a different direction. The other two slice planes should update their intersection line automatically.

---

**Connect to Epilepsy Research:** The 3D orthogonal display mirrors the view used in neurosurgical neuronavigation systems (such as Brainlab or Medtronic StealthStation) when planning SEEG electrode trajectories. Surgeons plan trajectories that avoid blood vessels, maximize sampling of the hypothesized epileptogenic network, and minimize risk to eloquent cortex — all while reasoning about anatomy in three dimensions simultaneously. Developing fluency with this display mode prepares a researcher to interpret SEEG implantation atlases and trajectory reports.

---

### Step 4: Surface Display and Visualization Controls

**What you are doing:** Display cortical and other surfaces in 3D and explore visualization controls for sulcal shading, display inflation, and edge rendering.

**Why:** Visual inspection of the imported cortical surfaces confirms that FreeSurfer's reconstruction was successful and that the import into Brainstorm preserved the surface geometry correctly. The sulcal depth shading you see here is derived from the same curvature data that FreeSurfer uses to register individual brains to the standard template — seeing it intact means the curvature information was imported correctly.

**Instructions:**
1. Right-click the `Cortex_15002V` surface in the anatomy folder and select **Display**.
   - _In Brainstorm:_ `Right-click surface > Display`
2. A 3D viewer opens with the cortical surface mesh.
3. Locate the **Surface** panel at the side or bottom of the viewer.
4. Ensure the **Sulci** toggle is on (recommended).
   - _Parameter:_ **Sulci** set to `On` — displays sulcal depth with darker coloring in concave regions (sulci) and brighter coloring on convex regions (gyral crowns). This is the standard neuroimaging convention and makes named sulci and gyri immediately identifiable.
5. Leave the **Smooth** (inflation) slider at 0.
   - _Parameter:_ **Smooth** set to `0 (no inflation)` — this is display-only; it does not modify the surface file. Increasing it inflates the surface for visualization by Laplacian smoothing of vertex positions at render time, but makes accurate spatial assessment impossible.
6. The vertex and face counts appear at the bottom of the surface tab. For `Cortex_15002V`, vertex count should be approximately 15,000.

**What you should see:** The cortical surface rendered in 3D with visible sulcal depth shading — darker folds (sulci) and brighter ridges (gyri). You should be able to identify major landmarks such as the central sulcus, Sylvian fissure, and interhemispheric fissure.

> **Common mistake:** Setting the Smooth (inflation) slider above 0 and then using the inflated view for any spatial assessment — for example, judging whether an electrode contact lies on a gyral crown or within a sulcus. The inflation is display-only, but it dramatically compresses the apparent distance between gyral crowns and sulcal depths, making contacts appear to be on gyri when they may actually be in sulci. Always set Smooth to 0 for any quantitative spatial judgment.

> **Verify your work:** With Sulci toggled on, you should clearly see darker regions corresponding to sulcal folds and brighter regions corresponding to gyral crowns. Rotate the surface and identify the central sulcus (a prominent fold separating the frontal and parietal lobes) — it should appear dark, as expected for a sulcus.

---

**Connect to Epilepsy Research:** Cortical surface visualization can reveal gross structural malformations relevant to epilepsy research: unusually shallow sulci (pachygyria), abnormally simplified gyral patterns, or regions of aberrant curvature associated with focal cortical dysplasia. The Destrieux atlas loaded on this surface (accessible from the Atlas dropdown) separately labels sulcal walls and gyral surfaces, which is important for SEEG contact labeling because contacts frequently lie within sulci rather than on gyral crowns. These are research-level observations requiring neuroradiological and clinical confirmation.

---

### Step 5: Get Coordinates

**What you are doing:** Click any point on the cortical surface to retrieve its coordinates simultaneously in the Subject Coordinate System (SCS), MNI standard space, and MRI voxel space.

**Why:** This function is the primary mechanism for recording brain locations in a form that is useful across tools, across subjects, and across publications. SCS coordinates are what Brainstorm uses for forward model geometry; MNI coordinates are what enables comparison of locations across subjects; voxel coordinates link directly back to the MRI for visual verification.

**Instructions:**
1. With a surface open in the 3D viewer, right-click any point on the cortex surface and select **Get coordinates**.
   - _In Brainstorm:_ `Right-click surface > Get coordinates`
2. A yellow cross appears at the clicked location.
3. A small panel displays the coordinates of that point in three systems:
   - **SCS:** in meters, fiducial-based (used internally by Brainstorm for EEG/MEG geometry)
   - **MNI:** in millimeters, standard space (used for cross-subject comparison and atlas lookup)
   - **Voxel:** integer indices into the MRI volume (used for visual verification)
4. To view the corresponding MRI slice at that location: click the **[View/MRI]** button in the coordinates panel. The MRI viewer will open centered on that voxel position.
5. The vertex spacing of the 15,000-vertex surface is approximately 2 mm. For higher precision in SEEG contact localization, consider using the higher-resolution surface for coordinate queries even if the lower-resolution surface is used for the source model.

**What you should see:** A yellow cross on the surface at your clicked location, and a coordinate panel listing SCS, MNI, and voxel values. Clicking **[View/MRI]** opens the MRI viewer with the crosshair positioned at that anatomical location.

> **Common mistake:** Using MRI voxel coordinates to report or compare anatomical locations across subjects. Voxel coordinates are specific to the individual subject's image grid and have no meaning when compared across subjects. In multi-patient SEEG studies, always use MNI coordinates for cross-subject comparison.

> **Verify your work:** Click a location you can identify anatomically — for example, near the central sulcus on the left hemisphere. Then click **[View/MRI]**. The MRI viewer should open with the crosshair positioned in the gray matter of the precentral or postcentral gyrus region. Confirm that the MNI y-coordinate is near 0 (the central sulcus runs approximately at MNI y = 0 in most subjects).

---

**Connect to Epilepsy Research:** This function is directly used in SEEG research to map electrode contact positions to anatomical labels. After co-registering the post-implantation CT to the pre-surgical MRI, a researcher clicks each contact visible in the CT artifacts and records its MNI coordinates. Those coordinates are looked up against the Desikan-Killiany or Destrieux atlas to determine the anatomical structure the contact is recording from. This mapping is the foundation of SEEG-based epileptic network characterization: which atlas region a contact samples determines its role in all subsequent connectivity analyses. Precise localization of contacts within millimeters of each other (hippocampus vs. amygdala vs. parahippocampal gyrus) matters enormously for interpreting ictal onset patterns in mesial temporal lobe epilepsy.

---

### Step 6: Subcortical Regions — Volume Parcellation (ASEG)

**What you are doing:** Display the FreeSurfer ASEG subcortical parcellation as a color-coded overlay on the T1 MRI, with structure names that update as you navigate.

**Why:** Subcortical structures — particularly the hippocampus, amygdala, and thalamus — are central to epilepsy research. Before using them as nodes in connectivity analyses or as source model regions, you must verify that FreeSurfer has correctly identified and labeled them in this individual subject's anatomy.

**Instructions:**
1. In the anatomy folder, locate the ASEG volume (it may be named something like `subjectimage_aseg.mat` or appear as a volume parcellation entry).
2. Right-click the ASEG volume parcellation and select **Anatomical atlas**.
   - _In Brainstorm:_ `Right-click volume parcellation > Anatomical atlas`
3. The MRI viewer opens with the T1 volume in the background and a color-coded parcellation overlay identifying subcortical structures.
4. Move the cursor over the overlay. The structure name appears in the top-right corner of the viewer as you hover over each colored region.
5. Adjust the **Transparency** slider to control how much the overlay occludes the underlying T1.
   - _Parameter:_ **Transparency** defaults to semi-transparent — increase transparency if you want to see the underlying MRI anatomy through the parcellation colors.
6. Navigate through coronal slices to inspect the hippocampi bilaterally. They should appear as curved, seahorse-shaped gray matter structures in the mesial temporal lobe.

**What you should see:** The MRI viewer displays the T1 brain with a colored overlay covering subcortical structures. Different structures are displayed in distinct colors. As you move your cursor, the structure name (e.g., "Left-Hippocampus", "Right-Thalamus-Proper", "Left-Amygdala") updates in real time in the top-right corner.

> **Common mistake:** Relying on ASEG hippocampal boundaries for precise seizure onset zone delineation without visual cross-checking. ASEG is based on probabilistic population atlases with approximately 1–2 mm boundary precision. The hippocampal-amygdala boundary is particularly uncertain in ASEG — a contact labeled "hippocampus" by ASEG may actually be in the amygdala or entorhinal cortex when inspected against the T1 MRI directly. Always cross-check ASEG labels against the underlying MRI, especially for contacts near structural boundaries.

> **Verify your work:** Navigate to the coronal plane. Identify the hippocampus on both sides. In a subject without hippocampal pathology, both hippocampi should appear as symmetric, similarly colored structures. The structure name displayed when hovering should read "Left-Hippocampus" on the left and "Right-Hippocampus" on the right, confirming correct hemispheric labeling.

---

**Connect to Epilepsy Research:** The ASEG atlas labels the structures central to the mesial temporal lobe epilepsy (mTLE) network: hippocampus, amygdala, entorhinal cortex, and parahippocampal gyrus. Hippocampal sclerosis — the most common cause of drug-resistant focal epilepsy in adults — produces volume loss and signal change in the hippocampus that FreeSurfer's ASEG segmentation can partially quantify. Research suggests approximately 60–70% of patients with unilateral hippocampal sclerosis who undergo temporal lobe surgery achieve seizure freedom at one to two years (Wiebe et al., NEJM 2001 — cited as research context; individual outcomes vary and require full multidisciplinary clinical evaluation). The ASEG parcellation also enables inclusion of thalamic and basal ganglia nodes in connectivity analyses — increasingly important as research reveals the role of thalamocortical networks in seizure propagation and generalization.

---

### Step 7: Subcortical Regions — Surface Tesselation

**What you are doing:** Display the hippocampus, amygdala, thalamus, and other subcortical structures as 3D surface meshes derived from the ASEG parcellation.

**Why:** Three-dimensional surface representations of subcortical structures make spatial relationships immediately interpretable in ways that labeled MRI slices cannot. When SEEG electrode trajectories are overlaid on these 3D meshes, you can instantly see whether a contact is inside or outside a target structure — resolving ambiguities that exist in the ASEG volume labeling near structural boundaries.

**Instructions:**
1. In the anatomy folder, locate the subcortical surface file (it typically contains labels for approximately 17 structures: 8 bilateral pairs plus the brainstem).
2. Right-click the subcortical surface file and select **Display**.
   - _In Brainstorm:_ `Right-click surface > Display`
3. The 3D viewer opens with all subcortical structures rendered simultaneously as colored meshes.
4. At the bottom of the Surface tab, click the **[Struct]** button to activate the Structures atlas. This allows you to isolate individual structures.
5. Click a specific structure label (for example, "Left Hippocampus") to display that structure alone. Click again to toggle others on or off.
6. Rotate and inspect the 3D mesh of the hippocampus. Note its curved, elongated shape running from the hippocampal head (anteriorly) through the body to the tail (posteriorly).

**What you should see:** Multiple colored 3D surface meshes representing subcortical brain structures. Clicking **[Struct]** and selecting individual structure names isolates specific structures. The hippocampus should appear as a curved, three-dimensional structure in the mesial temporal lobe.

> **Common mistake:** Attempting to use the subcortical surface meshes for precise volumetric measurements such as hippocampal atrophy quantification. The meshes are produced by tessellation of ASEG voxel labels and introduce additional discretization error beyond the original 1 mm ASEG grid. For volumetric measurements of hippocampal atrophy in research, use FreeSurfer's volume-based statistics (asegstats2table) rather than surface-derived volumes. These meshes are best used for 3D visualization and as source model substrates, not for morphometry.

> **Verify your work:** With the Structures atlas active, isolate the left hippocampus and the right hippocampus separately. Both should appear as similarly shaped curved structures; gross asymmetry in shape or size may reflect pathology or a segmentation error and should be noted for further investigation.

---

**Connect to Epilepsy Research:** For SEEG researchers studying mesial temporal lobe epilepsy, the hippocampus and amygdala surface meshes are the most important outputs of this step. Overlaying SEEG electrode trajectories on these 3D meshes reveals which contacts lie inside versus outside each structure, resolving ambiguities that exist in 2D slice review. The three-dimensional curvature of the hippocampus — visible in this step — is relevant when interpreting why contacts at the hippocampal head, body, and tail show qualitatively different interictal spike morphologies. Thalamic surface meshes are increasingly relevant as research investigates thalamocortical networks in seizure propagation and as SEEG implantations increasingly target thalamic nuclei (particularly the centromedian nucleus, pulvinar, and anterior nucleus). Note: research context only.

---

### Step 8: MRI/Surface Registration Check

**What you are doing:** Verify that the cortical surface mesh is correctly aligned with the T1 MRI by computing and displaying a surface-to-MRI interpolation overlay.

**Why:** This is the single most important quality control step in Tutorial 3. Every downstream analysis — head model computation, source estimation, SEEG contact atlas labeling, connectivity analysis — depends on the cortical surface being correctly aligned to the MRI. A 3 mm misalignment can displace source estimates onto the wrong gyrus, assign contacts to the wrong atlas region, and corrupt all subsequent connectivity analysis. This check must be performed and must pass before proceeding.

**Instructions:**
1. Right-click the `Cortex_15002V` surface in the anatomy folder and select **MRI Registration > Check MRI/surface registration**.
   - _In Brainstorm:_ `Right-click surface > MRI Registration > Check MRI/surface registration`
2. Brainstorm computes the `tess2mri_interp` sparse interpolation matrix — a one-time computation that projects the surface vertices back onto the MRI volume as yellow lines. This may take a moment.
3. The MRI viewer opens with the T1 displayed in all three slice planes and the cortical surface projected as yellow lines overlaid on the MRI.
4. Scroll systematically through all three slice planes (axial, coronal, sagittal). The yellow lines should closely follow the gray matter/CSF boundary (the outer edge of cortical gray matter) throughout the entire brain.
5. Look for:
   - **Systematic offset**: surface lines consistently displaced from the tissue boundary everywhere — this indicates a global registration error, likely from incorrect fiducial placement in Tutorial 2.
   - **Regional offset**: surface fits well in most of the brain but deviates in temporal poles or inferior frontal regions — this may reflect a FreeSurfer skull-stripping issue in those areas.
   - **Mirror flip**: the surface appears on the wrong hemisphere — this is a catastrophic error requiring correction before proceeding.
6. The `tess2mri_interp` result is cached in the surface `.mat` file. If you modify the MRI or re-import surfaces, delete the cache and rerun this check.

**What you should see:** Yellow lines closely following the outer boundary of cortical gray matter (the gray/CSF boundary visible in the T1) in all three slice planes throughout the entire brain volume. Deviations should be small — ideally within approximately 1–2 mm.

> **Common mistake:** There are two common errors at this step. First: inspecting only the default center-of-volume position rather than scrolling through multiple slices in all three planes. A surface that appears well-aligned at the center may have significant offsets in the inferior temporal lobe or orbitofrontal cortex, which FreeSurfer sometimes reconstructs imperfectly. Always scroll systematically through the full brain. Second: not recognizing that the registration result is cached. After making any change to fiducial positions or re-importing surfaces, Brainstorm will silently reuse the previous cached interpolation matrix unless you explicitly delete it and rerun the check.

> **Verify your work:** Navigate to the coronal plane and scroll through the hippocampal region (approximately the posterior third of the brain in coronal slices). The yellow surface lines should follow the cortical gray matter ribbon consistently. Then check the inferior temporal and orbitofrontal regions, which are the most common locations for FreeSurfer registration problems. If the yellow lines are within approximately 1–2 mm of the visible gray matter boundary throughout, the registration check passes.

---

**Connect to Epilepsy Research:** Registration accuracy is especially critical in epilepsy source imaging because the presumed seizure onset zone is often small — focal cortical dysplasia patches can be as small as 1–2 cm² of cortical area. A 3–5 mm registration error can displace a source estimate from the actual lesion cortex onto an adjacent normal-appearing gyrus, producing a false negative result in MRI-guided source analysis. This is one of the reasons why high-quality T1 MRI (1 mm isotropic, 3T, with B1 correction) is important as the anatomical reference for epilepsy presurgical evaluation research. In MRI-negative epilepsy — where approximately 30–40% of candidates have no visible lesion — the anatomical accuracy of the source model is especially consequential, as there is no visible lesion to serve as a visual anchor for detecting registration errors.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:
- [ ] A selected default cortex surface (`Cortex_15002V`) displayed in green in the database explorer
- [ ] Successful viewing of the T1 MRI in both 2D (MRI Viewer) and 3D (orthogonal slices)
- [ ] Successful display of the cortical surface with sulcal depth shading visible
- [ ] Coordinates retrieved from at least one surface location showing SCS, MNI, and voxel values
- [ ] ASEG subcortical parcellation displayed as an overlay on the T1 MRI, with structure names visible
- [ ] Subcortical structures displayed as 3D surface meshes with individual structures isolatable via the Structures atlas
- [ ] MRI/surface registration check completed with yellow surface lines closely following the gray matter boundary throughout the brain

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy) and compare step-by-step. The most common global issue is that the anatomy folder is empty or incomplete because the FreeSurfer import in Tutorial 2 was not completed successfully — verify that Tutorial 2 produced both surface files and an MRI file in your subject's anatomy folder before repeating these steps.

---

## How This Connects to Epilepsy Research

The anatomical pipeline built in this tutorial sits at the boundary between the non-invasive (Phase I) and invasive (Phase II) phases of pre-surgical epilepsy evaluation research. The cortical surface configured here is the spatial substrate for scalp EEG source localization of interictal discharges and ictal onset patterns — analyses used in research to non-invasively estimate the seizure onset zone before any electrode implantation. The ASEG parcellation and subcortical surface meshes established in Steps 6 and 7 define the anatomical targets for SEEG electrode implantation and, after implantation, provide the atlas labels that transform electrode contact coordinates into interpretable anatomical descriptions. The coordinate systems verified throughout — SCS for forward model geometry, MNI for cross-subject comparison — are the language in which SEEG-based epileptic network research is conducted: seizure onset zone hubs, propagation pathways, and connectivity asymmetries between epileptogenic and contralateral hemispheres are all described and compared in MNI space. The MRI/surface registration check in Step 8 is the quality gate that determines whether all of these analyses are spatially trustworthy. A researcher who has completed this tutorial has built the anatomical foundation that every subsequent analysis in the Brainstorm pipeline will stand on.

All references to seizure localization, surgical planning, and clinical outcomes above are strictly research and educational context. Epilepsy diagnosis and treatment decisions require full multidisciplinary clinical evaluation.

## What Comes Next

Tutorial 4 — **Channel File** builds on the anatomy folder you configured here by defining the positions of EEG or SEEG electrode sensors and coregistering them to the subject coordinate system (SCS) established in this tutorial. The cortical surface you set as default in Step 1 will be the reference surface for that coregistration.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 3 — ExploreAnatomy](https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy)_
