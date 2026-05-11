---
agent: epilepsy-clinician
source_tutorial: importanatomy
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 2 — Import the Subject Anatomy

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**

---

## Clinical Motivation

Importing individual subject anatomy is the foundational step that makes every subsequent
neurophysiological analysis spatially meaningful. In the context of pre-surgical epilepsy
evaluation, this step is not merely a software configuration task — it is the act of anchoring
all electrophysiological findings to the specific, individual brain anatomy of the patient under
investigation.

In clinical practice, the pre-surgical workup for drug-resistant epilepsy (DRE) depends heavily
on localizing the seizure onset zone (SOZ) with precision. Drug-resistant epilepsy is defined by
the International League Against Epilepsy (ILAE) 2010 criteria as "failure of adequate trials of
two tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy
or in combination) to achieve sustained seizure freedom" [CITATION NEEDED: Kwan et al., 2010,
Epilepsia]. Approximately 30% of people with epilepsy develop DRE, and for eligible patients,
resective or ablative surgery offers the best chance of seizure freedom.

The individual MRI anatomy imported in this tutorial step serves two broad purposes in research
and clinical evaluation workflows:

1. **Seizure onset zone localization:** Every EEG, MEG, and SEEG source estimate is expressed
   in the coordinate space of this individual anatomy. An incorrect or low-quality MRI import
   degrades every downstream source localization result.

2. **SEEG implantation planning:** Stereotactic EEG requires planning electrode trajectories
   through the individual patient's anatomy, targeting structures based on the electroclinical
   hypothesis, while avoiding vascular structures and eloquent cortex. The cortical surface
   mesh and subcortical parcellations produced in this step form the anatomical substrate on
   which trajectory planning tools operate.

This tutorial maps to Phase I (non-invasive pre-surgical evaluation) and the bridge to Phase II
(invasive SEEG/ECoG evaluation). It is relevant to research workflows at both phases.

---

## Step-by-Step Clinical Notes

### Step 1: Create a New Subject

**Clinical relevance:** In a research pipeline mirroring clinical practice, each subject entry
represents a patient or research participant with a unique anatomical profile. No two patients
have identical brain anatomy — a point of critical importance in epilepsy, where pathological
anatomy (hippocampal sclerosis, focal cortical dysplasia, heterotopia, polymicrogyria) is often
the very structure being investigated. The subject container enforces that anatomical and
functional data from one individual are never conflated with another.

**Pre-surgical evaluation phase:** Applies across all phases — Phase I (non-invasive) and
Phase II (invasive SEEG/ECoG) both require an individual subject anatomy record.

**Syndrome-specific notes:** In all focal epilepsy syndromes (TLE, FLE, FCD-related epilepsy,
hemispheric epilepsy), the individual anatomy is clinically mandatory. For MRI-negative epilepsy
— where no lesion is visible on standard sequences — individual anatomy is especially important
because subtle cortical abnormalities may only be detectable through morphometric analysis of
the individual's own cortical surface, not through comparison against a template.

**Drug resistance context:** Research on biomarkers of drug-resistant epilepsy includes
voxel-based morphometry, cortical thickness analysis, and structural network topology. All of
these require individual subject anatomy as the starting point. These approaches are
investigational and not in clinical use for DRE classification.
[EXPERT NOTE: Automated morphometric markers of FCD (e.g., junction maps, extension maps) require
high-quality individual T1 MRI import as their input; errors introduced at this step propagate
into all morphometric biomarker analyses.]

---

### Step 2: Import the FreeSurfer Anatomy Folder

**Clinical relevance:** FreeSurfer reconstructs the individual patient's cortical surface from
the T1 MRI. This surface defines the source space: the set of locations where neural generators
can be estimated from scalp EEG, MEG, or SEEG. In epilepsy research, the spatial precision of
seizure onset zone mapping — and of interictal spike source estimation — is directly bounded by
the quality of this cortical mesh.

The ASEG subcortical parcellation is of particular clinical relevance in:
- Temporal lobe epilepsy (TLE): hippocampal and amygdalar volumes and shapes are analyzed for
  evidence of hippocampal sclerosis (HS), the most common surgically remediable epilepsy lesion.
- Focal cortical dysplasia (FCD): subcortical extension of dysplastic tissue is a key
  pathological feature of FCD Type IIb.
- Periventricular heterotopia: subcortical gray matter bands require volumetric segmentation
  to characterize their extent.

**Pre-surgical evaluation phase:** Phase I (non-invasive). The cortical mesh produced here
is used for scalp EEG source modeling, MEG dipole fitting, and EEG-fMRI analysis — all
Phase I tools. It is then reused in Phase II analysis (SEEG source localization, SEEG-MEG
comparison).

**Syndrome-specific notes:**

