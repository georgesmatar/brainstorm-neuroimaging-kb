---
agent: connectivity-expert
source_tutorial: artifactsdetect
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/ArtifactsDetect
tutorial_number: 12
enriched_at: 2026-05-05T00:00:00Z
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 12 — Artifact Detection

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.

---

## Connectivity Analysis Context

Tutorial 12 does not itself compute any connectivity metric. Its subject is the automated
detection and classification of physiological artifacts — cardiac, ocular, muscular, and
movement-related — in continuous MEG and EEG recordings.

From a connectivity analysis perspective, this tutorial occupies a critical upstream position in
the analysis pipeline. Every connectivity metric computed downstream — coherence, Phase-Locking
Value (PLV), Phase-Lag Index (PLI), Granger causality, Partial Directed Coherence (PDC),
Phase-Amplitude Coupling (PAC), Amplitude Envelope Correlation (AEC) — is directly vulnerable
to contamination by the artifact types that this tutorial teaches researchers to detect.
Artifact detection is therefore not a peripheral preprocessing concern; it is a prerequisite for
the validity of all subsequent connectivity estimates.

The three principal artifact-connectivity interactions covered in this enrichment are:

1. **Cardiac artifact and spurious phase synchrony**: the heartbeat artifact produces a
   stereotyped, spectrally broadband, quasi-periodic signal that inflates connectivity estimates
   at heart rate and its harmonics across all sensor pairs simultaneously.
2. **Blink artifact and frontal connectivity distortion**: large-amplitude blink artifacts
   create transient but powerful common-mode frontal signals that inflate apparent synchrony
   between any two sensors with significant frontal projection.
3. **Interictal epileptiform discharge (IED) interaction with connectivity estimation**: IEDs
   are high-amplitude, short-duration transients that, if not flagged, produce artifactual
   apparent connectivity during the epochs that contain them — this is the inverse problem
   to artifact removal, where a genuine brain event must be handled carefully.

---

## Step-by-Step Expert Notes

### Step 1: Visual Identification of Artifacts

**Connectivity perspective:** Visual inspection of ECG, EOG, and MEG channels establishes the
ground truth for artifact morphology prior to automated detection. From a connectivity
standpoint, the key observation at this step is the spatial propagation pattern of each
artifact type across MEG sensors. The cardiac artifact appears across virtually all MEG sensors
simultaneously, with a spatial topography determined by the cardiac dipole orientation relative
to the sensor array. This simultaneous co-activation of many sensor pairs is precisely the
mechanism by which the cardiac artifact inflates connectivity estimates: when a common signal
source (the heart) projects to all sensors, any bivariate connectivity measure between any two
of those sensors will reflect the shared artifact signal rather than genuine neural coupling.

**Volume conduction and common-reference note:** Although this tutorial uses MEG (which does
not suffer from the electrode reference problem), the principle extends directly to EEG/SEEG.
In EEG, the cardiac artifact is conducted through the scalp and tissues to all electrodes,
creating a spatially distributed common-mode contaminant. Using a linked-mastoid or average
reference does not remove this artifact and may actually spread it further.

**Epilepsy network application:** In SEEG epilepsy recordings, visual inspection of the raw
trace at this stage is also the primary opportunity to identify whether any artifact events
co-occur with interictal discharges. An IED occurring simultaneously with a heartbeat artifact
creates a composite waveform that automated detection will handle unreliably. The clinician's
visual ground truth at this step informs the more complex decisions required downstream.

**Graph theory integration:** Not applicable at this step. Graph construction requires clean
connectivity matrices; this step is upstream of graph construction.

---

### Step 2: Detect Heartbeats

**Connectivity perspective:** The cardiac artifact is the single most consequential
physiological contaminant for connectivity estimation in MEG and EEG. Its effect on
connectivity metrics is mechanistically well-understood and quantitatively significant.

The cardiac artifact generates a broadband electromagnetic signal that propagates from the
cardiac dipole to all sensors. Because this propagation is simultaneous (at the timescale
of neural oscillations), it introduces a zero-lag or near-zero-lag common signal across all
channel pairs. The effect on specific connectivity metrics is as follows:

