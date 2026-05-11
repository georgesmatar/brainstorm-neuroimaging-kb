---
agent: eeg-seeg-expert
source_tutorial: difference
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Difference
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 25 — Difference

## Signal Processing Context

Tutorial 25 addresses one of the most conceptually treacherous steps in EEG and SEEG analysis:
computing meaningful numerical differences between two experimental conditions. The challenge is
not in the arithmetic itself — subtraction is trivial — but in understanding what the sign of a
neural signal physically represents, when that sign is interpretable, and when it must be discarded
before comparison.

This tutorial uses an auditory oddball paradigm (deviant vs. standard tones, yielding the mismatch
negativity, MMN) as its primary example. The signal processing principles it introduces generalize
directly to epilepsy research, where the most common comparison is between two biologically distinct
states: ictal vs. interictal, pre-seizure vs. post-seizure, or epileptic zone vs. surrounding tissue.

The core challenge arises from a property of EEG and SEEG source reconstruction: the polarity of
the reconstructed current density at any given cortical location depends on the physical orientation
of the underlying neural dipole relative to the electrode geometry. This orientation is anatomically
determined by cortical folding and is not inherently comparable across subjects, hemispheres, or
sessions. This tutorial teaches users to navigate this ambiguity systematically at sensor level,
constrained source level, unconstrained source level, normalized source level, and the
time-frequency domain.

---

## Step-by-Step Expert Notes

### Step 1: Understanding Sign of Signals

**What is actually happening (signal perspective):**
Before any subtraction is performed, this step establishes the fundamental question: does the sign
of the signal being compared carry physical meaning? In raw EEG and MEG sensor recordings, the
answer is yes — the polarity of a deflection reflects the orientation of the underlying neural
dipole relative to the electrode. A positive peak at Fz and a negative peak at Oz during an auditory
response are both part of the same dipolar source; they have opposite signs because the recording
sites are on opposite sides of the source. This polarity is real and meaningful.

When signals are rectified — either by taking the absolute value of a time-domain signal or by
computing the vector norm of a three-component source map — frequency and phase information are
destroyed. The rectified signal no longer oscillates around zero; it is always non-negative. This
means that the spectral content of the rectified signal is entirely different from the original: a
10 Hz sinusoid after full-wave rectification produces energy at 0 Hz, 20 Hz, 40 Hz, and so on.
Any time-frequency analysis or connectivity measure computed on rectified data will reflect these
rectification harmonics, not the true underlying neural oscillation.

[EXPERT NOTE: The decision about whether to rectify before or after differencing is irreversible in
the pipeline. Rectifying early to "make things positive" before comparing conditions is a common
error that contaminates all subsequent analyses. This decision must be made consciously before
touching the data.]

**Common mistakes:**
The most common error at this stage is applying an absolute value transformation to EEG or MEG
sensor data before comparison, reasoning that it makes the amplitudes "easier to compare." This is
wrong for three distinct reasons: (1) it destroys the polarity that distinguishes the two poles of
a dipole source, (2) it introduces spectral harmonics at multiples of the original signal frequency,
and (3) it can produce a zero-difference at the moment of maximum condition separation (when the
signal passes through zero in one condition but has peaked in the other).

**SEEG-specific notes:**
In SEEG, where bipolar referencing is standard, each channel reflects the difference in electrical
potential between two adjacent electrode contacts. The sign of a SEEG bipolar channel is meaningful
in the sense that it reflects the direction of current flow between those two contacts. However,
the sign is anatomically arbitrary — it depends on which contact is labeled "proximal" vs. "distal"
in the montage convention used by the clinical team. When comparing across patients or even across
electrode implantations within the same patient at different sessions, the sign orientation cannot
be assumed to be consistent. This is a key reason why rectification is routinely applied to SEEG
data before inter-subject comparison, but it must be applied after all within-subject analyses
that depend on polarity.

**Epilepsy connection:**
In epilepsy research, the condition comparison of greatest interest is typically ictal vs.
interictal (seizure vs. non-seizure) or pre-ictal vs. interictal (the period immediately before
seizure onset vs. a resting baseline). Before any difference is computed, the researcher must
decide: are the signals being compared expected to have consistent polarity? For scalp EEG, the
answer is generally yes within a subject for a well-defined seizure type. For SEEG source
reconstruction, the answer depends heavily on how the source model constrains dipole orientation.
For raw SEEG bipolar channels, polarity is meaningful within a recording session but not across
sessions or subjects.

[RESEARCH AND EDUCATION ONLY — Epilepsy diagnosis and surgical planning require qualified medical
teams and must not be based on computational difference maps alone.]

**Parameter tradeoffs:**
No parameters are set in this conceptual step. The "parameter" is the analytical decision tree:
raw sensor data -> use A-B; constrained source map -> choose A-B or |A|-|B| based on question;
unconstrained source map -> choose Norm(X-Y) or Norm(X)-Norm(Y) based on question;
time-frequency power -> always positive, difference is unambiguous.

---

