---
agent: epilepsy-clinician
source_tutorial: difference
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Difference
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 25 — Difference

## Clinical Motivation

Condition comparison is the analytic core of nearly every research question in epilepsy neuroscience.
Whether the goal is to identify a seizure onset zone, characterize a drug effect, or separate
treatment responders from non-responders, the investigator must ultimately ask: where and when does
brain activity differ between two states or two groups?

Tutorial 25 teaches Brainstorm's Process2 framework for computing condition differences at sensor,
source, and time-frequency levels. For epilepsy researchers, this is not an abstract exercise. The
same pipelines used here to contrast auditory oddball deviant versus standard responses can be
directly adapted to contrast:

- Ictal versus interictal SEEG recordings
- Pre-treatment versus post-treatment scalp EEG epochs
- Surgery responders (Engel Class I) versus non-responders (Engel Class III-IV) in group analyses
- Spike epochs versus spike-free epochs in long-term monitoring

Understanding which difference measure to apply — A-B, |A|-|B|, Norm(X-Y), or Norm(X)-Norm(Y) —
is not a software technicality. It determines whether a researcher correctly detects lateralization
of epileptic discharges, identifies which hemisphere carries greater ictal burden, or isolates the
frequency bands most affected by a particular antiseizure medication (ASM).

This tutorial sits at the boundary between Phase I non-invasive evaluation (scalp EEG-based
comparisons) and Phase II invasive evaluation (SEEG-based source contrasts). The methods apply
to both, but the clinical interpretation and the stakes differ substantially between them.

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**

---

## Step-by-Step Clinical Notes

### Step 1: Understanding Sign of Signals

**Clinical relevance:** Before computing any ictal-versus-interictal comparison, the researcher
must decide whether the sign (polarity) of the signal carries meaningful information. In epilepsy,
polarity is clinically meaningful at the sensor level: an epileptic discharge recorded over the
left temporal electrodes with a surface-negative peak is lateralized information that must not be
destroyed by premature rectification. Applying absolute value before differencing would eliminate
this lateralization signal and could cause a researcher to miss the asymmetric onset that defines
a potentially resectable seizure focus.

At the source level, the situation is more nuanced. Constrained source models (where dipole
orientation is fixed normal to the cortical surface) assign a sign that depends on cortical
folding geometry, not on the physiological direction of propagation. This means that a negative
value in a constrained source map in one patient is not directly comparable to a negative value
in the same region in another patient. This is the core reason Z-score normalization and careful
choice between A-B and |A|-|B| are essential before any group-level epilepsy analysis.

**Pre-surgical evaluation phase:** Phase I (scalp EEG); Phase II (SEEG source modeling). Also
applicable to research-only group comparisons.

**Syndrome-specific notes:** This conceptual step is universal across epilepsy syndromes, but is
especially consequential for:
- Temporal lobe epilepsy (TLE): lateralization depends on sign preservation at temporal electrodes.
- MRI-negative focal epilepsy: where source model sign ambiguity is hardest to resolve and
  contributes to diagnostic uncertainty.
- Frontal lobe epilepsy (FLE): rapid bilateral propagation makes sign-sensitive measures critical
  for identifying the true onset hemisphere before spread occurs.

**Drug resistance context:** Research on scalp EEG and SEEG biomarkers of drug-resistant epilepsy
(DRE) — defined by ILAE 2010 as failure of two adequate, appropriately chosen ASM trials — relies
on correctly signed condition differences to detect asymmetric network properties. This remains
investigational. [CITATION NEEDED: Perucca et al., 2020 on DRE biomarkers]

---

### Step 2: MEG/EEG Sensor Difference

**Clinical relevance:** At sensor level, computing A-B (without rectification) is the appropriate
operation for detecting asymmetric scalp field distributions between epileptic states. The
topographic map of A-B at the peak latency reveals which scalp regions show the greatest
condition-dependent amplitude change — directly analogous to how a clinical neurophysiologist
visually compares ictal versus interictal scalp maps.

