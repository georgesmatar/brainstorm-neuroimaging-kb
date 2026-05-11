---
agent: mri-dti-expert
source_tutorial: difference
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Difference
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 25 — Difference

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation and EEG/MEG source analysis for clinical decisions must be performed
by qualified neuroradiologists, neurologists, and neurosurgeons.

---

## Structural Neuroimaging Context

Tutorial 25 occupies a pivotal position in the Brainstorm pipeline: it teaches the rules
governing condition contrasts on source-reconstructed data. While the tutorial uses an
auditory oddball (Mismatch Negativity) paradigm as its example, every principle it
establishes — sign ambiguity in current-density maps, the distinction between A-B and
|A|-|B|, the order of rectification relative to normalization — applies directly and
critically to structural-imaging-constrained source maps.

The source maps consumed in this tutorial are not raw sensor signals. They are the output
of a forward model whose geometry is defined entirely by the individual subject's MRI
anatomy: the cortical surface tessellation produced by FreeSurfer recon-all, the head model
(BEM or single-sphere), and the source-space grid constrained to the white matter surface
normal vectors. Understanding what those anatomical inputs contribute is essential for
interpreting the sign rules this tutorial teaches.

The following enrichment unpacks the structural neuroimaging basis of every major conceptual
step, with special attention to epilepsy source localization and the interpretation of
difference maps on a folded cortical surface.

---

## Step-by-Step Expert Notes

### Step 1: Understanding Sign of Signals

**Neuroimaging perspective:**
The sign problem in MEG/EEG source maps is not arbitrary — it is a direct consequence of
cortical folding geometry. When FreeSurfer reconstructs the cortical surface, each vertex
receives a surface normal vector pointing outward from the white matter boundary toward
the pial surface. For a constrained dipole model, the single allowed orientation at each
vertex is that normal vector. The polarity of the resulting source time series therefore
encodes whether the net population current is flowing away from or toward the white matter
surface at that vertex.

This means that two gyri on opposite sides of a sulcus will have surface normals pointing
in nearly opposite directions. A single thalamo-cortical input arriving synchronously at
both gyral walls will produce source estimates with opposite signs, even though they
represent identical neurophysiology. This sulcal-orientation dependency is why the sign of
A-B cannot be naively used to infer which condition is neurophysiologically "stronger" at
a given location: the sign conflates physiology with anatomy.

For unconstrained source models (three orthogonal dipoles per vertex), the issue is
different: no anatomical constraint is imposed, so the sign of any individual component
(x, y, z) is even less interpretable in isolation. The norm is the only geometrically
meaningful scalar for unconstrained sources.

**Common mistakes:**
Beginners often assume that positive A-B values indicate "more activation in condition A"
and negative values indicate "more activation in condition B." This is only valid at the
sensor level where polarity reflects physical field geometry, not at the source level where
polarity reflects the orientation of the reconstructed dipole relative to the cortical
normal — which varies vertex-by-vertex with sulcal anatomy.

**CT/MRI-specific considerations:**
The cortical surface that defines dipole orientations is produced by FreeSurfer from a
T1-weighted MRI. Errors in the T1 — motion artifact, poor gray-white contrast in regions
of thin cortex (e.g., insular cortex, orbitofrontal cortex), or skull-stripping failures
near the temporal poles — can introduce local surface normal errors. These errors propagate
directly into sign artifacts in source maps. In epilepsy populations with MRI-positive
focal cortical dysplasia (FCD), the abnormal cortical architecture (blurred gray-white
boundary, abnormal sulcation) may cause local surface reconstruction errors that generate
spurious sign patterns in source maps adjacent to the lesion.

**Epilepsy structural imaging connection:**
In temporal lobe epilepsy, the hippocampus is a critical deep structure. Standard
surface-constrained (cortical-only) source models do not include hippocampal generators.
If hippocampal current sources contribute to the scalp signal, they will be incorrectly
projected onto the nearest cortical surface vertex, producing sign artifacts in lateral
temporal cortex. Deep source models or volume-based (beamformer) approaches are more
appropriate when hippocampal generators are suspected.

