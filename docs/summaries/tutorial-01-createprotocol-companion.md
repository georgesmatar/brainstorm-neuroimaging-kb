# Technical Companion: Tutorial 1 — Create a New Protocol

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Basic file system navigation; familiarity with MATLAB or compiled software environments; conceptual understanding of neuroimaging study design
> **Source:** [Brainstorm Tutorial 1 — Create a New Protocol](https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol)
> **Medical disclaimer:** Research and education only. Not medical advice. No content in this document constitutes a clinical recommendation. Consult qualified medical professionals for all clinical decisions.

---

## Overview

Tutorial 1 establishes Brainstorm's organizational infrastructure before any neurophysiological signal is processed. Although no signal processing occurs, this tutorial is scientifically and methodologically consequential: the decisions made here — how anatomy is handled, how sensor geometry is shared across recording sessions, where large intermediate files are staged, and how data are protected against loss — propagate irreversibly through every downstream analysis the protocol will ever support. For researchers studying epilepsy, particularly those using stereoelectroencephalography (SEEG) for pre-surgical evaluation, the protocol creation step is the point at which a set of architectural commitments are made that determine whether source reconstruction, connectivity analysis, electrode contact labeling, and multi-patient cohort comparisons will be spatially valid and scientifically reproducible. Understanding why these commitments matter — not just which buttons to press — is the purpose of this companion document.

---

## Mathematical Foundations

### Signal-to-Noise Improvement by Trial Averaging

Although Tutorial 1 does not itself perform any signal averaging, the tutorial dataset (CTF MEG, auditory oddball paradigm) is explicitly introduced here as the dataset on which later averaging tutorials will operate. The fundamental statistical principle governing that later analysis applies from the moment the data are organized into a protocol.

**The problem:** Evoked responses (auditory evoked potentials, mismatch negativity) are embedded in broadband neural noise. The neural response to a single stimulus presentation is not reliably detectable by visual inspection or simple filtering. Averaging across repeated identical stimuli extracts the consistent time-locked response from background noise.

**Mathematical formulation:**

For N independent trials, each containing signal s(t) plus additive white Gaussian noise n_i(t):

```
x_i(t) = s(t) + n_i(t)

x_bar(t) = (1/N) * sum_{i=1}^{N} x_i(t)

SNR_averaged = SNR_single * sqrt(N)
```

| Variable | Definition | Units/Range |
|---|---|---|
| x_i(t) | Measured signal on trial i at time t | Microvolts (EEG), femtotesla (MEG) |
| s(t) | True time-locked evoked signal | Same units as x_i |
| n_i(t) | Additive noise on trial i, assumed i.i.d. | Same units as x_i |
| x_bar(t) | Trial average (estimated evoked response) | Same units as x_i |
| N | Number of trials averaged | Integer >= 1 |
| SNR_averaged | Signal-to-noise ratio after averaging | Dimensionless |
| SNR_single | Signal-to-noise ratio on a single trial | Dimensionless |

**Derivation sketch:** The mean of the noise terms converges to zero as N increases (by the Law of Large Numbers), while the signal s(t) — identical across trials — accumulates linearly. The variance of the noise decreases as 1/N, so the standard deviation decreases as 1/sqrt(N), giving the sqrt(N) SNR improvement.

**Interpretation:** More repetitions of the deviant tone improve mismatch negativity detection. For epilepsy research, the same principle applies to interictal spike-triggered averages: averaging SEEG traces time-locked to detected spike peaks extracts the stereotyped spike waveform from background activity. Correct epoch organization — which depends on the protocol structure established in Tutorial 1 — is a prerequisite for this averaging operation.

**Important assumption:** The noise terms n_i(t) must be independent and identically distributed across trials. If trials are contaminated by correlated artifacts (cardiac, ocular, electrical line noise), the sqrt(N) improvement does not hold and SNR gains are degraded.

---

### Forward Model Geometry: Why Anatomy Choice Has Quantitative Consequences

The most consequential mathematical implication of Tutorial 1's anatomy choice is its effect on the forward model used for source reconstruction. This is developed fully in the head modeling tutorial (Tutorial 20), but the anatomical commitment is made here.

**The forward model problem:** Given a current dipole of known location r and orientation q within the brain, compute the predicted electromagnetic field at all sensors. For EEG with a Boundary Element Model (BEM):

```
V = L(r, q; Omega) * q
```

| Variable | Definition | Units/Range |
|---|---|---|
| V | Predicted potential vector at M sensors | Microvolts |
| L | Lead field matrix (forward operator) | Microvolts per nanoampere-meter |
| r | Dipole location in head coordinate space | Millimeters |
| q | Dipole moment vector (orientation and magnitude) | Nanoampere-meters |
| Omega | Head geometry (skull, scalp, brain surfaces) | Encoded as BEM mesh |

