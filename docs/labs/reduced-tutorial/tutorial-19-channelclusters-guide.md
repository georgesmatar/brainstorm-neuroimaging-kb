# Tutorial 19: Clusters of Sensors — Practical Guide

> **Difficulty level:** Beginner / Intermediate
> **Estimated time:** 45–60 minutes
> **Prerequisites:** Tutorial 1 (CreateProtocol), Tutorial 4 (ChannelFile), Tutorial 5 (ReviewRaw), Tutorial 17 (ExploreRecordings), Tutorial 18 (Colormaps); a loaded dataset with averaged responses for two conditions (standard and deviant)
> **Source:** [Brainstorm Tutorial 19 — Channel Clusters](https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters)
> **Medical note:** This guide is for research and education only. Not medical advice.

---

## What You Will Accomplish

By the end of this tutorial you will have created named groups of EEG or MEG channels — called clusters — that aggregate multiple sensor signals into single representative time series. You will know how to display these grouped signals side-by-side across conditions, how to save the extracted signals as database files for statistical analysis, and how to reuse the same cluster definitions across multiple files and subjects. Optionally, you will have a working understanding of how to manage clusters programmatically using MATLAB scripting.

## Why This Matters

Neuroimaging datasets routinely contain 64, 128, 256, or in the case of intracranial SEEG recordings up to 200 or more individual electrode channels. No analyst reviews all of those signals independently for every question they want to ask. Channel clustering is the principled solution: you define anatomically or functionally motivated groups — for example, all left temporal electrodes, or all contacts implanted in the hippocampus — and you reduce each group to one summary signal. That signal is more tractable for visualization, more stable for statistical comparison, and directly compatible with downstream connectivity and time-frequency analyses. In epilepsy research, the same organizational principle that a clinical neurophysiologist applies when reading a longitudinal bipolar montage is formalized here in a computational tool.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 1: CreateProtocol — a Brainstorm protocol must exist
- [ ] Tutorial 4: ChannelFile — channel positions must be defined for your dataset
- [ ] Tutorial 5: ReviewRaw — raw recordings must be imported and visible
- [ ] Tutorial 17: ExploreRecordings — you can navigate and open data files
- [ ] Tutorial 18: Colormaps — you are comfortable reading topography displays
- [ ] A dataset containing averaged responses for at least two conditions must be loaded

