---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsSsp
tutorial_number: 13
tutorial_slug: artifactsssp
fetched_at: 2026-05-04T00:00:00
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/SSPCookbook
    text: SSP cookbook
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect
    text: Tutorial 12 - Artifact detection
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments
    text: Tutorial 14 - Bad segments
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching
    text: Tutorial 15 - Epoching
extraction_quality: complete
extraction_notes: Full page content extracted. Some interactive figures and images not extractable.
---

# Tutorial 13: Artifact cleaning with SSP

## Overview

The Signal-Space Projection (SSP) method identifies sensor topographies typical of specific artifacts, then creates spatial projectors to remove their contributions from recordings. The general workflow involves:

1. Identifying multiple artifact examples through event markers
2. Extracting time windows around each marker and concatenating them
3. Running principal components analysis (PCA) for spatial decomposition
4. Selecting components specific to the targeted artifact
5. Computing linear projectors saved in the database
6. Applying projectors on-the-fly when reading recordings

"These tools are available on continuous files only and cannot be applied to recordings that have already been imported in the database."

## Processing Order Matters

The tutorial emphasizes that artifact processing sequence affects results. When multiple artifacts occur simultaneously, projectors for one artifact may contain components of another. The recommended procedure is:

- Remove cardiac markers occurring during blinks
- Compute cardiac SSP first (without eye movements)
- Compute blink SSP second (without heartbeats already removed)

For mixed modalities (MEG/EEG) or sensor types (magnetometers/gradiometers), process each separately for better results.

## SSP: Heartbeats Process

Select **Artifacts > SSP: Heartbeats** from the Record tab. Parameters include:

- **Event name**: "cardiac"
- **Sensor types**: "MEG"
- **Compute using existing SSP projectors**: Select this option unless results are unsatisfying

The output displays:
- **Left side**: Projector categories (one row per execution)
- **Right side**: PCA spatial components with normalized singular values as percentages
- **Component selection**: Default selects first component; manual review is essential

## Evaluating Components

To assess component quality:

1. Click **[Display component topography]** to view spatial distribution
2. Use **[Display component topography (No magnetic interpolation)]** for alternative view
3. Select multiple components simultaneously (Shift/Ctrl/Cmd) to compare
4. Click **[Display component time series]** to show temporal evolution

"The higher the amplitude, the more present the selected topography in the recordings."

## Evaluating the Correction

Before saving, verify the correction by:

1. Display left-temporal MEG sensors (CTF LT)
2. Toggle the first SSP component on/off
3. Examine different time windows
4. Confirm cardiac peaks disappear when projector is selected
5. Ensure rest of signal isn't excessively altered

Once satisfied, **select the component** and click **[Save]**.

## SSP: Eye blinks Process

Similar to heartbeats process:

1. Select **Artifacts > SSP: Eye blinks**
2. Use event type "blink" (VEOG signal peaks)
3. Select "Compute using existing projectors"

Component analysis typically reveals:
- **Component #1**: Blink artifact
- **Component #2**: Saccade (eye movement)
- **Component #3**: Unrelated activity (possibly alpha waves)

Display topographies for the first three components and examine time series alongside EOG signals. Select components #1 and #2, then **[Save]**.

## Run #02 Processing

Repeat the same operations on the second run:

1. **SSP: Heartbeats**: Event "cardiac", sensors "MEG", use existing projectors. Select component #1 and save.
2. **SSP: Eye blinks**: Event "blink", sensors "MEG", use existing projectors. Select component #1 and save.

The tutorial notes that saccade representation may be less clear in the second session.

## Advanced: SSP Generic Process

The **Artifacts > SSP: Generic** process provides more control with parameters:

- **Time window**: Segment of file to consider
- **Event name**: Artifact markers (optional; if none specified, uses entire window)
- **Event window**: Time before/after each marker (longer windows help separate artifact from brain activity)
- **Frequency band**: Band-pass filter applied before calculation
- **Sensor types or names**: Process one type at a time for better results
- **Compute using existing SSP/ICA projectors**: Same as in standard processes
- **Save averaged artifact in the database**: Saves average before/after first component application
- **Method to calculate projector**:
  - **PCA**: SVD decomposition (standard)
  - **Average**: Single spatial component using average of selected event time samples

## Averaged Artifact Analysis

