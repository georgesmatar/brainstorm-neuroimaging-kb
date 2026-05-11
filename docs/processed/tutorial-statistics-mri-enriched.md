---
agent: mri-dti-expert
source_tutorial: statistics
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 26 — Statistics

## Structural Neuroimaging Context

Tutorial 26 covers statistical inference across EEG/MEG sensor-level and source-level data,
but every concept it introduces has a direct and deep parallel in structural and diffusion MRI
statistics. The mass univariate testing problem — testing thousands of voxels, vertices, or
streamlines simultaneously — is arguably more mature in MRI neuroimaging (where it has been
studied since the early SPM era of the 1990s) than in EEG/MEG. Brainstorm's statistical pipeline
borrows conceptual and computational infrastructure from the MRI world (via FieldTrip and SPM
integration), making cross-domain understanding essential.

The tutorial's three-tier progression — parametric tests, FDR correction, nonparametric
cluster-based correction — mirrors exactly the progression used in voxel-based morphometry (VBM),
cortical thickness analysis, tractography-derived connectivity matrices, and PET/SPECT comparisons.
Understanding why the MRI literature converged on these methods illuminates why the same choices
appear in MEG/EEG analysis.

This enrichment focuses on five structural MRI dimensions: (1) spatial statistics on cortical
surfaces, (2) Gaussian smoothing and its effect on multiple comparisons, (3) mass univariate
testing across MRI data dimensions, (4) source statistics as a bridge between EEG and MRI
spatial frameworks, and (5) diffusion MRI statistical inference.

---

## Step-by-Step Expert Notes

### Step 1: Assess Data Distribution

**Neuroimaging perspective:**
The normality assessment step is especially critical in structural MRI because different MRI-derived
measures have very different distributional properties. Cortical thickness values (from FreeSurfer)
across subjects approximate normality for large samples, justifying group-level t-tests in VBM and
surface-based morphometry. However, several commonly analyzed MRI metrics are distinctly
non-normal:

- FA (fractional anisotropy from DTI): bounded between 0 and 1; distributions in white matter
  regions near 0.3-0.7 can be approximately normal but distributions in mixed regions are skewed.
- MD (mean diffusivity): right-skewed in the presence of edema or lesions.
- Tractography streamline counts: count data, Poisson-like, strongly right-skewed.
- Structural connectivity weights (normalized): often log-normally distributed.
- TF power, as stated in the tutorial: chi-squared distributed; same applies to spectral power
  derived from MR spectroscopy (MRS).

The Shapiro-Wilk test is the appropriate first-pass test for small MRI cohorts (N < 50). For
larger cohorts, the Central Limit Theorem justifies parametric tests even with non-normal
individual-level metrics, consistent with the tutorial's explanation. FreeSurfer cortical thickness
group studies (N > 20-30) typically proceed directly to parametric testing based on this principle.

**Common mistakes:**
Applying t-tests directly to raw tractography streamline counts without log-transformation. Log or
square-root transformation of count data often restores approximate normality and dramatically
improves statistical validity.

**CT/MRI-specific considerations:**
CT Hounsfield unit distributions are approximately normal for soft tissue but strongly bimodal for
regions containing both soft tissue and bone. Statistical tests on CT-derived morphometric
measures (e.g., skull thickness) require careful distributional assessment.

**Epilepsy structural imaging connection:**
In epilepsy MRI research, cortical thickness and gray matter volume in the seizure onset zone may
show subtle departures from normality due to outlier structural changes in individual patients
(e.g., focal cortical dysplasia with balloon cells causes localized extreme thickness values).
Distributional testing at candidate lesion locations is therefore more important than at remote
cortical regions.

---

### Step 2: Parametric t-test on Recordings

**Neuroimaging perspective:**
The parametric t-test as applied here to MEG sensors at a specific time point is structurally
identical to voxel-wise t-tests in VBM (voxel-based morphometry). In VBM, a t-statistic is
computed at every gray matter voxel comparing two groups (e.g., patients vs. controls), producing
a whole-brain t-statistic map. The mathematics are identical to the Welch two-sample t-test
described in the tutorial.

In FreeSurfer surface-based analysis (using the `mris_preproc` and `mri_glmfit` pipeline), the
same t-test is applied vertex-wise across the cortical surface. A typical high-resolution
FreeSurfer cortical surface contains approximately 160,000 vertices per hemisphere (at the
fsaverage6 ico6 resolution), creating a multiple comparisons problem of the same order as a
full EEG time-series analysis.

