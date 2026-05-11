# Tutorial 16: Average Response — Practical Guide

> **Difficulty level:** Intermediate
> **Estimated time:** 60–90 minutes
> **Prerequisites:** Tutorial 15 (Epoching), Tutorial 14 (Bad Segments), Tutorial 13 (Artifacts SSP)
> **Source:** [Brainstorm Tutorial 16 — Averaging](https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging)
> **Medical note:** This guide is for research and education only. Not medical advice.

---

## What You Will Accomplish

By the end of this tutorial you will have computed evoked average files for each stimulus condition
and each acquisition run, inspected them visually with a low-pass filter and Global Field Power
curve, identified canonical ERP/ERF components by name and latency, explored how bad channels and
unequal trial counts affect the averages, and produced averages that include standard error bands.
Your Brainstorm database will contain averaged files stored in the intra-subject folder alongside
the count of good trials used — the clean, high-SNR waveforms that feed directly into source
estimation and every downstream analysis.

## Why This Matters

Every evoked-potential analysis in human neurophysiology depends on the same mathematical
foundation introduced here: averaging across repeated trials cancels random neural and non-neural
noise, leaving only the brain response that is time-locked to the stimulus. Without this step,
the brain's response — typically 1–10 microvolts — is completely buried by spontaneous EEG
background activity that is 10 to 100 times larger. The averaged evoked response is the starting
point for source estimation (Tutorial 22), time-frequency analysis (Tutorial 24), and ultimately
for the functional connectivity and network analyses that characterize epileptogenic networks in
research. In epilepsy research specifically, spike-triggered averaging applies this same operation
to interictal discharge timestamps from SEEG recordings, revealing which brain regions participate
in each discharge and at what latency — directly relevant to epileptogenic zone mapping.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 13: Artifacts SSP — SSP projectors must be applied during data import
- [ ] Tutorial 14: Bad Segments — bad segments must be marked in the continuous recording
- [ ] Tutorial 15: Epoching — imported epoch files must exist in the Brainstorm database