To assess correction impact:

1. Run **SSP: Generic** with:
   - Event "blink", window [-200,+200]ms, frequency [1.5-15]Hz
   - "Computing existing SSP/ICA projectors" **disabled**
   - "Save averaged artifact in the database" **selected**

2. Two files appear in database: average of identified artifacts before and after SSP correction

3. Compare topographies: differences arise from computing in different subspaces after removing first component

"The origin of the common signals between the different segments of artifact is sometimes due to important alpha waves (around 10Hz) that are present for most of the recordings."

## Troubleshooting

If results are unsatisfactory:

- Review events individually; remove unclear or closely-spaced ones
- Toggle "Compute using existing SSP" option
- Change projector computation order
- Use **SSP: Generic** to modify:
  - Frequency band (narrow for EOG to [1.5-9]Hz if capturing alpha)
  - Time window around artifact peak
  - Method (Average vs. SSP)
- For multiple runs, use Process2 tab with all runs' continuous files

"Always look at what this procedure gives you in output. Most of the time, the artifact cleaning will be an iterative process."

## SSP Theory

Signal-Space Projection decomposes measurements into signal and noise components without requiring reference sensors. It exploits the assumption that external noise patterns span a low-dimensional linear space.

Mathematical basis: Any n-channel measurement can be expressed as:
- **b(t) = b_s(t) + b_n(t)**

Where noise is characterized by field patterns in an orthonormal basis **U**, the projection operator becomes:
- **P⊥ = I - UU^T**

Applied to measurements:
- **b(t) ≈ P⊥b_s(t)**

Effectiveness depends on:
1. Basis set completely characterizing disturbance patterns
2. Angles between noise subspace and signal vectors close to π/2

The reference credits **Matti Hämäläinen** from the MNE 2.7 reference manual for this theoretical description.

## SSP Algorithm Steps

1. Extract small time window around each marker (default: [-200,+200]ms for blinks, [-40,+40]ms for heartbeats)
2. Filter signals in frequency band of interest
3. Concatenate blocks into matrix **A** = [**b_1**, ..., **b_m**]
4. Compute SVD: [**U, S, V**] = **svd(A, 'econ')**
5. Singular vectors **U_i** with highest values form artifact subspace; software auto-selects highest eigenvalue vector
6. Calculate projection operator: **P⊥_i = I - U_i U_i^T**
7. Apply to recordings: **F = P⊥_i F**
8. Repeat separately for each sensor type and artifact

Steps 1-5 execute in Record tab "Artifact > SSP" processes; results saved in channel file. Steps 6-7 calculate on-the-fly during file reading. Step 8 requires manual verification.

## Extracting Time Series

To save SSP/ICA time series:

1. Open continuous recordings; Record tab > **Artifacts > Select active projectors**
2. Unselect components to keep (so they remain in imported data)
3. Import segments with **Apply SSP/ICA projectors** option enabled
4. (Optional) Review time series: open imported recordings, select **Artifacts > Load projector as montages**
5. Run **Standardize > Apply montage** with **Create new folders** selected

## Storage in Database

Projectors save in channel file field `ChannelMat.Projector` (array of structures):

- **Comment**: String in "Select active projectors" window
- **Components**: [Nsensors × Ncomponents] matrix; each column is one spatial component
- **CompMask**: [1 × Ncomponents]; 0 or 1 indicating component selection
- **Status**: 0=Category unselected, 1=Category selected, 2=Projectors already applied
- **SingVal**: [1 × Ncomponents]; SVD singular values for each component

[NOTE: Projectors share across all files with same channel file. Use different channel files for runs requiring different SSP projectors.]

## Additional References

**Articles**:
- Tesche et al. (1995). "Signal-space projections of MEG data characterize both distributed and well-localized neuronal sources." *Electroencephalogr Clin Neurophysiol*, vol. 95, pp. 189-200.
- Uusitalo & Ilmoniemi (1997). "Signal-space projection method for separating MEG or EEG into components." *Med Biol Eng Comput*, vol. 35, pp. 135-40.

**Related tutorials**:
- SSP cookbook
- Forum discussion: "Refining the pre-processing pipeline"
- Other analysis scenarios section contains additional SSP examples

## Author Information

**Authors**: François Tadel, Elizabeth Bock, John C Mosher, Sylvain Baillet
