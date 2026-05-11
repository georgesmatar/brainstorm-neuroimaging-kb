---
agent: mri-dti-expert
source_tutorial: sourceestimation
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 22 — Source Estimation

## Structural Neuroimaging Context

Source estimation is inseparable from the structural MRI substrate on which it operates. The
inverse problem — reconstructing brain generators from scalp measurements — is fundamentally
constrained by anatomical knowledge derived from MRI. Every source model in Brainstorm is
anchored to either a cortical surface mesh extracted by FreeSurfer from a T1-weighted MRI or,
alternatively, to a volumetric grid registered to an MNI-normalized brain. The quality,
resolution, and accuracy of that structural anatomy directly limits the spatial validity of
every source map produced.

This tutorial engages with five core structural neuroimaging concepts:

1. The FreeSurfer cortical surface as a biologically motivated source space
2. Dipole orientation constraints derived from cortical folding geometry
3. Gray matter versus white matter boundary placement of source dipoles
4. The BEM head model as the anatomical bridge between brain generators and scalp sensors
5. Spatial resolution limitations imposed by MRI reconstruction and sensor physics

---

## Step-by-Step Expert Notes

### Step 1: Choose Source Estimation Approach

**Neuroimaging perspective:**
The choice between minimum norm imaging, LCMV beamformer, and dipole modeling is not merely
algorithmic — it is a statement about the assumed anatomy of neural generators. Minimum norm
imaging treats the entire cortical surface (typically 15,000 vertices after downsampling from
the full FreeSurfer tessellation of ~300,000 vertices) as a continuous sheet of possible
generators. This is anatomically justified: the primary generators of EEG and MEG are pyramidal
neurons in cortical layer V arranged perpendicularly to the cortical surface. The cortical sheet
model respects this laminar architecture. In contrast, a volumetric grid source space (available
in Brainstorm but not the default for surface models) places dipoles throughout the brain volume
including white matter, subcortical nuclei, and cerebellum. Volumetric grids have lower
anatomical specificity but can in principle represent deep generators (thalamus, hippocampus,
brainstem) that a surface-only model misses entirely.

LCMV beamforming operates independently at each interrogated location and does not assume a
distributed sheet — it is agnostic to the surface vs. volume distinction, though it is most
commonly applied on a volumetric grid for localization of oscillatory activity.

**Common mistakes:**
Beginners often assume the source model "is" the brain. It is a computational construct that
represents a discretized approximation. The FreeSurfer surface used in Brainstorm is the
downsampled white matter surface (or inflated surface for visualization), not the pial surface.
Source dipoles are placed at the white matter — gray matter boundary, not at the outer cortical
surface. This matters for depth bias calculations and for interpreting how close a source is to
a sulcal wall versus a gyral crown.

**CT/MRI-specific considerations:**
The source space is constructed entirely from the T1-weighted MRI processed by FreeSurfer. Any
MRI artifact — susceptibility distortion near the temporal poles, motion blur, or Gibbs ringing
near the brainstem — can degrade the cortical surface tessellation and thereby degrade source
localization accuracy in affected regions. Field maps or B0 distortion correction, while standard
for fMRI and DWI, are not routinely applied to T1w MRI but can matter in patients with metallic
implants or large sinuses.

**Epilepsy structural imaging connection:**
In temporal lobe epilepsy, the hippocampus and amygdala are deep structures not represented on
the cortical surface source model. Minimum norm imaging will exhibit strong depth bias away from
these regions. If the clinical hypothesis involves mesial temporal onset, a volumetric or hybrid
source space is more appropriate than the default surface model.

---

### Step 2: Compute Sources for an Averaged Response

**Neuroimaging perspective:**
The imaging kernel [Nsources x Nchannels] is a linear operator derived from the lead field
matrix L, which itself was computed from the BEM head model using the FreeSurfer-derived skull
and scalp surfaces. The structural path is therefore: T1w MRI → FreeSurfer recon-all →
inner skull surface + scalp surface → BEM → lead field matrix L → noise-whitened inverse
operator → imaging kernel. Every millimeter of error in the structural surfaces propagates
forward into the lead field and backward into the source estimates.

