# Lab Notebook: Tutorial 16 — Average Response

> **Estimated time:** 75–100 minutes
> **Difficulty:** Intermediate
> **Dataset required:** Brainstorm auditory oddball MEG dataset (sample_introduction)
> **Download:** Use the dataset from Tutorial 1: `sample_introduction.zip`
> **Medical disclaimer:** Research and education only. No output from this lab constitutes medical advice. All clinical references are investigational and must not be used for individual patient decisions.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Compute separate averaged evoked response files for each stimulus condition and acquisition run using the correct grouping option, verifying that exactly four output files appear in the database.
2. Identify canonical ERP components (N100, P200, MMN, P300) by name and latency in butterfly and topographic views, and explain why the MMN is present in the deviant but absent in the standard condition.
3. Produce a balanced average using equal trial counts across conditions and explain why trial-count matching is required for valid amplitude comparisons.
4. Compute an average with standard error bands and interpret the width of those bands as a measure of response reliability.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists (or create a new one named `TutorialIntroduction`)
- [ ] Dataset is downloaded and accessible: `sample_introduction.zip`
- [ ] Tutorial 13 outputs exist: SSP projectors applied to both runs in the database
- [ ] Tutorial 14 outputs exist: bad segments marked in the continuous recordings for both runs
- [ ] Tutorial 15 outputs exist: imported epoch files for standard and deviant conditions appear under both `Run#01` and `Run#02` folders in the database explorer
- [ ] At least one epoch file for each condition/run combination is visible (look for files labeled `standard (Ntrials)` and `deviant (Ntrials)` nested under each run folder)

---

## Exercises

### Exercise 16.1: Computing and Verifying the Evoked Average

**Task:** Run the "Average files" process on all imported epoch files to produce one averaged file per stimulus condition per acquisition run. Verify that exactly four output files appear in the database with non-zero trial counts.

**Steps:**
1. In the Brainstorm database explorer, select all epoch files for both runs and both conditions. Hold `Ctrl` (Windows) or `Cmd` (Mac) to select multiple files, or select all files in the folder.
2. Drag the selected epoch files into the **Process1** box (the left input panel at the bottom of the main Brainstorm window).
3. Click **Run** at the bottom of the Process1 panel to open the pipeline editor.
4. In the pipeline editor, click **Add process** and navigate to: `Average > Average files`
5. Configure the parameters exactly as follows:
   - **Grouping option:** `By trial group (folder average)` — this creates one output per condition per run.
   - **Function:** `Arithmetic average`
   - **Keep all event markers:** checked
   - **Weighted average:** leave unchecked (not needed for within-run averaging)
6. Click **Run** to execute the pipeline.
7. In the database explorer, navigate to the intra-subject folder. Locate the new average files.
8. Right-click each average file and select `File > View file contents` to read the trial count stored in the file header.

**Expected output:**
Exactly four new files appear in the intra-subject folder, with names following the pattern `Avg: standard (n=XXX)` and `Avg: deviant (n=XXX)` — one of each for Run#01 and one of each for Run#02. The trial count `n` in each file name is greater than zero and is less than the total number of epochs in the original recording (because bad trials are automatically excluded). The four counts do not need to be equal at this stage.

