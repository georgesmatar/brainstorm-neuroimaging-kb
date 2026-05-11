---
agent: connectivity-expert
source_tutorial: explorerecordings
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 17 — Visual Exploration of Brainstorm Recordings

## Connectivity Analysis Context

Tutorial 17 is a visualization and data-navigation tutorial. It does not compute any
connectivity metric directly. However, the skills practiced here — reading sensor
topographies, interpreting spatial amplitude patterns, selecting time windows, and
inspecting multi-channel waveforms — are foundational prerequisites for every
connectivity analysis pipeline. Connectivity metrics are computed on time-series data,
and the quality of those metrics depends entirely on the analyst's ability to visually
identify and exclude artifacts, recognize oscillatory bursts, and delineate windows of
interest. This enrichment document therefore addresses:

1. What connectivity-relevant features are visible in raw or averaged sensor recordings.
2. Why the visualization decisions made in this tutorial propagate forward into
   connectivity estimates.
3. How volume conduction and the common reference problem manifest visually and what
   that implies for downstream coherence or PLV analyses.
4. How the concepts of sensor topography and 2D layout connect to graph-theoretic
   formulations of brain networks.

---

## Step-by-Step Expert Notes

### Step 1: Display 2D/3D Sensor Topography

**Connectivity perspective.**
Sensor topographies display the instantaneous spatial distribution of electric potential
(EEG) or magnetic field (MEG) across the sensor array. From a connectivity standpoint,
this map encodes information about synchrony between neural sources, but it does so
implicitly and ambiguously. Two regions with high coherence will tend to show
co-varying amplitude patterns across sensors positioned above them, but the converse is
not true: spatially broad or smooth topographies can result from a single strong dipolar
source rather than synchronized activity across multiple regions.

The colormap at any given time point is a snapshot of:

    V(t) = L · s(t)

where V(t) is the N-sensor voltage vector, L is the N-source lead field matrix (forward
model), and s(t) is the M-source activity vector. Because L mixes contributions from all
active sources into every sensor, spatial correlations visible on the topographic map
are not direct evidence of functional connectivity.

**Volume conduction note (critical for EEG).**
Volume conduction is the passive spread of electric currents through the conductive
tissues of the head. It creates a fundamental problem for connectivity analysis:
a single active dipolar source will produce correlated (in fact, perfectly synchronous)
signals at multiple electrodes with zero phase lag. When coherence or PLV is subsequently
computed between those channels, the result will be inflated even though there is no
genuine interaction between two separate neural populations.

Visual sign of volume conduction in topography: a spatially smooth, broad, bilaterally
symmetric activation pattern that does not respect anatomical boundaries. If you see
this pattern on the topographic map, any pairwise sensor-level coherence values computed
for this time segment will be suspect.

Countermeasures available downstream:
- Imaginary coherence: Im(C_xy(f)) — uses only the imaginary part of the cross-spectrum,
  which is zero for zero-lag (volume-conduction) coupling and non-zero only for
  genuinely time-lagged interactions.
- Phase-Lag Index (PLI): PLI = |<sign(Im(C_xy(t)))>| — similarly immune to zero-lag
  interactions.
- Source-level connectivity: project sensor data to source space first (Tutorials 20-23),
  then compute connectivity between source time series. This does not fully eliminate
  volume conduction leakage but substantially reduces it.

**Common reference note (critical for EEG).**
The sensor topography is computed relative to a reference electrode or reference
scheme. All EEG connectivity metrics inherit this reference dependency. A common
reference electrode shared by two channels creates a mathematical correlation between
them that is not physiological. Visual inspection of the topographic map will show
artificially reversed polarity at the reference site. Before computing coherence or PLV,
re-referencing to average reference or computing a Laplacian (current source density)
reduces this artifact.

**Epilepsy network application.**
In pre-surgical epilepsy evaluation, the spatial topography of interictal epileptiform
discharges (IEDs) reveals the field maximum, which can approximate the location of the
irritative zone. Research suggests that IEDs with broad, bilateral, or multimodal
topographies indicate widespread irritative networks rather than focal zones, which is
associated with poorer surgical outcomes [CITATION NEEDED: systematic review of IED
topography and surgical outcome]. Topographic inspection is therefore the entry point
for network characterization, even though it is not itself a connectivity measure.

