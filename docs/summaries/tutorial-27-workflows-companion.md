# Technical Companion: Tutorial 27 — Workflows

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Tutorials 1–26 (complete Brainstorm introductory series); linear algebra and multivariate statistics at graduate level; familiarity with EEG/MEG preprocessing, source estimation (MNE/beamformer), and cortical surface anatomy from FreeSurfer
> **Source:** [Brainstorm Tutorial 27 — Workflows](https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows)
> **Medical disclaimer:** Research and education only. Not medical advice. All references to epilepsy surgery outcomes, drug resistance biomarkers, or presurgical evaluation methods are investigational and must not be used for clinical decision-making without evaluation by a qualified epilepsy medical team.

---

## Overview

Tutorial 27 is the capstone of the Brainstorm introductory series. It does not introduce new signal processing algorithms; it introduces the meta-level principle that every analysis pipeline is determined by the experimental design and the null hypothesis being tested, and that mismatching the statistical model to the design produces invalid inferences regardless of how correctly each individual step is executed. The tutorial encodes four axes of decision-making — data dimensionality (sensor vs. source vs. time-frequency), subject design (single subject vs. within-group vs. between-group), modality constraints (EEG vs. MEG), and source orientation model (constrained vs. unconstrained) — and maps every combination to the correct sequence of normalization, amplitude handling, rectification or flattening, and statistical test. The result is a decision graph that subsumes all the computational choices made in Tutorials 1–26 into a coherent, mathematically grounded framework. For researchers in epilepsy who work across modalities, imaging scales, and population designs, this decision graph is the primary reference for avoiding systematic errors that would otherwise survive undetected through entire publication cycles.

---

## Mathematical Foundations

### Null Hypothesis Formulation: A=B vs. Power(A)=Power(B)

**The problem:** Given two experimental conditions A and B, what mathematical question should the statistical test answer? The answer depends on whether the sign of the measurements is physiologically meaningful at the analysis level being used.

**Mathematical formulation:**

Test 1 — Signed difference:
```
H0: A = B
H1: A ≠ B
Test statistic: T = (mean(A) - mean(B)) / SE(A-B)
```

Test 2 — Power difference:
```
H0: Power(A) = Power(B)
H1: Power(A) ≠ Power(B)

For scalar values:    Power(x) = |x|²  =  x²
For vector values:    Power(x) = |x|²  =  Ax² + Ay² + Az²
```

| Variable | Definition | Units/Range |
|---|---|---|
| A, B | Condition-level measurements (scalars or vectors) at one analysis point | Amplitude units (V, T, or normalized) |
| Power(x) | Squared amplitude; always non-negative | Amplitude² |
| SE | Standard error of the difference | Amplitude units |
| H0 | Null hypothesis | — |
| H1 | Alternative hypothesis | — |

**Derivation sketch:** The A=B test assumes that the sign of the measurement is consistent and informative. For EEG sensor signals, the sign of a peak encodes whether the underlying dipole is oriented toward or away from the electrode — physiologically meaningful within a subject. However, across subjects, cortical folding geometry means that homologous dipoles may be oriented oppositely, making the sign across subjects inconsistent. The Power test removes sign dependence by squaring the signal before testing, making it appropriate when sign consistency cannot be assumed.

**Interpretation:** The A=B test asks "where and when do conditions produce different amplitude deflections (in a signed sense)?" The Power test asks "which condition is energetically stronger?" They are not interchangeable: using Power(A)=Power(B) discards potentially meaningful directional information; using A=B on sign-ambiguous data produces systematic cancellation that reduces sensitivity.

---

### Z-Score Baseline Normalization

**The problem:** Source amplitude varies across subjects due to differences in brain size, skull thickness, cortical folding depth, and sensor-to-source distance. Without normalization, group averages are dominated by high-amplitude subjects.

**Mathematical formulation:**
```
Z(t) = ( x(t) - mean_baseline ) / std_baseline

where:
  mean_baseline = (1/N_b) * Σ x(t)  for t in baseline window
  std_baseline  = sqrt( (1/(N_b-1)) * Σ (x(t) - mean_baseline)² )
```

| Variable | Definition | Units/Range |
|---|---|---|
| x(t) | Source amplitude time series at one grid point | Amplitude units (e.g., nAm) |
| mean_baseline | Sample mean over baseline window | Same as x(t) |
| std_baseline | Sample standard deviation over baseline window | Same as x(t) |
| N_b | Number of time samples in baseline window | Timepoints; recommended ≥ 200 |
| Z(t) | Normalized amplitude | Dimensionless; z-score units |

**Derivation sketch:** The estimator std_baseline is unbiased for i.i.d. samples. However, temporal filtering introduces autocorrelation into x(t): adjacent samples are no longer independent. The effective number of independent samples N_eff is reduced from N_b to approximately N_b / (2 * f_c * tau), where tau is the autocorrelation time and f_c is the filter cutoff. Dividing by an underestimated std_baseline inflates Z-scores. The practical threshold N_b ≥ 200 timepoints protects against this at typical EEG/MEG sampling rates (600–1000 Hz), but this threshold should be scaled upward when heavy low-pass filtering is applied (cutoff < 20 Hz).

**Interpretation:** A Z(t) value of +2 at a cortical vertex means the source amplitude at that time was 2 standard deviations above the pre-stimulus baseline mean at that vertex in that subject. This unit is directly comparable across subjects regardless of the original amplitude scale, enabling valid group-level averaging and statistics.

---

### Rectification for Constrained Sources

**The problem:** Reconstructed cortical source amplitudes retain a sign that reflects the orientation of the local cortical dipole relative to the sensor array. For constrained source models (dipole orientation fixed to the cortical surface normal), two subjects with identical neural activity at a homologous location may have opposite-sign source estimates because their sulcal geometries place the surface normal in opposite directions.

