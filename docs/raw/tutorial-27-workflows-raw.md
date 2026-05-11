---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows
tutorial_number: 27
tutorial_slug: workflows
fetched_at: 2026-05-04T00:00:00
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/Introduction
    text: Introduction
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
extraction_quality: complete
extraction_notes: WebFetch returned detailed structured content. Page last edited 2023-06-05 18:42:05 by SylvainBaillet.
---

# Tutorial 27: Workflows

## Authors
Francois Tadel, Elizabeth Bock, Dimitrios Pantazis, John Mosher, Richard Leahy, Sylvain Baillet

## Introduction

"This page provides some general recommendations for your event-related analysis. It is not directly related with the auditory dataset, but provides guidelines you should consider for any MEG/EEG experiment."

"We do not provide standard analysis pipelines for resting or steady state recordings yet, but we will add a few examples soon in the section Other analysis scenarios of the tutorials page."

---

## Table of Contents
1. What is your question?
2. Common pre-processing pipeline
3. EEG recordings
   - Average
   - Statistics: Single subject
   - Statistics: Group analysis, within subject
   - Statistics: Group analysis, between subjects
4. MEG recordings
   - Average
   - Statistics: Single subject
   - Statistics: Group analysis
5. Constrained cortical sources
   - Average: Single subject
   - Average: Group analysis
   - Difference of averages: Within subject
   - Difference of averages: Between subjects
   - Statistics: Single subject
   - Statistics: Group analysis, within subject
   - Statistics: Group analysis, between subjects
6. Unconstrained cortical sources
   - Averages
   - Statistics: Single subject
   - Statistics: Group analysis, within subject
   - Statistics: Group analysis, between subjects
7. Regions of interest (scouts)
   - Statistics: Single subject
   - Statistics: Group analysis, within subject
8. Time-frequency maps
   - Average: Single subject
   - Average: Group analysis
   - Statistics: Single subject
   - Statistics: Group analysis, within subject
   - Statistics: Group analysis, between subjects

---

## Section: What is your question?

"The most appropriate analysis pipeline for your data depends on the question you are trying to answer. Before defining what are the main steps of your analysis, you should be able to state clearly the question you want to answer with your recordings."

### What dimension?

- MEG/EEG recordings
- Cortical sources
  - Individual anatomy or template
  - Constrained (one value per vertex) or unconstrained (three values per grid point)
  - Full cortex or regions of interests
- Frequency or time-frequency maps

### What kind of experiment?

**Single subject**: Contrast two experimental conditions across trials, for one single subject.
- Files A: Single trials for condition A.
- Files B: Single trials for condition B.

**Group analysis, within subject**: Contrast two conditions A and B measured for each subject.
- Files A: Subject-level averages for condition A (all the subjects).
- Files B: Subject-level averages for condition B (all the subjects).

**Group analysis, between subjects**: Contrast two groups of subjects for one condition.
- Files A: Subject-level averages for group #1 (G1).
- Files B: Subject-level averages for group #2 (G2).

### What level of precision?

- Difference of averages
- Statistically significant differences between conditions or groups

### What statistical test?

**A = B**
- Tests the null hypothesis H0:(A=B) against the alternative hypothesis H1:(A≠B)
- Correct detection: Identify correctly **where and when** the conditions are different.
- Ambiguous sign: We cannot say which condition is stronger.

**Power(A) = Power(B)**
- Tests the null hypothesis H0:(Power(A)=Power(B)) against the alternative hypothesis H1:(Power(A)≠Power(B))
- Incorrect detection: Not sensitive to the cases where A and B have opposite signs.
- Meaningful sign: We can identify correctly which condition has a **stronger response**.
- Power(x) = |x|2, where |x| represents the modulus of the values:
  - Absolute value for scalar values (recordings, constrained sources, time-frequency)
  - Norm of the three orientations for unconstrained sources.

**Multiple comparisons**: FDR is a good choice for correcting p-values for multiple comparisons.

### Design considerations

- Use within-subject designs whenever possible (i.e. collect two conditions A and B for each subject), then contrast data at the subject level before comparing data between subjects.
- Such designs are not only statistically optimal, but also ameliorate the between-subject sign ambiguities as contrasts can be constructed within each subject.

---

## Section: Common pre-processing pipeline

