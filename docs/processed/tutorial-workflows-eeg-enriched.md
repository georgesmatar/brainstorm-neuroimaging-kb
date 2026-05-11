---
agent: eeg-seeg-expert
source_tutorial: workflows
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 27 — Workflows

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.

---

## Signal Processing Context

Tutorial 27 is the capstone methodological reference for the Brainstorm introductory series. Its
primary contribution is not to introduce new algorithms, but to make explicit the dependency graph
between research questions and analysis pipelines — and the consequences of mismatching them. From
a signal processing standpoint, this tutorial encodes hard-won knowledge about how EEG and MEG
signals differ in their spatial geometry, how that geometry propagates constraints through every
downstream step (averaging, normalization, statistics), and where sign polarity becomes a
destructive nuisance in group analyses.

For EEG and SEEG practitioners specifically, this tutorial addresses the critical question: after
you have preprocessed your data, how do you correctly combine information across trials, runs,
subjects, and groups without introducing systematic biases that invalidate your statistical
inferences? These are not merely software workflow choices — they reflect fundamental properties
of electromagnetic scalp and intracranial signals.

The tutorial covers event-related designs only. Resting-state, spontaneous interictal activity,
and seizure-ictal pipelines are explicitly noted as outside scope, which is a significant gap for
epilepsy SEEG practitioners (see Pitfalls section).

---

## Step-by-Step Expert Notes

### Step 1: Define the Research Question

**What is actually happening (signal perspective):**
This step is about selecting the correct null hypothesis and its implied statistical model before
any data is touched. In EEG/SEEG terms, the fundamental fork is between testing A=B (signed
amplitude difference, sensitive to polarity, appropriate for evoked responses where the direction
of deflection is meaningful) versus testing Power(A)=Power(B) (unsigned energy, appropriate when
the sign of source activation is ambiguous or irrelevant).

The sign question is not cosmetic. In scalp EEG, the polarity of a peak depends on the physical
orientation of the underlying cortical dipole relative to the electrode. For interictal spikes or
evoked responses, the morphology is consistent within a subject. But across subjects, cortical
folding means the same anatomical region may produce opposite polarities. The choice between the
two hypotheses must be made before analysis begins because it determines whether to rectify data
at the subject level, how to structure the group statistic, and which degrees of freedom apply.

[EXPERT NOTE: For SEEG bipolar recordings, the polarity question has an additional dimension.
Bipolar derivations (contact N minus contact N-1) produce a signal whose sign reflects the
spatial gradient of the field between two contacts. If the epileptogenic focus lies between
contacts of one bipolar pair in one patient and spans contacts differently in another patient,
direct averaging of SEEG source estimates across patients introduces systematic sign conflicts.
The A=B versus Power(A)=Power(B) choice therefore has direct implications for multi-patient
SEEG studies.]

**Common mistakes:**
Researchers frequently default to the A=B test without recognizing that for unconstrained source
models the sign of each source estimate is arbitrary. Using A=B on unconstrained sources without
rectification produces systematic cancellation that reduces sensitivity.

Conversely, applying the Power test when sign differences between conditions carry
physiological meaning (e.g., a negative deflection at frontal EEG electrodes during cognitive
inhibition versus a positive deflection during preparation) discards the direction information
and reduces the test to a magnitude comparison.

