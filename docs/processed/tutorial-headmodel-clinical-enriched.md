---
agent: epilepsy-clinician
source_tutorial: headmodel
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 20 — Head Modeling

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**All content below is intended for researchers and educators studying computational epilepsy methods.
Nothing in this document constitutes a clinical recommendation. Epilepsy diagnosis and surgical
planning require evaluation by qualified multidisciplinary teams including epileptologists,
neurosurgeons, neuropsychologists, and neuroradiologists.**

---

## Clinical Motivation

The head model — also called the forward model or leadfield matrix — is the mathematical
foundation on which all source-level brain imaging depends. In the context of epilepsy
research and pre-surgical evaluation, this matters for a single, high-stakes reason: without
an accurate head model, the computed location of the seizure onset zone (SOZ) or
interictal epileptiform discharge (IED) generator will be wrong, potentially by centimeters.

In clinical practice, Phase I pre-surgical evaluation for drug-resistant epilepsy routinely
includes non-invasive source imaging modalities: MEG magnetic source imaging (MSI), high-density
EEG source analysis, and EEG-correlated fMRI. All of these modalities ultimately depend on
solving the electromagnetic inverse problem, which is impossible without a forward model.

**Drug Resistance Context (ILAE 2010 Definition):**
Drug-resistant epilepsy (DRE) is defined as "failure of adequate trials of two tolerated,
appropriately chosen and used antiseizure drug schedules (whether as monotherapy or in
combination) to achieve sustained seizure freedom." Approximately 30% of people with epilepsy
develop DRE. [CITATION NEEDED: Kwan P et al. (2010). Definition of drug resistant epilepsy.
Epilepsia.] For patients with DRE, surgical evaluation becomes the next step, and source
localization quality directly affects whether surgery is offered and where the resection target
is proposed. All source imaging in this context is investigational and research-grade; it does
not replace the multidisciplinary epilepsy surgery evaluation.

**Where Head Modeling Fits in the Pre-Surgical Workflow:**

```
Phase I (Non-Invasive) Evaluation:
  Long-term Video-EEG → High-density scalp EEG → [HEAD MODEL] → EEG source imaging
  MEG / MSI            → MEG sensor data       → [HEAD MODEL] → Dipole / distributed source maps
  MRI (structural)     → Co-registration        → [HEAD MODEL] → Anatomically constrained sources

Phase II (Invasive) Evaluation (when Phase I is inconclusive or discordant):
  SEEG implantation    → Intracranial EEG       → [HEAD MODEL] → SEEG contact-to-source mapping
```

The quality of the head model propagates through every downstream analysis. A poorly
fitted forward model introduces systematic bias in source localization that cannot be
corrected by better inverse solvers.

---

## Step-by-Step Clinical Notes

### Step 1: Understand Why Source Estimation is Needed

**Clinical relevance:** The fundamental problem in scalp EEG and MEG epilepsy monitoring
is that sensor-level signals are inherently non-specific about anatomy. A spike on an
electrode at a given scalp location is not co-located with the brain source; it reflects
a complex spatial smearing of underlying source activity through skull, CSF, and scalp.
For epilepsy research, the question is always: where in the brain is the generator? This
requires solving the inverse problem, and the inverse problem is unsolvable without the
forward model.

In clinical practice, the hypothesis about seizure onset zone location drives the decision
to proceed to Phase II invasive evaluation. Source localization quality from Phase I tools
(EEG source imaging, MEG) directly influences the design of the SEEG implantation. If the
source image is inaccurate due to a poor head model, the SEEG electrode placement hypothesis
may be wrong, increasing the risk of a non-diagnostic SEEG study.

**Pre-surgical evaluation phase:** Phase I (non-invasive) and Phase II (SEEG planning)

**Syndrome-specific notes:**
- Temporal Lobe Epilepsy (TLE): Source imaging is moderately reliable for lateral temporal
  and neocortical TLE. Mesial TLE with hippocampal sclerosis may have low-amplitude scalp
  signals that are challenging to localize.
- Frontal Lobe Epilepsy (FLE): Rapid propagation and nocturnal semiology make ictal source
  localization difficult; interictal IED source mapping is more reliable.
- MRI-negative epilepsy: Source localization is most clinically consequential here, as there
  is no structural landmark; a good head model is especially critical.
- Focal Cortical Dysplasia (FCD): High-frequency oscillations (HFOs) and low-amplitude
  discharges may require both excellent forward models and high-density electrode coverage
  to resolve.

