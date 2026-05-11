---
agent: eeg-seeg-expert
source_tutorial: channelclusters
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 19 — Clusters of Sensors

## Signal Processing Context

Channel clustering is a sensor-level dimensionality reduction strategy. Rather than examining tens or hundreds of individual electrode time series independently, the analyst defines anatomically or functionally motivated groups and reduces each group to a single representative signal. The resulting scalar time series per cluster is far more tractable for visual review, statistical comparison, and scripted pipelines.

For scalp EEG, clustering maps naturally onto the classical geography of the 10-20 system: frontal, central, temporal, parietal, and occipital pools carry distinct functional and pathological signatures. For SEEG depth recordings, clustering is even more consequential: individual bipolar contact pairs are numerous (often 10–15 contacts per electrode shaft, and 8–18 shafts per patient), and grouping contacts within a single anatomical structure — or within a putative epileptogenic zone — allows the investigator to track the ensemble dynamics of that region without drowning in individual-contact noise.

This tutorial introduces the Brainstorm mechanism for doing this at sensor level. Its concepts translate directly to SEEG workflows, even though the tutorial's example data use scalp EEG auditory evoked potentials rather than intracranial recordings.

---

## Step-by-Step Expert Notes

### Step 1: Open the Cluster Tab

**What is actually happening (signal perspective):** This is a pure UI configuration step with no signal processing. No data are altered. The Cluster tab surfaces a panel that already exists in Brainstorm's framework but is hidden by default to reduce interface clutter.

**Common mistakes:** Confusing the Cluster tab with the Scout tab is the most common beginner error. The Scout tab operates in source space — it groups parcels of reconstructed cortical activity after inverse modelling. The Cluster tab operates in sensor space — it groups raw or preprocessed electrode signals before any source reconstruction. In epilepsy workflows this distinction is critical: sensor clusters are appropriate for interictal spike topography analysis, ictal onset channel identification, or ERP comparison without committing to a source model; source-space scouts are appropriate after you have performed a validated source estimation.

**SEEG-specific notes:** SEEG data in Brainstorm are typically imported as a large collection of individual bipolar-referenced contact channels (e.g., A1-A2, A2-A3, ..., H14-H15). The Cluster tab allows you to group all contacts from a single electrode shaft (e.g., all "A" contacts targeting the amygdala) into one cluster, or group contacts from multiple shafts that all sample the same anatomical target (e.g., all contacts within the hippocampus). This is conceptually identical to the way SEEG clinical reviewers mentally "read by shaft."

**Epilepsy connection:** In presurgical SEEG evaluation, the ability to define electrode shaft clusters and compare their mean signals across ictal and interictal conditions directly supports the identification of the seizure onset zone. [EXPERT NOTE: Formal seizure onset zone delineation for clinical purposes must be performed by a qualified epileptologist reviewing full recordings — not based on cluster mean signals alone. RESEARCH AND EDUCATION ONLY.]

**Parameter tradeoffs:** None at this step.

---

### Step 2: Create Clusters

**What is actually happening (signal perspective):** Each cluster definition associates a channel label list with an aggregation function. When the cluster is later evaluated, the function is applied sample-by-sample across the N channels in the cluster:

C(t) = (1/N) * sum_{i=1}^{N} x_i(t)

For the default Mean function this is a spatial average — it attenuates signals that are not coherent across channels within the cluster and preserves signals that are spatially coherent. This is, mathematically, a spatial low-pass filter: focal, single-electrode signals are diluted, while diffuse patterns shared by all cluster members are amplified.

The [NEW SEL] method uses a graphical 2D topography to lasso channels by their projected scalp position. The [NEW IND] method allows direct specification by channel name, index, or type — more reproducible for scripted pipelines.

