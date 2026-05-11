# Lab Notebook: Tutorial 13 — Artifact Cleaning with SSP

> **Estimated time:** 75–100 minutes
> **Difficulty:** Intermediate
> **Dataset required:** MEG sample dataset with cardiac and blink event markers
> **Download:** Use the dataset from Tutorial 1: sample_introduction.zip (artifact markers must have been computed in Tutorial 12)
> **Medical disclaimer:** Research and education only. No output from this lab constitutes medical advice. SSP parameter choices described here have not been prospectively validated for clinical use.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Compute cardiac and ocular SSP projectors in the correct order using Brainstorm's artifact menus, and explain why the order is not interchangeable.
2. Visually evaluate PCA component topographies and time series to determine which components represent artifact versus brain signal, and correctly select only artifact components for rejection.
3. Toggle projectors on and off in the continuous recording viewer to verify artifact removal quality and confirm that brain signal morphology is preserved before committing projectors to the channel file.
4. Use the Generic SSP dialog to adjust frequency band and method parameters, and explain when each adjustment is appropriate.
5. Describe how SSP projectors are stored in the Brainstorm channel file and predict how that storage architecture affects multiple recording runs.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists with your subject loaded
- [ ] Tutorial 11 completed: bad channels are marked in your raw recording
- [ ] Tutorial 12 completed: `cardiac` and `blink` event markers exist in the raw recording — confirm by opening the raw file and checking the Events panel for events named exactly `cardiac` and `blink`
- [ ] Raw recording is visible in the Brainstorm Record tab
- [ ] Dataset file: the CTF `.ds` folder or equivalent continuous raw file from Tutorial 1

---

## Exercises

### Exercise 13.1: Compute and Evaluate Cardiac SSP Projectors

**Task:** Compute the cardiac SSP projector, visually confirm the component topography and time series match the expected magnetocardiogram pattern, and select exactly one component for rejection.

**Steps:**

1. In the Brainstorm **Record** tab, right-click on your raw file and navigate to `Artifacts > SSP: Heartbeats`.
2. In the dialog that opens, set:
   - **Event name:** `cardiac`
   - **Sensor types:** `MEG`
   - **Compute using existing SSP projectors:** checked (enabled)
   - **Event window:** `[-40, +40] ms`
3. Click **OK** and wait for the SVD computation to complete.
4. When the SSP component panel opens, click the button to **display the topography** of component 1.
   - Record in the space below: does the topography show a bilateral distribution concentrated at temporal sensors, or does it show a different pattern (e.g., occipital, frontal, diffuse)?
   - _Your observation:_ > ___
5. Click the button to **display the time series** of component 1.
   - Record: does the time series show periodic peaks at approximately the cardiac rate (roughly one per second), or does it show an oscillatory or irregular pattern?
   - _Your observation:_ > ___
6. Inspect the singular value spectrum. Record approximately what fraction of variance is explained by component 1: > ___
7. **Select component 1 for rejection.** Leave all other components unselected.
8. Close the dialog to save the cardiac projector to the channel file.

**Expected output:**

Component 1 displays a bilateral-temporal sensor topography with two lobes of opposite polarity on left and right temporal sensors. Its time series shows clear periodic peaks at the patient's heart rate, with a morphology resembling a QRS complex repeated roughly once per second. The singular value spectrum drops steeply after component 1, with component 1 explaining at least 70–90% of variance in the cardiac windows. A new projector entry labeled with "cardiac" or "Heartbeats" appears in the active projectors list with Status = 1.