---

### Step 2: MEG/EEG Sensor Difference

**Neuroimaging perspective:**
At the sensor level, sign is determined by the physical geometry of the MEG sensors
(gradiometers or magnetometers) or EEG electrodes relative to the current dipole. For a
given sensor, the contribution of a dipole depends on its location, orientation, and
magnitude — captured by the lead field vector in the forward model. The forward model
itself is computed from the head model geometry (BEM or sphere), which is derived from
the MRI-segmented anatomy.

An important implication: two subjects with different head shapes and different cortical
folding patterns will have different lead field matrices. The sensor-level polarity of a
given cortical source will therefore differ across subjects. This is why sensor-level
A-B maps are not directly group-comparable without source reconstruction and anatomical
normalization.

**Common mistakes:**
The tutorial explicitly states: "Never use an absolute value on sensor data." The
structural neuroimaging reason is that sensor-level sign reflects a real physical quantity
(field polarity) that encodes spatial information about the source. Rectifying before
differencing erases the differential polarity pattern that localizes the source in
sensor space — the very pattern used by beamformers and dipole fits to determine source
position and orientation.

**CT/MRI-specific considerations:**
MEG head position relative to the sensor array is recorded at each run. Small head
movements between the standard and deviant epochs — especially in patients who are
uncomfortable (as may occur with SEEG-implanted subjects) — can produce artifactual
sensor-level differences that have no neurophysiological basis. Head position correction
(MaxFilter in Elekta/MEGIN systems [VERSION - VERIFY CURRENT RELEASE]) or careful
coregistration quality assessment is essential before interpreting sensor-level condition
differences.

**Epilepsy structural imaging connection:**
In focal epilepsy, interictal epileptiform discharges (IEDs) produce large amplitude
sensor signals. If an IED occurs more frequently during one condition than another due
to arousal-state differences, the resulting sensor-level A-B difference will contain
an IED confound. Careful IED rejection or explicit IED-stratified analysis is required
before interpreting sensor-level condition contrasts in epilepsy patients.

---

### Step 3: Constrained Source Difference

**Neuroimaging perspective:**
Constrained source maps are computed with dipole orientations fixed to the cortical
surface normal at each vertex. The anatomical origin of this constraint is the FreeSurfer
white matter surface: specifically, the outward normal to the triangulated mesh at each
vertex. Brainstorm reads these normals from the FreeSurfer `lh.white` and `rh.white`
surface files in the subject's `surf/` directory.

The resulting source time series at each vertex encodes activity in a single spatial
direction defined by local cortical geometry. This is an anatomically motivated
simplification: pyramidal neurons in cortical layer 5 project their apical dendrites
radially, so the dominant dipole direction is indeed approximately normal to the cortical
sheet. However, in regions of high curvature (fundus of sulci, gyral crowns), the normal
vector rotates rapidly along the surface, and two adjacent vertices may have substantially
different orientations. This introduces spatial autocorrelation of sign across the surface
that must be understood when interpreting A-B maps.

The key insight for interpreting constrained-source A-B maps: a sign reversal across a
sulcal bank is not evidence of a condition difference — it is the expected consequence of
opposite normal orientations on the two walls of the sulcus. A true condition difference
should produce consistent polarity on each gyral surface independently.

**Common mistakes:**
Misreading sulcal sign reversals as condition effects is a frequent error. The |A|-|B|
map, while less sensitive, is immune to this because it operates on magnitudes. When
visualizing A-B source maps, always overlay the sulcal depth map (available in FreeSurfer
as `?h.sulc`) to distinguish sign reversals due to sulcal geometry from those due to
genuine condition differences.

