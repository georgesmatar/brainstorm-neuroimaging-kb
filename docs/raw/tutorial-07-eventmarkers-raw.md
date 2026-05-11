---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers
tutorial_number: 7
tutorial_slug: eventmarkers
fetched_at: 2026-05-04T00:00:00
links_found:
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
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/HedTags
    text: HED tags
  - url: https://neuroimage.usc.edu/brainstorm/RaymundoCassani
    text: RaymundoCassani
  - url: http://moinmo.in/
    text: MoinMoin Wiki software
  - url: http://moinmo.in/Python
    text: Python
  - url: http://moinmo.in/GPL
    text: GPL license
  - url: http://validator.w3.org/check?uri=referer
    text: Valid HTML 4.01
extraction_quality: complete
extraction_notes: All sections extracted including full sFile structure documentation.
---

# Tutorial 7: Event Markers - Brainstorm

**Authors:** Francois Tadel, Elizabeth Bock, John C Mosher, Raymundo Cassani

## Table of Contents

1. Lists of events
2. Adding events
3. Extended events
4. Bad segments
5. Hide event groups
6. Channel events
7. Notes
8. HED tags
9. Display modes
10. Custom shortcuts
11. Saving modifications
12. Other menus
13. On the hard drive

---

## Lists of events

Colored dots appearing above recordings represent saved event markers, also referred to as "events," "markers," or "triggers." Some originate from stimulation computers (Psychtoolbox-3), while others capture subject responses from button boxes.

### Setup Instructions

- Open MEG recordings for file **AEF#01**
- Configure with Montage "CTF LT", [DC] button selected, 3-second pages
- All file markers display in the Events section of the Record tab

### Event Organization

**Left panel - Event groups with occurrence counts:**
- **200 standard** audio stimulations
- **40 deviant** audio stimulations
- **40 button** responses: Subject presses button with right index finger upon deviant presentation (high detection rate on this simple task)

**Right panel:** Lists time instants for selected events

### Interactive Features

The two lists function interactively:
- Clicking an event group (left) displays corresponding occurrences (right)
- Clicking a specific event (right) navigates the file viewer to that moment
- Clicking event dots in the MEG figure selects corresponding group and occurrence in Record tab

---

## Adding events

Event markers can represent stimulation triggers, subject responses, or analyst-identified phenomena during analysis (artifacts, brain activity patterns).

### Creating New Event Groups

1. Use menu: **Events > Add group**
2. Select new category to activate it (displays "x0" initially)

### Methods to Add Event Occurrences

Place time cursor (red vertical bar) at desired location, then use any method:

1. **Record tab:** Select **Events > Add / delete event**
2. **Time series figure:** Right-click > **Add / delete event**
3. **Time series figure:** Press key **E**

### Display Tips

For dense displays where selecting time proves difficult:
- Click outside white area (above figure) to set time
- Use shortcut **Shift+click**

### Removing Event Occurrences

Remove occurrences while preserving groups using any method:

1. **Record tab:** Select occurrence(s), press **Delete** key
2. **Time series figure:** Click event dot, right-click > **Add / delete event**
3. **Time series figure:** Click event dot, press key **E**

---

## Extended events

Create events with temporal extension (lasting multiple time samples), useful for defining bad recording segments.

### Creating Extended Events

1. In time series window, select time range (click + move)
2. Add event using menus or key **E**

### Key Constraint

The first occurrence added to an event group determines its type:
- **Simple events:** Single time point
- **Extended events:** Time range

Cannot mix types within a group. Attempting to add time segment to group with simple events produces error.

### Cleanup

Remove test event group by selecting it and pressing **Delete** key.

---

## Bad segments

Recording portions contaminated by subject-generated events (eye blinks, movements, heartbeats, teeth clenching) or environmental sources (equipment, elevators, cars, trains, building vibrations) should be marked as bad for later exclusion.

### Marking Bad Segments

Select time window, then tag as bad using one method:

1. **Record tab:** Select **Events > Reject time segment**
2. **Time series figure:** Right-click > **Reject time segment**
3. **Time series figure:** Press **Ctrl + B**

This creates new event group "BAD" with extended event.

### Later Processing

During epoching (extracting time blocks), trials containing bad segments import but receive bad designation and are ignored in subsequent analysis.

### Multiple Bad Groups

Create multiple bad segment groups to identify different artifact types. Any event group containing "BAD" tag receives bad segment designation.

