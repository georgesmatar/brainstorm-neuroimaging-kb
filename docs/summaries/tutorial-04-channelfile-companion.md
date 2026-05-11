# Technical Companion: Tutorial 4 — Channel File / MEG-MRI Coregistration

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Linear algebra (rotation matrices, homogeneous coordinates), basic MRI acquisition principles, familiarity with electromagnetic signal recording (MEG or EEG), Brainstorm Tutorials 1–3
> **Source:** [Brainstorm Tutorial 4 — Channel File](https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile)
> **Medical disclaimer:** Research and education only. Not medical advice. Epilepsy surgical planning decisions must involve qualified epileptologists, neurosurgeons, and neuroimaging specialists.

---

## Overview

Tutorial 4 establishes the channel file as the master data structure linking every recorded signal to its physical sensor location and, through coregistration, to MRI brain anatomy. The central computational problem is rigid body registration between two coordinate frames: the MEG device frame (defined by the sensor array and electromagnetic digitizer) and the MRI frame (defined by the T1-weighted volume). This problem is solved in two sequential steps — fiducial-based closed-form alignment followed by Iterative Closest Point (ICP) surface fitting — reducing coregistration error from approximately 1 cm (fiducial-only) to 2–5 mm (after ICP). The channel file resulting from this pipeline stores sensor positions in the Subject Coordinate System (SCS), CTF gradient compensation matrices, SSP projector operators, and — for intracranial recordings — the full SEEG/ECoG electrode geometry. Because every downstream step in the Brainstorm pipeline reads sensor geometry from the channel file, errors introduced here propagate without attenuation through head model computation, source estimation, and connectivity analysis. In epilepsy research, the precision achieved at this stage sets a hard ceiling on the anatomical specificity of epileptic discharge localization, seizure onset zone characterization, and network analysis.

---

## Mathematical Foundations

### Fiducial-Based Rigid Body Registration

**The problem:** MEG sensors are calibrated in the laboratory coordinate frame of the recording system. Brain anatomy is defined in MRI voxel coordinates. Neither frame is defined relative to the other a priori. Three corresponding anatomical landmarks (fiducials) identified in both frames provide the minimum information needed to compute a unique alignment.

**Mathematical formulation:**

```
minimize over R, T:   sum_{i=1}^{3} || R * f_MEG_i + T - f_MRI_i ||^2

subject to:   R^T R = I,   det(R) = +1   (R is a proper rotation matrix)
```

| Variable | Definition | Units/Range |
|---|---|---|
| R | 3×3 rotation matrix (SO(3)) | Dimensionless; 3 degrees of freedom |
| T | 3×1 translation vector | Meters (Brainstorm uses SI units) |
| f_MEG_i | Digitized fiducial position in MEG device coordinates | Meters |
| f_MRI_i | Corresponding fiducial position in MRI/SCS coordinates | Meters |
| i | Fiducial index (1 = Nasion, 2 = LPA, 3 = RPA) | — |

**Derivation sketch:** With exactly three point pairs, this is an exactly determined system. The closed-form solution uses singular value decomposition (SVD) of the cross-covariance matrix H = sum_i (f_MEG_i - mu_MEG)(f_MRI_i - mu_MRI)^T where mu denotes centroid. SVD gives H = U S V^T, and R = V U^T (with sign correction if det(V U^T) = -1). Translation follows as T = mu_MRI - R * mu_MEG. Because there are exactly three pairs, the least-squares residual is identically zero — every fiducial pair is matched exactly. This means there is no averaging or error dampening: any fiducial identification error maps directly and completely into the transformation.

**Interpretation:** The result is a 4×4 homogeneous transformation matrix stored in the channel file as TransfMeg. It converts MEG sensor positions from device coordinates to the Subject Coordinate System (SCS). The SCS origin lies at the midpoint of LPA and RPA; the X-axis points toward Nasion; Z points superiorly (right-hand rule). This frame is subject-specific and session-specific — it is not MNI or Talairach space.

**Limitations of three-point registration:**
The system is exactly determined, not overdetermined. Fiducial identification errors of 3–8 mm at LPA/RPA (the most variable landmarks on MRI) produce coregistration errors of comparable magnitude with no mitigation. Published benchmarks suggest that fiducial-only registration routinely achieves errors of 5–15 mm RMS across the scalp surface. [UNCERTAIN: the exact error range depends on digitizer accuracy, operator training, and MRI contrast quality; these figures are approximations from the MEG coregistration literature]

---

### Iterative Closest Point (ICP) Head Shape Refinement

**The problem:** Fiducial-based registration has ~1 cm systematic error due to the imprecision of identifying soft-tissue anatomical landmarks. An additional ~150 digitized scalp surface points from the Polhemus device carry independent geometric information that can be exploited to reduce this error, provided an algorithm can solve the correspondence problem (which digitized point matches which surface point) simultaneously with the transformation estimation.

