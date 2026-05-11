---
agent: connectivity-expert
source_tutorial: difference
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Difference
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 25 — Difference

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All epilepsy network claims use hedged language per workspace quality standards.

---

## Connectivity Analysis Context

Tutorial 25 is primarily about computing difference maps between two experimental conditions
at sensor level, constrained source level, unconstrained source level, and time-frequency
level. On its surface the tutorial does not implement a connectivity metric. However, it is
a foundational tutorial for connectivity contrast analysis because:

1. Every functional connectivity pipeline that compares two states (e.g., ictal vs.
   interictal, pre-drug vs. post-drug, task vs. rest) must first resolve the signal
   representation question that this tutorial addresses: should signals be signed, absolute,
   or normed before differences are computed?

2. The Process2 two-condition pipeline introduced here is the same pipeline scaffold used
   for coherence contrast, PLV contrast, and directed connectivity contrast analyses in
   Brainstorm.

3. Rectification errors documented here (applying absolute value before subtraction)
   propagate directly into connectivity errors: a rectified signal has destroyed phase
   information and cannot produce valid phase-based connectivity estimates (PLV, PLI, PAC).

4. Z-score normalization strategies introduced here are the identical normalization steps
   applied to connectivity matrices prior to group-level network comparisons.

The tutorial therefore acts as an upstream quality gate for the entire functional
connectivity pipeline.

---

## Step-by-Step Expert Notes

### Step 1: Understanding Sign of Signals

**Connectivity perspective:**
The decision made at this step — whether to use raw, rectified, or normed signals —
determines which connectivity metrics can be validly computed downstream.

Raw signed signals (A-B) preserve the instantaneous phase of the signal. Phase is the
fundamental input to all phase-based connectivity metrics:

  PLV = |mean_t( exp(i * (phi_A(t) - phi_B(t))) )|

If the signal is rectified before this computation, phi_A(t) becomes the phase of the
rectified signal, which is a half-wave distorted signal with doubled fundamental frequency
and strong harmonic content. The resulting PLV estimate is mathematically invalid as a
measure of the original neural oscillation's phase synchrony.

Amplitude Envelope Correlation (AEC) and Power Envelope Correlation (PEC) work on the
amplitude envelope extracted via the Hilbert transform. These metrics are applied to
broadband or narrowband signals, not to the raw ERP time series. The difference in these
cases is between envelopes, not between signed raw values — so the step 1 decision is less
critical for envelope-based connectivity, but the conceptual distinction still applies.

For Granger causality (GC) and Partial Directed Coherence (PDC): these are fit to the raw
multivariate signal using a multivariate autoregressive (MVAR) model. Rectification before
GC estimation would violate the linearity assumption of the MVAR model and produce
meaningless directional coupling estimates.

**Volume conduction / reference note:**
Not applicable at this conceptual step; volume conduction becomes relevant when the
difference maps are subsequently used to estimate between-region connectivity.

**Epilepsy network application:**
Research suggests that the sign preservation decision is especially consequential in
interictal spike analysis. Epileptic spikes have sharp negative-going deflections in SEEG
(close electrodes show negative; distant electrodes show positive by volume conduction).
Rectifying before difference computation would collapse this lateralizing polarity
information, potentially masking the spatial gradient that identifies the seizure onset zone.
[EXPERT NOTE: This is a methodological inference from the general principle; specific
published evidence for this exact failure mode in clinical SEEG analysis should be sought
before relying on it for research conclusions.]

**Graph theory integration:**
Not directly applicable at this step. The output of difference computation becomes graph
edges only after a connectivity metric has been applied to the difference signal. The choice
of signal representation at this step constrains which graph construction approaches are
valid downstream.

---

### Step 2: MEG/EEG Sensor Difference

**Connectivity perspective:**
Sensor-level difference maps (A-B) represent the spatial pattern of differential neural
activation between conditions. In connectivity terms this is not a connectivity map itself,
but it is the spatial prior that guides region-of-interest (ROI) selection for subsequent
connectivity analyses.