**Why template anatomy introduces systematic error:** When the true subject's head geometry Omega_true is replaced by the ICBM152 template geometry Omega_template, the computed lead field L(r, q; Omega_template) is systematically wrong. The magnitude of this error depends on:

1. Mismatch between template and individual skull thickness and shape (primary source of forward model error in EEG)
2. Mismatch in brain surface gyral/sulcal geometry (affects source location-to-anatomy mapping)
3. Mismatch in overall head size (pediatric subjects deviate most from the adult ICBM152 template)

Published estimates of EEG source localization error when using template vs. individual anatomy are approximately 10-20 mm for scalp EEG [CITATION NEEDED: quantitative comparison studies; see Akalin Acar and Makeig, 2013, J Neural Eng as a candidate reference]. For MEG, the skull conductivity plays a smaller role but cortical geometry still matters. For SEEG, template anatomy cannot be used at all because electrode positions are patient-specific and cannot be meaningfully mapped to a population-average brain.

---

### Coherence and Phase-Locking: Why Channel File Geometry Matters

Connectivity measures computed later in the pipeline (Tutorials 23-24) depend on signal pairs recorded at specific anatomical locations. Two key measures illustrate why correct channel file geometry is essential.

**Coherence:**

```
Cxy(f) = |Sxy(f)|^2 / (Sxx(f) * Syy(f))
```

| Variable | Definition | Units/Range |
|---|---|---|
| Cxy(f) | Coherence between channels x and y at frequency f | Dimensionless, [0, 1] |
| Sxy(f) | Cross-spectral density between x and y | Power spectral density units |
| Sxx(f), Syy(f) | Auto-spectral densities of x and y | Power spectral density units |

**Phase-Locking Value (PLV):**

```
PLV = | (1/T) * sum_{t=1}^{T} e^{i(phi_x(t) - phi_y(t))} |
```

| Variable | Definition | Units/Range |
|---|---|---|
| PLV | Phase-locking value between channels x and y | Dimensionless, [0, 1] |
| phi_x(t), phi_y(t) | Instantaneous phases of channels x and y at time t | Radians |
| T | Number of time samples | Integer |

Both measures are computed between electrode pairs. Interpreting them as reflecting inter-regional neural coupling requires that the channel file correctly maps each electrode to its anatomical location. An incorrect or shared channel file introduces systematic geometric errors into all spatial interpretations of connectivity matrices. If the channel file encodes wrong electrode positions, a coherence matrix entry labeled "hippocampus–amygdala coupling" may in fact reflect coupling between two contacts in the temporal neocortex.

---

## Signal Processing / Neuroimaging Concepts

### Brainstorm Directory Architecture

**What it is:** Brainstorm operates through three strictly separated directory trees: (1) the program directory (brainstorm3), containing MATLAB scripts, compiled binaries, and template files; (2) the database directory (brainstorm_db), containing all processed data as MATLAB .mat structures; and (3) the user preferences directory ($HOME/.brainstorm), containing configuration, plugins, and the temporary folder.

**Why Brainstorm does it this way:** Separating executable code from mutable data from user state enables software updates without data loss, database portability between machines, and user-specific configuration without contaminating shared installations.

**Key parameters and their effect:**

- brainstorm_db location: Drives I/O throughput for all processing. Local NVMe SSD is optimal; network-attached storage risks write failures from quota limits and latency. For SEEG databases, total size can reach hundreds of gigabytes.
- Temporary folder location (default: $HOME/.brainstorm/tmp/): Staging area for intermediate files during epoching, source reconstruction, and connectivity computation. Epoching a 4-hour, 256-channel, 2048 Hz SEEG recording generates approximately 30 GB of intermediate files; this must fit in the temporary folder. The calculation: 4 hr × 3600 s/hr × 2048 samples/s × 256 channels × 4 bytes/float ≈ 30 GB.
- brainstorm3 and brainstorm_db separation: Prevents software updates from overwriting processed data.

**Edge cases:** Placing brainstorm_db inside a cloud-synced folder (OneDrive, Dropbox) causes file locking conflicts during MATLAB .mat writes. Paths containing spaces or accented characters can break MATLAB string-concatenation-based file I/O on Windows [UNCERTAIN: whether all Brainstorm versions handle spaces gracefully on all platforms].

---

### The Protocol as an Organizational Unit