**Mathematical formulation:**

```
Iterate until convergence:

Step 1 (Correspondence):
   q_i = argmin_{q in S}  || R_t * p_i + T_t - q ||

Step 2 (Transformation update):
   minimize over R, T:   sum_{i=1}^{N}  w_i * || R * p_i + T - q_i ||^2

   subject to R^T R = I, det(R) = +1
```

| Variable | Definition | Units/Range |
|---|---|---|
| p_i | Digitized scalp surface point (from Polhemus device) | Meters |
| q_i | Nearest point on MRI head surface mesh to p_i at current estimate | Meters |
| S | Set of all vertices on MRI head surface mesh | — |
| R_t, T_t | Rotation and translation at iteration t | — |
| w_i | Point weight (1.0 for standard ICP; 0 for trimmed/excluded points) | [0, 1] |
| N | Number of active digitized points (~150, minus ignored outliers) | Integer |

**Derivation sketch:** At each iteration, correspondences are fixed (Step 1), converting the problem into a standard weighted least-squares rigid registration (Step 2) with the same SVD solution as the fiducial case. Correspondences are then updated (Step 1) using the new transformation. The objective function is guaranteed to decrease monotonically across iterations because each step minimizes over a subset of the problem variables. Convergence is reached when the mean point-to-surface distance falls below a threshold (typically ~0.1 mm change per iteration) or a maximum iteration count is exceeded.

**Interpretation:** ICP converts the three-constraint fiducial problem into an N ≈ 150 constraint optimization. This overdetermination allows digitization noise on individual points to average out across the population, improving the global estimate. Typical improvement: RMS registration error from 8–12 mm (fiducial-only) to 2–4 mm (post-ICP). The result replaces the TransfMeg matrix in the channel file.

**Critical limitation — local convergence only:** ICP is provably convergent but only to a local minimum of the objective function. If the fiducial-based initialization places the point cloud more than approximately 2–3 cm from the true alignment, ICP can converge to a topologically plausible but geometrically incorrect solution (e.g., the face-region points locking onto the temporal surface). This is why the tutorial emphasizes visually inspecting the fiducial-based result before running ICP.

**The trimmed ICP variant ("percentage of head points to ignore"):** Setting this parameter to k% means the k% of points with the largest point-to-surface distance at each iteration are assigned w_i = 0 and excluded from the transformation update. This implements a robust estimator that is less sensitive to outlier points (nose, ears, hair-obscured scalp, or face-region points on defaced MRI). Values of 10–20% are commonly used when digitization includes unreliable points; values above 50% risk underdetermining the problem.

---

### Anti-Aliasing Filter Delay Correction

**The problem:** CTF MEG systems apply a digital anti-aliasing filter to MEG/EEG channels before downsampling. This filter introduces a constant group delay (latency) relative to the digital stimulus/trigger channels, which pass through with no equivalent filter. If uncorrected, all event-locked analyses will have a systematic timing offset.

**Mathematical formulation:**

```
Delay = N_samples / f_original

For the tutorial dataset:
Delay = 4 / 2400 Hz = 1.667 ms
```

| Variable | Definition | Units/Range |
|---|---|---|
| N_samples | Number of samples of group delay introduced by anti-aliasing filter | Integer; 4 for CTF standard filter |
| f_original | Original (pre-downsampling) acquisition sampling rate | Hz; 2400 Hz for this dataset |
| Delay | Constant latency offset between analog and digital channel streams | Seconds (~1.67 ms for this dataset) |

**Interpretation:** Every event marker in the digital trigger channel appears 1.67 ms earlier in absolute time than the corresponding MEG/EEG signal feature it should align with. For most ERP/ERF components (which have latencies > 50 ms), this correction is negligible. For precise latency measurements (spike timing, seizure onset detection at millisecond resolution), this correction is essential. Brainstorm handles this via the stimulus delay correction workflow described in Tutorial 8 (StimDelays).

---

### Sensor Sensitivity and the Axial Gradiometer Forward Model

**The problem:** To interpret connectivity or source estimates, researchers must understand what spatial patterns each sensor type is sensitive to.

**Mathematical basis:**

For an axial gradiometer with pickup coil at position r_0 and reference coil at r_1 = r_0 + d * n_hat (where d is the baseline length and n_hat is the axial direction), the sensor output S(r_s) for a source dipole Q at position r is:

```
S(r_s) = B_n(r_0, r_s) - B_n(r_1, r_s)

where B_n(r_c, r_s) = (mu_0 / 4*pi) * (Q x (r_c - r_s)) dot n_hat / |r_c - r_s|^3
```