**Common mistakes:**
- Defining a cluster that is anatomically too broad. If a frontal cluster includes channels over both the left and right prefrontal cortex, a unilateral epileptic discharge will be diluted by the ipsilateral contribution and may fall below visual detection threshold in the cluster mean signal. [EXPERT NOTE: Cluster size must match the spatial scale of the phenomenon you are trying to capture.]
- Forgetting to rename the auto-generated label (e.g., "c1") to a meaningful anatomical or functional name before saving. Unlabeled clusters are a persistent source of confusion in multi-subject pipelines.
- Using a single-channel "cluster" to extract a single-electrode time series. While technically valid, this bypasses the purpose of clustering and is better accomplished with direct channel selection. It is not wrong, but it is unnecessarily verbose.

**SEEG-specific notes:** For SEEG bipolar derivations, the cluster mean across several adjacent contacts along a shaft represents the average activity of the tissue column sampled by the shaft. This is a reasonable approximation of local population activity within a structure when individual contacts show heterogeneous ictal patterns — for example, when seizure onset is focal to one or two contacts but spreads within milliseconds to neighboring contacts. Averaging across the full shaft in such a case will dilute and delay the apparent onset time relative to the earliest-discharging contact. [EXPERT NOTE: For seizure onset zone analysis, inspect individual contact signals before and after cluster averaging to ensure the averaging is not obscuring the onset contact.]

**Epilepsy connection:** In interictal spike analysis for scalp EEG, cluster mean signals from frontal, temporal, or occipital electrode pools are a standard visual screening tool for identifying which region generates the maximum spike amplitude. However, because spikes are transient and spatially focal, the mean signal from a large cluster may underestimate spike amplitude at the maximum contact by a factor of N — where N is the number of non-spiking channels contributing to the average. This effect worsens with larger clusters and more focal spikes.

**Parameter tradeoffs:** The cluster_function default is Mean. Alternative functions (the full list is [UNCERTAIN: not fully specified in the tutorial source]) may include peak, RMS, or median. For epileptic spike analysis, RMS would preserve spike amplitude better than mean across a mixed cluster. For steady-state evoked responses with reliable spatial consistency, mean is appropriate.

---

### Step 3: Display Clusters

**What is actually happening (signal perspective):** The display engine applies the stored cluster function to the currently open data files in memory and renders the resulting scalar time series. No new database objects are created; this is a live view. The two overlay modes reflect two different questions the analyst may ask:

- **Overlay: Cluster** — answers: "How do different spatial regions of the scalp (or brain, for SEEG) respond to the same stimulus or at the same time point?" This is the standard question in ERP topography analysis and in SEEG onset zone comparison.
- **Overlay: Files** — answers: "How does the same spatial region respond differently across conditions?" This is the standard question for condition comparison (e.g., standard vs. deviant auditory stimulus; ictal vs. interictal epoch).

**Common mistakes:** Selecting Overlay: Cluster when comparing conditions produces a confusing single-panel graph with multiple cluster signals that may be on very different amplitude scales. Selecting Overlay: Files when comparing spatial regions produces a panel-per-cluster layout that makes it hard to see relative amplitude differences between regions. The choice of overlay mode must match the scientific question.

**SEEG-specific notes:** In SEEG ictal recordings, Overlay: Files is particularly useful for comparing the same electrode shaft cluster's behavior across multiple recorded seizures — allowing the analyst to judge whether seizure onset topography is reproducible across events. Overlay: Cluster allows simultaneous display of multiple shaft clusters to visualize seizure propagation sequences. [EXPERT NOTE: Seizure onset zone determination for surgical planning requires full clinical SEEG review by a qualified team. RESEARCH AND EDUCATION ONLY.]

**Epilepsy connection:** The visual "eyeballing" of cluster time series is a legitimate preliminary step in seizure analysis but carries significant limitations. Cluster averaging can temporally smear propagation fronts, reduce apparent amplitude of focal discharges, and obscure high-frequency content. Any finding based on cluster display should be verified against individual channel traces.

**Parameter tradeoffs:** No quantitative parameters at this step beyond overlay mode. Display does not alter data.

---

### Step 4: Apply Clusters from Database Explorer