### Step 2: MEG/EEG Sensor Difference

**What is actually happening (signal perspective):**
At the sensor level, each channel records a weighted mixture of all active neural sources. The
weights are determined by the lead field (the electromagnetic transfer function from source to
sensor), which is fixed for a given electrode placement. The sign of a sensor recording is
therefore physically meaningful: it tells you the net direction of current flow relative to the
specific electrode. When two conditions produce opposite-polarity responses at the same sensor —
for example, because condition A activates sources with one orientation while condition B activates
sources with the opposite orientation — the simple difference A-B correctly captures this
as a peak in the difference waveform. The quantity |A|-|B| would instead show a zero or near-zero
value at the moment of maximum separation, because both conditions have similar absolute amplitudes
at their respective zero-crossings.

The auditory example used in the tutorial makes this concrete. At 175 ms post-stimulus, the deviant
(A) and standard (B) conditions produce near-equal absolute amplitudes but with opposite
polarities — this is the time point where the MMN component is largest. A-B correctly reveals a
large difference there. |A|-|B| shows approximately zero, making the MMN invisible.

**Common mistakes:**
The tutorial is unusually explicit about this: "Never use an absolute value on sensor data." The
reason is precisely the zero-crossing problem described above. A secondary mistake is failing to
account for the baseline when visually inspecting difference waveforms — the mean amplitude during
the pre-stimulus period should be near zero for a well-constructed difference. If it is not, there
is likely a non-stationarity in one of the conditions (drift, slow wave artifact, or a true
sustained potential difference).

**SEEG-specific notes:**
SEEG does not have a sensor level in the same sense as scalp EEG — the "sensors" are depth
electrode contacts, and the most common analysis level is already a bipolar difference between
adjacent contacts. Comparing two SEEG bipolar channels between conditions (ictal vs. interictal)
using A-B is valid and appropriate. The sign of a SEEG bipolar channel reflects the direction of
current flow through the tissue between the two contacts, which is a local and anatomically
meaningful quantity within a recording session. Never apply |A|-|B| to SEEG bipolar channels
for within-session condition comparisons.

**Epilepsy connection:**
The sensor-level difference waveform is the EEG equivalent of the "scalp EEG pattern" that
clinical neurophysiologists examine when characterizing seizure types. In a research context,
computing A-B at the sensor level between ictal onset epochs and interictal epochs provides a
rapid, reference-free map of where on the scalp the seizure activity differs from baseline.
This is a fast screening step before source reconstruction, and it should always use A-B rather
than |A|-|B|.

**Parameter tradeoffs:**
The only parameter in this step is the choice of difference type (A-B vs. |A|-|B|). For sensor
data, A-B is always correct. Epoch length affects the reliability of the difference waveform:
longer epochs provide a better estimate of the true condition mean but also increase the
probability of including artifact-contaminated samples. In epilepsy datasets, the interictal
condition should explicitly exclude epochs within 5-30 seconds of any detected spike, depending
on the research question. [EXPERT NOTE: The choice of interictal "clean" buffer zone is not
standardized in the literature and should be reported explicitly in any publication.]

---

### Step 3: Constrained Source Difference

**What is actually happening (signal perspective):**
Constrained source models fix the dipole orientation at each cortical vertex to be perpendicular
to the cortical surface (normal to the mesh). This constraint is neurophysiologically motivated:
the dominant generators of EEG and MEG signals are apical dendrites of pyramidal neurons, which
are oriented perpendicular to the cortical surface. The constraint reduces the number of unknowns
in the inverse problem by a factor of three, improving spatial resolution and stability of the
reconstruction.

With this constraint, each vertex produces a single signed value at each time point. The sign
indicates whether net current flows inward or outward along the cortical normal at that location.
However, this sign is ambiguous for cross-subject comparison: if the source is in a sulcal wall,
the normal direction points left on the left hemisphere and right on the right hemisphere due to
mirror symmetry. More importantly, the normal direction at individual vertices is determined by
the specific mesh tessellation, which varies across subjects.

For within-subject, within-session comparisons (e.g., condition A minus condition B for the same
subject), the sign is consistent and A-B is the correct choice when you want to preserve polarity
information. The quantity |A|-|B| is appropriate when you want to ask "which condition has larger
amplitude at this location?" regardless of polarity.

**Common mistakes:**
Misinterpreting the sign of the A-B constrained source difference map as indicating which
condition is "stronger" is the principal error at this step. A positive value in the A-B map means
"condition A has greater amplitude in the direction of the cortical normal at this vertex." It does
not mean "condition A has greater neural activity" in a general sense, because the cortical normal
direction is arbitrary from a physiological standpoint. A source at the crown of a gyrus and the
same source at the depth of a sulcus will have opposite signs in the constrained model, even if
they represent identical physiological processes.

A secondary error is using |A|-|B| when the two conditions produce signals of opposite polarity.
This situation occurs frequently in epilepsy data where seizure onset produces a slow negative
shift (ictal DC shift) that is the polarity-opposite of the interictal baseline. In this case,
|A|-|B| would show near-zero difference even when the two states are maximally different,
exactly as at the sensor level.

