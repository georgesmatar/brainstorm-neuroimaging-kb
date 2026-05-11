---
agent: eeg-seeg-expert
source_tutorial: statistics
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 26 — Statistics

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All references to epileptogenic zone localization, HFO biomarkers, and surgical planning
throughout this document are strictly in the context of research methodology.

---

## Signal Processing Context

EEG and SEEG data present some of the most statistically challenging scenarios in all of
biomedical signal processing. The core difficulty is that the data are simultaneously
high-dimensional (many sensors or contacts, many time points, many frequency bins), temporally
and spatially correlated, and often non-normally distributed — especially after any
amplitude-squaring or rectification operation. Tutorial 26 directly addresses the question
every EEG/SEEG analyst must answer before reporting a finding: is this difference real, or is
it a chance occurrence amplified by the sheer number of comparisons?

Three compounding problems make EEG/SEEG statistics harder than classical biostatistics:

1. Massive multiple comparisons. A 64-channel EEG recorded at 1000 Hz gives 64,000 sensor-by-
   sample tests per second of analyzed data. Source-reconstructed whole-brain maps can involve
   tens of thousands of vertices times hundreds of time points — millions of simultaneous
   comparisons. This is not a minor nuisance; it is the dominant statistical problem in the
   field.

2. Non-normality of physiological signals. Broadband EEG amplitude at a single time point is
   roughly normally distributed, but the moment you compute power (amplitude squared), or
   take the absolute value of a source map (rectification), or measure HFO rate, the
   distribution shifts dramatically toward positive skew with a long right tail. Parametric
   tests applied here produce p-values that cannot be trusted.

3. Spatial and temporal autocorrelation. Adjacent electrodes are correlated because they share
   volume-conducted sources. Adjacent time points are correlated because the signal has
   temporal continuity. Corrections that assume independence (Bonferroni) are therefore
   overly conservative; corrections that exploit structure (cluster-based) are better matched
   to the data.

This tutorial teaches the complete hierarchy of statistical approaches — from parametric
t-test to FDR to nonparametric permutation to cluster-based correction — and, critically,
specifies which approach is appropriate for which data type. That specificity is what
separates principled EEG/SEEG analysis from exploratory data mining.

---

## Step-by-Step Expert Notes

### Step 1: Assess Data Distribution

**What is actually happening (signal perspective):**
Before choosing a statistical test, the analyst extracts single-trial amplitude values at a
specific sensor and time point, then interrogates whether these values conform to a Gaussian
distribution. The histogram provides a visual impression; the Q-Q plot provides a more
sensitive visualization by plotting empirical quantiles against the theoretical normal
quantiles — deviations from the diagonal line reveal tail behavior. The Shapiro-Wilk test
provides a formal hypothesis test where H0 is "the data are normal" and rejection (p < 0.05)
indicates non-normality.

[EXPERT NOTE: The Shapiro-Wilk test is the most powerful normality test for small to moderate
sample sizes (N < 2000), which corresponds well to typical trial counts in EEG experiments
(20 to 500 trials). For larger N, Shapiro-Wilk is so powerful it rejects normality for
trivial, practically irrelevant deviations. In practice, the Q-Q plot often gives more useful
information than the formal test alone.]

**Common mistakes:**
The most dangerous mistake is skipping this assessment entirely and assuming the data are
normal because "EEG is continuous and smooth." Voltage amplitudes at a single time point
across trials are often approximately normal — but the moment you analyze power, envelopes,
HFO rates, coherence, or absolute source values, the normality assumption fails badly.
Beginners frequently run t-tests on TF power spectrograms without realizing that power
follows a chi-squared distribution, not a Gaussian.

A second common mistake is assessing normality on the averaged data rather than on
single-trial values. Averaging reduces variance and by the Central Limit Theorem will
push averages toward normality regardless of the underlying trial distribution. The test
must be run on the raw trial values that will actually be fed into the statistical test.

**SEEG-specific notes:**
SEEG recordings introduce an additional distributional complication: interictal spikes are
sparse events that occur in the background of approximately normal baseline activity.
The spike amplitude distribution across trials is therefore a mixture distribution —
a narrow Gaussian for baseline periods and a heavy-tailed component from spike amplitudes.
If the analysis epoch includes the spike onset, the trial-wise distribution will typically
fail normality testing, correctly directing the analyst toward permutation tests.

**Epilepsy connection:**
Distributional assessment is especially important in epilepsy datasets because the signal
of interest — the epileptiform discharge — is itself the source of non-normality. HFO power
distributions are right-skewed with outliers driven by the largest-amplitude ripples and
fast ripples. Spike amplitude across trials has positive skew even after artifact rejection.
Source power maps from ictal periods are far from normal. Getting the distributional
assessment right at this step determines whether the entire downstream analysis is valid.

