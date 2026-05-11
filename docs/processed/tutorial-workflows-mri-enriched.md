---
agent: mri-dti-expert
source_tutorial: workflows
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 27 — Workflows

## Structural Neuroimaging Context

Tutorial 27 is the capstone workflow tutorial for Brainstorm, consolidating all prior processing
stages into end-to-end analysis pipelines. From the perspective of structural neuroimaging, this
tutorial is the point where the anatomical substrate — the MRI-derived cortical surface, the head
model, the parcellation atlas, and (in epilepsy research) the SEEG electrode localization — becomes
the fixed coordinate frame into which all electrophysiological results are projected, compared, and
statistically tested.

The central structural imaging concepts engaged here are:

1. The cortical surface reconstruction and its role in defining the source space for inverse
   solutions (constrained vs. unconstrained dipole orientations).
2. The anatomical normalization pipeline that enables valid cross-subject comparisons (projection to
   template anatomy, morphometric correspondence).
3. The sign ambiguity problem in cortical source maps, which is fundamentally a consequence of
   individual cortical folding geometry as resolved by FreeSurfer's surface reconstruction.
4. The distinction between subject-specific anatomy and template anatomy and its implications for
   group-level reproducibility.
5. Multimodal workflow integration: how MRI-derived structural information constrains the entire
   electrophysiology analysis chain, from head model through source estimation through group
   statistics.

---

## Step-by-Step Expert Notes

### Step 1: Define the Research Question

**Neuroimaging perspective:** The research question is not only a statistical design choice — it is
also an anatomical constraint. Before choosing between sensor-level, source-level, or scout-level
analysis, the investigator must determine what anatomical specificity is required. Sensor-level EEG
analyses are appropriate when the question is about scalp-level electrical field distributions.
Source-level cortical analyses require a BEM or FEM head model and a cortical surface mesh, both
derived from the subject's MRI. Scout (ROI) analyses require an anatomical parcellation atlas
applied to the individual cortical surface.

The decision between "A=B" and "Power(A)=Power(B)" is also anatomically grounded: sign ambiguity
in cortical source maps (which arises from the orientation of cortical dipoles relative to sulcal
geometry) makes the Power test necessary in many source-space analyses. This ambiguity is a direct
consequence of MRI-derived cortical surface geometry — sulcal walls produce sources with opposite
orientations to gyral crowns, creating polarity inversions that differ across individuals.

**Common mistakes:** Choosing source-level analysis without ensuring that individual anatomy (or a
well-matched template) has been correctly imported, aligned, and used to compute the head model.
Failing to decide on constrained vs. unconstrained dipoles before designing the statistical pipeline
— these require different mathematical treatments (rectification vs. flattening, different Chi2
degrees of freedom).

