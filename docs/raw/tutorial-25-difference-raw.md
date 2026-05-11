---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Difference
tutorial_number: 25
tutorial_slug: difference
fetched_at: 2026-05-04T00:00:00
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/Introduction
    text: Introduction
  - url: https://neuroimage.usc.edu/brainstorm/Screenshots
    text: Gallery
  - url: https://neuroimage.usc.edu/bst/download.php
    text: Download
  - url: https://neuroimage.usc.edu/brainstorm/Installation
    text: Installation
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials
    text: Tutorials
  - url: https://neuroimage.usc.edu/forums/
    text: Forum
  - url: https://neuroimage.usc.edu/brainstorm/Training
    text: Courses
  - url: https://neuroimage.usc.edu/brainstorm/Community
    text: Community
  - url: https://neuroimage.usc.edu/brainstorm/Pub
    text: Publications
  - url: https://neuroimage.usc.edu/brainstorm/News
    text: What's new
  - url: https://neuroimage.usc.edu/brainstorm/Next
    text: What's next
  - url: https://neuroimage.usc.edu/brainstorm/AboutUs
    text: About us
  - url: https://neuroimage.usc.edu/brainstorm/BugReport
    text: Contact us
  - url: https://neuroimage.usc.edu/brainstorm/Contribute
    text: Contribute
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
    text: "1"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy
    text: "2"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy
    text: "3"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile
    text: "4"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw
    text: "5"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows
    text: "6"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers
    text: "7"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays
    text: "8"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor
    text: "9"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter
    text: "10"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels
    text: "11"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect
    text: "12"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsSsp
    text: "13"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments
    text: "14"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching
    text: "15"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging
    text: "16"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings
    text: "17"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps
    text: "18"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters
    text: "19"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel
    text: "20"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance
    text: "21"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
    text: "22"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
    text: "23"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency
    text: "24"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Difference
    text: "25"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
    text: "26"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows
    text: "27"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
    text: "28"
extraction_quality: partial
extraction_notes: WebFetch returned well-structured content but may have compressed some sections. Core tutorial content appears complete. Last edited 2019-09-18 15:11:15 by HarryGlickman.
---

# Tutorial 25: Difference

## Authors
Francois Tadel, Elizabeth Bock, Dimitrios Pantazis, Richard Leahy, Sylvain Baillet

## Overview
In this auditory oddball experiment, the goal is to explore significant differences between brain responses to deviant versus standard beeps, testing them sample-by-sample. The tutorial focuses on computing contrasts between two conditions and addresses how to interpret signal subtraction when values oscillate around zero.

## Contents
1. Sign of the signals
2. MEG/EEG sensor
3. Constrained sources
4. Unconstrained sources
5. Source normalization
6. Difference deviant-standard
7. Difference of means
8. Time-frequency

---

## Sign of the Signals

First, determine which signals to analyze: sensor recordings, constrained sources (one signal per grid point), or unconstrained sources (three signals per grid point). For the first two options, you can compare signals oscillating around zero or their absolute values. For unconstrained sources, you have the additional option to use the norm of the three orientations.

Using rectified signals (absolute value) reveals activity magnitude in particular brain regions but "alters the frequency information and therefore cannot be used for time-frequency or connectivity analysis." Rectified signals may not appropriately detect effects between experimental conditions.

Generally, avoid explicitly applying absolute value or norm to data. Valid applications for rectified signals are cortical map display, magnitude comparison between conditions, and group analysis—in all cases, absolute value can be applied on-the-fly.

---

## MEG/EEG Sensor

Important differences exist between (A-B) and (|A|-|B|). In the absolute case, the amplitude of difference does not represent the distance between green curve (deviant) and red curve (standard) accurately. The sign of any MEG or EEG sensor signal is meaningful and must be retained for analysis to account for condition differences.

**Key principle**: "Never use an absolute value on sensor data."

---

## Constrained Sources

Significant differences appear between (A-B) and (|A|-|B|). At 175ms, the highest distance between red and green curves corresponds to a zero in the rectified difference.