Sensor-level differences are particularly relevant to sensor-space coherence contrasts.
Coherence between sensors i and j for condition A minus the same quantity for condition B
gives a connectivity difference map:

  Delta_C(f) = C_A(i,j,f) - C_B(i,j,f)

The sign and amplitude concerns in step 2 apply to coherence contrasts differently: power
spectral density (the denominator of coherence) is always positive, but the cross-spectral
density (the numerator) retains phase information. The imaginary part of the cross-spectrum
(used by imaginary coherence and wPLI) is sign-sensitive. Sensor-level differences in
imaginary coherence between conditions therefore require the same care about what the
"difference" represents.

**Volume conduction / reference note:**
Sensor-level condition differences inherit the volume conduction and common reference
problems of the underlying sensor signals. A difference map at sensor level that shows
strong topographic gradients may reflect genuine neural changes or may reflect reference
electrode contamination differentially affecting the two conditions. Laplacian transforms or
source projection (Tutorials 22-23) should be applied before interpreting sensor-level
condition differences as reflecting regional neural activity.

**Epilepsy network application:**
Studies report that sensor-level coherence contrasts (ictal vs. interictal) reveal
increases in high-frequency coherence over the putative seizure onset zone during seizures
[CITATION NEEDED: specific studies on sensor-level coherence contrasts in epilepsy].
The A-B sensor difference approach introduced in this step provides the spatial template for
identifying which sensor pairs show the largest condition-related change and thus warrant
detailed connectivity analysis.

**Graph theory integration:**
If condition A and condition B each produce a sensor-space coherence matrix, the A-B
coherence difference matrix can be thresholded to produce a differential connectivity graph.
Nodes in this graph are sensors; edges represent sensor pairs where coherence changed
significantly between conditions. Degree centrality in this differential graph (which sensors
show the most connectivity changes across conditions) provides a data-driven way to
prioritize sensors for detailed analysis.

---

### Step 3: Constrained Source Difference

**Connectivity perspective:**
Constrained source difference maps are the most commonly used inputs for source-space
functional connectivity analyses. The A-B constrained source difference has a critical
property for connectivity: it retains the instantaneous phase of each source's signal. This
means that after computing A-B:

1. The signal can be used as input to Hilbert transform for AEC computation.
2. The signal retains valid phase for PLV and PLI estimation.
3. The signal is valid input for coherence and PDC estimation.

The |A|-|B| constrained source difference retains the signed comparison of magnitudes but
destroys instantaneous phase. It can be used for:
- Power envelope comparison between conditions
- AEC if the envelope is then re-extracted via Hilbert transform
- It cannot be used as direct input to phase-based connectivity metrics

This distinction is not explicitly stated in the tutorial but is a direct extension of the
tutorial's core logic to the connectivity domain.

**Volume conduction / reference note:**
Source projection (Tutorial 22) partially addresses the volume conduction problem at sensor
level by estimating underlying source distributions. However, spurious source-space
connectivity can still arise because:
- Spatial leakage between neighboring cortical patches in MNE/dSPM/sLORETA solutions
  produces artificially correlated source time series even for truly independent sources
- This leakage-induced spurious connectivity is strongest for nearby cortical regions

For connectivity analyses on constrained source maps, imaginary coherence (Im(C_xy)) or
wPLI are preferred over raw PLV/coherence because they are immune to zero-lag coupling
that arises from spatial leakage. [EXPERT NOTE: Source leakage correction methods such as
symmetric orthogonalization (Colclough et al., 2016) are available but not implemented in
the standard Brainstorm Difference pipeline.]

**Epilepsy network application:**
Research suggests that source-space connectivity contrasts between ictal and interictal
states can identify pathological synchrony increases in the seizure onset zone and its early
propagation network. The A-B constrained source difference provides the signal for such
contrasts. Studies report that coherence increases in beta and gamma bands at seizure
onset regions, while theta coherence may increase in propagation zones [CITATION NEEDED:
specific source-space coherence studies in focal epilepsy]. These are research findings
with variable replication across centers; they should not be interpreted as diagnostic
criteria.

**Graph theory integration:**
The graph to be constructed from constrained source differences has:
- Nodes: cortical parcels or scouts (Tutorial 23)
- Edges: pairwise connectivity metric values (coherence, PLV, wPLI) computed from A-B
  source time series
