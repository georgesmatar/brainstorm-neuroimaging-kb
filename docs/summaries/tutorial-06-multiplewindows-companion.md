# Technical Companion: Tutorial 6 — Multiple Windows

> **Type:** Deep reference — not a procedural guide
> **Prerequisite knowledge:** Basic desktop operating system familiarity; Tutorial 1 (Create Protocol); Tutorial 4 (Channel File); Tutorial 5 (Review Continuous Recordings); introductory understanding of EEG/MEG signal types
> **Source:** [Brainstorm Tutorial 6 — Multiple Windows](https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows)
> **Medical disclaimer:** Research and education only. Not medical advice. All references to epilepsy, seizure onset zones, or surgical planning are in a research and educational context only.

---

## Overview

Tutorial 6 introduces the workspace-organization layer of Brainstorm: how the application manages multiple simultaneously open figure windows, how those windows are automatically positioned on the desktop, and how the researcher can standardize multi-panel display configurations for reproducible data review. Although this tutorial contains no signal processing algorithms or mathematical transformations, its subject matter has deep and underappreciated consequences for how electrophysiological signals are perceived, compared, and potentially misinterpreted. The selection of layout mode, the assignment of distinct montages to multiple windows from the same raw file, the enforcement of a shared amplitude axis, and the mitigation of graphics-rendering artifacts are all decisions with direct downstream effects on epilepsy research workflows — from ictal onset localization in stereoelectroencephalography (SEEG) to quantitative connectivity analyses. This companion document situates those ergonomic choices within the broader scientific and neurophysiological framework, and extends them to multi-modal applications involving MRI, tractography, and connectivity matrix visualization.

---

## Mathematical Foundations

### Display Layout Allocation Algorithms

**The problem:** When multiple figure windows are open simultaneously, the operating system and the MATLAB figure management layer must assign each window a position and size in the available screen area. Brainstorm implements several competing allocation policies. Understanding the implicit geometry model helps researchers choose layouts that match their analytical task.

**Mathematical formulation — Tiled layout:**

Let the available desktop area (excluding the Brainstorm control panel) be a rectangle of dimensions W × H pixels. For n open figures, Tiled layout partitions this area into n approximately equal sub-rectangles. A square arrangement minimizes maximum aspect-ratio distortion:

```
columns = ceil(sqrt(n))
rows    = ceil(n / columns)
w_i     = floor(W / columns)    for each column i
h_j     = floor(H / rows)       for each row j
```

| Variable | Definition | Units/Range |
|---|---|---|
| W | Available desktop width after Brainstorm panel | pixels |
| H | Available desktop height | pixels |
| n | Number of open figures | integer ≥ 1 |
| w_i | Width allocated to figure in column i | pixels |
| h_j | Height allocated to figure in row j | pixels |

**Interpretation:** Each figure receives equal screen real estate regardless of information density. This is appropriate when all figures are of equal analytical importance (e.g., comparing two connectivity matrices of equal type at different frequency bands). It is suboptimal when one figure — such as a 3D cortical surface rendering or a 200-channel SEEG trace — requires substantially more pixel resolution than adjacent auxiliary views.

**Mathematical formulation — Weighted layout:**

Weighted layout assigns screen area proportionally to an internal complexity score c_i for each figure i. The exact Brainstorm algorithm for computing c_i is not publicly specified in the source documentation [UNCERTAIN: whether this is based on channel count, figure type code, or a proprietary weighting scheme]. The principle can be expressed as:

```
a_i = A_total × (c_i / sum_j(c_j))
```

| Variable | Definition | Units/Range |
|---|---|---|
| a_i | Screen area allocated to figure i | pixels² |
| A_total | Total available desktop area | pixels² |
| c_i | Complexity score of figure i | relative units |

**Interpretation:** Figures containing more information — measured by whatever heuristic Brainstorm uses for c_i, likely number of displayed channels — receive proportionally more screen space. In practice, a 275-channel MEG time-series window will receive a larger allocation than a 2-channel EOG window. For combined MRI-signal workflows, the 3D cortical surface viewer typically receives the largest share.

**Derivation sketch:** Both tiling and weighted allocation are bin-packing variants. Optimal bin packing is NP-hard in the general case; Brainstorm uses computationally cheap heuristics (greedy row/column subdivision) rather than optimal solvers. This is why automatic placement sometimes produces non-ideal arrangements on very wide or very tall monitors.

