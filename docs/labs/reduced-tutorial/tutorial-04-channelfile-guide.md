# Tutorial 4: Channel File / MEG-MRI Coregistration — Practical Guide

> **Difficulty level:** Beginner
> **Estimated time:** 60–90 minutes
> **Prerequisites:** Tutorial 1 (Create Protocol), Tutorial 2 (Import Anatomy), Tutorial 3 (Display the Anatomy), MRI fiducial points (Nasion, LPA, RPA) already marked in MRI viewer, raw MEG dataset files available on disk
> **Source:** [Brainstorm Tutorial 4 — Channel File](https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile)
> **Medical note:** This guide is for research and education only. Not medical advice. Epilepsy surgical planning and clinical decisions require qualified medical professionals including epileptologists and neurosurgeons.

---

## What You Will Accomplish

By the end of this tutorial you will have linked two raw MEG recording files to your Brainstorm
database, created channel files for each recording session, aligned the MEG sensor positions to
your subject's MRI anatomy using both fiducial landmarks and head-shape fitting, verified the
quality of that alignment visually, and understood how to edit channel properties. Three new
recording folders will exist in your database, each containing a channel file (.mat) and a link
to the original raw data. The sensor positions in those channel files will be expressed in the
same coordinate system as your subject's MRI — making anatomical source analysis possible.

## Why This Matters

Every source-level analysis in MEG depends on knowing exactly where each sensor sits relative
to the brain. Without that information, you can record beautiful signals but you cannot say
which brain region produced them. The channel file is the data structure that stores sensor
positions, sensor types, and the mathematical transformation that maps the physical MEG helmet
into MRI coordinate space. Errors introduced here — a few millimeters of coregistration bias,
a wrong channel type — propagate silently through every downstream step: the head model, the
source estimate, the connectivity analysis. In epilepsy research specifically, a 1 cm
coregistration error can shift an estimated epileptic source by an entire cortical gyrus,
potentially misidentifying which brain region generates the discharge.

## Before You Start

**You need to have completed:**
- [ ] Tutorial 1: Create Protocol — your subject and protocol folders exist in Brainstorm
- [ ] Tutorial 2: Import Anatomy — subject MRI is imported and fiducials (Nasion, LPA, RPA) are marked
- [ ] Tutorial 3: Display the Anatomy — you have verified the MRI displays correctly
- [ ] Raw MEG dataset files on disk: `S01_AEF_20131218_01_600Hz.ds`, `S01_AEF_20131218_02_600Hz.ds`, and `S01_Noise_20131218_02_600Hz.ds` in the `sample_introduction/data` folder

**Key Terms** _(defined here so you do not need to stop and look them up)_:

| Term | Plain-language definition |
|---|---|
| Channel file | A Brainstorm `.mat` file that stores every channel's name, type, 3D position, and the transformation aligning sensor positions to MRI anatomy. Every downstream processing step reads from this file. |
| Subject Coordinate System (SCS) | A 3D coordinate frame defined by three head landmarks (Nasion, LPA, RPA). Brainstorm stores all sensor positions in SCS so they align with the MRI. Not the same as MNI or Talairach space. |
| Fiducial points | Three anatomical landmarks — Nasion (bridge of the nose), Left Pre-Auricular (LPA, the notch in front of the left ear), and Right Pre-Auricular (RPA) — used as shared reference points between the MRI and the physical MEG recording. |
| Head shape refinement | An algorithm (ICP) that improves the initial fiducial-based alignment by fitting approximately 150 digitized scalp points to the MRI head surface, reducing typical registration error from ~1 cm to a few millimeters. |
| Review raw file | A Brainstorm operation that links to an original recording file without copying data. Only the channel file and metadata are created in the database; the signal samples remain in the original file on disk. |
| Import MEG/EEG | A different Brainstorm operation that extracts and copies signal epochs into the database. Not used at this stage. |
| Polhemus FastTrak | An electromagnetic 3D digitizer used to record head shape points and fiducial positions before MEG acquisition. Its output is embedded in the CTF `.ds` dataset folder. |
| CTF 275 system | The MEG acquisition system used for the tutorial dataset: 275 axial gradiometer sensors arranged in a whole-head helmet. |
| Axial gradiometer | A MEG sensor type that measures the magnetic field gradient perpendicular to the sensor coil. Most sensitive to brain sources directly beneath the coil. |
| SSP projector | A signal processing operator stored in the channel file that suppresses specific artifact patterns (e.g., eye blinks, heartbeat) from the data. |
| MegRefCoef | A noise compensation matrix stored in the channel file, used by CTF MEG systems to subtract environmental magnetic noise measured by reference sensors located away from the head. |
| Head localization coils | Small electromagnetic coils placed on the subject's head to track where the head sits inside the MEG helmet at the start (and end) of each recording run. |
| IntraElectrodes | A channel file field that stores the full geometry of intracranial electrode implants (SEEG/ECoG): electrode names, contact names, and 3D contact positions in MRI space. |
| Defaced MRI | An MRI with facial features removed for subject de-identification. Requires special handling during head-shape-based coregistration because the facial surface is absent. |
| CTF gradient compensation | A noise reduction technique (stored in the channel file as MegRefCoef) that uses reference sensors to subtract environmental magnetic noise from MEG recordings. |