**Epilepsy connection:**
In patient-versus-control evoked response studies, the group design is always between-subjects.
Choosing between-subjects statistics when you in fact have a within-subject paradigm (e.g., a
patient's own seizure onset versus seizure-free epochs) is a common error that inflates variance
and reduces power.

FDR correction is specifically appropriate here because EEG/SEEG source statistics are computed
across thousands of cortical vertices or intracranial contacts simultaneously. Bonferroni
correction is overly conservative given the spatial smoothness of EEG/SEEG fields.

**Parameter tradeoffs:**
FDR q-threshold controls the expected proportion of false discoveries rather than the family-wise
error rate. For exploratory epilepsy network analyses, FDR at q=0.05 is standard. For
confirmatory studies or surgical planning research contexts, more conservative thresholds or
permutation-based control of FWER is preferable.

---

### Step 2: Common Preprocessing Pipeline

**What is actually happening (signal perspective):**
This step enumerates the canonical preprocessing chain for event-related EEG/MEG. Each element
addresses a specific signal contamination problem. Filtering removes out-of-band noise and slow
drifts. Bad channel rejection prevents a single malfunctioning electrode from biasing the common
average reference or artifact correction. Artifact removal (SSP/ICA) separates physiological
noise sources from neural signal. Epoching segments continuous data into trial-aligned windows.

The critical message from a signal processing standpoint is that errors in any early step
propagate multiplicatively through the pipeline. A poorly set bandpass filter that attenuates
slow cortical potentials will reduce the sensitivity of all downstream event-related potential
analyses. Undetected bad segments included in epochs will inflate variance, and because the
variance estimate is in the denominator of any t-test, inflated variance reduces statistical
power uniformly across all sensors and time points.

**Common mistakes:**
Skipping the PSD (power spectral density) quality check before and after filtering is one of the
most common errors. The PSD reveals whether the 1/f background slope is normal, whether strong
powerline noise is present, whether HFO-band content is present above the filter cutoff, and
whether any channels show anomalously elevated noise. For epilepsy data, the PSD is also the
first-pass screen for electrode rejection in SEEG recordings where some contacts may be
impedance-mismatched, short-circuited, or positioned outside brain tissue.

[EXPERT NOTE: For SEEG recordings, the preprocessing pipeline requires additional steps not
discussed in this tutorial. The bipolar re-referencing step (computing adjacent-contact
differences) should occur early in the pipeline, before artifact correction, because artifacts
in SEEG are highly contact-specific and the common-mode rejection property of bipolar
derivations simultaneously attenuates many broadband artifacts. White matter contacts (verified
from post-implantation MRI or CT) should be identified and excluded from analyses of cortical
activity. This is a SEEG-specific preprocessing decision with no EEG analog.]

**Epilepsy connection:**
Trial count equity across subjects in group analyses matters more in epilepsy research than in
standard cognitive paradigms. Epilepsy patients undergoing presurgical evaluation often have
variable numbers of artifact-free trials due to frequent interictal discharges contaminating
inter-stimulus intervals. A patient with 30% of their epochs contaminated by interictal spikes
contributes far fewer clean trials than a healthy control. Including such a subject with
substantially fewer trials inflates variance at the second level and can introduce systematic
asymmetry if patient and control trial counts differ systematically.

**Parameter tradeoffs:**
The Brainstorm recommendation to include all good trials for single-subject analyses and similar
trial counts across subjects for group analyses reflects a variance-bias tradeoff. Excluding
borderline trials reduces data quantity but improves signal quality. The optimal threshold
depends on the signal-to-noise ratio of the evoked response: for large auditory evoked potentials,
trial exclusion criteria can be lenient; for small gamma responses or high-frequency oscillations,
strict artifact rejection is essential.

---

### Step 3: EEG Recordings — Averaging and Statistics

**What is actually happening (signal perspective):**
The permission to average EEG data across subjects at sensor level rests on a specific anatomical
assumption: that the 10-20 international electrode placement system guarantees each electrode
samples approximately the same cortical territory across subjects. This assumption holds
reasonably well for standard 10-20 systems (19-64 channels) but weakens for high-density arrays
(128-256 channels) where electrode positions between the standard 10-20 landmarks become
increasingly subject-specific.

The prohibition on using absolute value for sensor-level averaging is fundamental. EEG sensor
signals are zero-mean over time (after high-pass filtering removes DC). Averaging signed signals
across trials cancels random noise while preserving the evoked response — this is the signal
improvement by sqrt(N) law. Taking the absolute value before averaging converts the distribution
from signed-Gaussian to half-Gaussian, destroys the zero-mean property, and introduces a
positive bias that grows with noise level, making the "averaged" signal reflect noise amplitude
rather than evoked response amplitude.

**Common mistakes:**
Applying MEG workflow restrictions to EEG is frequent in labs that process both modalities.
MEG's sensor-geometry problem does not apply to EEG because scalp electrodes move with the
head. A Cz electrode is always at the vertex regardless of head position relative to the
recording device. This fundamental distinction justifies the different averaging rules.

**SEEG-specific notes:**
SEEG recordings cannot be averaged across subjects at the electrode-contact level for the same
reason MEG cannot: different patients have different implantation trajectories, different contact
positions relative to anatomy, and different numbers of electrodes. Cross-patient SEEG comparison
requires projection to a common anatomical reference (MNI space) via source reconstruction or
through region-of-interest assignments based on anatomical labeling. Direct contact-level
averaging across SEEG patients is not valid and should not be attempted.

**Epilepsy connection:**
The cross-site multicenter comparison advantage of standardized EEG electrode positions is
directly relevant to large-scale epilepsy consortium studies (e.g., multi-site EEG biomarker
discovery in drug-resistant epilepsy). However, clinical EEG in epilepsy often uses non-standard
montages, additional temporal or occipital electrodes for seizure classification, or reduced
channel sets due to patient tolerance. These departures from the standard 10-20 system must be
documented and may limit the validity of cross-site sensor-level comparisons.

[CITATION NEEDED: Published validation of cross-site EEG sensor-level averaging reliability for
epileptiform spike topography studies.]

**Parameter tradeoffs:**
For the group within-subject paired t-test, the number of subjects (not trials) determines the
degrees of freedom. In a typical epilepsy study with 15-20 patients, the paired t-test has 14-19
degrees of freedom, which is adequate for detecting medium-to-large effects but may be
underpowered for subtle evoked response differences.

---

### Step 4: MEG Recordings — Averaging and Statistics

**What is actually happening (signal perspective):**
MEG sensors are fixed to a rigid helmet that does not move with the subject's head. Each session,
the subject's head occupies a different position within the sensor array due to natural
positioning variability. This means that the same MEG sensor samples a different region of the
brain across sessions and across subjects.

The magnitude of this effect is quantifiable. A 5 mm shift in head position changes the
sensor-to-source distance non-uniformly across the array, and since MEG field amplitude falls
with the cube of distance for a dipolar source, even small head movements produce substantial
sensitivity changes. Cross-session averaging without head position correction is mathematically
equivalent to averaging signals from different brain regions, which reduces the evoked response
amplitude and increases variance.

[EXPERT NOTE: MaxFilter (Elekta/Neuromag) addresses this by applying Signal Space Separation to
project data from one session's sensor space into a "virtual" sensor space corresponding to a
reference head position. This makes cross-run within-subject averaging defensible. However,
MaxFilter is a proprietary algorithm and its application introduces its own artifacts,
particularly for signals of intracranial origin (deep sources, subcortical activity) that are
poorly represented in the external signal space expansion.]

**SEEG-specific notes:**
This step is not directly relevant to SEEG recordings. SEEG electrodes are implanted intracranially
and do not change position relative to brain tissue between recording sessions (assuming the
electrodes have not shifted mechanically). SEEG therefore does not have the head-position problem
that makes MEG cross-session averaging problematic. However, SEEG recordings across patients
face an entirely different comparability problem — electrode placement geometry is
patient-specific by design.

**Epilepsy connection:**
MEG epilepsy studies frequently pool data from multiple sessions for a single patient (e.g.,
multiple 15-30 minute recordings to capture enough interictal spikes). The tutorial's warning
about cross-run averaging applies directly: if head position is not tracked and corrected between
sessions, the averaged spike topography will be artificially blurred, degrading source
localization accuracy.

[RESEARCH AND EDUCATION ONLY. MEG spike source localization for presurgical evaluation is an
investigational modality and results must be interpreted by a qualified clinical neurophysiology
team.]

---

### Step 5: Constrained Cortical Sources — Single Subject Average

**What is actually happening (signal perspective):**
Z-score normalization here serves a dual purpose. First, it removes the absolute amplitude
scaling that varies across subjects due to cortical thickness, skull thickness, scalp impedance,
and electrode/sensor placement. Second, it expresses source activity as a standardized deviation
from baseline, making the unit of measurement directly interpretable across subjects (number of
baseline standard deviations).

The normalization formula Z(t) = (x(t) - mean_baseline) / std_baseline is simple but its
application to filtered data requires care. A low-pass filter introduces temporal autocorrelation
into the signal. Autocorrelation means adjacent time points are not independent, which violates
the i.i.d. assumption of variance estimation. When std_baseline is estimated from an
autocorrelated signal, it is systematically underestimated (the filter smooths fluctuations,
making the baseline appear more stable than it is). Dividing by an underestimated standard
deviation inflates Z-scores, creating the false impression of highly significant responses.

The 200-timepoint threshold for baseline length is a practical heuristic. With a 600 Hz sampling
rate, 200 timepoints corresponds to ~333 ms of baseline. At 1000 Hz (more appropriate for HFO
analysis), 200 timepoints is only 200 ms. The required baseline length to achieve stable variance
estimation after low-pass filtering scales inversely with the filter cutoff frequency: a lower
cutoff produces longer autocorrelation, requiring a longer baseline to average out.

**Common mistakes:**
Rectifying (applying absolute value to) single-subject source maps before group averaging is
listed as a mistake and the reason is important. The Z-scored single-subject map retains sign
information that reflects the direction of activation relative to baseline. Within a single
subject, this sign is interpretable: a positive Z-score at a given vertex means the source
increased above baseline. Rectifying before group averaging collapses this information.
The tutorial correctly reserves rectification for the group averaging step (Step 6).

**SEEG-specific notes:**
SEEG source reconstruction (when performed) requires patient-specific forward models based on
the implantation coordinates. Single-subject source averaging in SEEG therefore mirrors the
constrained source workflow described here, but the anatomical reference is patient-specific
and the forward model uses the intracranial electrode positions rather than scalp electrode
positions. Z-score normalization relative to a pre-event baseline is equally valid and important
for SEEG source estimates.

**Epilepsy connection:**
Single-subject evoked source maps are a key output for non-invasive epilepsy presurgical
evaluation using EEG or MEG. The Z-score normalization step is essential for interpreting the
relative magnitude of responses across different brain regions within a patient — a prerequisite
for identifying which regions show anomalously strong or weak responses to stimulation protocols
used in functional mapping.

[RESEARCH AND EDUCATION ONLY. Source localization outputs from EEG/MEG must be integrated with
clinical evidence and interpreted by a qualified epilepsy team before use in surgical planning.]

**Parameter tradeoffs:**
Weighted cross-run averaging (weighting each run by its trial count) is appropriate here because
within a single subject, the goal is to estimate the true evoked response as accurately as
possible. More trials mean a more reliable estimate, so they should contribute more to the
average. This contrasts with the group level (Step 6) where equal weighting across subjects is
required to avoid one subject dominating the group map.

---

### Step 6: Constrained Cortical Sources — Group Analysis

**What is actually happening (signal perspective):**
The requirement to rectify (apply absolute value) before group averaging addresses a fundamental
problem in cortical source modeling. The orientation of a cortical dipole relative to the scalp
EEG or MEG sensors depends on the local cortical geometry — specifically, whether the active
patch is on the crown of a gyrus (pointing outward toward the scalp) or in the wall of a sulcus
(pointing tangentially). Two subjects with the same region activated at the same time may produce
opposite-sign source estimates if their sulcal geometry differs. Averaging these without
rectification produces partial cancellation, systematically underestimating group-level activity.

Equal weighting across subjects in the group average is not simply a methodological convention —
it is a statement about the scientific question. Group analysis asks: what is the typical response
in this population? Each subject represents one sample of the population, and all samples should
contribute equally to the estimate. Weighting by trial count would allow a subject with many
trials (potentially a control or a patient with lower seizure burden) to dominate the group
estimate, biasing the population inference.

**Common mistakes:**
The most dangerous mistake here is not rectifying before group averaging. The consequence is
systematic signal loss — the group average appears weaker than any individual subject's map,
which is counterintuitive and leads researchers to falsely conclude that the effect is
absent or marginal at the group level.

A secondary mistake is applying weighted averaging at the group level (using trial counts as
weights). This is appropriate within-subject (Step 5) but not between-subjects (this step).

**SEEG-specific notes:**
For multi-patient SEEG studies where source reconstruction has been performed, the same
rectification principle applies. Additionally, projection to a common anatomical template (MNI
space) is even more critical for SEEG than for scalp EEG, because SEEG implantation geometry
varies dramatically across patients. The projection step requires high-quality post-implantation
imaging and accurate electrode localization — typically combining post-operative CT with
pre-operative MRI.

**Epilepsy connection:**
Group cortical source maps in epilepsy research are used to characterize the network of regions
showing abnormal evoked responses in patient versus control populations. Rectification before
group averaging is essential for this application, but researchers should be aware that
rectification prevents detection of cases where the patient group shows a positive response
while the control group shows a negative response (or vice versa) at the same location.
A region showing opposite-sign activation in the two groups would appear as a strong response
in both groups' individual maps but would be falsely attenuated in a group A-minus-B contrast
if the comparison is done on rectified maps. This is a known limitation for analyses where the
direction of the group difference carries physiological meaning.

---

### Step 7: Constrained Cortical Sources — Statistics

**What is actually happening (signal perspective):**
The three statistical tests described (t-test, Chi2, F-test) correspond to three different
experimental structures that produce different input data arrangements to the statistical model.

For single-subject analysis, the inputs are source maps computed per individual trial. The
two-sample independent t-test compares the distribution of trial-level source amplitudes under
condition A versus condition B at each vertex. This test is valid only if the number of trials
per condition is large enough to support the parametric assumptions — typically at least 20-30
trials per condition for well-behaved distributions.

The Chi2 test for group within-subject analysis pools the squared differences across subjects.
The critical expert observation is that this test is extremely sensitive because it sums
contributions from all subjects at each vertex. Even a small consistent trend across subjects
produces a significant Chi2 value. The tutorial's warning about false positives is well-founded:
with 20 subjects and thousands of source vertices, applying the Chi2 test without adequate
multiple comparisons correction will produce significant results across most of the cortex even
under the null hypothesis.

**Common mistakes:**
Using the Chi2 test naively without acknowledging its sensitivity. The solution is rigorous
FDR or permutation-based correction. Non-parametric permutation testing (shuffling condition
labels within subjects and recomputing the Chi2 statistic) provides the most reliable threshold
for this test.

**SEEG-specific notes:**
When source statistics are computed on SEEG-derived source estimates projected to MNI space,
the statistical framework described here applies in principle. However, SEEG source
reconstruction has much lower spatial coverage than scalp EEG (only the implanted regions
are sampled), so the multiple comparisons burden is lower. With SEEG, the relevant comparison
is often between specific anatomical regions defined a priori by the implantation plan, which
further reduces the multiple comparisons problem.

**Epilepsy connection:**
Source-level group statistics comparing epilepsy patients and controls require careful attention
to the between-subjects F-test assumptions: equal variance of source power across subjects
within each group. Epilepsy patients as a group often have higher amplitude interictal
discharges contaminating the baseline epoch, which inflates baseline variance. If the
pre-stimulus baseline epoch is not strictly clean (free of interictal activity), the Z-score
normalization (Step 5) is compromised and the F-test comparing patient and control power will
be systematically biased.

[RESEARCH AND EDUCATION ONLY. Statistical maps comparing epilepsy patients and controls are
research tools and do not constitute clinical diagnostic outputs.]

---

### Step 8: Unconstrained Cortical Sources

**What is actually happening (signal perspective):**
Unconstrained source models estimate three orthogonal dipole components (x, y, z) at each
cortical grid point rather than a single component aligned with the cortical normal direction.
This flexibility comes at a cost: the three components have no individual interpretability
(they are an arbitrary decomposition of the true dipole vector), and their signs are even
more ambiguous than constrained source signs. Taking the vector norm sqrt(Ax^2+Ay^2+Az^2)
collapses the three-component representation into a single non-negative scalar that represents
the total source power regardless of orientation.

The tripling of the Chi2 degrees of freedom from Nsubj to 3*Nsubj is not arbitrary — it follows
from the chi-squared distribution's additive property. If each subject contributes one
independent squared observation to the sum under constrained models (one orientation per grid
point), they contribute three independent squared observations under unconstrained models (three
orientations). The resulting Chi2(3*Nsubj) distribution has different tail probabilities, and
using the wrong degrees of freedom produces systematically incorrect p-values.

[EXPERT NOTE: Unconstrained source models are commonly used in Brainstorm when individual MRI
anatomy is unavailable and a template head model is used instead. For epilepsy research on
patients with focal cortical dysplasia, post-surgical cavities, or other anatomical
abnormalities, the cortical normal direction is not reliably defined, making unconstrained
models more appropriate than constrained models. This is a meaningful clinical-research
intersection where unconstrained models offer an advantage.]

**Common mistakes:**
Using Nsubj instead of 3*Nsubj as the degrees of freedom for the Chi2 test is the canonical
error for unconstrained sources. This mistake produces p-values that are dramatically too small
(the statistic appears far more significant than it truly is) because the correct distribution
has a much larger mean and variance than Chi2(Nsubj). It is easy to make this error because
the Brainstorm interface may not make the constraint status of source maps visually obvious.
Always verify whether source maps are constrained or unconstrained before selecting the
statistical test parameters.

**Epilepsy connection:**
Unconstrained sources are particularly relevant for pediatric epilepsy studies where template
anatomy is used due to the difficulty of obtaining high-quality individual MRI in young children.
In this context, the flatten operation and the adjusted degrees of freedom are not optional —
they are required for valid statistical inference.

---

### Step 9: Regions of Interest (Scouts) — Statistics

**What is actually happening (signal perspective):**
Scout analysis reduces a full cortical source map to a small number of regional time series by
averaging source amplitudes within a defined anatomical region. The signal processing challenge
is that the sources within a scout region may have opposing orientations (some pointing toward
the scalp, others pointing tangentially), so naive averaging across the scout region produces
partial cancellation.

Brainstorm's polarity correction algorithm adjusts the sign of individual source time series
within the scout before averaging to minimize cancellation. PCA (principal component analysis)
across all epochs and conditions for a given subject is an alternative approach: the first PCA
component represents the dominant temporal pattern within the scout across all data, and its
sign is determined by the data geometry rather than by an arbitrary per-file decision. Using PCA
ensures that the same component is consistently identified across all conditions and epochs for
a given subject.

**Common mistakes:**
Computing scout time series separately for condition A and condition B and then contrasting the
resulting time series introduces a sign inconsistency risk: Brainstorm's polarity correction may
choose different sign conventions for the two conditions, causing apparent differences between
conditions that are entirely artifactual. The correct order is to perform the within-subject
contrast at the source map level first, then extract the scout time series from the contrast map.

**SEEG-specific notes:**
SEEG bipolar contacts already implement a form of spatial ROI analysis: each bipolar pair
samples the tissue between two adjacent contacts (~3-5 mm spacing). In this sense, each SEEG
bipolar channel is a natural "scout" of its own. Cross-patient SEEG scout analysis would require
mapping each patient's bipolar contacts to a common anatomical atlas (e.g., the Destrieux or
AAL atlas) and then comparing signal properties across patients within matched anatomical regions.
The sign ambiguity problem is less severe for SEEG bipolar recordings because the polarity of
a bipolar signal reflects the direction of the local field gradient between contacts, which is
more anatomically constrained than a distributed cortical source estimate.

