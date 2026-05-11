# Technical Companion: Tutorial 11 — Bad Channels

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** EEG/MEG/SEEG signal acquisition basics; power spectral density interpretation (Tutorial 10); raw data review in Brainstorm (Tutorial 5); topographic display interpretation (Tutorial 6)
> **Source:** [Brainstorm Tutorial 11 — Bad Channels](https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels)
> **Medical disclaimer:** Research and education only. Not medical advice. Epilepsy diagnosis and surgical planning require qualified medical professionals.

---

## Overview

Bad channel identification is the most consequential quality control decision in an EEG, MEG, or SEEG preprocessing pipeline. Every operation that follows — referencing, filtering, artifact decomposition with SSP or ICA, noise covariance estimation, source estimation, and functional connectivity analysis — is corrupted when sensors recording hardware noise rather than biological signal are silently included. This tutorial introduces the manual workflow for identifying and flagging such channels in Brainstorm: inspecting time series, power spectral density profiles, and scalp topographies; setting the per-channel ChannelFlag field to -1 to exclude channels non-destructively; managing flags across multiple files via the database explorer; and understanding how flags propagate into epoch and averaging operations. The tutorial also documents the internal data structure (mat.ChannelFlag and mat.F.channelflag) necessary for scripted pipelines. For epilepsy SEEG research, the tutorial carries a deeper significance: distinguishing a genuinely broken electrode contact from one recording authentic pathological activity (interictal spikes, high-frequency oscillations, ictal bursts) is a clinically significant interpretive task that cannot be reduced to spectral thresholds and requires domain knowledge of epilepsy electrophysiology.

---

## Mathematical Foundations

### Variable-N Channel Averaging

**The problem:** When different channels are bad in different subsets of trials, a naive average that uses a fixed trial count N for all channels would either exclude whole trials (losing statistical power) or include bad-channel samples (contaminating the average). Brainstorm resolves this by computing each channel's average over only the trials where that channel was marked good.

**Mathematical formulation:**

```
avg(ch) = [sum_{k : ChannelFlag_k(ch) = 1} x_k(ch)] / N_eff(ch)

where:
  N_eff(ch) = |{k : ChannelFlag_k(ch) = 1}|
```

| Variable | Definition | Units / Range |
|---|---|---|
| avg(ch) | Evoked average waveform for channel ch | µV (EEG) or fT (MEG) |
| x_k(ch) | Signal sample matrix for trial k, channel ch | µV or fT |
| ChannelFlag_k(ch) | Good/bad flag for channel ch in trial k | 1 (good) or -1 (bad) |
| N_eff(ch) | Effective number of good trials for channel ch | Integer [1, N_total] |

**Derivation sketch:** This is the sample mean estimator restricted to the good-trial subset. It is unbiased for the true evoked response provided the bad-trial subset is missing at random with respect to the stimulus-locked signal. It is biased if channels are more likely to be bad during specific stimulus conditions or at specific phases of the recording.

**Interpretation:** N_eff varies across channels. Channels with low N_eff have higher variance in their average:

```
Var[avg(ch)] ≈ sigma^2(ch) / N_eff(ch)
```

Direct amplitude comparisons between channels with very different N_eff values are statistically unreliable. Reporting only a single trial count N for a dataset with heterogeneous bad channels is misleading — N_eff per channel should be reported or at minimum its range.

---

### Common Average Reference Contamination

**The problem:** Common average referencing (CAR) is the most widely used re-referencing scheme for EEG. It subtracts from each channel the instantaneous mean across all channels. If a bad channel is included in this mean, its noise is redistributed to every other channel.

**Mathematical formulation:**

```
x_ref(i, t) = x(i, t) - (1/N) * sum_{j=1}^{N} x(j, t)
```

If channel j* is bad with noise n(j*, t):

```
x_ref(i, t) = x(i, t) - (1/N) * [sum_{j != j*} x(j, t) + n(j*, t)]
            = x_true_ref(i, t) - n(j*, t) / N
```

| Variable | Definition | Units / Range |
|---|---|---|
| x(i, t) | Signal at channel i, time t | µV |
| N | Total number of channels included in reference | Integer |
| n(j*, t) | Noise at bad channel j* | µV |
| x_ref(i, t) | Re-referenced signal at channel i | µV |

**Interpretation:** Each good channel receives an additive noise term n(j*, t)/N from the bad channel. For dense 256-channel EEG, the contamination per good channel is 1/256 of the bad channel's noise amplitude — small but non-zero. For a 20-contact SEEG shaft, the contamination is 1/20 — five percent of the bad channel's noise injected into every other contact. The effect is proportional to 1/N, making it most damaging in sparse recording configurations typical of intracranial EEG.

