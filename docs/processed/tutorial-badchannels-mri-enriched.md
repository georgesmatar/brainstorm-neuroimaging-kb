---
agent: mri-dti-expert
source_tutorial: badchannels
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 11 — Bad Channels

## Structural Neuroimaging Context

Tutorial 11 teaches identification, marking, and management of bad EEG/MEG channels in
Brainstorm. At first glance this appears to be a signal quality and software workflow topic
with no direct structural neuroimaging content. However, bad channel decisions have
non-trivial downstream consequences for every structural imaging step that follows:
BEM forward model computation, scalp surface electrode projection, topographic
interpolation on the cortical surface, and ultimately the accuracy of distributed source
estimation that depends on co-registered sensor geometry.

The structural imaging relevance centers on three interconnected problems:

1. Scalp surface electrode projection and coregistration quality depend on which channels
   are declared active — an excluded channel that lies at a geometrically important scalp
   location (vertex, temporal pole, occipital pole) removes a spatial constraint on the
   BEM forward model accuracy.

2. The BEM head model is computed for all sensors in the channel file. When a channel is
   bad, its forward field is still computed (the BEM does not know about ChannelFlag),
   but that row of the leadfield matrix is excluded from source estimation. The spatial
   coverage of the remaining good sensors determines how well the source estimation
   inverse problem is conditioned.

3. Topographic interpolation of bad channels on the scalp surface is a direct spatial
   estimation problem geometrically equivalent to the interpolation steps used in MRI
   surface parcellation — the same nearest-neighbor and spherical harmonic methods
   appear in both domains.

## Step-by-Step Expert Notes

### Step 1: Identifying Bad Channels

**Neuroimaging perspective:** The PSD-based channel quality check used here is analogous to
the signal-to-noise evaluation performed on raw DWI gradient volumes before diffusion tensor
fitting. In DWI, a corrupted gradient volume (motion spike, gradient dropout) is identified
visually or by outlier detection and excluded before tensor fitting — leaving too many
corrupted volumes degrades FA and MD maps. In EEG/MEG, leaving too many bad channels
degrades the spatial sampling of the scalp electromagnetic field.

Critically for head modeling: sensors identified as bad in this step directly determine the
effective spatial coverage of the sensor array over the scalp surface. The scalp is a 2D
closed surface (topologically a sphere), and the number and spatial arrangement of good
sensors determines the maximum spatial frequency that can be accurately resolved in the
scalp potential distribution. This has a direct analogy to the Nyquist limit in spatial
sampling on the cortical surface during parcellation.

**Common mistakes:** Clinicians used to reading MRI often assume that a bad channel is
simply "missing data" with no geometric consequence — this is incorrect. Because EEG
reference schemes (average reference, linked mastoid) redistribute the bad channel's
contribution mathematically across all other channels, a single strongly artifactual channel
can bias the spatial distribution of the entire scalp field before it is marked bad.

**CT/MRI-specific considerations:** In SEEG recordings, a "bad channel" may correspond to
an electrode contact that is located outside brain tissue — in the skull, in the subdural
space, or traversing a large sulcus. CT-MRI coregistration (rigid-body, 6 DOF) provides the
anatomical ground truth to determine where each contact sits. A contact flagged as bad
because of noise may actually be in white matter rather than gray matter, which would
explain the low-amplitude signal. [EXPERT NOTE: This anatomical interpretation of bad SEEG
contacts requires CT-MRI coregistration and is not achievable from EEG signal inspection
alone. Tools such as iELVis, SEEG-Assistant, and ALICE support automated contact
localization [VERSION - VERIFY CURRENT RELEASE].]

**Epilepsy structural imaging connection:** In epilepsy EEG, channels near the seizure onset
zone may show high-amplitude ictal activity rather than hardware noise — these should not
be marked bad. Conversely, a contact in a gliotic region (identifiable on FLAIR as
hyperintense signal) may show attenuated signals due to the insulating effect of gliosis,
which could be incorrectly flagged as hardware malfunction. [UNCERTAIN: the signal
attenuation effect of focal gliosis on SEEG contacts has not been systematically
quantified in a large published series as of the knowledge cutoff.]

### Step 2: Selecting Sensors in the Display

**Neuroimaging perspective:** The 2D topographic cap display in Brainstorm is a flattened
representation of the 3D scalp surface, typically rendered using an azimuthal equidistant
projection (nose-up convention). This is geometrically equivalent to the flat map
projections used to visualize inflated and flattened cortical surfaces in FreeSurfer
(fsaverage flat.patch surfaces). Both representations introduce spatial distortion — areas
near the projection poles (vertex in EEG, temporal poles in some flat map projections) are
compressed or expanded relative to the true 3D surface geometry.

