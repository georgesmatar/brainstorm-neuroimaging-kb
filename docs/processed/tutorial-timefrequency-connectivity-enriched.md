---
agent: connectivity-expert
source_tutorial: timefrequency
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/TimeFrequency
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 24 — Time-Frequency Analysis

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All epilepsy network claims use hedged language reflecting the current state of research
evidence and must not be used for clinical decision-making.

---

## Connectivity Analysis Context

Tutorial 24 is the foundational spectral layer on which all frequency-domain connectivity
analysis in Brainstorm depends. While the tutorial itself focuses on computing time-frequency
(TF) power from individual channels and source scouts, the methods it introduces — Morlet
wavelet decomposition, Hilbert-based analytic signal extraction, single-trial averaging, and
ERS/ERD normalization — are direct prerequisites for every major connectivity metric used in
epilepsy network research.

The connectivity expert notes in this document cover:

1. How TF decomposition methods (Morlet, Hilbert) provide the spectral basis for coherence,
   PLV, PLI, and amplitude envelope correlation (AEC).
2. The distinction between power-based and phase-based connectivity, and how the Brainstorm TF
   pipeline feeds into each.
3. Cross-frequency coupling (PAC) as a connectivity paradigm that directly extends the
   Morlet/Hilbert toolkit introduced here.
4. High-frequency oscillation (HFO) power as a node-level connectivity feature in epilepsy
   network graphs.
5. Graph-theoretic interpretation of source-level TF maps as the node signal basis for
   constructing functional connectivity matrices.

---

## Step-by-Step Expert Notes

### Step 1: Compute Time-Frequency Decomposition Using Morlet Wavelets

**Connectivity perspective.**
The Morlet wavelet decomposition yields the complex analytic coefficient TF(t,f) at each
time-frequency point. This complex output is the direct computational input for all
phase-based connectivity measures:

- Phase-Locking Value (PLV): PLV(f) = |⟨e^{i(φ_x(t,f) − φ_y(t,f))}⟩_t|
  where φ_x(t,f) = angle(TF_x(t,f)).
- Coherence: Cxy(f) = |⟨TF_x(t,f) · TF_y*(t,f)⟩_t|² /
  (⟨|TF_x(t,f)|²⟩_t · ⟨|TF_y(t,f)|²⟩_t)
- Imaginary coherence: Im(Cxy(f)) — the imaginary part of the cross-spectrum, immune to
  zero-lag volume conduction artifacts.

When the tutorial sets "Compute measure = None" (returning complex coefficients), the output
TF matrix is in exactly the form required by connectivity computation. When "Power" is selected,
phase information is discarded and only amplitude-envelope-based connectivity (AEC) is possible.

**Key formula.**
Morlet wavelet: ψ(t,f) = exp(2πi·fc·t) · exp(−t²/(2σ_t²))
where fc is the central frequency and σ_t = FWHM_tc / (2√(2·ln2)) is the Gaussian envelope
standard deviation.
The time-frequency uncertainty relation: Δt · Δf ≥ 1/(4π) (Heisenberg bound).
This means that for low frequencies (e.g., theta at 6 Hz), the temporal resolution is poor
(wide Gaussian envelope), while for high frequencies (gamma, HFO), the frequency resolution
is poor unless FWHM_tc is increased. Connectivity analyses using PLV or coherence inherit this
resolution tradeoff: phase estimates at low frequencies reflect a longer temporal integration
window and are therefore smoother but less temporally precise.

**Assumptions for connectivity use.**
- Stationarity within the TF window: the wavelet convolution implicitly assumes that the
  instantaneous frequency and phase are approximately stationary over the Gaussian envelope.
  Violated during rapid ictal transitions.
- Sufficient number of cycles per wavelet: too few cycles (low fc/f ratio) produce unstable
  phase estimates that degrade PLV and coherence.