**Key Terms** _(defined here so you don't need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Evoked response | The average neural signal time-locked to a stimulus, computed across repeated trials to cancel random noise. |
| ERP (event-related potential) | The evoked response measured with EEG, characterized by a series of positive and negative deflections labeled by polarity and latency (e.g., N100, P300). |
| ERF (event-related field) | The MEG equivalent of ERP — averaged magnetic field changes time-locked to a stimulus. |
| GFP (Global Field Power) | The standard deviation of all sensor values at each time point; a reference-independent measure of the spatial strength of the evoked response. Peaks mark ERP component latencies. |
| MMN (Mismatch Negativity) | An ERP component appearing approximately 200–250 ms after an unexpected (deviant) stimulus, reflecting automatic deviance detection in auditory cortex. Does not require active attention. |
| N100 | A negative ERP component approximately 95–100 ms after an auditory stimulus, reflecting primary auditory cortex activation. |
| P300 | A positive ERP component approximately 300 ms after a target stimulus, reflecting cognitive processes including attention, decision making, and working memory. |
| Weighted average | An average where each file contributes proportionally to its Leff value, ensuring that files representing more trials have proportionally greater influence. |
| Leff (effective number of averages) | The number of good trials used to compute an averaged file; used as a weight in subsequent averaging operations. |
| Intra-subject folder | A Brainstorm database folder where results from processes involving multiple acquisition runs within one subject are saved. |

---

## Step-by-Step Instructions

---

### Step 1: Computing the Evoked Average

**What you are doing:** Running the "Average files" process on all imported epoch files to produce
one averaged file per stimulus condition per acquisition run.

**Why:** Averaging across N repeated trials improves signal-to-noise ratio by a factor of
sqrt(N), because the time-locked brain response adds coherently while random background noise
cancels out. Without this step, individual trial epochs are too noisy to identify ERP components
or use for source estimation.

**Instructions:**
1. In the Brainstorm main window, drag all imported epoch files (standard and deviant trials from
   both runs) into the **Process1** box on the left panel.
   - _In Brainstorm:_ Select the epoch files in the database explorer, then drag them into
     the Process1 input area.
2. Open the process pipeline editor.
   - _In Brainstorm:_ Click **Run** at the bottom of the Process1 panel to open the pipeline
     window.
3. Add the averaging process.
   - _In Brainstorm:_ `Process1 > Average > Average files`
4. Configure the parameters:
   - _Parameter:_ Set **Grouping option** to `By trial group (folder)` — this creates four
     separate averages: Run01/standard, Run01/deviant, Run02/standard, Run02/deviant. It
     respects both the stimulus condition label and the acquisition run folder.
   - _Parameter:_ Set **Function** to `Arithmetic average` — a simple mean across trials.
   - _Parameter:_ Check **Keep all event markers** — this copies event markers from individual
     trials into the average file, which is useful for post-hoc artifact quality checking.
   - _Parameter:_ For within-subject, within-run averaging, the **Weighted average** option
     is not needed here. It should be enabled when you later combine averages across sessions
     with different trial counts.
5. Run the pipeline.

**What you should see:** Four new average files appear in the Brainstorm database, one per
condition per run, stored in the intra-subject folder. Each file name includes the condition
name (e.g., "standard" or "deviant") and a parenthetical count showing the number of good trials
used (e.g., "Avg: standard (n=127)"). Bad trials (marked with a red dot) are automatically
excluded — you do not need to remove them manually.

> **Common mistake:** Averaging MEG sensor data across runs with different head positions. If
> your participant moved their head between Run01 and Run02, the same brain source projects onto
> different sensor patterns in each run. Averaging Run01 and Run02 data together in sensor space
> blurs the topography and can produce artifactual amplitude reductions. Always average within
> each run first. If you need to combine information across runs, that should happen after source
> estimation (Tutorial 22), where data is in anatomy-referenced space that is invariant to head
> position.

> **Verify your work:** Confirm that exactly four average files appear in the database — one for
> each combination of run and condition. Open each file's properties and verify that the trial
> count shown matches your expectation from the epoching step. If a count seems too low, return
> to Tutorial 14 and check whether too many segments were marked bad.

---

### Step 2: Choosing the Right Grouping Option

**What you are doing:** Understanding the seven grouping options available in the "Average files"
process so you can select the correct one for your scientific question.

**Why:** The grouping level you choose determines which trials are pooled into a single average.
An incorrect choice silently mixes different conditions together or collapses runs that should be
kept separate — producing a scientifically invalid average with no error message.

**Instructions:**
1. Open the "Average files" process options and locate the **Grouping option** dropdown.
2. Review the seven options and match each to a scientific question:

| Option | What it produces | When to use |
|---|---|---|
| Everything | One output from all selected files | Rarely useful; mixes all conditions and runs |
| By subject | One file per subject | All conditions mixed within a subject |
| By folder (subject average) | One file per subject per folder | |
| By folder (grand average) | One file per folder, across subjects | |
| By trial group (folder average) | **Recommended default:** one file per condition per run | Within-run, within-condition averaging |
| By trial group (subject average) | One file per condition per subject, across runs | Combining runs within a subject after head-position check |
| By trial group (grand average) | One file per condition, across all subjects and runs | Group-level analysis |

3. For this tutorial, confirm **By trial group (folder average)** is selected.

**What you should see:** After running with this option, the database shows separate files for
each condition (standard, deviant) in each folder (Run01, Run02) — four total files for a
two-run, two-condition design.

> **Common mistake:** Selecting "By folder" instead of "By trial group (folder average)." This
> groups everything within a folder together regardless of condition label, so your standard
> and deviant trials are averaged into a single meaningless mixture. Always verify the output
> file count matches your expectation: number of conditions times number of runs times number
> of subjects.

> **Verify your work:** Count the output files. For two conditions and two runs in one subject,
> you must see exactly four average files. Fewer files means grouping collapsed something it
> should not have.

---

### Step 3: Visual Exploration of the Averaged Response

**What you are doing:** Displaying the averaged MEG response in butterfly view with a 40 Hz
low-pass display filter and simultaneously viewing the 2D topographic map evolving over time.

**Why:** Visual inspection confirms that a clean evoked response is present with expected
component latencies, identifies any residual artifacts that survived trial rejection, and checks
that the spatial topography is anatomically plausible. This is your quality gate before any
downstream analysis.

**Instructions:**
1. Right-click one of the average files (start with deviant, Run01) in the database explorer.
   - _In Brainstorm:_ `Right-click average > MEG > Display time series`
2. In the butterfly view window, go to the **Filter** tab at the top of the display.
   - _Parameter:_ Set **Low-pass** to `40 Hz` — this removes high-frequency noise for
     cleaner visualization of the main ERP components. This filter is display-only; it does
     not modify the saved average file.
3. Enable Global Field Power.
   - _In Brainstorm:_ `Extra > Show GFP` — a green line appears showing the spatial standard
     deviation across all sensors at each time point.
4. Right-click within the butterfly view to open a 2D topographic map.
   - _In Brainstorm:_ `Right-click figure > View topography` or separately open via
     `Right-click average > MEG > 2D Sensor cap`
5. Look for the large deflection near 90 ms — this should be visible as a clear peak on many
   channels and as a bilateral temporal hotspot on the topographic map.

**What you should see:** A butterfly plot where many MEG channels show a large, consistent
deflection near 90 ms. The green GFP line peaks at approximately that same latency. The 2D
topographic map at 90 ms shows a bilateral dipolar pattern over the temporal sensors, consistent
with simultaneous activation of both primary auditory cortices. Multiple GFP peaks across the
epoch correspond to the sequence of ERP components.

> **Common mistake:** Not applying a low-pass filter before visual inspection. Without filtering,
> high-frequency residual noise makes the traces appear jagged and can obscure genuine ERP
> components. The 40 Hz cutoff is appropriate for standard auditory ERP components (P50, N100,
> MMN, P300), all of which have dominant energy below 30 Hz. If you are analyzing gamma-band
> responses or high-frequency oscillations (HFOs), do not apply this filter — use a separate
> analysis pathway.

> **Verify your work:** The GFP curve should show at least two to three distinct peaks across
> the 0–500 ms epoch window, not a flat line or a single broad bump. A flat GFP indicates no
> consistent spatial structure was detected — possible averaging failure or a data quality
> problem that requires revisiting earlier preprocessing steps.

---

### Step 4: Identifying ERP Components

**What you are doing:** Identifying the canonical ERP components by name and latency in the
standard and deviant condition averages, and comparing them side by side at a common amplitude
scale.

**Why:** Component identification validates the entire preprocessing pipeline: if expected
components are absent, a preprocessing error likely occurred upstream. It also confirms that the
experimental paradigm produced the expected neural responses before you invest time in source
estimation or statistical analysis.

**Instructions:**
1. Open both the standard and deviant condition averages simultaneously (side by side or
   overlaid).
2. Apply the same 40 Hz low-pass display filter to both.
3. Set a common amplitude scale on both displays.
   - _In Brainstorm:_ Click the **[=]** button to synchronize scales across figure windows.
     This is essential — without a common scale, large differences look small and small
     differences look dramatic.
4. Identify the following components using the latency values as a guide:

| Component | Expected latency | Conditions present | What it reflects |
|---|---|---|---|
| P50 | ~50 ms | Both standard and deviant | Early sensory gating; primary auditory cortex |
| N100 | ~95 ms | Both standard and deviant | Primary and secondary auditory cortex activation; strongest MEG component |
| P200 | ~170 ms | Both; stronger in standard | Continued sensory processing; auditory association cortex |
| MMN | ~230 ms | Deviant condition only | Automatic detection of unexpected sound change; no attention required |
| P300 | ~300 ms | Deviant condition only | Decision making, working memory, button press preparation; note: weak in MEG, strong in EEG |

5. Check whether any event markers appear inside the epoch window in the average file. If
   "blink" or "muscle" markers appear, those event types occurred in epochs that were not
   rejected — review your bad-segment marking from Tutorial 14.

**What you should see:** The deviant condition average shows all five components listed above.
The standard condition average shows P50, N100, and P200 but is missing the MMN and P300
deflections — these are the defining difference between conditions. The N100 (~95 ms) should be
the largest, most visually prominent component in both conditions.

> **Common mistake:** Comparing conditions without setting a common amplitude scale first. If
> each figure auto-scales independently, a 10 nAm response in one condition and a 12 nAm
> response in another may look identical or dramatically different depending on automatic scaling.
> Always press [=] before making any visual comparison between conditions.

> **Verify your work:** Confirm that the MMN component (~230 ms) appears in the deviant average
> but is absent or clearly smaller in the standard average. This is the fundamental result of the
> auditory oddball paradigm. If the MMN is equally present in both conditions, check that the
> correct condition files are displayed and that the trial grouping step separated conditions
> correctly.

---

### Step 5: Understanding How Bad Channels Are Handled

**What you are doing:** Learning how Brainstorm treats channels that were marked bad in some
trials but not others when computing averages, and recognizing the SNR consequences.

**Why:** Different channels may have been bad in different subsets of trials. Brainstorm handles
this gracefully — each channel uses only its own good trials — but this means different channels
may have different effective trial counts in the same average file. Misunderstanding this can
lead to interpreting SNR differences as genuine topographic effects.

**Instructions:**
1. Note that Brainstorm computes each channel's average independently, using only the trials
   where that specific channel was marked good.
2. The file-level **Leff** (effective number of averages) stored in the average file header is
   set to **Nmax = the maximum good-trial count across all channels**, not a single uniform
   value.
3. The consequence: a channel that was good in all 80 trials has sqrt(80) times the single-trial
   SNR; a channel that was good in only 20 trials has sqrt(20) times the single-trial SNR. Their
   SNR ratio is sqrt(80/20) = 2 — a two-fold difference that can appear as a spatial amplitude
   difference in topographic maps.
4. A channel that was bad in every trial is marked bad in the average and excluded from display.
5. No additional configuration is required — this behavior is automatic. The purpose of this
   step is awareness, not action.

**What you should see:** The average file displays normally. However, if you notice that some
sensors appear to have smaller-amplitude responses in the topographic map, check whether those
sensors had frequent bad trials before concluding that the source in that region is weaker.

> **Common mistake:** Interpreting a spatial amplitude reduction in the averaged topography as
> evidence of a weaker brain source at that location, when in fact the channel covering that
> region was bad in many trials and has lower SNR. Before interpreting spatial amplitude
> patterns, check the per-channel trial counts. This is especially important in epilepsy
> research where channels closest to the seizure onset zone tend to have more artifact-
> contaminated trials and therefore systematically lower effective trial counts.

> **Verify your work:** Review the trial count shown in the average file name. If you expect
> approximately 100 good trials per condition, a count of 30 suggests a large fraction of trials
> were rejected, which warrants reviewing the bad-segment marking from Tutorial 14.

---

### Step 6: Selecting Equal Numbers of Trials Before Averaging

**What you are doing:** Using the "Select uniform number of trials" process to choose equal-count
subsets of trials across all conditions and runs before averaging, ensuring a balanced design.

**Why:** Trial count directly determines SNR via the sqrt(N) rule. If the deviant condition has
80 trials and the standard condition has 200, the standard average has sqrt(200/80) = 1.58 times
the SNR of the deviant average. Any amplitude difference between conditions is then partly
confounded by this SNR asymmetry — a smaller deviant amplitude might reflect fewer trials rather
than a weaker brain response. Balanced trial counts remove this confound before statistical
comparison.

**Instructions:**
1. Drag all trial epoch files for both conditions and both runs into the **Process1** box.
2. Add the trial selection process first.
   - _In Brainstorm:_ `Process1 > Files > Select uniform number of trials`
3. Configure selection parameters:
   - _Parameter:_ Set **Grouping** to `By trial group (folder)` — this identifies four groups:
     Run01/deviant, Run01/standard, Run02/deviant, Run02/standard.
   - _Parameter:_ Set **Number of trials per group** to `0` — this automatically uses the
     minimum good-trial count found across all groups. In the tutorial example, this minimum
     is 39 trials [APPROX].
   - _Parameter:_ Set **Selection method** to `Uniformly distributed` — this uses
     `round(linspace(1, Nf, Ns))` to select trials spread evenly across the recording session,
     avoiding biases from alertness or fatigue changes over time.
4. **Immediately** add an averaging step in the same pipeline run, after the selection step.
   - _In Brainstorm:_ Add `Average > Average files` as the next process in the pipeline,
     with the same grouping settings as Step 1.
5. Run the combined pipeline.

**What you should see:** The output averages each reflect exactly 39 (or your minimum count)
trials per condition per run. The file names show a uniform trial count across all four output
files.

> **Common mistake:** Running the trial selection process without immediately connecting it to
> an averaging step in the same pipeline. The selection process only flags which files to use —
> it does not average them. If you run the selection and stop, the selection is discarded. The
> averaging step must follow immediately in the same pipeline execution. This is explicitly
> flagged in the Brainstorm tutorial as the single most common error in this step.

> **Verify your work:** Compare the trial counts in the new balanced average files against the
> unbalanced averages from Step 1. The balanced counts should all be equal (e.g., all four files
> show n=39). If counts differ, the grouping setting in the selection step may not match the
> grouping setting in the averaging step.

---

### Step 7: Computing and Displaying Standard Error

**What you are doing:** Computing the standard error across trials alongside the mean average,
stored in the Std field of the output file, and displayed as a shaded band around each channel's
time series.

**Why:** Standard error quantifies how variable the single-trial responses are around the mean.
It tells you whether the ERP components you see are statistically reliable or might disappear
with more trials. Without variability measures, reporting a mean ERP is insufficient for any
research comparison.

**Instructions:**
1. Drag all trial epoch files into the **Process1** box.
2. Add the averaging process.
   - _In Brainstorm:_ `Process1 > Average > Average files`
3. Change the function parameter:
   - _Parameter:_ Set **Function** to `Arithmetic average + Standard error` instead of
     `Arithmetic average`. This saves the standard error values in the Std field of the output
     file in addition to the mean.
4. Keep all other settings the same as Step 1.
5. Run the pipeline.
6. Display the resulting average.
   - _In Brainstorm:_ `Right-click average > MEG > Display time series`
7. The display shows a light-grey shaded band around the channel traces. This band represents
   the maximum standard error across all sensors at each time point.
8. To see per-channel standard error, select individual channels in the display; a green or red
   shaded area appears around the selected channel's trace.

**What you should see:** The butterfly plot now shows traces with a grey shaded region
surrounding them. Narrow grey bands at ERP component peaks indicate high response reliability
(consistent across trials). Wider bands during periods of no stimulus-locked activity (baseline,
late epoch) are expected and normal.

> **Common mistake:** Confusing standard deviation with standard error. Standard deviation
> describes the spread of individual trial responses (which is large and expected — this is why
> you need averaging). Standard error = SD / sqrt(N) describes uncertainty in the estimated
> mean (which is much smaller, especially with many trials). For comparing ERP amplitudes
> between conditions, standard error is the appropriate measure. For examining single-trial
> variability itself, use standard deviation. Check which function you selected — the Std field
> stores whichever you chose, and Brainstorm does not relabel it.

> **Verify your work:** The grey shaded band should be narrowest at the latencies of the major
> ERP components (where responses are most consistent across trials) and broader during the
> pre-stimulus baseline (where activity is random). If the shaded band is uniformly wide across
> the entire epoch, the average may have residual artifacts contributing high trial-to-trial
> variability — return to Tutorial 14 and review bad-segment marking.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:
- [ ] Four averaged files (Run01/standard, Run01/deviant, Run02/standard, Run02/deviant) stored
      in the intra-subject folder, with trial counts shown in parentheses
- [ ] Butterfly view with 40 Hz display filter applied and GFP curve visible, showing at least
      two to three distinct GFP peaks across the epoch
- [ ] Visual identification of N100, P200, MMN, and P300 components in the deviant condition
      average, and N100 and P200 in the standard condition average
- [ ] Four additional balanced average files with equal trial counts per condition and run,
      produced by the trial selection plus averaging pipeline
- [ ] At least one average file containing the standard error in the Std field, displayed as a
      grey shaded band in the butterfly view

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging)
and compare step-by-step. The most common global issue is that the trial grouping setting in the
averaging process did not match the condition structure of the data — if you see only one or two
output files instead of four, the grouping option collapsed conditions that should have been
kept separate.

