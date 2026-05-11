---
agent: epilepsy-clinician
source_tutorial: sourceestimation
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 22 — Source Estimation

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**

---

## Clinical Motivation

Source estimation — sometimes called electromagnetic source imaging (ESI) or EEG/MEG source
imaging — addresses one of the most persistent challenges in epilepsy care: localizing the
seizure onset zone (SOZ) and its surrounding irritative zone from non-invasive recordings.

The clinical question this tutorial addresses is direct and consequential: *where in the brain
is the pathological generator of the signals we record on the scalp?* Scalp EEG and MEG measure
superpositions of thousands of sources; without the mathematical inverse step implemented in
this tutorial, a clinician sees a waveform but cannot reliably assign it to a brain location.
This spatial ambiguity is precisely why some patients require invasive Phase II evaluation with
SEEG or ECoG electrodes.

Source estimation fits into the pre-surgical evaluation workflow at Phase I (non-invasive
evaluation). It complements — but does not replace — structural MRI, FDG-PET, ictal SPECT,
and neuropsychological testing. In research settings, ESI of interictal epileptiform discharges
(IEDs) is used to generate a spatial hypothesis about the irritative zone, which then informs
Phase II SEEG electrode placement planning.

Studies report that ESI of IEDs shows concordance with the SOZ in 60–80% of TLE patients and
somewhat lower in extra-temporal epilepsy, though these figures vary substantially by study design,
patient selection, algorithm, and the reference standard used.
[CITATION NEEDED: systematic review of ESI concordance with SOZ, e.g., Plummer et al., 2019,
Clin Neurophysiol]

**Why this tutorial matters for epilepsy research:** the imaging kernel computed here is the
foundation for every downstream analysis — scouts-based time series extraction, time-frequency
mapping in source space, and functional connectivity estimation between putative network nodes.
Source estimation is the indispensable bridge between scalp signals and brain-space analysis.

---

## Step-by-Step Clinical Notes

### Step 1: Choose Source Estimation Approach

**Clinical relevance:** The choice of inverse algorithm shapes which aspects of the epileptic
generator can be detected. This is not merely a technical preference; it encodes an assumption
about the generator's spatial extent and independence.

- **Minimum norm (MN / dSPM / sLORETA):** Most appropriate when the generator is unknown
  or potentially distributed — which is typical for IED mapping in MRI-negative focal epilepsy
  or Focal Cortical Dysplasia (FCD) where the irritative zone may span several centimeters.
  dSPM (Dale et al., 2000, Neuron) normalizes by noise, making maps interpretable as z-scores
  and facilitating inter-subject comparison in cohort studies.
  sLORETA (Pascual-Marqui, 2002, Methods Find Exp Clin Pharmacol) applies spatial smoothness
  normalization and is reported to have zero localization error for noiseless data — making it
  attractive for research on peak IED localization.
  [CITATION NEEDED: comparative accuracy of dSPM vs. sLORETA for IED localization]

- **LCMV beamformer:** Best suited for identifying oscillatory sources — particularly
  high-frequency oscillations (HFOs, 80–500 Hz) and gamma-band (30–100 Hz) activity that are
  candidate biomarkers of the SOZ. Research suggests beamforming may resolve deeper sources
  such as hippocampus and insula better than minimum norm when using MEG, because the data
  covariance captures spatial second-order statistics that emphasize sustained oscillatory
  generators rather than transient spikes.
  [CITATION NEEDED: beamformer for HFO/gamma SOZ mapping, e.g., Hillebrand et al., Neuroimage]

- **Dipole modeling:** Rarely used for routine IED mapping because epileptic generators are
  typically not well approximated by a single equivalent current dipole. However, single-dipole
  modeling remains useful for validating a strong, focal IED source hypothesis or for
  educational benchmarking against clinical dipole fitting tools (e.g., CURRY, BESA).

**Pre-surgical evaluation phase:** Phase I (non-invasive). Research context — not a standalone
clinical decision tool.

**Syndrome-specific notes:**
- TLE (Temporal Lobe Epilepsy): deep limbic generators (hippocampus, amygdala) lie at depth
  and may be underestimated by minimum norm (depth bias); LCMV beamformer or depth-weighted MN
  variants may be preferable.
