---
agent: connectivity-expert
source_tutorial: channelfile
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 4 — Channel File / MEG-MRI Coregistration

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics discussed below are research tools, not diagnostic instruments.

---

## Connectivity Analysis Context

Tutorial 4 deals with channel file management, sensor-anatomy coregistration, and electrode
configuration. At first glance it appears to be a housekeeping tutorial, but every decision
made here — sensor type classification, reference electrode assignment, SEEG electrode group
labeling, coregistration accuracy, and run-to-run head position handling — propagates forward
into every connectivity analysis performed on the data. This tutorial is the configuration
layer on which all subsequent functional and structural connectivity measurements rest.

The three connectivity-critical themes are:

1. **Reference electrode configuration** — determines whether sensor-level EEG connectivity
   estimates are interpretable or artifactually inflated.
2. **SEEG bipolar vs. referential montage** — a channel file decision that fundamentally
   changes the spatial specificity and volume-conduction susceptibility of iEEG connectivity.
3. **Sensor-level vs. source-level connectivity** — coregistration accuracy gates the
   feasibility and reliability of source-projected connectivity estimates.

---

## Step-by-Step Expert Notes

### Step 1: Presentation of the Experiment

**Connectivity perspective:** The auditory oddball paradigm (standard 440 Hz / deviant 554.4 Hz
beeps, two 6-minute runs at 600 Hz) provides a resting-like baseline between trials that is
commonly exploited for inter-regional synchrony analysis. The 0.7-1.7 s random inter-stimulus
interval is long enough to allow phase-connectivity estimates (PLV, PLI) to be computed in
short windows, but short enough that stationarity assumptions must be verified before applying
autoregressive models (Granger causality, PDC, DTF).

**Volume conduction / reference note:** The tutorial dataset uses a CTF 275 axial gradiometer
MEG system. Crucially, MEG gradiometers do not use a common reference electrode and are
largely immune to the volume conduction problem that plagues EEG connectivity. This makes the
tutorial dataset a relatively clean starting point for sensor-level connectivity, provided
environmental noise has been removed by CTF gradient compensation (MegRefCoef).

**Epilepsy network application:** Indirect at this step. However, the data management
principles (two-run structure, noise recording) directly mirror interictal and ictal epilepsy
monitoring sessions where connectivity is computed separately for baseline and seizure periods.

---

### Step 2: Link Raw Files to Database

**Connectivity perspective:** The decision to use "Review raw file" (link, no copy) vs.
"Import MEG/EEG" (copy epochs) determines data access patterns for connectivity computations.
Connectivity analyses on long continuous recordings — particularly relevant for resting-state
functional connectivity and epilepsy interictal network analysis — require the Review workflow
so that sliding-window or event-triggered connectivity can be applied to the full raw timeline.
Importing only epochs is appropriate for event-related connectivity (e.g., trial-by-trial PLV)
but discards interictal information between epochs.

**Expert note:** [EXPERT NOTE: For resting-state or interictal connectivity analysis, always
link the full continuous file via "Review raw file" rather than importing short epochs. Once
data are imported as fixed-length epochs, the continuous temporal context required for
autoregressive model estimation (MVAR, used by PDC and DTF) is lost unless epochs are
concatenated carefully with explicit handling of boundary artifacts.]

**Epilepsy network application:** Multi-run datasets in epilepsy monitoring require careful
tracking of which run corresponds to which clinical state (interictal, pre-ictal, ictal,
post-ictal). Each state yields a distinct functional connectivity network topology. Mixing
states within a single analysis run confounds network estimates.

---

### Step 3: Automatic Registration — Fiducials

**Connectivity perspective:** MEG-MRI coregistration is the prerequisite for source-level
connectivity analysis. When connectivity is computed between anatomically labeled brain regions
(parcels, scouts), the accuracy of those region-of-interest definitions depends entirely on
how accurately MEG sensor coordinates are mapped to MRI anatomy.