The choice of "Kernel only" vs. "Full results" has an anatomical corollary: because the imaging
kernel is a linear operator, it can be applied to any new recording sharing the same channel
configuration and head position. This means the structural anatomy (encoded in L) does not need
to be recomputed per trial — it is factored out. This efficiency is only possible because the
source model is linear (which it is for MN and LCMV but not for nonlinear dipole fitting).

**Common mistakes:**
A subtle mistake is to compute the imaging kernel from one recording session and apply it to
another recorded on a different day without verifying co-registration. The kernel encodes the
transformation from sensor space to source space; if the patient moved relative to the sensor
array between sessions (common in EEG with electrode repositioning), the kernel is invalid for
the new session.

**Tractography notes:**
Not directly applicable here, but it is worth noting that diffusion MRI tractography can
validate surface source models by confirming that activated source regions are structurally
connected. A source map showing simultaneous activation of two regions that have no structural
white matter connection should be interpreted cautiously.

**Epilepsy structural imaging connection:**
For interictal spike averaging, the assumption that sources have consistent geometry across
averaged trials is only valid if all spikes originate from the same cortical territory.
Morphologically distinct spike types (biphasic vs. monophasic, different scalp topographies)
likely reflect different generators and should be clustered and averaged separately before
source estimation.

---

### Step 3: Display Source Maps on Cortex Surface

**Neuroimaging perspective:**
The 3D visualization maps source amplitude values onto the FreeSurfer cortical surface. There
are three distinct surfaces that Brainstorm can display: the white matter surface (the actual
source location), the pial surface (outer boundary of gray matter, used for visualization of
anatomical context), and the inflated or spherical surface (unfolded representation preserving
sulcal topology). The inflated surface is particularly useful in epilepsy source analysis because
it reveals sources buried deep in sulci that would be invisible on the folded pial surface.

Cortical thickness — the distance between white and pial surfaces, normally 2–4 mm — varies
across the cortex. Dysplastic cortex in FCD type II can show focal cortical thickening (>5 mm)
or thinning; this structural abnormality may be co-localized with source map maxima, providing
convergent evidence for the epileptogenic zone.

The spatial resolution limit of 5–10 mm for MEG reflects not just sensor geometry but the
fundamental physics of the inverse problem: the lead field matrix L has a condition number that
grows rapidly as source locations become closer together, making nearby sources indistinguishable
without additional constraints. MRI can resolve cortical structures at 1 mm isotropic resolution,
but source estimation cannot approach that resolution regardless of MRI quality.

**Common mistakes:**
Interpreting the smoothed source map as reflecting the spatial extent of neural activation is a
common error. Spatial smoothing is applied for visualization; the underlying inverse solution
already has implicit spatial spread (the point spread function of the inverse operator is
typically 10–20 mm FWHM for MN methods). The apparent "activation blob" is not a reliable
indicator of the true generator's areal extent.

**CT/MRI-specific considerations:**
The MRI viewer in Brainstorm allows overlay of source maps directly on the T1-weighted volume.
This requires that the cortical surface is precisely registered to the T1. If FreeSurfer's skull
stripping failed (a common failure near the temporal poles or in patients with large mastoid air
cells), the surface registration may be locally inaccurate, causing source maps to appear
displaced relative to the anatomy in the MRI viewer.

**Epilepsy structural imaging connection:**
When comparing source maps to SEEG electrode positions, the spatial accuracy of CT-MRI
coregistration is the limiting factor. A rigid-body coregistration error of even 2–3 mm (which
is at the acceptable limit for clinical use [EXPERT NOTE: clinical SEEG standards typically
require <2 mm coregistration error]) can cause a source maximum to appear to lateralize
toward the wrong electrode contact.