**What it is:** A Brainstorm protocol is the top-level container grouping all subjects processed together within a study. It maps to a single folder in brainstorm_db and carries two global metadata decisions: the default anatomy policy and the default channel file sharing policy.

**Why Brainstorm does it this way:** Enforcing consistent anatomy and channel file policies within a protocol ensures that cross-subject comparisons and group analyses are methodologically coherent. If Subject A used individual anatomy and Subject B used template anatomy, their source maps occupy different coordinate spaces and cannot be validly averaged.

**Key parameters and their effect:**

- **Default anatomy — "No, use individual anatomy":** Each subject's anat/ folder will receive their own FreeSurfer-derived cortical surfaces, BEM shells, and parcellation atlases. Required for source reconstruction, SEEG contact localization, and anatomically labeled connectivity analysis.
- **Default anatomy — "Yes, use default anatomy (ICBM152)":** All subjects share the MNI152 template brain. Appropriate only for sensor-space analyses or studies where individual MRI is unavailable. Introduces systematic forward model error (approximately 10-20 mm for EEG [APPROX]).
- **Default channel file — "No, one per acquisition run":** Each recording run receives its own channel file and SSP projectors. Required for MEG (head position changes between runs) and recommended as the safest default for all modalities.
- **Default channel file — "Yes, one per subject":** All runs within a subject share a single channel file. Acceptable for EEG with stable electrode positions across sessions; inappropriate for MEG.
- **Default channel file — "Yes, one global channel file":** All subjects share one channel file. Appropriate only if all subjects were recorded with an identical, fixed sensor array. Incorrect for SEEG (every patient has a unique implantation scheme).

**Edge cases:** The protocol default anatomy setting does not retroactively update subjects already created within the protocol. If the setting is changed after subject creation, each existing subject retains its original anatomy configuration and must be manually updated.

---

### Channel File Structure and SSP Projectors

**What it is:** The channel file is a MATLAB .mat structure stored in brainstorm_db that encodes: sensor names, sensor types (EEG, MEG, SEEG, ECoG, ECG, EOG, EMG), 3D positions of each sensor or contact, the head-to-device transformation matrix, and any Signal Space Projection (SSP) operators computed for artifact removal.

**Why Brainstorm does it this way:** Centralizing spatial geometry and artifact operators in one file creates a single source of truth for all operations that depend on knowing where signals were recorded. Source reconstruction, forward model computation, bipolar montage computation (for SEEG), and sensor-space connectivity analysis all read from this file.

**Key parameters and their effect:**

- Sensor positions: The accuracy of the 3D coordinates stored here directly determines forward model accuracy. For SEEG, positions are derived from post-implantation CT co-registered to pre-surgical MRI (rigid-body, 6 degrees of freedom transformation). For scalp EEG, positions are either digitized (Polhemus system) or assigned from a standard template (10-20 system).
- SSP projectors: Signal Space Projection removes artifact topographies by projecting data into a subspace orthogonal to the artifact's principal component. The operator is computed from the data and stored here. For epilepsy EEG data, the critical risk is that interictal spike topographies may overlap with ocular artifact topographies (particularly for frontal lobe spikes). SSP computed from data contaminated by spikes may inadvertently project out epileptiform activity. Always compute SSP from carefully selected seizure-free, spike-sparse segments.
- SEEG contact naming: For SEEG, contacts are grouped by depth electrode shaft (e.g., A1-A18 for electrode A). Brainstorm's automatic bipolar montage computation depends on alphabetical-numerical parsing of contact names. Non-standard naming conventions (e.g., center-specific codes) may fail silently.

**Edge cases:** If a global or per-subject channel file contains SSP projectors computed from only one run, those projectors will be applied to all runs sharing the channel file. For epilepsy data where ictal and interictal segments differ substantially in artifact character, this propagation of projectors across runs requires careful validation.

---

### Default Anatomy: ICBM152 and the MNI Coordinate System

**What it is:** The ICBM152 is a T1-weighted MRI constructed by nonlinear averaging of 152 healthy adult brains by the Montreal Neurological Institute, registered to MNI152 standard space. Brainstorm ships with the ICBM152 as its default anatomy, including a tessellated cortical surface mesh of approximately 15,000 vertices per hemisphere.

**Why Brainstorm does it this way:** A shared template anatomy enables group-level analyses without requiring individual MRI for every subject. It also provides a common coordinate system (MNI152) for reporting source locations in a form comparable to the neuroimaging literature.

**Key parameters and their effect:**