---

### Coherence Inflation from Shared Artifact

**The problem:** A bad channel sharing artifact with neighboring channels produces spuriously elevated coherence across all pairs involving that channel.

**Mathematical formulation:**

```
C_xy(f) = |S_xy(f)|^2 / [S_xx(f) * S_yy(f)]
```

If x(t) = signal + artifact and y(t) = signal' + epsilon * artifact (partial artifact leakage):

```
S_xy(f) = S_signal_xy(f) + epsilon * S_artifact(f)
```

The coherence at artifact frequency f_a is elevated by epsilon * S_artifact(f_a), independent of any true neural synchrony.

| Variable | Definition | Units / Range |
|---|---|---|
| S_xy(f) | Cross-spectral density between channels x and y | µV² / Hz |
| S_xx(f), S_yy(f) | Auto-spectral densities | µV² / Hz |
| C_xy(f) | Magnitude-squared coherence | [0, 1] |
| epsilon | Fraction of artifact shared between channels | [0, 1] |

**Interpretation:** Even a small epsilon produces detectable coherence inflation at narrowband artifact frequencies (50/60 Hz, harmonics). For broadband noise artifacts (e.g., a broken cable), inflation spans all frequencies, making all connectivity estimates involving that channel unreliable across the spectrum.

---

### Phase-Locking Value and Variable Trial Counts

**The problem:** PLV measures inter-trial consistency of instantaneous phase differences. When channels have different numbers of good trials, PLV estimates for different pairs are based on different sample sizes, producing heterogeneous statistical reliability across the connectivity matrix.

**Mathematical formulation:**

```
PLV_xy = (1 / N_eff_xy) * | sum_{k in K_xy} exp(i * [phi_x_k(t) - phi_y_k(t)]) |

where K_xy = {k : ChannelFlag_k(x) = 1 AND ChannelFlag_k(y) = 1}
      N_eff_xy = |K_xy|
```

| Variable | Definition | Units / Range |
|---|---|---|
| phi_x_k(t) | Instantaneous phase of channel x in trial k at time t | radians |
| K_xy | Set of trials where both channels x and y are good | subset of {1,...,N_total} |
| N_eff_xy | Effective trial count for the pair (x, y) | Integer [0, N_total] |
| PLV_xy | Phase-locking value for the pair | [0, 1] |

**Interpretation:** If x is bad in 20% of trials and y is bad in 40% of trials, the intersection K_xy may contain substantially fewer trials than either channel individually, depending on whether their bad trial sets overlap. PLV estimated from small N_eff_xy has high variance and is prone to extreme values. The minimum recommended effective trial count for reliable PLV estimation is approximately 30–50 trials, though this depends on true effect size. [UNCERTAIN: no single published standard for minimum trial count in PLV estimation.]

---

### Spherical Spline Interpolation (Topographic Display)

**The problem:** When a channel is marked bad, the topographic display shows a hole unless the missing location is estimated from neighbors. Brainstorm performs spatial interpolation for display purposes.

**Mathematical formulation (spherical spline, Perrin et al.):**

```
V(theta) = sum_{n=1}^{inf} (2n+1) / [n^(m)(n+1)^(m) * 4*pi] * P_n(cos theta) * lambda_n
```

In practice, interpolation solves a linear system:

```
[G + lambda*I] * c = v
```

where G_ij = g(cos theta_ij), g(x) = sum of Legendre polynomial series, c is the coefficient vector, v are the observed values at good electrodes, and lambda is a smoothing regularizer.

| Variable | Definition | Units / Range |
|---|---|---|
| theta_ij | Angular distance between electrodes i and j on scalp | radians |
| P_n | Legendre polynomial of degree n | scalar |
| m | Spline order controlling smoothness | typically 4 |
| lambda | Tikhonov regularization parameter | small positive scalar |
| c | Interpolation coefficients | vector, same units as V |

**Critical caveat:** This interpolation is display-only in Brainstorm. The estimated value at the bad channel location is NOT written back to the data matrix and is NOT used in any computation: not in source estimation, not in connectivity analysis, not in referencing. [UNCERTAIN: exact interpolation method used by Brainstorm not confirmed from source documentation; likely spherical spline following Perrin et al. (1989) but this must be verified in the Brainstorm source code.]

**Reference:** Perrin F, Pernier J, Bertrand O, Echallier JF (1989). Spherical splines for scalp potential and current density mapping. Electroencephalography and Clinical Neurophysiology. [CITATION NEEDED: confirm exact citation details]