The tutorial's warning — "never use an absolute value on sensor data" — has a direct clinical
parallel: a source localization pipeline that rectifies sensor data before computing inter-condition
differences will produce a scalp topography that cannot distinguish left-sided from right-sided
onset, because both will appear identical in magnitude. For TLE surgery planning research, where
lateralization of the ictal onset is a primary research question, this error can render an entire
analysis uninterpretable.

**Pre-surgical evaluation phase:** Phase I (non-invasive). Scalp EEG long-term monitoring with
ictal and interictal epochs provides the file lists for this computation.

**Syndrome-specific notes:** TLE research benefits most directly: temporal sensor clusters (T3/T4,
F7/F8 in 10-20 system) show asymmetric ictal patterns that A-B correctly captures. FLE research
is more challenging due to rapid bilateral propagation, which can make A-B maps appear symmetric
even when onset is unilateral.

**Drug resistance context:** Sensor-level difference maps comparing pre- and post-ASM conditions
have been used in research to characterize interictal epileptiform discharge (IED) frequency and
distribution changes. Reduction in IED burden is an imperfect surrogate for ASM efficacy.
[CITATION NEEDED: Gotman et al. on IED-based drug response monitoring]

---

### Step 3: Constrained Source Difference

**Clinical relevance:** Moving from sensor to source space is the transition from "where on the
scalp" to "where in the brain." For epilepsy pre-surgical research, this is the critical step
that links noninvasive data to the spatial resolution needed to generate an electroclinical
hypothesis — the foundation of any SEEG implantation strategy.

The two measures serve distinct research questions:

- **A-B** answers: at this cortical location and at this time, how does the waveform of condition A
  differ from condition B? This is most useful for detecting timing differences in seizure
  propagation paths.
- **|A|-|B|** answers: at this cortical location and at this time, which condition produces greater
  amplitude activity, regardless of polarity? This is most useful for identifying which regions
  have greater ictal versus interictal activity magnitude — a research analog of the ictal SPECT
  hyperperfusion pattern used clinically in Phase I evaluation.

Neither measure is a clinical diagnostic. Both are research tools for generating hypotheses to be
tested with invasive recording.

**Pre-surgical evaluation phase:** Phase I/Phase II boundary. Constrained source difference maps
from scalp EEG correspond conceptually to what SEEG will later verify directly. The source
localization pipeline (tutorial 22) produces the inputs; this tutorial applies the comparison.

**Syndrome-specific notes:**
- TLE with hippocampal sclerosis (HS): mesial temporal sources are deep and poorly reconstructed
  by constrained cortical surface models. [EXPERT NOTE: For deep TLE sources, volume source models
  or SEEG direct recording are more reliable than constrained surface models.]
- FCD (Focal Cortical Dysplasia): the dysplastic cortex may have abnormal folding that disrupts
  the normal cortex-perpendicular dipole orientation assumed by constrained models — making |A|-|B|
  more interpretable than A-B for these cases.
- Hemispheric epilepsy: the contrast of affected versus unaffected hemisphere is directly
  addressable with source-level A-B maps in research contexts.

**Drug resistance context:** Investigational research has used constrained source difference maps
to characterize interictal network abnormalities in DRE versus drug-responsive epilepsy. These
approaches are not validated for clinical use. [CITATION NEEDED: topic — source-level biomarkers of DRE]

---

### Step 4: Unconstrained Source Difference

**Clinical relevance:** Unconstrained source models are most relevant when the researcher cannot
assume that the generator is oriented normally to the cortical surface — which is common for deep
limbic structures (hippocampus, amygdala, insula) and dysplastic cortex. These are precisely the
structures most commonly implicated in drug-resistant focal epilepsy and most frequently targeted
by SEEG electrodes.

The choice between Norm(X-Y) and Norm(X)-Norm(Y) has a clinical research parallel:

- **Norm(X-Y)** is more sensitive to any change between conditions, including pure rotation of the
  source vector without amplitude change. This could detect subtle changes in propagation direction
  that occur as a seizure evolves — an early signature of network engagement that amplitude-only
  measures miss.
