---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Epoching
tutorial_number: 15
tutorial_slug: epoching
fetched_at: 2026-05-04T00:00:00
links_found:
  - url: https://neuroimage.usc.edu/forums/t/different-epoch-length-practical-and-theorics-aspects/7418/1
    text: Forum: Different epoch length
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels
    text: Bad channels tutorial
extraction_quality: complete
extraction_notes: Full page content extracted. Images not extractable.
---

# Tutorial 15: Import epochs

**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet

## Overview

This tutorial focuses on event-related paradigms where stimuli triggers are marked in recordings. The workflow involves importing short epochs around triggers and averaging them for analysis of brain signals responding to auditory stimulation.

## Contents

1. Import in database
2. Review the individual trials
3. Raster plot
4. Run #02
5. Epoch length
6. On the hard drive
7. Additional documentation

---

## Import in database

The raw file viewer allows rapid data access, but many operations require short recording segments imported into the database, referred to as "epochs" or "trials."

**Steps:**

- Right-click on **Run#01** > **Import in database**
- Set import options as follows:

**Time window:** Time range of interest. Default values represent the entire file.

**Split:** For importing continuous recordings without events in successive chunks. Not needed here.

**Events selection:** Check "Use events" and select both "standard" and "deviant" (numbers in parentheses show occurrences).

**Epoch time:** Time segment extracted around each event marker. Set to **[-100,+500]ms**. This option is disabled for extended events; convert to simple events first if needed.

**Apply SSP/ICA projectors:** Use active projectors from previous preprocessing steps. Review selected projectors (here: 1 cardiac + 2 blink projectors). Keep selected.

**Remove DC Offset:** Check this option and select **Time range: [-100, -1.7]ms**. This:
- Computes average of each channel over baseline (pre-stimulus interval)
- Subtracts it from the channel at every time instant across the full epoch interval
- Removes baseline sensor values (essential for MEG data)

**Resample recordings:** Keep unchecked.

**Create a separate folder for each epoch type:** Do not check.
- If selected: creates new folder per event type
- If not selected: all epochs saved in same folder (preferred for runs with different channel files)

**Results:**

One new folder appears in Subject01 containing:
- A channel file (copied from continuous file)
- Two trial groups (expandable via double-click or "+" button)

The SSP projectors applied during import clean epochs from eye blinks and power line contamination. Trials overlapping with BAD segments are tagged as bad (red dots) and ignored in subsequent analysis.

---

## Review the individual trials

After viewing continuous files in "columns" view, review imported trials using "butterfly" view (all channels superimposed).

**Steps:**

- Double-click on first "deviant" trial
- In Record tab, click first toolbar button to switch to butterfly display
- Right-click figure > Navigator > **Next data file** or use **F3** keyboard shortcut
- Review all trials for obvious problems

**Manually tag trials as bad:**

- Right-click trial file in database > **Reject trial**
- Right-click figure > **Reject trial**
- Use keyboard shortcut **Ctrl+B**

**Reset trials to good:** Right-click trials group > Accept bad trials

---

## Raster plot

Get overview of specific sensor values across all trials at once.

**Steps:**

- Right-click group "deviant" > **Display as image** > MEG
- Change selected sensor via dropdown menu in Display tab or up/down arrows after clicking figure
- Bad trials already marked; this view helps identify additional bad trials

---

## Run #02

Repeat operations for second dataset:

- Right-click on **Run#02** > **Import in database**
- Import "standard" and "deviant" events with same options

---

## Epoch length (Advanced)

Imported epochs were 600ms (100ms baseline + 500ms post-stimulus). Epoch length selection is critical and requires careful consideration.

**Epoch length depends on:**

### Experimental design

**Inter-stimulus interval (ISI) considerations:**
- Minimum ISI duration determines maximum analyzable segment after stimulus
- Should include entire evoked response plus baseline for following epoch
- In this study: ISI is random between 0.7s and 1.7s
- Minimum ISI (700ms) includes auditory evoked response but not following button press
- Some epochs may contain motor/somatosensory components in baseline