**Tractography notes:**
While tractography is not directly computed at this step, it is worth noting that the
white matter fibers connecting two cortical regions impose constraints on their expected
source covariance. If two regions are strongly connected by a white matter tract (e.g.,
arcuate fasciculus connecting superior temporal and inferior frontal cortex in the context
of auditory processing), their source time series should be correlated. A-B differences
at two structurally connected vertices that show identical spatial patterns provide
stronger evidence of a genuine condition effect than isolated differences at single vertices.

**Epilepsy structural imaging connection:**
For epilepsy source localization research, A-B between ictal and interictal states at
the constrained source level is used to identify the epileptogenic zone as the region
of maximal ictal excess. This is only valid if the source reconstruction is topographically
accurate — which requires a high-quality individual head model built from an artifact-free
T1 MRI. Patients with metal SEEG electrodes in situ present a complication: metal
susceptibility artifact in the T1 can distort the cortical surface reconstruction near
electrode trajectories, introducing surface normal errors in those regions.

---

### Step 4: Unconstrained Source Difference

**Neuroimaging perspective:**
Unconstrained sources are appropriate when the anatomical prior (normal-to-cortex
orientation) cannot be trusted — either because the cortical surface reconstruction is
unreliable (poor MRI quality, FCD with abnormal architecture) or because the source of
interest is not pyramidal cortex (e.g., subcortical structures, white matter tracts, or
deep gray matter nuclei such as the thalamus or basal ganglia).

For unconstrained sources, the three components (x, y, z in scanner coordinates) at each
grid point represent independent degrees of freedom. The norm — Euclidean magnitude of the
three-component vector — is the natural scalar representation. The two difference measures
(Norm(X-Y) and Norm(X)-Norm(Y)) capture fundamentally different aspects of between-condition
change:

- Norm(X-Y): sensitive to any vectorial change, including pure orientation rotation with
  no amplitude change. This is geometrically equivalent to the Euclidean distance between
  the two condition vectors in the 3D dipole space at that grid point. It is always
  non-negative.

- Norm(X)-Norm(Y): sensitive only to amplitude differences, insensitive to orientation
  rotation. This is signed — positive means condition A has larger amplitude. This measure
  is appropriate when the question is "where does amplitude differ?" rather than "where does
  the dipole vector differ?"

**Common mistakes:**
Confusing Norm(X-Y) with Norm(X)-Norm(Y) has significant consequences. If the epileptogenic
zone shifts its dominant dipole orientation between ictal onset and sustained seizure (as can
occur when recruitment of adjacent tissue changes the net dipole direction), Norm(X-Y) will
detect this but Norm(X)-Norm(Y) will not, because the amplitude may remain similar even as
the orientation rotates. Researchers should report which measure was used and justify the
choice based on their hypothesis.

**CT/MRI-specific considerations:**
Deep source localization with unconstrained models near SEEG electrode trajectories requires
care: the electrode metal creates susceptibility artifacts in MRI that can distort the local
geometry of the MRI-derived source grid. In post-implantation T1 MRI (sometimes used for
verification), electrode artifact can extend 5-10 mm depending on electrode material
(iridium less than tungsten). This must be accounted for when interpreting source estimates
in regions near electrode contacts.

**Epilepsy structural imaging connection:**
Mesial temporal lobe epilepsy involves deep generators in hippocampus and entorhinal cortex.
These structures are poorly modeled by a cortical-surface-constrained source grid. Volume-
based source grids (beamformer or MNE on a regular volumetric grid) with unconstrained
orientations are more appropriate for these sources. Norm(X-Y) between ictal and interictal
beamformer maps can reveal mesial temporal source displacement between states. However, BEM
accuracy degrades for deep sources (deeper than ~3-4 cm from the skull inner surface)
[EXPERT NOTE: Accuracy of BEM for deep sources is well-documented in the forward modeling
literature; FEM provides better accuracy for deep structures but is more computationally
expensive].

---

### Step 5: Source Normalization and Difference

