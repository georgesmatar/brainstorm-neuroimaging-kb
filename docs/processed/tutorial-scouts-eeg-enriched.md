---
agent: eeg-seeg-expert
source_tutorial: scouts
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 23 — Scouts

## Signal Processing Context

Scouts are the bridge between a high-dimensional cortical source map and a tractable set of
regional time series that can be used for connectivity analysis, statistical comparison, and
network characterization. Source estimation in Brainstorm typically produces activity on
~15,000 cortical vertices (or more, depending on the surface resolution). Feeding that raw
dimensionality into connectivity pipelines is computationally intractable and statistically
underpowered. Scouts solve this by collapsing each region of interest into one representative
signal — but the way that collapse is performed has profound consequences for signal quality,
sign consistency, and interpretability.

For epilepsy research in particular, scout-based time series extraction is not merely a
convenience step. The decision of where to place a scout, how large to make it, and which
aggregation function to use can determine whether an interictal discharge is faithfully
captured, whether high-frequency activity is averaged away, and whether two regions appear
synchronous or independent in a connectivity measure. Every parameter in the scouting workflow
has electrophysiological consequences that this enrichment addresses in detail.

---

## Step-by-Step Expert Notes

### Step 1: Create a Scout on the Cortical Surface

**What is actually happening (signal perspective):**
When a user clicks on the 3D cortical surface, Brainstorm identifies the vertex closest to the
click location in 3D Euclidean space and designates it as the seed vertex. The seed is the
single most representative vertex of the region and serves as the coordinate label for the
scout. Growth algorithms then iteratively add vertices based on geodesic distance along the
cortical surface manifold, not straight-line (Euclidean) distance through white matter. This
geodesic criterion is appropriate because signal propagation along cortex follows the sheet-like
topology of grey matter rather than cutting through white matter.

[EXPERT NOTE: Geodesic distance on the cortical surface is computed along triangle mesh edges.
A vertex must be a mesh neighbor of an existing scout member to be added in a single growth
step. Constrained growth further requires that the candidate vertex's source amplitude exceeds
a user-set fraction of the maximum amplitude at the chosen time point, ensuring the scout
boundary roughly follows functional activation rather than anatomical area alone.]

**Common mistakes:**
The most consequential error is placing the seed vertex at a local maximum in the source map
that reflects noise rather than a true activation. Source maps derived from minimum-norm
estimates (MNE, dSPM, sLORETA) have spatially smooth point spread functions, meaning a true
focal source appears as a broad activation blob. The true generator is not necessarily at the
peak of that blob; the peak may be displaced toward the surface because superficial sources
are easier to reconstruct. Placing a scout at the apparent peak without anatomical knowledge
can systematically bias scout locations toward the surface and away from deep generators.

A second common error is growing scouts to inconsistent sizes across regions or subjects. A
20-vertex scout on a region with fine gyral folding (high local curvature) covers far less
cortical surface area in mm² than a 20-vertex scout in a flat gyrus. For group studies, using
atlas-based parcellations eliminates this inconsistency entirely.

**SEEG-specific notes:**
SEEG electrodes record from depth contacts distributed along a trajectory through grey and
white matter. SEEG does not use cortical surface scouts in the same way as EEG source models.
However, when SEEG data is processed through a source localization pipeline (for example,
using patient-specific electrode positions as sources), scouts on the cortical surface can be
used to relate SEEG-estimated activity to cortical regions. More commonly in SEEG analysis,
the "scout" concept is replaced by electrode contact selection — grouping bipolar contacts
within a single electrode shaft constitutes a regional representation analogous to a scout.

**Epilepsy connection:**
In epilepsy source imaging, scouts are placed at candidate epileptic foci identified either
by interictal spike mapping or ictal onset zone imaging. A scout at the suspected seizure onset
zone (SOZ) and a set of scouts at propagation regions enable node-to-node connectivity
analysis that can characterize the epileptic network. The initial seed placement is therefore
a hypothesis about anatomy — placing the seed at the wrong vertex, even if only a few
millimetres away, can put the scout in a different cytoarchitectonic region.