- **Coherence Cxy(f) = |Sxy(f)|^2 / (Sxx(f) * Syy(f)):** The cardiac artifact adds a
  correlated component to the cross-spectrum Sxy(f) at the heart rate frequency (~1.3 Hz
  at 77 bpm) and its harmonics (~2.6, ~3.9, ~5.2 Hz, etc.). This inflates coherence at
  these specific frequencies across all sensor pairs, creating spurious connectivity peaks
  that can be mistaken for neural delta or theta band synchrony. [EXPERT NOTE: A commonly
  observed artifact signature in coherence maps from uncleaned MEG data is a peak at ~1.3 Hz
  present in all long-distance sensor pairs simultaneously. This is a red-flag indicator of
  residual cardiac contamination.]

- **Phase-Locking Value (PLV):** The cardiac artifact is quasi-periodic with a stable
  inter-beat interval at rest (~780 ms at 77 bpm). Any two sensors receiving the cardiac
  artifact will therefore have a consistent phase relationship at the heart rate frequency,
  producing PLV values near 1.0 at ~1.3 Hz across all sensor pairs. Research studies that
  report strong delta-band PLV without cardiac artifact removal should be interpreted with
  caution. [UNCERTAIN: the exact magnitude of PLV inflation from residual cardiac artifact
  depends on the signal-to-noise ratio of the cardiac artifact relative to the neural signal
  of interest and has not been systematically quantified in the published connectivity
  literature to the knowledge of this agent.]

- **Phase-Lag Index (PLI) and wPLI:** PLI and wPLI are designed to be immune to zero-lag
  interactions, which provides partial protection against volume-conducted artifacts. However,
  the cardiac artifact, as measured at MEG sensors, is not strictly zero-lag — different
  sensors are at different distances and orientations relative to the cardiac dipole, and the
  cardiac signal itself has a short but non-zero conduction velocity through tissues. This
  means PLI and wPLI are not fully immune to cardiac artifact contamination.
  [EXPERT NOTE: PLI/wPLI resistance to cardiac artifact is an active area of methodological
  debate. They provide reduced but not eliminated sensitivity to cardiac contamination.]

- **Granger causality and PDC/DTF:** Directed measures based on multivariate autoregressive
  (MVAR) models are sensitive to any highly predictable common-mode signal. The cardiac
  artifact, being the most predictable signal in a typical resting-state MEG recording, will
  strongly bias MVAR model coefficients if not removed. Residual cardiac artifact in MVAR
  models leads to false apparent directed influence between sensors that receive different
  projections of the same cardiac dipole.

- **Amplitude Envelope Correlation (AEC):** AEC correlates the amplitude envelopes of band-
  limited signals. The cardiac artifact produces a large-amplitude envelope modulation at
  the heart rate and its harmonics. In any frequency band that overlaps with cardiac harmonics
  (delta, and to a lesser extent theta), AEC will be inflated by residual cardiac artifact.

**Clinical detection rationale:** The tutorial reports 464 heartbeat events in 360 seconds
(77 bpm average). At this rate, one heartbeat occurs every ~780 ms. For connectivity analysis
based on epoching around task events, any epoch shorter than ~800 ms is virtually guaranteed
to contain at least one heartbeat artifact, making cardiac artifact removal indispensable for
short-epoch paradigms common in epilepsy research (e.g., peri-ictal connectivity windows).

**Epilepsy network application:** Research suggests that ictal and interictal connectivity
patterns in epilepsy are often studied in the delta (1–4 Hz) and theta (4–8 Hz) bands, which
directly overlap with the cardiac fundamental and its first two harmonics. Cardiac artifact
removal is therefore not optional for epilepsy connectivity research — it is required for the
results to be interpretable. Studies examining seizure-onset-zone connectivity using delta-band
coherence or PLV that do not report cardiac artifact removal should be treated as
methodologically suspect. [CITATION NEEDED: systematic analysis of cardiac artifact impact
on delta-band connectivity in epilepsy MEG literature.]

---

### Step 3: Detect Eye Blinks

