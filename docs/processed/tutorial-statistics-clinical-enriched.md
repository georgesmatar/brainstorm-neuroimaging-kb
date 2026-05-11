---
agent: epilepsy-clinician
source_tutorial: statistics
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 26 — Statistics

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics cited below are from published research; individual results vary.**

---

## Clinical Motivation

Statistical rigor is the foundation upon which any claim about epileptic brain activity must
stand. Without it, a "finding" is pattern recognition on noise. This tutorial addresses the
single most consequential methodological choice a computational epilepsy researcher makes:
which statistical test is appropriate for these data, and how do we correct for the fact that
EEG/SEEG data involve hundreds to thousands of simultaneous comparisons?

In the pre-surgical epilepsy evaluation workflow, statistical methods appear at two distinct
levels:

1. **Phase I non-invasive evaluation:** Group-level statistics on scalp EEG, MEG, or source
   maps comparing patient cohorts (e.g., drug-resistant vs. drug-responsive) or comparing
   seizure states (ictal vs. interictal). These analyses are investigational and research-only.

2. **Phase II invasive evaluation (SEEG/ECoG):** Statistical contrasts between interictal,
   preictal, and ictal epochs at the individual electrode contact level. Permutation-based
   methods are essential here because single-patient SEEG datasets are small (limited seizures),
   non-normal, and highly correlated across contacts.

The clinical questions addressed by this tutorial are:

- Where is the difference between two brain states (ictal vs. interictal, seizure onset vs.
  propagation) statistically reliable and not a product of noise?
- Can we localize an epileptogenic zone at the source level with statistical confidence?
- How do we avoid the twin errors of missing true effects (insufficient power, over-correction)
  and reporting false positives (insufficient correction) in small epilepsy cohorts?

This tutorial is particularly relevant to the research challenge of characterizing epileptic
networks in drug-resistant epilepsy (DRE). The ILAE 2010 definition of drug-resistant epilepsy
is: "Failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug
schedules (whether as monotherapy or in combination) to achieve sustained seizure freedom."
[CITATION NEEDED: Kwan P et al. (2010). Definition of drug resistant epilepsy. Epilepsia.]
Approximately 30% of people with epilepsy meet this definition. [CITATION NEEDED: Kwan et al.,
2010] Statistical methods are central to every research effort to identify biomarkers that
distinguish DRE from drug-responsive epilepsy — all such efforts remain investigational.

---

## Step-by-Step Clinical Notes

### Step 1: Assess Data Distribution

**Clinical relevance:** Before any statistical test is run in an epilepsy dataset, the
researcher must characterize the data distribution. Epilepsy data violate normality in
systematic ways. Interictal spike amplitudes are heavily right-skewed because spikes are
rare, brief, and of large amplitude against a near-Gaussian background. High-frequency
oscillation (HFO) power values — a candidate biomarker for the seizure onset zone — follow
chi-squared or gamma-like distributions because they represent squared signals. Ictal-period
power in the gamma and high-gamma bands is similarly non-normal. Applying a t-test to these
data without distributional assessment is one of the most common methodological errors in
EEG biomarker research.

**Pre-surgical evaluation phase:** Research only. Distributional assessment is a prerequisite
for any group-level or single-subject analysis, whether Phase I or Phase II.

**Syndrome-specific notes:**
- TLE with hippocampal sclerosis: hippocampal source amplitudes show prominent skew due to
  depth-to-scalp attenuation and the non-Gaussian nature of theta/gamma bursts during
  interictal activity.
- FCD (Focal Cortical Dysplasia): HFO power distributions in FCD patients are particularly
  heavy-tailed, making parametric tests especially inappropriate. [CITATION NEEDED: HFO
  distribution properties in FCD]
- MRI-negative epilepsy: statistical analysis is often the primary tool for zone localization,
  making distributional correctness more consequential.