**Volume conduction and common reference note.**
TF decomposition at the sensor level (scalp EEG) does not remove volume conduction. Any
connectivity metric derived from sensor-level Morlet coefficients (coherence, PLV) will be
inflated by spurious zero-lag correlations from a shared source propagating to multiple
electrodes. The imaginary part of coherence (Im(Cxy)) and the Phase-Lag Index (PLI) are
immune to zero-lag coupling and should be preferred over full coherence and raw PLV for
scalp EEG connectivity analysis.

For source-level TF maps (Step 6), volume conduction is partially mitigated by the inverse
solution, though source leakage between nearby parcels remains a concern — this is the
source-space analogue of volume conduction.

**Epilepsy network application.**
Research suggests that ictal and pre-ictal onset zones show characteristic gamma-band (30-100
Hz) power increases detectable with Morlet wavelets prior to clinical seizure onset [CITATION
NEEDED: Worrell et al., Fisher et al. on ictal gamma]. Studies report that the temporal
evolution of wavelet coefficients at individual SEEG contacts can discriminate early-recruited
nodes (putative SOZ) from late-recruited propagation nodes based on the latency of power
increase. This is conceptually related to the Epileptogenicity Index (EI; Bartolomei et al.),
which quantifies how early a region transitions from interictal to ictal spectral signature
[CITATION NEEDED: Bartolomei F, et al. Epilepsia 2008].

**Graph theory integration.**
In a frequency-specific functional connectivity graph, nodes are brain regions (scouts or
parcels), and edge weights are connectivity values (coherence, PLV, wPLI) computed from the
Morlet complex coefficients. The TF decomposition step is the prerequisite for defining the
spectral frequency bin at which the connectivity matrix is computed. Frequency-specific graphs
(e.g., theta band vs. gamma band) can have qualitatively different hub structure —
high-betweenness-centrality nodes in the gamma band may overlap with the seizure onset zone,
whereas theta-band hubs may reflect default mode network organization [EXPERT NOTE: this
frequency-band specificity of hub structure is an active research area with variable replication].

---

### Step 2: Understand and Manage Edge Effects

**Connectivity perspective.**
Edge effects are a direct source of spurious connectivity. If phase estimates near epoch
boundaries are distorted by zero-padding artifacts, cross-electrode phase differences will
be artificially coherent or artificially dispersed depending on the direction of the distortion.
Any PLV or coherence value computed from TF coefficients within the edge-affected zone is
unreliable and should be excluded from connectivity analysis.

The edge effect duration formula is:
FWHM_t(f) = FWHM_tc · fc / f / 2 [seconds]

This means that at 5 Hz (theta), if FWHM_tc = 3 s and fc = 1 Hz, the edge-affected zone
extends 0.3 s from each epoch boundary. For a 1-second epoch, this would contaminate the
entire epoch for theta-band connectivity. Epochs must be extended beyond the intended analysis
window by at least FWHM_t(f_min) seconds on each side, where f_min is the lowest frequency
of interest.

**Volume conduction and common reference note.**
Not directly applicable to edge effects, but the TFmask field in Brainstorm's output is
essential for any downstream connectivity computation: connectivity pipelines must honor this
mask and exclude flagged time points from phase averaging.

**Epilepsy network application.**
In seizure analysis, epochs are commonly defined around seizure onset. If the baseline window
(pre-ictal period) overlaps with edge-affected time points, ERS/ERD normalization is corrupted
and apparent pre-ictal changes may be artifactual. Research protocols for ictal connectivity
analysis should use extended epochs (at least 5–10 seconds of buffer beyond the analysis
window at the lowest frequency of interest) to ensure artifact-free phase and amplitude
estimates.

**Graph theory integration.**
Not directly applicable to this step, but epoch boundary management determines the effective
number of time points available for connectivity estimation. Insufficient data points (after
edge exclusion) produce unreliable connectivity estimates with high variance, directly
degrading the reliability of graph metrics computed from those estimates.

---

### Step 3: Normalize Time-Frequency Maps

**Connectivity perspective.**
Normalization directly affects the amplitude envelope used in Amplitude Envelope Correlation
(AEC). AEC computes the Pearson correlation between the Hilbert amplitude envelopes (or wavelet
magnitude envelopes) of two regions:
AEC(x,y,f) = Pearson(|TF_x(t,f)|, |TF_y(t,f)|)

