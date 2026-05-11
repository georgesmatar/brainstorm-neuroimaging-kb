---
agent: connectivity-expert
source_tutorial: averaging
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 16 — Average Response

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.

---

## Connectivity Analysis Context

Tutorial 16 covers trial averaging to produce evoked responses (ERP/ERF). At first glance,
averaging appears to be a pure preprocessing step with no direct connectivity content.
In fact, it occupies a foundational and often underappreciated position in the
functional connectivity pipeline:

1. **Evoked vs. induced responses and their relevance to connectivity.** Averaging extracts
   the phase-locked (evoked) component and systematically suppresses the non-phase-locked
   (induced) component. Connectivity metrics such as Phase-Locking Value (PLV), coherence,
   and Amplitude Envelope Correlation (AEC) are computed from induced oscillatory activity,
   not the evoked average. Understanding what averaging preserves and what it destroys is
   therefore a prerequisite for selecting the correct connectivity analysis approach.

2. **Spike-triggered averaging as a network analysis tool.** In SEEG, averaging triggered on
   interictal spikes recovers the propagation time-course of epileptic discharges across the
   implanted contact array. This is an explicit connectivity application of the averaging
   framework.

3. **Grand averaging and group-level connectivity studies.** The grouping strategies and
   weighted averaging concepts introduced here apply directly when aggregating
   connectivity matrices across runs, sessions, and subjects.

4. **Source-space connectivity requires clean source estimates, which require clean averages.**
   Because Tutorial 22 (Source Estimation) uses averaged files as input, and because
   source-space connectivity (Tutorial 24 time-frequency, and downstream PDC/PLV/AEC analyses)
   inherits the noise floor of those source estimates, the SNR properties introduced here
   propagate all the way to connectivity metrics.

---

## Step-by-Step Expert Notes

### Step 1: Computing the Evoked Average

**Connectivity perspective:**

The arithmetic mean across N trials implements noise suppression via the central limit theorem:

    ERP[t] = (1/N) * sum_{i=1}^{N} trial_i[t]

Random noise variance decreases as 1/N, so SNR improves as sqrt(N). This exploits the
assumption that the signal of interest is phase-locked to the stimulus (same polarity and
latency on every trial) while noise is uncorrelated across trials.

The critical connectivity implication is what this operation destroys: any brain oscillation
that is not strictly phase-locked to the stimulus is attenuated proportionally to its
across-trial phase variance. Induced gamma-band activity (30-80 Hz), which carries coupling
information in many connectivity metrics, is substantially cancelled by averaging. If the
research question is about connectivity (not merely evoked amplitude), induced activity must
be analyzed in single-trial data, not the average.

Specifically:
- **Coherence and PLV** computed on averaged data measure phase-locked coupling, not
  general functional connectivity. This is appropriate for characterizing evoked network
  responses but is not equivalent to resting-state or ictal connectivity.
- **AEC (Amplitude Envelope Correlation)** computed on averaged data reflects the
  envelope of the evoked response, not broadband induced coupling.
- **Granger causality and PDC** require single-trial time series for valid causal inference;
  computing them on an averaged file would conflate the evoked propagation sequence with
  genuine directional coupling.

**Volume conduction / reference note:**

Averaging does not mitigate volume conduction. A scalp EEG average will still contain the
spurious topographic spread inherent in the sensor array. The 2D topographic maps shown
at Step 3 reflect both true neural generators and the smearing of field potentials through
skull and scalp. Any spatial interpretation of an averaged EEG waveform carries this
caveat. SEEG averages are less affected by volume conduction because bipolar referencing
between adjacent contacts is standard practice and substantially limits the field spread.

**Epilepsy network application:**

Spike-triggered averaging in SEEG is a direct connectivity application. By setting the
averaging trigger to the peak of an interictal epileptiform discharge (IED) detected at a
reference contact, the resulting average reveals the temporal sequence of discharge
propagation across all other contacts. This temporal order is an implicit directed
connectivity measure: contacts that show deflections earlier than the trigger contact are
putative drivers (or at least earlier nodes in the propagation network), while contacts
showing later deflections are propagation targets.