| Variable | Definition | Units/Range |
|---|---|---|
| B_n | Normal component of magnetic field at coil center | Tesla |
| r_0, r_1 | Positions of pickup and reference coils | Meters |
| r_s | Source (dipole) position | Meters |
| Q | Dipole moment vector | Ampere-meter (A·m) |
| n_hat | Coil normal vector (sensing axis) | Dimensionless unit vector |
| mu_0 | Permeability of free space (4π × 10^-7 T·m/A) | SI units |
| d | Gradiometer baseline (coil separation) | Meters; ~5 cm for CTF |

**Interpretation:** The axial gradiometer differentiates the field spatially, making it most sensitive to local sources directly beneath the coil and relatively insensitive to distant uniform fields (common mode rejection). Sensitivity falls as approximately r^-3 with source-to-coil distance. Shallow cortical sources (within 2–3 cm of the surface) dominate the MEG signal. Deep sources (hippocampus, thalamus, insula) produce weak signals that are difficult to localize reliably — a fundamental limitation relevant to deep-structure epileptic focus detection.

The 275 sensor positions and orientations stored in the channel file's Loc and Orient fields completely specify the forward model for source estimation. This is why the tutorial explicitly warns against editing these fields: they encode physical measurements made during system calibration, not configurable parameters.

---

## Signal Processing / Neuroimaging Concepts

### The Channel File Data Structure in Brainstorm

**What it is:** A MATLAB .mat file (channel_*.mat) containing a standardized structure that is the single master metadata object for any recording session in Brainstorm.

**Internal fields of clinical and analytical importance:**

| Field | Contents | Relevance |
|---|---|---|
| Channel | Array of structs (one per channel): Name, Type, Loc (3×N positions), Orient (3×N orientations), Weight, Comment, Group | Core sensor geometry; source of all positional data |
| HeadPoints | Digitized scalp surface points from Polhemus; types include EXTRA (scalp), HPI (head localization coil positions), CARDINAL (fiducials) | Used in ICP registration and head position tracking |
| TransfMeg | 4×4 homogeneous transformation matrix, MEG device → SCS | Stores result of coregistration pipeline |
| TransfEeg | 4×4 homogeneous transformation matrix, EEG cap → SCS | May differ from TransfMeg in combined recordings |
| MegRefCoef | Gradient compensation coefficient matrix (CTF/4D systems) | Noise reduction using reference sensors |
| Projector | Array of SSP operator structs | Signal Space Projection for artifact suppression |
| IntraElectrodes | Array of structs describing each implanted electrode shaft | SEEG/ECoG geometry, contact positions in SCS |

**Why Brainstorm does it this way:** Separating the channel file from the raw data file enables non-destructive preprocessing. Coregistration updates, bad channel marks, and SSP projectors are written to the channel file without touching the original acquisition binary. This architecture supports audit trails and reproducibility by preserving the original signal.

**Key parameter effects:**
- Channel.Type determines which preprocessing operations apply (MEG vs. EEG vs. EOG processing paths differ in CTF gradient compensation, reference computation, and source modeling)
- Channel.Group determines SEEG bipolar montage pairs and electrode 3D rendering
- Incorrect Type or Group assignments propagate silently through all downstream processing

**Edge cases:**
- CTF systems may write EEG channels with MEG-type codes in the .ds file header; these must be corrected in the channel file editor
- Shared (multi-subject) channel files are not supported; each subject/session requires its own channel file even if sensor geometry is nominally identical

---

### Subject Coordinate System (SCS)

**What it is:** A subject-specific, session-specific Cartesian reference frame defined by three fiducial points. Not equivalent to MNI, Talairach, or RAS space.

**Definition:**
- Origin: midpoint of LPA and RPA
- X-axis: from origin toward Nasion
- Y-axis: from RPA toward LPA
- Z-axis: perpendicular to XY plane, pointing superiorly (right-hand rule)

**Why Brainstorm uses SCS:** SCS provides an anatomically intuitive frame for sensor visualization and is defined by points that are consistently available across modalities (MEG, EEG, SEEG). It is not used for inter-subject normalization — that requires transformation to MNI space, which happens downstream during source projection.

**Key parameter effects:** All sensor positions, head shape points, and source estimates in Brainstorm's channel file and results files are expressed in SCS. MNI coordinates appear only in template anatomy contexts or after explicit normalization.

**Edge cases:**
- Confusion between SCS and MNI is common; coordinates that appear reasonable numerically in one system may be anatomically nonsensical in the other
- SCS is defined per session; the same subject across sessions has different SCS if fiducials are identified at slightly different locations

---

### CTF Gradient Compensation (MegRefCoef)

**What it is:** A noise reduction technique using CTF's reference sensor array (29 sensors located away from the subject's head) to subtract an estimated model of environmental magnetic noise from the 275 MEG channels.

**Mathematical basis:**

```
B_compensated_i(t) = B_raw_i(t) - sum_j [alpha_ij * B_ref_j(t)]

where alpha_ij = MegRefCoef[i, j]
```

