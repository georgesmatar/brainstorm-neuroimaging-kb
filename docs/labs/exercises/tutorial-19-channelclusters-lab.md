# Lab Notebook: Tutorial 19 — Clusters of Sensors

> **Estimated time:** 60–90 minutes
> **Difficulty:** Beginner / Intermediate
> **Dataset required:** Sample auditory MEG/EEG dataset (standard and deviant conditions, averaged)
> **Download:** Use the dataset from Tutorial 1: sample_introduction.zip
> **Medical disclaimer:** Research and education only. Not medical advice. No output from this lab constitutes clinical guidance or a basis for medical decision-making.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Add the Cluster tab to the Brainstorm interface and create named sensor clusters using both graphical selection and direct channel entry.
2. Display cluster time series using both Overlay: Cluster and Overlay: Files modes, and articulate when each mode is scientifically appropriate.
3. Extract cluster signals as matrix files in the Brainstorm database and verify their dimensions match the number of clusters and time points in your epoch.
4. Transfer cluster definitions across multiple dataset folders using the batch import process.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on the Brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists
- [ ] Channel positions are defined (Tutorial 4 completed)
- [ ] Raw recordings are imported (Tutorial 5 completed)
- [ ] You can open and navigate data files (Tutorial 17 completed)
- [ ] Dataset is downloaded and accessible: `sample_introduction.zip`
- [ ] Averaged files for at least two conditions (standard and deviant) are present in the database explorer
- [ ] Tutorial 18 (Colormaps) completed — you can read topography displays

---

## Exercises

### Exercise 19.1: Open the Cluster Tab and Create Two Named Clusters

**Task:** Add the Cluster tab to your Brainstorm interface, then create two anatomically meaningful named clusters — one capturing the channels with the largest positive response ("cmax") and one capturing channels with the largest negative response ("cmin") — using graphical selection on the 2D topography of an averaged deviant response.

**Steps:**
1. Open Brainstorm and ensure your protocol is loaded with the averaged deviant response visible in the database explorer.
2. Locate the **Scout tab** in the Brainstorm interface panel (it is visible by default).
3. Click the **[+] button** immediately to the right of the Scout tab label.
4. From the dropdown, select **Add: Cluster**. Confirm the Cluster tab now appears.
5. Double-click the averaged deviant response file in the database explorer to open it in the viewer. A 2D sensor topography should be visible alongside the time series.
6. Navigate to the time point of the largest response amplitude (typically the N1 or P3 peak — use the time slider or click the waveform). Note the approximate time value shown in the figure title or axis.
7. In the Cluster tab toolbar, click **[NEW SEL]**.
8. On the 2D topography, click and drag to draw a selection box around the 3–6 channels showing the largest positive amplitude (warm colors on the topography). A cluster entry labeled "c1" appears in the Cluster tab list.
9. Right-click the "c1" entry and rename it to **cmax**.
10. Click **[NEW SEL]** again.
11. Draw a selection box around the 3–6 channels showing the largest negative amplitude (cool colors). Rename the resulting entry to **cmin**.
12. Verify that both clusters show meaningful, non-overlapping channel membership by hovering over each entry to inspect the channel list.
13. Close the display figure. When Brainstorm prompts you to save the clusters to the channel file, click **Yes**.

**Expected output:**
Two named cluster entries — "cmax" and "cmin" — appear in the Cluster tab list. Each entry shows a channel count of 3–6. The Cluster tab toolbar buttons [NEW SEL], [NEW IND], and [Display cluster] are all present and active. The save prompt has been confirmed and dismissed. If you open the database explorer and right-click the channel file for your subject, you will be able to see that it has been updated (the file modification timestamp has changed).