**Epilepsy connection:**
For epilepsy source localization research, the constrained source A-B map provides a spatial map
of where and when the ictal and interictal conditions diverge. Early divergence (within the first
100-200 ms of a focal seizure onset) tends to be spatially restricted to the ictal onset zone,
while later divergence reflects propagation through the epileptic network.

[RESEARCH AND EDUCATION ONLY — Source difference maps are investigational tools and cannot be
used to define the surgical resection zone without clinical validation by a qualified team.]

The |A|-|B| constrained map answers a different question: which regions show greater amplitude in
the seizure condition, regardless of polarity? This is appropriate for identifying regions that
are more active during seizures in terms of raw power, as a complement to A-B.

**Parameter tradeoffs:**
The choice between A-B and |A|-|B| is the defining parameter here. Using the power difference
|A|^2 - |B|^2 is a third option that has more favorable statistical properties than |A|-|B|
(the variance of squared amplitudes is better characterized) and is the preferred input for
parametric statistical tests.

---

### Step 4: Unconstrained Source Difference

**What is actually happening (signal perspective):**
Unconstrained source models estimate three independent dipole components (x, y, z in Cartesian
coordinates, or equivalently radial, tangential-anterior, tangential-lateral) at each grid point.
This is necessary when the cortical surface normal cannot be reliably defined — for example, in
deep sources such as the hippocampus, amygdala, or insula, where the cortical geometry is complex
and the "normal" direction is ambiguous, or when using a volumetric grid rather than a surface-
constrained model.

The signal at each grid point is now a three-component vector, not a scalar. Computing a
meaningful scalar difference between two conditions requires collapsing these three components.
Two approaches are described:

Norm(X-Y) computes the Euclidean norm of the vector difference: it is always non-negative, and
it is sensitive to changes in both the magnitude and the orientation of the source vector. This
is the most sensitive measure — any change in the source between conditions, whether it is a
larger amplitude or a rotation of the dipole orientation, will produce a non-zero Norm(X-Y).
The cost is that this measure is always positive, so it cannot indicate the direction of the
change.

Norm(X)-Norm(Y) computes the scalar difference between the magnitudes (norms) of the two
condition vectors. This is signed — positive if condition A has a larger source magnitude, negative
if condition B is larger. However, it is insensitive to pure orientation changes: if condition A
and condition B produce sources of identical magnitude but perpendicular orientations, Norm(X-Y)
will show a large difference while Norm(X)-Norm(Y) will show zero.

**Common mistakes:**
The most common confusion is treating Norm(X-Y) and Norm(X)-Norm(Y) as equivalent. They are
mathematically distinct. Norm(X-Y) is always >= |Norm(X)-Norm(Y)| by the triangle inequality —
the vector difference norm is always at least as large as the difference of norms. Choosing the
wrong measure can lead to missing a real orientation-dependent condition difference (if Norm(X)-
Norm(Y) is used when orientation changes are expected) or to misinterpreting the sign of the
difference (if Norm(X-Y) is used when the researcher needs to know which condition is larger).

**SEEG-specific notes:**
Unconstrained source models are particularly relevant for SEEG-informed source reconstruction, where
depth electrode recordings constrain the location of generators but not their orientation. When using
SEEG recordings to constrain a distributed source model, unconstrained solutions at depth locations
may produce more physiologically meaningful results than forcing an arbitrary cortical normal
orientation. In this case, Norm(X)-Norm(Y) is typically preferred for condition comparison because
it produces a signed result that can identify the seizure-active hemisphere or the ictal onset
region as having greater source magnitude.

**Epilepsy connection:**
Unconstrained sources are most relevant for deep epileptic generators — mesial temporal structures
(hippocampus, amygdala, parahippocampal gyrus), the insula, and the cingulate cortex. These are
among the most common epileptogenic zones in drug-resistant focal epilepsy. Because these
structures have complex, folded geometries where the cortical normal direction is ambiguous,
unconstrained models may better capture the true dipole orientation of ictal generators at these
locations.

[RESEARCH AND EDUCATION ONLY — Deep source difference analysis is investigational and does not
replace intracranial EEG recording for clinical epilepsy evaluation.]

**Parameter tradeoffs:**
The choice of Norm(X-Y) vs. Norm(X)-Norm(Y) depends on the question:
- If you want maximum sensitivity to any source change between conditions: use Norm(X-Y)
- If you want a signed indicator of which condition has a larger source: use Norm(X)-Norm(Y)
- For statistical testing: Norm(X)-Norm(Y) is preferred because it is signed and can be used in
  two-tailed tests; Norm(X-Y) requires one-tailed tests or comparison against a permutation null.

---

### Step 5: Source Normalization and Difference