---

## Step-by-Step Instructions

### Step 1: Understand the Experiment

**What you are doing:** Reading the experimental design so you know what the recordings contain
before you import them.

**Why:** The structure of the data — how many runs, what events they contain, what the stimulus
timing is — determines every subsequent analysis choice, from how you mark events to how you
epoch the data. Importing files without understanding their contents leads to mistakes that are
difficult to detect later.

**The tutorial dataset:**

The subject listened to a sequence of beeps while MEG was recorded. There are two recording
runs of approximately 6 minutes each, plus one noise-only recording.

- Standard beep: 440 Hz, presented 200 times per run
- Deviant beep: 554.4 Hz (four semitones higher than the standard), presented 40 times per run
- Inter-stimulus interval: 0.7 to 1.7 seconds (randomly varied)
- Sampling rate: 600 Hz (downsampled from 2400 Hz for the tutorial)
- Total channels: 340 (including 275 MEG sensors, reference channels, EEG, EOG, ECG, and stimulus channels)

**Dataset files you need:**

| File | Contents |
|---|---|
| `S01_AEF_20131218_01_600Hz.ds` | MEG run 1 (auditory stimulation) |
| `S01_AEF_20131218_02_600Hz.ds` | MEG run 2 (auditory stimulation) |
| `S01_Noise_20131218_02_600Hz.ds` | Noise recording (no subject, no stimulation) |

**What you should see:** Three `.ds` folders present on disk in the `sample_introduction/data`
directory. Each is a folder (not a single file) — this is the CTF data format.

> **Common mistake:** Looking for individual `.meg4` or `.res4` files inside the `.ds` folder
> and trying to import them directly. The correct import target is the entire `.ds` folder
> itself, not any file inside it. Brainstorm's CTF importer reads the folder as a whole.

> **Verify your work:** Confirm all three `.ds` folders are present and their sizes are
> non-zero before proceeding. A corrupted or incomplete download produces a folder that appears
> to exist but fails at import.

---

### Step 2: Link Raw Files to the Database

**What you are doing:** Connecting the raw CTF `.ds` files to your Brainstorm database without
copying the recorded signal data.

**Why:** MEG files are large (a single 6-minute run at 2400 Hz with 340 channels is several
gigabytes). Copying the data would be wasteful and slow. The "Review raw file" approach creates
only a small channel file (metadata) in the database and reads signal samples directly from the
original file on demand. This preserves the original recording and keeps the database compact.

**Instructions:**

1. In the Brainstorm interface, locate your subject folder in the left panel (Protocol Explorer).
2. Right-click the subject folder and select **Review raw file**.
3. A file browser opens. Navigate to the `sample_introduction/data` folder and select
   `S01_AEF_20131218_01_600Hz.ds`. Click **Open**.
4. In the format selection dialog, choose **MEG/EEG: CTF (*.ds...)** and click **OK**.
   - _Parameter:_ This format selection must match the acquisition system. CTF data is always
     the `.ds` folder format.
5. A dialog will ask: **Refine registration using head points?** Click **Yes**.
   - _Parameter:_ Set **Percentage of head points to ignore** to `0` — this uses all digitized
     head points for the fitting. You can increase this later if you have outlier points.
6. Brainstorm runs the coregistration (fiducial alignment first, then ICP head shape fitting)
   and creates the database entry.