**Epilepsy connection:**
Scout analysis is directly relevant to hypothesis-driven epilepsy network studies where the
researcher has a priori anatomical hypotheses about which regions should show abnormal responses
(e.g., primary somatosensory cortex in Rolandic epilepsy, or mesial temporal structures in
temporal lobe epilepsy). The sign ambiguity handling requirements described here apply fully
to these analyses. Failing to apply the correct averaging strategy produces scout time series
that systematically underestimate regional activity, leading to false-negative conclusions about
network involvement.

---

### Step 10: Time-Frequency Maps — Averaging and Statistics

**What is actually happening (signal perspective):**
Time-frequency (TF) analysis decomposes the signal into the complex spectrogram (time-frequency
representation with both amplitude and phase at each time-frequency point). The magnitude of the
complex spectrogram — sqrt(power) — is always non-negative, which has profound consequences for
the averaging and statistics workflow.

Because TF magnitude has no sign ambiguity, all the complications around rectification,
unconstrained source flattening, and sign-consistent scout averaging do not apply. Condition A
averages and condition B averages can be directly subtracted and the sign of the difference is
interpretable: a positive A-minus-B TF difference at a given frequency and time means condition
A produced more oscillatory power than condition B, unambiguously.

Using magnitude (sqrt(power)) rather than raw power before t-testing has a distributional
rationale. Squared magnitudes (power values) follow a chi-squared distribution, which is skewed.
Taking the square root brings the distribution closer to Gaussian, which better satisfies the
parametric assumptions of the t-test. For TF analyses with many trials and moderate signal-to-noise
ratios, this distinction is minor, but for analyses with few trials (common in epilepsy ictal
studies), the distributional shape matters more.