**Key Terms** _(defined here so you do not need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Cluster | A named group of one or more EEG/MEG channels whose signals are aggregated — for example, averaged — into a single time series for analysis. |
| Cluster function | The mathematical operation applied to combine multiple channel signals within a cluster into one signal. The default is the arithmetic mean (average). |
| Cluster tab | A Brainstorm interface panel — not shown by default — used to create, name, edit, and display channel clusters. |
| Scout tab | A separate Brainstorm panel for grouping regions in source space (after source reconstruction). The Scout tab is the source-space analogue of the Cluster tab, but they operate at completely different analysis levels. |
| Overlay: Cluster | A display mode that shows time series from multiple clusters together on one graph — useful for comparing different scalp regions at the same time. |
| Overlay: Files | A display mode that shows one graph per cluster, with each graph overlaying signals from multiple files or conditions — useful for comparing how the same region responds under different conditions. |
| Matrix file | A Brainstorm database file that stores extracted time series data (such as cluster signals). Matrix files are not formatted as EEG/MEG recordings and cannot be opened in the standard raw data viewer. |
| db_set_clusters | A MATLAB function that programmatically adds, copies, or removes cluster definitions from Brainstorm channel files, enabling fully automated batch workflows. |

---

## Step-by-Step Instructions

### Step 1: Open the Cluster Tab

**What you are doing:** Adding the Cluster panel to your Brainstorm interface so you can create and manage sensor clusters.

**Why:** The Cluster tab is hidden by default to reduce interface clutter. It must be explicitly added before any cluster-based analysis can begin. Without it, you have no access to the cluster creation tools.

**Instructions:**
1. Locate the **Scout tab** in the Brainstorm interface panel. It is visible by default.
2. Click the **[+] button** immediately to the right of the Scout tab label.
3. From the dropdown menu, select **Add: Cluster**.
4. A new tab labeled **Cluster** will appear in the panel.

   - _In Brainstorm:_ `[+] button next to Scout tab > Add: Cluster`

**What you should see:** A new tab labeled "Cluster" appears in the same panel as the Scout tab. The Cluster tab contains a toolbar with buttons including [NEW SEL], [NEW IND], and [Display cluster], an empty list area where cluster entries will appear, and display option controls.

> **Common mistake:** Confusing the Cluster tab with the Scout tab is the most frequent beginner error at this step. Both tabs appear in the same panel area and sound similar. The critical difference is the analysis level: the Cluster tab operates in **sensor space** — it groups raw or preprocessed electrode signals directly. The Scout tab operates in **source space** — it groups reconstructed cortical activity after inverse modelling has been performed. If you are working with sensor-level data (as in this tutorial) and have not yet done source estimation, you want the Cluster tab. Using Scouts prematurely — before source reconstruction — will not produce meaningful results.

> ✓ **Verify your work:** The Cluster tab is now visible alongside the Scout tab. Clicking on it shows an empty cluster list and the toolbar buttons [NEW SEL] and [NEW IND] are present and clickable.

---

### Step 2: Create Clusters

**What you are doing:** Grouping channels into named clusters using either graphical selection on a 2D topography map or direct entry by channel name or index.

**Why:** Cluster creation is the core analytical decision in this workflow. Each cluster you define is a hypothesis about which channels share a meaningful signal — because they lie over the same cortical region, or because they sample the same anatomical structure. The cluster's summary signal will represent the mean activity of those channels at every time point.

**Instructions:**

**Method A — Graphical selection ([NEW SEL]):**
1. Open a dataset so that a 2D sensor topography is displayed.
2. In the Cluster tab toolbar, click **[NEW SEL]**.
3. On the 2D topography, click and drag to draw a selection region around the channels you want to group. Selected channels will be highlighted.
4. A new cluster entry appears in the Cluster tab list with a default label such as "c1".
5. To rename it: right-click the cluster entry (or use **Edit > Rename**) and type a meaningful name, for example "left_temporal" or "frontal_max".

**Method B — Selection by name or index ([NEW IND]):**
1. In the Cluster tab toolbar, click **[NEW IND]**.
2. Enter channel names, indices, or channel types in the dialog that opens.
3. Confirm. The cluster appears in the list.

   - _In Brainstorm:_ `Cluster tab > [NEW SEL]` or `Cluster tab > [NEW IND]`
   - _Parameter:_ The **cluster function** defaults to **Mean** — this means the cluster signal is computed as C(t) = (1/N) × Σ x_i(t), the arithmetic average across all N channels at each time point. To change this: `Edit > Set cluster function`.

6. Repeat to create additional clusters. For example, create one cluster for channels with the maximum response (name it "cmax") and one for channels with the minimum response (name it "cmin").

**What you should see:** Named cluster entries appear in the list area of the Cluster tab. Each entry shows the cluster name and the number of channels it contains. The cluster labels you assigned are displayed, not the default "c1", "c2" labels.

> **Common mistake:** Forgetting to rename the default cluster labels before moving on. Descriptive names like "left_temporal" or "SOZ_candidate" are essential for interpreting results later, especially in multi-subject studies. Default names like "c1" become impossible to interpret weeks later when you have dozens of clusters across dozens of subjects. Also: defining a cluster that is anatomically too broad will dilute focal signals. If a single contact is generating an interictal spike, averaging that contact with ten non-spiking neighbors reduces its apparent amplitude by a factor of ten. Keep clusters anatomically precise for focal phenomena. Finally, if you close a figure after cluster creation and Brainstorm asks whether to save the clusters to the channel file — always confirm yes, or your cluster definitions will be lost.

> ✓ **Verify your work:** At least two named cluster entries appear in the Cluster tab list (for example, "cmax" and "cmin"). Right-clicking each entry and selecting properties (or hovering) shows the expected channel names as members. The cluster function shown is "Mean" unless you changed it.

---

### Step 3: Display Clusters

**What you are doing:** Visualizing the aggregated time series for one or more clusters, using either the Overlay: Cluster or Overlay: Files display mode.

**Why:** Before saving or statistically analyzing cluster signals, you need to confirm visually that the groupings capture the patterns you expect. The two display modes answer two different scientific questions, and choosing the right one for your question matters.

**Instructions:**
1. In the Cluster tab, select one or more cluster entries by clicking them (hold Ctrl to select multiple).
2. Click the **[Display cluster]** button in the toolbar.
3. A time series figure opens. To control how signals are grouped, look for the **Overlay** option on the figure:
   - _Parameter:_ Set **Overlay** to `Cluster` — one graph showing all selected clusters together (use this to compare spatial regions at the same time).
   - _Parameter:_ Set **Overlay** to `Files` — one graph per cluster, each showing signals from all open conditions overlaid (use this to compare how one region responds across conditions).

   - _In Brainstorm:_ `Cluster tab > select clusters > [Display cluster] > Overlay: Cluster` or `Overlay: Files`

4. If you have two averaged conditions open (for example, standard and deviant auditory responses), Overlay: Files will show both waveforms on the same graph for each cluster, making the condition difference immediately visible.

**What you should see:**
- With **Overlay: Cluster**: a single figure with one colored line per cluster, all plotted on the same time axis. You can compare the amplitude and timing of different scalp regions directly.
- With **Overlay: Files**: one figure panel per cluster, each panel showing multiple condition waveforms overlaid in different colors.

> **Common mistake:** Selecting the wrong overlay mode for your scientific question. Overlay: Cluster shows multiple regions on one graph — if all your clusters happen to have very different amplitude scales, the smaller ones may be invisible. Overlay: Files shows multiple conditions per cluster — if your clusters are on very different amplitude scales, comparing across the panel grid becomes difficult. If two cluster signals look nearly identical in Overlay: Cluster mode, this is a warning sign: they may share signal due to volume conduction (electrical spread through the skull and scalp) rather than reflecting genuinely coupled neural activity. Inspect the spatial separation of those clusters before drawing any conclusions. Display at this step does not alter any data in the database.

> ✓ **Verify your work:** A time series figure opens showing the cluster mean signal(s). Each line is labeled with the cluster name you assigned. The time axis spans the epoch of your open data file. Switching between Overlay: Cluster and Overlay: Files produces the two different graph layouts described above.

---

### Step 4: Apply Clusters from the Database Explorer

**What you are doing:** Applying your saved cluster definitions to multiple data files simultaneously using a right-click menu in the database explorer, without opening each file individually.

**Why:** In real research you never analyze just one file. You have multiple runs, multiple conditions, or multiple subjects. This step lets you verify that your cluster definitions produce consistent, interpretable signals across all your data files in a single operation.

**Instructions:**
1. In the Brainstorm **database explorer** (the left panel showing your protocol tree), navigate to the folder containing your data files.
2. Click to select the first data file you want to review, then hold **Ctrl** and click to select additional files.
3. Right-click on the selection.
4. From the context menu, choose **Clusters time series**.

   - _In Brainstorm:_ `Database explorer > select multiple files > right-click > Clusters time series`

5. A single graph opens showing the cluster signals for all selected files together, allowing cross-file visual comparison.

**What you should see:** A figure displaying cluster time series from all selected files. If you selected two averaged condition files, both cluster signals appear in the same view, color-coded by file, allowing direct comparison.

> **Common mistake:** Attempting to use this batch display before clusters are saved to the channel file. Clusters are saved to the channel file (not to individual data files), and the save happens when you confirm the prompt that Brainstorm shows when you close a cluster-display figure. If you dismissed that prompt or clicked "no", your clusters exist only in memory and will not be found when Brainstorm looks for them during batch display. Always confirm the save prompt. A second common mistake is having an inconsistent channel file — if you added or removed bad channels after defining clusters, verify that all channel names in your clusters still exist in the current channel file.

> ✓ **Verify your work:** The batch cluster display figure shows signals from all selected files. The cluster names you defined in Step 2 appear as labels on the graph. No error message appears about missing cluster definitions.

---

### Step 5: Extract Cluster Time Series (Process)

**What you are doing:** Running a Brainstorm process that computes the cluster signals and saves them as matrix files in the database, making them available for downstream statistical analysis and scripting.

**Why:** Display steps (Steps 3 and 4) produce visualizations only — no new files are created and no data is saved. To run statistics, export to MATLAB, or feed cluster signals into connectivity analyses, you need the cluster signals stored as actual database objects. This process step creates those files. It is also where the data dimensionality reduction becomes tangible: a 64-channel dataset reduces to, for example, 4 or 5 cluster signals — a reduction of more than 90% in the number of time series you need to analyze.

**Instructions:**
1. In the Brainstorm **Process1** panel, drag the data files you want to process into the input list (or select them in the database explorer and use File > Add to Process1).
2. Click **Run process**.
3. In the process list, navigate to **Extract > Clusters time series** and select it.
4. In the process options:
   - _Parameter:_ **Concatenate** — set to `false` (default) to produce one matrix file per input file. Set to `true` to merge all input files into a single matrix file.
   - If your downstream script or statistical test expects all observations in one structure, set Concatenate to `true`. If you want to analyze each file separately (recommended for epoch-by-epoch analysis), leave it as `false`.
5. Click **Run** to execute.

   - _In Brainstorm:_ `Process1 > Extract > Clusters time series`

**What you should see:** After the process completes, new items appear in the database explorer under each processed file's folder. These items are labeled with the cluster name and the suffix indicating they are matrix files. They do not appear as EEG/MEG recordings — they will not open in the raw data review window.

> **Common mistake:** Not using the Concatenate option when a downstream script expects a single combined file — this causes the script to fail silently or process only the first file. The reverse mistake also occurs: enabling Concatenate when analyzing ictal recordings or non-stationary data, which merges segments that have different baseline conditions and makes baseline correction ambiguous. For ictal seizure recordings, always use separate files per event. Also: do not extract cluster signals before you have finalized your cluster definitions. Once matrix files are generated and used in downstream statistics, any error in cluster membership propagates silently through the entire analysis. Review your clusters visually (Steps 3 and 4) before running this extraction.

> ✓ **Verify your work:** New matrix file entries appear in the database explorer, one per input file (or one combined file if Concatenate was enabled). The matrix file names include the cluster label. Right-clicking a matrix file and selecting "File information" or opening it in a matrix viewer should show [N_clusters × N_timepoints] dimensions matching the number of clusters you defined and the length of your epoch.

---

### Step 6: Import Clusters via Process

**What you are doing:** Using a Brainstorm process to copy saved cluster definitions into multiple datasets automatically, so the same clusters are available in every subject's or session's channel file without manual recreation.

**Why:** Defining clusters manually for every subject in a multi-subject study is error-prone, time-consuming, and inconsistent. This process ensures that identical cluster membership definitions are applied uniformly across all subjects, which is a prerequisite for any valid group-level statistical comparison. You cannot meaningfully compare connectivity matrices between subjects if each subject's "left temporal cluster" contains different channels.

**Instructions:**
1. First, export your cluster definitions from the Cluster tab using the **[Save]** button in the Cluster tab toolbar. This produces a cluster file on disk.
2. In the **Process1** panel, add one data file per subject folder that should receive the cluster definitions. (One file per folder is sufficient — the process adds clusters to the channel file of that folder, not to individual data files.)
3. Navigate to **Import > Channel file > Import clusters of channels** and select it.
4. In the process options, browse to and select the cluster file you exported in step 1.
5. Click **Run**.

   - _In Brainstorm:_ `Process1 > Import > Channel file > Import clusters of channels`

**What you should see:** No new data files are created. Instead, the channel files in each targeted subject folder are updated to include the imported cluster definitions. You can verify this by opening the Cluster tab for a target subject and confirming the imported clusters appear in the list.

> **Common mistake:** Forgetting to export the cluster file before attempting to import. The import process reads from a saved file on disk, not from the current Cluster tab state. If you defined clusters but never clicked [Save] in the Cluster tab, there is nothing to import. A second common mistake: providing data files from only a subset of your subject folders. The process adds clusters only to the channel files of folders represented in your Process1 input list. Subjects whose folders are not represented receive no clusters, silently. Always verify the full subject list before running. Important note for SEEG studies: cluster definitions based on channel names (e.g., "A1-A2, A2-A3") from one patient's implantation cannot be directly transferred to another patient who has a different electrode configuration. For SEEG, cluster import is appropriate only for intra-patient reuse (e.g., copying clusters from one recording session to another session of the same patient with the same implanted electrodes).

> ✓ **Verify your work:** Open the Cluster tab for one of the target subject folders and confirm the imported cluster names appear in the list with the correct channel membership. Repeat this check for at least one other subject folder.

---

### Step 7: Scripting with db_set_clusters

**What you are doing:** Using the MATLAB function `db_set_clusters` to programmatically add, copy, or remove cluster definitions from channel files across the entire database, without any GUI interaction.

**Why:** For large cohort studies — dozens or hundreds of subjects — manual GUI-based cluster definition and import is not feasible. Scripted cluster management ensures that every subject's clusters are defined by exactly the same code, making the pipeline reproducible and auditable.

**Instructions:**
1. Open your MATLAB session with Brainstorm running. Do **not** use `clear` or `clear all` in MATLAB while Brainstorm is active — this will corrupt Brainstorm's internal state by clearing global variables.
2. The function signature is:
   ```
   db_set_clusters(ChannelFile, target, sClusters)
   ```
   - _Parameter:_ **ChannelFile** — a path string to a source channel file to copy clusters from, or `[]` if you are defining clusters programmatically.
   - _Parameter:_ **target** — specifies which channel files receive the clusters. Accepts: a specific `iStudy` index (integer), the string `'AllConditions'`, or `'AllSubjects'`.
   - _Parameter:_ **sClusters** — a MATLAB struct array defining the clusters to add (each element has fields for label, channel list, and aggregation function). Passing `[]` instead **removes all existing clusters** — use with caution, this is irreversible in the standard GUI.
3. To copy clusters from one channel file to all studies in the database:
   ```matlab
   db_set_clusters('/path/to/source/channel_file.mat', 'AllSubjects', [])
   ```
4. To define clusters programmatically and apply to a specific study (iStudy = 3 as an example):
   ```matlab
   sClusters(1).Label = 'left_temporal';
   sClusters(1).Channels = {'T7', 'TP9', 'FT9'};
   sClusters(1).Function = 'Mean';
   db_set_clusters([], 3, sClusters)
   ```
5. To safely retrieve the iStudy index for a specific condition rather than hardcoding it:
   ```matlab
   iStudy = bst_get('StudyWithCondition', 'SubjectName/ConditionName');
   ```

   - _In Brainstorm:_ MATLAB command window — function `db_set_clusters` with the arguments above.

**What you should see:** The function runs without error. Afterward, opening the Cluster tab for the targeted study (or studies) shows the cluster definitions that were applied by the script.

> **Common mistake:** Using `clear` or `clear all` in MATLAB while Brainstorm is running — this clears the global variables that Brainstorm uses to track its database state, and requires a full restart. Another frequent mistake: hardcoding iStudy index numbers obtained from an interactive session into a script. If studies are added or removed from the database, positional indices shift and your hardcoded value may point to the wrong channel file. Always use `bst_get('StudyWithCondition', ...)` to retrieve indices dynamically. A third mistake: passing `[]` as sClusters when you intend to add no new clusters — an empty sClusters argument actually **deletes** all existing cluster definitions in the target channel file. This deletion has no undo in the standard GUI. Always verify the sClusters argument before calling the function.

> ✓ **Verify your work:** Open the Cluster tab for a subject that should have received the scripted cluster definitions. The cluster names and channel membership match exactly what was specified in the sClusters struct. Repeat for at least one additional subject to confirm the target scope worked as intended.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:
- [ ] A visible Cluster tab added to the Brainstorm interface panel
- [ ] At least two named cluster entries in the Cluster tab (e.g., "cmax" and "cmin") with defined channel membership
- [ ] Cluster definitions saved to the channel file (confirmed by the save prompt when closing the display figure)
- [ ] A time series display showing cluster signals in both Overlay: Cluster and Overlay: Files modes
- [ ] A batch cluster display showing cluster signals across multiple selected files (Step 4)
- [ ] One or more matrix files in the database explorer containing extracted cluster time series (Step 5)
- [ ] Cluster definitions imported into at least one additional dataset folder (Step 6, if applicable)

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters) and compare step-by-step. The most common global issue is cluster definitions that were never saved to the channel file — Brainstorm prompts you to save when you close a cluster display figure, and clicking "no" or dismissing that prompt means your clusters exist only in memory for that session.

