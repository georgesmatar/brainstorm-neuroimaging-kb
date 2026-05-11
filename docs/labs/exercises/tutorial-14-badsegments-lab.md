# Lab Notebook: Tutorial 14 — Additional Bad Segments

> **Estimated time:** 60-90 minutes
> **Difficulty:** Beginner / Intermediate
> **Dataset required:** MEG sample dataset (sampleMEG or equivalent continuous recording)
> **Download:** Use the dataset from Tutorial 1: `sample_introduction.zip`, or the dataset carried forward from Tutorial 13.
> **Medical disclaimer:** Research and education only. Not medical advice. Epilepsy diagnosis and surgical decisions require qualified medical professionals. HFO analysis is investigational and not validated for clinical use.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Manually identify and mark noisy time windows as bad segments in the Brainstorm viewer using consistent amplitude scaling.
2. Run the automatic artifact detector with configurable sensitivity and interpret the two detection band outputs (1-7 Hz and 40-240 Hz) without accepting flagged events uncritically.
3. Convert detected event groups into official Brainstorm bad segments using the `bad_` naming convention, and verify the conversion is complete before proceeding to epoching.
4. Explain why SQUID jumps must be handled before MaxFilter/SSS and what goes wrong if the order is reversed.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on the Brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists, or a new one has been created
- [ ] Dataset is downloaded and accessible: `sampleMEG` raw recording file (`.fif` format)
- [ ] Tutorial 13 outputs exist: cardiac SSP projector and eye-blink SSP projector are applied to the recording — confirm by opening the recording file, right-clicking, and checking that at least two SSP projectors appear in the file properties
- [ ] The recording file opens without error in the Brainstorm viewer (double-click to confirm)

---

## Exercises

### Exercise 14.1: Manual Visual Inspection and Bad Segment Marking

**Task:** Scroll through the full continuous recording in the Brainstorm viewer, disable autoscale, and manually mark at least three distinct time windows as bad segments using click-and-drag selection.

**Steps:**
1. In the Brainstorm database explorer, double-click your raw recording file to open it in the time-series viewer.
2. In the viewer, switch the display to **column mode** so all sensors are shown simultaneously as vertical columns.
3. Set the visible time window to **15 seconds** using the window length control at the bottom of the viewer.
4. Locate the autoscale setting: right-click anywhere in the time-series display and confirm autoscale is **disabled**. If it is enabled, disable it now. The amplitude axis should remain fixed as you scroll.
5. Use **F3** to advance forward one screen and **Shift+F3** to move backward. Scan through the entire recording looking for:
   - Sudden large-amplitude steps or spikes on one or several channels (candidate SQUID jumps or sensor pops)
   - Broad, low-frequency swells across many channels simultaneously (head movement)
   - Bursts of high-frequency noise visible as a thickening or fuzzing of traces (muscle artifact)
6. When you identify a noisy window, click and drag across it in the timeline. A colored band appears. Brainstorm names this event **BAD** by default.
7. Mark at least **three** distinct time windows as bad segments. Aim for variety: try to find examples from at least two different artifact types if they exist in the recording.
8. After marking, look at the Events panel on the right side of the viewer. Confirm that a **BAD** event group is present and that the count matches the number of windows you marked.

**Expected output:**
The Events panel on the right side of the Brainstorm viewer shows a **BAD** event group containing at least 3 extended event markers. In the timeline below the time-series display, the marked windows appear as distinct colored bands (typically red). Zooming into any marked window by scrolling the time axis shows obvious non-neural signal — sharp steps, broadband noise, or slow drift — not clean brain activity.