- Weights: connectivity metric values, optionally thresholded

From this graph, betweenness centrality identifies parcels through which the most shortest
connectivity paths travel — candidate hub nodes in the network. The hub hypothesis of
epilepsy proposes that seizure onset zones function as high-betweenness-centrality hubs
in the ictal connectivity graph [EXPERT NOTE: This is a research hypothesis with heterogeneous
support across published studies; see Wilke et al. 2011 for an early formulation but
note that subsequent replication has been mixed].

---

### Step 4: Unconstrained Source Difference

**Connectivity perspective:**
Unconstrained source maps present a specific challenge for connectivity analysis: each
brain location has three components (x, y, z). Connectivity metrics are defined for scalar
time series. There are two standard approaches:

Approach 1 — Combine orientation components first, then compute connectivity:
  Compute Norm(X) = sqrt(Ax^2+Ay^2+Az^2) for each location, producing a scalar amplitude
  envelope. Then apply AEC or power envelope correlation. This approach loses phase
  information but is the most common method for resting-state fMRI-analogous analyses.

Approach 2 — Compute connectivity component-wise, then aggregate:
  Compute coherence between location i component k and location j component l for all
  k, l combinations, then average or take the maximum. This preserves phase information
  but multiplies the computational cost and can inflate connectivity estimates.

The tutorial's Norm(X-Y) and Norm(X)-Norm(Y) operators are specifically for difference
maps, not for connectivity, but they illustrate the same dimensionality problem.

For connectivity purposes, Norm(X) (the amplitude envelope) maps cleanly onto AEC
computation. The Norm(X)-Norm(Y) difference introduced in this tutorial step corresponds
to comparing AEC inputs between conditions.

**Volume conduction / reference note:**
Unconstrained source maps have stronger spatial leakage than constrained maps because the
free-orientation dipoles can align with artifact or noise directions. Connectivity analyses
on unconstrained source maps should apply more aggressive leakage correction than
constrained source analyses.

**Epilepsy network application:**
Research suggests that unconstrained source models may be preferred for deep sources
(hippocampus, insula, orbitofrontal cortex) where the cortical normal direction constraint
is geometrically inappropriate. For these deep epileptogenic regions, the Norm-based
connectivity approach (AEC on amplitude envelopes) may capture pathological synchrony
more accurately than phase-based metrics that assume a fixed dipole orientation.
[UNCERTAIN: this preference is a methodological inference; direct comparative evidence
in epilepsy source-space connectivity is limited]

**Graph theory integration:**
When building connectivity graphs from unconstrained sources, the Norm-based reduction
to scalar envelope time series enables the same graph construction as for constrained
sources. The graph topology (degree, clustering, path length) is then comparable across
the two source model types if the same parcellation is used.

---

### Step 5: Source Normalization and Difference

**Connectivity perspective:**
Z-score normalization of source maps before connectivity analysis serves two distinct
purposes that must be carefully distinguished:

Purpose 1 — Within-subject baseline correction:
  Z-score(A(t)) = (A(t) - mean(A_baseline)) / std(A_baseline)
  This expresses source activation in units of baseline standard deviations. For
  connectivity: if two regions both show strong Z-score activations above baseline, their
  correlation (AEC or coherence) may be inflated by the common task-related amplitude
  increase, not by genuine inter-regional coupling. This is the evoked response contamination
  problem in connectivity analysis.

Purpose 2 — Cross-subject normalization:
  Brings individual subjects to the same amplitude range, enabling group-level connectivity
  matrix averaging. Without normalization, subjects with stronger signals would dominate
  the group connectivity matrix.

The tutorial warns explicitly: Zscore(abs(sources)) is invalid. The connectivity extension
of this warning is: never compute connectivity on Zscore(abs(sources)) because the
absolute value destroys phase, and the Z-score baseline is biased (baseline of rectified
signal is always positive, inflating the normalization).

The valid form for connectivity from normalized sources is:
  Compute connectivity on the raw (non-rectified) source time series
  Normalize the resulting connectivity matrices using baseline connectivity values