**Neuroimaging perspective:**
Source normalization (Z-score, dSPM, sLORETA) serves a structural purpose beyond statistics:
it compensates for depth bias in electromagnetic source reconstruction. MNE-type (minimum
norm estimation) methods inherently favor superficial cortical sources because deeper sources
require larger currents to produce the same scalp field — they are "penalized" by the L2
norm regularization. This creates an artifactual depth-amplitude gradient that is not
physiologically meaningful.

dSPM (Dynamic Statistical Parametric Mapping) normalizes by dividing the MNE estimate by
its baseline noise standard deviation, producing an F-statistic-like map. This partially
compensates for depth bias because superficial sources also have larger noise (they are
closer to sensors). sLORETA applies a different resolution kernel that explicitly enforces
zero localization error for a single dipole by normalizing by the source space resolution
matrix — again providing partial depth correction.

Z-score normalization relative to a pre-stimulus baseline is more straightforward: it
expresses each vertex's activity as standard deviations above the mean baseline activity
at that vertex. Because each vertex is normalized relative to its own baseline, depth bias
is reduced: deep vertices with low absolute amplitude will have their activity expressed
relative to their own low-amplitude baseline, making them more comparable to superficial
vertices.

**Common mistakes:**
The tutorial explicitly flags: computing Z-score of absolute values (Z-score(abs(source)))
inflates Z-scores. The structural neuroimaging reason is that the absolute value transforms
a zero-mean Gaussian baseline into a half-normal distribution. The mean of the half-normal
is non-zero (it equals sigma * sqrt(2/pi)), so subtracting the baseline mean from the
rectified signal underestimates the true baseline level, inflating the Z-score numerator.
This bias is largest at vertices with high baseline variance — precisely the superficial
cortical vertices that already have highest amplitude.

**CT/MRI-specific considerations:**
Baseline normalization at the source level is computed vertex-by-vertex using the pre-
stimulus period. If the pre-stimulus baseline contains residual IED activity (common in
epilepsy patients even in nominally "resting" baseline periods), the baseline mean and
variance will be inflated by epileptic transients. This inflated baseline will suppress
the Z-score of genuine ictal activity at affected vertices, creating false negatives near
the epileptogenic zone. Careful visual inspection and, if necessary, IED rejection in
the baseline window is required before source-level Z-score normalization in epilepsy
datasets.

