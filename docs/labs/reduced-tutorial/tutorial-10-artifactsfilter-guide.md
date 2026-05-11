# Tutorial 10: Power Spectrum and Frequency Filters — Practical Guide

> **Difficulty level:** Intermediate
> **Estimated time:** 60–90 minutes
> **Prerequisites:** Tutorial 9 (Pipeline Editor), Tutorial 5 (Review Raw Data), basic familiarity with MEG/EEG recordings loaded in a Brainstorm protocol
> **Source:** [Brainstorm Tutorial 10 — ArtifactsFilter](https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter)
> **Medical note:** This guide is for research and education only. Not medical advice.

---

## What You Will Accomplish

By the end of this tutorial you will have computed a Power Spectral Density (PSD) estimate
for all three of your datasets, used the spectrum viewer to identify power line noise at
60 Hz and its harmonics, applied a notch filter to remove those artifacts, verified the
result by re-running the PSD on the cleaned data, and removed the original unfiltered
dataset folders from the Brainstorm database. You will end with three notch-filtered
continuous recordings stored in your Brainstorm protocol, ready for downstream
preprocessing steps.

## Why This Matters

Every subsequent analysis — source reconstruction, connectivity estimation, spike
detection, high-frequency oscillation (HFO) detection — depends on a signal that has been
deliberately cleaned of technical noise. Power line contamination at 60 Hz (North America)
or 50 Hz (Europe) and its harmonics appears as sharp sinusoidal peaks in the spectrum. If
left in the data, these peaks inflate coherence between all electrode pairs at those
frequencies, produce false peaks in time-frequency maps, and — critically in epilepsy
research — can mimic or mask high-frequency oscillations in the ripple band (80–250 Hz)
and fast ripple band (250–500 Hz). The diagnostic-then-intervene approach taught in this
tutorial — inspect the spectrum first, filter only what you can see needs filtering — is
the correct professional practice. Applying filters blindly is one of the most common and
consequential beginner errors in neuroimaging pipelines.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 5: Review Raw Data (MEG/EEG data loaded and visible in Brainstorm)
- [ ] Tutorial 9: Pipeline Editor (familiarity with Process1 and the process list)