**Common mistakes:**
Applying rectification to TF data is unnecessary and distorts the analysis by treating already-
positive values as if they could be negative. More importantly, researchers sometimes compute
TF power (not magnitude) and then apply t-tests directly on power values without checking the
distributional assumptions. Power values are chi-squared distributed, and parametric t-tests on
chi-squared data can produce inflated false positive rates.

**SEEG-specific notes:**
Time-frequency analysis is particularly powerful for SEEG data because intracranial recordings
have high signal-to-noise ratios that allow reliable estimation of high-frequency oscillations
(HFOs: ripples 80-250 Hz, fast ripples 250-500 Hz) without the muscle artifact contamination
that plagues scalp EEG. The time-frequency workflow described here applies directly to SEEG HFO
analysis, with the critical requirements that: (1) the sampling rate must be at least 1000 Hz
(preferably 2000-4000 Hz) to capture fast ripples without aliasing; (2) no aggressive low-pass
filter should be applied before HFO analysis; and (3) TF magnitude normalization should use a
pre-ictal or inter-ictal baseline period that is verified to be free of pathological activity.

[RESEARCH AND EDUCATION ONLY. HFO analysis from SEEG recordings as a biomarker of epileptogenic
tissue is investigational. HFO detection for surgical planning must be performed and interpreted
by a qualified clinical neurophysiology team. HFO methodology has not been validated to the
standard required for standalone clinical decision-making.]