- **TLE with hippocampal sclerosis:** FreeSurfer's hippocampal subfield segmentation (available
  as an extension) can quantify volume loss in CA1, CA3, CA4, and subiculum — structures
  relevant to surgical target definition in temporal lobectomy. Standard FreeSurfer import
  provides the whole-hippocampus volumetric label via ASEG.
  [UNCERTAIN: Brainstorm's tutorial does not specify whether FreeSurfer hippocampal subfield
  outputs are directly importable; this requires verification against Brainstorm documentation.]

- **Focal Cortical Dysplasia (FCD):** FCD lesions are notoriously difficult to detect on
  standard T1 MRI. They may appear as subtle focal cortical thickening, blurring of the
  gray-white matter junction, or transmantle sign (a linear hypointensity extending toward the
  ventricle). High-resolution T1 with isotropic 1mm voxels and dedicated FCD post-processing
  (e.g., morphometric analysis using the individual FreeSurfer surface) is the standard research
  approach. The cortex mesh from this step is the anatomical substrate for FCD detection
  algorithms.
  [EXPERT NOTE: FCD detection sensitivity on standard 1.5T MRI is reported at approximately
  60-70%, rising to 80%+ with 3T and post-processing morphometric analysis in research settings.
  These figures are from research series and should not be interpreted as clinical performance
  guarantees. CITATION NEEDED: Bernasconi et al., systematic review of MRI in FCD.]

- **MRI-negative epilepsy (MRE):** When standard MRI is reported as negative, individual
  cortical surface morphometry (cortical thickness, sulcal depth, gyrification index) may reveal
  subtle FCD. This requires the individual FreeSurfer surface — a group template cannot detect
  individual subtle abnormalities.
  [EXPERT NOTE: Source imaging in MRI-negative epilepsy using individually reconstructed cortical
  surfaces is an active research area. Studies report that source imaging combined with
  morphometric MRI analysis improves concordance with SEEG findings in MRI-negative patients.
  CITATION NEEDED: Brodbeck et al., 2011; Beniczky et al., systematic reviews.]

- **Hemispheric epilepsy (Rasmussen encephalitis, porencephaly):** Patients with atrophic or
  dysplastic hemispheres may have severely abnormal cortical surfaces that challenge automated
  FreeSurfer segmentation. Manual correction of cortical surfaces may be necessary, and
  researchers should flag results from automated segmentation in structurally abnormal brains
  as potentially unreliable.
  [UNCERTAIN: Brainstorm's handling of severely asymmetric hemispheric anatomy (e.g., post-
  hemispherotomy) is not documented in the tutorial source material.]

**Cortex surface vertex count — clinical research implications:**
The default 15,000-vertex downsampled mesh balances spatial resolution against computational
load. For source localization in the context of SEEG electrode contact mapping, higher vertex
counts (e.g., 75,000) provide finer spatial sampling of the cortical surface and may improve
the correspondence between estimated source locations and actual electrode contact positions.
For group-level analyses, lower counts reduce computational burden.
[EXPERT NOTE: The relationship between vertex count and source localization accuracy in SEEG-
validated datasets has not been systematically benchmarked in the Brainstorm tutorial materials.
Researchers should treat the 15,000 default as a starting point, not a validated clinical
parameter.]

**Drug resistance context:** Cortical surface morphometry as a biomarker of drug-resistant
epilepsy is an investigational research area. Published studies report that patients with drug-
resistant TLE show progressive cortical thinning in regions beyond the hippocampus, potentially
reflecting an epileptic network effect. These findings are from research cohorts; morphometric
markers are not in clinical use for DRE classification.
[CITATION NEEDED: Bernhardt et al., cortical thinning in TLE, research series.]

---

### Step 3: Set Fiducial Points in MRI Viewer

**Clinical relevance:** Fiducial point placement is the step that bridges the anatomical MRI
coordinate space to the electrophysiology coordinate space. In a SEEG or scalp EEG research
pipeline, the accuracy of fiducial registration determines how precisely the estimated neural
sources correspond to actual brain structures. Misregistration by even 5mm can shift a
localized source from sulcus to gyrus — a difference that may be clinically meaningful when
comparing source estimates to SEEG contact positions.

In a clinical SEEG workflow, the accuracy analog is the registration between the pre-implant
MRI and the post-implant CT used for electrode localization. The concepts are directly
parallel: any coordinate mismatch translates to spatial uncertainty in interpreting which
anatomical structure an electrode contact is recording from.

**Pre-surgical evaluation phase:** Phase I (non-invasive). Fiducial placement is required
before any source localization can be performed. In Phase II, the same subject anatomy — with
correctly placed fiducials — is used to map SEEG contact positions onto the cortical surface.

**Syndrome-specific notes:** Fiducial accuracy is uniformly important across all syndromes.
It is particularly consequential in:

- **FLE (Frontal Lobe Epilepsy):** Frontal seizures often propagate rapidly, making source
  localization challenging. Precise fiducial registration is necessary to distinguish frontal
  seizure onset from propagated activity in adjacent frontal regions (e.g., premotor vs.
  prefrontal vs. cingulate).

- **MRI-negative epilepsy:** When no visible lesion anchors the surgical hypothesis,
  source imaging becomes the primary localizing tool. Fiducial accuracy is therefore a
  critical determinant of whether non-invasive localization can guide SEEG implantation.

**Anatomical landmark specificity:**
The preauricular points (LPA, RPA) are a known source of inter-rater variability. Different
observers may place these points at the tragus, the anterior intertragal notch, or the helix
root — locations separated by up to 10-15mm. For research protocols requiring high spatial
precision, standardized photographic or tactile landmark definitions should be adopted and
documented.
[EXPERT NOTE: Some MEG centers use Polhemus digitization of additional head-surface points to
reduce the impact of fiducial placement variability; this approach is not addressed in the
Brainstorm tutorial but is relevant for multi-site epilepsy research.]

**Drug resistance context:** Not directly relevant at this step.

---

### Step 4: Compute MNI Normalization

**Clinical relevance:** MNI normalization situates the individual patient's anatomy within the
shared coordinate space of the neuroimaging literature and clinical atlases. This enables two
categories of clinically motivated analysis:

1. **Reporting seizure onset zone locations in standard coordinates:** Published surgical
   outcome studies and SEEG series report SOZ locations in MNI coordinates (or Talairach),
   allowing comparison between centers and across cohorts. Reporting individual patient source
   estimates in MNI space is standard practice in research publications on surgical outcome
   prediction.

2. **Atlas-based parcellation of source localization results:** Automated atlases (AAL,
   Desikan-Killiany, Destrieux) are defined in MNI space. Mapping source estimates onto these
   atlases enables region-of-interest analyses and facilitates between-subject connectivity
   comparisons in group-level epilepsy network studies.

**Pre-surgical evaluation phase:** Phase I research workflows (group-level source analysis,
normative connectivity comparison). Also supports Phase II analysis by enabling SEEG-SOZ
coordinates to be expressed in a standardized space for comparison with surgical outcome
literature.

**Syndrome-specific notes:**

- **TLE:** MNI normalization enables localization of hippocampal and parahippocampal source
  estimates relative to published TLE SOZ coordinates. Research series consistently report SOZ
  locations in MNI space for reproducibility.

- **FCD:** Lesion coordinates in MNI space allow comparison with published FCD location
  databases (e.g., the MNI FCD atlas, MELD project datasets).
  [CITATION NEEDED: Adler et al., MELD FCD lesion detection, 2022.]

- **Group-level drug resistance research:** Comparing epileptic network topology across
  patients in a drug-resistant epilepsy cohort requires a common spatial reference — MNI
  space provides this. Network analyses based on MNI-normalized anatomy are foundational to
  this investigational research area.

**Individual anatomy vs. template — a critical clinical research distinction:**

This is perhaps the most important clinical concept in this tutorial. Using a group-average
template (e.g., the MNI ICBM152 brain) as a substitute for individual anatomy introduces
spatial errors of variable and often unknown magnitude. In healthy controls, MNI registration
achieves millimeter-level accuracy for gyral landmarks. In patients with structural
epilepsy (hippocampal sclerosis, FCD, cortical malformations, prior resections, atrophy),
template registration accuracy is degraded by the very pathology being studied.

The implications are direct:
- Source estimates performed on a template rather than individual anatomy conflate
  registration error with source localization error.
- For SEEG research pipelines, individual anatomy is mandatory; template-based source
  localization is not an acceptable substitute for patient-level electrode localization.
- For group-level analyses, individual MNI normalization (as performed in this step) is the
  appropriate approach: each subject's individual anatomy is registered to MNI, preserving
  individual variability while enabling group comparison.

[EXPERT NOTE: Non-linear MNI normalization (SPM12 segment method) generally outperforms affine
normalization (maff8) in regions with complex sulcal morphology or subtle structural
abnormalities. For research applications involving FCD detection or morphometric analysis,
non-linear normalization is recommended. The maff8 affine method implemented in this tutorial
is appropriate for typical epilepsy research source localization workflows.]

**Drug resistance context:** MNI normalization enables group-level comparisons of structural
and functional connectivity in drug-resistant epilepsy cohorts. Published research on
network-based biomarkers of DRE relies on MNI-normalized individual anatomies to construct
group connectivity matrices. These are investigational biomarkers without validated clinical
application.
[CITATION NEEDED: Bernhardt et al., network-based predictors of drug resistance, research
series.]

---

## Surgery Outcome Evidence Base