**Mathematical formulation:**
```
Rectified map:  |Z_i| = |Z(t)|_i = absolute value of subject i's normalized map

Group average:  avg_group = (1/N) * Σ_i |Z_i|     for i = 1..N

(without rectification, equal cancellation reduces this toward zero)
```

| Variable | Definition | Units/Range |
|---|---|---|
| Z_i | Z-scored source map for subject i (signed) | Dimensionless |
| \|Z_i\| | Rectified source map (absolute value applied) | Non-negative; dimensionless |
| N | Number of subjects in the group | Integer ≥ 2 |

**Derivation sketch:** Suppose two subjects have source values +Z and -Z at the same vertex (opposite-sign due to cortical folding). Direct average: (+Z + (-Z))/2 = 0 — complete cancellation despite both subjects having the same magnitude of activity. Rectified average: (Z + Z)/2 = Z — correctly represents the group-level activity. In the general case with N subjects whose signs are random ±1, E[mean(Z_i)] ≈ 0 but E[mean(|Z_i|)] ≈ |Z| * sqrt(2/pi) > 0 for large N under the half-normal distribution.

**Critical consequence:** After rectification, the source time series have no well-defined instantaneous phase. Phase-based connectivity metrics (PLV, imaginary coherence, Granger causality) cannot be computed on rectified maps. Connectivity analysis must be performed on signed single-trial source time series before rectification.

---

### Flatten Operation for Unconstrained Sources

**The problem:** Unconstrained source models estimate three orthogonal components (x, y, z) per grid point, with no meaningful sign per component. A single scalar per grid point is needed for group comparison.

**Mathematical formulation:**
```
|A| = sqrt( Ax² + Ay² + Az² )      (vector norm / Euclidean magnitude)

This is equivalent to:
|A|² = Ax² + Ay² + Az²             (total source power, orientation-invariant)
```

| Variable | Definition | Units/Range |
|---|---|---|
| Ax, Ay, Az | Three orientation components of the unconstrained dipole | Amplitude units |
| \|A\| | Euclidean norm (magnitude) across all orientations | Non-negative; amplitude units |
| \|A\|² | Total source power at the grid point | Amplitude² units |

**Derivation sketch:** The vector norm is the natural extension of absolute value (rectification) to three-dimensional vectors. It is invariant to rotation of the coordinate system — which is important because the x, y, z orientation axes of unconstrained sources are an arbitrary computational decomposition, not anatomically defined axes. The flattened value |A| is always non-negative and represents the total source energy regardless of orientation.

**Interpretation in group statistics:** The flatten operation replaces rectification in the constrained workflow. The consequence for degrees of freedom propagates to the Chi-squared test (see below).

---

### Chi-Squared and F-Tests for Group Source Analysis

**The problem:** Group within-subject comparisons require a statistical test that accumulates evidence from all subjects while accounting for the number of independent observations per grid point.

**Mathematical formulation — constrained Chi-squared test:**
```
Power(A - B) = Σ_i |Z_A_i - Z_B_i|²    for i = 1..N subjects

Under H0: Power(A-B) = 0:
Power(A - B) ~ Chi²(N)

where N = number of subjects (each contributes one independent squared observation)
```

**Mathematical formulation — unconstrained Chi-squared test:**
```
Power(A - B) = Σ_i |A_i - B_i|²
             = Σ_i [ (Ax_A_i - Ax_B_i)² + (Ay_A_i - Ay_B_i)² + (Az_A_i - Az_B_i)² ]

Under H0: Power(A-B) = 0:
Power(A - B) ~ Chi²(3N)

where 3N = three independent orientation components per subject
```

**Mathematical formulation — between-subjects F-test:**
```
Constrained:    F(N1, N2)   = ( PowerG1/N1 ) / ( PowerG2/N2 )
Unconstrained:  F(3*N1, 3*N2) = ( PowerG1/N1 ) / ( PowerG2/N2 )

where PowerG1 = Σ_i Z_i²  for i in group 1
      PowerG2 = Σ_j Z_j²  for j in group 2
```

**Alternative — absolute mean T-test:**
```
T = ( |mean(A)| - |mean(B)| ) / sqrt( |var(A)|/NA + |var(B)|/NB )
```

| Variable | Definition | Units/Range |
|---|---|---|
| Z_A_i, Z_B_i | Normalized source values for subject i under conditions A, B | Dimensionless |
| N | Number of subjects (constrained: 1 dof/subject/vertex; unconstrained: 3 dof) | Integer |
| N1, N2 | Subjects in group 1 and group 2 respectively | Integers |
| PowerG1, PowerG2 | Summed squared source values across subjects in each group | Dimensionless² |
| Chi²(k) | Chi-squared distribution with k degrees of freedom | — |
| F(k1, k2) | F-distribution with k1 and k2 degrees of freedom | — |

**Critical note on degrees of freedom:** Using N instead of 3N for unconstrained sources causes Chi²(N) to be substituted for Chi²(3N). Chi²(3N) has a larger mean (3N vs. N) and larger variance, so the same observed Power statistic produces a much smaller p-value under Chi²(N) than under Chi²(3N). This constitutes a systematic false positive inflation of approximately a factor of 3 in the degrees of freedom, producing p-values that are orders of magnitude too small.

---

### Weighted vs. Equal-Weight Averaging: The Two-Level Structure

**The problem:** Two averaging operations appear in the workflow — within-subject across-run averaging and between-subject group averaging — and they require opposite weighting strategies.

**Within-subject (weighted by trial count):**
```
Z_subject = Σ_r ( n_r * Z_r ) / Σ_r n_r      for r = 1..R runs

where n_r = number of good trials in run r
```

**Group-level (equal weights):**
```
avg_group = (1/N) * Σ_i Z_i        for i = 1..N subjects
```