**Formula — rigid body registration:**

```
minimize over R, T:  sum_i || R * f_MEG_i + T - f_MRI_i ||^2
```

where R is a 3x3 rotation matrix, T is a 3x1 translation vector, f_MEG_i are digitized
fiducial coordinates in MEG helmet space, and f_MRI_i are fiducial coordinates marked in MRI
space. The solution is a rigid body transformation (no scaling, no shear).

**Coregistration error propagation into connectivity:**

A coregistration error of 1 cm at the sensor level translates to displacement of source
dipoles that can exceed 1 cm at cortical depth, depending on head model type. For source-level
connectivity between adjacent parcels (e.g., hippocampus vs. parahippocampal gyrus, which may
be separated by only 1-2 cm), a 1 cm coregistration error can render parcel-level connectivity
estimates unreliable. [UNCERTAIN: The exact error propagation function depends on head model,
regularization strength, and source depth — no single quantitative rule applies universally.]

**Epilepsy network application:** Research suggests that source localization error of the order
of 1 cm is clinically meaningful in epilepsy pre-surgical planning, where the seizure onset
zone may be confined to a few cubic centimeters of cortex. For connectivity-based SOZ
identification, coregistration accuracy directly limits spatial resolution of hub detection.

---

### Step 4: Automatic Registration — Head Shape Refinement (ICP)

**Connectivity perspective:** ICP-based refinement reduces registration error from
approximately 1 cm (fiducial-only) to a few millimeters. For connectivity analysis, this
improvement matters most in two scenarios:

1. **Source-level connectivity between adjacent brain regions** — millimeter-level precision
   is needed to correctly assign source activity to parcels without cross-contamination.
2. **Beamformer-based connectivity** (LCMV, DICS) — beamformer spatial filters are sensitive
   to the forward model accuracy; coregistration errors degrade filter orthogonality and
   introduce spurious zero-lag connectivity between neighboring sources.

**Formula — ICP:**

```
minimize over R, T:  sum_i || R * p_i + T - q_i ||^2
```

where p_i are digitized head points, q_i are the nearest points on the MRI head surface,
iterated until convergence. Point correspondences are updated at each iteration.

**Limitations:**
- ICP converges to local minima; a poor fiducial initialization can produce a locally optimal
  but globally incorrect registration.
- Head points on soft tissue (nose tip, ear lobes) introduce systematic bias because soft
  tissue position is not captured accurately by the MRI head surface mesh.
- Defaced MRI images lack the facial surface, making ICP unreliable for head points anterior
  to the nasion unless those points are removed prior to fitting.

**Expert note:** [EXPERT NOTE: Some research groups report that even after ICP refinement,
residual coregistration error of 3-5 mm is common with standard Polhemus digitization. For
high-precision source connectivity studies, electromagnetic tracking with continuous head
position monitoring (e.g., HPI coils in CTF systems) provides better run-averaged
coregistration than post-hoc ICP.]

---

### Step 5: Display Sensors

**Connectivity perspective:** The visual quality check at this step (helmet outside head
surface, no intersection) is the gateway criterion before any source-level connectivity
analysis can begin. A failed registration that passes visual inspection — appearing close but
not accurate — will produce source estimates with correct topology but incorrect anatomy,
systematically misassigning connectivity to wrong parcels.

**Graph theory integration:** Node definition is the first step in any graph-theoretic
connectivity analysis. If nodes are defined as cortical parcels (scouts), their spatial
accuracy depends on coregistration. If nodes are sensor positions (sensor-level graph
analysis), their stability across sessions depends on the reproducibility of helmet placement.
Sensor displacement between runs (see Step 7) creates non-stationarity in the sensor-level
graph structure that is not present in source-level analyses.

---

### Step 6: Manual Registration