---

## Signal Processing and Neuroimaging Concepts

### Bad Channel Failure Modes in EEG

**What it is:** A bad channel is a sensor whose recorded signal is dominated by hardware noise rather than biological signal. In scalp EEG, manifestations include:

- **Flat line (open circuit):** Broken wire or disconnected contact. Zero-variance signal at all time points. Spectral power near the digitizer noise floor.
- **Broadband elevated noise:** Poor scalp contact, broken cable insulation, or high electrode impedance. Noise floor elevated 10-100x above typical channels. PSD slope flattened or inverted.
- **Narrowband interference:** 50 or 60 Hz line noise with harmonics, typically from unshielded lead or degraded electrode paste. PSD shows sharp peaks at multiples of mains frequency.
- **Saturation / rail-to-rail signal:** Amplifier driven to its limits by large DC offset or excessive impedance. Signal alternates between the amplifier's positive and negative voltage rails.
- **Intermittent noise bursts (electrode pop):** Transient large-amplitude deflections from an electrode suddenly changing contact resistance. Not a sustained bad channel but a source of epoch-level artifacts.

**Why Brainstorm does it this way:** Brainstorm relies on human visual and spectral inspection because automated threshold-based detection produces both false positives (pathological signals misidentified as noise) and false negatives (subtle degradation missed by amplitude criteria). Tutorial 12 extends to automated detection, which complements but does not replace the manual workflow introduced here.

**Key parameters and their effect:**

- **Visual inspection window length:** Longer windows reveal intermittent problems; shorter windows are useful for confirming sustained noise. No single parameter — controlled by user.
- **PSD frequency range:** Inspecting 0-80 Hz reveals physiological signals (delta, theta, alpha, beta, gamma); inspecting 0-500 Hz reveals HFOs and noise floor characteristics.
- **Topography comparison:** Channels differing from all neighbors by more than approximately 3-5 standard deviations in amplitude are strong candidates; no fixed threshold in Brainstorm's manual workflow.

**Edge cases:** Epileptic spikes, ictal bursts, and high-frequency oscillations (HFOs) can superficially resemble artifact. This is the most dangerous failure mode in epilepsy datasets.

---

### Bad Channel Failure Modes Specific to SEEG Depth Electrodes

**What it is:** SEEG contacts have failure modes not present in scalp EEG, arising from the intracranial implantation environment:

1. **Peri-electrode microhemorrhage:** A small bleed along the electrode trajectory causes a conductive blood layer around the contact. Manifestation: sustained large-amplitude low-frequency drift below 1 Hz, progressive worsening over 24-48 hours post-implantation. [UNCERTAIN: this specific time course has not been systematically published; individual cases vary with hemorrhage volume and proximity to the contact.]

2. **Progressive impedance increase (gliotic reaction):** Tissue reaction to the foreign body raises contact impedance over monitoring days. Manifestation: progressive elevation of noise floor in PSD, reduced signal amplitude at low frequencies.

3. **Short-circuit between adjacent contacts:** Conductive fluid (blood or CSF) bridging two physically adjacent contacts fuses their signals. Manifestation: near-unity correlation between adjacent contacts; bipolar derivation (contact N minus contact N+1) shows a flat or near-flat line. This is the key diagnostic test.

4. **Open circuit (broken wire):** Complete disconnection produces a flat-line trace at digital zero or at the amplifier noise floor. In SEEG systems with integrated impedance monitoring, impedance above approximately 50 kOhm indicates open or high-resistance contact. [UNCERTAIN: impedance threshold varies by manufacturer and electrode type.]

5. **Reference electrode failure:** All contacts simultaneously appear noisy, indicating a system-level problem rather than individual contact failure. Distinguished from individual contact failure by the simultaneous onset across all channels.

**Key parameter for SEEG bad channel detection:** In bipolar referencing, contact N being bad contaminates two bipolar channels (N-1 minus N) and (N minus N+1). Both must be excluded.

---

### ChannelFlag: Non-Destructive Exclusion

**What it is:** An integer field stored in every Brainstorm data file that encodes per-channel quality status. Value 1 indicates good; value -1 indicates bad.

**Why Brainstorm does it this way:** Non-destructive flagging preserves raw data on disk. The bad channel's samples are retained but excluded from all computations. This allows retrospective review or restoration without reprocessing from the raw acquisition file.

**Storage architecture:**