If normalization is applied before AEC, the 1/f spectral shape no longer dominates the
amplitude envelope, reducing the risk that AEC is driven by broadband power co-modulation
rather than frequency-specific connectivity. However, ERS/ERD normalization is relative to
a baseline and assumes the baseline is neurologically stable — in continuous seizure states
this assumption is violated.

For phase-based measures (PLV, coherence, PLI), normalization of the power envelope is
irrelevant because phase-based measures depend only on the angle of the complex TF coefficient,
not its magnitude. [EXPERT NOTE: normalization does affect the magnitude of coherence when
computed as a cross-spectrum normalized by auto-spectra, because the normalization alters the
denominator].

**Mathematical basis for connectivity normalization.**
ERS/ERD: ΔP(t,f) = (P(t,f) − P_baseline(f)) / P_baseline(f) × 100
Z-score: Z(t,f) = (P(t,f) − μ_baseline(f)) / σ_baseline(f)
For connectivity: connectivity measures should be computed on non-normalized complex
coefficients; normalization is a visualization/comparison tool, not a preprocessing step
for connectivity computation unless explicitly justified.

**Limitations.**
- Baseline normalization assumes the pre-stimulus or pre-ictal period is free of
  pathological oscillations. In patients with continuous interictal epileptiform discharges
  (IEDs) this assumption is violated.
- 1/f compensation (spectrum normalization) removes the broadband power gradient but does not
  separate genuine narrowband oscillations from fractal/aperiodic components. The FOOOF /
  specparam framework [CITATION NEEDED: Donoghue et al., Nature Neurosci 2020] provides a
  more principled separation of oscillatory peaks from aperiodic background, though it is not
  natively implemented in Brainstorm [CONTENT GAP: Brainstorm integration with FOOOF/specparam
  is not documented in this tutorial].

**Epilepsy network application.**
Studies report that beta-band ERD during voluntary movement is reduced or absent over the
seizure onset zone [CITATION NEEDED: specific source needed]. ERS in gamma and HFO bands is
used as a marker of epileptogenic tissue in research contexts. Normalization must be applied
consistently across patients and across conditions for cross-patient network comparisons to
be interpretable. [EXPERT NOTE: these are research findings with variable clinical translation].

---

### Step 4: Compute TF Using Hilbert Transform

**Connectivity perspective.**
The Hilbert transform analytic signal is the standard computational substrate for:

1. Amplitude Envelope Correlation (AEC):
   AEC(x,y,f_band) = Pearson(|z_x(t)|, |z_y(t)|)
   where z_x(t) = x_bandpass(t) + i·H{x_bandpass(t)}.
   AEC is less sensitive to volume conduction than PLV because amplitude envelopes are
   smoother and less affected by instantaneous phase alignment from a common source.

2. Phase-Locking Value in a defined band:
   PLV(f_band) = |⟨e^{i(angle(z_x(t)) − angle(z_y(t)))}⟩_t|
   This is the bandpass + Hilbert approach to PLV, as distinct from the wavelet-based
   instantaneous phase approach. The two approaches yield similar results when the filter
   bandwidth matches the wavelet frequency resolution.

3. Phase-Amplitude Coupling (PAC) — see dedicated section below.

**Assumptions.**
The Hilbert transform is mathematically valid for narrow-band analytic signals. Bandpass
filtering before the Hilbert transform is mandatory. The filter bandwidth must be narrow
relative to the center frequency (bandwidth < center_frequency/2 is a common heuristic).
Wide-band filters produce multi-component analytic signals with undefined instantaneous
phase — PAC and PLV estimates from such signals are unreliable.

The 60 dB stop-band attenuation specified in the tutorial means that signal energy from
adjacent frequency bands is highly suppressed, making the resulting analytic signal genuinely
narrow-band. This is advantageous compared to wavelet approaches when strict band separation
is needed (e.g., separating ripple 80–250 Hz from fast ripple 250–500 Hz bands in HFO
analysis).