- **Norm(X)-Norm(Y)** produces a signed result, allowing the researcher to identify which condition
  has greater magnitude. The signed map directly identifies regions of ictal predominance (positive)
  versus interictal predominance (negative).

[EXPERT NOTE: SEEG-informed source modeling, where electrode positions constrain the source
solution, is an active research area and is not standard Brainstorm functionality as described in
this tutorial. The unconstrained source model here is a general MEG/EEG source model.]

**Pre-surgical evaluation phase:** Research context. Unconstrained source models from scalp EEG
are one element of Phase I hypothesis generation but are not in themselves sufficient for surgical
decision-making.

**Syndrome-specific notes:** Most relevant for TLE (hippocampus), insular epilepsy, and cases with
deep periventricular heterotopia — all anatomical situations where dipole orientation is uncertain.
Least relevant for neocortical epilepsy in primary cortices where the constrained model is a good
approximation.

---

### Step 5: Source Normalization and Difference

**Clinical relevance:** Group-level analysis is the foundation of epilepsy research that aims to
generalize beyond a single patient. Whether comparing a cohort of TLE patients to healthy controls,
or comparing pre-surgical to post-surgical recordings, normalization to a common scale is mandatory.
Z-score normalization expresses each source's activity as standard deviations from its own baseline,
eliminating the between-subject amplitude variability that would otherwise dominate any group
comparison.

The tutorial's explicit warning against computing Z-score of absolute values (Z-score(abs(sources)))
is especially important for epilepsy group analyses, where:
1. Baseline periods may contain interictal discharges that inflate the baseline mean.
2. Inflated baseline mean leads to artificially depressed Z-scores, masking real ictal effects.
3. Cross-subject comparisons of biased Z-scores produce false-negative findings in group statistics.

For pre-surgical versus post-surgical comparisons in surgery outcome research, the normalization
baseline is typically a well-defined pre-stimulus or pre-treatment resting period. Defining this
window carefully in epilepsy data (avoiding IEDs in the baseline) is a methodological requirement
that has no parallel in the auditory oddball tutorial example.

**Pre-surgical evaluation phase:** Research-only group analyses. Not part of individual clinical
evaluation.

**Syndrome-specific notes:** Normalization is most critical for:
- Multi-center studies comparing TLE vs. FLE vs. FCD groups, where scanner and amplifier
  differences add systematic noise.
- Pediatric versus adult epilepsy comparisons, where signal amplitude differences are confounded
  by developmental changes in skull conductivity.

**Drug resistance context:** Z-score normalized source maps are the standard input for research
comparing DRE patients (ILAE 2010: failure of two adequate ASM trials) to drug-responsive patients.
Studies using this approach are investigational and have not been translated to clinical biomarkers.
[CITATION NEEDED: topic — normalized source maps in DRE classification research]

---

### Step 6: Computing Absolute Difference (|A|-|B|) in Brainstorm

**Clinical relevance:** This step implements the |ictal|-|interictal| pipeline that is the most
common first-pass analysis in epilepsy source imaging research. The output — a map of which
cortical regions show greater activity magnitude during seizures than during baseline — is a
computational analog of the clinical ictal SPECT subtraction image (SISCOM), which shows regions
of ictal hyperperfusion relative to interictal baseline.

SISCOM is an established Phase I non-invasive evaluation tool. The EEG/MEG source difference map
produced by this step is not SISCOM — it measures electrical source activity, not perfusion — but
the conceptual logic (subtract baseline map from ictal map, identify positive regions) is the same.
The source difference approach offers superior temporal resolution (milliseconds versus the minutes
of SPECT acquisition) at the cost of lower spatial accuracy and greater susceptibility to noise.

The tutorial's explicit warning about filtering short epochs (below 40 Hz is unreliable for
brief epochs) is clinically important: epilepsy SEEG epochs are often short (1-5 seconds around
seizure onset), and applying aggressive band-pass filtering to these epochs can introduce Gibbs
ringing artifacts that mimic or mask genuine epileptic activity at the epoch edges.

**Pre-surgical evaluation phase:** Phase I research analog. Results are hypothesis-generating
for SEEG electrode placement strategy, not clinical recommendations.

