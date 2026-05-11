# Technical Companion: Tutorial 25 — Difference

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Tutorial 22 (Source Estimation), Tutorial 23 (Scouts), Tutorial 24 (Time-Frequency), Tutorial 16 (Averaging), signal polarity concepts, Z-score statistics, constrained vs. unconstrained dipole models
> **Source:** [Brainstorm Tutorial 25 — Difference](https://neuroimage.usc.edu/brainstorm/Tutorials/Difference)
> **Medical disclaimer:** Research and education only. Not medical advice.

---

## Overview

Tutorial 25 addresses one of the most conceptually consequential steps in any EEG, MEG, or SEEG
analysis pipeline: computing a numerically valid and scientifically interpretable difference between
two experimental conditions. The arithmetic of subtraction is trivial; what is not trivial is
understanding which representation of the neural signal should be subtracted, and why the wrong
choice can make a real condition difference disappear entirely — or fabricate one where none exists.
The tutorial uses an auditory oddball paradigm (deviant vs. standard tones, yielding the mismatch
negativity, MMN) as a worked example, but every principle it introduces scales directly to the
central comparisons in epilepsy research: ictal versus interictal, pre-treatment versus
post-treatment, surgery responders versus non-responders. The tutorial covers five distinct
representational levels — MEG/EEG sensors, constrained source maps, unconstrained source maps,
normalized source maps, and time-frequency power maps — and for each level establishes which
difference operator is mathematically and physiologically correct. It also introduces the Brainstorm
Process2 two-condition pipeline scaffold, which is the universal interface for all condition contrast
analyses in the software.

---

## Mathematical Foundations

### A-B Difference (Time Domain, Sensor and Constrained Source Level)

**The problem:** Given two averaged condition time series A(t) and B(t), compute a scalar measure
that reliably captures the difference at every time point, including at signal zero-crossings.

**Mathematical formulation:**
```
D(t) = A(t) - B(t)
```

| Variable | Definition | Units/Range |
|---|---|---|
| D(t) | Difference signal at time t | Same units as A and B (fT, fT/cm, nAm depending on level) |
| A(t) | Signal in condition A at time t | Real-valued, signed |
| B(t) | Signal in condition B at time t | Real-valued, signed |

**Derivation sketch:** No derivation required; this is arithmetic subtraction applied sample by
sample. Its correctness as an amplitude distance measure follows from the fact that |D(t)| is the
Euclidean distance between A(t) and B(t) on the real line, which is maximized when A and B diverge
maximally — including when they have equal magnitudes but opposite signs.

**Interpretation:** D(t) expresses the signed amplitude distance between the two conditions at each
time point. A non-zero value at time t means the conditions are different at that moment. The sign
encodes the direction of the difference relative to the signal's polarity convention (electrode
orientation for sensors; cortical surface normal direction for constrained sources). At sensor level
this sign is physically meaningful. At constrained source level the sign is anatomically contingent
and cannot be used to determine which condition is physiologically stronger.

---

### |A|-|B| Difference (Absolute Value Difference)

**The problem:** Given two condition signals, identify which condition has greater amplitude
magnitude at each time point, producing a signed result, while discarding polarity information.

**Mathematical formulation:**
```
D_abs(t) = |A(t)| - |B(t)|
```

| Variable | Definition | Units/Range |
|---|---|---|
| D_abs(t) | Signed magnitude difference at time t | Same units as A and B |
| |A(t)| | Absolute value (rectified signal) of condition A | Non-negative |
| |B(t)| | Absolute value (rectified signal) of condition B | Non-negative |

**Derivation sketch:** The absolute value operation maps the real line to the non-negative half-line.
The difference of two non-negative quantities is signed: positive when A has greater magnitude,
negative when B does, zero when magnitudes are equal.

**Critical failure mode:** When A(t) and B(t) cross zero at the same time while diverging in
opposite directions — the precise moment of maximum condition separation for oscillatory signals —
|A(t)| and |B(t)| are both near zero, and D_abs(t) is near zero. The A-B measure correctly shows
a peak there. This is demonstrated at 175 ms in the tutorial's auditory oddball example: A-B shows
the MMN peak; |A|-|B| shows approximately zero.

**Interpretation:** D_abs(t) > 0 means condition A has larger amplitude at time t. The measure is
insensitive to polarity reversals between conditions and destroys all phase information, making it
invalid as input for phase-based connectivity metrics.

---

### Norm(X-Y) for Unconstrained Sources

**The problem:** Given two three-component vector source estimates X = (Ax, Ay, Az) and
Y = (Bx, By, Bz) at one grid point, compute a non-negative scalar that captures any difference
between the two vectors, regardless of the nature of the change.

**Mathematical formulation:**
```
Norm(X - Y) = sqrt((Ax - Bx)^2 + (Ay - By)^2 + (Az - Bz)^2)
```