| Variable | Definition | Units/Range |
|---|---|---|
| n_r | Trial count in run r | Integer |
| Z_r | Source map for run r (before group analysis) | Dimensionless |
| Z_i | Subject-level source map for subject i | Dimensionless |
| N | Number of subjects | Integer |

**Derivation sketch:** Within-subject, weighting by n_r is the minimum-variance estimator for the true evoked response across runs — runs with more trials have a lower-variance estimate of the run-mean and should contribute more. At the group level, the statistical question shifts to "what is the population mean response?" Each subject is one sample of the population; weighting by trial count would make subjects with more trials (possibly subjects with lower epileptic burden, or subjects who completed more runs) disproportionately influential. Equal weighting treats all subjects as exchangeable samples from the same population, which is the correct assumption for a population-level inference.

---

### ERD/ERS Normalization for Time-Frequency Maps

**The problem:** Absolute oscillatory power varies across subjects and recording sessions due to differences in signal-to-noise ratio, scalp impedance, and neural noise floor. Group comparison of time-frequency maps requires normalization.

**Mathematical formulation:**
```
ERD/ERS(t, f) = [ Power(t, f) - mean_baseline(f) ] / mean_baseline(f) * 100%

Z-score TF:   Z(t, f) = [ Power(t, f) - mean_baseline(f) ] / std_baseline(f)

Magnitude:    Magnitude(t, f) = sqrt( Power(t, f) ) = |complex_TF(t, f)|
```

| Variable | Definition | Units/Range |
|---|---|---|
| Power(t, f) | Instantaneous power at time t and frequency f (real, non-negative) | Amplitude² |
| mean_baseline(f) | Mean power during baseline window at frequency f | Amplitude² |
| std_baseline(f) | Standard deviation of baseline power at frequency f | Amplitude² |
| ERD/ERS(t, f) | Normalized TF: percentage change from baseline | % |
| Magnitude(t, f) | Square root of power (amplitude envelope) | Amplitude |

**Why use Magnitude (not Power) before t-tests:** Power values are chi-squared distributed (the square of a Gaussian), which is positively skewed. Taking the square root (magnitude) brings the distribution closer to Gaussian, improving validity of the parametric t-test. For low-trial analyses — common in epilepsy ictal studies — this distributional correction is not merely cosmetic: the chi-squared tail is heavy, and a t-test applied to raw power values produces inflated false positive rates for large outlier values.

**Sign property of TF magnitude:** Because Magnitude(t,f) = |complex_TF(t,f)| is always non-negative, all the sign ambiguity problems that complicate source waveform group analysis are absent in time-frequency analysis. Condition A and condition B TF maps can be directly subtracted; the sign of the difference is unambiguous (positive = A has more power; negative = B has more power at that time-frequency point).

---

## Signal Processing and Neuroimaging Concepts

### Sensor Geometry and the Validity of Cross-Subject Averaging

**What it is:** The fundamental physical reason why EEG and MEG have different rules for cross-subject sensor-level averaging.

**EEG:** Electrodes are physically attached to the scalp. They move with the subject's head. The Cz electrode is always positioned at the vertex of the skull regardless of where the head is positioned in space. The 10-20 international system uses cranial landmarks (nasion, inion, preauricular points) to ensure the same electrode occupies approximately the same cortical territory across subjects. This approximately fixed electrode-to-cortex relationship makes cross-subject EEG sensor averaging physiologically defensible (with caveats for high-density arrays above 64 channels, where inter-landmark positions become subject-specific).

**MEG:** Sensors are fixed to a rigid dewar (helmet). The subject's head is positioned inside the helmet but its orientation and distance from sensors varies between subjects and between sessions. MEG field amplitude falls as (1/r)³ for a dipolar source, meaning a 5 mm change in source-to-sensor distance produces a ~2% change in detected field. Different subjects with the same cortical generator produce different MEG sensor patterns because their heads occupy different positions in the sensor array. The same MEG sensor samples different brain regions in different subjects. Cross-subject MEG sensor averaging is therefore the mathematical equivalent of averaging signals from anatomically different sources — a physiologically invalid operation.

**SEEG:** Each patient has a unique implantation trajectory planned by the neurosurgical team. Contacts in patient A and patient B labeled "R1" (right electrode 1, contact 1) may be in entirely different anatomical locations. Cross-patient SEEG contact-level averaging is not valid. Cross-patient SEEG comparison requires normalization to a common anatomical reference (MNI space) via post-implantation CT-MRI coregistration and anatomical labeling.

**Key parameters and their effect:**
- 10-20 channel density: at 19–64 channels, electrode-anatomy correspondence is robust; at 128–256 channels, correspondence degrades at inter-landmark positions
- Head position within MEG dewar: tracked by head position indicator (HPI) coils; session-to-session variation of 5–15 mm is typical
- MaxFilter correction (Elekta/Neuromag only): reprojects MEG data to a reference head position for within-subject cross-run alignment; does not resolve cross-subject geometry differences

**Edge cases:** Post-craniotomy patients have skull defects that disrupt EEG forward models: the skull's low conductivity (~0.01 S/m relative to brain ~0.33 S/m) acts as a spatial lowpass filter; a defect focally removes this filter, creating a conducting "window" that substantially alters the EEG scalp distribution. Group EEG statistics on post-surgical cohorts require individual head modeling, not standard template conductivity assumptions.

---

### Sign Ambiguity in Cortical Source Models

**What it is:** A systematic property of cortical source reconstruction arising from the geometry of cortical folding. Reconstructed constrained source amplitudes carry a sign that reflects whether the active patch is on a gyral crown (surface normal pointing radially outward) or a sulcal wall (surface normal pointing laterally). Two subjects with anatomically homologous regions may have opposite surface normal directions at those locations, producing opposite-sign source estimates for identical neural generators.