**What is actually happening (signal perspective):**
Source normalization (Z-score, dSPM, sLORETA) transforms the raw current density estimates into
units that are comparable across subjects, sessions, and brain regions. Without normalization,
a source amplitude of 10 nAm at one vertex cannot be directly compared to 10 nAm at another vertex
because the noise level varies across the brain — depth, proximity to noise sources, and local
geometry all affect the signal-to-noise ratio of the reconstruction.

Z-score normalization divides the signal at each vertex and time point by the standard deviation
of that vertex's signal during the pre-stimulus baseline period, after subtracting the baseline
mean. The result is in units of standard deviations from the baseline mean. A Z-score of 2.0
means the signal is 2 standard deviations above the baseline — a universally interpretable
quantity regardless of the absolute amplitude.

dSPM (dynamic Statistical Parametric Mapping) achieves a similar normalization but uses the noise
covariance matrix from a separate noise recording rather than a within-trial baseline. The result
is an F-statistic-like map expressing the ratio of signal to noise at each vertex. This is
preferable when a pre-stimulus baseline is not available or is unreliable (e.g., when interictal
spikes contaminate the baseline period).

sLORETA (standardized Low Resolution Electromagnetic Tomography) normalizes by the expected
variance of the source estimate at each location given the noise, producing estimates that are
claimed to have zero localization error for test sources. It produces smoother maps than dSPM.

The critical rule stated in this tutorial is: normalization must be applied to non-rectified
signals. Computing Z-score(abs(source)) or Z-score(norm(source)) is invalid because the
absolute value transformation changes the statistical distribution of the signal — specifically,
it creates a half-normal distribution rather than a normal distribution, inflating the apparent
Z-scores and biasing the baseline mean upward.

**Common mistakes:**
Computing Z-score of absolute values is the primary error. This can occur accidentally when the
Brainstorm "display as absolute values" option is active and a user runs the normalization process
on what they believe is the raw data but what Brainstorm is displaying as rectified. The actual
stored data may be signed even when the display is showing absolute values — confirming the
storage format before normalization is essential.

A secondary error is using a baseline period that contains epileptiform activity. In epilepsy
datasets, interictal spikes occurring in the pre-stimulus baseline window will inflate the baseline
standard deviation, producing deflated Z-scores for the actual stimulus response. Any pre-stimulus
baseline used for normalization must be verified to be spike-free using the raw trace before
applying Z-score normalization.

**SEEG-specific notes:**
For SEEG data, Z-score normalization is especially important because the absolute current density
values at deep sources are typically much smaller than at superficial sources, due to the inverse
problem's depth bias. Normalizing by the baseline standard deviation at each vertex individually
compensates for this depth-dependent amplitude scaling. For cross-subject comparison of SEEG
source reconstructions — relevant in group-level epilepsy studies — Z-score normalization is
mandatory to equalize individual differences in source amplitude.

**Epilepsy connection:**
Z-scored source difference maps are the primary tool for identifying brain regions that show
significantly different activity between ictal and interictal states at the group level.
The workflow of computing Zscore(A)-Zscore(B) for each subject and then averaging or running
statistics across subjects is a standard approach in EEG/SEEG research on epileptic networks.

[RESEARCH AND EDUCATION ONLY — Group-level source difference analyses have been used in research
on surgical outcome prediction, but such analyses have not been validated for clinical use and
cannot substitute for individual patient evaluation.]

**Parameter tradeoffs:**
The baseline window [-100, -1.7] ms used in this tutorial is very short (approximately 98 ms).
This limits the precision of the baseline standard deviation estimate. A longer baseline — at
least 500 ms, ideally 1000 ms or more — produces a more stable Z-score normalization. However,
in epilepsy datasets with frequent interictal spikes, finding 1000 ms of truly spike-free baseline
preceding each epoch can be difficult. The pre-stimulus baseline must be balanced between length
(for stability) and purity (for validity). [EXPERT NOTE: There is no consensus on minimum
baseline duration for Z-score normalization in epilepsy EEG source analysis. This should be
reported as a methodological parameter in any publication.]

---

### Step 6: Computing Absolute Difference (|A|-|B|) in Brainstorm

**What is actually happening (signal perspective):**
This step implements the full pipeline: absolute difference of source maps, followed by a
low-pass filter at 40 Hz, followed by Z-score normalization relative to the pre-stimulus baseline.
The result is a map expressing how many standard deviations above baseline the |deviant|-|standard|
difference is, at each cortical vertex and each time point.

The low-pass filter at 40 Hz is applied after the difference computation, not before. This order
matters: filtering before differencing would remove high-frequency components from each condition
individually, then the difference would lack those components. Filtering after differencing removes
high-frequency components from the difference signal itself. For a linear filter and linear
subtraction, these two orders produce identical results — but the tutorial applies filtering after
differencing, which is the computationally efficient and conceptually straightforward approach.

The warning about short epochs and filtering below 40 Hz reflects a genuine signal processing
constraint. A finite impulse response (FIR) filter requires a filter length (in samples) that is
inversely proportional to the transition bandwidth. For a Butterworth or similar IIR filter applied
to short epochs, the filter initialization at the epoch edges can produce ringing artifacts that
propagate into the epoch interior. For epochs shorter than approximately 500 ms, low-pass filters
below 20-30 Hz become unreliable due to edge effects.