**Graph theory integration.**
The sensor array as a whole can be conceptualized as a graph where nodes are sensors
and edges are connectivity weights (coherence, PLV, etc.) between pairs. The topographic
map does not define this graph, but it helps the analyst decide which time windows and
frequency bands to use when computing the edge weights. Poorly chosen windows
(e.g., containing movement artifacts visible as high-amplitude broad topographic
transients) will produce spurious edges in the connectivity graph.

---

### Step 2: Use Magnetic Interpolation

**Connectivity perspective.**
Magnetic interpolation reconstructs MEG fields on a high-resolution virtual surface
using a two-step process: (1) an inverse problem estimates source activity from the
measured sensor data, and (2) a forward problem re-computes what those sources would
produce at a denser virtual sensor array. This is a display-only operation — it does
not change the underlying data — but it is conceptually the same pipeline used in
source-level connectivity analysis.

The mathematical identity underlying both is:

    s_est(t) = W · V(t)      [inverse step, W is the inverse operator]
    V_dense(t) = L_dense · s_est(t)   [forward re-projection onto dense surface]

This two-step transform is lossy: the inverse problem is ill-posed and W introduces
regularization bias. Connectivity metrics computed on V_dense would therefore reflect
both genuine source dynamics and inverse-problem assumptions.

**Volume conduction note.**
Magnetic interpolation does not mitigate volume conduction; it redistributes sensor
values according to physics-based assumptions. A spurious coherence pattern caused by
volume conduction at the original sensors will appear in the interpolated surface as
well, possibly with different spatial extent.

**Epilepsy network application.**
Smoother MEG field maps produced by magnetic interpolation make it easier to identify
the sign reversal (field extremum) associated with an epileptiform dipole. This is
relevant to dipole fitting workflows, where the source of a spike is localized and then
used as a node in a connectivity network. [EXPERT NOTE: Dipole fitting is a separate
analysis not covered in this tutorial; see Tutorial 22 on source estimation.]

---

### Step 3: Use 2D Layout View

**Connectivity perspective.**
The 2D Layout view is the most connectivity-informative visualization in this tutorial.
It displays all channel time series simultaneously at their spatial positions. This
view enables the analyst to visually assess several connectivity-relevant phenomena:

1. **Phase relationships between channels.** If two traces peak simultaneously
   (zero-lag co-activation), this is consistent with volume conduction or a single
   common source driving both channels. True functional connectivity often manifests as
   a consistent lead-lag relationship between channel waveforms (channel A peaks
   slightly before channel B), which is a qualitative precursor to the Granger causality
   or PDC analyses performed in later processing stages.

2. **Propagation of epileptiform discharges.** In SEEG recordings of seizures or in
   scalp EEG during ictal activity, the 2D layout allows visual tracking of the
   spatiotemporal propagation of the discharge from one cluster of channels to another.
   This propagation is the phenomenological substrate of what directed connectivity
   measures (Granger, DTF, PDC) quantify mathematically.

3. **Oscillatory coherence bands.** Rhythmic activity visible across many channels at
   the same frequency (e.g., alpha spindles during rest, beta bursts, theta oscillations)
   is the substrate of coherence. Channels with visually synchronized oscillations will
   tend to show high coherence in the corresponding frequency band. Channels with
   oscillations that are visually out of phase will tend to show high PLI but low raw
   coherence.

4. **Identification of bad channels.** Channels with flat lines, excessive noise, or
   disconnected artifacts must be excluded before connectivity analysis. A bad channel
   included in a connectivity matrix will produce a column and row of unreliable values
   that can distort graph metrics.

**Volume conduction note.**
In scalp EEG, adjacent channels in the 2D layout will always show high visual
similarity due to volume conduction. Do not interpret visual co-activation of
neighboring electrodes as evidence of connectivity. The spatial scale at which
decorrelation begins (roughly the inter-electrode distance scale at which signals
start to diverge) is the lower spatial bound below which no genuine connectivity
inference is possible from sensor-level data.

**Epilepsy network application.**
Research on epileptic networks uses the visual inspection of 2D layout traces as a
first-pass tool to identify the seizure onset zone (SOZ) candidate channels — those
where ictal activity begins before propagating to others. Studies report that channels
showing early, low-amplitude, high-frequency onset activity precede the high-amplitude
slow discharge in later-recruited regions [CITATION NEEDED: Bartolomei et al.,
Epileptogenicity Index papers]. This visual pattern motivates the quantitative
Epileptogenicity Index (EI) metric.