**Epilepsy structural imaging connection:**
For multi-subject epilepsy studies comparing patients to controls or comparing pre- and
post-surgical states, source normalization is mandatory before group averaging. The
combination of individual MRI anatomy (→ individual source grids) with group-level
morphing (MNI normalization via FreeSurfer's spherical registration to fsaverage) provides
the anatomical alignment needed for group-level Z-score difference maps. FreeSurfer's
fsaverage template defines a common vertex labeling across subjects; Z-score maps in this
common space can be averaged or compared statistically across individuals.

---

### Step 6: Computing Absolute Difference (|A|-|B|) in Brainstorm

**Neuroimaging perspective:**
The pipeline in this step — |deviant|-|standard| → band-pass filter → Z-score normalization
— produces a spatial map that answers: "At which cortical vertices does the deviant condition
have greater absolute amplitude than the standard, expressed in baseline standard deviations?"

The spatial resolution of this map is determined by two factors: (1) the density of the
cortical surface tessellation (FreeSurfer default: ~300,000 vertices per hemisphere before
downsampling; Brainstorm typically uses a decimated version with ~15,000 vertices per
hemisphere), and (2) the electromagnetic spatial resolution of the source reconstruction
method. For MNE on a 15,000-vertex surface, the point-spread function has a full-width-
half-maximum (FWHM) of approximately 20-30 mm for superficial sources, meaning that the
map cannot distinguish sources separated by less than ~20 mm. This is a fundamental
electromagnetic resolution limit, not a software limitation.

**Common mistakes:**
The tutorial notes that short epochs are not ideal for filtering below 40 Hz. The structural
explanation: band-pass filtering requires a segment long enough to contain at least several
cycles of the lowest frequency of interest. For a 40 Hz low-pass, the concern is actually
at the low-frequency end — if the epoch is, say, 500 ms long, the lowest resolvable
frequency is ~2 Hz. However, applying sharp filters to short epochs generates Gibbs-ringing
edge artifacts that can appear as spurious high-amplitude events at the epoch boundaries.
These edge artifacts have a specific spatial distribution: they project onto the cortical
surface according to the lead field of whatever sensor picks them up, potentially creating
fictitious "sources" near the corresponding scalp projection areas.

**CT/MRI-specific considerations:**
The band-pass filter artifact mentioned above interacts with the spatial structure of the
BEM head model: artifact signals at specific sensors will back-project through the inverse
operator to specific cortical regions determined by the lead field topology. For MEG
gradiometers, the back-projection of a sensor artifact is spatially compact and superficial;
for EEG, it tends to be more diffuse. Recognizing the expected spatial signature of filter
artifacts (localized to regions near the sensor generating the artifact) helps distinguish
them from genuine source effects in the difference map.

**Epilepsy structural imaging connection:**
The exploratory pipeline structure used here — compute difference, filter, normalize, inspect
— is directly applicable to epilepsy research. For SEEG-recorded seizures, the equivalent
would be: compute |ictal source map| - |interictal source map|, apply frequency-specific
band-pass filter (e.g., 80-250 Hz for high-frequency oscillations), Z-score normalize, then
inspect the resulting map for spatial patterns consistent with the resection zone. The
locations of positive Z-score peaks on the cortical surface can be compared to the SEEG
electrode contact positions (localized via CT-MRI coregistration) to validate whether the
electromagnetically-identified source corresponds to a depth-recording contact showing ictal
onset.

---

### Step 7: Computing Relative Difference (A-B) in Brainstorm

**Neuroimaging perspective:**
The relative difference map (A-B, without rectification) is the appropriate input for any
analysis that requires preserving signal polarity. On the cortical surface, this map will
show a characteristic dipolar spatial pattern: adjacent gyral walls with opposite normals
will show opposite sign, even for a single localized source. This is not evidence of two
sources — it is the surface current dipole's signature on a folded cortex.

The tutorial notes that A-B provides "more spatial and temporal contrast" than |A|-|B|.
Structurally, this occurs because A-B preserves the full vector subtraction in the one-
dimensional (constrained) source space: it can detect differences where one condition's
dipole has flipped polarity relative to the other (e.g., due to a laminar current flow
reversal). The |A|-|B| measure would show near-zero for two signals that are equal in
magnitude but opposite in sign — a situation that represents a maximal physiological
difference, not zero difference.

**Common mistakes:**
Misinterpreting the spatial polarity pattern of A-B as indicating two separate sources.
The standard approach is to visualize the A-B map on the inflated cortical surface (which
unfolds sulci for visualization) while keeping in mind that neighboring gyral and sulcal
vertices carry opposite-sign normals. FreeSurfer's inflated surface preserves sulcal/gyral
labeling via the `?h.sulc` curvature map, which should always be overlaid when interpreting
signed source maps to prevent this error.

**Tractography notes:**
In the context of auditory processing (MMN paradigm), the A-B source map reflects the
difference in current density between deviant and standard stimuli. The spatial extent of
this difference on the cortical surface is shaped by the anatomical connectivity of the
auditory network: superior temporal plane (Heschl's gyrus, primary auditory cortex),
superior temporal sulcus (association cortex), and inferior frontal gyrus (prediction
error signaling, pre-motor cortex). The white matter pathways connecting these regions
— the arcuate fasciculus, superior longitudinal fasciculus — constrain which vertices can
show correlated A-B responses. DTI tractography of these pathways provides the structural
substrate for interpreting why the A-B difference is spatially distributed in the observed
pattern rather than confined to a single gyrus.

**Epilepsy structural imaging connection:**
In epilepsy, the signed A-B source map between ictal and interictal states encodes the
polarity of the net current change at each cortical vertex during seizure. Seizure onset
zones in focal cortical dysplasia often show a specific source signature: a rapid polarity
reversal of the dominant current direction as the discharge transitions from interictal
spike to ictal discharge. This polarity reversal would appear as a sign change in the A-B
time series at the FCD vertex, which is detectable only in the A-B map (not in |A|-|B|).
Identifying this signature requires knowing the precise cortical location of the FCD from
the T2/FLAIR MRI, which underscores the importance of multimodal MRI-source integration.

---

### Step 8: Difference of Means Across All Trials

**Neuroimaging perspective:**
Computing mean(FilesA) - mean(FilesB) across individual trials rather than from pre-averaged
files provides a more statistically robust difference estimate because it uses the full trial
sample and allows variance estimation for subsequent t-tests. However, the quality of this
estimate depends critically on the stationarity of the source reconstruction across trials.

Source reconstruction is applied independently to each trial. For EEG, this is
straightforward. For MEG, if head position changes between trials (or between runs, as
noted in the tutorial), the lead field matrix used for reconstruction will be mismatched
to the actual sensor-head geometry. Brainstorm uses the head position recorded at the
start of each run; within-run head movement (corrected by MaxFilter in Neuromag systems
[VERSION - VERIFY CURRENT RELEASE]) is not independently handled at the trial level. The
tutorial correctly identifies between-run averaging as an approximation.

**CT/MRI-specific considerations:**
In clinical epilepsy studies, the "trials" in a single-condition comparison may span multiple
recording sessions (e.g., multiple EEG-fMRI sessions, or repeated SEEG recordings of
spontaneous seizures). Between-session coregistration of the head position to the MRI is
required: the digitized head shape or fiducial landmarks from each session must be
co-registered to the same MRI, and the resulting head models must be verified to be
consistent. Errors in this coregistration directly affect the source lead field used for
each session's trial-level estimates, introducing systematic biases in the mean difference.

**Epilepsy structural imaging connection:**
The trial-level difference of means framework is directly applicable to single-patient
epilepsy analyses when large numbers of spontaneous IEDs are available (typically 50-500
per hour of interictal recording). Computing mean(IED source maps) - mean(non-IED baseline
source maps) at the individual-trial level, across hundreds of IED trials, provides a
high-spatial-density estimate of the IED network. The resulting difference map — Z-scored
and overlaid on the patient's individual FreeSurfer cortical surface — represents the
individual patient's IED propagation network in anatomically labeled space. This is a
core technique in non-invasive epileptogenic zone estimation and directly informs SEEG
electrode implantation hypotheses.

---

### Step 9: Time-Frequency Differences

**Neuroimaging perspective:**
Time-frequency (TF) power maps represent spectrotemporal energy at each cortical vertex
(for source-space TF) or each sensor. Power is always non-negative (it is a squared
quantity), which eliminates the sign ambiguity that complicates time-domain source
differences. This makes TF power difference maps more straightforward to interpret:
positive values unambiguously indicate higher oscillatory energy in condition A.

However, source-space TF maps introduce an additional layer of structural dependency:
the TF decomposition is applied to the reconstructed source time series, which have
already been shaped by the cortical surface geometry and the head model. The spatial
resolution of source-space TF power maps inherits the electromagnetic spatial resolution
of the source reconstruction — approximately 20-30 mm FWHM as noted above.

**Common mistakes:**
Applying source-space TF power analysis to unconstrained source estimates requires special
care: the power at each grid point is the sum of squared components (norm squared),
Px + Py + Pz. This is equivalent to Norm(X)^2. The difference of norms squared,
Norm(X)^2 - Norm(Y)^2, is the appropriate power difference for unconstrained sources.
Using only one component's power (e.g., Pz) would be anatomically arbitrary and
orientation-dependent.

**Tractography notes:**
Frequency-specific source-space power differences have a direct connection to DTI-derived
structural connectivity. White matter tracts connect cortical regions that show correlated
oscillatory activity. In the auditory system, the superior longitudinal fasciculus and
arcuate fasciculus link the temporal and frontal sources that show differential gamma-band
power in deviant vs. standard conditions. DTI tractography of these pathways, combined
with source-space TF power differences, constitutes a structure-function analysis:
identifying which anatomical tracts are the white matter substrate of the observed
condition-specific oscillatory network.

[EXPERT NOTE: The relationship between DTI-derived structural connectivity and MEG/EEG
functional connectivity is not deterministic — anatomical connections are necessary but
not sufficient for functional coupling, and functional coupling does not require direct
monosynaptic anatomical connections. Any structure-function claim must be stated
probabilistically.]

**Epilepsy structural imaging connection:**
TF power differences are the cornerstone of high-frequency oscillation (HFO) analysis in
epilepsy research. HFOs (ripples: 80-250 Hz; fast ripples: 250-500 Hz) are proposed
biomarkers of the epileptogenic zone. Source-space TF power difference maps between
ictal and interictal states in the HFO band can, in principle, identify cortical foci
with elevated ictal HFO power. However, the standard electromagnetic spatial resolution
(~20 mm) is insufficient to distinguish individual HFO-generating microcolumns (which
span ~1-2 mm in cortex). HFO detection is therefore primarily a SEEG technique; source-
space TF maps provide complementary network-level information, not the spatial precision
needed for HFO localization per se.

For clinically practical epilepsy research, the most useful TF difference maps are in
the gamma (30-80 Hz) and beta (13-30 Hz) bands: gamma increases and beta decreases
(event-related desynchronization) are reliably detectable at the spatial resolution of
MEG/EEG source reconstruction and correlate with regions of high metabolic activity on
FDG-PET and BOLD fMRI.

---

## Key Structural Imaging Concepts Introduced

**Cortical surface normal vector** — At each vertex of the FreeSurfer white matter surface
tessellation, the outward-pointing unit vector perpendicular to the local surface patch.
This vector defines the single allowed dipole orientation in constrained MEG/EEG source
models. Its direction depends entirely on local cortical folding geometry, varying by up
to 180 degrees between adjacent gyral and sulcal surfaces.

**Sulcal sign reversal artifact** — The expected appearance of opposite-sign source
estimates on the two facing walls of a sulcus, produced by their opposing surface normals.
Not a physiological phenomenon; a geometric consequence of constrained dipole modeling on
a folded cortical surface.

**FreeSurfer white matter surface** — The triangulated mesh reconstructed from T1-weighted
MRI at the boundary between white and gray matter (file: `?h.white`). This surface provides
the vertex positions and normal vectors used to define the constrained source space in
Brainstorm. Reconstruction accuracy is critical for source map validity.

**Depth bias in MNE** — The systematic underestimation of deep source amplitude in minimum
norm estimation relative to superficial sources, arising from the L2-norm regularization
penalty. Partially corrected by Z-score normalization (vertex-by-vertex baseline
normalization), dSPM, or sLORETA.

**BEM resolution limit** — The spatial blurring inherent in MEG/EEG source reconstruction
due to electromagnetic field spread through the volume conductor. Approximately 20-30 mm
FWHM for superficial cortical sources with standard MNE. Cannot be improved by denser
electrode/sensor arrays beyond a saturation point determined by physics, not by
instrumentation.

**Source-space TF power** — Time-frequency decomposition applied to reconstructed source
time series, producing a spectrotemporal map at each cortical vertex. Power is always
non-negative, eliminating the sign ambiguity of time-domain constrained source maps.
Inherits the electromagnetic spatial resolution of the source reconstruction.

**Half-normal distribution bias** — When a zero-mean Gaussian signal is rectified (absolute
value), the resulting distribution has a non-zero mean equal to sigma * sqrt(2/pi).
Z-scoring the rectified signal underestimates the true baseline and inflates Z-scores.
This is the mathematical basis for the tutorial's rule against computing Z-score of
absolute values.

**Fsaverage common space** — FreeSurfer's template cortical surface (`fsaverage`) onto which
individual subject surfaces are mapped via spherical registration. Group-level source
difference maps must be computed in this common space to ensure vertex-to-vertex
anatomical correspondence across subjects. Brainstorm implements this through the MNI
normalization and surface morphing pipeline.

---

## MRI Pitfalls for Epilepsy Datasets

**IED contamination of baseline:** Pre-stimulus baseline periods in epilepsy patients
frequently contain residual IED activity even after screening. IEDs in the baseline inflate
its variance, suppressing Z-scores in subsequent normalization and creating false negatives
near the epileptogenic zone. Systematic IED detection and rejection within the baseline
window is required — not optional — for valid source-level difference maps in epilepsy
patients.

**SEEG electrode susceptibility artifact in T1:** Post-implantation T1 MRI (sometimes
used for cortical surface reconstruction when pre-implantation MRI is unavailable or
poor quality) shows susceptibility voids near electrode contacts (radius ~3-7 mm for
iridium, larger for tungsten). FreeSurfer skull stripping and surface reconstruction can
fail or produce errors in regions with severe susceptibility artifact. This degrades the
surface normal vectors in electrode-adjacent regions, corrupting constrained source
estimates locally.

**FCD gray-white boundary blur:** Focal cortical dysplasia produces a blurred gray-white
boundary on T1 MRI, especially in Taylor-type FCD (type IIb). FreeSurfer's white matter
segmentation in these regions may produce incorrect surface placement, with the white
matter surface vertex mislocated in what is actually gray matter (or conversely). The
resulting surface normal vector at the FCD vertex will be incorrect, producing a systematic
orientation error in the constrained source model precisely at the location of greatest
clinical interest.

**Hippocampal sclerosis and source model validity:** Hippocampal sclerosis (HS) is the
most common structural lesion in drug-resistant temporal lobe epilepsy. HS produces
volume loss and T2 signal increase in the hippocampus. Standard cortical-surface-
constrained source models do not include hippocampal generators at all. Source estimates
from temporal lobe epilepsy patients with HS should be interpreted with the understanding
that hippocampal sources are being smeared onto the nearest cortical surface vertices
(lateral temporal cortex), distorting the A-B difference map in this region.

**Skull defects and prior craniotomy:** If the patient has undergone prior epilepsy surgery
(e.g., temporal lobectomy), the skull will have a surgical defect. BEM forward models
assume a continuous, closed skull layer with uniform conductivity. A skull defect creates
a low-conductivity gap that funnels current toward the defect, distorting the electric
field distribution at the scalp. This invalidates the BEM forward model in the region of
the defect. FEM (finite element method) head models can explicitly represent skull defects
and should be used for post-surgical patients undergoing source localization.

**Between-session head coregistration errors:** Multi-session epilepsy studies (repeated
ictal recordings, pre/post-surgical comparisons) require accurate head-to-MRI
coregistration at each session. A coregistration error of 5 mm introduces source
localization errors of comparable magnitude via the lead field mismatch. All coregistration
quality metrics (fiducial distances, ICP residuals) should be reported and verified before
pooling trial-level source estimates across sessions.

**MRI-negative epilepsy:** In MRI-negative focal epilepsy (no visible structural lesion),
there is no MRI anatomical anchor for interpreting source-space A-B difference peaks.
The risk of false-positive peaks due to the pitfalls listed above (IED baseline
contamination, surface reconstruction errors, BEM approximation) is unmitigated by a
structural prior. Source difference maps in MRI-negative cases must be interpreted
conservatively and always converged with electroclinical evidence, PET/SPECT hypometabolism,
and (when available) SEEG electrode recordings.

---
**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI and source localization analysis for clinical decisions (surgical planning,
seizure onset zone delineation) must be performed by qualified neuroradiologists,
neurologists, and epilepsy neurosurgeons.
