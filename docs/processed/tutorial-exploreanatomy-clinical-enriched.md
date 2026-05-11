---
agent: epilepsy-clinician
source_tutorial: exploreanatomy
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 3 — Display the Anatomy

---

> **MEDICAL DISCLAIMER — READ FIRST**
> This document is produced for research and educational purposes only. Nothing in this
> document constitutes clinical advice, a clinical recommendation, or a substitute for
> evaluation by qualified neurologists, epileptologists, or neurosurgeons. Epilepsy
> diagnosis, drug resistance classification, and surgery decisions require full
> multidisciplinary team evaluation. All outcome statistics cited below are from
> published research; individual results vary by center, patient population, syndrome,
> and surgical technique.

---

## Clinical Motivation

The ability to visualize individual patient brain anatomy in three dimensions is not merely
a software exercise — it is foundational to every phase of the pre-surgical epilepsy
evaluation. Before a neurosurgeon places a single SEEG electrode, before a neurologist
interprets a source-localized discharge, and before a neuropsychologist assesses the risk
of post-operative cognitive decline, the treating team must have an accurate, registered,
and jointly interpretable model of that patient's individual brain anatomy.

Tutorial 3 teaches the researcher how to inspect, configure, and verify this anatomical
substrate inside Brainstorm. From a clinical research perspective, the skills developed
here underpin three critical activities:

1. **SEEG electrode targeting and post-implantation localization.** Accurate 3D surface
   models and coordinate-system transformations are required to map SEEG contact positions
   to anatomical labels, sulcal landmarks, and standard-space coordinates (MNI). This
   mapping is what makes multi-patient SEEG research possible.

2. **Lesion and dysplasia localization relative to sulcal anatomy.** Focal cortical
   dysplasia (FCD) and subtle cortical malformations frequently lie within sulcal depths —
   regions that are invisible on standard axial MRI slices but become identifiable when the
   sulcal anatomy is rendered in 3D and the T1 volume is navigated simultaneously. Research
   consistently identifies sulcal-bottom FCD as one of the most challenging lesions to
   detect without dedicated 3D visualization tools.
   [CITATION NEEDED: Barkovich et al. on FCD classification and MRI detectability]

3. **Eloquent cortex identification for surgical risk estimation.** The cortical atlas
   parcellations loaded in this tutorial (Desikan-Killiany, Destrieux) provide the
   anatomical reference frame used to assess whether a proposed resection zone overlaps
   primary motor, sensory, or language cortex. In combination with functional mapping
   (fMRI, TMS, ECoG/SEEG stimulation), atlas-based labeling is the scaffold on which
   surgical risk-benefit analysis is built.
   [EXPERT NOTE: Atlas-based labeling provides population-level anatomical probabilities.
   Individual sulcal variability can be substantial; atlas labels are a guide, not a
   guarantee of functional organization. Clinical eloquent cortex mapping requires direct
   functional methods.]

This tutorial sits at the Phase I / Phase II interface: the anatomical model built here
is used in both the non-invasive evaluation (source localization of scalp EEG discharges
projected onto the individual cortex) and the invasive evaluation (SEEG electrode
trajectory planning and post-implantation contact atlas labeling).

---

## Step-by-Step Clinical Notes

### Step 1: Anatomy Folder and Default Surfaces

**Clinical relevance:** The choice of default cortex surface determines the spatial
granularity at which seizure generators can be localized. In routine pre-surgical research
workflows, a low-resolution surface (approximately 15,000 vertices) balances computational
tractability with anatomical specificity sufficient for regional localization. However,
for fine-grained SEEG contact projection — where the goal is to determine whether a
contact lies within a specific sulcus or gyrus — higher-resolution surfaces may be
required.

The pial surface is the clinically appropriate default for most cortical source
localization because it represents the outer boundary of gray matter, where the epileptic
generator (cortical neurons) is located. The white matter surface places generators
artificially deep; the mid surface is a compromise sometimes used in MEG source modeling.
[EXPERT NOTE: The choice between pial and white matter surfaces affects the estimated
depth and cortical folding geometry of source estimates. For SEEG research involving
deep-sulcal contacts, this choice is non-trivial and should be documented explicitly in
any publication.]