**Connectivity perspective:** Blink artifacts have a different spatial distribution from
cardiac artifacts. They project strongly to frontal sensors and have negligible projection
to occipital or temporal sensors in MEG. In EEG, blink propagation through the scalp is
broader. The connectivity consequence is therefore not global (as with cardiac) but
preferentially affects frontal-frontal and frontal-temporal channel pairs.

- **Coherence and PLV:** Blink artifacts generate high-amplitude, low-frequency deflections
  (predominantly <10 Hz) with a duration of approximately 150–400 ms. Their projection to
  frontal sensor pairs creates spurious frontal coherence and PLV in the delta and theta bands
  during blink epochs. Because blinks have a variable inter-blink interval, they do not create
  a systematic spectral peak at a fixed frequency (unlike cardiac artifacts), but they do
  inflate broadband low-frequency coherence in frontal channels when blink rate is high.

- **Phase-Amplitude Coupling (PAC):** Blink artifacts are particularly insidious for PAC
  estimation. The slow (delta/theta) component of the blink artifact can act as a false "phase"
  carrier, and the sharp onset and offset of the blink can contribute high-frequency amplitude
  content that appears phase-locked to the slow blink wave. This can produce spurious frontal
  PAC signatures that resemble theta-gamma coupling. [EXPERT NOTE: PAC analysis is highly
  sensitive to transient high-amplitude artifacts. Even a small number of undetected blink
  events can substantially inflate modulation index estimates in frontal regions. This is
  especially problematic because frontal theta-gamma PAC is itself a topic of scientific
  interest in epilepsy and cognitive neuroscience.]

**Epilepsy network application:** In scalp EEG epilepsy studies, unremoved frontal blink
artifacts are a known source of false frontal "spike" detections in automated IED detection
algorithms. Beyond spike detection, blink artifacts can create the appearance of elevated
frontal connectivity with temporal regions — a connectivity pattern that can resemble genuine
fronto-temporal epileptic networks. The 15 blink events detected in run #01 over 360 seconds
represents a relatively low blink rate (~2.5/minute), but even this is sufficient to
contaminate connectivity estimates if blink-contaminated epochs are not excluded or cleaned.

**Volume conduction and reference note:** In scalp EEG with a linked or average reference,
blink artifact contamination extends much further across the scalp than in MEG. In SEEG,
blink artifacts are generally not a concern for depth electrodes far from the orbits, but
electrodes in the orbitofrontal cortex or mesial frontal regions can show blink artifact
contamination.

---

### Step 4: Remove Simultaneous Blink and Heartbeat Events

**Connectivity perspective:** This step is directly relevant to the quality of the SSP
spatial filters that will subsequently be used to clean the data. From a connectivity
perspective, the concern is that if a cardiac SSP component is estimated from a training set
that contains composite cardiac+blink events, the resulting spatial filter will be a mixture
of the two artifact topographies. This mixed filter will then incompletely remove both
artifacts and may introduce distortions in the genuine neural signal.

The mathematical criterion — removing cardiac events where |t_cardiac - t_blink| < 250 ms —
is conservative by the standards of event-related analysis but appropriate given that:
(a) the cardiac artifact epoch for SSP is typically ±300–500 ms around the R-peak; and
(b) a blink occurring within 250 ms can overlap substantially with the cardiac artifact epoch.

**Connectivity implication:** Incomplete removal of composite artifact events from the SSP
training set produces a spatial filter with suboptimal artifact rejection. Suboptimal cardiac
artifact rejection leaves residual cardiac-correlated signal in the cleaned data, which
propagates directly into spurious connectivity estimates as described in Step 2 above. The
250 ms temporal exclusion criterion is therefore, indirectly, a parameter that affects the
quality of downstream connectivity analysis. [UNCERTAIN: the 250 ms value appears to be a
heuristic choice based on Brainstorm documentation; no systematic optimization of this
parameter for connectivity analysis quality has been identified in the literature.]

---

### Step 5: Batch Processing (Run 02)

**Connectivity perspective:** Methodological consistency across recording runs is a fundamental
requirement for multi-session or multi-run connectivity studies. If artifact detection
parameters are tuned differently for different runs, the residual artifact levels after
cleaning will differ, introducing a session-level confound into connectivity estimates.