**Parameter tradeoffs:**
Shapiro-Wilk p-value threshold: using p > 0.05 as the "normality passes" criterion is
conventional but not universal. With small N (under 20 trials), the test has low power and
may fail to detect genuine non-normality. With large N (over 200 trials), the test is very
sensitive and may reject normality for minor, practically irrelevant deviations. For epilepsy
datasets where trial counts vary widely across patients, the Q-Q plot should always be
examined alongside the formal test.

---

### Step 2: Parametric t-Test on Recordings

**What is actually happening (signal perspective):**
The Student's t-test computes the ratio of the between-condition difference in means to the
pooled standard error. Brainstorm applies this independently at every sensor and every time
point, producing a t-statistic map (tmap) and a p-value map (pmap) across the full
sensor-by-time space. Each test uses the trial values for condition A and condition B at
that specific sensor-time combination.

The result is a significance landscape: regions where the two conditions diverge more than
expected by chance under the null hypothesis of equal means. This is visualized as a
thresholded topographic map or butterfly plot.

[EXPERT NOTE: The Welch t-test (unequal variances assumed) is more robust than the classical
equal-variance t-test for EEG data, where conditions may genuinely differ in variance —
for instance, ictal vs. interictal recordings or attended vs. unattended stimuli. Brainstorm
uses Welch-Satterthwaite degrees of freedom, which is the correct default for most EEG
experiments.]

**Common mistakes:**
Applying the parametric t-test to rectified source maps or to TF power values is the single
most frequently cited mistake in EEG statistics. It produces p-values that are
systematically too small (anti-conservative), meaning you will report more significant
findings than the data truly support. The tutorial explicitly calls this out for source maps.

A second mistake is running the t-test on data that have already been averaged across trials.
Once you have computed the condition average, you no longer have the trial-to-trial
variability needed for a between-condition comparison. The t-test must receive individual
trial files, not pre-averaged responses.

A third mistake is treating the uncorrected t-test p-map as the final result. The thousands
of sensor-time tests mean that even a completely null dataset will show "significant" pixels
scattered across the map at alpha = 0.05. The p-map from this step is input to correction,
not a final reportable finding.

**Epilepsy connection:**
For evoked response paradigms in epilepsy patients (auditory, visual, somatosensory
evoked potentials for eloquent cortex mapping), the parametric t-test on sensor-level
recordings is entirely appropriate when trial counts are sufficient (typically more than 30
trials per condition) and the sensor data have been verified to be approximately normal.
For comparing ictal versus interictal sensor recordings, the parametric test is usually
inappropriate because the ictal trials are dominated by large-amplitude discharge artifacts
that violate normality — the permutation test (Step 4) is preferred.

**Parameter tradeoffs:**
Two-tailed versus one-tailed: two-tailed is always the conservative and recommended choice
for exploratory analyses. One-tailed tests are justifiable only when there is a strong
a-priori directional hypothesis and should be pre-registered; in practice, one-tailed tests
on EEG data are frequently criticized as post-hoc hypothesis justification.

Independent versus paired t-test: paired tests are appropriate when the two conditions come
from the same trials (e.g., first half vs. second half of a recording session, or the same
subject in two conditions matched by trial order). Paired tests have higher power than
independent tests when the correlation between pairs is positive, which is common in
within-subject EEG designs.

---

### Step 3: Multiple Comparisons Correction

**What is actually happening (signal perspective):**
When the t-test is run simultaneously across all sensors and time points, the probability
that at least one test reaches p < 0.05 by chance is far higher than 5%. For 64 channels
by 500 time points (32,000 simultaneous tests), the expected number of false positives
at alpha = 0.05 is 1,600. This is the multiple comparisons problem, and it is not a
minor statistical pedantry — it is the reason many early neuroimaging findings failed to
replicate.

Bonferroni correction addresses this by requiring each individual test to reach
p < alpha/N_tests. For 32,000 tests and alpha = 0.05, each test must reach p < 0.0000016.
This is extremely conservative because it assumes all tests are independent, which is
false for EEG data where neighboring channels and consecutive time points are correlated.

The Benjamini-Hochberg FDR procedure operates differently: it controls the expected
proportion of significant findings that are false positives (the false discovery rate),
not the probability that any single false positive exists (the familywise error rate).
For the sorted p-values p(1) <= p(2) <= ... <= p(m), the Benjamini-Hochberg procedure
finds the largest index k such that p(k) <= k * alpha / m, and rejects all hypotheses
with p-values up to p(k). This is less conservative than Bonferroni and better matched
to the exploratory nature of sensor-space EEG analysis.