| Variable | Definition | Units/Range |
|---|---|---|
| Ax, Ay, Az | x, y, z components of source vector in condition A | nAm |
| Bx, By, Bz | x, y, z components of source vector in condition B | nAm |
| Norm(X-Y) | Euclidean distance between the two condition vectors | nAm, always ≥ 0 |

**Derivation sketch:** This is the Euclidean (L2) norm applied to the component-wise difference
vector. It equals the geometric distance between the endpoints of the two condition vectors in the
3D dipole space at that grid point. By the triangle inequality,
Norm(X-Y) ≥ |Norm(X) - Norm(Y)| with equality only when X and Y are collinear.

**Interpretation:** Norm(X-Y) is the most sensitive measure of any between-condition change: it
detects both amplitude changes and orientation rotations. It is always non-negative and cannot
indicate which condition has greater amplitude or which direction the dipole rotated.

---

### Norm(X) - Norm(Y) for Unconstrained Sources

**The problem:** Given two three-component vector source estimates, compute a signed scalar that
indicates which condition has greater source magnitude, analogous to |A|-|B| for constrained
sources.

**Mathematical formulation:**
```
Norm(X) - Norm(Y) = sqrt(Ax^2 + Ay^2 + Az^2) - sqrt(Bx^2 + By^2 + Bz^2)
```

| Variable | Definition | Units/Range |
|---|---|---|
| Norm(X) | Euclidean norm of condition A source vector | nAm, ≥ 0 |
| Norm(Y) | Euclidean norm of condition B source vector | nAm, ≥ 0 |
| Norm(X)-Norm(Y) | Signed scalar amplitude difference | nAm, real-valued |

**Derivation sketch:** The Euclidean norm of a vector is its length in 3D space. The difference
of two lengths is a real-valued signed quantity. By the triangle inequality,
|Norm(X) - Norm(Y)| ≤ Norm(X-Y), so this measure is always at most as large as Norm(X-Y).

**Interpretation:** Positive values indicate condition A has a larger source magnitude. The measure
is insensitive to pure orientation changes: if X and Y have equal magnitudes but perpendicular
orientations, this measure is zero while Norm(X-Y) would be sqrt(2) * Norm(X). Appropriate for
statistical tests requiring signed results.

---

### Power Difference

**The problem:** Compute the difference in signal energy between two conditions at each time point
and (optionally) frequency, with a result that is always physically interpretable regardless of
signal polarity.

**Mathematical formulation:**
```
D_power(t) = |A(t)|^2 - |B(t)|^2
```
For time-frequency decompositions:
```
D_TF(f, t) = Power_A(f, t) - Power_B(f, t)
           = |Z_A(f, t)|^2 - |Z_B(f, t)|^2
```

| Variable | Definition | Units/Range |
|---|---|---|
| |A(t)|^2 | Instantaneous power of signal A | (units of A)^2, ≥ 0 |
| Z_A(f, t) | Complex analytic signal of A at frequency f and time t | Complex-valued |
| Power_A(f, t) | Time-frequency power of A; squared modulus of Z_A | ≥ 0 |
| D_TF(f, t) | Difference of TF power between conditions | Real-valued, can be negative |

**Derivation sketch:** Time-frequency power is computed via the short-time Fourier transform or
Morlet wavelet convolution. For a Morlet wavelet with central frequency f and standard deviation
sigma_f, the analytic signal is Z_A(f, t) = (A * psi_{f,sigma})(t) where psi is the complex
Morlet kernel. Power(f,t) = |Z_A(f,t)|^2 is always non-negative. The difference of two
non-negative quantities is real-valued and signed.

**Interpretation:** D_TF > 0 means condition A has greater oscillatory power at frequency f and
time t. Because power is non-negative, the sign of D_TF directly indicates the direction of the
difference without any polarity ambiguity from dipole orientation.

---

### Z-Score Normalization

**The problem:** Transform source amplitude at each vertex and time point to a scale that is
comparable across vertices, subjects, and sessions, using a pre-stimulus baseline as the
normalization reference.

**Mathematical formulation:**
```
Z(v, t) = (S(v, t) - mu_baseline(v)) / sigma_baseline(v)
```

| Variable | Definition | Units/Range |
|---|---|---|
| S(v, t) | Source amplitude at vertex v and time t | nAm or normalized units |
| mu_baseline(v) | Mean of S(v, t) during baseline period t in [t_start, t_end] | Same units as S |
| sigma_baseline(v) | Standard deviation of S(v, t) during baseline period | Same units as S |
| Z(v, t) | Z-scored source amplitude | Dimensionless, standard deviation units |

**Derivation sketch:** The Z-score transformation is a linear affine shift and scale. If S(v, t)
during the baseline period has distribution N(mu, sigma^2), the transformed signal has a baseline
distribution of N(0, 1). The signal-to-noise ratio expressed in Z-score units is interpretable
regardless of the absolute amplitude at vertex v.