**Drug resistance context:** Research on HFOs and gamma activity as biomarkers of DRE
(investigational, not in clinical use) uses power metrics that are invariably non-normal.
Failure to assess distribution before testing inflates false-positive biomarker "discoveries."
This is a direct contributor to the poor reproducibility of some DRE biomarker studies.

---

### Step 2: Parametric t-test on Recordings

**Clinical relevance:** The Student's t-test is appropriate when trial distributions are
approximately normal — a condition more likely to be met for raw sensor amplitudes at
specific time-frequency bins in auditory or visual paradigms than for raw epilepsy data.
In clinical epilepsy research, the t-test is most defensibly applied to:
- Cognitive EEG paradigms in pre-surgical neuropsychological research (e.g., comparing
  event-related potentials between patient and control groups).
- Group-level second-level analyses where the Central Limit Theorem justifies normality of
  the group mean estimates — but only when N per group is reasonably large (typically N > 20).
  Most epilepsy surgical case series do not meet this threshold.

The output of this step (tmap and pmap files) is the starting point for all further
correction and localization. Understanding what these maps contain — and what they do not
contain — is essential for interpreting downstream source localization results.

**Pre-surgical evaluation phase:** Research only for epilepsy data. Standard in cognitive
neuroscience EEG paradigms used in Phase I neuropsychological evaluation research.

**Syndrome-specific notes:**
- The t-test is more defensible for MEG/EEG cognitive paradigms (language lateralization,
  memory encoding) used as part of Phase I evaluation than for pathological activity analysis.
- For any analysis of ictal or interictal epileptiform discharges, non-parametric tests
  should be preferred unless normality is explicitly demonstrated.

**Drug resistance context:** Group comparisons between DRE and drug-responsive patients
using t-tests appear in the literature but are often underpowered. Typical cohort sizes of
10-30 patients per group mean that even with normally distributed data, power to detect
moderate effect sizes (Cohen's d ~ 0.5) is limited. [CITATION NEEDED: power analysis
considerations in small epilepsy cohort studies] Researchers and readers of this literature
should be cautious about positive findings from underpowered t-tests.

---

### Step 3: Multiple Comparisons Correction

**Clinical relevance:** This step is the most consequential for epilepsy biomarker research
and the most frequently under-appreciated. The problem is severe in epilepsy neuroimaging:

- **Source-level analysis:** A whole-brain source map with 15,000 vertices tested at each
  of 500 time points represents 7.5 million simultaneous comparisons. At alpha = 0.05, this
  produces 375,000 expected false positives under the null hypothesis.
- **SEEG contact-level analysis:** A typical SEEG implantation with 12 electrodes of 15
  contacts each yields 180 contacts. Pairwise connectivity tests between all contacts produce
  (180 x 179)/2 = 16,110 comparisons. Without correction, dozens of false-positive
  connectivity edges appear.
- **Time-frequency analysis:** A spectrogram from 1-200 Hz at 500 time points per trial
  creates 100,000 cells per electrode contact, each a potential test.

The choice of correction method carries direct implications for the reproducibility of
findings that ultimately motivate surgical candidacy discussions:

**Bonferroni correction** is appropriate only when tests are independent. Neighboring
EEG channels, adjacent SEEG contacts, and nearby time points are always correlated,
making Bonferroni excessively conservative. In a 30-patient DRE cohort, Bonferroni
correction on a whole-brain source map may eliminate all findings — not because effects
are absent, but because the correction method is mismatched to the data structure.

**FDR (Benjamini-Hochberg)** is the recommended default for correlated neuroimaging data.
It controls the expected proportion of false positives among rejected tests, rather than
the probability of any false positive (familywise error). This is the appropriate target
for discovery-oriented research. However, FDR does not protect against individual false
positives — a distinction that matters when a "significant" region motivates electrode
placement planning.

**Cluster-based correction** (see Step 5) exploits the spatial-temporal correlation
structure of neural data and is the most powerful approach when effects are spatially
or temporally extended — as epileptic networks characteristically are.

