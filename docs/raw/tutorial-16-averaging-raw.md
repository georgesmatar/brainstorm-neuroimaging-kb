---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging
tutorial_number: 16
tutorial_slug: averaging
fetched_at: 2026-05-04T00:00:00
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
    text: Tutorial 1 - Create Protocol
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy
    text: Tutorial 2 - Import Anatomy
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy
    text: Tutorial 3 - Explore Anatomy
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile
    text: Tutorial 4 - Channel File
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw
    text: Tutorial 5 - Review Raw
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows
    text: Tutorial 6 - Multiple Windows
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers
    text: Tutorial 7 - Event Markers
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays
    text: Tutorial 8 - Stim Delays
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor
    text: Tutorial 9 - Pipeline Editor
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter
    text: Tutorial 10 - Artifacts Filter
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels
    text: Tutorial 11 - Bad Channels
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect
    text: Tutorial 12 - Artifacts Detect
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsSsp
    text: Tutorial 13 - Artifacts SSP
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments
    text: Tutorial 14 - Bad Segments
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching
    text: Tutorial 15 - Epoching
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings
    text: Tutorial 17 - Explore Recordings
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps
    text: Tutorial 18 - Colormaps
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters
    text: Tutorial 19 - Channel Clusters
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel
    text: Tutorial 20 - Head Model
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance
    text: Tutorial 21 - Noise Covariance
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
    text: Tutorial 22 - Source Estimation
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
    text: Tutorial 23 - Scouts
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency
    text: Tutorial 24 - Time Frequency
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Difference
    text: Tutorial 25 - Difference
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
    text: Tutorial 26 - Statistics
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows
    text: Tutorial 27 - Workflows
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
    text: Tutorial 28 - Scripting
  - url: https://erpinfo.org/blog/2018/6/26/different-ntrials
    text: Luck SJ (2010) - Comparing conditions with different numbers of trials
  - url: http://www.ncbi.nlm.nih.gov/pubmed/15525568
    text: Thomas DG et al. (2004) - The influence of unequal numbers of trials on comparisons of average event-related potentials
extraction_quality: complete
extraction_notes: Full page content extracted. Images and interactive figures not extractable.
---

# Tutorial 16: Average response

**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet

## Overview

All epochs imported in the previous tutorial are represented by matrices with the same size (same number of channels and time points), allowing them to be averaged together by experimental condition. The result is called "**evoked response**," "**average response**," "**event-related field**" (ERF) in MEG, or "**event-related potential**" (ERP) in EEG. These show brain signal components strictly time-locked to stimulus presentation.

## Contents

1. Averaging
2. Process options: Average
3. Visual exploration
4. Interpretation
5. Averaging bad channels
6. Averaging across runs
7. Standard error
8. Number of trials
9. Selecting equal numbers of trials
10. On the hard drive

## Averaging

Two constraints apply at this stage:

**Averaging runs separately:** With MEG, sensor data should not be averaged across acquisition runs with different head positions. If the subject's head moved between recording blocks, sensors record different brain regions before and after, making runs non-comparable. EEG generally permits skipping this recommendation.

**Number of trials:** When computing subject-level averages for conditions with different trial counts, you may either use the same trial count for all conditions and subjects (making them "more comparable") or use all available good trials (more samples improve mean and variance estimation). This tutorial uses all trials; see the advanced section for details.

### Process Steps

- Drag and drop all "**standard**" and "**deviant**" trials for both runs into Process1.
- The number of imported trials differs from selected files due to **bad trials** tagged with red dots in the database explorer, which processes ignore.
- Select process "**Average > Average files**"
- Select options: **By trial group (folder)**, Arithmetic average, Keep all the event markers
- Result: Two new files per acquisition run, with parenthetical numbers indicating good trials used in computation

## Process options: Average

Complete descriptions of "Average > Average files" options:

**Grouping Options:**