[RESEARCH AND EDUCATION ONLY. Identification of seizure onset zones for surgical planning
requires comprehensive presurgical evaluation by a qualified epilepsy team and cannot be
determined from source imaging alone.]

**Parameter tradeoffs:**
A target size of 20 vertices is a reasonable starting point for auditory evoked response
analysis on a standard ~15,000-vertex surface but is not universally optimal. Smaller scouts
(5-10 vertices) capture a more focal response with less risk of including inactive tissue,
but are more sensitive to placement errors. Larger scouts (50+ vertices) capture more signal
power but blur the spatial specificity needed for distinguishing adjacent regions such as
primary and secondary auditory cortex. Amplitude-constrained growth adapts scout shape to
the functional response but produces scouts of variable size across conditions or subjects,
complicating group comparisons.

---

### Step 2: Select and Apply Scout Function

**What is actually happening (signal perspective):**
Once a scout contains N vertices, each with a time series of length T, the scout function
transforms an N × T matrix into a 1 × T vector (or 3 × T for unconstrained sources). Each
aggregation method makes different assumptions about the spatial structure of signals within
the region.

**Mean** simply averages across vertices. It is appropriate when all vertices share a common
signal component and have consistent sign conventions. The critical weakness of raw mean is
sign cancellation: vertices on opposite walls of a sulcus have antiparallel cortical normals
in a constrained dipole model, so their source amplitudes will have opposite signs at the same
time point. Simple averaging then subtracts rather than adds their contributions, potentially
reducing the apparent amplitude of a genuine activation to near zero. This is why sign flip
(Step 5) must precede Mean aggregation for scouts spanning sulci.

**PCA** computes the first principal component of the vertex × time covariance matrix. The
first PC captures the direction in vertex space that explains the largest fraction of variance
across time. This is geometrically equivalent to finding the weighted sum of vertex time series
that maximizes the signal-to-noise ratio of the dominant activation mode. PCA is inherently
sign-ambiguous: the first eigenvector can be multiplied by -1 without changing the explained
variance, so Brainstorm uses the sign of the dominant vertex (highest loading) to resolve the
ambiguity.

[EXPERT NOTE: PCA and Mean with sign flip converge in behavior for small scouts where all
vertices share a single dominant orientation. They diverge for large scouts spanning multiple
gyri where the spatial covariance structure is multimodal. In that case, PCA captures only the
single dominant mode and discards secondary modes, whereas Mean-with-sign-flip attempts to
align all vertices and average them, potentially mixing multiple modes. Neither approach is
universally superior — the choice depends on whether the ROI is expected to contain a single
coherent process (PCA is better) or a distributed spatially-averaged process (Mean is better).]

**Power** and **RMS** functions are particularly relevant when the sign of the dipole is not
meaningful or when comparing across conditions. Because Power = mean(signal²) and RMS =
sqrt(mean(signal²)), these are always positive and capture the energy of the signal regardless
of sign. This is useful for resting-state or frequency-band power analyses but loses
information about polarity that may be relevant for evoked response morphology.

**Max** returns the vertex with the highest absolute amplitude at each time point, which can
jump between vertices over time. This makes the Max function temporally unstable — the "scout"
signal does not represent a fixed spatial location but a moving maximum across the region.
This instability is rarely desirable for connectivity analysis.

**All** returns the full N × T matrix unchanged and bypasses dimensionality reduction entirely.
It should not be used as input to scalar connectivity metrics that expect a 1 × T input per
region.

**Common mistakes:**
A critical and frequently missed issue: the scout function selected in the Scout panel is
**not** used when running batch processes from the Process tab. Process pipelines have their
own "Scout function" parameter that must be set independently. Users who set the function
interactively and then run a process pipeline can end up computing connectivity using Mean
instead of PCA (or vice versa) without realizing it, if they forget to configure the pipeline
parameter. This mismatch between interactive and pipeline settings has caused reproducibility
issues in analysis workflows.