7. Repeat steps 2–6 for `S01_AEF_20131218_02_600Hz.ds` and `S01_Noise_20131218_02_600Hz.ds`.

**What you should see:** Three new folders appear in your subject's database panel, one for each
`.ds` file. Each folder contains:
- A channel file (named `channel_*.mat` or similar)
- A link item pointing to the raw `.ds` file

> **Common mistake:** Clicking **No** when asked about head shape refinement. This skips the
> ICP fitting and leaves your registration with ~1 cm of fiducial-only error. This is one of
> the most consequential mistakes in MEG preprocessing — many users then proceed through the
> entire pipeline with this uncorrected error without realizing it. Always click **Yes**.

> **Verify your work:** In the Protocol Explorer, expand the subject folder and confirm that
> three recording folders now appear, each containing a channel file item and a raw file link.
> If only one or two appear, the import of the others failed — re-run the missed ones.

---

### Step 3: Understand What Happened — Fiducial Registration

**What you are doing:** Understanding the automatic coregistration step that ran when you
clicked "Yes" in Step 2.

**Why:** This alignment is the mathematical foundation of all source analysis. Understanding
what it does — and what can go wrong — lets you assess whether your results are trustworthy.

**What the fiducial alignment does:**

Brainstorm takes three landmark positions recorded in two different coordinate spaces and finds
the rotation and translation that maps one set onto the other:

- **MEG space:** The positions of Nasion, LPA, and RPA as measured by the Polhemus digitizer
  in the MEG lab (embedded in the `.ds` file header).
- **MRI space:** The positions of Nasion, LPA, and RPA as marked on the MRI in Tutorial 2.

Using just these three paired points, Brainstorm computes a rigid body transformation
(rotation plus translation, no scaling or stretching) and stores it in the channel file's
`TransfMeg` field. From this point forward, every sensor position in the channel file is
expressed in the same coordinate system as the MRI.

**Why this step has inherent limitations:**

With only three landmark pairs, there is no averaging — if either set of fiducials was placed
even a few millimeters off, that error goes directly into the transformation. In practice,
fiducial-only registration routinely produces errors of 5–15 mm, primarily because the
Left and Right Pre-Auricular points are soft tissue landmarks that are difficult to identify
precisely on both the physical head and the MRI scan.

This is exactly why Step 2 ran the ICP head shape refinement immediately after the fiducial
alignment.

**What you should see:** After linking each file, Brainstorm displays a 3D figure showing the
subject's head surface (grey) and the MEG helmet (yellow). The sensors should appear in an
approximately correct position over the head. If the helmet appears to be rotated 90 degrees
or placed far from the head, the fiducial marks on the MRI (from Tutorial 2) may need to be
corrected.

> **Common mistake:** Confusing SCS coordinates with MNI coordinates. The sensor positions
> stored in the channel file are in the Subject Coordinate System (SCS), which is specific to
> this subject and this session. SCS is not the same as MNI or Talairach space. Source results
> can be converted to MNI later for group analysis, but the channel file always works in SCS.

> **Verify your work:** The 3D display after linking shows the yellow CTF helmet surrounding
> (not penetrating) the grey head surface. The helmet should look like it is enclosing the
> head, as it does physically in the MEG scanner.

---

### Step 4: Verify and Refine — Head Shape Fitting (ICP)

**What you are doing:** Confirming that the head shape refinement ran correctly and understanding
how to re-run it manually if needed.

**Why:** The ICP (Iterative Closest Point) algorithm uses approximately 150 digitized scalp
points to find a better rigid body alignment than fiducials alone can provide. Each digitized
point is matched to the nearest point on the MRI head surface, and the algorithm iterates
until the total distance is minimized. The result reduces typical registration error from
8–12 mm (fiducial-only) to approximately 2–4 mm.

**How to re-run or check ICP manually:**

1. In the Protocol Explorer, right-click the **channel file** inside any of the recording
   folders.
2. Select **MRI Registration > Check** to open the 3D visualization without changing anything.
3. Select **MRI Registration > Refine using head points** to re-run ICP.
   - _Parameter:_ Set **Percentage of head points to ignore** to `0` for standard datasets.
     If you have a defaced MRI (facial features removed for de-identification), increase this
     to 20–40% to exclude face points that have no corresponding surface on the MRI.