**Screenshot checkpoint:** Take a screenshot of the component 1 topography map and save it as `lab-13-exercise-1-cardiac-topo-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| Component 1 topography shows an occipital or parietal distribution, not bilateral temporal | Alpha brain oscillations have contaminated the cardiac windows — occipital alpha is being picked up in the [-40, +40] ms windows | Shorten the event window (try [-20, +20] ms) or use the Generic SSP dialog with a frequency band of [1, 40] Hz that excludes high-frequency alpha |
| No cardiac events found — dialog reports zero events | Event markers are missing or named differently in the Events panel | Open the raw file viewer, check Events panel for the exact event name; rename the cardiac event to match exactly what you enter in the dialog |
| SVD computation produces only one component with no options to inspect | Too few cardiac events in the recording (fewer than approximately 20) | Verify Tutorial 12 was completed correctly; try the Average method in Generic SSP, which is more stable with few events |
| The topography looks correct but the time series shows a 10 Hz oscillation instead of periodic QRS peaks | Alpha contamination from occipital cortex appearing in the cardiac time windows | Use Generic SSP with frequency band [1, 8] Hz to isolate the low-frequency cardiac waveform away from the alpha band |

---

### Exercise 13.2: Compute and Evaluate Ocular SSP Projectors

**Task:** Compute blink and saccade SSP projectors with the cardiac projector active, inspect both components' topographies, select exactly two components for rejection, and confirm that component 3 is not selected.

**Steps:**

1. Right-click your raw file and navigate to `Artifacts > SSP: Eye blinks`.
2. In the dialog, set:
   - **Event name:** `blink`
   - **Sensor types:** `MEG`
   - **Compute using existing SSP projectors:** checked (enabled) — this is mandatory; if this box is unchecked, the cardiac projector will not be applied to the blink windows and cardiac residuals will contaminate your ocular projector
   - **Event window:** `[-200, +200] ms`
3. Click **OK**.
4. In the component panel, view the topography and time series of each of the first three components. For each, fill in the table:

   | Component | Topography description | Time series description | Select for rejection? |
   |---|---|---|---|
   | 1 | | | |
   | 2 | | | |
   | 3 | | | |

5. Select components 1 and 2. Do not select component 3.
6. Close the dialog to save the ocular projectors.

**Expected output:**

Component 1 shows a frontal-symmetric topography with large amplitude concentrated at anterior sensors — this is the blink dipole (corneoretinal potential). Its time series shows large sharp transients time-locked to blink events. Component 2 shows a lateralized frontal topography (stronger on one side than the other) corresponding to horizontal saccade direction. Component 3 shows an occipital or broadly diffuse pattern with a 10 Hz oscillatory time series — this is alpha brain activity and must not be selected. Two projector entries are now active in the channel file (one cardiac from Exercise 13.1 and two blink/saccade components).

**Screenshot checkpoint:** Take a screenshot showing the component 1 and component 2 topographies side by side (or separately) and save them as `lab-13-exercise-2-blink-topo-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| Component 1 topography shows bilateral temporal lobes (same as the cardiac component), not a frontal distribution | The "Compute using existing SSP projectors" option was not checked; cardiac residuals in the blink windows have dominated component 1 | Recompute blink SSP from scratch with the option checked; if the cardiac projector is already active, confirm it is listed in the projector panel before running |
| Component 2 shows an occipital pattern rather than a lateralized frontal pattern | The saccade component is weaker than alpha in this dataset, pushing it beyond component 2 | Inspect component 3 and 4 for a lateralized frontal pattern; use Generic SSP with frequency band [1.5, 9] Hz to suppress alpha contamination before SVD |
| Three or more components look like genuine artifacts | The recording has complex eye movement patterns or head motion artifacts | Select only components 1 and 2 unless you have strong evidence that additional components represent artifact; selecting more components removes additional brain signal dimensions |
| The blink event window produces a message that fewer than 10 events were found | Tutorial 12 artifact detection parameters were too conservative and detected very few blinks | Return to Tutorial 12 and lower the detection threshold, or manually mark additional blink events in the Events panel |

---

### Exercise 13.3: Verify Artifact Removal by Toggle Comparison

**Task:** Toggle the cardiac and blink projectors on and off in the continuous recording viewer, quantify the amplitude change at target sensors, and confirm that background brain signal morphology is preserved.

**Steps:**

1. With the raw file open in the Brainstorm viewer, navigate to a segment of the recording containing clearly visible cardiac peaks. These appear as sharp deflections on left-temporal MEG sensors (look for sensors labeled with "LT" in CTF data, or equivalent temporal-position sensors).
2. With projectors **active (on)**, measure visually or note the approximate peak amplitude of any residual signal at the target sensors. Record: > ___
3. **Toggle the cardiac projector off** using the projector controls in the interface. The cardiac peaks should reappear. Record the approximate peak amplitude now: > ___
4. **Toggle the cardiac projector back on.** Confirm the peaks diminish again.
5. Scroll through at least 3 minutes of the recording (not just the first window). Note whether the projector's effectiveness is consistent across the full session. Record any segments where the cardiac artifact appears to persist with the projector on: > ___
6. Navigate to a segment with visible blink transients on frontal sensors. Repeat the toggle test for the blink projectors.
7. Optional — if you have a known interictal spike marked in your recording: navigate to it and toggle the cardiac projector on and off. Record whether the spike amplitude changes substantially (more than approximately 20%): > ___

**Expected output:**

With the cardiac projector active, sharp QRS-like peaks in the left-temporal sensors are absent or substantially reduced. With the projector off, those peaks return clearly. The background signal between peaks looks similar with the projector on versus off — it is not excessively flat or featureless. Blink transients on frontal sensors disappear when the blink projectors are active. If an interictal spike was tested, its amplitude is not substantially changed by the cardiac projector (less than approximately 20% amplitude reduction indicates acceptable performance).

**Screenshot checkpoint:** Take two screenshots of the same 5-second window — one with projectors off and one with projectors on — and save them as `lab-13-exercise-3-off-{your-initials}.png` and `lab-13-exercise-3-on-{your-initials}.png`.

**Troubleshooting:**