The compensation coefficients alpha_ij model the environmental field at sensor i as a weighted sum of reference sensor readings. The order (0th, 1st, 2nd, 3rd) determines how many spatial gradient terms of the environmental field are modeled: 3rd-order compensation models the field and its first, second, and third spatial derivatives, providing approximately 10–30 dB noise reduction at low frequencies (< 10 Hz) where environmental noise dominates.

**Relevance to channel file:** MegRefCoef is stored in the channel file and applied during data reading in Brainstorm's Review mode. It is transparent to downstream processing but must be consistently applied across all runs used together — inconsistent application produces artifactual amplitude differences between runs that can mimic connectivity changes.

---

### SSP Projectors and Their Interaction with Epileptic Discharges

**What it is:** Signal Space Projection (SSP) operators stored in the channel file as a set of spatial topographic patterns (eigenvectors) that are subtracted from the data before any analysis. SSP is computed from the data itself, typically from artifact-dominated segments (eye movement, cardiac).

**Critical epilepsy-specific hazard:** If SSP is computed from data segments containing frequent interictal epileptiform discharges (IEDs), the dominant IED topography may appear as one of the principal components and be stored in the SSP projector. Applying this projector will then partially or fully suppress the epileptiform activity — the signal of interest. Always compute SSP from segments that are epileptiform-quiet in epilepsy datasets, and inspect SSP component topographies before applying.

**Multi-run consistency:** SSP projectors computed from one recording run are stored in that run's channel file. Brainstorm's Method 3 for combining MEG runs (co-register MEG runs) is flagged in the tutorial as not working correctly when runs have different SSP projectors — this is a non-trivial limitation because SSP projectors computed from different head positions are not transferable.

---

## Brainstorm Implementation Details

**Channel file location in protocol folder:**
```
[Protocol folder]/data/[Subject]/[Condition_or_Run]/channel_*.mat
```
One channel file per recording session (raw file link). All epochs imported from the same raw file share one channel file.

**Review vs. Import data access modes:**
- Review raw file: Creates a lightweight link file in the database; the raw .ds (or .edf, .trc, etc.) file is read in-place. Channel file is stored in the database; raw data is not copied. Essential for large datasets (multi-day SEEG monitoring, 30+ GB files).
- Import MEG/EEG: Copies epoch data into the database as .mat files. Enables faster random access and arbitrary preprocessing. Loses access to data between epochs unless full continuous segments are imported.

**TransfMeg update sequence:** The TransfMeg field is updated in place at each coregistration stage. The final TransfMeg reflects the cumulative result of whichever steps were performed: (1) fiducial alignment, (2) ICP refinement (overwrites or post-multiplies), (3) manual adjustment (post-multiplies). Only the final transformation is stored — intermediate steps are not preserved in the file.

**SEEG IntraElectrodes population:** The IntraElectrodes field is populated either manually through the Edit Channel File interface, or semi-automatically through Brainstorm's SEEG localization module (which reads post-implantation CT registered to pre-implantation MRI). Contact positions in IntraElectrodes are expressed in SCS (subject coordinates), consistent with all other channel file geometry.

**Pipeline scripting implications:** When scripting Brainstorm analyses, the channel file path is required for any source-level processing step. The function `bst_get('ChannelForStudy', iStudy)` retrieves the channel file associated with a given study (recording session). Direct modification of TransfMeg or Channel fields in the .mat file outside Brainstorm will not trigger cache updates and may cause inconsistent display or processing results until the protocol is refreshed.

---

## Limitations and Assumptions

### Coregistration Pipeline

| Assumption | What it means | When it breaks |
|---|---|---|
| Rigid body transformation | The head is a rigid object; no deformation occurs between MRI acquisition and MEG recording | Post-surgical patients (craniotomy, cranioplasty alter head surface); patients who have gained or lost significant weight between MRI and MEG sessions |
| Consistent fiducial identification | The same anatomical points are marked on the physical head and on the MRI | Different operators mark LPA/RPA at different anatomical conventions; patients with unusual ear anatomy; MRI with poor soft-tissue contrast near pre-auricular region |
| Static head position within a run | A single TransfMeg applies equally to all time points in the recording | Subject moves during recording (detectable via HLC coil monitoring) |
| ICP local minimum = global optimum | The ICP initialization from fiducials is close enough to the global optimum that ICP converges correctly | Fiducial error > 2–3 cm; head points on soft tissue that differs between MRI and MEG sessions (nose, ears, hair); defaced MRI with absent facial surface |
| MRI head surface quality | The scalp mesh extracted from T1w MRI faithfully represents the subject's actual head surface at MEG recording time | FreeSurfer skull-stripping errors (temporal lobe overcutting); incomplete MRI FOV (cropped vertex or inferior skull); post-surgical anatomy not reflected in pre-surgical MRI |
| Polhemus digitization in magnetically unperturbed environment | Polhemus electromagnetic tracking achieves 1–3 mm accuracy | Recording near ferromagnetic objects; MEG dewar fringe field affecting digitizer accuracy in suboptimal setups |