- **Everything:** Averages all selected files together, creating one output file.
- **By subject:** Groups files by subject (ignoring folders), creating one file per subject.
- **By folder (subject average):** Groups by subject and folder, ignoring trial groups. In current configuration, produces two files (one per acquisition run).
- **By folder (grand average):** Groups by folder across subjects. All files in same-named folders average together regardless of subject.
- **By trial group (folder average):** Groups trials with same names separately for each folder and subject. Creates four groups (two folders × two trial groups).
- **By trial group (subject average):** Groups trials with same names per subject, ignoring folder separation. Produces two files (deviant and standard).
- **By trial group (grand average):** Groups trials by name, ignoring folder or subject classification.

**Function:** Documented directly in the option panel.

**Weighted average:** When averaging single trials, the field _Leff_ saves file count. When re-averaging averages across sessions or subjects, _Leff_ weights each file by its trial count:

```
mean(x) = sum(Leff(i) * x(i)) / sum(Leff(i))
```

In most cases, select this option when averaging within a subject; disable for cross-subject averaging. No impact in current example (_Leff_=1).

**Keep all the event markers:** If selected, all event markers available in all trials report to the average file. Useful for checking artifact positions, subject responses, or detecting unwanted configurations (e.g., constant blinking after visual stimuli).

## Visual exploration

Average responses contain interesting information about brain operations shortly after stimulus presentation. Exploration typically uses two figures simultaneously: one showing all signals in time, another showing spatial distribution at specific instants.

### Steps

- Open MEG recordings for the **deviant average** in **Run#01** by double-clicking
- In Record tab: Select "butterfly" view mode (first toolbar button)
- In Filter tab: Add **low-pass filter** at **40Hz**
- In Record tab: Delete "cardiac" event type
- Result displays a clean evoked response with high signal-to-noise ratio representing brain response to auditory stimulation; large peak around **90ms** likely corresponds to primary auditory cortex response

**Global Field Power (GFP):** The green line represents GFP, the standard deviation of all sensor values at each time point. This measure identifies transient or stable states in ERP/ERF. Hide it via **Extra > Show GFP**.

**Response characteristics:** Deviant beep responses (higher pitch) trigger button presses between 350ms and file end, with variability preventing motor response study from this average. Motor area activity requires re-epoching around "button" events.

### Adding spatial view

- Open 2D topography (right-click figure > View topography, or Ctrl+T)
- Review average as movie using keyboard shortcuts (hold left or right arrow)
- At **90ms:** Typical bilateral auditory response topography visible on left and right sensors, showing dipolar-like activity patterns in temporal or central regions
- Close with button [X], accepting modifications (deleted cardiac events)
- Repeat for "standard" average

**Repeat for Run#02:**
- Open MEG recordings for deviant and standard
- Delete cardiac markers in both
- Open 2D topography and review
- Close all

## Interpretation

Displaying "**standard**" and "**deviant**" conditions side-by-side for **Run#01**:

### Process steps

- Right-click average > MEG > Display time series
- Right-click average > MISC > Display time series (EEG electrodes Cz and Pz)
- Right-click average > MEG > 2D Sensor cap
- In Filter tab: Add **low-pass filter** at **40Hz**
- In Record tab: Set common amplitude scale with button **[=]**

### EEG literature components (shown in blue legend)

- **P50:** 50ms, bilateral auditory response in both conditions
- **N100:** 95ms, bilateral auditory response in both conditions
- **MMN:** 230ms, mismatch negativity in deviant condition only (abnormality detection)
- **P200:** 170ms, both conditions but stronger in standard
- **P300:** 300ms, deviant condition only (decision making for button press preparation)
- Some show direct MEG correspondence (N100); others don't (P300)

### Quality check with event markers

The standard average shows two unwanted events between 100ms and 200ms post-stimulus: one "blink" and one "button" response. Trials containing them should be marked bad and the average recomputed, as the subject may not be performing the task correctly. While not done here due to sufficient SNR, the "Keep all events" option provides good summary data identifying bad trials.

---

## Advanced Sections

### Averaging bad channels

Bad channels defined independently per trial result in different data point averages per electrode. A channel in the average file is:

- **Good:** if good in at least one trial
- **Bad:** if bad in all trials

The entire file is computed as if from maximum good trials: Nmax = max(Ni), i=1..Ntrials.

This conserves maximum data but may cause unwanted effects: SNR might be higher for some channels than others. To avoid this, either mark channels bad in all trials or report all bad channels to the average file using the database explorer (see tutorial [Bad channels](https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels)).

