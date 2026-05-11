---
agent: connectivity-expert
source_tutorial: multiplewindows
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/MultipleWindows
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 6 — Multiple Windows

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.

---

## Connectivity Analysis Context

Tutorial 6 is a user-interface and workspace-organization tutorial. It does not introduce
any connectivity metric or mathematical operation on signals. Its subject matter is how
Brainstorm manages figures on screen: layout modes (Tiled, Weighted, Full area), multiple
simultaneous views of the same recording, uniform amplitude scaling across figures, and
saved user setups.

From a connectivity-analysis standpoint, this tutorial is foundational infrastructure.
Multi-window display capability is the visual substrate on which meaningful comparison of
connectivity measures becomes operationally feasible. Researchers who intend to compute
coherence, PLV, wPLI, PAC, or graph-theoretic summaries and then inspect them jointly
with raw time-series data rely directly on the multi-window framework described here.

The enrichment below therefore focuses on:
1. How multi-window layouts enable — and how they can mislead — side-by-side comparison
   of connectivity outputs.
2. Methodological principles for the simultaneous display of connectivity matrices alongside
   raw or filtered time series.
3. Caveats that arise when researchers visually interpret connectivity figures in a
   multi-panel context.

---

## Step-by-Step Expert Notes

### Step 1: Understand General Window Organization

**Connectivity perspective:** No connectivity computation occurs here. However, the
organizational philosophy of this step — keeping the Brainstorm control panel to one side
while reserving screen real estate for data figures — directly supports the display
workflow used when comparing connectivity outputs. A typical connectivity review session
in Brainstorm might simultaneously show: (a) a raw or filtered time-series window,
(b) a time-frequency power map, (c) a connectivity matrix (e.g., coherence or PLV
between all electrode pairs), and (d) a source-level topographic map. All four of these
require separate figure windows. If the Brainstorm window is maximized, automatic figure
placement breaks and this four-panel layout must be assembled manually each session.

**Volume conduction / reference note:** Not applicable at this step. Screen layout does
not alter signal processing.

**Epilepsy network application:** In an epilepsy recording review workflow, the four-panel
connectivity layout described above is particularly relevant for SEEG recordings, where
the researcher must cross-reference ictal discharge morphology in individual channels
alongside the connectivity matrix to determine whether a connectivity increase reflects
true inter-regional coupling or volume conduction from a common deep discharge.
[EXPERT NOTE: A visually compelling synchrony spike in a coherence or PLV matrix that
co-occurs with a large-amplitude ictal discharge in the raw trace is a red flag for
volume conduction artifact rather than true functional coupling. The multi-window display
makes this cross-referencing possible, but the interpretation requires explicit attention
to signal amplitude context.]

**Graph theory integration:** Not applicable at this step.

---

### Step 2: Explore Automatic Figure Positioning Layouts

**Connectivity perspective:** The choice between Tiled and Weighted layout has direct
practical consequences when comparing two or more connectivity measures simultaneously.

- **Tiled layout** gives each figure equal screen space. This is appropriate when
  comparing two connectivity matrices of the same type (e.g., coherence at 8–12 Hz
  versus 30–80 Hz, or PLV before versus after ictal onset), because equal space prevents
  any one figure from dominating visual attention. Equal visual weight supports the
  researcher in treating both matrices as co-equal representations.

- **Weighted layout** allocates more screen space to figures with more information content
  (e.g., a continuous raw recording window with hundreds of channels). This is the
  preferred layout when the connectivity matrix is a secondary visualization and the
  primary inspection target is the raw time series. The connectivity matrix then serves as
  a spatial context panel rather than the primary analytic display.

[UNCERTAIN: The exact algorithm Brainstorm uses to determine "information content" for
the Weighted layout is not specified in the tutorial source text. It likely counts the
number of displayed channels or data traces, but this has not been confirmed in the
Brainstorm source code documentation available in this workspace.]

**Volume conduction / reference note:** Not applicable. Layout selection is
post-hoc to data computation and does not affect signal processing.

**Epilepsy network application:** Research suggests that simultaneous display of ictal-period
connectivity matrices alongside the raw SEEG in a weighted layout helps reviewers identify
false connectivity elevations that co-occur precisely with large-amplitude discharges.
Studies examining seizure network dynamics (e.g., using interictal and ictal-period
coherence) typically display the connectivity matrix as a secondary annotation alongside
the EEG/SEEG trace rather than as the primary data view.
[EXPERT NOTE: The layout choice is a human factors consideration with indirect but real
consequences for interpretation accuracy. An undersized connectivity matrix that is hard
to resolve on screen may lead a reviewer to overlook spatially specific connectivity
patterns that would be visible with more screen real estate.]