---

### Uniform Amplitude Scale — Shared Y-Axis Constraint

**The problem:** When two or more time-series figures display the same type of signal (e.g., all figures show EEG in µV), each figure independently auto-scales its y-axis to fit the dynamic range of the signal it contains. This maximizes per-window visual detail but makes amplitude comparison across figures meaningless because a 50 µV spike and a 200 µV spike may subtend identical height on screen if their respective auto-scale ranges differ by a factor of four.

**Mathematical formulation:**

Let each figure k display signals with amplitude range [L_k, U_k]. Under auto-scaling, the y-axis of figure k maps:

```
y_screen(v) = y_min + (v - L_k) / (U_k - L_k) × (y_max - y_min)
```

Under uniform amplitude scale, all figures sharing the same physical units adopt a common range [L_global, U_global]:

```
L_global = min_k(L_k)
U_global = max_k(U_k)

y_screen(v) = y_min + (v - L_global) / (U_global - L_global) × (y_max - y_min)
```

| Variable | Definition | Units/Range |
|---|---|---|
| v | Signal amplitude value | µV, fT, or other physical unit |
| L_k, U_k | Per-figure auto-scale lower and upper bounds | same units as v |
| L_global, U_global | Global bounds across all same-unit figures | same units as v |
| y_min, y_max | Screen pixel range for the y-axis | pixels |

**Interpretation:** Uniform scaling is a display-only transformation. The underlying data matrix is unchanged. Its value is enabling valid amplitude comparison between windows — for instance, assessing whether an ictal discharge in electrode shaft LA is larger or smaller than the simultaneously spreading discharge in shaft RA. Its cost is that in sessions where one window contains high-amplitude ictal activity and another contains low-amplitude interictal background, the global scale will be dominated by the ictal window, compressing the interictal traces to near-zero screen height and masking subtle interictal features.

**Typical amplitude ranges by recording modality** (approximate; [APPROX], [CITATION NEEDED: normative SEEG amplitude ranges]):

| Modality | Background amplitude | Interictal spike | Ictal onset |
|---|---|---|---|
| Scalp EEG | 20–100 µV | 100–300 µV | up to 500–1000 µV |
| SEEG depth contact | 50–200 µV | 200–1000 µV | up to 2–5 mV |
| MEG gradiometer | 100–500 fT | 50–200 fT (evoked) | variable |

Cross-modality application of uniform amplitude scale (e.g., mixing EEG µV figures with MEG fT figures) is physically meaningless and must be avoided.

---

### Reference Effect on Apparent Coherence — Mathematical Basis

**The problem:** Multi-window display of the same file with different montages (referential versus bipolar) is a qualitative sanity check for a well-characterized mathematical problem: shared reference electrode contamination of connectivity estimates.

**Mathematical formulation:**

If two SEEG contacts x and y are recorded referentially against reference R, the observed signals are:

```
x_obs(t) = x_true(t) + r(t)
y_obs(t) = y_true(t) + r(t)
```

The cross-spectral density between observed signals is:

```
S_xy_obs(f) = S_{x_true, y_true}(f) + S_{r,r}(f) + S_{x_true, r}(f) + S_{r, y_true}(f)
```

The squared coherence estimate is then:

```
C_xy(f) = |S_xy_obs(f)|² / (S_xx_obs(f) · S_yy_obs(f))
```

| Variable | Definition | Units/Range |
|---|---|---|
| x_true(t), y_true(t) | True neural signals at contacts x, y | µV |
| r(t) | Common reference electrode signal | µV |
| S_{r,r}(f) | Power spectral density of reference at frequency f | µV²/Hz |
| C_xy(f) | Squared magnitude coherence between x and y | [0, 1] |

**Interpretation:** When r(t) carries power at frequency f (e.g., when the reference contact is near an active epileptiform discharge), S_{r,r}(f) inflates C_xy(f) regardless of whether x_true and y_true are genuinely coupled. Opening a second window with a bipolar montage (x_bipolar = contact_N − contact_{N+1}) eliminates r(t) by subtraction and reveals the true local coupling. Channels that appear coherent in the referential view but not in the bipolar view are flagging reference contamination rather than genuine functional coupling.