**Critical rule:** Z-score must be applied to the non-rectified (signed) source signal. If applied
to |S(v,t)| (the absolute value), the baseline distribution is half-normal with mean
sigma * sqrt(2/pi) rather than zero. Subtracting this non-zero mean underestimates the true
baseline level, inflating all subsequent Z-scores. The bias is proportional to the baseline
standard deviation — largest at high-amplitude, superficial vertices — and produces spatially
non-uniform inflation of apparent activation.

**Interpretation:** Z(v, t) = 2.0 means the source amplitude at vertex v and time t is 2 standard
deviations above the baseline mean. This is a universal, physically interpretable quantity
regardless of vertex location, brain depth, or subject identity.

---

### ERS/ERD Normalization

**The problem:** Express time-frequency power changes as percentage deviations from a pre-stimulus
baseline, producing symmetric interpretable values for both increases and decreases.

**Mathematical formulation:**
```
ERS/ERD(f, t) = 100 * (Power(f, t) - Power_baseline(f)) / Power_baseline(f)
```

| Variable | Definition | Units/Range |
|---|---|---|
| Power(f, t) | TF power at frequency f and time t | ≥ 0 |
| Power_baseline(f) | Mean TF power during baseline at frequency f | ≥ 0 |
| ERS/ERD(f, t) | Percentage change from baseline | %, real-valued |

**Interpretation:** Positive values indicate Event-Related Synchronization (ERS): power increase
above baseline. Negative values indicate Event-Related Desynchronization (ERD): power decrease
below baseline. The percentage change scale is symmetric only approximately — a 100% increase
(+100%) is not the inverse of a 50% decrease (-50%). Log-transform of the power ratio is
mathematically more symmetric but produces decibel units.

---

## Signal Processing / Neuroimaging Concepts

### Sign Ambiguity in Constrained Source Maps

**What it is:** In a constrained source model, each cortical vertex is assigned a single dipole
orientation equal to the outward normal vector of the FreeSurfer white matter surface at that
vertex. The source time series at that vertex is a signed scalar reflecting net current flow in
this normal direction. Because the normal vector depends on local cortical folding — pointing in
nearly opposite directions on the two walls of a sulcus — adjacent vertices on opposing gyral
faces will have source estimates with opposite signs even for identical neural activity. This is
called sulcal sign reversal.

**Why Brainstorm does it this way:** Constraining the dipole to the cortical normal reduces the
source estimation problem from 3N unknowns to N unknowns (where N is the number of vertices),
improving the conditioning of the inverse problem without requiring additional regularization.
The constraint is neurophysiologically motivated by the radial orientation of cortical pyramidal
neuron apical dendrites.

**Key parameters and their effect:**
- Cortical surface tessellation quality: poor FreeSurfer reconstruction (thin cortex, FCD lesions,
  SEEG electrode susceptibility artifacts) introduces surface normal errors that propagate directly
  into sign errors in source maps.
- Source space decimation: Brainstorm typically uses ~15,000 vertices per hemisphere rather than the
  full FreeSurfer surface (~300,000 vertices). This reduces spatial resolution of sign patterns.

**Edge cases:** In regions of high curvature (sulcal fundi, gyral crowns), the surface normal
rotates rapidly across adjacent vertices, creating steep spatial sign gradients that are purely
geometric, not physiological. Focal cortical dysplasia, which disrupts normal cortical folding, is
an especially problematic edge case: the surface normal in and around a dysplastic region may not
reflect the actual dipole orientation of the pathological neurons.

---

### Rectification and its Effect on Spectral Content

**What it is:** Rectification refers to the absolute value operation applied to a time-domain
signal. Full-wave rectification maps the signal to its non-negative envelope, destroying the sign
information that reflects neural oscillation phase.

**Why it matters for subsequent analysis:** A sinusoid A(t) = a * sin(2*pi*f*t) after full-wave
rectification becomes |A(t)| = a * |sin(2*pi*f*t)|, which is a periodic function with fundamental
frequency 2f (not f) and harmonics at 4f, 6f, etc., with no energy at f. Any time-frequency
analysis or connectivity metric applied to the rectified signal reflects these rectification
harmonics, not the original neural oscillation.

**Edge cases:** Rectification is appropriate after the analysis that requires phase information is
complete. For example, extracting the amplitude envelope via the Hilbert transform — which is the
basis for amplitude envelope correlation (AEC) — involves taking the absolute value of the complex
analytic signal. This is applied after bandpass filtering to isolate the frequency band of interest,
not to the broadband raw signal.

---

### Depth Bias in Minimum Norm Estimation

**What it is:** Minimum norm estimation (MNE) and related methods (dSPM, sLORETA) impose an L2
(squared norm) regularization penalty on the source current amplitudes. This penalty assigns equal
cost to all sources regardless of depth, but deeper sources require larger currents to produce the
same scalp field. As a result, MNE underestimates deep source amplitudes relative to superficial
ones — this is depth bias.