**Epilepsy connection:**
Event-related desynchronization (ERD) of the mu and beta rhythms (8-30 Hz) and event-related
synchronization (ERS) of gamma rhythms (30-90 Hz) are well-established markers of cortical
activation in normal evoked paradigms. In epilepsy, pathological versions of these processes
have been described: ictal gamma oscillations at seizure onset, pre-ictal beta desynchronization,
and post-ictal slow wave synchronization. The time-frequency workflow described in this tutorial
provides the methodological foundation for analyzing these phenomena at the group level in
epilepsy research datasets.

The ERD/ERS normalization formula — expressing TF amplitude as a percentage change relative to
a pre-event baseline — is equivalent to a percent signal change metric and makes individual
and group comparisons interpretable in relative terms, partially compensating for the
between-patient variability in absolute TF power that is characteristic of SEEG datasets.

---

## Key Signal Processing Concepts Introduced

**Workflow-level research design** — The tutorial introduces the concept that an analysis
workflow is not a sequence of software operations but a logical structure determined by the
experimental design. Each design element (within vs. between subjects, sensor vs. source level,
constrained vs. unconstrained) implies specific mathematical operations and statistical models
that cannot be interchanged without invalidating the inference. This is a methodological
meta-concept that applies across all EEG/SEEG analysis platforms, not just Brainstorm.