- FLE (Frontal Lobe Epilepsy): rapid propagation and proximity to motor cortex require
  algorithms that can handle rapidly shifting distributed sources; MN with constrained
  orientation is reasonable.
- FCD: generators are often focal but subtle on MRI; distributed minimum norm maps can help
  identify regions of persistent focal slowing or IED clustering even when structural MRI is
  negative.
- MRI-negative epilepsy: ESI is most valuable in this group — it is the only non-invasive
  spatial tool when MRI shows no lesion. Research suggests ESI concordance with SEEG-defined
  SOZ ranges from 50–70% in MRI-negative cases.
  [CITATION NEEDED: ESI in MRI-negative epilepsy outcomes, e.g., Stefan et al., Brain 2003]

**Drug resistance context:** In drug-resistant epilepsy (DRE — defined by ILAE 2010 as failure
of two adequate trials of appropriately chosen antiseizure medications to achieve sustained
seizure freedom), pre-surgical evaluation is indicated. ESI as a research biomarker of DRE
network topology is investigational; it should not be used to *determine* drug resistance, which
is a clinical classification applied by the treating epileptologist.

---

### Step 2: Compute Sources for an Averaged Response

**Clinical relevance:** Averaging IEDs (interictal epileptiform discharges) before source
estimation is the classical approach in clinical ESI research. The higher SNR of the averaged
IED allows cleaner localization of the peak irritative zone. In practice, a clinician or
researcher would:
1. Visually mark all IEDs in the long-term EEG recording (event markers).
2. Epoch around each IED peak (typically ±100 ms).
3. Average all IEDs to produce a representative template.
4. Apply the inverse operator to the template.

This workflow is directly analogous to auditory evoked potential source analysis demonstrated in
the tutorial, with the clinical target shifted from the primary auditory cortex to the epileptic
focus.

**Pre-surgical evaluation phase:** Phase I (non-invasive research pipeline).

**Syndrome-specific notes:** IED averaging is most interpretable in TLE, where IEDs tend to be
stereotyped and anatomically consistent. In FLE, IEDs are often polymorphic and brief, making
averaging more challenging; single-trial source analysis (Step 5) may be more informative.

**Limitation to note:** Averaging assumes that all IEDs in the epoch set share the same
generator. If IEDs propagate from one region to another across the series, the averaged source
map will represent a spatial centroid rather than the true onset zone. This is a fundamental
limitation of averaged ESI in epilepsy research, and it underscores why single-trial analysis
(Step 5) has grown in importance.
[CITATION NEEDED: single-trial vs. averaged IED source mapping comparison]

---

### Step 3: Display Source Maps on Cortex Surface

**Clinical relevance:** Visualization of source maps on the patient's individual cortical
surface is the step that translates abstract numbers into a spatial hypothesis. In a research
context, this visualization is typically overlaid on the same 3D surface later used to plan
SEEG electrode trajectories, allowing the team to assess whether the ESI hypothesis and the
proposed implantation scheme are spatially concordant.

The amplitude threshold parameter is clinically significant: setting it too low floods the
display with noise-driven patches that might be misinterpreted as additional foci; setting it
too high may hide a genuine secondary focus. The "Min size" cluster filter similarly has
clinical logic — a two-vertex patch (~1 mm²) should not be interpreted as a discrete epileptic
zone.

**Pre-surgical evaluation phase:** Phase I visualization; outputs may inform Phase II
SEEG implantation strategy in a research pipeline.

**Syndrome-specific notes:**
- Hemispheric epilepsy: surface visualization immediately reveals widespread hemispheric
  involvement, supporting consideration of hemispherotomy.
- Perisylvian MCD (malformation of cortical development): ESI source maps overlapping with the
  eloquent perisylvian cortex raise surgical risk flags early, prompting eloquent cortex mapping
  via fMRI or TMS before any invasive evaluation.

**Spatial resolution note:** MEG absolute spatial resolution is approximately 5–10 mm; EEG is
generally worse. This means an ESI "focus" may overlap with several distinct anatomical
structures. Clinicians using ESI in research should not report localization precision better
than the method supports. Relative comparisons (e.g., lateralization — left vs. right temporal)
are more robust than absolute centimeter-scale localization.
[CITATION NEEDED: ESI spatial resolution benchmarks against SEEG ground truth,
e.g., Plummer et al., 2008, Clin Neurophysiol]

---

### Step 4: Standardize Source Maps with Baseline Normalization