**Connectivity perspective:** Manual registration is a last resort that introduces
investigator subjectivity into the coregistration. For multi-session or multi-subject
connectivity studies, inter-operator variability in manual adjustment can introduce systematic
differences in sensor-to-anatomy alignment that mimic connectivity differences. Groups
performing manual registration should document and quantify post-adjustment residual error
using the head points distance metric.

**Limitations:**
- No automated ICP refinement is performed after manual adjustment in the standard Brainstorm
  workflow [UNCERTAIN: whether a manual adjustment followed by a second ICP pass is supported
  in Brainstorm; this should be verified against current Brainstorm documentation].
- Manual adjustments are difficult to reproduce across analysts, reducing analysis
  reproducibility for connectivity studies requiring consistent parcel definitions.

---

### Step 7: Multiple Runs and Head Positions

**Connectivity perspective:** This step is directly relevant to functional connectivity
analysis when data from multiple runs must be combined. Three scenarios arise:

**Method 1 (analyze runs separately):** Compute connectivity independently for each run and
pool estimates across runs. This is the safest approach for connectivity because each run uses
the correct sensor-anatomy alignment. The cost is reduced statistical power per run.

**Method 2 (ignore small movements, < 1 cm):** Treating both runs as if recorded in the
same head position introduces a known but small source of error. For sensor-level connectivity
this is acceptable when displacement is sub-centimeter. For source-level connectivity the
impact depends on head model sensitivity.

**Method 3 (co-register MEG runs, < 2 cm):** The tutorial itself flags that this method
"does not work correctly with different SSP projectors across runs." SSP projectors are
stored in the channel file and are critical for artifact-free connectivity analysis. Applying
incompatible SSP projectors to combined data can introduce artifactual components that
masquerade as connectivity. This method should be avoided for connectivity analyses until
its implementation is verified.

**Expert note:** [EXPERT NOTE: Head movement between runs creates a non-stationarity in the
sensor-level connectivity matrix because the forward model changes between runs. For
autoregressive connectivity measures (Granger, PDC, DTF) that assume a stationary MVAR model,
combining runs without correcting for head movement violates model assumptions and may produce
artifactual directed connectivity. Run-by-run analysis with subsequent meta-analytic pooling
is the most defensible approach for directed connectivity studies.]

**Epilepsy network application:** In epilepsy monitoring with multiple ictal runs, head
position differences between a pre-ictal baseline run and an ictal run could confound
seizure-related connectivity changes with movement-related changes in sensor projections.
Careful head position documentation and run-level analysis are essential.

---

### Step 8: Edit Channel File

**Connectivity perspective:** This is the most directly connectivity-relevant step in the
tutorial. Channel type assignment, grouping, and — for EEG data — the implicit reference
electrode configuration determine what connectivity measures are valid at the sensor level.

#### EEG Reference Electrode Effects on Connectivity

For scalp EEG (not the MEG tutorial dataset, but applicable when this workflow is extended
to EEG), the reference electrode configuration introduces systematic bias into all sensor-level
connectivity measures. The key effects are:

**Common reference bias:**

When all EEG channels share a single physical reference (e.g., Cz, linked mastoids), any
electrical activity at the reference site is subtracted from every channel. Two channels that
are otherwise uncorrelated will appear correlated if the reference contributes amplitude to
both. This inflates coherence, PLV, and AEC for all channel pairs.

The coherence between channels i and j under a common reference is:

```
C_ij^ref = Cov(x_i - x_ref, x_j - x_ref) / sqrt(Var(x_i - x_ref) * Var(x_j - x_ref))
```

The reference term x_ref contributes to every off-diagonal element of the coherence matrix,
creating a systematic bias that cannot be distinguished from true brain connectivity without
additional information about reference electrode activity.

**Solutions available in Brainstorm's channel file context:**

1. **Average reference:** Re-referencing all channels to the average of all channels reduces
   (but does not eliminate) common reference bias. The residual bias depends on the number
   of channels and the spatial distribution of sources. Brainstorm supports average
   re-referencing in the preprocessing pipeline.