[EXPERT NOTE: When selecting channels for bad-channel marking using the 2D topographic
view, the user is making a spatial selection decision on a distorted projection of the
3D scalp surface. Channels that appear spatially isolated in the 2D view may have
neighbors in 3D that are not visible as neighbors in the projection. This is most
problematic for temporal and occipital electrodes in the azimuthal equidistant projection,
where distortion is maximal.]

**Common mistakes:** Users may incorrectly identify channels as spatially isolated (and
therefore harder to interpolate) based on the 2D topographic view, when in 3D they are
well-surrounded by neighbors. The opposite can also occur near the projection boundary.

### Step 3: Marking Bad Channels

**Neuroimaging perspective:** This is the most structurally consequential step from an MRI
and head modeling perspective. When ChannelFlag is set to -1 for a channel, that channel is
excluded from:

- SSP and ICA decompositions (affects artifact rejection quality)
- Noise covariance matrix estimation (affects inverse solution regularization)
- The source estimation inverse problem (the active leadfield columns change)

**BEM forward model accuracy and bad channel distribution:**

The BEM (boundary element model) forward model computes, for each source dipole on the
cortical surface, the predicted signal at every sensor. This computation depends on the
geometry of three nested shells: scalp (outer boundary), skull (middle shell, low
conductivity ~0.01 S/m), and inner skull/brain (inner boundary, ~0.33 S/m).

The accuracy of the forward model is uniform across sensors — the BEM does not degrade for
specific sensors. However, when sensors are removed (bad channels), the inverse problem
loses spatial constraints for the cortical regions that those sensors were most sensitive to.

The sensitivity of a sensor to a cortical region follows an approximately quadratic falloff
with distance and is further shaped by the skull layer. Temporal and frontal sensors
(closest to anterior and lateral cortex) are most sensitive to superficial lateral sources.
Midline sensors (Cz, Pz) are most sensitive to medial wall sources (supplementary motor
area, precuneus, posterior cingulate). Occipital sensors sample the visual cortex and
posterior occipital sources.

[EXPERT NOTE: If bad channels cluster in one scalp region (e.g., three contiguous left
temporal electrodes are bad), the inverse problem becomes systematically under-constrained
for sources in the left temporal lobe — precisely the most epileptogenic region in temporal
lobe epilepsy. This spatial clustering of bad channels can introduce localization bias in
source estimation that mimics or masks ipsilateral temporal pathology. This effect is not
corrected by interpolation because interpolation fills only the display, not the forward
model rows used in source estimation.]

The practical implication: before running `Process > Sources > Compute head model` in
Brainstorm, the distribution of good channels should be audited spatially. A single bad
channel at an isolated location (e.g., Fp2 alone) is much less consequential than a cluster
of four bad temporal electrodes.

**Spatial interpolation of bad channels on the scalp surface:**

The topographic display in Brainstorm interpolates bad sensor positions for visualization
using spatial interpolation from neighboring sensors. The interpolation method is
[UNCERTAIN: not explicitly specified in the Tutorial 11 source; common methods in EEG
software include spherical spline interpolation (Perrin et al., 1989) and nearest-neighbor
averaging]. Spherical spline interpolation is the standard recommended by EEGLAB and
MNE-Python because it respects the curved geometry of the scalp surface.

[EXPERT NOTE: Spherical spline interpolation for bad channel reconstruction on the scalp
surface is mathematically related to the thin-plate spline and kriging methods used for
MRI spatial normalization (ANTs SyN, FSL fnirt) and cortical thickness interpolation in
FreeSurfer. Both settings require solving a system of equations that penalizes the squared
Laplacian of the interpolated field — this is the "smoothness" regularization that makes
interpolation well-posed. The key difference: in head modeling, interpolation is for display
only; for MRI normalization, the warp field is applied to actual data.]

It is critical to understand that topographic interpolation of bad channels in Brainstorm
is a visualization tool, not a data reconstruction tool. The interpolated values are NOT
written back into the data matrix and are NOT used in source estimation. This is consistent
with the consensus position in the EEG field (EEGLAB, MNE documentation) that bad channel
interpolation for analysis purposes requires re-running the full preprocessing pipeline with
interpolated channels substituted.

**CT/MRI-specific considerations:** For SEEG (depth electrodes), there is no concept of
spatial interpolation between neighboring contacts — each contact samples a distinct brain
region, and neighbors along the same electrode shaft sample different depths through the
same cortical/subcortical structure. Bad SEEG contacts cannot be meaningfully interpolated
from neighbors the way scalp EEG channels can. The structural justification for this is
rooted in the anatomy: scalp EEG sensors sample an overlapping continuous field across a
smooth convex surface (the scalp), whereas SEEG contacts sample discrete, anatomically
distinct, and often non-redundant tissue compartments along a linear trajectory.