The tmap and pmap output fields in Brainstorm have direct analogs in FreeSurfer:
- `sig.mgh`: -log10(p) significance map (per vertex or per voxel)
- `ces.mgh`: contrast effect size map
- `t.mgh`: t-statistic map

Understanding this equivalence helps researchers who move between Brainstorm and FreeSurfer-based
structural analyses.

**Common mistakes:**
In MRI, a common error is performing group-level t-tests on images that have not been spatially
normalized to a common template. Without normalization, vertex/voxel correspondence across
subjects does not hold. In Brainstorm's source space analysis, the analogous requirement is that
all subject source maps must be projected to the same cortical surface (e.g., MNI or fsaverage)
before group-level testing.

**Tractography notes:**
FA maps from DTI can be directly submitted to voxelwise t-tests using FSL's TBSS (Tract-Based
Spatial Statistics) pipeline, which is the DTI analog of the VBM approach. TBSS skeletonizes FA
maps before testing to reduce partial volume effects — an approach with no direct EEG analog, but
relevant when the tutorial's source map statistics are interpreted in the context of white matter
structure.

**Epilepsy structural imaging connection:**
In epilepsy MRI research, voxelwise t-tests comparing cortical thickness maps between the
ipsilateral and contralateral hemisphere (within-subject asymmetry analysis) can reveal subtle
focal cortical dysplasia that is invisible on standard clinical review. This approach, pioneered by
groups using FreeSurfer in MRI-negative epilepsy, applies exactly the same statistical logic as
the single-sensor t-test illustrated here.

---

### Step 3: Multiple Comparisons Correction

**Neuroimaging perspective:**
The multiple comparisons problem is historically most visible in neuroimaging MRI because the
number of tests (voxels or vertices) was immediately apparent in early SPM analyses. The standard
methods described in the tutorial — Bonferroni, FDR — were formalized partly in response to the
neuroimaging mass univariate problem.

**Bonferroni correction in MRI:**
Bonferroni divides alpha by the number of independent tests. For MRI data, neighboring voxels
are spatially correlated (due to the point spread function of the MRI scanner and Gaussian
smoothing applied during preprocessing), so the effective number of independent tests is far
smaller than the total voxel count. This is exactly why Bonferroni overcorrects for neuroimaging
data, as stated in the tutorial: the assumption of independence is violated by spatial
autocorrelation inherent to MRI volume data and cortical surface data.

**FDR in MRI:**
The Benjamini-Hochberg FDR procedure became standard in MRI group analyses (SPM, FSL, FreeSurfer)
precisely because it handles correlated tests better than Bonferroni while controlling an
interpretable false discovery rate. FreeSurfer's `mri_glmfit-sim` uses FDR via the
`--fdr` flag. FSL's randomise uses a similar implementation.

**Gaussian Random Field Theory (RFT) — an MRI-specific alternative:**
The tutorial covers Bonferroni, FDR, and cluster-based permutation correction but does not
mention Gaussian Random Field Theory correction, which is the dominant method in SPM-based MRI
analyses. RFT derives an analytical approximation to the distribution of the maximum of a
statistic field under the null hypothesis, using the spatial smoothness of the data (estimated
from the residuals). This is an important conceptual gap when reading this tutorial from an MRI
background:

- RFT correction is SPM's default for VBM, fMRI, and MEG/EEG source analysis.
- RFT requires data to be sufficiently smooth (FWHM >= 3 voxels) to ensure the approximation
  holds.
- RFT is parametric and can fail for small samples or non-smooth data.
- Permutation-based correction (as covered in Step 5) is more robust when RFT assumptions
  are violated.

[EXPERT NOTE: RFT correction is not implemented in Brainstorm's native statistical pipeline as of
the time of this enrichment; researchers comparing Brainstorm EEG/MEG source statistics to SPM
structural analyses should be aware of this methodological difference.]

**Common mistakes:**
Applying FDR independently to multiple subregions of interest rather than to the whole brain.
This "region-of-interest inflation" reintroduces the multiple comparisons problem across regions
even when FDR is correctly applied within each region.

**Epilepsy structural imaging connection:**
For cortical thickness asymmetry maps in MRI-negative epilepsy (where lesion detection is the
goal), FDR correction at the whole-brain level is more appropriate than Bonferroni, because the
expected effect (focal thickness reduction at the seizure onset zone) occupies a small fraction
of cortical surface area. Bonferroni would suppress genuine focal findings.