**Why it matters for difference maps:** If two conditions differ primarily in a deep structure (e.g.,
hippocampus in temporal lobe epilepsy), the A-B difference at the deep vertex will be attenuated
by depth bias relative to a surface vertex showing equal physiological change. Z-score
normalization (normalizing each vertex relative to its own baseline) partially corrects this by
expressing the activity relative to the local noise floor, which is also depth-dependent.

**Key corrections:** dSPM normalizes by the baseline noise standard deviation estimated from a noise
covariance matrix; sLORETA normalizes by the resolution kernel diagonal; Z-score baseline
normalization uses the pre-stimulus signal variance. All three methods partially compensate for
depth bias without eliminating it entirely. Beamformer (LCMV) methods offer better depth
compensation but are not discussed in this tutorial.

---

### Filter Edge Artifacts in Short Epochs

**What it is:** When a digital filter (FIR or IIR) is applied to a short epoch, the filter must
initialize from the epoch's starting samples. An IIR filter (e.g., Butterworth) applied to a
short epoch produces transient ringing at both edges that can contaminate the interior of the epoch.
The duration of this ringing is inversely proportional to the transition bandwidth: a sharper
filter (narrower transition band) produces longer-lasting ringing.

**Critical parameter:** The tutorial warns that filtering below 40 Hz is unreliable for the short
epoch lengths used in the auditory oddball dataset. For a 40 Hz Butterworth low-pass, the epoch
must be at least 5-10 filter time constants long. For filter designs targeting lower frequencies
(e.g., 1-10 Hz in slow cortical potential analysis or seizure onset characterization), epochs of
at least 1-2 seconds are required, and epochs shorter than 500 ms will be substantially distorted.

**Edge cases in epilepsy:** Ictal onset epochs are frequently extracted as short windows (1-2
seconds) to focus on the rapid onset period. Low-pass filtering these epochs below 10-20 Hz will
produce ringing artifacts that project onto the cortical surface via the inverse operator, creating
fictitious sources that could be misidentified as low-frequency ictal generators.

---

### Process2 Two-Condition Pipeline

**What it is:** The Process2 tab in the Brainstorm pipeline editor accepts two independent file
lists (FilesA and FilesB) and provides processes that operate on both simultaneously, including
Difference (A-B), Difference of means, and statistical tests (Tutorial 26). It is the universal
scaffold for any two-condition contrast analysis in Brainstorm.

**Why Brainstorm does it this way:** Two-condition analyses require paired or independent-samples
operations on matched file sets. The Process2 interface ensures that the user explicitly assigns
files to conditions before processing, reducing the risk of accidentally swapping conditions.

**Key parameters and their effect:**
- FilesA and FilesB assignment: swapping the two lists reverses the sign of all A-B difference
  outputs and the direction of all statistical comparisons. Always verify condition assignment before
  running any Process2 pipeline.
- Uniform number of files: randomly subsamples the larger file list to match the smaller one.
  Introduces sampling variability; the random subset chosen affects the precise difference output.
  For reproducibility, the specific trial indices selected should be recorded.

**Edge cases:** The Process2 difference process applies identically to sensor files, source result
files, and time-frequency files. The appropriate difference operator (A-B vs. |A|-|B|) depends on
the data type, not on the pipeline structure — the user must select the correct operator for each
data level.

---

## Brainstorm Implementation Details

### Internal Data Structures

Source result files in Brainstorm (`.mat` files in the `/results/` subfolder of the subject data
directory) contain the following key fields relevant to difference computation:
- `ImageGridAmp`: the source time series matrix, dimensions [N_sources × N_timepoints] for
  constrained sources, [3*N_sources × N_timepoints] for unconstrained sources.
- `nComponents`: 1 for constrained, 3 for unconstrained. This field determines which difference
  operators are available in the Difference process.
- `Std`: standard deviation across trials (present for averaged files). Used by the weighted
  average option.

When the Difference process is run on constrained sources (nComponents=1), Brainstorm computes
element-wise subtraction (A-B) or |A|-|B| depending on the checkbox. When run on unconstrained
sources (nComponents=3), it offers the norm-based operators.

### Display vs. Storage

Brainstorm can display source maps as absolute values without modifying the stored data (the
colormap "Absolute values: ON" setting). This is a display-only transformation. Any downstream
process including Difference, Baseline normalization, and Statistics operates on the stored signed
data, not the displayed rectified data. This can create apparent inconsistencies where a displayed
map appears to have only positive values, but the computed difference shows negative values —
the computation is correct; the display was masking the sign.

### Colormap for Difference Maps