**Screenshot checkpoint:** Take a screenshot of the Brainstorm database explorer panel showing all four averaged files visible in the intra-subject folder tree. Save as `lab-16-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Fewer than four average files appear (e.g., only one or two) | Grouping option was set to `By folder` or `Everything` instead of `By trial group (folder average)`, collapsing conditions together | Re-run with `By trial group (folder average)` selected; delete the incorrect output files first |
| Average file shows `n=0` or the file is missing entirely | All trials for that condition were marked bad in Tutorial 14, or the epoch files for that condition were not included in the Process1 input | Return to Tutorial 14, review bad-segment marking for that run; confirm all four condition/run epoch sets are in the Process1 box before running |
| Pipeline editor shows an error about missing input files | Epoch files were not dragged into Process1 before clicking Run, or were dropped into Process2 instead | Close the pipeline editor, drag epoch files into the correct Process1 box, and retry |
| Average file name does not include the condition name (e.g., shows only `Avg: (n=200)`) | Epoch files were not labeled with condition names during epoching (Tutorial 15) | Return to Tutorial 15 and verify that event labels `standard` and `deviant` were assigned; re-import epochs |

---

### Exercise 16.2: Visual Inspection — Butterfly View, GFP, and Topography

**Task:** Open the deviant condition average for Run#01, apply a 40 Hz low-pass display filter, enable Global Field Power (GFP), and identify the time point of maximum GFP. Then open the 2D sensor cap topographic map at that time point.

**Steps:**
1. In the database explorer, right-click the `Avg: deviant` file for Run#01.
2. Select `MEG > Display time series` — this opens the butterfly view.
3. In the butterfly view window, click the **Filters** tab at the top.
4. Set **Low-pass cutoff** to `40` Hz. Press Enter or click Apply.
   - Observe: the traces become smoother. The filter is display-only — the saved file is unchanged.
5. Click the **Extra** menu at the top of the butterfly view window and select `Show GFP`. A green line appears overlaid on the butterfly plot.
6. Identify the time point where the green GFP line reaches its first major peak after stimulus onset (time 0). Note this latency in milliseconds.
7. Right-click inside the butterfly view figure and select `View topography` to open the 2D sensor cap display at the current time cursor position.
8. Use the time slider in the butterfly view to move to the latency of the GFP peak you identified. Observe the topographic map at that moment.
9. Repeat steps 1–8 for the `Avg: standard` file for Run#01. Open both butterfly views side by side.
10. Click the **[=]** scale synchronization button (if available) to set both figures to an identical amplitude scale.

**Expected output:**
The butterfly view shows many MEG channels with a large, consistent negative deflection near 90–100 ms. The green GFP line peaks near that same latency. The 2D sensor cap at approximately 90 ms shows a bilateral dipolar pattern concentrated over the left and right temporal sensor regions, consistent with simultaneous activation of both primary auditory cortices. The GFP curve shows at least two to three distinct peaks across the 0–500 ms window — not a flat line. The standard and deviant butterfly plots both show a large early deflection (N100, ~95 ms), but the deviant average shows additional activity around 200–250 ms that is absent or much smaller in the standard average.

**Screenshot checkpoint:** Take a screenshot of the butterfly view with the GFP line visible and the 40 Hz filter active. The time cursor should be positioned at the first GFP peak. Save as `lab-16-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| GFP line is flat (no peaks visible) | Average contains no consistent spatial structure; possible preprocessing failure or a file from the wrong condition | Re-check that the correct average file was opened; verify that SSP projectors from Tutorial 13 were applied and that not all trials were rejected |
| Butterfly traces are very noisy even after applying 40 Hz filter | Bad segments were not marked in Tutorial 14, leaving artifact-contaminated trials in the average | Return to Tutorial 14, mark additional bad segments, then re-run the averaging pipeline |
| `Show GFP` option is greyed out or not visible in the Extra menu | The file type opened is not a MEG average (e.g., an epoch file was opened instead) | Close the window, right-click the correct average file in the database, and choose `MEG > Display time series` |
| No bilateral temporal pattern visible on the 2D sensor cap at 90 ms | Time cursor is not positioned at the N100 peak, or the topography display is showing a different time point | Use the time slider in the butterfly view to move precisely to the latency of the first GFP peak |

---

### Exercise 16.3: Identifying ERP Components Across Conditions

**Task:** Display the standard and deviant condition averages for Run#01 simultaneously. Set a common amplitude scale. Identify and label the five canonical ERP components by their approximate latencies. Confirm which components are present in each condition.

**Steps:**
1. Ensure both `Avg: standard (Run#01)` and `Avg: deviant (Run#01)` are open in butterfly view with 40 Hz display filter active (from Exercise 16.2, or re-open now).
2. Click the **[=]** synchronization button in one of the butterfly view windows to apply an identical amplitude scale to both figures. This step is mandatory — do not skip it.
3. Using the time slider or by clicking directly on the waveform, locate each of the following components. Record the approximate latency you observe for each in the table below.