---

### Step 4: Standardize Source Maps with Baseline Normalization

**Neuroimaging perspective:**
Z-score normalization in source space is conceptually analogous to the contrast-to-noise ratio
in structural MRI: it expresses signal relative to a background level. The choice of baseline
window has an anatomical interpretation — it should correspond to a period when the cortical
source configuration is closest to the resting state prior to the event of interest. In evoked
response paradigms, a pre-stimulus window of -100 to 0 ms is standard. In interictal spike
analysis, the "baseline" must be carefully selected from artifact-free, non-ictal segments, which
can be difficult in patients with high interictal burden.

The fact that dSPM-averaged maps have variance 1/N rather than 1 (where N is number of trials)
is a direct consequence of the spatial prewhitening applied during construction of the dSPM
operator. The noise covariance matrix C_n encodes the spatial correlation structure of the MRI
and electrode system; normalizing by the square root of the diagonal of ImagingKernel * C_n *
ImagingKernel^T accounts for this spatial structure.

**Epilepsy structural imaging connection:**
In MRI-negative epilepsy, baseline normalization of source maps across a patient cohort is
particularly important. Subtle focal abnormalities of cortical generator activity may only be
detectable as Z-score outliers compared to normative databases. Cortical thickness maps from
FreeSurfer and Z-scored source density maps can be examined in parallel to test whether areas
of source maximum co-localize with areas of subtle cortical thinning or morphological
irregularity.

---

### Step 5: Compute Sources for Single Trials and Average in Source Space

**Neuroimaging perspective:**
The mathematical equivalence of averaging in sensor space then applying the kernel vs. applying
the kernel to each trial then averaging is only valid because the imaging kernel is linear and
does not change across trials. This linearity is grounded in the assumption that the head model
(and therefore the cortical surface geometry) remains fixed. This assumption can be violated in
neonatal or pediatric recordings where head growth over the course of a multi-session study
changes the scalp-to-cortex geometry, requiring re-computation of the BEM and imaging kernel
for each session.

For epilepsy research, single-trial source estimates are the foundation of effective connectivity
analysis (Granger causality, dynamic causal modeling, SEEG-scalp coherence). Single-trial
variability reflects genuine biological dynamics — not just noise — and may encode information
about seizure susceptibility or propagation state.

**Tractography notes:**
When single-trial source time series are used to compute structural connectivity metrics
(e.g., seeding tractography from source-estimated activation peaks), the resolution of both
modalities must be considered jointly. A DTI fiber bundle detected with MRtrix3 probabilistic
tractography has a diameter that is poorly defined; matching it to a 10 mm source blob requires
careful spatial thresholding and ideally validation with direct intracranial recordings.

---

### Step 6: Evaluate Source Model Quality

**Neuroimaging perspective:**
The residual = recordings - (L * source_estimates) is a direct measure of how well the
forward model's lead field matrix L explains the observed data. Large residuals can indicate:

1. Head model inaccuracy: if the BEM shell surfaces (extracted from FreeSurfer) contain topology
   errors (handles, holes) or incorrectly classified tissue near the sinuses, L will be wrong.
2. Missing source compartments: deep sources (hippocampus, thalamus, brainstem) that are not
   represented on the cortical surface model will appear as residual variance. In temporal lobe
   epilepsy this is a particularly important limitation.
3. Source orientation mismatch: if the true generator has a significant tangential component and
   a constrained (normal-only) model is used, the residual will be systematically elevated at
   sensors sensitive to the tangential field.
4. Skull conductivity error: the ratio of brain to skull conductivity (~30:1) is among the most
   influential parameters in the three-shell BEM. Individual variation in skull conductivity
   (affected by bone density, thickness, and the presence of bone flaps in post-surgical patients)
   causes systematic forward model error that appears as residual variance.

