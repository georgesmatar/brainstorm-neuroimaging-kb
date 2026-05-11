---
agent: eeg-seeg-expert
source_tutorial: channelfile
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ChannelFile
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# EEG/SEEG Expert Enrichment: Tutorial 4 — Channel File / MEG-MRI Coregistration

## Signal Processing Context

The channel file is the linchpin between raw sensor recordings and anatomically meaningful
signal analysis. Every downstream operation — filtering, artifact rejection, source estimation,
connectivity analysis — depends on the channel file being accurate, complete, and correctly
typed. Tutorial 4 introduces the channel file concept in the context of a 275-channel CTF MEG
system, but the same structural principles govern EEG, SEEG depth electrodes, and ECoG grids
in Brainstorm.

The core signal processing challenge in this tutorial is the MEG-MRI coregistration problem:
sensor data lives in a physical coordinate frame defined by the helmet and digitizer, while
brain anatomy lives in a coordinate frame defined by the MRI volume. Bridging these two frames
with millimeter accuracy is a prerequisite for any source-level analysis, including epileptic
discharge localization. A 1 cm coregistration error translates directly into a 1 cm spatial
error in the source model before any other source estimation uncertainty is even considered.

---

## Step-by-Step Expert Notes

### Step 1: Presentation of the Experiment

**What is actually happening (signal perspective):**
The tutorial dataset uses a 600 Hz sampling rate, downsampled from the original 2400 Hz
acquisition rate. At 600 Hz, the Nyquist frequency is 300 Hz — sufficient for standard
auditory evoked field analysis (which is dominated by components below 50 Hz) but not
adequate for high-frequency oscillation (HFO) analysis. The original 2400 Hz rate would
support HFO detection up to 1200 Hz (Nyquist), covering ripples (80-250 Hz) and fast
ripples (250-500 Hz) with appropriate anti-aliasing filtering applied before downsampling.

[EXPERT NOTE: The 4-semitone frequency difference between standard (440 Hz) and deviant
(554.4 Hz) tones is chosen because this interval is robustly processed by the auditory cortex
and reliably elicits mismatch negativity (MMN) responses. The random ISI jitter (0.7-1.7 s)
serves a signal processing purpose beyond preventing anticipatory responses: it ensures that
the inter-trial spectral content is non-stationary, which helps in estimating a stable baseline
for time-frequency analyses.]

**Common mistakes:**
Assuming the 600 Hz sampling rate is appropriate for all analysis types. Researchers planning
any time-frequency analysis above 150 Hz on this dataset will be working near the Nyquist
limit and must apply a conservative anti-aliasing low-pass before any spectral estimation.

**Epilepsy connection:**
In epilepsy MEG recordings, the recording duration and sampling rate decisions made at
acquisition directly constrain what analysis is possible. Interictal epileptiform discharge
(IED) detection requires at minimum 256 Hz sampling; MEG-based HFO detection (an active
research area) requires the full high-rate recording. For this tutorial's auditory paradigm,
the downsampled rate is not a limitation — but researchers must never repurpose tutorial
datasets for HFO analysis without returning to the 2400 Hz source data.

**RESEARCH AND EDUCATION ONLY. Not medical advice. Epilepsy surgical planning decisions must
involve qualified medical professionals.**

---

### Step 2: Link Raw Files to Database

**What is actually happening (signal perspective):**
"Review raw file" creates a lightweight database entry: a channel file (.mat) containing
sensor positions and acquisition metadata, plus a symbolic link to the original .ds folder.
No signal samples are copied. This architecture is critically important for large datasets:
a full-night SEEG recording at 2048 Hz with 256 channels occupies approximately 30 GB — 
copying such files into a database would be impractical.

The channel file extracted at this stage contains several fields that go beyond simple sensor
locations. In a CTF system these include: the MegRefCoef matrix (third-order gradient
compensation coefficients using reference sensors), SSP projector matrices (if any have been
precomputed), and the HeadPoints field containing all digitized scalp surface points from
the Polhemus device.