**What is actually happening (signal perspective):** This is an extension of Step 3 to multiple files simultaneously. Brainstorm reads the cluster definitions from the shared channel file and applies the cluster function to each selected data file, then renders all resulting cluster signals in a single graph. The underlying computation is identical to Step 3; only the scope is expanded.

**Common mistakes:** If the channel file has been updated since clusters were last saved (e.g., a bad channel was added or channel positions were re-registered), the cluster membership list stored in the channel file may not match the currently loaded data. Brainstorm may silently compute clusters on a channel layout that is inconsistent with the current analysis state. Always verify channel file version consistency when batch-applying clusters.

**SEEG-specific notes:** In multi-run SEEG recordings (multiple spontaneous seizures or multiple stimulation blocks), this batch display step is extremely useful for rapidly confirming that a particular anatomical cluster shows consistent signal characteristics across runs — for example, that the hippocampal cluster shows epileptiform discharges in all runs where clinical records document seizures. This cross-run consistency check is a standard quality control step in SEEG data review.

**Epilepsy connection:** Cross-run consistency of cluster signals is an important but easily overlooked quality control measure. Inconsistency across runs may reflect: (1) true biological variability in seizure onset patterns, (2) electrode movement artifact between runs (particularly relevant for subdural grids but less so for depth SEEG electrodes which are mechanically fixed), or (3) referencing inconsistencies if a common reference contact became epileptically active during one run.

**Parameter tradeoffs:** None at this step.

---

### Step 5: Extract Cluster Time Series (Process)

**What is actually happening (signal perspective):** Unlike the display steps, this step writes a new database object: a matrix file containing [N_clusters x N_timepoints] values per input file. The cluster function is applied and the result is stored permanently. This is the step that converts cluster analysis from a visualization tool into a data reduction pipeline step.

The resulting matrix files can feed directly into statistical processes (t-tests, ANOVA, non-parametric permutation tests) via the Process pipeline. They can also be exported to MATLAB or Python for custom analysis. The data dimensionality is reduced from [N_channels x N_timepoints] to [N_clusters x N_timepoints] — a reduction that can be several orders of magnitude depending on the original channel count and number of clusters defined.

**Common mistakes:**
- Not using the Concatenate option when a downstream script expects a single file spanning all runs. This is a common pipeline failure mode in multi-run batch analyses.
- Confusing the extracted matrix files with EEG recordings. Matrix files do not carry the full EEG/MEG metadata (channel positions, sensor coils, device information) and cannot be visualized as raw EEG traces in the standard Review Raw viewer.
- Extracting clusters before verifying that the cluster definitions are correct. Once matrix files are generated and used in downstream statistics, errors in cluster membership propagate silently through the entire analysis.

**SEEG-specific notes:** For SEEG data, this extraction step is particularly powerful when combined with SEEG-specific bipolar referencing. If the input data are already bipolar-referenced (the standard for clinical SEEG interpretation), the cluster mean of several bipolar pairs within a single anatomical structure yields an aggregate signal that represents the local field activity of that structure with common-mode noise (cardiac pulsation, distant epileptic activity) already removed by the bipolar referencing step. [EXPERT NOTE: SEEG bipolar referencing removes common-mode signals and localizes the signal to the tissue between adjacent contacts — this is the correct reference scheme for SEEG cluster analysis.]

**Epilepsy connection:** Extracting cluster time series from ictal recordings allows the investigator to reduce a 150+ channel SEEG dataset to, for example, 10 anatomically defined structure-level signals and perform statistical comparisons of ictal onset timing, amplitude, and frequency content between structures. This kind of dimensionality reduction is a prerequisite for network-level seizure onset zone analysis. [RESEARCH AND EDUCATION ONLY — network-based surgical planning is investigational.]

**Parameter tradeoffs:** The Concatenate option trades convenience (single file, simpler downstream scripts) for interpretability (concatenated signals may span multiple epochs with different baseline conditions, making baseline correction ambiguous). For inter-trial variability analysis, separate files per trial are preferable. For population-level statistical tests requiring all observations in one structure, concatenated files are preferable.