**Pre-surgical evaluation phase:** Phase I and Phase II (foundational setup for both)

**Syndrome-specific notes:**
- Mesial temporal lobe epilepsy (mTLE): The default cortex surface must correctly
  represent the temporal lobe gyral structure to support hippocampal-cortical source
  analysis. For mTLE research, the subcortical surface files (hippocampus, amygdala) are
  equally important as the default cortex.
- Focal cortical dysplasia (FCD): High-resolution surfaces are particularly important
  because FCD lesions are often subtle, sulcal-depth lesions requiring precise anatomical
  mapping. The default low-resolution surface may be insufficient for FCD-specific
  research questions.
  [UNCERTAIN: No published threshold for minimum surface resolution in FCD research
  applications exists in the tutorial source or in standard Brainstorm documentation.]
- MRI-negative epilepsy (MRE): The surface model is the primary anatomical reference
  when no structural lesion is visible. In this population, the accuracy of the
  FreeSurfer reconstruction and its verification (Step 8) is especially critical, since
  source-localized discharges on an incorrectly registered surface would yield misleading
  anatomical labels.

**Drug resistance context:** Surface resolution and atlas choice are not themselves
biomarkers of drug resistance. However, the accuracy of the anatomical model directly
affects the validity of any downstream network-based biomarker research. Investigators
studying structural or functional connectivity correlates of drug-resistant epilepsy
(DRE) should note that DRE is defined by the ILAE 2010 criteria as "failure of adequate
trials of two tolerated, appropriately chosen and used antiseizure drug schedules (whether
as monotherapy or in combination) to achieve sustained seizure freedom" — all
computational biomarker research in this area is investigational and not in clinical use.

---

### Step 2: MRI Viewer — 2D Slice Navigation

**Clinical relevance:** The 2D MRI viewer is where the epilepsy researcher first
encounters the structural correlates of the patient's syndrome. In clinical pre-surgical
evaluation, the T1 MRI is reviewed by a neuroradiologist expert in epilepsy for evidence
of hippocampal sclerosis (HS), focal cortical dysplasia (FCD), tumors, vascular
malformations, and other epileptogenic lesions.

In the research context, this step serves two purposes: (1) quality assurance — verifying
that the MRI imported into Brainstorm matches the clinical MRI and has not been corrupted
during processing; and (2) familiarization with the patient's structural anatomy before
proceeding to source localization.

The MIP (Maximum Intensity Projection) mode, while primarily a visualization tool,
can highlight hyperintense structures (e.g., calcified lesions, postoperative changes) that
may be relevant to epilepsy etiology. It is not a substitute for formal radiological review.

**Orientation convention note:** The choice between neurological (left = left) and
radiological (left = right) display conventions is consequential. In SEEG research, where
the lateralization of the epileptogenic zone is a primary scientific question, using a
non-standard orientation without clearly labeling it can introduce errors in reporting.
Brainstorm defaults to neurological orientation; research groups should document their
convention explicitly.

**Pre-surgical evaluation phase:** Phase I (MRI review is part of non-invasive evaluation)

**Syndrome-specific notes:**
- Hippocampal sclerosis (mTLE): The coronal plane is the standard orientation for
  assessing hippocampal volume asymmetry and T2 signal change. Researchers working on mTLE
  should pay particular attention to coronal slices through the hippocampi.
  [CITATION NEEDED: ILAE criteria for hippocampal sclerosis classification on MRI;
  Blumcke et al. classification]
- FCD: Look for transmantle sign (linear hyperintensity extending from cortex to
  ventricle), cortical thickening, and blurring of the gray-white junction. These are
  subtle and may require dedicated sequences beyond standard T1.
  [EXPERT NOTE: Standard T1 MRI has limited sensitivity for FCD Type I and some FCD Type
  II lesions. Research protocols often include FLAIR, double inversion recovery (DIR),
  and quantitative MRI methods not covered in this tutorial.]

---

### Step 3: MRI in 3D — Orthogonal Slice Display