**Sign ambiguity in cortical source models** — Reconstructed cortical source amplitudes carry a
sign that reflects the local dipole orientation relative to the sensor array. This sign is
reproducible within a single subject across runs but may differ between subjects due to cortical
folding geometry. Techniques to address this include: rectification (absolute value) before
group averaging, PCA-based sign stabilization within scouts, and using unconstrained source
models with the vector norm (flatten operation) to eliminate orientation-dependent sign variability.

**Two-level statistical modeling** — Event-related EEG/MEG group analysis naturally decomposes
into first-level (within-subject, across trials) and second-level (across subjects) computations.
This hierarchy isolates the sources of variance: trial-to-trial noise is addressed at the first
level, and subject-to-subject variability at the second level. Properly specifying this hierarchy
determines the correct test statistic and its degrees of freedom.

**Sensor geometry and spatial validity of averaging** — EEG electrodes move with the head and
occupy anatomically defined positions (10-20 system), making cross-subject sensor averaging
valid. MEG sensors are fixed in device space and sample different brain regions depending on
head position, making cross-subject sensor averaging physiologically invalid. This distinction
has no analog in SEEG, where each patient's electrode array is unique and cross-patient
comparison requires anatomical normalization.

**Z-score baseline normalization** — Normalization of source amplitudes relative to a
pre-stimulus baseline using mean and standard deviation of the baseline period. Removes
inter-subject amplitude variability arising from anatomical and acquisition factors. Requires
a baseline of sufficient length (approximately 200+ timepoints) and should not be applied
after filtering that strongly reduces temporal independence of the baseline samples.