The imaginary part of coherence, Im(C_xy(f)), partially mitigates this because a zero-lag shared reference contributes only to the real part of the cross-spectrum. However, imaginary coherence is not available by default at the Tutorial 6 stage of the Brainstorm pipeline; the multi-window bipolar view provides a practical first-pass screen.

---

## Signal Processing and Neuroimaging Concepts

### Display Montage

**What it is:** A montage is a re-referencing and channel-grouping scheme applied at the display layer without modifying the stored data. The stored raw recording retains its original reference; the montage transforms how channels are combined before display. In EEG, common montages include the longitudinal bipolar ("double banana"), transverse bipolar, common average reference, and linked mastoids. In SEEG, the standard clinical research display montage is bipolar: contact N minus contact N+1 along the same electrode shaft.

**Why Brainstorm does it this way:** Montages are applied per-figure in Brainstorm's multi-window model, meaning two windows can show the same raw recording file simultaneously under two different montage transformations. This is architecturally important: it means the transformation is implemented in the rendering pipeline (read from disk → apply montage transform → display), not in the stored data, preserving data integrity while enabling flexible visualization.

**Key parameters and their effect:**

| Montage type | Signal property | Effect on seizure detection |
|---|---|---|
| Referential | Absolute voltage at each contact vs. reference | Sensitive to reference contamination; inflates apparent coherence |
| Bipolar | Voltage difference between adjacent contacts | Localizes signal to tissue between contacts; cancels far-field sources and reference artifacts |
| Common average reference | Each channel minus the mean of all channels | Redistributes signal power; average contaminated by high-amplitude events (spikes, ictal onset) |

**The bipolar montage as a spatial high-pass filter:** The bipolar derivation x_bipolar(t) = contact_N(t) − contact_{N+1}(t) can be interpreted as a first-order finite difference approximation to the spatial derivative of the voltage field along the electrode shaft. This acts as a spatial high-pass filter: signals arising from tissue directly between the two contacts (short spatial scale) survive the subtraction with high amplitude, while far-field signals (large spatial scale, approximately uniform across adjacent contacts) cancel. This is why displaying the bipolar montage alongside the referential montage in a second window is diagnostically informative: a discharge that survives bipolar subtraction is local; one that cancels is distant.

**Edge cases:** If two adjacent contacts straddle a sharp boundary (e.g., the gray-white matter interface or a lesion margin), the bipolar derivation may localize to an anatomical interface rather than a pathological source. Knowledge of each contact's position relative to anatomy is therefore mandatory for correct interpretation of the bipolar montage.

---

### Time Synchronization Across Figures

**What it is:** When multiple Brainstorm figures display the same raw file, the time-cursor position is linked across all figures. Scrolling one window moves the displayed time window in all other windows for the same file simultaneously.

**Why it matters:** Time synchronization is what converts multiple independent scrolling windows into a true multi-panel synchronized display, equivalent to clinical EMU software. For seizure onset localization in SEEG, the reviewer must see the exact time of discharge onset in each electrode group window simultaneously to determine which region leads. Without synchronization, comparing onset timing across windows would require manual cursor positioning in each window, making sub-second propagation timing assessment impractical.

**Implementation note:** Time synchronization in Brainstorm appears to be scoped to figures sharing the same raw file object [UNCERTAIN: whether synchronization extends across figures from different raw files in the same protocol, or only within the same file]. For workflows requiring comparison of two separate recording files (e.g., pre-ictal versus ictal segments saved as separate files), synchronization may not be automatic.

**Edge cases:** When a 2D sensor cap or 3D surface figure is open alongside a time-series figure for the same file, the sensor cap updates its topographic display to the current time cursor position, providing real-time spatial context as the reviewer scrolls through the recording.

---

### OpenGL Rendering Pipeline

**What it is:** OpenGL (Open Graphics Library) is a cross-platform API for hardware-accelerated 2D and 3D graphics rendering. MATLAB, and by extension Brainstorm, uses OpenGL to draw figure content. Hardware OpenGL delegates rendering computations to the GPU and its driver stack. Software OpenGL performs the same computations on the CPU, trading performance for independence from GPU driver bugs.