For connectivity analysis specifically, this means that any observed difference in
inter-run connectivity cannot be unambiguously attributed to genuine neural changes versus
differences in artifact contamination level. The batch processing step enforces parameter
consistency, which is a necessary (though not sufficient) condition for cross-run connectivity
comparability.

**Epilepsy network application:** Multi-session epilepsy connectivity studies (e.g., tracking
network changes before and after drug treatment, or comparing ictal vs. interictal sessions)
are particularly vulnerable to session-level artifact confounds. Standardized batch artifact
detection across all sessions is a prerequisite for such analyses.

---

### Step 6: Artifact Classification by Shape Correlation

**Connectivity perspective:** The shape correlation classification step (threshold: r = 0.8,
minimum 5 events per category) improves the purity of the SSP training set by separating
stereotyped artifact events from atypical ones. The underlying metric is waveform similarity
across the multi-channel sensor array — effectively a measure of spatial-temporal pattern
consistency across events.

From a connectivity standpoint, this step matters because:

1. **SSP purity affects residual artifact level:** SSP components estimated from a pure,
   morphologically consistent set of artifact events will more completely remove the artifact
   spatial pattern. Contamination of the training set with atypical events reduces the
   compactness of the SSP component, leading to less complete artifact rejection and higher
   residual artifact in connectivity-relevant frequency bands.

2. **The correlation threshold (r = 0.8) is arbitrary:** There is no principled derivation
   of this value from connectivity analysis theory. A lower threshold groups more events
   together (larger but less pure training sets); a higher threshold produces smaller, purer
   categories that may not meet the minimum event count. [UNCERTAIN: the sensitivity of
   downstream connectivity estimates to this threshold value has not been documented in the
   Brainstorm literature or in published connectivity methods papers to the knowledge of
   this agent.]

[EXPERT NOTE: The Pearson correlation used here (or a similar waveform similarity measure)
operates on the time-domain artifact waveforms, not on frequency-domain connectivity metrics.
There is no direct mathematical relationship between this waveform similarity threshold and
the degree of connectivity bias reduction achieved downstream. The connection is indirect:
purer training sets produce better SSP filters, which produce cleaner data, which produces
less biased connectivity estimates.]

---

### Step 7: Custom Threshold-Based Detection

**Connectivity perspective:** The generic threshold-based detection process has a specific
and important application in connectivity research that the tutorial does not explicitly
address: the detection of interictal epileptiform discharges (IEDs).

**IED-artifact interaction with connectivity estimation** is one of the most complex
methodological challenges in epilepsy connectivity research, and it deserves detailed
treatment here:

IEDs are genuine brain events (not artifacts in the traditional sense), but they create
specific problems for connectivity estimation:

1. **IEDs as spurious connectivity drivers:** An IED propagating from a seizure onset zone
   (SOZ) to surrounding tissue creates a transient, stereotyped voltage deflection that
   propagates rapidly across a network of electrodes. If connectivity is estimated from
   epochs that contain IEDs, the IED propagation pattern will dominate the connectivity
   matrix. The apparent connectivity will reflect IED propagation topology rather than
   background (resting-state or task-related) functional connectivity. Studies that aim to
   characterize "interictal functional connectivity" must decide explicitly whether IED-
   containing epochs are included or excluded. Both choices are defensible but must be
   documented.

2. **IEDs as genuine connectivity signal:** Conversely, some research approaches
   deliberately study IED-associated connectivity as a measure of epileptogenic network
   structure. The propagation pattern of IEDs (quantifiable with directed measures such as
   PDC or Granger causality applied to IED-locked epochs) has been proposed as a marker of
   the SOZ and early propagation zone. [CITATION NEEDED: systematic validation of IED-locked
   directed connectivity as a SOZ marker.] [EXPERT NOTE: IED-locked connectivity and
   background connectivity answer fundamentally different scientific questions; mixing epochs
   that contain IEDs with epochs that do not contaminates both estimates.]