- MNI152 coordinate system: Standard coordinate frame centered at the anterior commissure. All Brainstorm source reconstructions can be reported in MNI152 coordinates. Note that MNI152 and Talairach space are different systems with different origins and scaling; coordinate conversion tools exist but introduce approximation error, particularly near the cerebellum and subcortical structures.
- Template cortical surface: Used for source modeling when individual anatomy is unavailable. The surface does not capture individual sulcal-gyral geometry. In lesional epilepsy (focal cortical dysplasia, hippocampal sclerosis, tumor), the ICBM152 surface cannot represent the abnormal anatomy by construction.

**Edge cases:** FreeSurfer `recon-all` (the tool that generates individual anatomy) frequently fails or produces incorrect surfaces near lesions in lesional epilepsy. Skull stripping may include or exclude lesional tissue incorrectly; white matter surface placement may be wrong near heterotopias or dysplastic tissue. Visual inspection of all FreeSurfer outputs is mandatory for lesional cases before importing into Brainstorm [CITATION NEEDED: FreeSurfer behavior near cortical dysplasia — see Adler et al., 2018, NeuroImage as candidate reference].

---

### Protocol Portability and Internal Path References

**What it is:** Brainstorm's .mat database files contain absolute path references to raw data files. Simply copying brainstorm_db to a new location at the operating system level breaks these internal references. Brainstorm's export (File > Export protocol) and load (File > Load protocol > Load from folder) workflow updates path structures correctly.

**Why Brainstorm does it this way:** MATLAB .mat structures are machine-portable but path-dependent. Brainstorm stores the original file location of raw recordings so that operations requiring access to the continuous raw data (re-epoching, recomputing SSP, viewing raw traces) can locate the file. When a protocol moves, these paths must be updated.

**Key parameters and their effect:**

- "Copy raw files to database" (creates .bst copies): Makes the protocol self-contained by embedding raw recordings inside brainstorm_db. Enables full portability including raw data access. Doubles disk usage (original + .bst copy); impractical for large SEEG databases.
- Zip export: Suitable for small protocols (a few GB). Not recommended for large databases; zip creation may time out or exhaust temporary folder space.
- Folder copy + "Load from folder": Recommended for large databases. Copies brainstorm_db using OS tools, then uses Brainstorm's load-from-folder function to update internal path references.

**Edge cases:** Manually copying brainstorm_db without using Brainstorm's export function can desynchronize the brainstorm_db index file (brainstormstudy.mat) from the actual folder contents. The "Reload" function in the database explorer re-reads the filesystem to reconcile such discrepancies.

---

## Brainstorm Implementation Details

**Internal .mat file organization:** Each protocol in brainstorm_db contains two subdirectory trees: `anat/` (per-subject anatomy) and `data/` (per-subject functional data). Within `anat/`, Brainstorm stores FreeSurfer-derived surfaces as .mat structures (tess_cortex_pial.mat, tess_cortex_white.mat, tess_innerskull.mat, tess_outerskull.mat, tess_scalp.mat), the parcellation atlas assignments (scout structures), and fiducial coordinates. Within `data/`, each study (recording session or analysis) receives a subfolder containing channel files, raw data links or .bst copies, preprocessed epochs, source maps, and connectivity results.

**Database synchronization:** The database explorer GUI maintains a live view of brainstorm_db by reading directory structures and .mat index files. Filesystem operations performed outside Brainstorm (renaming, copying, deleting folders) desynchronize the GUI from the actual disk state. Use "Reload" to force re-synchronization. This is the first response when the database explorer shows files that do not exist on disk or fails to show files that do exist.

**brainstorm reset:** Typing `brainstorm reset` in the MATLAB command window reinitializes user preferences in $HOME/.brainstorm without touching brainstorm_db. This is the recovery procedure if a corrupted preferences file prevents Brainstorm from launching. It does not affect any processed data.

**Naming conventions:** Brainstorm protocol and subject names are used directly as directory names in brainstorm_db. Special characters (spaces, accents, slashes, backslashes) in protocol or subject names create invalid directory names on some operating systems. Use alphanumeric names with underscores or hyphens only. For multi-patient SEEG studies, use coded identifiers rather than patient names in all Brainstorm-visible fields.

**Plugin initialization:** External toolboxes (FieldTrip, SPM, EEGLAB) loaded as Brainstorm plugins initialize at startup. Connectivity measures that depend on these plugins (e.g., FieldTrip's coherence functions, EEGLAB's ICA) will silently fail if the plugin did not load. Check startup messages before running long pipelines.

---

