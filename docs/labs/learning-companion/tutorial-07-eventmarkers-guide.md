# Tutorial 7: Event Markers — Practical Guide

> **Difficulty level:** Beginner
> **Estimated time:** 45–60 minutes
> **Prerequisites:** Tutorials 1–6 completed; a raw MEG/EEG file linked to your Brainstorm database
> **Source:** [Brainstorm Tutorial 7 — Event Markers](https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers)
> **Medical note:** This guide is for research and education only. Not medical advice.

---

## What You Will Accomplish

By the end of this tutorial you will know how to read, create, edit, and save event markers
in Brainstorm. Concretely: you will open a continuous MEG recording that already has three
event groups (standard, deviant, and button presses), navigate those events by clicking their
timestamps, add your own markers by hand, mark a time range as a BAD segment to exclude it
from analysis, attach a marker to a specific channel rather than the whole recording, assign
keyboard shortcuts for rapid annotation, and save all of your changes to the Brainstorm
database link file without touching the original recording.

## Why This Matters

A continuous recording is just a stream of numbers until you label what happened when. Event
markers are those labels — they tell every downstream analysis tool where the stimuli were,
where the artifacts are, and where the clinically meaningful moments occurred. Without a
complete, accurate event structure you cannot epoch your data, you cannot average across
trials, and you cannot define the analysis windows for any connectivity measure. In epilepsy
research this is even more concrete: the timestamp of a seizure onset, the boundaries of an
interictal discharge, and the contacts that showed high-frequency oscillations are all event
markers. Getting them right is not bookkeeping — it is the primary scientific act from which
every quantitative result flows.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 1: Create Protocol
- [ ] Tutorial 2: Import Anatomy
- [ ] Tutorial 3: Display the Anatomy
- [ ] Tutorial 4: Channel File
- [ ] Tutorial 5: Review Raw Recordings
- [ ] Tutorial 6: Multiple Windows
- [ ] Confirmed that a raw file is linked to your Brainstorm database (a `data_0raw_*.mat`
      node appears under your subject in the database panel)

**Key Terms** _(defined here so you do not need to stop and look them up)_

| Term | Plain-language definition |
|---|---|
| Event marker | A time-stamped label placed on a recording to indicate that something happened at that moment — a stimulus, a response, an artifact, or a clinically meaningful pattern. |
| Event group | A named collection of event markers that share the same label and color. All markers of the same type live in one group (e.g., all "standard" tone markers form one group). |
| Simple event | An event marker that represents a single point in time. |
| Extended event | An event marker that represents a time range — it has a start time and an end time. Use this for anything with duration, such as a seizure or an artifact interval. |
| BAD segment | A special extended event whose group name contains the word "BAD". Brainstorm automatically excludes any trial that overlaps a BAD segment from averaging and artifact rejection steps. |
| Channel event | An event marker attached to a specific recording channel rather than to the whole recording. Used when the phenomenon of interest is visible on only some electrodes. |
| Link to raw file | A Brainstorm database entry (`data_0raw_*.mat`) that points to your original raw recording and stores all metadata, events, and analysis settings — without copying or modifying the original file. |
| data_0raw_*.mat | The actual file Brainstorm creates inside your database to represent the link to a raw recording. All your event edits are saved here. |
| sFile structure | Brainstorm's internal data structure that carries file metadata, events, and recording properties into every processing function. |
| Stim channel | A dedicated digital channel in the recording that captures trigger pulses sent by the stimulus computer at the moment each stimulus is delivered. |
| ChannelFlag | A vector stored alongside your recording that marks each channel as good (+1) or bad (−1). |
| HED tags | Hierarchical Event Descriptors — a standardized vocabulary for labeling events in a machine-readable way so they can be understood across different software tools and datasets. |
| CTagger | An external graphical tool integrated with Brainstorm for creating and editing HED tags. |
| Non-destructive annotation | A design principle: Brainstorm saves every change (events, bad channels, filters) to the database link file and never alters your original raw recording. |

---

## Step-by-Step Instructions

---

### Step 1: Open the Recording and Explore Existing Event Markers

**What you are doing:** Opening the linked raw file and reading the pre-existing event groups
that Brainstorm extracted from the stimulus trigger channel when you imported the recording.

**Why:** Before you create or edit anything, you need to understand what events are already
present. Every event group you see defines a condition in your experiment. These conditions
will become the trial types for all downstream epoching, averaging, and connectivity analyses.
Knowing the event counts at this stage tells you immediately whether the import succeeded and
whether your expected trial structure is intact.