**Screenshot checkpoint:** Zoom out to show the full recording timeline with at least two colored BAD bands visible. Take a screenshot of the full Brainstorm viewer window (including the Events panel on the right and the timeline at the bottom) and save it as `lab-14-exercise-1-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| All channels look flat or compressed when I scroll to a noisy region | Autoscale is still enabled, rescaling the amplitude axis to fit the artifact | Right-click the time-series display, disable autoscale, and set a fixed amplitude range; the artifact will now appear as a large deflection rather than compressing all other channels |
| I marked a window but no BAD event group appears in the Events panel | The click-and-drag did not complete — a single click creates a point event, not an extended event | Try again: click and hold, drag to the right to select a visible time range (at least 0.5 seconds), then release; the Events panel should update immediately |
| The recording is too noisy — nearly every second looks bad | SSP projectors from Tutorial 13 may not have been applied, and residual cardiac QRS complexes are dominating the signal | Close the file, right-click the recording in the database explorer, confirm cardiac and eye-blink SSP projectors are listed in its properties and set to active, then reopen |
| I cannot tell whether a large-amplitude event is an epileptiform spike or an artifact | Artifacts tend to be rectangular, broadband across many channels, or show no consistent topographic pattern; interictal discharges have a sharp component followed by a slow wave and a reproducible channel distribution | Zoom in to the event and examine the waveform shape and the spatial distribution across channels; if uncertain, do not mark it as BAD |

---

### Exercise 14.2: Automatic Artifact Detection — Sensitivity Parameter Exploration

**Task:** Run the automatic artifact detector twice on the same recording — once at Sensitivity 3 (the default) and once at Sensitivity 1 — and compare the number of flagged epochs in each detection band.

**Steps:**
1. Confirm your recording has the Tutorial 13 SSP projectors active (see Setup Checklist).
2. Right-click the recording file in the database explorer. Navigate to `Artifacts > Detect other artifacts`.
3. In the detection dialog, set **Sensitivity to 3**. Click OK and wait for detection to finish.
4. When complete, note the event count in each new event group that appeared in the Events panel. Record these numbers in the table below.
5. Do **not** mark these events as bad yet.
6. Right-click the recording again. Navigate to `Artifacts > Detect other artifacts`.
7. Set **Sensitivity to 1**. Click OK and wait for detection to finish.
8. Note the new event counts in the Events panel. Record them below.
9. Click on 5-10 randomly sampled flagged events from the 40-240 Hz detection band (at Sensitivity 1) and inspect each one in the time-series display. Note how many appear to contain genuine muscle artifact versus how many look like quiet signal.

**Record your counts here:**

| Sensitivity | 1-7 Hz events flagged | 40-240 Hz events flagged |
|---|---|---|
| 3 (default) | ___ | ___ |
| 1 (most sensitive) | ___ | ___ |

**Question to answer:** Why does lowering the sensitivity number from 3 to 1 produce more flagged epochs rather than fewer? Write your answer in 2-3 sentences in the space below.

_Your answer:_
> ___

**Expected observation:** At Sensitivity 1, the total number of flagged events across both bands should be noticeably larger than at Sensitivity 3 — often two to five times as many. A meaningful proportion of the additional events flagged at Sensitivity 1 (especially in the 40-240 Hz band) will appear unremarkable on visual inspection: they will show no obvious broadband contamination, suggesting they are false positives created by the lower detection threshold.

**Explanation hint:** If the counts were similar or the relationship was reversed, re-read Step 2 of the guide (`docs/labs/learning-companion/tutorial-14-badsegments-guide.md`) and the Sensitivity parameter entry in the concepts file. The key is that the sensitivity number controls the detection threshold — lower number means lower bar for flagging.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| Running the detector at Sensitivity 1 produces hundreds of events — the Events panel is nearly full | Residual cardiac artifacts were not removed; periodic QRS complexes are being flagged throughout the entire recording | Verify that Tutorial 13 SSP projectors are applied and active before running the detector; delete all detected events and re-run after confirming SSP is active |
| No event groups appear in the Events panel after running detection | The file was not saved after the previous SSP step, or the recording is too short to contain detectable artifacts | Save the file after applying SSP projectors (File > Save), reopen it, and retry; for very short recordings (under 30 seconds), detection may find nothing |
| The 1-7 Hz and 40-240 Hz event groups from Sensitivity 3 are gone when I run Sensitivity 1 | Brainstorm overwrote the previous detection output | Before re-running, rename the event groups from the first run (e.g., "sens3-1-7Hz") so they are preserved; if already overwritten, re-run at Sensitivity 3 to regenerate |

---

### Exercise 14.3: Converting Event Groups to Official Bad Segments

**Task:** After reviewing the automatically detected events, delete confirmed false positives from the detection groups, then mark the remaining events as official bad segments using the `bad_` naming convention. Verify the conversion is complete.

**Steps:**
1. In the Events panel, click on the 1-7 Hz detection event group (from the Sensitivity 3 run) to select it.
2. Click through at least **5 randomly sampled events** from this group and inspect each one in the viewer. For each event, decide: genuine artifact (keep) or false positive (delete)?
3. To delete individual false-positive events: in the Events panel, click the event to select it, then use `Events > Delete event` (or the equivalent keyboard shortcut). Do not delete the entire group.
4. Repeat the review process for the 40-240 Hz detection group. Pay particular attention to any event that shows a clean, high-amplitude oscillatory burst rather than broadband noise — these may be high-frequency oscillations, not muscle artifact. Do not mark these as bad without careful inspection.
5. Once your review is complete and false positives have been removed, right-click the 1-7 Hz event group name in the Events panel and select `Events > Mark group as bad`. Confirm that the event group is renamed with the **bad_** prefix (e.g., it should now read **bad_1-7Hz** or similar).
6. Repeat step 5 for the 40-240 Hz group.
7. Alternatively, for either group, double-click the event group name and manually type a new name beginning with **bad_** (e.g., **bad_movement** or **bad_muscle**). Press Enter.
8. After both groups are marked, confirm in the Events panel that both names now begin with **bad_**. Then scroll through the timeline: the windows covered by these event groups should appear highlighted in the bad-segment color.
9. Estimate the total percentage of the recording now marked as bad. If this proportion exceeds 40-50%, pause and reconsider whether detection settings or manual marking were too aggressive.

**Expected output:**
The Events panel contains at minimum two event groups whose names begin with **bad_** (e.g., `bad_movement` and `bad_muscle`) plus the original manual **BAD** group from Exercise 14.1. The timeline view shows the bad-segment color covering the windows corresponding to all three groups. The total proportion of marked time is documented. When you subsequently run epoching in Tutorial 15, any trial overlapping these windows will be excluded automatically.

**Screenshot checkpoint:** Take a screenshot of the Events panel clearly showing at least two event group names beginning with `bad_`, alongside the timeline view showing the bad-segment bands. Save as `lab-14-exercise-3-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| The event group name does not change after I click "Mark group as bad" | A Brainstorm UI refresh may be needed, or the right-click context menu option is not available in this version | Try the manual rename approach: double-click the event group name and type the `bad_` prefix directly; press Enter to confirm |
| The bad_ prefix appears but the windows are not highlighted in the timeline | The recording has not been saved since the events were marked | Use File > Save (or Ctrl+S) on the recording, then close and reopen it; the bad segment highlights should now be visible |
| Over 50% of the recording is marked as bad | Detection was run before full SSP cleaning, or Sensitivity was set too low | Delete all detected event groups, confirm Tutorial 13 SSP projectors are active, and re-run detection at Sensitivity 3; accept fewer events as bad after careful review |
| I cannot find the "Mark group as bad" option in the context menu | Brainstorm version may not have this exact menu item | Use the manual `bad_` renaming approach instead; any event group name beginning with lowercase `bad_` is treated as a bad segment |