---

### Step 6: Import Clusters via Process

**What is actually happening (signal perspective):** Cluster definitions are stored inside the Brainstorm channel file as a metadata structure. This import process copies that metadata structure from a saved cluster file into the channel files of multiple target datasets. No signal processing occurs. The value of this step is entirely in ensuring that exactly the same spatial groupings are applied consistently across subjects or sessions.

**Common mistakes:** Providing a data file from only a subset of the target folders when batch-importing. The process adds clusters to the channel file of each folder containing a provided data file — folders not represented receive no clusters. This can result in partially populated databases where some subjects have cluster definitions and others do not, which is a common source of errors in multi-subject statistical analyses.

**SEEG-specific notes:** Cross-subject cluster standardization is more complex in SEEG than in scalp EEG. Scalp EEG electrode positions follow standardized systems (10-20, 10-10, 64- or 128-channel layouts) and cluster definitions based on anatomical region (e.g., "left temporal electrodes") are directly transferable. In SEEG, electrode implantation is individualized per patient — no two patients have the same electrode configuration. Therefore, SEEG clusters must be defined per patient based on that patient's electrode contacts and the anatomical structures they sample (verified against post-implantation CT/MRI coregistration). [EXPERT NOTE: Direct cross-patient transfer of SEEG cluster definitions is not valid. Each patient's clusters must be defined according to their individual electrode anatomy.]

The cluster import process is most valuable in SEEG for intra-patient reuse: for example, if the same patient has multiple recording sessions (overnight monitoring over several days) with the same electrode implantation, the cluster definitions from the first session can be imported into all subsequent sessions automatically.

**Epilepsy connection:** Standardized electrode groupings across subjects are necessary for group-level statistical inference (e.g., which anatomical structures show earliest ictal onset across a cohort). For scalp EEG this is straightforward; for SEEG it requires the additional step of mapping individual patient contacts to a common anatomical atlas before defining clusters that are meaningfully comparable across patients.

**Parameter tradeoffs:** None at this step.

---

### Step 7: Scripting with db_set_clusters

**What is actually happening (signal perspective):** The db_set_clusters function directly manipulates the Brainstorm database's internal cluster metadata structures without any GUI interaction. The function signature is db_set_clusters(ChannelFile, target, sClusters). The sClusters argument is a MATLAB struct array where each element defines one cluster: its label, its member channel list, and its aggregation function. The target argument accepts either a specific study index, the string 'AllConditions', or 'AllSubjects', allowing cluster propagation across the entire database hierarchy in a single call.

**Common mistakes:**
- Calling `clear` or `clear all` in MATLAB while Brainstorm is running. Brainstorm maintains its database state in MATLAB global variables. Clearing those variables corrupts the internal database handles and forces a restart.
- Hardcoding iStudy indices from an interactive session into a script without verifying that the index still refers to the same study after any database modification. Database indices in Brainstorm are positional and can shift if studies are added or removed.
- Passing an empty sClusters (`[]`) intending to add no clusters, when in fact an empty argument triggers deletion of all existing clusters. This is a destructive operation with no undo in the standard GUI.

**SEEG-specific notes:** In automated SEEG processing pipelines, db_set_clusters enables the construction of a fully scripted workflow: after co-registration and bipolar re-referencing, the script reads the electrode implantation table (which contacts sample which anatomical structures), constructs the sClusters struct array programmatically from that table, and applies it across all study conditions in a single call. This eliminates the manual cluster definition step entirely and ensures that anatomical grouping is driven by the co-registration data rather than by visual selection on a 2D topography.

**Epilepsy connection:** Large-scale SEEG cohort studies (e.g., comparing ictal propagation patterns across 50+ patients) require fully automated, reproducible cluster assignment. The db_set_clusters function, combined with an anatomical atlas co-registration pipeline, is the correct tool for this workflow. [EXPERT NOTE: Validation of automated cluster assignments against manual review by an experienced SEEG analyst is essential before using such data in research publications.]