[EXPERT NOTE: The distinction between "Review raw file" and "Import MEG/EEG" is not merely
organizational — it has signal integrity implications. Importing copies data into Brainstorm's
internal format, which may involve format conversion and resampling. Reviewing preserves access
to the exact binary values as written by the acquisition system. For any analysis requiring
sub-sample accuracy (e.g., precise latency of epileptic spikes, phase measurements), staying
in Review mode for as long as possible is preferable.]

**Common mistakes:**
Selecting the wrong file format. Brainstorm supports over 30 EEG/MEG formats, and selecting
an incorrect format typically fails silently or imports only partial metadata. For CTF data,
always point to the .ds folder, not individual files within it.

**SEEG-specific notes:**
For SEEG data, the equivalent "Review raw file" workflow handles formats such as Micromed TRC
(.trc), Nihon Kohden (.eeg/.21e), EDF/EDF+ (.edf), and BrainVision (.vhdr). SEEG files do not
typically contain a head shape file because most SEEG recordings do not include Polhemus
digitization — the electrode positions come from post-implantation CT or MRI co-registration,
a separate workflow. [UNCERTAIN: whether all SEEG format importers in Brainstorm populate the
HeadPoints field or leave it empty by default]

**Epilepsy connection:**
In epilepsy monitoring, raw SEEG files from long-term video-EEG monitoring units are often
extremely large (multiple days of continuous recording). The "Review" workflow is essential
here — the alternative would require importing hundreds of gigabytes into the Brainstorm
database. The channel file becomes even more critical in SEEG: it must correctly encode each
depth electrode's name, contact count, group assignment, and spatial coordinates to enable
bipolar re-referencing and contact-level localization.

---

### Step 3: Automatic Registration — Fiducials

**What is actually happening (signal perspective):**
Three anatomical landmark pairs are used to compute a 6-degree-of-freedom rigid body
transformation (3 rotations + 3 translations). With only three point pairs, the system is
exactly determined — there is a unique rotation and translation that maps the three MEG
fiducials exactly onto the three MRI fiducials. This is the mathematical minimum for 3D
registration. Because the solution is unique with no overdetermination, any error in
identifying either set of fiducials propagates directly into the transformation with no
averaging or smoothing.

[EXPERT NOTE: The typical fiducial identification error in MEG practice has two sources: (1)
the physical placement of the Polhemus stylus on the scalp point that the subject perceives as
the pre-auricular point, which varies ~5-10 mm between operators; (2) the experimenter's
identification of the same landmarks on the 2D MRI slice, which can vary similarly. Combined,
fiducial-only registration routinely produces errors of 5-15 mm, which is why head shape
refinement (Step 4) is not optional in any analysis requiring accurate source localization.]

**Common mistakes:**
Accepting the fiducial-only registration as sufficient for source modeling. The tutorial
correctly treats this as a starting point for subsequent refinement, not a final result.
A second common mistake is marking fiducials at different anatomical conventions across
sessions (e.g., marking LPA/RPA at the center of the tragus vs. the anterior notch). Even
2-3 mm inconsistency across sessions introduces errors in longitudinal source analyses.

**SEEG-specific notes:**
SEEG recordings do not use MEG sensors and therefore do not require MEG-MRI coregistration
in the same sense. However, SEEG electrodes themselves must be coregistered to the subject's
MRI or CT. This is typically done using post-implantation CT with implanted electrodes visible
as hyperdense artifacts, then registering the CT to the pre-implantation MRI. The resulting
electrode coordinates (in MRI space) are then entered manually or semi-automatically into the
Brainstorm channel file's IntraElectrodes field. Fiducial accuracy matters here too — if the
MRI is misregistered to the template space, all source-level interpretations shift accordingly.

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY. Not medical advice.] Precise MEG-MRI coregistration is a
prerequisite for MEG-based interictal spike localization, which is used in some presurgical
evaluation protocols. A coregistration error of 10 mm can displace an estimated source by the
full width of a cortical gyrus, potentially assigning an epileptic source to the wrong anatomical
region. Published MEG epilepsy localization studies typically report coregistration errors as
part of their methods quality metrics [CITATION NEEDED: benchmark studies on MEG coregistration
accuracy in epilepsy surgical series].

