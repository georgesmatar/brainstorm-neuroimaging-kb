# Tutorial 23 — Scouts

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
**Medical Disclaimer:** This content is for research and education only. No output constitutes medical advice.
**Extraction Quality:** partial

## Steps

### Step 1: Create a scout on the cortical surface
- **What:** Place initial seed vertex on 3D cortical surface and grow into a region of interest by adding neighboring vertices.
- **Why:** Scouts reduce dimensionality from ~15,000 vertices to meaningful ROIs for tractable time series extraction.
- **Key Parameters:** Target size: 20 vertices; Growth mode: Non-constrained or Constrained (above threshold).
- **Mathematical Basis:** Scout growth iteratively adds the vertex with minimum geodesic distance to existing scout members.
- **Common Mistakes:** Placing seed at noise peak; growing scouts too large blurs regional specificity.
- **Clinical Relevance:** Scouts define epileptic network nodes — auditory cortex, frontal gyrus, motor cortex correspond to networks disrupted in some epilepsies.
- **Limitations:** Scout boundaries are user-defined and subjective; atlases provide more reproducible ROIs for group studies.

### Step 2: Select and apply scout function
- **What:** Apply one of eight aggregation functions to combine multi-vertex source signals into a single time series.
- **Why:** Multiple vertices have correlated but not identical signals; aggregation reduces dimensionality preserving dominant pattern.
- **Key Parameters:** Function: Mean | PCA | FastPCA | Mean(norm) | Max | Power | RMS | All.
- **Mathematical Basis:** Mean: `mean(signals)`; PCA: first eigenvector of signals' covariance matrix; Power: `mean(signal^2)`; RMS: `sqrt(mean(signal^2))`.
- **Common Mistakes:** Selecting 'All' returns all vertex time series — unsuitable for scalar connectivity; function in Scout tab is ignored when running process pipelines.
- **Clinical Relevance:** PCA-based extraction captures dominant mode of activity in epileptic foci, avoiding cancellation from sign inconsistency.

### Step 3: Display scout time series and compare conditions
- **What:** Extract and plot scout aggregate time series from one or multiple conditions.
- **Why:** Visual comparison reveals temporal dynamics of regional activity and differences between experimental states.
- **Key Parameters:** Overlay mode: Files or Scouts; Uniform amplitude scale: checkbox.
- **Common Mistakes:** Comparing Z-score values across conditions with different trial counts without accounting for 1/sqrt(N) scaling.
- **Clinical Relevance:** Analogous approach applied to ictal vs. interictal comparisons in epilepsy.

### Step 4: Define multiple anatomical scouts
- **What:** Create multiple scouts representing distinct anatomical regions (A1L, A1R, IFGL, M1L).
- **Key Parameters:** A1L/A1R time: 90 ms; IFGL time: 130 ms; M1L time: 440 ms; All sizes: 20 vertices.
- **Common Mistakes:** Different sizes for different scouts make regional comparisons biased by region size.
- **Clinical Relevance:** A1L/IFGL/M1L scouts correspond to auditory-frontal-motor network; in temporal lobe epilepsy, auditory cortex scouts may show pathological synchrony with frontal regions.

### Step 5: Handle sign flip for scouts spanning sulci
- **What:** Automatically detect and correct sign inconsistency in scout vertices whose surface normals point in opposite directions.
- **Why:** Vertices on opposite sides of a sulcus have antiparallel normals; averaging without correction causes cancellation.
- **Mathematical Basis:** Dominant orientation = mean(unit normals); flip if `dot(vertex_normal, dominant_orientation) < 0`.
- **Common Mistakes:** Disabling sign flip for large scouts spanning sulci leads to signal cancellation.
- **Clinical Relevance:** Seizure generators frequently span sulcal walls; sign flip ensures accurate spike amplitude extraction.

### Step 6: Manage atlases and scout collections
- **What:** Create, import, export, subdivide, merge, and project atlases using the Atlas menu.
- **Why:** Atlas management enables reuse of scout definitions across subjects and import of standard parcellations.
- **Key Parameters:** Reserved names: User scouts | Structures | Source model; Region encoding: HLxxx format.
- **Clinical Relevance:** Importing FreeSurfer Desikan-Killiany or Destrieux atlases provides standardized parcellations for epilepsy network analysis.

## Key Concepts

| Term | Definition |
|---|---|
| Scout | ROI on cortical surface defined as a set of vertices for aggregate time series extraction |
| Atlas | Named collection of scouts stored in cortical surface file |
| Scout function | Aggregation operation combining multi-vertex signals (Mean, PCA, Max, Power, RMS) |
| Sign flip | Corrects sign of source values at vertices with antiparallel normals to prevent cancellation |
| Seed vertex | Initial and most representative vertex of a scout |
| Region code | HLxxx format: H=hemisphere, L=lobe, xxx=optional sub-region |
| A1L/A1R | Left/right primary auditory cortex scouts in Heschl's gyrus |
| IFGL | Left inferior frontal gyrus scout (Brodmann area 44) |
| MMN | Mismatch negativity (~150-250 ms) in IFGL and A1 for deviant vs. standard condition |

## Parameters

| Parameter | Value | Notes |
|---|---|---|
| Recommended scout size | 20 vertices | Tutorial default for all scouts |
| Cortical surface smoothing | 70% | Applied before manual scout placement |
| A1L/A1R amplitude threshold | 50% | Applied during scout growth |
| IFGL amplitude threshold | 30% | Applied during scout growth |
| M1L amplitude threshold | 25% | Applied during scout growth |

## Menu Paths

- Scout tab > First toolbar button (big cross) > Click on 3D surface
- Scout tab > [>] Add closest vertex
- Scout tab > [<] Remove furthest vertex
- Scout tab > [>>] Grow scout in all directions
- Scout tab > Display scouts time series button
- Scout tab > Atlas menu > New atlas > Empty atlas
- Scout tab > Atlas menu > From subject anatomy
- Scout tab > Scout menu > Set function
- Scout tab > Scout menu > Set region
- Scout tab > Sources menu > Simulate recordings

## Clinical Connections

- Scout-based time series extraction is the primary method for computing connectivity between epileptic network nodes
- IFGL scout corresponds to language areas — relevant to lateralization in presurgical evaluation
- Motor cortex scouts guide identification of eloquent cortex boundaries in surgical planning research
- Sign flip critical for accurate spike amplitude extraction from scouts spanning sulcal walls (common in cortical dysplasia)

## Mathematical Concepts

- PCA: first eigenvector of vertex-by-time covariance matrix within scout
- Mean: `sum(signals) / N_vertices`
- Power: `mean(signal^2)`
- RMS: `sqrt(mean(signal^2))`
- Max: `sign(signal[argmax(abs(signal))]) * max(abs(signal))`
- Sign flip: `dot(vertex_normal, dominant_orientation) < 0` → multiply by -1
- Absolute constrained: `abs(ScoutFunc(sources))`
- Absolute unconstrained: `sqrt(ScoutFunc(Sx)^2 + ScoutFunc(Sy)^2 + ScoutFunc(Sz)^2)`