**Clinical relevance:** Z-score normalization of source maps is the step that makes multi-
patient comparison possible — a prerequisite for any group-level epilepsy research. In a
clinical cohort study examining network topology differences between good and poor surgical
outcome groups, z-scored source maps serve as the normalized input to group analyses.

The requirement for a stable pre-IED baseline is clinically important: in continuous spiking
or status epilepticus conditions, there may be no true "baseline," and the normalization
assumption is violated. This is a methodological limitation researchers must explicitly
acknowledge when analyzing recordings from patients with very frequent IEDs or subclinical
seizure activity.

**Pre-surgical evaluation phase:** Research analysis step; relevant for group-level Phase I
data processing in outcome studies.

**Drug resistance context:** Z-scored source maps of resting-state or IED activity are being
studied as investigational biomarkers of drug-resistant epilepsy network characteristics.
This research is not in clinical use and should not be used to classify individual patients
as drug-resistant; drug resistance classification uses the ILAE 2010 clinical definition.

---

### Step 5: Compute Sources for Single Trials and Average in Source Space

**Clinical relevance:** Single-trial source analysis is the methodological foundation for
connectivity estimation in epilepsy research. The imaging kernel from Step 2 is applied
trial-by-trial (IED-by-IED), producing source time series that capture the trial-to-trial
variability of IED propagation. This variability is not noise — it contains clinically
meaningful information about how epileptic activity spreads across the network.

Research on IED propagation dynamics using single-trial source analysis has shown that the
direction and speed of IED propagation varies across events and may differ between patients
who achieve seizure freedom after surgery versus those who do not.
[CITATION NEEDED: IED propagation variability and surgery outcome, e.g., Mégevand et al.,
Epilepsia]

Averaging *after* computing single-trial sources (rather than averaging sensor data first)
enables:
- Connectivity analysis between source-space time series (the input to Tutorial 24
  time-frequency and future connectivity tutorials)
- Detection of induced (non-phase-locked) oscillatory components that are cancelled by
  sensor-space averaging
- Trial-by-trial tracking of propagation patterns

**Pre-surgical evaluation phase:** Research — Phase I extended analysis; single-trial source
data feeds directly into connectivity pipelines.

**Syndrome-specific notes:**
- FLE: given the rapid propagation characteristic of frontal seizures, single-trial source
  analysis may capture the earliest ictal onset before propagation obscures the picture.
- TLE with bilateral IEDs: single-trial analysis can help quantify the fraction of IEDs that
  are ipsilateral vs. contralateral, providing lateralization evidence that supports or
  challenges scalp EEG-based lateralization.

---

### Step 6: Evaluate Source Model Quality

**Clinical relevance:** In epilepsy source imaging, a poor-fitting head model is a significant
source of localization error. Individual patients may have:
- Post-surgical skull defects (craniotomy) that alter current flow
- Hydrocephalus or large CSF spaces affecting conductivity
- Cortical dysplasia regions where cortical geometry deviates from the template MRI

Evaluating residuals (the difference between observed scalp data and the scalp projection of
the estimated sources) provides an objective metric of how well the head model and source
model account for the recorded activity. A large residual at IED peak latency suggests the
source model is not capturing the primary generator — which should prompt revisiting the head
model, electrode co-registration, or algorithm choice.

**Pre-surgical evaluation phase:** Quality control step applicable at both Phase I and Phase II
(SEEG electrode forward model validation).

**Important caveat:** A small residual does not guarantee correct localization. The inverse
problem is ill-posed — many source configurations can produce the same scalp topography.
Model evaluation checks internal consistency but cannot confirm anatomical accuracy.

---

### Step 7: Configure Advanced Minimum Norm Options

**Clinical relevance:** Regularization is the parameter that most directly controls the
trade-off between depth sensitivity and spatial specificity in epilepsy source imaging.

- **Under-regularization (lambda too small):** The solution overfits noise, producing
  spurious focal activations. In a pre-surgical context, a spurious source map could
  misdirect SEEG electrode placement.
- **Over-regularization (lambda too large):** The solution is spatially smeared, merging
  distinct generators into a single broad activation. A patient with two separate foci could
  appear to have one, again misleading surgical planning.