**What to do when assumptions break:**
- Post-surgical anatomy: use most recent post-surgical MRI for coregistration
- Defaced MRI: increase "percentage of head points to ignore" to 20–40%, or manually delete facial head points before ICP
- Poor fiducial quality: re-mark MRI fiducials in Tutorial 2, restart coregistration
- Large head movement during recording: consider recording exclusion or run-level analysis; do not combine runs without movement correction

### Channel File Scope

| Assumption | What it means | When it breaks |
|---|---|---|
| One channel file per session | Sensor geometry is static within a session | Subject repositions head between runs within a session (addressed by multi-run head position handling) |
| Type assignments are correct | Channel.Type correctly reflects the physical sensor modality | Acquisition system writes incorrect type codes (CTF EEG-as-MEG issue); multi-modal setups with non-standard channel naming |
| SEEG positions are stable for monitoring duration | Electrodes implanted once at the beginning of monitoring remain in fixed positions | Electrode migration (rare); post-ictal edema at electrode tip; mechanical loosening of external connector |

---

## Comparison with Alternatives

### MEG-MRI Coregistration Methods

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Fiducial-only (NAS + LPA + RPA) | Simple, fast, requires only 3 points | ~5–15 mm error; no redundancy; sensitive to inter-rater variability in fiducial identification | Rarely preferred alone; acceptable only for rough initial alignment or when head shape digitization is unavailable |
| Fiducial + ICP head shape fitting (Brainstorm default) | Reduces error to ~2–5 mm; overconstrained; robust to individual fiducial errors | Requires Polhemus or equivalent digitizer; fails with defaced MRI without point removal; sensitive to soft-tissue digitization | Standard approach for research-grade MEG coregistration |
| Continuous head position tracking (HPI coils, MaxMove in Elekta) | Captures within-session head motion; enables motion-corrected analysis | Requires real-time coil tracking hardware; MaxMove is Elekta/Neuromag proprietary; more complex post-processing | Long recordings with significant anticipated motion; protocols requiring continuous MEG beamforming |
| Surface photogrammetry / structured light scanning | Dense surface capture without electromagnetic digitizer; immune to magnetic interference | Requires additional hardware setup; not natively supported in Brainstorm as a direct input format [UNCERTAIN: Brainstorm import path for photogrammetry data] | When Polhemus is unavailable or in magnetically disturbed environments |
| MRI-compatible EEG cap positions | No separate digitization session required; EEG cap positions serve as head shape points | Lower spatial density than Polhemus; cap distortion of scalp changes point positions relative to free scalp surface | Combined EEG-MEG recordings where EEG electrode positions are digitized |

### SEEG Contact Localization Methods

| Method | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Post-implant CT + rigid CT-MRI registration | Fast, standard in most centers; CT shows metal contacts with high contrast | Metal artifact halos inflate apparent contact size (~0.5–2 mm error); rigid registration assumes no brain shift post-implant | Standard clinical workflow; acceptable spatial accuracy for most connectivity analyses |
| Post-implant MRI | No metal artifact; direct soft-tissue contrast | Safety concerns with some electrode materials (must verify MRI compatibility); images may not be acquired routinely | Centers with verified MRI-compatible electrodes seeking better soft-tissue anatomy near contacts |
| Automated contact detection (iELVis, SEEG-Assistant, Brainstorm SEEG module) | Reduces manual labor; repeatable | Algorithm accuracy depends on CT image quality; requires validation against manual annotation | Large cohort studies; multi-center studies requiring reproducible localization |
| Manual contact placement on post-implant CT/MRI | Maximum flexibility; expert-guided | Operator-dependent; time-consuming; not scalable | Small N studies; quality control check on automated methods |

---

## Epilepsy Research Applications

**Phase I evaluation — MEG source imaging of interictal epileptiform discharges (IEDs):**
MEG source imaging of IEDs is used at specialized epilepsy centers as a non-invasive localizing technique in the pre-surgical evaluation. The channel file coregistration accuracy established in this tutorial directly determines the spatial precision of IED source estimates. Research reports that MEG source imaging achieves concordance with the seizure onset zone in approximately 70–90% of cases with a visible MRI lesion, with lower concordance in MRI-negative epilepsy. [CITATION NEEDED: systematic review of MEG IED source imaging concordance with seizure onset zone, e.g., ReCODE project or similar meta-analysis]