### Averaging across runs

Generally not recommended for MEG sensor-space averaging across multiple acquisition runs due to potential subject head movement between sessions. Different head positions recorded per run require source reconstruction separately for each run accounting for movements.

However, for event-related studies, averaging across runs helps evaluate evoked response quality. Tutorial #4 showed minimal subject movement between runs, minimizing error.

**Process steps:**

- **File > Reload last pipeline**
- Select **By trial group (subject average):** One average per experimental condition across acquisition runs
- Select **Arithmetic average + Standard error:** Save standard error across all trials in same file
- Select **Keep all the event markers:** Interested in button press events
- Result: Two averages saved in "**Intra-subject**" folder (where processes involving multiple folders within one subject save results)

### Standard error

If **standard deviation** or **standard error** computed with an average, automatic time series figure representation occurs:

- Double-click AvgStderr file to display MEG sensors
- Light-grey area around sensors represents maximum standard error around maximum/minimum values across all sensors
- Delete useless events (cardiac and saccade)
- Select two sensors and plot separately (right-click > Channels > View selected, or "Enter")
- Green and red areas represent standard error around signal at each time point

### Number of trials

Exercise care when comparing averages from different trial counts. In most cases, **all trials** can safely be included in averages, even with imbalanced designs. However, very low trial numbers or peak amplitude comparisons require equal trial counts.

**References:**

- **Luck SJ (2010):** [Comparing conditions with different numbers of trials](https://erpinfo.org/blog/2018/6/26/different-ntrials)
- **Thomas DG, Grice JW, Najm-Briscoe RG, Miller JW (2004):** [The influence of unequal numbers of trials on comparisons of average event-related potentials](http://www.ncbi.nlm.nih.gov/pubmed/15525568)

### Selecting equal numbers of trials

If using the same trial count across experimental conditions and/or subjects:

**Process steps:**

- Drag and drop all "**standard**" and "**deviant**" trials for both runs into Process1
- Select process "**Files > Select uniform number of trials**"
- Select options: **By trial group (folder)** and **Uniformly distributed**
- Clicking [Run] highlights first selected file in database explorer; performs file selection only, requiring following process using selected files
- View process report: **File > Report viewer**
- Comment shows 4 trial groups identified by options, with good trials per group
- Process picks 39 uniformly distributed trials per group
- Example: Run01/standard trial indices: [1, 6, 11, 16, 21, 26, 31, 36, ..., 188, 193]
- To average these, add "Average > Average files" process after selection in pipeline editor

#### Process options for "File > Select uniform number of trials"

**Grouping options:**

- **By folder:** Groups by subject and folder, ignoring trial groups. Identifies two groups (one per acquisition run): Run01, Run02.
- **By trial group (folder):** Groups trials with same names separately per folder and subject. Identifies four groups: Run01/deviant, Run01/standard, Run02/deviant, Run02/standard.
- **By trial group (subject):** Groups trials with same names per subject, ignoring folder separation. Identifies two groups: deviant, standard.

**Trials to select per group:**

- **Number of trials per group:** This count must be available in all groups. If set to 0, identifies the group with lowest good trials and selects same count from all other groups.

**Selection method when group has more than requested trials (Nf files, selecting Ns):**

- **Random selection:** Select random Ns trial subset. Trial indices: randperm(Nf,Ns)
- **First in the list:** Select first Ns trials. Trial indices: 1:Ns
- **Last in the list:** Select last Ns trials. Trial indices: Nf-Ns+1:Nf
- **Uniformly distributed:** Select Ns equally spaced trials. Trial indices: round(linspace(1, Nf, Ns)))

### On the hard drive

Average files have the same structure as individual trials (described in tutorial [Import epochs](https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching#On_the_hard_drive)).

**Differences from imported epochs:**

- **F:** [Nchannels x Ntime] average recordings across all trials, in Volts
- **Std:** [Nchannels x Ntime] standard error or standard deviation across all trials, in Volts
- **Leff:** Effective number of averages = Number of good trials used to compute the file

---

**Last edited:** 2022-09-24 09:54:36 by FrancoisTadel