**Chi2 test sensitivity and degrees of freedom** — The Chi2 test for group within-subject
source analysis is highly sensitive because it accumulates squared differences from all subjects.
Its degrees of freedom depend on the source model: Nsubj for constrained sources (one value per
subject per grid point) and 3*Nsubj for unconstrained sources (three orientation components per
subject per grid point). Confusing these degrees of freedom produces incorrect p-values.

**ERD/ERS normalization** — Event-related desynchronization/synchronization normalization
expresses time-frequency power as a percentage change relative to a pre-event baseline, making
TF maps interpretable across subjects and recording sessions with different absolute power levels.

---

## Pitfalls Specific to Epilepsy Datasets

- Interictal spikes contaminating the pre-stimulus baseline epoch are the most insidious source
  of bias in epilepsy evoked response studies. A baseline containing even one spike produces an
  inflated baseline mean and variance, which corrupts Z-score normalization. Every baseline epoch
  must be individually inspected for epileptiform activity before use.

- Trial count imbalance between epilepsy patients and controls due to interictal contamination
  of inter-stimulus intervals can introduce systematic variance asymmetry at the second-level
  statistical test. Document and report trial counts per subject per condition.

- The absence of resting-state and spontaneous activity workflows from this tutorial is a major
  gap for SEEG epilepsy research. Interictal and ictal activity analysis pipelines differ
  fundamentally from event-related pipelines: they are not epoched around external stimuli,
  seizures have variable durations, and the relevant statistical question is about spatial
  propagation patterns rather than evoked amplitude differences.