**Common mistakes:**
Evaluating model fit only on the averaged response and concluding the model is adequate for
single-trial analysis. The averaged response suppresses noise but also suppresses trial-to-trial
variability. A model that fits the average well may perform poorly on individual trials with
different source configurations.

**CT/MRI-specific considerations:**
In post-surgical patients (e.g., after temporal lobectomy or lesionectomy), the anatomy has
changed relative to the pre-surgical MRI. The BEM model must be recomputed from a post-surgical
MRI or the residual evaluation is not meaningful. Similarly, the presence of SEEG electrodes in
the skull (residual bolt holes or scar tissue affecting skull conductivity locally) can degrade
the BEM model quality in implanted regions.

---

### Step 7: Configure Advanced Minimum Norm Options

**Neuroimaging perspective:**
The regularization parameter lambda in the minimum norm inverse operator controls the balance
between data fidelity and source smoothness. From an anatomical standpoint, over-regularization
(high lambda) produces source maps that are spatially smooth but depth-biased: superficial
sources near the scalp are overestimated because they contribute strongly to the sensor data
even when their true amplitude is modest. Under-regularization (low lambda) causes the inverse
to amplify deep sources — particularly those near the BEM inner skull surface — producing
spurious deep activations.

The Ledoit-Wolf shrinkage estimator for the noise covariance matrix has particular relevance
when the number of EEG channels approaches or exceeds the number of noise samples used to
estimate C_n. In high-density EEG (256 channels) with short baseline epochs, C_n may be
poorly conditioned, and Ledoit-Wolf provides a statistically optimal shrinkage. [UNCERTAIN:
Ledoit-Wolf labeled as under testing in current Brainstorm versions — verify current release.]

The SNR parameter (amplitude SNR = 3 by default, corresponding to power SNR = 9) is a
prior assumption about the signal-to-noise ratio of the recordings. This prior is applied
uniformly across the cortical surface. In epileptic patients, the actual SNR of interictal
spikes is typically much higher than 3 (spikes can be 10–50 times the noise floor), meaning
the default regularization over-smooths the source estimate. Reducing lambda or increasing
the SNR parameter for high-amplitude epileptic discharges can improve spatial focality of
the source maps.

**Epilepsy structural imaging connection:**
Regularization choice disproportionately affects depth sensitivity — directly relevant for
hippocampal, insular, and cingulate sources that are key nodes in mesial temporal lobe epilepsy
networks. Over-regularization will cause these deep sources to be invisible even when they are
the true epileptic onset zone.

---

### Step 8: Configure and Run LCMV Beamformer

**Neuroimaging perspective:**
The LCMV beamformer's reliance on the data covariance matrix C_d rather than just the noise
covariance C_n gives it fundamentally different anatomical sensitivity than minimum norm. The
data covariance captures the spatial correlation structure of the actual neural activity during
the recording window of interest. When computed over a task period or ictal segment, C_d
encodes information about which cortical territories are co-active and how their generators
project to the sensor array.

The recommendation to use unconstrained orientation for LCMV is anatomically motivated: unlike
minimum norm imaging, the beamformer constructs a spatial filter that maximally passes activity
from one location while suppressing all others. If orientation is constrained to the surface
normal (as derived from FreeSurfer), the filter cannot capture tangential sources — which
include generators in the walls of deep sulci (e.g., the superior temporal sulcus, intraparietal
sulcus, central sulcus). These sulcal wall generators are precisely the regions most likely to
produce strong MEG signals because their dipole orientation is tangential to the scalp, maximally
projecting onto the sensor array.

The correlated source suppression problem of LCMV is particularly problematic in epilepsy:
seizure activity often involves bilaterally synchronous generators (bilateral mesial temporal
structures, default mode network desynchronization, or propagation to homotopic cortex). Two
correlated sources are partially cancelled by the beamformer because the spatial filter cannot
distinguish them from a single source at an intermediate location.

