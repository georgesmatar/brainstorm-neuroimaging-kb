# Tutorial 12: Artifact Detection — Concepts

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect
**Tutorial number:** 12
**Extraction quality:** full
**Extracted:** 2026-05-04
**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet

---

## Overview

This tutorial covers automated detection of physiological artifacts (cardiac, ocular) in MEG/EEG continuous recordings. It introduces the heartbeat detection, blink detection, simultaneous event removal, and shape-based event classification processes. It also documents custom threshold-based detection for any artifact type and provides troubleshooting guidance for detection failures.

**Prerequisites:**
- Tutorial 9: PipelineEditor
- Tutorial 10: ArtifactsFilter
- Tutorial 11: BadChannels
- Tutorial 7: EventMarkers (manual event marking as fallback)

---

## Steps with Ten Dimensions

### Step 1: Observation — Visual Identification of Artifacts

| Dimension | Detail |
|---|---|
| **What** | Open run #01 in the MEG viewer, configure 3-second column display, identify blinks (VEOG at ~20.8s) and heartbeats (ECG at ~19.8s) and their propagation to MEG sensors. |
| **Why** | Visual inspection establishes ground truth and confirms ECG/EOG channel quality before running automated detection. |
| **Input** | Raw MEG recording (run #01) with ECG and VEOG channels; continuous recordings. |
| **Output** | Visual confirmation of artifact morphology; verification that ECG and VEOG channels are usable as detection references. |
| **Key Parameters** | Page: 3s; Layout: Columns; Sensor group: CTF LT |
| **Common Mistakes** | Not verifying ECG/EOG channel quality before automated detection. Missing that poor ECG quality causes missed/false detections. |
| **Clinical Relevance** | In epilepsy SEEG/EEG, cardiac artifacts can mimic spike-wave complexes; visual pre-inspection is essential before automated removal. |
| **Mathematical Basis** | N/A — visual inspection step |
| **Limitations** | Subjective; cannot reliably find all artifact occurrences in long recordings without automation. |
| **Related Concepts** | EOG, ECG, Artifact morphology, Event markers, CTF sensor groups |

---

### Step 2: Detect Heartbeats

| Dimension | Detail |
|---|---|
| **What** | Run Artifacts > Detect heartbeats using ECG channel to automatically mark all cardiac events in the recording. |
| **Why** | Cardiac artifacts contaminate all MEG sensors; detection is required as training data for subsequent SSP/ICA cleaning. |
| **Input** | Raw continuous MEG recording with functioning ECG channel; run #01 selected. |
| **Output** | 'cardiac' event markers added; 464 events for 360s (average 77 bpm). |
| **Key Parameters** | Channel: ECG; Time window: All file; Event name: cardiac |
| **Common Mistakes** | Using a noisy ECG channel. Not verifying event count against expected heart rate (~360–480 events for 360s). |
| **Clinical Relevance** | Cardiac artifact removal is critical; heartbeat artifacts can mimic interictal spike morphology in epilepsy recordings. |
| **Mathematical Basis** | QRS peak detection on ECG channel [UNCERTAIN: exact algorithm not specified in source]. |
| **Limitations** | Requires clean ECG; fails with saturated or poorly connected electrode. Simultaneous removal step required before SSP. |
| **Related Concepts** | ECG, QRS complex, SSP cleaning, Cardiac artifact, Event markers |

**Parameters:**

| Parameter | Value | Notes |
|---|---|---|
| Channel name | ECG | Must have clear QRS peaks |
| Time window | All file | Full recording recommended |
| Event name | cardiac | Used in subsequent SSP step |

**Expected result:** 464 cardiac events in run #01 (77 bpm average for 360s)

---

### Step 3: Detect Eye Blinks

| Dimension | Detail |
|---|---|
| **What** | Run Artifacts > Detect eye blinks using VEOG channel to automatically mark all blink events. |
| **Why** | Blink artifacts generate large frontal field distributions; systematic detection required for SSP/ICA-based removal. |
| **Input** | Raw continuous MEG recording with functioning VEOG channel. |
| **Output** | 'blink' event markers added; 15 events in run #01, 19 in run #02. |
| **Key Parameters** | Channel: VEOG; Time window: All file; Event name: blink |
| **Common Mistakes** | Using HEOG instead of VEOG (captures lateral saccades, not blinks). |
| **Clinical Relevance** | Unremoved blink artifacts can produce false frontal 'spikes' in scalp EEG epilepsy recordings. |
| **Mathematical Basis** | Threshold-based detection in 1.5–15 Hz band [UNCERTAIN: dedicated blink algorithm vs. generic threshold]. |
| **Limitations** | VEOG quality-dependent; frequent blinking may cause detection failures from event proximity. |
| **Related Concepts** | EOG, Blink artifact, VEOG, HEOG, SSP cleaning |

**Parameters:**

| Parameter | Value | Notes |
|---|---|---|
| Channel name | VEOG | Vertical electrooculogram |
| Time window | All file | Full recording recommended |
| Event name | blink | Used in subsequent SSP step |

---

### Step 4: Remove Simultaneous Blink and Heartbeat Events

| Dimension | Detail |
|---|---|
| **What** | Run Artifacts > Remove simultaneous to delete cardiac events occurring within 250 ms of a blink event. |
| **Why** | Composite blink+cardiac events contaminate SSP spatial component estimates if included in training data. |
| **Input** | 'cardiac' and 'blink' event markers already detected in the recording. |
| **Output** | Reduced cardiac event set: 465 → 456 in run #01; clean separation between artifact types. |
| **Key Parameters** | Remove: cardiac; When close to: blink; Minimum delay: 250 ms |
| **Common Mistakes** | Skipping this step, leading to contaminated SSP filters. Too-short minimum delay leaving composite events. |
| **Clinical Relevance** | Indirect — clean artifact training data is prerequisite for accurate SSP-based artifact removal in epilepsy MEG. |
| **Mathematical Basis** | Remove cardiac events where |t_cardiac - t_blink| < 250 ms. |
| **Limitations** | Excessive removal possible if blink and cardiac rates are both high. |
| **Related Concepts** | SSP cleaning, Event markers, Artifact separation |

**Parameters:**

| Parameter | Value | Notes |
|---|---|---|
| Remove events named | cardiac | Events to remove when overlapping |
| When too close to | blink | Reference proximity event |
| Minimum delay | 250 ms | Exclusion window |

---

### Step 5: Run #02 — Batch Processing via Pipeline

| Dimension | Detail |
|---|---|
| **What** | Apply the same three-step detection sequence to run #02 via pipeline editor. |
| **Why** | Consistent parameters across runs ensures methodological uniformity. |
| **Input** | Run #02 raw recording in Process1. |
| **Output** | 472 cardiac events and 19 blink events in run #02. |
| **Key Parameters** | Same as run #01 detection steps |
| **Common Mistakes** | Not verifying event counts as sanity check on detection consistency across runs. |
| **Clinical Relevance** | Indirect — batch consistency across sessions is essential for multi-session epilepsy studies. |
| **Mathematical Basis** | N/A — pipeline execution step |
| **Limitations** | Legitimate count differences between runs may reflect real physiological changes. |
| **Related Concepts** | Pipeline editor, Batch processing |

---

### Step 6: Artifacts Classification by Shape Correlation

| Dimension | Detail |
|---|---|
| **What** | Run Events > Classify by shape to group detected events into subcategories based on waveform correlation > 0.8; categories with fewer than 5 events auto-deleted. |
| **Why** | Mixed-morphology events in an artifact category contaminate SSP training; classification isolates clean exemplars. |
| **Input** | Detected event markers (e.g., 'blink') in a recording. |
| **Output** | Multiple sub-categories (blink, blink2, blink3, etc.); small categories (<5 events) deleted. |
| **Key Parameters** | Correlation threshold: 0.8; Minimum events per category: 5 |
| **Common Mistakes** | Enabling classification when a single clean event morphology is expected — creates unnecessary subcategories. |
| **Clinical Relevance** | Indirect — morphological purity of SSP training data improves cleaning quality in epilepsy patients with variable artifact shapes. |
| **Mathematical Basis** | Waveform similarity > 0.8 for grouping [UNCERTAIN: exact correlation metric not specified]. |
| **Limitations** | Highly variable artifact morphology may fragment events into many small categories that get deleted. |
| **Related Concepts** | SSP cleaning, Waveform similarity, Event classification |

---

### Step 7: Custom Threshold-Based Event Detection

| Dimension | Detail |
|---|---|
| **What** | Use the generic threshold-based detection process with user-defined frequency bands and amplitude thresholds to detect custom artifact types. |
| **Why** | Non-standard artifacts not covered by dedicated processes (e.g., muscle bursts, electrode pops) require custom detection. |
| **Input** | Raw continuous recordings; knowledge of artifact frequency content and amplitude range. |
| **Output** | Custom event markers at detected artifact occurrences. |
| **Key Parameters** | Frequency band: 1.5–15 Hz (EOG) or 10–40 Hz (ECG); Threshold: 2–4 x std; Min inter-event: 500 ms (ECG type) |
| **Common Mistakes** | Too-low threshold → excessive false positives. Too-high threshold → missed detections. |
| **Clinical Relevance** | Custom detection can be adapted for automated interictal spike detection (0.5–70 Hz, calibrated threshold), though dedicated tools are preferred. |
| **Mathematical Basis** | Band-pass filter → z-score thresholding: detect if \|x_filtered(t)\| > N * std(x_filtered). Optional minimum inter-event interval. |
| **Limitations** | Non-specific; threshold must be carefully calibrated to avoid conflating artifact detection with genuine epileptic activity. |
| **Related Concepts** | Threshold detection, Band-pass filtering, Standard deviation, Artifact events |

**Parameters:**

| Parameter | EOG type | ECG type | Notes |
|---|---|---|---|
| Frequency band | 1.5–15 Hz | 10–40 Hz | Band-pass before thresholding |
| Threshold | 2 x std | 4 x std | Higher for less-frequent events |
| Min inter-event duration | — | 500 ms | Prevents double-detection |

---

### Step 8: Troubleshooting Failed Detection

| Dimension | Detail |
|---|---|
| **What** | Adjust threshold and frequency band parameters when detection produces zero or excessive events; fall back to manual marking if needed. |
| **Why** | Detection failures block SSP/ICA cleaning; parameter adjustment or manual marking must restore the pipeline. |
| **Input** | Failed detection output. |
| **Output** | Revised detection with acceptable event count. |
| **Key Parameters** | Decrease threshold if nothing detected; increase if too many; disable classification if too many categories. |
| **Common Mistakes** | Not adjusting parameters before re-running; not considering manual marking as valid alternative. |
| **Clinical Relevance** | Indirect — robust detection is prerequisite for artifact cleaning in any validated epilepsy pipeline. |
| **Mathematical Basis** | N/A — parameter adjustment step |
| **Limitations** | Some recordings may require manual marking due to insufficient reference channel quality. |
| **Related Concepts** | Threshold adjustment, Manual event marking, EventMarkers tutorial |

---

### Step 9: Other Detection Processes

| Process | Purpose | Notes |
|---|---|---|
| Events > Detect analog trigger | Channels with stable baseline; detects simple events at start | Examples: audio, photodiode, saccade |
| Events > Detect custom events | Detects simple events at peak | Examples: jump detection, muscle activity |
| Events > Detect events above threshold | Extended events when signal exceeds threshold; can convert to simple events | Menu: Events > Convert to simple event |
| Artifacts > Detect bad channels: Peak-to-peak | Imported: reject channels/trials; Raw: create bad events | "Not always a good marker of quality" (source) |
| Artifacts > Detect bad: amplitude and gradient | Imported: reject trials; Raw: create bad events on all channels | Auto threshold: N x MAD |
| Events > Detect other artifacts | See Bad Segments tutorial | — |
| Events > Detect movement | See Movement Detect tutorial | — |
| Synchronize > Transfer events | See Eye tracker Synchronization tutorial | — |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Electrooculogram (EOG) | Electrical signal recording eye movement; VEOG = vertical (blinks), HEOG = horizontal (saccades). | signal |
| Electrocardiogram (ECG) | Cardiac electrical signal showing P, QRS, T waves; used as heartbeat detection reference. | signal |
| QRS complex | Prominent ECG peak from ventricular depolarization; timing marker for heartbeat events. | signal |
| Cardiac artifact | Regular pulsatile MEG/EEG contamination from cardiac electromagnetic field. | signal |
| Blink artifact | Large frontal MEG/EEG deflection from eyelid closure and corneoretinal potential shift. | signal |
| Artifact event marker | Timestamp annotation labeling artifact occurrence; training data for SSP/ICA cleaning. | software |
| Shape correlation classification | Grouping detected events by waveform similarity (>0.8); removes atypical events from SSP training. | algorithm |
| Threshold-based detection | Flags time points where band-pass filtered signal exceeds N standard deviations. | algorithm |
| Remove simultaneous events | Deletes events of one type when occurring within a time window of another type. | algorithm |
| Median absolute deviation (MAD) | Robust variability measure; used as basis for auto-threshold in artifact detection. | statistics |
| Peak-to-peak amplitude | max(x) - min(x) within a window; simple artifact detection metric. | signal |
| Gradient threshold | Maximum signal rate of change |dx/dt|; detects abrupt transitions. | signal |

---

## Menu Paths

- `Artifacts > Detect heartbeats`
- `Artifacts > Detect eye blinks`
- `Artifacts > Remove simultaneous`
- `Artifacts > Detect bad channels: Peak-to-peak`
- `Artifacts > Detect bad: amplitude and gradient thresholds`
- `Events > Classify by shape`
- `Events > Detect analog trigger`
- `Events > Detect custom events`
- `Events > Detect events above threshold`
- `Events > Convert to simple event`
- `Events > Detect other artifacts`
- `Events > Detect movement`
- `Synchronize > Transfer events`

---

## Parameters Table

| Parameter | Value | Range | Notes |
|---|---|---|---|
| Heartbeat channel | ECG | Channel name | Run #01: 464 events (77 bpm avg) |
| Blink channel | VEOG | Channel name | Run #01: 15 events; Run #02: 19 events |
| Simultaneous min delay | 250 ms | Positive ms | Cardiac within 250ms of blink → removed |
| Shape correlation threshold | 0.8 | 0–1 | Events grouped if pairwise correlation > 0.8 |
| Min events per category | 5 | Positive integer | Categories below this auto-deleted |
| EOG frequency band | 1.5–15 Hz | Hz range | Custom detection for slow blink-like artifacts |
| ECG frequency band | 10–40 Hz | Hz range | Custom detection for cardiac-like artifacts |
| EOG threshold | 2 x std | N x std | Lower for frequent events |
| ECG threshold | 4 x std | N x std | Higher for less-frequent events |
| ECG min inter-event | 500 ms | Positive ms | Prevents double-detection |

---

## Mathematical Concepts

| Concept | Formula | Description |
|---|---|---|
| Threshold detection | detect if \|x_filtered(t)\| > N * std(x_filtered) | Band-pass filtered signal compared to N-std threshold |
| Peak-to-peak amplitude | PtP = max(x[t:t+w]) - min(x[t:t+w]) | Signal range in a sliding window |
| Gradient | G(t) = \|x(t+1) - x(t)\| / dt | Instantaneous rate of signal change |
| Median absolute deviation | MAD = median(\|x_i - median(x)\|) | Robust scale estimator for auto-threshold |

---

## Concept Connections

| From | To | Relationship |
|---|---|---|
| Artifact detection | SSP cleaning | prerequisite |
| Heartbeat detection | ECG channel | prerequisite |
| Blink detection | VEOG channel | prerequisite |
| Remove simultaneous | SSP training data quality | enables |
| Shape classification | SSP training data purity | enables |
| Custom threshold detection | Band-pass filter | prerequisite |
| Peak-to-peak detection | Bad channel detection | is_a_type_of |
| Artifact events | Bad segments | enables |

---

## Epilepsy Research Connections

- Cardiac artifacts can mimic interictal spike morphology; unremoved cardiac contamination leads to false spike detections in epilepsy MEG/EEG.
- Blink artifacts can produce false frontal 'spikes' in scalp EEG; critical to remove before frontal lobe epilepsy analysis.
- Custom threshold detection with epilepsy-appropriate frequency bands (0.5–70 Hz) can be adapted for spike detection, but purpose-built tools with higher specificity are preferred for clinical research.
- Peak-to-peak and gradient thresholds must be carefully calibrated in epilepsy recordings to avoid flagging genuine epileptic spikes as artifacts.

---

## Uncertainty and Content Gaps

- `[UNCERTAIN: exact QRS peak detection algorithm used by Detect heartbeats not specified in source]`
- `[UNCERTAIN: exact waveform similarity metric in Classify by shape not specified]`
- `[UNCERTAIN: whether blink detection uses dedicated algorithm or generic threshold process]`
- `[CONTENT GAP: movement detection tutorial content not covered here]`
- `[CONTENT GAP: eye tracker synchronization tutorial content not covered here]`

---

_Research and education only. Not medical advice._