---

### Step 4: Nonparametric Permutation Test

**Neuroimaging perspective:**
Permutation testing in MRI was formalized by Nichols and Holmes (2002) and is implemented in
FSL's `randomise` tool, which is the gold standard for nonparametric voxelwise inference in
structural and functional MRI. The `randomise` tool applies the same principle described in this
tutorial: shuffle condition labels, recompute the statistic map, build the null distribution across
many permutations, and derive corrected p-values from the proportion of permuted statistics
exceeding the observed statistic.

The key innovation in `randomise` and in FieldTrip's implementation is that the null distribution
is built over the maximum statistic across the entire image (threshold-free cluster enhancement,
TFCE, or simple maximum), which automatically controls familywise error rate (FWER) without
needing to threshold first.

For DTI analysis: permutation testing via `randomise` with TFCE is the recommended approach for
TBSS analyses comparing FA, MD, RD, or AD maps between groups. This is more robust than
parametric t-tests for DTI metrics, which can be non-normally distributed in clinical cohorts.

**Common mistakes:**
Too few permutations give unstable p-value estimates, particularly for small p-values
(p < 0.001 requires at least 1000 permutations; p < 0.0001 requires at least 10,000). The
tutorial notes this limitation but does not specify the number used in the examples
[CONTENT GAP: exact permutation count not in source]. In MRI analyses, 5,000 permutations is a
common minimum; 10,000 is preferred for publishable results.

**Tractography notes:**
For structural connectivity matrices derived from probabilistic tractography (e.g., from MRtrix3's
`tck2connectome`), permutation testing is the appropriate statistical framework because
connectivity weights (streamline counts or SIFT2-weighted values) are count-like data with
non-normal distributions. Network-based statistic (NBS) by Zalesky et al. (2010) extends
cluster-based permutation inference to connectivity matrices.

**Epilepsy structural imaging connection:**
In DTI studies of epilepsy, permutation testing via FSL `randomise` is used to compare FA maps
between patients with drug-resistant epilepsy and controls, or between pre- and post-surgical
states. The non-normality of white matter metrics in regions affected by epilepsy-related
pathology (perilesional edema, Wallerian degeneration along epileptic networks) makes
nonparametric approaches preferable to parametric t-tests in this domain.

---

### Step 5: Cluster-Based Correction (FieldTrip)

**Neuroimaging perspective:**
Cluster-based correction is where the MEG/EEG and MRI statistical worlds converge most directly.
The spatial structure of neural signals — both in MRI source maps and in EEG/MEG sensor arrays —
means that true effects occupy spatially contiguous regions, while false positives from noise are
spatially scattered. Cluster-based inference exploits this structure.

**Smoothing kernels and their effect on cluster statistics:**
In MRI preprocessing, Gaussian spatial smoothing is applied before statistical analysis. The
smoothing kernel width (FWHM — full width at half maximum, in mm) determines:

1. Signal-to-noise ratio: smoothing increases SNR by averaging signal across neighboring voxels,
   but at the cost of spatial resolution.
2. Effective degrees of freedom: smoothing increases spatial autocorrelation, reducing the
   effective number of independent tests (relevant to both RFT and cluster corrections).
3. Cluster geometry: heavier smoothing (larger FWHM) increases cluster sizes under both signal
   and null conditions, shifting the cluster size distribution and changing the significance
   threshold for cluster extent.

Typical smoothing kernels in MRI:
- VBM (gray matter volume): 8-12 mm FWHM isotropic (standard in SPM and FSL VBM toolbox).
- Cortical thickness (surface-based): 10-20 mm FWHM surface smoothing (FreeSurfer `mris_smooth`).
- DTI-FA TBSS: no smoothing applied to the FA skeleton (smoothing is implicit from the
  skeletonization step).
- fMRI: 6-8 mm FWHM isotropic (balances spatial specificity with SNR).

[EXPERT NOTE: These are conventional values, not universal optima. Kernel choice is
dataset-dependent and should consider voxel size, SNR, and expected spatial scale of the effect.]

In Brainstorm's sensor-level cluster analysis (FieldTrip integration), the "neighborhood"
definition for EEG channels plays an analogous role to the smoothing kernel in MRI: it defines
which data points are considered adjacent for cluster formation. Poor neighborhood definition
(too permissive or too restrictive) directly affects cluster size distributions and therefore
the significance threshold.