**Parameter tradeoffs:** The 'AllSubjects' target scope is convenient but dangerous: it applies the same cluster structure to all subjects in the database, which is appropriate only if all subjects share the same channel configuration (possible in scalp EEG with standardized caps, inappropriate for SEEG). The iStudy-indexed target gives precise per-subject control at the cost of more complex scripting.

---

## Key Signal Processing Concepts Introduced

**Spatial averaging (cluster mean):** The arithmetic mean computed across N simultaneously sampled electrode signals at each time point. Spatial averaging attenuates signals that are not spatially coherent across the cluster — including focal epileptic discharges if the discharging contact is a minority of the cluster — and preserves signals that are broadly distributed, such as auditory evoked potentials or propagated ictal activity. The amplitude of a focal signal in the cluster mean is attenuated by a factor of 1/N relative to its value at the maximal contact.

**Sensor-space vs. source-space analysis:** Sensor-space analysis operates on the raw or preprocessed electrode signals without attempting to localize the underlying neural generators. It is appropriate when the electrode is physically close to the generator (SEEG, ECoG) or when source modelling assumptions cannot be met (e.g., missing MRI anatomy, unknown forward model). Source-space analysis (Scouts) reconstructs current density at cortical locations using an inverse model and is the standard for scalp MEG and EEG when source localization is desired. Clusters (sensor) and Scouts (source) are the Brainstorm analogues of these two analysis levels.

**Dimensionality reduction:** The process of reducing a high-dimensional data representation (many channels) to a lower-dimensional one (few clusters) that preserves the structure of interest. In EEG/SEEG, dimensionality reduction is necessary for statistical tractability — running pairwise comparisons across all 150 SEEG contacts simultaneously inflates Type I error severely. Reducing to 10–15 anatomically defined clusters allows hypothesis-driven statistical testing at a manageable number of comparisons.

**SEEG bipolar reference:** A derivation in which the signal recorded at contact N is subtracted from the signal at adjacent contact N+1 on the same electrode shaft, producing a difference signal that reflects local activity in the tissue between the two contacts. Bipolar referencing removes common-mode signals (including distant epileptic activity, cardiac artifact, and powerline noise) and is the clinical standard for SEEG interpretation. When SEEG clusters are defined on bipolar-referenced data, the cluster mean represents the aggregate local field activity of a tissue column rather than volume-conducted activity from distant sources. [EXPERT NOTE: Clusters defined on monopolar-referenced SEEG data include contributions from all active brain regions, not just the local tissue — interpret with caution.]

**Cluster portability and cross-subject standardization:** The property of a cluster definition that allows it to be applied identically across multiple datasets. For scalp EEG with standardized electrode layouts, cluster portability is high: the same channel names correspond to the same scalp locations across subjects. For SEEG with individualized implantation, cluster portability requires an intermediate anatomical mapping step (contact-to-atlas coregistration) before cluster definitions can be meaningfully compared across subjects.

---

## Pitfalls Specific to Epilepsy Datasets

- **Focal spike dilution by large clusters.** An interictal spike maximal at one or two contacts will be severely attenuated in the cluster mean if the cluster includes many non-spiking contacts. Use small, anatomically precise clusters for spike analysis. Visually verify individual contact traces against the cluster mean.

- **Ictal onset masking by cluster averaging.** The first contact to show ictal activity in a seizure onset zone may be active for tens to hundreds of milliseconds before propagation reaches neighboring contacts. Averaging across a cluster including both early-onset and late-onset contacts will temporally smear the apparent onset and make the onset appear later than it truly is at the most susceptible contact.

- **Reference contamination in SEEG clusters.** If a common reference electrode becomes epileptically active (not uncommon in SEEG patients with widespread ictal networks), all monopolar-referenced SEEG channels will show artifact from that reference. Clustering monopolar-referenced data in this condition produces a cluster mean that reflects reference artifact, not local biology. Always use bipolar derivations for SEEG cluster analysis.