**Epilepsy structural imaging connection:** FreeSurfer cortical thickness asymmetry analysis
can identify subtle focal cortical dysplasia (FCD) or hippocampal sclerosis that is MRI-
negative at standard resolution. These structural abnormalities are typically in the same
hemisphere as the seizure onset zone. If bad channels cluster over the affected hemisphere
(which may occur because the epileptogenic cortex generates high-amplitude ictal discharges
that saturate nearby electrodes), the source estimation of interictal discharges will be
spatially biased away from the true generator — an error that compounds with any existing
MRI-negative ambiguity.

### Step 4: Managing Bad Channels from the Database Explorer

**Neuroimaging perspective:** Batch management of bad channels across multiple files is the
EEG equivalent of consistent atlas-based parcellation across multiple subjects in a
FreeSurfer group study. In FreeSurfer recon-all pipelines, every subject must have the same
parcellation scheme applied (e.g., Desikan-Killiany 68-region atlas) so that ROI-to-ROI
structural connectivity matrices are comparable across subjects. Similarly, bad channel
status must be consistent across recording sessions and subjects so that sensor-space
comparisons (e.g., group-level ERF topographies) are not confounded by variable spatial
sampling.

[EXPERT NOTE: In a multi-session epilepsy study with pre-ictal, ictal, and post-ictal
recordings, the same electrode may be bad in the ictal session (signal saturation from
high-amplitude discharges) but good in pre-ictal and post-ictal sessions. Applying the
batch "mark all bad" operation across all sessions in this scenario would incorrectly
exclude a good channel from the pre- and post-ictal data, reducing spatial coverage
precisely when it is most needed for connectivity analysis.]

### Step 5: Bad Channels During Epoching and Averaging

**Neuroimaging perspective:** The variable effective trial count per channel (N_effective(ch))
creates a situation where different scalp regions contribute different amounts of statistical
power to the averaged evoked response. This is structurally analogous to the variable
smoothing kernel sizes used in surface-based smoothing of cortical thickness maps in
FreeSurfer — regions near sulcal fundi (which have fewer vertices contributing to their
averages due to high curvature) may appear artificially smooth relative to gyral crowns.

The consequence for source estimation from averaged data: the noise covariance matrix, which
is estimated from baseline periods, implicitly assumes stationarity in sensor quality across
trials. If a channel is bad in 30% of trials, its noise variance estimate is computed from
70% of the data — this is an inconsistency that can bias the regularization of the minimum
norm inverse solution.

[EXPERT NOTE: Modern approaches to this problem (implemented in MNE-Python and partially
in Fieldtrip) use trial-weighted covariance estimation that accounts for variable channel
availability across epochs. Brainstorm's handling of this [UNCERTAIN: whether Brainstorm
applies trial-weighted covariance or simply uses the effective good trials for covariance
estimation] should be verified before interpreting source estimates from datasets with
many intermittently bad channels.]

**Epilepsy structural imaging connection:** For single-trial source imaging of interictal
epileptiform discharges (IEDs), each spike trial is typically processed individually rather
than averaged — this makes the bad channel status of individual trials more consequential.
A trial where frontal channels are transiently bad (due to a muscle burst preceding the
spike) will produce a spatially biased source map for that trial. Systematic bias in spike
source maps can produce spurious propagation patterns that resemble structural connectivity
patterns from DTI tractography — a coincidence that should not be interpreted as causal.

### Step 6: Bad Channel Storage on the Hard Drive

**Neuroimaging perspective:** The dual-field storage requirement for raw files
(mat.ChannelFlag AND mat.F.channelflag) reflects the layered data model of Brainstorm,
where raw continuous recordings preserve the original acquisition structure. This is
structurally analogous to the difference between FreeSurfer's native surface space and the
MNI volumetric space — the same anatomical information exists in two coordinate systems
that must be kept consistent. Updating one without the other (e.g., writing a FreeSurfer
surface parcellation to native space but failing to update the MNI-space label files)
produces errors in cross-subject analyses.

For scripted quality control pipelines — essential in large epilepsy multicenter datasets —
programmatic access to ChannelFlag enables automated bad channel auditing before any source
estimation step. The recommended practice before running the BEM head model computation is
to export a channel quality report (list of bad channels per file, per session) and verify
that the spatial distribution of good channels meets the forward model spatial coverage
requirements.

## Key Structural Imaging Concepts Introduced

**BEM forward model spatial coverage** — The set of cortical regions for which the inverse
problem is well-constrained depends on the spatial arrangement of good (active) sensors.
Sensors excluded as bad remove their forward model rows from the inverse solve, creating
dead zones of reduced sensitivity in specific cortical regions determined by the anatomy
of the missing sensor's position on the scalp.

**Scalp surface spatial interpolation** — The reconstruction of field values at excluded
sensor positions using neighboring sensor measurements. Standard method is spherical spline
interpolation (Perrin et al., 1989), which respects the curved geometry of the scalp and
produces smooth reconstructions. Used for display only in Brainstorm; does not reconstruct
data for analysis.