**Screenshot checkpoint:** Take a screenshot of the Cluster tab showing both "cmax" and "cmin" entries with their channel counts visible, and save it as `lab-19-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The [+] button next to the Scout tab is not visible | Brainstorm window is too narrow, hiding the button | Widen the Brainstorm interface window, or try right-clicking the Scout tab header area for a context menu with the Add option |
| Cluster entries appear with default labels "c1", "c2" after renaming | Rename was not committed — you clicked elsewhere before pressing Enter | Right-click the cluster entry again and select Rename; type the new name and press Enter to confirm |
| The save-to-channel-file prompt does not appear when closing the figure | The cluster display figure was not the active window when you closed it, or clusters were never saved to a displayed file | Re-open any data file from the same subject, click [Display cluster] from the Cluster tab, then close that figure to trigger the save prompt |
| The 2D topography does not show channel positions — only a blank area | Channel positions have not been imported for this subject | Complete Tutorial 4 (ChannelFile) for this dataset before proceeding |

---

### Exercise 19.2: Display Modes — Overlay: Cluster vs. Overlay: Files

**Task:** Display your two clusters using both available overlay modes and produce one labeled screenshot for each mode. Describe in writing why the two layouts answer different scientific questions.

**Steps:**
1. In the database explorer, hold **Ctrl** and click to select both the averaged standard response file and the averaged deviant response file so both are highlighted.
2. In the Cluster tab, hold **Ctrl** and click to select both "cmax" and "cmin".
3. Click the **[Display cluster]** button in the Cluster tab toolbar.
4. A time series figure opens. Locate the **Overlay** control in the figure (it may appear as a dropdown menu or a toggle button in the figure toolbar).
5. Set **Overlay** to **Cluster**. Observe the figure: you should see a single graph with two colored lines, one per cluster, both plotted on the same time axis, for a single condition.
6. Take a screenshot and save as `lab-19-exercise-2-overlay-cluster-{your-initials}.png`.
7. Change **Overlay** to **Files**.
8. Observe the figure: you should now see two graph panels (one per cluster), each containing two condition waveforms overlaid in different colors.
9. Take a screenshot and save as `lab-19-exercise-2-overlay-files-{your-initials}.png`.

**Question to answer:** In your own words: if your scientific question is "does the deviant auditory response look different in the frontal region compared to the occipital region?", which overlay mode is correct — Overlay: Cluster or Overlay: Files? If your question is "does the frontal region respond differently to standard versus deviant stimuli?", which mode is correct? Write your answer in 2–3 sentences in the space below.

_Your answer:_
> ___

**Expected observation:** In Overlay: Cluster mode, both cluster lines appear on one graph and you can directly compare the amplitude and polarity of cmax versus cmin at each time point. In Overlay: Files mode, each cluster occupies its own panel and both conditions (standard and deviant) appear as separate colored lines within that panel — the difference between conditions is immediately visible as a separation between the two waveforms, most pronounced around the N1 (approximately 100 ms) and P3 (approximately 300 ms) peaks.

**Explanation hint:** If the effect was not what you expected, re-read the "Display Clusters" section in `docs/labs/learning-companion/tutorial-19-channelclusters-guide.md` and the Overlay parameter definition in `docs/processed/tutorial-channelclusters-concepts.json`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Only one waveform appears in Overlay: Files mode even though two conditions are selected | Only one condition file is open or loaded in the current Brainstorm session | In the database explorer, double-click both the standard and deviant averaged files before clicking [Display cluster]; both must be loaded in memory |
| Both cluster waveforms in Overlay: Cluster mode appear nearly identical | The two clusters may overlap spatially (both capturing the same channels) or the channels selected show strong volume conduction coupling | Check cluster membership: right-click each cluster and inspect its channel list; if channels are shared, redefine the clusters using [NEW SEL] on non-overlapping scalp regions |
| The Overlay control is not visible in the figure | The figure may need to be widened, or the Overlay option appears in a right-click context menu on the figure | Right-click within the time series figure area; look for a Display or Overlay submenu |

---

### Exercise 19.3: Extract Cluster Time Series as Matrix Files

**Task:** Run the "Extract > Clusters time series" process on both averaged files and verify that the resulting matrix files have the correct dimensions: [2 clusters × N timepoints], where N matches the epoch length of your averaged data.

**Steps:**
1. In the database explorer, select the averaged standard response file. Hold **Ctrl** and also select the averaged deviant response file.
2. Drag both files into the **Process1** input list (or use File > Add to Process1 if a drag-and-drop is not available [UNVERIFIED: exact menu path may vary by Brainstorm version]).
3. Click **Run process**.
4. In the process selection list, navigate to **Extract > Clusters time series** and double-click to add it to the pipeline.
5. In the process options panel, confirm that **Concatenate** is set to `false` (the default). Leave it as false for this exercise.
6. Click **Run** to execute.
7. After the process completes, look in the database explorer under each averaged file's folder. You should see new entries that are not standard EEG/MEG recording files — these are the matrix files.
8. Right-click one of the new matrix file entries and select **File information** (or equivalent in your Brainstorm version). Note the reported dimensions.
9. Calculate the expected number of timepoints: if your epoch runs from −100 ms to 500 ms at a sampling rate of 600 Hz, that is 600 × 0.6 = 360 timepoints. Verify the matrix dimensions match [2 × 360] (or the equivalent for your dataset's epoch and sampling rate).

**Expected output:** Two new matrix file entries appear in the database explorer — one beneath the standard averaged file and one beneath the deviant averaged file. Their names include the cluster label (e.g., "clusters_cmax_cmin" or similar). File information reports dimensions of [2 × N_timepoints] where 2 = number of clusters. Attempting to open a matrix file in the raw data viewer produces an error or a different viewer (matrix viewer), because matrix files are not formatted as EEG/MEG recordings — this is expected behavior.

**Screenshot checkpoint:** Take a screenshot of the database explorer showing the two new matrix file entries, and save it as `lab-19-exercise-3-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The process runs but no new files appear in the database explorer | Clusters were not saved to the channel file before running the extraction — the process found no clusters to extract | Close and reopen the Cluster tab; if no clusters appear, they were lost. Recreate them (Exercise 19.1) and confirm the save prompt this time before running the extraction |
| Matrix file dimensions show [1 × N_timepoints] instead of [2 × N_timepoints] | Only one cluster was saved to the channel file — the second cluster definition was lost | Inspect the Cluster tab to see how many clusters are listed; if only one is present, re-add the missing cluster and re-run the extraction |
| The extraction process fails with a "no cluster defined" error | The channel file linked to the selected data files does not contain cluster definitions | In the Cluster tab, check that clusters appear when you have a file from that subject open; if not, clusters must be recreated or imported (Exercise 19.4) |
| File information shows more rows than expected (e.g., [64 × N]) | The wrong process was selected — "Export channel time series" was run instead of "Extract > Clusters time series" | Remove the incorrect process from the pipeline, locate the correct process at Extract > Clusters time series, and re-run |