## Limitations and Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| brainstorm_db on a reliable, non-quota local drive | All write operations during processing complete successfully | Network shares, cloud-synced folders, or quota-limited home directories cause mid-process crashes leaving partial .mat files |
| Protocol anatomy setting is consistent across all subjects | Cross-subject comparisons and group analyses are spatially valid | Mixing individual-anatomy and template-anatomy subjects in the same protocol creates incompatible source spaces |
| Channel file accurately represents sensor geometry | Source reconstruction and connectivity analyses map to correct anatomical locations | MEG run where subject repositioned but global/per-subject channel file retains initial position; SEEG contacts with non-standard naming preventing correct contact-anatomy assignment |
| SSP projectors computed from artifact-only, spike-free data | Artifact removal does not suppress genuine neural signals | In epilepsy data, projectors computed from segments containing interictal spikes may remove epileptiform activity |
| Individual anatomy FreeSurfer surfaces are topologically correct | BEM head model and cortical source mesh are valid | FreeSurfer recon-all failure near lesions (FCD, heterotopia, tumor) produces incorrect or missing surfaces |
| Raw data files are accessible at the stored path | Operations requiring continuous raw data (re-epoching, SSP recomputation) can proceed | Protocol moved without using Brainstorm export function; raw files on external drive not connected |
| No special characters in directory paths | MATLAB file I/O functions parse paths correctly | Paths with spaces, accents, or non-ASCII characters on Windows cause unpredictable failures [UNCERTAIN: version-dependent] |

**What to do when assumptions break:**

- Quota exhaustion during processing: Redirect tmp folder to a larger drive (File > Edit preferences); clear orphaned tmp files; restart Brainstorm.
- Inconsistent anatomy across subjects: Verify each subject's anatomy setting individually; subjects with wrong anatomy must have their source reconstructions recomputed after anatomy correction.
- Broken raw file paths after protocol move: Use Brainstorm's "Load from folder" function after moving; for .bst-embedded databases, portability is automatic.
- FreeSurfer surface errors in lesional cases: Manually inspect and edit surfaces in FreeSurfer before importing; consider using FSL BET as an alternative skull stripping method for difficult cases.
- SSP projector contamination: Recompute SSP from verified spike-free, artifact-rich segments; visually inspect projector topographies before applying.

---

## Comparison with Alternatives

| Method / Approach | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Brainstorm protocol (this tutorial) | Integrated GUI; all modalities in one environment; strong MEG/EEG/SEEG support; active development and community | Proprietary .mat format; not BIDS-native; no undo; GUI-dependent database management | Studies centered on MEG, EEG, or SEEG with source modeling in a single environment |
| BIDS (Brain Imaging Data Structure) | Open standard; machine-readable; shareable across centers; supported by BIDS validators | Does not replace an analysis environment; requires conversion to Brainstorm or other tool for processing | Multi-center data sharing, open science deposition, data archival |
| SPM / FieldTrip | More flexible scripting; BIDS-compatible imports; large community | Steeper learning curve for MEG/EEG beginners; less integrated GUI for SEEG; separate from MRI processing | Studies where scripting flexibility and BIDS integration are primary requirements |
| MNE-Python | Python ecosystem; excellent BIDS support; open source; active development | Separate from Brainstorm; MEG-centered; SEEG support less mature than Brainstorm | Python-based workflows; strong BIDS compliance needs; cross-platform scripting |
| EEGLAB | Mature EEG-focused toolbox; large plugin ecosystem | MEG and SEEG support limited; separate from MRI/anatomy tools | Pure scalp EEG studies without source modeling |

---

## Epilepsy Research Applications

**Research and education only. Not medical advice. All content below describes investigational research, not validated clinical tools.**

### Pre-surgical Evaluation Infrastructure

Brainstorm protocols are the organizational substrate for SEEG-based pre-surgical epilepsy evaluation research. A typical pre-surgical research dataset for one patient includes: pre-implantation T1 MRI (FreeSurfer-processed), post-implantation CT (co-registered to MRI for contact localization), 1-2 weeks of continuous intracranial EEG across 10-18 depth electrodes (8-18 contacts each), and multiple recording sessions (baseline interictal, spontaneous seizures, cortical stimulation mapping). All of this data must coexist coherently within a single Brainstorm subject folder to enable the spatial analyses that are the scientific objective.

The anatomy decision (individual vs. template) is not optional for SEEG research. SEEG electrode contacts are implanted according to the patient's individual sulcal-gyral anatomy, informed by pre-surgical MRI. Their MNI-space coordinates — used for cross-patient group analyses of epileptic network topology — are computed by transforming native-space contact coordinates (from CT-MRI coregistration) through the subject's individual MRI-to-MNI nonlinear warp. This two-step pipeline (native → individual anatomy → MNI) requires individual anatomy at the protocol level. Using ICBM152 template anatomy for SEEG contact labeling would collapse all patients' contact coordinates onto a single template anatomy, producing anatomically meaningless labels.