**Volume conduction and common reference note.**
Hilbert-based AEC at source level is less affected by volume conduction than PLV because
amplitude envelopes change on a slower timescale than instantaneous phase, reducing the
sensitivity to instantaneous zero-lag coupling from a common source. However, AEC leakage
correction (orthogonalization of amplitude envelopes) is recommended for source-level
analysis [CITATION NEEDED: Hipp et al., Nature Neurosci 2012].

**Epilepsy network application.**
Research suggests that HFO detection using Hilbert-extracted ripple (80–250 Hz) and fast
ripple (250–500 Hz) amplitude envelopes is more reliable than broadband power estimates
because the sharp 60 dB roll-off prevents contamination from adjacent frequency content.
Studies report that the spatial distribution of HFO rate (events per minute) across SEEG
contacts identifies the seizure onset zone with sensitivity and specificity that varies
substantially across studies and patient populations [CITATION NEEDED: Zijlmans et al.,
Brain 2012; Jacobs et al.]. [EXPERT NOTE: HFO-based SOZ prediction is investigational;
false-positive HFOs from non-epileptogenic tissue are well-documented].

**Graph theory integration.**
Hilbert-extracted band-limited amplitude envelopes serve as node signals in AEC-based
functional connectivity graphs. In such graphs, an edge weight between nodes x and y at
frequency band f_band equals AEC(x,y,f_band). Graph metrics (degree, clustering, path
length) computed from AEC matrices characterize the topology of band-specific resting-state
or ictal networks. Studies report that AEC-based graphs in the gamma band show altered
hub structure in epilepsy patients compared to healthy controls [EXPERT NOTE: this remains
an area of active investigation with substantial heterogeneity across studies].

---

### Step 5: Process Single Trials for Induced Activity

**Connectivity perspective.**
The distinction between evoked (phase-locked) and induced (non-phase-locked) activity is
fundamental for connectivity analysis. Two connectivity paradigms correspond to these two
classes:

- **Inter-Trial Coherence (ITC) / Phase-Locking Factor (PLF):**
  ITC(t,f) = |⟨TF_trial(t,f) / |TF_trial(t,f)|⟩_trials|
  This measures phase consistency across trials at each electrode independently — it is a
  measure of single-electrode phase stability, not between-electrode connectivity. High ITC
  indicates evoked (phase-locked) activity at that time-frequency point.

- **Cross-electrode PLV averaged across trials:**
  PLV(t,f) = |⟨e^{i(φ_x_trial(t,f) − φ_y_trial(t,f))}⟩_trials|
  This is the true cross-electrode connectivity measure. Averaging across trials reduces noise
  but retains both evoked and induced phase relationships, provided phase differences are
  consistent across trials.

The tutorial's emphasis on trial-by-trial TF averaging for induced power (Step 5) is the
correct prerequisite for any connectivity analysis that should reflect induced network
interactions: compute connectivity per trial, then average connectivity matrices across trials.
Computing connectivity on the trial-averaged ERP then applying TF analysis conflates the
evoked response with network synchrony.

**Mathematical basis.**
Average induced power: P_induced(t,f) = ⟨|TF_trial(t,f)|²⟩_trials
Evoked power: P_evoked(t,f) = |⟨TF_trial(t,f)⟩_trials|²
Induced-only power = P_induced − P_evoked (subtracts phase-locked component).

For connectivity: induced connectivity = mean_trials(connectivity_per_trial)

**Epilepsy network application.**
Research suggests that interictal epileptiform discharge (IED)-triggered gamma-band network
synchrony is largely an induced (non-phase-locked) phenomenon: the gamma bursts associated
with IEDs are not precisely phase-locked to the IED peak across repetitions. Single-trial
TF connectivity analysis is therefore necessary to characterize the network extent of
IED-associated oscillatory activity [CITATION NEEDED: specific IED connectivity papers needed].
[EXPERT NOTE: this is an active research area; the relationship between IED networks and the
seizure onset zone is complex and not yet clinically validated].

---