"Most event-related studies can start with the pipeline we've introduced in these tutorials."

1. Import the anatomy of the subject (or use a template for all the subjects).
2. Access the recordings:
   - Link the continuous recordings to the Brainstorm database.
   - Prepare the channel file: co-register sensors and MRI, edit type and name of channels.
   - Edit the event markers: fix the delays of the triggers, mark additional events.
3. Pre-process the signals:
   - Evaluate the quality of the recordings with a power spectral density plot (PSD).
   - Apply frequency filters (low-pass, high-pass, notch).
   - Identify bad channels and bad segments.
   - Correct for artifacts with SSP or ICA.
4. Import the recordings in the database: epochs around some markers of interest.

### How many trials to include?

**Single subject**: Include all the good trials (unless you have a very low number of trials). See the averaging tutorial.

**Group analysis**: Use a similar numbers of trials for all the subjects (no need to be strictly equal), reject the subjects for which you have much less good trials.

---

## Section: EEG recordings

### Average

- Average the epochs across acquisition runs: OK.
- Average the epochs across subjects: OK.
- Electrodes are in the same standard positions for all the subjects (e.g. 10-20).
- Never use an absolute value for averaging or contrasting sensor-level data.

### Statistics: Single subject

**A = B**: Parametric or non-parametric t-test, **independent**, two-tailed.

### Statistics: Group analysis, within subject

**A = B**
- **First-level statistic**: For each subject, sensor average for conditions A and B.
- **Second-level statistic**: Parametric or non-parametric t-test, **paired**, two-tailed.

### Statistics: Group analysis, between subjects

**G1 = G2**
- **First-level statistic**: For each subject, sensor average for the conditions to test.
- **Second-level statistic**: Parametric/non-parametric t-test, **independent**, two-tailed.

---

## Section: MEG recordings

### Average

- Average the epochs within each acquisition run: OK.
- Average across runs: Not advised because the head of the subject may move between runs.
- Average across subjects: Strongly discouraged because the shape of the heads vary but the sensors are fixed. One sensor does not correspond to the same brain region for different subjects.
- Tolerance for data exploration: Averaging across runs and subjects can be useful for identifying time points and sensors with interesting effects but should be avoided for formal analysis.
- Note for Elekta/MaxFilter users: You can align all acquisition run to a reference run, this will allow direct channel comparisons and averaging across runs. Not recommended across subjects.
- Never use an absolute value for averaging or contrasting sensor-level data.

### Statistics: Single subject

**A = B**: Parametric or non-parametric t-test, **independent**, two-tailed.

### Statistics: Group analysis

**Not recommended with MEG recordings**: do your analysis in source space.

---

## Section: Constrained cortical sources

### Average: Single subject

1. **Sensor average**: Compute one sensor-level average per acquisition run and per condition.

2. **Sources**: Estimate sources for each average (constrained, no normalization).

3. **Source average**: Average the source-level run averages to get one subject average. Compute a weighted average to balance for different numbers of trials across runs.

4. **Low-pass filter** your evoked responses (optional).
   - If you filter the average before normalizing wrt baseline, it will lead to an underestimation of the baseline variance, and therefore to an overestimation of the Z scores computed in the next step, especially if the baseline is too short (typically less than 200 time points). The filter increases the autocorrelation of the time series, and therefore biases the estimation of the signal variance (Wikipedia).
   - You have to take into account the possible edge effects due to the filter. You can either extract a small time window or exclude the beginning of the baseline for the normalization.

5. **Normalize** the subject min-norm averages: Z-score wrt baseline (no absolute value).
   Justification: The amplitude range of current densities may vary between subjects because of anatomical or experimental differences. This normalization helps bringing the different subjects to the same range of values.

6. **Do not rectify the cortical maps**, but display them as absolute values if needed.

### Average: Group analysis

1. **Subject averages**: Compute within-subject averages for all the subjects, as described above.

2. **Rectify** the cortical maps (process: Pre-process > Absolute value).
   Justification: Cortical maps have ambiguous signs across subjects: reconstructed sources depend heavily on the orientation of true cortical sources. Given the folding patterns of individual cortical anatomies vary considerably, cortical maps have subject-specific amplitude and sign ambiguities. This is true even if a standard anatomy is used for reconstruction.