2. **Bipolar reference (for EEG and SEEG):** Subtracting adjacent channels eliminates common
   reference entirely and provides spatial specificity. This is the standard montage for SEEG
   connectivity analysis (see SEEG section below).

3. **Imaginary coherence:** The imaginary component of complex coherence, Im(C_xy(f)), is
   zero for true zero-lag coupling arising from volume conduction and common reference.
   It therefore provides a reference-robust connectivity estimate. However, it is also blind
   to genuine zero-lag neural synchrony (which exists but is less common than volume-conduction
   artifacts). [CITATION NEEDED: Nolte et al. 2004 for imaginary coherence derivation]

4. **Weighted Phase Lag Index (wPLI):** wPLI = |E[|Im(C_xy)|] * sign(Im(C_xy))| / E[|Im(C_xy)|]
   weights interactions by the magnitude of their imaginary component, providing a
   bias-corrected estimator relative to PLI. For large N, wPLI is less sensitive to
   noise-floor bias than PLI. [CITATION NEEDED: Vinck et al. 2011 for wPLI]

**Channel type classification affects reference handling:**

When channel types are incorrectly assigned (e.g., EOG channel saved as EEG type), the
artifact channel participates in average reference computation and in connectivity matrices,
introducing large artifactual correlations. Correct channel type assignment (Step 8) is
therefore a prerequisite for valid connectivity estimation.

#### SEEG Bipolar Montages for Connectivity

SEEG electrode groups defined in the channel file (one group per depth electrode shaft)
form the organizational basis for constructing bipolar montages. In the bipolar montage,
connectivity is computed between adjacent contact pairs (A1-A2, A2-A3, ...) rather than
between individual contacts referenced to a distant electrode.

**Why bipolar SEEG has fundamental connectivity advantages:**

Bipolar subtraction approximates a spatial derivative along the electrode shaft, which:

1. **Eliminates volume-conducted common components:** Activity from distant sources contributes
   similarly to both contacts of a bipolar pair, so the difference cancels the distant
   component. This is the iEEG analog of imaginary coherence for scalp EEG.

2. **Provides millimeter-scale spatial resolution:** Bipolar contacts sample a cortical column
   of approximately 3-5 mm in diameter (typical SEEG contact spacing), compared to the
   centimeter-scale spread of a referential SEEG signal.

3. **Reduces spurious connectivity from white matter contacts:** Referential SEEG contacts
   located in white matter still pick up volume-conducted cortical signals; bipolar white
   matter contacts show minimal signal and thus minimal spurious connectivity.

**Limitations of bipolar SEEG connectivity:**

- Bipolar montage is insensitive to activity that is identical between adjacent contacts
  (common-mode signal). This means connectivity due to large-amplitude, spatially diffuse
  activity (e.g., generalized slowing) is suppressed — which can be a feature or a bug
  depending on the research question.
- Connectivity between non-adjacent bipolar pairs is not directly interpretable as a
  connection between two small cortical regions; it reflects the combined activity of the
  two spatial derivatives.
- SEEG electrode trajectory orientation and contact spacing vary between electrodes and
  implantation centers, making inter-subject and inter-center comparison of bipolar
  connectivity non-trivial. [UNCERTAIN: There is no universally adopted SEEG bipolar
  connectivity normalization standard as of this writing.]

**Channel groups in the channel file and connectivity matrices:**

The IntraElectrodes field in the channel file defines which contacts belong to which electrode
shaft. Brainstorm uses these groups to:

- Color-code SEEG contacts by electrode in 3D visualization
- Construct bipolar montage pairs automatically
- Define the nodes of the SEEG connectivity graph (either individual contacts or bipolar pairs)