[EXPERT NOTE: FDR at alpha = 0.05 means that among all the time-sensor points you call
significant, you accept that 5% of them are false positives on average. This is the
right operating point for discovery analyses. Bonferroni at alpha = 0.05 means the
probability that even a single false positive exists anywhere in your entire map is 5%.
Bonferroni is appropriate when each individual finding will drive an independent clinical
decision; FDR is appropriate when you are characterizing a landscape of effects.
For epilepsy research, FDR is almost always the correct choice for sensor-space and
source-space maps.]

**Common mistakes:**
Bonferroni is the default in many statistics textbooks because it is simple and familiar,
but it is badly suited to EEG data. The spatial and temporal correlation structure of EEG
means that the effective number of independent tests is far smaller than the nominal number
of channels-times-time-points. Bonferroni treats each test as independent and therefore
overcorrects, potentially missing genuine effects — particularly problematic for
epileptogenic zone localization where you need sensitivity.

A second mistake is applying no correction at all and reporting uncorrected p-maps.
This practice inflates false-positive rates to unacceptable levels and has contributed
significantly to the replication crisis in neuroimaging.

**SEEG-specific notes:**
SEEG analysis presents a more manageable multiple comparisons burden than scalp EEG or
MEG because the number of recording contacts is much smaller (typically 100-200 contacts
across all depth electrodes, versus 64-256 scalp electrodes or 300+ MEG sensors). However,
SEEG analyses often span multiple frequency bands and time windows simultaneously, which
restores the multiple comparisons problem. FDR correction applied separately within each
frequency band is a common and defensible practice.

**Epilepsy connection:**
In epilepsy source-level analyses, the false-positive rate has direct consequences for
surgical planning research: an uncorrected p-map may appear to show widespread epileptic
activity that simply reflects chance fluctuations. FDR correction constrains the expected
proportion of falsely identified zones, making the source maps more credible as research
tools. The tutorial's explicit statement that FDR "is a good choice" should be taken
seriously — it reflects the consensus in the EEG methods community.

RESEARCH AND EDUCATION ONLY. Statistical significance of source maps is not a validated
clinical criterion for determining surgical resection boundaries. Such decisions require
comprehensive clinical workup by qualified medical teams.

**Parameter tradeoffs:**
The choice of alpha for FDR involves a power-specificity tradeoff. Alpha = 0.05 FDR is
the conventional starting point. More stringent alpha = 0.01 FDR reduces false discoveries
at the cost of missing real effects. For replication studies or confirmatory analyses of
specific a-priori hypotheses, the more stringent threshold is appropriate. For exploratory
mapping of neural activity patterns, alpha = 0.05 FDR with clear reporting of the
correction method is the standard.

---

### Step 4: Nonparametric Permutation Test

**What is actually happening (signal perspective):**
The permutation test constructs an empirical null distribution by exploiting the
exchangeability assumption: if there is truly no difference between conditions A and B,
then randomly relabeling which trials belong to which condition should produce test
statistics with the same distribution as the original labeling. By performing this
relabeling thousands of times and computing the test statistic each time, the analyst
builds a reference distribution that makes no parametric assumptions about the underlying
data.

The p-value for each sensor-time point is then the proportion of permuted statistics
(across all permutations) that exceed the observed statistic. This is a genuinely
distribution-free inference: valid regardless of whether the data are Gaussian, skewed,
bimodal, or follow any other distribution — as long as the exchangeability assumption holds.

[EXPERT NOTE: Exchangeability is violated in several common EEG scenarios: (1) when trials
are not independent, such as in continuous recordings where consecutive trials carry
serial autocorrelation; (2) when condition assignment is confounded with time (e.g.,
all condition A trials in the first half of the session, all condition B in the second
half, which is common in EEG experiments that block conditions); (3) when the data contain
trends or non-stationarities. In these cases, naively permuting condition labels does not
yield valid inference even with permutation tests. Stratified permutation within blocks
or phase-scrambling of the data are alternatives when simple label permutation is invalid.]

**Common mistakes:**
Too few permutations produce unstable p-value estimates. The minimum number of permutations
for a reliable p-value of 0.05 is approximately 1000; for p-values of 0.01, at least 5000
permutations are needed; for p-values of 0.001, at least 10,000. Computational constraints
sometimes force analysts to use fewer permutations, which should be explicitly acknowledged
as a limitation.

Running the permutation test on pre-averaged data destroys the trial-by-trial variability
that makes the permutation valid. The test must receive single-trial data.

A subtle mistake specific to EEG: some analysts permute entire epochs but then compute a
statistic on the average within each permuted set. This is valid but note that it tests
whether the condition means differ, not whether the distributions differ. For epilepsy
data where the concern is about spike occurrence rate rather than mean amplitude, testing
the median or the proportion of spikes exceeding a threshold may be more appropriate.