3. **Project** the individual source maps on a template (only when using the individual brains).
   For more details, see tutorial: Group analysis: Subject coregistration.

4. **Group average**: Compute grand averages of all the subjects.
   Do not use a weighted average: all the subjects should have the same weight in this average.

5. **Smooth** spatially the source maps (optional).
   You can smooth after step #3 for computing non-parametric statistics with the subject averages. For a simple group average, it is equivalent to smooth before of after computing the average.

### Difference of averages: Within subject

1. **Sensor average**: Compute one sensor-level average per acquisition run and condition.

2. **Sources**: Estimate sources for each average (constrained, no normalization).

3. **Source average**: Average the source-level session averages to get one subject average.

4. **Subject difference**: Compute the difference between conditions for each subject #i: (Ai-Bi)

5. **Low-pass filter** the difference (optional)

6. **Normalize** the difference: Z-score wrt baseline (no absolute value): Z(Ai-Bi)

7. **Rectify** the difference (apply an absolute value): |Z(Ai-Bi)|

8. **Project** the individual difference on a template (only when using the individual brains).

9. **Group average**: Compute grand averages of all the subjects: avg(|Z(Ai-Bi)|).

10. **Smooth** spatially the source maps (optional).

### Difference of averages: Between subjects

1. **Grand averages**: Compute averages for groups #1 and #2 as in _Average:Group analysis._

2. **Difference**: Compute the difference between group-level averages: avg(|G1|)-avg(|G2|)

3. **Limitations**: Because we rectify the source maps before computing the difference, we lose the ability to detect the differences between equal values of opposite signs. And we cannot keep the sign because we are averaging across subjects. Therefore, many effects are not detected correctly.

### Statistics: Single subject

**A = B**: Parametric or non-parametric
- Compute source maps for each trial (constrained, no normalization).
- Parametric or non-parametric two-sample t-test, independent, two-tailed.
  Identifies correctly **where and when** the conditions are different (sign not meaningful).
- **Directionality**: Additional step to know which condition has higher values.
  Compute the difference of rectified averages: |avg(Ai)|-|avg(Bi)|
  Combine the significance level (t-test) with the direction (difference): See details.

**|mean(A)| = |mean(B)|**: Non-parametric
- Compute source maps for each trial (constrained, no normalization).
- Non-parametric independent two-sample "absolute mean test", two-tailed.
  T = (|mean(A)|-|mean(B)|) / sqrt(|var(A)|/NA + |var(B)|/NB)
- Interesting alternative that provides at the time a correct estimation of the difference (where and when) and the direction (which condition has higher values).

### Statistics: Group analysis, within subject

