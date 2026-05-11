# Tutorial 23: Scouts — Practical Guide

> **Difficulty level:** Intermediate
> **Estimated time:** 60–90 minutes
> **Prerequisites:** Tutorial 22 (Source Estimation), Tutorial 3 (Explore Anatomy), Tutorial 2 (Import Anatomy)
> **Source:** [Brainstorm Tutorial 23: Scouts](https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts)
> **Medical note:** This guide is for research and education only. Not medical advice.

---

## What You Will Accomplish

By the end of this tutorial you will have defined a set of named regions of interest (scouts)
on the cortical surface in Brainstorm, extracted aggregate time series from source maps for
each region, compared those time series across experimental conditions, and organized your
scouts into an atlas. You will also understand how to import standard anatomical parcellations
(FreeSurfer Desikan-Killiany and Destrieux) as ready-made scout collections. When the tutorial
is complete, four anatomically placed scouts — left primary auditory cortex (A1L), right
primary auditory cortex (A1R), left inferior frontal gyrus (IFGL), and left motor cortex
(M1L) — will exist in your subject's surface file, each with a named label, a seed vertex,
a region code, and an assigned aggregation function.

## Why This Matters

Source estimation produces activity estimates at approximately 15,000 cortical vertices
simultaneously. That dimensionality is computationally intractable and statistically
uninterpretable for network analysis or statistical comparisons. Scouts solve this by
collapsing each anatomically defined region of interest into a single representative time
series. Every subsequent analysis — connectivity measures, time-frequency decomposition,
statistical contrasts — operates on scout time series rather than raw vertex signals. The
way you define, size, and aggregate scouts therefore directly determines the quality of
everything that comes after. In epilepsy research, scouts are the nodes of the seizure
network: where you place them, how large you make them, and which aggregation function you
use will determine whether a seizure onset zone appears connected to or isolated from the
surrounding cortex.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 22: Source Estimation — you must have source maps loaded in the 3D viewer
- [ ] Tutorial 3: Explore Anatomy — familiarity with navigating the 3D cortical surface
- [ ] Tutorial 2: Import Anatomy — FreeSurfer reconstruction and parcellations in the database