**Why Brainstorm does it this way:** Constrained source models fix the dipole orientation to the local cortical surface normal, derived from the FreeSurfer white matter mesh. This is biologically motivated — cortical pyramidal neurons (the primary EEG/MEG generators) are oriented radially, perpendicular to the cortical sheet. This constraint reduces the source estimation problem from 3N to N unknowns (where N is the number of grid points), improving the conditioning of the inverse problem. The sign ambiguity is the unavoidable cost of this constraint.

**Key parameters and their effect:**
- FreeSurfer surface reconstruction quality: topology errors, smoothing artifacts, or cortical thinning near lesions can produce erroneous normal vectors, worsening sign ambiguity
- Source estimation algorithm: MNE, dSPM, sLORETA, and beamformer methods all inherit the sign ambiguity from the constrained orientation; the ambiguity is in the physics, not the algorithm
- Within-subject consistency: within a subject across runs, the sign is reproducible; across subjects, it is not

**Consequences for analysis pipeline:**
1. Single-subject level: Z-score normalization is performed on signed maps — correct
2. Group averaging: rectification (absolute value) applied before averaging — required
3. Group statistics: Chi-squared test on power (sign-free) — appropriate
4. Connectivity analysis: signed single-trial source time series must be used before rectification; connectivity metrics requiring phase (PLV, imaginary coherence) cannot be computed on rectified data

**Edge cases:** Focal cortical dysplasia disrupts normal laminar architecture. Dysplastic cortex does not have the ordered radial pyramidal neuron arrangement that motivates the surface normal constraint. Constrained source models may be unreliable near FCD lesions; unconstrained models are more appropriate in this context.

---

### Two-Level Statistical Modeling

**What it is:** The hierarchical decomposition of variance in group EEG/MEG analyses into a first level (within-subject, across trials) and a second level (across subjects).

**First level:** Each subject's trials under condition A and condition B are used to estimate the subject-level response. This might be a simple average (for evoked responses) or a statistical contrast (for source-level single-trial statistics). The output is one map per subject per condition — the sufficient statistic for the group level.

**Second level:** The subject-level maps (not the trial-level data) serve as the input to the group test. For within-subject designs, a paired test compares condition A and B maps across subjects. For between-subject designs, an independent test compares one group's maps against another group's.

**Why this structure is necessary:** Trial-to-trial variability (neural noise, attentional fluctuation) and subject-to-subject variability (anatomy, physiology, signal-to-noise ratio) are distinct sources of variance. Mixing them — for example, treating all trials from all subjects as independent observations in a single-level model — violates the independence assumption: trials from the same subject are correlated. The two-level structure correctly partitions these variance sources. The degrees of freedom for the second-level test reflect the number of subjects (not trials), which is typically the more conservative and correct denominator.

**Effect on degrees of freedom:** With 20 subjects in a within-subject design, the second-level paired t-test has 19 degrees of freedom, regardless of whether each subject contributed 30 or 300 trials. This is the correct interpretation — the inferential unit is the subject, not the trial.

---

### PCA-Based Scout Extraction

**What it is:** Principal component analysis applied across all source time series within a cortical scout region, across all epochs and conditions, to extract a single representative time series per scout per subject.

**Mathematical basis:**
```
Let X_scout = [source_1(t), source_2(t), ..., source_K(t)]   (K sources in scout, T timepoints)

PCA: X_scout = U * S * V'   (singular value decomposition)

Scout time series = U[:,0] * S[0]   (first principal component)
```

The first PC is the linear combination of source time series within the scout that explains maximum variance. It corresponds to the dominant spatial mode of activation within the scout region.

**Why compute PCA across all epochs and conditions:** If PCA is computed separately for condition A and condition B, the first PC may capture different dominant modes in the two conditions. The sign of the first PC is arbitrary (SVD can flip the sign of eigenvectors). If condition A's dominant PC has a different sign than condition B's dominant PC for the same scout, apparent differences between conditions are artifactual (PCA sign flip) rather than physiological. Computing PCA across all files from one subject ensures the same component is identified consistently, eliminating this artifact.

**When to prefer PCA over mean:** For scouts spanning both banks of a sulcus (e.g., the central sulcus, hippocampal sulcus, or any deeply folded region), the mean of sources across opposing walls partially cancels due to sign ambiguity. PCA's first component captures the dominant oscillatory mode regardless of orientation, typically producing a less attenuated scout time series than the mean.

---

## Brainstorm Implementation Details

**Process menu paths confirmed in the tutorial source:**
- `Process > Pre-process > Absolute value` — implements rectification for constrained source group analysis
- `Process > Sources > Unconstrained to flat map` — implements the vector norm operation |A| = sqrt(Ax²+Ay²+Az²) for unconstrained sources

**Data flow through the constrained source workflow:**
```
Raw EEG/MEG epochs
  → [source estimation, per run] → run-level source maps (signed, per trial or averaged)
  → [Z-score normalization] → Z_subject_run (signed)
  → [weighted average across runs] → Z_subject (signed)  — OUTPUT: one map/subject/condition
  → [rectify: |Z_subject|] → |Z_subject| (non-negative)
  → [project to template if using individual anatomy]
  → [spatial smoothing (optional)]
  → [equal-weight group average] → avg_group (non-negative)
  → [group statistics: Chi2, F-test, or t-test on |Z| maps] → p-value map
  → [FDR correction] → thresholded cluster map
```

**Data flow for unconstrained sources:** Same as above except the rectification step is replaced by the flatten step (`Process > Sources > Unconstrained to flat map`), and the Chi-squared degrees of freedom become 3*N instead of N.

**Brainstorm protocol folder structure (internal .mat files):**
- Source results files store a `ImagingKernel` matrix (for kernel-based linear inverses) or a `ImageGridAmp` matrix (for precomputed maps). Constrained sources have one row per grid point; unconstrained have three rows per grid point (x, y, z components). The flatten operation creates a new result file with one row per grid point (the norm).
- The constraint status (constrained vs. unconstrained) is stored in the `HeadModelType` field of the source result file: `'surface'` for constrained, `'volume'` for volume-based, or `'mixed'`. Users should always verify this field before selecting statistical tests.