Research suggests that contacts with the earliest and largest spike-triggered responses
overlap substantially with the seizure onset zone (SOZ) as defined by ictal recordings
[CITATION NEEDED: systematic comparison of spike-triggered averaging vs. ictal SOZ in SEEG].
However, this overlap is imperfect because IED propagation networks and ictal networks can
differ. This is an active research question and spike-triggered averaging should not be used
as a standalone SOZ localizer.

[EXPERT NOTE: Spike-triggered averaging requires careful selection of the reference contact
and spike detection threshold. Template matching or derivative-based detectors are commonly
used. Mixed results across centers mean this should be treated as a hypothesis-generating
tool, not a clinical decision support instrument.]

**Graph theory integration:**

Not directly applicable at the averaging stage. However, the spike-triggered average output
can be converted into a directed graph by thresholding the propagation delay matrix: each
SEEG contact is a node, each detected propagation link (contact A drives contact B with
delay d) is a directed weighted edge. Betweenness centrality computed on this graph
identifies contacts that lie on the most propagation pathways — the hub hypothesis of
epileptic networks predicts these hubs are disproportionately likely to overlap with the SOZ
[EXPERT NOTE: This is a research hypothesis with variable replication across centers].

---

### Step 2: Grouping Options for Averaging

**Connectivity perspective:**

The grouping hierarchy introduced here — per-run, per-subject, grand average — maps
directly onto the three levels at which connectivity matrices are typically aggregated in
group studies:

- **Run-level connectivity:** Compute connectivity matrices from single-trial epochs within
  each run, then aggregate (average) the matrices across runs. This is analogous to the
  "by trial group (folder)" option and is the recommended approach when runs differ in
  head position (MEG) or electrode impedance (EEG).
- **Subject-level connectivity:** Average run-level connectivity matrices with weighting by
  number of trials, analogous to the "weighted average" function used here. This parallels
  the Leff-weighted averaging logic.
- **Group-level connectivity:** Average subject-level matrices across the patient group.
  Grand-averaging connectivity matrices without weighting by trial count introduces the same
  bias described in Step 6: subjects with fewer clean epochs contribute equal weight despite
  noisier matrices.

**Volume conduction / reference note:** Not specifically applicable to this grouping
configuration step.

**Epilepsy network application:**

In epilepsy group studies comparing patient subgroups (e.g., responders vs. non-responders
to drug treatment, or different epilepsy syndromes), grand averaging of connectivity matrices
requires careful matching of conditions and electrode coverage. Patients with focal epilepsy
often have heterogeneous implantation schemes in SEEG, making direct matrix comparison
without spatial normalization problematic. Source-space connectivity on a common anatomical
template (MNI space) is one solution, but introduces interpolation errors.
[UNCERTAIN: best practice for cross-subject SEEG connectivity averaging is not established
as a single consensus method]

**Graph theory integration:**

Grand-averaged connectivity matrices are the starting point for group-level graph analysis.
The same trial-balancing arguments (Step 6) apply: an unbalanced average of connectivity
matrices can produce spurious group differences in degree, clustering coefficient, or path
length simply because of SNR differences across groups.

---

### Step 3: Visual Exploration of Averaged Response

**Connectivity perspective:**

**Global Field Power (GFP)** is defined as:

    GFP[t] = sqrt( mean_i( (V_i[t] - mean_j(V_j[t]))^2 ) )

GFP is the spatial standard deviation across sensors at each time point and is
reference-independent for EEG (unlike individual channel amplitudes). GFP peaks identify
moments of maximum spatial coherence of the evoked response — these are the time points at
which a dominant network pattern is active.

From a connectivity perspective, GFP peaks are the optimal windows for computing
instantaneous connectivity metrics such as PLV or coherence from the evoked response,
because at these moments the signal-to-noise ratio for phase estimation is highest. Applying
PLV or coherence computed in narrow windows around GFP peaks to characterize the
evoked connectivity network is methodologically more defensible than computing connectivity
over the full epoch.

