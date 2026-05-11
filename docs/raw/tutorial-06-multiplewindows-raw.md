---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows
tutorial_number: 6
tutorial_slug: multiplewindows
fetched_at: 2026-05-04T00:00:00
links_found:
  - url: http://moinmo.in/
    text: MoinMoin Powered
  - url: http://moinmo.in/Python
    text: Python Powered
  - url: http://moinmo.in/GPL
    text: GPL licensed
  - url: http://validator.w3.org/check?uri=referer
    text: Valid HTML 4.01
extraction_quality: complete
extraction_notes: All sections extracted. No images or interactive figures to note.
---

# Tutorial 6: Multiple Windows

**Authors:** Francois Tadel

## Contents

1. General organization
2. Automatic figure positioning
3. Example
4. Multiple views of the same data
5. User setups
6. Uniform amplitude scales
7. Graphic bugs

## General organization

This tutorial explains how figures are positioned on the screen and how to organize your workspace efficiently. Brainstorm allows you to "open easily multiple views or multiple datasets simultaneously."

The "Window layout options" menu provides four automatic figure placement options and the ability to save custom working environments.

Important note: "the Brainstorm window is designed to remain on one side of the screen. All the space of the desktop that is not covered by this window will be used for opening other figures." Do not maximize the Brainstorm window, as automatic data figure management may not function correctly.

## Automatic figure positioning

**Layout options** define how figures are positioned:

- **Tiled:** All figures have similar sizes.

- **Weighted:** Figures with more information receive more screen space, useful when reviewing continuous recordings.

- **Full area:** Each figure uses all available figure space.

- **None:** Figures display at default Matlab positions without reorganization. "Selecting this option can be useful if the auto-arrangement does not work well on your system or if you want to organize your windows by yourself."

**One screen / two screens:** For multiple monitors, Brainstorm can place the database window on one screen and figures on another, or force single-screen usage.

**Full screen:** Figures maximize to cover the Brainstorm window.

**Show all figures:** Brings hidden figures back to view without clicking taskbar buttons.

**User setups:** Save and reuse figure combinations across different datasets.

**Close all figures:** Closes all figures and frees allocated memory.

## Example

- Double-click on **AEF#01** Link to raw file to open MEG sensors.

- Open EOG signals: Right-click on file > EOG > Display time series.

- Open 2D topography for MEG sensors: Right-click on file > MEG > 2D sensor cap.

- Cycle through options: **Tiled**, **Weighted**, **Full area**.

- Select **None**, close all figures using [Close all] button, and reopen them. Notice position is no longer managed by Brainstorm.

- Select **Weighted** again; figures automatically rearrange.

- Test **Full screen** option.

- If two screens are connected, try **One screen** / **Two screens** options.

## Advanced: Multiple views of the same data

- Keep existing figures: MEG, EOG, 2D topography.

- Open another time series view of the same file and MEG sensors:
  - Double-clicking the file only selects the existing figure.
  - To force another view: Right-click on file > MEG > Display time series.
  - "Only the first view that was open on this file shows the events bar and the time navigation bar at the bottom of the figure."

- Rearrange figures in a nicer way.

- Select montage "**CTF LT**" for one figure and "**CTF RF**" for the other:
  - "You can change individually the display properties of each figure."
  - "When creating a new figure, it re-uses the last display properties that were used."
  - "To change the properties of one figure, you have first to select this figure. Clicking on the title bar of the figure is not enough, you have to click **inside** the figure (this is due to some limitations of the Matlab figures implementation)."
  - When the new figure is selected, Record tab controls update for property changes.

- Limitation: "it is not possible to review two continuous datasets at the same time. This is usually not a problem because we typically review the continuous files one after the other."

## Advanced: User setups

- Keep four previously created figures (MEG LT, MEG RF, EOG, 2D sensor).

- In menu "Window layout options" > User setups > New setup > "Test".

- Close all figures using the Close all button.

- Double-click Link to raw file to open MEG sensors again.

- In menu "Window layout options" > User setups > Test. This restores the saved desktop configuration.

- Note: layout **None** is now selected. "Using custom window configurations disables the automatic arrangement of the windows on the screen."

- "This feature is interesting for users who need to review numerous files everyday in a very specific way, for instance in the case of visual inspection of epilepsy recordings."

## Advanced: Uniform amplitude scales

- Set display mode "butterfly" for two MEG time series figures: Uncheck the first button in the Record tab.

- With **Uniform amplitude scale** button in the Record tab, change how amplitude of multiple time series figures is scaled.

- **Selected:** "All the time series figures with similar units have the same y-axis scale, you can compare visually the amplitudes between two datasets."

- **Not selected:** Each figure scales independently to its own maximum amplitude.

## Graphic bugs

If graphic problems occur, there may be OpenGL driver issues. Try:

- Update graphics card drivers.
- Upgrade Matlab version.
- Run compiled version of Brainstorm (see Installation).
- Turn off OpenGL hardware acceleration: Menu File > Edit preferences > _Software_ or _Disabled_.
- Send bug report to Mathworks.

---

**Feedback:** Comments, bug reports, suggestions, questions

Email address (if you expect an answer): [field for input]

---

Tutorials/MultipleWindows (last edited 2020-01-28 21:17:17 by MartinCousineau)

- MoinMoin Powered
- Python Powered
- GPL licensed
- Valid HTML 4.01