**Common mistakes:**
Applying LCMV with a data covariance computed from a window that mixes ictal and non-ictal
segments. The resulting C_d is a mixture covariance that does not accurately represent either
state, and the beamformer will produce misleading source maps. For ictal localization, C_d must
be computed from a well-defined seizure onset window.

**CT/MRI-specific considerations:**
For source localization in post-implantation SEEG patients, the metal electrodes create CT
artifacts and can cause susceptibility artifacts in MRI. These artifacts primarily affect T2*
and DWI acquisitions but can also cause minor geometric distortions in T1w MRI near electrode
tips. If the FreeSurfer surface was computed from a post-implantation MRI (instead of the
preferred pre-implantation MRI), local surface errors near electrode trajectories may bias
source maps toward or away from implanted regions.

---

## Key Structural Imaging Concepts Introduced

**Cortical surface source space:** A tessellated mesh of the white matter — gray matter boundary
derived from FreeSurfer recon-all processing of the T1-weighted MRI. Source dipoles are placed
at this boundary, not at the pial (outer cortical) surface. Typically downsampled to ~15,000
vertices in Brainstorm from the full FreeSurfer tessellation of ~300,000 vertices.

**Volumetric source grid:** An alternative source space placing dipoles on a regular 3D grid
throughout the brain volume, including subcortical structures and cerebellum. Anatomically less
specific than the cortical surface model but capable of representing deep generators absent from
a surface-only model.

**Dipole orientation constraint:** The normal-to-surface constraint assumes each source dipole
is oriented perpendicular to the local cortical surface. This is biologically justified by the
columnar organization of pyramidal neurons in cortical layer V, whose apical dendrites and axons
run perpendicular to the cortical surface. The cortical normal vectors are computed from the
FreeSurfer surface mesh and define the allowed dipole orientations at each vertex.

**Gyral crown vs. sulcal wall generators:** Gyral crown sources have dipoles oriented radially
to the scalp (toward scalp = oriented away from brain center) and produce closed magnetic fields
less visible to MEG but visible to EEG. Sulcal wall sources have tangential dipoles that produce
open magnetic fields maximally visible to MEG. This geometry means MEG is biased toward
detecting sulcal sources while EEG detects both, with different signal-to-noise ratios depending
on cortical folding geometry.

**BEM head model:** Boundary element model representing the head as nested conducting shells
derived from FreeSurfer surfaces (inner skull, outer skull, scalp). The skull compartment
(conductivity ~0.01 S/m) has ~30x lower conductivity than brain and scalp (~0.33 S/m each),
creating the dominant spatial blurring of EEG compared to MEG. The lead field matrix L encodes
how each source dipole projects to each sensor through this conductor geometry.

**FreeSurfer recon-all pipeline:** Automated pipeline processing T1-weighted MRI through: motion
correction, Talairach registration, N3 bias field correction, skull stripping (watershed
algorithm), white matter segmentation, surface tessellation, inflation, and parcellation
(Desikan-Killiany or Destrieux atlas). Brainstorm imports the output from the FreeSurfer
subjects/ directory. Common failure points include temporal lobe skull stripping errors (where
the dura and temporal muscle are misclassified as brain), which create local surface errors that
propagate into the BEM and imaging kernel.

**Depth bias:** The systematic tendency of minimum norm imaging to attribute more source power
to superficial sources (close to sensors) compared to deep sources of equal true amplitude.
Arises because superficial sources project more strongly to the sensor array. Normalization
methods (dSPM, sLORETA) partially correct depth bias by dividing by the source's expected noise
amplification, which is larger for superficial sources.

**White matter surface vs. pial surface:** The white matter surface is the boundary between
white and gray matter; the pial surface is the outer boundary of gray matter. Source dipoles in
Brainstorm's surface model are placed on the white matter surface. Cortical thickness (the
distance between these two surfaces, normally 2–4 mm) is computed by FreeSurfer and can reveal
focal cortical dysplasia (FCD) as local thickening or thinning.

