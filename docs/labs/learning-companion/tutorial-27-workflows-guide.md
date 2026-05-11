# Tutorial 27: Workflows — Practical Guide

> **Difficulty level:** Advanced
> **Estimated time:** 90–120 minutes (reading and planning; no new software operations introduced)
> **Prerequisites:** Tutorials 1–26 (full Brainstorm introductory series), especially Tutorial 22: Source Estimation, Tutorial 23: Scouts, Tutorial 24: Time-Frequency, Tutorial 25: Difference, Tutorial 26: Statistics
> **Source:** [Brainstorm Tutorial 27 — Workflows](https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows)
> **Medical note:** This guide is for research and education only. Not medical advice.

---

## What You Will Accomplish

This tutorial does not introduce new software buttons or menus. Instead, it gives you a decision framework — a set of rules that determine which operations to apply, and in which order, based on your experimental design. By the end, you will be able to read an experimental design (single subject vs. group, EEG vs. MEG, constrained vs. unconstrained sources, sensor vs. source vs. time-frequency) and derive the correct analysis pipeline for it. You will also understand why applying the wrong pipeline to correct data still produces invalid results.

## Why This Matters

Every analysis step in Brainstorm has been covered in earlier tutorials, but those tutorials treated each step in isolation. In practice, the steps interact: the choice of statistical test depends on the source model type, the source model type determines whether you rectify or flatten, and rectification must happen at the right moment or group averages silently cancel each other out. This tutorial makes the interaction rules explicit. Without this framework, researchers routinely apply statistically invalid pipelines to technically correct data and publish results that cannot be replicated. For epilepsy research — where group studies compare patients against controls across dozens of subjects — these errors are especially consequential.

## Before You Start

**You need to have completed:**
- [ ] All Tutorials 1–26, or at minimum Tutorials 22–26

