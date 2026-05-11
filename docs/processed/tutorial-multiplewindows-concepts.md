# Tutorial 6 — Multiple Windows

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows
**Medical Disclaimer:** This content is for research and education only. No output constitutes medical advice.
**Extraction Quality:** full

## Steps

### Step 1: Understand general window organization
- **What:** Brainstorm occupies one side of the screen; all data figures open in the remaining desktop space.
- **Why:** Maximizing Brainstorm window disrupts automatic figure management.
- **Common Mistakes:** Maximizing the Brainstorm window prevents automatic figure placement.
- **Clinical Relevance:** Efficient screen organization is important when reviewing multiple EEG/SEEG channels and anatomical views simultaneously.

### Step 2: Explore automatic figure positioning layouts
- **What:** Cycle through Tiled, Weighted, Full area, and None layout options.
- **Why:** Different layouts suit different tasks; Weighted is optimal for continuous recording review.
- **Key Parameters:** Layout mode: Tiled | Weighted | Full area | None.
- **Common Mistakes:** Selecting None and being unable to locate figures buried behind each other.
- **Clinical Relevance:** Weighted layout is useful for epilepsy recording review with one large time-series and several smaller reference views.

### Step 3: Open multiple views of the same data
- **What:** Force a second time-series figure for the same file by right-clicking rather than double-clicking.
- **Why:** Enables simultaneous inspection of different sensor groups from the same recording.
- **Common Mistakes:** Double-clicking when a figure already exists only selects the existing figure.
- **Clinical Relevance:** Simultaneous multi-region views are standard in epilepsy surgery workups for bilateral montage comparison.
- **Limitations:** Not possible to review two different continuous datasets simultaneously.

### Step 4: Save and restore user setups
- **What:** Save current combination and arrangement of open figures as a named User Setup.
- **Why:** Standardizes the review workspace for users inspecting many files daily in the same way.
- **Common Mistakes:** User setups switch layout to None; auto-arrangement no longer active.
- **Clinical Relevance:** Particularly valuable for clinical EEG technologists who review epilepsy recordings daily with a fixed layout.

### Step 5: Apply uniform amplitude scales
- **What:** Enable Uniform amplitude scale button to force all open time-series figures with same units to share y-axis scale.
- **Why:** Enables direct visual comparison of signal amplitudes across files without misleading auto-scaling.
- **Common Mistakes:** Comparing files with different sensor types (MEG and EEG) using uniform scale — units differ.
- **Clinical Relevance:** Cross-file amplitude comparison important for assessing medication effects on ictal amplitude.

### Step 6: Troubleshoot graphic bugs
- **What:** Address OpenGL-related rendering artifacts by updating drivers or disabling hardware acceleration.
- **Why:** Graphic artifacts can misrepresent signal morphology.
- **Key Parameters:** OpenGL mode: hardware | software | disabled.
- **Common Mistakes:** Attributing graphic bugs to data quality issues rather than rendering problems.

## Key Concepts

| Term | Definition |
|---|---|
| Tiled layout | Window arrangement giving all figures equal screen space |
| Weighted layout | Window arrangement giving more space to information-rich figures |
| Full area layout | Each new figure expands to fill all available desktop space |
| User setup | Saved desktop configuration storing combination of open figures |
| Uniform amplitude scale | Forces all open time-series with same units to share y-axis scale |
| OpenGL | Graphics rendering API used by MATLAB for figure rendering |

## Menu Paths

- Window layout options > Tiled
- Window layout options > Weighted
- Window layout options > Full area
- Window layout options > None
- Window layout options > User setups > New setup
- Window layout options > Close all figures
- File > Edit preferences > Software (OpenGL disabled)
- Right-click on file > EOG > Display time series
- Right-click on file > MEG > 2D sensor cap

## Clinical Connections

- Weighted layout supports epilepsy recording review with large time-series and reference views
- Simultaneous multi-region views standard in epilepsy surgery workups for bilateral localization
- Uniform amplitude scale important for comparing pre/post-operative recordings
- User setups reduce setup overhead for daily clinical EEG technologist workflows

## Mathematical Concepts

No mathematical operations performed; all steps are UI configuration.

## Content Gaps

- [CONTENT GAP: No screenshots available in raw text to confirm exact menu locations]