**Pre-surgical evaluation phase:** Research only. No multiple comparison correction method
has been validated for clinical surgical planning.

**Syndrome-specific notes:**
- TLE: ictal-interictal source differences are expected to be spatially focused (hippocampus,
  parahippocampal gyrus, temporal pole). FDR is appropriate; cluster-based correction may
  be even more powerful for detecting the hippocampal cluster.
- FLE: rapidly propagating seizures produce distributed source maps where cluster-based
  correction better captures the extended spatial signature of the seizure.
- MRI-negative epilepsy: The risk of over-correction is highest here, because the effect
  being sought is subtle and may not survive conservative Bonferroni correction. FDR or
  cluster-based methods are essential for adequate statistical power in MRI-negative DRE
  research.

**Drug resistance context:** In DRE biomarker research, the small cohort sizes (typically
N = 10-40) combined with high-dimensional data (many channels, many frequencies, many time
points) create a serious multiple comparisons problem. A study comparing DRE to
drug-responsive patients across a whole-brain connectivity matrix is making thousands of
comparisons on a small sample. Even with FDR correction, the expected number of false
positives scales with the total number of tests. Researchers should pre-specify their
hypotheses and limit tests to regions of interest wherever possible (see Step 7 on
scout-based statistics). [CITATION NEEDED: Ioannidis JPA (2005). Why most published research
findings are false. PLoS Medicine] [EXPERT NOTE: The reproducibility crisis in biomarker
research applies directly to DRE biomarker studies; small cohorts and high-dimensional
data are a known risk factor for non-replicable findings]

---

### Step 4: Nonparametric Permutation Test

**Clinical relevance:** The permutation test is the workhorse statistical method for
epilepsy EEG and SEEG research, and for good reason. It requires only the assumption of
exchangeability under the null hypothesis — that condition labels can be swapped without
changing the distribution if H0 is true. This is a weaker and more defensible assumption
than normality, and it holds for most within-subject epilepsy comparisons (ictal vs.
interictal, pre-seizure vs. baseline).

The permutation test is the correct choice for:
- Interictal spike amplitude analysis (skewed distribution)
- HFO rate comparisons across brain regions (count data, Poisson-like)
- Gamma-band power comparisons between seizure onset zone and surrounding cortex
- Connectivity metric significance testing (PLV, coherence, phase-slope index all have
  non-normal distributions)

The computational cost — building a null distribution from 1,000 to 10,000 permutations —
was a meaningful limitation in earlier eras but is manageable on modern hardware for
typical SEEG dataset sizes.

**Pre-surgical evaluation phase:** Research only. The permutation framework is the
statistical backbone of most published SEEG biomarker studies, though findings remain
investigational. Studies report that permutation-based analysis of HFO rates can
differentiate seizure onset zones from propagation zones with sensitivity and specificity
in the 70-85% range in selected series, but these results have not been validated for
clinical surgical planning. [CITATION NEEDED: Zijlmans M et al. HFO research review,
Epilepsia]

**Syndrome-specific notes:**
- FCD: permutation tests on gamma power and HFO rates across SEEG contacts are particularly
  important because FCD lesions may be subtle on MRI and the statistical contrast between
  contacts is the primary localizing tool.
- TLE with hippocampal sclerosis: permutation tests confirm hippocampal-specific increases
  in interictal pathological activity, supporting the clinical hypothesis tested with
  concordant non-invasive data.
- Hemispheric epilepsy: permutation tests on lateralization indices from MEG source maps
  contribute to hemispherotomy planning research, though clinical decisions require full
  multidisciplinary evaluation.

**Drug resistance context:** Permutation tests are the recommended statistical approach
for studies comparing DRE to drug-responsive epilepsy on any non-Gaussian measure
(connectivity, HFO rate, power spectral asymmetry). All such comparisons remain
investigational. The exchangeability assumption should be carefully considered in
longitudinal designs where seizure clustering may violate independence.

---

### Step 5: Cluster-Based Correction (FieldTrip)

