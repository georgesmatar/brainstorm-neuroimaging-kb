---
agent: connectivity-expert
source_tutorial: badchannels
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 11 — Bad Channels

## Connectivity Analysis Context

Tutorial 11 covers identification, marking, and management of bad channels in MEG/EEG/SEEG
recordings. At first glance this is a signal quality and data management tutorial, not a
connectivity tutorial. However, bad channel handling has direct, non-trivial consequences for
every connectivity metric computed from the data. This enrichment addresses three core
connectivity risks: (1) artifact-driven spurious coherence and phase synchrony, (2) distortion
of graph topology metrics when bad channels are retained or naively removed, and (3) SEEG-specific
network node count reduction when electrode contacts are excluded. These risks are present
regardless of whether functional connectivity is computed in sensor space or source space.

---

## Step-by-Step Expert Notes

### Step 1: Identifying Bad Channels

**Connectivity perspective:**
A channel recording persistent artifact introduces a signal component that is not
neurobiologically generated but that may be spatially correlated across several sensors via
electromagnetic field spread, shared hardware reference, or shared mechanical vibration. When
connectivity metrics are computed between such a channel and all others, the artifact acts as
a shared driver, inflating synchrony estimates across many channel pairs simultaneously.

For coherence:

  Cxy(f) = |Sxy(f)|^2 / (Sxx(f) * Syy(f))

If channel X carries a 50 Hz line noise artifact and channel Y also picks up a small fraction
of the same noise (e.g., via capacitive coupling or the shared reference), Sxy(f) at 50 Hz
will be non-zero purely because of the shared artifact, not because of neural synchrony.
The resulting coherence value will be elevated at that frequency for every channel pair
involving X, producing an entire row (and column) of spurious high-coherence values in the
connectivity matrix.

The same problem affects PLV (Phase-Locking Value):

  PLV = | <e^{i(phi_x(t) - phi_y(t))}>_t |

Artifact signals with stable phase across sensors (e.g., 50/60 Hz mains noise) produce
near-unity PLV values at the artifact frequency — a completely artifactual synchrony signature.

**Volume conduction / reference note:**
Bad channels identified as having persistently flat signal (dead channels) are especially
problematic when a common average reference is applied. A flat channel contributes a
spatially uniform negative bias to all other channels after re-referencing, creating apparent
correlations across the entire array. This is distinct from the volume conduction problem but
has similarly widespread effects on connectivity estimates. Imaginary coherence (Im(Cxy)) and
wPLI partially mitigate zero-lag artifact coupling but do not protect against artifacts with a
stable but non-zero phase lag, such as hardware-induced delays in amplifier channels.

[EXPERT NOTE: Dead (flat) channels are arguably more damaging to connectivity matrices than
noisy channels, because their contribution to the common average reference creates a
spatially uniform artificial correlation structure that cannot be disentangled by standard
volume-conduction-robust measures like imaginary coherence or wPLI.]

**Epilepsy network application:**
In epilepsy SEEG and EEG recordings, artifact-contaminated contacts near the seizure onset
zone (SOZ) are particularly dangerous. A noisy contact in the putative SOZ can generate
spuriously high outflow coherence or Granger causality to multiple distant contacts, mimicking
the high-outflow hub signature that research associates with epileptogenic drivers. This could
lead to an incorrect inference that the SOZ is more connected than it actually is —
or conversely, that a distant region receiving artifact-driven spurious inflow is involved in
seizure propagation when it is not.

[EXPERT NOTE: The epileptogenicity index (EI, Bartolomei et al.) is a time-frequency measure
computed within individual recording contacts. A bad SEEG contact with intermittent high-
frequency noise bursts can artifactually elevate its own EI, creating a false-positive SOZ
localization signal. [CITATION NEEDED: Bartolomei et al. EI original paper]]