**Syndrome-specific notes:** The |ictal|-|interictal| pipeline is most informative for:
- TLE: clear temporal predominance of ictal source magnitude is expected and, when found,
  supports the electroclinical hypothesis of mesial temporal onset.
- MRI-negative focal epilepsy: source difference maps may reveal subtle localization not apparent
  on structural MRI — the scenario where this analysis has the most potential clinical research
  impact. [CITATION NEEDED: topic — EEG source imaging in MRI-negative epilepsy]
- FCD: rapid high-frequency oscillations at seizure onset may require shorter epoch analysis
  and higher frequency bands than the 0-40 Hz pipeline demonstrated here.

---

### Step 7: Computing Relative Difference (A-B) in Brainstorm

**Clinical relevance:** The A-B (unsigned, non-rectified) difference map is the appropriate input
for formal statistical testing (Tutorial 26) and for connectivity contrast analyses. In epilepsy
research, A-B maps at source level are used to characterize the precise timing of cortical
engagement across a seizure, including:

- When does the seizure onset zone first diverge from its interictal baseline? (early A-B peak)
- When do secondary zones engage? (later A-B peaks propagating spatially)
- Does the pattern reverse (ictal inhibition) in some regions? (sign change in A-B, which |A|-|B|
  would mask)

The sign-ambiguity limitation — that the sign of A-B at source level depends on dipole orientation,
not physiological direction — means that A-B maps cannot be directly compared across patients
without group-level sign normalization. This is a known limitation of surface-constrained EEG
source imaging in epilepsy research.

**Pre-surgical evaluation phase:** Research. A-B source maps feed into the connectivity analysis
pipelines (coherence contrasts, directed information flow) used in SEEG network characterization.

**Syndrome-specific notes:** A-B is most interpretable for neocortical epilepsy syndromes (FLE,
PLE) where the source generators are closer to the cortical surface and the constrained model is
a better approximation. For TLE with hippocampal onset, the ambiguity of deep source orientation
reduces the interpretability of A-B sign patterns.

---

### Step 8: Difference of Means Across All Trials

**Clinical relevance:** In epilepsy research, the "difference of means across all trials" approach
is directly applicable to the most common analysis design: comparing a large set of IED (interictal
epileptiform discharge) epochs to a matched set of non-IED epochs, or comparing hundreds of
brief seizure-onset windows to a matched set of baseline windows from long-term SEEG monitoring.

The key methodological point — that the larger file list (standard trials in the tutorial; baseline
epochs in epilepsy) should be uniformly sampled to match the smaller list — addresses a real
epilepsy research problem: seizures are rare events. A typical long-term SEEG monitoring session
might capture 10-30 seizures but contain many hours of interictal recording. Naive comparison of
all interictal data to all ictal data would not be a fair difference of means, because the interictal
average benefits from vastly more averaging (noise reduction) than the ictal average.

The uniform sampling approach described in this tutorial is one solution; alternative approaches
in the epilepsy literature include matched epoch sampling and resampling statistics. Each has
different assumptions and is appropriate for different study designs.

**Pre-surgical evaluation phase:** Phase I/II research. Most directly applicable to SEEG long-term
monitoring datasets with sufficient seizure and interictal epoch counts.

**Syndrome-specific notes:** Most applicable to TLE and other epilepsies with stereotyped, frequent
seizures that permit epoch-based analysis. Less applicable to generalized epilepsies where the
"ictal" state is whole-brain and the baseline is difficult to define.

**Drug resistance context:** This pipeline structure is directly applicable to the comparison of
IED epochs in drug-responsive versus drug-resistant patients (cross-sectional group design), or
to the comparison of IED epochs before versus after ASM titration in individual patients
(longitudinal within-patient design). Both are investigational research applications.
[CITATION NEEDED: topic — IED epoch comparison as drug response biomarker]

---

### Step 9: Time-Frequency Differences

**Clinical relevance:** Time-frequency (TF) power differences between epileptic conditions are
among the most actively researched biomarkers in epilepsy. The key advantage — that TF power is
always non-negative, eliminating the sign ambiguity that complicates time-domain source comparisons
— makes TF power differences more directly interpretable across subjects and conditions.