**Clinical relevance:** Three-dimensional orthogonal slice display is the bridge between
flat 2D radiology and the 3D spatial reasoning required for SEEG electrode trajectory
planning. In clinical pre-surgical evaluation, the neurosurgery team uses 3D MRI
reconstruction tools to plan electrode trajectories that avoid vascular structures,
maximize sampling of the hypothesized epileptogenic network, and minimize risk to
eloquent cortex.

In the Brainstorm research context, this display mode allows the researcher to
simultaneously view the spatial relationship between cortical surfaces and the underlying
volumetric MRI, which is essential for verifying that source-localized activity maps onto
a plausible anatomical region.

The interactive repositioning of slice planes (x/y/z keyboard shortcuts or the Resect
panel) mimics the mental manipulation that SEEG planning requires: the ability to think
about brain anatomy in three dimensions simultaneously, not sequentially through axial
stacks.

**Pre-surgical evaluation phase:** Phase I quality control; also supports Phase II SEEG
planning visualization

**Syndrome-specific notes:** The 3D display is particularly informative in neocortical
epilepsy syndromes (frontal lobe epilepsy, parietal lobe epilepsy, occipital lobe
epilepsy) where the relationship between a proposed SEEG trajectory and the local sulcal
anatomy is complex and cannot be assessed from 2D slices alone.

---

### Step 4: Surface Display and Visualization Controls

**Clinical relevance:** The ability to render the cortical surface in 3D with sulcal
depth shading is one of the most clinically meaningful steps in this tutorial. Sulcal
anatomy is the primary reference system for SEEG electrode planning at most expert centers:
electrodes are named and their contacts are described in terms of the gyral and sulcal
regions they traverse.