**SEEG-specific notes:**
Permutation tests for SEEG data benefit from the smaller channel count, but SEEG analyses
often involve high-frequency bands (ripple, fast ripple) where the permutation test is
the only defensible approach because HFO power distributions are extremely non-normal.
For HFO rate comparison across conditions, the permutation test is applied to event counts
per epoch, which follow Poisson-like distributions — again non-normal and requiring
permutation rather than parametric approaches.

**Epilepsy connection:**
Interictal spike amplitude across epochs is the canonical example of non-normal data in
epilepsy EEG analysis. Spikes are rare events (relative to the continuous background) with
large amplitudes; the trial-wise amplitude distribution is right-skewed with a heavy tail.
The permutation test handles this correctly because it makes no distributional assumptions.
For comparing spike rate or spike amplitude between medication conditions, between pre- and
post-intervention recordings, or between ipsilateral and contralateral hemispheres in
SEEG, the permutation test is the methodologically correct choice.

RESEARCH AND EDUCATION ONLY. Spike rate and amplitude comparisons between conditions
must be interpreted in a research context only. Clinical medication adjustments and
surgical decisions require qualified medical teams.

**Parameter tradeoffs:**
Number of permutations: 1000 permutations is a practical minimum for significance at
alpha = 0.05; 5000-10,000 gives stable results across the whole p-value range. Computation
time scales linearly with permutation count and with number of sensors-times-time-points.
For whole-brain source maps with 15,000 vertices and 500 time points, even 1000
permutations can require substantial computation. Monte Carlo sampling (random subset of
all possible permutations) is the standard solution; exhaustive enumeration of all
permutations is only feasible for very small N.

---

### Step 5: Cluster-Based Correction (FieldTrip)

**What is actually happening (signal perspective):**
Cluster-based correction is the most sophisticated approach in the tutorial and the one
most specifically designed for EEG/MEG data. The algorithm has two nested levels.

At the first level, an uncorrected t-test is run at every sensor and time point. All
sensor-time combinations that exceed a threshold (typically the t-value corresponding to
p < 0.05 uncorrected) are identified. Neighboring suprathreshold points (neighboring in
sensor space using a predefined adjacency structure, and in time using contiguity) are
grouped into clusters. The cluster statistic is the sum of t-values within the cluster.

At the second level, the condition labels are permuted and the entire first-level procedure
is repeated for each permutation, each time retaining only the maximum cluster statistic
across all clusters. This builds a null distribution of maximum cluster statistics. The
p-value for each observed cluster is then the proportion of permuted maximum cluster
statistics that exceed the observed cluster statistic.

This approach simultaneously controls the multiple comparisons problem and exploits the
known spatial and temporal autocorrelation structure of EEG data. Clusters that span many
channels and many time points are much less likely to arise by chance than single-point
exceedances, so the correction is less aggressive than Bonferroni while remaining
statistically valid.

The critical limitation — stated explicitly in the tutorial source — is that cluster-based
inference is at the level of the cluster, not the individual point. You can report that
a significant cluster exists, but you cannot point to a specific channel at a specific
time and say "this specific point is significant." This is called the spatial inference
problem and is a genuine limitation for clinical research applications where localization
matters.

[EXPERT NOTE: The Maris & Oostendveld (2007) paper, referenced in the tutorial source,
is the foundational citation for cluster-based permutation testing in EEG/MEG. This paper
should be cited in any publication using this method. The paper demonstrates both the
validity of the approach and clearly articulates the inference level limitation described
above. Citation: Maris, E., & Oostenveld, R. (2007). Nonparametric statistical testing
of EEG- and MEG-data. Journal of Neuroscience Methods, 164(1), 177-190.]

**Common mistakes:**
The most consequential mistake is interpreting the location of the cluster as the location
of the effect. Cluster-based statistics control for the extent of the cluster; the
boundaries of the cluster are not sharp boundaries of the neural source. Cluster extent
depends on the spatial smoothness of the signal, the threshold used, and the signal-to-noise
ratio — not only on the true underlying source distribution.

Using a primary threshold that is too liberal (e.g., p < 0.5 uncorrected for cluster entry)
inflates cluster sizes and reduces specificity. Using a threshold that is too stringent
(p < 0.001) breaks large genuine effects into many small clusters or misses them entirely.
The typical choice of p < 0.05 uncorrected as the cluster-forming threshold is conventional
but not universal.

Failing to define the channel adjacency structure correctly for the sensor array in use is
a technical mistake that can make the clustering step produce invalid results. FieldTrip
requires a neighborhood definition that reflects the physical layout of the electrode cap.