The 40 Hz low-pass filter applied for visualization is noteworthy: it removes gamma-band
activity (>40 Hz) which carries important coupling information in epilepsy research
(gamma-band coherence, high-frequency oscillations). For visual quality checking of the
average this filtering is appropriate. For connectivity analysis, a separate unfiltered
or more narrowly bandpassed dataset should be used.

**Volume conduction / reference note:**

The 2D topographic map shown alongside the butterfly view reflects true neural generators
convolved with the volume conduction kernel. In EEG, the apparent spatial spread of a focal
generator can extend across 5-10 cm on the scalp surface. This means that topographic
features that appear as inter-regional coherence may instead reflect a single generator
picked up by multiple electrodes. Imaginary coherence (Im(C_xy)) is the recommended
measure for avoiding this artifact: it is zero for perfectly synchronous (zero-lag) coupling,
which volume conduction predominantly produces.

**Epilepsy network application:**

GFP in the context of spike-triggered averages quantifies the global field strength of the
interictal discharge propagation at each post-spike latency. A biphasic GFP time course
(two peaks) may indicate a primary discharge at one node followed by propagation and
secondary activation at a distal node, providing implicit network connectivity information.
[CITATION NEEDED: systematic use of GFP in IED propagation characterization]

**Graph theory integration:** Not directly applicable at this visualization step.

---

### Step 4: Interpreting ERP Components

**Connectivity perspective:**

ERP components reflect the sequential activation of distributed cortical networks. Each
component can be interpreted as the network output of a specific cortical system:

- **N100 (~95 ms):** Primary and secondary auditory cortex activation. In connectivity
  terms, this reflects the feedforward sweep from thalamus to primary auditory cortex
  (A1) and from A1 to belt areas. Granger causality analysis on single-trial data in this
  window would be expected to show thalamo-cortical directed influence.
- **MMN (~230 ms):** Deviance detection network, involving bilateral superior temporal
  gyrus and inferior frontal cortex. The MMN reflects a prediction error signal that
  propagates from frontal cortex back to auditory cortex (top-down). This component is
  a prime target for directed connectivity analysis (DTF or PDC) examining frontal-temporal
  connectivity differences between standard and deviant conditions.
- **P300 (~300 ms):** Parieto-frontal attention and working memory network. Coherence
  between frontal and parietal regions in the 300-500 ms window is an established
  connectivity correlate of P300 generation [CITATION NEEDED: frontal-parietal coherence
  and P300].

[EXPERT NOTE: Component labels are conventions derived from scalp EEG literature. MEG
equivalents (ERF components) may have different scalp projection patterns and are better
interpreted in source space before component-to-region mapping is attempted.]

**Volume conduction / reference note:**

The fact that P300 shows clearly in EEG but not consistently in MEG is partly attributable
to the different sensitivities of the two modalities to radial vs. tangential sources.
P300 generators in parietal cortex include radially oriented dipoles (detected by EEG,
not MEG). This source-orientation issue is distinct from volume conduction but similarly
affects spatial connectivity interpretation.

**Epilepsy network application:**

Research suggests that N100 amplitude is reduced ipsilateral to the SOZ in temporal lobe
epilepsy, reflecting local network disruption of auditory cortex function. MMN amplitude
reduction has been reported in several epilepsy syndromes and is hypothesized to reflect
disrupted prediction-error signaling in fronto-temporal networks. These ERP biomarkers
are investigational — they characterize network dysfunction but do not localize the SOZ.

P300 latency prolongation (>380 ms) is observed in epilepsy patients with frequent
subclinical seizures and is a potential biomarker of cognitive network slowing. Any clinical
interpretation of these components in individual patients requires integration with full
neuropsychological evaluation. [Label as investigational research.]

**Graph theory integration:** Not directly applicable here.

---

### Step 5: Handling Bad Channels in Averages

**Connectivity perspective:**