- **ICA component overlap with epileptic discharges (upstream issue).** If the data passed to the clustering step have been preprocessed with ICA, there is a risk that an ICA component was incorrectly identified as artifactual and removed, when in fact it represented a spatially coherent epileptic discharge pattern. A cluster mean computed on such cleaned data will be missing that discharge pattern entirely. Verify ICA component rejection decisions before extracting cluster signals from preprocessed epilepsy data. [RESEARCH AND EDUCATION ONLY.]

- **Cluster definition not matching post-implantation anatomy (SEEG).** Cluster membership defined by graphically selecting contacts on a 2D topography display (the [NEW SEL] method) may not correspond to correct anatomical groupings if the 2D layout does not accurately reflect co-registered contact positions. Always verify cluster anatomy against post-implantation CT/MRI coregistration before interpreting cluster signals.

- **Cross-subject SEEG cluster incomparability.** Applying the same cluster label to different anatomical structures in different patients (because different contacts were implanted in each patient) produces cluster signals that cannot be meaningfully compared at group level. Document exactly which contacts are included in each patient's clusters and which anatomical structures they sample.

- **Baseline contamination in ictal cluster extraction.** When extracting cluster time series from ictal epochs, the pre-ictal period used as a baseline may already contain interictal discharges. If those discharges are spatially coherent with the ictal cluster, the baseline will be artifactually elevated, compressing the apparent ictal amplitude relative to baseline. Use only verified spike-free intervals as baselines for ictal cluster comparisons. [RESEARCH AND EDUCATION ONLY.]

---

## Expert Notes on Brainstorm Implementation

**Cluster storage in the channel file:** Brainstorm embeds cluster definitions as a sub-structure within the channel file (.mat), not as a separate database entity. This means clusters travel with the channel file and are automatically available to any study that uses that channel file. In multi-subject studies, this is convenient when all subjects share a common channel file (scalp EEG with standardized cap). In SEEG studies where each subject has a unique channel file, clusters must be defined and stored separately per patient.

**The [NEW SEL] graphical selection tool:** This tool selects channels based on their projected 2D scalp position in the current display. For SEEG data displayed in a 2D layout derived from 3D co-registered positions, this selection may group contacts from anatomically distant structures if their 2D projections happen to be adjacent. This is a known limitation of 2D-based selection for intracranial data. The [NEW IND] method, which selects by explicit channel name, is safer and more reproducible for SEEG cluster definition.

**Matrix file format and downstream analysis:** The extracted cluster time series matrix files (.mat) integrate directly with Brainstorm's Process2 pipeline for two-condition comparisons, the Statistics process for significance testing, and the Time-Frequency process for spectral analysis of cluster signals. This makes the cluster extraction step a natural gateway to frequency-domain analysis of region-level SEEG activity — for example, computing the time-frequency representation of the hippocampal cluster signal during seizure onset.

**db_set_clusters and database index safety:** The iStudy index used in db_set_clusters is Brainstorm's internal positional index into the global study array. These indices are assigned at database creation and can shift if studies are added or removed. A safe pattern for scripted SEEG pipelines is to retrieve iStudy values dynamically using bst_get('StudyWithCondition', ...) rather than hardcoding them, ensuring the correct channel file is always targeted regardless of database modification history.

**Cluster function options:** The tutorial specifies Mean as the default and notes that other functions are accessible via Edit > Set cluster function. The full list is [UNCERTAIN: not specified in the source tutorial]. From EEG signal processing principles, useful alternatives would include: RMS (root mean square — appropriate for power-sensitive measures), median (robust to outlier contacts), and maximum absolute value (appropriate for spike amplitude analysis). Users should verify available options in their installed Brainstorm version. [VERSION - VERIFY CURRENT RELEASE]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require qualified medical professionals.
Channel cluster analysis described here is a research tool and does not constitute clinical SEEG interpretation or seizure onset zone delineation.
