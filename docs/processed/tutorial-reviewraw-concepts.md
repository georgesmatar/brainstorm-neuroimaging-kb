# Tutorial 5 — Review Continuous Recordings

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/ReviewRaw
**Medical Disclaimer:** This content is for research and education only. No output constitutes medical advice.
**Extraction Quality:** full

## Steps

### Step 1: Open the recordings
- **What:** Right-click the Link to Raw File node and select a channel type to open the time-series viewer.
- **Why:** Provides access to raw signal data for visual inspection; prerequisite for all quality assessment.
- **Input:** Link to Raw File node in Brainstorm database.
- **Output:** Time-series figure window displaying selected channel type.
- **Common Mistakes:** Maximizing the Brainstorm window interferes with automatic figure positioning.
- **Clinical Relevance:** First step in reviewing any neurophysiology recording including clinical EEG/SEEG.

### Step 2: Navigate in time
- **What:** Use keyboard shortcuts, mouse interactions, and time panel controls to scroll through the recording.
- **Why:** Enables systematic review of long recordings to identify artifacts, events, or patterns.
- **Mathematical Basis:** Time index arithmetic: `sample = round(time_seconds × sampling_frequency)`.
- **Clinical Relevance:** Efficient time navigation is critical for epilepsy spike review and sleep staging.
- **Limitations:** Navigation speed depends on file size and disk I/O; very large files may be slow to seek.

### Step 3: Switch epoched/continuous mode
- **What:** Convert CTF file stored as 1-second epochs into a single continuous recording via right-click > Switch epoched/continuous.
- **Why:** CTF system stores continuous recordings as fixed-length epoch blocks; switching removes artificial boundaries.
- **Common Mistakes:** Forgetting to apply the switch to all files; switch only modifies database link, not original file.
- **Clinical Relevance:** Essential for reviewing ictal or interictal activity that spans epoch boundaries.

### Step 4: Select display mode (Butterfly / Column)
- **What:** Toggle between Butterfly (all traces overlaid) and Column (traces stacked) display modes.
- **Why:** Butterfly shows global amplitude patterns; Column allows individual channel inspection.
- **Common Mistakes:** Attempting to read individual channel labels in Butterfly mode with 274 sensors — use montage first.
- **Clinical Relevance:** Column display is standard layout for clinical EEG reading.

### Step 5: Montage selection
- **What:** Select predefined or custom channel group from Montage drop-down to display only a relevant subset.
- **Why:** Reduces visual clutter from 274 MEG sensors to manageable subset.
- **Key Parameters:** Montage names: CTF LT, CTF RF, All channels; keyboard shortcut Shift+A for all.
- **Clinical Relevance:** Region-specific montage review is standard in epilepsy localization.

### Step 6: Amplitude scale adjustment
- **What:** Adjust vertical amplitude scale using gain buttons, auto-scale, flip Y, or manual entry.
- **Why:** Correct scaling is essential for detecting subtle signals and visually consistent comparisons.
- **Mathematical Basis:** Linear scaling: `displayed_amplitude = raw_amplitude × gain_factor`. DC removal: `x_display(t) = x(t) - mean(x over window)`.
- **Common Mistakes:** Leaving Auto-scale enabled while scrolling causes unpredictable scale changes.
- **Clinical Relevance:** Amplitude scaling directly affects visual detectability of epileptic spikes; clinical EEG requires specific resolutions (e.g., 7 µV/mm).

### Step 7: Set axis resolution
- **What:** Explicitly define time-per-pixel and amplitude-per-pixel resolution via CTRL+O.
- **Why:** Reproducible axis resolution required for visual spike detection in epilepsy.
- **Mathematical Basis:** `pixel_time = figure_width_pixels / time_window_duration`.
- **Common Mistakes:** Resizing the figure after setting resolution destroys the calibrated scale.
- **Clinical Relevance:** Standard clinical EEG at 30 mm/s and 7 µV/mm enables direct comparison with clinical reads.

### Step 8: Visualization filters
- **What:** Apply band-pass, high-pass, low-pass, or notch filter to current display window for on-the-fly exploration.
- **Why:** Allows rapid assessment of frequency band content without permanently modifying data.
- **Common Mistakes:** Forgetting to uncheck filters after exploration causes them to persist. Confusion between visualization filters and permanent Process1 filters.
- **Clinical Relevance:** HFO detection in epilepsy requires gamma-band filters in Brainstorm viewer.
- **Limitations:** Results for visualization only; too-short windows produce edge artifacts.

## Key Concepts

| Term | Definition |
|---|---|
| Link to Raw File | .mat file with header info from raw recording, without copying raw data |
| Butterfly display | All channel traces overlaid on same axes |
| Column display | Each channel trace in separate row |
| Montage | Predefined or custom channel selection and grouping |
| DC offset removal | Subtraction of mean signal value over current window |
| Visualization filter | Transient filter for display only; results not saved |
| Axis resolution | Explicit time-per-pixel and amplitude-per-pixel display setting |

## Parameters

| Parameter | Value | Notes |
|---|---|---|
| DC offset removal | Enabled (recommended) | Disable if using high-pass filter |
| Axis resolution shortcut | CTRL+O | Opens Set axis resolution dialog |
| Montage | All channels | Shift+A shortcut |

## Menu Paths

- Right-click on Link to raw file > MEG > Display time series
- Right-click on Link to raw file > Switch epoched/continuous
- Record toolbar > Display mode button
- Record toolbar > Montage drop-down menu
- Display menu > Amplitude > Set axis resolution
- Display menu > Time > Display time as absolute time
- Filter tab > High-pass / Low-pass / Notch

## Clinical Connections

- Axis resolution set to 30 mm/s and 7 µV/mm matches clinical EEG reading standards
- High-frequency oscillation (HFO) detection requires gamma-band visualization filters
- Region-specific montage review is standard in epilepsy localization workups
- Efficient time navigation enables systematic spike review in long-duration monitoring

## Mathematical Concepts

- DC offset removal: `x_display(t) = x(t) - mean(x over current window)`
- Linear amplitude scaling: `displayed = raw × gain_factor`
- Time index: `sample = round(time_s × fs)`
- Axis pixel calculation: `pixel_time = figure_width / window_duration`

## Uncertainty Flags

- [UNCERTAIN: Exact default page duration may differ from 1 s in non-CTF datasets]