---

### Step 4: Automatic Registration — Head Shape Refinement

**What is actually happening (signal perspective):**
The Iterative Closest Point (ICP) algorithm converts the underdetermined fiducial registration
into an overconstrained optimization problem. With approximately 150 digitized head points, the
system has 150 scalar constraints (minimum distances to the surface) instead of the 3 provided
by fiducials. This overdetermination allows the algorithm to average out digitization noise
and find a globally better fit.

The objective function being minimized is the sum of squared distances between each digitized
point and the nearest point on the MRI head surface. The iteration alternates between finding
nearest-surface correspondences for the current transformation estimate and solving the
least-squares rigid body update. Convergence is typically achieved in 10-30 iterations.

[EXPERT NOTE: ICP is sensitive to initialization: if the fiducial-based starting registration
is very poor (e.g., more than 2-3 cm error), ICP may converge to a local minimum rather than
the global optimum. This is why the tutorial emphasizes visually checking the fiducial-based
registration before running ICP — a visually plausible starting point is required for ICP
to succeed. There are robust variants of ICP (trimmed ICP, stochastic sampling) that handle
poor initialization better, but Brainstorm's implementation uses standard ICP.]

**Common mistakes:**
Failing to account for the effect of defaced MRI on head shape fitting. Defacing removes
surface geometry from the face and anterior skull, precisely the region where many Polhemus
head points are recorded (nose, cheeks, forehead). Points recorded on structures absent from
the defaced MRI surface will be treated as outliers or will pull the registration toward
incorrect positions. The solution is to increase the "percentage of head points to ignore"
parameter or to manually remove face-region points before running ICP.

A second pitfall is including head points recorded on hair accessories (headbands, clip
microphones, EEG caps). These points do not lie on the scalp and will bias the ICP fit
systematically. Visual inspection of head point positions before running refinement is
strongly recommended.

**Parameter tradeoffs:**
The "percentage of head points to ignore" parameter (0-100%) implements trimmed ICP. At 0%,
all points contribute equally. Increasing this to 10-20% allows the algorithm to discard the
most outlying points (those with the largest surface distances) at each iteration. For subjects
with defaced MRIs or hair-obscured scalp points, 10-20% trimming often recovers a good
registration that 0% trimming cannot achieve. However, excessive trimming (>50%) removes too
many constraints and can produce unstable fits.

**Epilepsy connection:**
Head shape refinement is particularly important in epilepsy MEG recordings because: (1) patients
with epilepsy may have structural abnormalities (e.g., focal cortical dysplasia, post-surgical
cavities) that are small in extent — millimeter-level coregistration accuracy is needed to
correctly assign sources to or away from these lesions; (2) many epilepsy patients have
interictal recordings spanning multiple sessions, and session-to-session coregistration
consistency is critical for comparing source locations longitudinally.

---

### Step 5: Display Sensors

**What is actually happening (signal perspective):**
The CTF 275 system uses axial gradiometers. An axial gradiometer measures the component of
magnetic field gradient perpendicular to the sensor coil plane — it is most sensitive to
sources directly beneath the coil and less sensitive to distant sources. This makes axial
gradiometers well-suited for capturing local cortical source activity, but their sensitivity
profile differs fundamentally from planar gradiometers (used by Elekta/Neuromag systems) and
magnetometers.

The visual check at this step is not cosmetic. The key diagnostic is the spatial relationship
between the yellow CTF helmet and the grey head surface: the helmet should enclose the head,
with no intersection. Intersection means sensors are being placed inside the head in the
coordinate space used for source modeling, which will produce nonsensical forward model
solutions.

[EXPERT NOTE: The "Color head points by distance" display is a quantitative quality check.
A well-fitted registration shows head points within 2-5 mm of the head surface uniformly
distributed across the scalp. Points farther than 10-15 mm from the surface, or systematic
regional biases (e.g., all frontal points distant, all occipital points close), indicate
residual registration error that will affect the forward model for sources in those regions.]

**Common mistakes:**
Treating the visual display step as a formality and proceeding without actually examining the
sensor-head geometry. The most damaging coregistration errors are systematic (the head is
shifted or rotated globally), and these are immediately visible in the 3D display if examined
carefully.

---

### Step 6: Manual Registration

**What is actually happening (signal perspective):**
Manual registration applies a rigid body transformation to the sensor coordinate system
interactively. Crucially, this adjusts where Brainstorm believes the sensors are relative
to the brain — it does not change the physical recording and cannot retroactively fix actual
head movements during acquisition. It corrects only for errors in the digitized representation
of sensor-head geometry.

[EXPERT NOTE: A common confusion is between "the subject moved their head during acquisition"
and "the coregistration between the helmet and MRI is poor." The former is a data quality
problem (handled by head motion correction or session exclusion); the latter is a calibration
problem (handled by manual or automatic registration). Manual registration addresses only the
calibration problem. If a subject moved significantly during acquisition, the single rigid
registration stored in the channel file is an approximation that becomes progressively less
accurate for later time points in the recording.]

**Common mistakes:**
Using manual registration to compensate for actual within-session head movement. This is
incorrect because a single rigid transformation applies to the entire session equally —
it cannot capture time-varying head positions.

---

### Step 7: Multiple Runs and Head Positions

**What is actually happening (signal perspective):**
Between recording sessions (or sometimes between runs within a session), subjects move their
head. Because the MEG helmet is fixed in space and the subject sits inside it, head movements
change the geometrical relationship between sensors and cortical sources. If run 1 was
recorded with the subject's head 5 mm to the left of run 2's position, combining the two
runs as if they share a common sensor-to-cortex geometry introduces source localization errors
proportional to the displacement.

The head localization coils (three coils placed on the subject's head) are energized at the
start of each run and their positions are recorded in the channel file. The displacement
between runs can therefore be measured precisely as the Euclidean distance between
corresponding coil positions across runs.

[EXPERT NOTE: The three method choices described in the tutorial represent a real clinical
tradeoff. Method 1 (process runs separately, never combine) is the safest choice from a
signal processing standpoint — it avoids any assumption about head position consistency. The
cost is reduced statistical power because each run is analyzed independently. Method 2 (ignore
small movements, use one session's channel file for all) is acceptable when displacement is
well under 1 cm and the analysis does not require sub-centimeter spatial resolution. Method 3
(co-register MEG runs using the Process > Standardize tool) is mathematically the most
principled approach but carries implementation caveats noted in the tutorial: it does not
handle different SSP projectors correctly across runs, which is a non-trivial limitation
because SSP projectors computed from one head position are not valid at a different head
position.]

**Common mistakes:**
Combining runs without checking head displacement, assuming the subject's position was stable.
For protocols involving a break between runs (e.g., the subject left the chair), displacement
of 2-5 cm is possible.

**Epilepsy connection:**
In epilepsy MEG protocols, recordings are often extended (30-90 minutes seeking interictal
discharges) and may involve multiple runs. Head displacement handling becomes especially
important when trying to pool spikes across runs for spike-triggered averaging or source
clustering — spike sources that cluster because of genuine shared anatomy must be distinguished
from apparent clustering caused by consistent head position across runs.

---

### Step 8: Edit Channel File

**What is actually happening (signal perspective):**
The channel file's Type field governs how every downstream operation treats each channel. The
consequences of incorrect type assignment are concrete and sometimes irreversible:

- A channel typed as "EEG" when it is actually "EOG" will be included in common average
  reference computations, biasing the reference by the large corneoretinal potential.
- A channel typed as "EEG" when it is actually "ECG" will contaminate any EEG-level analysis
  with cardiac artifacts at amplitudes orders of magnitude larger than cortical signals.
- A channel typed as "MEG" with edited position data will invalidate the forward model.
- SEEG channels typed without correct group assignments will break bipolar montage
  computations and electrode-level visualizations.

[EXPERT NOTE: In CTF 275 recordings, the 340 channels in the tutorial dataset include 275
MEG (axial gradiometer) channels, 29 reference channels (used for gradient compensation),
and approximately 36 channels of other types (EEG, EOG, ECG, EMG, head localization). The
reference channels are not brain-signal channels — they are located away from the subject's
head to sample ambient environmental magnetic noise. Their positions in the channel file are
real positions in space, but they should not be included in any brain source analysis. Editing
their type to "MEGRef" (if not already set) is important for preventing accidental inclusion.]

**Common mistakes:**
Editing MEG sensor position (Loc) or orientation (Orient) fields. The tutorial explicitly
warns against this. The position and orientation of MEG gradiometers are precision-determined
by the manufacturer's sensor calibration — they are not free parameters that can be adjusted.
Editing them decouples the channel file from the physical reality of the sensor array,
producing a forward model that cannot be physically correct.

**SEEG-specific notes:**
For SEEG data, the channel file's IntraElectrodes field stores the full electrode geometry:
electrode name, contact names, contact positions in MRI space, contact count, diameter, and
inter-contact spacing. The "Group" field in the channel table assigns each contact to its
parent electrode (e.g., contacts A1-A15 all belong to electrode "A"). This grouping is
critical for: (1) bipolar re-referencing (subtracting adjacent contacts within a group);
(2) electrode-level visualization in depth views; (3) defining anatomical labels per contact.
Incorrect group assignments cause bipolar montage computation to pair contacts across
different electrodes, producing nonsensical differential signals.

The SEEG bipolar reference deserves special emphasis. In clinical SEEG practice, bipolar
montage (channel A_i minus A_{i+1}) is the standard display mode because it differentiates
the signal, removes common-mode noise (including cardiac and movement artifacts shared across
contacts), and localizes the signal to the tissue between two adjacent contacts (~3.5 mm
spacing typically). A bipolar channel that shows high-amplitude activity can be attributed to
a small cortical or subcortical volume, making it invaluable for seizure onset zone localization.

[EXPERT NOTE: In Brainstorm, SEEG bipolar montage is applied as a montage transformation,
not a permanent channel file modification. The channel file stores monopolar (referential)
contact positions and names; the bipolar view is a derived display. This is the correct
architecture because the monopolar positions are needed for source modeling (if used), while
the bipolar display is preferred for clinical review and interictal spike marking.]

**Epilepsy connection:**
[RESEARCH AND EDUCATION ONLY. Not medical advice.] Correct channel typing and group
assignment in the channel file is the foundation of any SEEG-based epileptic network
analysis. If electrode groups are wrong, the entire bipolar re-referencing pipeline produces
incorrect results, and any connectivity analysis (coherence, phase synchrony, Granger
causality) computed from those channels inherits the error silently. Quality control of the
channel file before any analysis is not optional in epilepsy SEEG workflows.

---

## Key Signal Processing Concepts Introduced

**Channel file** — The master metadata structure associating each recorded channel with its
physical sensor type, 3D position, orientation, group membership, and acquisition-system-
specific parameters. In Brainstorm's .mat format, it contains: Channel (array of structs
with name, type, loc, orient, weight, comment, coil_type, group), HeadPoints (digitized
scalp points), TransfMeg/TransfEeg (coregistration transformation matrices), SSP projectors,
and MegRefCoef (gradient compensation matrix). Every processing step that touches sensor
geometry, reference computation, or source modeling reads from this file.

**Subject Coordinate System (SCS)** — A Cartesian coordinate frame defined by three fiducial
points: origin at the midpoint of LPA-RPA, X-axis pointing from origin toward Nasion, Z-axis
pointing up (perpendicular to the LPA-RPA-Nasion plane), Y-axis completing the right-hand
frame. This frame is patient-specific and session-specific. All sensor positions in the
channel file are stored in SCS coordinates after coregistration, enabling direct comparison
with MRI-space anatomy.

**Axial gradiometer** — A MEG sensor configuration measuring the magnetic field component
normal to the pickup coil at a single location, with a second (reference) coil displaced
axially to cancel uniform background fields. Sensitivity falls approximately as r^{-3} with
distance from the coil, making axial gradiometers most sensitive to superficial cortical
sources. The CTF 275 system uses 275 such sensors arranged in a whole-head helmet.
Contrast with planar gradiometers (Elekta/Neuromag), which measure field gradients in the
tangential direction and have a different spatial sensitivity profile.

**MegRefCoef** — A matrix of noise compensation coefficients computed from CTF reference
sensors located away from the head. When applied, these coefficients subtract a weighted
combination of reference sensor signals from each MEG channel, reducing environmental noise
by 10-30 dB at low frequencies. The compensation order (0th, 1st, 2nd, 3rd) determines how
many spatial gradient terms of the environmental field are modeled. Third-order compensation
(the tutorial default) provides the best noise reduction but may slightly distort signal
topographies if applied without care. [UNCERTAIN: whether MegRefCoef application is reversible
in Brainstorm's Review workflow or only in Import workflow]

**Iterative Closest Point (ICP)** — An optimization algorithm for rigid registration of two
point clouds. Given a set of digitized head points and an MRI head surface mesh, ICP
alternates between: (1) assigning each digitized point to the nearest surface mesh vertex
(correspondence step); (2) solving the least-squares rigid body transformation that minimizes
the sum of squared correspondence distances (transformation step). Convergence is typically
achieved when the change in mean distance per iteration falls below a threshold (e.g., 0.1 mm).
ICP is guaranteed to converge monotonically but only to a local minimum — good initialization
from fiducials is required.

**Head localization coils** — Three small transmitter coils fixed to the subject's head (typically
at nasion and pre-auricular points) that are energized during MEG recording. Their positions
are continuously tracked by the MEG system using the sensor array itself as a receiver,
providing real-time head position monitoring. In Brainstorm, the coil positions are stored in
the channel file's HeadPoints field (type "HLC") and used to quantify inter-run head
displacement.

**IntraElectrodes** — A Brainstorm channel file field specific to intracranial recordings
(SEEG, ECoG). Each entry in IntraElectrodes describes one implanted electrode device:
name, type (depth/strip/grid), contact count, contact positions in MRI space, and geometry
parameters (diameter, inter-contact spacing). This field enables Brainstorm to render 3D
electrode visualizations, compute bipolar montages, and link individual contacts to MRI-based
anatomical parcellations (cortical atlas labels, white/grey matter classification).

---

## Pitfalls Specific to Epilepsy Datasets

- **SEEG channel group errors propagate silently.** If contacts from electrode "A" are
  accidentally assigned to the group of electrode "B," bipolar montage computation will pair
  cross-electrode contacts. The resulting signals may still appear physiologically plausible
  (no obvious artifact) but are physically meaningless — you are subtracting signals from
  tissue separated by centimeters rather than millimeters. Always verify group assignments
  against the implantation report before any analysis.

- **EOG/ECG channels mistyped as EEG contaminate reference and ICA.** In epilepsy scalp EEG
  recordings, EOG and ECG channels are often present and may be imported with the generic type
  "EEG." If common average reference is applied with these channels included, the large
  ocular and cardiac potentials will be injected into every brain channel. If ICA is run,
  components dominated by genuine epileptic discharges may be rejected because they overlap
  spatially with the cardiac topography.

- **Defaced MRI and head shape fitting.** Many epilepsy research protocols use defaced MRI
  for data sharing. The defacing removes nasal and periorbital surface geometry. If head shape
  fitting is run with 0% trimming against a defaced MRI using standard Polhemus digitization
  (which includes many face points), the ICP algorithm will be pulled toward incorrect
  solutions by face points that have no corresponding surface. Systematically remove face
  points (below nasion) before fitting against a defaced MRI.

- **Multi-day SEEG recordings and electrode stability.** In stereoelectroencephalography,
  electrodes are assumed to be in fixed positions for the duration of the monitoring (days to
  weeks). In practice, electrode micro-movements occur, particularly for subdural strips.
  A single set of electrode positions in the channel file (from post-implantation CT) is
  therefore an approximation of the true positions at any given recording time. For contact-
  level localization precision, this is worth acknowledging as a source of uncertainty.

- **Channel file is shared across a recording session — not per-epoch.** One channel file
  applies to all epochs from a linked raw file. If a channel becomes bad during part of the
  recording (e.g., electrode impedance rises mid-session), the "bad channel" must be handled
  in the preprocessing stage — the channel file itself does not store time-varying sensor
  quality. For SEEG, a contact that shows intermittent shorting (sudden drop to flat line, then
  recovery) is particularly dangerous because it may be marked "good" based on average
  behavior but contaminates individual epochs with artifact.

- **MEG coregistration error and epileptic source localization.** [RESEARCH AND EDUCATION ONLY.
  Not medical advice.] In MEG epilepsy studies, the spatial concordance between MEG source
  estimates and surgical resection zones is a research metric. Published concordance rates
  depend critically on accurate coregistration. A systematic coregistration bias of even 5 mm
  can shift source clusters by a full gyral width, reducing apparent concordance in studies
  where the epileptic zone is defined at gyral resolution [CITATION NEEDED: MEG epilepsy
  coregistration accuracy impact studies].

- **SSP projectors and epileptic discharge topographies.** SSP operators stored in the channel
  file subtract specific topographic patterns from the data. If SSP was computed from a dataset
  containing frequent interictal spikes, the SSP operator may contain a component aligned with
  the spike topography. Applying this SSP will then partially suppress the very signals of
  interest. Always compute SSP from artifact-heavy but spike-free segments in epilepsy data,
  or inspect SSP topographies for epileptiform patterns before applying.

---

## Expert Notes on Brainstorm Implementation

**Channel file architecture.** Brainstorm stores channel files as MATLAB .mat files with a
standardized structure. The Channel field is an array of structs (one per channel), each
containing: Name (string), Type (string), Loc (3xN matrix of coil positions in meters in SCS),
Orient (3xN orientation vectors), Weight (coil weighting for gradiometer computation), Comment,
and Group. The Loc field for MEG gradiometers stores two coil positions (pickup and
compensation coils) — this is why the size is 3x2, not 3x1. EEG channels have a single
position (3x1). SEEG contacts have a single position (3x1) in MRI-space coordinates after
coregistration.

**TransfMeg vs. TransfEeg.** The channel file stores separate transformation matrices for MEG
and EEG sensors (TransfMeg and TransfEeg respectively). For recordings with both MEG and EEG,
the two modalities may have different native coordinate frames and require separate
transformations to reach SCS. After all transformations are applied, both modality positions
are expressed in SCS for use in source modeling. [UNCERTAIN: whether TransfEeg is populated
from digitized EEG positions in the tutorial dataset or left as identity]

**Review mode and channel file updates.** In Brainstorm's Review raw file mode, the channel
file is writable and changes (coregistration refinements, bad channel marks, SSP additions)
are saved back to the .mat file without affecting the raw data. The raw .ds file is read-only
during Review. This design means coregistration operations are non-destructive relative to
the acquired signal — a critical property for any clinical or research workflow requiring
audit trails.

**CTF gradient compensation and source modeling.** The MegRefCoef matrix in the channel file
is a prerequisite for correct CTF data interpretation. If MegRefCoef is present but not
applied (or applied inconsistently between runs), the forward model and inverse solution
will be computed on data with different noise floors across runs, producing inconsistent
source estimates. Brainstorm applies MegRefCoef during data reading when the compensation
is enabled, making it transparent to downstream processing steps.

**SEEG electrode 3D visualization.** When IntraElectrodes is populated, Brainstorm can render
depth electrode trajectories in the 3D MRI viewer, overlaid on the subject's brain surface.
This visualization requires that electrode positions in IntraElectrodes are in the same
coordinate space as the MRI (SCS or MNI). If electrode positions are imported from a system
that uses a different coordinate convention (e.g., RAS vs. LAS), a coordinate flip may be
required. Failure to detect this produces a visually obvious mirror-image electrode placement
in the 3D view.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Epilepsy diagnosis and surgical decisions require evaluation by qualified medical professionals
including epileptologists, neurosurgeons, and neuroimaging specialists. No output from this
enrichment constitutes a clinical recommendation.