| Component | Expected latency | Present in standard? | Present in deviant? | Latency you measured |
|---|---|---|---|---|
| P50 | ~50 ms | Yes | Yes | ___ ms |
| N100 | ~95 ms | Yes | Yes | ___ ms |
| P200 | ~170 ms | Yes | Yes (may differ in amplitude) | ___ ms |
| MMN | ~230 ms | No (absent or very small) | Yes | ___ ms |
| P300 | ~300 ms | No | Yes (may be weak in MEG) | ___ ms |

4. Right-click inside the deviant butterfly view and select `View topography`. Navigate the time cursor to 230 ms. Describe the topographic pattern you see.
5. Check whether any event markers labeled `blink` or `muscle` appear as vertical lines inside the epoch window of either average file. If present, note which condition shows them.

**Expected output:**
The N100 (~95 ms) appears as the largest amplitude deflection in both conditions. The standard average shows P50, N100, and P200 with no clear additional components after 200 ms. The deviant average shows all five components, with a visible additional negativity around 230 ms (MMN) and possibly a small positive deflection around 300 ms (P300 — note: P300 is typically weak in MEG compared with EEG). The topographic map at 230 ms in the deviant average shows a different spatial pattern from the N100 topography at 95 ms. No artifact markers should appear if Tutorial 14 was completed correctly.

**Screenshot checkpoint:** Take a screenshot showing both butterfly views (standard and deviant) side by side at a common amplitude scale, with the time cursor positioned at approximately 230 ms. Save as `lab-16-exercise-3-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| MMN looks identical in both standard and deviant conditions | Common amplitude scale was not set, or the grouping option during averaging collapsed both conditions into one file | Verify with [=] that both figures share the same y-axis range; verify in the database that two separate files exist for standard and deviant |
| P300 is not visible at all in the deviant average | P300 has poor MEG correspondence compared to EEG and may be genuinely very small in this dataset — this is normal | Consult the companion guide section "ERP Component Interpretation"; P300 absence in MEG does not indicate preprocessing failure |
| Blink or muscle markers appear inside the average file | Those artifact events occurred within epochs that were not rejected during Trial 15/14 preprocessing | Return to Tutorial 14 and refine bad-segment marking; then re-run averaging |
| Amplitude scales differ between conditions after pressing [=] | The [=] button was not used, or figures were closed and re-opened resetting the scale | Re-open both files and press [=] in the figure where you want to adopt the scale of the other |

---

### Exercise 16.4: Parameter Exploration — Grouping Options

**Task:** Change the **Grouping option** from `By trial group (folder average)` to `By folder (subject average)`. Run the averaging pipeline again. Count the output files and explain what changed and why.

**Instructions:**
1. Drag all epoch files (both conditions, both runs) into the Process1 box again.
2. Open the pipeline editor: `Average > Average files`.
3. Change **Grouping option** to `By folder (subject average)`.
4. Keep all other parameters the same (Arithmetic average, Keep event markers).
5. Run the pipeline.
6. Count the number of new average files that appear in the database.
7. Open one of the new files in butterfly view. Compare its GFP curve against the Run#01 deviant average you viewed in Exercise 16.2.

**Question to answer:** The grouping change reduced the number of output files. What information was lost in the collapsed average, and under what experimental circumstance would losing this information be scientifically harmful?

_Your answer:_
> ___

**Expected observation:** With `By folder (subject average)` selected, you should see two output files instead of four — one for all standard trials combined across both runs, and one for all deviant trials combined across both runs. The per-run separation is lost. The GFP curve of the cross-run average may look similar to the within-run average if the participant's head position was stable, or may show amplitude reduction and blurred topography if head position differed between Run#01 and Run#02 — because sensor-space averaging across different head positions mixes the projection of each brain source onto the sensor array.

**Explanation hint:** If this result was not what you expected, re-read Step 2 in `docs/labs/learning-companion/tutorial-16-averaging-guide.md` which explains why each grouping level exists and when head-position stability matters.

---

### Exercise 16.5: Balanced Trial Counts

**Task:** Use the "Select uniform number of trials" process chained immediately with "Average files" to produce four balanced averages with equal trial counts per condition and run. Verify that all four output files show the same `n` value.

**Steps:**
1. Drag all epoch files (both conditions, both runs) into the Process1 box.
2. Click **Run** to open the pipeline editor.
3. Add the first process: `Files > Select uniform number of trials`
   - **Grouping:** `By trial group (folder)`
   - **Number of trials per group:** `0` (this automatically uses the minimum count across all groups)
   - **Selection method:** `Uniformly distributed`
4. Without closing the pipeline editor, add a second process immediately after: `Average > Average files`
   - **Grouping option:** `By trial group (folder average)`
   - **Function:** `Arithmetic average`
5. Confirm both processes appear in sequence in the pipeline editor before clicking Run.
6. Run the combined pipeline.
7. In the database, locate the new balanced average files. Read the trial count `n` shown in each file name.
8. Compare these counts against the unbalanced averages from Exercise 16.1. Record the difference.

**Expected output:**
All four new average files show identical trial counts — the minimum good-trial count across all four groups, approximately 39 trials [APPROX] in the tutorial example dataset. The unbalanced averages from Exercise 16.1 will show different counts per condition (typically more standard trials than deviant trials in the auditory oddball paradigm). The balanced averages will have lower counts than the unbalanced ones for the high-count conditions.

**Screenshot checkpoint:** Take a screenshot of the database explorer showing both the unbalanced (Exercise 16.1) and balanced (this exercise) average files visible simultaneously, so the trial counts `n=XXX` in each file name can be compared. Save as `lab-16-exercise-5-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Only one or two balanced average files appear instead of four | The trial selection process used a different grouping than the averaging process that followed it, so the partition did not match | Re-run with both processes set to the same grouping option: `By trial group (folder)` for selection and `By trial group (folder average)` for averaging |
| The pipeline ran the selection but produced no average output | The selection and averaging processes were run in separate pipeline executions rather than as one combined pipeline | The selection process only flags files — it does not produce output on its own. Both must be in the same pipeline run. Delete any partial output and re-run with both processes added before clicking Run |
| Balanced average file still shows different `n` values per condition | The number of trials per group was set to a specific number rather than `0`, or the grouping option in the selection step collapsed runs | Set trials per group to `0` and verify the grouping in the selection step matches the grouping in the averaging step |
| Balanced n is much lower than expected (e.g., n=5) | One condition/run combination had very few clean trials due to aggressive bad-segment marking in Tutorial 14 | Review Tutorial 14 bad segments for the run with very few trials; the minimum count across all groups determines the balanced n for all groups |

