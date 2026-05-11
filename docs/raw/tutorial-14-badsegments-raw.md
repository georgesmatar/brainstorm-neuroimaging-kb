---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments
tutorial_number: 14
tutorial_slug: badsegments
fetched_at: 2026-05-04T00:00:00
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/SSPCookbook
    text: SSP Cookbook
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/CreateProtocol
    text: Tutorial 1 - Create Protocol
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
    text: Tutorial 28 - Scripting
extraction_quality: complete
extraction_notes: Full page content extracted. Images and interactive figures not extractable.
---

# Tutorial 14: Additional Bad Segments

## Page Metadata
- **Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet
- **Last edited:** 2019-07-03 17:22:05 by TakfarinasMedani

## Overview

This tutorial addresses identification and marking of bad segments in MEG recordings. "There are many other possible sources of noise that can make the recordings unusable in our analysis."

## Contents

1. Manual inspection
2. Automatic detection
3. Run #01
4. Run #02
5. Saccade SSP
6. Elekta-Neuromag SQUID jumps
7. Additional documentation

---

## Manual Inspection

**Importance of Manual Review:**

"It is very important to mark bad segments (noisy sections) of the recordings before running any fancy analysis. It may save you hours of repeated work later."

"in terms of quality control, there is no automatic method that will give you results as good as a manual screening of the recordings."

**Recommended Workflow:**

- Display all sensors in columns
- Use large time windows (5-20 seconds)
- Increase sensor gain for visibility
- Use navigation shortcuts: F3, Shift+F3, F4
- Disable autoscale option to maintain consistent amplitude scaling

**Process for Marking Bad Segments:**

1. Click and drag mouse to select noisy segment
2. Right-click > Reject time segment (or Ctrl+B)

Example provided: Run #02 from 206s to 211s

---

## Automatic Detection

**Process Location:** Artifacts > Detect other artifacts

**Description:** "identifies epochs of time that contain typical artifacts from eye movement, subject movement or muscle contractions."

**Frequency Bands Analyzed:**

- **1-7 Hz:** Subject movement, eye movements, dental work/metal artifacts
- **40-240 Hz:** Muscle noise and sensor artifacts

[NOTE: "the alpha band (8-12 Hz) is specifically avoided here since some alpha oscillations can be quite high in amplitude and falsely detected as artifact."]

### Important Notes

- Run cardiac and eye blink artifact cleaning before this detection
- Process is under testing; feedback encouraged on forum
- "We recommend you use the markers that this process creates as suggestions, not as the actual reality."

### Recommendations for Usage

- Start with one run per subject
- Scan recordings to verify detection performance
- Adjust threshold as needed
- Apply to remaining runs
- For many eye movements, use "1-7 Hz" detection with SSP projector (menu: Artifacts > SSP: Generic)
- Re-run artifact detection after applying projector to find remaining artifacts

---

## Run #01

**Steps:**

1. Double-click link to display MEG sensors for Run #01
2. Delete any previously marked bad segments (select BAD category, delete or use Events > Delete group)
3. Select menu: **Artifacts > Detect other artifacts**

**Parameters:**

- **Time window:** Detection time range
- **Sensitivity:** Scale 1-5 (1 = very sensitive, 5 = very conservative, 3 = good default)
- **Frequency band selection:** Check boxes for desired bands

**Output:**

Event types created for each frequency band containing extended events with start/end times. Time resolution is 1 second; epochs may be slightly longer than actual artifacts.

**Processing Steps:**

1. Review detected segments for irregularities
2. Select both event categories in events list
3. Use menu: **Events > Mark group as bad**
4. Alternatively, rename events with tag "bad_" in name
5. Unload data with [X] button
6. Save modifications

---

## Run #02

**Steps:**

1. Double-click link to display MEG sensors for Run #02
2. Run menu: **Artifacts > Detect other artifacts** with same parameters as Run #01
3. Review results (note: "1-7Hz" category contains many saccades, potentially suitable for SSP projector)

**Option A (Skip Advanced):**

Mark both groups as bad using Events > Mark group as bad, or rename to "bad_1-7Hz" and "bad_40-240Hz". Proceed to next tutorial.

---

## Advanced: Saccade SSP

**Purpose:** Remove eye saccade artifacts using SSP projectors

**Steps:**

1. Rename category "1-7Hz" to "saccade"
2. Delete category "40-240Hz"
3. Open EOG recordings: right-click on file > EOG > Display time series
4. Retain only clear saccades: delete events without clear HEOG channel step
5. Run process: **Artifacts > SSP: Generic**

**Process Options:**

[NOTE: Event window option not used because "saccade" events are extended events with built-in duration]

**Results:**

- First component removes artifact effectively
- Keep selected component and click [Save]
- Re-run **Detect other artifacts** process
- Fewer events detected in 1-7Hz band
- Rename categories to "bad_1-7Hz" and "bad_40-240Hz" to flag as bad segments

---

## Advanced: Elekta-Neuromag SQUID Jumps

**Definition:** "sharp steps followed by a change of baseline value" caused by SQUID electronics instability

**Problems Created:**

- Important issues in signal amplitude and frequency analysis
- Difficult to detect and remove, especially after Elekta preprocessing
- MaxFilter/SSS propagates artifact to all sensors if present on one sensor

**Recommended Approaches:**

1. **Manual marking as bad segments** (reasonable number) - 1-7Hz artifact detection usually catches these
2. **Mark affected sensors as bad** before running MaxFilter (if only few sensors affected)
3. **Compute SSP projectors** before MaxFilter/SSS - currently only possible with MNE/MNE-Python. Future Brainstorm versions will support free SSS algorithm.

[UNEXTRACTABLE: Visual examples of SQUID jump before and after MaxFilter (images)]

---

## Additional Documentation

- Tutorial: [SSP Cookbook](https://neuroimage.usc.edu/brainstorm/Tutorials/SSPCookbook)

---

## Feedback Section

Comments, bug reports, suggestions, and questions accepted via email form.