**Key Terms** _(defined here so you do not need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Within-subject design | An experiment where each individual contributes data for both conditions A and B, so you can compute a contrast within each person before comparing across people. |
| Between-subject design | An experiment where two separate groups (e.g., patients vs. controls) each contribute data for one condition; no within-person contrast is possible. |
| First-level statistic | A computation done at the individual subject level — for example, computing a subject's average response — before any group-level test. |
| Second-level statistic | A group-level statistical test applied to the outputs of first-level computations; degrees of freedom are the number of subjects, not the number of trials. |
| FDR correction | False Discovery Rate correction for multiple comparisons; recommended when testing thousands of time points or source locations simultaneously. Controls the expected proportion of false discoveries rather than the probability of any single false positive. |
| Sign ambiguity | The problem that reconstructed cortical source amplitudes may have opposite signs across subjects because individual cortical folding points dipoles in different directions at anatomically equivalent locations. Direct group averaging without addressing sign ambiguity causes systematic signal cancellation. |
| Rectification | Applying the absolute value to a cortical source map to remove sign ambiguity before group averaging. Used for constrained sources. |
| Flatten | Computing the vector norm sqrt(Ax^2 + Ay^2 + Az^2) at each grid point to reduce three unconstrained orientation components to one non-negative scalar. The unconstrained-source equivalent of rectification. |
| Z-score normalization | Expressing source amplitude as standard deviations from a pre-stimulus baseline: Z(t) = (x(t) - mean_baseline) / std_baseline. Removes amplitude variability arising from individual differences in anatomy and recording quality. |
| ERD/ERS | Event-Related Desynchronization/Synchronization. A normalization method for time-frequency maps expressing oscillatory power as a percentage change relative to a pre-stimulus baseline. |
| Chi2 test | A parametric group-level statistical test for the hypothesis Power(A-B) = 0. For constrained sources: sum(|Ai-Bi|^2) follows Chi2 with Nsubj degrees of freedom. For unconstrained sources: Chi2 with 3*Nsubj degrees of freedom. Very sensitive; requires careful multiple-comparisons correction. |
| Power F-test | A parametric test comparing source power between two independent subject groups: F = (PowerGroup1/N1) / (PowerGroup2/N2). Degrees of freedom are (N1, N2) for constrained and (3*N1, 3*N2) for unconstrained sources. |
| Scout | A region of interest defined on the cortical surface, typically corresponding to an anatomical parcel from an atlas (e.g., Desikan-Killiany or Destrieux). |
| PCA | Principal Component Analysis. Used within scouts to find the dominant orientation of source activity across all epochs and conditions, avoiding sign inconsistency from condition-specific polarity correction. |
| Constrained sources | Source model where each cortical vertex has one dipole component, oriented perpendicular to the local cortical surface (the surface normal derived from MRI). |
| Unconstrained sources | Source model where each cortical vertex has three orthogonal dipole components with no orientation constraint. |

---

## Step-by-Step Instructions

### Step 1: Define the Research Question

**What you are doing:** Before touching any data, writing down exactly what comparison you intend to make and what statistical test that comparison requires.

**Why:** The correct analysis pipeline is entirely determined by the research question. An incorrect pipeline applied to perfectly preprocessed data still produces invalid results. The two fundamental choices — which dimension to analyze (sensors, sources, or time-frequency) and which statistical hypothesis to test (A=B or Power(A)=Power(B)) — cascade through every subsequent decision.

**Instructions:**

1. Write down your experimental design explicitly. Answer each of these questions:
   - Are you analyzing sensors, cortical sources, or time-frequency maps?
   - Do you have one subject or a group of subjects?
   - Is the design within-subject (both conditions collected from each person) or between-subject (two separate groups)?
   - What is your null hypothesis: A=B (signed amplitude difference) or Power(A)=Power(B) (unsigned energy comparison)?

2. Choose the null hypothesis carefully:
   - **A=B** detects where and when conditions differ but cannot tell you which condition is stronger. Use this when the polarity of the signal is meaningful (e.g., evoked potentials where the direction of a deflection carries information).
   - **Power(A)=Power(B)** detects which condition produces stronger activity. Use this when sign is ambiguous or irrelevant — for example, when comparing coherence magnitudes between groups, or when using unconstrained source models where the sign of each component is arbitrary.
   - _Parameter:_ Set **statistical_test** to `A = B` or `Power(A) = Power(B)` — this choice determines whether downstream source maps will be rectified and which test statistic applies.

3. Plan your correction for multiple comparisons:
   - _Parameter:_ Use **FDR (False Discovery Rate)** correction — this is the Brainstorm recommendation when testing across thousands of spatial or temporal points simultaneously.

**What you should see:** A written analysis plan (even a brief table) specifying: data dimension, design type, statistical hypothesis, and correction method. No Brainstorm output is produced at this step.

> **Common mistake:** Choosing the A=B test when your source model is unconstrained. Unconstrained source components have arbitrary signs; applying A=B directly produces systematic cancellation that makes true effects appear weaker or absent. For unconstrained sources, always use the Power test.

> ✓ **Verify your work:** You can state, in one sentence, which test you will use and why — for example: "Paired t-test on subject-level EEG averages, two-tailed, because each of the 20 subjects contributes data for both conditions A and B." If you cannot state this, clarify the design before proceeding.

---

### Step 2: Apply the Common Preprocessing Pipeline

**What you are doing:** Running the standard event-related preprocessing chain: import anatomy, link recordings, prepare the channel file, edit event markers, filter signals, identify bad data, correct artifacts, and epoch around the events of interest.

**Why:** Every upstream error in preprocessing propagates multiplicatively through the pipeline. A poorly chosen filter reduces sensitivity to target responses. Undetected bad segments inflate variance and reduce statistical power at every sensor and time point. Subjects with very low trial counts introduce systematic variance asymmetry into group tests.

**Instructions:**

1. Follow Tutorials 2–15 for each subject in your study:
   - Import anatomy (individual MRI via FreeSurfer, or template anatomy if no individual MRI is available).
   - Link raw recordings and prepare the channel file.
   - Edit event markers to identify conditions A and B.
   - Filter signals and inspect the power spectral density before and after filtering to verify filter performance.
   - Mark bad channels and bad segments.
   - Apply SSP or ICA for artifact correction.
   - Epoch around event markers.

2. For trial counts:
   - _Parameter:_ **trials_single_subject** — include all good trials (no minimum number imposed).
   - _Parameter:_ **trials_group_analysis** — aim for a similar number of good trials per subject. Reject subjects with substantially fewer good trials than the rest of the group; do not require the counts to be exactly equal.

3. For epilepsy datasets specifically: inspect every baseline epoch individually for interictal epileptiform discharges. A baseline containing even one spike corrupts the Z-score normalization in later steps.

**What you should see:** Cleaned, epoched data for each subject and each condition, organized in the Brainstorm database. The Process menu shows the expected number of files per condition per subject.

> **Common mistake:** Skipping the power spectral density quality check before and after filtering. The PSD reveals whether broadband noise is present, whether powerline artifact remains, and whether any channels are anomalous. In epilepsy recordings, this is also the first-pass screen for channels positioned outside brain tissue or in areas of severe pathological activity.

> ✓ **Verify your work:** For each subject, you should have at least one epoch file per condition. Trial counts per subject per condition should be documented. For group analyses, confirm that no subject has a trial count dramatically lower than the others.

---

### Step 3: EEG Recordings — Averaging and Statistics

**What you are doing:** Computing averages and statistical contrasts at the EEG sensor level, with the correct rules for single-subject and group designs.

**Why:** EEG electrodes are attached to the scalp and move with the head, so the same electrode (e.g., Cz) samples approximately the same cortical region across subjects. This spatial standardization — the 10-20 international system — makes cross-subject sensor-level averaging valid for EEG. MEG sensors do not share this property (see Step 4). Applying the wrong rule for your recording modality produces biased group estimates.

**Instructions:**

1. For single-subject analysis:
   - Average epochs within each condition (Tutorial 16).
   - For statistics: apply an **independent t-test, two-tailed** at each sensor, comparing the distribution of trial-level amplitudes under condition A versus condition B.
   - _Parameter:_ **single_subject_test** = `Independent t-test, two-tailed`

2. For group within-subject analysis (each subject has both conditions A and B):
   - Compute one average per subject per condition (first-level, Tutorial 16).
   - For the second-level group test: apply a **paired t-test, two-tailed** across subjects.
   - _Parameter:_ **group_within_subject_second_level** = `Paired t-test, two-tailed`

3. For group between-subject analysis (two separate groups):
   - Compute one average per subject per condition (first-level).
   - For the second-level group test: apply an **independent t-test, two-tailed** across subjects.
   - _Parameter:_ **group_between_subjects_second_level** = `Independent t-test, two-tailed`

4. Critical rule — never apply to sensor-level data:
   - _Parameter:_ **absolute_value_for_sensor_averaging** = `Never` — taking the absolute value before averaging converts the distribution from signed-Gaussian to half-Gaussian, introduces a positive bias that grows with noise, and makes the averaged signal reflect noise amplitude rather than the evoked response.

**What you should see:** Grand-average sensor waveforms or statistical maps at the sensor level. For group tests, Brainstorm displays a t-statistic map across sensors and time.

> **Common mistake:** Applying MEG averaging restrictions to EEG. MEG sensors are fixed in device space; EEG electrodes move with the head. These are different geometries with different rules. The prohibition on cross-subject sensor averaging applies to MEG, not EEG.

> ✓ **Verify your work:** For a within-subject group design, confirm that you used a paired t-test (not independent). For a between-subject design, confirm the independent t-test. Confirm that no absolute value operation was applied to sensor-level data at any stage.

---

### Step 4: MEG Recordings — Averaging and Statistics

**What you are doing:** Applying the strict rules that govern when MEG sensor-level data can and cannot be averaged.

**Why:** MEG sensors are fixed inside a rigid helmet. Each time a subject sits in the MEG, their head occupies a slightly different position relative to the sensors. This means the same MEG sensor samples a different brain region in different sessions and different subjects. Averaging across sessions or subjects at the sensor level is mathematically equivalent to averaging signals from different brain regions — it attenuates the evoked response and inflates variance. Group MEG analysis must be done in source space.

**Instructions:**

1. Within a single subject, single session: averaging within a run is valid.

2. Cross-run within a single subject:
   - _Parameter:_ **cross_run_averaging** = `Not advised` in general.
   - Exception: if you are using an Elekta/Neuromag MEG system with MaxFilter, head position can be aligned to a reference position before averaging across runs within the same subject. This is valid for within-subject comparisons only — it does not solve the cross-subject problem.

3. Cross-subject at sensor level:
   - _Parameter:_ **cross_subject_averaging_MEG** = `Strongly discouraged` — different head shapes mean the same sensor corresponds to different brain regions across subjects. This rule has no exceptions for group analysis.

4. Group MEG statistics:
   - _Parameter:_ **group_MEG_statistics** = `Not recommended at sensor level` — perform group statistics in source space (Steps 5–7) instead.

**What you should see:** For single-session within-subject MEG analysis: a valid sensor-level average. For group analysis: no sensor-level group map; instead, proceed to source estimation and group source statistics.

> **Common mistake:** Running MaxFilter to align head positions across sessions and then treating the resulting data as if cross-subject sensor comparison is valid. MaxFilter corrects for within-session head motion within one subject. It does not bring different subjects' anatomy into correspondence.

> ✓ **Verify your work:** Confirm that no MEG group statistical map is computed in sensor space. Confirm that all MEG group analysis paths lead to source-space computation in Steps 5–7.

---

### Step 5: Constrained Cortical Sources — Single Subject Average

**What you are doing:** Computing source maps for each recording run, averaging those maps across runs at the source level, and normalizing with Z-score relative to a pre-stimulus baseline.

**Why:** Source-level averaging accounts for run-to-run head position variability by projecting each run's data into a common anatomical coordinate frame before combining. Z-score normalization removes amplitude differences between subjects caused by skull thickness, head size, scalp impedance, and sensor placement — factors that are biologically irrelevant to the evoked response but would confound cross-subject comparison if left uncorrected.

**Instructions:**

1. For each recording run and each condition, compute source maps using your preferred inverse method (Tutorial 22).

2. Average source maps across runs within each subject:
   - _Parameter:_ **weighted_average** = `Yes` — weight each run by its trial count. A run with more trials provides a more reliable estimate and should contribute proportionally more to the within-subject average.

3. Optionally apply a low-pass filter after source estimation:
   - _Parameter:_ **filter_before_normalize** — use caution. If you filter the average before computing the Z-score, and your baseline contains fewer than approximately 200 time points, the filter will inflate autocorrelation in the baseline, causing the standard deviation to be underestimated, and Z-scores to be artificially inflated.
   - Safe practice: apply the low-pass filter before normalization only if your baseline is long enough (approximately 200+ time points at your sampling rate).

4. Normalize with Z-score relative to the pre-stimulus baseline:
   - _Parameter:_ **source_normalization** = `Z-score wrt baseline` — formula: Z(t) = (x(t) - mean_baseline) / std_baseline
   - _In Brainstorm:_ use the normalization option during source estimation or as a post-processing step.

5. Do not rectify at this stage:
   - _Parameter:_ **rectification_single_subject** = `Do not rectify` — the Z-scored source map retains sign information that is interpretable within a single subject. Rectification is reserved for the group averaging step (Step 6).

**What you should see:** One normalized source map per subject per condition: Z(A_subject) and Z(B_subject). These are signed maps — positive values indicate above-baseline activation, negative values indicate below-baseline activity.

> **Common mistake:** Filtering the single-subject average before Z-score normalization when the baseline is shorter than 200 time points. The filter introduces temporal autocorrelation that causes std_baseline to be underestimated, which inflates Z-scores and creates the false appearance of highly significant responses where only noise exists.

> ✓ **Verify your work:** You have one Z-scored source map per subject per condition. The maps are signed (positive and negative values present). No absolute value operation has been applied. The number of time points in the baseline window has been confirmed to be approximately 200 or more before any filtering.

---

### Step 6: Constrained Cortical Sources — Group Analysis

**What you are doing:** Rectifying the single-subject Z-scored source maps (applying absolute value), optionally projecting them to a common template anatomy, computing an equal-weight grand average across subjects, and optionally smoothing spatially.

**Why:** Even at homologous anatomical locations, individual cortical folding means that two subjects can have surface normals pointing in opposite directions. Source amplitude at the same vertex can be positive in one subject and negative in another for identical neural generators. Direct averaging of signed maps produces partial cancellation — the group map appears weaker than any individual subject map. Rectification removes the sign before averaging so that all subjects' activations contribute constructively.

**Instructions:**

1. Rectify each subject's normalized source map:
   - _Parameter:_ **rectify_for_group** = `Yes` — apply absolute value to each Z-scored map.
   - _In Brainstorm:_ `Process > Pre-process > Absolute value`

2. If subjects were processed with individual anatomy, project to template:
   - _Parameter:_ **project_to_template** = `Required when using individual anatomy` — this maps each subject's source values onto a common cortical surface (e.g., fsaverage) so that vertex N corresponds to the same anatomical location in all subjects.
   - If all subjects were already processed with a shared template anatomy, this step is not needed.

3. Average across subjects with equal weights:
   - _Parameter:_ **group_average_weighting** = `Equal weights` — do not weight by trial count. At the group level, all subjects represent one sample of the population and must contribute equally. Weighted averaging would allow subjects with more trials (which may be systematically different from those with fewer trials in epilepsy research) to dominate the group result.

4. Optionally apply spatial smoothing after projection:
   - For non-parametric statistics: smooth after the projection step.
   - For simple group average display: smoothing can be applied before or after projection with equivalent effect.

**What you should see:** A grand-average source map: avg(|Z(A_i)|) for i = 1 to N subjects. All values are non-negative. The map represents the typical absolute magnitude of the evoked response across the group.

> **Common mistake:** Not rectifying before group averaging. The consequence is systematic signal loss — the group average appears weaker than any individual subject's map. This leads researchers to falsely conclude that group-level effects are absent or marginal. A secondary common error is using trial-count-weighted averaging at the group level; trial-count weighting is appropriate within a subject across runs (Step 5) but not between subjects.

> ✓ **Verify your work:** Confirm that all values in the group source map are non-negative (absolute value applied). Confirm that equal weights were used across subjects. If individual anatomy was used, confirm that projection to template occurred before averaging.

---

### Step 7: Constrained Cortical Sources — Statistics

**What you are doing:** Applying the correct statistical test for your design to detect where and when source amplitudes differ between conditions or groups.

**Why:** Each experimental design produces a different data structure going into the statistical test. Using the wrong test — for example, a between-subject test for a within-subject design — inflates variance, reduces power, and produces p-values that do not control the intended error rate.

**Instructions:**

1. For single-subject analysis (comparing conditions across individual trials):
   - Input: source maps computed per individual trial.
   - _Parameter:_ **single_subject_source_test** = `Two-sample t-test, independent, two-tailed`
   - Tests whether the distribution of trial-level source amplitudes differs between condition A and condition B at each vertex.

2. For group within-subject analysis (each subject has both A and B):
   - Input: one subject-level source map per subject per condition.
   - _Parameter:_ **group_within_subject_chi2** = `One-sample Chi2 test` — computes Power(A-B) = sum(|Ai-Bi|^2), which follows Chi2 with Nsubj degrees of freedom for constrained sources.
   - Warning: this test is very sensitive. With 20 subjects and 30,000 source vertices, many vertices will reach significance by chance if FDR correction is not applied. Always apply FDR correction.

3. For group between-subject analysis (two independent groups G1 and G2):
   - Input: one source map per subject per condition.
   - _Parameter:_ **group_between_subjects_f_test** = `Two-sample power F-test` — F(N1, N2) = (PowerG1/N1) / (PowerG2/N2), where PowerG1 = sum(Ai^2) across subjects in group 1.

4. Apply FDR correction in all cases:
   - _Parameter:_ **multiple_comparisons_correction** = `FDR` — correct across all source vertices and time points.

**What you should see:** A statistical map at the source level displaying t-statistics, Chi2 values, or F-statistics with FDR-corrected significance thresholds. Significant clusters indicate where/when conditions or groups differ in source amplitude.

> **Common mistake:** Using the Chi2 test without strict multiple-comparisons correction. Because the Chi2 test sums squared differences across all subjects at every vertex, even a weak consistent trend produces significant values across large portions of the cortex. Reporting uncorrected Chi2 results from whole-brain source analyses in epilepsy research routinely produces false-positive clusters spanning most of the cortex.

> ✓ **Verify your work:** Confirm that FDR correction has been applied. Confirm that the degrees of freedom for the Chi2 or F-test match your number of subjects (not your number of trials). For constrained sources, Chi2 degrees of freedom = Nsubj; F-test degrees of freedom = (N1, N2).

---

### Step 8: Unconstrained Cortical Sources

**What you are doing:** Adapting the Steps 5–7 pipeline for unconstrained source maps, replacing rectification with the flatten operation and adjusting the statistical degrees of freedom.

**Why:** Unconstrained sources have three orientation components per grid point instead of one. A single meaningful number per vertex requires collapsing across those three components using the vector norm (flatten). Because three independent values now contribute to the power sum at each vertex, the Chi2 and F-test degrees of freedom must be tripled relative to the constrained case. Using the wrong degrees of freedom produces dramatically incorrect p-values.

**Instructions:**

1. Replace the rectify operation with the flatten operation:
   - _Parameter:_ **flatten_operator** = `sqrt(Ax^2 + Ay^2 + Az^2)` — computes the vector magnitude across three orientation components at each grid point.
   - _In Brainstorm:_ `Process > Sources > Unconstrained to flat map`
   - This replaces `Process > Pre-process > Absolute value` from Step 6. Apply it at the same point in the workflow — before group averaging.

2. Adjust Chi2 degrees of freedom:
   - _Parameter:_ **chi2_degrees_freedom_unconstrained** = `3 * Nsubj` — instead of Nsubj.
   - Reason: each subject now contributes three squared orientation values to the power sum rather than one.

3. Adjust F-test degrees of freedom:
   - _Parameter:_ **f_test_unconstrained** = `F(3*N1, 3*N2)` — instead of F(N1, N2).

4. All other steps (Z-score normalization, equal-weight group average, FDR correction) are identical to Steps 5–7.

**What you should see:** Flattened source maps with all non-negative values, followed by statistical maps using the adjusted degrees of freedom. The group map represents source power regardless of dipole orientation.

> **Common mistake:** Using Nsubj as the Chi2 degrees of freedom for unconstrained sources. This produces p-values that are far too small — the statistic appears dramatically more significant than it truly is. Always check whether your source maps are constrained or unconstrained before specifying statistical test parameters. [UNCERTAIN: Whether Brainstorm's statistics dialog automatically adjusts degrees of freedom based on source map type; verify this in the current Brainstorm release before running unconstrained source statistics.]

> ✓ **Verify your work:** Confirm that the flatten process (`Process > Sources > Unconstrained to flat map`) was used rather than the absolute value process. Confirm that the Chi2 degrees of freedom entered in the statistics dialog equals 3 * (number of subjects), not the number of subjects alone.

---

### Step 9: Regions of Interest (Scouts) — Statistics

**What you are doing:** Extracting time series from anatomically defined regions of interest (scouts) in a way that avoids sign cancellation within the region, then running statistics on those regional time series.

**Why:** Even within a single subject, different vertices within one scout region may have opposing source orientations because the scout spans both banks of a sulcus. Naive averaging across those vertices partially cancels the signals, underestimating regional activity and producing false-negative conclusions about network involvement.

**Instructions:**

1. Perform within-subject contrasts at the full source map level before extracting scout time series:
   - Compute condition A minus condition B source maps within each subject first.
   - Then extract the scout time series from the contrast map.
   - This ordering ensures that the sign convention for the contrast is consistent across conditions before averaging within the scout region.

2. Alternative approach — use PCA across all files from a subject:
   - _Parameter:_ **scout_averaging_strategy** = `PCA across all epochs and conditions` — PCA is computed using all epochs and conditions simultaneously for one subject. The first principal component captures the dominant temporal pattern across all data. Because it is derived from all conditions jointly, the same component is used consistently in condition A and condition B, eliminating condition-specific sign flipping.
   - _In Brainstorm:_ set the scout extraction function to PCA in the Scouts panel.

3. For group comparison of scout time series:
   - There is no fully clean recommendation for cross-subject sign ambiguity in scouts. Rectifying the scout time series before cross-subject comparison is a practical approach but loses phase information. Document and report the strategy used.

**What you should see:** Scout time series per subject per condition that represent the dominant signal in each anatomical region, without systematic sign cancellation. Subsequent statistics (paired t-test or F-test depending on design) are applied to these regional time series.

> **Common mistake:** Extracting scout time series separately for condition A and then separately for condition B, and then contrasting the results. Brainstorm's polarity correction may choose different sign conventions for the two separate extractions, producing apparent condition differences that are entirely artifactual — a spurious "effect" that exists only in sign convention, not in the data.

> ✓ **Verify your work:** Confirm that scout time series were extracted using either the subject-wise contrast-first approach or PCA computed across all conditions jointly. If PCA was used, confirm it was applied to all epochs and conditions for a given subject simultaneously, not separately per condition.

---

### Step 10: Time-Frequency Maps — Averaging and Statistics

**What you are doing:** Computing time-frequency maps per trial using magnitude values (not raw power), averaging across trials, normalizing with ERD/ERS or Z-score, and applying statistical tests to compare conditions.

**Why:** Time-frequency magnitude values are strictly non-negative — there is no sign ambiguity. This eliminates all the complications around rectification, flattening, and PCA that apply to source waveform analyses. Because the difference between two conditions' TF maps has a clear sign (positive = condition A has more power at that frequency and time; negative = condition B has more), the full A=B test framework applies directly without modification.

**Instructions:**

1. Compute time-frequency decompositions per trial:
   - _Parameter:_ **tf_values_type** = `Magnitude` = sqrt(power) — use the square root of power, not raw power. Magnitude values are closer to Gaussian-distributed than power values, which better satisfies the assumptions of parametric t-tests. The option `Save averaged time-frequency maps` in the TF process can average automatically during decomposition.

2. Average TF magnitude across trials within each subject and condition:
   - Because TF magnitude is non-negative, standard averaging (no rectification needed) is valid.

3. Normalize at the subject level:
   - _Parameter:_ **tf_normalization** = `ERD/ERS` or `Z-score wrt baseline`
   - ERD/ERS expresses TF amplitude as a percentage change relative to the pre-stimulus baseline: (Power(t,f) - mean_baseline(f)) / mean_baseline(f) * 100%.
   - Z-score: Z(t,f) = (magnitude(t,f) - mean_baseline(f)) / std_baseline(f).
   - Apply normalization at the subject level before group averaging.

4. Group averaging and statistics:
   - Average normalized TF maps across subjects with equal weights.
   - Apply the same Chi2 and F-test logic from Steps 7–8, using the appropriate degrees of freedom for the source type underlying the TF analysis.

5. Do not apply rectification or flattening to TF data:
   - TF magnitude is already non-negative. Applying absolute value again is unnecessary and does not improve the analysis.

**What you should see:** Group-averaged ERD/ERS or Z-scored time-frequency maps showing normalized oscillatory power over time and frequency. Statistical maps indicate where conditions or groups differ significantly in oscillatory power.

> **Common mistake:** Computing time-frequency analysis on power values (magnitude squared) and then running parametric t-tests directly on those power values. Power values follow a chi-squared distribution, not a Gaussian distribution. Applying a t-test to chi-squared-distributed data can produce inflated false positive rates, especially with few trials. Use magnitude (sqrt(power)) rather than power.

> ✓ **Verify your work:** Confirm that the TF process was configured to output magnitude (not power). Confirm that normalization (ERD/ERS or Z-score) was applied at the subject level before group averaging. Confirm that no absolute-value or flatten operation was applied to TF maps.

---

## Checkpoint: You Have Completed This Tutorial

After working through all steps, you should have produced:

- [ ] A written analysis plan specifying: data dimension, design type, statistical hypothesis (A=B or Power test), and correction method.
- [ ] Cleaned, epoched data for each subject with documented trial counts per condition.
- [ ] For EEG: sensor-level averages and appropriate statistical maps (paired t-test for within-subject group, independent t-test for between-subject group).
- [ ] For MEG: confirmation that no cross-subject sensor-level averaging was performed; all MEG group analyses routed to source space.
- [ ] For constrained sources: Z-scored single-subject maps, rectified group maps, and statistical maps using Chi2(Nsubj) or F(N1,N2).
- [ ] For unconstrained sources: flattened group maps and statistical maps using Chi2(3*Nsubj) or F(3*N1,3*N2).
- [ ] For scouts: time series extracted using the subject-wise contrast-first strategy or PCA across all conditions jointly.
- [ ] For time-frequency: group maps of ERD/ERS or Z-scored magnitude, computed from magnitude (not power) values.

**If something is missing:** Return to the relevant step above and verify the parameter choices. The most common global mistake in this tutorial is applying the same pipeline regardless of whether sources are constrained or unconstrained — check that distinction first whenever results appear unexpected.

## How This Connects to Epilepsy Research

Every component of this tutorial has a direct application in epilepsy research. The within-subject design applies when comparing ictal versus interictal epochs within individual patients; the between-subject F-test applies when comparing drug-resistant patients against drug-responsive patients or healthy controls. The requirement to rectify before group averaging is not a software technicality — it is what prevents the epileptic network from appearing artificially absent in a group map because one patient's mesial temporal source happens to point the opposite direction from another patient's. The Chi2 test warning about false positives is especially important in epilepsy studies, where the epileptogenic network spans multiple distributed regions and an uncorrected whole-brain test will flag the majority of the cortex as significant. Z-score normalization enables multi-site epilepsy consortia to pool data across centers and recording systems, because it removes absolute amplitude differences that would otherwise confound the analysis. Scout analysis of anatomically defined epileptic network nodes (hippocampus, insula, temporal neocortex) requires the PCA-based or contrast-first approach described in Step 9, or the results will systematically underestimate regional activity due to sign cancellation — leading to false-negative conclusions about network involvement. Time-frequency analysis at gamma and high-frequency oscillation bands follows the same magnitude-not-power and ERD/ERS normalization rules described in Step 10, making this framework the foundation for group-level HFO and gamma-band network research in epilepsy. All applications described here are investigational; no statistical map produced by this workflow constitutes a clinical diagnostic output.

## What Comes Next

Tutorial 28 — **Scripting** builds on the workflow framework you assembled here by showing how to implement every pipeline decision in MATLAB code, creating fully automated and reproducible analysis scripts that can be shared across collaborators and rerun on new datasets without manual intervention.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 27 — Workflows](https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows)_