3. **Threshold parameters for IED detection vs. artifact detection:** The tutorial
   recommends frequency bands of 1.5–15 Hz (EOG-type) and 10–40 Hz (ECG-type) for generic
   threshold detection. For IED detection in SEEG or scalp EEG, a broadband filter of
   approximately 0.5–70 Hz is more appropriate, capturing both the slow wave and the spike
   component. The threshold will need calibration to the specific recording — typical
   spike amplitudes in SEEG are in the hundreds of microvolts to millivolts range, which
   requires careful threshold setting relative to the background signal level. The tutorial
   source itself acknowledges that custom detection "can be adapted for detecting epileptic
   spikes" with appropriate parameters, while recommending purpose-built tools.

4. **High-frequency oscillations (HFOs) and PAC:** HFOs (ripples: 80–250 Hz; fast ripples:
   250–500 Hz) are brief, high-frequency transients associated with epileptogenic tissue.
   They are detectable in principle by the generic threshold method applied in the appropriate
   frequency band, though specialized HFO detection algorithms are preferred.
   For PAC analysis specifically, HFOs embedded in ongoing oscillations create the
   appearance of low-frequency-phase to high-frequency-amplitude coupling — the defining
   signature of PAC. If HFOs are pathological events rather than sustained oscillations,
   this apparent PAC is an artifact of the analysis window containing episodic HFO bursts.
   [EXPERT NOTE: the relationship between HFOs detected by threshold methods and PAC
   estimates is methodologically complex and the field has not converged on standard
   practices for handling this interaction.]

**Mathematical basis of threshold detection for connectivity pre-processing:**
The z-score thresholding operation — detect if |x_filtered(t)| > N * std(x_filtered) —
identifies time points where the filtered signal amplitude is statistically extreme relative
to the recording-wide distribution. The implicit assumption is that the recording-wide
distribution approximates a Gaussian null distribution representing artifact-free signal.
In epilepsy recordings with frequent IEDs or ictal activity, this assumption is violated:
the IED amplitude distribution is non-Gaussian, and the recording-wide standard deviation
is inflated by IED and artifact events. Using MAD rather than standard deviation as the
threshold basis is more robust in this context, as the tutorial Step 9 notes.

---

### Step 8: Troubleshooting Failed Detection

**Connectivity perspective:** Detection failures have direct consequences for connectivity
analysis quality. If heartbeat detection fails and returns zero events, the recording will
enter the connectivity pipeline with unmitigated cardiac artifact. If the threshold is set
too low and returns excessive events, subsequent SSP cleaning may over-correct and suppress
genuine neural signals.

The recommended response — manual marking as fallback — is methodologically valid but
introduces operator variability. In a multi-subject connectivity study, inconsistent manual
marking across subjects introduces subject-level artifact level variability that can
masquerade as genuine between-subject connectivity differences.

[EXPERT NOTE: For large-scale connectivity studies, it is best practice to document the
detection method (automated vs. manual fallback) and the final event count for each recording
as study metadata. This allows post-hoc sensitivity analysis to determine whether the
connectivity results are driven by subjects with poor artifact detection quality.]

---

### Step 9: Other Detection Processes

**Connectivity perspective:** The additional detection processes described here — analog
trigger detection, amplitude threshold events, gradient threshold events, bad channel
detection, movement detection — all serve the same downstream function of identifying epochs
or channels that should be excluded from connectivity analysis.

**Gradient thresholding and connectivity:** The gradient measure G(t) = |x(t+1) - x(t)| / dt
is particularly useful for detecting electrode pops and cable movement artifacts, which
produce step-function or spike-function discontinuities. These ultra-brief, wideband artifacts
are especially damaging for spectral connectivity estimation because the Fourier transform
of a step function or impulse contains energy at all frequencies. A single undetected
electrode pop in a 10-minute recording can inflate broadband connectivity estimates for that
channel pair across all frequencies.

**Movement detection and connectivity:** MEG head movement introduces a time-varying
transformation between the neural sources and the sensor array. If head position changes
substantially during a recording, the spatial projection of each source to each sensor
changes, causing time-varying apparent connectivity even in the absence of genuine neural
connectivity changes. Movement detection is therefore a prerequisite for stationarity
assumptions underlying most connectivity estimation methods.