### Step 6: Apply TF Analysis to Scouts and Full Cortical Maps

**Connectivity perspective.**
Source-level TF analysis is the prerequisite for source-space connectivity analysis, which
is the methodologically preferred approach for sensor-array EEG/MEG connectivity because
it partially mitigates volume conduction.

**Defining the connectivity graph from scouts.**
When TF is computed for N scouts (ROIs), the result is an N × T × F tensor of complex
coefficients (if "None" is selected as the measure). From this tensor, a frequency-specific
N × N connectivity matrix can be assembled:

- C(i,j,f) = coherence between scout i and scout j at frequency f
- PLV(i,j,f) = phase-locking value between scout i and scout j
- AEC(i,j,f_band) = amplitude envelope correlation in band f_band

This N × N matrix is the adjacency matrix of the functional connectivity graph. Graph theory
metrics (degree, clustering coefficient, characteristic path length, betweenness centrality)
are then computed on this matrix.

**Node definition for graph theory.**
- Nodes: brain regions (scouts, parcels, or SEEG contacts)
- Edges: functional connectivity values (coherence, PLV, wPLI, AEC)
- Edge weights: the connectivity value; negative weights require special handling
  (thresholding, absolute value, or signed graph methods)
- Graph density: determined by the threshold applied to the connectivity matrix;
  threshold choice affects all graph metrics and must be justified (e.g., proportional
  thresholding to equalize density across conditions)

**Unconstrained source power and connectivity.**
For unconstrained sources, power = |TF_x|² + |TF_y|² + |TF_z². Connectivity for
unconstrained sources requires a choice: use the power-combined envelope for AEC, or extract
the dominant orientation before computing phase-based metrics. Using combined power for PLV
is not straightforward because summing power across orientations discards the phase
information needed for PLV. [CONTENT GAP: Brainstorm's handling of orientation for
unconstrained source connectivity is not documented in this tutorial and requires verification].

**Volume conduction and common reference note.**
Source-level connectivity analysis reduces but does not eliminate the volume conduction
problem. Source leakage (blurring of the inverse solution) introduces artificial correlations
between nearby parcels — the source-space analogue of volume conduction. Orthogonalization
(for AEC) and imaginary coherence or PLI (for phase measures) help mitigate source leakage
in source space [EXPERT NOTE: the degree of leakage depends heavily on the inverse method,
regularization, and parcel size].

**Epilepsy network application.**
Full cortical TF maps of HFO power (80–500 Hz) provide a spatial distribution of putative
epileptogenic activity across the cortex without pre-specifying ROIs. Studies report that
the spatial overlap between regions of elevated HFO rate (from SEEG-based cortical mapping)
and the proposed surgical resection margin is associated with seizure-freedom outcomes in
research cohorts [CITATION NEEDED: Jacobs et al., Frauscher et al.]. [EXPERT NOTE: these
are investigational research findings; HFO-guided surgery planning is not standard of care
and requires validation in prospective studies. This output is for research and education
only and does not constitute medical advice.]

**Graph theory integration.**
Betweenness centrality identifies nodes whose removal would most disrupt the network. In
epilepsy network research, the "hub hypothesis" posits that the seizure onset zone functions
as a network hub with high betweenness centrality in ictal functional connectivity graphs
[CITATION NEEDED: Khambhati et al., Epilepsia; van Mierlo et al.]. If full cortical TF maps
are used to compute vertex-level connectivity, betweenness centrality can be computed for
every cortical vertex, yielding a spatial map of network hubs. [EXPERT NOTE: the hub
hypothesis has variable replication across centers and patient populations; it should be
treated as a research hypothesis, not an established clinical tool].

---

## Key Connectivity Concepts Introduced

### Coherence
- **Formula:** Cxy(f) = |Sxy(f)|² / (Sxx(f) · Syy(f))
  where Sxy(f) = ⟨TF_x(t,f) · TF_y*(t,f)⟩_t is the cross-spectrum.