**What you should see:** A distance window appears showing the millimeter distances between the
digitized scalp points and the MRI head surface. You can also press `Ctrl+H` in the 3D
figure (or right-click the figure and select **Channels > Color head points by distance**) to
see a color map: green/blue points are close to the surface (good fit), red/yellow points are
outliers.

**Understanding the output:**

- Green and blue head points distributed uniformly across the scalp: successful registration
- One or two red points in isolated locations: minor outliers, acceptable
- Many red points concentrated in one region (e.g., all frontal points red): possible problem
  that warrants investigation

> **Common mistake:** Running ICP against a defaced MRI without excluding face-region head
> points. The defaced MRI has no facial surface for the face points to match against, so
> those points pull the algorithm toward an incorrect solution. If your MRI is defaced,
> increase the "Percentage of head points to ignore" parameter so face points are excluded
> from the fit.

> **Verify your work:** After ICP, right-click the figure and select **Channels > Color head
> points by distance**. The majority of digitized points should appear green or blue (close
> to the MRI surface). A few isolated outliers in yellow or red are acceptable; widespread
> red regions indicate a registration problem that needs investigation.

---

### Step 5: Display and Visually Verify Sensor Positions

**What you are doing:** Inspecting the 3D relationship between MEG sensors and the subject's
head anatomy to confirm that coregistration is acceptable.

**Why:** This is the primary quality control gate for coregistration. A failed registration
that is not caught here will contaminate every downstream analysis. The visual check is not
decorative — it exploits a physical constraint: MEG sensors live in a rigid helmet outside
the subject's head. If the sensor positions and head surface are correctly aligned, the yellow
helmet surface must enclose the grey head surface with no overlap.

**Instructions:**

1. Right-click the **channel file** in the Protocol Explorer.
2. Select **Display > CTF Helmet** to view the full sensor array.
3. Rotate the 3D figure and examine the relationship between the yellow helmet and the grey
   head surface.
4. Optionally, right-click the same channel file and select **Display > MEG** to view
   individual sensor positions and orientations (white dots).

**What you should see:**
- The grey head surface sits entirely inside the yellow CTF helmet.
- There is a visible air gap between the scalp surface and the helmet at all locations.
- The MEG sensors (white dots) are distributed over the head in a pattern that matches the
  expected helmet coverage — denser over the temporal regions, present at the vertex.
- No part of the grey head surface pokes through or intersects the yellow helmet surface.

**What a failed registration looks like:**
- The grey head surface visibly intersects or sticks out through the yellow helmet in any region.
- The sensors appear rotated (e.g., the temporal sensors are over the occipital area).
- The head appears positioned far to one side inside the helmet.

If you see any of these failure signs, return to the MRI viewer from Tutorial 2, verify the
fiducial positions are correctly placed, and re-link the raw file.

> **Common mistake:** Rotating the 3D view only from one angle and declaring the registration
> acceptable. Coregistration failures are often only visible from certain viewing angles,
> particularly in the inferior temporal region where LPA/RPA fiducial errors concentrate.
> Always examine the sensor-head geometry from multiple angles — anterior, lateral, superior,
> and posterior.

> **Verify your work:** In the 3D display, confirm from at least four viewing angles (front,
> left side, right side, top) that the grey head surface is completely enclosed within the
> yellow helmet with a visible gap everywhere. This is the minimum visual confirmation of a
> plausible coregistration.

---

### Step 6: Manual Registration (When Automatic Fails)

**What you are doing:** Learning when and how to manually adjust sensor-head alignment if
automatic registration has failed.

**Why:** Some datasets have unreliable digitization — perhaps the Polhemus device malfunctioned,
or only a few points were recorded — and automatic alignment produces a result that is visually
wrong. Manual registration lets you correct the helmet position by applying incremental
rotations and translations through a graphical interface.

**Instructions:**

1. Right-click the **channel file** and select **MRI Registration > Edit**.
2. The manual registration panel opens alongside the 3D view.
3. Use the rotation and translation controls to move the MEG sensor array until the helmet
   correctly encloses the head surface.
4. Click **OK** or **Save** to apply the adjustment.

**Important limitations to understand:**

Manual registration corrects the calibration relationship between the digitized sensor
positions and the MRI. It does not — and cannot — correct for actual physical movement of the
subject's head during the recording. If the subject moved significantly while inside the
scanner, that movement is in the signal itself and cannot be addressed by adjusting the
channel file.

