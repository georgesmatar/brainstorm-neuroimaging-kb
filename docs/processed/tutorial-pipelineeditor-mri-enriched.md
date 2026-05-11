---
agent: mri-dti-expert
source_tutorial: pipelineeditor
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# MRI/DTI Expert Enrichment: Tutorial 9 — Select Files and Run Processes (Pipeline Editor)

---

## Structural Neuroimaging Context

Tutorial 9 introduces Brainstorm's pipeline automation framework. At face value it is a GUI workflow tutorial. From a structural neuroimaging standpoint, however, it is the conceptual foundation for everything that makes multi-subject MRI and diffusion MRI research tractable.

Structural neuroimaging pipelines for epilepsy typically involve several discrete software environments: FreeSurfer for cortical reconstruction, FSL or ANTs for registration and segmentation, MRtrix3 for tractography, and Brainstorm for the integration of anatomical surfaces with electrophysiological recordings. None of these tools "talk to each other" natively. The pipeline editor is the Brainstorm-side orchestration layer that allows the researcher to codify the order in which Brainstorm consumes and transforms the outputs of those upstream tools. Understanding how Brainstorm handles batch file selection, ordered process execution, report auditing, and script generation is therefore directly relevant to designing reproducible MRI preprocessing protocols that terminate inside Brainstorm.

The concepts introduced here — sequential process ordering, pipeline saving, script generation, report auditing, and file tagging — map directly onto the quality-control requirements of any publishable neuroimaging study involving anatomical coregistration, head model computation, or source localization.

---

## Step-by-Step Expert Notes

### Step 1: Selecting Files to Process

**Neuroimaging perspective:** In a structural MRI workflow, the "files" being assembled are most commonly the Brainstorm-imported FreeSurfer anatomy folders, T1-derived surfaces, or post-CT-coregistration channel files. When running batch anatomy imports across a cohort — for example, importing FreeSurfer `subjects/` directories for 30 epilepsy patients — the ability to drag the entire subject folder into Process1 and confirm the file count is a critical sanity check before any batch MRI operation begins. A missing subject or an extra duplicate import will propagate silently to every downstream source localization result if not caught here.

**Common mistakes:** Assuming all subjects were successfully imported by looking only at the file count. The count reflects what Brainstorm found in its database, not what FreeSurfer successfully reconstructed. If a FreeSurfer `recon-all` run failed for one subject (for example due to skull stripping failure in the temporal lobe), that subject's anatomy directory may still be importable but will contain incomplete surfaces. The pipeline will accept the file without error, and the structural error will only manifest later during head model computation.