[UNCERTAIN: Whether `Process > Sources > Unconstrained to flat map` automatically flags the resulting map type such that the Brainstorm statistics interface auto-selects 3*N degrees of freedom, or whether the user must manually specify this. Verify in current Brainstorm release before applying group unconstrained source statistics.]

**Pipeline scripting implications:** The decision tree in this tutorial maps onto conditional logic in Brainstorm scripts (Tutorial 28). A reproducible epilepsy research script should:
1. Query the `HeadModelType` field to branch between constrained and unconstrained workflows
2. Document the number of good trials per subject per condition before and after artifact rejection
3. Record the baseline window boundaries used for Z-score normalization
4. Log the FDR threshold applied and the resulting number of significant vertices

---

## Limitations and Assumptions

### Sensor-Level Averaging (EEG)

| Assumption | What it means | When it breaks |
|---|---|---|
| 10-20 electrode positions correspond to consistent cortical anatomy | Cz, Fz, etc. overlie similar gyri across subjects | Post-craniotomy patients; pediatric vs. adult cohorts; high-density (>64-channel) arrays |
| Standard skull conductivity (~0.01 S/m) | EEG forward model uses literature values | Skull defects (post-surgery); dysostosis; congenital abnormalities |
| Same electrode = same brain region across subjects | Valid for standard clinical EEG montages | Non-standard or reduced montages used in some epilepsy monitoring units |

### Z-Score Normalization

| Assumption | What it means | When it breaks |
|---|---|---|
| Baseline samples are approximately i.i.d. | std_baseline is an unbiased estimate | After temporal filtering (introduces autocorrelation); epileptiform discharges in baseline |
| Baseline length ≥ 200 timepoints | Sufficient samples for stable variance estimation | Short inter-stimulus intervals; high-IED-density recordings |
| Baseline is free of event-related activity | Baseline represents the pre-stimulus null state | Anticipatory responses; sustained activity; interictal spikes in the baseline window |

**What to do when assumptions break:** If baseline is shorter than 200 timepoints at the recording sampling rate, apply the low-pass filter before source estimation (not after), avoid sub-200-timepoint baselines by extending the pre-stimulus window, or use a non-parametric Z-score substitute (e.g., rank-normalized amplitude relative to a larger baseline pooled across epochs).

### Rectification Before Group Averaging

| Assumption | What it means | When it breaks |
|---|---|---|
| Sign ambiguity is random across subjects | Expected cancellation is minimized by rectification | If all subjects have the same sign (e.g., all have the active patch on a gyral crown) — rectification is unnecessary but harmless |
| Both conditions can be compared after rectification | Absolute values allow magnitude comparison | When the direction of the effect carries information: a region positive under A and negative under B appears the same magnitude in both |

**What to do when assumptions break:** For hypothesis-driven analyses where the sign difference is biologically meaningful (e.g., pre-ictal inhibitory vs. excitatory responses), test signed hypotheses at the single-subject level and report individual maps rather than group averages. Do not apply rectification before group averaging in this case; instead, pre-select subjects with verified sign consistency.

### Chi-Squared Test Sensitivity

| Assumption | What it means | When it breaks |
|---|---|---|
| FDR corrects for all tests | Expected proportion of false discoveries is controlled | With very large N and widespread effects, FDR may still produce many significant vertices — cluster extent must also be considered |
| Source power differences are independent across vertices | FDR treats each vertex as independent | EEG/MEG source estimates are spatially smooth; adjacent vertices are correlated. FDR is anti-conservative when tests are positively correlated |

**What to do when assumptions break:** Use permutation-based correction (label-shuffling under H0 to derive the null distribution non-parametrically) or cluster-based correction (threshold-free cluster enhancement, TFCE) rather than vertex-wise FDR when the source maps are spatially smooth. These methods are more conservative than uncorrected FDR but more accurate for smooth spatial data.

### Resting-State and Spontaneous Activity

| Assumption | What it means | When it breaks |
|---|---|---|
| Data is organized around event markers | Epochs are defined by external stimuli | Resting-state EEG/MEG; spontaneous interictal discharges; seizure analysis — none of these have fixed external triggers |

**Note:** The tutorial explicitly limits itself to event-related designs. Resting-state, ictal, and interictal spontaneous activity pipelines are not covered and require different analysis frameworks. This is the most significant scope limitation for epilepsy research practice.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Brainstorm workflow framework (this tutorial) | Explicit decision graph; covers sensor, source, and TF levels; integrates normalization, averaging, and statistics; free and open-source | Event-related only; no resting-state pipeline; no ictal/interictal spontaneous workflow | Group event-related EEG/MEG epilepsy studies; multicenter research requiring standardized, documented pipelines |
| SPM (Statistical Parametric Mapping) | Mature statistical framework (random field theory for EEG/MEG source stats); integrates with MRI volumetric analysis; widely used | Steep learning curve; primarily optimized for fMRI; EEG/MEG source stats require M/EEG-specific toolbox configuration | When volumetric (not surface-based) source analysis is required; when SPM's random field theory-based inference is preferred over FDR |
| FieldTrip | Extensive connectivity and time-frequency analysis capabilities; active development for SEEG/iEEG; rigorous documentation | More complex scripting required; less integrated GUI; group analysis more manual | Connectivity analysis; resting-state; SEEG/iEEG data; when flexibility in algorithm selection is more important than pipeline guidance |
| EEGLAB | Large artifact correction toolbox (ADJUST, FASTER, MARA); excellent for sensor-level preprocessing | Source analysis requires DIPFIT or integration with NFT; group analysis not as formally guided | Heavily preprocessing-focused studies; independent component analysis emphasis |
| MNE-Python | Python ecosystem; modern, well-maintained; strong SEEG/iEEG support; connectivity via mne-connectivity | Requires Python proficiency; GUI less developed than Brainstorm | When Python-based reproducible pipeline is required; SEEG depth electrode analysis; integration with machine learning workflows |
| Manual two-level model in R/MATLAB | Complete statistical flexibility; can implement LME models with arbitrary random effects | No neuroimaging data handling; results must be mapped back to anatomy manually | When the statistical model is complex (e.g., ANCOVA with covariates, mixed effects) and standard Brainstorm tests are insufficient |