---

### Exercise 16.6: Standard Error Bands

**Task:** Compute an average with standard error included and display the resulting shaded error bands. Interpret the width of the error band at the N100 peak versus the pre-stimulus baseline.

**Steps:**
1. Drag all epoch files for the deviant condition, Run#01 only, into the Process1 box.
2. Open the pipeline editor and add: `Average > Average files`
3. Change **Function** from `Arithmetic average` to `Arithmetic average + Standard error`.
4. Keep all other settings the same.
5. Run the pipeline.
6. Right-click the new average file and select `MEG > Display time series`.
7. Apply the 40 Hz low-pass display filter.
8. Observe the light-grey shaded band surrounding the channel traces.
9. Move the time cursor to the N100 latency (~95 ms). Observe the width of the grey band at that time point.
10. Move the time cursor to the pre-stimulus baseline (e.g., -100 ms). Observe the width of the grey band there.
11. Click on a single MEG channel in the butterfly view to select it. A colored (green or red) band appears showing the per-channel standard error at that sensor.

**Question to answer:** At the N100 peak (~95 ms), is the grey standard error band narrower or wider than in the pre-stimulus baseline? Explain in 2–3 sentences why the band behaves the way it does at this latency, given what averaging and standard error measure mathematically.

_Your answer:_
> ___

**Expected output:**
The butterfly view displays a grey shaded region surrounding the mean traces. The grey band is narrower at the N100 peak (~95 ms) compared with the pre-stimulus baseline or the late epoch (350–500 ms). This is because the N100 is highly consistent across trials — each individual trial contributes a response near the same latency and amplitude, producing low trial-to-trial variance and therefore a small standard error. The pre-stimulus baseline and late epoch contain mostly random noise, which is highly variable across trials, producing a wider standard error band.

