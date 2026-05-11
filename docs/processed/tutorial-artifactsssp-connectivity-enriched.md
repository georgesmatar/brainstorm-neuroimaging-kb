---
agent: connectivity-expert
source_tutorial: artifactsssp
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsSsp
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 13 — Artifact Cleaning with SSP

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments. All epilepsy network
claims in this document reflect research literature and are hedged accordingly.

---

## Connectivity Analysis Context

Tutorial 13 covers Signal-Space Projection (SSP), a linear spatial filtering method that
removes artifact subspaces from MEG/EEG recordings. From a connectivity perspective, this
tutorial is foundational rather than directly analytical: SSP preprocessing is a prerequisite
gate that determines the quality of every functional connectivity metric computed downstream.

However, SSP is not connectivity-neutral. The mathematical operation of orthogonal projection
irreversibly modifies the sensor-level covariance structure of the data. This has direct,
often underappreciated consequences for:

1. Sensor-level connectivity measures (coherence, PLV, PLI, AEC) computed before source
   reconstruction.
2. Covariance-based source estimation (beamforming, minimum-norm) used upstream of
   connectivity pipelines.
3. The effective rank of the data, which constrains how many independent sources can be
   resolved.
4. Frequency-band-specific connectivity at and near the cardiac and ocular artifact frequencies.

The sections below address each SSP step in Tutorial 13 from this connectivity perspective.

---

## Step-by-Step Expert Notes

### Step 1: SSP: Heartbeats — Compute Cardiac Projectors

**Connectivity perspective:**

The cardiac projector is defined as:

    P⊥_cardiac = I - U_cardiac · U_cardiac^T

where U_cardiac is the left singular vector(s) associated with the dominant spatial topography
of the magnetocardiogram (MCG). When applied to the sensor time series b(t):

    b_clean(t) = P⊥_cardiac · b(t)

This operation removes one dimension from the sensor space. In connectivity terms, it removes
one column from the covariance matrix's effective rank. For an Nsensors-channel recording,
the post-SSP data matrix has effective rank Nsensors - K, where K is the number of projector
components applied. This rank reduction is a hard mathematical constraint.

**Impact on sensor-level connectivity:**

Coherence, PLV, PLI, and AEC are all computed from cross-spectral or cross-correlation
estimates between sensor pairs. These estimates depend on the cross-covariance structure of
the data. SSP projectors reshape this structure in a specific way:

- The projector introduces structured zeros into the covariance. Sensor pairs that were
  previously connected primarily through the cardiac topography U_cardiac will show reduced
  coherence after SSP, even if some of their coherence was driven by brain sources that
  happened to project onto U_cardiac.
- [EXPERT NOTE: This is a well-known trade-off in SSP-based artifact removal. The orthogonality
  assumption — that brain signals are geometrically orthogonal to the artifact subspace — is
  an approximation. In practice, brain sources with spatial topographies that partially overlap
  the cardiac field pattern will be attenuated by the projector. Attenuation of true brain
  connectivity signal is the primary connectivity-level cost of SSP.]
- [UNCERTAIN: The magnitude of this attenuation has not been systematically quantified for
  MEG connectivity pipelines in general. Its severity depends on the specific dataset geometry,
  the degree of overlap between MCG and brain source topographies, and the number of cardiac
  components removed.]

**Volume conduction and reference note:**

Cardiac artifact is a potent source of spurious sensor-level connectivity. The MCG produces a
spatially correlated field pattern across many sensors simultaneously, inflating coherence and
PLV at cardiac-harmonic frequencies (approximately 1 Hz, 2 Hz, ..., and sometimes broadband
in systolic bursts). SSP cardiac removal is therefore connectivity-positive at cardiac
frequencies: it reduces one major source of spurious synchrony. However, imaginary coherence
and wPLI are less susceptible to this particular problem than magnitude-squared coherence or
PLV, because the cardiac artifact — arriving at near-zero phase lag across sensor pairs —
contributes predominantly to the real part of the cross-spectrum. [EXPERT NOTE: This is one
motivation for preferring imaginary coherence (Im(Cxy)) or wPLI in connectivity analyses that
skip or limit SSP, trading artifact sensitivity for reference-insensitivity.]