In MRI-negative focal cortical dysplasia (FCD), MEG localization of the irritative zone may be the primary positive finding from Phase I evaluation. Research suggests MEG localizes the irritative zone in approximately 70–80% of FCD cases [CITATION NEEDED: MEG in MRI-negative FCD, e.g., Mouthaan et al. or Knowlton et al.]. Coregistration error at the millimeter scale can assign a FCD source to the wrong cortical bank of a sulcus, potentially misdirecting SEEG trajectory planning.

**Phase I evaluation — High-frequency oscillations (HFOs):**
MEG recording at high sampling rates (> 1000 Hz, ideally 2000–4000 Hz) enables detection of ripples (80–250 Hz) and fast ripples (250–500 Hz), which have been proposed as biomarkers of the epileptogenic zone. The tutorial dataset is sampled at 600 Hz (Nyquist = 300 Hz), which is insufficient for fast ripple detection. Original 2400 Hz acquisition data would be required. Channel file accuracy is equally critical here: HFO source localization requires the same high-precision coregistration as IED localization.

**Phase II evaluation — SEEG channel file organization:**
In invasive SEEG monitoring, the clinical value of the entire implantation procedure depends on the accuracy and completeness of the channel file. Key requirements:
- Each electrode shaft maps to exactly one group label
- Contact numbering (1 = deepest) matches the surgeon's implantation documentation
- Contact positions (from CT-MRI coregistration) correctly reflect each contact's anatomical location
- Bad contacts (extradural, in bone, or showing persistent artifact) are identified and marked

Correct SEEG channel organization enables: bipolar montage computation (A_i minus A_{i+1}), which eliminates common-mode noise and provides millimeter-scale spatial specificity; atlas-based anatomical labeling of each contact; and connectivity analyses between defined anatomical nodes.

**High-frequency oscillations and surgical outcome (investigational):**
Research investigating the relationship between HFO rates on individual SEEG contacts and surgical outcome depends entirely on accurate contact labeling in the channel file. Studies report higher HFO rates at contacts within the seizure onset zone and correlate complete resection of HFO-generating contacts with better outcomes. [CITATION NEEDED: HFO and surgical outcome meta-analysis, e.g., Frauscher et al. 2017 Epilepsia or Jacobs et al.] These findings are investigational and not in clinical use. [RESEARCH CONTEXT ONLY]

**Multi-run head position handling in extended MEG monitoring:**
For MEG epilepsy recordings designed to capture IEDs during long monitoring sessions (30–90 minutes), the multi-run framework described in Tutorial 4 applies directly. IED sources that cluster across runs because of genuine shared anatomy must be distinguished from apparent clustering caused by consistent head position across runs. Processing runs separately (Method 1) and applying subsequent source-level analysis is the safest approach for IED source clustering studies.

**Drug-resistant epilepsy (DRE) research context:**
The ILAE 2010 definition of DRE ("failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules to achieve sustained seizure freedom") applies to approximately 30% of people with epilepsy [CITATION NEEDED: Kwan et al. (2010). Drug-resistant epilepsy. NEJM.]. These patients are the primary population for pre-surgical evaluation. The channel file accuracy established in this tutorial is a prerequisite for all biomarker research in DRE — including HFO rate mapping, connectivity-based SOZ identification, and network topology analysis.

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. All outcome statistics are from published research; individual results vary significantly by center, patient selection, syndrome, and surgical technique.**

---

## Connectivity Analysis Integration

Tutorial 4 creates the channel file that gates all subsequent connectivity analyses. The specific connectivity-relevant consequences are:

**1. Reference electrode configuration and EEG connectivity:**
For scalp EEG recordings, the reference electrode is implicitly defined by the acquisition system and may require correction in the channel file or downstream preprocessing. Common reference configurations introduce systematic bias into all pairwise EEG connectivity estimates (coherence, PLV, AEC). Under a common reference x_ref, the apparent coherence between channels i and j includes a term from x_ref that inflates all off-diagonal coherence matrix elements. Solutions — average reference, bipolar reference, imaginary coherence (Im(C_xy)), or weighted phase lag index (wPLI) — must be justified relative to the reference configuration encoded in the channel file.

**2. SEEG bipolar montage and its connectivity implications:**
The group assignments in the channel file determine bipolar montage pairs. Bipolar SEEG (A_i minus A_{i+1}) approximates a spatial derivative along the electrode shaft, achieving three connectivity-relevant properties:
- Eliminates volume-conducted common-mode components from distant sources
- Localizes the signal to a cortical volume of approximately 3–5 mm diameter (contact spacing)
- Reduces spurious long-range connectivity from white-matter contacts that carry volume-conducted signals

This makes SEEG bipolar connectivity substantially less susceptible to the volume conduction problem that dominates scalp EEG connectivity analysis — but incorrect group assignments negate all of these advantages silently.