---

## Epilepsy Research Applications

**Research and education only. Not medical advice. All applications below are investigational.**

### Multicenter EEG Biomarker Studies

The tutorial's confirmation that EEG sensor-level averaging is valid across subjects with standard 10-20 electrode positions directly enables pooling of EEG data across epilepsy monitoring units. Studies such as the ENIGMA-Epilepsy consortium [CITATION NEEDED: Whelan et al., 2018] rely on exactly this property to compare structural and functional brain features across hundreds of patients with different epilepsy syndromes. The statistical design principles — correct choice of within-subject vs. between-subject tests, FDR correction across many spatial points — are the analytical foundations for such consortium analyses.

### MEG Interictal Spike Source Localization (Investigational)

MEG magnetic source imaging (MSI) for interictal epileptiform discharge (IED) localization is used at specialized centers as part of Phase I presurgical evaluation. The workflow described here — source estimation per run, Z-score normalization, equal-weight group analysis — applies to within-patient multi-session MEG spike studies. However, the sensor-level MEG cross-run averaging prohibition is directly relevant: if head position is not corrected between recording sessions (using MaxFilter or equivalent), the averaged spike topography will be spatially blurred, degrading source localization accuracy. [CITATION NEEDED: Stefan et al., meta-analysis of MEG in presurgical epilepsy evaluation. RESEARCH AND EDUCATION ONLY.]

### Drug-Resistant Epilepsy Group Comparisons (Investigational)

Between-subject group statistics (F-test workflow from Step 7) are the primary analytical tool for EEG/MEG biomarker discovery in drug-resistant epilepsy (DRE). DRE is defined per ILAE 2010 as failure of two adequate trials of appropriately chosen antiseizure drug schedules. [CITATION NEEDED: Kwan et al., 2010, NEJM.] Comparing DRE patients to drug-responsive patients at the cortical source level uses the F-test F(N1,N2) = (PowerG1/N1)/(PowerG2/N2). The chi-squared test's noted high sensitivity applies with force here: overly sensitive group comparisons without rigorous FDR correction will identify distributed false-positive "biomarkers" that do not replicate. No source-level EEG/MEG statistical map has been validated as a clinical biomarker of DRE. [CITATION NEEDED: Review of EEG/MEG biomarkers of drug-resistant epilepsy.]

### High-Frequency Oscillation Analysis (Investigational)

The time-frequency workflow (Step 10) — magnitude normalization, ERD/ERS or Z-score normalization, group comparison via Chi-squared or F-tests — provides the computational framework for group-level HFO analysis. HFOs (ripples 80–250 Hz; fast ripples 250–500 Hz) are investigational biomarkers of epileptogenic tissue. [CITATION NEEDED: Zijlmans et al., HFO review, Clinical Neurophysiology; Frauscher et al., HFO atlas.] The baseline normalization must be verified free of HFO contamination — an inadvertent HFO in the normalization baseline underestimates the normalized magnitude of true HFOs in the event window. For SEEG recordings, the sampling rate must be at least 2× the maximum frequency of interest (Nyquist theorem): fast ripple analysis at 500 Hz requires a minimum sampling rate of 1000 Hz, with 2000–4000 Hz preferred. [RESEARCH AND EDUCATION ONLY. HFO analysis for surgical planning must be performed and interpreted by a qualified clinical neurophysiology team.]

### Epileptogenicity Index (Investigational)

The Z-score normalization framework from Step 5 provides the statistical baseline comparison that Epileptogenicity Index (EI) methods rely on. EI quantifies how early and strongly a brain region engages in ictal activity relative to a pre-ictal baseline. [CITATION NEEDED: Bartolomei F et al., Epilepsia 2008.] EI is not a standard Brainstorm workflow step and requires custom implementation or a dedicated plugin. The baseline length and quality requirements for valid Z-score normalization described in this tutorial apply equally to EI computation.

### Presurgical Pipeline Standardization

The tutorial's explicit documentation of every decision rule creates a framework for standardized, auditable analysis pipelines — a prerequisite for clinical translation research. For research on whether any EEG/MEG measure predicts surgical outcome, the analysis pipeline must be completely specified before data analysis begins (pre-registration) to avoid post-hoc pipeline optimization that inflates apparent predictive performance. Published research suggests associations between MEG source localization concordance and surgical outcome in approximately 10–30% of cases where MEG provides additional information beyond scalp EEG [CITATION NEEDED: Englot et al. or equivalent meta-analysis], but no source-level statistical map has been prospectively validated as a predictor of individual surgical outcome. [RESEARCH AND EDUCATION ONLY.]

---

## Connectivity Analysis Integration

### How this Tutorial Feeds Connectivity Analysis

Every connectivity analysis depends on decisions made at each stage of the workflow described here. The mapping is direct:

**Statistical test selection (Step 1):** The A=B vs. Power(A)=Power(B) choice maps onto testing signed connectivity metrics (imaginary coherence, Granger causality) vs. unsigned metrics (coherence magnitude, AEC, PLV magnitude). Applying A=B to coherence magnitude, which is bounded [0,1] with no meaningful negative value, is incorrect; the Power test is required for non-negative connectivity metrics.

**Source estimation and normalization (Steps 5–6):** Z-score normalization of single-subject source maps is a prerequisite for amplitude envelope correlation (AEC) group comparisons. The autocorrelation warning (filter before normalization with short baseline inflates Z-scores) is especially relevant for connectivity: autocorrelated residuals in source time series inflate coherence estimates.