**SEEG-specific notes:**
For SEEG data analyzed in source space, the PCA function is recommended because individual
SEEG contacts within a region often record from distinct local populations with different
dipole orientations. PCA extracts the dominant shared mode while suppressing independent noise
sources at individual contacts, which improves the signal-to-noise ratio of the extracted
regional time series for subsequent connectivity analysis.

**Epilepsy connection:**
For epileptic spike analysis, the choice of scout function directly affects spike amplitude
estimates and morphology. Mean-with-sign-flip faithfully represents spike polarity and
amplitude if the scout is well-placed on a single gyral wall. PCA is more robust when the
spike generator spans sulcal geometry. Power or RMS are appropriate for measuring high-
frequency oscillation (HFO) energy within a scout region, since HFOs are analyzed in their
absolute power rather than their polarity.

[RESEARCH AND EDUCATION ONLY. HFO analysis for surgical planning is investigational.
See current literature for the state of evidence on HFO biomarkers in epilepsy.]

**Parameter tradeoffs:**
PCA explains a smaller fraction of scout variance in heterogeneous ROIs (e.g., a scout
spanning primary and secondary auditory cortex). In such cases the first PC may not represent
the dominant evoked response but rather some spatial mixing of multiple processes. Monitoring
the variance explained by the first PC (percentage of total variance) is a useful quality check
— if the first PC explains less than ~60-70% of the variance within a scout, the scout may
be too large or anatomically heterogeneous for reliable PCA-based extraction.

---

### Step 3: Display Scout Time Series and Compare Conditions

**What is actually happening (signal perspective):**
Extracting scout time series from a dSPM source map produces Z-score values (dimensionless)
normalized against the noise covariance. The Z-score for a standard condition average will be
systematically higher than for a deviant condition average with fewer trials, even if the true
neural response amplitude is identical. This is because dSPM normalization uses the
noise-equivalent source amplitude which scales as 1/sqrt(N_trials). Comparing Z-score
magnitudes across conditions with different trial counts without accounting for this scaling
leads to incorrect conclusions about condition differences.

[EXPERT NOTE: When comparing source amplitudes across conditions using dSPM, either normalize
all conditions to the same trial count before computing averages, or use an absolute source
metric (such as MNE in Am units) rather than a Z-score metric. The trial-count dependence of
dSPM Z-scores is a known property of the metric and is not a bug — it reflects the reduction
in noise variance with more trials — but it must be understood to avoid misinterpretation.]

**Common mistakes:**
Using overlay mode "Scouts" when the goal is condition comparison (you want "Files") or vice
versa is a common source of display confusion. The Uniform amplitude scale checkbox is
essential for valid visual comparison across scouts or conditions and should always be enabled
during exploratory examination of relative amplitudes.

**Epilepsy connection:**
The same visual comparison framework applies to ictal versus interictal scout time series in
epilepsy source imaging. Examining scout responses at the putative SOZ versus propagation
regions can reveal the sequence of regional activation during seizure spread. However, the
Z-score issue described above is even more critical in epilepsy data because ictal epochs and
interictal epochs almost always have very different trial counts, making direct dSPM amplitude
comparison unreliable without appropriate normalization.

---

### Step 4: Define Multiple Anatomical Scouts

**What is actually happening (signal perspective):**
This step operationalizes the concept of a brain network as a set of nodes, each represented
by a scout time series. The time points chosen for seed placement (A1L/A1R at 90 ms, IFGL at
130 ms, M1L at 440 ms) correspond to the peak latencies of auditory evoked components P50/N100
and the late motor response. These peaks represent moments when the corresponding regions are
maximally activated and therefore easiest to locate in the source map.

[EXPERT NOTE: Placing scouts at the time of peak activation biases scout locations toward
vertices that are most active during the evoked response, which is appropriate for evoked
potential analysis. For resting-state or seizure analysis, there is no well-defined peak time,
and scout placement should be guided entirely by anatomical priors or atlas-based parcellation
rather than by functional map peaks.]