- **Epoch files (.mat):** Only mat.ChannelFlag needs to be updated.
- **Raw continuous files (linked):** Both mat.ChannelFlag AND mat.F.channelflag must be updated. mat.F is the Brainstorm sFile structure that stores raw file metadata. Updating only mat.ChannelFlag for raw files creates an inconsistency that may cause bad channel markings to be silently reset on next file access.

**Key parameters:**

| Field | Location | Content | When updated |
|---|---|---|---|
| mat.ChannelFlag | Every data file | N_channels x 1 int array: 1 or -1 | All file types |
| mat.F.channelflag | Raw-linked files only | Equivalent flag in sFile structure | Raw files only |

**Edge cases:** Scripted pipelines that update mat.ChannelFlag without checking whether the file is raw-linked will silently fail to propagate bad channel status for continuous recording files. The symptom — markings appear saved but reset on next access — is difficult to diagnose in automated pipelines.

---

### Forward Model Spatial Coverage and Bad Channel Distribution

**What it is:** The BEM (boundary element method) forward model computes a leadfield matrix L of dimensions N_sensors x N_sources, where entry L(i,j) is the predicted signal at sensor i from a unit dipole at source j. When channels are marked bad, rows of L corresponding to those channels are excluded from the source estimation inverse problem.

**Why it matters:** The excluded rows represent spatial constraints on the cortical source distribution. Removing them makes the inverse problem less determined for cortical regions that were primarily sampled by the excluded sensors. Sensor sensitivity to cortical regions follows approximately a 1/r^2 falloff with distance, further modulated by the skull layer's low conductivity (~0.01 S/m versus ~0.33 S/m for brain tissue).

**Key parameters:**

- **Spatial clustering of bad channels:** A single isolated bad channel (e.g., Fp2 alone) has minimal impact on inverse solution quality. A cluster of four contiguous temporal electrodes creates a localized spatial blind spot precisely over the region of greatest epileptogenic interest in temporal lobe epilepsy.
- **Hemisphere asymmetry in bad channel distribution:** If bad channels cluster over one hemisphere, ipsilateral source estimates will have lower spatial accuracy, potentially producing false lateralization toward the contralateral hemisphere.

**Edge cases:** Topographic interpolation of bad channels fills the display gap visually but does NOT fill the corresponding rows of the leadfield matrix. Source estimation does not benefit from interpolation.

---

## Brainstorm Implementation Details

**ChannelFlag data structure:** Stored as a MATLAB double array of length N_channels in mat.ChannelFlag within each Brainstorm .mat data file. For raw continuous recordings, an identical flag is stored in mat.F.channelflag within the sFile raw file descriptor structure. A mismatch between these two fields produces inconsistent behavior across GUI and scripted access.

**File organization:** Each data file in the Brainstorm protocol folder (anat/, data/ subdirectories) independently stores its own ChannelFlag. Bad channel status is per-file, not per-subject or per-channel globally. This design enables different bad channel sets in different recording sessions from the same subject, which is clinically appropriate for long-term SEEG monitoring.

**Batch operations via database explorer:** Right-clicking a condition or subject folder in the database explorer exposes recursive bad channel operations: mark all bad, restore all good, view summary. These operations apply uniformly across all files in the selected tree without per-file preview. Reviewing the "View all bad channels" summary before batch operations is recommended.

**Topographic interpolation:** Brainstorm interpolates bad channel locations in 2D and 3D topography figures for visualization. The exact method is not documented in the tutorial source. [UNCERTAIN: likely spherical spline interpolation; verify in Brainstorm source code.] Interpolation is display-only and does not modify any data file.

**Processing order in Brainstorm pipeline:** Correct pipeline sequencing requires bad channel marking to precede:
1. Common average reference computation (to exclude bad channels from the mean)
2. SSP projector computation (Tutorial 13) — bad channels included in SSP distort the projector topography
3. ICA decomposition — bad channels produce large-variance components that dominate the decomposition
4. Noise covariance matrix estimation (Tutorial 21) — bad channels dominate the covariance, distorting regularization
5. Source estimation (Tutorial 22) — uses the noise covariance and the subset of good-channel leadfield rows

**Pipeline scripting:** Best practice for programmatic bad channel management is to use Brainstorm's db_* API functions rather than directly manipulating .mat fields. These functions handle the raw versus imported file distinction internally. [UNCERTAIN: exact function names (e.g., db_set_channel_bad) may vary across Brainstorm versions; verify against current API documentation.]

---