The channel-wise bad-trial logic introduced here has a direct parallel in connectivity
matrix estimation: when some channel pairs have different numbers of artifact-free samples,
the resulting connectivity matrix has non-uniform statistical reliability across entries.
Specifically:

- Channel pairs where both channels were clean in all N trials yield connectivity estimates
  with effective N = N.
- Channel pairs where one or both channels had frequent artifacts yield estimates from
  fewer trials, with higher variance.

This non-uniform reliability becomes a problem when the connectivity matrix is thresholded
to build a graph for network analysis. An edge between two "noisy" channels may survive
thresholding due to a spuriously high connectivity estimate from a small sample, producing
false-positive edges. Conversely, a true connection between two channels with moderate
artifact rates may be attenuated below threshold.

**Recommended mitigation:** Use a minimum-trial-count threshold per channel pair. Discard
connectivity estimates computed from fewer than a pre-specified minimum number of
artifact-free samples (commonly N = 20-30 trials minimum; [UNCERTAIN: no single consensus
minimum exists across connectivity methods]).

**Volume conduction / reference note:**

Bad channel interpolation (not performed in this tutorial but relevant to connected
preprocessing steps) can introduce artificial correlations between the interpolated channel
and its neighbors if spherical spline interpolation is used. Connectivity measures between
interpolated channels and their spatial neighbors should be interpreted with caution.

**Epilepsy network application:**

In SEEG studies, contacts in the seizure onset zone frequently have high impedance or show
frequent artifact from proximity to epileptogenic tissue. This means SOZ contacts may
systematically have worse data quality, leading to underestimation of their connectivity
when artifact exclusion is applied. This creates a methodological bias: the contacts of
greatest clinical interest are precisely those most likely to be degraded by artifact
exclusion, potentially leading to underestimation of their hub status in the connectivity
graph.

**Graph theory integration:**

When constructing a connectivity graph from a matrix with non-uniform channel quality,
degree and betweenness centrality estimates for nodes corresponding to noisy channels should
be flagged as unreliable. Sensitivity analysis (recomputing graph metrics with vs. without
interpolated or low-quality channels) is recommended before drawing conclusions about hub
structure.

---

### Step 6: Selecting Equal Numbers of Trials

**Connectivity perspective:**

Trial-count imbalance is a significant confound in connectivity analysis. Connectivity
estimators that rely on spectral methods (coherence, PLV, PDC) are sensitive to the
number of trials (or epochs) used for spectral averaging. With fewer trials:

- Coherence estimates have higher variance (wider confidence intervals)
- PLV estimates are positively biased for small N (PLV > 0 even for uncoupled signals
  due to finite-sample effects)
- The Granger causality F-statistic has lower power

The uniformly distributed selection strategy (round(linspace(1, Nf, Ns))) introduced here
is directly applicable to connectivity studies: when comparing connectivity between two
conditions or two groups, the number of trials used to estimate each connectivity matrix
should be equated to avoid SNR-driven differences being misinterpreted as condition or
group differences.

[EXPERT NOTE: For PLV specifically, a finite-sample bias correction exists (subtracting
1/N from the raw PLV estimate) but is rarely implemented in practice. Matched trial counts
between conditions is the more robust and widely used approach.]

**Volume conduction / reference note:** Not specifically applicable to this step.

**Epilepsy network application:**

In epilepsy research, the number of artifact-free interictal epochs available varies
substantially across patients (some patients have frequent IEDs, others have sparse IEDs).
When comparing connectivity matrices between patients or between pre- and post-treatment
states, trial-count matching is essential to avoid spurious group differences. The
uniformly-distributed selection strategy introduced here is directly applicable.

**Graph theory integration:**

Graph metrics (degree, clustering, path length, betweenness centrality) derived from
connectivity matrices estimated from unequal numbers of trials are not directly comparable.
The apparent small-world index sigma = (C/Cr) / (L/Lr) can be artifactually elevated in
the condition with more trials simply because its connectivity matrix has lower noise and
thus a higher apparent density after thresholding. Matched trial counts are a prerequisite
for valid group-level graph comparisons.