**CT/MRI-specific considerations:** For SEEG electrode localization workflows, the "files" at this stage would include post-implantation CT channel files after CT-MRI coregistration. Batch selection of these files for pipeline processing should be confirmed against an explicit subject manifest. [UNCERTAIN: whether Brainstorm's Process1 file count distinguishes between CT-coregistered and non-coregistered channel files at the selection stage]

**Epilepsy structural imaging connection:** Batch file selection is the entry point for cohort-level analyses in epilepsy research — for example, computing head models for 20 patients with drug-resistant focal epilepsy across different seizure onset zones. The correctness of this step determines the validity of every group-level connectivity or source localization result.

---

### Step 2: Filter by Name

**Neuroimaging perspective:** In a multi-modal MRI protocol, the Brainstorm database will commonly contain anatomy files derived from different MRI sequences (T1w, T2w, FLAIR) or different processing stages (raw import, bias-corrected, skull-stripped). Name-based filtering is how the researcher isolates only the appropriate file subset for a given pipeline stage. For example, when batch-computing BEM head models, only the files associated with the FreeSurfer-derived inner skull surface should be selected; filtering by a naming convention such as `_T1_` versus `_T2_` or `_fs_` versus `_ants_` is the practical mechanism.

**Common mistakes:** Not establishing a consistent file naming convention before importing anatomy. FreeSurfer subjects must be imported with a systematic identifier (subject ID, session date, hemisphere) that is searchable by filter. Ad hoc naming at import time makes batch filtering unreliable. This is especially problematic in multi-center epilepsy studies where different sites use different ID conventions.

[EXPERT NOTE: Establishing a naming convention aligned with BIDS (Brain Imaging Data Structure) before importing anatomy into Brainstorm substantially reduces filtering errors in batch pipelines. BIDS uses the form `sub-<label>_ses-<label>_T1w` which translates cleanly to Brainstorm's name-based filter. BIDS compliance is not required by Brainstorm but simplifies cohort management significantly.]

**CT/MRI-specific considerations:** For coregistration workflows, filtering by `_ct_` or `_postimplant_` conventions allows the researcher to cleanly separate pre-surgical MRI anatomy files from post-implantation CT channel files in the same protocol.

**Epilepsy structural imaging connection:** In MRI-negative epilepsy cohorts, where the absence of a visible lesion means that subject identifiers carry extra clinical significance, rigorous name-based filtering prevents the accidental mixing of subjects from different surgical outcome groups in a single pipeline run.

---

### Step 3: Selecting and Ordering Processes

**Neuroimaging perspective:** Process ordering is not merely a GUI concern — it reflects the causal dependency structure of MRI preprocessing. In Brainstorm's anatomy-to-source-localization chain, the correct order is: (1) import FreeSurfer anatomy, (2) define and refine electrode positions, (3) compute head model, (4) compute noise covariance, (5) run source estimation. Inverting steps 2 and 3, for instance, will produce a head model based on default electrode positions rather than subject-specific ones, introducing systematic lead-field error that cannot be corrected retroactively without rerunning the head model.

[EXPERT NOTE: The dependency between electrode refinement and head model computation is a common source of silent error in new users' pipelines. FreeSurfer surface tessellation and BEM mesh generation are computationally expensive; if a user runs the head model on default electrode positions and does not notice the error until the source localization stage, the entire head model computation must be repeated for all subjects.]

**Common mistakes:** Adding a BEM head model computation process before ensuring that the anatomy import and surface decimation steps have completed for all subjects. Brainstorm will not automatically verify that a complete FreeSurfer output exists before attempting to build a BEM mesh; if the `surf/lh.white` or `surf/rh.pial` files are absent or corrupted, the head model step will fail with an opaque error.

**CT/MRI-specific considerations:** For SEEG localization pipelines, the process order must place CT-MRI coregistration before any step that reads electrode coordinates from the channel file, because coregistration is what maps the CT-identified contact positions into MRI space. Running source estimation before coregistration is confirmed will use unregistered electrode positions.

**Epilepsy structural imaging connection:** Reproducible process ordering is a prerequisite for methodological validity in surgical outcome studies. If the preprocessing chain differs between pre-surgical and post-surgical datasets even by a single step reordering, group comparisons become invalid. Pipeline saving (Step 4) is the mechanism that enforces this invariance.

---

### Step 4: Saving and Loading Pipelines

**Neuroimaging perspective:** In structural neuroimaging, a saved pipeline `.mat` file is the Brainstorm-equivalent of a processing manifest. It encodes not just what was done but in what order and with what parameters. For MRI preprocessing, this is the closest Brainstorm comes to the provenance tracking that tools like Nipype [UNCERTAIN: whether Nipype provenance tracking is directly interoperable with Brainstorm pipeline files] implement through workflow graphs.

The practical value for structural imaging: if a researcher runs BEM head model computation with a specific number of BEM layers (e.g., three-shell: scalp, skull, inner skull) and specific mesh resolution settings, saving this pipeline ensures that the identical settings are applied when the same pipeline is rerun for newly acquired subjects or when a reviewer asks for replication.

[EXPERT NOTE: Three-shell BEM models (scalp + skull + inner skull) are recommended for EEG source localization because the skull compartment, with its low conductivity (~0.01 S/m), is the primary distortion of the electric field between cortex and scalp electrodes. One-shell BEM (inner skull only) is sufficient for MEG because the magnetic field is minimally affected by tissue conductivity boundaries. In a Brainstorm pipeline that processes both EEG and MEG subjects, the BEM model selection must be explicitly encoded in the saved pipeline, not left to per-subject manual choice. If you are building a pipeline for a mixed EEG/MEG epilepsy cohort, save separate pipeline files for each modality.]

**Common mistakes:** The tutorial explicitly flags this: generating a Matlab script before saving the pipeline causes the pipeline state to be lost and unrecoverable in the GUI. For MRI pipelines that took significant configuration effort (custom BEM parameters, specific cortical parcellation choices, resolution settings), this loss is costly. Always save the `.mat` pipeline file first.

**Epilepsy structural imaging connection:** Multi-center epilepsy studies require harmonized preprocessing. Sharing the saved `.mat` pipeline file across sites is a lightweight mechanism for enforcing identical BEM computation, anatomy parcellation, and source model parameters. This is directly relevant to pooled surgical outcome analyses where head model inconsistency between sites would inflate group variance.

---

### Step 5: Automatic Script Generation

**Neuroimaging perspective:** Script generation is where Brainstorm's pipeline framework intersects with high-performance computing (HPC) environments. FreeSurfer `recon-all` for a single subject takes approximately 6-10 hours on a single CPU core [UNCERTAIN: exact duration depends on CPU speed, MRI resolution, and FreeSurfer version — this is an approximation]. For a 30-subject cohort, processing must run on a cluster or in parallel. The typical HPC workflow is: run FreeSurfer in parallel on the cluster, then import all outputs into Brainstorm in a batch Matlab script. The auto-generated `.m` script from the pipeline editor becomes the batch import and processing script that runs without any GUI interaction.

[EXPERT NOTE: The generated Brainstorm `.m` script can be edited after generation to wrap FreeSurfer import calls in a loop over a subject list. A common pattern is to call `bst_process('CallProcess', 'process_import_anatomy', [], [], 'subjectname', subj_id, 'mrifile', mri_path, 'nvertices', 15000)` for each subject in a cell array of subject IDs. This pattern is dataset-dependent and the exact process name and parameter syntax must be verified against the installed Brainstorm version. [VERSION - VERIFY CURRENT RELEASE]]

**Common mistakes:** Assuming the generated script is self-contained with respect to external MRI data paths. The script embeds file paths as they existed at generation time. If the FreeSurfer output directory is moved, renamed, or if the study is transferred to another machine, all path references in the script become invalid. For reproducibility, MRI data paths should follow a consistent directory structure (e.g., BIDS-compliant) before script generation.

**CT/MRI-specific considerations:** For SEEG batch localization, the auto-generated script can encode the CT-MRI coregistration step for all subjects. However, coregistration quality must be verified per-subject visually before downstream electrode position computations proceed. Script generation does not substitute for per-subject coregistration quality control. [EXPERT NOTE: Automated coregistration verification (e.g., mutual information metric threshold) can be added as a check within the generated script, but this is beyond Brainstorm's built-in capabilities and would require custom Matlab code.]

**Epilepsy structural imaging connection:** Automated scripting is essential for reproducible cohort-level epilepsy studies. The ability to re-run the entire pipeline from raw FreeSurfer output to source localization without any GUI interaction is what enables reviewers to verify results and what allows the analysis to be extended to new subjects without retracing manual steps.

---

### Step 6: Report Viewer

**Neuroimaging perspective:** For MRI-heavy pipelines, the report viewer is where geometry errors, missing surface files, and BEM construction failures will appear. Brainstorm's BEM construction relies on correctly closed and non-self-intersecting mesh surfaces derived from FreeSurfer; surface topology errors (which occur in approximately 5-15% of FreeSurfer reconstructions [UNCERTAIN: exact prevalence — this is an approximation based on clinical FreeSurfer experience; actual rate depends on MRI quality and FreeSurfer version]) will produce errors at the head model computation stage that appear in the report.

Specific warning types relevant to structural imaging:
- Mesh intersection warnings (inner skull surface piercing brain surface) — indicate FreeSurfer topology error requiring `recon-all` repair
- Missing anatomy file warnings — indicate incomplete FreeSurfer import
- [CONTENT GAP: full taxonomy of Brainstorm report warning categories for anatomy and head model processes is not documented in the tutorial source]

**Common mistakes:** Skipping report review after anatomy import on the assumption that the import completed without crash. Silent partial imports (where some surfaces imported but others did not) will only manifest as head model failures many pipeline steps later. Reviewing the report immediately after each anatomy import batch catches these errors at the point where they are easiest to fix.

[EXPERT NOTE: Brainstorm's report HTML files are saved to `$HOME/.brainstorm/reports/` with timestamps. For a 30-subject cohort, a practical quality-control step is to grep the report directory for "error" or "warning" strings across all report files after a batch anatomy import, before proceeding to head model computation. This is not built into Brainstorm's GUI but can be done in the shell.]

**CT/MRI-specific considerations:** After batch CT-MRI coregistration, the report should be reviewed for coregistration convergence failures. A coregistration that technically completed without crashing may still have converged to a local minimum with poor anatomical alignment. Report-level review does not substitute for visual inspection of the coregistration overlay, but it is the first filter.

**Epilepsy structural imaging connection:** In surgical outcome studies, report auditing is part of the quality assurance chain required for publication. Reviewers may request evidence that all subjects were processed identically and that no silent errors affected any subject's data. The report file archive constitutes this evidence.

---

### Step 7: Advanced Database Search

**Neuroimaging perspective:** In large multi-modal epilepsy databases, the Brainstorm protocol may contain anatomy files from multiple MRI sequences (T1w, T2w, FLAIR), multiple timepoints (pre-surgical, post-surgical), and multiple processing stages (raw, FreeSurfer-imported, BEM-computed). Advanced search becomes the only practical way to isolate, for example, "all subjects with a completed three-shell BEM and a post-implantation CT coregistration" for a specific analysis pipeline.

[EXPERT NOTE: A practical naming convention for structural MRI files in Brainstorm: encode the MRI modality, processing stage, and date in the subject comment field at import time. For example, `sub01_T1w_fs7.3_20241015` encodes subject ID, sequence, FreeSurfer version, and processing date. This makes advanced search queries straightforward and reduces the risk of mixing different processing versions in the same analysis. FreeSurfer version should always be recorded because surface tessellation and parcellation outputs differ between major versions (e.g., FreeSurfer 6.x vs. 7.x). [VERSION - VERIFY CURRENT RELEASE]]

**Common mistakes:** Using overly broad search terms that match anatomy files from different processing stages, leading to head models being computed on unchecked or intermediate surfaces. In structural neuroimaging, the distinction between a raw FreeSurfer import and a manually corrected import is not reflected in any automatic tag — it must be encoded in the file name or comment at the time the correction is made.

**Epilepsy structural imaging connection:** Boolean search capability enables systematic retrieval of subject subsets for specific analyses — for example, retrieving only subjects from a specific seizure onset zone classification for a targeted tractography analysis.

---

### Step 8: Controlling Output File Names with Tags

**Neuroimaging perspective:** In MRI preprocessing, the same anatomical data may need to be processed with different parameters to test sensitivity — for example, BEM models computed with different mesh resolutions (5000, 10000, 15000 vertices), or source estimates computed with different regularization parameters. Without tags, successive pipeline runs overwrite output files or produce identically named files that cannot be distinguished. Tags are the lightweight provenance mechanism that encodes parameter variation in file names.

[EXPERT NOTE: For BEM head model resolution comparisons in epilepsy source localization, a recommended tagging scheme is `_bem5k_`, `_bem10k_`, `_bem15k_` for inner skull mesh vertex counts. The effect of BEM mesh resolution on dipole localization accuracy is dataset-dependent; higher resolution improves accuracy near gyral crowns but increases computation time quadratically. [CITATION NEEDED: systematic comparison of BEM resolution effects on EEG source localization accuracy] No universal optimal resolution value exists — always note dataset-dependence.]

**Common mistakes:** Not tagging anatomy files that were processed with different FreeSurfer parcellation atlases. Brainstorm can import FreeSurfer parcellations using either the Desikan-Killiany atlas (68 cortical regions) or the Destrieux atlas (148 cortical regions). Running source localization scouts on files from mixed atlases without tags will produce incomparable region-of-interest timeseries that cannot be pooled in group analysis.

**CT/MRI-specific considerations:** For CT-MRI coregistration quality assessment, tagging coregistration outputs by the method used (manual, automated rigid-body, etc.) allows retroactive comparison of localization accuracy between methods. [UNCERTAIN: whether Brainstorm's coregistration process outputs carry sufficient metadata to distinguish methods without explicit tagging]

**Epilepsy structural imaging connection:** In epilepsy research comparing ipsilateral versus contralateral hemisphere connectivity, tag-based file organization is essential for cleanly separating analyses by hemisphere, condition, or electrode configuration without relying on manual file tracking.

---

## Key Structural Imaging Concepts Introduced

**Pipeline reproducibility** — The property of a processing chain that, given the same input data and saved pipeline configuration, produces bit-identical outputs on any machine running the same software versions. In structural neuroimaging, full pipeline reproducibility additionally requires fixed FreeSurfer version, fixed atlas choice, and fixed BEM mesh parameters. [EXPERT NOTE: True bit-identical reproducibility across platforms is difficult to achieve in FreeSurfer due to floating-point differences across operating systems. Within-platform reproducibility is achievable and is the minimum standard for publishable research.]

**Batch anatomy import** — The process of importing multiple subjects' FreeSurfer output directories into Brainstorm in a single automated pipeline run, as opposed to manual subject-by-subject import. Requires a consistent FreeSurfer `subjects/` directory structure and a systematic subject naming convention.

**BEM mesh resolution** — The number of vertices used to tessellate each shell surface in a boundary element head model. Higher resolution (more vertices) improves geometric accuracy of the electric field forward model, particularly near highly curved cortical regions, at the cost of increased computation time. No universally optimal resolution exists; typical values range from 1922 to 15000 vertices per surface. [APPROX] [EXPERT NOTE: Resolution should be chosen based on electrode density, region of interest proximity to electrodes, and available computation time.]

**FreeSurfer `recon-all` output directory** — The subject-specific directory produced by a complete FreeSurfer cortical reconstruction, containing subdirectories `mri/`, `surf/`, `label/`, and `stats/`. Brainstorm's anatomy import reads primarily from `surf/` (for surface meshes) and `label/` (for parcellation annotations). Import will fail silently or partially if these subdirectories are incomplete due to a failed or interrupted `recon-all` run.

**CT-MRI rigid-body coregistration** — The registration of a post-implantation CT scan to a pre-surgical MRI using a six-degree-of-freedom transformation (three translations, three rotations). Rigid-body registration is appropriate here because the skull is rigid relative to the brain after implantation, making non-linear registration unnecessary and inappropriate. The goal is to map CT-visible electrode contact positions into the MRI anatomical coordinate system for region labeling. [EXPERT NOTE: Coregistration accuracy should always be verified visually by overlaying the registered CT on the MRI and confirming that bony landmarks (orbital ridges, mastoid processes, skull base) are aligned. Automated registration metrics (mutual information) can fail to detect local misregistration that would displace electrode contacts by several millimeters, sufficient to cause incorrect anatomical labeling.]

**Desikan-Killiany atlas** — A cortical parcellation scheme that divides each hemisphere into 34 gyral regions (68 total) based on gyral anatomy. Produced by FreeSurfer's parcellation step. Commonly used for region-of-interest-based source localization in Brainstorm because of its anatomical interpretability and widespread use in the epilepsy literature.

**Destrieux atlas** — A finer-grained cortical parcellation (74 regions per hemisphere, 148 total) that includes sulcal and gyral labels. Produced by FreeSurfer alongside the Desikan-Killiany atlas. Preferred when finer anatomical specificity is required, for example in SEEG coverage analyses. [UNCERTAIN: whether Brainstorm's scout system handles both atlases with equal fidelity for source localization — verify in current release]

**Process plugin architecture** — Brainstorm's design in which each process function is an independent Matlab `.m` file located in `brainstorm3/toolbox/process/functions/`. Custom MRI-related process functions (e.g., a custom BEM construction step or a custom anatomy quality metric) can be placed in this directory and will be automatically detected by Brainstorm at startup. This enables integration of custom structural neuroimaging preprocessing steps directly into the pipeline editor framework.

---

## MRI Pitfalls for Epilepsy Datasets

**Silent FreeSurfer reconstruction failures.** FreeSurfer `recon-all` can produce a plausible-looking output directory even after a partial failure. The most common failure mode in epilepsy datasets is skull stripping error near the temporal poles, where the skull is thin and the dura enhances on T1w imaging. A hemisphere with an incomplete white matter surface tessellation will import into Brainstorm without a crash but will produce a defective BEM inner skull surface, leading to invalid lead-field computation. The pipeline editor will not automatically detect this. Mitigation: always visually inspect reconstructed surfaces for all subjects before batch head model computation. [EXPERT NOTE: Running `mri_segstats --subject <id>` to check volume statistics, or using FreeSurfer's `tkmedit` to overlay surfaces on the T1 volume, are practical QC steps before Brainstorm import.]

**MRI-negative epilepsy and atlas labeling.** In MRI-negative focal epilepsy, electrode contacts may be placed in regions that appear structurally normal. Atlas-based labeling of these contacts using the Desikan-Killiany or Destrieux parcellations provides an anatomical name, but the atlas boundaries are probabilistic and may not accurately reflect individual sulcal anatomy. For MRI-negative cases, a comment should be recorded in the channel file indicating that the anatomical label is atlas-derived and may not correspond to the actual seizure onset zone. This distinction matters for any group-level connectivity analysis that pools subjects by seizure onset zone.

**Coregistration drift across sessions.** For patients with repeat SEEG implantations or post-surgical follow-up imaging, CT-MRI coregistration must be performed independently for each session. Re-using a coregistration from a prior session will introduce systematic electrode position error proportional to any brain shift between sessions. [EXPERT NOTE: Brain shift after SEEG implantation is typically small (1-3 mm) [UNCERTAIN: quantitative estimates of SEEG-related brain shift are based on limited literature — verify with current publications [CITATION NEEDED]] but can exceed the spatial precision required for accurate region labeling, particularly for contacts near sulcal walls.]

**Mixed FreeSurfer versions in cohort analysis.** If different subjects in a cohort were processed with different FreeSurfer versions (e.g., version 6.0 and version 7.4), their cortical parcellations may differ in surface tessellation detail and atlas label boundaries. Pooling these subjects in a pipeline that uses scout-based source localization without noting the version difference is a methodological error. Always record the FreeSurfer version used for each subject and include it in the pipeline tag or subject comment. [VERSION - VERIFY CURRENT RELEASE]

**BEM head model sensitivity to skull segmentation quality.** The three-shell BEM model requires an accurate segmentation of the skull compartment. FreeSurfer's skull surface (`outer_skull.surf`, `inner_skull.surf`) is derived from the T1w image, which provides poor skull-brain contrast. In subjects with thin skulls, post-surgical cranioplasty, or burr holes (common in SEEG implantation), the skull surface segmentation may be incorrect, leading to errors in the modeled conductivity boundary. [EXPERT NOTE: Some workflows substitute FSL BET's skull segmentation or use CT-derived skull surfaces for improved accuracy in these cases. [UNCERTAIN: whether Brainstorm supports direct import of CT-derived skull surfaces for BEM construction — verify in current release] The skull conductivity assumption in standard BEM (typically 0.01 S/m) may also be inaccurate in subjects with previous craniotomy.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
MRI interpretation requires qualified neuroradiologists and neurosurgeons.
CT and MRI data used for SEEG electrode localization in surgical planning must be reviewed
and validated by qualified clinical specialists. No output of this enrichment constitutes
clinical guidance.