**Screenshot checkpoint:** Take a screenshot of the butterfly view showing the grey standard error shading, with the time cursor at the N100 peak (~95 ms). Save as `lab-16-exercise-6-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| No grey shading is visible in the butterfly view | The function was set to `Arithmetic average` rather than `Arithmetic average + Standard error`, so the Std field in the output file is empty | Re-run the pipeline with `Arithmetic average + Standard error` selected; the existing file without Std data cannot be fixed retroactively |
| The grey band is uniformly wide across the entire epoch with no narrowing at ERP peaks | Residual artifacts are creating high trial-to-trial variability throughout the epoch; the average may not have a clean evoked response | Return to Tutorial 14 and review bad-segment marking; check whether any artifact events survived into the average by looking for blink or muscle event markers in the file |
| Standard error band appears but seems implausibly large (larger than the signal itself) | Very few trials were used (low n), or the standard deviation was selected instead of standard error | Verify the trial count shown in the file name; verify the function was `+ Standard error` not `+ Standard deviation` |

---

### Exercise 16.7: Epilepsy Context — Spike-Triggered Averaging

**Task:** Imagine you are a researcher analyzing SEEG data from a patient with drug-resistant temporal lobe epilepsy. You have detected 150 interictal epileptiform discharges (IEDs) at a reference contact in the left hippocampus. You want to use spike-triggered averaging to reveal which other brain regions participate in the IED network.

Answer the following questions based on what you learned in this lab:

**Part A:** Which process menu path in Brainstorm would you use to compute the spike-triggered average, and what would you use as the trigger timestamps? (1–2 sentences)

_Your answer:_
> ___

**Part B:** In the auditory oddball paradigm in this tutorial, averaging was justified because the brain's response is time-locked to the stimulus. What assumption must hold for spike-triggered averaging to be valid, and what would happen to your average if this assumption were violated? (2–3 sentences)

_Your answer:_
> ___

**Part C:** You find that a contact in the left temporal neocortex shows a clear averaged response beginning 30 ms before the hippocampal trigger, while another contact in the right hippocampus shows a response beginning 45 ms after the trigger. What does this temporal ordering suggest about the IED propagation network, and why would you be cautious about interpreting this as a definitive causal sequence? (2–3 sentences)

_Your answer:_
> ___

**Model answer for Part A:** You would use the same `Process1 > Average > Average files` pipeline, but the input would be short SEEG epochs time-locked to the IED peak timestamps (extracted as event markers during a spike-detection step). The trigger timestamps are the peak times of the detected interictal discharges at the reference contact.

**Model answer for Part B:** The assumption is that the discharge-triggered response is consistent and time-locked across all 150 IED events — i.e., each IED produces approximately the same propagation pattern. If propagation patterns are heterogeneous (some IEDs propagate anteriorly, others posteriorly), the average would produce a blurred, reduced-amplitude result that underrepresents any single propagation route. Clustering IEDs by morphology before averaging is one strategy to address this. [RESEARCH AND EDUCATION ONLY]

**Model answer for Part C:** The 30 ms pre-trigger response in left temporal neocortex suggests it may be upstream in the IED propagation sequence or even a co-generator. The 45 ms post-trigger response in right hippocampus suggests it is a downstream propagation target. However, you should be cautious because: (1) these are correlational observations, not proof of a causal driving relationship; (2) volume conduction can create apparent time leads; and (3) this interpretation requires integration with the full clinical evaluation by a qualified multidisciplinary team and is investigational only. [RESEARCH AND EDUCATION ONLY — not medical advice]

---

## Reflection Questions

Answer each in 2–5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. **Conceptual:** The guide states that SNR improves by sqrt(N) with trial count. If you have 100 clean trials and your single-trial SNR is 0.1 (signal is buried in noise), what is your averaged SNR? Now suppose a second researcher marks twice as many segments as bad and retains only 25 trials. How does their SNR compare to yours, and what would you notice if you compared your averaged waveforms visually?

2. **Grouping logic:** Suppose you are running a study with 10 epilepsy patients, each completing two sessions on different days. You want to produce one grand average across all patients for each condition (standard, deviant). Which grouping option would you use, and what property of the data would you need to verify before using cross-session and cross-subject averaging in sensor space?

3. **Limitations:** Averaging across trials assumes the brain response is strictly phase-locked to the stimulus onset. Name one class of neural response that would be attenuated or destroyed by averaging, and explain why this matters for epilepsy research in particular.

4. **Bad channels and SNR:** A topographic map of your deviant average shows a region of reduced amplitude over the right temporal sensors. Before concluding that auditory cortex activation is weaker on the right than the left in this patient, what specific property of the average file would you inspect, and what would you look for?

5. **Next step:** The averaged files you produced in this lab feed directly into Tutorial 22 (Source Estimation). What specific property of your averages — improved through the steps in this lab — determines the spatial precision of the source estimates, and why?

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what the "By trial group (folder average)" grouping option does and why it is the correct choice for within-run, within-condition averaging: ___/5
- [ ] I understand why averaging improves SNR proportionally to sqrt(N) and not linearly with N: ___/5
- [ ] I could identify the N100, MMN, and P300 components in a butterfly view by latency and explain which conditions each appears in: ___/5
- [ ] I understand why trial count balancing is necessary before comparing ERP amplitudes between conditions, not just a procedural nicety: ___/5
- [ ] I could explain to a colleague why standard error bands are narrow at ERP peaks and wider at baseline, without looking at notes: ___/5
- [ ] I understand how the same averaging operation applies to interictal spike-triggered averaging in SEEG epilepsy research: ___/5
- [ ] I know what can go wrong at each major step and how to detect the failure (wrong file count, flat GFP, collapsed conditions): ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-16-averaging-guide.md`
- The technical companion: `docs/summaries/tutorial-16-averaging-companion.md`
- Specifically review these sections for the most common gaps:
  - **Grouping options** (Step 2 in the guide) — the most common source of silent errors
  - **Trial count and SNR** (Step 6) — the mathematical basis for balanced designs
  - **Epilepsy connections** — the "How This Connects to Epilepsy Research" section at the end of the guide

