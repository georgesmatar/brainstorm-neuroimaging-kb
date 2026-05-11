# Lab Notebook: Tutorial 18 — Colormaps

> **Estimated time:** 45–60 minutes
> **Difficulty:** Beginner
> **Dataset required:** MEG/EEG sample dataset (auditory evoked responses)
> **Download:** Use the dataset from Tutorial 1: sample_introduction.zip (https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol)
> **Medical disclaimer:** This lab is for research and education only. No output constitutes medical advice. Not for clinical decision-making.

---

## Lab Objectives

By the end of this lab you will be able to:
1. Open the colormap settings panel for any specific data type in Brainstorm using both the right-click figure method and the main Colormaps menu, and explain why the two methods differ in scope.
2. Configure amplitude mapping bounds (Global, Local, and Custom) and demonstrate the visual difference between Global and Local modes on the same figure at a low-amplitude time point.
3. Select an appropriate named colormap (diverging vs. sequential vs. perceptually uniform) for a given data type, and identify colormap artifacts introduced by the jet colormap by comparing it to viridis on the same figure.

---

## Setup Checklist

Before starting:
- [ ] Brainstorm is installed and open [UNVERIFIED: check installation guide on brainstorm wiki]
- [ ] Protocol from Tutorial 1 exists (or create a new one named `TutorialIntroduction`)
- [ ] Dataset is downloaded and accessible: `sample_introduction.zip`
- [ ] Tutorial 16 outputs exist: at least one averaged MEG recording file visible in the Brainstorm database tree (e.g., `Avg: deviant` or `Avg: standard` under your subject's data folder)
- [ ] Tutorial 17 completed: you are comfortable opening figures by double-clicking recordings in the database tree

---

## Exercises

### Exercise 18.1: Accessing Colormap Menus and Confirming Per-Type Independence

**Task:** Open an averaged MEG topography figure and an anatomy surface figure simultaneously. Access the colormap settings for each figure and confirm that Brainstorm maintains entirely independent colormap settings per data type.

**Steps:**
1. In the Brainstorm database tree, locate an averaged MEG recording from Tutorial 16 (e.g., `Avg: deviant`). Double-click it to open a 2D sensor topography figure.
2. In the same database tree, locate your subject's anatomy. Right-click the cortical surface file and select `Display cortical surface` (or use `File > Open > Surface`) to open a 3D anatomy figure. Both figures should now be visible simultaneously.
3. Right-click anywhere on the MEG topography figure. In the popup menu, locate and read the label of the colormap entry — it should read **Colormap: MEG recordings**.
4. Right-click anywhere on the anatomy surface figure. In the popup menu, locate and read the label of the colormap entry — it should read **Colormap: Anatomy** (or similar — not "MEG recordings").
5. Click `Colormap: MEG recordings` on the MEG figure to open its colormap panel. Note the colormap name currently shown.
6. Close that panel. Click `Colormap: Anatomy` on the anatomy figure to open its colormap panel. Note the colormap name — it will differ from the MEG colormap name.
7. Change the MEG colormap to **gray** by selecting it from the colormap name dropdown. Verify that the anatomy surface figure does NOT change color.

**Expected output:**
The MEG topography figure updates to display in grayscale (bright gray = high amplitude, dark gray = low amplitude). The anatomy surface figure remains unchanged in its original colormap (typically a beige-to-orange skin tone or gray matter palette). The colormap popup title for each figure reads a different data type name, confirming that the two settings are stored independently.

**Screenshot checkpoint:** Take a screenshot showing both figures side by side — the MEG figure in gray colormap and the anatomy figure unchanged. Save it as `lab-18-exercise-1-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Right-clicking the MEG figure shows no "Colormap" entry in the popup | The figure may not be in focus or the click landed outside the figure canvas | Click once directly on the figure to focus it, then right-click again on the colored topography area |
| Both figures change color when you change the MEG colormap | You used the main `Colormaps` menu instead of right-clicking the specific figure | Use right-click on the individual figure only; the main menu applies changes globally across all figures of the type |
| Anatomy figure is not available | Tutorial 3 anatomy import was not completed | Go back to Tutorial 3, import the anatomy for your subject, then return here |
| The averaged MEG recording is not in the database tree | Tutorial 16 averaging was not completed or the protocol is different | Complete Tutorial 16 first, or locate any other averaged file in the tree |

---

### Exercise 18.2: Amplitude Mapping — Global vs. Local vs. Custom

**Task:** Apply all three amplitude mapping modes (Global, Local, Custom) to the same averaged MEG figure and document the visual difference at a pre-stimulus baseline time point, confirming that Global correctly represents low-amplitude periods as pale or near-uniform.

**Steps:**
1. Open the averaged MEG topography from Tutorial 16 (double-click the averaged recording in the database tree). Brainstorm will open a combined time series + topography display.
2. In the time series panel, navigate to a pre-stimulus baseline time point (approximately -100 ms before the stimulus, before any visible deflection in the waveform). You can click on the time axis to position the cursor there.
3. Right-click the topography figure and open `Colormap: MEG recordings`.
4. Set **Maximum method** to `Global`. Observe the topography. The pre-stimulus period should appear nearly uniform and pale — there is very little spatial variation in color because absolute amplitudes are low relative to the peak response.
5. Record (write down or screenshot) what the topography looks like at the pre-stimulus time point under Global.
6. Without moving the time cursor, change **Maximum method** to `Local`. Observe the same topography. The figure will now appear colorful and saturated even though the time point has not changed and the data has not changed.
7. Record what the topography looks like under Local at the same time point.
8. Change **Maximum method** to `Custom`. Enter `-220` in the minimum field and `+220` in the maximum field (approximate femtotesla range for MEG auditory responses — adjust if your data uses different units). Confirm the figure updates.
9. Set **Range** to `[-max, max]` (symmetric) and confirm the display is centered at zero.

**Expected output:**
- Under **Global**: at the pre-stimulus baseline, the topography appears nearly white or a uniform pale shade across all sensors. Only a faint gradient is visible. This is the correct representation — the baseline truly has low amplitude.
- Under **Local**: at the same pre-stimulus time point, the topography appears fully saturated and colorful, with vivid spatial patterns. This is misleading — the visual vividness is an artifact of Local rescaling, not a reflection of strong neural activity.
- Under **Custom** (-220 to +220): the figure appearance is stable and reproducible, independent of any particular data value in the current file.

**Screenshot checkpoint:** Take two screenshots at the same pre-stimulus time point: one with Global, one with Local. Save them as `lab-18-exercise-2-global-{your-initials}.png` and `lab-18-exercise-2-local-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| Global and Local look identical at the time point you chose | You may be at a high-amplitude time point (e.g., the peak response at ~100 ms) — try a true baseline time point at -50 ms or -100 ms | Move the time cursor further left into the pre-stimulus baseline; the difference is only visible when baseline amplitude is genuinely low relative to the peak |
| Custom mode fields are grayed out or not visible | The colormap popup may not be fully expanded | Look for an "expand" or "advanced" toggle in the popup, or try resizing the panel |
| The figure does not update when switching modes | A display refresh issue in Brainstorm | Click once on the figure to force a redraw, or close and reopen the figure |
| The MEG unit is not femtotesla (fT) and -220/+220 looks wrong | Your data may be in different units or a different amplitude range | Use Global mode first to determine the actual amplitude range, then enter appropriate Custom bounds |

---

### Exercise 18.3: Colormap Selection — Jet Artifacts vs. Perceptually Uniform Alternatives

**Task:** Apply the jet colormap to the MEG topography at the peak response time point, identify at least one apparent sharp color boundary in the map, then switch to viridis and confirm that the boundary disappears — demonstrating that it was a colormap artifact, not a data feature. Then select the correct colormap type (diverging vs. sequential) for signed MEG data.

**Steps:**
1. Navigate the time cursor to the peak evoked response (the largest deflection in the MEG waveform, typically around 100 ms post-stimulus for an auditory response).
2. Set **Maximum method** to `Global` and **Range** to `[-max, max]`. This is the controlled condition for fair colormap comparison — the amplitude bounds are fixed.
3. Open the colormap popup and select **jet** from the colormap name list. Examine the topography carefully. Look for any sharp color transitions — locations where color appears to jump abruptly from one hue to another with no smooth gradient between them. These transitions are perceptual artifacts of jet's non-linear lightness profile.
4. Note the location of at least one such sharp boundary (e.g., "the transition from yellow to red in the right frontal region appears as a hard edge").
5. Without changing any other setting, switch the colormap to **viridis**. Examine the same region. The sharp boundary should smooth out or disappear — the underlying data has not changed, only the colormap. If a boundary persists with viridis, it is more likely to represent a genuine spatial gradient in the data.
6. Now switch to **magma**. Observe the black-to-white progression. Note how it reads naturally as "low amplitude to high amplitude."
7. Finally, switch to **rwb** (red-white-blue) with **Range** set to `[-max, max]`. Confirm that: the negative-amplitude sensors appear blue, the positive-amplitude sensors appear red, and near-zero sensors appear white. This is the correct diverging colormap for signed MEG data.
8. Compare viridis and rwb on the same signed data. Note that with viridis, the zero-crossing appears as a green band — not a neutral white — making polarity information ambiguous.

**Expected output:**
- With **jet**: at least one apparent sharp spatial boundary visible in the topography where colors transition discontinuously. Common locations include the yellow-to-red transition or the cyan-to-green transition.
- With **viridis**: that sharp boundary is absent or greatly smoothed. Color transitions are gradual across the whole map.
- With **rwb** and `[-max, max]`: the topography shows a clear polarity structure — blue on one side of the head, red on the other, with white near the zero-amplitude sensors. This is interpretable as a dipolar field pattern.
- With **viridis** on signed data: the zero-crossing area appears as green (the middle of the viridis scale), which does not visually communicate "zero amplitude" — confirming that sequential colormaps are inappropriate for signed data.

**Screenshot checkpoint:** Take a screenshot of the same time point with jet applied and another with viridis applied. Save them as `lab-18-exercise-3-jet-{your-initials}.png` and `lab-18-exercise-3-viridis-{your-initials}.png`. Circle or annotate the artifact location in the jet screenshot.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| No sharp boundary is visible with jet | The peak response at your chosen time point may not have strong enough spatial contrast, or you may be using Local maximum (which rescales and can hide the artifact) | Ensure Maximum method is set to Global; try the time point of maximum GFP (enable GFP display via `Extra > Show GFP` in the time series panel and navigate to the GFP peak) |
| viridis is not available in the colormap list | The version of Brainstorm installed may be older than when viridis was added | Update Brainstorm via `Help > Update Brainstorm`; if viridis is still absent, use magma as an alternative [UNVERIFIED: minimum Brainstorm version for viridis] |
| rwb produces a figure where positive peaks appear blue and negative peaks appear red | The Range option may be set to `[min, max]` instead of `[-max, max]`, or the colormap polarity is inverted | Set Range to `[-max, max]` so that the symmetric center corresponds to zero amplitude |
| The jet colormap looks nearly identical to viridis on your data | Your data may have a very simple smooth spatial distribution with no strong gradients | This is a valid outcome — the jet artifact manifests most clearly in data with strong spatial gradients; it does not always produce a visible artifact on every dataset |

---

### Exercise 18.4: Creating a Custom Colormap and Managing Settings

**Task:** Create a named custom colormap with three explicit control point colors (blue at the negative extreme, white at the midpoint, red at the positive extreme), apply it to the MEG figure, verify the midpoint is visually neutral, and then practice the reset and colorbar visibility workflows.

**Steps:**
1. Open the MEG topography figure and right-click to open `Colormap: MEG recordings`.
2. Navigate to `Colormap > New` within the colormap popup.
   - _Menu path in Brainstorm:_ `Right-click figure > Colormap: MEG recordings > Colormap > New`
3. When prompted for a name, enter `my_diverging_blue_white_red`.
4. Specify three key control point colors:
   - Control point 1 (position 0, negative extreme): pure blue — RGB values `[0, 0, 1]`
   - Control point 2 (position 0.5, midpoint/zero): white — RGB values `[1, 1, 1]`
   - Control point 3 (position 1, positive extreme): pure red — RGB values `[1, 0, 0]`
5. Set **Color count** to `64` (64 discrete steps in the lookup table).
6. Confirm creation. Select `my_diverging_blue_white_red` from the colormap dropdown and apply it to the MEG figure.
7. Inspect the midpoint of the colorbar — it should appear white. Inspect the negative-amplitude sensors — they should appear blue. Inspect the positive-amplitude sensors — they should appear red.
8. Now test the reset workflow: drag the Brightness slider to a large positive value (e.g., +50). The figure will shift its appearance. Double-click the colorbar to reset. Confirm that Brightness returns to 0 and the figure returns to the pre-drag appearance.
9. Test colorbar visibility: in the colormap popup, uncheck `Display colorbar`. The colorbar stripe along the figure edge should disappear. Re-check it to restore the colorbar.
10. Clean up: delete the custom colormap via `Right-click figure > Colormap: MEG recordings > Colormap > Delete > my_diverging_blue_white_red`.

**Expected output:**
- The custom colormap `my_diverging_blue_white_red` appears in the colormap name list and updates the figure when selected.
- The colorbar shows a continuous blue-to-white-to-red gradient. The center of the colorbar (corresponding to near-zero amplitude) appears white.
- After dragging Brightness to +50 and then double-clicking the colorbar, Brightness returns to 0 and the figure reverts to the neutral appearance.
- After unchecking `Display colorbar`, the color scale bar disappears from the figure edge, leaving only the data visualization.

**Screenshot checkpoint:** Take a screenshot of the MEG figure with your custom colormap applied, colorbar visible. Save it as `lab-18-exercise-4-custom-{your-initials}.png`.

**Troubleshooting:**
| Problem | Likely cause | Solution |
|---|---|---|
| The midpoint of the custom colormap appears purple or gray instead of white | The white control point was not specified at exactly position 0.5, or was not specified at all — MATLAB interpolates between only two endpoints via a purple-gray midpoint | Re-create the colormap and explicitly add a white control point at the center position (0.5); this is the most common custom colormap mistake |
| Double-clicking the colorbar does not reset the settings | The click may not have registered on the colorbar stripe itself (which is narrow) | Click more precisely on the colorbar strip along the figure edge; alternatively use `Colormap popup > Restore defaults` |
| The `Colormap > New` option is not visible in the popup | The popup may not be fully expanded or the Brainstorm version may differ slightly | Try accessing via the main menu `Colormaps > Edit colormaps` [UNVERIFIED: exact menu path for colormap creation in all Brainstorm versions] |
| The custom colormap is not visible in the dropdown after creation | A Brainstorm display refresh may be needed | Close and reopen the colormap popup; the new colormap should appear in the list |

---

### Exercise 18.5: Epilepsy Context — Colormap Choices for Ictal Source Maps

**Task:** Consider this scenario: you are preparing a source localization map from an ictal MEG discharge for presentation at an epilepsy surgery planning meeting (in a research context). The source amplitude map will be overlaid on the patient's cortical surface. You need to select an appropriate colormap and amplitude mapping mode, and justify your choices.

Answer the following questions based on your experience in Exercises 18.1–18.4:

**Question A:** Which colormap (from those available in Brainstorm) would you apply to the source amplitude overlay on the cortical surface, and why? Consider that source amplitude is strictly non-negative (it represents power or absolute amplitude), and that the audience includes clinicians unfamiliar with perceptually uniform colormaps.

**Your answer:**
> ___

**Model answer:** For strictly non-negative source amplitude (power or absolute value), a sequential perceptually uniform colormap is appropriate. `magma` (black-to-white through purple-orange) is a strong choice because its dark-to-bright progression reads naturally as "inactive-to-active" when overlaid on a gray cortical surface, and its linear lightness progression ensures that no false spatial hotspots are introduced. If the clinical audience is more comfortable with a rainbow-style colormap, `Turbo` is a defensible compromise — substantially more perceptually uniform than `jet` while retaining a familiar hue range. `jet` should be avoided: its non-linear lightness profile creates apparent focal maxima that can mislead seizure onset zone hypothesis formation.

**Question B:** Which amplitude mapping mode (Global, Local, or Custom) would you use when showing both the interictal background activity and the ictal discharge in the same presentation, and why?

**Your answer:**
> ___

**Model answer:** Global or Custom mapping is required when comparing ictal and interictal source maps. Under Global mapping, the amplitude scale is anchored to the maximum value across both periods — so the ictal discharge genuinely appears as the highest-amplitude event relative to the background. Under Local mapping, both periods appear equally saturated with color regardless of their actual amplitudes, completely masking the amplitude hierarchy that defines ictal activity. For a research presentation, Custom mapping with explicitly documented bounds (e.g., 0 to 500 pAm) is most reproducible and should be reported in the methods section.

---

## Reflection Questions

Answer each in 2–5 sentences. These are for your own understanding — there are no wrong answers, only incomplete ones.

1. In Exercise 18.2, the pre-stimulus baseline period appeared nearly white under Global mapping and vivid under Local mapping, yet the data at that time point was identical in both cases. What exactly does Local mapping change, and why does this make it inappropriate for any analysis involving amplitude comparisons — even purely exploratory ones where you "just want to see the pattern"?

2. A colleague argues that the jet colormap should be retained for epilepsy source maps because "everyone recognizes the red-to-blue range as hot-to-cold and immediately understands what they are looking at." Construct a specific, evidence-based counterargument using what you observed in Exercise 18.3. Your answer should name the specific perceptual property that jet lacks and explain what consequence this has for source localization interpretation.

3. You created a two-endpoint custom colormap (blue at one end, red at the other, no white midpoint) and notice the midpoint appears purple-gray rather than white. What property of MATLAB's color interpolation causes this outcome, and would switching to a three-control-point custom colormap with white at 0.5 solve the problem — or is there a deeper limitation that persists even with the correct midpoint specified?

4. Tutorial 19 (Channel Clusters) and Tutorial 22 (Source Estimation) will both rely on the figure display skills you practiced here. Specifically, what colormap and amplitude mapping configuration would you set before beginning Tutorial 22 source estimation figures, and why would getting this wrong at that stage be harder to correct than getting it wrong in Tutorial 18?

---

## Self-Assessment

Rate your confidence (1 = not at all confident, 5 = completely confident):

- [ ] I can explain what this tutorial accomplishes without looking at any notes: ___/5
- [ ] I understand why each amplitude mapping mode (Global, Local, Custom) exists and when each is appropriate: ___/5
- [ ] I could reproduce this analysis on a new dataset from scratch, selecting the correct colormap for each figure type: ___/5
- [ ] I understand how colormap choices connect to the scientific integrity of epilepsy source localization research: ___/5
- [ ] I know what can go wrong with colormap settings (jet artifacts, Local mapping misuse, two-endpoint custom colormaps) and how to detect each: ___/5

**If any rating is below 3, review:**
- The learning companion guide: `docs/labs/learning-companion/tutorial-18-colormaps-guide.md`
- The technical companion: `docs/summaries/tutorial-18-colormaps-companion.md`
- Specifically the sections: "Color Mapping: Minimum and Maximum Bounds" (for amplitude mapping) and "Perceptually Uniform Colormaps" (for jet vs. viridis comparison)

---

## What You Produced in This Lab

Summary of outputs to keep:

| Output | Location | What it represents |
|---|---|---|
| `lab-18-exercise-1-{initials}.png` | Your screenshots folder | MEG figure in gray colormap alongside unchanged anatomy figure — confirms per-type independence |
| `lab-18-exercise-2-global-{initials}.png` | Your screenshots folder | Pre-stimulus baseline with Global mapping — correctly pale, showing true low amplitude |
| `lab-18-exercise-2-local-{initials}.png` | Your screenshots folder | Same time point with Local mapping — misleadingly vivid, demonstrating the Local artifact |
| `lab-18-exercise-3-jet-{initials}.png` | Your screenshots folder | Peak response with jet colormap — shows perceptual boundary artifacts |
| `lab-18-exercise-3-viridis-{initials}.png` | Your screenshots folder | Same time point with viridis — smooth gradients confirm jet artifacts were not data features |
| `lab-18-exercise-4-custom-{initials}.png` | Your screenshots folder | MEG figure with custom blue-white-red colormap — confirms correct midpoint color and colorbar display |
| Colormap preferences | Brainstorm user preferences (auto-saved) | Your chosen colormap and amplitude mapping settings, persisted for future sessions |

These outputs will inform your figure configuration decisions in **Tutorial 19 — Channel Clusters** (spatial grouping of sensors in configured figure views) and, most consequentially, in **Tutorial 22 — Source Estimation** and **Tutorial 24 — Time-Frequency Analysis**, where the amplitude mapping mode and colormap selection directly determine the scientific validity of source localization maps and power spectra used in epilepsy network analysis.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 18 — Colormaps](https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps)_