The default SNR amplitude of 3 (power SNR = 9) is appropriate for averaged evoked responses
in normal-SNR conditions. For IED analysis in epilepsy:
- IEDs typically have high SNR (they are large-amplitude events); a higher SNR value (e.g., 5–10)
  may produce sharper maps. [UNCERTAIN: optimal SNR parameter for IED source estimation — no
  single consensus value in the literature]
- Seizure data has lower SNR due to muscle artifact; a lower SNR value (e.g., 1–2) may be
  more appropriate for ictal source analysis.

Regularization of the noise covariance matrix is especially important when using a short
baseline recording (common in epilepsy monitoring where baseline-free periods are rare).
Ledoit-Wolf shrinkage is theoretically superior in this regime but is labeled as "under testing"
in Brainstorm and should be used with caution in research pipelines.

**Pre-surgical evaluation phase:** Phase I parameter optimization; requires domain expertise
to tune appropriately for epilepsy data.

**Syndrome-specific notes — depth bias and TLE:**
The L2 minimum norm intrinsically biases toward superficial sources. The hippocampus, the
most common epileptic focus in TLE (often with hippocampal sclerosis), is a deep structure.
This depth bias means MN source maps may falsely lateralize deep temporal sources toward
superficial temporal cortex. Researchers using MN for TLE should acknowledge this limitation
explicitly and consider depth-weighted variants or LCMV beamformer as an alternative.

---

### Step 8: Configure and Run LCMV Beamformer

**Clinical relevance:** The LCMV beamformer is increasingly used in epilepsy research for two
clinically motivated applications:

1. **HFO (High-Frequency Oscillation) mapping:** HFOs (ripples 80–250 Hz, fast ripples
   250–500 Hz) are considered among the most specific biomarkers of the SOZ identified to date.
   Research suggests that resecting the HFO-generating zone correlates with better surgical
   outcomes. Beamforming can identify gamma/HFO spatial distributions from scalp MEG that may
   reflect the HFO-generating cortex.
   [CITATION NEEDED: MEG beamformer HFO mapping in epilepsy, e.g., Zijlmans et al., 2017]

2. **Resting-state epileptic network mapping:** LCMV beamforming of resting-state MEG data
   identifies pathological increases in oscillatory power that can delineate the epileptic
   network without requiring IED marking. This is particularly valuable in patients with very
   infrequent or ambiguous IEDs.
   [CITATION NEEDED: resting-state beamformer epileptic network mapping]

The LCMV suppression of correlated sources is a critical limitation in epilepsy:
epileptic networks involve correlated activity between interconnected nodes (e.g., hippocampus
and neocortex in TLE). The beamformer may therefore artificially suppress one node of a
correlated pair, potentially misidentifying the network extent. Researchers should explicitly
test for source correlation effects when interpreting beamformer results in epilepsy studies.

**Pre-surgical evaluation phase:** Phase I (research); particularly relevant for MEG-based
presurgical evaluation where available.

**Syndrome-specific notes:**
- TLE: LCMV with data covariance estimated from the IED period can image hippocampal sources
  with greater depth sensitivity than MN.
- MRI-negative epilepsy: LCMV gamma-band mapping has been studied as a method for identifying
  subtle cortical dysplasias not visible on MRI.
  [CITATION NEEDED: gamma-band LCMV in MRI-negative FCD, e.g., Hillebrand et al.]
- FLE: rapid propagation means the data covariance estimated during seizures reflects a
  mixture of onset and propagation zones; careful time window selection for covariance
  estimation is essential.

---

## Surgery Outcome Evidence Base

**RESEARCH AND EDUCATION ONLY. Individual outcomes vary by center, syndrome, and patient selection.**

Electromagnetic source imaging (ESI) as a presurgical tool has been evaluated in multiple
cohort studies and meta-analyses. Key findings from the research literature:

1. **ESI concordance with resection zone and surgical outcome:**
   Research suggests that when ESI localizes within the eventual resection zone, seizure-free
   outcomes (Engel Class I — completely free or non-disabling auras only) are more likely.
   [CITATION NEEDED: ESI-resection concordance and Engel outcomes, systematic review]

2. **Engel and ILAE outcome scales (defined for reference):**
   - Engel Class I = seizure freedom (Ia: completely free; Ib: non-disabling auras only)
   - Engel Class II = worthwhile improvement; Class III = doubtful improvement; Class IV = no improvement
   - ILAE Scale: 1 = completely seizure free; 2 = ≤3 seizure days/year; 3 = ≥50% reduction;
     4 = <50% to 100% increase; 5 = >100% increase; 6 = death