**SEEG-specific notes:**
Cluster-based correction for SEEG data requires careful definition of what constitutes
"neighborhood" for depth electrodes. Within a single depth electrode shaft, adjacent contacts
are natural neighbors. Across different shafts — which sample anatomically separate regions —
the definition of neighborhood is less obvious. Typically, SEEG cluster analyses are run
within-electrode (bipolar reference, adjacent contacts) rather than across all contacts,
which limits the multiple comparisons burden to the contacts within a single shaft and
makes the neighborhood definition unambiguous.

**Epilepsy connection:**
Cluster-based correction is well-suited for detecting distributed epileptic network
activity on scalp EEG, where the propagation of discharges produces spatially extended
activity patterns across neighboring electrodes simultaneously. A discharge spreading
from frontal to parietal leads will produce a spatiotemporal cluster that is large and
therefore highly significant under cluster-based correction. The spatial extension of the
cluster reflects the propagation rather than a simple focal source, which is actually
informative about network involvement.

For SEEG data, the within-electrode clustering approach can identify the temporal spread
of activity along a single trajectory through epileptic tissue — again, the cluster extent
is itself meaningful information about discharge propagation.

---

### Step 6: Source-Level Statistics

**What is actually happening (signal perspective):**
Source-level statistics extend the sensor-level framework to the cortical current density
maps produced by inverse modeling (Tutorial 22). The key issue is the distribution of
source values, which depends critically on whether the source map is rectified or not.

Non-rectified current density values at a cortical vertex represent a signed quantity: the
current flowing perpendicular to the cortical surface at that location. Because the inverse
solution is a linear combination of sensor values, and sensor values at a given time point
across trials are approximately normally distributed, non-rectified source values at a given
time point across trials are also approximately normally distributed. The parametric t-test
is therefore valid for non-rectified source maps.

Rectified source maps (absolute values, or power = amplitude squared) lose the signed
information and become bounded below by zero with a right-skewed, chi-squared-like
distribution. The parametric t-test is invalid here. The permutation test must be used.

[EXPERT NOTE: The distinction between rectified and non-rectified source maps is not merely
a statistical technicality — it reflects a genuine ambiguity in source localization. The
sign of the current density at a vertex depends on the chosen dipole orientation, which
is often arbitrary in minimum-norm solutions with free orientation. Two trials with the
same source activity magnitude but opposite assigned orientations would cancel in a
signed average but add constructively in a rectified map. For epilepsy applications where
you are comparing ictal versus interictal power rather than signed polarity, rectified maps
(and therefore permutation tests) are the appropriate choice. For evoked response studies
where polarity carries information about generator orientation, non-rectified maps and
parametric tests may be acceptable.]

**Common mistakes:**
Running a parametric t-test on rectified source maps is described as explicitly
inappropriate in the tutorial and produces systematically anti-conservative p-values —
the t-test on chi-squared distributed data will identify too many sources as significantly
different between conditions. This inflates false-positive rates and leads to incorrect
localization claims.

The directionality problem in source statistics is a related issue: even for non-rectified
maps, the t-statistic at a source vertex is relative to the sign convention of the source
model. Comparing t-map values directly between vertices with different sign conventions
without accounting for dipole polarity can produce misleading spatial patterns. The tutorial
recommends combining the t-test with the difference-of-means map using absolute values to
identify the direction of effects.

**SEEG-specific notes:**
SEEG recordings are not source-localized in the same way as scalp EEG because the depth
electrodes sample the signal directly at (or very near) the neural generators. Instead of
inverse modeling, SEEG signal processing typically uses the bipolar reference to localize
activity to the tissue between two contacts. Statistical maps in SEEG are therefore displayed
on the contact-by-time or contact-by-frequency plane, not on a reconstructed cortical
surface. The distributional considerations are the same — power values require nonparametric
tests — but the spatial structure of the multiple comparisons problem is different.

**Epilepsy connection:**
Source-level statistical maps comparing ictal versus interictal activity are one of the
primary research tools for epileptogenic zone localization using non-invasive EEG. The
thresholded source p-map can highlight regions of maximal condition difference on the
cortical surface. This approach is investigational and should not be used alone for
surgical planning, but in the research context it provides a statistically principled
spatial map of candidate epileptogenic regions.

RESEARCH AND EDUCATION ONLY. Source-level statistical localization of epileptogenic zones
is an active research area with no established clinical validation for guiding surgical
resection decisions.

**Parameter tradeoffs:**
The threshold applied to the source p-map determines the apparent spatial extent of the
significant region. A stringent threshold (p < 0.001 FDR) produces a tight cluster near
the peak of the effect; a liberal threshold (p < 0.05 uncorrected) produces a large
spatially extended region. Neither is "correct" in isolation — the threshold should match
the statistical approach: uncorrected for visualization, FDR-corrected or cluster-corrected
for reportable findings. Displaying thresholded maps without stating the correction method
is a reporting error.

---

### Step 7: Scout-Based Statistics