**Common mistakes:**
Applying the pipeline to short epochs without acknowledging edge artifact contamination is the
main risk. In epilepsy datasets, ictal epochs extracted around seizure onset are sometimes very
short (1-2 seconds) to focus on the onset period. Running a low-pass filter at 1 Hz on a 1-second
epoch will produce results that are dominated by filter artifacts, not neural signals. The 40 Hz
cutoff used in this tutorial is already at the practical limit for the epoch lengths in the auditory
oddball dataset.

**Epilepsy connection:**
The identical pipeline structure — |ictal|-|interictal| -> low-pass filter -> Z-score normalization
— is a standard exploratory step in epilepsy source analysis. The output provides a first visual
map of "where is the brain more active during seizures than during rest, in terms of source
amplitude, at what latency post-onset, and by how many standard deviations?" This is a useful
sanity check before committing to more expensive statistical analyses.

For high-frequency oscillation (HFO) research, this pipeline would need modification: the low-pass
filter cutoff would be raised to 250 Hz or 500 Hz, and the sampling rate of the recording must be
at least 1000 Hz (typically 2000-4000 Hz for HFO analysis). The Z-score normalization remains
valid for HFO power differences.

[RESEARCH AND EDUCATION ONLY — HFO analysis for identifying epileptogenic zones is investigational
and not validated for clinical use.]

**Parameter tradeoffs:**
The low-pass cutoff of 40 Hz suppresses gamma-band and high-frequency activity. For epilepsy
research specifically interested in gamma-band responses or HFOs, this cutoff must be raised or
the filter step omitted entirely. The Z-score baseline window [-100, -1.7] ms omits the sample at
time 0 to avoid including the stimulus-locked response onset; this is a standard precaution.

---

### Step 7: Computing Relative Difference (A-B) in Brainstorm

**What is actually happening (signal perspective):**
Disabling the "use absolute values" option switches the pipeline from |A|-|B| to A-B. As discussed
in Step 3, the A-B difference preserves the polarity of the source signal and is more sensitive to
condition differences that occur at the signal's zero-crossing. In the tutorial example, the A-B
map shows greater spatial contrast than the |A|-|B| map at 125 ms, revealing the MMN topography
more clearly.

The important caveat is that the sign of the resulting A-B map cannot be interpreted as "condition
A is stronger." The sign depends on the orientation of the reconstructed dipole at each vertex,
which is determined by cortical geometry, not by the relative strength of the two conditions.
A positive A-B value at a given vertex means that the constrained source projection along the
cortical normal is more positive in condition A than in condition B — a statement about the
projection direction, not about absolute activity level.

**Common mistakes:**
Generating color maps from A-B results and labeling "red regions" as "more active in condition A"
and "blue regions" as "more active in condition B" is the standard misinterpretation. The color
reflects the sign of the cortical-normal projection difference, not the magnitude of activity in
each condition. This mistake is widespread in early EEG source analysis publications and should be
avoided by always checking whether the interpretation is polarity-sensitive before drawing
conclusions from the color of A-B maps.

**Epilepsy connection:**
For epilepsy datasets, the A-B relative difference map is most valuable for detecting the time
course of ictal vs. interictal divergence within a single subject. The time point at which the
A-B signal first departs from zero in specific vertices can be used to estimate the propagation
delay from the ictal onset zone to other regions — the earlier a region shows A-B divergence, the
more proximal it is to the seizure onset.

The combination of |A|-|B| (step 6) and A-B (step 7) provides complementary information:
|A|-|B| indicates regions with reliably greater amplitude in the seizure state;
A-B indicates regions where the two states produce consistently opposite-polarity signals,
which can reflect dipole orientation changes associated with ictal activity.

**Parameter tradeoffs:**
The only parameter change between steps 6 and 7 is the absolute values checkbox. All other
parameters (filter cutoff, baseline window, normalization method) remain identical. The tutorial
instructs users to use the "Reload last pipeline" function to re-run with only this one change —
a best practice for reproducibility that ensures all other parameters are held constant.

---

### Step 8: Difference of Means Across All Trials

**What is actually happening (signal perspective):**
Steps 6 and 7 operated on pre-averaged data (the average of all deviant trials and the average of
all standard trials computed previously). This step instead operates on all individual single-trial
epochs simultaneously, computing the mean of each condition's single-trial data and their
difference in a single pipeline pass using the Process2 interface.

The mathematical result — mean(FilesA) - mean(FilesB) — is algebraically identical to computing
the averages separately and then subtracting. The practical advantage is convenience and the
ability to use the "Uniform number of files" function to equalize the number of trials per
condition before computing the mean, ensuring the difference is not biased by unequal trial counts.

In the auditory oddball paradigm, there are approximately 80 deviant trials and approximately 400
standard trials. An unweighted average of 80 deviants minus an unweighted average of 400 standards
would be a valid mean difference, but the much larger standard trial pool gives a more stable
estimate of the standard condition mean. The "Uniform number of files" option randomly subsamples
the larger list to match the smaller list size, making the estimates comparable in precision.