**Graph theory integration:**
Before graph theory metrics are meaningful, the graph must be defined. For sensor-level
connectivity, nodes are sensors and edges are connectivity values (e.g., coherence,
PLV, wPLI). A bad channel retained in the graph is a node whose edges are unreliable across
some or all frequencies. Its degree (number of connections above threshold) will be spuriously
elevated if the artifact inflates connectivity with many other channels, or spuriously
suppressed if the artifact produces incoherent noise uncorrelated with neighbors. Either
distortion propagates into all downstream graph metrics: clustering coefficient, characteristic
path length, betweenness centrality, and the small-world index sigma.

---

### Step 2: Selecting Sensors in the Display

**Connectivity perspective:**
This is primarily a user interface step. However, the selection of channels for bad-channel
review should ideally be guided by connectivity-aware inspection: channels that appear clean
in the raw time series may still show anomalous connectivity patterns. A channel with
intermittent low-amplitude noise might pass visual inspection of the raw signal but show
elevated broadband coherence with many neighbors when connectivity is computed.

[EXPERT NOTE: In practice, reviewing pairwise coherence matrices or correlation matrices
as part of quality control — in addition to raw time series and PSD — is a more sensitive
approach for detecting channels that corrupt connectivity estimates without being obviously
bad in the raw signal. This additional step is not described in Tutorial 11 but is considered
good practice in connectivity analysis pipelines. [UNCERTAIN: whether Brainstorm provides an
integrated connectivity-based bad channel detection tool; Tutorial 12 describes automated
amplitude-threshold detection only]]

---

### Step 3: Marking Bad Channels

**Connectivity perspective:**
Formally excluding a channel by setting ChannelFlag = -1 removes it from all downstream
Brainstorm computations. This means it will not be included as a node in any connectivity
matrix computed within Brainstorm. The consequences for connectivity analysis depend on what
is done with the excluded channel:

Option A — Exclusion with no replacement: The channel is simply absent from the connectivity
matrix. This reduces the number of nodes N, which affects all graph topology metrics that
depend on N (e.g., characteristic path length normalization, small-world index computation).
The normalization terms used for small-world analysis (clustering coefficient C_r and path
length L_r from random networks) must be recomputed on random networks of the same reduced
N; using normalization values from the full-N network would produce incorrect sigma values.

Option B — Interpolation before connectivity computation: Brainstorm performs topographic
interpolation of bad sensors for display purposes only; the interpolated values are not
written back to the data and are not used in analysis. If an analyst wishes to recover the
missing channel via spatial interpolation for connectivity computation, this must be done
explicitly outside Brainstorm's bad-channel framework. The interpolated channel would then
represent a spatially smoothed linear combination of its neighbors, which will artificially
inflate coherence between the interpolated channel and those same neighbors.

[UNCERTAIN: whether Brainstorm provides an option to include spatially interpolated bad
channels in downstream connectivity computations; source documentation does not describe this]

**Volume conduction / reference note:**
After bad channels are excluded, re-referencing schemes (e.g., common average reference,
Laplacian reference) must be recomputed on the reduced channel set. A common average reference
computed over N-k channels (where k were excluded) will differ from one computed over N
channels, which changes the implicit spatial filter applied to all remaining channels and
therefore changes all pairwise coherence and phase coupling estimates.

**Epilepsy network application:**
In SEEG recording, each electrode contact is a node in the functional connectivity network.
When a contact is marked bad and excluded:

  - Its row and column in the connectivity matrix are removed.
  - All edges involving that node are lost.
  - If the excluded node was a true network hub (high betweenness centrality), its removal
    can dramatically reduce characteristic path length and alter clustering coefficient in the
    remaining graph in ways unrelated to the underlying biology.
  - If the excluded node was adjacent to the SOZ, its removal eliminates information about
    connectivity patterns in the region of greatest clinical interest.

Research suggests that the effect of node removal on graph topology is non-uniform and depends
on the centrality of the removed node. [EXPERT NOTE: In small SEEG networks (typically 50-200
contacts depending on implantation), removal of even one or two contacts can produce
statistically detectable changes in network-level measures, particularly if those contacts
occupy bridging or hub positions in the network. This is a known limitation of graph analysis
in intracranial recordings. [CITATION NEEDED: published sensitivity analysis of SEEG network
metrics to electrode exclusion]]

---

### Step 4: Managing Bad Channels from the Database Explorer