**Key Terms** _(defined here so you don't need to stop and look them up)_

| Term | Plain-language definition |
|---|---|
| Power Spectral Density (PSD) | A graph showing how much signal power exists at each frequency, measured in units like V²/Hz. Think of it as an X-ray of your recording's frequency content. |
| Welch's method | A technique for estimating the PSD by dividing the recording into overlapping time windows, computing an FFT on each window, and averaging the results. Averaging reduces random noise in the estimate. |
| Hamming window | A mathematical taper applied to each time window before the FFT. It smoothly reduces the signal to zero at the window edges, which prevents a mathematical artifact called spectral leakage. |
| Frequency resolution | The smallest frequency difference the PSD can distinguish between adjacent bins. Controlled by the length of each Welch window: longer window = finer resolution. |
| Notch filter | A filter that removes a very narrow range of frequencies centered on a target (e.g., 60 Hz) while leaving everything else essentially untouched. |
| Band-pass filter | A filter that keeps frequencies between a low cutoff and a high cutoff, removing everything outside that range. |
| High-pass filter | A filter that keeps frequencies above a cutoff, removing slow drifts and DC offset. |
| Low-pass filter | A filter that keeps frequencies below a cutoff, removing high-frequency noise. |
| FIR filter | Finite Impulse Response filter. Uses a feedforward-only design that guarantees perfectly linear phase (no time-warping of the signal) and unconditional stability, at the cost of requiring more coefficients. Used by Brainstorm for band-pass filtering. |
| IIR filter | Infinite Impulse Response filter. Uses feedback to achieve sharp frequency selectivity with fewer coefficients. Can become unstable with extreme settings. Used by Brainstorm for notch and band-stop filtering. |
| Zero-phase filtering | Filtering applied twice — once forward, once backward — so that the net phase distortion is exactly zero. The filtered output is perfectly time-aligned with the input. Essential for preserving the exact timing of neural events. |
| Edge effect (transient) | An unreliable signal segment at the start (and end) of a filtered recording, caused by the filter "warming up" before it reaches a stable state. Must be excluded from subsequent analysis. |
| Band-stop filter | Like a notch filter but with a wider rejected band. Removes a broader frequency range. |
| Sinusoid removal | A time-domain alternative to notch filtering that identifies and subtracts sinusoidal components directly. Best suited to short, epoch-length data segments. |
| Alpha rhythm | A natural brain oscillation at approximately 10 Hz, strongest in occipital channels during relaxed wakefulness. It is physiological — do not filter it out. |
| Power line artifact | Sinusoidal electrical contamination from the AC power grid at 50 Hz (Europe) or 60 Hz (North America) and integer multiples of that frequency (harmonics). |
| timefreq_psd_*.mat | The Brainstorm internal file format for storing PSD and time-frequency results. |
| Kaiser window | A window function used in Brainstorm's FIR band-pass filter design that controls the tradeoff between passband ripple and stopband attenuation. |

---

## Step-by-Step Instructions

### Step 1: Compute the Power Spectrum Density

**What you are doing:** Run the Welch PSD process on all three datasets to measure how
signal power is distributed across frequencies before any filtering is applied.

**Why:** You cannot choose the right filter without first knowing what artifacts are
present and at what frequencies. Running the PSD first — before any filtering — is the
diagnostic step that makes every subsequent filter decision justified rather than guesswork.

**Instructions:**

1. In the Brainstorm database explorer, select all three "link to raw file" dataset nodes
   (or their containing folders). These represent your experimental and noise recordings.
2. Drag them into the **Process1** input panel (left side of the pipeline editor).
3. Click **Run** to open the process list, then navigate to:
   `Frequency > Power spectrum density (Welch)`
4. Set the parameters as follows:
   - **Time window:** `All file` — use the entire recording for the spectrum estimate.
     If you get an out-of-memory error, reduce this to `[0, 100]` seconds.
   - **Window length (estimator):** `4 seconds` — this controls frequency resolution.
     A 4-second window at 600 Hz gives a resolution of approximately 0.15 Hz, which is
     fine enough to see the 60 Hz power line peak clearly.
   - **Overlap:** `50%` — the standard Welch overlap between consecutive windows.
   - **Units:** `Physical: U^2/Hz` — use physical units for most analyses.
   - **Sensor types or names:** `MEG` — apply to all MEG channels.
   - **Output:** `Save individual PSD value` — saves one PSD file per input dataset.
5. Click **Run** to execute.

**What you should see:** One new file appears under each dataset in the database explorer,
named something like `timefreq_psd_*.mat`. The Brainstorm console prints a confirmation
line for each processed file.

> **Common mistake:** Running the PSD only on the subject's experimental data and
> skipping the empty-room noise recording. The noise recording reveals the instrument's
> noise floor — essential for interpreting whether peaks in the subject data come from
> the brain or from the equipment. Always include all recordings, including noise files.
> A second common mistake is using a time window shorter than 1 second; this smears
> narrow peaks like 60 Hz across multiple bins and makes them appear smaller than they
> really are, leading you to underestimate powerline contamination.

> **Verify your work:** Confirm that a new `timefreq_psd` file now appears in the
> database explorer under each of the three input datasets. If any file is missing,
> check the Brainstorm console for error messages.

---

### Step 2: Interpret the PSD and Identify Artifact Frequencies

**What you are doing:** Display the PSD files in the spectrum viewer and visually
identify which frequency peaks are technical artifacts versus genuine brain activity.

**Why:** Not every peak in the spectrum is an artifact. The alpha rhythm (~10 Hz) is
real brain activity and must not be filtered out. Power line harmonics (60, 120, 180 Hz
in North America; 50, 100, 150 Hz in Europe) are technical noise that should be removed.
Learning to distinguish them is a core skill.

**Instructions:**

1. In the database explorer, right-click one of the new PSD files and select
   `Power spectrum` to open the spectrum viewer.
2. Examine the Y axis (power in U²/Hz) and X axis (frequency in Hz).
   - The overall shape should slope downward from left to right — this is the natural
     1/f background of neural signals: lower frequencies carry more power than higher
     frequencies. This slope is normal and expected.
   - Look for **sharp vertical peaks** that stand out above this background slope.
     In a North American recording, you expect peaks at 60, 120, and 180 Hz. These are
     the power line fundamental and its 2nd and 3rd harmonics.
   - A peak near 10 Hz in occipital channels is the alpha rhythm — this is brain activity,
     not an artifact.
3. To see the display in decibels, go to `Display Tab > Measure` and select `dB`. This
   can make smaller peaks easier to see.
4. To switch to a logarithmic X axis (often clearer for high sampling rate data), go to
   `Display Tab > Frequency > Log scale`.
5. To see which channels contribute most to a given peak, right-click the spectrum figure
   and select `2D Sensor cap` — this shows a topographic map of power at the frequency
   where you clicked.
6. Repeat the inspection for the noise recording's PSD. Compare it to the subject PSD.
   Peaks present in both (especially at identical amplitudes) are instrument noise, not
   brain activity.

**What you should see:** Sharp peaks at 60, 120, and 180 Hz (or 50, 100, 150 Hz for
European systems) visible in the subject PSD. A downward-sloping background. A possible
10 Hz peak in occipital channels. The noise recording PSD should show similar powerline
peaks but no alpha peak.

> **Common mistake:** Treating the ~10 Hz alpha rhythm peak as an artifact and planning
> to notch-filter it. Alpha is genuine brain activity. The distinguishing feature of power
> line artifacts is their harmonic structure: they appear at exact integer multiples of the
> fundamental (60, 120, 180 Hz). Alpha appears as a single physiological peak in the
> expected brain frequency range and is absent in the noise recording.
> A second common mistake is inspecting only the spectrum up to 80 Hz. The 2nd harmonic
> at 120 Hz and 3rd at 180 Hz fall squarely in the ripple band used for HFO research.
> Always inspect the full spectrum up to the Nyquist frequency.

> **Verify your work:** You should be able to identify at least the 60 Hz peak (and
> ideally 120 and 180 Hz as well) as clear spectral peaks above the 1/f background.
> Document which frequencies show artifact peaks before proceeding.

---

### Step 3: Apply the Notch Filter to Remove Power Line Harmonics

**What you are doing:** Run the notch filter process on all three datasets to remove the
60 Hz fundamental and its 120 Hz and 180 Hz harmonics.

**Why:** Power line noise is a persistent sinusoidal artifact. Because it is narrowband
(concentrated in a very small frequency range), a notch filter can remove it precisely
without disturbing adjacent frequencies. Leaving it in the data would produce near-perfect
coherence (approaching 1.0) between every pair of channels at those frequencies —
completely overwhelming any genuine brain connectivity signal at those frequencies.

**Instructions:**

1. Place all three datasets back in the **Process1** input panel.
2. Open the process list and navigate to: `Pre-process > Notch filter`
3. Set the parameters as follows:
   - **Frequencies to remove:** `60, 120, 180` — enter all three frequencies separated
     by commas. This is the 60 Hz fundamental and its 2nd and 3rd harmonics.
     If you are working with European data (50 Hz power grid), use `50, 100, 150` instead.
   - **3-dB notch bandwidth:** `2 Hz` — this means the filter will attenuate frequencies
     within 1 Hz of each target. A 2 Hz bandwidth is deliberately narrow to avoid
     disturbing adjacent frequencies. Do not make this narrower (below ~1 Hz) as very
     narrow IIR notch filters can become numerically unstable.
   - **Process entire file at once:** `NO` — processing in blocks uses less memory.
     Note that this setting introduces short edge effects at each block boundary, which
     Brainstorm marks automatically.
   - **Sensor types:** `MEG`
4. Click **Run**.

**What you should see:** Three new dataset files appear in the database explorer, each
tagged with "notch" in the name. A new event category called `transient_notch` is also
added to each filtered recording. These transient events mark the unreliable segments
at the beginning of the recording where the filter's impulse response is still decaying.
They are approximately 500 ms long for this filter configuration.

> **Common mistake:** Applying the notch filter only to the subject's experimental data
> and not to the empty-room noise recording. This is one of the most consequential
> beginner errors in MEG/EEG pipelines. In Tutorial 21 you will compute a noise
> covariance matrix from the noise recording to use in source reconstruction. If the
> subject data is notch-filtered but the noise recording is not, the noise covariance
> matrix will overestimate noise power at 60, 120, and 180 Hz — causing the source
> reconstruction algorithm to apply excessive regularization in those bands and suppress
> any genuine source activity near those frequencies. Always apply the same filters to
> all recordings.

> **Verify your work:** Three new files with "notch" in their names should appear in the
> database explorer — one for each input dataset. Each should also show a `transient_notch`
> event in the event list when viewed in the raw data viewer.

---

### Step 4: Verify the Filter Effect by Re-Running the PSD

**What you are doing:** Re-run the identical PSD process on the newly filtered datasets
and compare the resulting spectra to the pre-filter spectra, focusing on the 60, 120, and
180 Hz regions.

**Why:** Filter failures — particularly if an incorrect frequency was entered or if the
filter parameters caused instability — are invisible in the time-domain raw viewer but
immediately obvious in the PSD. This verification step takes less than a minute and
provides definitive confirmation that the filter worked as intended. Skipping it is a
common but avoidable mistake.

**Instructions:**

1. Place the three notch-filtered dataset files in the **Process1** input panel.
2. Run `Frequency > Power spectrum density (Welch)` with the same parameters as Step 1.
3. Open the new PSD files in the spectrum viewer.
4. Compare the post-filter spectra side by side with the pre-filter spectra:
   - The sharp peaks at 60, 120, and 180 Hz should now be absent or reduced to the
     level of the noise floor.
   - The 1/f background and the alpha peak (~10 Hz) should look essentially identical
     to the pre-filter spectra — the notch should not have changed them.
5. Also inspect the time-domain data in the raw viewer (double-click a filtered dataset
   to open it). Look at a reference channel such as BR2. At the very beginning of the
   recording you will see a brief burst of oscillation — this is the edge effect
   (`transient_notch` event). After that initial segment, 60 Hz oscillations should
   no longer be visible in the time domain.

**What you should see:** The post-filter PSD showing a clean spectrum at 60, 120, and
180 Hz — no peaks visible above the background. The shape of the spectrum elsewhere
should match the pre-filter spectrum.

> **Common mistake:** Accepting a visually clean PSD without inspecting the time-domain
> data for the edge effect. The `transient_notch` event at the start of the recording
> marks approximately 500 ms of unreliable data. In epilepsy analyses, if an interictal
> spike happens to occur in that first 500 ms, it cannot be reliably distinguished from
> filter artifact. Mark these transient events as bad segments before any event-based
> analysis.

> **Verify your work:** Open both the pre-filter and post-filter PSD files in the
> spectrum viewer and visually confirm that the peaks at 60, 120, and 180 Hz are
> absent or indistinguishable from the noise floor in the post-filter spectra. If any
> peak persists, the filter may not have been applied correctly — check that the
> correct files were processed and that the notch frequencies were entered in Hz
> (not in kHz or as text strings with spaces).

---

### Step 5: Remove the Original Unfiltered Dataset Folders

**What you are doing:** Delete the original (pre-filter) dataset folders from the
Brainstorm database to keep the project organized and prevent confusion between filtered
and unfiltered data.

**Why:** If both the unfiltered and filtered datasets remain in the database explorer,
it is easy to accidentally drag the wrong one into a subsequent processing step and
continue the pipeline with contaminated data. Removing the unfiltered versions now
eliminates that risk for all future steps.

**Instructions:**

1. In the Brainstorm database explorer, identify the three original (unfiltered) dataset
   folders — the ones without "notch" in their names.
2. Right-click each one and select **Delete** (or **Remove from database**).
3. Confirm the deletion when prompted.

**Critical distinction:** Brainstorm's database folder holds a `.bst` metadata file and
any processed derivatives computed from the raw data. Deleting it removes those
derivatives from the database. It does NOT delete the original raw acquisition files
(e.g., the `.ds` folders for CTF MEG, `.edf` files, etc.) that remain on your disk.
Your raw data on disk is always preserved. You can always re-import and re-filter from
the original raw files if needed.

**What you should see:** Only the three notch-filtered dataset folders (with "notch" in
their names) remain in the database explorer for this subject. The database explorer
should look cleaner.

> **Common mistake:** Confusing deletion of the Brainstorm database folder with deletion
> of the actual raw data files on disk. Brainstorm never deletes your original raw
> acquisition files when you delete a database folder. However, if you manually navigate
> to the raw file's location on disk and delete the `.ds` folder or `.edf` file, that
> original data is permanently gone and cannot be recovered from Brainstorm. Always
> verify which type of deletion you are performing.

> **Verify your work:** Count the dataset folders in the database explorer. You should
> have exactly three: one notch-filtered dataset for each of the three original input
> recordings. If you see six (three filtered plus three unfiltered), the deletion did
> not complete — try again. If you see fewer than three, check whether a deletion
> removed a filtered file by mistake and re-run Step 3 for the missing recording.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:

- [ ] Three PSD files from the original unfiltered data (stored as `timefreq_psd_*.mat`
      files in the database, one per input dataset)
- [ ] Three PSD files from the notch-filtered data (one per filtered dataset)
- [ ] Three notch-filtered continuous dataset files with "notch" in their names visible
      in the database explorer
- [ ] `transient_notch` event markers added to each of the three filtered datasets
- [ ] Visual confirmation that the 60 Hz, 120 Hz, and 180 Hz peaks are absent in the
      post-filter PSD spectra
- [ ] The original unfiltered dataset folders removed from the database explorer

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter)
and compare step-by-step. The most common global issue is having applied the notch filter
to only the experimental data and not to the noise recording — in that case, go back to
Step 3 and re-run the notch filter on all three datasets.

