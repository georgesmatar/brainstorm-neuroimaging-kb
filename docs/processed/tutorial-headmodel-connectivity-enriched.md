---
agent: connectivity-expert
source_tutorial: headmodel
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 20 — Head Modeling

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments. All statements about
epilepsy network characterization, seizure onset zone localization, or surgery outcome
prediction in this document are investigational research findings only.

---

## Connectivity Analysis Context

Tutorial 20 does not itself compute any connectivity metric. It builds the mathematical
infrastructure on which all source-space connectivity analysis depends: the forward model
(leadfield / gain matrix). Every functional connectivity measure computed in source space —
whether coherence, PLV, Granger causality, PAC, AEC, or any graph-theoretic derivative —
inherits any errors, approximations, or biases present in the gain matrix G.

This tutorial is therefore a connectivity prerequisite of the highest order. An analyst who
proceeds to source-space connectivity computation without understanding what the head model
encodes, which assumptions it makes, and how those assumptions can fail, will produce
connectivity results that are difficult or impossible to interpret correctly.

The central connectivity-relevant concepts engaged by this tutorial are:

- Volume conduction and how it is modeled (rather than merely corrupting) by the forward model
- Signal mixing / spatial leakage from an inaccurate or low-resolution gain matrix
- The relationship between forward model method choice (spheres vs. BEM vs. FEM) and
  false connectivity arising from spatially non-orthogonal leadfields
- Source orientation constraints and their effect on connectivity estimate dimensionality
- Per-run head model variation in MEG and its effect on longitudinal connectivity stability

---

## Step-by-Step Expert Notes

### Step 1: Understand Why Source Estimation is Needed

**Connectivity perspective:** The motivation for source estimation is directly a connectivity
motivation. Sensor-level connectivity (scalp EEG coherence, MEG PLV) confounds signals from
spatially separated neural generators because volume conduction superimposes them at each
sensor. Moving connectivity analysis to source space is intended to undo this mixing — but
only to the degree that the forward model accurately describes the mixing in the first place.
If the forward model is wrong, the inverse solution "undoes" the wrong mixing, and source-
space connectivity estimates may be worse than sensor-level estimates.

**Volume conduction / reference note:** At the sensor level, volume conduction creates
apparent zero-lag synchrony between electrode pairs — the same source contributes to
multiple electrodes simultaneously. Imaginary coherence (Im(Cxy)) and wPLI are specifically
designed to discard zero-lag interactions at the sensor level. In source space, the
equivalent problem is called spatial leakage: the inverse solution spreads a single source
across nearby grid points, making neighboring source-space nodes appear spuriously coherent.
Source-space leakage correction methods (e.g., orthogonalization of amplitude envelopes,
symmetric orthogonalization as in the Brookes / Baker approaches) address residual leakage
after source projection. [CITATION NEEDED: Brookes et al. spatial leakage correction methods]

**Epilepsy network application:** Research on pre-surgical epilepsy evaluation using
MEG/EEG source imaging requires that the source localization step correctly separates the
epileptogenic zone from surrounding tissue before any network measure (e.g., Epileptogenicity
Index, betweenness centrality of identified hubs) is computed. Studies report that localization
error on the order of 1–2 cm can shift a putative hub from the seizure onset zone to an
adjacent uninvolved region. [CITATION NEEDED: localization error impact on network metrics]

**Graph theory integration:** Graph theory applied to source-space connectivity requires
defining the graph: nodes = source-space parcels (e.g., Desikan-Killiany atlas regions or
cortex vertices), edges = connectivity weights between parcel time series. The validity of the
graph depends on whether each node time series truly reflects a spatially distinct neural
source — which depends directly on the forward model.

---

### Step 2: Understand MEG/EEG Signal Origins and Source Models

**Connectivity perspective:** The choice between constrained and unconstrained dipole models
has a direct consequence for connectivity analysis.

- Constrained (1 dipole per vertex, normal to cortex): each node produces a scalar time
  series. Pairwise connectivity is computed between scalar signals. This is the simpler case
  for all connectivity measures.