**Common mistakes:**
Using different amplitude thresholds for different scouts (A1: 50%, IFGL: 30%, M1: 25%) is
appropriate when region-specific signal-to-noise ratios differ substantially, but it means that
the spatial extent of each scout is driven by different signal fractions. Scouts defined this
way have heterogeneous spatial specificity that should be acknowledged when interpreting
connectivity analyses between them.

**Epilepsy connection:**
Network node definition is the foundational step for epileptic network analysis. The choice of
which regions to include as nodes determines which network features can be detected. For
temporal lobe epilepsy with suspected mesial onset, relevant nodes would include hippocampus,
parahippocampal gyrus, entorhinal cortex, anterior temporal neocortex, insula, and orbitofrontal
cortex. For extra-temporal epilepsy, the node set must be tailored to the suspected epileptogenic
zone. Atlas-based approaches using the Desikan-Killiany or Destrieux parcellation provide a
hypothesis-free node set that covers the whole brain but sacrifices the spatial precision of
carefully placed seed-based scouts.

[RESEARCH AND EDUCATION ONLY. Network node selection and connectivity-based SOZ identification
are research tools. Presurgical evaluation requires multidisciplinary clinical assessment.]

---

### Step 5: Handle Sign Flip for Scouts Spanning Sulci

**What is actually happening (signal perspective):**
Constrained source models assign each cortical vertex a single dipole oriented perpendicular
to the local cortical surface (along the surface normal). Cortical grey matter folds into sulci
and gyri, meaning vertices on the crown of a gyrus have outward-pointing normals while vertices
on the fundus of the adjacent sulcus have normals that may point in an opposite or orthogonal
direction. A neural source on the gyral crown and a source on the sulcal wall are physically
close (a few millimetres apart in cortical space) but their source model dipoles are
antiparallel. When these two vertices are both included in a scout, simple mean aggregation
computes (positive_amplitude + negative_amplitude)/2, which partially or completely cancels
the true signal.

Sign flip corrects this by computing the dominant orientation of the scout as the mean of all
unit normal vectors of its constituent vertices. Any vertex whose normal has a negative dot
product with this dominant direction is considered antiparallel and its source amplitude is
multiplied by -1 before aggregation. This is a heuristic correction: it assumes a single
dominant orientation exists for the entire scout, which is valid for small scouts on a single
gyral surface but increasingly approximate for large scouts spanning multiple folds.