Z-scored difference maps should use the "Stat2" colormap in Brainstorm, which is a diverging
colormap centered at zero. The "Absolute values" checkbox in the Stat2 colormap settings must be
unchecked to display both positive and negative Z-scores. Leaving it checked (default for some
map types) will display only positive Z-scores, making |A|-|B|-type maps appropriate but A-B
maps misleading (the negative half of the difference will be invisible).

### Reload Last Pipeline

The "File > Reload last pipeline" function allows the previous Process2 pipeline to be re-run with
a single parameter modified. The tutorial uses this to switch from |A|-|B| (step 6) to A-B (step 7)
by toggling only the absolute values checkbox. This is a best practice for sensitivity analyses
because it guarantees all other parameters are held constant, ensuring that observed map differences
are due solely to the changed parameter.

---

## Limitations and Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| Dipole orientation is fixed normal to cortex (constrained model) | A single signed value per vertex encodes neural activity; the sign is determined by cortical geometry | FCD with disrupted folding; deep sources (hippocampus, insula) where cortical geometry is complex or ambiguous |
| Source orientation is stable within a condition | Averaging across trials that have different source orientations produces meaningful condition means | Seizures with variable onset location across episodes; patient movement between trials; unconstrained sources with high orientation variability |
| Baseline period is free of neural events | Z-score normalization produces unbiased estimates | Interictal epileptiform discharges in the baseline window; sustained ictal activity preceding the designated baseline |
| Signal is not rectified before normalization | Z-score baseline mean is zero; distribution is approximately Gaussian | When absolute values are computed before Z-score, producing half-normal bias (mean = sigma*sqrt(2/pi)) |
| Epochs are long enough for reliable filtering | Low-pass filter at the specified cutoff functions as intended | Epochs shorter than ~5-10 filter time constants for the cutoff frequency produce ringing artifacts |
| Trial counts are equal or explicitly controlled | Difference of means has equal estimation quality for both conditions | Highly unequal trial counts (e.g., 10 ictal vs. 400 interictal) create asymmetric noise contributions to the difference |
| Head position and MRI coregistration are stable | Lead field matrix is accurate for all trials | Between-run head movement (MEG); between-session coregistration drift; post-craniotomy skull defects |
| TF power values are always non-negative | The sign of a TF power difference always indicates the direction of the change | This assumption holds by definition; its practical failure is when complex analytic signals (not power) are accidentally differenced |

**What to do when assumptions break:**

- FCD or deep sources: use unconstrained source models or beamformers; use Norm-based difference
  operators.
- Baseline contamination: manually inspect and reject IED-containing baseline epochs; use dSPM
  or sLORETA normalization from a separate noise covariance recorded in a clean resting session.
- Short epochs with filtering: apply zero-phase filtering with sufficient padding, or choose a
  higher filter cutoff (e.g., 40 Hz rather than 5 Hz) that is achievable at the available epoch
  length.
- Unequal trial counts: use the Uniform number of files function, or use permutation-based
  statistical tests (Tutorial 26) that do not assume equal precision across conditions.
- Skull defects: use FEM head models instead of BEM; consult a neuroradiologist about the geometry
  of the defect.

---

## Comparison with Alternatives

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| A-B simple difference | Preserves signal polarity and phase; most sensitive at zero-crossings; valid input for all connectivity metrics; computationally trivial | Sign is dipole-orientation-dependent at source level; not directly comparable across subjects without group normalization | Within-subject condition comparison; input to statistical tests; connectivity contrast pipelines |
| \|A\|-\|B\| absolute value difference | Signed result indicates which condition has greater amplitude; immune to polarity flip artifacts; interpretable across subjects | Insensitive to polarity-dependent differences; zero at signal zero-crossings; destroys phase information | Between-condition amplitude magnitude comparison; first-pass power lateralization; when polarity consistency across subjects is uncertain |
| \|A\|^2 - \|B\|^2 power difference (time domain) | Better statistical properties than \|A\|-\|B\| (variance of squared amplitudes is chi-squared distributed); standard input for F-tests | Still destroys phase; always squared units; less intuitive than linear amplitude | Parametric statistical testing between conditions; EEG source power contrasts |
| Norm(X-Y) (unconstrained) | Maximally sensitive to any source change; detects both amplitude and orientation changes | Always non-negative; cannot indicate which condition is larger or which direction changed | Deep sources with expected orientation changes; maximum-sensitivity detection |
| Norm(X)-Norm(Y) (unconstrained) | Signed result; comparable to \|A\|-\|B\| for unconstrained sources; input to two-tailed tests | Misses pure orientation rotations; sensitive only to amplitude | When direction of amplitude change matters; deep source comparisons requiring signed output |
| TF power difference | No sign ambiguity; directly interpretable; frequency-specific | Does not capture phase-based coupling; time-frequency resolution trade-off; computationally intensive | Frequency-specific condition comparison; oscillatory biomarker detection; all situations where power differences matter |
| Coherence contrast (connectivity extension) | Captures between-region coupling changes; phase-sensitive; frequency-specific | Computationally intensive; susceptible to volume conduction; requires sufficient trial counts for reliable coherence estimation | When inter-regional coupling change, not just local power change, is the research question |
| ictal SPECT / SISCOM (clinical reference) | Direct perfusion measure; high spatial coverage; established clinical tool | Very low temporal resolution (minutes); radiation exposure; requires ictal injection timing; not freely adaptable to research designs | Standard Phase I clinical evaluation; not a substitute for EEG source difference maps but a convergent modality |