**Power(A-B) = 0**: Parametric
- **First-level statistic**: Rectified difference of normalized averages.
  Proceed as in _Difference of averages: Within subjects_, but stop before the group average (after step #8). You obtain one measure **|Ai-Bi|** per subject, test these values against zero.
- **Second-level statistic**: Parametric one-sample Chi2-test.
  Power = sum(|Ai-Bi|2), i=1..Nsubj ~ Chi2(Nsubj)
- Identifies **where and when** the conditions are different (sign not meaningful).
- Warning: Very sensitive test, with lots of false positive (all the brain can be "significant")

**|A| = |B|**: Parametric or non-parametric
- **First-level statistic**: Rectified and normalized subject averages.
  Proceed as in _Average: Group analysis_ to obtain two averages per subject: Ai and Bi.
- **Second-level statistic**: Parametric or non-parametric two-sample t-test, paired, two-tailed.
- This test does not consider the sign difference within a subject, and therefore cannot detect correctly when A and B have opposite signs. Works well and indicates **which condition has higher values** when A and B have the same sign within a subject.

**A = B**: Parametric or non-parametric [anatomy template only]
- **First-level statistic**: Normalized subject averages (not rectified, no projection needed).
  Proceed as in _Average: Single subject_ to obtain two averages per subject: Ai and Bi.
- **Second-level statistic**: Parametric or non-parametric two-sample t-test, paired, two-tailed.
- Applies only if all the subjects are sharing the same template anatomy.
  Not recommended when using individual anatomies because of the sign issue between subjects (the signs might be opposed between two subjects, and the projection of non-rectified values to a template might be inaccurate).

**Power(A) = 0**: Parametric
- **First-level statistic**: Rectified and normalized subject averages.
  Proceed as in _Average: Group analysis_ to obtain one average per subject #i: |Ai|.
- **Second-level statistic**: Parametric one-sample Chi2-test.
  PowerA = sum(|Ai|2), i=1..Nsubj ~ Chi2(Nsubj).

### Statistics: Group analysis, between subjects

**|G1| = |G2|**: Non-parametric
- **First-level statistic**: Rectified and normalized subject averages.
  Proceed as in _Average: Group analysis_ to obtain one average per subject.
- **Second-level statistic**: Non-parametric two-sample t-test, **independent**, two-tailed.

**Power(G1) = Power(G2)**: Parametric
- **First-level statistic**: Rectified and normalized subject averages.
  Proceed as in _Average: Group analysis_ to obtain one average per subject: |Ai|.
- **Second-level statistic**: Parametric two-sample power F-test.
  PowerG1 = sum(Ai2), i=1..N1 ~ Chi2(N1)
  PowerG2 = sum(Aj2), j=1..N2 ~ Chi2(N2)
  F(N1,N2) = (PowerG1 / N1) / (PowerG2 / N2)

---

## Section: Unconstrained cortical sources

Three values for each grid point, corresponding to the three dipoles orientations (X,Y,Z).
We want only one statistic and one p-value per grid point in output.

### Averages

- Proceed as indicated above for constrained cortical sources.
- Just replace the step **Rectify** with **Flatten** (process: Sources > Unconstrained to flat map).
- The operator |A| has to be interpreted as "norm of the three orientations":
  |A| = sqrt(Ax2 + Ay2 + Az2)

### Statistics: Single subject

**|mean(A)| = |mean(B)|**: Non-parametric
- Compute source maps for each trial (unconstrained, no normalization).
- Non-parametric independent two-sample "absolute mean test", independent, two-tailed.
  T = (|mean(A)|-|mean(B)|) / sqrt(|var(A)|/NA + |var(B)|/NB)
- Provides at the time a correct estimation of the difference (where and when) and the direction (which condition has higher values).

### Statistics: Group analysis, within subject

**Power(A-B) = 0**: Parametric
- **First-level statistic**: Flattened difference of normalized averages.
  Proceed as in _Difference of averages: Within subjects_, but stop before the group average (after step #8). You obtain one measure **|Ai-Bi|** per subject, test these values against zero.
- **Second-level statistic**: Parametric one-sample Chi2-test for unconstrained sources.
  Power = sum(|Ai-Bi|2), i=1..Nsubj ~ Chi2(3*Nsubj)
- Identifies **where and when** the conditions are different (sign not meaningful).
- Warning: Very sensitive test, with lots of false positive (all the brain can be "significant")

**|A| = |B|**: Parametric or non-parametric
- **First-level statistic**: Flattened and normalized subject averages.
  Proceed as in _Average: Group analysis_ to obtain two averages per subject: Ai and Bi.
- **Second-level statistic**: Parametric or non-parametric two-sample t-test, paired, two-tailed.
- This test does not consider the sign difference within a subject, and therefore cannot detect correctly when A and B have opposite signs. Works well and indicates **which condition has higher values** when A and B have the same sign within a subject.

**Power(A) = 0**: Parametric
- **First-level statistic**: Flattened and normalized subject averages.
  Proceed as in _Average: Group analysis_ to obtain one average per subject #i: |Ai|.
- **Second-level statistic**: Parametric one-sample Chi2-test for unconstrained sources.
  PowerA = sum(|Ai|2) = sum(Aix2+Aiy2+Aiz2), i=1..Nsubj ~ Chi2(3*Nsubj).

### Statistics: Group analysis, between subjects

**|G1| = |G2|**: Non-parametric
- **First-level statistic**: Flattened and normalized subject averages.
  Proceed as in _Average: Group analysis_ to obtain one average per subject.
- **Second-level statistic**: Non-parametric two-sample t-test, **independent**, two-tailed.

**Power(G1) = Power(G2)**: Parametric
- **First-level statistic**: Flattened and normalized subject averages.
  Proceed as in _Average: Group analysis_ to obtain one average per subject: |Ai|.
- **Second-level statistic**: Parametric two-sample power F-test (unconstrained sources).
  PowerG1 = sum(Aix2+Aiy2+Aiz2), i=1..N1 ~ Chi2(3*N1)
  PowerG2 = sum(Ajx2+Ajy2+Ajz2), j=1..N2 ~ Chi2(3*N2)
  F = (PowerG1 / N1) / (PowerG2 / N2) ~ F(3*N1,3*N2)

---

## Section: Regions of interest (scouts)

### Statistics: Single subject

- Even within-subject cortical maps have sign ambiguities. MEG/EEG source mapping has limited spatial resolution and sources in opposing sulcal/gyral areas are typically reconstructed with inverted signs (constrained orientations only). Averaging activity in cortical regions of interest (scouts) would thus lead to signal cancelation. To mitigate this issue, Brainstorm uses algorithms to change the polarity of individual source time series before averaging across a scout cortical region. Please note however that the polarity of the resulting time series remains ambiguous, as it is determined by statistical considerations, not by physiological information.
- We therefore recommend that you **perform subject-wise averaging/contrast before averaging scout time series**. You may also consider aggregating scout source time series using PCA instead of averaging, **across all files** (all epochs and conditions) from a subject together, ensuring the same component is applied everywhere and therefore mitigating further some of the ambiguities concerning the polarity of the source time series.

### Statistics: Group analysis, within subject

- Comparison of scout time series between subjects is tricky because there is no way to avoid sign ambiguity for different subjects. Thus there are no clear recommendations. Rectifying before comparing scout time series between subjects can be a good idea or not depending on different cases.
- Having a good understanding of the data (multiple inspections across channels/sources/subjects) can offer hints whether rectifying the scout time series is a good idea. Using unconstrained cortical maps to create the scout time series can ameliorate ambiguity concerns.

---

## Section: Time-frequency maps

### Average: Single subject

- **Single trials**: Compute time-frequency maps for each trial (**magnitude**, no normalization).
  It is a more standard analysis to take the square root of power before a t-test.
- **Subject average**: Average the time-frequency maps together, separately for each condition. This can be done automatically when computing the TF decompositions (option "Save averaged time-frequency maps" in the process options).
- The values are all strictly positive, there is no sign ambiguity: you can directly subtract the averages of the two conditions and interpret the sign of the difference.
- If you average time-frequency maps computed on sensor-level data, the same limitations apply as for averaging sensor level data (see sections about MEG and EEG recordings above).

### Average: Group analysis

1. **Subject averages**: Compute within-subject averages for all the subjects, as described above.

2. **Normalize** the subject averages: ERD/ERS or Z-score wrt baseline.

3. **Group average**: Compute grand averages of all the subjects.

4. **Difference of averages**: Simply compute the difference of the group averages.

### Statistics: Single subject

**A = B**: Parametric or non-parametric
- Compute time-frequency maps for each trial (**magnitude**, no normalization).
- Parametric or non-parametric two-sample t-test, independent, two-tailed.

### Statistics: Group analysis, within subject

**A = B**: Parametric or non-parametric [anatomy template only]
- **First-level statistic**: Normalized subject averages (ERS/ERD or Z-score).
  Proceed as in _Average: Group analysis_ to obtain two averages per subject: Ai and Bi.
- **Second-level statistic**: Parametric or non-parametric two-sample t-test, paired, two-tailed.

### Statistics: Group analysis, between subjects

**G1 = G2**: Non-parametric
- **First-level statistic**: Normalized subject averages (ERS/ERD or Z-score).
  Proceed as in _Average: Group analysis_ to obtain one average per subject.
- **Second-level statistic**: Parametric or non-parametric two-sample t-test, independent, two-tailed.

---

## Internal Links

- [Introduction](https://neuroimage.usc.edu/brainstorm/Introduction)
- [Download](https://neuroimage.usc.edu/bst/download.php)
- [Installation](https://neuroimage.usc.edu/brainstorm/Installation)
- [Tutorials](https://neuroimage.usc.edu/brainstorm/Tutorials)
- [Forum](https://neuroimage.usc.edu/forums/)
- [Tutorial 25: Difference](https://neuroimage.usc.edu/brainstorm/Tutorials/Difference)
- [Tutorial 26: Statistics](https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics)
- [Tutorial 28: Scripting](https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting)

---

Tutorials/Workflows (last edited 2023-06-05 18:42:05 by SylvainBaillet)