**3. Sensor-level vs. source-level connectivity — the coregistration bridge:**
Sensor-level connectivity (computed between sensor time series without source localization) avoids assumptions about the head model and inverse solution but is not anatomically interpretable across subjects with different sensor placements. Source-level connectivity (computed between reconstructed dipole time series after inverse modeling) is anatomically labeled and inter-subject comparable but inherits coregistration error from the channel file and source leakage from the ill-posed inverse problem.

For MEG: coregistration error shifts source dipoles and parcel assignments, producing systematic misattribution of connectivity to wrong anatomical regions. Parcel pairs separated by less than the coregistration error distance (< 5 mm post-ICP) cannot be reliably distinguished.

For SEEG: the channel file positions (from CT-MRI coregistration) serve directly as connectivity node locations. Sub-millimeter contact localization accuracy is achievable, making SEEG connectivity nodes more precisely defined than MEG source dipoles.

**4. Head movement between runs and connectivity non-stationarity:**
Multi-run MEG connectivity analyses must account for the fact that head movement between runs changes the sensor-to-cortex geometry, altering the forward model. For autoregressive connectivity measures (Granger causality, partial directed coherence) that assume model stationarity across the combined dataset, run-to-run head position differences violate stationarity assumptions and can produce artifactual directed connectivity estimates. Run-level separate analysis followed by meta-analytic pooling is the most defensible approach.

**5. SSP projectors and connectivity:**
SSP operators stored in the channel file remove specific topographic components from the signal. For MEG connectivity analysis, SSP removal of cardiac and eye movement components is appropriate. However, SSP components that partially overlap with the connectivity network of interest (which can occur in epilepsy data where pathological discharges have large topographic signatures) will attenuate those connectivity relationships. Connectivity analyses should always document which SSP components were applied.

---

## Learning Path

**To understand this more deeply:**