**Graph theory integration.**
If the analyst uses the 2D layout to manually classify channels as "early onset",
"late propagation", or "uninvolved", this is an informal node classification in a
network sense. Formal hub detection (betweenness centrality, degree) automates and
quantifies this classification. The graph for epilepsy network analysis is typically
defined as:

- Nodes: EEG/SEEG electrode contacts (or brain regions after source projection)
- Edges: pairwise connectivity weights (coherence, PLV, wPLI, Granger F-statistic)
  computed over a defined time window and frequency band
- Edge threshold: often applied to binarize the graph before computing metrics

The 2D layout inspection determines which time window to use as the basis for edge
weight computation.

---

### Step 4: Time Selection and Export

**Connectivity perspective.**
The time window selected for connectivity analysis is one of the most consequential
analytical decisions in the entire pipeline. Connectivity metrics are estimated from
finite-length time series, and their statistical properties are determined by the
window length relative to the oscillation period and the sampling rate.

Key relationships:

- **Spectral resolution:** For a window of length T seconds, the frequency resolution
  is delta_f = 1/T Hz. A 1-second window gives 1 Hz spectral resolution; a 250 ms
  window gives 4 Hz resolution. Narrow-band connectivity metrics (coherence in the
  alpha band, 8-13 Hz) require sufficient spectral resolution to separate the band
  of interest from adjacent bands.

- **Stationarity assumption:** Most connectivity metrics (coherence, PLV, Granger)
  assume that the underlying process is wide-sense stationary over the analysis window.
  Seizure activity is by definition non-stationary. Selecting a window that spans
  the ictal transition violates stationarity and produces unreliable connectivity
  estimates. Visual inspection in the 2D layout (Step 3) is the practical tool for
  identifying stationary segments.

- **Epochs vs. continuous data:** Coherence computed from a single long epoch and
  coherence computed as the average across many short epochs (multi-taper or Welch
  method) differ in variance. More epochs reduce variance but require stationarity
  across epochs. This tutorial's time selection tool enables extraction of individual
  windows; for connectivity analysis, many such windows are typically extracted and
  averaged.

- **Bias-variance tradeoff:** Longer windows yield lower-variance coherence estimates
  but are more likely to violate stationarity. A practical guideline is to use windows
  of at least 2-5 times the period of the lowest frequency of interest (e.g., for
  delta-band connectivity at 1 Hz, windows of at least 2-5 seconds).

**Epilepsy network application.**
Window selection is critical for distinguishing interictal, pre-ictal, ictal, and
post-ictal connectivity states. Research suggests that functional connectivity patterns
change substantially across these states, with ictal networks showing increased
long-range synchrony and interictal networks showing more localized hub structures
[CITATION NEEDED: specific papers on state-dependent connectivity in epilepsy].
Misidentifying the state from which a window is drawn will contaminate connectivity
estimates.

**Limitations.**
Exporting a single averaged time segment to MATLAB for external connectivity analysis
loses the trial-to-trial variability needed to compute robust coherence estimates.
Connectivity analyses should ideally use many non-overlapping or minimally overlapping
windows, not a single averaged segment.

---

### Step 5: Capture Snapshots and Create Movies

**Connectivity perspective.**
This step is primarily a documentation and communication tool. From a connectivity
standpoint, temporal movies of topographic maps are qualitative visualizations of the
propagation dynamics that connectivity measures quantify. A movie of seizure spread
across a topographic map is the phenomenological counterpart to a directed connectivity
graph showing information flow.

[EXPERT NOTE: Movies of topographic maps are useful for communicating results but
should not be used as a substitute for quantitative connectivity analysis. Visual
inspection of propagation can be misleading because the topographic map reflects
a mixture of source contributions and is dominated by the strongest source at each
time point, regardless of propagation direction.]

**Epilepsy network application.**
Contact sheets showing topographic evolution across an IED can be submitted as
supplementary material in publications characterizing epileptiform networks. The
temporal sequence of field maxima across a contact sheet provides a visual narrative
consistent with (or inconsistent with) the quantitative connectivity network inferred
from the same data.

---

### Step 6: Edit Figures with MATLAB Tools

**Connectivity perspective.**
This step has no direct connectivity computation relevance. It is noted here only
to flag that when preparing connectivity matrices (e.g., coherence matrices displayed
as heatmaps, connectograms, or graph visualizations), MATLAB figure editing tools
can be used to improve the publication quality of connectivity result figures.