**Epilepsy network application:**

In seizure network analysis, cardiac artifact at heartbeat-harmonic frequencies can produce
spurious inter-electrode connectivity peaks that may be misinterpreted as pathological network
synchrony. Research groups studying ictal and interictal MEG connectivity in focal epilepsy
should treat cardiac SSP removal as mandatory before computing any spectral connectivity.
[EXPERT NOTE: The specific frequency range most at risk is the fundamental heart rate and its
harmonics (~1-3 Hz in typical adult resting recordings), which overlaps with the delta and
low-theta bands — frequencies of interest for slow-wave connectivity in epilepsy. Studies
reporting connectivity findings in these bands without cardiac artifact removal should be
interpreted with caution.]

**Graph theory integration:**

In graph-theoretic analyses of MEG functional connectivity networks, nodes correspond to
sensors or reconstructed sources, and edges are weighted by connectivity strength. Cardiac
artifact, if not removed, artificially inflates the degree and clustering coefficient of
sensors with high MCG loading (typically bilateral temporal sensors for MEG axial
gradiometers). This creates phantom hub structure. Cardiac SSP corrects this by flattening
the MCG-driven covariance component, yielding a more anatomically interpretable edge-weight
distribution.

---

### Step 2: Evaluate Cardiac SSP Components

**Connectivity perspective:**

Each PCA component selected for rejection removes one additional dimension from the data's
effective rank. The connectivity implication of component selection is therefore directly
proportional to the number of components selected. Selecting K cardiac components removes K
degrees of freedom from the sensor covariance matrix.

For covariance-based connectivity methods such as amplitude envelope correlation (AEC), which
rely on the Hilbert envelope of band-pass filtered sensor signals, rank reduction at the
sensor level propagates into the envelope covariance. [UNCERTAIN: The quantitative effect of
K-component SSP on AEC versus PLV differs in detail and has not been fully characterized
in published connectivity methods papers to this author's knowledge.]

The visual inspection step is connectivity-critical: selecting component #2 or #3 (which may
represent alpha oscillations) as an artifact to reject would directly suppress true brain
synchrony in the 8-12 Hz band — removing connectivity signal rather than noise. This is
the primary mechanism by which careless SSP can damage connectivity analyses.

**Epilepsy network application:**

For epilepsy MEG pipelines estimating connectivity between candidate seizure onset zone (SOZ)
regions and the rest of the brain, inadvertent rejection of a brain-signal component through
incorrect SSP selection could attenuate the very inter-regional synchrony being studied. Any
claim about connectivity-based SOZ identification should document which and how many SSP
components were applied. [EXPERT NOTE: Published MEG epilepsy connectivity studies rarely
provide this level of methodological detail, which limits cross-study comparability.]

---

### Step 3: SSP: Eye Blinks — Compute Ocular Projectors

**Connectivity perspective:**

