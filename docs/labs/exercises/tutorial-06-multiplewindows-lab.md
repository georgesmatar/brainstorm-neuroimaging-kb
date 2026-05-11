# Lab Notebook: Tutorial 6 — Multiple Windows

> **Estimated time:** 45–60 minutes
> **Difficulty:** Beginner
> **Dataset required:** CTF MEG sample dataset (same dataset used in Tutorial 5)
> **Download:** Use the dataset from Tutorial 5: `sample_introduction.zip` — see [Tutorial 1](https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol) for the download link
> **Medical disclaimer:** Research and education only. Not medical advice. All references to epilepsy, seizure onset zones, or pre-surgical evaluation are in a research and educational context exclusively. No Brainstorm output constitutes a clinical or surgical recommendation.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Configure the Brainstorm desktop with a dedicated figure area and open at least three simultaneously visible, non-overlapping data figures using automatic layout modes.
2. Open two independent time-series windows from the same raw file, assign a different montage to each, and confirm that the time cursors are synchronized.
3. Save a named User Setup, close all figures, and restore the identical workspace configuration with a single menu action.
4. Enable Uniform amplitude scale across two figures with matching signal units and explain why the shared y-axis makes visual amplitude comparison valid.
5. Apply the diagnostic procedure to distinguish OpenGL rendering artifacts from genuine data anomalies.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists in the Brainstorm database
- [ ] Channel file from Tutorial 4 is assigned to your subject
- [ ] Raw linked file from Tutorial 5 exists in your subject's folder in the database panel
- [ ] The Brainstorm main window is **not** maximized — it must occupy one side of the screen only
- [ ] Dataset accessible: `sample_introduction.zip` contents linked into the Brainstorm database

---

## Exercises

### Exercise 6.1: Desktop Configuration and Layout Modes

**Task:** Configure the Brainstorm desktop correctly, open three figure types simultaneously, and cycle through all four automatic layout modes to observe the effect of each.

**Steps:**
1. Launch Brainstorm. If the main panel is maximized, restore it to a window and manually resize it so it occupies roughly one-quarter to one-third of your screen width. Position it against the left or right screen edge.
2. Confirm there is a visible empty area on the remaining portion of the desktop.
3. In the database panel, right-click your raw linked file and select **MEG > Display time series**. A MEG time-series figure opens.
4. Right-click the same file again and select **EOG > Display time series**. A second figure opens showing eye channels.
5. Right-click the same file again and select **MEG > 2D sensor cap**. A third figure opens showing a topographic sensor cap.
6. Navigate to **Window layout options** in the Brainstorm panel and select **Tiled**. Observe the arrangement.
7. Select **Weighted**. Observe how figure sizes change relative to each other.
8. Select **Full area**. Note that only one figure is fully visible at a time.
9. Select **None**. Note that figures stay wherever they last were.
10. Return to **Weighted** before continuing.

**Expected output:**
With Weighted layout active, all three figure windows are simultaneously visible without overlapping. The MEG time-series window (275 sensors) is visibly larger than the EOG window (fewer channels) and the 2D sensor cap. The 2D sensor cap shows circular sensor positions arranged around a flat head outline. All three windows have separate title bars and can each be independently scrolled or closed.