---

### Exercise 19.4: Epilepsy Context — Transferring Cluster Definitions Across Sessions

**Task:** Imagine you are analyzing pre-surgical SEEG data from a single patient who has two separate recording sessions (an interictal session and an ictal session), both imported into Brainstorm under the same subject but as different conditions. You have defined anatomical clusters for the interictal session (e.g., "hippocampus_left", "amygdala_left", "temporal_neocortex") and you now want to apply the identical clusters to the ictal session files without redefining them manually.

Perform the following using your actual sample dataset as a proxy: export your cluster definitions from the Cluster tab, then use the batch import process to load those definitions into a second dataset folder (use a duplicated or second available condition folder in your protocol as the target).

**Steps:**
1. In the Cluster tab toolbar, locate and click the **[Save]** button to export your cluster definitions to a file on disk. Note the save location.
2. In the database explorer, identify a second condition folder for the same subject (or any other available folder that contains a channel file — even the standard condition folder will work for this exercise).
3. Select one data file from that second folder in the database explorer.
4. Drag it into the **Process1** input list.
5. Click **Run process**.
6. Navigate to **Import > Channel file > Import clusters of channels** and add it to the pipeline.
7. Browse to and select the cluster file you exported in Step 1.
8. Click **Run**.
9. After the process completes, open the second folder in the database explorer. Open a file from that folder so that the Cluster tab updates to show that folder's clusters. Verify that "cmax" and "cmin" now appear in the Cluster tab with the same channel membership as in the original folder.