**What is actually happening (signal perspective):**
Rather than testing all cortical vertices simultaneously, scout-based statistics extract
a single representative time series for each predefined region of interest (scout) and
apply the statistical test to this reduced representation. The scout time series is
typically the mean source value across all vertices in the scout, or the first principal
component (PCA), which captures the dominant spatiotemporal pattern within the region.

The multiple comparisons burden is dramatically reduced: instead of 15,000 vertices, the
analyst tests perhaps 10-50 scouts, each representing a known anatomical region. This
reduction in tests allows the use of simpler corrections (Bonferroni or FDR across scouts)
and preserves statistical power.

[EXPERT NOTE: The choice between mean and PCA for scout extraction matters for epilepsy
data. The mean across vertices within a scout will partially cancel if some vertices have
positive polarity and others negative (due to dipole orientation effects in non-rectified
maps). The PCA approach finds the orientation that maximizes variance across vertices,
which is more robust to orientation ambiguity. For rectified power maps, the mean is
generally appropriate because all values are positive. For non-rectified signed maps in
source-space epilepsy analyses, PCA-based scout extraction is preferable.]

**Common mistakes:**
Defining scouts post-hoc based on visual inspection of the uncorrected statistical map and
then running statistics on the selected scouts is circular reasoning and produces invalid
inference. Scouts must be defined a priori based on anatomical hypotheses before running
the statistics, or defined on an independent dataset.

Testing all available atlas scouts without correction reintroduces the multiple comparisons
problem that scout-based analysis was designed to reduce. If 50 scouts are tested, a
correction for 50 comparisons is required.

**Epilepsy connection:**
Scout-based statistics are directly applicable to the hypothesis-driven phase of an epilepsy
research analysis: after non-invasive imaging suggests a particular region (e.g., mesial
temporal lobe, posterior temporal cortex), the analyst defines scouts corresponding to
that region and runs statistics specifically on those time series. This focused approach
has more power than whole-brain analysis and produces a cleaner, more interpretable result.

For SEEG studies, the equivalent of scout-based analysis is contact-based analysis:
rather than testing all bipolar pairs, the analyst identifies contacts within the
hypothesized seizure onset zone (based on visual SEEG review) and runs formal statistics
on those contact time series to characterize the electrophysiological properties of the
onset zone.

---

### Step 8: Time-Frequency Statistics

**What is actually happening (signal perspective):**
Time-frequency (TF) analysis produces a power map in the time-frequency plane:
for each trial, a matrix of power values indexed by time and frequency. Statistical
comparison of TF maps between conditions requires assessing significance at every
time-frequency bin — a matrix that can have hundreds of frequency bins by hundreds of
time points.

The distributional problem is severe here: power values (squared amplitude) follow a
chi-squared distribution with 2 degrees of freedom for a complex Morlet wavelet transform,
regardless of the underlying amplitude distribution. This chi-squared distribution has
positive skew that worsens as the number of wavelet cycles decreases (shorter time
windows, lower frequencies). The parametric t-test is invalid for single-trial TF power.

The permutation test is the correct approach: condition labels are permuted, TF maps are
recomputed for each permutation, and the null distribution of the test statistic is built
empirically. This produces valid inference without any distributional assumption.

Cluster-based correction in the TF plane groups neighboring time-frequency bins into
clusters, which can span across both time and frequency. This exploits the known
autocorrelation structure of TF maps (adjacent frequency bins are correlated because
wavelets overlap; adjacent time points are correlated because the wavelet has finite
duration) to produce a less conservative correction than Bonferroni.

**Common mistakes:**
Running a parametric t-test on TF power values is explicitly listed as inappropriate and
is probably the most common statistical error in EEG time-frequency analysis. It is
common in the literature and produces systematically anti-conservative results.

Computing TF maps on condition-averaged data and then running statistics across subjects
(as though the single average per subject is a "trial") conflates first-level and
second-level analysis. The variance in the averaged TF map is far smaller than the variance
across single trials, producing p-values that are too small even with correct test choice.
Statistics for condition comparisons must be run on single-trial TF maps.

Baseline normalization method matters for the distributional assumptions. Percent signal
change normalization ((power - baseline) / baseline * 100) does not restore normality
because it still involves division by baseline power, which is itself chi-squared
distributed. Decibel normalization (10 * log10(power/baseline)) compresses the dynamic
range and brings the distribution closer to normality for large values, but does not
guarantee normality. The permutation test remains the safe choice for all TF statistics
regardless of normalization method.

**SEEG-specific notes:**
SEEG time-frequency analysis is the primary tool for characterizing high-frequency
oscillations (ripples 80-250 Hz, fast ripples 250-500 Hz) in the epileptogenic zone.
These analyses require sampling rates of at least 1000 Hz (preferably 2000-4000 Hz for
fast ripples) and high-pass filters that do not attenuate the frequency range of interest.