**Inflated surface:** The cortical surface after iterative inflation to remove sulcal folding,
preserving the topology (gyri become ridges, sulci become valleys). Used for visualization to
reveal sources buried in sulci. Does not change the source locations — only the display
geometry.

**Lead field matrix (L):** Matrix of dimensions [Nchannels x Nsources] encoding the
electromagnetic forward model: each column gives the sensor readings that would result from a
unit dipole at that source location with the specified orientation. Computed from the BEM model.
Also called the gain matrix or forward matrix.

---

## MRI Pitfalls for Epilepsy Datasets

**FreeSurfer skull stripping failures in epilepsy patients:**
Patients with prior surgery (temporal lobectomy, lesionectomy, hemispherectomy) have post-
surgical cavities filled with CSF. FreeSurfer's watershed algorithm may include these cavities
as brain tissue, producing surface tessellations that fold into the cavity and generate entirely
spurious source locations. Manual editing of the skull stripping mask (brainmask.mgz) is
required before rerunning recon-all with -autorecon2.

**MRI-negative epilepsy and subtle FCD:**
FCD type I and type II can be invisible on standard 3T T1-weighted MRI at 1 mm isotropic
resolution. The cortical surface from FreeSurfer will appear normal despite the underlying
pathology. Source maps showing focal maxima over MRI-negative cortex should prompt targeted
re-examination with: (a) 3D FLAIR at 1 mm isotropic, (b) T2w with hippocampal protocol
sequences, (c) surface-based morphometry (cortical thickness asymmetry maps from FreeSurfer),
and (d) voxel-based morphometry (VBM) for detecting subtle gray-white junction blurring.
MRI-negative source maps are not false positives by default — they may reflect genuine
generators in radiologically invisible FCD.

**Hippocampal sclerosis and the surface source model:**
Hippocampal sclerosis (mesial temporal lobe epilepsy) involves volume loss and signal change
in the hippocampus, a structure entirely internal and not represented on the cortical surface
source model. Source maxima in temporal lobe epilepsy, when using a surface-only model, will
appear on the lateral temporal cortex or temporal pole — not in the mesial structures — even
if the true generator is in the hippocampus or entorhinal cortex. This systematic mislocalization
must be noted in any research report. A volumetric source grid or a hybrid model (surface +
subcortical) is required for accurate mesial temporal localization.

**Post-implantation MRI artifacts:**
If source estimation is performed on recordings from implanted patients (SEEG or ECoG), the
MRI used for the head model should ideally be the pre-implantation MRI, not the post-
implantation MRI. Post-implantation MRI contains metal artifacts (susceptibility voids near
electrode tips) and local geometric distortions that degrade the FreeSurfer surface and
consequently the BEM and source maps. [EXPERT NOTE: Some centers perform source estimation
from scalp EEG recorded during the pre-implantation evaluation phase, which avoids this
problem entirely.]

**Skull conductivity variability:**
Individual variation in skull bone thickness and conductivity is not captured by the standard
three-shell BEM, which assigns uniform conductivity to each shell. Patients with thin temporal
squamosal bone, post-surgical calvaria defects, or calcified lesions near the skull will have
locally anomalous conductivity not reflected in the BEM. This produces systematic errors in
source localization for sources beneath the affected skull region.

**Coregistration errors in SEEG-MEG/EEG comparison:**
When comparing source maps to SEEG electrode positions, a rigid-body CT-MRI coregistration
error of 2–3 mm is clinically significant. The contact-to-brain-region labeling (using an
atlas like Desikan-Killiany or Destrieux from FreeSurfer) can be shifted by one anatomical
region if the coregistration is suboptimal. Always verify coregistration by inspecting the
overlap of skull boundaries in the fused CT-MRI before interpreting source-to-electrode
spatial relationships.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
Source localization results must not be used for clinical surgical decision-making without
independent verification by a qualified clinical team.
