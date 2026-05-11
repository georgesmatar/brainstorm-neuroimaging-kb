# Tutorial 7: Event Markers — Structured Concepts

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers
**Authors:** Francois Tadel, Elizabeth Bock, John C Mosher, Raymundo Cassani
**Extracted:** 2026-05-04
**Prerequisites:** Tutorials 1-6 completed; raw file AEF#01 linked to database

---

## Overview

This tutorial covers the full lifecycle of event markers in Brainstorm: reviewing existing markers, creating new groups, adding simple and extended events, marking bad segments, attaching channel-specific events, adding notes, using HED tags, configuring keyboard shortcuts, and saving modifications. Particular emphasis is placed on the non-destructive annotation model where all modifications are stored in the database link file, never in the original raw recording.

---

## Steps — Ten Dimensions Framework

### Step 1: Lists of Events — Exploring Existing Markers

| Dimension | Detail |
|---|---|
| **What** | Open raw MEG file and review existing event groups (standard, deviant, button) in the Events section of the Record tab. |
| **Why** | Understanding which events exist and their timing is prerequisite to any trial-based analysis or artifact identification. |
| **Data** | Continuous MEG recording (AEF#01); event markers in data_0raw_*.mat. |
| **Formats** | `.mat` (data_0raw_*.mat), `.ds` |
| **Math** | N/A — UI exploration step |
| **Failures** | Events not loading may indicate corrupted link file or unsupported format. |
| **Verify** | Left panel shows three groups: standard (200), deviant (40), button (40); clicking group shows timestamps; clicking timestamp jumps viewer. |
| **Epilepsy** | Direct — clinical EEG review uses this interface to navigate seizure onsets, interictal discharges, and annotations. |
| **Connectivity** | Indirect — event timing defines epochs for event-related connectivity analyses. |
| **Pipeline** | First step in event-based analysis; event groups define epoching conditions. |

**Setup Parameters:**

| Parameter | Value | Notes |
|---|---|---|
| Montage | CTF LT | Left temporal display for auditory experiment |
| DC button | Selected | DC offset removal active |
| Page duration | 3 seconds | Visible recording window |

---

### Step 2: Adding Events

| Dimension | Detail |
|---|---|
| **What** | Create new event groups and add individual occurrences at specified time points using menus, right-click, or keyboard shortcut E. |
| **Why** | Manual marking needed for analyst-identified phenomena (artifacts, unusual patterns) not in automated triggers. |
| **Data** | Continuous MEG recording; existing event structure. |
| **Formats** | `.mat` (data_0raw_*.mat) |
| **Math** | Times stored as round(t * sfreq) / sfreq to align on exact samples. |
| **Failures** | Dense displays make time selection difficult; Shift+click bypasses this. |
| **Verify** | New group in left panel with incrementing count; colored dots appear at marked times. |
| **Epilepsy** | Direct — neurologists manually mark epileptic discharges (spikes, sharp waves, ictal onsets) during clinical EEG review. |
| **Connectivity** | Indirect — manually marked events can define custom trial types for connectivity analyses. |
| **Pipeline** | Feeds into epoching (Tutorial 15); manually added events become trial definitions. |

**Keyboard Shortcuts:**

| Key | Action |
|---|---|
| E | Add / delete event at cursor |
| Shift+click | Set time in dense display |

---

### Step 3: Extended Events

| Dimension | Detail |
|---|---|
| **What** | Create events spanning a time range by selecting a window before adding the marker. |
| **Why** | Artifacts, seizures, and sleep stages occupy a duration rather than a single time point. |
| **Data** | Continuous MEG recording; time range selection. |
| **Formats** | `.mat`; extended events stored as [2 x Nevt] times matrix (start row, end row) |
| **Math** | N/A — time range storage. |
| **Failures** | Cannot mix simple and extended events within one group; first event type determines group type permanently. |
| **Verify** | Extended events display as horizontal bars rather than single dots in the viewer. |
| **Epilepsy** | Direct — seizure onset-to-termination is an extended event; ictal segments marked as BAD or analyzed separately. |
| **Connectivity** | Direct — extended events define analysis windows for interictal or ictal connectivity. |
| **Pipeline** | BAD extended events feed into artifact rejection during epoching. |

---

### Step 4: Bad Segments

| Dimension | Detail |
|---|---|
| **What** | Mark contaminated recording intervals as BAD using Ctrl+B or Events > Reject time segment. |
| **Why** | Artifact-contaminated data must be excluded from averaging and connectivity analysis. |
| **Data** | Continuous MEG recording; identified artifact time windows. |
| **Formats** | `.mat` (data_0raw_*.mat) |
| **Math** | N/A — marking step; any group name containing 'BAD' receives bad segment designation. |
| **Failures** | Unmarked artifacts contaminate epoched data; multiple BAD group names allow artifact type tracking. |
| **Verify** | BAD event group created; during epoching, trials overlapping BAD are flagged and excluded. |
| **Epilepsy** | Direct — ictal and peri-ictal periods marked BAD to prevent contamination of interictal analyses. |
| **Connectivity** | Direct — bad segment marking prevents artifactual connectivity values. |
| **Pipeline** | Respected during epoching (Tutorial 15) and averaging (Tutorial 16); critical quality control. |

**Parameters:**

| Parameter | Value | Notes |
|---|---|---|
| Keyboard shortcut | Ctrl + B | Mark selected window as bad |
| BAD naming | Any string containing 'BAD' | Multiple BAD groups allowed |

---

### Step 5: Channel Events

| Dimension | Detail |
|---|---|
| **What** | Attach event markers to specific channels rather than the full recording using Ctrl+E. |
| **Why** | Clinical EEG review requires marking activity on individual channels (epileptic discharges on specific electrodes). |
| **Data** | Selected channels; current time cursor position. |
| **Formats** | `.mat`; channels stored in sFile.events.channels cell array |
| **Math** | N/A — annotation step. |
| **Failures** | Channel must be selected before creating channel event; Escape deselects current channel. |
| **Verify** | Event marker appears on specific channel; channel name in event times list next to timestamp. |
| **Epilepsy** | Direct — standard method for marking ictal onsets, interictal discharges, HFOs on specific SEEG/scalp EEG channels. |
| **Connectivity** | Indirect — channel-level events inform which nodes are involved in epileptic network activity. |
| **Pipeline** | Channel events feed into epoch extraction and channel-specific analysis windows. |

**Parameters:**

| Parameter | Value | Notes |
|---|---|---|
| Keyboard shortcut | Ctrl + E | Add channel event on selected channel |

---

### Step 6: Custom Keyboard Shortcuts

| Dimension | Detail |
|---|---|
| **What** | Assign keys 1-9 to specific event groups with simple, extended, or full-page marking modes. |
| **Why** | Manual annotation of long recordings is impractical without shortcuts; full-page mode enables sleep staging. |
| **Data** | Recording display; event group list. |
| **Formats** | N/A — UI configuration |
| **Math** | N/A — UI configuration step |
| **Failures** | Full-page mode auto-advances; misconfiguration can skip or double-mark pages. |
| **Verify** | Pressing assigned number key creates correct event type at configured position. |
| **Epilepsy** | Direct — rapid spike and seizure marking during long epilepsy monitoring review sessions. |
| **Connectivity** | Indirect — speeds up annotation that feeds connectivity epoch definitions. |
| **Pipeline** | Annotation efficiency tool; outputs feed into epoching and connectivity. |

**Shortcut Types:**

| Type | Behavior |
|---|---|
| Simple | Event at red time cursor position |
| Full page | Extended event spanning entire page; auto-advance to next page (sleep staging) |
| Extended | Extended event with time window around cursor |

---

### Step 7: Saving Modifications

| Dimension | Detail |
|---|---|
| **What** | Save event modifications to the database link file (not the original raw file) using File > Save modifications. |
| **Why** | Without saving, annotations are lost on crash or file close; original file is never modified. |
| **Data** | Modified event structure in memory. |
| **Formats** | `.mat` (data_0raw_*.mat) |
| **Math** | N/A — file I/O step |
| **Failures** | Modifications saved to link only; events not visible in original .ds in other protocols or external programs. |
| **Verify** | Events persist after closing and reopening the database link file. |
| **Epilepsy** | Direct — preserving clinical annotations (seizure markings, spike counts) essential for reproducibility. |
| **Connectivity** | Indirect — saved events are input to connectivity epoch extraction. |
| **Pipeline** | Perform regularly; automatic prompt appears when closing file if unsaved changes exist. |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Event marker | Time-stamped label indicating a stimulus, response, artifact, or phenomenon of interest | signal |
| Event group | Named collection of occurrences sharing label and color | software |
| Simple event | Single time-point event marker | signal |
| Extended event | Time-range event with explicit start and end | signal |
| BAD segment | Extended event group containing 'BAD' — excluded from analysis | signal |
| Channel event | Event attached to a specific channel for channel-level annotation | signal |
| HED tags | Hierarchical Event Descriptors — standardized machine-readable event vocabulary | software |
| sFile structure | Brainstorm internal structure for continuous file I/O functions | format |
| data_0raw_*.mat | Database link file storing metadata and annotations without raw data | format |
| ChannelFlag | Vector marking channels as good (+1) or bad (-1) | signal |
| CTagger | External GUI for creating and editing HED tags | software |

---

## Menu Paths (Complete List)

**Events menu:**
- `Events > Add group`
- `Events > Delete group`
- `Events > Rename group`
- `Events > Set color`
- `Events > Show/hide group` (H)
- `Events > Mark group as bad`
- `Events > Sort groups`
- `Events > Merge groups`
- `Events > Duplicate groups`
- `Events > Convert to simple events`
- `Events > Convert to extended events`
- `Events > Set channel info`
- `Events > Combine stim/response`
- `Events > Detect multiple responses`
- `Events > Group by name`
- `Events > Group by time`
- `Events > Add time offset`
- `Events > Show HED tags`
- `Events > Edit HED tags with CTagger`
- `Events > Uniform HED tags in protocol`
- `Events > Edit keyboard shortcuts`
- `Events > Reject time segment` (Ctrl+B)
- `Events > Add / delete event` (E)
- `Events > Jump to previous/next event` (Shift + left/right)

**File menu:**
- `File > Save modifications`
- `File > Import in database`
- `File > Import HED tags from file`
- `File > Add events from file`
- `File > Read events from channel`
- `File > Detect analog triggers`
- `File > Export all events`
- `File > Export selected events`
- `File > Export HED tags to file`

---

## data_0raw_*.mat Structure

| Field | Description |
|---|---|
| F | sFile structure documenting the continuous raw file |
| Comment | Display string in database explorer |
| Time | First and last recorded time points |
| ChannelFlag | [Nchannels x 1] good (+1) / bad (-1) channel list |
| DataType | 'raw' = link to continuous file; 'recordings' = imported epoch |
| Device | Recording acquisition system |
| Leff | Effective average count |
| History | Brainstorm operations on file |

## sFile Structure (Key Fields)

| Field | Description |
|---|---|
| filename | Full raw file path |
| format | File format identifier |
| prop.times | First/last recorded time points |
| prop.sfreq | Sampling frequency |
| prop.currCtfComp | Current CTF compensation level |
| prop.destCtfComp | Target CTF compensation (usually 3) |
| events.label | Event group name |
| events.color | [r,g,b] group color |
| events.times | [1 x Nevt] or [2 x Nevt] event times in seconds |
| events.channels | {1 x Nevt} cell array of channel name arrays |
| events.notes | {1 x Nevt} comment cell array |
| events.hedTags | {1 x N} HED tag cell array |
| channelflag | Good/bad channel list |

---

## Mathematical Concepts

| Concept | Formula | Description |
|---|---|---|
| Sample-aligned time storage | t = round(t * sfreq) / sfreq | Event times aligned to nearest sample boundary |

---

## Concept Connections

| From | Relationship | To |
|---|---|---|
| Event markers | prerequisite | Epoching |
| BAD segments | enables | Artifact rejection |
| Simple events | contrasts | Extended events |
| Channel events | enables | SEEG spike marking |
| HED tags | is_a_type_of | Event markers |
| Link to raw file | enables | Event modifications |
| Event groups | enables | Condition labels |

---

## Clinical Connections

- Channel events are the standard method for marking epileptic discharges on specific SEEG or scalp EEG electrodes.
- BAD segment marking prevents seizure artifact from contaminating interictal analyses.
- Custom keyboard shortcuts enable efficient spike counting and seizure marking in long epilepsy monitoring.
- Event notes allow neurologists to add clinical observations directly to time-stamped markers.
- Multiple BAD groups enable classification of artifact types separately from ictal events.

## Content Gaps

- [CONTENT GAP: HED tags tutorial referenced but not detailed in this tutorial]
- [CONTENT GAP: External event file formats supported by 'Add events from file' not enumerated]

---

_Research and education only. Not medical advice._
