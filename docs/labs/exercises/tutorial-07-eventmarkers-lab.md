# Lab Notebook: Tutorial 7 — Event Markers

> **Estimated time:** 60–90 minutes
> **Difficulty:** Beginner
> **Dataset required:** AEF#01 (Auditory Evoked Field sample dataset)
> **Download:** Use the dataset from Tutorial 1: sample_introduction.zip (AEF#01 subject must already be in your Brainstorm database)
> **Medical disclaimer:** Research and education only. No output from this lab constitutes medical advice. All references to epilepsy are for illustrative and educational purposes only.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Identify and navigate pre-existing event groups in a linked raw MEG recording, and verify that event counts match expected values.
2. Create simple events, extended events, BAD segments, and channel events using both menu paths and keyboard shortcuts.
3. Save event modifications to the Brainstorm database link file and confirm persistence after closing and reopening the recording.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on the Brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists (or create a new one named "Introduction")
- [ ] Dataset is downloaded and accessible: `AEF#01` subject folder inside your Brainstorm database
- [ ] Previous tutorial outputs exist: a `data_0raw_*.mat` node is visible under the AEF#01 subject in the Brainstorm database panel (created in Tutorial 5)
- [ ] You completed Tutorial 6 (Multiple Windows) and are comfortable with the recording viewer

---

## Exercises

### Exercise 7.1: Explore and Document Existing Event Groups

**Task:** Open the linked raw recording, locate all pre-existing event groups, record their exact names and counts, and navigate to one event from each group to confirm the viewer jumps correctly.

**Steps:**
1. In the Brainstorm database panel, double-click the `data_0raw_*.mat` file under the AEF#01 subject. The recording viewer opens.
2. Locate the **Events** section in the Record tab on the left side of the interface.
3. Count how many event groups appear. Record each group name and the number in parentheses next to it in the table below.
4. Click the name of each group to expand the individual timestamps.
5. Click the first timestamp listed under the **standard** group. Confirm the recording viewer jumps to that time point and a colored vertical marker line is visible.
6. Repeat step 5 for the **deviant** group and the **button** group.
7. In the viewer toolbar, set the page display duration to **3 seconds** and switch the display montage to **CTF LT** (left temporal channels).

**Record your findings here:**

| Event group name | Count shown | Viewer jumped correctly? (Y/N) |
|---|---|---|
| | | |
| | | |
| | | |

**Expected output:**
Exactly three event groups appear in the Events panel: **standard** (200 occurrences), **deviant** (40 occurrences), and **button** (40 occurrences). Clicking a timestamp in the standard group causes the recording waveforms to scroll so the selected event falls near the center of the 3-second visible page, with a colored vertical line crossing all channels at the event time. With the CTF LT montage active, auditory evoked responses are clearly visible in the left temporal channels following each standard tone event.

**Screenshot checkpoint:** Take a screenshot showing the Events panel with all three groups expanded enough to reveal at least the count, with the viewer positioned at a standard event. Save as `lab-07-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| No event groups appear in the Events panel | The raw file was linked without reading its trigger channel, or the link file was created before event import | Right-click the `data_0raw_*.mat` node, choose `File > Read events from channel`, select the UPPT001 trigger channel, and confirm |
| Clicking a timestamp does not jump the viewer | The recording viewer is not the active window, or a different file is open | Click anywhere inside the recording waveform panel to give it focus, then click the timestamp again |
| Group count differs from expected (e.g., standard shows 180 not 200) | The import parameters in Tutorial 5 split or excluded some events | Check Tutorial 5 import settings; if the file was re-imported with different trigger thresholds, some events may have been merged or dropped |
| The CTF LT montage option is not in the list | The montage has not been defined yet for this dataset | Select any available montage that shows temporal sensors; the CTF LT montage is specific to CTF MEG systems and may need to be created manually in the montage editor |

---

### Exercise 7.2: Build a Complete Event Structure from Scratch

**Task:** Create four new event groups — one simple-event group, one extended-event group, one BAD segment group with a name following the required naming convention, and one channel event — then save and verify persistence.

**Steps — Part A: Simple event group**
1. In the Record tab, go to `Events > Add group`. Name it `manual_simple`. Confirm.
2. Make sure `manual_simple` is selected (highlighted) in the event list.
3. Navigate to approximately the 5-second mark in the recording.
4. Press **E** on the keyboard. A colored marker appears at that time point. The count next to `manual_simple` changes from 0 to 1.
5. Navigate to the 10-second mark and press **E** again. The count becomes 2.

**Steps — Part B: Extended event group**
1. Navigate to approximately the 15-second mark.
2. Click and drag across the waveform to select a time window of approximately 0.5 seconds (the background shades to indicate the selected range).
3. Go to `Events > Add group`. Name it `manual_extended`. Confirm.
4. Confirm `manual_extended` is selected.
5. Press **E**. The new event appears as a horizontal bar spanning the selected range.
6. In the event list, confirm that two time values appear for this occurrence (start and end).

**Steps — Part C: BAD segment**
1. Navigate to a section of the recording that shows a large artifact — a sudden large deflection across many channels simultaneously (scan the first 60 seconds of the recording; artifact bursts are visible as obvious amplitude spikes).
2. Click and drag to select the contaminated window.
3. Press **Ctrl + B**. Brainstorm automatically creates a BAD event group and marks the window.
4. Confirm in the Events panel that a group whose name contains "BAD" now appears with one occurrence.

**Steps — Part D: Channel event**
1. In the waveform viewer, single-click on the trace of a specific channel to select it (the selected trace should highlight or change appearance).
2. Navigate to a different time point (for example, the 25-second mark).
3. Confirm your `manual_simple` group is selected in the Events panel.
4. Press **Ctrl + E**. A marker appears on that channel's trace only, not across all channels.
5. In the event list for `manual_simple`, confirm that a channel name (such as "MLC11") appears next to this new timestamp.

**Steps — Part E: Save and verify**
1. Use `File > Save modifications`.
2. Close the recording file completely (close the viewer window).
3. In the Brainstorm database panel, double-click the `data_0raw_*.mat` node to reopen it.
4. Verify that all four groups you created (`manual_simple`, `manual_extended`, a BAD group, and the channel event inside `manual_simple`) are still present with the same timestamps.

**Expected output:**
- `manual_simple` group: at least 2 simple events visible as colored vertical dots, plus 1 channel event showing a channel name in the timestamp list.
- `manual_extended` group: 1 occurrence visible as a horizontal bar; two time values (start, end) shown in the list.
- BAD group: 1 occurrence visible as a shaded bar across the contaminated interval; group name contains the letters "BAD".
- After closing and reopening: all four groups are present with identical timestamps to what was there before closing.

**Screenshot checkpoint:** Take a screenshot of the Events panel immediately after reopening the file, showing all created groups. Save as `lab-07-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Pressing E adds to the wrong event group | A different group is selected (highlighted) in the Events panel | Click the target group name in the Events panel to select it before pressing E |
| Extended event appears as a single dot instead of a bar | The time range was not selected before pressing E; only the cursor position was used | Delete the misplaced marker by navigating to it and pressing E again; then click-drag to select the range before pressing E |
| Cannot mix event types in a group (error on adding) | Attempting to add a simple event to an extended-event group or vice versa | The group type is fixed after the first event is added; create a new group for the other type |
| BAD group does not appear after Ctrl+B | The keyboard shortcut was captured by another application or window | Ensure the Brainstorm recording viewer has keyboard focus (click inside the viewer); alternatively use the menu `Events > Reject time segment` |
| Events disappear after closing the file | `File > Save modifications` was not used before closing | Reopen the file, redo the missing annotations, and use `File > Save modifications` before closing |
| Channel name does not appear next to the timestamp | The channel was not selected before pressing Ctrl + E | Press Escape to deselect the current channel, click the specific channel trace again to select it, then press Ctrl + E |

---

### Exercise 7.3: Configure Rapid Annotation Shortcuts and Simulate an Annotation Session

**Task:** Configure two keyboard shortcuts, use them to annotate at least 5 events across 60 seconds of recording, then verify the event counts, and address the epilepsy context question.

**Steps — Part A: Configure shortcuts**
1. Go to `Events > Edit keyboard shortcuts`.
2. Assign key **1** to the event group `manual_simple`, shortcut type **Simple**.
3. Assign key **2** to the event group `manual_extended`, shortcut type **Extended**.
4. Confirm and close the shortcut dialog.

**Steps — Part B: Rapid annotation session**
1. Navigate to the beginning of the recording.
2. Set the page display duration to 3 seconds.
3. While reviewing the recording, press **1** at least 3 times at positions where you observe an auditory evoked response (a prominent waveform deflection shortly after a standard event marker). Each press adds one simple event to `manual_simple`.
4. Drag to select a 200-millisecond window around one of those responses, then press **2** to add one extended event to `manual_extended`.
5. Record the final event count for each group in the table below.

**Record your final counts:**

| Event group | Count before shortcut session | Count after shortcut session | Difference |
|---|---|---|---|
| manual_simple | | | |
| manual_extended | | | |

**Expected output:**
Pressing key 1 instantly creates a simple event in `manual_simple` without opening any dialog — the count in the Events panel increments within one second of the keypress. Pressing key 2 with a selected time range creates an extended (bar) event in `manual_extended`. The difference column for `manual_simple` should be at least 3, and for `manual_extended` at least 1.

**Screenshot checkpoint:** Take a screenshot of the Events panel showing the updated counts after the shortcut session. Save as `lab-07-exercise-3-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Pressing 1 or 2 does nothing or types into a text field | The recording viewer does not have keyboard focus | Click inside the waveform display area to give it focus, then press the key again |
| Key 2 creates a simple event instead of an extended event | No time range was selected before pressing key 2 | Click and drag across the desired window first, then press key 2 while the range is still highlighted |
| Shortcut creates events in the wrong group | The shortcut was configured against a different group | Reopen `Events > Edit keyboard shortcuts`, verify which group is assigned to each key, and correct if needed |
| Full-page mode accidentally configured | Shortcut type was set to "Full page" instead of "Simple" or "Extended" | Reopen `Events > Edit keyboard shortcuts` and change the shortcut type for the affected key |

---

### Exercise 7.4: Epilepsy Context — Designing an Event Structure for SEEG Spike Marking

**Task:** Without performing any additional actions in Brainstorm, design a complete event annotation plan for the following clinical scenario. Write your plan in the space provided.

**Scenario:** A neurologist is reviewing a 4-hour interictal SEEG recording from a patient with drug-resistant focal epilepsy. The recording contains 12 electrode shafts, each with 15 contacts (180 contacts total). The neurologist needs to:
- Mark individual epileptic spikes on the specific contacts where they occur
- Mark one confirmed electrographic seizure (onset to termination, 45 seconds duration) on the specific onset contacts
- Mark a 2-minute post-ictal suppression period as excluded from interictal analysis
- Mark electrode pop artifacts (brief, high-amplitude transients on individual contacts) separately from true epileptic activity

Answer the following four questions. Write 2–4 sentences for each.

**Q1: Which event types (simple, extended, channel) would you use for each of the four phenomena, and why?**

_Your answer:_
> ___

**Q2: How many event groups would you create, and what would you name them to ensure Brainstorm applies the correct exclusion logic automatically?**

_Your answer:_
> ___

**Q3: You plan to review at 10 seconds per page (a typical epilepsy monitoring review speed). Which keyboard shortcut configuration would you set up, and why?**

_Your answer:_
> ___

**Q4: After finishing the 4-hour review, a colleague wants to open the same original SEEG file in EEGlab to check electrode impedances. Will your Brainstorm annotations be visible in EEGlab? What should you do to share them?**

_Your answer:_
> ___

**Model answers:**

Q1: Epileptic spikes are discrete, brief events — use **channel simple events** on the specific contacts where each spike is visible (preserves spatial information). The electrographic seizure has duration — use a **channel extended event** from onset to termination on the onset contacts. The post-ictal suppression has duration and must be excluded — use an **extended event in a BAD group** (global, not channel-specific, since suppression typically involves the whole hemisphere). Electrode pops are brief but channel-specific — use **channel simple events** in a separate group named to distinguish them from true spikes.

Q2: At minimum four groups: (1) "spike" — channel simple events; (2) "seizure" — channel extended events; (3) "BAD_postictal" — extended events (name contains "BAD" so Brainstorm excludes these intervals automatically during interictal analyses); (4) "BAD_electrode_pop" — channel extended events (name contains "BAD" so they are also excluded from averages and connectivity). Separating artifact types with distinct BAD group names allows you to quantify how much data each artifact type eliminated.

Q3: Assign key 1 to "spike" (simple mode) for one-keypress spike marking at high speed. Assign key 2 to "BAD_electrode_pop" (simple or extended mode) for rapid artifact tagging. Do not use full-page mode here — full-page mode is designed for 30-second sleep staging pages, not 10-second epilepsy review pages. The page advance is automatic in full-page mode and would skip material. Use manual page advance and key presses for this review speed.

Q4: No — Brainstorm saves annotations to the `data_0raw_*.mat` database link file, not to the original SEEG recording file. EEGlab reads the original file and cannot see Brainstorm's database link. To share annotations, use `File > Export all events` in Brainstorm to write the event structure to an external file (such as a tab-separated text file), then import that file into EEGlab.

---

## Reflection Questions

Answer each in 2–5 sentences. These questions require genuine understanding — they cannot be answered by re-reading the steps.

1. **Why does Brainstorm store event times as `round(t × sfreq) / sfreq` instead of using the exact floating-point value of the time you clicked?** What problem would arise downstream if events were stored at arbitrary sub-sample precision?

2. **A BAD segment and a non-BAD extended event both represent a time range. The only structural difference is whether the group name contains the letters "BAD". Why does Brainstorm use this naming convention rather than a dedicated checkbox or flag?** What does this design choice imply about how you should manage event group names in a team environment?

3. **You have marked 500 SEEG spikes over a 4-hour session. When you compute the average spike waveform in Tutorial 16, the result is blurred and has a lower amplitude than you expected.** What annotation behavior during marking could cause this, and how would you detect it? How would you prevent it in future sessions?

4. **Event marking is described as "non-destructive annotation." But if you accidentally delete all your event groups and save the file, your annotations are gone.** In what sense is the term "non-destructive" accurate, and in what sense does it not fully protect you from data loss? What additional safeguard does Tutorial 7 recommend?

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what event groups, simple events, extended events, BAD segments, and channel events are without looking at any notes: ___/5
- [ ] I understand why each event type exists and which real-world phenomena each is designed to represent: ___/5
- [ ] I could reproduce this annotation workflow on a new, unfamiliar dataset from scratch: ___/5
- [ ] I understand how event markers connect to epilepsy research — specifically what information is lost when the wrong event type is used: ___/5
- [ ] I know what can go wrong during annotation (bad naming conventions, unsaved work, inconsistent marker placement) and how to detect each problem: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-07-eventmarkers-guide.md`
- The technical companion: `docs/summaries/tutorial-07-eventmarkers-companion.md`
- Specifically the sections: "Why This Matters" (for confidence below 3 on items 2 and 4) and "Step 4: Mark Bad Segments" (for confidence below 3 on item 5)

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| Modified `data_0raw_*.mat` | Brainstorm database, under AEF#01 subject | The database link file now containing all event groups you created: simple, extended, BAD, and channel events |
| `lab-07-exercise-1-{your-initials}.png` | Your screenshots folder | The Events panel showing the three pre-existing event groups with correct counts (200, 40, 40) |
| `lab-07-exercise-2-{your-initials}.png` | Your screenshots folder | The Events panel after closing and reopening, confirming event persistence |
| `lab-07-exercise-3-{your-initials}.png` | Your screenshots folder | Updated event counts after the keyboard shortcut annotation session |
| Written annotation plan (Exercise 7.4) | This lab notebook | A complete event structure design for SEEG spike marking — demonstrates understanding of event type selection, BAD naming, and data export |

These outputs will be used in **Tutorial 8 — Stim Delays** as the starting point for measuring and correcting stimulus timing latency in the same event timestamps you have been working with here. The `standard` and `deviant` event timestamps stored in your `data_0raw_*.mat` are the direct inputs to the stim delay correction that Tutorial 8 applies.

---
_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 7 — Event Markers](https://neuroimage.usc.edu/brainstorm/Tutorials/EventMarkers)_