The sulcal depth map (SulciMap) — displayed when the Sulci toggle is active — provides a
visual encoding of cortical folding that directly corresponds to the anatomical descriptions
used in SEEG implantation reports (e.g., "contact 3 lies within the inferior frontal
sulcus at the junction with the precentral sulcus").

**Eloquent cortex identification:** The surface visualization in combination with atlas
parcellations (Desikan-Killiany, Destrieux) allows the researcher to identify the
approximate location of primary motor cortex (precentral gyrus), primary sensory cortex
(postcentral gyrus), primary auditory cortex (Heschl's gyrus), Broca's area (pars
triangularis, pars opercularis of the inferior frontal gyrus), and Wernicke's area
(posterior superior temporal gyrus / supramarginal gyrus). These labels carry
population-level anatomical probabilities and must be confirmed by functional mapping
methods in clinical practice.

[EXPERT NOTE: The Destrieux atlas, with its inclusion of both gyral and sulcal regions,
is generally preferred over Desikan-Killiany for SEEG contact labeling because SEEG
contacts frequently lie within sulci — regions that are anatomically labeled in Destrieux
but collapsed into adjacent gyral labels in Desikan-Killiany. Research groups should
document their atlas choice clearly.]

The display-only inflation (Smooth parameter) is a visualization convenience and does not
modify source geometry. However, researchers should be aware that inflated displays can
create a misleading sense of the spatial distances between cortical regions; inflated
surfaces compress and expand inter-regional distances in ways that do not reflect true
brain geometry.

**Pre-surgical evaluation phase:** Phase I and Phase II (SEEG planning support)

**Syndrome-specific notes:**
- FCD: Cortical surface irregularities (gyral malformations, cortical thickening) may
  be subtly visible in high-resolution surface renders. Surface curvature maps are
  sensitive to local cortical folding abnormalities.
  [UNCERTAIN: The sensitivity of FreeSurfer surface reconstruction for detecting subtle
  FCD is not established from the tutorial source; literature suggests variable sensitivity
  depending on FCD type and MRI protocol.]
- mTLE: The mesial temporal cortex (parahippocampal gyrus, entorhinal cortex) is
  anatomically complex and its surface representation may be affected by hippocampal
  atrophy. Researchers should inspect this region carefully in patients with known HS.
- FLE (Frontal Lobe Epilepsy): Frontal lobe sulcal anatomy is highly variable across
  individuals, more so than temporal lobe anatomy. Atlas-based labels in the frontal
  lobe should be interpreted with particular caution.
  [CITATION NEEDED: Literature on inter-individual variability of frontal sulcal anatomy
  and its implications for functional localization]

---

### Step 5: Get Coordinates

**Clinical relevance:** This is the most directly clinically applicable step in Tutorial
3 for SEEG research. The Get Coordinates function operationalizes what is one of the most
important steps in the entire SEEG analysis pipeline: mapping electrode contact positions
to anatomical labels in standard space.

In clinical practice and research, after SEEG implantation, the patient undergoes a post-
implantation CT scan (or MRI). This is co-registered with the pre-implantation MRI, and
the coordinates of each electrode contact are extracted. Those coordinates must then be
transformed into MNI space for two purposes:

1. **Atlas-based anatomical labeling:** Determining which brain structure each contact
   samples (e.g., "contact A1 is in the right hippocampus, contacts A2-A4 are in the
   parahippocampal gyrus"). This is the foundation of SEEG semiology analysis and
   connectivity research.

2. **Group-level analysis:** Comparing seizure onset zone locations across patients
   requires a common coordinate space. MNI coordinates enable pooling of SEEG findings
   across subjects, which is essential for research on SEEG-based biomarkers of surgical
   outcome or drug resistance.

The simultaneous display of SCS, MNI, and voxel coordinates in this step reflects the
practical reality that SEEG data analysis requires fluency in multiple coordinate systems:
SEEG software (e.g., implantation planning tools, EEG review software) may use any of
these systems, and conversions between them must be exact to avoid labeling errors.

[EXPERT NOTE: In clinical SEEG workflows, contact localization pipelines (e.g., those
using iEEG.org, MNI SEEG tools, or Brainstorm's own SEEG module in later tutorials) are
highly center-specific. The coordinate extraction method taught here is a manual
verification step; fully automated pipelines exist but their accuracy must be validated
against manual localization. No single pipeline is universally adopted.]

**Pre-surgical evaluation phase:** Phase II (direct SEEG contact localization)

**Syndrome-specific notes:**
- mTLE: Hippocampal contacts must be precisely differentiated from parahippocampal,
  entorhinal, and amygdala contacts — structures that are millimeters apart but have
  distinct electrophysiological and clinical significance.
- MRI-negative epilepsy: In the absence of a visible lesion, atlas-based coordinate
  labeling is the primary method for anatomically characterizing the seizure onset zone.
  The accuracy of the coordinate system and atlas is therefore especially consequential
  in this population.

---

### Step 6: Subcortical Regions — Volume Parcellation (ASEG)

**Clinical relevance:** The ASEG volume parcellation is the structural substrate for
mesial temporal lobe epilepsy research in Brainstorm. The clinical significance of
subcortical structures in epilepsy is well-established:

- **Hippocampus:** Hippocampal sclerosis (HS, also called mesial temporal sclerosis) is
  the most common structural cause of drug-resistant focal epilepsy in adults.
  Approximately 60-70% of patients with HS who undergo temporal lobe surgery achieve
  Engel Class I outcome (seizure freedom) at one year, though this varies by series and
  patient selection.
  [CITATION NEEDED: Wiebe et al. (2001). A randomized controlled trial of surgery for
  temporal-lobe epilepsy. NEJM. — this RCT established Level 1 evidence for TLE surgery]
  [EXPERT NOTE: Engel Classification — Class I = seizure freedom (Ia: completely free;
  Ib: non-disabling auras only); Class II = worthwhile improvement; Class III = doubtful
  improvement; Class IV = no improvement. ILAE Outcome Scale 1 = completely seizure free;
  Scale 2 = ≤3 seizure days/year. These scales must be applied by clinicians with full
  clinical context; they are described here for research framing only.]

- **Amygdala:** The amygdala is a common site of seizure propagation in mTLE and may be
  independently epileptogenic. Amygdala enlargement has been reported as a distinct MRI
  finding associated with epilepsy.
  [CITATION NEEDED: Bartolomei et al. on amygdala epilepsy]

- **Thalamus:** The thalamus plays a central role in seizure propagation and
  generalization. Thalamo-cortical network connectivity is an active area of research in
  both focal and generalized epilepsies. SEEG implantation targeting the thalamus
  (particularly the anterior nucleus and pulvinar) is performed at specialized centers
  investigating network epilepsy.
  [CITATION NEEDED: Schmitt et al. or Steriade et al. on thalamocortical networks in
  epilepsy]

The ability to overlay ASEG labels on the T1 MRI and navigate interactively while reading
structure names is the research analog of the neuroradiologist's region-by-region review
of the MRI scan. This step confirms that FreeSurfer's automated segmentation has correctly
identified these structures in the individual patient — a prerequisite for any subsequent
volume-based source analysis or subcortical connectivity research.

**Pre-surgical evaluation phase:** Phase I (structural MRI interpretation support) and
Phase II (target identification for SEEG implantation)

**Syndrome-specific notes:**
- mTLE: Bilateral hippocampal assessment is mandatory. In patients with HS, the
  contralateral hippocampus frequently shows subtle atrophy that may affect cognitive
  outcome after resection. Research on bilateral hippocampal function requires accurate
  segmentation of both hippocampi.
- Thalamic/network epilepsies: For research on thalamo-cortical networks, correct ASEG
  labeling of thalamic subnuclei is important. Standard ASEG provides whole-thalamus
  segmentation; thalamic subfield segmentation requires additional processing.
  [EXPERT NOTE: FreeSurfer 7 introduced dedicated hippocampal subfield and thalamic
  nuclei segmentation modules (bayesian segmentation) that provide finer granularity than
  standard ASEG. These are not covered in Tutorial 3 but are highly relevant for mTLE
  and network epilepsy research.]

**Drug resistance context:** The ASEG hippocampal volume is used in some research
pipelines as a feature for drug resistance prediction (investigational, not in clinical
use). Hippocampal atrophy as measured by volumetry correlates with but does not predict
individual drug resistance status. Any such research must be clearly framed as
investigational per ILAE 2010 drug resistance definition criteria.

---

### Step 7: Subcortical Regions — Surface Tesselation

**Clinical relevance:** The 3D surface representations of subcortical structures —
particularly the hippocampus, amygdala, and thalamus — enable a qualitatively different
type of spatial reasoning compared to slice-by-slice MRI review. When SEEG electrodes
are displayed alongside 3D subcortical surface meshes, the spatial relationship between
electrode contacts and the target structure becomes immediately interpretable:

- Is contact A3 inside the hippocampus proper or does it overlie the parahippocampal
  gyrus?
- Does the SEEG trajectory traverse the amygdala or pass adjacent to it?
- What is the spatial relationship between the seizure onset contact and the boundary
  of hippocampal sclerosis?

These are research questions of direct clinical relevance that cannot be answered by
looking at electrode coordinates alone.

The subcortical surface meshes also serve as source model components in deep source
analysis: they define the spatial extent of subcortical regions available as source
candidates in volume-based source estimation pipelines (see later tutorials on deep
source modeling).

[EXPERT NOTE: SEEG implantation strategy at most expert centers explicitly targets
identified structures from the electroclinical hypothesis. A typical mesial temporal
hypothesis may involve trajectories sampling the hippocampal head, body, and tail; the
amygdala; the entorhinal cortex; the parahippocampal gyrus; and the temporal neocortex.
The 3D surface tesselation visualized in this step is the spatial scaffold against which
trajectory planning is validated. However, the Brainstorm tutorial does not cover
trajectory planning software — this visualization is for post-hoc research analysis and
quality assurance, not clinical trajectory planning, which requires dedicated neuronavigation
and planning software.]

**Pre-surgical evaluation phase:** Phase II support (visual verification of SEEG contact
anatomy relative to subcortical structures)

**Syndrome-specific notes:**
- Hemispheric epilepsy (Rasmussen's encephalitis, porencephaly): Progressive atrophy and
  structural reorganization make subcortical surface models particularly important for
  tracking changes across sessions.
- FCD with subcortical extension: Some FCD lesions involve subcortical white matter;
  the distinction between cortical and subcortical involvement has implications for
  surgical planning.

---

### Step 8: MRI/Surface Registration Check

**Clinical relevance:** This is a quality control gate whose clinical importance cannot
be overstated. The entire downstream analysis chain — head model computation, source
estimation, SEEG contact atlas labeling — depends on accurate alignment between the MRI
volume and the cortical surfaces derived from it.

A misregistration of even 2-3 mm between the cortical surface and the MRI gray matter
boundary would mean that:
1. Source estimates localized to a specific vertex would be assigned to the wrong MRI
   voxel, and therefore to the wrong atlas region and the wrong cortical structure.
2. SEEG contacts localized using the MRI volume would be incorrectly assigned to
   surface-based atlas labels.
3. Any connectivity analysis linking SEEG contacts to source-space parcels would
   silently propagate spatial errors throughout all results.

In a research context with patient data, this check should be performed for every new
subject and the result documented. Any misalignment exceeding visual threshold should
trigger re-examination of the FreeSurfer output and the Brainstorm import pipeline.

[CONTENT GAP: No quantitative threshold for acceptable misalignment is specified in
the tutorial source or in the Brainstorm documentation. Published standards for acceptable
MRI-surface co-registration error vary by application; sub-millimeter accuracy is
generally expected for SEEG contact localization research.]
[UNCERTAIN: Whether 1-2 mm is a universally accepted threshold for MRI/surface
misalignment in SEEG contact localization research has not been confirmed from a specific
published reference in this context.]

The tess2mri_interp sparse interpolation matrix computed during this check is also a
critical computational artifact: it is the mathematical bridge used throughout the
pipeline to project between the surface domain (source estimates) and the volume domain
(MRI-registered data). Its accuracy directly determines the fidelity of surface-to-MRI
projections used in visualization and in multi-modal analysis.

**Pre-surgical evaluation phase:** Phase I quality control gate (must pass before
proceeding to any source analysis)

**Syndrome-specific notes:**
- All syndromes: This check is syndrome-agnostic but especially consequential for
  MRI-negative epilepsy, where there is no visible lesion to serve as a visual anchor
  for detecting misregistration errors.
- Post-operative patients: If analyzing post-surgical MRI (e.g., for outcome research),
  resection cavities and tissue loss can affect FreeSurfer reconstruction quality and
  must be inspected carefully.

---

## Surgery Outcome Evidence Base

The anatomical visualization skills taught in Tutorial 3 are foundational to the research
pipelines that investigate surgical outcome. The following evidence base describes the
clinical context; all statistics are from published research and pertain to population
averages, not individual predictions.

**Temporal lobe surgery for hippocampal sclerosis:**
Research suggests approximately 60-70% of patients with unilateral hippocampal sclerosis
who undergo anterior temporal lobectomy achieve Engel Class I (seizure freedom) outcomes
at one to two years post-operatively.
[CITATION NEEDED: Wiebe S et al. (2001). A randomized, controlled trial of surgery for
temporal-lobe epilepsy. New England Journal of Medicine. 345(5):311-318.]
[CITATION NEEDED: Meta-analysis by Engel J Jr et al. or by Jobst BC — systematic review
of temporal lobe surgery outcomes]

**Neocortical focal epilepsy (including MRI-negative):**
Research reports approximately 50-55% Engel Class I outcomes for MRI-positive neocortical
focal epilepsy, with lower rates (approximately 30-40%) for MRI-negative cases.
[CITATION NEEDED: Jobst BC, Cascino GD. (2015). Resective epilepsy surgery for drug-
resistant focal epilepsy: a review. JAMA. 313(3):285-293.]

These outcome statistics underscore why precise anatomical localization — the subject of
Tutorial 3 — is clinically important: the accuracy of the anatomical substrate model
directly affects the validity of the seizure onset zone delineation on which surgical
decisions are ultimately based, in the clinical (not research) domain.

[RESEARCH CONTEXT ONLY — outcome statistics are from published population studies.
Individual outcomes vary by center, patient selection, syndrome, technique, and follow-up
duration. Seizure freedom after surgery is not a cure; epilepsy requires lifelong
management and follow-up.]

---

## Drug Resistance Research Context

**ILAE 2010 Definition of Drug-Resistant Epilepsy (DRE):**
"Failure of adequate trials of two tolerated, appropriately chosen and used antiseizure
drug schedules (whether as monotherapy or in combination) to achieve sustained seizure
freedom."
[CITATION NEEDED: Kwan P et al. (2010). Definition of drug resistant epilepsy: Consensus
proposal by the ad hoc Task Force of the ILAE Commission on Therapeutic Strategies.
Epilepsia. 51(6):1069-1077.]

Approximately 30% of people with epilepsy develop DRE. The anatomical visualization
pipeline described in Tutorial 3 is the substrate for investigational research into
structural and network-based biomarkers of DRE. Specifically:

- **Hippocampal volumetry** (derived from ASEG segmentation viewed in Step 6): Used
  investigationally as a structural biomarker in mTLE. Not in clinical use for DRE
  prediction.
- **Cortical surface area and thickness** (derived from the pial surface configured in
  Step 1 and 4): Used investigationally to characterize FCD and other malformations of
  cortical development associated with DRE. Not in clinical use.
- **Atlas-based network topology** (derived from the parcellation atlases used throughout):
  Research on whether network topology metrics computed from SEEG recordings in specific
  atlas regions predict drug resistance is ongoing and investigational.
  [CITATION NEEDED: Reviews on structural MRI biomarkers in drug-resistant epilepsy]

All such research is clearly investigational, requires external validation, and is not
approved for clinical decision-making regarding drug resistance classification.

---

## Ethics Note

**Research vs. clinical use distinction:** The anatomical visualization tools in Tutorial
3 have both research and clinical implementations. In the clinical setting (actual patient
care), anatomy visualization is performed in certified medical devices with regulatory
approval (neuronavigation systems, clinical PACS). Brainstorm is a research tool; its
outputs should not be used for clinical decisions, including SEEG electrode placement.
Researchers must clearly distinguish between analyses performed for scientific
investigation and any information that might influence clinical care.

**Coordinate system accuracy and patient identity:** SEEG contact localization in MNI
space links electrophysiology data to individual patient anatomy. Researchers handling
such data must comply with applicable data protection regulations (HIPAA in the US,
GDPR in Europe) and institutional ethics requirements. De-identification of MRI data must
be verified before sharing; facial recognition from 3D surface renders is a known
re-identification risk for brain MRI data.
[EXPERT NOTE: FreeSurfer defacing tools (mri_deface) and other de-identification
pipelines should be applied before any sharing of reconstructed MRI volumes or surface
models, particularly in the context of multi-site research.]

**Incidental findings:** Research use of patient MRI data may reveal incidental
structural findings (e.g., previously undetected lesions). Institutional policies on
incidental findings in research MRI must be followed; researchers are not clinicians but
may have obligations to report findings through appropriate channels.

---

## Summary of Clinical Relevance by Step

| Step | Phase | Direct SEEG Relevance | Syndrome Priority |
|------|-------|----------------------|-------------------|
| 1. Default surfaces | I + II | Contact projection accuracy | FCD, MRE |
| 2. MRI 2D viewer | I QC | MRI quality verification | HS, FCD |
| 3. MRI 3D display | I + II | Sulcal anatomy for planning | FLE, PLE, OLE |
| 4. Surface display | I + II | Eloquent cortex identification | All focal |
| 5. Get coordinates | II direct | Contact atlas labeling | mTLE, MRE |
| 6. ASEG parcellation | I + II | Subcortical structure review | mTLE, network |
| 7. Subcortical surfaces | II | Contact-to-structure mapping | mTLE, thalamic |
| 8. Registration check | I QC gate | Spatial accuracy validation | All syndromes |

Abbreviations: mTLE = mesial temporal lobe epilepsy; FCD = focal cortical dysplasia;
MRE = MRI-negative epilepsy; FLE = frontal lobe epilepsy; PLE = parietal lobe epilepsy;
OLE = occipital lobe epilepsy; HS = hippocampal sclerosis; QC = quality control.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
**Epilepsy treatment is a lifelong process; seizure freedom after surgery does not
constitute cure and requires ongoing neurological follow-up.**