**The rectification/connectivity incompatibility:** Rectified source maps (Step 6 output) have no well-defined instantaneous phase. PLV, imaginary coherence, and Granger causality require signed, complex-valued source time series. Connectivity analysis must be computed on signed single-trial source time series before the rectification step, then the resulting connectivity matrices undergo averaging and group comparison following the same logic as source power maps.

**Scout extraction (Step 9):** PCA-based scout time series are the standard node-level representation for source-space connectivity matrices. The requirement to compute PCA across all epochs and conditions from one subject eliminates the PCA sign-flip artifact in directed connectivity measures — if PCA is computed separately per condition, the dominant component may flip sign between conditions, producing spurious apparent changes in Granger causality direction.

**Time-frequency workflow (Step 10):** The magnitude (not power) normalization is the direct input for Phase-Amplitude Coupling (PAC) analysis: the amplitude envelope of the high-frequency band is computed as the magnitude of the analytic signal, exactly as specified. ERD/ERS normalization provides the event-related connectivity baseline analogous to the percent signal change normalization used in fMRI BOLD analysis.

### Connectivity Metrics Implied by This Workflow

| Metric | Formula | Brainstorm Relevance | Volume Conduction Risk |
|---|---|---|---|
| Coherence | \|Sxy(f)\|² / (Sxx(f)·Syy(f)) | Standard pairwise metric; sensor or source space | High for EEG sensor-space; lower for source space |
| Imaginary coherence | Im(Cxy(f)) | Recommended for EEG/MEG; immune to zero-lag coupling | Minimal (by construction) |
| PLV | \|⟨e^{i(φx-φy)}⟩_t\| | Phase synchrony across epochs | Moderate; sensitive to common reference |
| wPLI | \|⟨\|Im(Cxy)\|·sign(Im(Cxy))⟩\| / ⟨\|Im(Cxy)\|\| | Weighted, less biased than PLV | Minimal |
| AEC | Pearson(envelope_x, envelope_y) | After Z-score normalization from Step 5 | Moderate; correlated with power |
| PAC (Modulation Index) | KL-divergence of phase-amplitude distribution from uniform | From Step 10 magnitude envelope | High for sensor-space EEG |
| Granger causality | F-test on VAR model prediction improvement | Requires signed source time series (before rectification) | Does not imply direct anatomical connection |

### Group Connectivity Graph Analysis

Nodes are scouts projected to common template anatomy; edges are connectivity weights. Key parameters for graph analysis not covered in Tutorial 27:
- Adjacency matrix thresholding: proportional density threshold (fixed number of edges as proportion of maximum) is recommended over absolute threshold to control for global connectivity differences
- Null model: random graphs matched for degree distribution (Maslov-Sneppen rewiring) or density (Erdos-Renyi) must be used to normalize graph metrics
- Network-based statistics (NBS) [CITATION NEEDED: Zalesky et al., 2010, NeuroImage] control for cluster-level false discovery in graph space — more appropriate than edge-wise FDR for connectivity matrices

---

## Learning Path

**To understand this more deeply:**