## Limitations and Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| Bad channel decision is binary (good/bad) | No partial weighting; a channel is either fully included or fully excluded | Channels with intermittent noise that affect only some frequency bands or only some time windows may be better handled by epoch-level or frequency-selective exclusion |
| Bad channel status is persistent within a recording session | Batch operations apply a fixed status across all files in a session | Channels with intermittent failure (electrode pop, temporary poor contact) may be good in some files and bad in others; session-level batch marking incorrectly excludes the good segments |
| Visual and spectral inspection is sufficient to identify bad channels | Human review of time series, PSD, and topography detects most failures | Channels with subtle artifact (low-amplitude broadband noise elevation, intermittent small-amplitude pops) may be missed; channels with pathological signals (IEDs, HFOs) may be incorrectly flagged |
| Topographic interpolation is display-only | Interpolated values are not used in any computation | Users may mistakenly believe that marking a channel bad and having it interpolated in the topography restores its data for analysis — it does not |
| Bad channel markings apply only to the current file unless batch operations are used | Session consistency requires explicit batch application | Marking a bad channel in one file while leaving it active in others produces inconsistent preprocessing across the session |
| Amplitude and spectral outliers are hardware noise | Automated amplitude thresholding identifies real bad channels | In epilepsy recordings, pathological signals (ictal bursts, IED clusters, HFOs) exceed amplitude thresholds and will be incorrectly flagged as bad channels by automated methods |

**What to do when assumptions break:**