For source-level cluster analysis in Brainstorm, the cortical surface mesh defines adjacency:
vertices sharing a mesh edge are neighbors. This is exactly the spatial adjacency framework used
in FreeSurfer's surface-based cluster analysis (`mri_glmfit-sim --cwpvalthresh`).

**The specificity limitation of cluster inference:**
The tutorial explicitly notes that cluster-based correction "allows us to report that the two
conditions are different, without specifying where or when." This is the fundamental limitation
of cluster inference in both EEG/MEG and MRI. A significant cluster of 5,000 voxels in a VBM
analysis cannot be reduced to a single peak coordinate for anatomical labeling without additional
post-hoc analysis. The same applies to a temporal cluster in EEG analysis.

This limitation motivated the development of threshold-free cluster enhancement (TFCE, Smith and
Nichols 2009), which provides better spatial specificity than conventional cluster inference while
retaining nonparametric validity. TFCE is available in FSL `randomise` but is not natively
available in Brainstorm as of this enrichment [UNCERTAIN: verify in current Brainstorm release].

**Common mistakes:**
Using an arbitrary primary threshold (e.g., p < 0.001 uncorrected) to define initial clusters
before applying cluster-level correction. The choice of primary threshold dramatically affects
which clusters form and therefore the final result. This "double-dipping" through threshold
selection is a well-known reproducibility issue in fMRI cluster inference (Eklund et al., 2016,
PNAS). Permutation-based cluster correction avoids this problem by treating the threshold as part
of the inference procedure.

**Epilepsy structural imaging connection:**
In VBM studies of epilepsy, cluster-based correction (via FSL `randomise` or SPM's RFT-based
cluster inference) is standard when comparing gray matter volume between drug-resistant epilepsy
patients and controls. The clusters must be reported with both cluster size and cluster-level
p-value; anatomical labels are assigned to peak voxels within significant clusters using atlases
(AAL, Brodmann, Desikan-Killiany). The same cluster-level reporting conventions should be applied
to Brainstorm source-level cluster results.

---

### Step 6: Source-Level Statistics

**Neuroimaging perspective:**
Source-level statistical maps in Brainstorm are the MEG/EEG equivalent of voxel-wise statistical
maps in MRI. The key structural imaging concepts that bear directly on this step are:

**Cortical surface parcellations and statistical resolution:**
Source maps in Brainstorm can be expressed on individual subject surfaces or projected to a
template surface (e.g., MNI, fsaverage). Statistical testing at the single-vertex level on a
high-resolution mesh faces the same mass univariate problem as voxelwise MRI analysis. The
choice of surface resolution (e.g., FreeSurfer ico4 vs. ico5 vs. ico6) determines both the
spatial resolution of the source map and the severity of the multiple comparisons problem.

FreeSurfer surface resolutions:
- ico3: 2,562 vertices per hemisphere (very coarse, fast computation)
- ico4: 10,242 vertices per hemisphere (standard for source statistics in many studies)
- ico5: 40,962 vertices per hemisphere (high resolution; more multiple comparisons)
- ico6: 163,842 vertices per hemisphere (very high resolution; rarely used for group statistics)

[EXPERT NOTE: Higher surface resolution is not always better for statistics — finer meshes
increase the multiple comparisons burden without proportionally increasing true signal, because
MEG/EEG source resolution is limited to approximately 5-10 mm by the inverse problem, not by the
mesh density.]

**Non-rectified vs. rectified source maps:**
The tutorial's distinction between non-rectified (approximately normal, parametric tests valid)
and rectified (chi-squared distributed, nonparametric required) source maps is neurophysiologically
important. This distinction arises from the dipole orientation:

- Constrained source models (dipole normal to cortical surface): single sign per vertex;
  the current density can be positive (inward) or negative (outward); distribution is
  approximately normal for averaged responses.
- Unconstrained source models (three Cartesian components combined): source power combines
  three components; this is equivalent to a noncentral chi-squared distribution under signal,
  and chi-squared under noise; always non-negative; always non-normal.
- Rectified constrained maps (absolute value of constrained current density): equivalent
  to folded-normal distribution; mean shifted from zero; cannot use standard t-test.

In FreeSurfer/MNE source analysis, the same distinction applies: signed minimum norm estimates
(MNE) are approximately normal; absolute (dSPM, sLORETA magnitude) maps require nonparametric
testing.