### Drug-Resistant Epilepsy Research

Drug-resistant epilepsy (DRE), defined by the ILAE as failure of adequate trials of two tolerated antiseizure drugs [CITATION NEEDED: Kwan et al. (2010). Definition of drug resistant epilepsy. Lancet Neurology.], affects approximately 30% of people with epilepsy. Investigational SEEG connectivity research in DRE — using graph-theoretic metrics such as betweenness centrality, clustering coefficient, and network efficiency computed from coherence or phase-synchrony matrices — aims to identify network topology biomarkers that might predict surgical outcomes or distinguish DRE from drug-responsive epilepsy. None of these biomarkers are currently validated for clinical use.

For such multi-patient cohort studies, the protocol architecture established in Tutorial 1 directly determines whether cross-patient analyses are feasible. A protocol with consistent individual anatomy, per-run channel files, and correctly labeled SEEG contacts supports:
- Normalization of contact coordinates to MNI space for cross-patient comparison
- Construction of patient-level connectivity matrices with anatomically labeled nodes
- Group-level graph-theoretic analysis using Brainstorm's statistics pipeline (Tutorial 26)

A poorly organized protocol — with inconsistent anatomy settings, mislabeled channel files, or mixed naming conventions — undermines the reproducibility and validity of all derived biomarker findings.

### Surgery Outcome Reference (Research Context Only)

The following outcome benchmarks are from published research series. Individual outcomes vary substantially by center, patient selection, syndrome, surgical technique, and follow-up duration. These figures are provided for scientific context only, not as predictions.

- Temporal lobe surgery with unilateral hippocampal sclerosis: approximately 60-70% Engel Class I at 1 year [CITATION NEEDED: Wiebe et al. (2001). A randomized controlled trial of surgery for temporal-lobe epilepsy. New England Journal of Medicine; Engel et al. (2012). JAMA].
- Neocortical focal epilepsy with visible lesion: approximately 50-55% Engel Class I [CITATION NEEDED: Englot et al. (2012). Meta-analysis of focal neocortical surgery outcomes].
- MRI-negative neocortical epilepsy: approximately 30-40% Engel Class I [CITATION NEEDED: topic — MRI-negative surgery outcomes].

### Ethics and Data Governance

SEEG recordings imported into a Brainstorm protocol must be de-identified prior to import per applicable regulations (HIPAA in the United States, GDPR in the European Union). Patient-identifying information may be present in raw file headers (EDF+ patient name and date fields, Nihon Kohden patient info blocks), channel file labels, subject folder names, and Brainstorm processing reports. A complete de-identification pipeline must address all four before data entry. Brainstorm provides no de-identification functionality; external tools (pydicom, dcm2niix with anonymization flags, institution-specific pipelines) must be used before import [CONTENT GAP: No de-identification guidance in Tutorial 1].

Research use of SEEG recordings requires IRB/REB approval and patient informed consent for research use distinct from clinical care. The fact that SEEG was clinically indicated does not automatically authorize research use of the recordings.

---

## Connectivity Analysis Integration

Tutorial 1 establishes the foundational conditions that all subsequent connectivity analysis depends upon:

**Node definition:** Every connectivity analysis produces an N × N matrix where N is the number of channels (nodes). The channel file defines both the identity and spatial location of these nodes. A mislabeled, incomplete, or incorrectly shared channel file produces a connectivity graph with ill-defined nodes. Graph-theoretic metrics (degree, betweenness centrality, clustering coefficient, characteristic path length) derived from such a matrix are scientifically unreliable.

**Hub node concept:** The "hub node" hypothesis in epileptic network research — that certain brain regions with disproportionately high betweenness centrality drive seizure generation or propagation [CITATION NEEDED: topic — hub nodes in epileptic networks; see Wilke et al., 2011, Epilepsia as candidate reference] — depends entirely on having a correct and complete node set. A missing or mislabeled SEEG contact can create artefactual hubs or suppress real ones.