**Why rendering correctness matters scientifically:** The rendered figure is the only interface between the numerical data matrix and the researcher's perception. An OpenGL rendering artifact that produces a spurious transient, clips a waveform, or misrepresents a color value in a connectivity heatmap interpose an error between the data and the observer. Unlike a signal processing bug — which can be traced by inspecting intermediate computations — a rendering artifact exists only in the visual output and leaves no trace in the data files.

**Failure modes by figure type:**

| Figure type | Rendering artifact | Could be mistaken for |
|---|---|---|
| Time-series (EEG/SEEG) | Clipped trace, spurious sharp transient | Dead channel, electrode pop, epileptiform spike |
| 3D cortical surface | Missing triangles, reversed normals | FreeSurfer reconstruction failure, topology error |
| MRI slice viewer | Incorrect texture interpolation, streaking | MRI acquisition artifact (motion, susceptibility) |
| Connectivity heatmap | Wrong color in matrix cell, gradient banding | Genuine connectivity asymmetry, missing coupling |
| CT volume | Incorrect Hounsfield unit mapping | Electrode contact mislocalization |

**Recommended diagnostic workflow when a rendering abnormality is suspected:**
1. Check whether the anomaly persists when the same data is displayed in a second figure window or on a different figure type (e.g., looking at the same channel in a column display instead of butterfly mode).
2. Disable hardware OpenGL via File > Edit preferences > Software (OpenGL disabled) and re-examine the figure.
3. If the anomaly disappears in software mode, it is a rendering artifact. If it persists, it is in the data.
4. For MRI/surface figures, verify using an independent viewer (FreeSurfer freeview, 3D Slicer) before concluding that a reconstruction has failed.

**Key parameters:**

| Parameter | Default | Effect of change |
|---|---|---|
| Hardware OpenGL | On | Uses GPU; fast rendering; susceptible to driver bugs |
| Software OpenGL | Off | Uses CPU; bug-free rendering; slower on complex 3D figures |
| Disabled OpenGL | Off | Fallback; may affect all MATLAB figure rendering, not just Brainstorm |

---

### User Setups as Standardization Instruments

**What it is:** A User Setup is a saved named configuration of which figure types are open, which channel groups or montages are assigned to each figure, and how the figures are arranged on the desktop. It is stored in Brainstorm preferences and applied to whatever file is currently selected.

**What it stores and does not store:** The setup stores figure types, positions, and sizes. Whether it stores filter settings, montage assignments, and display amplitude ranges is not explicitly documented in the tutorial source [UNCERTAIN]. This distinction determines the degree of standardization a saved setup provides.

**Scientific function:** In multi-patient or multi-session epilepsy research studies, applying the same named User Setup to every recording provides a controlled perceptual environment for data review. Systematic differences in display configuration across sessions are a potential confounder in any study that relies on visual annotation (interictal spike counting, SOZ identification, HFO marking) because reviewers are influenced by what they can see and how easily they can see it.

**Limitation:** Applying a User Setup switches the window layout mode to None, disabling automatic arrangement. Any subsequent figure opened after setup application will appear at a default position unrelated to the saved layout, potentially obscuring panels in the setup.

---

## Brainstorm Implementation Details

**Data architecture for multiple windows:** When the researcher opens a second time-series figure for the same raw file via right-click, Brainstorm creates a new MATLAB figure object pointing to the same underlying data buffer in memory. The raw data is not duplicated in RAM. Each figure maintains its own display state struct (channel selection, montage string, amplitude scale value, time window center, filter settings). The figures communicate through a shared time-cursor state for the same file.

**Internal data structures:** Brainstorm raw file "links" are stored in the protocol database as `.mat` descriptor files referencing the original acquisition file (e.g., a CTF `.ds` directory). Figure window objects are ephemeral — they are not saved to disk by default and exist only in the running MATLAB session. User Setups, by contrast, are persisted to the Brainstorm preferences file (typically stored in `~/.brainstorm/` or a platform-equivalent path).

**Right-click versus double-click — implementation logic:** Double-clicking a database item in Brainstorm applies the "default action" which, when a figure already exists for that item, is to bring the existing figure to the foreground (raise it). Right-clicking exposes the context menu, which includes "Display time series" as an explicit action that always creates a new figure regardless of whether one is already open. This is consistent throughout the Brainstorm UI: double-click = default action on the item; right-click = explicit action selection.