**Common mistakes:**
Projecting source maps from individual subject surfaces to template space using nearest-neighbor
interpolation rather than surface-based registration. This introduces registration error that
inflates variance at the vertex level and reduces statistical power. FreeSurfer's
`mri_surf2surf` with spherical registration provides much better vertex correspondence across
subjects than volumetric registration.

**Epilepsy structural imaging connection:**
Source-level statistics enable lateralization of epileptic activity on the cortical surface,
which is directly relevant to surgical decision-making research. Statistical significance at the
source level provides a quantitative map of the seizure onset zone that can be overlaid on
the patient's T1 MRI (after mapping from source space back to native MRI space) for anatomical
localization. This overlay requires precise registration between the FreeSurfer surface model
and the original T1 volume — a step where registration errors propagate directly into
anatomical misattribution of significant sources.

---

### Step 7: Scout-Based Statistics

**Neuroimaging perspective:**
Scouts in Brainstorm correspond to regions of interest (ROIs) defined on the cortical surface.
This is equivalent to ROI-based analysis in MRI, where gray matter volume, cortical thickness,
or DTI metrics are extracted within atlas-defined parcels before statistical testing.

**Atlas-based ROI analysis in MRI:**
Common approaches to ROI definition in structural MRI:
- Desikan-Killiany atlas (FreeSurfer aparc): 34 cortical parcels per hemisphere; coarser
  resolution; standard for clinical reporting.
- Destrieux atlas (FreeSurfer aparc.a2009s): 74 parcels per hemisphere; finer sulcal-based
  parcellation; preferred for epilepsy surgery mapping where sulcal anatomy is important.
- Brodmann areas (Talairach atlas): cytoarchitectonic; coarser; still used in older literature.
- HCP-MMP (Glasser et al. 2016): 180 areas per hemisphere; highest resolution multimodal atlas;
  increasingly preferred for connectivity research.

The statistical benefit of ROI-based testing is the same as scouts: by extracting a single
summary statistic (mean, PCA component) per parcel, the number of simultaneous tests equals
the number of parcels (34, 74, 180), not the number of vertices (thousands to hundreds of
thousands). This dramatically reduces the multiple comparisons burden and the required
Bonferroni or FDR correction is less severe.

**White matter ROI analysis in DTI:**
For DTI, ROI-based analysis is performed using white matter atlas parcels (JHU white matter atlas,
ICBM-DTI atlas) rather than cortical surface scouts. Diffusivity metrics (FA, MD, RD, AD) are
averaged within atlas-defined white matter tracts (e.g., arcuate fasciculus, cingulum, corpus
callosum). Statistical testing across 20-50 tracts imposes a much lighter multiple comparisons
burden than voxelwise analysis of the full DTI volume.

**Common mistakes:**
Defining scouts post-hoc based on the same data used for statistical testing (circular analysis
or "double dipping"). Scouts must be defined a priori based on anatomy (atlas parcels),
electroclinical hypothesis (e.g., "test the hippocampus because the semiology suggests mesial
temporal origin"), or on independent data (e.g., define scouts from MRI parcellation, test
statistical significance in MEG data).

**Epilepsy structural imaging connection:**
For epilepsy surgery research, scout-based statistics on the FreeSurfer Destrieux atlas parcels
provide a rigorous framework for testing lateralization hypotheses. The epilepsy-relevant parcels
(parahippocampal gyrus, fusiform gyrus, posterior insula, opercular cortex) can be defined from
the MRI parcellation and used to constrain the statistical testing in the MEG source space,
linking structural MRI parcellation to electrophysiological statistical inference.

---

### Step 8: Time-Frequency Statistics

**Neuroimaging perspective:**
Time-frequency power statistics in MEG/EEG have a structural MRI analog in MR spectroscopy (MRS)
statistics. MRS measures metabolite concentrations (NAA, glutamate, GABA) in defined voxels;
these concentrations are approximately normally distributed across subjects. However, the analogy
is limited: MRS provides spatial specificity from voxel placement, not from mass univariate
testing.

More directly relevant is the statistical treatment of resting-state fMRI power spectra and DTI
measures across frequency bands — though these are beyond the scope of structural MRI per se.

**Spatial smoothing and TF statistics:**
In fMRI temporal-frequency analysis (e.g., comparing low-frequency BOLD fluctuations between
groups), spatial Gaussian smoothing before statistical testing serves the same SNR improvement
function as temporal smoothing in EEG TF analysis. The key principle is:

- Smoothing in any domain (spatial, temporal, spectral) increases SNR by averaging across
  correlated neighboring data points.
- Smoothing increases spatial/temporal/spectral autocorrelation, which means cluster-based
  correction becomes more sensitive (larger clusters form under both signal and null) but
  individual test points lose specificity.
- The optimal smoothing kernel width should match the expected spatial or temporal scale of
  the effect — a principle borrowed from matched filter theory.

For MEG/EEG TF analysis, the frequency resolution of the TF decomposition (wavelet or
multitaper) plays a role analogous to the spatial smoothing kernel in MRI: wider frequency
smoothing gives higher statistical power at the cost of frequency resolution.

**Common mistakes:**
Computing TF statistics on averaged (rather than single-trial) TF maps. Averaging trials
before computing statistics collapses the trial-level variance needed to build the statistical
test. The tutorial correctly identifies this as inappropriate. The MRI analog is computing
group statistics on the group average image rather than on individual subject images — which
is equally invalid and eliminates between-subject variance from the inference.

**Epilepsy structural imaging connection:**
High-frequency oscillations (HFOs, 80-500 Hz) and gamma bursts detected by TF analysis are
epileptic biomarkers whose spatial distribution on the cortical surface (from MEG source analysis)
must be compared against the structural MRI parcellation to determine which anatomical region
generates them. The statistical threshold for declaring an HFO-generating region must account
for both the TF multiple comparisons problem (many frequency bins) and the spatial multiple
comparisons problem (many source vertices or scouts). This two-dimensional correction
(spectral x spatial) is an active methodological research area. [CITATION NEEDED: current
best practice for joint spectral-spatial correction in HFO analysis]

---

## Key Structural Imaging Concepts Introduced

**Mass univariate testing** — Testing a statistical hypothesis independently at every spatial
element (voxel, vertex, electrode, streamline endpoint). The dominant framework in MRI since SPM
(Statistical Parametric Mapping, Friston et al. 1994). Produces a statistic map whose
interpretation requires multiple comparisons correction.

**Gaussian Random Field Theory (RFT)** — Analytical framework for controlling familywise error
rate in smooth statistic maps, used by SPM for MRI. Derives the distribution of the maximum
of a t- or F-field based on the smoothness (FWHM) of the data. Not covered in the tutorial
but essential context for MRI researchers. Requires sufficient smoothness (FWHM > 3 voxels)
and is less robust than permutation testing for small samples.

**Gaussian smoothing kernel** — Applied to MRI volumes before statistical analysis. Characterized
by FWHM in mm. Increases SNR, increases spatial autocorrelation, reduces effective number of
independent tests, increases cluster sizes. Standard values: 8-12 mm for VBM, 10-20 mm for
cortical surface analysis, 6-8 mm for fMRI. [EXPERT NOTE: Values are dataset-dependent — not
universal optima.]

**Voxel-Based Morphometry (VBM)** — Mass univariate analysis of gray or white matter volume
maps across subjects. Applies exactly the t-test framework described in the tutorial to every
voxel in a normalized MRI volume. SPM and FSL provide VBM pipelines. Common in epilepsy MRI
research for detecting group-level gray matter changes.

**Surface-based morphometry** — Mass univariate analysis on the cortical surface (vertex-wise),
using FreeSurfer or HCP pipelines. Applies t-tests or general linear models at every vertex.
Multiple comparisons correction via FDR or cluster-based permutation testing on the surface mesh.

**TBSS (Tract-Based Spatial Statistics)** — FSL pipeline for voxelwise comparison of DTI metrics
(FA, MD) on a white matter skeleton. Nonparametric correction via FSL `randomise`. Avoids
smoothing artifacts by projecting FA to a common skeleton before testing.

**TFCE (Threshold-Free Cluster Enhancement)** — Extension of cluster-based inference that
integrates signal height and spatial extent without requiring a primary threshold. Available
in FSL `randomise`. More spatially specific than conventional cluster inference.

**Neighborhood definition** — In surface-based statistics, the graph structure of the mesh
determines which vertices are neighbors for cluster formation. Analogous to spatial adjacency
matrix in volumetric MRI. In FieldTrip EEG cluster analysis, the channel neighborhood defines
which sensors form clusters.