[EXPERT NOTE: For graph-theoretic SEEG connectivity analysis, the choice of node definition —
individual referential contacts, bipolar pairs, or anatomically grouped contact clusters —
fundamentally changes the resulting graph topology. Degree centrality and betweenness
centrality of the putative seizure onset zone nodes are sensitive to this choice.
Researchers should justify and report their node definition explicitly.]

---

## Key Connectivity Concepts Introduced

| Metric | Formula | Assumptions | Limitations | Epilepsy Use |
|--------|---------|-------------|-------------|--------------|
| Coherence | C_xy(f) = \|S_xy(f)\|^2 / (S_xx(f) * S_yy(f)) | Stationarity, linearity | Common reference inflates; volume conduction produces zero-lag spurious coherence | Interictal and ictal network synchrony; frequency-band-specific coupling between SOZ and propagation zones |
| Imaginary Coherence | Im(C_xy(f)) = Im(S_xy(f)) / sqrt(S_xx(f) * S_yy(f)) | Stationarity | Blind to true zero-lag synchrony; reduced sensitivity vs. full coherence | Reference-robust interictal connectivity in scalp EEG epilepsy studies |
| PLV | \|<e^{i(phi_x(t) - phi_y(t))}>_t\| | Phase stationarity within window | Volume conduction; common reference; amplitude-independent so ignores signal strength | Seizure onset detection; propagation network mapping |
| wPLI | \|E[\|Im(C_xy)\|] * sign(Im(C_xy))\| / E[\|Im(C_xy)\|] | Non-zero-lag interactions | Less sensitive to weak interactions than full PLV | Less biased interictal network estimation in scalp EEG |
| AEC (Amplitude Envelope Correlation) | Pearson(envelope_x, envelope_y) after Hilbert transform | Slow amplitude fluctuations are the signal of interest | Less sensitive to volume conduction than PLV; can reflect hemodynamic rather than electrophysiological coupling when used with MEG source envelopes | Resting-state network comparisons between epilepsy patients and controls |

---

## Sensor-Level vs. Source-Level Connectivity: The Core Tradeoff

Channel file configuration in Tutorial 4 gates the downstream choice between sensor-level
and source-level connectivity analysis. This is the most consequential methodological
decision in the entire connectivity pipeline.

### Sensor-Level Connectivity

**Definition:** Connectivity computed directly between channel time series (MEG sensor signals
or EEG electrode voltages) without prior source localization.

**Graph definition for sensor-level analysis:**
- Nodes: individual sensors or electrode contacts (N = 275 for CTF MEG; variable for EEG/SEEG)
- Edges: pairwise connectivity metric (coherence, PLV, etc.)
- Weights: connectivity metric value

**Advantages:**
- No assumptions about source model, head model, or source space
- Computationally simpler
- Directly reproducible: sensor positions are objective measurements

**Disadvantages:**
- EEG is heavily contaminated by common reference and volume conduction artifacts
  (see reference section above)
- MEG sensor-level connectivity mixes contributions from multiple underlying brain sources;
  two sensors may appear connected because they both pick up the same deep source
- Sensor topology changes with head movement (see Step 7); cannot be directly compared
  across subjects with different head sizes or electrode placements
- Not anatomically interpretable without source localization

### Source-Level Connectivity

**Definition:** Connectivity computed between time series of reconstructed source dipoles,
typically after projecting sensor data through an inverse solution (minimum norm, beamformer,
LCMV, DICS).

**Graph definition for source-level analysis:**
- Nodes: brain parcels or regions of interest (defined by atlas scouts in Brainstorm)
- Edges: pairwise connectivity between parcel representative time series
- Weights: connectivity metric value

**Advantages:**
- Anatomically interpretable: nodes correspond to brain regions
- Comparable across subjects using standard atlases (Desikan-Killiany, AAL, etc.)
- Beamformer approaches (DICS) partially suppress volume conduction at source level

**Disadvantages:**
- Source leakage: the inverse problem is ill-posed; activity from one brain region contaminates
  neighboring region estimates. This produces spurious connectivity between adjacent parcels
  even when they are independent. This is the source-level analog of volume conduction.