**Connectivity perspective:**
Consistency of bad channel marking across files is not merely a bookkeeping issue — it is a
prerequisite for valid between-session and between-condition connectivity comparisons. If
channel A is marked bad in the resting-state file but retained as good in the seizure file,
the connectivity matrices for the two conditions will have different graph structures (different
nodes), making direct comparison of node-level or network-level metrics invalid.

For between-session graph comparison, the node set must be identical across all compared
graphs. Any channel that is bad in any session should be excluded from all sessions before
computing comparative connectivity measures such as:

  - Seizure vs. interictal functional connectivity matrices
  - Pre-surgical vs. post-surgical network reorganization
  - Drug-on vs. drug-off connectivity states [EXPERT NOTE: labeled as investigational research]

[EXPERT NOTE: This requirement for a consistent node set is analogous to the parcellation
consistency requirement in fMRI functional connectivity studies — if different brain regions
are available in different subjects or sessions, group-level graph statistics become
ambiguous. The same principle applies at the channel or electrode contact level in EEG/SEEG.]

**Graph theory integration:**
When bad channels are managed inconsistently across files and sessions, the resulting
connectivity matrices are not comparable graphs. Applying graph theory metrics (degree,
clustering coefficient, betweenness centrality, small-world index) to non-comparable graphs
and then averaging or statistically testing those metrics across conditions or subjects
produces undefined results. The minimum requirement is a shared node set with consistent
edge definitions.

---

### Step 5: Bad Channels During Epoching and Averaging

**Connectivity perspective:**
Variable trial count per channel (N_effective(ch) = count of trials where ChannelFlag(ch)=1)
has an important but often overlooked consequence for trial-by-trial connectivity analysis.
Connectivity measures such as PLV and coherence require averaging over time or trials. If
different channel pairs have different numbers of contributing trials, the statistical
reliability (effective degrees of freedom) of the connectivity estimate differs across pairs
within the same connectivity matrix.

For PLV computed across trials:

  PLV_xy = (1/N_effective) * | sum_{k in good trials for both x and y} e^{i(phi_x_k - phi_y_k)} |

If channel x is bad in 20% of trials and channel y is bad in 40% of trials, the pair (x,y)
uses only the trials where both are good — potentially far fewer than the nominal trial count.
The PLV estimate for this pair is based on fewer samples and therefore has higher variance,
meaning it is more likely to produce extreme values (both spuriously high and spuriously low)
compared to pairs with full trial counts.

[EXPERT NOTE: This heterogeneity in effective sample size across channel pairs is rarely
corrected for in standard connectivity analyses. Researchers should report the distribution of
effective trial counts across channel pairs when bad channels are unequally distributed across
trials. Pairs with fewer than a minimum effective N (commonly 30-50 trials for PLV, though
this depends on true effect size) should be treated as unreliable and potentially excluded
from graph construction. [UNCERTAIN: specific minimum trial count thresholds for valid PLV
estimation vary by study and have not been standardized]]

**Epilepsy network application:**
In seizure-triggered epoch analyses (e.g., connectivity changes around seizure onset),
channels near the SOZ may have higher rates of epoch-level bad marking due to ictal artifacts.
This creates a systematic bias: the channels most clinically relevant (those at or near the
SOZ) are precisely the channels most likely to have reduced effective N in the connectivity
estimate, making their connectivity values the least reliable in the matrix.

---

### Step 6: Bad Channel Storage on the Hard Drive

**Connectivity perspective:**
The ChannelFlag field (-1 for bad, 1 for good) is stored per file in the Brainstorm .mat
data structure. For scripted connectivity pipelines operating on large SEEG datasets, correct
reading and application of ChannelFlag is essential before computing any connectivity matrix.

A scripted pipeline must:
  1. Read ChannelFlag from each data file before extracting signal time series.
  2. Construct the connectivity matrix only from channels where ChannelFlag = 1.
  3. Document which channels were excluded in the pipeline log.
  4. Apply consistent exclusion across all files contributing to the same connectivity
     analysis session.