---

## How This Connects to Epilepsy Research

The filtering decisions you make in this tutorial have direct consequences for two of the
most active areas in epilepsy research. First, the power line harmonics at 120 Hz
(North America) and 150 Hz (Europe) fall precisely in the ripple band (80–250 Hz) used to
detect high-frequency oscillations (HFOs). HFOs — particularly fast ripples (250–500 Hz)
recorded via SEEG depth electrodes — are investigated as potential markers of the seizure
onset zone (SOZ) in drug-resistant epilepsy. An unremoved 120 Hz power line peak can
produce false positive HFO detections in automated detection pipelines; conversely, a
notch filter with an excessively wide bandwidth (e.g., 10 Hz instead of 2 Hz) centered
at 120 Hz would suppress genuine ripples in the 115–125 Hz range, producing false
negatives. The 2 Hz notch bandwidth taught in this tutorial represents a deliberate
compromise between effective artifact removal and minimal impact on adjacent brain signals.
Second, the diagnostic-then-intervene approach — compute the PSD before filtering, verify
the result after filtering — is a prerequisite for any HFO or connectivity analysis that
will be trusted. An improperly cleaned signal can produce results that mimic genuine
pathological oscillations, leading to incorrect conclusions about network extent or the
localization of epileptogenic tissue. Research and education only: HFO analysis is
investigational and must not be used to guide clinical or surgical decisions without
evaluation by a qualified multidisciplinary epilepsy team.

## What Comes Next

Tutorial 11 — **Bad Channels** builds on the cleaned filtered data you created here by
identifying and marking individual electrode channels that are too noisy or malfunctioning
to be included in subsequent analysis. Properly identifying bad channels before any further
processing prevents artifact from contaminated channels from propagating into source
reconstruction and connectivity estimates.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 10 — ArtifactsFilter](https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsFilter)_
