# Tutorial 13 — Artifact Cleaning with SSP

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsSsp
**Medical Disclaimer:** This content is for research and education only. No output constitutes medical advice.
**Extraction Quality:** full

## Steps

### Step 1: SSP: Heartbeats — compute cardiac projectors
- **What:** Extract time windows around cardiac event markers, run PCA/SVD, save spatial projectors capturing heartbeat artifact topography.
- **Why:** Cardiac artifacts are large-amplitude and periodic; must be done before blink SSP to avoid cross-contamination.
- **Key Parameters:** Event: "cardiac"; Sensor types: MEG; Window: [-40, +40] ms [APPROX]; Compute using existing SSP: true.
- **Mathematical Basis:** `[U, S, V] = svd(A, 'econ')` where A = artifact windows. Projection: `P⊥ = I - U_1 U_1^T`. Cleaned signal: `b_clean(t) = P⊥ b(t)`.
- **Common Mistakes:** Including blink events during cardiac SSP contaminates projector; using wrong sensor type.
- **Verify:** Toggle cardiac SSP on/off in left-temporal sensors; cardiac peaks disappear when active.
- **Epilepsy:** Cardiac artifacts can produce spike-like deflections misidentified as interictal discharges if not removed.

### Step 2: Evaluate cardiac SSP components
- **What:** Visually inspect spatial topography and time series of each PCA component to confirm component #1 represents cardiac artifact.
- **Why:** Selecting the wrong component removes brain signal; manual verification mandatory.
- **Common Mistakes:** Accepting component without topography review; selecting components #2 or #3 which may be alpha waves.
- **Verify:** Component #1 shows bilateral temporal distribution of magnetocardiogram with periodic peaks.

### Step 3: SSP: Eye blinks — compute ocular projectors
- **What:** Extract time windows around blink events, run PCA/SVD, save projectors for blink (#1) and saccade (#2).
- **Why:** Eye movement artifacts are among the largest MEG/EEG artifacts; remove after cardiac SSP.
- **Key Parameters:** Event: "blink"; Window: [-200, +200] ms; Components: #1 (blink) and #2 (saccade).
- **Mathematical Basis:** Same SVD-based PCA as cardiac: `P⊥_blink = I - U_blink U_blink^T`.
- **Common Mistakes:** Not using 'Compute using existing SSP projectors' — cardiac residuals contaminate blink projector; selecting component #3 (alpha) as artifact.
- **Verify:** Component #1 shows frontal distribution; component #2 shows lateral saccade topography; component #3 shows occipital (alpha) — do NOT select.

### Step 4: Verify correction before saving
- **What:** Toggle SSP projectors on and off in continuous recording display to confirm quality before committing.
- **Why:** Saving incorrect projectors would corrupt all subsequent analyses for all files sharing this channel file.
- **Common Mistakes:** Saving without verification; not examining enough time windows.
- **Epilepsy:** If epileptiform discharge occurs simultaneously with cardiac artifact, projector may partially suppress spike; requires expert review.

### Step 5: SSP: Generic — advanced parameter control
- **What:** Run configurable SSP with explicit control over time window, frequency band, event selection, and method (PCA or Average).
- **Why:** Standard presets may not suit all artifact types; Generic allows targeted filtering for unusual artifacts.
- **Key Parameters:** Method: PCA; Frequency band: [1.5, 15] Hz; Event window: [-200, +200] ms (adjustable).
- **Common Mistakes:** Including alpha band (8-12 Hz) when targeting blinks; not specifying event name uses entire time window.

### Step 6: Storage and database management of projectors
- **What:** SSP projectors stored in ChannelMat.Projector array and propagate across all files sharing same channel file.
- **Why:** Using separate channel files for runs needing different projectors prevents cross-contamination.
- **Key Parameters:** Status: 0 (unselected), 1 (selected), 2 (already applied); CompMask: binary array per component.
- **Epilepsy:** Non-destructive on-the-fly storage allows re-examination of raw data — important for retrospective clinical research.

## Key Concepts

| Term | Definition |
|---|---|
| Signal-Space Projection (SSP) | Linear spatial filtering identifying artifact topographies and projecting them out |
| PCA | Dimensionality reduction using SVD to identify dominant artifact spatial patterns |
| Spatial projector | Linear operator P⊥ = I - UU^T removing artifact subspace contribution |
| Cardiac artifact | Electromagnetic heartbeat signal contaminating MEG/EEG |
| Ocular artifact | Large-amplitude potential from blinks/saccades via corneoretinal dipole |
| On-the-fly projection | SSP applied during file reading without permanently modifying raw data |
| CompMask | Binary array indicating which SSP components are selected |

## Parameters

| Parameter | Value | Notes |
|---|---|---|
| Heartbeat event window | [-40, +40] ms [APPROX] | Centered on QRS peak |
| Blink event window | [-200, +200] ms | Captures full blink waveform |
| Frequency band (blink) | [1.5, 15] Hz | Narrow to [1.5, 9] Hz if alpha suspected |
| SSP method | PCA | Standard via SVD |
| Blink components selected | #1 and #2 | #1=blink, #2=saccade; #3 often alpha — do NOT select |

## Menu Paths

- Artifacts > SSP: Heartbeats
- Artifacts > SSP: Eye blinks
- Artifacts > SSP: Generic
- Artifacts > Select active projectors
- Record tab > Artifacts > SSP: Heartbeats

## Clinical Connections

- Cardiac and ocular artifact removal is prerequisite for any clinical-grade signal analysis
- In epilepsy, cardiac artifacts can produce spike-like deflections mimicking interictal discharges
- SSP projectors stored non-destructively, allowing re-examination of raw data for retrospective clinical research

## Mathematical Concepts

- **SVD-based PCA:** `[U, S, V] = svd(A, 'econ')` where `A = [b_1, ..., b_m]` is [Nsensors × (Nwindow × Nevents)] artifact matrix
- **Projection operator:** `P⊥ = I - U_i U_i^T` (for component i)
- **Cleaned signal:** `b_clean(t) = P⊥ b(t) ≈ P⊥ b_s(t)` (assumes brain signal orthogonal to artifact subspace)

## Uncertainty Flags

- [UNCERTAIN: Exact heartbeat event window not explicitly stated for standard SSP:Heartbeats — [-40,+40]ms from algorithm section]
- [UNCERTAIN: CTF file format assumed based on CTF LT sensor naming]

## Content Gaps

- [CONTENT GAP: ICA comparison deferred to separate ICA tutorial]
- [CONTENT GAP: EEG-specific SSP considerations not covered in detail]