---

## How This Connects to Epilepsy Research

Channel clustering occupies a central position in pre-surgical epilepsy research at both the scalp EEG and intracranial SEEG levels. In scalp EEG studies, clustering left and right temporal electrode chains (for example, F7-T7-P7 and F8-T8-P8) and comparing their interictal spike burden or evoked response morphology is a standard method for lateralizing temporal lobe epilepsy when MRI findings alone are ambiguous. In SEEG studies, the stakes are higher: an implantation typically yields up to 200 individual bipolar contact signals, and grouping those contacts by anatomical structure — hippocampus, amygdala, entorhinal cortex, lateral temporal neocortex, insula — is the organizational step that makes the electroclinical analysis computationally tractable. Comparing the timing of ictal onset across clusters (which anatomical structure fires first? how consistently across multiple recorded seizures?), extracting cluster signals for directed connectivity analysis, or quantifying high-frequency oscillation rates within a putative seizure onset zone cluster are all downstream applications that begin with the cluster definition step completed in this tutorial. The extracted matrix files produced in Step 5 are the direct input to Brainstorm's connectivity and time-frequency processes, which form the analytical core of network-level epilepsy research. All such applications are investigational research tools; seizure onset zone delineation for surgical planning requires qualified epileptologists reviewing the full clinical picture.

## What Comes Next

Tutorial 20 — **Head Model** builds on the sensor-level foundation established here by computing the electromagnetic forward model that relates cortical sources to the sensor signals you have been analyzing. Once the head model is complete, the source-space equivalent of cluster analysis — the Scout tab introduced in Tutorial 23 — becomes available, providing anatomically precise region-of-interest analysis that is not limited by volume conduction the way sensor-space clusters are.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 19 — Channel Clusters](https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters)_