HFO power distributions are extreme examples of non-normality: the vast majority of epochs
contain no HFO (near-zero power) and rare epochs contain large HFO-related power bursts.
This creates an extremely right-skewed distribution for which permutation tests are
not merely preferred but mandatory. Parametric t-tests on HFO power will massively
overestimate the significance of group differences.

RESEARCH AND EDUCATION ONLY. HFO analysis for epileptogenic zone identification is
investigational. HFO findings should not be used for surgical decisions without
validation in properly designed prospective clinical trials.

**Epilepsy connection:**
Time-frequency permutation statistics are the methodological backbone of frequency-specific
epileptic biomarker research. The key research questions — does the seizure onset zone show
enhanced HFO power during interictal periods? does gamma-band activity distinguish
responders from non-responders to a given antiseizure medication? — both require valid
statistical comparison of non-normal TF power distributions across conditions or groups.
The permutation test framework described in this tutorial is the correct tool for both.

RESEARCH AND EDUCATION ONLY. Drug-resistance classification and seizure onset zone
localization using TF biomarkers are research areas without established clinical validation.

**Parameter tradeoffs:**
Number of wavelet cycles: more cycles give better frequency resolution but worse time
resolution and produce smoother, more correlated TF maps. Smoother maps form larger
clusters under cluster-based correction, increasing sensitivity but reducing spatial
specificity. Fewer cycles give better time resolution at the cost of frequency resolution,
producing narrower clusters. The choice should be matched to the temporal or spectral
specificity required by the scientific question.

---

## Key Signal Processing Concepts Introduced

**Parametric vs. nonparametric tests for EEG**
The parametric/nonparametric distinction maps cleanly onto the signal processing pipeline:
sensor-level voltage amplitudes at a fixed time point are approximately normal and support
parametric tests; power, absolute values, HFO rates, coherence, and phase-locking values
are all non-normal and require nonparametric tests. The distributional type follows from
the mathematical operation applied to the raw signal: squaring (power), absolute value
(rectification), and trigonometric transforms (phase metrics) all destroy Gaussianity.
Recognizing this mapping from signal operation to distribution type allows analysts to
choose the correct test without needing to run a formal normality assessment every time.

**Familywise error rate vs. false discovery rate**
Bonferroni controls the familywise error rate (FWER): the probability that the complete
map contains even a single false positive. This is the correct criterion when each
individual claim will be acted upon independently, such as when each channel is the basis
for a separate clinical intervention. FDR controls the false discovery rate: the expected
proportion of significant claims that are false. This is the correct criterion when the
map as a whole characterizes a neural phenomenon and individual points are interpreted
collectively. For EEG/SEEG research, FDR is almost always the appropriate choice;
Bonferroni is reserved for analyses with very few tests or very high stakes per individual
comparison.

**Cluster-based permutation testing and the Maris-Oostenveld framework**
The cluster-based approach simultaneously solves two problems: it provides multiple
comparisons correction appropriate for autocorrelated spatial and temporal data, and it
exploits the known structure of neural signals (nearby sensors and consecutive time points
carry related information) to improve sensitivity. The cost is that inference is at the
cluster level, not the point level. For epilepsy research where localization precision
matters, cluster findings should be supplemented with FDR-corrected point-wise maps to
narrow the significant region.

**Rectified source maps and the chi-squared distribution**
When a non-negative quantity (power, absolute value of source current) is computed from
a normally distributed signal, the result follows a chi-squared distribution. The
chi-squared distribution has positive mean, positive variance, and pronounced right skew
that worsens as the degrees of freedom decrease (i.e., as the source estimate uses fewer
underlying sensor measurements). The t-test assumes symmetric data; applying it to
chi-squared-distributed values produces p-values that are too small on average, a form
of statistical bias that leads to overconfidence in significant findings.

**Exchangeability and the validity of permutation tests**
The permutation test is valid only when the trial labels are exchangeable under H0:
swapping which trials belong to condition A and which to condition B should produce data
that is statistically indistinguishable from the original assignment if the null hypothesis
is true. This assumption is violated by any systematic confound that co-varies with
condition assignment — including block order, fatigue, learning, and medication timing in
epilepsy patients. When exchangeability is questionable, the analyst must use stratified
permutation within matched blocks or identify and remove the confound before analysis.

**First-level and second-level statistics**
First-level statistics are run within a single subject: the contrast between conditions
is estimated using that subject's trials. The result is a summary statistic (average,
t-value, effect size) for each sensor-time-frequency combination for that subject.
Second-level statistics test whether the first-level summaries differ from zero (or from
each other) across subjects. The two-level framework controls for inter-subject
variability and is the correct approach for group EEG studies. Skipping to second-level
statistics without proper first-level summarization per subject confounds within-subject
and between-subject variance.