This is a different normalization order than what is applied to source amplitudes — a point
not explicitly addressed in the tutorial.

**Volume conduction / reference note:**
Z-score normalization does not reduce volume conduction or spatial leakage effects in
source space. These must be addressed by the connectivity metric choice (imaginary
coherence, wPLI) or by post-hoc leakage correction before normalization.

**Epilepsy network application:**
Group-level connectivity studies comparing patients with drug-resistant epilepsy to
healthy controls require normalized connectivity matrices. Research suggests that
Z-score-normalized connectivity matrices enable detection of group-level network
reorganization (e.g., increased local clustering in the epileptogenic hemisphere) that
is not visible in unnormalized matrices [CITATION NEEDED: specific group-level connectivity
normalization studies in epilepsy]. This is investigational research.

**Graph theory integration:**
Graph metrics (clustering coefficient, path length, betweenness centrality) computed from
un-normalized vs. Z-score-normalized connectivity matrices will differ systematically.
Z-score normalization tends to produce sparser graphs (fewer edges above threshold) and
may shift networks toward random topology. Whether this shift reflects biology or
normalization artifact requires careful validation with permutation testing.

---

### Step 6: Computing Absolute Difference (|A|-|B|) in Brainstorm

**Connectivity perspective:**
The exploratory pipeline in this step — |deviant|-|standard| filtered to 40 Hz then
Z-scored — can be directly adapted for a connectivity contrast pipeline:

  Coherence(deviant) - Coherence(standard)

where coherence matrices are computed from the non-rectified source time series for each
condition and then subtracted. The exploratory logic is the same: if no difference is
visible in the simple map, the connectivity contrast is unlikely to show strong effects,
and the analysis design should be reconsidered before investing in computationally expensive
connectivity estimation.

The 40 Hz low-pass filter applied in this pipeline removes high-frequency content that
would contain gamma band and high-frequency oscillation (HFO) information. For
connectivity analyses targeting gamma coherence or HFO synchrony — which are among the
most epileptologically relevant frequency bands — this filter would be inappropriate. The
pipeline should be adapted with a filter matched to the frequency band of interest.

**Volume conduction / reference note:**
The band-pass filter at 0-40 Hz in this step affects connectivity contrast interpretation:
it means the resulting difference map reflects synchrony changes only below 40 Hz. Volume
conduction effects are strongest at low frequencies (0-10 Hz), so absolute difference maps
in this frequency range are particularly susceptible to volume-conduction-driven spurious
connectivity changes between conditions.

**Epilepsy network application:**
Research suggests that the exploratory |ictal|-|interictal| source power difference pipeline
(analogous to this step) can identify candidate seizure onset zones and early propagation
regions that subsequently require formal connectivity analysis [EXPERT NOTE: This is a
methodological generalization from the auditory paradigm to epilepsy; direct evidence
requires epilepsy-specific datasets]. These outputs are investigational research and not
validated diagnostic tools.

**Graph theory integration:**
The |A|-|B| difference map, once Z-scored, can serve as a node strength map for a
differential graph: nodes with larger |Z| values are candidate hubs of condition-related
activity change. This is a preliminary spatial hypothesis for subsequent connectivity hub
analysis rather than a formal graph metric.

---

### Step 7: Computing Relative Difference (A-B) in Brainstorm

**Connectivity perspective:**
The A-B (signed, non-rectified) difference map is the correct and preferred input for
the following downstream connectivity analyses:

1. Coherence contrast: Compute coherence matrices separately for condition A and B from
   their respective (signed) source time series, then subtract:
   Delta_Coh(i,j,f) = Coh_A(i,j,f) - Coh_B(i,j,f)

2. PLV contrast: Similarly, PLV matrices for A and B can be subtracted.

3. Granger causality contrast: MVAR models fit to condition A and B separately; PDC or
   DTF matrices subtracted to reveal directional coupling differences.

4. Phase-Amplitude Coupling contrast: PAC between theta phase and gamma amplitude computed
   for A and B separately; Modulation Index differences between conditions highlight regions
   where cross-frequency coupling changed.