---

## Epilepsy Research Applications

The condition difference pipelines in this tutorial are directly relevant to the following epilepsy
research contexts. All applications are investigational research. None constitutes a validated
clinical tool.

**Ictal-Interictal Source Difference Maps**

The structural parallel to ictal SPECT subtraction imaging (SISCOM) in EEG/MEG is the source-space
ictal-minus-interictal difference map. Computing |ictal source| - |interictal source| at each
cortical vertex, followed by Z-score normalization relative to a pre-seizure baseline, produces a
map showing regions of greater ictal amplitude in baseline standard deviation units. This map
provides superior temporal resolution to SPECT (milliseconds vs. minutes) at the cost of lower
spatial accuracy (~20 mm vs. ~10-15 mm). Research using this approach has focused on temporal lobe
epilepsy, MRI-negative focal epilepsy, and focal cortical dysplasia (FCD) localization.
[CITATION NEEDED: EEG source imaging review in MRI-negative focal epilepsy]

**Lateralization of Temporal Lobe Epilepsy**

At sensor level, A-B maps (without rectification) between left and right temporal seizure onset
epochs correctly preserve the asymmetric scalp field polarity that encodes seizure lateralization.
This is directly relevant to temporal lobe epilepsy (TLE) research, where accurate hemispheric
lateralization is a prerequisite for temporal lobectomy candidacy. Applying |A|-|B| at sensor level
would collapse this lateralizing information.
[CITATION NEEDED: EEG source localization in TLE pre-surgical evaluation]

**Deep Epileptogenic Zones: Unconstrained Sources**

Mesial temporal structures (hippocampus, amygdala, entorhinal cortex), the insula, and
orbitofrontal cortex are the most common epileptogenic zones in drug-resistant focal epilepsy and
are also the structures most poorly served by cortical-surface-constrained source models. For these
deep generators, unconstrained source models with Norm(X)-Norm(Y) difference operators provide
signed amplitude comparisons that are more anatomically appropriate than constrained-model A-B maps.
[CITATION NEEDED: deep source modeling in MTLE using unconstrained dipoles]

**High-Frequency Oscillation Power Contrasts**

The TF power difference pipeline described in step 9 scales directly to HFO analysis. HFOs
(ripples: 80-250 Hz; fast ripples: 250-500 Hz) are proposed biomarkers of the epileptogenic zone,
detectable primarily in SEEG recordings at adequate sampling rates (≥1000 Hz, ideally 2000+ Hz).
TF power differences between ictal and interictal epochs in these frequency bands have been
investigated as spatial localizers of the seizure onset zone. Research suggests spatial concordance
with SEEG-identified onset zones in a subset of FCD patients.
[CITATION NEEDED: Jacobs et al. on fast ripples as epileptogenic zone biomarkers]
[CITATION NEEDED: Worrell et al. on HFOs in SEEG]

Standard clinical EEG recordings at 256 or 512 Hz are insufficient to capture HFOs; this
application requires research-grade recordings.

**Drug Effect Quantification**

TF power differences before and after antiseizure medication (ASM) titration can quantify the
drug's effect on background oscillatory activity. Benzodiazepines produce characteristic beta power
increases; valproate and broad-spectrum ASMs may produce slow-wave power changes. The TF power
difference pipeline (condition A = pre-drug, condition B = post-drug) provides a quantitative,
spatially resolved measure of these effects.
[CITATION NEEDED: EEG spectral biomarkers of antiseizure medication effects]

**Surgery Outcome Research**

Group-level Z-score normalized source difference maps comparing Engel Class I (seizure-free) versus
Class III-IV (non-responders) surgical outcomes have been used in investigational research to
identify pre-surgical electrophysiological features predictive of surgical success. These analyses
are retrospective, subject to selection bias, and have not been validated for prospective individual
outcome prediction. The Engel scale (Class I-IV) and ILAE Outcome Scale (Grades 1-6) are the
standard clinical metrics for reporting outcomes in this research context.
[CITATION NEEDED: systematic review of EEG biomarkers and surgery outcome in TLE]

**RESEARCH AND EDUCATION ONLY. None of the above applications constitutes a validated clinical
tool. Epilepsy surgical planning requires multidisciplinary evaluation by qualified epileptologists,
neuroradiologists, and neurosurgeons.**

