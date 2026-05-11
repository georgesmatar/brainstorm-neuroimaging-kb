---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect
tutorial_number: 12
tutorial_slug: artifactsdetect
fetched_at: 2026-05-04T00:00:00Z
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
    text: CreateProtocol
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy
    text: ImportAnatomy
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy
    text: ExploreAnatomy
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile
    text: ChannelFile
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw
    text: ReviewRaw
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows
    text: MultipleWindows
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers
    text: EventMarkers
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays
    text: StimDelays
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor
    text: PipelineEditor
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter
    text: ArtifactsFilter
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels
    text: BadChannels
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsSsp
    text: ArtifactsSsp
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments
    text: BadSegments
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching
    text: Epoching
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging
    text: Averaging
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings
    text: ExploreRecordings
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps
    text: Colormaps
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters
    text: ChannelClusters
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel
    text: HeadModel
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance
    text: NoiseCovariance
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
    text: SourceEstimation
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
    text: Scouts
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency
    text: TimeFrequency
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Difference
    text: Difference
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
    text: Statistics
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows
    text: Workflows
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
    text: Scripting
extraction_quality: complete
extraction_notes: Content extracted via WebFetch. All headers, sections, menu paths, parameters, process names, and links captured. Authors and tutorial navigation preserved.
---

# Tutorial 12: Artifact detection

**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet

---

"Most of the events that contaminate the MEG/EEG recordings are not persistent, span over a large frequency range or overlap with the frequencies of the brain signals of interest."

---

## Contents

1. Observation
2. Detection: Heartbeats
3. Detection: Blinks
4. Remove simultaneous blinks/heartbeats
5. Run #02: Running from a script
6. Artifacts classification
7. Detection: Custom events
8. In case of failure
9. Other detection processes
10. Additional documentation

---

## Observation

- Run #01: Double-click on the link to show the MEG sensors
- Configuration: Page of 3 seconds, view in columns, selection of "CTF LT" sensors
- EOG channels: VEOG (Vertical electrooculogram) and HEOG (Horizontal electrooculogram)
- ECG: Recorded with bipolar montage across chest showing P, QRS and T waves
- Find a blink using F3 shortcut
- Amplitude scale adjustable; uncheck AS button to keep scale fixed
- Example blink observed at 20.8s
- Heartbeat contamination peaks correspond to ECG signal (e.g., 19.8s)

---

## Detection: Heartbeats

**Menu path:** `Artifacts > Detect heartbeats`

**Parameters:**

| Parameter | Value |
|---|---|
| Channel name | ECG |
| Time window | All file |
| Event name | cardiac |

**Results:** 464 heartbeats detected for 360s (average 77bpm)

---

## Detection: Blinks

**Menu path:** `Artifacts > Detect eye blinks`

**Parameters:**

| Parameter | Value |
|---|---|
| Channel name | VEOG |
| Time window | All file |
| Event name | Blink |

**Results:** 15 detected blinks

---

## Remove simultaneous blinks/heartbeats

**Menu path:** `Artifacts > Remove simultaneous`

**Parameters:**

| Parameter | Value |
|---|---|
| Remove events named | cardiac |
| When too close to events | blink |
| Minimum delay between events | 250ms |

**Results:** cardiac events reduced from 465 to 456

---

## Run #02: Running from a script

Process sequence:

1. **Events > Detect heartbeats:** Channel ECG, "All file", event name "cardiac"
2. **Events > Detect eye blinks:** Channel VEOG, "All file", event name "blink"
3. **Events > Remove simultaneous:** Remove "cardiac", too close to "blink", delay 250ms

**Expected results:** 472 cardiac events and 19 blink events

---

## Artifacts classification

The algorithm classifies detected events by shape correlation (>0.8 threshold). Categories with fewer than 5 events are deleted. May create multiple categories like blink, blink2, blink3.

**Related process:** `Events > Classify by shape`

---

## Detection: Custom events

**Generic process parameters:**

| Parameter | EOG value | ECG value |
|---|---|---|
| Frequency band | 1.5–15 Hz | 10–40 Hz |
| Threshold | 2xStd | 4xStd |
| Minimum duration between two events | — | 500ms |
| Ignore the noisy segments | Option available | Option available |
| Enable classification | Option available | Option available |

---

## In case of failure

**Troubleshooting guidance:**

- Nothing detected: decrease threshold or adjust frequency band
- Too many events: increase threshold or minimum duration
- Too many categories: disable classification
- Manual marking alternative via Event markers tutorial

---

## Other detection processes

### Events > Detect analog trigger
- Used for channels with stable baseline
- Detects simple events at start
- Examples: audio, photodiode, saccade detection

### Events > Detect custom events
- Detects simple events at peak
- Examples: jump detection, muscle activity

### Events > Detect events above threshold
- Extended events when signal exceeds threshold
- Can convert to simple events (Start, Middle, or End)
- Menu: `Events > Convert to simple event`

### Events > Detect other artifacts
- See Bad Segments tutorial

### Events > Detect movement
- See Movement Detect tutorial

### Synchronize > Transfer events
- See Eye tracker Synchronization tutorial

### Artifacts > Detect bad channels: Peak-to-peak
- Imported data: Reject channels and trials
- Raw data: Create bad events
- [NOTE: "not always a good marker of channel quality"]

### Artifacts > Detect bad: amplitude and gradient thresholds
- Imported data: Reject trials
- Raw data: Create bad events on all channels
- Based on peak-to-peak amplitude and signal gradient
- Thresholds: auto (n times median absolute deviations) or manual

---

## Additional documentation

- Detect subject movements tutorial
- Synchronization with eye tracker tutorial

---

## Tutorial navigation (links found on page)

1. CreateProtocol — https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
2. ImportAnatomy — https://neuroimage.usc.edu/brainstorm/Tutorials/ImportAnatomy
3. ExploreAnatomy — https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreAnatomy
4. ChannelFile — https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile
5. ReviewRaw — https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw
6. MultipleWindows — https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows
7. EventMarkers — https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers
8. StimDelays — https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays
9. PipelineEditor — https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor
10. ArtifactsFilter — https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter
11. BadChannels — https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels
12. ArtifactsDetect — https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect (current)
13. ArtifactsSsp — https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsSsp
14. BadSegments — https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments
15. Epoching — https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching
16. Averaging — https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging
17. ExploreRecordings — https://neuroimage.usc.edu/brainstorm/Tutorials/ExploreRecordings
18. Colormaps — https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps
19. ChannelClusters — https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelClusters
20. HeadModel — https://neuroimage.usc.edu/brainstorm/Tutorials/HeadModel
21. NoiseCovariance — https://neuroimage.usc.edu/brainstorm/Tutorials/NoiseCovariance
22. SourceEstimation — https://neuroimage.usc.edu/brainstorm/Tutorials/SourceEstimation
23. Scouts — https://neuroimage.usc.edu/brainstorm/Tutorials/Scouts
24. TimeFrequency — https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency
25. Difference — https://neuroimage.usc.edu/brainstorm/Tutorials/Difference
26. Statistics — https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
27. Workflows — https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows
28. Scripting — https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