**CTF dataset specifics:** The tutorial uses a CTF `.ds` MEG dataset. CTF systems typically acquire 275 MEG channels (axial gradiometers) plus reference channels. The Brainstorm channel file for CTF data classifies channels by type (MEG, MEG REF, EOG, ECG, etc.), which is why the right-click menu offers type-specific display options ("MEG > Display time series", "EOG > Display time series"). Selecting a type-specific option creates a figure showing only channels of that type, which is the mechanism for creating separate sensor-type windows — the same multi-window organization technique generalizes from MEG type filtering to montage filtering in EEG/SEEG contexts.

**Pipeline scripting implications:** In Brainstorm scripting (Tutorial 28), figure window management functions are called programmatically. Scripts that create multiple figures must specify position and size explicitly or accept the default layout. User Setups cannot be applied programmatically by name in batch scripts without custom code referencing the preferences file structure. Researchers building automated review pipelines should note this and implement their own figure arrangement logic in batch scripts rather than relying on saved User Setups.

---

## Limitations and Assumptions

| Assumption | What it means | When it breaks |
|---|---|---|
| Single file per synchronized view group | Time cursor synchronization applies to figures for the same raw file | Comparing two separate raw files (e.g., pre-ictal vs. ictal from different file segments) loses synchronization |
| Uniform scale applies only to same-unit figures | Figures with different physical units are not subject to uniform scaling | Researcher must manually verify units match before interpreting amplitude comparison |
| User setups encode figure layout, not full display state | Saved setup may not restore montage, filter, or amplitude range settings | Cross-session standardization is incomplete if montage/filter settings must also match |
| Rendering faithfully represents data | Data matrix is accurately rendered to screen by OpenGL | GPU driver bugs produce rendering artifacts that misrepresent signal morphology |
| Automatic layout uses available desktop space | Layout algorithms assume the Brainstorm panel is not maximized | Maximizing Brainstorm disrupts figure placement entirely |
| Weighted layout allocates by information complexity | More-complex figures receive more screen space | Weighting algorithm is undocumented; may not behave as expected for all figure type combinations |
| Single MATLAB figure object per raw file | Two "views" of the same file reference the same data buffer | Memory consumption scales with open figure count for files whose data is cached in RAM |

**What to do when assumptions break:**

- **Synchronization fails across files:** Use event markers (Tutorial 7) to align epochs of interest manually, then compare windows by identifying identical events in each.
- **Units mismatch under uniform scale:** Always inspect the y-axis label of each figure before enabling uniform scaling. Disable for comparisons involving mixed modalities.
- **Rendering artifact suspected:** Apply the four-step diagnostic workflow described above (test second figure, test software OpenGL, test independent viewer).
- **Layout disrupted after User Setup application:** Switch layout mode back to Weighted or Tiled manually after applying the setup to restore automatic arrangement for subsequently opened figures.

---

## Comparison with Alternatives

| Approach | Advantages | Disadvantages | When to prefer it |
|---|---|---|---|
| Brainstorm multiple-window framework | Integrated with Brainstorm analysis pipeline; synchronized time cursor; montage assignment per figure; User Setup standardization | Not a validated clinical device; no synchronized video; limited to figures from the same file for synchronization | Research data review and quality inspection within Brainstorm analysis pipeline |
| Clinical EMU software (Natus, Persyst, Micromed) | Clinically validated; synchronized video; specialized seizure detection algorithms; clinical-grade artifact rejection | Not research-configurable; limited access to raw data matrices; cannot chain into connectivity or source estimation pipeline | Clinical review by certified epileptologists and EEG technologists |
| MATLAB native figure management (manual) | Full programmer control over all figure properties | No automatic layout; no time-cursor synchronization; requires custom code for every display operation | Highly custom visualization tasks outside Brainstorm's standard workflow |
| EEGLab multi-window display | Open-source; large community; extensive plugin ecosystem | Different data format; not integrated with Brainstorm protocol; less native SEEG support | EEG-focused research groups already using EEGLab for preprocessing |
| MNE-Python multi-figure display | Pythonic; excellent documentation; active development; integrates with Python data science stack | No GUI-based window management equivalent to Brainstorm's; requires programming for multi-figure workflows | Python-centric research labs; source imaging and connectivity workflows in Python |

---

## Epilepsy Research Applications