---

## Connectivity Analysis Integration

Tutorial 25 is a foundational upstream gate for all functional connectivity contrast analyses
in Brainstorm. The connections are as follows:

**Signal Representation Determines Connectivity Validity**

The decision made in step 1 (which difference operator to use) determines which connectivity
metrics can be validly applied downstream. Specifically:
- A-B signed source signals preserve instantaneous phase. They are valid inputs for:
  Phase-Locking Value (PLV), imaginary coherence, weighted Phase Lag Index (wPLI), Granger
  causality, and Partial Directed Coherence (PDC).
- |A|-|B| or Norm(X) signals are amplitude envelopes. They are valid inputs for:
  Amplitude Envelope Correlation (AEC) and Power Envelope Correlation (PEC).
- Applying phase-based connectivity metrics to rectified signals produces mathematically invalid
  estimates reflecting rectification harmonics, not neural oscillations.

**Process2 as Universal Connectivity Contrast Scaffold**

The Process2 two-condition pipeline introduced in this tutorial is the same scaffold used for
coherence contrast, PLV contrast, and directed connectivity contrast analyses. The pattern is:
compute the connectivity metric for condition A files and condition B files separately, then
subtract the resulting matrices. The choice of difference operator and the question of which
condition has greater connectivity follow the same logic as for amplitude differences.

**Source Leakage and Zero-Lag Contamination**

Spatial leakage from the MNE inverse solution creates artificially correlated source time series
at neighboring cortical vertices. When computing connectivity on A-B source signals, this leakage
appears as zero-lag synchrony — artificially high coherence or PLV between nearby regions. Using
imaginary coherence or wPLI (which are immune to zero-lag coupling) as the connectivity metric
applied to A-B signals mitigates this leakage artifact.

**TF Power Differences as Connectivity Precursors**

TF power difference maps from step 9 identify frequency bands and time windows where conditions
A and B diverge most strongly. These maps provide the frequency- and time-window specification
for subsequent connectivity analyses: compute connectivity only within the frequency band and time
window identified by the TF power difference as showing the greatest condition separation.

**Z-Score Normalization for Group Connectivity**

The Z-score normalization strategy from step 5 applies identically to connectivity matrices as to
source amplitude maps. Normalizing the connectivity matrix at each subject relative to a baseline
connectivity period (pre-stimulus or resting state) before group averaging ensures that
subjects with globally higher connectivity do not dominate the group-level connectivity contrast.

---

## Learning Path

**To understand the mathematics more deeply:**
- Study: Linear algebra — vector norms, inner products, Euclidean distance (foundational for
  understanding the distinction between Norm(X-Y) and Norm(X)-Norm(Y))
- Study: Probability theory — normal distribution, half-normal distribution, Z-score
  transformation (for understanding the bias introduced by Z-scoring rectified signals)
- Study: Digital signal processing — FIR and IIR filter design, transient response, edge
  artifacts in finite-length signals

**To understand source modeling more deeply:**
- Study: Tutorial 22 (Source Estimation) — forward and inverse problem foundations
- Read: Dale, A.M. & Sereno, M.I. (1993). Improved localization of cortical activity by combining
  EEG and MEG with MRI cortical surface reconstruction. Journal of Cognitive Neuroscience.
  [CITATION NEEDED: verify exact citation]
- Read: Hamalainen, M. et al. (1993). Magnetoencephalography — theory, instrumentation, and
  applications to noninvasive studies of the working human brain. Reviews of Modern Physics.
  [CITATION NEEDED: verify exact citation]

**To understand the epilepsy applications more deeply:**
- Study: Tutorial 23 (Scouts) — parcellation of source space, which is required for connectivity
  contrast pipelines
- Study: Tutorial 26 (Statistics) — formal statistical testing of condition differences
- Read: Michel, C.M. & Murray, M.M. (2012). Towards the utilization of EEG as a brain imaging
  tool. NeuroImage. [CITATION NEEDED: verify exact citation — EEG source imaging review]
- Read: Stefan, H. & Trinka, E. (2016). Magnetoencephalography — back to the roots. Seizure.
  [CITATION NEEDED: review of MEG in epilepsy]

**To practice:**
- Apply the |ictal|-|interictal| source difference pipeline to a publicly available epilepsy EEG
  dataset (e.g., Temple University Hospital EEG Corpus or MNI Open iEEG Atlas)