---

### Step 7: Standard Error Computation and Display

**Connectivity perspective:**

Standard error of the evoked response at each time point and sensor:

    SE[channel, t] = SD[channel, t] / sqrt(N_good_trials)

where SD is the across-trial standard deviation. This provides a single-electrode estimate
of response reliability. In connectivity analysis, the analog is the across-trial variability
of the connectivity estimate itself.

For PLV, the across-trial bootstrap confidence interval can be estimated by resampling
trials. For coherence, the standard error of the spectral estimate is a function of the
number of independent spectral samples (tapers or trial count). The standard error
framework introduced here for amplitude thus extends naturally to connectivity metrics.

The Std field saved in the Brainstorm average file can also be used to compute
Signal-to-Noise ratio maps:

    SNR[channel, t] = |ERP[channel, t]| / SE[channel, t]

High-SNR time-channel points are the most reliable inputs for subsequent connectivity
analysis. Using only high-SNR channels/timepoints for connectivity estimation is a
valid noise-reduction strategy.

**Volume conduction / reference note:**

Standard error computed from sensor-level EEG data reflects both true neural variability
and volume-conducted noise that is spatially correlated across sensors. This means the
standard error at adjacent electrodes will be correlated, and interpreting the shaded band
display as independent estimates for each sensor is incorrect for EEG. MEG averages are
less affected by this spatial correlation of noise, making the standard error display more
interpretable per-sensor.

**Epilepsy network application:**

In spike-triggered averaging for IED analysis, standard error bands quantify the
consistency of the discharge across the detected spike events. A narrow standard error
around the average waveform indicates stereotyped, reproducible discharge morphology —
a feature associated with focal epileptogenic tissue. Broad standard error may indicate
that the trigger detected a heterogeneous mixture of spike morphologies from different
generators, suggesting the reference contact captures propagated activity from multiple
upstream sources rather than a primary generator.

**Graph theory integration:**

Standard error of the evoked response is not directly used in graph construction.
However, it informs the reliability of source estimates derived from the average
(Tutorial 22), which in turn determines the reliability of source-space connectivity nodes.
A node whose source estimate is dominated by high standard error channels will have an
unreliable time course, and connectivity edges involving that node should be treated with
caution.

---

## Key Connectivity Concepts Introduced

| Metric / Concept | Formula | Limitations | Epilepsy Research Use |
|---|---|---|---|
| **Phase-locked vs. induced response** | Averaging preserves phase-locked component; induced component is attenuated as 1/sqrt(N) | Averaging cannot be used to study induced connectivity (e.g., gamma coherence, PAC) | Evoked: ERP biomarkers of network dysfunction; Induced: requires single-trial connectivity methods |
| **GFP as spatial coherence index** | GFP[t] = sqrt(mean_i((V_i[t] - mean(V[t]))^2)) | Reference-independent for EEG; sensor-geometry-dependent for MEG | GFP peaks in spike-triggered averages reveal propagation timing |
| **Spike-triggered averaging as implicit directed connectivity** | Average triggered on IED peak at reference contact; propagation time course across contacts | Does not provide formal directionality measure; requires accurate spike detection | Putative SOZ identification; IED network characterization (investigational) |
| **PLV finite-sample bias** | PLV upward bias ~ 1/N for uncoupled signals | Positive bias inflated for small N; matched trial counts between conditions required | Group comparison of connectivity requires trial equalization |
| **Coherence standard error** | Inversely proportional to sqrt(number of spectral samples) | Wider confidence intervals with fewer trials | Connectivity comparison between pre/post treatment or patient groups requires matched N |
| **Non-uniform matrix reliability** | Channel pairs with differing artifact rates yield connectivity estimates with differing variance | False-positive edges in low-quality channel pairs after thresholding | SOZ contacts may have systematically lower data quality, biasing hub detection |

---

## Multimodal Connectivity Integration Notes