**Pre-surgical SEEG review workflow:** The multi-window framework enables a research-grade replication of the clinical SEEG reading room. A well-designed four-panel SEEG review setup might include: (1) a full SEEG time-series window in bipolar montage showing the hypothesized seizure onset zone contacts, (2) a referential montage window showing contralateral contacts to assess lateralization, (3) a 2D or 3D electrode position view co-registered with the pre-implantation MRI, and (4) a high-frequency filtered view (80–250 Hz bandpass) to capture high-frequency oscillations (HFOs) that may not be visible at standard display scales. All four panels update synchronously as the reviewer scrolls through the recording.

**Irritative zone versus seizure onset zone distinction:** A dual-window setup showing an interictal epoch and an ictal epoch from the same SEEG recording simultaneously supports the clinically and scientifically important distinction between the irritative zone (where interictal spikes arise between seizures) and the seizure onset zone (where ictal discharges begin). Rosenow and Luders (2001) formalized this distinction and identified the two zones as overlapping but non-identical regions that are both targets of pre-surgical evaluation. [CITATION NEEDED: Rosenow F, Luders H. Presurgical evaluation of epilepsy. Brain. 2001;124(9):1683-1700.] Brainstorm's multi-window display is the operational tool for conducting this comparison within a research environment.

**Montage-dependent spike detection bias:** An interictal spike visible in a bipolar montage temporal chain may be nearly invisible in a common-average montage if the spike field is widespread and contaminates the average. Reviewing spike rates from a single montage will systematically undercount events whose topographies partially cancel in that reference scheme. Using multiple simultaneous montage windows reduces this bias and produces more complete interictal catalogs for connectivity seeding analyses. [CITATION NEEDED: comparative spike detection rates across montages in SEEG — methodology reference needed]

**FCD and MRI-negative epilepsy:** In focal cortical dysplasia (FCD), the "interictal" state may itself show near-continuous epileptiform activity, making epoch delineation more challenging than in temporal lobe epilepsy with hippocampal sclerosis. The multi-window framework supporting side-by-side comparison of multiple seizure events (to establish consistent onset patterns) is particularly important in FCD and MRI-negative cases where anatomical guidance is limited. [UNCERTAIN: The degree to which near-continuous epileptiform activity in FCD varies by ILAE FCD subtype (Type I, II, III) has not been specifically addressed in the source tutorials; consult specialist literature.]

**Amplitude as a research variable:** In temporal lobe epilepsy with hippocampal sclerosis (TLE-HS), ictal onset in the sclerotic hippocampus characteristically shows low-amplitude fast activity (LAFA) followed by progressive amplitude increase and rhythmic discharge. The contralateral non-sclerotic hippocampus may show lower-amplitude recruitment later in the seizure. Uniform amplitude scaling applied to windows showing both hippocampal contacts simultaneously makes the amplitude asymmetry directly visible. [CITATION NEEDED: Bartolomei F et al. on SEEG ictal patterns in TLE-HS — Epilepsia or Brain journal.]

**Drug-resistant epilepsy (DRE) context:** Approximately 30% of people with epilepsy develop drug resistance (defined by ILAE 2010 as failure of two adequate, appropriately chosen antiseizure drug trials [CITATION NEEDED: Kwan P et al., 2010, Epilepsia — definition article]). Pre-surgical workup for DRE often involves Phase I (scalp EEG) followed by Phase II (invasive SEEG/ECoG) monitoring. The multi-window display framework described in this tutorial is operational infrastructure for both phases of SEEG data review in DRE research. No amplitude, montage, or connectivity measure derived from Brainstorm visualization constitutes a biomarker of drug resistance per validated ILAE criteria. All such analyses are investigational.

**Surgical outcome context (research only):** Visual SEEG review enabled by multi-window display feeds into SOZ localization hypotheses that ultimately contribute to surgical planning decisions. Published research outcomes for SEEG-guided surgery (research-only statistics, not applicable to individual patients): approximately 60–70% Engel Class I (seizure freedom) for TLE with hippocampal sclerosis, approximately 50–55% for neocortical FCD, and approximately 40–50% for MRI-negative cases, though these figures vary substantially by center, selection criteria, and follow-up duration. [CITATION NEEDED: meta-analytic source for these figures — Engel J et al., or equivalent systematic review.] Brainstorm is a research tool; all surgical recommendations must be made by qualified epileptologists and neurosurgeons on validated clinical systems.