---

## How This Connects to Epilepsy Research

Signal averaging occupies a central position in epilepsy neurophysiology research in two
distinct ways. First, the ERP components produced by this tutorial — N100, MMN, P300 — serve as
research biomarkers of cortical function that may be disrupted by epilepsy. Research has reported
that N100 amplitude can be reduced ipsilateral to the seizure onset zone in temporal lobe
epilepsy, that MMN amplitude is reduced when the seizure onset zone involves the superior
temporal plane, and that P300 latency is prolonged in patients with frequent subclinical seizures
or high antiseizure medication burden. These findings are investigational and should not be used
for individual clinical decisions. Second, and more directly relevant to epileptogenic network
research, the same arithmetic averaging operation demonstrated in this tutorial can be applied
to interictal epileptiform discharge (IED) timestamps from SEEG recordings — a technique called
spike-triggered averaging. By aligning all recording epochs to the peak of a detected interictal
spike at a reference contact and averaging across all spike occurrences, researchers can reveal
which other brain regions participate in that discharge network and at what latency. Contacts
showing responses earlier than the trigger may be upstream in the propagation sequence; contacts
responding later are propagation targets. This provides an implicit directed connectivity map of
the interictal discharge network, directly relevant to epileptogenic zone hypothesis formation in
Phase II pre-surgical evaluation. [RESEARCH AND EDUCATION ONLY — spike-triggered averaging is
an investigational research tool, not a standardized clinical protocol, and its interpretation
varies by center and requires integration with full clinical evaluation by a qualified
multidisciplinary team.]

## What Comes Next

Tutorial 17 — **Explore Recordings** builds on the averaged and epoch files you created here
by providing tools for detailed exploration and comparison of recordings across conditions and
subjects.

Tutorial 22 — **Source Estimation** uses the averaged evoked response files you created here
as direct input, projecting them through a head model onto the cortical surface to localize
where in the brain the ERP components were generated. The quality of your averages — particularly
the SNR achieved through maximizing clean trial count and balancing conditions — sets the ceiling
for the spatial precision of every source estimate.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 16](https://neuroimage.usc.edu/brainstorm/Tutorials/Averaging)_