- Study: Linear algebra — rotation matrices, SVD, homogeneous coordinates. These form the mathematical basis for all rigid body registration methods.
- Study: Point cloud registration algorithms — ICP variants including robust ICP, trimmed ICP, and probabilistic registration (coherent point drift). A comprehensive review is available in [CITATION NEEDED: Pomerleau et al. (2015) Comparing ICP variants — a review. Autonomous Robots.]
- Read: Baillet et al. (2001). Electromagnetic brain mapping. IEEE Signal Processing Magazine. — Foundational MEG/EEG forward and inverse problem review.
- Read: Hämäläinen et al. (1993). Magnetoencephalography — theory, instrumentation, and applications. Reviews of Modern Physics. — Comprehensive MEG physics including gradiometer sensitivity profiles.
- Read: Grova et al. (2006). Evaluation of EEG localization methods using realistic simulations of interictal spikes. NeuroImage. — Quantitative analysis of coregistration and source modeling error in epilepsy context. [CITATION NEEDED: verify full reference]
- Read: Nolte et al. (2004). Identifying true brain interaction from EEG data using the imaginary part of coherency. Clinical Neurophysiology. — Imaginary coherence derivation and reference robustness.
- Read: Vinck et al. (2011). An improved index of phase-synchronization for electrophysiological data in the presence of volume-conduction, noise and sample-size bias. NeuroImage. — wPLI derivation and properties.
- Practice: Reproduce the Tutorial 4 coregistration with the sample_introduction dataset; quantify the distance improvement between fiducial-only and ICP registration using the "Color head points by distance" visualization.
- Practice: For a SEEG dataset, verify that group assignments are consistent with the implantation documentation before running any bipolar montage computation.

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Channel file | format | A MATLAB .mat file (channel_*.mat) in Brainstorm that stores sensor types, names, 3D positions, orientations, group labels, coregistration transformations, gradient compensation matrices, SSP projectors, and intracranial electrode geometry for a recording session. The master metadata structure linking every channel to its physical and anatomical context. | Subject Coordinate System, TransfMeg, IntraElectrodes, SSP projector | beginner |
| Subject Coordinate System (SCS) | anatomy | A subject-specific Cartesian reference frame defined by three fiducial points: origin at the midpoint of LPA and RPA, X-axis toward Nasion, Z-axis superior. All sensor positions and head shape data in the Brainstorm channel file are expressed in SCS. Not equivalent to MNI or Talairach space. | Fiducial points, TransfMeg, MNI space | intermediate |
| Fiducial points | anatomy | Three anatomical landmarks — Nasion (fronto-nasal suture), Left Pre-Auricular (LPA), and Right Pre-Auricular (RPA) — identified both on the subject's physical head (via electromagnetic digitizer) and on the T1w MRI. They define the Subject Coordinate System and provide the initial alignment for MEG-MRI coregistration. LPA and RPA are soft-tissue landmarks with inter-rater identification variability of 3–8 mm on MRI. | Subject Coordinate System, Polhemus digitizer, ICP registration | beginner |
| Iterative Closest Point (ICP) | algorithm | A point-cloud-to-surface registration algorithm that alternates between finding nearest-surface correspondences for each digitized head point and solving the least-squares rigid body transformation for those correspondences. Converges to a local minimum; requires good initialization from fiducial alignment. Reduces MEG-MRI coregistration error from ~1 cm (fiducial-only) to ~2–5 mm. | Fiducial points, head shape refinement, TransfMeg | advanced |
| TransfMeg | format | A 4×4 homogeneous transformation matrix stored in the Brainstorm channel file encoding the rigid body transform from MEG device coordinates to the Subject Coordinate System. Updated sequentially by fiducial alignment, ICP refinement, and any manual adjustment. Only the final composite matrix is stored. | Channel file, Subject Coordinate System, rigid body registration | intermediate |
| Axial gradiometer | signal | A MEG sensor configuration measuring the magnetic field component normal to a pickup coil, with a second reference coil displaced axially to cancel distant uniform fields. Sensitivity decreases approximately as r^-3 with source distance. The CTF 275 system uses 275 axial gradiometers. Most sensitive to superficial cortical sources; less sensitive than planar gradiometers to sources in sulcal folds. | MEG, planar gradiometer, forward model | intermediate |
| MegRefCoef | algorithm | A matrix of noise compensation coefficients stored in the CTF/4D channel file, computed from reference sensors located away from the head. Applied during data reading to subtract a weighted combination of reference sensor signals from each MEG channel, reducing environmental noise by 10–30 dB at low frequencies. Must be applied consistently across runs. | CTF gradient compensation, channel file | advanced |
| IntraElectrodes | format | A Brainstorm channel file field specific to intracranial recordings (SEEG, ECoG) that stores the geometry of each implanted electrode: shaft name, contact names, contact count, contact positions in SCS, electrode type (depth/strip/grid), and inter-contact spacing. Enables 3D electrode visualization, bipolar montage construction, and atlas-based contact labeling. | Channel file, SEEG, ECoG, bipolar montage | intermediate |
| Head localization coils (HLC) | signal | Small electromagnetic coils placed on the subject's scalp surface during MEG recording. Energized at known frequencies, their positions are continuously tracked by the MEG sensor array, providing real-time head position monitoring. Inter-run HLC coil displacement quantifies head movement between recording sessions. Stored as HeadPoints entries of type HPI in the Brainstorm channel file. | Channel file, head movement correction, CTF MEG | intermediate |
| Review raw file | software | A Brainstorm data import mode that creates a lightweight database entry linking to an original recording file without copying signal data. The channel file is stored in the database; the raw binary data is read in-place. Essential for large datasets (multi-day SEEG monitoring). Contrast with "Import MEG/EEG," which copies epoch data into the database. | Channel file, Import MEG/EEG, database | beginner |
| Polhemus digitizer | software | An electromagnetic 3D position measurement device (FastTrak or Patriot series) used to record the positions of MEG head localization coils, fiducial landmarks, and scalp surface points before MEG acquisition. Uses a transmitter coil generating a low-frequency magnetic field and a receiver stylus; accuracy approximately 1–3 mm in an unperturbed environment. Output stored as .pos data embedded in CTF .ds files. | Fiducial points, head shape refinement, ICP | beginner |
| Bipolar SEEG montage | signal | A re-referencing scheme for intracranial EEG where adjacent contacts on the same electrode shaft are subtracted (A_i minus A_{i+1}). Eliminates volume-conducted common-mode signals from distant sources, localizes signal to a cortical volume of ~3–5 mm diameter, and reduces spurious connectivity from white-matter contacts. The standard clinical display and analysis montage for SEEG recordings. Requires correct group assignments in the channel file. | IntraElectrodes, SEEG, volume conduction, connectivity | intermediate |
| Defaced MRI | anatomy | A T1-weighted MRI volume in which facial features (nose, eyes, cheeks) have been algorithmically removed for subject de-identification. Standard for BIDS-compliant data sharing. Incompatible with full ICP head-shape fitting when facial digitized points exist, because the facial scalp surface is absent from the MRI. Requires exclusion of facial head points before ICP registration. | ICP registration, de-identification, head shape refinement | intermediate |
| SSP projector | algorithm | A Signal Space Projection operator stored in the Brainstorm channel file as a spatial topographic pattern (eigenvector). When applied, the data component aligned with the projector is removed. Used to suppress artifacts (cardiac, eye movement, environmental). In epilepsy data, SSP must not be computed from segments containing interictal epileptiform discharges, as the discharge topography may be captured and suppressed. | Channel file, artifact suppression, ICA | intermediate |

---

_Research and education only. Not medical advice._
_Epilepsy surgical planning requires evaluation by qualified epileptologists, neurosurgeons, and neuroimaging specialists._
_Source: [Brainstorm Tutorial 4 — Channel File](https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile)_