---

## Connectivity Analysis Integration

Tutorial 6 is foundational infrastructure for all subsequent connectivity analyses in the Brainstorm pipeline. Its direct contributions are:

**1. Enabling reference-quality sanity checks before connectivity computation.** By displaying the same recording simultaneously in referential and bipolar montages, the researcher can visually screen for reference-mediated false synchrony before running formal coherence, PLV, or wPLI analyses (Tutorials 24, and later connectivity tutorials). This is a necessary but not sufficient check: imaginary coherence or wPLI are required for definitive zero-lag contamination rejection.

**2. Supporting the four-panel multimodal connectivity review layout.** The mature epilepsy network research workflow involves: raw/filtered SEEG trace (ground truth), functional connectivity matrix (PLV/coherence heatmap), structural connectivity matrix (tractography FA-weighted fiber count between electrode contact parcels), and graph-theoretic summary (betweenness centrality per node). All four panels are Brainstorm figure windows whose layout and synchronization are governed by the principles in Tutorial 6. Saving this configuration as a User Setup ensures it is applied consistently across all patients in a cohort.

**3. Establishing the uniform scale principle for connectivity matrix comparison.** Coherence and PLV are inherently bounded on [0, 1] and are directly comparable across conditions in a uniform color scale. Granger causality and raw Partial Directed Coherence (PDC) are not naturally bounded and require explicit normalization before visual comparison across sessions. Phase-Amplitude Coupling metrics (e.g., Modulation Index) have no natural upper bound and require surrogate-based normalization (z-scoring). The uniform amplitude scale principle from Tutorial 6 generalizes directly: connectivity measures must be on a common scale before visual comparison is meaningful.

**4. Alerting the researcher to rendering artifact risk in connectivity heatmaps.** Large connectivity matrices (e.g., a 200×200 PLV heatmap rendered as a color image) are vulnerable to OpenGL rendering artifacts that are indistinguishable from genuine connectivity patterns. A corrupted row or column in a matrix that should be symmetric (coherence, PLV, amplitude envelope correlation) is a practical visual quality check: asymmetric rows or columns in a nominally symmetric matrix may indicate a rendering failure or a data quality problem requiring investigation.

---

## Learning Path

**To understand this more deeply:**

- Study: MATLAB figure object model and the Handle Graphics system (understanding how figure objects, axes, and children relate)
- Study: Bin-packing and rectangle layout algorithms in computational geometry (to understand why automatic tiling has systematic failure modes on non-standard monitor geometries)
- Study: OpenGL pipeline stages (vertex processing, rasterization, fragment shading) to understand where rendering artifacts originate
- Study: EEG montage theory, especially the mathematical equivalence between re-referencing schemes and spatial filtering operations
- Read: Niedermeyer E, Lopes da Silva FH (eds). Electroencephalography: Basic Principles, Clinical Applications, and Related Fields. (montage chapter — [CITATION NEEDED: edition and publisher details])
- Read: Rosenow F, Luders H. Presurgical evaluation of epilepsy. Brain. 2001;124(9):1683-1700. [CITATION NEEDED: verify full citation] — for the conceptual framework distinguishing SOZ from irritative zone
- Read: Bartolomei F et al. publications on SEEG ictal patterns and the Epileptogenicity Index [CITATION NEEDED: specific papers with journal/year]
- Read: Kwan P et al. Definition of drug resistant epilepsy. Epilepsia. 2010;51(6):1069–1077. [CITATION NEEDED: verify DOI]
- Practice: Open a multi-channel SEEG dataset in Brainstorm; create six simultaneous windows with distinct montages (bipolar left temporal, bipolar right temporal, bipolar left frontal, bipolar right frontal, referential left mesial, referential right mesial); save as a User Setup named "SEEG_6panel_bilateral"; apply to a second dataset and assess which windows require manual rescaling
- Practice: Deliberately enable uniform amplitude scale with a mixed EEG/MEG session open and observe the meaningless shared scale; disable and re-examine

---

## Glossary Contributions

New terms for master glossary (to be merged into docs/glossary/master-glossary.md):