**Reference electrode effects on connectivity:** The common reference electrode choice encoded in the channel file affects zero-lag coherence and PLV estimates for scalp EEG. Shared-reference coupling inflates apparent connectivity between spatially distant electrodes. Phase-Lag Index (PLI) and imaginary coherence (Im(Cxy)) are partially reference-immune because they discard zero-lag interactions, but this immunity holds only under idealized assumptions. The reference configuration chosen here propagates through all subsequent connectivity computations [UNCERTAIN: Brainstorm's connectivity pipeline documentation on reference treatment at the protocol-creation stage has not been fully reviewed].

**Source-space connectivity prerequisite:** Connectivity computed between reconstructed cortical source time series (rather than raw electrode signals) requires an accurate forward model, which requires individual anatomy. The anatomy decision made in Tutorial 1 therefore determines whether source-space connectivity analysis is valid.

**Structural-functional connectivity integration:** Joint analysis of SEEG functional connectivity (coherence between limbic contacts) and white matter structural connectivity (tractography strength between hippocampus and temporal neocortex) requires that both modalities share the same individual anatomy and coordinate space. This integration — central to current epileptic network research — is only possible if the protocol is configured with individual anatomy from the outset [CITATION NEEDED: topic — multimodal functional and structural connectivity in epilepsy].

---

## Learning Path

**To understand this more deeply:**

- Study: MATLAB .mat file structure and how MATLAB reads/writes structured arrays — directly relevant to understanding how Brainstorm stores all neuroimaging data
- Study: FreeSurfer `recon-all` pipeline — what cortical surfaces, parcellations, and BEM shells it produces and how they enter brainstorm_db
- Study: Boundary Element Method (BEM) head modeling — why skull geometry matters for EEG forward models but less so for MEG
- Study: MNI152 coordinate system and its relationship to Talairach space — required for interpreting source localization results
- Study: Signal Space Projection mathematics — how SSP operators are derived and why their computation from the correct data segments matters for epilepsy EEG
- Read: Tadel et al. (2011). Brainstorm: A User-Friendly Application for MEG/EEG Analysis. Computational Intelligence and Neuroscience. [The primary Brainstorm methods paper — describes the overall architecture]
- Read: [CITATION NEEDED: Brainstorm SEEG-specific methods paper — search for Tadel et al. iEEG Brainstorm tutorial]
- Read: Kwan et al. (2010). Definition of drug resistant epilepsy. Lancet Neurology. [For DRE research context]
- Read: Fischl (2012). FreeSurfer. NeuroImage. [For understanding the cortical surface processing that individual anatomy depends on]
- Practice: After completing the tutorial, examine the brainstorm_db folder structure with a file manager to understand the actual directory layout created by protocol and subject creation operations
- Practice: Compare the anat/ folder contents for a subject using ICBM152 template anatomy vs. a subject with individually imported FreeSurfer surfaces — observe the difference in available surface files

---

## Glossary Contributions

New terms introduced by Tutorial 1 for the master glossary:

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Protocol | software | A Brainstorm top-level organizational unit grouping all subjects and analyses for a study; maps to a folder in brainstorm_db and carries two global metadata decisions (anatomy policy and channel file policy) that govern all downstream analyses. | Subject, brainstorm_db, anatomy policy, channel file policy | beginner |
| brainstorm_db | software | The Brainstorm database directory managed exclusively by the application, storing all processed neuroimaging data as MATLAB .mat structures. Separates user data from the program directory and preferences directory. | Protocol, brainstorm3, .brainstorm | beginner |
| brainstorm3 | software | The Brainstorm program directory containing MATLAB scripts, compiled binaries, and template files; contains no user data and can be updated independently of brainstorm_db. | brainstorm_db, .brainstorm | beginner |
| .brainstorm | software | The hidden user preferences directory created at Brainstorm startup, storing configuration settings, installed plugins, MEX binaries, processing reports, and the temporary folder path. | brainstorm_db, temporary folder | beginner |
| ICBM152 | anatomy | The International Consortium for Brain Mapping 152-subject average T1-weighted MRI, registered to MNI152 standard space; used as Brainstorm's default anatomy when individual MRI is unavailable. Introduces approximately 10-20 mm source localization error compared to individual anatomy for EEG. | MNI152, default anatomy, individual anatomy, forward model | intermediate |
| MNI152 | anatomy | The standard neuroimaging coordinate frame centered at the anterior commissure, defined by the MNI152 average template; the de facto standard for reporting neuroimaging source coordinates; distinct from Talairach space. | ICBM152, Talairach, MNI coordinate system | intermediate |
| Channel file | software | A MATLAB .mat structure in Brainstorm storing sensor names, types, 3D positions, head-to-device transformation matrix, and SSP artifact-removal operators; the central spatial reference for source reconstruction and connectivity analysis. | SSP projector, sensor positions, channel file policy, bipolar montage | intermediate |
| SSP projector | algorithm | Signal Space Projection operator stored in the channel file; removes artifact topographies by projecting data into a subspace orthogonal to the artifact's principal component. In epilepsy data, must be computed from seizure-free, spike-sparse segments to avoid inadvertently removing epileptiform activity. | Channel file, ICA, artifact removal, principal component | intermediate |
| Default anatomy | software | The protocol-level setting determining whether subjects use individual T1 MRI (FreeSurfer-derived surfaces) or the ICBM152 template; propagates through all forward model computations and source reconstructions in the protocol. | ICBM152, individual anatomy, FreeSurfer, BEM, forward model | beginner |
| Channel file policy | software | The protocol-level setting determining whether sensor geometry is stored once per acquisition run, once per subject, or globally for all subjects; directly affects validity of source reconstruction and connectivity analysis across sessions. | Channel file, SSP projector, head position, sensor registration | intermediate |
| Temporary folder | software | The staging directory where Brainstorm writes intermediate files during multi-step operations before moving results to brainstorm_db; requires sufficient free space to avoid process crashes; located by default at $HOME/.brainstorm/tmp/ but redirectable via preferences. | brainstorm_db, .brainstorm, epoching, source reconstruction | beginner |
| .bst format | format | Brainstorm's proprietary copy of a raw recording embedded within brainstorm_db, created by the "Copy raw files to database" operation; enables self-contained protocol portability at the cost of doubled disk usage. | brainstorm_db, raw data, protocol portability | intermediate |
| Individual anatomy | anatomy | A subject-specific T1 MRI processed through FreeSurfer recon-all to produce cortical surfaces, BEM shells, and parcellation atlases; required for accurate source reconstruction, SEEG contact localization, and anatomically labeled connectivity analysis. | FreeSurfer, ICBM152, BEM, recon-all, cortical surface | intermediate |
| FreeSurfer recon-all | software | The automated cortical reconstruction pipeline that takes a raw T1 MRI and produces white matter and pial surfaces, inflated surface, cortical thickness maps, and parcellations; runtime 6-12 hours per subject; required to generate individual anatomy for Brainstorm. | Individual anatomy, cortical surface, BEM, Desikan-Killiany, Destrieux | intermediate |
| CT-MRI coregistration | algorithm | Rigid-body (6 degrees of freedom) registration of post-implantation CT to pre-surgical MRI; enables anatomical labeling of SEEG electrode contacts; the resulting transformation matrix is stored in the Brainstorm channel file; requires individual MRI. | Channel file, SEEG, electrode localization, rigid-body registration | advanced |
| Drug-resistant epilepsy (DRE) | clinical | Epilepsy defined by the ILAE 2010 criteria as failure of adequate trials of two tolerated antiseizure drug schedules to achieve sustained seizure freedom; affects approximately 30% of people with epilepsy; the primary clinical population for SEEG-based surgical evaluation research. | SEEG, presurgical evaluation, Engel scale, ILAE outcome scale | beginner |
| Engel Classification | clinical | Surgical outcome scale rating seizure outcomes after epilepsy surgery: Class I = seizure freedom; Class II = worthwhile improvement (>90% reduction); Class III = improvement doubtful (50-90%); Class IV = no worthwhile improvement; used in published surgical outcome research. | ILAE outcome scale, epilepsy surgery, surgical outcome | beginner |
| SEEG (stereoelectroencephalography) | signal | Intracranial EEG recording technique using stereotactically implanted depth electrodes with multiple contacts, enabling 3D sampling of deep and superficial brain structures; standard Phase II investigation for drug-resistant focal epilepsy; contacts are patient-specific and require individual MRI for anatomical labeling. | CT-MRI coregistration, channel file, bipolar montage, interictal spike, ictal activity | intermediate |
| BEM (Boundary Element Method) | algorithm | Head model representing the head as nested conducting shells (brain/inner skull, outer skull, scalp) for EEG forward model computation; requires tessellated surfaces from FreeSurfer or FSL; three-shell BEM is most accurate for EEG; one-shell (inner skull) is standard for MEG; invalid when template anatomy is used. | Forward model, individual anatomy, cortical surface, source reconstruction | advanced |
| Phase-Locking Value (PLV) | connectivity | A measure of phase synchrony between two signals, computed as the magnitude of the mean complex phase difference over time; ranges from 0 (no synchrony) to 1 (perfect phase locking); sensitive to common reference electrode artifacts. | Coherence, PLI, imaginary coherence, channel file, connectivity matrix | intermediate |
| Coherence | connectivity | A frequency-domain measure of linear coupling between two signals, normalized by their individual power spectra; ranges from 0 to 1; interpreted as inter-regional coupling only when electrode positions in the channel file are correct. | Phase-Locking Value, imaginary coherence, PLI, cross-spectral density | intermediate |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 1 — Create a New Protocol](https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol)_