Clinically motivated TF power contrasts in epilepsy research include:

**Ictal versus interictal contrasts:**
- Gamma band (30-80 Hz) and high-gamma band (80-150 Hz) power increases at seizure onset are
  among the most consistent ictal signatures in SEEG. [CITATION NEEDED: Worrell et al. on
  high-frequency oscillations in SEEG]
- High-frequency oscillations (HFOs: ripples 80-250 Hz, fast ripples 250-500 Hz) during the
  interictal period itself are an active research area as biomarkers of the seizure onset zone.
  [CITATION NEEDED: Jacobs et al. on HFOs as epileptogenic zone biomarkers]
- Alpha and beta band power decreases (event-related desynchronization, ERD) preceding seizure
  onset are hypothesized to reflect pre-ictal network reorganization.

**Pre-treatment versus post-treatment contrasts:**
- ASM effects on background oscillatory activity (e.g., benzodiazepine-induced beta increase,
  valproate-induced slow-wave effects) are detectable as TF power differences in research settings.
  [CITATION NEEDED: topic — EEG spectral changes with ASMs]
- Longitudinal TF power comparison is the standard approach for quantifying drug effects on
  epileptiform activity in research.

**Responder versus non-responder contrasts:**
- Research has investigated whether pre-surgical TF power maps in specific frequency bands differ
  between patients who achieve post-surgical seizure freedom (Engel Class I) and those who do not.
  These findings are investigational and should not be used to predict individual outcomes.
  [CITATION NEEDED: topic — pre-surgical HFO mapping and surgery outcome]

**RESEARCH AND EDUCATION ONLY. Outcome predictions based on TF power differences are not validated
for clinical use. Consult the multidisciplinary epilepsy team for surgical decision-making.**

**Pre-surgical evaluation phase:** Phase I (scalp EEG TF differences for non-invasive biomarker
research); Phase II (SEEG TF differences for seizure onset zone characterization in invasive
evaluation).

**Syndrome-specific notes:**
- TLE: mesial temporal high-gamma power increases at seizure onset are well-characterized in SEEG
  research. The TF difference pipeline described here is appropriate for this analysis.
- FLE: rapid seizure propagation means ictal TF power peaks are brief; epoch alignment relative to
  seizure onset (not stimulus onset) is critical.
- FCD: broadband power increases, including HFOs, are characteristic of cortical dysplasia. TF
  power difference maps comparing FCD regions to surrounding cortex are a research approach to
  FCD delineation. [CITATION NEEDED: topic — TF power mapping in FCD]
- MRI-negative epilepsy: TF-based source difference maps may provide localization signal when
  structural MRI is unrevealing — this is one of the most clinically motivated research applications
  of the entire Tutorial 25 pipeline.

---

## Surgery Outcome Evidence Base

**RESEARCH AND EDUCATION ONLY. The following statistics are from published research. Individual
outcomes vary by center, patient selection, syndrome, and surgical technique.**

The condition-difference pipelines described in this tutorial support research that aims to
identify robust biomarkers of surgical outcomes. The outcome scales used in this research are:

**Engel Classification:**
- Class I: Seizure freedom (Ia: completely free; Ib: non-disabling auras only)
- Class II: Worthwhile improvement
- Class III: Worthwhile improvement doubtful
- Class IV: No improvement or worsening

**ILAE Outcome Scale:**
- Grade 1: Completely seizure free
- Grade 2: Up to 3 seizure days per year
- Grade 3: At least 50% reduction in seizure frequency
- Grade 4: Less than 50% reduction to 100% increase
- Grade 5: More than 100% increase
- Grade 6: Death

Published outcome benchmarks for context:
- Temporal lobe surgery for unilateral hippocampal sclerosis: approximately 60-70% Engel Class I
  outcomes at one year across published series. [CITATION NEEDED: systematic review of TLE surgery
  outcomes, e.g., Engel et al.]