The tutorial correctly identifies that A-B shows higher sensitivity at some latencies than
|A|-|B| (specifically at signal zero-crossings). The connectivity analogue is that phase-
sensitive metrics (PLV, PLI, imaginary coherence) computed from A-B source time series
will capture coupling changes that amplitude-based metrics (AEC, |A|-|B|) miss — and vice
versa. A complete connectivity contrast analysis should use both phase-based and amplitude-
based metrics.

**Volume conduction / reference note:**
A-B signed difference maps preserve the zero-lag synchrony between regions that arises
from volume conduction or spatial leakage. When computing PLV or raw coherence on A-B
source signals, zero-lag coupling will appear as spuriously high connectivity values. Use
imaginary coherence (Im(Coh)) or wPLI for the connectivity metric applied to A-B signals
to eliminate this artifact.

**Epilepsy network application:**
A-B signed source difference time series are the recommended input for directed
connectivity analyses (Granger causality, PDC) comparing ictal vs. interictal states.
Research suggests that during seizure onset, effective connectivity (measured by PDC or DTF)
shows an outflow hub pattern: one region drives multiple others without reciprocal driving.
Regions with high outflow in ictal minus interictal PDC difference matrices have been
proposed as candidate seizure onset zones [CITATION NEEDED: Wilke et al. 2010 PDC in
epilepsy; Tie et al. directional connectivity studies]. These are research findings and
are explicitly investigational.

**Graph theory integration:**
The A-B signed difference pipeline produces the input for the most connectivity-rich graph
analysis:
- Graph nodes: cortical scouts
- Graph edges (undirected): |Delta_Coh(i,j)| or Delta_PLV(i,j) thresholded
- Graph edges (directed): Delta_PDC(i,j,f) for causal difference graphs
- Node metrics: degree, clustering, betweenness centrality in the difference graph

The hub hypothesis predicts that betweenness centrality in the directed ictal minus
interictal PDC graph will be highest at seizure onset zone nodes. This is a testable
research hypothesis, not a validated clinical criterion.

---

### Step 8: Difference of Means Across All Trials

**Connectivity perspective:**
Computing the mean across all trials before subtracting (mean(FilesA) - mean(FilesB))
produces a clean averaged difference signal. However, for connectivity analysis, averaging
before computing connectivity has a fundamental limitation:

  Connectivity(mean(trials)) != mean(Connectivity(trials))

Averaging across trials suppresses non-phase-locked activity (induced responses) and
retains only phase-locked (evoked) activity. Functional connectivity between regions is
often driven by induced, non-phase-locked oscillatory synchrony rather than evoked
responses. Therefore:

- For evoked connectivity (phase-locked to stimulus): mean trial approach is appropriate
- For induced connectivity (non-phase-locked): connectivity must be computed on individual
  trials and then averaged: mean_trials(Connectivity(trial_i))

The uniform sampling step (matching larger list to smaller list size) introduces a
trade-off: it ensures equal trial counts for the difference computation but discards data.
For connectivity, having more trials always improves the reliability of connectivity
estimates. A preferred approach is to compute connectivity matrices on all available trials
in each condition and compare the resulting distributions using non-parametric tests rather
than forcing equal trial counts.

**Volume conduction / reference note:**
Trial averaging in sensor space reduces broadband noise but does not reduce volume
conduction. The averaged condition A signal retains the full spatial volume conduction
pattern of the EEG/MEG array. Sensor-space connectivity on averaged trials is particularly
susceptible to volume conduction because the signal-to-noise improvement from averaging
also improves the coherence of volume-conducted signals.

**Epilepsy network application:**
For ictal vs. interictal comparison in epilepsy, the number of available trials in each
condition is often highly unequal: many interictal epochs but few ictal epochs. The uniform
sampling approach introduced in this step is directly applicable but discards most
interictal data. Research suggests that weighted averaging approaches or resampling-based
methods (bootstrap) preserve more data while controlling for trial count imbalance
[UNCERTAIN: specific citations for bootstrapped connectivity contrast in epilepsy not
verified].