**Trade-offs:**
- Longer ISI improves data quality but increases experiment duration or reduces repetitions
- This experiment's trade-off is acceptable; few trials contaminated by motor response

**Baseline consideration:**
- Short baseline (**100ms**) avoids including motor activity
- **500ms** post-stimulus sufficient for auditory response study

### Processing pipeline requirements

May require artificially extended epochs for technical reasons. Filters cause edge effects — unreliable segments at signal beginning/end. Solutions:

**Add buffer time:** Add several hundred milliseconds before/after epoch of interest. Can overlap previous/next epochs.

**Cut back after processing:** Return epochs to desired length after operations requiring longer signals.

**Examples:**

**Time-frequency (Morlet wavelets):** Incorrect values for at least one period (T=1/f) at signal edges. At 2Hz, discard first/last 500ms of time-frequency maps (1/2Hz=0.5s).

**Low-pass filtering:** Transient effects at filtered data beginning. Duration depends on filter order (documented in "Power spectrum and frequency filters" tutorial).

**Hilbert transform:** Same considerations as low-pass filter. Starts by filtering signals in various frequency bands.

**Normalizations:** Procedures using same-epoch baseline (Z-score, ERS/ERD, baseline correction) work better with longer baselines. Longer clean baseline improves average/standard deviation estimation. When normalizing time-frequency maps or filtered source averages, additionally exclude edge effects from baseline and consider longer baseline.

[NOTE: This tutorial uses short 600ms epochs for broad computer compatibility. Frequency analysis requires longer epochs. Increase epoch size beyond actual study segment for own recordings.]

---

## On the hard drive

Right-click imported epoch > File > View file contents

### Structure of imported epochs: data_*.mat

**F:** [Nchannels x Ntime] recordings time series, in Volts.

**Std:** [Nchannels x Ntime] Standard deviation or standard error, when available.

**Comment:** String displayed in database explorer.

**ChannelFlag:** [Nchannels x 1] One value per channel; 1 = good, -1 = bad.

**Time:** [1 x Ntime] Time values for each sample in F, in seconds.

**DataType:** Type of information in F matrix.

**Device:** Acquisition system name.

**Leff:** Effective number of averages. For averaged files, number of trials used.

**Events:** Time markers (stimulus triggers, other events)
- **label:** Event group name
- **color:** [r,g,b] Color for event group representation
- **epochs:** [1 x Nevt] Only ones for imported epochs
- **times:** [1 x Nevt] Marker time in seconds (times = samples / sfreq). For extended events: [2 x Nevt], first row = start, second row = end
- **reactTimes:** Not used
- **select:** Indicates if event group displays in viewer
- **channels:** {1 x Nevt} Cell array of cell-arrays of strings. Each occurrence associated with channels by setting .channels{iEvt}
- **notes:** {1 x Nevt} Cell-array of strings with additional comments
- **hedTags:** {1 x NhedTags} Cell-array of strings with HED tags

**T0:** Timestamp with milliseconds indicating time 0s in recording.

**History:** Operations performed on file since import.

### File history

Right-click imported epoch > File > View file history

### List of bad trials

No field in file structure indicates trial status. Saved at folder level in **brainstormstudy.mat** file.

**Steps:**
- Right-click imported folder > File > Show in file explorer
- Load brainstormstudy.mat into Matlab; bad trials listed in cell array "BadTrials"

### Useful functions

**in_bst_data**(DataFile, FieldsList): Read imported epoch.

**in_bst**(FileName, TimeWindow): Read any Brainstorm data file with specific time window loading. TimeWindow is range in seconds: [tStart, tStop].

**bst_process**('LoadInputFile', FileName, Target, TimeWindow): High-level reading function. Target is string with sensor names/types list.

---

## Additional documentation

Forum: [Different epoch length](https://neuroimage.usc.edu/forums/t/different-epoch-length-practical-and-theorics-aspects/7418/1)

---

**Feedback:** Comments, bug reports, suggestions, questions welcome via email contact form provided on page.
