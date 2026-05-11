# Lab Notebook: Tutorial 27 — Workflows

> **Estimated time:** 90–120 minutes
> **Difficulty:** Advanced
> **Dataset required:** Any dataset from Tutorials 1–26 (the sample MEG dataset introduced in Tutorial 1 is sufficient for planning exercises; source-level exercises require output from Tutorial 22)
> **Download:** Use the dataset from Tutorial 1: `sample_introduction.zip`
> **Medical disclaimer:** Research and education only. No output from this lab constitutes medical advice. All references to epilepsy applications are investigational.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Write a complete, unambiguous analysis plan for a given experimental design — specifying data dimension, design type, statistical hypothesis, and correction method — before touching any data in Brainstorm.
2. Apply the correct pipeline for constrained cortical sources: Z-score normalization at the single-subject level, rectification before group averaging, and FDR-corrected Chi2 or F-test statistics with the correct degrees of freedom.
3. Identify and explain the pipeline differences required when switching from constrained to unconstrained sources, or from waveform analysis to time-frequency analysis.
4. Recognize which pipeline choices would silently produce invalid results and explain why the error is not detectable from the output alone.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists (or create a new one named `TutorialWorkflows`)
- [ ] The sample MEG dataset has been imported and preprocessed through Tutorial 22: `data_averaged_MEG.mat` and source maps exist under your subject folder
- [ ] Tutorials 22–26 outputs exist: at least one source map file and one statistical map file visible in the Brainstorm database explorer
- [ ] You have a text editor or lab notebook open alongside Brainstorm for writing analysis plans

---

## Exercises

### Exercise 27.1: Write an Analysis Plan Before You Compute Anything

**Task:** Given the two experimental scenarios below, write a complete analysis plan for each. The plan must specify: (a) data dimension, (b) design type, (c) statistical hypothesis, (d) test statistic, (e) correction method, and (f) one key parameter value you must set correctly. You will not run any Brainstorm process in this exercise — the output is the written plan itself.

**Scenario A:** You have 18 epilepsy patients, each of whom underwent a MEG session in which both interictal (condition A) and resting baseline (condition B) epochs were collected within the same session. You want to know where in the brain interictal activity produces stronger oscillatory power than baseline.

**Scenario B:** You have two groups: 12 drug-resistant epilepsy patients (group 1) and 14 drug-responsive patients (group 2). Each subject contributed auditory evoked MEG responses. You want to know whether the two groups differ in auditory cortex source amplitude.

**Steps:**
1. Open a text document or your lab notebook page.
2. For each scenario, answer all six plan elements listed above. Use the terminology from the Key Terms table in `docs/labs/learning-companion/tutorial-27-workflows-guide.md`.
3. For Scenario A, identify which step in the Tutorial 27 guide (Step 1 through Step 10) is most directly relevant to your statistical test choice.
4. For Scenario B, state the degrees of freedom for the F-test if constrained sources are used, and state what they would be if unconstrained sources are used instead.
5. Write one sentence for each scenario explaining what would go wrong if you chose the wrong statistical hypothesis (for example, used the A=B test instead of the Power test for Scenario A).

**Expected output:**
A written analysis plan document (paper or digital) containing two completed plan tables. The plan for Scenario A must name the Chi2 test with degrees of freedom = 18 (constrained) and FDR correction. The plan for Scenario B must name the F-test with F(12, 14) for constrained or F(36, 42) for unconstrained, with FDR correction. If either plan is missing the correction method or the degrees of freedom, the plan is incomplete.