### (A-B): Correct amplitude, ambiguous sign
- This measure better represents the distance between two condition curves
- Its sign is ambiguous—cannot claim "brain response is stronger in condition A than B" (|A|>|B|) or vice versa
- Sign of current density maps depends on source orientation
- Appropriate when polarity matters (e.g., suppression of negative peak viewed differently than positive peak or polarity change)
- Suppression of positive signals from A to B produces same value as increase in negative signal from A to B; requires examining actual signal polarities

### |A|-|B|: Ambiguous amplitude, meaningful sign
- Insensitive to polarity; not adapted to represent condition distance
- Sign is meaningful, indicating magnitude change direction
- Avoids ambiguity of earlier measure but cannot differentiate between suppression of positive and negative signals
- Less sensitive to differences involving polarity and/or latency changes

### Which to Use?

- **(A-B)**: To detect when and where signals differ
- **(|A|-|B|)**: When studying particular effects to determine which condition generates larger response at specific time point (meaningful only if A and B have same sign)
- **(|A|²-|B|²)**: Difference of power with same properties as magnitude difference; more common measure than absolute value with established statistics

---

## Unconstrained Sources

Same observations apply using norm of three orientations instead of absolute values. X and Y represent source vectors with three components (x,y,z) for conditions A and B.

**Norm(X-Y)**: Detects vector differences occurring from magnitude and/or orientation changes; differs from Norm(X)-Norm(Y) by being sensitive to apparent source orientation changes but cannot differentiate increases from decreases in amplitude.

**Norm(X)-Norm(Y)**: Unconstrained equivalent to |A|-|B|, producing signed value reflecting magnitude increases or decreases from A to B. Unlike Norm(X-Y), not sensitive to source rotation unless accompanied by amplitude change. Because value is signed, differentiation between increases and decreases in amplitude is possible.

---

## Source Normalization

The same logic applies to normalized source values as long as signals are not rectified during normalization computation.

Normalize source maps when comparing different subjects to bring them to same value range.

### Valid operations for Z-score normalization (also applicable to dSPM, sLORETA, MNp):

**Constrained sources:**
- **Zscore(A) - Zscore(B)**: Correct amplitude, ambiguous sign
- **abs(Zscore(A)) - abs(Zscore(B))**: Ambiguous amplitude, meaningful sign

**Unconstrained sources:**
- **norm(Zscore(A) - Zscore(B))**: Correct amplitude, no sign
- **norm(Zscore(A)) - norm(Zscore(B))**: Ambiguous amplitude, meaningful sign

### Always avoid:
- Z-score(abs(sources))
- Z-score(norm(sources))

---

## Difference Deviant-Standard

Before running complicated statistical tests requiring hours of computation, check what the difference of average responses looks like. If expected effects cannot be observed in this difference, further analysis is not worthwhile—recordings may be unclean, data insufficient, or initial hypothesis incorrect.

### Absolute Difference: |A|-|B|

Use the Process2 tab at Brainstorm figure bottom, which works like Process1 but with two input file lists: FilesA (left) and FilesB (right).

**Steps:**
- Drag and drop non-normalized deviant average to left (FilesA) and non-normalized standard average to right (FilesB)
- Run process "**Difference > Difference A-B**", select "**Use absolute values**"
- Add process: "**File > Set comment**", New comment = "**deviant|abs - standard|abs**"
- Add process: "**Pre-process > Band-pass filter**", Low-pass: **0-40Hz**, **Overwrite**

[NOTE: "As already mentioned in the Source estimation and Epoching tutorials, the epochs we imported are too short for filtering properly below 40Hz. If you are reproducing these steps on your own recordings, make sure you work with longer time segments."]

- Add process: "**Standardize > Baseline normalization**", Baseline=**[-100,-1.7]ms**, Method=**Z-score**
- Run script, then double-click filtered file to explore in time (cortex map with positive/negative values)
- Display using colormap showing relative values (right-click > Colormap > Uncheck "Absolute values")

**Findings** (rectified difference: abs(deviant)-abs(standard)):
- Positive/red regions: higher activity levels for deviant beeps
- Negative/blue regions: higher activity for standard beeps

**Timeline observations:**
- **Before 50ms**: Motor activity in deviant probably from previous stimuli
- **50ms**: Stronger auditory response in standard condition
- **MMN (125ms)**: Stronger response for deviant (left temporal, left inferior frontal)
- **150ms**: Stronger response in auditory system for standard condition
- **175ms**: Stronger response in motor regions for standard condition (motor inhibition)
- **After 200ms**: Stronger response in deviant condition (motor preparation and movement)