**Drug resistance context:** Research suggests that for patients with MRI-negative DRE,
MEG source imaging combined with high-density EEG can help identify a candidate seizure onset
zone that guides SEEG implantation. [CITATION NEEDED: Bagic AI et al. (2011). American Clinical
MEG Society (ACMEGS) clinical practice guideline (1): Recording and analysis of spontaneous
cerebral activity. Journal of Clinical Neurophysiology.] This is investigational and requires
validation within each center's multidisciplinary workflow.

---

### Step 2: Understand MEG/EEG Signal Origins and Source Models

**Clinical relevance:** The choice between distributed source models and equivalent current
dipole (ECD) fitting reflects different clinical questions:

- **Equivalent current dipole fitting** (single or small number of dipoles): Best suited to
  focal, spatially compact generators. Commonly used in MEG spike dipole mapping for surgical
  planning research. A tight cluster of dipoles in one region is interpreted as supporting
  focal epilepsy from that region. [CITATION NEEDED: Stefan H et al. (2003). Magnetoencephalography
  in epilepsy: clinical value of different processing approaches. NeuroImage.]

- **Distributed source models** (Brainstorm default — cortex surface with ~15,000 vertices):
  Better suited to situations where the generator extent is unknown or the source is diffuse.
  In epilepsy, distributed models are used for:
  - Mapping the full extent of a dysplastic region
  - Characterizing propagation networks during a seizure
  - Estimating sources across multiple IED clusters simultaneously

The cortical surface constraint (one dipole perpendicular to the cortical mantle per vertex)
is physiologically motivated: pyramidal neurons, the primary generators of EEG/MEG signals,
are oriented perpendicular to the cortical surface. This constraint reduces the mathematical
degrees of freedom and is appropriate when individual MRI anatomy is available.

**Pre-surgical evaluation phase:** Phase I

**Syndrome-specific notes:** For FCD, the dysplastic cortex may have abnormal laminar
organization and thus abnormal dipole orientations. The surface-constrained model may
introduce bias in these cases; unconstrained or volume source models may be preferable.
[EXPERT NOTE: This is a known limitation in the field; practice varies by center.]

**Drug resistance context:** Volume source models are sometimes preferred in DRE cases
with periventricular or subcortical generator hypotheses (e.g., periventricular nodular
heterotopia), where the cortical surface constraint places dipoles in the wrong anatomical
compartment. [CITATION NEEDED: topic — subcortical source modeling in epilepsy]

---

### Step 3: Understand the Forward Model (Leadfield Matrix)

**Clinical relevance:** The leadfield matrix G encodes the physics of volume conduction
through the head. Every source localization algorithm — whether dipole fitting, beamformer,
minimum norm, or LORETA — multiplies or inverts this matrix. The accuracy of source
localization is therefore bounded by the accuracy of G.

Key tissue properties that determine G:
- **Skull conductivity:** The skull is the primary obstacle to current flow from brain to
  scalp. Skull thickness and conductivity vary substantially between individuals, and even
  more so in post-surgical patients. An incorrect skull conductivity assumption can produce
  localization errors of 1–2 cm in EEG source analysis. [CITATION NEEDED: Gonçalves SI et al.
  (2003). In vivo measurement of the brain and skull resistivities using an EIT-based method
  and realistic models for the head. IEEE Transactions on Biomedical Engineering.]
- **CSF conductivity:** CSF is highly conductive and acts as a current blurring layer. It is
  typically included as a separate compartment in BEM and FEM models.
- **Brain conductivity:** Less variable; usually treated as isotropic and homogeneous in
  standard BEM, though white matter anisotropy (available via DTI-derived FEM) can
  improve accuracy.

**The post-surgical skull defect problem (clinically important):**
After craniotomy or craniectomy for epilepsy surgery, the skull has a bone flap or cranioplasty
mesh that differs fundamentally in conductivity from native skull. Standard three-shell BEM
models assume an intact skull and cannot correctly model current flow through a skull defect.
In patients undergoing repeat evaluation after a prior surgery (e.g., failed resection,
evaluation of a new focus after hemispherotomy), the head model must account for this
structural anomaly. Options include:
- FEM (DUNEuro) with explicit modeling of the surgical defect as a tissue compartment with
  altered conductivity
- Conservative interpretation of source images acknowledging the potential localization bias
- Consulting with a physicist or engineer familiar with forward model customization

[EXPERT NOTE: This is an active research area. No universally accepted protocol exists for
post-surgical EEG source imaging. Individual centers handle this differently. Standard
clinical BEM models applied post-craniectomy may produce systematically displaced source
estimates near the defect.]

**Pre-surgical evaluation phase:** Phase I and relevant to post-surgical re-evaluation