**Sensor projection onto scalp surface** — The process of mapping digitized 3D electrode
positions onto the BEM scalp surface mesh for forward model computation. Bad channels
identified before this step should be excluded from the projection so they do not introduce
geometric inconsistencies in the leadfield matrix.

**Forward model leadfield matrix** — An N_sensors x N_sources matrix where entry (i,j)
represents the predicted signal at sensor i from a unit dipole at source j. Rows
corresponding to bad channels are excluded during source estimation. The condition number
of the remaining submatrix determines the stability of the inverse solution.

**Spatial sampling density on scalp** — The effective angular resolution of the sensor
array on the scalp surface, analogous to the spatial resolution of a cortical parcellation.
High-density EEG (256 channels) provides approximately 1 cm inter-electrode spacing;
standard clinical EEG (64 channels) provides approximately 3 cm. Bad channels reduce the
effective density locally, degrading spatial resolution in that scalp region.

**Gliosis signal attenuation** — A structural MRI concept (FLAIR hyperintensity marking
reactive gliosis) with a potential SEEG correlate: gliotic tissue surrounding an electrode
contact may attenuate the local field potential due to altered extracellular resistance,
potentially causing a contact in an epileptogenic gliotic region to be misidentified as bad.
[UNCERTAIN: this mechanism has not been systematically studied in published SEEG literature
as of the knowledge cutoff.]

**Rigid-body CT-MRI coregistration** — 6 degrees of freedom (3 translations, 3 rotations)
registration of post-implantation CT to pre-surgical MRI, used to assign anatomical labels
to SEEG contacts. A prerequisite for interpreting why a specific SEEG contact is bad in
structural terms (e.g., contact in sulcus, in white matter, in skull). Registration error
propagates directly to contact localization error, which compounds with the uncertainty
in determining whether a bad contact is in or adjacent to the seizure onset zone.

## MRI Pitfalls for Epilepsy Datasets

**Clustered bad channels over the epileptogenic hemisphere:** When multiple electrodes over
one hemisphere are simultaneously bad (due to ictal artifact, patient movement during
seizure, or hardware failure), source estimation during or after the ictus will be spatially
biased toward the contralateral hemisphere. This can produce false lateralization that
contradicts the structural MRI lesion hypothesis. Always audit bad channel spatial
distribution before interpreting interictal source maps.

**MRI-negative epilepsy and bad channel bias:** In MRI-negative cases, the seizure onset
zone is defined electrographically and supported by SEEG rather than by a visible MRI
lesion. If SEEG contacts near the hypothesized onset zone are systematically bad (which
may occur because high-frequency oscillations and ictal discharges can saturate recordings),
the network analysis loses its most informative nodes. This is the worst-case scenario for
bad channel exclusion in epilepsy: the most important electrodes become unavailable exactly
when the signal of interest (ictal, peri-ictal HFO) is present.

**FreeSurfer skull stripping errors near bad channel regions:** This is an indirect
connection, but relevant: temporal lobe skull stripping errors in FreeSurfer (the most
common failure site, typically at the temporal poles where CSF, meninges, and temporal
muscle are hard to distinguish) can produce incorrect inner skull surface meshes in the BEM
model. If temporal electrodes are also bad, the combined effect is both degraded forward
model geometry and reduced spatial sampling in the same region — a compounding error that
can systematically bias all temporal lobe source estimates. [EXPERT NOTE: Temporal lobe
skull stripping failures in FreeSurfer typically require manual correction using
`recon-all -skullstrip -wsthresh <value>` with an adjusted watershed threshold, or
replacement of the brainmask.mgz with a manually edited version.]

**Coregistration error amplification by bad channels:** Rigid-body CT-MRI coregistration
error (typically 1-3 mm for well-registered acquisitions) produces a systematic spatial
offset between the true and modeled electrode positions. When this error occurs in a region
already depleted of sensors by bad channel exclusion, the spatial interpolation used to
infer the field at the coregistered position has a larger support radius and thus a larger
interpolation error. The result is that coregistration error has a larger effective impact
on source estimation in regions with sparse good channel coverage.

**SEEG contact localization in white matter vs. gray matter:** CT-bright electrode contacts
that appear to be within gray matter on MRI may actually be at the gray-white matter
boundary or within subcortical white matter, depending on the precision of the
coregistration. A contact in white matter will show reduced gamma-band power and altered
connectivity metrics compared to a true gray matter contact — this signal change could be
misread as hardware malfunction and lead to incorrect bad channel marking. FreeSurfer's
aparc+aseg volumetric parcellation provides the tissue classification needed to resolve this
ambiguity, but requires accurate CT-MRI coregistration as a prerequisite.

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
CT and MRI-based electrode localization for SEEG requires specialist clinical validation.