**Screenshot checkpoint:** Take a photograph or screenshot of your written plan and save it as `lab-27-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Uncertain whether Scenario A is within-subject or between-subject | Each subject contributes data for both conditions within one session, which is the definition of within-subject | Re-read the "Within-subject design" definition in the Key Terms table; the key question is whether both conditions come from the same individual |
| Cannot determine the correct test for Scenario B | Confusing within-subject paired design with between-subject independent design | Scenario B has two separate groups with no within-person pairing; this is a between-subject design requiring the independent F-test, not the Chi2 test |
| Unsure whether to use Chi2 or F-test for Scenario A | Both tests appear in Steps 7–8 of the guide | The Chi2 test applies to within-subject designs (each subject contributes A and B); the F-test applies to between-subject designs (two separate groups) |
| Degrees of freedom for unconstrained sources are unclear | Forgot to triple the subject count | Unconstrained sources have three orientation components per grid point; multiply the subject count by 3 for both Chi2 and F-test degrees of freedom |

---

### Exercise 27.2: Trace a Constrained Source Pipeline End-to-End

**Task:** Using the source maps produced in Tutorial 22, trace the complete group-level constrained source analysis pipeline by performing each step in Brainstorm in the correct order. You will produce a group-average source map and verify that it contains only non-negative values.

**Steps:**
1. In Brainstorm, confirm that you have at least one condition's source maps available from Tutorial 22. These should appear under your subject in the database explorer as files with the source icon.
2. Select a source map file. In the Process panel (Process1 tab), add the process `Process > Pre-process > Z-score normalization` and configure it to normalize relative to the pre-stimulus baseline. Confirm the baseline window starts before time zero. Run the process. A new file appears with "zscore" in its name.
3. Verify the single-subject Z-scored map is signed: right-click the output file and select `Display on cortex`. Confirm that both positive (red/yellow) and negative (blue) values are visible. If only positive values appear, the file has already been rectified — this is an error; return to step 2.
4. Apply rectification: with the Z-scored source file selected in Process1, add `Process > Pre-process > Absolute value`. Run it. A new file appears with "abs" in its name.
5. Right-click the rectified file and select `Display on cortex`. Confirm that the colormap shows only non-negative values (one-sided colormap, all values >= 0). This is the expected state of a source map that is ready for group averaging.
6. In the Process2 tab, place the rectified source maps for condition A on the left and condition B on the right. Add `Process > Test > Chi2 test (one-sample)` and set degrees of freedom to the number of subjects in your dataset. Apply FDR correction. Run the test. A statistical map file appears.
7. Right-click the statistical map and display it on the cortex. Apply a significance threshold (p < 0.05, FDR-corrected). Note the spatial extent of significant vertices.

**Expected output:**
- A Z-scored source file (signed, with both positive and negative values visible on the cortical surface display).
- A rectified source file (all values non-negative, confirmed visually on the cortical surface).
- A Chi2 statistical map with FDR correction applied. The file appears in the database under the `(statistics)` node. At least one region of the cortex should cross the significance threshold if genuine evoked activity is present in the data.

**Screenshot checkpoint:** Take a screenshot showing the rectified group source map displayed on the cortical surface (colormap should be one-sided, all values >= 0) and save it as `lab-27-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Z-scored source map shows only positive values after normalization | Absolute value was applied before or during Z-scoring, or a previous processing step rectified the data | Check the file name for "abs" or "norm"; if absolute value was applied, redo from the raw source map without absolute value |
| Chi2 statistical map shows significant results across the entire cortex | FDR correction was not applied, or the test was run on raw (un-normalized) source maps | Re-run the Chi2 test and confirm that FDR is selected in the correction options; also confirm that input files are Z-scored, not raw amplitude |
| `Process > Pre-process > Absolute value` menu path not found | Menu path may differ in your Brainstorm version [UNVERIFIED: verify menu path in current Brainstorm release] | Search for "absolute" in the Brainstorm process search bar; alternatively use `Process > Sources > Absolute value` |
| Degrees of freedom field in Chi2 dialog is unclear | The dialog may ask for the number of subjects or the number of samples | Enter the number of subjects (not trials); for constrained sources, df = number of subjects; confirm this matches your study design |

---

### Exercise 27.3: Compare Constrained vs. Unconstrained Pipeline Decisions

**Task:** Without running new analyses, create a side-by-side comparison table documenting every step where the constrained and unconstrained source pipelines differ. Then answer the targeted question about which pipeline is appropriate for a specific epilepsy research scenario.

**Steps:**
1. Open the tutorial guide at `docs/labs/learning-companion/tutorial-27-workflows-guide.md` and read Steps 5–8.
2. Create a comparison table with the following columns: Pipeline Step | Constrained choice | Unconstrained choice | Reason for difference. Fill in at least five rows covering: the operator applied before group averaging, the group average weighting, the Chi2 test degrees of freedom, the F-test degrees of freedom, and what information is lost after the collapsing operation.
3. Scenario: A research group is studying a cohort of 20 pediatric epilepsy patients using a template anatomy (MNI152) because individual MRI was not available for all patients. They computed unconstrained source maps. They now plan a within-subject comparison of ictal vs. interictal epochs (both collected per patient). Answer: (a) Which collapsing operator should they use? (b) What are the correct Chi2 degrees of freedom? (c) Do they need to project to a template anatomy before group averaging — why or why not?
4. Write your answers in your lab notebook.