- Compare A-B vs. |A|-|B| maps on the same data and document where they agree and where they
  diverge — this is the most effective way to internalize the zero-crossing failure mode

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| A-B difference | algorithm | Sample-by-sample arithmetic subtraction of two condition signals, preserving signal polarity and phase. The correct operator for sensor-level EEG/MEG and within-subject constrained source comparisons. The sign of the result at source level depends on dipole orientation, not on which condition is physiologically stronger. | Absolute value difference, constrained sources, sign ambiguity | beginner |
| Absolute value difference | algorithm | The difference |A|-|B| between the absolute values of two condition signals. Produces a signed result indicating which condition has greater amplitude magnitude, but is insensitive to polarity-dependent differences and equals zero at signal zero-crossings. Destroys phase information. Never appropriate for raw sensor-level EEG/MEG data. | A-B difference, rectification, phase, zero-crossing problem | intermediate |
| Sign ambiguity in source maps | algorithm | The dependence of the sign of a constrained source map's current density values on local cortical folding geometry (surface normal direction) rather than on the physiological direction of neural activity. Precludes direct cross-subject comparison of signed source maps without normalization or rectification. | Constrained sources, cortical surface normal, sulcal sign reversal | intermediate |
| Sulcal sign reversal | anatomy | The expected appearance of opposite-sign source estimates on the two facing walls of a sulcus in a constrained source model, caused by their opposing outward surface normal vectors. A geometric artifact of dipole constraint, not a physiological finding. | Sign ambiguity, constrained sources, cortical surface normal | intermediate |
| Norm(X-Y) | algorithm | The Euclidean norm of the vector difference between two three-component unconstrained source estimates: sqrt((Ax-Bx)^2+(Ay-By)^2+(Az-Bz)^2). Always non-negative. Sensitive to both amplitude and orientation changes between conditions. | Unconstrained sources, Norm(X)-Norm(Y), vector norm | advanced |
| Norm(X)-Norm(Y) | algorithm | The difference of Euclidean norms of two unconstrained source vector estimates: sqrt(Ax^2+Ay^2+Az^2) - sqrt(Bx^2+By^2+Bz^2). Signed scalar indicating which condition has greater source magnitude. Insensitive to pure dipole orientation changes. | Norm(X-Y), unconstrained sources, amplitude envelope | advanced |
| Half-normal distribution bias | statistics | The statistical artifact produced when Z-score normalization is applied to a rectified (absolute value) signal. The baseline distribution becomes half-normal with mean sigma*sqrt(2/pi) rather than zero, inflating all subsequent Z-scores. Largest at high-amplitude superficial cortical vertices. | Z-score normalization, rectification, depth bias | advanced |
| ERS/ERD | signal | Event-Related Synchronization (ERS) and Event-Related Desynchronization (ERD): percentage changes in time-frequency power relative to a pre-stimulus baseline. ERS indicates increased oscillatory power; ERD indicates decreased power. Computed as 100*(power - baseline_mean)/baseline_mean. | Time-frequency analysis, baseline normalization, power spectrum | intermediate |
| Depth bias in MNE | algorithm | The systematic underestimation of deep cortical source amplitude in minimum norm estimation, arising from the L2 regularization penalty that treats all sources equally regardless of depth. Partially corrected by Z-score normalization, dSPM, or sLORETA. | Minimum norm estimation, Z-score normalization, dSPM, sLORETA | advanced |
| Process2 tab | software | The two-input pipeline interface in Brainstorm that accepts separate file lists for condition A (FilesA) and condition B (FilesB), enabling direct two-condition processing including difference computation, statistical tests, and paired normalization. Universal scaffold for all condition contrast analyses in Brainstorm. | Pipeline editor, FilesA, FilesB, Difference process | beginner |
| MMN (Mismatch Negativity) | signal | An auditory event-related potential component peaking approximately 100-200 ms post-stimulus over frontocentral scalp electrodes, reflecting the brain's automatic detection of a deviant stimulus that violates an established sensory regularity (standard stimulus). Generated by comparison processes in superior temporal and frontal cortices. | Auditory oddball, ERP, deviant vs. standard | intermediate |
| Uniform number of files | software | A Brainstorm function that randomly subsamples the larger of two condition file lists to match the size of the smaller list, ensuring equal trial counts for difference computation. Introduces sampling variability; the specific subset chosen affects the precise output. Seed should be recorded for reproducibility. | Process2, trial averaging, epilepsy epoch sampling | beginner |
| BEM resolution limit | algorithm | The electromagnetic spatial blurring inherent in MEG/EEG source reconstruction using a boundary element method head model, approximately 20-30 mm FWHM for superficial cortical sources with standard MNE. A fundamental physics limit that cannot be overcome by denser electrode arrays beyond a saturation point. | Boundary element method, spatial resolution, point-spread function | advanced |
| Ictal-interictal source difference | clinical | A research analysis computing the source-space difference between seizure (ictal) epochs and non-seizure (interictal) epochs, producing a map of regions with greater ictal activity. A computational analog of SISCOM with superior temporal resolution but lower spatial accuracy. Investigational research tool. | SISCOM, source estimation, epileptogenic zone, ictal SPECT | intermediate |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 25 — Difference](https://neuroimage.usc.edu/brainstorm/Tutorials/Difference)_