**Graph theory integration:** Not applicable at this step directly. However, when
graph-theoretic outputs (node degree maps, betweenness centrality rankings, small-world
index traces over time) are displayed alongside raw recordings, the Tiled layout is
generally preferable because each metric occupies a distinct conceptual space and none
should be down-weighted visually.

---

### Step 3: Open Multiple Views of the Same Data

**Connectivity perspective:** The ability to show the same raw recording in two windows
with different montages is a qualitative analog of a methodologically important principle
in connectivity analysis: the same underlying signal can appear to show different
synchrony depending on which electrode derivation is used.

This step is directly relevant to the **common reference problem** in connectivity
analysis. If two electrodes share a common reference electrode, their signals contain
the reference's activity as a common additive component. A coherence or PLV estimate
between those two channels will be elevated not because the brain regions they overlie
are coupled, but because both channels share reference noise. The ability to display
the same data simultaneously with a bipolar montage (which largely cancels the common
reference) alongside a referential montage makes this problem visible: channels that
appear coherent in the referential view but not in the bipolar view are flagging a
reference-mediated false positive.

**Connectivity formula — reference effect on coherence:**
For two signals X and Y recorded referentially against R:
  x(t) = x_true(t) + r(t)
  y(t) = y_true(t) + r(t)
The cross-spectrum Sxy(f) = Sx_true,y_true(f) + Sr,r(f) + cross terms.
The coherence Cxy(f) = |Sxy(f)|² / (Sxx(f)·Syy(f)) is therefore inflated
whenever r(t) has power at frequency f, even if x_true and y_true are completely
uncoupled. The imaginary coherence Im(Cxy(f)) partially mitigates this because a
purely shared additive reference with zero lag between channels contributes only to the
real part of the cross-spectrum, not the imaginary part.

[EXPERT NOTE: Displaying the same EEG or SEEG file simultaneously with a referential
montage and an average-reference or bipolar-reference montage — made possible by Step 3
of this tutorial — provides an informal visual sanity check on reference-mediated false
coherence. It is not a substitute for computing imaginary coherence or wPLI, but it is
a useful first-pass screen before running formal connectivity analyses.]

**Volume conduction / reference note:** The two-window view is precisely the operational
tool for visually assessing whether apparent synchrony between channels in one montage
disappears or reverses polarity in another. Polarity reversal between two channels in a
bipolar montage is consistent with a cortical source between the two electrodes rather
than volume conduction from a distant shared source.

**Epilepsy network application:** In SEEG epilepsy workups, research groups commonly
display the same ictal recording simultaneously in at least three montage views:
(1) referential (to assess absolute amplitude), (2) bipolar (to localize the leading
discharge to a specific contact pair), and (3) a focal bandpass-filtered version
(to highlight high-frequency oscillations [HFOs]). This three-window protocol is a
direct application of Step 3 in this tutorial and is foundational preparation for formal
connectivity analysis of the seizure onset zone.
[EXPERT NOTE: These are research-standard practices. The clinical utility of HFO
detection and SEEG connectivity analysis for SOZ localization remains an active research
area with center-specific variation in protocols and reported outcomes.]

**Graph theory integration:** Not applicable at this step.

---

### Step 4: Save and Restore User Setups

**Connectivity perspective:** For researchers running repeated connectivity analyses
across many subjects or many recordings from the same patient, the user setup feature
has direct methodological value: it enforces a **standardized display protocol** that
eliminates across-session variability in what the reviewer sees.

Consider a study comparing connectivity matrices (e.g., wPLI in the theta band) across
ten patients. If the reviewer opens a different combination of figures for each patient,
the visual comparisons are confounded by display-context effects — the same connectivity
pattern may be judged differently depending on what other figures are open alongside it.
Saving and applying a fixed user setup (e.g., "raw-trace + theta-wPLI-matrix + source-map")
standardizes the visual context and reduces this confound.

[UNCERTAIN: Whether Brainstorm user setups store only figure types and layout positions,
or whether they also store montage assignments, filter settings, and display units, is
not explicitly stated in the tutorial source. If they do not store filter and montage
settings, the standardization value described above is partial rather than complete.]

**Volume conduction / reference note:** Not applicable.

**Epilepsy network application:** Research workflows for multi-patient seizure network
studies benefit from a standardized display setup that shows: raw ictal recording,
time-frequency power map (to confirm broadband power increases marking ictal onset),
and a connectivity matrix (e.g., EI values or PLV matrix). A saved user setup ensures
all patients are reviewed in the same visual context, reducing reviewer bias.
[EXPERT NOTE: Standardizing the display protocol does not eliminate inter-rater or
intra-rater variability in interpreting connectivity outputs. Formal quantitative
thresholding and statistical testing of connectivity matrices are necessary for
research-quality conclusions.]

**Graph theory integration:** Not applicable at this step.

---

### Step 5: Apply Uniform Amplitude Scales