**Syndrome-specific notes:** Rasmussen encephalitis and other hemispheric epilepsies treated
with hemispherotomy involve large structural alterations. Re-evaluation of contralateral
onset or bilateral disease after hemispherotomy requires specialized forward models.

---

### Step 4: Compute Head Model for Run#01

**Clinical relevance:** The choice of forward model method is critically different for
scalp EEG versus SEEG — a distinction with direct implications for epilepsy research:

**Scalp EEG forward modeling:**
- Requires a multi-compartment model distinguishing brain, CSF, skull, and scalp
- OpenMEEG BEM is the minimum standard for research-quality EEG source analysis
- The three-shell BEM (brain / skull / scalp) is used in the majority of clinical MEG/EEG
  source imaging research
- Single-sphere models are insufficient for EEG and should not be used in any source
  localization application intended to inform surgical planning research

**SEEG forward modeling:**
SEEG electrodes are implanted stereotactically within brain parenchyma, white matter, and
sometimes subcortical structures. This creates a fundamentally different forward modeling
problem compared to scalp EEG:

1. **Source-to-sensor distance:** SEEG contacts are millimeters to centimeters from potential
   sources, not centimeters to tens of centimeters as with scalp EEG. This makes the forward
   model highly sensitive to precise electrode localization (requiring post-implantation CT
   co-registered to pre-implantation MRI).

2. **No skull attenuation:** Because the sensing is intracranial, the skull's dominant
   conductivity-barrier effect is absent. The forward model for SEEG is primarily determined
   by brain and CSF conductivity.

3. **Volume conduction in SEEG:** SEEG contacts detect local field potentials with a spatial
   specificity of approximately 3–5 mm radius under normal conditions, far superior to scalp
   EEG. However, large-amplitude discharges (e.g., high-voltage ictal onset) can propagate
   and be detected at distant contacts. The forward model for SEEG source analysis must
   account for this.

4. **OpenMEEG BEM for SEEG in Brainstorm:** The tutorial notes that SEEGMethod = openmeeg.
   This enables computation of the leadfield from brain sources to SEEG contacts using the
   same BEM framework as EEG. This is appropriate for research applications such as mapping
   the cortical sources of SEEG-recorded interictal activity back to the cortical surface,
   or for combining scalp EEG with SEEG in a unified source model.

[EXPERT NOTE: Forward modeling for SEEG is an active research area. Direct use of SEEG
recordings for localization (using the recording electrode positions as part of the analysis
rather than as sensors for a distributed inverse model) is more common clinically. The
Brainstorm BEM approach for SEEG-as-sensors is a research tool, not a standard clinical workflow.]

**Pre-surgical evaluation phase:** Phase I (scalp EEG, MEG); Phase II (SEEG — research context)

**Syndrome-specific notes:**
- MRI-negative epilepsy: Accurate BEM with individual anatomy is particularly critical,
  as there is no structural landmark to fall back on if the source image is imprecise.
- TLE: Standard three-shell BEM is generally adequate; mesial temporal sources are
  challenging regardless of model due to deep location and relatively low scalp SNR.
- FLE: Frontal lobe anatomy includes complex sulcal geometry; surface-constrained models
  with sufficient vertex density (>=15,000) are needed to resolve sources in deep sulci.

---

### Step 5: Verify Head Model — Check Spheres

**Clinical relevance:** Verification of the forward model before source estimation is an
essential quality control step that has no direct clinical equivalent but has a strong
research quality-control analog. In clinical MEG source imaging laboratories, quality
assurance protocols typically include:

- Visual inspection of sensor-anatomy co-registration
- Verification that the head surface reconstruction is complete and accurate
- Confirmation that the BEM surfaces are closed and non-intersecting
- Examination of residual dipole fit errors for calibration sources

The sphere-checking visualization in Brainstorm serves an analogous purpose: ensuring
that the forward model approximation is geometrically reasonable before it is used
downstream. Skipping this step in a research pipeline means localization errors from
forward model failures may go undetected.

**Pre-surgical evaluation phase:** Research quality control — applicable to Phase I pipeline

---

### Step 6: Compute Head Model for Run#02

**Clinical relevance:** The need for separate head models per MEG run due to variable
head position has a clinical analog in longitudinal epilepsy monitoring:

In multi-day MEG monitoring for epilepsy (less common than EEG but used in specialized
centers), head repositioning between sessions means each session requires its own head
model. More broadly, this principle generalizes to:

- **Repeat MEG studies** (e.g., before and after medication change, pre- and post-surgical
  monitoring): each session requires independent head model computation if head position
  changes.
- **Multi-center studies:** Sensor array geometry varies across MEG systems; cross-center
  comparisons require careful handling of head-model differences.