- Neocortical focal epilepsy surgery: approximately 50-55% Engel Class I; lower (30-40%) when MRI
  is negative. [CITATION NEEDED: meta-analysis of MRI-negative focal epilepsy surgery]
- FCD surgery: outcomes vary substantially by FCD subtype, completeness of resection, and imaging
  visibility. [CITATION NEEDED: Luyken et al. or Tassi et al. on FCD surgery outcomes]

Research using condition-difference source maps and TF power maps as biomarkers of these outcomes
is ongoing. No difference-map-based biomarker has been validated for individual outcome prediction
in clinical practice.

---

## Drug Resistance Research Context

Drug-resistant epilepsy (DRE) is defined by the ILAE 2010 criteria as failure of adequate trials
of two tolerated, appropriately chosen, and used antiseizure drug schedules (whether as monotherapy
or in combination) to achieve sustained seizure freedom. Approximately 30% of people with epilepsy
develop DRE. [CITATION NEEDED: Kwan et al., 2010, Lancet Neurology]

The condition-difference methods in Tutorial 25 are relevant to DRE research in three ways:

1. **Ictal-interictal source difference as DRE biomarker (investigational):** Studies have examined
   whether the spatial extent, amplitude, or frequency content of ictal-minus-interictal source
   maps predicts drug resistance. These studies are investigational. Results should not be used
   clinically. [CITATION NEEDED: topic — EEG source imaging biomarkers of DRE]

2. **Pre/post-ASM TF power difference as efficacy measure (investigational):** Computing TF power
   differences before and after ASM initiation or titration is a research approach to quantifying
   drug effects on network oscillations. The absence of a TF power change could theoretically
   indicate pharmacoresistance, but this inference is not validated. [CITATION NEEDED: topic —
   oscillatory biomarkers of ASM response]

3. **Responder vs. non-responder group difference (investigational):** Comparing average condition-
   difference maps between patients who achieve seizure freedom on their first ASM (drug-responsive)
   versus those who fail multiple ASMs (DRE) is an epidemiological research design. Findings from
   such studies are group-level and do not support individual prediction. [CITATION NEEDED: topic —
   group-level EEG biomarkers distinguishing DRE from drug-responsive epilepsy]

All DRE biomarker research using these methods is investigational. Do not conflate statistically
significant group differences with clinically actionable biomarkers. Epilepsy treatment is a
lifelong management process, and seizure freedom — even when achieved — does not constitute cure.

---

## Ethics Note

**Condition comparison in clinical epilepsy research requires careful ethical framing:**

1. **Data labeling:** Assigning epochs to "ictal" versus "interictal" bins requires clinical
   expertise. Mislabeling seizure onset or selecting inappropriate interictal epochs will
   systematically bias all downstream difference computations. Retrospective re-labeling by
   non-clinicians introduces risk of clinically invalid analyses.

2. **Individual versus group inference:** The difference pipelines in this tutorial produce
   group-interpretable results when averaged across subjects. Applying a group-validated pipeline
   to an individual patient and interpreting the result as a clinical indicator of seizure focus
   location is an ethical and scientific error. Individual pre-surgical evaluation requires
   prospective clinical-grade data collection and multidisciplinary team interpretation.

3. **Retrospective cohort bias:** Surgery outcome studies that use pre-surgical EEG difference
   maps to predict who achieved Engel I outcomes are retrospective by design. They cannot avoid
   the methodological limitation that patients who did not undergo surgery (because they were
   deemed poor candidates) are not represented. Reported outcome statistics should be interpreted
   with this selection bias in mind.

4. **Informed consent for research reuse:** If SEEG or scalp EEG data collected for clinical
   purposes is reused for the condition-comparison research described here, institutional review
   board (IRB/ethics committee) approval and patient consent for research reuse are required.
   Clinical data is not automatically available for research pipelines.

5. **Communication of uncertainty:** Research findings from condition-difference analyses must be
   communicated to patients and families with full disclosure of their investigational status.
   Presenting TF power difference maps as "showing where your seizures come from" without this
   context is ethically inappropriate.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary by center, syndrome,
patient selection, and surgical technique.**