**Functional-to-structural connectivity pipeline via averaging:**

The averaging step in this tutorial is the gateway to source-space functional connectivity,
which is in turn the functional layer that can be compared against structural connectivity
derived from diffusion MRI tractography. The full pipeline is:

1. **Tutorial 16 (this tutorial):** Clean evoked averages with maximized SNR
2. **Tutorial 22:** Source estimation projects sensor-space data to cortical surface nodes
3. **Tutorial 24:** Time-frequency analysis on source time courses extracts band-limited
   amplitude envelopes and phase information
4. **Connectivity metrics** (PLV, AEC, coherence, PDC) computed between source node time
   courses define the functional connectivity (FC) matrix
5. **DTI tractography** (external to Brainstorm introduction series) defines the structural
   connectivity (SC) matrix as FA-weighted streamline density between the same cortical
   regions
6. **SC-FC coupling:** Pearson correlation between corresponding SC and FC matrix entries
   tests the hypothesis that stronger structural connections support stronger functional
   coupling. Research suggests SC-FC coupling is region- and frequency-dependent
   [CITATION NEEDED: specific SC-FC coupling papers in epilepsy]

**Averaging quality directly propagates to connectivity quality:** A noisy average (few
trials, residual artifacts) produces a noisy source estimate (Tutorial 22), which produces
unreliable source time courses, which produce high-variance connectivity estimates. The
trial-balancing and standard error concepts from Tutorial 16 therefore set the quality
ceiling for all downstream connectivity and graph analyses.

**Evoked connectivity vs. resting-state connectivity:**

The averaging tutorial focuses on stimulus-evoked responses. Connectivity analysis in
epilepsy research is predominantly performed on resting-state data (interictal EEG/SEEG,
resting-state fMRI) rather than on evoked responses. The pipeline to resting-state
connectivity bypasses the averaging step entirely: single-trial epochs from resting-state
recordings are used directly as input to connectivity estimators. The trial-selection and
SNR concepts from Tutorial 16 still apply, but the evoked average itself is not computed.

**IED network characterization as a connectivity bridge:**

Spike-triggered averaging (mentioned in Step 1) is a unique bridge between the evoked
response framework and connectivity analysis: it uses the averaging machinery on
interictal data to characterize the IED propagation network, which is a form of
event-related directed connectivity. This makes Tutorial 16 directly applicable to
epilepsy network research even though the tutorial uses an auditory oddball paradigm as
its primary example.

[CONTENT GAP: No guidance in this tutorial on minimum trial count required for stable
connectivity estimates derived from evoked responses — typically 30-50 trials minimum
is recommended for reliable PLV, but this is context- and frequency-dependent.]

[CONTENT GAP: No description of how spike-triggered averaging parameters (trigger channel
selection, spike detection method, rejection window for adjacent spikes) affect the
resulting IED propagation network estimate.]

---

## Summary: Averaging as a Connectivity Pipeline Foundation

Trial averaging in Brainstorm Tutorial 16 serves three roles in the connectivity analysis
pipeline:

1. **Quality control gate:** The SNR of the average (improved by maximizing clean trial
   count, matched across conditions) determines the quality of all downstream source
   estimates and connectivity metrics.

2. **Evoked connectivity substrate:** The averaged ERP/ERF directly encodes the temporal
   sequence of network activations (N100 → MMN → P300 cascade) and can be used to
   characterize evoked functional connectivity when combined with source estimation.

3. **IED network tool:** Spike-triggered averaging is an epilepsy-specific connectivity
   application of the same averaging framework, enabling implicit directed connectivity
   estimation from interictal discharges.

Understanding what averaging preserves (phase-locked responses) and what it destroys
(induced oscillations, non-phase-locked coupling) is the essential conceptual prerequisite
for selecting appropriate connectivity methods in any subsequent analysis step.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All epilepsy network findings described above are investigational research results.
Clinical decisions regarding seizure onset zone localization or surgical planning require
integration with full clinical evaluation by qualified multidisciplinary teams.