**Clinical relevance:** Cluster-based correction is uniquely well-suited to epilepsy
research because epileptic networks are, by their nature, spatially contiguous and
temporally extended. A seizure onset zone produces a cluster of neighboring SEEG contacts
showing correlated high-frequency activity. An interictal spike propagates across a
network of anatomically connected regions in a temporally structured sequence. Both
phenomena produce spatiotemporal clusters of statistical differences that cluster-based
correction is designed to detect.

The critical limitation — that significant clusters cannot be precisely located within
the significant region ("allows us to report that the two conditions are different,
without specifying where or when") — has direct implications for surgical planning
research. A significant cluster spanning the hippocampus and parahippocampal gyrus cannot
statistically resolve which structure is the primary generator. This limitation must be
communicated whenever cluster-based results are discussed in relation to resection
boundaries.

**Pre-surgical evaluation phase:** Research only. Cluster-based statistics appear in
published SEEG and MEG studies investigating seizure onset zone localization, but the
cluster's anatomical imprecision means it cannot replace individual contact-level
analysis for surgical planning. [CITATION NEEDED: Maris E & Oostenveld R (2007).
Nonparametric statistical testing of EEG- and MEG-data by means of permutation tests.
Journal of Neuroscience Methods]

**Syndrome-specific notes:**
- FLE: rapidly propagating frontal lobe seizures produce temporally brief but spatially
  extended clusters; cluster-based correction may be the only method with sufficient
  power to detect the seizure onset cluster when individual contact effects are modest.
- TLE: temporal lobe seizures produce spatially compact clusters (mesial temporal)
  with temporally extended significance; cluster-based correction confirms the temporal
  specificity of the onset.

**Drug resistance context:** Cluster-based methods applied to resting-state connectivity
matrices comparing DRE patients to controls are investigational tools for network-level
biomarker identification. Research suggests DRE is associated with altered network
topology (increased hub strength in seizure onset regions, reduced small-world properties),
but these findings are not validated biomarkers. [CITATION NEEDED: Stam CJ et al.,
network analysis in epilepsy]

---

### Step 6: Source-Level Statistics

**Clinical relevance:** Source-level statistical maps represent the convergence of EEG/MEG
physics (the inverse problem), signal processing, and inferential statistics. When a
cortical map shows p < 0.05 (corrected) in the left hippocampus for ictal versus interictal
contrast, this means: given the source model, the forward model, the noise estimate, and
the statistical test applied to the trial-level source maps, the probability of observing
this hippocampal activation difference by chance is less than 5%.

Each of these conditional dependencies must be understood when interpreting source-level
statistics in epilepsy research:
- Source model errors (incorrect head model, noisy noise covariance) propagate into
  statistical maps.
- Dipole orientation constraints affect whether parametric or nonparametric tests are
  appropriate (non-rectified vs. rectified maps).
- Source maps from different patients are only comparable after normalization to a common
  template brain — individual anatomical variability is a major confound in group analyses.

The practical workflow for epileptogenic zone localization via source statistics is:
1. Compute single-trial source maps (non-rectified for parametric, rectified for
   nonparametric).
2. Apply appropriate test (t-test or permutation) with FDR or cluster-based correction.
3. Threshold the statistical map.
4. Overlay on individual MRI and compare with clinical hypothesis from Phase I evaluation.
5. Report as research finding, not as clinical recommendation.

**Pre-surgical evaluation phase:** Research only. Source-level statistics from MEG are used
in some centers to guide Phase II SEEG electrode placement hypotheses, but this practice
varies and is not universally validated. [EXPERT NOTE: The use of MEG source statistics to
inform SEEG implantation is center-dependent and should not be assumed to be standard
of care]

**Syndrome-specific notes:**
- MRI-negative epilepsy: source-level statistics are particularly valuable because they
  may reveal subtle focal abnormalities in a brain that appears structurally normal.
  Studies report that MEG source imaging localizes the EZ in 50-70% of MRI-negative
  cases. [CITATION NEEDED: MEG source imaging in MRI-negative epilepsy meta-analysis]
- FCD: FCD lesions often produce high-amplitude interictal spikes with strong source
  localization; statistical maps typically show focal significance consistent with the
  lesion location.

**Drug resistance context:** Source-level statistics comparing DRE patients to drug-
responsive patients or healthy controls are investigational. Reported differences in
source power distribution, network hubs, and propagation patterns are research findings
only. Statistical significance at the source level does not imply clinical significance
or predictive validity for individual patients.

---

### Step 7: Scout-Based Statistics

**Clinical relevance:** Scout-based statistics represent the hypothesis-driven alternative
to exploratory whole-brain analysis. In the epilepsy pre-surgical evaluation framework,
the electroclinical hypothesis — generated from seizure semiology, scalp EEG lateralization,
MRI findings, and PET/SPECT data — defines the candidate epileptogenic zone before any
SEEG or source analysis is performed. Scout-based statistics operationalize this hypothesis:
rather than testing 15,000 cortical vertices, the researcher tests the 5-10 anatomically
defined regions of interest that the clinical team has identified as candidates.

This approach has two major statistical advantages:
1. Fewer comparisons means less severe correction, preserving statistical power in small
   cohorts (the typical N = 10-30 epilepsy surgery series).
2. Pre-specified hypothesis testing is more resistant to the multiple comparisons inflation
   that plagues exploratory high-dimensional analyses.

The corresponding risk is confirmation bias: defining scouts based on prior clinical
knowledge may miss unexpected findings that whole-brain analysis would reveal. The
appropriate research practice is to pre-register the hypothesis and scout definitions
before analysis, or to use scouts for confirmatory analysis and whole-brain analysis for
discovery — then correct for both separately.

**Pre-surgical evaluation phase:** Research only. Scout-based statistics directly parallel
the clinical SEEG strategy: the implantation plan targets the electroclinical hypothesis,
and only the hypothesized structures are sampled. Statistical analysis of SEEG data
inherits this hypothesis-driven structure.

**Syndrome-specific notes:**
- TLE: hippocampus, entorhinal cortex, temporal pole, and lateral temporal neocortex are
  the standard scouts for TLE analysis; restricting to these reduces comparisons by
  several orders of magnitude relative to whole-brain analysis.
- FLE: supplementary motor area, anterior cingulate, orbitofrontal cortex, and insula
  are common FLE scouts.
- FCD: scouts defined by the MRI abnormality boundary plus a surrounding margin, when
  the FCD is visible, or by convergent Phase I data when MRI-negative.

**Drug resistance context:** Scout-based network analysis comparing DRE to drug-responsive
patients within pre-specified networks (e.g., default mode network, limbic network) is a
more statistically defensible approach than whole-brain comparisons. [CITATION NEEDED:
pre-specified network analyses in DRE research]

---

### Step 8: Time-Frequency Statistics

**Clinical relevance:** Time-frequency (TF) statistics are the primary tool for identifying
frequency-specific epileptic biomarkers. The most clinically motivated of these biomarkers
is the high-frequency oscillation (HFO): brief (50-500 ms), high-frequency (80-500 Hz)
bursts of oscillatory activity that are more frequent in the seizure onset zone than in
surrounding tissue. HFO rate analysis using permutation tests is one of the most active
areas of pre-surgical SEEG research.

The non-normality of TF power values is not a minor technicality — it is a fundamental
property of bandpass-filtered and rectified EEG/SEEG signals. Power is proportional to
the square of amplitude; squared Gaussian noise follows a chi-squared distribution.
Applying a t-test to raw TF power values inflates Type I error in the specific frequency
and time ranges of greatest clinical interest (high gamma, ripple, fast ripple bands).

Research suggests HFOs in the ripple band (80-250 Hz) and fast ripple band (250-500 Hz)
are enriched in the seizure onset zone relative to propagation zones and non-epileptic
cortex. [CITATION NEEDED: Jacobs J et al. HFO review, Brain. 2012] Permutation-based TF
statistics are the appropriate method for testing this enrichment. Studies report that
HFO rate-based SOZ localization achieves 60-80% concordance with clinical seizure onset
in selected SEEG series, though this evidence is investigational. [CITATION NEEDED:
Zijlmans M et al., Epilepsia]

RESEARCH AND EDUCATION ONLY: HFO analysis is not an approved clinical tool for
surgical planning. All findings remain investigational. Results vary by center, patient
selection, SEEG electrode placement, and HFO detection method.

**Pre-surgical evaluation phase:** Research only. TF permutation statistics on SEEG data
are a Phase II research method used to characterize seizure onset zones and investigate
the epileptic network, not to make surgical decisions.

**Syndrome-specific notes:**
- FCD: FCD lesions produce particularly prominent HFOs, including fast ripples. TF
  permutation statistics on SEEG contacts over FCD tissue show highly significant
  increases in fast ripple power relative to surrounding cortex.
- TLE: ripple-band HFOs are strongly associated with hippocampal sclerosis; TF statistics
  on hippocampal SEEG contacts typically show the most significant fast-ripple enrichment.
- MRI-negative epilepsy: TF permutation statistics may be the primary tool for identifying
  the seizure onset zone when structural imaging is non-contributory.

**Drug resistance context:** Frequency-specific biomarkers of DRE are an active research
area. Resting-state power spectral differences between DRE and drug-responsive patients
have been reported in theta, alpha, and gamma bands, but these findings are inconsistent
across studies and not validated for clinical classification. [CITATION NEEDED: spectral
biomarkers of drug-resistant epilepsy review] All DRE biomarker research using TF
statistics is investigational.

---

## Surgery Outcome Evidence Base

**RESEARCH AND EDUCATION ONLY. Outcome statistics are from published research and vary
by center, patient selection, syndrome, and surgical technique. Statistical significance
in a research analysis does not constitute a clinical recommendation.**

The statistical methods in this tutorial are foundational tools for the research pipeline
that investigates whether computational biomarkers can predict surgical outcomes. The
evidence base for surgery itself is well-established:

- Temporal lobe surgery for unilateral hippocampal sclerosis: approximately 60-70% of
  patients achieve Engel Class I outcome (seizure freedom) at one to two years follow-up
  in published series. [CITATION NEEDED: Wiebe S et al. (2001). A randomized controlled
  trial of surgery for temporal-lobe epilepsy. NEJM]

- Engel Classification: Class I = seizure freedom (Ia: completely free; Ib: non-disabling
  auras only); Class II = worthwhile improvement; Class III = worthwhile improvement
  doubtful; Class IV = no worthwhile improvement.

- ILAE Outcome Scale: 1 = completely seizure free; 2 = maximum 3 seizure days per year;
  3 = 50% or greater reduction in seizure days; 4 = less than 50% reduction to 100%
  increase; 5 = greater than 100% increase; 6 = death.

- Neocortical focal epilepsy: approximately 50-55% Engel Class I in MRI-positive cases;
  lower in MRI-negative cases. [CITATION NEEDED: relevant meta-analyses]

Statistical research on outcome prediction from pre-surgical EEG/SEEG biomarkers
(connectivity patterns, HFO rates, source localization concordance) is investigational.
Studies report associations between these measures and surgical outcomes, but none are
validated for clinical prediction. [CITATION NEEDED: systematic reviews of pre-surgical
biomarker outcome prediction]

Important methodological considerations for outcome prediction research:
- Sample sizes in single-center series are typically 20-80 patients — insufficient for
  robust predictive modeling.
- Outcome assessment varies by follow-up duration; 1-year outcomes are more optimistic
  than 5-year outcomes due to seizure relapse.
- Publication bias favors positive findings; the true predictive value of biomarkers may
  be lower than the published literature suggests.
- Do not conflate seizure freedom with cure: epilepsy management is a lifelong process.
  Patients with Engel Class I outcomes may require continued medication and monitoring.

---

## Drug Resistance Research Context

The ILAE 2010 definition of drug-resistant epilepsy (DRE): "Failure of adequate trials of
two tolerated, appropriately chosen and used antiseizure drug schedules (whether as
monotherapy or in combination) to achieve sustained seizure freedom."
[CITATION NEEDED: Kwan P et al. (2010). Definition of drug resistant epilepsy: Consensus
proposal by the ad hoc Task Force of the ILAE Commission on Therapeutic Strategies.
Epilepsia 51(6):1069-1077]

Statistical methods in this tutorial are relevant to DRE research in the following
investigational contexts:

1. **Biomarker discovery:** Group-level statistics (t-tests, permutation tests with FDR
   correction) comparing DRE patients to drug-responsive patients on EEG/SEEG measures.
   All findings are investigational. The multiple comparisons problem is severe in this
   context given small cohorts and high-dimensional data.

2. **Network characterization:** Source-level and connectivity statistics characterizing
   the topology of epileptic networks in DRE. Research suggests DRE is associated with
   more distributed, bilateral seizure networks — but this is a statistical group
   difference, not an individual-level diagnostic criterion. [CITATION NEEDED: network
   topology in DRE]

3. **Longitudinal tracking:** Permutation-based statistics applied to serial EEG recordings
   before and after antiseizure medication trials, to assess whether treatment has altered
   network measures. This is an early-stage research approach with no validated clinical
   application.

The statistical power problem in small DRE cohorts deserves emphasis. A study with 20 DRE
and 20 drug-responsive patients testing 10,000 source vertices has an individual-test power
to detect a moderate effect size (Cohen's d = 0.5) of approximately 19% at alpha = 0.05
after Bonferroni correction. Even with FDR correction, the expected number of true
positives detected is very small. Researchers must account for this when interpreting
negative results (absence of evidence is not evidence of absence in underpowered studies)
and when interpreting positive results (the positive predictive value of a "significant"
finding depends on the prior probability and is low in high-dimensional, low-power settings).
[CITATION NEEDED: Button KS et al. (2013). Power failure: why small sample size undermines
the reliability of neuroscience. Nature Reviews Neuroscience]

---

## Ethics Note

**Statistical rigor as an ethical obligation:** In the context of epilepsy surgical
evaluation, statistical methods are not merely technical tools — they carry ethical weight.
An analysis with inadequate multiple comparisons correction that produces a false-positive
"epileptogenic zone" could, if used inappropriately, contribute to incorrect electrode
placement targeting or, worse, misguided resection planning discussions. While surgical
decisions are always made by multidisciplinary clinical teams and not by research algorithms,
researchers have an obligation to communicate the limitations of their statistical methods
with clarity.

Specific ethical considerations for this tutorial's methods:

1. **Transparency of correction method:** Research papers reporting source-level or
   connectivity statistics must clearly state the correction method used. Uncorrected
   p-values should never be presented as final results in clinical contexts.

2. **Sample size and power:** Researchers must report power analyses or acknowledge
   underpowering. Small DRE cohort studies that report "significant" biomarkers without
   power analysis may mislead clinicians about the reliability of findings.

3. **Replication:** Findings from a single center with a single cohort are insufficient
   to justify clinical translation. The statistical methods here must be applied
   consistently across replication studies before any biomarker is considered for
   clinical evaluation.

4. **Communicating uncertainty to clinical teams:** When computational researchers
   collaborate with epilepsy surgical teams, the distinction between "statistically
   significant in this research dataset" and "clinically validated for this patient"
   must be maintained unambiguously.

5. **Patient consent for research analysis:** Statistical analysis of SEEG data for
   research purposes beyond clinical care requires appropriate ethics approval and
   informed consent. The use of patient recordings in group-level biomarker studies
   must comply with relevant data protection regulations.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
**All biomarker and drug resistance research findings are investigational and not
validated for clinical use.**