| Problem | Likely cause | Solution |
|---|---|---|
| Cardiac peaks persist in temporal sensors even with the projector active | The cardiac topography changed during the session (patient head movement) or the event window captured too few events for a robust projector | Check multiple session time segments; if residual is consistent throughout, recompute cardiac SSP with a longer recording segment and verify that "Compute using existing SSP projectors" was checked during blink SSP computation |
| The background signal looks completely flat or featureless after projection | Too many components were selected, removing brain signal along with artifact | Recompute projectors, selecting only one cardiac component and two blink components; examine what was accidentally removed by reviewing the number of active components in the projector panel |
| A known interictal spike is substantially reduced (more than 20% amplitude loss) with the cardiac projector on | The spike's sensor topography is partly overlapping with the cardiac projector's subspace — possible if the epileptic zone is near the temporal lobe | Flag this for expert review; do not save the projector without consultation; consider whether the artifact window or event selection can be adjusted to better separate cardiac from epileptiform topography |
| Blink transients are still visible on frontal sensors after activating blink projectors | Blink projectors were computed without the cardiac projector active, leading to a contaminated blink projector that doesn't cleanly capture the ocular topography | Recompute blink SSP with "Compute using existing SSP projectors" checked, in the correct order (cardiac first) |

---

### Exercise 13.4: Parameter Exploration with Generic SSP

**Task:** Use the Generic SSP dialog to compute a blink projector with the frequency band changed from `[1.5, 15] Hz` (default) to `[1.5, 9] Hz` (alpha-excluded). Compare the component 3 topography under both settings to see whether alpha contamination is reduced.

**Instructions:**

1. First, take a screenshot or write down the current component 3 topography description from Exercise 13.2 as your baseline. It likely showed an occipital pattern. Record: > ___
2. Right-click your raw file and navigate to `Artifacts > SSP: Generic`.
3. In the Generic SSP dialog, set:
   - **Event name:** `blink`
   - **Event window:** `[-200, +200] ms`
   - **Frequency band:** `[1.5, 9] Hz`
   - **Method:** `PCA`
   - **Save averaged artifact in database:** `true` (enable this for the exploration so you can see before/after files)
   - **Compute using existing SSP projectors:** checked
4. Click **OK**.
5. Inspect component 3 of the new result. Does it still look like alpha (occipital, 10 Hz oscillation in time series) or has it changed?
   - _Your observation:_ > ___
6. Open the two database files created by "Save averaged artifact" — look for entries named something like "Blink (before)" and "Blink (after, 1 comp)". Compare the amplitude in the "after" file versus the "before" file. Estimate the percentage reduction in peak amplitude: > ___
7. Do NOT save this as your active blink projector unless its component 1 and 2 topographies are correct. Compare with your Exercise 13.2 result and decide which version to keep active.

**Question to answer:** Why does narrowing the frequency band from `[1.5, 15] Hz` to `[1.5, 9] Hz` reduce alpha contamination in the blink SSP projector? Write your answer in 2-3 sentences.

_Your answer:_
> ___

**Expected observation:** With the band-limited `[1.5, 9] Hz` filter applied before SVD, the alpha oscillation energy (8–12 Hz) is attenuated. Component 3 under the narrowed band should show a less clearly occipital pattern or lower singular value relative to components 1 and 2, reflecting that alpha is no longer competing as strongly for variance in the decomposition. The before-and-after averaged artifact files show that the "after" file has substantially lower amplitude in the frontal sensors targeted by the blink projector.

**Explanation hint:** If the effect was not what you expected, re-read the "Step 5: SSP Generic" section in `docs/labs/learning-companion/tutorial-13-artifactsssp-guide.md`, specifically the note about why the 8–12 Hz alpha band should be excluded when targeting eye blinks.

---

### Exercise 13.5: Epilepsy Context — Temporal Lobe Epilepsy and Cardiac Artifact Overlap

**Task:** You are preprocessing MEG data from a patient with suspected right temporal lobe epilepsy. During visual inspection you notice that several events marked as `cardiac` by the automated detector (Tutorial 12) appear to overlap in time with what could be interictal epileptiform discharges (IEDs) on right-temporal sensors. Describe the specific problem this creates for SSP computation and what steps you would take to handle it safely.

**Consider:**
- What happens to the cardiac SSP projector if genuine IEDs are included in the cardiac event windows?
- Which sensor topography does a right-temporal IED produce, and how similar is that to the expected cardiac topography?
- What option in the SSP workflow would you use to reduce the risk, and what parameter would you adjust?

**Your answer:**
> ___