---

## Hide event groups

When viewer contains numerous events, selective hiding improves visibility of relevant markers.

### Hiding Procedure

1. Select event group in record tab
2. Use menu **Events > Show/Hide group** or press **H**

Result: Event group appears greyed out, markers disappear from viewer.

---

## Channel events

Attach events to specific channels—useful for clinical EEG reviews where neurologists tag epileptic activity on channel subsets.

### Adding Channel Events

1. Select channels of interest (signals turn red)
2. Position time cursor (click white/grey figure areas or use **Shift+Click**)
3. Right-click > **Add/delete channel event** or press **Ctrl+E**

Result: Event marker appears on selected channel; channel name displays in event times list.

### Channel Deselection

Deselect channel by clicking again or press **Escape** before creating event on different channel.

### Alternate Method

With no channel selected:
1. Position time cursor
2. Right-click directly on target channel
3. Select "Add/delete channel event"

---

## Notes

Additional comments enhance event documentation, particularly valuable for clinical recording review.

### Adding Notes

1. Right-click any event marker or text (or double-click) > **Edit notes**
2. Enter display text

### Alternative Method

Double-click event in event times list (Brainstorm window)

---

## HED tags

Hierarchical Event Descriptors (HED) provide standardized, machine-readable event descriptions in neuroimaging datasets. Brainstorm supports viewing, editing, validating, and analytical use of HED tags.