**Key Terms** _(defined here so you do not need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Scout | A named region of interest on the cortical surface, defined as a set of mesh vertices. Brainstorm uses scouts to extract a single time series from a multi-vertex source map. |
| Atlas | A named collection of scouts stored inside the cortical surface file. An atlas can be user-defined or imported from a standard parcellation such as FreeSurfer Desikan-Killiany. |
| Scout function | The mathematical operation that combines all vertex time series inside a scout into one time series. Options include Mean, PCA, Max, Power, RMS, and All. |
| Seed vertex | The single most representative vertex of a scout — the starting point for scout growth and the coordinate label of the region. |
| Sign flip | An automatic correction applied before averaging that inverts the signal at scout vertices whose surface normals point in the opposite direction from the rest of the scout. Without it, opposing-polarity vertices cancel each other out and the true signal amplitude is lost. |
| Geodesic distance | The shortest path between two surface vertices measured along the cortical mesh, not through empty space. Scout growth uses this metric so that new vertices follow the cortical sheet rather than jumping across sulci. |
| Region code | Brainstorm's hierarchical label for a scout location, written as HLxxx: hemisphere (L/R/U), lobe (F/PF/C/P/T/O/L/U), and optional sub-region. |
| A1L / A1R | Left and right primary auditory cortex scouts, located in Heschl's gyrus — the region activated at about 90 ms after a sound. |
| IFGL | Left inferior frontal gyrus scout (Brodmann area 44/45), activated around 130 ms in response to unexpected auditory events. |
| Mismatch negativity (MMN) | A brain response (~150-250 ms after a sound) that appears when the auditory system detects a deviant stimulus — visible in the IFGL and A1 scouts in the deviant but not the standard condition. |
| PCA scout function | Aggregation using the first principal component of the vertex time series, capturing the dominant shared mode of activity within the scout. Preferred when sign consistency across vertices is uncertain. |
| Desikan-Killiany atlas | A standard FreeSurfer parcellation dividing each hemisphere into 34 named gyral regions (68 total). The most commonly used atlas for group epilepsy connectivity studies. |
| Destrieux atlas | A finer FreeSurfer parcellation dividing each hemisphere into 74 regions (148 total), naming both gyri and sulci separately. Useful for localizing sulcal lesions such as focal cortical dysplasia. |

---

## Step-by-Step Instructions

### Step 1: Open a Source Map with the Scout Panel Active

**What you are doing:** Loading a source file in the 3D viewer and activating the Scout tab
so you can begin placing regions of interest.

**Why:** Scouts are always defined in the context of a specific surface file. You must have
a source map open and visible so you can see cortical activation when you choose where to
place each scout seed.

**Instructions:**
1. In the Brainstorm database panel, locate the averaged source file from Tutorial 22 (standard
   condition). Right-click it and choose **Display on cortex**.
2. A 3D viewer opens showing the source map on the cortical surface.
3. In the 3D viewer toolbar, click the **Scout** tab. This activates the Scout panel on the
   right side of the viewer.
4. Adjust the cortical surface smoothing to approximately **70%** using the smoothing slider —
   this makes sulcal anatomy more visible for seed placement.
   - _In Brainstorm:_ Surface smoothing slider in the 3D viewer display options.
5. Navigate to a time point with visible activation (e.g., 90 ms for the auditory N100) using
   the time slider below the 3D viewer.

**What you should see:** The 3D cortical surface is displayed with a color-coded source
amplitude map. The Scout tab is visible in the side panel with an empty list of scouts.

> **Common mistake:** Forgetting to switch to the Scout tab before clicking on the surface.
> Clicking the surface without the Scout tab active will not create a scout — it will only
> rotate or zoom the view. Always confirm the Scout tab is selected before placing a seed.

> **Verify your work:** The Scout tab should be highlighted and the panel on the right should
> show an empty scouts list (or previously existing scouts if any). The surface should display
> a colored activation map, not a flat gray surface.

---

### Step 2: Create Your First Scout

**What you are doing:** Clicking on the 3D cortical surface to place a seed vertex, then
growing the scout to approximately 20 vertices.

**Why:** The seed vertex defines the location of your region of interest. Growing from that
seed to 20 vertices creates a small patch of cortex large enough to contain meaningful signal
but small enough to remain spatially specific to one functional area.

**Instructions:**
1. In the Scout panel, click the **large cross (+) button** in the first toolbar position —
   this activates the seed-placement mode.
   - _In Brainstorm:_ `Scout tab > First toolbar button (big cross)`
2. Click on the cortical surface at a location of interest. Brainstorm selects the mesh vertex
   closest to your click in 3D space and marks it as the seed.
3. To grow the scout, click the **[>>] Grow scout in all directions** button repeatedly until
   the scout reaches approximately 20 vertices. The current vertex count is shown in the Scout
   panel.
   - _Parameter:_ Target size **20 vertices** — this is the recommended starting size for
     regional analysis.
   - Alternatively, use **[>] Add closest vertex** to add one vertex at a time.
4. To shrink the scout back if it grew too large, use **[<<] Shrink** or **[<] Remove furthest
   vertex**.
5. Note the scout label that Brainstorm assigns automatically. You can rename it from the
   Scout menu: `Scout tab > Scout menu > Rename`.

**What you should see:** A colored patch (matching the scout's assigned color) appears on the
cortical surface surrounding the seed vertex. The Scout panel lists the new scout with its
label, seed vertex index, and vertex count.

> **Common mistake:** Placing the seed at the brightest spot on the source map without
> considering anatomy. The brightest spot reflects both true activation and the smooth spread
> of minimum-norm estimation — the actual generator may be displaced from the peak. Always
> cross-reference the source map peak with the underlying anatomy using the inflated surface
> or atlas labels before committing to a seed location.

> **Verify your work:** In the Scout panel, the new scout entry shows a vertex count of
> approximately 20. The scout patch is visible on the 3D surface as a distinct colored region.
> If you click the scout's label in the panel, the 3D view should center on the scout location.

---

### Step 3: Select and Apply the Scout Aggregation Function

**What you are doing:** Choosing how Brainstorm will combine the time series of all 20 vertices
inside the scout into a single time series for downstream analysis.

**Why:** Each vertex in the scout has its own time series. You need one representative number
per time point for the region. The aggregation function you choose determines whether signal
components add together constructively or partially cancel — which has major consequences for
spike amplitude in epilepsy analysis and for phase-sensitive connectivity measures.

**Instructions:**
1. In the Scout panel, right-click your scout and choose **Set function**.
   - _In Brainstorm:_ `Scout tab > Scout menu > Set function`
2. Choose the appropriate function:
   - _Parameter:_ **Mean** — appropriate when all vertices in the scout have consistent
     orientation (same side of a gyrus). Requires sign flip correction (Step 5) for scouts
     spanning sulci.
   - _Parameter:_ **PCA** — recommended for connectivity analysis. Finds the dominant shared
     mode across all vertices, making it more robust to sign inconsistencies and heterogeneous
     amplitudes.
   - _Parameter:_ **Power** — appropriate for measuring signal energy (always positive);
     suitable for amplitude-envelope connectivity (AEC) but incompatible with phase-based
     measures.
   - _Parameter:_ **RMS** — square root of mean squared signal; similar to Power but in
     original amplitude units. Phase information is lost.
   - _Parameter:_ **All** — returns every vertex time series individually. Do not use this
     as input to scalar connectivity measures.
3. Note the compatibility of each function with connectivity estimators:
   - Coherence, PLV, Granger causality: use **Mean** (after sign flip) or **PCA**
   - Amplitude envelope correlation (AEC): any function including Power and RMS
   - Phase-based measures (PLV, PLI, wPLI): **never** use Power, RMS, or All

**What you should see:** The scout panel shows the updated function name next to your scout's
label. When you click the scout's time series display button, the extracted time series
reflects the chosen aggregation method.

> **Common mistake:** The function you set interactively in the Scout panel is **not**
> automatically used when you run batch processes from the Process tab. Pipeline processes
> have their own "Scout function" parameter that must be set independently. If you set PCA
> here but forget to set it in the pipeline, the batch computation will silently use Mean
> instead. Always check the Scout function parameter inside any pipeline configuration window.

> **Verify your work:** Right-click the scout and confirm the function name displayed matches
> what you selected. Then click the time series display button in the Scout panel — a waveform
> plot should appear showing one time series for the scout, not a multi-line display of all
> vertices.

---

### Step 4: Display Scout Time Series and Compare Conditions

**What you are doing:** Extracting the scout time series from two source files (standard and
deviant conditions) and displaying them overlaid so you can see condition differences.

**Why:** Visual comparison of regional time series across conditions is the first qualitative
check of whether your scouts are capturing meaningful signal. In this tutorial you are looking
for the mismatch negativity — a stronger IFGL response to deviant stimuli than to standard
stimuli — which validates that your IFGL scout is placed in the correct location.

**Instructions:**
1. From the Brainstorm database, load both the standard and deviant averaged source files into
   the same 3D viewer (right-click each file and choose **Display on cortex**).
2. In the Scout panel, select your scout.
3. Click the **Display scouts time series** button in the Scout panel toolbar.
   - _In Brainstorm:_ `Scout tab > Display scouts time series button`
4. A time series window opens. To overlay both conditions:
   - _Parameter:_ **Overlay: Files** — overlays the same scout's time series from all loaded
     source files (one line per condition). Use this to compare standard vs. deviant.
   - _Parameter:_ **Overlay: Scouts** — overlays different scouts from the same source file.
     Use this to compare regions within one condition.
5. Enable **Uniform amplitude scale** if it is not already checked — this forces the same
   Y-axis range across all displayed panels, making amplitude comparisons valid.
6. Examine the time series: at approximately 130 ms, the deviant condition should show a larger
   IFGL response than the standard condition. This is the MMN.

**What you should see:** A time series plot window appears showing one waveform per loaded
source file. The deviant condition trace should show a larger peak around 130 ms than the
standard condition trace at the IFGL scout location. With Uniform amplitude scale enabled,
the Y-axis is the same for all displayed scouts or files.

> **Common mistake:** Comparing Z-score (dSPM) amplitudes between conditions that have
> different numbers of averaged trials and concluding that one condition has genuinely larger
> neural responses. dSPM Z-scores scale with the square root of the number of trials —
> the standard condition, averaged from more trials, will always show higher Z-score values
> than the deviant condition even if the true neural amplitude is identical. This is a known
> property of dSPM, not a biological difference. For amplitude comparisons across conditions
> with different trial counts, use absolute source metrics (MNE in amperes) rather than
> normalized Z-scores.

> **Verify your work:** The time series window shows distinct waveforms for the standard and
> deviant conditions. Enabling Uniform amplitude scale changes the Y-axis range uniformly
> across all panels. At the IFGL scout location and the 130 ms time point, the deviant
> condition line should peak higher than the standard condition line.

---

### Step 5: Define Multiple Anatomical Scouts

**What you are doing:** Creating four named scouts representing distinct brain regions — A1L,
A1R, IFGL, and M1L — by navigating to activation peaks at key time points and placing seeds
in each region.

**Why:** A single scout gives you one node. Multiple scouts give you a network. Tracking
simultaneous activity across A1L, A1R, IFGL, and M1L lets you characterize the temporal
sequence of auditory processing: primary auditory cortex activates first (~90 ms), frontal
cortex follows (~130 ms), and motor cortex activates last (~440 ms). This sequence is the
foundation of network-level analysis and is directly analogous to mapping seizure propagation
routes in epilepsy research.

**Instructions:**

**Scout A1L (Left Primary Auditory Cortex):**
1. Navigate to **90 ms** in the standard condition source map.
2. Locate the activation peak on the left superior temporal plane (Heschl's gyrus — a small
   transverse gyrus on the upper surface of the temporal lobe, visible on the inflated or
   superior view).
3. Place a seed and grow to **20 vertices** using a **50% amplitude threshold** for constrained
   growth.
   - _Parameter:_ Amplitude threshold **50%** — only vertices whose amplitude exceeds 50% of
     the maximum are added during growth.
4. Label it **A1L** and set the region code to left temporal using the Scout menu.

**Scout A1R (Right Primary Auditory Cortex):**
1. Switch to the deviant condition source map (or check the deviant at 90 ms).
2. Locate the symmetric activation on the right superior temporal plane.
3. Place a seed, grow to **20 vertices** with **50% amplitude threshold**, label it **A1R**.

**Scout IFGL (Left Inferior Frontal Gyrus):**
1. Navigate to **130 ms** in the deviant condition source map.
2. Locate the activation in the left inferior frontal region (pars opercularis, Brodmann
   area 44 — the posterior portion of the inferior frontal gyrus, just anterior to the
   precentral gyrus).
3. Place a seed, grow to **20 vertices** with a **30% amplitude threshold**.
   - _Parameter:_ Amplitude threshold **30%** — IFGL activation is weaker and more diffuse
     than A1, so a lower threshold is needed to reach the target size.
4. Label it **IFGL** and set the region code to left frontal.

**Scout M1L (Left Primary Motor Cortex):**
1. Navigate to **440 ms** in the deviant condition source map.
2. Locate the activation on the left precentral gyrus (the ridge just anterior to the
   central sulcus; the hand area appears as an omega- or epsilon-shaped fold).
3. Place a seed, grow to **20 vertices** with a **25% amplitude threshold**.
   - _Parameter:_ Amplitude threshold **25%** — motor cortex activation at 440 ms is the
     weakest of the four targets, requiring the most permissive threshold.
4. Label it **M1L** and set the region code to left central.

**What you should see:** Four named scouts appear in the Scout panel list: A1L, A1R, IFGL,
and M1L. Each is shown as a distinct colored patch on the 3D surface. Selecting all four and
clicking Display scouts time series shows four waveforms with the expected peak-latency
ordering: A1 responses at ~90 ms, IFGL at ~130 ms, M1L at ~440 ms.

> **Common mistake:** Using different scout sizes for different regions without a principled
> reason. A 20-vertex scout on the small Heschl's gyrus covers a larger fraction of that
> region than 20 vertices on the large precentral gyrus, giving the scouts unequal spatial
> specificity. For group studies or statistical comparisons across scouts, use atlas-defined
> parcellations instead of manually sized scouts, or use area-normalized sizes. Also: using
> very different amplitude thresholds (50% for A1 vs. 25% for M1) creates scouts with
> heterogeneous spatial precision — document your threshold choices explicitly in any
> publication.

> **Verify your work:** All four scouts are visible simultaneously in the Scout panel. Select
> all four, click Display scouts time series with Overlay: Scouts enabled, and confirm that
> peak latencies follow the expected order: A1 (90 ms) before IFGL (130 ms) before M1L
> (440 ms). If any scout shows no activation at its expected time point, the seed was likely
> placed in the wrong anatomical location.

---

### Step 6: Handle Sign Flip for Scouts Spanning Sulci

**What you are doing:** Understanding and verifying the automatic sign-flip correction that
Brainstorm applies when aggregating scout vertices whose surface normals point in opposite
directions.

**Why:** The cortex folds into gyri and sulci. In a constrained source model, every vertex's
dipole is oriented perpendicular to the local cortical surface (outward normal). Two vertices
on opposite walls of a sulcus have normals that point toward each other — they are antiparallel.
If you average their source values without correction, positive amplitude on one wall cancels
negative amplitude on the other, and the true signal disappears. Sign flip detects this
situation and inverts the polarity of the antiparallel vertices before averaging, so their
contributions add rather than subtract.

**Instructions:**
1. Sign flip is applied automatically by Brainstorm when you use the Mean or PCA scout
   function. You do not need to enable it manually.
2. To see how many vertices were flipped in a scout, examine the Matlab console output
   when the scout time series is displayed. Brainstorm logs a message reporting the number
   of flipped sources.
3. If more than approximately 30% of a scout's vertices were flipped, that scout spans
   complex sulcal geometry. The single dominant orientation assumption may be unreliable.
   Consider one of the following:
   - Split the scout into sub-scouts: one covering the gyral crown (one sulcal wall) and
     one covering the opposing wall.
   - Switch from Mean to PCA, which is more robust to mixed orientations.
4. For scouts targeting known sulcal regions (IFGL in the inferior frontal sulcus, M1L
   spanning the central sulcus), expect a moderate number of flipped vertices.

**What you should see:** When you display the scout time series, the Brainstorm console
prints a log message indicating how many source values were sign-flipped. A scout confined
to a single gyral crown should show few or no flips. A scout spanning a sulcus will show
more.

> **Common mistake:** Placing large scouts over regions with complex folding — such as the
> insula, orbitofrontal cortex, or cingulate gyrus — without inspecting the flip count.
> If a high fraction of vertices was flipped, the averaged signal may be a mixture of signals
> from anatomically distinct sub-regions pointing in different directions, and the sign-flip
> heuristic will not fully resolve the cancellation. This is particularly important in
> epilepsy analysis of cortical dysplasia, where abnormal sulcation makes the orientation
> landscape especially irregular.

> **Verify your work:** After displaying any scout's time series, check the Brainstorm console
> output for the sign-flip log message. Confirm the flip count is reasonable for the scout's
> location. If you are analyzing a scout you expect to sit on a single gyral surface (such as
> A1L on Heschl's gyrus), a flip count above 5-6 of 20 vertices is a warning that the seed
> may have drifted into sulcal tissue.

---

### Step 7: Manage Atlases and Scout Collections

**What you are doing:** Organizing your scouts into named atlases, and importing standard
FreeSurfer parcellations (Desikan-Killiany, Destrieux) as ready-made atlas collections.

**Why:** Individual manually placed scouts are useful for targeted analysis but are not
reproducible across analysts or comparable across subjects. Standard atlases solve this by
providing a fixed, named set of regions based on anatomical criteria — the same 34 parcels
per hemisphere appear in every subject who has been processed through FreeSurfer. For
group-level epilepsy connectivity studies comparing patients to controls or predicting
surgical outcomes (research context), atlas-based scouts are the required methodology.

**Instructions:**

**Creating a new atlas:**
1. In the Scout panel, open the Atlas menu and choose **New atlas > Empty atlas**.
   - _In Brainstorm:_ `Scout tab > Atlas menu > New atlas > Empty atlas`
2. Name the atlas something descriptive (e.g., "AuditoryMotorNetwork"). Avoid the reserved
   names: **User scouts**, **Structures**, and **Source model** — these have special internal
   meanings in Brainstorm and must not be overwritten.
3. Move your manually defined scouts (A1L, A1R, IFGL, M1L) into this new atlas using
   the Scout menu options.

**Importing a FreeSurfer parcellation as an atlas:**
1. In the Scout panel, open the Atlas menu and choose **From subject anatomy**.
   - _In Brainstorm:_ `Scout tab > Atlas menu > From subject anatomy`
2. Brainstorm reads the FreeSurfer annotation files from the subject's anatomy folder
   and imports the Desikan-Killiany (34 parcels per hemisphere) and Destrieux
   (74 parcels per hemisphere) parcellations as separate atlas entries.
3. After import, select the Desikan-Killiany atlas from the Atlas dropdown and examine the
   scout patches on the 3D surface. Verify that the "transversetemporal" parcel corresponds
   to Heschl's gyrus on both hemispheres.

**Saving atlas modifications:**
1. After any atlas or scout edits, choose **Save modifications** from the Atlas menu.
   - _In Brainstorm:_ `Scout tab > Atlas menu > Save modifications`
   - Brainstorm stores scouts and atlases inside the cortical surface .mat file. Unsaved
     changes are lost when you close the viewer.

**Projecting a scout to the contralateral hemisphere:**
1. Select a scout on one hemisphere.
2. From the Scout menu, choose **Project to: Contralateral hemisphere**.
   - _In Brainstorm:_ `Scout tab > Scout menu > Project to: Contralateral hemisphere`
   - This creates a mirrored scout on the opposite hemisphere using bilateral cortical
     symmetry as an approximation.

**What you should see:** The Atlas dropdown in the Scout panel shows your new named atlas
alongside the imported Desikan-Killiany and Destrieux atlases. Switching between atlases
changes which set of colored scout patches is displayed on the 3D surface. The Desikan-
Killiany atlas should show approximately 68 distinct colored regions covering the entire
cortex.

> **Common mistake:** Using non-unique scout labels within an atlas (e.g., two scouts both
> named "Frontal") causes display and extraction errors in batch processing. Every scout
> label within a single atlas must be unique. Also, forgetting to click Save modifications
> after editing scouts discards all changes when the viewer is closed — Brainstorm does not
> autosave scout edits.

> **Verify your work:** Close and reopen the source file in the 3D viewer. Switch to the
> Scout tab and confirm that your named atlas and all four scouts (A1L, A1R, IFGL, M1L)
> are still present. If they have disappeared, the Save modifications step was missed and
> the work must be repeated.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:
- [ ] At least one manually defined scout on the cortical surface with approximately 20 vertices
- [ ] A scout aggregation function assigned (Mean or PCA recommended)
- [ ] Four named anatomical scouts: A1L (90 ms, left auditory), A1R (90 ms, right auditory),
      IFGL (130 ms, left frontal), M1L (440 ms, left motor)
- [ ] A time series comparison plot showing the MMN effect — larger IFGL response in the
      deviant than standard condition at approximately 130 ms
- [ ] A sign-flip log entry in the console confirming how many vertices were corrected for
      each scout
- [ ] A named atlas containing your four scouts, saved in the surface .mat file
- [ ] The Desikan-Killiany (and optionally Destrieux) atlas imported from FreeSurfer and
      visible as a separate atlas in the Scout panel dropdown

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts)
and compare step-by-step. The most common global issue is forgetting to click **Save
modifications** in the Atlas menu after defining scouts — always save before closing the
viewer.

---

## How This Connects to Epilepsy Research

Scouts are the operational definition of "brain network nodes" in epilepsy research. When a
multidisciplinary team plans an SEEG implantation, they identify anatomical target regions —
the suspected seizure onset zone, early propagation areas, and reference structures assumed to
be non-epileptogenic. In source imaging research using scalp EEG or MEG, scouts serve exactly
this function: they instantiate the researcher's anatomical hypothesis about which regions
constitute the epileptic network. The A1L, IFGL, and M1L scouts defined in this tutorial
correspond to the auditory-frontal-motor network that is disrupted in some temporal lobe
epilepsies. In a research application, analogous scouts would be placed at the hippocampus,
parahippocampal cortex, insula, and orbitofrontal cortex to characterize the canonical mesial
temporal propagation network. The sign-flip mechanism is especially important in epilepsy
because focal cortical dysplasia — one of the most common causes of drug-resistant focal
epilepsy — preferentially involves sulcal fundus cortex (bottom-of-sulcus dysplasia). Any
scout targeting a suspected dysplastic zone will span opposing sulcal walls where sign
cancellation is otherwise guaranteed. Atlas-based scouts using the Desikan-Killiany or
Destrieux parcellations provide the standardized, reproducible node definitions required for
group-level studies comparing epilepsy patients to controls or investigating network predictors
of surgical outcome — all of which are research applications that have not yet been validated
for individual clinical decision-making.

**Research and education only. Identification of seizure onset zones, presurgical evaluation,
and surgical outcome prediction require comprehensive clinical assessment by qualified
epilepsy teams. No output of scout-based source imaging analysis constitutes medical advice
or can replace invasive presurgical evaluation.**

## What Comes Next

Tutorial 24 — **Time-Frequency Analysis** — builds on the scout time series you created here
by computing spectral power and phase information within each region across time. The scout
time series extracted in this tutorial become the input signals for frequency-band-specific
connectivity measures that characterize how different brain regions communicate at different
oscillatory frequencies.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 23: Scouts](https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts)_