- **Range:** [0, 1]. Value of 1 = perfect linear synchrony; 0 = no linear relationship.
- **Assumptions:** Linearity, stationarity over the estimation window, sufficient data
  (minimum ~5 cycles per frequency per trial for stable estimates).
- **Limitations:** Volume conduction inflates coherence for electrodes sharing a common
  source. Common reference problem: electrodes sharing a reference appear coherent at all
  frequencies. Does not distinguish direct from indirect coupling (mediated by a common driver).
- **Epilepsy use:** Ictal coherence matrices in research studies show increased gamma-band
  coherence between SOZ and early propagation zones; used to define seizure network boundaries
  [CITATION NEEDED].

### Imaginary Coherence
- **Formula:** IC(f) = Im(Sxy(f)) / √(Sxx(f) · Syy(f))
- **Range:** [−1, 1]. Immune to zero-lag coupling from volume conduction.
- **Limitations:** Insensitive to genuine zero-lag coupling (e.g., bilateral synchronous
  spike-wave discharges which may have true near-zero-lag synchrony).
- **Epilepsy use:** Preferred over full coherence for scalp EEG epilepsy network analysis
  to avoid volume conduction confounds.

### Phase-Locking Value (PLV)
- **Formula:** PLV(t,f) = |⟨e^{i(φ_x(t,f) − φ_y(t,f))}⟩_trials_or_time|
- **Range:** [0, 1].
- **Assumptions:** Stationarity of phase relationship over the averaging window; sufficient
  trials or time points for stable estimation (N > 100 recommended for reliable PLV).
- **Limitations:** Volume conduction inflates PLV at zero phase lag; sensitive to amplitude
  (high-amplitude events can dominate the average); sample-size dependent bias (PLV overestimates
  with small N).
- **Epilepsy use:** Research suggests elevated theta/alpha PLV between frontal regions and
  SOZ during interictal state in temporal lobe epilepsy [CITATION NEEDED].

### Phase-Lag Index (PLI) and Weighted PLI (wPLI)
- **Formula:** PLI = |⟨sign(Im(Sxy(t,f)))⟩_t|;
  wPLI = |⟨|Im(Sxy(t,f))| · sign(Im(Sxy(t,f)))⟩_t| / ⟨|Im(Sxy(t,f))|⟩_t
- **Range:** [0, 1]. Immune to zero-lag coupling from volume conduction.
- **Limitations:** PLI is discontinuous at zero phase lag (hard thresholding); wPLI is a
  smoother and less biased estimator, preferred for large N. Both are insensitive to
  genuinely zero-lag interactions.
- **Epilepsy use:** wPLI is used in research to characterize resting-state network
  alterations in epilepsy without volume conduction confound.

### Amplitude Envelope Correlation (AEC)
- **Formula:** AEC(x,y,f_band) = Pearson(|z_x(t)|, |z_y(t)|)
  where z(t) is the analytic signal from bandpass + Hilbert.
- **Range:** [−1, 1] (Pearson correlation).
- **Assumptions:** Amplitude envelopes reflect genuine co-modulation of oscillatory power,
  not just broadband power fluctuations; requires narrow-band filtering.
- **Limitations:** Sensitive to broadband power co-modulation (artifactual sources); leakage
  correction (orthogonalization) is recommended. Less temporally precise than phase measures.
- **Epilepsy use:** AEC in gamma band used to map resting-state network alterations in
  drug-resistant epilepsy [CITATION NEEDED].

### Phase-Amplitude Coupling (PAC)
- **Formula (Modulation Index, Tort et al.):**
  MI = KL_divergence(phase_distribution, uniform_distribution) / log(N_bins)
  where the phase distribution is: p(φ_low) = mean(A_high(t) | φ_low(t) ∈ bin)
  normalized to sum to 1.
  Computed using phase of low-frequency band (e.g., theta 4–8 Hz, from Hilbert or Morlet)
  and amplitude of high-frequency band (e.g., gamma 30–80 Hz, HFO 80–250 Hz).
- **Range:** [0, 1] for MI. 0 = no coupling; higher = stronger modulation.
- **Assumptions:** Sufficient data to populate phase bins reliably (typically >30 s of data);
  stationarity of coupling; narrow-band signals for both low- and high-frequency components.