For scalp EEG in epilepsy monitoring units, electrode positions are less variable because
electrodes are fixed to the scalp, but re-application of electrodes between sessions
introduces small positional shifts that become significant in high-precision source imaging.

**Pre-surgical evaluation phase:** Phase I (multi-session MEG monitoring)

---

### Step 7: Manage Head Models in Database Explorer

**Clinical relevance:** In a research SEEG or MEG pipeline, systematic management of
head models prevents silent errors where the wrong forward model is applied to a dataset.
This is especially important in:

- Studies with multiple patients, each with individual anatomy
- Longitudinal studies with multiple sessions per patient
- Multi-modal studies combining scalp EEG, MEG, and SEEG

The principle of explicit default-model management — knowing precisely which forward
model was used for each source estimation — is essential for reproducibility and for
writing accurate methods sections in research publications.

**Pre-surgical evaluation phase:** Research pipeline management

---

### Step 8: Inspect Head Model File on Hard Drive

**Clinical relevance:** Programmatic access to the gain matrix (G) enables several
research applications directly relevant to epilepsy source imaging:

1. **Custom inverse solvers:** Epilepsy-specific algorithms (e.g., those incorporating
   prior information about the SOZ hypothesis from SEEG) require direct access to G.

2. **SEEG-guided source imaging:** The GridLoc field (source positions) and the Gain
   matrix can be combined with SEEG contact positions to build spatially constrained
   source models that use Phase II information to refine Phase I localization.

3. **Sensitivity analysis:** Researchers can perturb skull conductivity values in the
   gain matrix to quantify how sensitive a localization result is to forward model
   assumptions — important for reporting confidence intervals in surgical planning research.

4. **The SEEGMethod field:** The presence of SEEGMethod = openmeeg in the file structure
   confirms that Brainstorm supports BEM-based forward modeling for SEEG contacts as
   sensors. This is the foundation for research combining intracranial and extracranial
   recordings in a unified source model framework.

**Pre-surgical evaluation phase:** Research and advanced Phase II analysis

---

## Surgery Outcome Evidence Base

The head model is an upstream computational component; published outcome statistics
pertain to source localization accuracy and its relationship to surgical outcomes, not
to the head model in isolation. The following is a summary of relevant published research,
provided with heavy hedging as required.

**Research context only — NOT clinical recommendations. Results vary by center, patient
selection, epilepsy syndrome, and evaluation technique.**

Research suggests that MEG source localization concordant with the resected zone is
associated with better surgical outcomes in focal epilepsy:

- [CITATION NEEDED: Knowlton RC et al. (2008). Magnetic source imaging versus intracranial
  electroencephalogram in epilepsy surgery: a prospective study. Annals of Neurology.] —
  This study examined MEG source imaging as a predictor of surgical outcome; concordance
  between MEG localization and resection zone was associated with Class I outcomes on the
  Engel scale.

**Engel Classification (defined):**
- Class I: Seizure freedom (Ia: completely free of seizures; Ib: non-disabling simple partial
  seizures only; Ic: some disabling seizures after surgery but free for at least 2 years;
  Id: generalized convulsions with antiseizure drug discontinuation only)
- Class II: Worthwhile improvement (rare disabling seizures)
- Class III: Worthwhile improvement doubtful
- Class IV: No worthwhile improvement

**ILAE Outcome Scale (defined):**
- 1: Completely seizure free, no auras
- 2: Only auras; no other seizures; ≤3 seizure days/year
- 3: ≥50% reduction in seizure days from baseline
- 4: <50% reduction to 100% increase in seizure days
- 5: >100% increase in seizure days
- 6: Death related to epilepsy

Published outcomes for temporal lobe epilepsy surgery (unilateral hippocampal sclerosis):
approximately 60–70% achieve Engel Class I at one year. Neocortical focal epilepsy surgery:
approximately 50–55% achieve Engel Class I (lower in MRI-negative cases). [CITATION NEEDED:
Engel J Jr et al. (2003). Practice parameter: temporal lobe and localized neocortical
resections for epilepsy. Epilepsia.] These figures are population estimates from published
meta-analyses; individual outcomes vary substantially.

The accuracy of the head model influences source localization precision, which in turn may
influence the quality of the electroclinical hypothesis guiding SEEG implantation. Poor
forward model accuracy is one potential contributor to non-localizing or discordant SEEG
evaluations. This is a research hypothesis; direct causal evidence is limited.
[CITATION NEEDED: topic — forward model accuracy and SEEG outcome in MRI-negative epilepsy]

---

## Drug Resistance Research Context