Signal-to-noise ratio improves with the square root of the number of averaged trials (sqrt(N)).
With 80 deviant trials and 80 randomly selected standard trials, the trial-averaging SNR is
sqrt(80) ≈ 8.9 times the single-trial SNR for each condition. The difference waveform benefits
from both averaging operations.

**Common mistakes:**
Averaging across two separate recording runs introduces a potential confound: any between-run
non-stationarity (electrode impedance changes, subject drowsiness, slow drift) can create
spurious differences that appear as condition effects. The tutorial explicitly acknowledges this:
combining runs is an approximation acceptable for exploratory analysis but not for formal
statistical reporting. In epilepsy datasets, between-run non-stationarities are especially
problematic because seizure probability and brain state change over the recording session.

Random subsampling of the larger list introduces sampling variability: each time the analysis is
run, a different subset of standard trials is selected. For reproducibility, the random seed used
for subsampling should be recorded. [EXPERT NOTE: Brainstorm does not appear to expose the random
seed for this subsampling operation, which is a reproducibility concern for formal analyses.]

**Epilepsy connection:**
When large numbers of interictal and ictal epochs are available — a situation common in long-term
epilepsy monitoring unit (EMU) recordings — the difference of means across all trials is the
appropriate first analysis. EMU recordings may contain hundreds of interictal spikes and dozens of
seizures over several days. Computing mean(all ictal epochs) - mean(all interictal epochs) at the
sensor or source level provides a high-SNR difference map driven by all available data.

The unequal trial count problem is especially important in epilepsy: interictal epochs vastly
outnumber ictal epochs (there are far more minutes of non-seizure recording than seizure recording).
The "Uniform number of files" function is therefore particularly important for ensuring the
difference is not dominated by the precision of the interictal mean.

**Parameter tradeoffs:**
The uniform subsampling approach trades precision in the larger-list condition mean for balance
between conditions. An alternative is to use weighted averaging, giving the larger list more
influence while preserving all data — but this requires a different statistical framework for
subsequent testing. The arithmetic average used here is appropriate for the exploratory purpose
of this step.

---

### Step 9: Time-Frequency Differences

**What is actually happening (signal perspective):**
Time-frequency (TF) decomposition — whether by short-time Fourier transform (STFT), Morlet
wavelet convolution, or multitaper methods — computes the instantaneous spectral power of the
signal at each time point and frequency. Spectral power is defined as the squared magnitude of the
complex analytic signal: Power(t,f) = |z(t,f)|^2, where z is the complex-valued analytic
representation. Because power is the squared magnitude, it is always non-negative.

This eliminates the sign ambiguity that complicates time-domain condition differences. The
difference Power(TF(A)) - Power(TF(B)) is interpretable directly: positive values indicate
greater oscillatory power in condition A at that time-frequency point, and negative values indicate
greater power in condition B. The sign is meaningful and does not depend on dipole orientation.

When TF maps are baseline-normalized (ERS/ERD or Z-score), the result is the difference of
normalized power values. ERS/ERD normalization expresses power as a percentage change from
baseline: ERD = 100 * (power - baseline_mean) / baseline_mean. A difference of ERS/ERD maps
is therefore a difference in percentage power change, which is interpretable and approximately
symmetric for increases and decreases.

**Common mistakes:**
Applying time-domain subtraction logic (A-B without squaring) to the complex analytic signal
rather than to the power would produce a complex-valued result that does not correspond to a
meaningful spectral difference. Some implementations of TF analysis expose the complex analytic
signal rather than its squared magnitude; users must verify that they are differencing power
values, not complex amplitude values.

A more subtle error is comparing TF power across conditions without equalizing the number of
trials per condition. Because TF power estimated from single-trial averages decreases with
increasing trial count (due to phase cancellation of ongoing oscillations in the average), the
condition with fewer trials will appear to have artifactually higher power. This is particularly
relevant in epilepsy datasets where the ictal condition has far fewer trials than the interictal
condition.

**SEEG-specific notes:**
SEEG time-frequency analysis is the primary tool for characterizing the spectral evolution of
seizures — the broadband gamma increase at ictal onset, the high-frequency oscillations in the
seconds before seizure onset, and the post-ictal suppression in delta and theta bands. TF
difference maps comparing the ictal and interictal periods in SEEG are widely used in epilepsy
research to identify frequency-specific biomarkers of the epileptogenic zone.

For SEEG TF differences specifically, the high sampling rates available (often 2000-4000 Hz) allow
computation of TF power differences in the ripple (80-250 Hz) and fast ripple (250-500 Hz) bands.
These HFO power differences between ictal and interictal periods have been proposed as localizing
biomarkers of the epileptogenic zone.

[RESEARCH AND EDUCATION ONLY — HFO-based localization of epileptogenic tissue is investigational.
All findings must be validated clinically by a qualified epilepsy surgery team. No single biomarker
is sufficient for surgical planning.]