**Amplitude thresholding and epileptic spikes:** As the tutorial source correctly cautions,
amplitude thresholding must be carefully calibrated in epilepsy recordings to avoid flagging
genuine epileptic spikes as artifacts. This is particularly important for connectivity
analysis because:
(a) if all IED-containing epochs are removed, the remaining data may not represent the
    epileptic network state that is the primary scientific target; and
(b) if IED-containing epochs are included, the connectivity estimate reflects IED
    propagation rather than background connectivity.
There is no universally correct approach; the choice must be driven by the specific scientific
question. [EXPERT NOTE: Some connectivity research groups use two parallel analysis streams —
one with IED epochs excluded (background connectivity) and one with IED-locked epochs (IED
network connectivity) — and report both. This approach is more informative but also more
computationally demanding.]

---

## Key Connectivity Concepts Introduced

| Concept | Formula | Key Limitation | Epilepsy Connectivity Relevance |
|---|---|---|---|
| Cardiac artifact in coherence | Inflates Cxy(f) at ~1.3 Hz and harmonics | Affects all sensor pairs simultaneously; overlaps with delta/theta bands | Spurious delta-band coherence elevation in epilepsy MEG/EEG if uncorrected |
| Cardiac artifact in PLV | PLV ~ 1.0 at ~1.3 Hz for all pairs | Mimics strong neural phase synchrony; not immune to PLI/wPLI correction | False apparent synchrony in delta band; masks genuine interictal networks |
| Blink artifact in PAC | False theta-phase to high-frequency-amplitude coupling in frontal channels | Even rare blink events substantially inflate modulation index | Can mimic frontal theta-gamma PAC reported in epilepsy cognitive studies |
| IED-artifact interaction | IED propagation dominates connectivity matrix in IED-containing epochs | Inclusion/exclusion of IEDs changes what connectivity represents | Critical decision point for epilepsy connectivity studies; both choices defensible |
| Gradient artifact in spectral connectivity | Step/impulse functions contribute energy at all frequencies | A single electrode pop inflates broadband connectivity for that channel pair | Channel-level quality control essential before connectivity pipeline |
| MAD-based thresholding | MAD = median(|xi - median(x)|) | More robust than std in non-Gaussian distributions | Preferred for epilepsy recordings where IED amplitude inflates recording-wide std |

---

## Multimodal Connectivity Integration Notes

**Functional-structural connectivity integration requires clean functional data:** Structural
connectivity from diffusion MRI tractography provides an anatomical prior for expected
functional connections. When functional connectivity is inflated by cardiac or blink artifacts,
functional-structural correlations will be attenuated or distorted. Artifact detection and
removal is therefore a prerequisite step before any functional-structural connectivity
comparison.

**Graph theory prerequisites:** Before constructing functional connectivity graphs (nodes:
electrodes or brain regions; edges: connectivity metric values; weights: connectivity
magnitudes), the underlying connectivity matrix must be computed from artifact-clean epochs.
Artifact-inflated connectivity matrices will produce graphs with artifactually elevated degree,
clustering coefficient, and betweenness centrality for nodes at artifact-contaminated channels.
In epilepsy hub analysis — where high betweenness centrality is used to identify putative SOZ
hubs — artifact contamination of a single channel could produce a false hub detection.

**SEEG-specific considerations:** In SEEG epilepsy recordings, the artifact landscape differs
from scalp EEG and MEG:
- Cardiac artifact is generally lower amplitude in depth electrodes (distance from heart);
  however, electrodes near cardiac vessels can show significant pulsatile artifact.
- Blink artifact is absent in electrodes distant from the orbits.
- IEDs are the dominant high-amplitude transient in SEEG recordings.
- HFOs are detectable in SEEG at sampling rates of 1000 Hz or above.
The artifact detection strategy must be adapted accordingly. The generic threshold detection
approach described in this tutorial is applicable to SEEG with appropriate frequency band and
threshold parameter selection.

[CONTENT GAP: The tutorial does not address detection of high-frequency oscillations (HFOs:
80–500 Hz) or pulsatile artifact from vascular proximity in SEEG, both of which are relevant
for SEEG-based connectivity analysis in epilepsy.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments. All interpretations
regarding epileptogenic zone localization or network characterization require integration
with full clinical evaluation by qualified epilepsy teams.