The blink projector (component #1) and saccade projector (component #2) each remove one
additional rank from the data. The cumulative effective rank after cardiac (typically 1
component) and ocular (typically 2 components) SSP is Nsensors - 3 for a minimal configuration.

**Shared-variance removal and true connectivity:**

Ocular artifacts produce large-amplitude, temporally correlated signals across frontal and
anterior sensors. This temporal correlation inflates coherence and PLV between anterior
electrode/sensor pairs. More subtly, blink artifact creates a spatially distributed field
that, if present during task-relevant time windows, can drive apparent long-range connectivity
between anterior and posterior sensors (frontal blink topography versus posterior occipital
sensors) — a connectivity pattern that mimics fronto-occipital network organization.

SSP blink removal eliminates this spurious long-range connectivity but simultaneously removes
the shared variance across sensors contributed by the blink. If any brain source contributing
to genuine fronto-occipital connectivity has a spatial projection that partially overlaps the
blink topography (plausible for frontal brain sources), SSP will attenuate that genuine
signal as well.

[EXPERT NOTE: This overlapping-topography problem is more severe for EEG than for MEG.
EEG blink artifacts are much larger relative to brain signals, and the blink dipole (corneal
potential) has a frontal spatial spread that overlaps legitimate frontal brain source
topographies. SSP blink rejection in EEG therefore carries a higher risk of attenuating
genuine prefrontal connectivity signal than in MEG. Independent Component Analysis (ICA)
is often preferred for EEG precisely because it attempts to separate statistically independent
components rather than projecting out a spatial direction, though ICA also has its own
connectivity-level caveats.]

**Volume conduction and reference note:**

Eye blink artifacts have near-zero-phase propagation to adjacent frontal sensors, contributing
to the real part of the cross-spectrum. Imaginary coherence is therefore relatively protected
from blink artifact inflation, providing a partial mitigation strategy if SSP is not applied.
However, imaginary coherence does not fully eliminate the problem because saccade artifacts
can produce transient phase-shifted patterns across sensors. SSP blink and saccade removal
remains advisable for connectivity analyses even when imaginary coherence is used as the
primary metric.

**Epilepsy network application:**

In frontal lobe epilepsy MEG/EEG, ictal and interictal discharges originate in frontal
regions that share spatial proximity with blink artifact topographies. Research suggests that
SSP blink rejection in frontal epilepsy cases carries higher risk of attenuating epileptiform
activity components than in temporal lobe cases. [UNCERTAIN: This is a qualitative inference
from spatial considerations. Empirical data comparing SSP and ICA for frontal epilepsy
connectivity pipelines is limited in the published literature.] Expert review of SSP component
topographies is strongly recommended when the putative SOZ is frontal.

**Graph theory integration:**

Saccade artifacts produce rapid, transient synchronization events that, if not removed, create
artifactual transient edges in dynamic connectivity graphs (e.g., sliding-window coherence
networks). These phantom edges inflate the density and clustering coefficient of anterior
sensor nodes. Saccade SSP removal stabilizes graph-level metrics across time windows.

---

### Step 4: Verify Correction Before Saving

**Connectivity perspective:**

The toggle-on/toggle-off visual verification step in Brainstorm is an implicit check on
connectivity data quality. A well-functioning SSP projector should produce, when toggled on:

1. Elimination of the periodic cardiac peaks in temporal sensors — confirming removal of the
   dominant cardiac-frequency synchrony source.
2. Elimination of large-amplitude blink transients in frontal sensors — confirming removal of
   the dominant blink-driven coherence inflation.
3. Preservation of the ongoing brain signal morphology — confirming that rank reduction has
   not flattened or distorted the residual covariance structure that supports legitimate
   connectivity metrics.

[EXPERT NOTE: The criterion "overall signal morphology preserved" translates, in connectivity
terms, to: the post-SSP data should still show spatially structured covariance. If the
projector has over-fitted the data or if too many components were removed, the residual
covariance will appear spatially flat (all sensors weakly correlated), which will manifest
as uniformly low coherence across all sensor pairs — a red flag that SSP has over-cleaned
the data.]

**Epilepsy network application:**

Simultaneous cardiac artifact and epileptiform discharge (both occurring within the same
[-40, +40] ms window by coincidence) can cause the SSP projector to partially capture the
discharge topography. The verification step should include examination of any intervals where
known interictal activity occurs — if the discharge is noticeably attenuated when the
projector is active, this is evidence of topographic overlap and warrants consideration of
event-exclusion strategies during SSP computation (excluding cardiac events that coincide
with detected spikes). [EXPERT NOTE: Brainstorm's SSP toolbox does not appear to provide
an automated coincidence-exclusion mechanism for this case. Manual curation of events used
for SSP computation may be necessary in high-frequency interictal discharge patients.]

---

### Step 5: SSP: Generic — Advanced Parameter Control

**Connectivity perspective:**

The Generic SSP dialog exposes the frequency band parameter, which has direct connectivity
implications. By bandpass filtering the data before SVD, the computed projector is optimized
for artifact spatial patterns within that frequency band. This has two effects relevant to
connectivity:

1. **Band-specific rank reduction:** Applying a projector computed from a specific frequency
   band selectively removes variance in that band across all sensors, not just the target
   sensors. If the projector is applied to broadband data, it removes the spatial direction
   U_artifact from all frequencies, even though U_artifact was estimated in a limited band.
   [UNCERTAIN: Whether Brainstorm's Generic SSP applies the computed projector only within
   the estimation band or across all frequencies is not explicitly stated in the tutorial
   source. This distinction matters for connectivity analyses spanning multiple frequency bands.]

2. **Alpha contamination and alpha-band connectivity:** The tutorial explicitly warns against
   including 8-12 Hz in the frequency band when targeting eye blinks, because alpha waves
   contaminate the projector. This warning is directly a connectivity warning: a projector
   estimated with alpha content would remove alpha-band coherence from the data, suppressing
   the genuine 8-12 Hz inter-regional synchrony that forms a primary connectivity measure
   in resting-state and task-based brain network studies.

**Connectivity-optimized parameter selection:**

For connectivity research pipelines, the following guidance applies to Generic SSP:

- Cardiac artifact: limit to [1, 40] Hz or use event-windowed approach (the standard
  SSP:Heartbeats preset); the broadband nature of the QRS complex means the projector is
  relatively frequency-agnostic.
- Blink artifact: restrict to [1.5, 9] Hz as the tutorial recommends, specifically to protect
  alpha-band connectivity estimates.
- Saccade artifact: [1, 15] Hz is generally safe for most connectivity bands; confirm that
  component topography is lateral (horizontal eye movement pattern) before accepting.
- [EXPERT NOTE: For research pipelines computing gamma-band (30-80 Hz) or high-gamma/HFO
  connectivity, verify that SSP projectors do not attenuate high-frequency content. Standard
  cardiac and blink projectors estimated from low-frequency windows should have minimal impact
  on gamma connectivity, but this should be empirically checked by comparing covariance
  structure before and after SSP in the target frequency band.]

**Epilepsy network application:**

The Generic SSP dialog's note about using it for interictal discharge topographies
[UNCERTAIN: not stated in source, flagged in concepts file] is of interest in epilepsy network
research. If SSP is applied to remove interictal discharge components from background
connectivity, this would constitute a controversial methodological choice: the interictal
discharge spatial pattern is precisely the signal of interest in epileptogenic network
characterization, and its removal would obscure the connectivity fingerprint of the irritative
zone. This use case requires explicit scientific justification.

---

### Step 6: Storage and Database Management of Projectors

**Connectivity perspective:**

SSP projectors stored in the channel file (ChannelMat.Projector) apply to all recordings
that share that channel file. This has a specific implication for connectivity studies that
compare multiple conditions or sessions:

- If SSP projectors differ between sessions (e.g., different cardiac events available,
  different number of blinks), the effective rank reduction and the specific directions removed
  differ between sessions. Comparing connectivity metrics across sessions cleaned with
  non-identical projectors introduces a structured confound: differences in connectivity
  may reflect differences in the projection operation rather than true neural differences.

- [EXPERT NOTE: This is analogous to the problem of using different reference schemes across
  recordings when computing scalp EEG coherence. Just as a change in reference can
  systematically inflate or deflate coherence between certain sensor pairs, a change in SSP
  projectors across sessions creates non-uniform attenuation of connectivity across the
  electrode space. For connectivity studies requiring within-subject session comparisons,
  standardizing the number and spatial direction of SSP projectors across sessions is
  recommended where feasible.]

**SSP rank reduction and covariance-based source beamforming:**

The effective rank of the sensor covariance matrix determines the regularization behavior of
beamformer (LCMV, SAM) and minimum-norm inverse solutions, which are commonly used in
connectivity pipelines to reconstruct source-level time series before computing connectivity.
Each SSP component removes one rank from the data covariance. For recordings with K active
SSP projectors, beamformer regularization should account for this rank deficiency. In
Brainstorm, the noise covariance computed in Tutorial 21 and used for source estimation
in Tutorial 22 will also reflect the SSP-projected data, ensuring internal consistency.
[UNCERTAIN: Whether Brainstorm automatically adjusts regularization for SSP-induced rank
reduction is not documented in Tutorial 13; users should verify this in the source estimation
tutorials.]

**Cardiac SSP removal enabling cleaner heart-rate-frequency connectivity:**

A specific positive consequence of cardiac SSP for connectivity pipelines: MEG recordings
commonly show elevated cross-sensor coherence at the fundamental heart rate (~1 Hz) and its
harmonics due to the spatially correlated MCG. In epilepsy research studying low-frequency
connectivity (delta band: 0.5-4 Hz), these cardiac harmonics create phantom synchrony peaks
that can be mistaken for genuine delta-band network coupling. Cardiac SSP, by projecting out
the MCG spatial topography, substantially reduces this phantom connectivity and enables
cleaner estimation of genuine delta-band coherence. [EXPERT NOTE: Residual cardiac artifact
may remain after single-component SSP if the MCG has multiple spatial modes (which occurs
in some subjects with strong cardiac signals). Examining coherence spectra for peaks at the
heart rate and its harmonics after SSP is a recommended quality check for any low-frequency
connectivity analysis.]

---

## Key Connectivity Concepts Introduced

| Metric / Concept | Formula | Assumptions | Limitations | Epilepsy Use |
|---|---|---|---|---|
| SSP projector | P⊥ = I - U U^T | Artifact subspace orthogonal to brain signals | Removes brain signal that overlaps artifact topography | Prerequisite cleaning step; must not remove discharge topography |
| Rank reduction | Effective rank = Nsensors - K (K = projectors applied) | Each projector removes one independent dimension | Constrains beamformer regularization; reduces degrees of freedom for connectivity estimation | K must be documented and minimized |
| Spurious coherence from MCG | Cxy inflated at cardiac harmonics due to shared MCG topography | N/A (artifact effect) | Affects delta and theta band connectivity interpretation | Cardiac SSP removes this artifact-driven hub structure |
| Spurious PLV from blinks | PLV inflated at blink-event times in frontal sensor pairs | N/A (artifact effect) | Mimics fronto-occipital network connectivity | Blink SSP required for anterior network characterization |
| Imaginary coherence resistance | Im(Cxy) insensitive to zero-lag artifact coupling | Artifact arrives at near-zero phase lag | Does not fully protect against saccade-driven phase shifts | Partial mitigation if SSP not applied |

---

## Multimodal Connectivity Integration Notes

SSP preprocessing decisions made in Tutorial 13 propagate through the entire multimodal
connectivity pipeline:

**Functional connectivity (sensor level):** All spectral connectivity metrics (coherence, PLV,
PLI, wPLI, AEC) computed at the sensor level after Tutorial 13 will reflect the SSP-modified
covariance structure. This is generally desirable (artifact-reduced connectivity) but the
number of SSP projectors and their spatial directions should be reported in any connectivity
study as part of the methods.

**Functional connectivity (source level):** Source-level connectivity pipelines (Tutorials
22-23 providing source time series, Tutorial 24 providing time-frequency representations)
use beamformer or minimum-norm solutions that themselves depend on the sensor covariance
matrix. SSP rank reduction affects these inverse solutions before connectivity is computed.
The connectivity-expert recommendation is to apply SSP consistently across all recordings
entering a connectivity comparison and to use the minimum number of components that
adequately clean the data.

**Structural connectivity integration:** SSP has no direct effect on structural connectivity
(diffusion MRI tractography). However, functional-structural connectivity integration —
for example, comparing FA-weighted structural connectivity with coherence-weighted functional
connectivity — requires that the functional connectivity data be artifact-clean. Tutorial 13's
SSP step is a prerequisite for valid functional-structural connectivity comparisons.

**Graph theory:** Network-level metrics (degree, clustering, betweenness centrality, small-
world index) computed from SSP-cleaned connectivity matrices will reflect fewer artifact-driven
hub nodes. Research suggests that uncleaned MEG data produces apparent temporal-sensor hubs
due to MCG loading, which resolves after cardiac SSP. Hub identification for epileptogenic
zone characterization (the "hub hypothesis" in epilepsy network research) therefore requires
prior SSP cleaning to be interpretable.

[EXPERT NOTE: No published benchmark study has, to this author's knowledge, directly
quantified the effect of SSP component count on graph-level epilepsy network metrics in a
controlled dataset. This is a methodological gap in the field.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All epilepsy network claims use hedged language ("research suggests", "studies report") and
reflect research hypotheses with variable replication across centers.

---

CONNECTIVITY ENRICHMENT: docs/processed/tutorial-artifactsssp-connectivity-enriched.md