**Your answer — clinical reasoning question:** In a real SEEG study with two patients who have different electrode implantation schemes (Patient A: contacts A1–A16 in temporal lobe; Patient B: contacts B1–B16 in temporal lobe with different anatomical targets), explain in 2–3 sentences why using the batch cluster import across these two patients would be scientifically invalid, and what you would do instead.

> ___

**Model answer:** SEEG electrode placement is patient-specific — channel labels like "A1" refer to a unique anatomical location determined by the neurosurgeon's implantation plan, not to a standard anatomical position shared across patients. Importing Patient A's cluster definitions into Patient B's channel file would assign Patient A's electrode names to Patient B's data, which references entirely different anatomical structures. The correct approach for cross-patient SEEG analysis is to define clusters independently for each patient based on that patient's electrode localization (from post-implant CT or MRI), then analyze anatomically equivalent regions by label (e.g., "hippocampus_left") rather than by channel name.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The [Save] button is not visible in the Cluster tab toolbar | The Cluster tab toolbar is truncated — the window is too narrow to display all buttons | Widen the Brainstorm interface or look for a right-click context menu on the Cluster tab that includes an Export or Save option |
| After running the import process, the Cluster tab for the second folder shows no clusters | The import process was given a data file from a folder that already has a different channel file, and the process may have targeted the wrong channel file | Verify that the file you placed in Process1 belongs to the correct subject folder; open the Cluster tab while that specific file is highlighted in the database explorer |
| The cluster file produced by [Save] cannot be located on disk | Brainstorm used a default save location that is not obvious | Check the Brainstorm temporary folder or the protocol data directory; alternatively, use MATLAB's `uigetfile` or a file browser to locate `.mat` files modified in the last few minutes |

---

### Exercise 19.5: Parameter Exploration — Cluster Size and Signal Dilution

**Task:** Observe how increasing the number of channels in a cluster changes the shape and amplitude of the extracted mean signal. Starting with your "cmax" cluster (3–6 channels), progressively add channels from the surrounding scalp region and re-display the cluster signal each time.

**Instructions:**
1. Right-click the "cmax" cluster entry in the Cluster tab and select **Edit** (or equivalent) to view its current channel membership.
2. Note the peak amplitude and latency of the cmax cluster signal from your Exercise 19.2 screenshot — record the approximate amplitude in microvolts (for EEG) or femtotesla (for MEG) and the peak latency in milliseconds.
3. Add 5 additional channels from the surrounding scalp region to the "cmax" cluster using [NEW IND] or by editing the membership list.
4. Click [Display cluster] to view the updated cmax signal.
5. Note whether the peak amplitude has increased, decreased, or stayed the same. Note whether the peak latency has shifted.
6. Repeat: add 10 more channels (now your cluster has approximately 18–21 channels).
7. Display again and note the amplitude and latency.

**Question to answer:** Why does averaging more channels not improve signal quality indefinitely? At what point does adding channels start to reduce the signal of interest? Write your answer in 2–3 sentences.

_Your answer:_
> ___

**Expected observation:** As you add channels from the immediate scalp neighborhood of the peak region (3–6 channels → ~10 channels), the peak amplitude typically decreases by 10–30% because surrounding channels that do not share the peak source contribution are averaged in, partially canceling the focal signal. As you continue to add non-focal channels (to ~20 channels), the peak amplitude decreases further and the waveform shape may smooth out or lose its sharp peak, because channels with no signal contribution (pure noise) dilute the mean. The peak latency should remain approximately stable unless channels with a different physiological process are included.