**When to use manual registration:**
- The Polhemus digitization failed or produced very few points
- ICP clearly converged to a wrong solution despite a good fiducial start
- You have strong prior knowledge of the correct head position inside the helmet

**When NOT to use manual registration:**
- As a substitute for correctly marking fiducials on the MRI in Tutorial 2. If fiducials are
  wrong, fix them at the source.
- To compensate for within-session head movement (which is a signal quality problem,
  not a calibration problem).

> **Common mistake:** Using manual registration to make the registration look plausible when
> the underlying problem is incorrectly placed MRI fiducials. The correct solution is to go
> back to Tutorial 2, re-mark the fiducials accurately, and re-import the raw file. Manual
> adjustment on top of wrong fiducials produces a visually acceptable but anatomically
> incorrect result.

> **Verify your work:** After any manual adjustment, the 3D display should pass the same
> visual check as Step 5: yellow helmet fully enclosing the grey head surface. Additionally,
> re-run the head points color display (`Ctrl+H`) to confirm that the digitized points are
> close to the MRI surface after the adjustment.

---

### Step 7: Handle Multiple Runs with Different Head Positions

**What you are doing:** Assessing whether the subject's head position was consistent between
the two MEG recording runs, and deciding how to handle any displacement.

**Why:** The subject sits inside the MEG helmet, which is fixed in space. Between runs (for
example, if the subject took a break and repositioned), the head may shift by several
centimeters. Because each run has its own channel file recording the head localization coil
positions, you can measure exactly how much the head moved. This displacement matters for
source analysis: if the head shifted between runs, the sensor-to-brain geometry is different
in each run, and combining the runs as if they share a common channel file introduces source
localization error.

**Instructions:**

1. In the Protocol Explorer, hold `Ctrl` and click both run channel files (Run 1 and Run 2)
   to select them simultaneously.
2. Right-click the selection and choose **Display > MEG**.
3. Both sensor arrays are displayed simultaneously in the 3D view. If they perfectly overlap,
   head position was consistent. If one sensor array appears shifted relative to the other,
   there was inter-run head movement.

**The three strategies for handling inter-run displacement:**

| Strategy | When to use | Trade-off |
|---|---|---|
| **Method 1: Analyze runs separately** | Displacement > 1 cm, or different artifact profiles per run | Safest; full statistical power is available within each run but not combined |
| **Method 2: Ignore small movements** | Displacement clearly < 1 cm | Simpler; apply one run's channel file to both runs; minor error introduced |
| **Method 3: Co-register MEG runs** (Process > Standardize > Co-register MEG runs) | Displacement < 2 cm | Most principled mathematically, but carries a known limitation: does not correctly handle different SSP projectors across runs |