**Common mistakes:**
Users who place large scouts in regions with complex folding (e.g., the insula, orbitofrontal
cortex, Heschl's gyrus) without inspecting the number of sign-flipped sources may be unaware
that a large fraction of their scout's vertices were flipped. Brainstorm logs the number of
flipped sources, and this number should be examined. If more than ~30% of scout vertices were
flipped, the scout likely spans a complex fold and the resulting aggregate time series should
be interpreted cautiously. In such cases, splitting the scout into sub-scouts confined to
individual gyral surfaces (one per face of the fold) and analyzing them separately may provide
cleaner signals.

**SEEG-specific notes:**
Sign flip is a concept specific to constrained dipole source models fitted to the cortical
surface. SEEG contact-level recordings do not have this issue because each bipolar SEEG channel
records a potential difference between two adjacent contacts in tissue without any orientation
constraint. The sign of a SEEG bipolar channel is defined by the polarity convention
(proximal minus distal) applied consistently across all channels. However, when SEEG-informed
source imaging is performed, the same cortical surface orientation constraints apply and sign
flip remains relevant.

**Epilepsy connection:**
Cortical dysplasia — a common substrate for drug-resistant focal epilepsy — frequently involves
abnormal gyration, including polymicrogyria, pachygyria, and abnormal sulcation. These
structural abnormalities make sulcal geometry irregular and increase the fraction of
antiparallel vertices within any scout placed over the dysplastic zone. Accurate spike
amplitude extraction from scouts over cortical dysplasia is therefore particularly dependent
on correct sign flip handling. The Brainstorm log reporting the number of flipped sources
should be routinely inspected when analyzing dysplastic tissue.

[RESEARCH AND EDUCATION ONLY. Source imaging over cortical dysplasia for surgical planning
is investigational and requires validation against invasive recordings.]

**Parameter tradeoffs:**
The sign flip algorithm uses a simple majority-orientation criterion. An alternative approach
used in some source analysis pipelines is orientation alignment through iterative dipole fitting
or through constrained minimum-norm with a fixed orientation derived from task data. The
Brainstorm sign flip is computationally efficient and geometry-based, which is appropriate for
exploratory analysis; more sophisticated orientation harmonization methods may be warranted
for group studies or automated pipelines.

---

### Step 6: Manage Atlases and Scout Collections

**What is actually happening (signal perspective):**
An atlas in Brainstorm is essentially a partition of the cortical surface: a set of non-
overlapping scouts that together cover a defined cortical region or the entire cortex. When a
FreeSurfer Desikan-Killiany or Destrieux parcellation is imported, each parcel becomes a scout
with vertices corresponding to the parcellation labels on the Brainstorm surface mesh. The
fidelity of this import depends on the accuracy of the surface registration between FreeSurfer
space and Brainstorm's canonical surface — for individual subjects with high-quality T1 MRI,
this registration is typically excellent; for subjects with gross anatomy abnormalities
(e.g., post-resection cavities, large lesions), registration quality degrades and atlas-based
scouts may not accurately represent the intended anatomical regions.

**Common mistakes:**
The reserved atlas names ("User scouts", "Structures", "Source model") carry special meaning
in Brainstorm's internal logic. Renaming a user-created atlas to one of these reserved names
can cause unpredictable behavior in batch processing scripts. Atlas names should be
descriptive and distinct from the reserved set.

Scout projection to the contralateral hemisphere assumes bilateral cortical symmetry. This
is a reasonable approximation for primary sensory and motor regions in healthy subjects but
is problematic for epilepsy patients who may have structural asymmetry, perilesional
reorganization, or acquired changes in cortical representation. Contralateral scout projection
should be used with awareness of these limitations in patient data.

**SEEG-specific notes:**
For SEEG-based analyses, atlas management intersects with the SEEG electrode implantation
scheme. Some centers define an atlas of "virtual scouts" by projecting each SEEG bipolar
channel to its corresponding cortical surface location, then assigning it to the appropriate
parcellation region. This hybrid approach allows SEEG connectivity measures to be compared
across subjects implanted in different anatomical zones, using the parcellation as a common
reference frame. Brainstorm supports this through the "From subject anatomy" atlas import
combined with electrode localization data.

**Epilepsy connection:**
The Desikan-Killiany atlas (68 regions) and Destrieux atlas (148 regions) are the two most
commonly used parcellations in published epilepsy network studies. Using these standardized
atlases for scout definition enables direct comparison of network metrics across studies and
cohorts. However, neither atlas was designed for epilepsy-specific region definitions —
clinically relevant structures such as the hippocampus, amygdala, insula, and basal ganglia
are either absent or coarsely parcellated in these schemes. Subcortical structure scouts must
be defined separately from the cortical atlas, typically by importing FreeSurfer subcortical
segmentations or manually delineating regions on the volume source grid.

---

## Key Signal Processing Concepts Introduced

**Scout (Region of Interest on Cortical Surface)**
A scout is a set of vertices on the cortical surface mesh that collectively represent a
functionally or anatomically defined region. The scout extracts a low-dimensional time series
from the high-dimensional source space by applying an aggregation function across the vertex
time series within the region. The quality of the extracted time series depends critically on
three factors: the accuracy of scout placement relative to the true generator, the spatial
coherence of signals within the scout (which determines whether aggregation enhances or
destroys signal), and the appropriateness of the aggregation function for the signal
morphology of interest.

**PCA Scout Function (Principal Component Analysis Aggregation)**
PCA applied to a scout computes the first principal component of the N_vertices × T_samples
data matrix within the scout. This is equivalent to finding the linear combination of vertex
time series that explains the maximum variance across time. The loading vector (eigenvector)
defines a spatial weighting of vertices; the corresponding score vector is the extracted time
series. PCA is sign-ambiguous: the sign of the first eigenvector is determined by convention
(Brainstorm uses the sign of the vertex with the highest absolute loading). PCA is preferred
over Mean when scout vertices have heterogeneous amplitudes or partially inconsistent signs,
because it finds the dominant shared mode without equally weighting noisy low-amplitude
vertices. The proportion of variance explained by the first PC is an important quality metric:
values below ~60% suggest the scout contains multiple independent processes.

**Sign Flip (Orientation Harmonization)**
Sign flip is a preprocessing step applied before Mean-based scout aggregation that corrects
for the physical reality that cortical dipoles on opposite sides of a sulcus have antiparallel
orientations in a constrained source model. Without sign flip, these antiparallel contributions
cancel during averaging, producing a systematically underestimated scout amplitude. The
algorithm computes the dominant orientation as the mean unit normal of all scout vertices and
flips the sign of any vertex whose normal projects negatively onto this dominant direction.
Sign flip is a heuristic that works well for small scouts on a single gyral surface and becomes
increasingly approximate for large scouts spanning multiple cortical folds.

**Atlas (Cortical Parcellation)**
An atlas in Brainstorm is a named, structured collection of scouts that partitions the cortical
surface into non-overlapping regions. Atlases may be user-defined (seed-based), anatomy-based
(imported from FreeSurfer or BrainSuite parcellations), or task-based (defined by functional
activation peaks). Standard atlases such as Desikan-Killiany and Destrieux provide
reproducible region definitions across subjects and studies, enabling group-level network
analysis. The choice of atlas determines the spatial resolution of the connectivity analysis:
finer parcellations (Destrieux 148 regions) provide higher spatial resolution but lower
signal-to-noise per scout compared to coarser parcellations (Desikan-Killiany 68 regions).

**Geodesic Distance (Scout Growth Metric)**
Geodesic distance is the shortest path length between two vertices measured along the surface
of the cortical mesh, as opposed to straight-line distance through 3D space. Scout growth
algorithms use geodesic distance to ensure that the scout expands along the cortical sheet
rather than jumping across sulci to nearby-but-anatomically-distant vertices. The geodesic
distance between two vertices can be substantially larger than their Euclidean distance when
they are on opposite walls of a deep sulcus. This is the correct metric for defining
anatomically coherent scouts.

---

## Pitfalls Specific to Epilepsy Datasets

- **Spike-peak placement bias:** Placing scout seeds at the peak of a source map during an
  interictal spike epoch biases the scout toward the maximum of the source blur function
  rather than the true generator location. In low-SNR epilepsy recordings, the source maximum
  is strongly influenced by the noise floor. Use anatomical priors or atlas regions as the
  primary guide, with source map peaks as secondary confirmation.

- **Ictal contamination of source normalization:** dSPM and sLORETA normalize source estimates
  by noise covariance computed from baseline or empty-room data. If the noise covariance period
  contains ictal or interictal activity, the normalization is corrupted and Z-score values are
  not interpretable. Verify that noise covariance data is free of epileptiform activity before
  computing normalized source estimates.

- **Sign flip failure in dysplastic cortex:** Cortical dysplasia produces abnormal sulcal
  geometry. Large scouts over dysplastic regions may have highly heterogeneous vertex
  orientations, causing sign flip to perform poorly. The number of flipped vertices should be
  logged and inspected; if it exceeds ~30%, consider splitting the scout or using PCA instead
  of Mean.

- **Trial-count dependence of dSPM scout amplitudes:** As noted in Step 3, dSPM Z-scores
  scale with sqrt(N_trials). Comparing scout amplitudes between ictal (few trials) and
  interictal (many trials) conditions using dSPM without trial-count normalization leads to
  systematically incorrect amplitude ratios.

- **Scout function mismatch between interactive and pipeline modes:** The scout function set
  in the Scout panel GUI is silently ignored when running batch processes. Always verify the
  scout function parameter in the Process pipeline configuration, not only in the Scout panel.

- **Atlas-based scouts in post-resection patients:** Standard FreeSurfer parcellations fail in
  regions affected by surgical resection cavities, tumors, or large lesions because the surface
  registration assumes intact anatomy. Scouts imported from a standard atlas in these subjects
  may include vertices that do not correspond to the intended anatomical region. Manual
  inspection of each scout's vertex set against the patient's anatomy is required.

- **HFO analysis requires scout function to preserve amplitude:** Power or RMS scout functions
  are appropriate for HFO band (80-500 Hz) power analysis because they preserve energy
  regardless of sign. Mean aggregation in the HFO band can cause cancellation because HFO
  oscillations in adjacent vertices may be phase-offset, partially canceling when averaged.
  [RESEARCH AND EDUCATION ONLY. HFO analysis for surgical planning is investigational.]

- **SEEG source imaging scout placement:** When SEEG data is used with a source imaging
  pipeline and cortical surface scouts, the spatial resolution of SEEG-based source
  reconstruction is fundamentally limited by electrode spacing (typically 3.5-5 mm between
  contacts). Scouts smaller than the resolution limit of the reconstruction are meaningless;
  scout sizes should be set no smaller than the spatial resolution of the inverse solution,
  which for SEEG is typically an order of magnitude coarser than for ECoG or high-density EEG.

---

## Expert Notes on Brainstorm Implementation

**Scout storage in .mat files:**
Scouts are stored within the cortical surface .mat file in a field called `Atlas`, which is an
array of structures each with fields: `Name`, `Scouts` (an array of scout structures), where
each scout contains: `Vertices` (vertex indices), `Seed` (seed vertex index), `Color`, `Label`,
`Function` (aggregation function string), and `Region` (HLxxx string). This storage design
means scouts are surface-specific — they are tied to the particular surface resolution and
mesh used during their creation. If the surface is resampled to a different resolution,
scouts must be re-projected using the atlas projection tools.

**Pipeline scout function override:**
When using Brainstorm's process pipeline to compute connectivity or time-frequency measures
from scouts, the aggregation function in the pipeline parameters overrides the function stored
in each scout structure. This is a deliberate design choice that allows batch processing to
apply a uniform function regardless of per-scout settings. Users must be aware that the
scout-level function is only used during interactive display and extraction, not during
pipeline execution. This is documented in Brainstorm but frequently overlooked.

**Absolute vs. relative display mode:**
The Absolute/Relative display toggle in the Scout panel affects only visualization and
interactive extraction, not saved results. Absolute mode computes `abs(ScoutFunc(sources))`
for constrained models and `norm(ScoutFunc(Sx), ScoutFunc(Sy), ScoutFunc(Sz))` for
unconstrained models. This mode is useful for visualizing activity magnitude regardless of
sign but should not be used as input to connectivity analyses that depend on signal polarity
or phase information (e.g., coherence, Granger causality).

**FreeSurfer atlas import accuracy:**
The accuracy of FreeSurfer atlas import depends on the surface registration quality between
the subject's individual surface and the FreeSurfer template. Brainstorm uses an intermediate
resampling step to map FreeSurfer parcellation labels onto its internal surface representation.
For subjects with good-quality T1 MRI and typical brain anatomy, this mapping is generally
accurate. For subjects with enlarged ventricles, extensive periventricular lesions, or post-
surgical anatomy, the registration may be unreliable and atlas-based scouts should be
manually inspected vertex by vertex.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All claims about seizure onset zone identification, presurgical evaluation, and surgical
outcomes are for research and educational context only. No output from this system constitutes
clinical guidance or replaces comprehensive evaluation by an epilepsy team.