Plot time series for scout A1L (relative and absolute values). Relevant information is difference sign (option Values:Relative).

### Relative Difference: (A-B)

- Recall last analysis pipeline: menu **File > Reload last pipeline**
- In process **Difference**: **Unselect** "Use absolute values"
- In process **Set comment**: Change comment to "**deviant - standard**"
- Run script and open filtered difference
- Change colormap definition to show only positive values (right-click > Colormap: Stat2 > Uncheck: Absolute values) and use different colormap ("hot" or "jet")

[NOTE: "The sign of the relative difference is not meaningful, it depends mostly on the orientation of the dipoles on the cortex."]

- See areas and times where conditions differ with much more contrast than absolute difference, but lose ability to determine which condition is stronger
- This is the measure used in most cases when computing statistical tests between conditions
- Plot time series for scout A1L (relative and absolute values)—observe peak of difference where absolute difference showed zero

---

## Difference of Means

Another process computes average and difference simultaneously. Compute difference of all trials from both runs at sensor level. As mentioned in previous tutorials, this is usually not recommended due to potential subject movement between runs. Averaging MEG recordings across runs is not fully accurate but provides good first approximation to confirm you're on the right track. It's acceptable here because subject movements are negligible between runs.

**Steps:**
- In Process2, select:
  - Files A: all **deviant trials** from both runs (~80 files)
  - Files B: all **standard trials** from each run (~400 files)

- Select process "**File > Uniform number of files**", default number and "Uniform" option. This selects same number of files from FilesA and FilesB. The larger list (FilesB) is uniformly sampled to match FilesA size. Not necessary here but useful for future reference.

- Add process "**Test > Difference of means**", select "**Arithmetic average**"

[NOTE: "The option 'weighted average' has no importance because we are averaging only single trials."]

- Run pipeline. Double-click new difference to display it.

**Results**: The difference no longer shows early responses (P50, P100) which are similar for both conditions, but emphasizes later process differences (MMN/P200 and P300).

Visualization shows:
- **Left**: Average of 80 deviant trials
- **Center**: Average of 80 standard trials
- **Right**: Difference of the two, computed in this process

---

## Time-Frequency

For time-frequency maps, there is no sign ambiguity, making difference computation simpler. Two possible cases exist: differences between power maps or between normalized maps (e.g., ERS/ERD).

### Original Time-Frequency Maps

- Power of TF maps contains only positive values, so simply compute difference between power maps
- Use difference of power: power(TF(A)) - power(TF(B))
- Use for computing statistics within a subject

### Normalized Time-Frequency Maps

- Values represent baseline deviations; can be positive or negative
- Same configuration as sensor data
- Use difference of normalized values: Normalize(power(TF(A))) - Normalize(power(TF(B)))
- Could be used for comparing two averages visually or for statistics across subjects

---

## Internal Links

- [Introduction](https://neuroimage.usc.edu/brainstorm/Introduction)
- [Gallery](https://neuroimage.usc.edu/brainstorm/Screenshots)
- [Download](https://neuroimage.usc.edu/bst/download.php)
- [Installation](https://neuroimage.usc.edu/brainstorm/Installation)
- [Tutorials](https://neuroimage.usc.edu/brainstorm/Tutorials)
- [Forum](https://neuroimage.usc.edu/forums/)
- [Courses](https://neuroimage.usc.edu/brainstorm/Training)
- [Community](https://neuroimage.usc.edu/brainstorm/Community)
- [Publications](https://neuroimage.usc.edu/brainstorm/Pub)
- [What's new](https://neuroimage.usc.edu/brainstorm/News)
- [What's next](https://neuroimage.usc.edu/brainstorm/Next)
- [About us](https://neuroimage.usc.edu/brainstorm/AboutUs)
- [Contact us](https://neuroimage.usc.edu/brainstorm/BugReport)
- [Contribute](https://neuroimage.usc.edu/brainstorm/Contribute)
- [Tutorial 26: Statistics](https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics)
- [Tutorial 27: Workflows](https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows)
- [Tutorial 28: Scripting](https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting)

---

Tutorials/Difference (last edited 2019-09-18 15:11:15 by HarryGlickman)