- **Intermittent failure:** Mark bad at the epoch level for affected epochs; use "Edit good/bad channels" within individual epoch files.
- **Pathological signal versus hardware noise:** Apply the following heuristics — (1) examine the inter-ictal baseline period: a truly bad channel is bad continuously, a pathological channel is normal between events; (2) inspect the bipolar derivation for SEEG: a truly short-circuited pair shows a flat bipolar; (3) consult anatomical localization (CT-MRI coregistration) to confirm whether the contact is in brain tissue; (4) involve a clinical epileptologist for SEEG contacts near the presumed SOZ.
- **Clustered bad channels in one region:** Audit source estimation quality metrics (residual variance, dipole fitting confidence) for the affected cortical region before interpreting source results.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Manual visual/spectral inspection (Tutorial 11) | Preserves pathological signals; incorporates clinical knowledge; no false positives from threshold-crossing pathological signals | Slow; subjective; requires EEG/SEEG expertise; misses subtle broadband noise elevation | Always as a first pass for epilepsy SEEG datasets; final arbiter for channels near the SOZ |
| Automated amplitude thresholding (Tutorial 12) | Fast; reproducible; scales to large datasets | High false positive rate in epilepsy data (flags ictal contacts as bad); requires careful threshold parameterization | Large MEG/EEG datasets without pathological signals; initial screening before manual review |
| Correlation-based detection (e.g., EEGLAB's clean_rawdata) | Detects channels that are spatially decorrelated from all neighbors; catches subtle failures invisible to amplitude thresholding | Fails when many neighbors are simultaneously bad (correlated artifact); problematic in SEEG where inter-electrode correlation is low by anatomy | Dense scalp EEG arrays with spatially coherent signals; not recommended as primary method for SEEG |
| Impedance-based exclusion | Objective hardware measurement; directly measures electrode-tissue contact quality | Not available in all recording systems; high impedance does not guarantee bad signal; low impedance does not guarantee good signal | As a pre-recording quality check; not reliable as the sole criterion post-recording |
| Data reconstruction via spherical spline interpolation (EEGLAB eeg_interp, MNE-Python) | Restores the channel for analysis (not just display); preserves array dimensionality for subsequent processing | The interpolated channel is a linear combination of neighbors — coherence with those neighbors is artifactually elevated; should not be used for channels adjacent to the SOZ where independent information is critical | Dense-array scalp EEG studies where one or two isolated channels are bad and downstream analysis requires a fixed channel layout; not appropriate for SEEG |
| Robust PCA / outlier detection (e.g., PREP pipeline) | Automated; robust to the presence of multiple bad channels simultaneously | Requires preprocessing pipeline integration; introduces its own assumptions about signal structure | Large EEG datasets with standardized protocols; requires validation in epilepsy context before adoption |

---

## Epilepsy Research Applications

### The Central Clinical Tension: Excluding Hardware Noise vs. Retaining Pathological Signals

The most important epilepsy-specific application of this tutorial is the recognition that in SEEG epilepsy recordings, the three-way distinction among channels must guide every exclusion decision:

1. **Truly broken contacts** (hardware failure) — must be excluded
2. **Contacts recording continuous IEDs, HFOs, or ictal bursts** (pathological brain activity) — must be retained
3. **Contacts transiently saturated by ictal activity during a seizure segment** (context-dependent) — may be retained for SOZ analysis, excluded from baseline connectivity; requires explicit documentation

Incorrectly excluding a contact in category 2 or 3 is a clinically significant research error because:
- The contact is removed as a node from the functional connectivity graph
- All edges involving that node are lost from the connectivity matrix
- If the excluded contact occupies a hub or bridging position in the epileptogenic network, the remaining graph topology changes dramatically — clustering coefficient, betweenness centrality, and small-world index are all affected
- Source estimation loses a spatial constraint precisely at the most epileptogenic location

[RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Contact exclusion decisions in pre-surgical SEEG workup require qualified epileptologists and neurosurgeons.]

### Seizure Onset Zone Connectivity and Bad Channel Bias

Research on SEEG-based functional connectivity biomarkers for surgical outcome prediction is an active area. The epileptogenicity index (EI), proposed by Bartolomei and colleagues, is a time-frequency measure computed per contact that quantifies how rapidly and strongly each contact participates in ictal activity. [CITATION NEEDED: Bartolomei F, Chauvel P, Wendling F. Epileptogenicity of brain structures in human temporal lobe epilepsy: a quantified study from intracerebral EEG. Brain.] A bad SEEG contact with intermittent high-frequency noise bursts can artifactually elevate its own EI, creating a false-positive SOZ localization signal. Conversely, a broken contact near the true SOZ will have an EI of zero or near-zero, potentially masking the genuine seizure generator.

Coherence-based and PLV-based connectivity analysis in SEEG epilepsy research [CITATION NEEDED: review of SEEG connectivity metrics for SOZ localization] requires that all nodes in the functional network graph correspond to valid recording contacts. A single retained bad contact with broadband noise can produce an entire row and column of spuriously elevated coherence values in the connectivity matrix, creating a false high-outflow hub signature — precisely the signature that research associates with epileptogenic drivers. Removing this bad contact after connectivity computation is insufficient; it must be excluded before the connectivity matrix is built.

### SEEG Electrode Failure Post-Implantation

Published data on SEEG electrode failure rates are limited. Informally reported exclusion rates of 2-8% of contacts per patient have been cited, but systematic published characterization is incomplete. [CITATION NEEDED: systematic study of SEEG electrode failure rates and failure mode characterization.] SEEG implantation carries a reported symptomatic hemorrhage rate of approximately 1-2% per electrode. [CITATION NEEDED: confirm hemorrhage risk estimates from published surgical series.] In the context of this procedural risk, excluding contacts that are providing valid pathological data reduces the research and clinical return from the procedure.

### Drug-Resistant Epilepsy Research Context

Drug-resistant epilepsy (DRE) is defined per the ILAE 2010 criteria as failure of adequate trials of two tolerated, appropriately chosen antiseizure drug schedules to achieve sustained seizure freedom. [CITATION NEEDED: Kwan P et al. (2010). Definition of drug resistant epilepsy. Epilepsia.] Approximately 30% of people with epilepsy develop DRE. SEEG is commonly used in pre-surgical evaluation of DRE patients who have failed or produced discordant results in Phase I non-invasive evaluation. Research on SEEG-derived connectivity biomarkers for DRE classification is investigational. No SEEG connectivity metric is currently validated for clinical use in DRE diagnosis or classification. Bad channel management quality directly affects the validity of any such biomarker derivation.

### BIDS-iEEG and Reporting Standards

The BIDS (Brain Imaging Data Structure) iEEG extension provides a community standard for documenting electrode status in shared datasets, including a channels.tsv file with a status field (good/bad). [CITATION NEEDED: BIDS-iEEG specification reference.] Brainstorm's ChannelFlag values should be exported to BIDS-compatible channels.tsv format for any shared dataset. Methods sections of publications should report: (1) criteria used to distinguish hardware failure from pathological signal, (2) number and anatomical location of excluded contacts per subject, (3) whether SOZ contacts were retained, (4) whether a clinical epileptologist reviewed exclusion decisions.

### Syndrome-Specific Notes

- **Temporal Lobe Epilepsy (TLE):** Mesiotemporal contacts (hippocampal, amygdala, parahippocampal) frequently show high-amplitude IEDs and are at high risk of incorrect exclusion. These contacts are typically the most diagnostically critical in TLE evaluation.
- **Focal Cortical Dysplasia (FCD):** FCD contacts often generate continuous fast activity and HFOs in the 80-500 Hz range. [CITATION NEEDED: Frauscher B et al., studies on HFO detection in FCD.] The unusual spectral profile of these contacts must not be interpreted as hardware malfunction.
- **Frontal Lobe Epilepsy (FLE):** Rapid ictal propagation means contacts distant from the true SOZ may appear transiently noisy during seizures; epoch-level review is more appropriate than session-level bad channel marking.
- **MRI-Negative Epilepsy:** The diagnostic weight on every SEEG contact is highest in this group. Premature exclusion of any contact — especially near the hypothesized SOZ — is most consequential here.

---

## Connectivity Analysis Integration

### Bad Channel Exclusion Cascades Through All Connectivity Computations

Every connectivity metric computed in Brainstorm (or in any other tool) from data containing a retained bad channel is potentially contaminated. The cascade proceeds as follows:

1. A bad channel retained in the common average reference injects noise into all other channels (see CAR contamination formula above).
2. The noise-contaminated channels show inflated cross-spectral density with the bad channel at all frequencies where their noise overlaps (see coherence formula above).
3. Phase-based measures (PLV, wPLI, imaginary coherence) are less susceptible to zero-lag volume conduction but are not immune to non-zero-lag hardware artifacts with stable phase.
4. Graph-level metrics (degree, betweenness centrality, small-world index sigma) are distorted by any node with unreliable edges. The direction and magnitude of distortion depends on whether the bad channel's artifact inflates or suppresses its pairwise connectivity estimates.

### Graph Topology Metrics After Bad Channel Exclusion

When a bad channel is correctly excluded, the functional connectivity graph loses one node. This has the following effects on graph topology metrics:

- **Node degree:** All edges involving the excluded node are removed. The degree of nodes that were connected to the excluded node decreases.
- **Betweenness centrality:** If the excluded node was a bridge between two sub-communities (high betweenness centrality), its removal can dramatically increase the characteristic path length between those communities.
- **Small-world index sigma = (C / C_r) / (L / L_r):** The reference random graph values C_r and L_r depend on N (number of nodes) and the mean degree. After excluding bad channels, N changes and the reference values must be recomputed from random graphs matched to the reduced N. Using pre-exclusion normalization values produces incorrect sigma estimates.
- **Consistency requirement for group comparison:** If different recording sessions or subjects have different sets of excluded bad channels, the resulting graphs have different node sets and cannot be directly compared using graph-level statistics. A common node set — including only channels that are good in all sessions and all subjects being compared — must be defined before group-level graph analysis.

### Functional-Structural Connectivity Integration

When combining functional connectivity (FC) from SEEG with structural connectivity (SC) from diffusion MRI tractography, excluded bad channels create missing entries in the FC matrix that have no counterpart in the SC matrix. Two approaches exist: (1) remove the corresponding rows and columns from the SC matrix to match the reduced FC node set, preserving comparability at the cost of structural information; (2) treat excluded FC nodes as missing data and use analyses that accommodate missingness. Neither approach fully recovers the lost information. The optimal choice depends on whether the excluded contact's anatomical region is critical to the research question.

---

## Learning Path

**To understand this more deeply:**

- Study: Power spectral density estimation and interpretation — prerequisite for spectral bad channel identification (Tutorial 10)
- Study: Signal Space Projection (SSP) — to understand why bad channel marking must precede projector computation (Tutorial 13)
- Study: Minimum norm and beamformer source estimation — to understand how bad channel distribution affects inverse problem conditioning (Tutorial 22)
- Study: Noise covariance matrix estimation — to understand the second pathway by which bad channels corrupt source estimation (Tutorial 21)
- Study: Graph theory fundamentals — to understand how node removal affects topology metrics
- Read: Perrin F, Pernier J, Bertrand O, Echallier JF (1989). Spherical splines for scalp potential and current density mapping. Electroencephalography and Clinical Neurophysiology. [CITATION NEEDED: confirm journal and volume/page numbers]
- Read: Delorme A, Makeig S (2004). EEGLAB: an open source toolbox for analysis of single-trial EEG dynamics. Journal of Neuroscience Methods. [CITATION NEEDED: confirm details] — for comparison of bad channel interpolation approaches
- Read: Kwan P, Arzimanoglou A, Berg AT et al. (2010). Definition of drug resistant epilepsy: consensus proposal by the ad hoc Task Force of the ILAE Commission on Therapeutic Strategies. Epilepsia. [CITATION NEEDED: confirm full citation]
- Read: BIDS-iEEG specification for documentation of electrode status in shared datasets [CITATION NEEDED: specific reference]
- Practice: In a multi-session SEEG dataset, compute the functional connectivity matrix twice — once with all channels included and once with a set of simulated bad channels inserted. Compare the resulting graph topology metrics to quantify the sensitivity of downstream analyses to bad channel handling quality.

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Bad channel | signal | A sensor whose recorded signal is dominated by hardware noise, disconnection, or persistent artifact rather than biological signal. Identified by flat lines (open circuit), elevated broadband noise, narrowband interference, or saturation. Marked with ChannelFlag = -1 in Brainstorm. Critically distinguished from channels recording genuine pathological signals (epileptic spikes, HFOs, ictal bursts) in epilepsy datasets. | ChannelFlag, open circuit, electrode impedance, topographic interpolation | beginner |
| ChannelFlag | format | A per-channel integer field stored in each Brainstorm data file encoding channel quality status: 1 for good (included in analysis), -1 for bad (excluded from all downstream computations). Non-destructive — raw samples are retained. For raw continuous files, must be stored in both mat.ChannelFlag and mat.F.channelflag; updating only one field causes inconsistent behavior. | bad channel, mat.F.channelflag, sFile structure | intermediate |
| Topographic interpolation | visualization | The spatial estimation of the electromagnetic field at a marked-bad sensor location from the values at neighboring good sensors, used for display purposes only in Brainstorm. Likely based on spherical spline interpolation (Perrin et al. 1989). Does not reconstruct data for analysis — interpolated values are not used in source estimation, connectivity computation, or referencing. | spherical spline interpolation, bad channel, scalp topography | intermediate |
| Variable trial count per channel | statistics | In Brainstorm's averaging engine, each channel's evoked average is computed over only the trials where ChannelFlag = 1 for that channel, resulting in a channel-specific effective N (N_eff). Channels with lower N_eff have higher variance in their average. Directly comparable amplitude values across channels require similar N_eff. | averaging, ChannelFlag, effective N, signal-to-noise ratio | intermediate |
| Common average reference contamination | signal | Noise from a retained bad channel is redistributed to all other channels when common average referencing (CAR) is applied, because the bad channel contributes to the mean that is subtracted from every channel. The contamination magnitude is proportional to 1/N_channels, making it most severe in sparse intracranial EEG arrays. | common average reference, bad channel, SEEG bipolar reference | intermediate |
| Short-circuit artifact (SEEG) | signal | A SEEG failure mode where conductive fluid bridges two adjacent contacts, producing signals with correlation approaching 1.0. The bipolar derivation between the two contacts produces a flat or near-flat line, which is the diagnostic signature. A single short-circuit invalidates two bipolar channels simultaneously (N-1 minus N and N minus N+1). | bad channel, bipolar reference, SEEG, electrode failure | advanced |
| Forward model spatial coverage | algorithm | The set of cortical regions for which the inverse source estimation problem is well-constrained, determined by the spatial arrangement of active (good) sensors. Excluding bad channels removes the corresponding rows of the leadfield matrix, creating spatial blind spots — cortical regions with reduced inverse solution accuracy — in areas primarily sampled by the excluded sensors. | BEM forward model, leadfield matrix, source estimation, bad channel | advanced |
| Batch bad channel operation | software | Recursive application of bad channel marking or restoration across multiple data files using a right-click operation on a folder in the Brainstorm database explorer. Essential for multi-session SEEG monitoring datasets with hundreds of files. Applies uniformly without per-file preview — requires prior review of bad channel summaries. | ChannelFlag, database explorer, SEEG monitoring | beginner |
| Epileptogenicity Index (EI) | connectivity | A per-contact time-frequency measure that quantifies the degree and speed with which a SEEG contact participates in ictal activity, proposed as a marker of the seizure onset zone. Computed as a ratio of ictal to pre-ictal spectral energy. Vulnerable to false elevation by intermittent high-frequency noise artifacts at a retained bad contact. RESEARCH ONLY — not validated as a standalone clinical tool. [CITATION NEEDED: Bartolomei et al.] | seizure onset zone, SEEG, bad channel, functional connectivity | advanced |
| SEEG electrode failure | clinical | Post-implantation degradation or malfunction of a stereo-EEG depth electrode contact. Failure modes include peri-electrode microhemorrhage (low-frequency drift), progressive impedance increase (gliotic reaction), short-circuit between adjacent contacts, open circuit (broken wire), and intermittent connectivity loss (burst-type artifact). Distinct from contacts recording genuine pathological signals. [UNCERTAIN: published failure rates 2-8% per patient; systematic data limited.] | bad channel, impedance, SEEG, intracranial EEG | advanced |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 11 — Bad Channels](https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels)_