Forward modeling technology is not itself a biomarker of drug resistance. However, it is
a prerequisite for several research-level biomarker investigations:

- **Network topology biomarkers:** Research investigating whether epileptic networks have
  distinct graph-theoretic properties (e.g., hub disruption, increased path length) typically
  operates on source-reconstructed time series. Source accuracy depends on head model quality.
  These network biomarkers are investigational and are not used clinically. [CITATION NEEDED:
  topic — EEG network biomarkers of drug-resistant epilepsy]

- **High-frequency oscillation (HFO) mapping:** Source analysis of HFOs (80–500 Hz) detected
  in scalp EEG or MEG is an active research area as a non-invasive marker of the epileptogenic
  zone in DRE. Head model accuracy at high frequencies may differ from that at standard
  IED frequencies. [CITATION NEEDED: topic — MEG HFO source localization in DRE]

- **Genetic and structural imaging biomarkers:** These do not rely on forward modeling and
  are outside the scope of this tutorial enrichment.

All drug resistance biomarker research using source imaging methods is at the investigational
stage. No source localization method is approved as a standalone diagnostic test for DRE
classification under ILAE 2010 criteria.

---

## Special Clinical Note: The Post-Surgical Skull Defect Problem

This topic deserves expanded treatment because it is clinically important and commonly
overlooked in research pipelines.

**Clinical scenario:** A patient with drug-resistant epilepsy has undergone a prior
craniotomy for resection, either at the same center or elsewhere. They return for re-evaluation
because seizures have recurred or were never fully controlled. The pre-surgical team requests
EEG source imaging as part of the re-evaluation.

**The problem:** The skull now contains a bone flap, cranioplasty mesh (titanium or PMMA),
or a frank bone defect. Each of these has dramatically different electrical conductivity
from native calvarium:
- Titanium mesh: highly conductive (essentially a short circuit in the skull layer)
- PMMA cranioplasty: non-conductive (essentially an insulator)
- Bone flap: variable, often reduced conductivity due to disrupted vascularity

Standard three-shell BEM models (the most commonly used approach in clinical MEG/EEG
source imaging) assume a homogeneous skull layer with uniform conductivity. When a
conductivity anomaly of this magnitude is present, volume conduction is profoundly
distorted near the defect, producing:
- Ghost sources near the defect in EEG source images
- Focal amplitude enhancement or reduction at overlying electrodes
- Systematic displacement of source estimates

**Research-level solutions:**
- **FEM with explicit defect modeling (DUNEuro):** The defect is segmented from the
  post-surgical CT and modeled as a separate compartment with assigned conductivity.
  This is the principled solution but requires expert segmentation and is time-intensive.
- **Electrode exclusion:** Electrodes directly over the defect may be excluded from the
  forward model, reducing the bias but also reducing sensitivity.
- **Conservative interpretation:** Results near a skull defect are flagged as unreliable
  and interpreted only in the context of other converging evidence.

[EXPERT NOTE: No universally accepted protocol exists for EEG/MEG source imaging in
post-craniotomy patients. Researchers should consult the DUNEuro documentation and
consider contacting centers with expertise in individualized FEM forward modeling if
this population is being studied. Standard clinical BEM applied without modification
to post-craniotomy patients may produce systematically misleading source images.]

---

## Ethics Note

**Research versus clinical use:** The forward model is a mathematical tool. Its outputs
(source estimates) are research-grade analyses in the Brainstorm context. They are not
approved diagnostic devices. Presenting source localization results from a research
pipeline as equivalent to a clinically validated test would be ethically inappropriate
and potentially harmful.

**Informed consent in research:** Patients whose SEEG or EEG data are used in source
imaging research must be informed that computational analyses of their recordings will
be performed. The potential uses of these analyses (e.g., publication, algorithm
development) must be disclosed.

**Data privacy:** The head model file contains the individual's cortical surface mesh,
skull geometry, and sensor positions. Combined with EEG recordings, this constitutes
sensitive neurological data. Storage, access controls, and de-identification standards
must comply with applicable regulations (e.g., HIPAA, GDPR).

**Uncertainty communication:** When source localization results from a research pipeline
are discussed in a multidisciplinary epilepsy team meeting, the team must be clearly
informed that these are research analyses, that forward model assumptions may introduce
errors, and that the results should be weighted as one piece of evidence among many —
not as a definitive localization. Seizure freedom cannot be guaranteed. Epilepsy
treatment is a lifelong process; surgical outcomes, while meaningful for many patients,
do not constitute a cure.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary significantly
by center, patient selection, epilepsy syndrome, and surgical technique.**