**Model answer:** If IEDs are included among the cardiac event windows, the SVD decomposition sees not only the QRS cardiac topography but also the IED topography mixed into the data matrix. Depending on the relative amplitude and frequency of IEDs versus cardiac events, the IED topography may appear as component 1 (if IEDs are large enough), or contaminate component 1 so that it represents a blend of cardiac and IED patterns. A right-temporal IED produces a focal topography concentrated over right-temporal sensors — partly overlapping with the bilateral-temporal cardiac topography — making it particularly difficult to disentangle in temporal lobe epilepsy. The safest handling strategy is to (1) visually review all cardiac-marked windows and delete any that show IED morphology in the raw data before running SSP, (2) use the Generic SSP dialog with a frequency band that includes the QRS high-frequency energy (e.g., `[1, 40] Hz`) while manually rejecting windows that show spike morphology, and (3) after computing the projector, check that a known confirmed IED's amplitude is not substantially reduced by the projector active state (the toggle test from Exercise 13.3, Step 7). If spike amplitude is reduced by more than approximately 20%, flag for expert review before saving.

---

## Reflection Questions

Answer each in 2-5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. **The mathematical assumption.** SSP works by assuming that brain signals are geometrically orthogonal to the artifact subspace. In your own words, explain what would happen to a brain signal that happened to share a similar sensor topography with the cardiac artifact. Would SSP remove it? Would it be partially removed? How would you detect that this had happened?

2. **The ordering constraint.** You computed cardiac SSP before blink SSP, and the "Compute using existing SSP projectors" option was checked during blink computation. Explain the mathematical reason why this ordering is required. What specific data corruption would occur if you computed blink SSP first, before any cardiac projector existed?

3. **Limitations in frontal lobe epilepsy.** A researcher studying frontal lobe epilepsy tells you they are worried about applying blink SSP because the frontal IED topography overlaps with the blink projector's frontal topography. Is this concern justified? Under what conditions would blink SSP pose the greatest risk of suppressing genuine frontal epileptiform activity, and what verification step from this lab would help detect that problem?

4. **On-the-fly versus permanent application.** Brainstorm applies SSP projectors on-the-fly (Status = 1) during data reading rather than permanently modifying the raw file. What research-level advantage does this architecture provide? Describe a realistic scenario where you would want to go back and revise your projector selection after initially saving it, and explain how the on-the-fly architecture enables that revision.

---

## Self-Assessment

Rate your confidence (1 = not at all, 5 = completely confident):

- [ ] I can explain what SSP accomplishes mathematically, not just operationally: ___/5
- [ ] I understand why cardiac SSP must be computed before blink SSP: ___/5
- [ ] I can evaluate a component topography and decide whether it represents artifact or brain signal: ___/5
- [ ] I could reproduce the full SSP workflow on a new dataset from scratch: ___/5
- [ ] I understand how projectors are stored and which files they affect: ___/5
- [ ] I understand the specific risk SSP carries for temporal and frontal lobe epilepsy preprocessing: ___/5
- [ ] I know what can go wrong (at least 3 failure modes) and how to detect each: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-13-artifactsssp-guide.md`
- Specifically the sections:
  - For mathematical understanding: "Key Terms" (spatial projector, noise subspace, SVD)
  - For ordering and cross-contamination: Step 3 ("Compute Ocular SSP Projectors") and its common mistake note
  - For component evaluation: Step 2 ("Evaluate Cardiac SSP Components")
  - For storage architecture: Step 6 ("Understand Projector Storage and Database Management")

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| Cardiac SSP projector (1 component) | Brainstorm channel file — accessible via `Artifacts > Select active projectors` | The dominant sensor topography of the magnetocardiogram; removing it from the data eliminates the heartbeat artifact |
| Blink SSP projectors (2 components) | Brainstorm channel file — same location as above | Component 1 = blink dipole (frontal symmetric); Component 2 = horizontal saccade (frontal lateralized) |
| Screenshot: cardiac topography | `lab-13-exercise-1-cardiac-topo-{initials}.png` | Visual record confirming bilateral-temporal topography of the accepted cardiac component |
| Screenshots: blink topographies | `lab-13-exercise-2-blink-topo-{initials}.png` | Visual record confirming frontal-symmetric (blink) and frontal-lateralized (saccade) topographies |
| Screenshots: projector toggle comparison | `lab-13-exercise-3-off-{initials}.png` and `lab-13-exercise-3-on-{initials}.png` | Before/after evidence that cardiac peaks are removed and background signal is preserved |
| Averaged blink artifact files (optional) | Brainstorm database under your subject — look for entries containing "Blink (before)" and "Blink (after)" | Quantitative evidence of artifact reduction by the blink projector; used for quality reporting |

These outputs will be used in **Tutorial 14 — Bad Segments** as the starting point for marking non-projectable data intervals (such as SQUID jumps and movement artifacts), and in **Tutorial 15 — Epoching** where the on-the-fly projectors configured here will automatically apply to every epoch extracted from the cleaned continuous recording.

---
_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 13 — ArtifactsSsp](https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsSsp)_