| Term | Category | Definition | Related terms | Difficulty |
|---|---|---|---|---|
| Tiled layout | visualization | A Brainstorm window arrangement mode that partitions the available desktop area into equal sub-rectangles, one per open figure, using a greedy grid allocation heuristic. Appropriate when all open figures carry equal analytical importance. | Weighted layout, Full area layout, None layout | beginner |
| Weighted layout | visualization | A Brainstorm window arrangement mode that allocates proportionally more screen area to figures with higher estimated information complexity (e.g., more displayed channels). Optimal for combined multi-modal sessions where one view dominates the workflow. | Tiled layout, Multiple windows | beginner |
| Full area layout | visualization | A Brainstorm window arrangement mode in which each newly opened figure expands to fill all available desktop space, hiding previously open figures. Suited for single-view detailed inspection; counterproductive for simultaneous multi-panel review. | Tiled layout, Weighted layout | beginner |
| User setup | software | A saved named configuration of figure types, montage assignments, and desktop positions in Brainstorm, stored in user preferences and applicable to any dataset with a single menu selection. Supports standardized review workflows across multi-patient research cohorts. | Window layout, Multiple views | intermediate |
| Uniform amplitude scale | visualization | A display constraint in Brainstorm that forces all open time-series figures sharing the same physical signal units to adopt a common y-axis range, enabling valid amplitude comparison across figures. Does not modify the underlying data. | Auto-scaling, Amplitude scale, Butterfly display | intermediate |
| OpenGL | software | Open Graphics Library — a cross-platform API used by MATLAB to delegate figure rendering to the GPU. Hardware OpenGL is fast but susceptible to GPU driver bugs that can produce rendering artifacts; software OpenGL uses the CPU for faithful but slower rendering. | MATLAB, Rendering artifact | intermediate |
| Display montage | signal | A re-referencing and channel-grouping transformation applied to the display pipeline without altering stored data. In SEEG, the bipolar montage (contact N minus contact N+1) acts as a spatial high-pass filter along the electrode shaft, localizing signals to the tissue between adjacent contacts. | Bipolar montage, Referential montage, Common average reference | intermediate |
| Bipolar montage | signal | A display montage in which adjacent electrode contacts are subtracted pairwise. Cancels far-field signals and common reference contamination; localizes activity to tissue between adjacent contacts. Mathematically equivalent to a first-order spatial finite-difference operator along the electrode axis. | Display montage, Referential montage, Spatial filtering | intermediate |
| Time synchronization | software | The property of multiple Brainstorm figure windows displaying the same raw file whereby the time-cursor position is shared across all figures; scrolling one window advances all windows to the same time point. Essential for propagation timing analysis in SEEG. | Multiple views, Raw recording | intermediate |
| Reference contamination | signal | The inflation of apparent coherence or synchrony between two channels that both share a common reference electrode, caused by the reference signal appearing as a common additive component in both channel measurements. Partially screened by displaying referential and bipolar montages simultaneously. | Common reference problem, Coherence, Imaginary coherence | advanced |
| Seizure onset zone (SOZ) | clinical | The cortical region from which ictal discharge originates, as identified by invasive electrophysiological recording. Distinct from — though overlapping with — the irritative zone (source of interictal spikes) and the symptomatogenic zone (source of initial clinical symptoms). [RESEARCH CONTEXT ONLY — SOZ identification for surgical planning requires qualified epileptologists.] | Irritative zone, Epileptogenic zone, SEEG | advanced |
| Engel Classification | clinical | A 4-class surgical outcome scale (Class I: seizure freedom; II: worthwhile improvement; III: doubtful improvement; IV: no improvement or worsening) widely used in epilepsy surgery research to report post-operative seizure outcomes. [CITATION NEEDED: Engel J original publication.] | ILAE Outcome Scale, Surgical outcome | intermediate |
| Drug-resistant epilepsy (DRE) | clinical | Epilepsy in which adequate trials of two tolerated, appropriately chosen antiseizure drug schedules have failed to achieve sustained seizure freedom (ILAE 2010 definition). Affects approximately 30% of people with epilepsy and is the primary indication for pre-surgical evaluation. [CITATION NEEDED: Kwan et al., 2010, Epilepsia.] | Antiseizure medication, Pre-surgical evaluation, SEEG | intermediate |

---

_Research and education only. Not medical advice._
_Source: [Brainstorm Tutorial 6 — Multiple Windows](https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows)_