---

### Exercise 14.4: Epilepsy Context — HFOs, Spikes, and the 40-240 Hz Band

**Task:** Imagine you are preprocessing a 30-minute awake interictal MEG recording from a patient with drug-resistant focal epilepsy. The automatic detector flags 47 events in the 40-240 Hz band. You review 10 of them and find that 3 show sustained broadband contamination (likely muscle), 5 show a brief, narrow-band oscillatory burst at approximately 120 Hz with a consistent scalp distribution consistent with the known seizure onset zone, and 2 appear unremarkable.

Answer the following:

1. Which of the 10 reviewed events should you mark as bad segments? Explain why in 2-3 sentences.

_Your answer:_
> ___

2. What should you do with the 5 events showing narrow-band oscillatory bursts at 120 Hz? Name a specific action and explain the consequence of instead marking them as bad.

_Your answer:_
> ___

3. In the remaining 37 unreviewed events, what is the minimum review strategy you should apply before accepting any of them as bad segments?

_Your answer:_
> ___

**Model answer:**
For question 1: The 3 sustained broadband contamination events are the only ones appropriate to mark as bad. Broadband noise across many channels is characteristic of muscle artifact and has no clinical information value.

For question 2: The 5 narrow-band 120 Hz oscillatory bursts with consistent spatial distribution should be segregated into a separate event group with a descriptive name such as "HFO_candidate" — not prefixed with `bad_`. Marking them as bad would silently discard candidate high-frequency oscillations that are among the most actively studied epilepsy biomarkers and may reflect activity from the epileptogenic zone. [RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.]