**Reference:** [HED tags](https://neuroimage.usc.edu/brainstorm/Tutorials/HedTags) dedicated tutorial

---

## Display modes

Three display modes available for event markers: **dots**, **lines**, or **hidden**

**Access:** Select from display options menu or press **CTRL+L** multiple times

---

## Custom shortcuts

Streamline manual event addition (lengthy recordings, extensive marking) by associating keys 1-9 with event types.

### Shortcut Configuration

Menu: **Events > Edit keyboard shortcuts**

**Three event type options:**

1. **Simple:** Create event at red time cursor position
2. **Full page:** Create extended event spanning entire page, advance to next page (sleep staging application: 30-second blocks through entire file)
3. **Extended:** Create extended event with time window indicated right of panel around time cursor

---

## Saving modifications

### Cleanup

Delete created test event groups, retaining only initial ones (button, standard, deviant):
- Select groups, press **Delete**, or use **Events > Delete group**

### Save Behavior

When closing continuous file viewer or last figure showing raw file portion:
- Dataset unloads
- File releases
- Memory frees
- If events were edited, prompt asks to save modifications

### Modification Storage

Modifications save to database link ("Link to raw file") only, not original file. Changes visible when reopening database link but not original .ds file in other protocols or external programs.

### Regular Saving

Use menu: **File > Save modifications** in Record tab to periodically save work, limiting program/computer crash damage.

---

## Other menus

### File Menu

- **Import in database:** Import continuous file blocks into database (equivalent to right-click "Link to raw file" > Import in database)
- **Import HED tags from file:** Import HED tags from JSON sidecar file ([HED tags tutorial](https://neuroimage.usc.edu/brainstorm/Tutorials/HedTags))
- **Save modifications:** Save event modifications to database link
- **Add events from file:** Import events from external files (many formats supported)
- **Read events from channel:** Generate events from digital auxiliary channel information (stimulus channel)
- **Detect analog triggers:** Detect transition events in external analog channel (photodiode, microphone)
- **Export all events:** Save all events to external file
- **Export selected events:** Export only selected events
- **Export HED tags to file:** Save HED tags as JSON sidecar file ([HED tags tutorial](https://neuroimage.usc.edu/brainstorm/Tutorials/HedTags))

### Events Menu

- **Add group:** Create new event group
- **Delete group:** Delete selected groups (Shortcut: **Delete**)
- **Rename group:** Rename selected group (Shortcut: **double-click**)
- **Set color:** Change event group color
- **Show/hide group:** Show/hide selected groups (Shortcut: **H**)
- **Mark group as bad:** Add "bad" tag to event name for bad segment designation
- **Uniform protocol event color:** Use current file as seed, change indicated event colors across Protocol files
- **Sort groups:** Reorder groups by name or first occurrence time
- **Merge groups:** Combine two groups into new group (initial groups deleted; duplicate before merging to preserve)
- **Duplicate groups:** Copy selected event groups
- **Convert to simple events:** Convert extended event groups to simple events (one time point); option window asks whether to keep **first**, **middle**, **last** sample or **every sample**
- **Convert to extended events:** Convert simple events to fixed-length segments
- **Set channel info:** Update channel information for selected groups
- **Combine stim/response:** Create new groups based on stim/response logic (example: Stimulus A followed by response B or C; split A into AB and AC groups)
- **Detect multiple responses:** Find events too close together
- **Group by name:** Combine different groups by name
- **Group by time:** Combine simultaneous events into new groups
- **Add time offset:** Add constant time to all group events (compensate for delays)
- **Show HED tags:** Print HED tags for selected groups
- **Edit HED tags with CTagger:** Open CTagger GUI to create, edit, delete HED tags ([HED tags tutorial](https://neuroimage.usc.edu/brainstorm/Tutorials/HedTags))
- **Uniform HED tags in protocol:** Aggregate unique HED tags across files in Protocol, update all files
- **Edit keyboard shortcuts:** Custom key 1-9 associations with events
- **Reject time segment:** Mark current time selection as bad
- **Jump to previous/next event:** Browse through group markers (Shortcut: **Shift + left/right**)

---

## On the hard drive

### Link to Raw File Representation

"Link to raw file" nodes in database explorer are .mat files containing extracted header information from raw files—no complete recording copies.

### Information Storage

Additional Brainstorm interface information (event markers, bad channels, SSP projectors) saves only to "Link to raw file," not back to original raw files.

**File naming:** Names start with tag **data_0raw_**, sharing structure with imported epochs.

### File Exploration

Right-click files, use popup menus:
- **File > View file contents**
- **File > Export to Matlab**

---

## Link to Raw File Structure: data_0raw_*.mat

**Fields:**

- **F:** sFile structure completely documenting continuous raw file (for imported epochs, contains MEG/EEG recordings [Nchannels x Ntime])
- **Comment:** String representing file in database explorer
- **Time:** First and last recorded time points
- **ChannelFlag:** [Nchannels x 1] good/bad channel list (good=1, bad=-1)
- **DataType:** Data file type
  - 'raw' = Continuous raw file link
  - 'recordings' = Imported epoch
- **Device:** Recording acquisition system
- **Events:** Unused for links
- **T0:** Unused for links
- **Leff:** Effective average count = input files averaged for this file
- **History:** Brainstorm operations performed on file; use **File > View file history** menu for better view

---

## sFile Structure

Passed to all continuous file input/output functions.

**Properties:**

- **filename:** Full continuous raw file path
- **format:** Continuous raw file format
- **device:** Recording acquisition system (same as Link.Device)
- **condition:** Display folder name
- **comment:** Original file comment
- **byteorder:** Endianness ('l' = Little Endian, 'b' = Big Endian)
- **prop:** Basic recording properties structure
  - **times:** First/last recorded time points
  - **sfreq:** Sampling frequency
  - **Leff:** Averaged file count
  - **currCtfComp:** Current CTF compensation level
  - **destCtfComp:** Desired CTF compensation level (usually: 3)
- **epochs:** Epoch structure array (continuous recordings saved as "epochs" only)
- **events:** Event marker structure array (one per group):
  - **label:** Event group name
  - **color:** [r,g,b] event group color (Matlab format)
  - **epochs:** [1 x Nevt] epoch location indices or 1 for non-epoched files (Nevt = occurrences/markers)
  - **times:** [1 x Nevt] marker time in seconds (times = samples / sfreq), aligned on exact samples (times = round(times*sfreq)/sfreq); extended: [2 x Nevt] with start/end rows
  - **reactTimes:** Unused
  - **select:** Display status in viewer
  - **channels:** {1 x Nevt} cell array of channel name cell-arrays; each occurrence may associate with channels by setting .channels{iEvt} to channel name cell-array
  - **notes:** {1 x Nevt} event occurrence comment cell-array
  - **hedTags:** {1 x NhedTags} HED tag cell-array
- **t0:** Recording time 0s timestamp with milliseconds
- **header:** Format-dependent header information structure
- **channelflag:** Good/bad channel list (same as Link.ChannelFlag)

---

## Useful Functions

- **in_bst_data**(DataFile, FieldsList): Read data file structure

---

## Footer Information

**Last edited:** 2026-04-29 15:31:47 by RaymundoCassani

- MoinMoin Wiki software
- Python
- GPL license
- Valid HTML 4.01