For connectivity-specific visualizations not covered in this tutorial, analysts
typically use external tools or Brainstorm's connectivity display modules introduced
in later tutorials (e.g., the coherence matrix viewer, the graph connectivity display).

---

## Key Connectivity Concepts Introduced (Indirectly) by This Tutorial

| Concept | Formula / Definition | Limitations | Epilepsy Use |
|---|---|---|---|
| Sensor-level synchrony (visual) | Co-activation of channel traces in 2D layout | Cannot distinguish true connectivity from volume conduction or common source | Visual identification of IED propagation; SOZ candidate ranking |
| Volume conduction artifact | Zero-lag correlation of sensor signals due to passive spread of current through head tissues | Inflates coherence and PLV; immune metrics: Im(C_xy), PLI, wPLI | Differentiating genuine SOZ from referential spread |
| Common reference artifact | Shared reference electrode introduces mathematical correlation between channels | Can be reduced by average reference or Laplacian re-referencing | Affects all pairwise sensor-level metrics if not corrected |
| Stationarity assumption | Required by coherence, PLV, Granger; violated during seizures and state transitions | Window selection must respect state boundaries | Requires careful delineation of ictal, pre-ictal, interictal windows |
| Spectral resolution | delta_f = 1/T for a window of length T seconds | Short windows give poor frequency resolution; long windows risk non-stationarity | Must be sufficient to resolve delta, theta, alpha, gamma bands used in epilepsy connectivity |
| Topographic field maximum | Sensor with highest amplitude at IED peak | Not a reliable SOZ localizer on its own; depends on reference and source depth | First-pass visual approximation to SOZ before quantitative EI analysis |

---

## Multimodal Connectivity Integration Notes

Tutorial 17 operates entirely at the sensor level. The visualizations produced here
are the input layer to a multimodal connectivity pipeline:

1. **Sensor topography → Source estimation (Tutorials 20-23):** The dipolar field
   patterns visible in topographic maps motivate source projection. Source-level time
   series (scouts, Tutorial 23) become the nodes of a connectivity graph with
   substantially reduced volume conduction contamination compared to sensor-level nodes.

2. **Time window selection → Connectivity computation:** The windows identified
   visually in Tutorial 17 become the input epochs for coherence, PLV, and Granger
   analyses. The quality of connectivity estimates is bounded by the quality of this
   window selection.

3. **2D layout propagation patterns → Directed connectivity:** Visual lead-lag
   relationships between channel waveforms motivate the use of directed connectivity
   measures (Granger causality, PDC, DTF). These measures formally test whether the
   information flow visible qualitatively in the 2D layout is statistically robust.

4. **Sensor-level connectivity → Structural connectivity comparison:** Once
   functional connectivity is computed (coherence matrix, PLV matrix), it can be
   compared with structural connectivity derived from DTI tractography (Tutorial scope:
   mri-dti-expert). Brain region pairs with strong structural connections (high FA,
   high streamline count) are expected to show higher functional connectivity at rest,
   providing a structure-function validation step.

5. **Graph construction:** The connectivity matrix computed from sensor or source
   time series becomes the adjacency matrix of a brain network graph. Nodes are
   channels or regions; edge weights are connectivity values; graph theory metrics
   (degree, betweenness centrality, clustering coefficient, characteristic path length,
   small-world index) characterize the network topology. The visual inspection skills
   of Tutorial 17 determine the quality of the data that underlies this graph.

---

## Limitations of Sensor-Level Visual Inspection for Connectivity Research

The following limitations are intrinsic to the visualization-only workflow of Tutorial 17
and must be addressed in downstream connectivity analyses:

- **Source mixing:** Every sensor records a weighted sum of all active sources. Visual
  co-activation does not imply connectivity between two regions.
- **Volume conduction dominance:** For scalp EEG, the strongest factor determining
  inter-sensor similarity is anatomical proximity, not genuine neural coupling.
- **Reference dependency:** All potential measurements are relative; the "true" reference-free
  potential is not directly measurable.
- **Observer bias:** Manual window selection and visual propagation assessment are
  subjective. Different analysts may delineate different ictal onset times from the same
  2D layout, producing different connectivity estimates.
- **Limited spatial resolution:** The density of the sensor array determines the spatial
  resolution of the topographic map. High-density arrays (128-256 channels) provide
  better spatial sampling but increase the number of pairwise connectivity computations
  combinatorially (N*(N-1)/2 pairs).

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
Clinical interpretation requires integration with complete clinical evaluation by
qualified neurological teams.