For question 3: A minimum strategy is to review a random sample of at least 20-30% of the 37 unreviewed events and classify them into artifact types before marking any group as bad. Any event with an oscillatory or morphologically structured appearance should be individually inspected before rejection.

---

## Reflection Questions

Answer each in 2-5 sentences. These questions require reasoning, not recall.

1. The guide says that "over-marking is as costly as under-marking" in epilepsy recordings. In what concrete analysis outcome would over-marking cause measurable harm? Think specifically about a researcher studying interictal spike frequency or connectivity between brain regions.

2. The automatic detector deliberately skips the 8-12 Hz frequency band during low-frequency detection. If this exclusion were removed and alpha oscillations were flagged alongside movement and saccade artifacts, what would happen to the detected event counts in an awake recording, and what consequence would that have for downstream analyses?

3. Brainstorm's detection output is described by the tutorial authors as "suggestions, not actual reality." What does this phrase reveal about the epistemological status of automated preprocessing decisions in neuroimaging — and what obligation does it place on the researcher?

4. SQUID jumps must be handled before MaxFilter, not after. What principle does this illustrate about the ordering of preprocessing steps in general — and can you think of another example from Tutorials 10-13 where step ordering produced a similarly irreversible consequence?

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why each step is necessary, not just what it does: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch: ___/5
- [ ] I understand how this analysis fits into epilepsy research: ___/5
- [ ] I know what can go wrong and how to detect it: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-14-badsegments-guide.md`
- The technical companion: `docs/summaries/tutorial-14-badsegments-companion.md`
- Specifically the sections: "Why This Matters" (for ratings below 3 on objectives 2 and 4) and "Step 3: Marking Detected Events as Bad Segments" (for ratings below 3 on objectives 3 and 5)

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| BAD event group (manual) | Brainstorm Events panel of the raw recording file | Manually identified noisy windows from visual inspection |
| bad_movement (or bad_1-7Hz) event group | Brainstorm Events panel of the raw recording file | Reviewed and verified low-frequency artifact epochs (movement, saccades) to be excluded from all downstream analyses |
| bad_muscle (or bad_40-240Hz) event group | Brainstorm Events panel of the raw recording file | Reviewed and verified high-frequency artifact epochs (muscle, sensor noise) to be excluded from all downstream analyses |
| Screenshot: `lab-14-exercise-1-{initials}.png` | Local filesystem | Visual confirmation of manual BAD segment marking in the timeline viewer |
| Screenshot: `lab-14-exercise-3-{initials}.png` | Local filesystem | Visual confirmation that event groups carry the `bad_` prefix and appear as bad-segment bands in the timeline |
| Documented rejection proportion | Lab notebook notes | Percentage of total recording time marked as bad — required for research reporting |

These outputs will be used in **Tutorial 15 — Epoching** as inputs for trial extraction. When Brainstorm extracts trials around event markers, it will automatically reject any trial whose window overlaps by even one sample with a bad segment marked in this tutorial. The quality of the epoched dataset — and therefore every connectivity, source localization, and statistical result computed in Tutorials 16-28 — depends directly on how carefully bad segments were identified and marked here.

---

_Research and education only. Not medical advice. Epilepsy diagnosis and surgical decisions require qualified medical professionals. HFO analysis for epileptogenic zone identification is investigational and not validated for clinical use. Source: [Brainstorm Tutorial 14 — Bad Segments](https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments)_