**Graph theory integration:**
Mean-trial connectivity matrices are often used as the basis for group-level graph theory
analyses (one graph per subject, then group statistics). The uniform trial count
enforced by this step's approach ensures that graph comparisons are not confounded by
differential estimation quality across subjects.

---

### Step 9: Time-Frequency Differences

**Connectivity perspective:**
Time-frequency (TF) power maps are always positive (power = |signal|^2). This eliminates
the sign ambiguity problem that dominates earlier steps. For connectivity contrast at the
TF level, the analogue is:

  Delta_Coherence(i,j,f,t) = Coh_A(i,j,f,t) - Coh_B(i,j,f,t)

where Coh(i,j,f,t) is time-frequency coherence estimated via wavelet or multitaper methods.
This time-frequency coherence is always in [0,1] for standard coherence or may extend
below zero for imaginary coherence. The difference between conditions can be positive or
negative regardless.

Key frequency bands relevant to epilepsy connectivity contrasts in TF space:

- Delta (1-4 Hz): slow cortical connectivity, relevant to ictal spreading
- Theta (4-8 Hz): hippocampal-cortical coupling; research suggests theta phase may drive
  gamma amplitude in mesial temporal epilepsy [CITATION NEEDED]
- Alpha (8-12 Hz): desynchronization (ERD) during seizure onset; alpha coherence decreases
  in the seizure onset zone may be detectable in TF coherence difference maps
- Beta (13-30 Hz): post-ictal beta rebound; increased beta coherence after seizure may
  mark propagation territory
- Gamma (30-80 Hz): seizure onset marker; ictal gamma coherence increases are among the
  most replicated findings in invasive EEG connectivity studies [CITATION NEEDED: specific
  gamma coherence epilepsy studies]
- HFO (80-500 Hz): high-frequency oscillation synchrony; coupling between HFO amplitude
  and theta/alpha phase (PAC) is under investigation as an epileptogenicity marker
  [EXPERT NOTE: HFO-based connectivity is technically demanding and requires specialized
  preprocessing beyond standard Brainstorm pipelines]

Phase-Amplitude Coupling (PAC) is a specific TF connectivity metric that would complement
the TF power difference approach in this step. PAC is not computed by the Difference
tutorial's pipeline, but the TF decomposition it produces (Tutorial 24) is the prerequisite
for PAC estimation.

**Volume conduction / reference note:**
TF power differences between conditions do not directly involve cross-channel coupling and
are therefore not affected by volume conduction in the same way as coherence. However, if
source projection is skipped and TF differences are computed at sensor level, volume
conduction will cause the same power changes to appear at multiple sensors, creating a
spatially broad but spurious "network" of correlated power changes.

**Epilepsy network application:**
TF power difference maps are widely used in surgical planning research to identify regions
showing gamma power increases (ictal vs. interictal). Research suggests these gamma power
difference maps show spatial correspondence with depth electrode recordings in a subset of
patients with focal cortical dysplasia [CITATION NEEDED: specific TF power difference maps
in FCD studies]. These are investigational findings.

For the connectivity extension: TF coherence difference maps between ictal and interictal
epochs may highlight frequency-specific synchrony changes in the seizure onset network.
This is conceptually straightforward but computationally intensive and subject to the same
caveats about spurious connectivity from volume conduction and spatial leakage.

**Graph theory integration:**
A TF coherence matrix at each frequency bin and each time point produces a time-evolving
connectivity graph. Computing graph metrics (e.g., network clustering, path length) as
functions of time across the ictal transition could reveal when network topology shifts
from a normal small-world structure toward a more regular, highly coupled topology — a
pattern hypothesized to accompany seizure generalization [EXPERT NOTE: This is a research
hypothesis; computational requirements for time-varying graph analysis on TF coherence
matrices are substantial].

---

## Key Connectivity Concepts Introduced