**Screenshot checkpoint:** Take a screenshot of your full desktop showing all three figures visible with Weighted layout active. Save it as `lab-06-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Figures open but are not visible — Brainstorm appears to do nothing | Brainstorm main window is maximized and is covering the figure area | Restore (un-maximize) the Brainstorm panel, resize it to one-third of screen width, then right-click the file to open figures again |
| All figures stack on top of each other even after selecting Weighted or Tiled | Layout mode was previously set to None and persisted | Open **Window layout options**, explicitly click **Weighted** or **Tiled**, then close and reopen the figures to trigger the re-layout |
| The 2D sensor cap figure shows no sensors (blank head outline) | Channel file has no 3D positions defined, or Tutorial 4 was not completed | Return to Tutorial 4, confirm channel positions are digitized or assigned from a template, then reopen the 2D sensor cap |
| Only two layout modes appear in the menu rather than four | Brainstorm version may be older than expected [UNCERTAIN: exact version where all four modes are present] | Update Brainstorm via the Help menu or check the Brainstorm wiki for version requirements |

---

### Exercise 6.2: Multiple Independent Views with Synchronized Time Cursors

**Task:** Open two separate MEG time-series windows from the same raw file, assign a different montage to each window, and verify that scrolling the time axis in one window simultaneously moves the time cursor in the other.

**Steps:**
1. If you have figures open from Exercise 6.1, close all figures using **Window layout options > Close all figures**.
2. Right-click your raw linked file and select **MEG > Display time series** to open the first MEG window.
3. Right-click the same raw linked file again and select **MEG > Display time series** a second time. Do NOT double-click — confirm that a new, separate figure window has appeared (you should now have two distinct MEG windows with separate title bars, not a single window that was brought to the foreground).
4. Set the layout to **Tiled** so both windows are visible side by side.
5. Click inside (in the signal display area, not the title bar) the left or top figure window to select it.
6. Using Brainstorm's montage selector, assign the montage **CTF LT** (left temporal channels) to this figure. If CTF LT is not available, choose any named montage that selects a subset of channels.
7. Click inside the second figure window to select it.
8. Assign a different montage to this figure — for example **CTF RF** (right frontal channels), or any other named montage different from the first.
9. Slowly scroll the time axis (use the scrollbar or arrow keys) in one of the figures. Watch the other figure.
10. Confirm that the time cursor (vertical line or highlighted position) in both windows advances together.

**Expected output:**
Two separate MEG time-series figure windows are open simultaneously. Each window displays a different subset of channels (confirmed by the different channel labels listed on the y-axis). When you scroll the time axis in either window, the displayed time position advances in both windows identically and at the same moment — the cursors are locked together. The two windows have independent y-axis scales and channel selections, but share a single time position.

**Screenshot checkpoint:** Take a screenshot showing both figure windows side by side with visibly different channel label lists on the y-axis. Save it as `lab-06-exercise-2-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Right-clicking the file a second time and selecting MEG > Display time series brings the existing figure to the foreground instead of opening a new one | This is the expected behavior of double-click, but can also occasionally occur with right-click on some systems | Confirm the number of open figure windows by counting separate title bars; if only one exists, try right-clicking again; if it still fails, use Brainstorm's figure duplication option if available [UNCERTAIN: exact menu path for duplication in all versions] |
| Time cursors do not move together — scrolling one window does not affect the other | The two windows may be displaying data from different files, or may not be linked | Confirm both windows were opened from the exact same raw file entry in the database panel; windows from different files are not time-synchronized |
| Montage names CTF LT and CTF RF do not appear in the montage selector | These montages are CTF-specific and may not apply to other MEG systems or datasets | Use any two available named montages that display different channel subsets; the exercise goal is two windows with different channel selections, not the specific montage names |
| After assigning a montage to one window, the other window's channel display also changes | The click to select the second window may have been on its title bar rather than inside its content area, leaving the first window still selected | Click inside the signal display area of the target figure (click on the actual traces, not the title bar or border), then reassign the montage |

---

### Exercise 6.3: Saving, Closing, and Restoring a User Setup

**Task:** Configure a specific multi-window layout, save it as a named User Setup, close all figures, then restore the identical workspace configuration by applying the saved setup.

**Steps:**
1. Open the following three figures from your raw linked file (right-click each time):
   - **MEG > Display time series** (first window, assign montage CTF LT or any left-biased group)
   - **MEG > Display time series** (second window, assign montage CTF RF or any right-biased group)
   - **MEG > 2D sensor cap**
2. Set the layout to **Tiled** so all three are visible.
3. Navigate to **Window layout options > User setups > New setup**.
4. When prompted for a name, type exactly: `bilateral_review`. Click OK.
5. Navigate to **Window layout options > Close all figures**. Confirm all figure windows disappear from the desktop.
6. In the database panel, click once on your raw linked file to select it (do not open any figures manually).
7. Navigate to **Window layout options > User setups > bilateral_review**.
8. Observe what appears on screen.
9. Check the current layout mode by opening the **Window layout options** menu and noting which mode is active.

**Expected output:**
After applying the saved setup in step 7, three figure windows reappear on the desktop — one MEG time-series figure, a second MEG time-series figure, and a 2D sensor cap — arranged in the same configuration as when the setup was saved. The current layout mode shown in the **Window layout options** menu is **None** (not Tiled or Weighted). This confirms that User Setups disable automatic layout management.