**Explanation hint:** The cluster function computes C(t) = (1/N) × sum of x_i(t). When channels with signal amplitude near zero are added, the numerator sum does not increase but N increases, so C(t) decreases in proportion.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The cluster signal amplitude appears to increase when adding surrounding channels | The surrounding channels may share the same source (broad spatial extent of the neural generator), so adding them genuinely improves the signal-to-noise ratio | This is valid — not every source is focal; re-examine the topography to determine whether the response is broadly distributed |
| The Edit cluster dialog does not allow adding channels by name | [UNVERIFIED: the exact edit dialog UI varies by Brainstorm version] | Use [NEW IND] to create a temporary new cluster with the additional channels, verify its signal, then note the result; the exact edit path may differ from what is documented here |

---

## Reflection Questions

Answer each in 2–5 sentences. These questions require genuine reasoning — re-reading the guide will not directly give you the answer.

1. The Cluster tab and the Scout tab both appear in the same Brainstorm panel and both create named groups for analysis. A colleague tells you they used the Scout tab to group MEG channels before source reconstruction because "it's the same thing." Explain concretely why this is incorrect and what error it would introduce into their analysis.

2. In an interictal SEEG study, you define a "hippocampus_left" cluster with 8 contacts and compute the cluster mean. Later you learn that one of those 8 contacts was placed outside the hippocampus proper (in the parahippocampal gyrus) and shows a systematically different firing pattern during interictal spikes. How does this contaminate the cluster signal, and how could you detect this problem before finalizing your analysis?

3. You extract cluster time series with Concatenate set to `true`, merging all 50 averaged-trial files for a patient's ictal recording into a single matrix file. A statistician then tries to compute trial-by-trial variability from this file and reports the analysis is impossible. Explain why, and describe what you should have done instead.

4. The cluster mean signal is defined as C(t) = (1/N) × sum of x_i(t). This is the simplest possible aggregation function. In what situation would the arithmetic mean be a poor choice — what property of the data would make it misleading — and what alternative aggregation approach might you consider?

---

## Self-Assessment

Rate your confidence (1 = not at all, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why each step is necessary, not just what it does: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch: ___/5
- [ ] I understand how this analysis fits into epilepsy research: ___/5
- [ ] I know what can go wrong and how to detect it: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-19-channelclusters-guide.md`
- The technical companion: `docs/summaries/tutorial-19-channelclusters-companion.md`
- Specifically the sections: "Why This Matters" (for conceptual grounding) and "Step 5: Extract Cluster Time Series" (for the matrix file format and dimensionality reduction logic)

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| Cluster definitions ("cmax", "cmin") | Saved to channel file in Brainstorm database, subject folder | Named sensor groupings capturing peak positive and negative response regions |
| Exported cluster file (.mat) | Local disk — path noted during Exercise 19.4 | Portable cluster definitions for transfer to other sessions or subjects |
| Matrix file — standard condition | Database explorer, standard averaged file subfolder | [2 × N_timepoints] array of cmax and cmin cluster signals for the standard condition |
| Matrix file — deviant condition | Database explorer, deviant averaged file subfolder | [2 × N_timepoints] array of cmax and cmin cluster signals for the deviant condition |
| Screenshot: Cluster tab with two entries | `lab-19-exercise-1-{your-initials}.png` | Verification that cluster definitions exist and are named |
| Screenshot: Overlay: Cluster mode | `lab-19-exercise-2-overlay-cluster-{your-initials}.png` | Both cluster time series on a single graph |
| Screenshot: Overlay: Files mode | `lab-19-exercise-2-overlay-files-{your-initials}.png` | Condition comparison (standard vs. deviant) within each cluster panel |
| Screenshot: Matrix files in database | `lab-19-exercise-3-{your-initials}.png` | Evidence of successful extraction |

These outputs will be used in **Tutorial 20 — Head Model** as context for understanding why sensor-space analysis (what you did here) is limited by volume conduction, motivating the forward model computation that enables source-space analysis with the Scout tab.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 19 — Channel Clusters](https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters)_