**Epilepsy connection:**
The TF difference map of ictal vs. interictal EEG provides a multi-resolution picture of
frequency-specific changes across the seizure event. Key features include:
- Delta band (1-4 Hz): slow waves at ictal onset; may reflect depolarization block
- Theta/alpha (4-12 Hz): often suppressed early in focal seizures (ERD)
- Beta (12-30 Hz): typically suppressed during ictal activity (strong ERD)
- Low gamma (30-80 Hz): increased at ictal onset in the seizure onset zone (ERS)
- High gamma (80-150 Hz): strong ictal ERS; important seizure biomarker in SEEG research
- Ripples (80-250 Hz) and fast ripples (250-500 Hz): pathological HFOs, investigational

The TF difference pipeline described in this tutorial step is directly applicable to all of these
frequency ranges, provided the recording sampling rate is adequate (at minimum 2x the highest
frequency of interest; for HFO analysis, at least 1000 Hz, preferably 2000+ Hz).

**Parameter tradeoffs:**
Morlet wavelet time-frequency analysis trades temporal resolution for frequency resolution as a
function of frequency: at low frequencies (1-4 Hz), temporal resolution is poor (cycles are long)
but frequency resolution is good; at high frequencies (80-500 Hz), temporal resolution is
excellent but frequency resolution is coarser. For TF difference maps spanning a wide frequency
range, this inherent tradeoff means that the difference map interpretation must account for the
frequency-dependent temporal blur. Multitaper DPSS methods offer a more uniform frequency
resolution at the cost of greater computational complexity.

---

## Key Signal Processing Concepts Introduced

**A-B difference (time domain)**
The sample-by-sample arithmetic difference between two condition means or individual trial signals.
Preserves polarity — the sign of the result reflects the direction of the net dipole projection
difference. Maximally sensitive at signal zero-crossings. The appropriate measure for sensor-level
EEG/MEG comparison and for within-subject constrained source comparison when polarity is
consistent.

**|A|-|B| difference (absolute value difference)**
The difference between the absolute values of two signals, computed after taking the absolute value
of each condition separately. Produces a signed result that indicates which condition has greater
amplitude at each time point. However, the result is zero when both conditions have equal absolute
amplitudes even if they have opposite polarities — it is insensitive to polarity-dependent
differences. Never appropriate for raw sensor-level EEG or MEG data.

**Norm(X-Y) for unconstrained sources**
The Euclidean norm (L2 norm) of the vector difference between two three-component source estimates.
Always non-negative. Sensitive to both amplitude and orientation changes. The most sensitive
measure for detecting any source difference between conditions. Cannot indicate the direction of
the change (which condition is larger or which way the orientation rotated).

**Norm(X)-Norm(Y) for unconstrained sources**
The arithmetic difference between the Euclidean norms of two three-component source estimates.
Signed — positive when condition X has a larger source magnitude, negative when condition Y is
larger. Insensitive to pure orientation changes (a rotation at constant magnitude produces zero).
Preferred for statistical tests requiring signed results.

**Z-score normalization in source space**
Transforms source amplitude at each vertex and time point to units of standard deviations from the
pre-stimulus baseline mean. Computed using only non-rectified source signals — applying Z-score to
absolute value or norm signals is invalid. Enables cross-subject comparison by removing
vertex-specific and subject-specific amplitude scaling.

**ERS/ERD (Event-Related Synchronization/Desynchronization)**
Baseline normalization of time-frequency power expressed as percentage change from baseline:
ERS = 100 * (power - baseline_mean) / baseline_mean. Positive values (ERS) indicate increased
oscillatory power relative to baseline; negative values (ERD) indicate decreased power.
Because power is always positive, ERS/ERD values are interpretable as signed percentage changes
without the polarity ambiguity of time-domain signals.

**Sign ambiguity in source maps**
The inherent dependence of the sign of reconstructed source current density on cortical geometry
and mesh conventions. Precludes direct cross-subject comparison of signed source maps without
rectification. Within a subject, for a given session and source model, the sign is consistent
across time and frequency — making within-subject signed comparisons valid.

**Process2 in Brainstorm**
The two-input pipeline interface in Brainstorm that accepts separate file lists for condition A
(FilesA) and condition B (FilesB), enabling direct two-condition processing including difference
computation, statistical testing, and paired normalization. Essential for all condition comparison
analyses in Brainstorm.

---

## Pitfalls Specific to Epilepsy Datasets

- Interictal baseline contamination: epochs designated as "interictal" frequently contain
  subclinical interictal epileptiform discharges (IEDs) that are not visually marked as events.
  These contaminate Z-score baselines and inflate interictal source amplitudes, deflating the
  apparent ictal-interictal difference. Visual review of every baseline epoch is mandatory.

