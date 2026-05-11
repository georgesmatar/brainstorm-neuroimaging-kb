# Tutorial 19: Clusters of Sensors — Structured Concept Summary

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters
**Tutorial number:** 19
**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet
**Extracted:** 2026-05-04

---

## Overview

This tutorial explains how to group EEG/MEG channels into named clusters and overlay signals from multiple conditions in the same graph. The focus is sensor-level analysis, which is most applicable to EEG. In MEG, sensor-level analysis is generally avoided in favor of source-space analysis.

---

## Prerequisites

- Tutorial 1 (CreateProtocol), Tutorial 4 (ChannelFile), Tutorial 5 (ReviewRaw), Tutorial 17 (ExploreRecordings), Tutorial 18 (Colormaps)
- A loaded dataset with standard and deviant condition averages
- Understanding of EEG/MEG sensor-level data

---

## Major Steps with Ten-Dimensions Analysis

### Step 1: Open the Cluster Tab

| Dimension | Detail |
|---|---|
| **What** | Adds the Cluster tab to Brainstorm via [+] > Add: Cluster |
| **Why** | Not shown by default; must be added before any cluster analysis |
| **Input** | Brainstorm running with Scout tab visible |
| **Output** | Cluster tab appears with toolbar, cluster list, and display options |
| **Parameters** | None |
| **Common Mistakes** | Confusing Cluster tab (sensor-level) with Scout tab (source-level) |
| **Clinical Relevance** | Indirect — foundational sensor grouping step |
| **Mathematical Basis** | N/A — UI configuration step |
| **Limitations** | Only relevant for sensor-level analysis; MEG prefers source space |
| **Related Concepts** | Scout tab, channel file, sensor-level analysis |

---

### Step 2: Create Clusters

| Dimension | Detail |
|---|---|
| **What** | Groups channels into named clusters using [NEW SEL] (topography selection) or [NEW IND] (by name/index/type) |
| **Why** | Enables aggregation and cross-condition comparison of grouped channel signals |
| **Input** | Open dataset with 2D topography; selectable channels |
| **Output** | Named cluster entries in Cluster tab list, saved to channel file |
| **Parameters** | cluster_function = Mean (default) |
| **Common Mistakes** | Forgetting to rename clusters from default labels; not saving on figure close |
| **Clinical Relevance** | Groups electrodes near epileptic foci for focused comparison |
| **Mathematical Basis** | C(t) = (1/N) * sum x_i(t) for N channels in cluster |
| **Limitations** | Large clusters may mask focal/lateralized effects |
| **Related Concepts** | Channel selection, topography, channel file, sensor grouping |

---

### Step 3: Display Clusters

| Dimension | Detail |
|---|---|
| **What** | Shows aggregated cluster time series via [Display cluster] button with Overlay: Cluster or Overlay: Files mode |
| **Why** | Visual verification of grouped channel patterns across conditions |
| **Input** | At least one cluster defined; at least one file open |
| **Output** | Time series figure — one line per cluster or one graph per cluster showing multiple conditions |
| **Parameters** | overlay_mode: Cluster or Files |
| **Common Mistakes** | Wrong overlay mode choice leads to confusing graph layout |
| **Clinical Relevance** | Enables waveform comparison between standard and deviant auditory responses |
| **Mathematical Basis** | Applies cluster function (Mean) to produce one scalar time series per cluster per condition |
| **Limitations** | Visual comparison is not statistically rigorous |
| **Related Concepts** | Time series display, overlay, condition comparison |

---

### Step 4: Apply Clusters from Database Explorer

| Dimension | Detail |
|---|---|
| **What** | Right-click on multiple files in database explorer > Clusters time series to display clusters across all selected runs |
| **Why** | Batch review of cluster signals across runs without opening each file manually |
| **Input** | Saved clusters in channel file; multiple files selected in database explorer |
| **Output** | Single graph showing cluster time series across all selected runs |
| **Parameters** | None |
| **Common Mistakes** | Clusters not saved before batch display attempt |
| **Clinical Relevance** | Verifies electrode cluster behavior is consistent across multi-run EEG |
| **Mathematical Basis** | N/A — UI batch display using pre-defined cluster function |
| **Limitations** | Display only; does not save computed signals to database |
| **Related Concepts** | Database explorer, batch processing, multi-run analysis |

---

### Step 5: Extract Cluster Time Series (Process)