**Expected output:**
A completed comparison table with at least five rows (one per pipeline decision point). The answers to the scenario questions must be: (a) Flatten using `Process > Sources > Unconstrained to flat map`; (b) Chi2 df = 3 × 20 = 60; (c) No projection needed because template anatomy was already used for all subjects — all source maps are already in the same anatomical coordinate frame.

**Screenshot checkpoint:** Take a photo or screenshot of your comparison table and save it as `lab-27-exercise-3-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Unsure whether to use Flatten or Absolute value for unconstrained sources | Confusing the two operations | Absolute value applies to a single scalar per vertex (constrained case); Flatten computes the vector norm across three values per vertex (unconstrained case); they are conceptually equivalent but operationally different — use `Process > Sources > Unconstrained to flat map` for unconstrained data |
| Cannot determine whether projection to template is needed | Unclear on what "individual anatomy" vs. "template anatomy" means in this context | Individual anatomy = each subject's own MRI was segmented and used; template anatomy = all subjects share the same MNI152 or fsaverage surface; if template was used for all subjects, all source maps are already in a common space and no re-projection is needed |
| Comparison table has fewer than five rows | Only listed the most obvious differences | Refer to Steps 5–8 of the guide; at minimum include: (1) collapsing operator, (2) group weighting, (3) Chi2 df, (4) F-test df, (5) information lost after collapse |

---

### Exercise 27.4: Time-Frequency Pipeline Decisions and Epilepsy Context

**Task:** Imagine you are analyzing resting-state MEG from 15 focal epilepsy patients and 15 healthy controls. You want to compare gamma-band (30–80 Hz) power between groups at the source level. Answer the full set of pipeline decision questions, and identify two common mistakes that would silently produce incorrect results.

**Steps:**
1. In your lab notebook, state the experimental design type (within-subject or between-subject) and explain your reasoning in one sentence.
2. For the time-frequency step: state whether you would compute magnitude or power from the Brainstorm TF process, and why this matters for the subsequent parametric t-test.
3. State which normalization method (ERD/ERS or Z-score) is more appropriate for a resting-state comparison where there is no well-defined pre-stimulus baseline, and explain your reasoning. Note any uncertainty.
4. Identify the two specific common mistakes described in Step 10 of the tutorial guide that would produce incorrect results in this scenario, and explain what each mistake would cause in practice.
5. State the correct F-test degrees of freedom for the between-group comparison if unconstrained source maps are used.

**Your answers:**
> ___

**Model answer:**
1. Between-subject design: two separate groups (patients vs. controls) each contribute data for one condition (resting state); no within-person pairing is possible.
2. Magnitude (sqrt(power)): magnitude values are more closely Gaussian-distributed than raw power values, which are chi-squared distributed; applying a parametric t-test to raw power violates the normality assumption and can inflate false positive rates.
3. For resting-state data with no pre-stimulus baseline, ERD/ERS normalization as defined in Step 10 does not apply directly because there is no event-related baseline; Z-score normalization relative to an arbitrary baseline segment can be used, but the choice of baseline window must be documented and justified. [UNCERTAIN: Brainstorm's recommended approach for resting-state normalization in group comparisons is not covered in Tutorial 27; consult the resting-state analysis documentation before proceeding.]
4. First mistake: computing TF analysis on power values (magnitude squared) and then running t-tests on those power values — this violates the normality assumption and inflates false positive rates. Second mistake: applying absolute value or rectification to the TF maps before comparison — TF magnitude is already non-negative, so applying absolute value again is redundant and does not improve the analysis.
5. F-test degrees of freedom for unconstrained sources with 15 patients and 15 controls: F(3 × 15, 3 × 15) = F(45, 45).

**Expected output:**
Written answers to all five questions in your lab notebook, with the key parameter values correctly specified: magnitude (not power), F(45, 45) for unconstrained sources, and a correctly identified limitation of ERD/ERS normalization for resting-state data.

**Screenshot checkpoint:** Save your written answers as `lab-27-exercise-4-{your-initials}.png` or keep them in your digital lab notebook.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Cannot decide between ERD/ERS and Z-score for resting state | Both methods are described in the tutorial but the resting-state case is not explicitly covered | The tutorial explicitly notes that resting-state pipelines are not yet covered; flag this as [CONTENT GAP] and use Z-score with a documented baseline segment as the safest available option |
| Unsure why magnitude matters vs. power for t-tests | The statistical distribution issue is not intuitively obvious | Power = magnitude^2; squaring a Gaussian variable produces a chi-squared variable, not a Gaussian; t-tests assume Gaussian input; using sqrt(power) = magnitude keeps the distribution closer to Gaussian |
| F-test degrees of freedom are wrong | Forgot to apply the unconstrained multiplier | For unconstrained sources, multiply both group sizes by 3 before entering as F-test degrees of freedom |

---

## Reflection Questions

Answer each in 2–5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. **Sign ambiguity and group averaging:** Suppose two subjects both have a genuine evoked response in the left motor cortex, but one subject's cortex is folded such that the dipole points inward and the other's points outward. If you average their signed source maps directly, what happens to the group estimate in that region? How does rectification solve this problem, and what information does rectification sacrifice?

2. **Why the order of operations matters:** In Step 5, the guide warns against filtering the source average before Z-score normalization when the baseline is short. Explain, in your own words, why filtering first causes Z-scores to be inflated. Your answer must involve the concept of temporal autocorrelation and its effect on the standard deviation estimate.

3. **Designing a multi-site epilepsy study:** You are coordinating a 5-site epilepsy MEG study. Sites use different MEG systems (CTF, Elekta, 4D Neuroimaging). Each subject contributes pre-surgical interictal MEG and post-surgical follow-up MEG. What is your experimental design (within-subject or between-subject), and why does Z-score normalization at the subject level specifically enable cross-site pooling in a way that raw amplitude comparison does not?

4. **Limits of the Chi2 test:** The guide warns that the Chi2 test is "very sensitive." In a study of 20 subjects with whole-brain source analysis at 15,000 vertices tested across 200 time points, how many statistical tests are being conducted simultaneously? Why does this make FDR correction not just recommended but essential, and what would an uncorrected result likely look like?

---

## Self-Assessment

Rate your confidence (1 = not at all, 5 = completely confident):

- [ ] I can explain what Tutorial 27 accomplishes without looking at any notes: ___/5
- [ ] I understand why each pipeline decision is necessary, not just what it is: ___/5
- [ ] I could select the correct statistical test for any of the six design types covered (single-subject EEG/MEG, group within-subject, group between-subject, constrained, unconstrained, TF): ___/5
- [ ] I understand how this workflow framework applies to epilepsy group research: ___/5
- [ ] I know what can go wrong at each pipeline stage and why the error may not be visibly obvious: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-27-workflows-guide.md`
- The technical companion: `docs/summaries/tutorial-27-workflows-companion.md`
- Specifically the sections: "Step 6: Constrained Cortical Sources — Group Analysis" (for rectification and weighting rules) and "Step 8: Unconstrained Cortical Sources" (for degrees of freedom adjustments)

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| Written analysis plans (Scenarios A and B) | Lab notebook / `lab-27-exercise-1-{initials}.png` | Formal pre-analysis documentation of design type, test statistic, and correction method |
| Z-scored source map (single-subject, signed) | Brainstorm database, under subject folder, filename contains "zscore" | Single-subject normalized source amplitude before group averaging |
| Rectified source map (single-subject, non-negative) | Brainstorm database, filename contains "abs" | Source map ready for group averaging; sign ambiguity removed |
| Chi2 statistical map with FDR correction | Brainstorm database, under (statistics) node | Group-level test of Power(A-B)=0 with multiple comparisons correction |
| Constrained vs. unconstrained comparison table | Lab notebook / `lab-27-exercise-3-{initials}.png` | Decision reference for future analyses |
| Time-frequency pipeline answer sheet | Lab notebook / `lab-27-exercise-4-{initials}.png` | Documentation of TF-specific pipeline rules and their rationale |

These outputs will be used in **Tutorial 28 — Scripting** as inputs for implementing the entire workflow decision framework in MATLAB code, creating fully automated and reproducible analysis scripts that apply the correct pipeline based on the study design you documented here.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 27 — Workflows](https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows)_