3. **TLE outcomes with and without ESI in evaluation:**
   Temporal lobe surgery for unilateral hippocampal sclerosis achieves approximately 60–70%
   Engel Class I outcomes at 1 year across reported series.
   [CITATION NEEDED: TLE surgery outcomes meta-analysis, e.g., Josephson et al., Lancet Neurol 2013]
   The incremental contribution of ESI to outcome in TLE is not well established — TLE is
   typically well-lateralized by scalp EEG and MRI alone.

4. **MRI-negative and extra-temporal epilepsy:**
   ESI adds the most value in MRI-negative cases where structural imaging does not guide
   localization. Research reports Engel Class I rates of approximately 50–55% for neocortical
   focal epilepsy overall, lower for MRI-negative subgroups.
   [CITATION NEEDED: MRI-negative epilepsy surgery outcomes, e.g., Téllez-Zenteno et al., 2010]

5. **ESI as part of multimodal Phase I concordance:**
   The standard of care in pre-surgical evaluation is multimodal concordance — not any single
   test. ESI, PET hypometabolism, ictal SPECT, and scalp EEG are evaluated together by the
   multidisciplinary team. No single modality, including ESI, is used in isolation to make
   surgical recommendations.

Seizure freedom after surgery is not equivalent to cure. Epilepsy remains a lifelong condition
and requires ongoing neurological care regardless of surgical outcome.

---

## Drug Resistance Research Context

Drug-resistant epilepsy (DRE) is defined by ILAE 2010 as: *"Failure of adequate trials of two
tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy or
in combination) to achieve sustained seizure freedom."* (Kwan et al., 2010, Lancet Neurol).
Approximately 30% of people with epilepsy develop DRE. [CITATION NEEDED: Kwan et al., 2010,
Lancet Neurol 9:51–58]

Source estimation methods are being studied as *investigational research tools* in the
following DRE contexts:

- **Network topology biomarkers:** Source-space connectivity derived from the imaging kernel
  (Tutorial 22) feeds into graph-theoretic analyses of epileptic network organization.
  Preliminary research suggests DRE is associated with altered network hub structure, but
  these findings are not validated for clinical use and should not be used to predict or
  diagnose drug resistance in individual patients.
  [CITATION NEEDED: source-space network topology in DRE, e.g., Bernhardt et al., 2015]

- **IED source clustering:** Research has investigated whether the spatial dispersion of IED
  source locations (across the irritative zone) predicts drug resistance.
  [CITATION NEEDED: IED source dispersion and DRE]

- **Pre-treatment vs. post-treatment source maps:** Longitudinal ESI studies have examined
  whether source map changes correlate with antiseizure medication response.
  [CITATION NEEDED: longitudinal ESI and ASM response]

All of the above are investigational. Drug resistance classification is a clinical determination
made by the treating epileptologist using the ILAE 2010 criteria, not by a source imaging algorithm.

---

## Ethics Note

**Research vs. clinical use boundary:** The algorithms in this tutorial are implemented in
research software (Brainstorm). When ESI-derived maps are presented to clinical teams, the
research-vs-clinical boundary must be clearly communicated. A source map from a research
pipeline is not equivalent to an FDA-cleared or CE-marked clinical diagnostic output.

**Informed consent for research ESI:** Patients whose EEG/MEG data are analyzed for research
source estimation should be informed that the analysis is for research purposes and will not
directly alter their clinical management unless the findings are reviewed and acted upon by
their clinical team through a standard clinical process.

**Interpretation expertise:** Source maps can be visually compelling but are products of
mathematical regularization that encodes assumptions. Presenting source maps to patients or
families without appropriate context about their limitations (5–10 mm spatial resolution,
depth bias, algorithm dependence) risks overinterpretation and could influence clinical
decisions in ways not supported by the evidence base.

**Equity consideration:** MEG, which provides better spatial resolution for source imaging than
EEG, is available only at specialized centers. Research findings derived predominantly from
MEG cohorts may not generalize to EEG-only ESI pipelines used in lower-resource settings.
This represents a potential equity concern in translating ESI research to broad clinical practice.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary by center, syndrome, and patient selection.**