**Instructions:**
1. In the Brainstorm database panel, double-click the `data_0raw_*.mat` file under your
   subject to open the recording viewer.
2. In the Record tab on the left, locate the **Events** section. You will see a list of event
   groups, each with a colored dot and a name.
3. For the tutorial dataset (AEF#01), you should see three groups:
   - **standard** — 200 occurrences
   - **deviant** — 40 occurrences
   - **button** — 40 occurrences
4. Click the name of any group to expand its list of individual timestamps.
5. Click any individual timestamp to jump the recording viewer to that exact moment in time.
6. To set the page display duration to 3 seconds for this auditory paradigm, adjust the page
   duration control in the viewer toolbar.
   - _Parameter:_ Set the display montage to **CTF LT** (left temporal channels) — this
     shows the channels most relevant to the auditory evoked field.

**What you should see:** Three event groups appear in the left panel, each showing its count in
parentheses. Clicking a timestamp causes the recording waveforms to jump so that the selected
event falls near the center of the visible page, with a colored vertical line marking its
position.

> **Common mistake:** Assuming all events were timed perfectly at the moment the stimulus
> actually reached the subject's ears. In reality, trigger timing depends on the full chain
> from stimulus software through hardware. Software-generated triggers (including those from
> Psychtoolbox on a standard operating system) can have variable latency of several
> milliseconds. This timing issue is addressed specifically in Tutorial 8 (Stim Delays) and
> is a separate but directly related problem — do not assume events are perfectly aligned
> until you have checked.

> **Verify your work:** The Events panel shows exactly three groups with counts of 200, 40,
> and 40. Clicking a timestamp in the standard group jumps the viewer to a point where a
> clearly identifiable auditory stimulus response is visible in the left-temporal channels.

---

### Step 2: Add New Event Markers Manually

**What you are doing:** Creating a new event group and placing individual markers at specific
time points in the recording, either by clicking in the waveform display or using the keyboard
shortcut E.

**Why:** Automated triggers capture stimuli that were pre-programmed. They do not capture
everything a trained reviewer notices: an unusual brain pattern, a noise burst, an electrode
pop, or — in epilepsy data — an interictal discharge that the clinical monitoring system did
not flag. Manual event marking is the mechanism for adding any annotation that automation
missed or that you are adding for the first time during analysis.

**Instructions:**
1. In the Record tab, go to `Events > Add group`.
2. Type a name for your new event group (for example, "manual_test") and confirm.
3. Make sure your new group is selected (highlighted) in the event list.
4. To add a marker at a specific moment, navigate to that time in the recording and do one of
   the following:
   - Press **E** on your keyboard — this is the fastest method.
   - Right-click anywhere on the waveform figure and choose **Add / delete event**.
   - Use the menu `Events > Add / delete event`.
5. A colored dot will appear at the cursor position in the recording.
6. To delete a marker you placed by mistake, navigate back to it and press **E** again (or
   use the same right-click option) — pressing E on an existing marker removes it.
   - _Parameter note:_ Event times are stored as `round(t × sfreq) / sfreq`, meaning they
     snap to the nearest sample boundary. This is intentional — it ensures consistent epoch
     extraction later. You do not need to aim perfectly between samples.

**What you should see:** After pressing E, a colored vertical line appears at the current
cursor time, and the count next to your event group name in the left panel increments by one.

> **Common mistake:** Inconsistency in exactly where you place the marker for a repeated
> phenomenon. If you are marking epileptic spikes, for example, and sometimes click at the
> peak of the discharge and sometimes at the onset of the initial deflection, the resulting
> event times will differ by 20–80 milliseconds across your annotation session. Any average
> you compute from these markers will be blurred. Decide before you start which exact
> feature of the waveform you are marking — onset, peak, or trough — and apply that
> criterion consistently throughout.

> **Verify your work:** Your new event group appears in the left panel with a count that
> increments each time you press E. Clicking any timestamp in the group jumps the viewer to
> the correct location and shows the colored marker line on the waveform.

---

### Step 3: Create Extended Events for Time Ranges

**What you are doing:** Placing an event that spans a time range (with a start and an end),
rather than a single time point.

**Why:** Many phenomena of interest do not occur at a single instant — they have duration.
A seizure, an artifact interval, a sleep epoch, or a burst of high-frequency oscillation
all have a beginning and an end. Representing these as a single time point discards
the duration information that downstream tools need. Extended events preserve the full
temporal extent of the phenomenon.

**Instructions:**
1. To create an extended event, you must first select a time range in the recording viewer
   before adding the marker:
   - Click and drag across the waveform to highlight a time window (the background will
     shade to show the selected range).
2. With the time range selected, press **E** (or use `Events > Add / delete event`).
3. The new marker appears as a horizontal bar spanning the selected range rather than a
   single vertical dot.
4. The first event you add to a group determines whether that group is a simple-event group
   or an extended-event group. You cannot add a simple event to an extended-event group or
   vice versa.

**What you should see:** The new event appears as a shaded horizontal bar in the waveform
display, spanning the time window you selected. In the timestamps list for that group, two
numbers appear per event (start time and end time) rather than one.

> **Common mistake:** Creating a simple (single-point) event to mark a seizure onset when
> what you actually need is an extended event spanning onset to termination. Using a point
> event for a seizure discards the duration information. When you later want to extract a
> variable-length ictal epoch that matches the true seizure duration, you will not have the
> end time stored anywhere. Use simple events for discrete moments (tone onset, button press,
> spike peak) and extended events for anything with meaningful duration (seizures, sleep
> stages, artifact intervals, HFO bursts).

> **Verify your work:** The event group containing your extended event shows horizontal bars
> in the recording viewer, not vertical dots. The event list panel shows two time values per
> occurrence (start and end).

---

### Step 4: Mark Bad Segments to Exclude Contaminated Data

**What you are doing:** Identifying a contaminated time interval and marking it as a BAD
segment, which tells all downstream processing steps to exclude any trial that overlaps
that interval.

**Why:** Artifact-contaminated data does not just add noise — it actively corrupts analysis
results. A single high-amplitude artifact included in an average will distort the averaged
waveform. The same artifact included in a connectivity analysis will produce spuriously high
coherence across all channel pairs, because the shared transient dominates the cross-spectral
estimate. Marking bad segments proactively is one of the most important quality control
steps in the entire pipeline.

**Instructions:**
1. Navigate to a section of the recording that is clearly contaminated (you will see an
   obvious artifact — a large, sudden deflection across many channels).
2. Click and drag to select the contaminated time window.
3. Press **Ctrl + B** to mark the selected window as a bad segment.
   - Alternatively: right-click on the figure and choose **Reject time segment**, or use
     the menu `Events > Reject time segment`.
4. Brainstorm automatically creates an event group whose name contains "BAD" and adds an
   extended event spanning the window you selected.
5. You can create multiple BAD groups with different names (for example, "BAD_muscle",
   "BAD_electrode_noise") to track artifact types separately. Any group name containing
   the word "BAD" receives the bad segment designation automatically.
   - _Parameter note:_ The naming rule is a string match — any group name containing the
     characters "BAD" (case-sensitive) will be treated as a bad segment group. A group named
     "bad_ictal" would not qualify; a group named "BAD_ictal" would.

**What you should see:** A shaded region appears across the contaminated interval in the
waveform display. A BAD event group appears in the left panel. During later epoching steps
(Tutorial 15), any trial whose time window overlaps this BAD region will automatically be
flagged and excluded from analysis.

> **Common mistake:** Under-marking bad segments. The temptation is to be conservative with
> BAD marks to preserve as many trials as possible. But a single un-marked artifact in a
> connectivity analysis can corrupt the entire connectivity matrix for that epoch. It is better
> to mark generously and lose a few trials than to allow artifact-driven spurious connectivity
> into your results. In epilepsy datasets specifically, mark not just the seizure itself but
> also a buffer period after seizure termination — the post-ictal suppression period looks
> different from true baseline interictal activity and will confound any comparison between
> interictal periods if left unmarked.

> **Verify your work:** A shaded BAD region appears in the waveform display over the
> interval you selected. The Events panel shows a BAD group with at least one occurrence.
> The time range of the BAD event matches the window you selected.

---

### Step 5: Attach Events to Specific Channels (Channel Events)

**What you are doing:** Creating an event marker that is attached to one specific recording
channel rather than to the entire recording.

**Why:** Not every event of interest involves all channels simultaneously. An epileptic
discharge may be visible only on two or three SEEG electrode contacts; marking it as a global
event loses the spatial information about which contacts were involved. Channel events
preserve that spatial information. In SEEG epilepsy research, which specific contacts are
active during an interictal discharge or a seizure is a primary scientific variable — it
defines the putative irritative zone and seizure onset zone.

**Instructions:**
1. In the waveform viewer, click on a specific channel trace to select it. The selected
   channel will be highlighted.
2. Make sure the event group you want to add to is selected in the Events panel.
3. Press **Ctrl + E** to add a channel event on the selected channel at the current cursor
   position.
   - Alternatively, right-click on the specific channel trace and choose **Add / delete event**.
4. The event marker appears on that channel only in the viewer.
5. In the timestamps list for the event group, the channel name appears next to the timestamp.
6. To deselect the current channel and return to global event mode, press **Escape**.

**What you should see:** An event marker appears only on the selected channel's trace in the
waveform display, not as a full-height vertical line across all channels. In the event list,
the channel name (for example, "MLC11") appears alongside the timestamp.

> **Common mistake:** Marking channel-specific phenomena (such as SEEG interictal
> discharges) as global events, then losing the spatial information. In a research dataset
> with hundreds of spikes across many SEEG contacts, the map of which contacts show
> discharges is the primary scientific result — it defines the irritative zone. Discarding
> that information by marking global events instead of channel events means you will not be
> able to recover the spatial distribution later. Use channel events for any phenomenon that
> is not genuinely global.

> **Verify your work:** The event marker appears on one channel's trace only. In the event
> list, the channel name is shown next to the timestamp. If you click a different channel
> trace and press Ctrl + E, a separate occurrence appears on that channel, and both
> occurrences are listed in the same event group with their respective channel names.

---

### Step 6: Configure Custom Keyboard Shortcuts for Rapid Annotation

**What you are doing:** Assigning keyboard keys 1 through 9 to specific event groups with
a choice of marker type (simple, extended, or full-page), so you can annotate long recordings
rapidly without using menus.

**Why:** Long recordings — a night of epilepsy monitoring, a sleep study, a long resting-state
EEG session — contain far more events than you can mark through menus. Without shortcuts,
annotation throughput is too low to be practical. By assigning a key to each event type, you
can mark events as fast as you can recognize them on screen. Full-page mode adds an additional
capability: it marks an entire 30-second page as one annotation and automatically advances to
the next page, which is the standard workflow for sleep staging.

**Instructions:**
1. Open the shortcut configuration dialog: `Events > Edit keyboard shortcuts`.
2. For each key (1 through 9) you want to configure:
   - Select the event group to use (from the list of your existing groups).
   - Choose the shortcut type:
     - **Simple** — places a single point event at the cursor position when the key is pressed.
     - **Extended** — places an extended event spanning the selected time range when the key
       is pressed.
     - **Full page** — places an extended event spanning the entire currently displayed page
       and then automatically advances to the next page.
3. Confirm the configuration.
4. Test each shortcut: while reviewing the recording, press the assigned number key at the
   moment of interest.

**What you should see:** Pressing an assigned number key instantly creates an event of the
configured type in the associated event group, without any menu interaction. The count for
that group in the Events panel increments immediately.

> **Common mistake:** Configuring full-page mode and then losing concentration during a
> long annotation session, inadvertently skipping pages or double-marking them. Full-page
> mode advances automatically after each keypress, so if you press the key by mistake or
> miss a page, there is no automatic recovery. After finishing a full-page annotation
> session, verify that your event counts match the expected number of pages in the recording
> (total recording duration divided by your page duration). Also: if multiple people will
> annotate the same dataset, make sure every analyst uses an identical shortcut configuration
> — if analyst A uses key 1 for "spike" and analyst B uses key 1 for "sharp_wave", the
> resulting event group names will be incompatible even if both analysts marked the same
> waveforms.

> **Verify your work:** Press each configured number key while reviewing the recording and
> confirm that: (1) the correct event group receives a new occurrence, (2) the correct event
> type (simple vs. extended vs. full-page) is created, and (3) full-page mode advances the
> viewer to the next page after each keypress.

---

### Step 7: Save Your Event Modifications

**What you are doing:** Writing all event changes you have made in memory to the Brainstorm
database link file (`data_0raw_*.mat`) so they persist across sessions.

**Why:** Brainstorm holds your event edits in memory during your session. If you close the
file, crash, or lose power without saving, all annotations made since your last save are gone
permanently. Additionally, understanding where Brainstorm saves is important: it writes to
the database link file in your Brainstorm database folder, not to your original raw recording
file. Your original `.ds` folder or EDF file is never modified. This non-destructive design
is intentional — it protects your raw data.

**Instructions:**
1. At any point during your annotation session, save your work using `File > Save modifications`.
2. Save frequently during long annotation sessions — do not wait until the end.
3. When you close the file, Brainstorm will prompt you if there are unsaved changes. Choose
   to save when prompted.
4. To verify that events are truly saved, close the database link file and reopen it by
   double-clicking it in the database panel. Your event groups and timestamps should all
   be present.
   - _Important note:_ Because events are saved to the database link and not to the original
     raw file, another researcher opening the same original recording in a different analysis
     program (such as EEGlab or FieldTrip) will not see your Brainstorm annotations. If you
     need to share your events with another tool, use `File > Export all events` to write
     them to an external file.

**What you should see:** After saving, no asterisk or "unsaved changes" indicator appears
next to the file in the Brainstorm interface. After closing and reopening the file, all event
groups you created are still present with the same names, colors, and timestamps.

> **Common mistake:** Saving only at the end of a multi-hour annotation session. If Brainstorm
> crashes or your computer loses power after two hours of SEEG spike marking, those two hours
> of work are lost. A long annotation session — any session where you are marking more than
> a handful of events — should be treated like writing a document: save every few minutes.
> As an additional safeguard, use `File > Export all events` periodically to create a backup
> of your event structure in an external file that does not depend on the Brainstorm database.

> **Verify your work:** Close the recording file completely and reopen it by double-clicking
> the `data_0raw_*.mat` node in the Brainstorm database panel. Every event group you created
> and every timestamp you placed should appear exactly as you left them.

---

## Checkpoint: You Have Completed This Tutorial

After all steps, you should have produced:

- [ ] Confirmed the three pre-existing event groups (standard: 200, deviant: 40, button: 40)
      visible in the Events panel with correct counts
- [ ] At least one manually created event group with one or more simple event markers
- [ ] At least one event group containing at least one extended event (visible as a
      horizontal bar in the waveform viewer)
- [ ] At least one BAD segment group (name contains "BAD") with a shaded region visible in
      the recording viewer
- [ ] At least one channel event whose timestamp shows a channel name next to it in the
      event list
- [ ] At least one keyboard shortcut configured (keys 1–9) and tested
- [ ] All changes saved — confirmed by closing and reopening the file and finding all
      annotations intact

**If something is missing:** Return to the [Brainstorm Tutorial 7 page](https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers)
and compare your steps one at a time. The most common global issue is that events appear
during the session but disappear after closing — this means you did not save using
`File > Save modifications` before closing. Reopen the file, redo the missing annotations,
and save before closing.

---

## How This Connects to Epilepsy Research

Event marking in Brainstorm is structurally identical to the annotation workflow used by
clinical neurophysiologists reviewing epilepsy monitoring unit (EMU) recordings. A
neurologist reviewing a 7-day pre-surgical SEEG recording performs exactly these operations:
opening an existing annotation layer placed by monitoring technicians, adding precise
electrographic seizure onset times as simple events on specific SEEG contacts (channel
events), marking the full seizure duration as extended events, classifying interictal
discharges by morphology using keyboard shortcuts to keep up with high IED rates, and marking
post-ictal suppression periods as BAD to prevent them from contaminating interictal analyses.
The resulting event structure — seizure onset zone contacts, IED distribution map, bad segment
boundaries — is the primary data product of the pre-surgical SEEG review and the direct input
to every connectivity, source localization, and network analysis that follows. Research into
high-frequency oscillations (HFOs — ripples at 80–250 Hz and fast ripples at 250–500 Hz) as
biomarkers of the epileptogenic zone also begins here: each HFO is marked as a channel event
on the specific SEEG contact where it was detected, creating the event-anchored dataset for
HFO rate analysis, HFO-based resection planning research, and connectivity analyses seeded
from HFO-active contacts. All such HFO and connectivity applications are investigational
research uses — not clinical decision-making tools — and require qualified epileptologists
to interpret in the context of the full clinical evaluation.

## What Comes Next

Tutorial 8 — **Stim Delays** — addresses the timing accuracy of the event markers you just
created. Specifically, it shows how to measure and correct for the latency between when the
stimulus computer sent a trigger pulse and when the stimulus actually reached the subject
(for example, the acoustic delay between a speaker and the subject's ear). That correction
is applied directly to the stimulus event timestamps you have been working with here.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 7 — Event Markers](https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers)_