**Epilepsy structural imaging connection:** In epilepsy research, the research question must account
for the known spatial heterogeneity of the epileptogenic zone. A question framed at the sensor
level (e.g., "do interictal discharges differ between frontal and temporal lobe epilepsy?") has
very different anatomical requirements from a source-level question (e.g., "is the source of
interictal activity concordant with the seizure onset zone identified by SEEG?"). The latter
requires precise MRI anatomy and, for SEEG patients, a CT-MRI coregistration to place electrodes
in anatomical space.

---

### Step 2: Common Preprocessing Pipeline

**Neuroimaging perspective:** The preprocessing pipeline includes "import anatomy" as its first
step, which is structurally the most consequential. Anatomy import in Brainstorm means loading
the FreeSurfer `subjects/` directory output into the protocol. This directory contains:

- `surf/lh.white`, `surf/rh.white`: white matter surfaces (gray-white boundary)
- `surf/lh.pial`, `surf/rh.pial`: pial surfaces (outer cortical boundary)
- `surf/lh.inflated`, `surf/rh.inflated`: inflated surfaces for visualization
- `label/lh.aparc.annot`, `label/rh.aparc.annot`: Desikan-Killiany parcellation labels
- `label/lh.aparc.a2009s.annot`, `label/rh.aparc.a2009s.annot`: Destrieux atlas labels
- `mri/T1.mgz`: skull-stripped, normalized T1-weighted volume in FreeSurfer space
- `mri/aseg.mgz`: subcortical segmentation

FreeSurfer `recon-all` (which generates all of the above) takes approximately 6–10 hours per
subject on a standard workstation. Common failure points include skull stripping errors in the
temporal lobe (particularly in patients with temporal atrophy or MR artifacts), and surface
topology errors requiring manual correction with `recon-all -autorecon2 -hemi lh` or `rh`.

[EXPERT NOTE: FreeSurfer version matters. Versions 5.3, 6.0, and 7.x have different default
atlases and parcellation schemes. Longitudinal studies should use the same version throughout.
Label with version numbers when reporting.]

When no individual MRI is available, Brainstorm falls back to a template anatomy (typically the
ICBM152 MNI152 template, or the Colin27 brain). Template anatomy introduces error in source
localization that scales with how different an individual's anatomy is from the template. For
epilepsy patients with structural lesions (e.g., focal cortical dysplasia, hippocampal sclerosis,
post-surgical cavities), template anatomy is a significant approximation.

**Common mistakes:** Running the entire workflow on a patient dataset using template anatomy when
individual MRIs are available, simply to save processing time. The geometric error introduced
by template substitution propagates through head model computation and source estimation. In
epilepsy localization research this can displace estimated sources by centimeters relative to the
true generators.

**CT/MRI-specific considerations:** For SEEG patients, the preprocessing pipeline should also
include CT-MRI coregistration (rigid-body, 6 degrees of freedom: 3 translations + 3 rotations)
performed before source estimation. Post-implantation CT (which reveals electrode contacts as
hyperdense tungsten/iridium artifacts) must be registered to the pre-surgical MRI to assign
anatomical labels to each contact. This coregistration step, while not described in this tutorial,
is a structural prerequisite for any meaningful SEEG connectivity analysis in source space.

**Epilepsy structural imaging connection:** Quality of MRI preprocessing determines the accuracy
of all downstream localization. For MRI-negative epilepsy (where the lesion is not visible at
standard resolution), FreeSurfer morphometric analysis (cortical thickness maps, sulcal depth,
gyrification index) may reveal subtle asymmetries suggesting focal cortical dysplasia even when
visual inspection is negative. The preprocessing pipeline should be applied identically to all
subjects to avoid introducing systematic biases in group comparisons.

---

### Step 3: EEG Recordings — Averaging and Statistics

**Neuroimaging perspective:** The observation that cross-subject EEG averaging is valid because
electrodes are in standardized positions (10-20 system) rests on a structural neuroimaging
assumption: that scalp electrode positions correspond to similar underlying cortical anatomy across
individuals. This assumption holds approximately for gross anatomy (e.g., Cz overlies primary
motor/sensory cortex) but breaks down for fine spatial scale or in patients with structural
lesions, significant head shape variation, or prior neurosurgery.

The 10-20 electrode system is defined by cranial landmarks (nasion, inion, preauricular points),
which correspond only approximately to underlying gyral anatomy. The correspondence between scalp
electrodes and cortical regions can be verified by forward modeling: computing the leadfield matrix
from individual MRI anatomy reveals how each electrode "sees" different combinations of cortical
dipoles across subjects. Groups with systematically different head shapes (e.g., pediatric vs.
adult cohorts) may have systematically different electrode-to-cortex relationships.

**Common mistakes:** Assuming standardized electrode positions guarantee anatomical correspondence
in group analyses. In patients with large skull defects (post-craniotomy), skull abnormalities
significantly perturb the EEG forward model because the skull's low conductivity (~0.01 S/m)
relative to brain (~0.33 S/m) and scalp (~0.33 S/m) creates a focusing effect that is disrupted
by conductivity changes at the defect. Group EEG statistics in post-surgical cohorts require
careful individual head modeling.

**Epilepsy structural imaging connection:** In multicenter epilepsy studies, cross-site
comparability of EEG depends not only on electrode position standards but also on MRI
acquisition protocols and FreeSurfer processing versions used to compute individual head models.
If source-level analysis is the goal, the "sensor averaging is OK for EEG" rule no longer
applies — source-level analysis requires individual anatomy for each subject.

---

### Step 4: MEG Recordings — Averaging and Statistics

**Neuroimaging perspective:** The restriction against cross-subject MEG sensor averaging is
directly explained by head geometry. MEG sensors are fixed in the dewar (helmet); the distance
and angle between each sensor and any given cortical region depends on where the individual's
head sits inside the dewar. Two subjects with the same cortical generator but different head
positions will produce different MEG sensor patterns for that generator.

This is in contrast to EEG, where electrodes are affixed to the scalp and therefore move
with the head, maintaining a roughly fixed spatial relationship to the underlying cortex.

Source space analysis resolves the MEG cross-subject problem because the inverse solution
maps sensor-level recordings into a common anatomical coordinate frame. Once projected into
MNI or subject-specific space, MEG source maps represent the same anatomical locations
across individuals and can be meaningfully compared.

The Elekta/MaxFilter head alignment exception uses a reference head position to re-estimate
the MEG forward model for each run as if the head were in a standard position. This is
mathematically equivalent to a virtual re-registration of the head-to-sensor transform. It is
appropriate for within-subject multi-run comparisons but not for across-subject comparisons
because it does not resolve the fundamental anatomical variability between subjects.

**Common mistakes:** Applying MaxFilter head alignment and then treating subjects as if their
sensor data is directly comparable. The alignment corrects for within-session head motion
within a subject — it does not project all subjects to a common anatomical template.

**Tractography notes:** MEG is increasingly used with diffusion MRI tractography to constrain
source models using anatomically plausible white matter connectivity (e.g., constraining
beamformer weights by structural connectivity priors). This multimodal approach requires both
MEG and diffusion MRI from the same subject. When tractography-constrained source models are
used, the MEG source space must match the tractography coordinate frame, requiring careful
coregistration of MEG fiducials to the diffusion MRI space — typically achieved via
T1-weighted MRI as an intermediate reference.

**Epilepsy structural imaging connection:** MEG epilepsy source localization (spike mapping,
ictal onset localization) is performed in source space, not sensor space, precisely because the
sensor-level topography alone is insufficient to determine the generator when anatomy varies
across patients. Source-level MEG spike maps must be interpreted in the context of individual
MRI anatomy, ideally with concurrent SEEG to validate the localization.

---

### Step 5: Constrained Cortical Sources — Single Subject Average

**Neuroimaging perspective:** Constrained dipole orientation means that at each vertex of the
cortical surface mesh, the dipole is constrained to be perpendicular to the local cortical
surface (i.e., oriented along the surface normal). This constraint is derived from the
known physiology of cortical pyramidal neurons, which are oriented radially (perpendicular to the
cortical surface) and are the primary generators of MEG and EEG signals.

The surface normal direction at each vertex is computed from the FreeSurfer white matter surface
mesh (`lh.white`, `rh.white`). This means that the orientation constraint is directly derived
from the individual's MRI. The quality of the constraint therefore depends on the quality of
the FreeSurfer surface reconstruction. Surfaces with topology errors, smoothing artifacts, or
areas of cortical thinning (common in atrophic regions of epilepsy patients) can produce
erroneous normal vectors, which in turn produce poorly constrained dipoles.

The sign ambiguity problem addressed by Z-score normalization arises from the same source:
two neighboring cortical regions (e.g., the walls of a sulcus) have surface normals pointing
in opposite directions. A generator on one wall will produce positive values; the mirror
generator on the opposite wall will produce negative values, even for the same underlying
neural activity magnitude. This is a fundamental consequence of cortical folding geometry
as reconstructed from MRI.

The Z-score normalization Z(t) = (x(t) - mean_baseline) / std_baseline serves a dual purpose:
it removes amplitude variability between subjects caused by differences in source-to-sensor
distance (which depends on brain size and head shape, both MRI-derived quantities), and it
normalizes for differences in head model accuracy across subjects.

**Common mistakes:** Computing Z-scores on filtered averages when the baseline is shorter than
200 timepoints. Temporal filtering introduces autocorrelation into the signal, which underestimates
the true standard deviation of the baseline. For a 40 Hz low-pass filter applied to 1000 Hz data,
the effective number of independent samples in the baseline is reduced by approximately the
filter's time constant. This causes Z-scores to be inflated (overclaiming significance).

**CT/MRI-specific considerations:** When constrained sources are computed on SEEG patients using
a BEM head model derived from the patient's MRI, the model may be inaccurate near subdural or
depth electrode implantation sites due to pneumocephalus (air introduced at implantation), edema,
or microhemorrhage. These artifacts are visible on post-implantation MRI and should be noted when
interpreting source localization accuracy near implantation sites.

**Epilepsy structural imaging connection:** Single-subject constrained source maps are the
primary output used in epilepsy spike localization. The Z-score relative to a pre-spike baseline
highlights which cortical regions show activity exceeding baseline in the peri-spike window. The
anatomical accuracy of this map depends entirely on MRI quality, FreeSurfer reconstruction
accuracy, and head model validity. In patients with focal lesions (FCD, heterotopia), the cortical
surface in the lesion vicinity may be distorted, and the surface normal constraint may not
accurately represent the actual dipole orientation of dysplastic cortex.

---

### Step 6: Constrained Cortical Sources — Group Analysis

**Neuroimaging perspective:** Projecting individual source maps to a template anatomy is the
structural neuroimaging equivalent of spatial normalization in fMRI (e.g., MNI normalization in
SPM or FSL). In Brainstorm, this projection maps source values from an individual's cortical
surface mesh onto the template surface mesh using a nearest-neighbor or morphing transformation.

The anatomical basis for this projection is the FreeSurfer spherical registration (`surf/lh.sphere.reg`,
`surf/rh.sphere.reg`), which encodes the nonlinear deformation that aligns each individual's
cortical folding pattern to the fsaverage template's folding pattern. This spherical registration
preserves sulcal topology, meaning that homologous sulci are aligned across subjects even though
their exact shapes differ. However, individual cortical regions can be substantially distorted
relative to the template, and the correspondence degrades in regions with high inter-individual
variability (e.g., frontal and temporal association cortex, operculum).

The requirement to rectify (apply absolute value) before group averaging is a direct consequence
of the sign ambiguity discussed in Step 5. Because the surface normal direction at homologous
locations can point in opposite directions across subjects (depending on how that specific sulcus
or gyrus is folded in each individual), the Z-scored source value at the same anatomical location
can be positive in one subject and negative in another for the same generator strength. Direct
averaging would produce cancellation; rectification removes the sign before averaging.

Spatial smoothing after projection is analogous to Gaussian kernel smoothing applied to fMRI
group maps. It increases sensitivity by spreading signal over neighboring vertices but reduces
spatial specificity. The optimal kernel size depends on the inter-subject variability of the
cortical region being analyzed and should be reported in methods. [EXPERT NOTE: No universal
optimal smoothing kernel size exists for MEG/EEG source group analysis. Kernel sizes are
dataset-dependent.]

**Common mistakes:** Using a template anatomy that was not generated from a matched population
(e.g., using fsaverage from healthy adults for a pediatric epilepsy cohort). The spherical
registration will attempt to match sulcal patterns that are developmentally immature, introducing
systematic spatial distortions in the group source maps. For pediatric studies, age-appropriate
templates (NIH Pediatric MRI Data Repository, or subject-specific averages) should be used.

**Epilepsy structural imaging connection:** Group cortical source maps are used to identify
population-level patterns of epileptiform activity across patients. In lesional epilepsy, the
lesion itself (e.g., a focal cortical dysplasia) may be small and spatially variable across
patients, making group averaging potentially obscure individual localizing information. Source
maps are more meaningful when analyzed at the individual level and then compared to the group
using voxel-based morphometry or surface-based overlap statistics.

---

### Step 7: Constrained Cortical Sources — Statistics

**Neuroimaging perspective:** Source-level group statistics in Brainstorm operate on the
cortical surface mesh, testing at each vertex whether the source amplitude differs between
conditions or groups. This is conceptually identical to vertex-wise or voxel-wise statistics
in structural MRI studies (cortical thickness, voxel-based morphometry), with the same
multiple comparisons problem.

The Chi2 test for within-subject group designs [Power(A-B) = sum(|Ai-Bi|^2) ~ Chi2(Nsubj)]
is particularly sensitive because it accumulates power across subjects at every vertex of the
cortical surface (typically ~15,000 vertices per hemisphere, ~30,000 total). Without stringent
multiple comparisons correction, the false positive rate across the whole brain surface is very
high. FDR correction (recommended by Brainstorm) controls the expected proportion of false
discoveries but does not guarantee family-wise error rate control. For small sample sizes
(common in epilepsy research), non-parametric permutation tests are more reliable than
parametric Chi2 or F-tests because they do not assume normality of the source distribution.

The between-subjects F-test [F(N1,N2) = (PowerG1/N1)/(PowerG2/N2)] compares power between
two independent groups (e.g., temporal lobe epilepsy patients vs. healthy controls). The
degrees of freedom reflect the number of subjects, not the number of trials or time points,
because the test is applied to subject-level averaged source maps (one map per subject per
condition). This is a second-level (group-level) test.

**Common mistakes:** Interpreting uncorrected p-values from source-level Chi2 tests as evidence
of localized activity. With ~30,000 vertices and p < 0.05 as threshold, approximately 1,500
vertices will be false positives by chance. Always apply FDR or cluster-based correction. For
epilepsy research intended for publication, cluster-extent thresholding or threshold-free cluster
enhancement (TFCE) should be reported.

**Epilepsy structural imaging connection:** Source-level statistical maps in epilepsy research
are compared against anatomical landmarks (sulci, gyri, Brodmann areas) and, when available,
against SEEG electrode recordings or surgical resection boundaries. A statistically significant
source cluster that spatially overlaps with the SEEG-identified seizure onset zone provides
convergent evidence. The anatomical labeling of these clusters uses the Desikan-Killiany or
Destrieux parcellations derived from FreeSurfer, making MRI quality foundational to the
clinical relevance of the statistical result.

---

### Step 8: Unconstrained Cortical Sources

**Neuroimaging perspective:** Unconstrained sources allow the dipole at each cortical vertex
to point in any direction, not just the surface normal. This is appropriate when individual
anatomy is unavailable (template anatomy used) or when the cortical surface normal is unreliable
(e.g., in regions of poor FreeSurfer reconstruction, near lesions, or in deep structures).

The flattening operation |A| = sqrt(Ax^2 + Ay^2 + Az^2) computes the vector norm across the
three orientation components. This is identical to computing the magnitude of the source dipole
moment vector and is always non-negative. It is the unconstrained analog of rectification for
constrained sources.

The tripling of Chi2 degrees of freedom (3*Nsubj instead of Nsubj) reflects the three
independent orientation components contributing to the power sum. This is the correct degrees
of freedom only when the three orientation components are truly independent. In practice,
unconstrained dipoles fitted to a cortical surface tend to have most of their energy in the
normal direction (because that is the physiologically expected orientation), reducing the
effective degrees of freedom below 3*Nsubj. [UNCERTAIN: Brainstorm's handling of the degree
of freedom approximation for partially constrained dipoles in specific versions is not fully
specified in the source documentation.]

**Common mistakes:** Choosing unconstrained sources as a default because individual anatomy
is "too much work" to process. The orientation constraint is a powerful regularizer that
significantly improves source localization accuracy when individual anatomy is available.
Unconstrained sources on a template anatomy produce valid group results but at the cost of
reduced anatomical precision per individual.

**Tractography notes:** Diffusion MRI tractography can provide an alternative set of
anatomical constraints for source modeling. Rather than constraining dipole orientation to the
cortical surface normal, tractography-informed models can constrain source orientations based
on the dominant white matter fiber directions at each gray-white boundary vertex. This is an
advanced modeling approach [CITATION NEEDED: tractography-constrained EEG/MEG source modeling]
not directly covered in Brainstorm's current tutorial set but represents the frontier of
structural-functional multimodal integration.

**Epilepsy structural imaging connection:** Unconstrained sources are commonly used in SEEG
studies where implanted electrodes record from depth structures (amygdala, hippocampus, insula,
deep sulci) that are not well-represented on the outer cortical surface mesh. For these
structures, neither the cortical surface normal constraint nor template anatomy provides
adequate localization. Depth source modeling requires volume-based source grids and typically
uses individual MRI anatomy.

---

### Step 9: Regions of Interest (Scouts) — Statistics

**Neuroimaging perspective:** Scout (ROI) analyses in Brainstorm are defined on the cortical
surface and correspond to anatomically meaningful regions from the FreeSurfer parcellation
(Desikan-Killiany, Destrieux) or from user-defined boundaries (e.g., based on task-fMRI
localizers, SEEG electrode coverage, or surgical boundaries).

The sign ambiguity within scouts is a more severe version of the across-subject sign problem:
even within a single subject, different vertices within a scout may have opposing orientations
because the scout spans both banks of a sulcus. Gyral crowns and sulcal walls have surface
normals pointing in opposite directions; averaging source values across these vertices causes
cancellation even when both regions are genuinely active.

PCA as an alternative to mean averaging addresses this by finding the orientation that captures
maximum variance across all time points and conditions. This is equivalent to finding the
dominant dipole direction within the scout region. The first PCA component represents the
dominant generator orientation; subsequent components represent secondary orientations (e.g.,
the opposing sulcal wall). The requirement to apply PCA "across all epochs and conditions"
ensures that the component selection is stable and not biased by condition-specific activity.

From an anatomical perspective, scout size and shape matter. Scouts spanning regions with
complex folding (e.g., the insula, operculum, cingulate) have the worst sign ambiguity because
these regions have highly variable surface normals over short distances. Scouts in large, flat
gyral regions (e.g., superior temporal gyrus crown, precentral gyrus) have less severe
ambiguity. The Destrieux atlas (Destrieux et al., 2010) provides finer parcellation than
Desikan-Killiany and may reduce sign ambiguity by producing smaller, more geometrically
homogeneous scouts.

**Common mistakes:** Defining epilepsy network scouts based on hypothesized connectivity rather
than verified anatomical boundaries. A scout that accidentally straddles two cytoarchitectonically
distinct regions (e.g., spanning primary motor cortex and premotor cortex) conflates potentially
distinct generators. Anatomically precise scout definition requires review of the individual's
cortical surface with parcellation labels overlaid.

**Epilepsy structural imaging connection:** Scout-based analyses are particularly powerful in
epilepsy research for characterizing propagation of interictal discharge activity across defined
anatomical nodes of the epileptic network. If scouts are defined to correspond to SEEG electrode
coverage regions, the source reconstruction can be directly validated against intracranial
recordings. This multimodal integration — scout time series compared to SEEG contact recordings
from the same region — is one of the most powerful validation approaches available for non-
invasive source localization in epilepsy research.

---

### Step 10: Time-Frequency Maps — Averaging and Statistics

**Neuroimaging perspective:** The time-frequency analysis workflow described here operates on
sensor-level or source-level signals. When applied to source-level signals, the anatomical
precision of the time-frequency map inherits all the considerations of the source estimation
step: individual vs. template anatomy, constrained vs. unconstrained dipoles, and surface-based
spatial correspondence.

The absence of sign ambiguity in time-frequency magnitude values is a consequence of the
transform: whether the instantaneous power is computed via Morlet wavelets, multitaper methods,
or the Hilbert transform, the result is the magnitude of the analytic signal, which is always
non-negative. This makes time-frequency group analysis considerably simpler than source waveform
analysis — no rectification or flattening is needed, and the difference between two conditions'
normalized TF maps has a meaningful sign (positive = condition A has more power, negative =
condition B has more power at that time-frequency point).

ERD/ERS normalization (Event-Related Desynchronization/Synchronization) expresses TF power
relative to a pre-stimulus baseline period: ERD/ERS(t,f) = (Power(t,f) - mean_baseline(f)) /
mean_baseline(f) * 100%. This is analogous to the percent signal change normalization used in
fMRI BOLD analysis. Like BOLD normalization, it assumes the baseline is representative of the
resting or non-event state and is free from contamination by the experimental conditions.

For epilepsy datasets, this baseline assumption is frequently violated: interictal spikes occur
continuously, and a "baseline" period may contain subclinical ictal or interictal activity. The
TF normalization will then underestimate the true event-related power change because the
baseline is artificially elevated by background epileptiform activity.

**Common mistakes:** Using a baseline period that is too short (< 500 ms at frequencies below
4 Hz) or that contains interictal epileptiform activity. Both errors contaminate the ERD/ERS
or Z-score normalization and produce artifactually attenuated or inverted time-frequency maps.

**Epilepsy structural imaging connection:** High-frequency oscillations (HFOs: ripples 80-250 Hz,
fast ripples 250-500 Hz) are increasingly studied as biomarkers of the seizure onset zone. TF
analysis at high frequencies requires high-density EEG, MEG, or direct intracranial recording
(SEEG). Source-level TF analysis of surface EEG/MEG at HFO frequencies is technically
challenging due to the low signal-to-noise ratio and susceptibility to artifact. When TF analysis
is applied to source-level signals in HFO ranges, the head model accuracy and signal quality
preprocessing become especially critical. Any residual muscle artifact (particularly in the
60-150 Hz range) will dominate and obscure genuine HFO signals.

---

## Key Structural Imaging Concepts Introduced

**Cortical surface mesh** — The triangulated mesh representation of the gray-white matter boundary
(white surface) or outer cortical surface (pial surface), derived from FreeSurfer `recon-all`.
Contains approximately 150,000 vertices per hemisphere at full resolution; Brainstorm typically
downsamples to 15,000 vertices per hemisphere for computational efficiency.

**Surface normal constraint** — The restriction that dipole orientation at each cortical vertex
must be perpendicular to the local cortical surface. Derived from the FreeSurfer white matter
surface normals. Biologically motivated by the radial orientation of cortical pyramidal neurons.
Fails in dysplastic cortex where normal laminar organization is disrupted.

**Sign ambiguity** — The problem that homologous cortical regions across subjects (or opposing
sulcal walls within a subject) have surface normals pointing in opposite directions, causing
reconstructed source values to have opposite signs for equivalent generators. Resolved by
rectification (constrained sources), flattening (unconstrained sources), or PCA (within scouts).

**Spherical registration** — The FreeSurfer procedure that aligns each individual's cortical
folding pattern to the fsaverage template on the unit sphere, enabling vertex-level correspondence
across subjects. Stored in `surf/lh.sphere.reg`. The anatomical basis for projecting individual
source maps to template space.

**Template anatomy** — A standardized brain anatomy (e.g., ICBM152, Colin27, fsaverage) used
when individual MRI is unavailable. Introduces localization error that is smallest in primary
cortices (motor, visual, auditory) and largest in heteromodal association cortex and temporal
lobe structures.

**BEM head model validity** — The three-shell boundary element model (scalp, skull, brain)
is the standard for EEG source analysis. Accuracy depends on correct segmentation of all three
shells from MRI/CT. Conductivity values (scalp ~0.33 S/m, skull ~0.01 S/m, brain ~0.33 S/m)
are typically taken from literature, not measured individually. [CITATION NEEDED: Individual
skull conductivity measurement methods for clinical BEM.]

**Desikan-Killiany parcellation** — A 68-region (34 per hemisphere) atlas of cortical anatomy
derived from FreeSurfer's automated parcellation based on sulcal depth and cortical curvature.
Widely used for defining scouts in Brainstorm. Coarser than Destrieux (148 regions) but more
stable across individuals.

**Destrieux atlas** — A 148-region (74 per hemisphere) atlas providing finer parcellation of
sulcal and gyral anatomy. Recommended for scouts covering regions with complex folding (insula,
cingulate, operculum) where Desikan-Killiany parcels are too large and geometrically
heterogeneous.

**Z-score normalization** — Statistical normalization of source amplitude relative to a
pre-stimulus baseline: Z(t) = (x(t) - mean_baseline) / std_baseline. Removes between-subject
amplitude variability caused by differences in head model accuracy, source-to-sensor distance,
and noise levels. Required before cross-subject source map comparison.

**Spatial smoothing (surface-based)** — Application of a Gaussian or diffusion-based kernel
on the cortical surface mesh to reduce vertex-level noise in group source maps. Analogous to
volumetric Gaussian smoothing in fMRI. Increases sensitivity to widespread effects but reduces
ability to detect focal sources. Kernel size is dataset-dependent and must be reported.

---

## MRI Pitfalls for Epilepsy Datasets

**MRI-negative epilepsy and FreeSurfer limitations:** Subtle focal cortical dysplasias (FCD
Type I and II) may not be visible on standard clinical MRI but can produce detectable morphometric
anomalies in FreeSurfer output (abnormal cortical thickness, abnormal sulcal depth, abnormal T1
intensity). Research-grade MRI protocols with 1mm isotropic resolution and MP-RAGE sequences
are preferred over clinical protocols. Ultra-high-field (7T) MRI increases sensitivity to
FCD but requires separate FreeSurfer processing considerations. [UNCERTAIN: Brainstorm's
compatibility with 7T FreeSurfer outputs has not been verified from available documentation.]

**Post-surgical anatomy:** Patients who have undergone prior surgery (e.g., temporal lobectomy,
callosotomy, lesionectomy) have anatomical discontinuities that FreeSurfer handles poorly.
The software may fail to reconstruct surfaces near large resection cavities, producing surface
topology errors. In these cases, manual editing of the surface or use of template anatomy for
the affected regions may be necessary.

**Electrode implantation artifacts in MRI:** Some centers perform MRI after SEEG implantation
(with electrodes in place) to precisely map electrode locations. This produces susceptibility
artifacts near electrode contacts on MRI that can obscure cortical anatomy in implanted regions.
The affected areas of the FreeSurfer reconstruction will have reduced accuracy. Post-implantation
MRI at 1.5T with suitable sequences reduces artifact compared to 3T.

**Coregistration errors between pre-surgical MRI and post-implantation CT:** Even small
coregistration errors (1-2 mm) can assign electrode contacts to incorrect anatomical labels in
regions with thin cortex or complex folding (e.g., hippocampus, amygdala, insula). Visual
inspection of the coregistration at multiple slices is mandatory before accepting automated
coregistration results. Mutual information-based rigid registration (as implemented in FSL FLIRT,
ANTs, or SPM) typically achieves sub-millimeter accuracy on artifact-free data.

**Trial heterogeneity in epilepsy datasets:** Interictal epileptiform discharge (IED) morphology
varies within a patient due to propagation patterns, vigilance state, and medication effects.
Including all "good" trials in preprocessing (as recommended by the workflow tutorial) may average
across IEDs with different generators, blurring the source estimate. IED clustering by morphology
or latency before averaging is recommended for epilepsy research but is not covered in the
standard Brainstorm workflow tutorial. [CONTENT GAP: IED morphology clustering for epilepsy
source analysis is not described in Tutorial 27 or the standard workflow documentation.]

**Template anatomy limitations for focal epilepsy:** When individual anatomy is unavailable
and template anatomy is used, the group-level source maps will reflect template anatomy topology,
not individual patients' anatomy. Focal lesions (the epileptogenic lesion, contralateral
hemisphere compensatory reorganization) will not be represented. Source maps cannot be used to
infer lesion proximity or to compare with SEEG electrode positions when template anatomy is
substituted for individual MRI.

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
All structural neuroimaging analyses described above are for research and education purposes.
No output from this enrichment constitutes clinical guidance for patient management.