**Exchangeability** — The key assumption for permutation testing: under H0, swapping condition
labels does not change the joint distribution of observations. In MRI group analyses, this holds
when the two groups are drawn independently from the same population under H0. Repeated measures
designs require restricted permutation schemes (permuting within subjects only).

**Double dipping (circular analysis)** — Using the same data to both define regions of interest
and test hypotheses within those regions. A reproducibility threat in both MRI and MEG/EEG
analyses. Prevented by pre-registering ROIs from independent sources (atlas parcellations,
independent datasets, structural MRI hypothesis).

---

## MRI Pitfalls for Epilepsy Datasets

**Registration error propagates into source statistics.**
If CT-MRI coregistration (for SEEG contact localization) or FreeSurfer surface-to-MNI
registration is inaccurate, source-level statistical maps will be misregistered relative to
the anatomical parcellation. A 3-5 mm registration error in a 160,000-vertex cortical surface
can displace a significant source cluster from its correct anatomical location by an entire
gyrus. All registration quality metrics (mutual information, Dice overlap of tissue classes)
should be verified before interpreting source-level statistics.

**Skull stripping errors affect BEM and therefore source statistics.**
FreeSurfer skull stripping failures (common in temporal lobes in clinical epilepsy MRI with
motion artifacts or high-signal FCD lesions) produce inaccurate inner skull BEM surfaces.
Because the BEM head model underlies all source localization, BEM errors translate directly
into systematic bias in the source map — and therefore into biased source-level t-statistics.
Source-level statistics on a corrupt BEM should not be interpreted anatomically.

**MRI-negative epilepsy: lesion absence does not mean uniform statistics.**
In patients with MRI-negative drug-resistant epilepsy, the absence of a visible lesion on
clinical T1/T2/FLAIR MRI does not mean the brain is structurally homogeneous. Subtle FCD
type I may produce only minor changes in cortical thickness (< 0.5 mm asymmetry) that are
below the detection threshold of clinical review. FreeSurfer-based cortical thickness asymmetry
maps in MRI-negative patients, when combined with source-level EEG/MEG statistics, have
detected convergent abnormalities in regions later confirmed by SEEG. Negative structural
MRI should prompt increased reliance on robust nonparametric statistical methods rather
than abandoning statistical analysis.

**Smoothing decisions affect epileptogenic zone spatial specificity.**
If cortical surface smoothing is applied before source-level statistics (e.g., to increase
SNR), the effective spatial resolution of the resulting statistical map is degraded by the
smoothing kernel width. A significant cluster on a 20 mm FWHM-smoothed surface may originate
from an FCD of only 5 mm diameter — the cluster boundary will not accurately delineate the
lesion boundary. For epilepsy surgery research, minimal smoothing with robust nonparametric
inference (permutation + cluster correction) is preferred over heavy smoothing with parametric
testing.

**Non-normal distributions are the rule, not the exception, in epilepsy data.**
Spike amplitude distributions, HFO rate distributions, ictal propagation time distributions,
and tractography connectivity weights in epilepsy cohorts are routinely non-normal due to
the heterogeneity of epilepsy etiologies, medication effects, and individual anatomical
variability. The default assumption should be that nonparametric tests are needed unless
normality is explicitly confirmed, reversing the common neuroimaging practice of defaulting
to parametric tests.

**Bonferroni overcorrection masks real epileptic networks.**
Epileptic activity is spatially and temporally focal by definition. Bonferroni correction,
which treats all tests as independent, will suppress genuine but spatially focal findings
(e.g., a 3-vertex cluster of significant HFO sources over the seizure onset zone) when testing
across the full cortical surface. FDR or cluster-based correction is strongly preferred for
epilepsy source-level statistics. Bonferroni should be reserved for situations with very few
pre-specified hypotheses.

**Source statistics require consistent normalization across trials and subjects.**
Source amplitude normalization (e.g., z-scoring or baseline normalization) before statistical
testing must be consistent across all trials and subjects. Inconsistent normalization introduces
systematic group differences that are artifacts, not neural signals. In epilepsy datasets where
the baseline period may itself be epileptically active (interictal spikes in the "baseline"),
baseline normalization can produce biased statistics in the opposite direction to the expected
effect. Careful selection of truly epilepsy-free baseline periods is required.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation, source localization, and statistical analysis in epilepsy require qualified
neuroradiologists, neurologists, and neurosurgeons. Statistical significance of source maps
does not constitute evidence of a surgical target. All research findings require independent
validation before any clinical application.