Failure to read ChannelFlag programmatically is one of the most common sources of silent
quality errors in automated connectivity analysis pipelines, where bad channels are included
without any explicit error or warning.

[EXPERT NOTE: When raw data files are processed, both mat.ChannelFlag and mat.F.channelflag
must be checked. Checking only one field can result in inconsistent exclusion behavior where
the channel appears excluded in the GUI but is still included in a custom scripted analysis
that reads directly from mat.F.]

---

## Key Connectivity Concepts Introduced

| Metric / Concept | Formula | Limitation Specific to Bad Channels | Epilepsy Use |
|---|---|---|---|
| Coherence | Cxy(f) = |Sxy(f)|^2 / (Sxx(f)*Syy(f)) | Artifact shared across channels inflates Sxy(f); entire row/column of matrix becomes unreliable | Spurious SOZ-to-network outflow coherence from noisy SEEG contact |
| PLV | PLV = |<e^{i(phi_x - phi_y)}>| | Stable-phase artifact produces near-unity PLV; variable trial N reduces estimator reliability per pair | Artifactual seizure-phase synchrony if bad contact retained |
| Imaginary Coherence / wPLI | Im(Cxy); wPLI = <|Im(Cxy)| * sign(Im(Cxy))> / <|Im(Cxy)|> | Mitigates zero-lag volume conduction but not non-zero-lag hardware artifacts | Preferred metrics when volume conduction is a concern; still require bad channel exclusion |
| Graph degree | k_i = sum_j A_ij | Bad channel inflates or suppresses degree depending on artifact type; hub status misidentified | False hub detection at artifact-contaminated SEEG contact |
| Betweenness centrality | BC_i = sum_{s,t} sigma_st(i) / sigma_st | Removal of a high-centrality bad node dramatically alters path structure of remaining graph | Exclusion of a true network bridge contact distorts entire topology |
| Small-world index | sigma = (C/C_r) / (L/L_r) | Must recompute C_r and L_r from random networks matched to reduced N after exclusion | Spurious small-world shifts if normalization not updated after node removal |
| Epileptogenicity Index (EI) | Time-frequency ratio of ictal to pre-ictal energy [CITATION NEEDED: Bartolomei] | Intermittent HFO artifact can elevate EI of a non-epileptogenic contact | Research-only SOZ localization hypothesis; not validated as standalone clinical tool |

---

## Multimodal Connectivity Integration Notes

**Functional-structural integration after bad channel exclusion:**

When combining functional connectivity (FC) from EEG/SEEG with structural connectivity (SC)
from diffusion MRI tractography, the parcellation or node set must correspond across
modalities. If SEEG contacts are excluded due to bad channel marking, the functional
connectivity matrix has fewer nodes than a full implantation-based atlas would predict. The
SC matrix derived from tractography between those same anatomical regions still contains the
full set of nodes.

Two approaches exist:
  1. Remove the corresponding rows and columns from the SC matrix to match the reduced FC
     node set — preserving direct FC-SC comparability at the cost of losing structural
     information for the excluded region.
  2. Treat the excluded FC node as missing data and use FC-SC correlation analyses that
     accommodate missing nodes (e.g., masking, imputation) — preserving more structural
     information but introducing assumptions about the missing FC values.

[EXPERT NOTE: Neither approach fully recovers the information lost by bad channel exclusion.
The optimal strategy depends on whether the excluded contact's anatomical region is critical
to the research question. If excluded contacts cluster near the hypothesized SOZ, the
FC-SC comparison may be systematically biased in the most clinically relevant network region.]

[UNCERTAIN: whether Brainstorm's multimodal integration tools (source estimation with MRI
anatomy, scout-based connectivity) provide an automated mechanism for handling missing SEEG
contacts in the FC-SC alignment step; source documentation does not describe this explicitly]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All connectivity-based inferences about seizure onset zones, epileptogenic networks, or
surgical targets are investigational research hypotheses requiring validation within a full
clinical evaluation by a qualified multidisciplinary epilepsy team.

CONNECTIVITY ENRICHMENT: docs/processed/tutorial-badchannels-connectivity-enriched.md