**Connectivity perspective:** The uniform amplitude scale concept has a direct parallel
in connectivity analysis: **normalized versus unnormalized connectivity measures**.

When comparing connectivity measures across two frequency bands, two time windows, or
two electrode pairs, the measures must be on a comparable scale for visual comparison to
be meaningful. This is directly analogous to the uniform y-axis scale for time series.

Key connectivity scaling considerations:

1. **Coherence** is already range-bounded [0, 1] and is therefore inherently comparable
   across pairs and conditions without additional normalization. However, coherence
   magnitude alone is not sufficient for comparison because it conflates signal-to-noise
   ratio with true coupling strength. A high-SNR electrode pair may show higher coherence
   than a low-SNR pair even when true coupling is identical.

2. **PLV** is also range-bounded [0, 1] by definition:
   PLV = |⟨e^{i(φx(t)−φy(t))}⟩_t|.
   PLV values across two conditions are directly visually comparable on a uniform color
   scale in a connectivity matrix figure — analogous to the uniform amplitude scale here.

3. **Granger causality and PDC** are not naturally bounded at [0, 1] (GC) or are
   normalized per-frequency-bin in a way that depends on the multivariate model structure
   (PDC). Two PDC matrices from different sessions are not directly comparable without
   confirming that the underlying MVAR models have the same structure and normalization.
   [EXPERT NOTE: Directly overlaying two PDC connectivity matrices in side-by-side windows
   and drawing visual comparisons without checking normalization equivalence is a common
   source of error in research workflows.]

4. **Phase-Amplitude Coupling (PAC)** metrics such as the Modulation Index (MI) do not
   have a natural upper bound; their magnitude depends on signal length, sampling rate,
   and the specific frequency band widths chosen. Visual comparison of PAC matrices across
   two conditions using a uniform color scale is therefore potentially misleading unless
   normalization (e.g., z-score against a surrogate distribution) has been applied first.

**Volume conduction / reference note:** Uniform amplitude scaling in Brainstorm applies
only to the display and does not alter the underlying data or any connectivity computation.
However, when a uniform amplitude scale reveals that two recording files have dramatically
different amplitude ranges, this is a signal that common-mode rejection efficiency differs
between files — which can affect connectivity estimates if not accounted for.

**Epilepsy network application:** Cross-file amplitude comparison with uniform scaling
(e.g., comparing pre-ictal and ictal amplitude) is a qualitative precursor to formal
quantitative analysis of signal power changes at seizure onset. Research suggests that
amplitude increases at seizure onset correlate with regions of high EI (Epileptogenicity
Index), but this correlation is not deterministic and must be verified with formal
time-frequency analysis rather than visual inspection alone.
[CITATION NEEDED: Bartolomei et al. on Epileptogenicity Index and its relationship to
signal amplitude at seizure onset.]

**Graph theory integration:** When displaying graph-theoretic summary metrics (e.g.,
betweenness centrality per node displayed as a bar chart, or path length over time
displayed as a line plot), the uniform scale concept applies directly: if two subjects'
graph metric plots are shown side by side in separate windows, both should use the same
y-axis range for the comparison to be interpretable. Brainstorm's uniform amplitude scale
feature automates this for time-series figures; for custom graph metric figures, manual
axis standardization is required.

---

### Step 6: Troubleshoot Graphic Bugs

**Connectivity perspective:** OpenGL rendering artifacts are particularly dangerous when
reviewing connectivity matrices visualized as color-mapped images (e.g., a 272×272
coherence matrix rendered as a heatmap). A rendering artifact — a missing tile, a
color-mapped patch rendered with the wrong color value, or a discontinuity in a gradient
— can be misread as a genuine connectivity asymmetry or a spurious absence of coupling
between two electrode pairs.

[EXPERT NOTE: Connectivity matrices rendered as color images (via Brainstorm's
time-frequency or connectivity display panels) are large matrices with potentially subtle
but scientifically important spatial patterns (e.g., a single high-betweenness node, or
an asymmetric left-right coherence pattern in temporal lobe epilepsy). A partial OpenGL
rendering failure that corrupts a row or column of the matrix may be visually
indistinguishable from a genuine connectivity feature if the reviewer is not aware of the
rendering issue. Verifying rendering fidelity by checking for continuity and symmetry in
matrices that should be symmetric (coherence, PLV, AEC) is a practical quality check.]

**Volume conduction / reference note:** Not applicable.

**Epilepsy network application:** In clinical research contexts, a rendering artifact in
a connectivity matrix that is taken as evidence of a network asymmetry could contribute
to an incorrect hypothesis about lateralization of the epileptogenic zone.
[EXPERT NOTE: This is a low-probability but non-negligible risk. The recommended
mitigation is to verify displayed connectivity matrices against the underlying numerical
values (e.g., by hovering over specific matrix cells in Brainstorm, if supported, or
by exporting the matrix data and inspecting it numerically) before drawing interpretive
conclusions from the color map alone.]