- Unconstrained (3 dipoles per vertex): each node produces a 3-component vector time series.
  Computing connectivity between vector sources requires either (a) collapsing the three
  components into a scalar (e.g., PCA of the three time series, keeping the principal
  component — this is what Brainstorm's bst_gain_orient accomplishes), or (b) using
  multivariate connectivity measures. Most pipeline implementations collapse to a scalar
  before connectivity computation; this collapse can discard real connectivity information if
  the principal component does not align with the true dipole direction.

The cortex surface vertex count (default ~15,000) also determines the spatial resolution of
the source-space connectivity graph. Connectivity estimated between individual vertices is
typically dominated by spatial leakage for nearby vertex pairs. In practice, parcellation
into anatomical regions of interest (scouts in Brainstorm; Tutorial 23) reduces this problem
by averaging vertex time series within each region before connectivity computation.

**Volume conduction / reference note:** The distributed source model projects the raw sensor
data through the inverse of G to yield source time series. If G is estimated with a
simplified forward model (e.g., single sphere), the spatial filters derived from G will have
broader spatial extent — meaning more spatial leakage between neighboring source nodes and
therefore inflated short-range connectivity estimates.

**Epilepsy network application:** Research suggests that for epilepsy source imaging with
distributed models, the spatial resolution of the source reconstruction around the putative
seizure onset zone is critical for correctly identifying which network nodes have high
ictal outflow (driver nodes). Insufficient resolution caused by an inaccurate gain matrix
can merge driver and propagation nodes into a single spatial blob, obscuring directional
connectivity structure.

---

### Step 3: Understand the Forward Model (Leadfield Matrix)

**Connectivity perspective:** The forward model equation M = G * J is the foundation of the
source-space connectivity framework. Rewriting: J = G⁺ * M (where G⁺ is a regularized
pseudoinverse), the source time series J are linear combinations of sensor time series M,
with coefficients determined by the rows of G⁺. This means:

- Source-space connectivity between nodes i and j is ultimately a function of the
  connectivity between linear combinations of sensor signals.
- If two source nodes i and j have highly overlapping leadfields (i.e., columns G_i and G_j
  of the gain matrix are nearly collinear), then any inverse solution will necessarily produce
  correlated source time series regardless of whether the true neural sources are actually
  correlated. This is spatial leakage.
- The leakage structure can be quantified by computing the resolution matrix R = G⁺ * G,
  where off-diagonal elements R_ij represent the leakage from source j into the estimate of
  source i. [EXPERT NOTE: Resolution matrix analysis is not covered in this Brainstorm tutorial
  but is an important diagnostic tool for interpreting source-space connectivity]

**Mathematical basis of leakage:** For two source nodes i and j with inverse filter rows
w_i and w_j (rows of G⁺), the coherence between their estimated time series is:

  Ĵ_i(t) = w_i * M(t),  Ĵ_j(t) = w_j * M(t)

The coherence C(Ĵ_i, Ĵ_j) includes a spurious contribution proportional to the inner
product w_i · w_j. This inner product is zero only if the spatial filters are orthogonal —
which is generally not the case for nearby source nodes in underdetermined MEG/EEG inverse
problems.

**Volume conduction / reference note:** This is the source-space analogue of the sensor-
level volume conduction problem. The forward model encodes how volume conduction works; an
inaccurate forward model means the inverse solution partially fails to undo it, leaving a
residual mixing term in the source time series that inflates connectivity between spatially
close nodes.

**Epilepsy network application:** In epilepsy network research, spurious short-range
connectivity inflated by spatial leakage can create the appearance of highly clustered local
networks around the seizure onset zone, which might be misinterpreted as a true network
hub. Methods to address this include: (a) parcellation at coarser spatial scales,
(b) amplitude envelope orthogonalization [CITATION NEEDED: Hipp et al. 2012 for MEG
amplitude envelope correlation], and (c) explicit leakage correction using the resolution
matrix. [EXPERT NOTE: These corrections are research methods; their clinical translation
is not established]

**Graph theory integration:** The gain matrix column space determines the minimum distance
at which two source nodes can be reliably treated as statistically independent. Graph edges
connecting node pairs separated by less than this distance are likely contaminated by spatial
leakage and should be interpreted with caution or excluded from graph analysis.

---

### Step 4: Compute Head Model for Run#01

**Connectivity perspective:** The choice of forward model method is one of the most
consequential decisions for source-space connectivity analysis quality.

**Overlapping spheres (MEG):**
- Assumes a locally spherical head geometry under each sensor.
- Ignores tissue conductivity heterogeneity — acceptable for MEG because the skull has
  negligible magnetic permeability contrast, so the magnetic field is relatively insensitive
  to skull geometry.
- The approximation introduces spatial errors in the gain matrix that are generally small
  for MEG — on the order of millimeters for cortical sources that are not too deep.
- For connectivity analysis: the spatial leakage induced by overlapping-spheres errors is
  generally smaller than leakage from the underdetermined inverse problem itself, so
  overlapping spheres is acceptable for MEG connectivity research.

**OpenMEEG BEM (EEG/sEEG/ECoG):**
- Models three tissue boundaries: inner skull, outer skull, scalp.
- Skull conductivity is approximately 1/80th of brain/scalp — this high-resistance layer
  dominates EEG spatial blurring (volume conduction) and must be modeled accurately.
- For EEG connectivity analysis: an inaccurate skull conductivity assumption in the BEM
  model leads to over-smoothed spatial filters, broader spatial leakage, and inflated
  coherence between distant cortical regions. Research suggests that skull conductivity
  errors of 50% can shift source localization by ~1 cm and measurably alter functional
  connectivity maps. [CITATION NEEDED: skull conductivity sensitivity studies]
- For sEEG connectivity analysis: intracranial electrode contacts are inside the skull, so
  the BEM models the conductivity environment around each contact. Forward model errors are
  smaller for sEEG than scalp EEG because the signal-to-noise ratio is higher and the
  spatial mixing is less severe.

**DUNEuro FEM:**
- Models anisotropic tissue properties (e.g., white matter fiber anisotropy) that BEM
  cannot represent.
- For connectivity between deep structures connected by white matter tracts, FEM may better
  capture the propagation geometry of electric currents, reducing leakage artifacts in
  subcortical connectivity analysis. [EXPERT NOTE: FEM-based connectivity analysis is a
  research frontier; validation against ground truth is limited]

**Volume conduction / reference note:** For scalp EEG connectivity, the common reference
problem is partially addressed by source reconstruction: all sensors share the gain matrix
computation, so the inverse solution is reference-independent at the source level. However,
if the gain matrix is inaccurate, residual reference-related artifacts can persist in the
source time series.

**Epilepsy network application:** In pre-surgical evaluation research using MEG, studies
report that overlapping spheres provides clinically acceptable source localization accuracy
for superficial cortical sources. For deep sources (e.g., mesial temporal lobe, insular
cortex), BEM or FEM may provide meaningful improvements in localization accuracy and thus
in connectivity network structure. [CITATION NEEDED: comparative forward model accuracy
in epilepsy MEG studies]

---

### Step 5: Verify Head Model — Check Spheres

**Connectivity perspective:** The visual sphere-checking step provides an indirect quality
control for connectivity analysis. Sensors with poorly fitted spheres will have inaccurate
leadfield columns, creating asymmetric leakage artifacts in the gain matrix — connectivity
estimates for sources below those sensors will be disproportionately affected. Systematic
sphere fitting failures (e.g., sensors over a flat region of the skull that approximates
poorly to a sphere) will produce structured spatial artifacts in connectivity maps.

**Epilepsy network application:** For MEG epilepsy studies, visual inspection of sphere
fits is particularly important for temporal and occipital sensors, which cover regions
frequently involved in temporal lobe epilepsy networks.

---

### Step 6: Compute Head Model for Run#02

**Connectivity perspective:** This step has a critical and underappreciated implication for
longitudinal connectivity analysis. In multi-session MEG studies (resting-state connectivity,
ictal vs. inter-ictal comparison), head position variation between sessions means that the
mapping between brain sources and sensors changes. Computing separate head models per run
means that source-space connectivity estimates are derived from different inverse solutions
applied to different sensor geometries — yet they are being mapped onto the same cortex
surface.

If the two runs use the same cortex surface and the same parcellation, then after source
projection, the time series for a given parcel should be comparable across runs, and
connectivity differences should reflect true neural differences. However, if per-run head
model errors differ systematically (e.g., one run has a better sphere fit than another),
this introduces run-specific spatial leakage structure that can appear as a connectivity
difference even in the absence of any neural difference.

**Practical implication for connectivity studies:** When comparing connectivity across MEG
sessions, researchers should check that head position variation between sessions does not
introduce differential spatial leakage. One approach is to quantify the resolution matrix
per run and assess whether its spatial structure is consistent across runs.

**Epilepsy network application:** For ictal/interictal MEG connectivity comparisons, per-run
head models are essential — but they are also a potential confound if head position differs
systematically between ictal and interictal states (e.g., because the patient moves during
a seizure). Studies using MEG ictal recordings should document head position metrics across
runs as part of their connectivity analysis reporting.

---

### Step 7: Manage Head Models in Database Explorer

**Connectivity perspective:** The "default head model" designation in Brainstorm determines
which gain matrix is used when computing source time series that will feed connectivity
analysis. An incorrect default selection in a scripted pipeline can silently apply the wrong
head model — and because source-space connectivity is computed from those source time series,
the entire downstream connectivity analysis is compromised. This is especially dangerous in
automated batch pipelines.

**Practical recommendation:** In scripted source-space connectivity pipelines, explicitly
load the head model by file name or condition, rather than relying on the default flag, to
prevent silent head model mismatches.

---

### Step 8: Inspect Head Model File on Hard Drive

**Connectivity perspective:** The gain matrix structure revealed in this step has direct
implications for connectivity computation:

- **Gain [Nsensors x 3*Nvertices]:** After orientation reduction via bst_gain_orient,
  this becomes [Nsensors x Nvertices]. The spatial filters for connectivity (rows of G⁺)
  have length Nsensors. More sensors generally reduce the underdetermination of the inverse
  problem and reduce spatial leakage — this is why high-density EEG (256+ channels) produces
  better-resolved source connectivity than low-density EEG (32 channels).

- **GridLoc [Nvertices x 3]:** Source node positions. Pairs of nodes that are spatially
  close (GridLoc distance < ~2 cm for typical MEG/EEG resolution) are at high risk of
  spatial leakage contamination in their pairwise connectivity estimates. Connectivity
  pipelines should flag or exclude short-range edges.

- **GridOrient [Nvertices x 3]:** The surface normals determine the constrained dipole
  directions. Errors in cortical surface orientation (from MRI segmentation errors or
  template-based registration) propagate into the orientation constraint and can alter
  which neural signals are captured. For connectivity analysis, if a cortical source with
  the dominant functional signal projects primarily tangentially (perpendicular to the
  normal), a constrained model will fail to capture it.

- **MEGMethod / EEGMethod / SEEGMethod:** These fields document the provenance of the
  gain matrix and should be reported in connectivity study methods sections.

**Volume conduction / reference note:** The gain matrix encodes the spatial spread of each
source to each sensor. Examining the columns of G for a given source location shows the
spatial pattern it produces on the sensor array — this is the source's "topography". Two
sources with nearly identical topographies (high column collinearity) will produce spatially
leaked connectivity regardless of the inverse method used.

**Graph theory integration:** For graph-theoretic analysis, the graph is typically defined
over parcels rather than individual vertices. Within each parcel, the spatial filter (row of
G⁺ after parcellation averaging) aggregates neural signals from all vertices within the
parcel. The spatial extent and orientation diversity within a parcel affect how well the
parcel's time series captures the true neural activity — and therefore how valid the
parcel-to-parcel graph edges are.

---

## Key Connectivity Concepts Introduced

| Concept | Formula / Description | Limitations | Epilepsy Research Use |
|---|---|---|---|
| Volume conduction (forward) | M = G * J — source signals J spread through head tissues to sensors M via gain matrix G | Tissue conductivity values must be assumed or measured; errors in G propagate to source estimates | Models the mixing that source reconstruction aims to undo; essential for interpreting EEG network topology |
| Spatial leakage | R = G⁺ * G; off-diagonal R_ij = leakage of source j into estimate of source i | Cannot be fully eliminated; depends on sensor count, source spacing, and G accuracy | Inflates short-range connectivity; particularly problematic for cortical hubs adjacent to SOZ |
| Forward model method accuracy | BEM < FEM for tissue heterogeneity; overlapping spheres < BEM for EEG | More accurate methods are computationally expensive; require good anatomical segmentation | Forward model choice affects localization of epileptogenic sources and associated network metrics |
| Gain matrix conditioning | Condition number of G determines sensitivity of G⁺ to noise | Poorly conditioned G amplifies noise in source estimates, inflating connectivity spuriously | Low-rank G (few sensors, many sources) is underdetermined — regularization trades noise for leakage |
| Orientation constraint effect on connectivity | Constrained: scalar per node; unconstrained: 3-vector per node requiring PCA collapse | PCA collapse may discard connectivity information if dominant component misaligns with true source | Source orientation near sulcal walls (tangential sources) is particularly sensitive to constraint choice |

---

## Multimodal Connectivity Integration Notes

**Structural-functional connectivity integration:** The gain matrix from Tutorial 20 is
computed over a cortex surface derived from structural MRI (Tutorial 2–3). This cortex
surface is also the substrate for tractography-based structural connectivity (DTI-derived
white matter tracts). Source-space functional connectivity (coherence, PLV, AEC computed
after source projection with the head model) can be compared against structural connectivity
at the parcel level — functional edges that are also structural edges are more likely to
reflect true cortico-cortical communication than functional edges without anatomical
substrate (though the absence of a structural edge does not exclude a functional connection
via indirect pathways).

**SEEG-specific integration:** For sEEG, the forward model maps between intracranial contact
positions (GridLoc for sEEG) and the cortex surface. Source-space connectivity between
cortical regions can be estimated by projecting sEEG signals through the BEM gain matrix
to cortical parcels, enabling comparison with scalp MEG/EEG connectivity from the same
subject. [EXPERT NOTE: sEEG-to-cortex source projection is methodologically less validated
than MEG/EEG source projection; spatial sampling by sEEG contacts is non-uniform and
brain-region specific]

**Effect of head model quality on multimodal comparisons:** When comparing functional
connectivity (from MEG/EEG source space) with structural connectivity (from DTI
tractography), both modalities are registered to the same MRI-derived cortex surface. Errors
in MRI-MEG co-registration (which affects the head model) will spatially misalign the
functional connectivity map relative to the structural map, reducing apparent structure-
function correspondence. High-quality co-registration (fiducial-based or surface-based
methods) is therefore a prerequisite for structure-function connectivity integration.

**Graph theory applied to source-space connectivity:** The head model defines the node
positions (GridLoc) and node orientations (GridOrient) of the connectivity graph. Graph
metrics computed from source-space connectivity (degree, betweenness centrality,
characteristic path length, small-world index) inherit any systematic biases in G. In
particular:

- Spatial leakage creates spurious short-range edges, inflating local clustering coefficient
  and potentially misidentifying spatially compact clusters as functional hubs.
- If the head model underestimates the spatial spread of deep sources (e.g., hippocampus),
  those sources will appear to have inflated connectivity to many superficial nodes, inflating
  their degree centrality.
- In epilepsy research, studies report that nodes identified as hubs (high betweenness
  centrality, high degree) in source-space connectivity maps are candidate SOZ nodes — but
  this hub identification is valid only if the connectivity map is not dominated by spatial
  leakage artifacts. [CITATION NEEDED: specific epilepsy hub hypothesis papers with source-
  space connectivity]

**Recommended quality checks before source-space connectivity analysis:**

1. Verify head model method is appropriate for modality (overlapping spheres for MEG; BEM
   for EEG/sEEG).
2. Inspect the resolution matrix R = G⁺ * G to assess expected spatial leakage for the
   source spacing used.
3. Check that parcellation-level source separability (diagonal dominance of the parcel-level
   resolution matrix) is adequate.
4. For multi-run MEG connectivity studies, document head position metrics and check for
   systematic run-to-run variation.
5. Apply spatial leakage correction (e.g., amplitude envelope orthogonalization) before
   computing amplitude-based connectivity measures such as AEC.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments. Claims about seizure
onset zone identification, hub detection, or surgery outcome prediction are investigational
research findings and require integration with full clinical evaluation by qualified epilepsy
teams.