- Chi2 tests for group within-subject source analysis will almost always be significant across
  the entire brain if applied without correction when comparing seizure versus seizure-free
  epochs in epilepsy patients with widespread network involvement. FDR or permutation-based
  correction is essential, and results must be interpreted in the context of the spatial extent
  of the significant region, not just the threshold.

- SEEG contacts in white matter or outside the brain (verified from post-operative imaging) must
  be excluded before any source analysis. Including non-neural contacts introduces spatially
  correlated structured noise that biases source reconstructions.

- For time-frequency HFO analysis on SEEG data, the normalization baseline must be verified free
  of pathological HFOs. Using an interictal period that inadvertently contains ripples as the
  normalization baseline underestimates the Z-scored magnitude of true HFOs elsewhere.
  [RESEARCH AND EDUCATION ONLY — HFO analysis is investigational.]

- Cross-medication state comparisons in drug-resistant epilepsy studies (comparing EEG/SEEG
  during different antiseizure medication regimens) introduce a pharmacological confound at
  every step of the pipeline. Antiseizure medications alter the background EEG power spectrum,
  which affects the baseline for Z-score normalization and the baseline for ERD/ERS normalization.
  This is a critical confound that the Brainstorm workflow framework does not address and must
  be handled at the study design level. [RESEARCH AND EDUCATION ONLY.]

- When using group analyses to compare epilepsy patients versus controls for surgical outcome
  research, the between-subjects F-test assumptions of equal group variance should be explicitly
  tested. Patient groups commonly show higher inter-subject variability in source power due to
  heterogeneous seizure pathologies. [RESEARCH AND EDUCATION ONLY. Surgical outcome research
  must be conducted and interpreted by qualified medical teams.]

---

## Expert Notes on Brainstorm Implementation

The two menu paths confirmed by the tutorial — `Process > Pre-process > Absolute value` and
`Process > Sources > Unconstrained to flat map` — correspond to the rectification and flatten
operations described above. These are key workflow decision points where the wrong operation
choice has cascading effects on all subsequent statistics.

[UNCERTAIN: Whether the Brainstorm `Process > Sources > Unconstrained to flat map` operation
automatically adjusts the degrees of freedom for subsequent Chi2 and F-tests, or whether the
user must manually specify 3*Nsubj in the statistics dialog. Users should verify this behavior
in the current Brainstorm release before applying unconstrained source statistics.]

The Brainstorm pipeline editor (Tutorial 9) can be used to automate and document the full
workflow described in this tutorial. For reproducibility in epilepsy research, all pipeline
parameters — filter settings, artifact correction parameters, epoch windows, baseline periods,
and statistical test selections — should be recorded using Brainstorm's pipeline export
functionality or its scripting interface (Tutorial 28). This is essential for multi-site studies
and for replication of published findings.

[EXPERT NOTE: The tutorial notes that resting-state and steady-state pipelines are not yet
covered. For epilepsy research involving resting-state EEG functional connectivity analysis
(coherence, phase-amplitude coupling, graph-theoretic metrics), researchers should consult
the Brainstorm connectivity tutorial series and peer-reviewed methodological literature
separately. The workflow principles in Tutorial 27 — particularly the sign ambiguity handling
and the two-level statistical model — extend to connectivity analyses but require additional
considerations for the frequency-domain connectivity metrics used in resting-state studies.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All claims about surgery outcomes, drug resistance, or HFO clinical validity are research-
context only and must not be used for clinical decision-making without evaluation by a
qualified epilepsy medical team.