- Unequal trial counts between ictal and interictal conditions lead to unequal signal-to-noise
  ratios in the condition means. The ictal mean (from 10-50 seizure epochs) will always be noisier
  than the interictal mean (from hundreds of epochs). This asymmetry can create apparent spatial
  "differences" that actually reflect noise in the ictal condition rather than true signal
  differences. The "Uniform number of files" approach mitigates this but discards interictal data.

- Non-stationarity across the recording session: patients in an epilepsy monitoring unit change
  state over the recording — sleep cycles, medication effects, and post-ictal periods create slow
  changes in background EEG that do not reflect the specific ictal vs. interictal contrast of
  interest. Stratifying epochs by recording time or sleep state before computing differences is
  important for clean interpretation.

- Applying absolute value before difference computation at the sensor level will mask
  lateralization effects. Many focal epilepsy syndromes (temporal lobe epilepsy, frontal lobe
  epilepsy) produce strongly lateralized ictal onset patterns. Computing |ictal|-|interictal| at
  the sensor level or the signed source level, rather than ictal-interictal, can make these
  lateralization differences invisible.

- Short ictal epochs and filter edge artifacts: if ictal epochs are short (1-2 seconds around
  the seizure onset), any low-pass filter below approximately 20 Hz will introduce ringing
  artifacts at the epoch edges that can propagate into the central portion of the epoch and mimic
  slow-wave ictal components.

- Dipole orientation inconsistency across seizures: if seizures in the same patient arise from
  the same focus but with slightly different spatial origins (e.g., different spiking contacts
  within the seizure onset zone), the reconstructed source orientation may vary across seizure
  epochs. Averaging A-B across seizures with inconsistent orientations will cancel genuine ictal
  responses. In this case, |A|-|B| or power-based differences are more robust.

- Using dSPM or sLORETA normalization when the noise covariance estimate is derived from a
  period containing epileptiform activity: the noise covariance will be inflated by the spikes,
  producing deflated normalized source estimates across the entire brain. The noise covariance for
  dSPM must be estimated from a clean, spike-free segment of data.

- HFO frequency bands require sampling rates of at least 1000 Hz, and ideally 2000-4000 Hz.
  Standard clinical EEG recordings at 256 or 512 Hz cannot capture ripple or fast ripple band
  power differences. Confirming sampling rate adequacy before interpreting high-frequency TF
  difference maps is essential.

[RESEARCH AND EDUCATION ONLY — All of the above considerations apply in research contexts.
Clinical decisions about epilepsy treatment must be made by qualified medical teams using validated
clinical tools, not research analysis pipelines.]

---

## Expert Notes on Brainstorm Implementation

**Process2 tab:**
The Process2 interface is designed specifically for two-condition analyses. It maintains separate
file lists (FilesA and FilesB) and provides the "Difference" process category that exposes all
four difference types (A-B, |A|-|B|, Norm(X-Y), Norm(X)-Norm(Y)) in a single menu. Ensuring
that FilesA and FilesB contain the correct condition assignments before running any process is
the most common source of reversed-polarity difference maps.

**"Use absolute values" checkbox:**
This single checkbox in the Difference process determines whether the computation is |A|-|B|
(checked) or A-B (unchecked). The checkbox label is somewhat ambiguous — it does not explicitly
state which condition's absolute value is being used. Understanding that it applies to both
conditions simultaneously (computing |A| and |B| first, then subtracting) is necessary for
correct interpretation.

**"Absolute values" display setting vs. data storage:**
Brainstorm can display signed source maps as absolute values without modifying the stored data.
This display-only rectification is indicated by the colormap setting "Absolute values: ON." When
running any process on data that is currently displayed as absolute values, the process operates
on the stored (signed) data, not the displayed (rectified) data — the display setting does not
affect computation. This is correct behavior but can be confusing: the displayed map and the
computed difference may appear inconsistent.

**Colormap: Stat2 for Z-scored maps:**
Z-scored difference maps use the "Stat2" colormap in Brainstorm, which is a diverging colormap
centered at zero. Unchecking "Absolute values" in the Stat2 colormap settings is necessary to
display both positive and negative Z-scores; leaving "Absolute values" checked on the colormap
will display only positive Z-scores, which is appropriate for |A|-|B| maps but misleading for
A-B maps.

**Reload last pipeline:**
The ability to reload and re-run the last pipeline with a single parameter changed (in this case,
the absolute values checkbox) is a Brainstorm feature that supports systematic sensitivity
analyses. For epilepsy research requiring comparison of multiple difference methods (A-B vs.
|A|-|B| vs. power difference), this feature enables efficient exploration of the parameter space
without manually reconstructing the pipeline each time.

**Uniform number of files:**
The "File > Uniform number of files" function implements random subsampling of the larger file
list. Because the result depends on which random subset is chosen, the same analysis run twice may
produce slightly different difference maps. For publication-quality analyses, the specific trial
indices selected should be recorded and reported, or a permutation-based approach should be used
that averages across many random subsets.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
Signal processing analyses described in this document are for research and educational purposes.
No computational difference map should be used as the basis for clinical decision-making without
validation by a qualified epilepsy surgery team following established clinical protocols.