**For the tutorial dataset:** The two auditory runs typically show small head displacement.
Method 2 (using Run 1's channel file for both runs) is acceptable as a starting point for
learning.

> **Common mistake:** Combining runs without checking displacement at all, assuming the subject
> stayed still. For protocols that include a break between runs (which is common for patient
> comfort), displacements of 2–5 cm are possible. Always display both channel files together
> before deciding on a strategy.

> **Verify your work:** After displaying both channel files simultaneously, the two sensor
> arrays should visually overlap closely. If you can see two clearly separated helmet
> outlines, displacement is large and Method 1 (separate analysis) is the appropriate choice.

---

### Step 8: Edit the Channel File

**What you are doing:** Reviewing and correcting the channel properties (type, name, group)
in a tabular editor.

**Why:** Every downstream operation treats each channel according to its type. A channel
typed incorrectly is processed incorrectly — silently, with no error message. For example,
an EOG (eye movement) channel that is classified as EEG will be included in common average
reference computations, injecting large eye-movement artifacts into every brain channel.
An ECG (heartbeat) channel mistyped as EEG will contaminate any EEG analysis with
cardiac signals orders of magnitude larger than brain signals.

**Instructions:**

1. Right-click the **channel file** and select **Edit channel file**.
2. A table opens with one row per channel, showing columns for Name, Type, Group, and
   other properties.
3. Review the Type column for all channels. The tutorial dataset should show:
   - **MEG**: the 275 axial gradiometer channels (brain signal channels)
   - **MEGRef**: reference channels located away from the head (used for noise compensation)
   - **EEG**: scalp EEG channels (if present)
   - **EOG**: eye movement channels
   - **ECG**: heartbeat channel
   - **Stim**: stimulus trigger channels
4. If any channel has an incorrect type, click the Type cell and select the correct type from
   the dropdown menu.
5. To delete a channel from the analysis (without deleting the data), set its type to
   **Delete**.
6. Click **Save** when done.

**What you should NOT edit:**

- The **Loc** (position) and **Orient** (orientation) columns for MEG sensor channels. These
  values encode the precise physical position and orientation of each sensor coil, determined
  by the manufacturer's calibration. Editing them decouples the channel file from physical
  reality and will corrupt the forward model.

**Channel types and their effects:**

| Type | How Brainstorm treats it |
|---|---|
| MEG | Brain signal; included in source modeling and MEG-specific preprocessing |
| MEGRef | Reference sensor; used in gradient compensation, excluded from source analysis |
| EEG | Brain signal; included in EEG preprocessing and source modeling |
| EOG | Artifact monitor; used for artifact detection, excluded from brain analysis |
| ECG | Artifact monitor; used for heartbeat artifact rejection |
| Stim | Event trigger channel; used for marking events, not a brain signal |
| Other | Excluded from most processing |

**What you should see:** After saving, the channel table reflects your corrections. You can
view the raw channel file content by right-clicking it and selecting **File > View file
contents**, which shows the underlying MATLAB structure.

> **Common mistake:** Editing the Loc or Orient columns for MEG channels. This is explicitly
> warned against in the tutorial and will invalidate the head model. If you accidentally edit
> these values, re-link the raw file from scratch to restore the original calibrated positions.

> **Verify your work:** Right-click the channel file and select **File > View file contents**.
> Confirm the Channel array contains the correct number of entries and that the types you
> corrected now show the right values. For the tutorial dataset: 275 MEG channels, the correct
> number of MEGRef channels, and no EOG or ECG channels typed as EEG.

---

## Checkpoint: You Have Completed This Tutorial

After all steps you should have produced:

- [ ] Three recording folders in your Brainstorm database, one for each `.ds` file
- [ ] A channel file inside each recording folder, containing sensor positions in SCS coordinates
- [ ] A link to the raw `.ds` file inside each recording folder (no data was copied)
- [ ] Visual confirmation that the MEG helmet (yellow) encloses the head surface (grey) in the 3D display
- [ ] Head localization points colored by distance showing predominantly green/blue (close fit to MRI surface)
- [ ] Channel types verified or corrected in the Edit Channel File interface

**If something is missing:** Check the [Brainstorm tutorial page](https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile) and compare
step-by-step. The most common global issue is skipping the head shape refinement (ICP) at import time — if you clicked "No" when asked about refinement, right-click the channel file, select **MRI Registration > Refine using head points**, and run it now with 0% points to ignore.

---

## How This Connects to Epilepsy Research

In MEG-based epilepsy research, this tutorial represents the step where an epileptic discharge
goes from being a waveform in a sensor channel to being a candidate brain source with an
anatomical address. The coregistration accuracy achieved here — through the combination of
fiducial alignment and head shape ICP fitting — sets the spatial resolution ceiling for all
subsequent source localization. Published MEG epilepsy research uses interictal spike
source imaging to identify the irritative zone in approximately 70–90% of cases with a visible
MRI lesion, and in a lower but meaningful proportion of MRI-negative cases. This spatial
precision depends entirely on the channel file being correct. For SEEG research, the same
tutorial directly governs the IntraElectrodes field of the channel file: every depth electrode
shaft and every contact must be correctly named, typed, and grouped. Incorrect group
assignments cause bipolar re-referencing to pair contacts from different electrode shafts,
producing signals that are physically meaningless but may look physiologically plausible —
making this a silent but consequential error. The channel file is not a bureaucratic formality;
it is the spatial index of the entire epileptic network analysis.

**RESEARCH AND EDUCATION ONLY. Not medical advice. All clinical decisions about epilepsy
surgery require evaluation by qualified epileptologists, neurosurgeons, and neuroimaging
specialists.**

## What Comes Next

Tutorial 5 — **Review Raw** builds on the three linked recording folders and channel files
you created here by walking through the raw MEG data visually: navigating the continuous
signal, reviewing channel traces, and understanding the data quality before any preprocessing
begins.

---

_Research and education only. Not medical advice. Source: [Brainstorm Tutorial 4 — Channel File](https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile)_