| Metric / Concept | Formula | Assumptions | Limitations | Epilepsy Use |
|---|---|---|---|---|
| A-B signed difference | A(t) - B(t) | Stationarity within condition; no phase cancellation from averaging | Sign is dipole-orientation-dependent, not condition-direction indicator | Input to phase-based connectivity contrasts (PLV, coherence, GC) |
| |A|-|B| magnitude difference | |A(t)| - |B(t)| | Signal magnitudes are comparable between conditions | Destroys phase; zero at signal zero-crossings; cannot be used for phase connectivity | Input to power envelope comparison (AEC); not for phase metrics |
| Norm(X-Y) unconstrained | sqrt((Ax-Bx)^2+(Ay-By)^2+(Az-Bz)^2) | Dipole orientations are stable within condition | Always positive; loses signed comparison; cannot indicate which condition is stronger | Deep source amplitude difference; input to AEC after envelope extraction |
| Norm(X)-Norm(Y) unconstrained | |X| - |Y| (vector norms) | Amplitude dominates orientation changes | Misses pure dipole rotation changes; signed but orientation-insensitive | Signed amplitude difference for deep sources |
| Z-score normalization | (x - mean_baseline) / std_baseline | Baseline period represents resting state; signal is not rectified | Applied to rectified signals produces biased estimates; does not reduce leakage | Cross-subject connectivity matrix normalization |
| TF power difference | Power_A(f,t) - Power_B(f,t) | Power is positive definite; no sign ambiguity | Does not capture phase coupling between regions | Gamma/HFO power contrast: ictal vs. interictal |
| Connectivity difference (conceptual) | Metric_A(i,j,f) - Metric_B(i,j,f) | Same connectivity metric computed identically in both conditions | Metric variability in denominator (coherence normalization) can produce spurious differences | Core of epilepsy network contrast analysis |

---

## Multimodal Connectivity Integration Notes

### Functional Connectivity Difference Maps as Structural Connectivity Priors

The signed A-B source difference maps produced in steps 3 and 7 identify cortical regions
showing the largest condition-related amplitude changes. These regions can serve as
seed nodes for structural connectivity analysis (Tutorial 2: ImportAnatomy; DTI-based
tractography): tracing white matter connections from seed nodes to other cortex maps the
anatomical backbone of the functional difference.

The combined interpretation (functional difference + structural pathway) provides stronger
evidence for a genuine network change than either modality alone. Research suggests that
functional connectivity differences between conditions tend to be larger along structurally
connected pathways [CITATION NEEDED: structure-function coupling studies in EEG-DTI].

### Z-Score Normalization Bridges Functional and Structural Comparisons

Z-score normalization (step 5) brings functional maps into a standard-deviation unit space
that can be compared to structural measures normalized by population norms (e.g., fractional
anisotropy Z-scores from DTI). This common normalization framework enables:
- Correlating functional connectivity difference magnitude with white matter integrity
- Identifying regions where functional reorganization is matched or mismatched with
  structural damage

### TF Power Differences and Structural Hub Analysis

Gamma power difference maps (step 9) identify regions with condition-specific high-
frequency activity increases. These regions, projected onto a parcellated cortex, can be
cross-referenced with graph-theoretic hub measures derived from structural connectomes.
The convergence of: (1) high gamma power difference, (2) high structural connectivity
degree, and (3) high functional connectivity betweenness centrality is a trimodal signature
hypothesized to mark epileptogenic hub nodes [EXPERT NOTE: This trimodal convergence
approach is conceptually established in the literature but technically demanding to implement
reliably; results are highly sensitive to parcellation choice, tractography parameters, and
connectivity threshold selection].

### Process2 as Universal Two-Condition Framework

The Process2 scaffold demonstrated in this tutorial (FilesA vs. FilesB pipeline) is not
limited to amplitude difference computation. The same scaffold applies to:
- Coherence matrix comparison between conditions
- Directed connectivity (PDC, DTF) between conditions
- PAC modulation index comparison between conditions
- Graph metric comparison between conditions (computing graph statistics per trial in each
  condition, then comparing distributions)

Recognizing that the tutorial's two-condition framework is a universal scaffold for all
connectivity contrasts is the key abstraction that connects Tutorial 25 to the broader
connectivity analysis pipeline.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All epilepsy network hypotheses stated above require validation with appropriate clinical
datasets, statistical controls, and integration with full clinical evaluation by qualified
multidisciplinary teams before any research conclusions can be drawn.