---

## What You Produced in This Lab

Summary of outputs to keep:
| Output | Location | What it represents |
|---|---|---|
| `Avg: standard (n=XXX)` Run#01 | Brainstorm intra-subject folder | Arithmetic average of all good standard-condition epochs from the first acquisition run |
| `Avg: deviant (n=XXX)` Run#01 | Brainstorm intra-subject folder | Arithmetic average of all good deviant-condition epochs from the first acquisition run |
| `Avg: standard (n=XXX)` Run#02 | Brainstorm intra-subject folder | Arithmetic average of all good standard-condition epochs from the second acquisition run |
| `Avg: deviant (n=XXX)` Run#02 | Brainstorm intra-subject folder | Arithmetic average of all good deviant-condition epochs from the second acquisition run |
| Four balanced average files (n=39 each) | Brainstorm intra-subject folder | Trial-count-matched averages per condition per run for statistically valid amplitude comparisons |
| Average with standard error (deviant, Run#01) | Brainstorm intra-subject folder | Average file containing the Std field; used for response reliability assessment |
| `lab-16-exercise-1-{initials}.png` | Local screenshots folder | Database explorer confirming four unbalanced average files with trial counts |
| `lab-16-exercise-2-{initials}.png` | Local screenshots folder | Butterfly view with GFP curve at the N100 peak latency |
| `lab-16-exercise-3-{initials}.png` | Local screenshots folder | Side-by-side butterfly views at common scale showing condition differences at 230 ms |
| `lab-16-exercise-5-{initials}.png` | Local screenshots folder | Database showing unbalanced and balanced average files for trial count comparison |
| `lab-16-exercise-6-{initials}.png` | Local screenshots folder | Butterfly view with standard error shading at the N100 peak |

These outputs will be used in **Tutorial 17 — Explore Recordings** for detailed comparison of condition-level responses across multiple display modalities, and in **Tutorial 22 — Source Estimation** where the averaged evoked responses serve as direct input to the inverse problem. The SNR quality of your averages — achieved by maximizing clean trial count and balancing conditions — sets the ceiling for the spatial precision of every source estimate computed in Tutorial 22.

---
_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 16 — Averaging](https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging)_