**Graph theory integration:** Not applicable at this step.

---

## Key Connectivity Concepts Introduced

Tutorial 6 does not directly introduce any connectivity metric. The following concepts
emerge from the connectivity expert enrichment as relevant to the tutorial's subject matter:

| Concept | Relevance to Multi-Window Display | Key Limitation |
|---|---|---|
| Common reference problem in coherence | Multiple montage views of the same file reveal reference-mediated false coherence | Imaginary coherence or wPLI required for definitive mitigation; visual comparison is only a screen |
| Volume conduction in EEG/SEEG | Side-by-side raw + connectivity matrix views allow cross-referencing of large-amplitude discharges with synchrony spikes | Visual cross-reference is not a substitute for mathematical zero-lag rejection |
| Connectivity measure normalization | Uniform amplitude scale analogy: coherence and PLV are [0,1]-bounded and inherently comparable; PAC and raw GC are not | Unnormalized measures must not be visually compared on a uniform color scale without explicit normalization |
| Rendering artifact risk in connectivity matrices | OpenGL bugs can corrupt connectivity heatmaps | Numerical verification of displayed matrix values recommended before interpretation |
| Standardized display protocol | User setups enforce consistent visual context across subjects in a multi-patient study | User setups may not store filter and montage settings; partial standardization only [UNCERTAIN] |

---

## Multimodal Connectivity Integration Notes

Tutorial 6 establishes the infrastructure for the most practically important workflow in
multimodal connectivity research: **simultaneous display of structural and functional
connectivity in adjacent windows**.

A mature multimodal workflow in Brainstorm for epilepsy network analysis might consist of:

1. **Window 1 (Weighted — large):** Raw or bipolar SEEG time series showing an ictal
   discharge. This is the ground truth signal that all connectivity outputs must be
   cross-referenced against.

2. **Window 2 (Tiled — medium):** Functional connectivity matrix (e.g., PLV or wPLI in
   the high-gamma band computed over the ictal period). Nodes ordered by anatomical region
   or implantation depth to facilitate spatial interpretation.

3. **Window 3 (Tiled — medium):** Structural connectivity matrix derived from tractography
   (FA-weighted fiber count between each pair of electrode contacts' nearest parcels).
   Displayed at the same node ordering as Window 2 to enable cell-by-cell comparison.

4. **Window 4 (Tiled — small):** Graph-theoretic summary: betweenness centrality values
   per node, displayed as a bar chart ordered to match the matrix rows in Windows 2 and 3.

The scientific question this four-panel layout supports is: **do the nodes with highest
functional connectivity during seizure also correspond to structurally well-connected
hubs?** Research suggests that epileptogenic hubs tend to show elevated betweenness
centrality in structural connectivity graphs, but this relationship is not universal and
is modulated by lesion type, electrode sampling, and the specific connectivity metrics
used.
[CITATION NEEDED: Studies examining the correspondence between structural hub status and
functional connectivity during seizures in SEEG cohorts.]
[EXPERT NOTE: The structural-functional correspondence hypothesis is an active and
contested research area. Positive results have been reported in focal cortical dysplasia
and temporal lobe epilepsy cohorts, but generalizability across epilepsy etiologies
remains uncertain. Do not interpret visual correspondence between structural and functional
connectivity matrices in a single patient as evidence of causal or mechanistic coupling
without formal statistical testing.]

**Saving this four-panel layout as a user setup** — enabled by Step 4 of this tutorial —
ensures that every patient in a research cohort is reviewed under the same visual
conditions, a minimum requirement for consistent research-quality interpretation.

---

## Summary of Connectivity-Expert-Added Uncertainty Markers

| Marker | Content |
|---|---|
| [UNCERTAIN] | Whether user setups store montage and filter settings in addition to figure positions |
| [UNCERTAIN] | The exact algorithm Brainstorm uses to weight figures in Weighted layout |
| [EXPERT NOTE] | Visual synchrony spikes in connectivity matrices co-occurring with large-amplitude discharges are a red flag for volume conduction artifact |
| [EXPERT NOTE] | Directly comparing PDC matrices across sessions without checking normalization equivalence is a common research error |
| [EXPERT NOTE] | OpenGL rendering artifacts in connectivity heatmaps can be misread as genuine connectivity features; numerical verification is recommended |
| [EXPERT NOTE] | Positive structural-functional connectivity correspondence in a single patient does not constitute evidence of a causal mechanism |
| [CITATION NEEDED] | Bartolomei et al. on Epileptogenicity Index and signal amplitude at seizure onset |
| [CITATION NEEDED] | Studies on structural hub status and functional connectivity during seizures in SEEG cohorts |

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All epilepsy network interpretations require integration with full clinical evaluation
by a qualified multidisciplinary epilepsy team.