- Coregistration error (Steps 3-4) propagates directly into parcel misassignment
- Regularization choices in the inverse model affect connectivity estimates [UNCERTAIN: the
  magnitude of this effect is not well characterized across all connectivity metrics]
- Requires a head model (forward model), which introduces additional assumptions about
  tissue conductivities and geometry

**Leakage correction in source-level connectivity:**

Several leakage-correction approaches exist for MEG source-level connectivity that are not
required for SEEG but are important for MEG/EEG:

- **Orthogonalization (pairwise or symmetric):** Remove the zero-lag component of one source
  time series that is linearly predicted by the other before computing AEC. Reduces
  leakage-driven zero-lag correlations. [CITATION NEEDED: Hipp et al. 2012 for AEC with
  orthogonalization]
- **Imaginary coherence** (as above): Naturally immune to zero-lag leakage
- **wPLI:** Reduces but does not eliminate leakage effects

[EXPERT NOTE: For SEEG data, source leakage is negligible if bipolar montage is used, because
each bipolar pair has millimeter-scale spatial specificity. This is a key advantage of SEEG
over scalp EEG/MEG for connectivity analysis of focal epileptic networks — SEEG bypasses both
the volume conduction problem and the source leakage problem, at the cost of limited spatial
sampling (only implanted regions are accessible).]

---

## Multimodal Connectivity Integration Notes

Tutorial 4 establishes the channel file as the bridge between functional recordings and
structural anatomy. This bridge is also what enables multimodal connectivity integration:

**Functional-structural connectivity integration:**

- The coregistration established in this tutorial (sensor positions in MRI space) enables
  tractography-based structural connectivity (white matter fiber tracts between parcels,
  derived from diffusion MRI) to be directly compared with MEG/EEG functional connectivity
  in the same parcel space.
- Research suggests that functional connectivity at rest is constrained by structural
  connectivity: parcel pairs connected by strong white matter tracts tend to show higher
  functional coherence. [CITATION NEEDED: Honey et al. 2009 for structure-function coupling]
- For epilepsy network analysis, the combination of SEEG functional connectivity (ictal and
  interictal) with diffusion MRI tractography between implanted electrode sites may help
  characterize the pathways through which seizures propagate — but this remains an
  investigational research approach with variable replication across centers.
  [EXPERT NOTE: Multimodal connectivity integration for epilepsy surgery planning is
  explicitly investigational and should not be used as the sole basis for clinical decisions.]

**SEEG channel file and structural connectivity:**

The IntraElectrodes geometry stored in the channel file (electrode shaft trajectories and
contact positions in MRI space) can be co-registered with tractography streamlines to
quantify structural connectivity between pairs of SEEG contacts. This requires that the
SEEG channel file coregistration (typically CT-to-MRI rigid body alignment, not MEG-to-MRI)
is accurate. Coregistration errors in SEEG implantation localization can misassign contacts
to incorrect anatomical regions, producing erroneous structural-functional connectivity
comparisons.

**MEG sensor-level and SEEG source-level complementarity:**

In patients undergoing both non-invasive MEG evaluation and invasive SEEG monitoring, the
MEG channel file coregistration enables direct comparison of non-invasive and invasive
connectivity estimates in overlapping brain regions. Research suggests MEG source-level
connectivity can approximate SEEG bipolar connectivity in superficial cortex, but agreement
degrades for deep structures (hippocampus, amygdala, insula) where MEG sensitivity is
limited. [UNCERTAIN: The spatial accuracy threshold for meaningful MEG-SEEG connectivity
comparison has not been formally established across centers.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All connectivity-based epilepsy network interpretations require integration with full
clinical evaluation by a qualified multidisciplinary epilepsy team.

---

CONNECTIVITY ENRICHMENT: docs/processed/tutorial-channelfile-connectivity-enriched.md
