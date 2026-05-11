---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadChannels
tutorial_number: 11
tutorial_slug: badchannels
fetched_at: 2026-05-04T00:00:00Z
links_found:
  - url: https://neuroimage.usc.edu/bst/download.php
    text: Download
  - url: https://neuroimage.usc.edu/forums/
    text: Forum
extraction_quality: partial
extraction_notes: Content extracted via WebFetch. Core sections captured. Some finer procedural detail (e.g., exact figure screenshots, full menu tree for Edit good/bad channels dialog) not extractable from HTML. Page last edited 2024-04-11 13:09:14 by RaymundoCassani.
---

# Tutorial 11: Bad channels

**Authors:** Francois Tadel, Elizabeth Bock, Sylvain Baillet

---

## Opening statement

"It is common during the acquisition to have a few sensors that are recording values that will not be usable in the data analysis." The tutorial explains that poor signal quality from damaged MEG sensors or poorly connected EEG electrodes can compromise artifact removal and propagate bad signals across channels.

---

## Contents

1. Identifying bad channels
2. Selecting sensors
3. Marking bad channels
4. From the database explorer
5. Epoching and averaging
6. On the hard drive

---

## Identifying bad channels

**Detection methods described:**

- Power spectrum density (PSD) analysis reveals problematic channels
- Visual inspection of signal traces shows excessive noise
- 2D sensor topography comparison with neighboring sensors indicates quality issues

---

## Selecting sensors

**Procedural steps:**

- Double-click recordings for run #01 to access MEG sensors
- Right-click time series figure > View topography (Ctrl+T)
- Right-click topography figure > Channels > Display sensors (Ctrl+E)
- Adjust window layout via `Window layout options > Tiled`
- Single-click to select one channel
- Right-click and drag to select multiple sensors in topography figure

**Channel menu options (right-click on figures):**

- View selected
- Mark selected as bad
- Mark non-selected as bad
- Reset selection
- Mark all channels as good
- Edit good/bad channels

---

## Marking bad channels

**Action sequence:**

- Select channels > right-click > Channels > Mark selected as bad (Delete key)
- Selected channels disappear from views; magnetic fields interpolated
- Display bad-tagged signals via Record tab montage "Bad channels"
- Edit status via right-click > Channels > Edit good/bad channels (color-coded interface)

---

## From the database explorer

**Operations available:**

- Right-click individual data file for single-file operations
- Right-click folder for recursive batch operations across multiple files
- "View all bad channels" menu option shows overview
- "Restore all the good channels" restores before proceeding

---

## Epoching and averaging

"The list of bad channels is saved separately for each dataset." When importing epochs from continuous files, bad channel lists transfer to imported data. Individual epochs can have redefined bad channel status. During averaging, bad channels excluded per trial but retained in other trials where marked good, creating variable trial counts per channel.

---

## On the hard drive

"The list of bad channels is saved for each data file separately, in the field **ChannelFlag**."

- Good channels = **1**
- Bad channels = **-1**

**File structure note:** Raw data requires modifying both `mat.ChannelFlag` and `mat.F.channelflag`; imported data requires only `mat.ChannelFlag`.

---

## Page metadata

Page last edited: 2024-04-11 13:09:14 by RaymundoCassani