**Screenshot checkpoint:** Take a screenshot immediately after applying the saved setup, showing the three restored figures. Save it as `lab-06-exercise-3-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The User setups submenu does not show `bilateral_review` | The setup was not saved successfully, or Brainstorm preferences were reset | Repeat steps 3–4; confirm the dialog accepted the name without error; if Brainstorm preferences are stored per-session only, check whether Brainstorm was restarted between saving and restoring [UNCERTAIN: exact preference persistence behavior across restarts on all platforms] |
| Applying the setup opens figures but they appear at incorrect or stacked positions | User setups switch layout to None, so no automatic repositioning occurs if screen dimensions changed since saving | Re-save the setup with the current screen configuration, then reapply it |
| Fewer figures reappear than were open when the setup was saved | One of the figures may have been from a source not present in the currently selected file | Confirm the same raw file is selected in the database panel before applying the setup |
| Layout mode shown after applying setup is Tiled or Weighted rather than None | A known behavior difference may exist in some Brainstorm versions [UNCERTAIN: whether all versions set layout to None on User Setup application] | Manually verify by opening Window layout options and reading the checked entry |

---

### Exercise 6.4: Uniform Amplitude Scale and Cross-Figure Comparison

**Task:** Enable Uniform amplitude scale across two MEG time-series figures and observe how the shared y-axis changes the visual representation of signal amplitude. Then disable it and observe the change.

**Steps:**
1. Open two MEG time-series figures from your raw linked file (right-click twice and select MEG > Display time series each time).
2. Set the layout to **Tiled** so both are visible.
3. In the Brainstorm **Record** tab, locate the **Uniform amplitude scale** button. Click it once to enable it.
4. Observe the y-axis labels on both figures. Record the minimum and maximum values shown.
5. Now navigate to a time segment in the recording where the MEG signal has visibly higher amplitude (look for a segment with larger deflections; an artifact or strong evoked response works well). Use one figure to find it.
6. Observe how the signal appears in both figures once the time cursor moves to the high-amplitude region.
7. Click the **Uniform amplitude scale** button again to disable it.
8. Observe how the y-axis changes on each figure independently.

**Expected output:**
With Uniform amplitude scale enabled: both figures display the same numerical values on their y-axes (e.g., both show a range of -800 fT to +800 fT, or whatever range the larger-amplitude recording segment requires). In the figure displaying a lower-amplitude segment, the signal traces appear compressed toward the center of the axis — correctly representing that the amplitude is genuinely smaller. With Uniform amplitude scale disabled: each figure's y-axis independently auto-scales to fill the display, and visually similar trace heights can represent very different actual amplitudes.

**Screenshot checkpoint:** Take two screenshots side by side — one with Uniform amplitude scale on, one with it off — for the same time segment. Name them `lab-06-exercise-4a-{your-initials}.png` and `lab-06-exercise-4b-{your-initials}.png`.

**Question to answer:** You have just seen that disabling Uniform amplitude scale makes both figures look "full" regardless of actual signal size. Under what specific research condition would failing to use Uniform amplitude scale lead to a scientifically incorrect conclusion? Write your answer in 2-3 sentences in the space below.

_Your answer:_
> ___

**Expected observation:** With Uniform amplitude scale on, one figure (the lower-amplitude one) shows traces that do not fill the full y-axis range. The difference in trace heights between the two windows reflects a genuine difference in signal amplitude, not a display artifact. With it off, both windows appear equally "full" even when one contains signals that are two to three times larger in actual amplitude.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| After enabling Uniform amplitude scale, both figures show the same y-axis numbers but the traces look identical in height with no visible difference | The two figures may be displaying the same time segment with no amplitude difference between montages at that moment | Navigate to a time segment where the two channel groups have visibly different amplitudes, or open a figure from a different epoch (e.g., a baseline vs. an artifact-containing segment) |
| Uniform amplitude scale button is not visible in the Record tab | The Record tab may not be selected, or the figure type may not support this option | Click on one of the open time-series figures to bring it into focus; the Record tab should become active and show the uniform scale option |
| After enabling Uniform amplitude scale with one MEG and one EEG figure open, one figure appears completely flat | MEG (femtotesla) and EEG (microvolts) have incompatible units; the scale is set by one modality making the other appear near-zero | This confirms the expected failure mode: close one figure so only figures with identical units remain, then re-enable the uniform scale |

---

### Exercise 6.5: Epilepsy Context — Designing a Bilateral SEEG Review Workspace

**Task:** Imagine you are reviewing a 10-minute SEEG recording from a patient with suspected mesial temporal lobe epilepsy. You have contacts in the left hippocampus (LHC), right hippocampus (RHC), left amygdala (LAMG), right amygdala (RAMG), and left frontal lobe (LFRON). Using what you have learned in this tutorial, describe the multi-window Brainstorm workspace you would configure, including which layout mode you would use, how many windows you would open, which channel groups would go in each window, whether you would enable Uniform amplitude scale, and what User Setup name you would save it under.

You do not need to actually perform this on SEEG data — describe your design in the space below.

**Your answer:**
> ___

**Model answer:** A practical bilateral SEEG review workspace would open three time-series windows: one showing left-hemisphere contacts (LHC + LAMG), one showing right-hemisphere contacts (RHC + RAMG), and one showing the frontal contact (LFRON) to track propagation. A fourth window could show the 2D sensor cap if intracranial electrode positions are reconstructed. The Weighted layout would place the largest window on the left-hemisphere group (the hypothesized onset side), with smaller but co-visible windows for the contralateral and frontal contacts. Uniform amplitude scale should be enabled so that an asymmetric ictal buildup — larger amplitude on the left than the right — is visually apparent rather than equalized by independent auto-scaling. This workspace would be saved as a User Setup (e.g., `SEEG_MTLE_bilateral`) so the same standardized display is used across all patients in the research cohort, reducing reviewer bias from inconsistent visualization environments. (Research and education only — this describes a research workflow, not a clinical protocol.)

---

## Reflection Questions

Answer each in 2-5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. **Weighted layout gives more screen space to figures with more channels. Does more screen space mean more information is available in that figure, or does it mean the same information is displayed more legibly?** What would happen to the data if you were to use Tiled layout instead for the same set of figures?

2. **You saved a User Setup and confirmed that applying it sets the layout mode to None.** This means that if you then open an additional figure after applying the setup, it will not be automatically positioned. In a real epilepsy research workflow reviewing 50 patients with the same electrode implantation scheme, why is this a practical limitation and how would you work around it?

3. **Uniform amplitude scale is described as only valid when figures have identical signal units.** What would go wrong, specifically in numerical and visual terms, if you applied Uniform amplitude scale to a combination of a MEG figure (signals in femtotesla, ~100 fT range) and an EEG figure (signals in microvolts, ~50 µV range)? Which one would appear pathologically abnormal and why?

4. **An OpenGL rendering artifact can make a perfectly normal signal look like a spike, a dropout, or a flat line.** Describe the one observation that most reliably distinguishes a rendering artifact from a genuine data problem, and explain why that observation is diagnostic.

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can configure the Brainstorm desktop correctly so figures are not obscured by the main panel: ___/5
- [ ] I can explain the difference between Tiled, Weighted, Full area, and None layouts and choose the right one for a given task: ___/5
- [ ] I can open two independent time-series windows from the same file and confirm they are genuinely separate (not just the same window brought to the foreground): ___/5
- [ ] I can save a User Setup, close all figures, and restore the workspace — and I understand why the layout mode changes to None afterward: ___/5
- [ ] I can explain when Uniform amplitude scale is valid and when it would produce a misleading result: ___/5
- [ ] I know where to find the OpenGL preference setting and what each option (hardware/software/disabled) implies for rendering reliability vs. speed: ___/5
- [ ] I understand how this tutorial connects to epilepsy research — specifically the bilateral SEEG review workflow: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-06-multiplewindows-guide.md`
- Specifically review: the "Step 3: Open Multiple Views of the Same Data" section (for window creation), "Step 5: Apply Uniform Amplitude Scales" (for scale validity), and "Step 6: Troubleshoot Graphic Bugs" (for the OpenGL diagnostic procedure).

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| `lab-06-exercise-1-{initials}.png` | Your screenshots folder | Three simultaneously visible figures in Weighted layout, confirming correct desktop configuration |
| `lab-06-exercise-2-{initials}.png` | Your screenshots folder | Two MEG windows from the same file with different montages and synchronized time cursors |
| `lab-06-exercise-3-{initials}.png` | Your screenshots folder | Three figures restored from the saved `bilateral_review` User Setup |
| `lab-06-exercise-4a-{initials}.png` | Your screenshots folder | Uniform amplitude scale enabled — both figures share the same y-axis range |
| `lab-06-exercise-4b-{initials}.png` | Your screenshots folder | Uniform amplitude scale disabled — each figure independently auto-scales |
| `bilateral_review` User Setup | Brainstorm preferences (internal) | Saved workspace: two MEG time-series montages plus 2D sensor cap |

These outputs will be used in **Tutorial 7 — Event Markers** as the workspace foundation for annotating specific time points (seizure onsets, interictal discharges, artifacts) within the multi-window display environment you have now configured. Specifically, the synchronized multi-window display you produced in Exercise 6.2 is the environment in which event markers added in Tutorial 7 will propagate across all open windows simultaneously.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 6 — Multiple Windows](https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows)_