- **Limitations:** Highly sensitive to artifact and SNR; sharp transients (spikes, IEDs) can
  produce spurious PAC by generating cross-frequency power correlations via spectral spreading.
  Requires surrogate testing (time-shifted or trial-shuffled surrogates) to establish
  statistical significance. Morlet/Hilbert decompositions must use appropriate parameters for
  each frequency range independently.
- **Epilepsy use:** Research suggests that PAC between theta/alpha phase and gamma/HFO
  amplitude is elevated in epileptogenic tissue compared to non-epileptogenic tissue in SEEG
  recordings [CITATION NEEDED: Weiss et al., Journal of Neuroscience; Frauscher et al.].
  PAC may serve as a marker of epileptogenicity for contacts with few or no visible IEDs.
  [EXPERT NOTE: PAC analysis is highly sensitive to artifact and SNR; IED-related spectral
  spreading can produce spurious PAC — strict artifact rejection is mandatory before
  interpreting PAC as a connectivity measure].

### Inter-Trial Coherence (ITC) / Phase-Locking Factor
- **Formula:** ITC(t,f) = |⟨TF_trial(t,f) / |TF_trial(t,f)|⟩_N_trials|
- **Range:** [0, 1]. Single-electrode phase stability metric.
- **Note:** ITC is NOT a between-electrode connectivity measure; it measures phase consistency
  at one electrode across repetitions of a stimulus. It relates to evoked activity (high ITC =
  strong evoked response at that time-frequency).
- **Epilepsy use:** ITC of IED-locked gamma activity can quantify the reliability of
  IED-associated high-frequency network recruitment [CITATION NEEDED].

---

## Cross-Frequency Coupling in Epilepsy Networks

Cross-frequency coupling (CFC) refers to statistical dependencies between oscillations at
different frequencies. The most clinically studied form in epilepsy research is Phase-Amplitude
Coupling (PAC), but other forms are described:

| CFC Type | Definition | Epilepsy Relevance |
|---|---|---|
| PAC | Low-freq phase modulates high-freq amplitude | Research suggests marks epileptogenic tissue; theta-gamma and alpha-HFO most studied |
| Phase-Phase Coupling (PPC) | Phase of one freq locks to phase of another (n:m locking) | Research in absence epilepsy spike-wave complexes |
| Amplitude-Amplitude Coupling (AAC) | Co-modulation of amplitudes at two frequencies | Less studied in epilepsy; may reflect co-activation of broadband power |
| Frequency-frequency coherence | Cross-spectrum between instantaneous frequencies | Rarely used clinically |

**PAC in the seizure network context.**
The Morlet wavelet and Hilbert transform methods from Tutorial 24 provide the spectral
components needed for PAC computation:

1. Extract low-frequency (e.g., theta 4–8 Hz) instantaneous phase: φ_low(t) from Hilbert
   or Morlet angle.
2. Extract high-frequency (e.g., gamma 60–80 Hz, HFO 80–250 Hz) instantaneous amplitude:
   A_high(t) from Hilbert or Morlet magnitude.
3. Compute coupling via MI, MVL (Mean Vector Length), or GLM-based methods.

Research suggests that in SEEG recordings, contacts within the putative seizure onset zone
show significantly higher theta-HFO PAC than contacts outside the SOZ, particularly during
interictal periods when spontaneous HFO rates are elevated [CITATION NEEDED: Weiss SA et al.,
2016; Frauscher B et al.]. [EXPERT NOTE: this finding has not been replicated uniformly
across all epilepsy centers and patient populations; it should be treated as an investigational
biomarker].

**Practical cautions for PAC computation.**
- IEDs produce broadband high-frequency spectral splatter that mimics HFO amplitude
  modulation. PAC analyses must either reject epochs containing IEDs or demonstrate that
  PAC survives after IED removal.
- The 1/f spectral shape means that even noise can produce apparent PAC if low-frequency
  power fluctuations co-modulate the noise floor. Robust PAC analysis requires surrogate
  distributions from at least 200 time-shifted surrogates.