| Dimension | Detail |
|---|---|
| **What** | Runs 'Extract > Clusters time series' process to save cluster signals as matrix files |
| **Why** | Saved matrix files enable downstream statistical analysis and scripting |
| **Input** | Files selected in Process1; clusters in channel file |
| **Output** | Matrix files containing [N_clusters x N_timepoints] data per input file |
| **Parameters** | concatenate: false (default) |
| **Common Mistakes** | Not selecting Concatenate when downstream scripts expect a single file |
| **Clinical Relevance** | Extracts electrode group signals for statistical comparison in research protocols |
| **Mathematical Basis** | Applies cluster Mean function: output matrix rows = clusters, columns = timepoints |
| **Limitations** | Matrix files are not directly visualizable as EEG/MEG recordings |
| **Related Concepts** | Process pipeline, matrix file, batch extraction |

---

### Step 6: Import Clusters via Process

| Dimension | Detail |
|---|---|
| **What** | Uses 'Import > Channel file > Import clusters of channels' to load saved cluster definitions into multiple datasets |
| **Why** | Reuses the same cluster definitions across multiple datasets without manual recreation |
| **Input** | One data file per folder to target; a cluster file saved from the Cluster tab [Save] button |
| **Output** | Cluster definitions added to channel files for all targeted folders |
| **Parameters** | None |
| **Common Mistakes** | Not exporting the cluster file from Cluster tab before importing |
| **Clinical Relevance** | Ensures identical electrode groupings across all subjects in a clinical study |
| **Mathematical Basis** | N/A — database management step |
| **Limitations** | Adds only once per channel file regardless of how many data files from the same folder are provided |
| **Related Concepts** | Channel file, batch import, cross-subject analysis |

---

### Step 7: Scripting with db_set_clusters

| Dimension | Detail |
|---|---|
| **What** | Uses MATLAB function db_set_clusters.m to programmatically add, copy, or remove clusters across the database |
| **Why** | Enables fully automated cluster management in batch pipelines |
| **Input** | MATLAB with Brainstorm running; iStudy indices; sClusters structure |
| **Output** | Clusters added to or removed from specified channel files |
| **Parameters** | ChannelFile, target (iStudy or 'AllConditions' or 'AllSubjects'), sClusters |
| **Common Mistakes** | Calling `clear all` in MATLAB while Brainstorm is running corrupts internal state |
| **Clinical Relevance** | Standardizes cluster definitions across all subjects in a large-scale epilepsy EEG study |
| **Mathematical Basis** | N/A — database management scripting step |
| **Limitations** | Requires knowledge of Brainstorm database indexing; wrong indices can overwrite wrong files |
| **Related Concepts** | MATLAB scripting, db_set_clusters, batch automation |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Cluster | A named group of one or more EEG/MEG channels whose signals can be aggregated | signal |
| Cluster function | Mathematical operation (default: Mean) to aggregate multi-channel signals into one | algorithm |
| Overlay: Cluster | Display mode showing multiple clusters on the same graph | visualization |
| Overlay: Files | Display mode showing one graph per cluster with multiple conditions overlaid | visualization |
| Cluster tab | Brainstorm panel (not shown by default) for creating and managing channel clusters | software |
| Matrix file | Brainstorm database file storing extracted time series data (e.g., cluster signals) | format |
| db_set_clusters | MATLAB function for programmatic cluster management across the database | software |
| Scout tab | Brainstorm panel for source-space region-of-interest management (analogous to Cluster tab) | software |

---

## Menu Paths

- `[+] button next to Scout tab > Add: Cluster`
- `Edit > Rename` (rename a cluster)
- `Edit > Set cluster function`
- `Right-click on selected files in database explorer > Clusters time series`
- `Process1 > Extract > Clusters time series`
- `Process1 > Import > Channel file > Import clusters of channels`

---

## Parameters Table

| Parameter | Default | Range | Notes |
|---|---|---|---|
| cluster_function | Mean | Mean; others via Edit menu | Aggregates multi-channel signals into one |
| overlay_mode | Overlay: Cluster | Cluster \| Files | Controls display grouping |
| concatenate | false | true \| false | In Extract process: merges all cluster signals into one file |

---

## Concept Connections

| From | To | Relationship |
|---|---|---|
| Cluster tab | Scout tab | contrasts |
| Cluster | channel file | is_a_type_of |
| cluster_function | Cluster | prerequisite |
| Cluster | Extract cluster time series process | enables |
| db_set_clusters | Cluster | enables |

---

## Uncertainty and Content Gaps

- [UNCERTAIN: Full list of available cluster functions beyond 'Mean' not specified in source]
- [CONTENT GAP: No screenshot confirmation of what the Cluster tab looks like after creation]
- [CONTENT GAP: No explicit list of all available cluster aggregation functions]

---

_Research and education only. Not medical advice._