---

## Pitfalls Specific to Epilepsy Datasets

- Ictal data are almost never normally distributed. Seizure-onset activity is characterized
  by large-amplitude rhythmic discharges that produce extreme outliers in the amplitude
  distribution. Always use permutation tests for ictal versus interictal comparisons.

- Interictal spikes are rare events embedded in continuous recordings. When computing
  trial-wise statistics, the spike presence/absence classification must be validated
  carefully; including epochs that contain spikes in the "interictal" condition (or vice
  versa) introduces a confound that invalidates the comparison.

- HFO power distributions are severely non-normal. Even a visual inspection of the
  distribution will reveal that most epochs have near-zero HFO power and a small number
  of epochs have large values. Any parametric test applied to HFO power produces
  anticonservative (too-significant) results.

- Block confounds are common in epilepsy studies. If recording condition (e.g., drug-on
  vs. drug-off) co-varies with recording time (first hour vs. second hour), then simple
  trial permutation will be invalid because the condition label is not exchangeable
  independently of time. Confirm that conditions are sufficiently interleaved or use
  stratified permutation.

- Medication effects interact with distributional assumptions. Antiseizure medications
  reduce spike frequency and amplitude, changing the marginal distribution of EEG
  amplitudes between recording conditions. Statistical comparisons between on-medication
  and off-medication epochs must account for this — the t-test's equal-variance assumption
  is particularly likely to be violated.

- Source-level statistics for epileptogenic zone localization have not been validated for
  surgical decision-making. Statistical significance on a source map is an estimate of
  where the signal differs between conditions; it is not an anatomical boundary of
  the seizure onset zone. RESEARCH AND EDUCATION ONLY.

- Multiple testing across patients in group studies compounds the individual-patient
  multiple comparisons problem. When reporting group-level source statistics for epilepsy
  cohorts, two stages of correction are required: within-subject (sensor or source level)
  and across-subjects (group level). Applying only one stage underestimates the true
  false-positive rate.

- Cluster size varies with preprocessing choices. The smoothness of the source map
  (determined by the inverse solution regularization parameter, the surface resolution,
  and any explicit spatial smoothing) directly affects the size of clusters formed under
  cluster-based correction. This means that two analyses with different smoothing parameters
  will produce different significant clusters even from the same data.

---

## Expert Notes on Brainstorm Implementation

**tmap and pmap fields:** Brainstorm stores the t-statistic and p-value as separate fields
in the statistical result .mat file. This design allows the analyst to apply different
thresholds post-hoc without rerunning the test, which is useful for sensitivity analysis.
However, it also means that the threshold displayed in the GUI is a visualization setting,
not a final analysis decision — the stored p-values are always the uncorrected or
FDR-corrected values depending on what was selected at run time, and this distinction
must be clearly tracked in the analysis notes.

**FieldTrip integration:** The cluster-based correction step requires FieldTrip to be
installed and accessible in the MATLAB path. Brainstorm calls FieldTrip's ft_timelockstatistics
or equivalent function internally. Users who encounter errors in the cluster-based step
should first verify that FieldTrip is properly installed and that the channel neighbor
structure appropriate for their sensor array has been loaded. The neighbor structure must
match the specific sensor layout, not just the general sensor type — a 64-channel BrainProducts
layout requires a different neighbor file than a 128-channel BioSemi layout.

**Rectification flag:** Brainstorm tracks whether a source map has been rectified in the
result file metadata. When this flag is set, the software can warn the analyst that
parametric tests are inappropriate, though the analyst retains the ability to override
this. Trusting the software warning here is the correct behavior.

**Single-trial files required:** Both the permutation test and the cluster-based correction
require access to individual trial files, not pre-averaged responses. In Brainstorm,
this means running statistics directly from the imported epoch files, not from the averaged
condition files. If only averaged files are available, the statistical comparison is reduced
to a two-sample comparison of condition averages across subjects (group level), which
requires a fundamentally different analysis design.

**SPM export:** Brainstorm supports exporting data to SPM format for alternative statistical
analysis. SPM's random field theory corrections are an alternative to cluster-based
permutation for source-level maps. SPM's framework assumes specific smoothness of the spatial
field and is historically associated with PET and fMRI; its assumptions may be less well-
matched to EEG/SEEG source maps than the nonparametric permutation approach, but it remains
a widely accepted methodology in the neuroimaging community and is appropriate when the
analyst has expertise in SPM and requires SPM's specific outputs.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
All references to epileptogenic zone localization, HFO biomarkers, drug resistance
classification, and surgical planning throughout this document are strictly in the
context of research methodology. No statistical finding described here constitutes
a clinical recommendation.