- Study: Random field theory for spatial statistics (Worsley et al.) to understand the theoretical basis for correcting vertex-wise EEG/MEG source statistics; compare with FDR [CITATION NEEDED: Worsley KJ (1994) Local maxima and the expected Euler characteristic of excursion sets of chi-squared, F and t fields. Advances in Applied Probability.]
- Study: The mixed-effects model framework as an alternative to the two-level summary statistics approach described here — particularly relevant when subject groups are unbalanced [CITATION NEEDED: Friston et al., mixed-effects models in neuroimaging]
- Read: Hämäläinen MS, et al. (1993). Magnetoencephalography — theory, instrumentation, and applications to noninvasive studies of the working human brain. Reviews of Modern Physics. 65(2):413. — foundational MEG physics explaining the sensor geometry problem in Steps 4 and 5
- Read: Dale AM, Liu AK, Fischl BR, et al. (2000). Dynamic statistical parametric mapping: combining fMRI and MEG for high-resolution imaging of cortical activity. Neuron. 26(1):55-67. — dSPM normalization, the basis for Z-score normalization in source analysis
- Read: Bartolomei F et al. (2008). Epileptogenicity of brain structures in human temporal lobe epilepsy: a quantified study from intracerebral EEG. Brain. 131(7):1818-1830. — foundational epileptogenicity index (EI) paper
- Read: Zalesky A, Fornito A, Bullmore ET. (2010). Network-based statistic: identifying differences in brain networks. NeuroImage. 53(4):1197-1207. — network-based statistics for connectivity matrix group comparisons
- Practice: Apply the full event-related workflow (Steps 1–10) to an openly available EEG dataset with both a sensor-level and source-level group comparison; verify that using incorrect degrees of freedom (N instead of 3N for unconstrained sources) produces visibly different p-value maps
- Practice: Verify sign ambiguity empirically: compute source maps for two subjects at the same auditory evoked response; plot the mean map and the rectified map and compare the magnitude — the difference demonstrates the rectification effect

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Sign ambiguity (cortical sources) | signal | The property that reconstructed constrained cortical source amplitudes may have opposite signs across subjects at homologous locations due to individual cortical folding geometry (sulcal walls have normals pointing in opposite directions to gyral crowns). Resolved by rectification (constrained) or flattening (unconstrained) before group averaging. | Rectification, Flatten, Surface normal, Constrained sources | Intermediate |
| Rectification | algorithm | Application of the absolute value operation to cortical source maps prior to group averaging, removing inter-subject sign ambiguity caused by cortical folding geometry. Prevents cross-subject cancellation of source amplitudes. Not applicable to sensor-level EEG/MEG data. | Sign ambiguity, Flatten, Group average, Constrained sources | Intermediate |
| Flatten (unconstrained sources) | algorithm | The vector norm operation \|A\| = sqrt(Ax² + Ay² + Az²) applied to unconstrained source maps to reduce three orientation components to a single non-negative scalar per grid point, analogous to rectification for constrained sources. Produces orientation-invariant source power maps. | Rectification, Unconstrained sources, Vector norm, Sign ambiguity | Advanced |
| Two-level statistical model | statistics | The hierarchical decomposition of variance in group EEG/MEG analysis into first-level (within-subject, across trials) and second-level (across subjects) computations. First level produces one summary statistic per subject per condition; second level tests across subjects. Degrees of freedom reflect subject count, not trial count. | First-level statistic, Second-level statistic, Degrees of freedom, Group analysis | Intermediate |
| First-level statistic | statistics | A subject-level summary computation (e.g., subject average or within-subject contrast of source maps) performed before the group-level test. Produces one value per subject per condition per analysis point. | Second-level statistic, Two-level model, Within-subject design | Intermediate |
| Second-level statistic | statistics | A group-level statistical test applied to first-level outputs (subject-level summary maps). The inferential unit is the subject; degrees of freedom reflect the number of subjects. | First-level statistic, Paired t-test, Independent t-test, Two-level model | Intermediate |
| Within-subject design | statistics | An experimental design where conditions A and B are both collected from each subject, enabling individual-level contrasts before group comparison. Requires paired statistical tests at the second level. | Between-subject design, Paired t-test, First-level statistic | Beginner |
| Between-subject design | statistics | An experimental design comparing two distinct groups of subjects (e.g., patients vs. controls) for the same condition. Requires independent statistical tests at the second level. | Within-subject design, Independent t-test, F-test | Beginner |
| FDR correction | statistics | False Discovery Rate correction for multiple comparisons, controlling the expected proportion of false positive tests among all significant tests. Recommended by Brainstorm for correcting p-values across thousands of spatial and temporal tests simultaneously. Less conservative than Bonferroni; appropriate for exploratory analyses. | Multiple comparisons, Bonferroni correction, p-value, Permutation test | Intermediate |
| Z-score normalization (source) | algorithm | Normalization of source amplitude time series relative to a pre-stimulus baseline: Z(t) = (x(t) - mean_baseline) / std_baseline. Removes inter-subject amplitude variability caused by anatomical and acquisition differences. Requires ≥200 baseline timepoints; biased if applied after temporal filtering due to autocorrelation. | Baseline normalization, ERD/ERS, Two-level model, Autocorrelation bias | Intermediate |
| ERD/ERS | algorithm | Event-Related Desynchronization/Synchronization. A baseline normalization for time-frequency maps expressing power changes as a percentage relative to a pre-stimulus baseline: (Power(t,f) - mean_baseline(f)) / mean_baseline(f) * 100%. Always produces positive (TF magnitudes have no sign ambiguity). Used for group-level TF comparisons. | Z-score normalization, Time-frequency analysis, Oscillations, PAC | Intermediate |
| Power F-test (source groups) | statistics | A parametric test comparing source power between two independent subject groups: F(N1,N2) = (PowerG1/N1)/(PowerG2/N2), where PowerG = sum of squared source values across subjects in the group. For unconstrained sources: F(3*N1, 3*N2). | Chi-squared test, F-distribution, Between-subject design, Unconstrained sources | Advanced |
| Chi-squared test (source power) | statistics | A parametric test for within-subject group source analysis. For constrained sources: Power(A-B) = sum(\|Z_Ai - Z_Bi\|²) ~ Chi²(N subjects). For unconstrained sources: Chi²(3*N). Very sensitive — high false positive risk without rigorous multiple comparisons correction. | F-test, Within-subject design, Constrained sources, Unconstrained sources | Advanced |
| Weighted cross-run average | algorithm | Within-subject averaging of source maps across recording runs, where each run is weighted by its trial count. Produces the minimum-variance estimate of the true evoked response across runs. Contrasts with group-level equal-weight averaging. | Equal-weight averaging, Trial count, Z-score normalization | Intermediate |
| Equal-weight group average | algorithm | Group averaging in which each subject contributes equal weight regardless of trial count. Required at the group level because each subject represents one sample of the population; weighting by trial count would bias the population estimate. Contrasts with weighted cross-run average within subjects. | Weighted average, Group analysis, Population inference | Intermediate |
| Sensor geometry validity | signal | The property that determines whether cross-subject sensor-level averaging is physiologically valid. EEG electrodes move with the head (valid for cross-subject averaging under 10-20 system). MEG sensors are fixed in the dewar (invalid for cross-subject averaging; different head positions sample different brain regions). SEEG contacts are patient-specific (requires anatomical normalization). | 10-20 system, MEG head position, Source space analysis | Intermediate |
| Surface normal constraint | algorithm | The restriction in constrained cortical source models that each dipole orientation is fixed perpendicular to the local cortical surface (along the FreeSurfer white matter mesh surface normal). Biologically motivated by radial orientation of cortical pyramidal neurons. Reduces source estimation from 3N to N unknowns. Fails in dysplastic cortex. | Constrained sources, Sign ambiguity, FreeSurfer surface, Unconstrained sources | Advanced |
| Spherical registration (FreeSurfer) | software | The FreeSurfer procedure aligning each subject's cortical folding pattern to the fsaverage template on a unit sphere, stored in surf/lh.sphere.reg. Provides the vertex-level anatomical correspondence used to project individual source maps to template space for group analysis. | Template anatomy, fsaverage, Group analysis, Source projection | Advanced |
| Two-level statistical model | statistics | The hierarchical decomposition of variance in group EEG/MEG analysis into first-level (within-subject across trials) and second-level (across subjects) computations, isolating trial-to-trial noise from subject-to-subject variability. | First-level statistic, Second-level statistic, Random effects | Intermediate |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 27 — Workflows](https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows)_