**RESEARCH AND EDUCATION ONLY. Outcome statistics are from published research series and vary
by center, patient selection, surgical technique, and follow-up duration. Individual patient
outcomes cannot be predicted from these figures.**

The quality of individual MRI anatomy import, as performed in this tutorial, influences
research outcomes in several documented ways:

**Temporal lobe surgery for hippocampal sclerosis:**
Research series report approximately 60-70% Engel Class I outcomes at one year following
anterior temporal lobectomy for unilateral hippocampal sclerosis.
(Engel Class I = seizure freedom; Class Ia = completely seizure-free since surgery.)
[CITATION NEEDED: meta-analyses of TLE surgery outcomes; Wiebe et al., 2001, NEJM,
randomized trial of temporal lobe surgery.]

Individual cortical surface quality affects whether subtle pathology co-localizing with the
known MRI lesion is detected, potentially influencing the extent of resection and outcome.

**MRI-negative focal epilepsy:**
Research series report approximately 50% Engel Class I outcomes at one year for MRI-negative
resective surgery, compared to 60-70% for MRI-positive cases.
[CITATION NEEDED: Bien et al.; systematic reviews of MRI-negative epilepsy surgery outcomes.]
High-quality individual anatomy import is foundational to the morphometric and source imaging
approaches that may improve lesion detection and surgical planning in MRI-negative epilepsy.

**ILAE Outcome Scale note:**
The ILAE Outcome Scale is an alternative to Engel: Scale 1 = completely seizure-free;
Scale 2 = seizure days per year reduced to three or fewer; Scale 3 = 50% or greater reduction
in seizure days; Scale 4 = less than 50% reduction to 100% increase; Scale 5 = greater than
100% increase in seizure frequency; Scale 6 = death. Both scales are used in the published
literature; cross-study comparison requires attention to which scale is reported.

**Important caveat:** Seizure freedom following surgery should not be equated with cure.
Epilepsy requires long-term monitoring; late seizure recurrence is documented in all surgical
series, and antiseizure medications are often continued post-operatively for variable periods
depending on clinical judgment.

---

## Drug Resistance Research Context

Individual MRI anatomy is the starting substrate for several investigational biomarker
approaches to drug-resistant epilepsy:

1. **Voxel-based morphometry (VBM):** Group-level comparison of gray matter density between
   drug-resistant and drug-responsive patients, normalized to MNI space. Requires high-quality
   individual T1 MRI import and normalization. Investigational; not in clinical use.

2. **Cortical thickness analysis:** FreeSurfer-derived cortical thickness maps (importable
   via the "FreeSurfer + cortical thickness" option in this tutorial) are used to investigate
   progressive cortical changes associated with DRE. Investigational.

3. **Structural network topology:** White matter tractography and cortical parcellation
   (derived from the anatomy imported here) inform structural connectivity networks. Research
   suggests that network topology features (e.g., hub disruption, clustering coefficient
   changes) may differ between drug-resistant and drug-responsive patients.
   [CITATION NEEDED: topic: structural network biomarkers of DRE.]

All of the above are research and investigational approaches. The ILAE 2010 definition of drug
resistance is based on clinical response to antiseizure medications — none of these biomarkers
are part of the validated clinical DRE classification process.

---

## Ethics Note

Several ethical considerations are relevant to the use of individual patient anatomy in
neuroimaging research:

**Data identifiability:** T1 MRI volumes are considered identifiable data under most privacy
frameworks (HIPAA, GDPR, Canadian PIPEDA) because facial features allow potential
re-identification. Brainstorm stores MRI data locally; researchers must ensure that data
management practices comply with institutional ethics approval and applicable privacy law.
De-facing or defacing T1 volumes before sharing is standard practice in multi-site research.
[EXPERT NOTE: Brainstorm's tutorial dataset uses a de-identified sample; researchers using
clinical patient data must obtain appropriate informed consent and ethics approval before
importing and analyzing individual anatomy.]

**Individual anatomy vs. template in published reports:** Research papers that use group
templates as a proxy for individual anatomy in source localization studies should acknowledge
this as a limitation. Template-based analyses may systematically mislocalize sources in
patients with structural abnormalities.

**Incidental findings:** Processing individual patient MRI may reveal incidental anatomical
findings (e.g., unexpected cortical abnormalities, vascular anomalies). Research protocols
should have a documented plan for communicating potentially clinically significant incidental
findings to participants or their treating physicians, consistent with ethical guidelines.

**SEEG planning safety context:** While Brainstorm is a research tool, its cortical surface
models and source localization outputs are sometimes used to inform SEEG implantation planning
in a research context. Any use of Brainstorm outputs to inform clinical SEEG planning must
occur under the oversight of a qualified multidisciplinary epilepsy team, and such use is
outside the scope of what the Brainstorm software itself warrants or supports.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary substantially.**