- Harmonic relationships between frequencies (e.g., 10 Hz and 40 Hz as the 4th harmonic)
  can produce spurious PAC. Check for harmonic artifacts by examining whether PAC appears
  at non-harmonic frequency pairs as well.

---

## Multimodal Connectivity Integration Notes

### Functional-Structural Connectivity Integration

The source-level TF analysis introduced in Tutorial 24 (Step 6) provides the functional
connectivity layer. Structural connectivity from diffusion MRI tractography (FA-weighted
streamline counts between parcels) provides the anatomical constraint layer. Integration
approaches:

1. **Structure-function coupling:** Pearson correlation between the structural connectivity
   matrix (SC) and the functional connectivity matrix (FC) computed from AEC or coherence.
   High SC-FC coupling indicates that functional connectivity follows white matter anatomy.
   In epilepsy, research suggests reduced SC-FC coupling in the ipsilateral temporal network
   of temporal lobe epilepsy patients compared to controls [CITATION NEEDED].

2. **Structural constraint on functional connectivity interpretation:** An edge in the
   functional connectivity graph that lacks a corresponding structural connection (i.e., no
   tractography streamlines between those two parcels) may reflect indirect functional
   coupling (mediated by a relay node) or volume conduction artifact. Direct functional-only
   edges (without structural substrate) warrant additional scrutiny.

3. **Graph overlay:** Hub nodes identified from functional connectivity (high betweenness
   centrality in gamma-band connectivity graph) can be overlaid on structural hub maps
   (high degree in the structural connectome) to identify multimodal network hubs. Research
   suggests that regions with concordant structural and functional hub status may represent
   particularly important nodes in epilepsy network maintenance [EXPERT NOTE: this is a
   theoretical framework with limited direct empirical validation in epilepsy populations].

### Time-Frequency Analysis → Connectivity Pipeline Summary

```
Tutorial 24 output                  → Connectivity input
─────────────────────────────────────────────────────────
Complex Morlet TF coefficients       → PLV, Coherence, Imaginary Coherence
  (Measure = None)                   → PAC (cross-frequency)
                                     → Inter-Trial Coherence
                                     
Hilbert analytic signal z(t)         → AEC (amplitude correlation)
  (bandpass + Hilbert)               → PLV in defined band
                                     → PAC (phase from low band,
                                            amplitude from high band)
                                            
Source scout TF (Step 6)             → Source-space connectivity matrix
                                     → Functional connectivity graph
                                     → Graph theory metrics (degree,
                                       betweenness, clustering, path length)
                                       
HFO power maps (Steps 4, 6)          → Node-level epileptogenicity feature
  (ripple, fast ripple bands)        → Input to hub detection / SOZ
                                       prediction (research only)
```

---

## Summary of Limitations Across All Metrics

| Metric | Primary Limitation | Epilepsy-Specific Caveat |
|---|---|---|
| Coherence | Volume conduction; common reference inflation | Spurious interhemispheric coherence from bilateral IEDs |
| Imaginary coherence | Insensitive to true zero-lag coupling | Misses bilateral synchronous spike-wave coupling |
| PLV | Volume conduction; small-N bias | IED-triggered phase resets inflate PLV |
| PLI / wPLI | Insensitive to zero-lag | Reduced sensitivity to near-zero-lag SOZ coupling |
| AEC | Broadband power co-modulation; leakage | HFO amplitude contamination from spikes |
| PAC | IED spectral splatter; harmonic artifacts | Requires strict IED rejection; surrogate testing mandatory |
| ITC | Single-electrode only; not connectivity | Evoked vs. induced confound |
| Graph metrics | Threshold dependence; density assumptions | Graph topology changes with SOZ concordance [investigational] |

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
All claims regarding surgery outcome prediction or drug-resistance classification are
investigational research findings and must not be used for clinical decision-making.
All clinical interpretations require integration with full clinical evaluation by a
qualified multidisciplinary epilepsy team.
