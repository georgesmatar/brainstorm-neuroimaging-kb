---
agent: connectivity-expert
source_tutorial: badsegments
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/BadSegments
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 14 — Additional Bad Segments

## Connectivity Analysis Context

Tutorial 14 focuses on identifying and removing noisy time segments from continuous MEG/EEG
recordings before downstream analysis. From a connectivity standpoint, this tutorial sits at
the most critical preprocessing junction in the entire analysis pipeline: every connectivity
metric computed downstream — coherence, PLV, PLI, wPLI, Granger causality, PAC, AEC — will
either be trustworthy or fundamentally compromised depending on the quality of the bad segment
identification performed here.

The three core connectivity concerns this tutorial directly addresses are:

1. Artifact-driven spurious connectivity from contaminated segments that were not rejected.
2. Stationarity violations introduced by irregular data gaps after rejection.
3. Insufficient clean data duration that renders connectivity estimates statistically unreliable.

These concerns are especially acute in epilepsy patients, where pathological brain activity
(interictal epileptiform discharges, ictal periods, HFOs) coexists with the physiological
resting-state connectivity signal of interest, creating a tension between data preservation
and data quality.

---

## Step-by-Step Expert Notes

### Step 1: Manual Inspection of Recordings

**Connectivity perspective:** Manual inspection is the first line of defense against
artifact-driven false connectivity. Connectivity metrics are sensitive to amplitude outliers
in different ways. Coherence (Cxy(f) = |Sxy(f)|^2 / (Sxx(f) * Syy(f))) is computed from
cross-spectral density estimates; a single large-amplitude artifact epoch with correlated
transients across channels can inflate coherence across a broad frequency band, producing
connectivity estimates that bear no relationship to the underlying neural coupling. Phase-based
measures (PLV, PLI) are theoretically amplitude-independent but are not immune: a strong
simultaneous transient on two channels produces a consistent phase relationship that PLV and
PLI will register as synchrony even though no neural coupling exists. The amplitude envelope
correlation (AEC), by construction, is highly sensitive to large-amplitude excursions that
alter the envelope.

**Volume conduction / reference note:** Manual inspection does not directly address volume
conduction, but it does address its most extreme manifestation: when a muscle artifact or SQUID
jump contaminates multiple channels simultaneously, it creates a zero-lag, high-coherence
artefactual coupling that imaginary coherence (Im(Cxy)) is specifically designed to discount.
However, imaginary coherence assumes that residual volume conduction artifacts have zero phase
lag; a broadband artifact that simultaneously affects multiple channels but with different
propagation delays (as can occur with movement artifacts) may produce non-zero imaginary
components and evade the imaginary coherence filter. This is a key reason manual removal
remains irreplaceable even when using volume-conduction-robust metrics.

**Epilepsy network application:** In epilepsy, manual inspection must distinguish between
artifact bad segments and epileptiform activity. Interictal epileptiform discharges (IEDs)
should not be rejected as bad segments in connectivity analyses specifically targeting
epileptiform network activity. However, IEDs should be segregated from resting-state
connectivity analyses that target background brain networks. Research suggests that IEDs
alter background functional connectivity for several seconds before and after the discharge
itself (the peri-IED period), a window that may need separate handling. [UNCERTAIN: precise
duration of peri-IED connectivity contamination varies across studies and electrode types]

**Graph theory integration:** Before any graph-theoretic analysis of a connectivity matrix
(node degree, betweenness centrality, small-world index), the underlying connectivity matrix
must be computed from artifact-free data. A single contaminated epoch that inflates coherence
between two nodes can produce a spurious hub in the graph, falsely implicating a node as a
network driver.

---

### Step 2: Automatic Artifact Detection

**Connectivity perspective:** The automatic detector identifies epochs exceeding a power
threshold in two frequency bands: 1-7 Hz (movement/eye) and 40-240 Hz (muscle/sensor). From a
connectivity standpoint, both bands are high-priority targets because artifacts in these bands
contaminate connectivity estimates at adjacent frequencies through spectral leakage. A muscle
artifact in the 40-240 Hz band, for example, will elevate broadband spectral estimates and
inflate coherence in the gamma band (30-80 Hz), which is precisely the band relevant for
high-frequency synchrony studies in epilepsy. [EXPERT NOTE: Spectral leakage from artifact
epochs into connectivity estimates is rarely quantified in the epilepsy connectivity literature
and represents an underappreciated source of false positives in reported connectivity changes.]

The 40-240 Hz detection band directly overlaps with the high-frequency oscillation (HFO)
frequency range (ripples 80-250 Hz, fast ripples 250-500 Hz). This creates a fundamental
problem: the automatic detector cannot distinguish pathological HFOs — which some researchers
have proposed as markers of the epileptogenic zone — from physiological high-frequency activity
or muscle artifact. Automatic rejection of 40-240 Hz epochs in an epilepsy dataset may
systematically remove the very events of greatest clinical and scientific interest.
[EXPERT NOTE: Any automated high-frequency rejection in epilepsy data requires mandatory
manual review of every flagged epoch before marking as bad.]

**Volume conduction / reference note:** The automatic detection operates in the sensor space
and does not account for reference configuration. In average-reference or linked-mastoid-
reference EEG, a large artifact on one electrode inflates the reference and distributes that
artifact across all channels, causing many channels to be simultaneously flagged — which can
cascade into an unacceptably large fraction of data being rejected.

**Epilepsy network application:** Research on connectivity-based seizure onset zone
localization (using metrics such as the Epileptogenicity Index, EI, Bartolomei et al.)
requires clean ictal and peri-ictal recordings, not rejection of them. The automatic 1-7 Hz
and 40-240 Hz artifact detectors are intended for interictal resting-state data cleaning;
they are not appropriate tools for handling ictal segments, which require dedicated ictal
analysis workflows. [CITATION NEEDED: Bartolomei et al. Epileptogenicity Index original
publication]

**Minimum clean data duration for connectivity:** A practical requirement that the automatic
detector indirectly governs is whether sufficient clean data remains after rejection for
reliable connectivity estimation. Coherence estimated from N_seg non-overlapping segments of
length T seconds has a chi-squared distribution with 2*N_seg degrees of freedom; statistical
reliability requires a minimum of approximately 10-20 independent segments for narrow-band
coherence estimates. For a frequency resolution of delta_f Hz, the required minimum data
duration is:

    T_min = N_seg / delta_f

For example, with delta_f = 1 Hz frequency resolution and N_seg = 20 segments, T_min = 20
seconds. With delta_f = 0.5 Hz (finer resolution) and N_seg = 20, T_min = 40 seconds.
For connectivity analyses requiring high spectral resolution (e.g., distinguishing alpha
sub-bands at 8-12 Hz with 0.1 Hz resolution), the minimum duration requirement scales to
several minutes of clean continuous data. [UNCERTAIN: published consensus on minimum duration
for EEG/MEG connectivity analysis does not exist; these figures are derived from statistical
sampling theory and commonly cited in the resting-state fMRI literature but less formally
established for EEG]

---

### Step 3: Marking Detected Events as Bad Segments

**Connectivity perspective:** The act of marking segments as bad introduces non-contiguous
data gaps into what was a continuous recording. This has a direct consequence for the
stationarity assumption underlying all linear connectivity methods.

Coherence, PLV, and Granger causality all assume (in their standard formulations) that the
process generating the data is wide-sense stationary: that mean and covariance structure do
not change over time. A continuous recording from which scattered bad segments have been
removed is no longer a single stationary realization — it is a concatenation of short,
non-contiguous windows. If these windows are treated as a single continuous signal and
subjected to spectral estimation via FFT or multitaper methods, the segment boundaries
introduce artificial discontinuities that generate spectral edge artifacts and can produce
spurious broadband coherence.

The correct approach for connectivity estimation after bad segment rejection is to:
1. Treat each clean segment as an independent epoch.
2. Compute cross-spectral density (or other connectivity estimates) within each clean epoch.
3. Average connectivity estimates across epochs (never concatenate and FFT across
   boundaries).

[EXPERT NOTE: Brainstorm's connectivity pipeline handles this correctly when epochs are
properly defined, but the user must be vigilant that the epoching step respects bad segment
boundaries. If continuous-mode connectivity analysis is selected, artifact contamination at
segment boundaries is a real risk.]

The 1-second time resolution of automatic detection means that each detected event causes
rejection of at least 1 second of data. In recordings with many scattered artifacts — common
in active epilepsy patients — this can result in fragmentation into many very short clean
windows, each insufficient for reliable connectivity estimation. A recording with 30% of data
marked as bad in 1-second blocks spread throughout a 5-minute session may yield only windows
of 3-8 seconds between artifacts, each too short for reliable spectral coherence estimation
at sub-1 Hz frequency resolution.

**Epilepsy network application:** Epilepsy patients systematically lose more data to bad
segment rejection than healthy controls for several reasons:
- Higher IED rate contaminates surrounding periods.
- Movement artifacts from seizure-related or medication-related motor activity.
- Dental or metal implant artifacts (particularly in SEEG patients with depth electrodes).
- Post-ictal recording artifacts from muscle or movement during postictal period.

[EXPERT NOTE: The differential data loss between epilepsy patients and controls is a
confound in case-control connectivity studies. If patients retain 60% of data and controls
retain 90%, group-level connectivity differences may partly reflect differences in the amount
of data used to estimate connectivity, not true differences in neural coupling. This confound
is rarely reported in the literature.] [UNCERTAIN: quantitative impact of differential data
retention on group-level connectivity comparisons has not been systematically studied in
MEG/EEG epilepsy research to the knowledge of this agent]

---

### Step 4: Advanced Saccade SSP Projector Application

**Connectivity perspective:** SSP (Signal Space Projection) for saccade removal represents
a fundamentally different approach to data quality management for connectivity analysis
compared to bad segment rejection. Rather than removing time, SSP removes a spatial
component. The mathematical operation is:

    P = I - V * V^T

where V is the matrix of artifact eigenvectors and P is the projection operator that removes
the artifact subspace from the data.

For connectivity analysis, SSP has important implications. By projecting out the saccade
subspace, the effective rank of the data is reduced by the number of SSP components applied.
This rank reduction affects connectivity estimation in sensor space: if two electrodes had
connectivity driven partly through the artifact subspace, that component of their interaction
is eliminated. For source-space connectivity, SSP-cleaned data that undergoes beamforming
or minimum-norm source estimation carries the projection into the source space, and the
effective degrees of freedom of the source-space connectivity estimates are reduced.

The benefit for connectivity is clear: SSP retains more continuous data than bad segment
rejection, which is critical for connectivity estimation that requires long data epochs. A
recording from which 200 saccade-related 1-second bad segments have been removed loses
approximately 200 seconds of data; an SSP projector that cleans those same saccades retains
the full duration.

**Volume conduction / reference note:** SSP projectors remove a spatial direction, not a
temporal segment. This means that the removed spatial component is permanently absent from all
analyses. If the saccade topography overlaps substantially with a neural source of interest
(e.g., frontal alpha or theta sources), the SSP projector will attenuate genuine connectivity
between frontal nodes and other regions. This is an irreversible loss that bad segment
rejection does not incur for the retained time points. There is no universally correct choice
between SSP and rejection; the decision depends on the scientific question and the spatial
overlap between artifact and signal topographies.

**Epilepsy network application:** For epilepsy patients with frequent saccades or high IED
rates where data is already scarce, SSP-based artifact cleaning is generally preferable to
bad segment rejection purely from a statistical power standpoint. However, SSP applied to
frontal sources may complicate connectivity analyses targeting frontal lobe epilepsy networks.
[EXPERT NOTE: Researchers studying frontal lobe epilepsy connectivity should verify that SSP
projectors for eye artifacts do not suppress genuine frontal source activity by examining
whether the SSP component topography matches known frontal source distributions.]

---

### Step 5: Handling Elekta-Neuromag SQUID Jumps

**Connectivity perspective:** SQUID jumps represent the most severe data quality threat for
MEG connectivity analysis. A SQUID jump introduces a step function into a single sensor's
time series. In the frequency domain, a step function has a 1/f power spectrum that elevates
power across all frequencies, inflating coherence between the affected sensor and all other
sensors that share any signal with it.

The MaxFilter/SSS interaction described in the tutorial compounds this dramatically: because
SSS decomposes the MEG field into internal and external spatial harmonics and then
reconstructs from the internal components, a single sensor step function is spread across the
entire internal harmonic basis and re-synthesized onto all sensors. After MaxFilter, the SQUID
jump manifests as a correlated step on all sensors — precisely the condition that would produce
spuriously high coherence between all channel pairs.

For directed connectivity methods (Granger causality, PDC, DTF), a SQUID jump can be
catastrophic: the step function induces a broadband spectral perturbation that invalidates
the multivariate autoregressive (MVAR) model underlying these methods. The MVAR model assumes
stationarity; a step function is a clear stationarity violation. Model selection criteria
(AIC/BIC) used to determine MVAR model order cannot account for this non-stationarity, and
the resulting directed connectivity estimates will be meaningless.

**Volume conduction / reference note:** Unlike true volume conduction (instantaneous,
zero-lag), a SQUID jump propagated through MaxFilter may exhibit non-zero phase lags across
sensors due to the spatial harmonic reconstruction, potentially producing non-zero imaginary
coherence. This means that even imaginary coherence — the standard defense against volume
conduction artifacts — may not reliably identify SQUID jump contamination as spurious. This
is a significant and underappreciated limitation. [EXPERT NOTE: For MEG connectivity analyses
from Elekta-Neuromag systems, SQUID jump detection and cleaning should be verified as
complete before computing any connectivity metric, including imaginary coherence.]

**Epilepsy network application:** Long-term MEG monitoring for epilepsy presurgical
evaluation increases SQUID jump probability due to patient movement and cumulative session
duration. In datasets spanning multiple days, SQUID jump rates can vary substantially across
sessions, introducing session-to-session variability in connectivity estimates that could be
misinterpreted as state-related or time-of-day network changes. [UNCERTAIN: systematic
characterization of SQUID jump rates and their impact on longitudinal MEG connectivity in
presurgical epilepsy monitoring has not been reviewed by this agent]

---

## Key Connectivity Concepts Introduced

| Metric / Concept | Formula / Description | Limitations | Epilepsy Use |
|---|---|---|---|
| Coherence | Cxy(f) = |Sxy(f)|^2 / (Sxx(f)*Syy(f)) | Volume conduction inflates; requires many epochs for stable estimates | Interictal network mapping; altered in seizure propagation zones |
| Imaginary Coherence | Im(Cxy(f)) — imaginary part of cross-spectrum normalized | Discounts zero-lag coupling; may not catch MaxFilter-propagated SQUID artifacts | Volume-conduction-robust alternative for MEG |
| PLV / PLI | PLV: |<e^{i(phi_x - phi_y)}>|; PLI: |<sign(Im(Cxy))>| | PLV sensitive to volume conduction; PLI/wPLI discard zero-lag | Phase synchrony in ictal/interictal networks |
| Granger Causality | Tests if X's past improves prediction of Y beyond Y's own past | Requires stationarity; violated by data gaps from bad segment rejection | Causal connectivity from SOZ to propagation zones |
| AEC | Pearson correlation of Hilbert amplitude envelopes | Sensitive to amplitude outliers from artifact epochs | Resting-state network comparisons in epilepsy vs controls |
| Spectral leakage | Power from artifact frequencies bleeds into adjacent frequency bins | Cannot be fully eliminated; bad segment rejection prevents contamination at source | Artifact epochs inflate gamma-band connectivity |
| Stationarity | Mean and covariance structure constant over time | Violated by data gaps; affects all linear connectivity methods | Must be assumed or tested before connectivity computation |

---

## Minimum Clean Data Duration Requirements for Reliable Connectivity Estimation

This topic is not addressed in Tutorial 14 but is the most direct consequence of bad segment
rejection for connectivity analysts. The following guidance is derived from statistical
sampling theory and signal processing principles.

**Coherence (frequency-domain):**
For a target frequency resolution of delta_f Hz, N_seg independent (non-overlapping) epochs
of length T_epoch seconds yield approximately 2*N_seg degrees of freedom. For a reliable
coherence estimate, N_seg >= 10-20 is typically required, yielding:

    T_min_total = N_seg * (1/delta_f)

Examples:
- delta_f = 1 Hz, N_seg = 20: T_min = 20 seconds clean data
- delta_f = 0.5 Hz, N_seg = 20: T_min = 40 seconds clean data
- delta_f = 0.1 Hz (sub-band resolution), N_seg = 20: T_min = 200 seconds clean data

[UNCERTAIN: these figures represent commonly cited rules of thumb; formal published consensus
on minimum duration for EEG/MEG spectral connectivity does not exist to the knowledge of
this agent]

**Phase-based measures (PLV, PLI, wPLI):**
PLV requires sufficient phase samples to estimate the mean resultant length reliably.
For a frequency f Hz and epoch length T seconds, approximately f*T phase samples are
available per epoch. For a stable PLV estimate, the effective number of independent phase
samples should be N >= 100-200, requiring T >= 200/f seconds per epoch or equivalent
aggregation across epochs.

**Granger Causality / MVAR:**
MVAR model fitting requires the number of time points to substantially exceed the number of
free parameters: (n_channels^2) * model_order. For 64 channels and model order 10, this
requires approximately 40,960 parameters; with a typical rule of at least 10 observations
per parameter, T_min at sampling frequency Fs requires 409,600 samples, or 409,600/Fs
seconds. At 1000 Hz, T_min = 410 seconds for robust MVAR estimation. This is rarely
achievable in epilepsy patients after bad segment rejection with 64-channel systems.
[EXPERT NOTE: This is one reason multivariate Granger causality is more commonly applied
to small ROI subsets (e.g., 5-10 source-space nodes) rather than full sensor-space data
in epilepsy MEG/EEG research.]

---

## Bad Segment Exclusion Effects on Stationarity Assumption

All standard connectivity metrics — coherence, PLV, Granger causality, PDC, DTF — are
derived under the assumption that the neural processes generating the data are wide-sense
stationary over the analysis window. Bad segment rejection converts a continuous stationary
(or approximately stationary) process into a discontinuous concatenation of variable-length
clean intervals. Three specific consequences follow:

1. **Spectral estimation at segment boundaries:** If clean intervals are concatenated and
   analyzed as a single time series, the jumps at segment boundaries generate artificial
   spectral power at all frequencies through the Gibbs phenomenon. Tapering each segment
   independently (e.g., Hanning window, DPSS multitaper) before spectral estimation mitigates
   but does not eliminate this problem.

2. **Non-stationarity across segments:** Even if each individual clean segment is stationary,
   the connectivity structure may differ across segments (e.g., early versus late in a
   recording session, pre- versus post-medication administration). Averaging connectivity
   across all segments implicitly assumes that the generating process is the same across
   all clean windows — an assumption that cannot be verified from the data alone.

3. **Model order selection bias in MVAR:** AIC and BIC criteria for selecting MVAR model
   order assume continuous stationary data. When these criteria are applied to concatenated
   clean segments, the effective autocorrelation structure used to compute the criteria is
   contaminated by the segment boundaries, potentially resulting in under- or over-estimation
   of optimal model order and consequently biased directed connectivity estimates.

[EXPERT NOTE: A recommended practice for connectivity analysis after bad segment rejection
is to compute connectivity separately within each clean epoch and then pool estimates across
epochs using appropriate averaging (e.g., averaging cross-spectral density matrices before
computing coherence, rather than averaging coherence values directly). This approach is
mathematically more rigorous and avoids segment-boundary spectral artifacts.]

---

## Resting-State Connectivity Data Loss from Bad Segment Rejection in Epilepsy Patients

This is a critical practical concern that is absent from Tutorial 14's clinical connection
notes. For resting-state functional connectivity (rsFC) analyses in epilepsy research, the
following data loss patterns have been reported or are well-recognized in the field:

**Sources of differential data loss in epilepsy patients:**
- Interictal epileptiform discharges (IEDs) and their peri-IED contamination windows
- Ictal and post-ictal periods (often the largest single source of loss)
- Drug-induced behavioral artifacts (myoclonus, tremor, medication-related movement)
- SEEG depth electrode implantation artifacts and cable movement in ambulatory monitoring
- Metal implant artifacts in patients with prior craniotomy or electrode arrays

**Quantitative impact:**
Studies report that epilepsy patients may require rejection of 20-50% of resting-state data
in MEG/EEG recordings, compared to less than 10% in healthy controls. [UNCERTAIN: these
figures are approximate and vary widely across studies, recording conditions, seizure frequency,
and patient cooperation; no systematic meta-analytic review has been identified by this agent]

This differential rejection rate introduces two distinct confounds in case-control
connectivity studies:

1. **Statistical power confound:** Connectivity estimates from patients are derived from
   shorter data, increasing their variance. Group comparisons will have lower power for
   detecting true differences in patient connectivity and may incorrectly attribute higher
   variability in patient rsFC to pathology rather than data insufficiency.

2. **Sampling bias confound:** If bad segments cluster at certain times within the recording
   session (e.g., immediately post-ictal periods are rejected, leaving only late-session data
   for connectivity estimation in patients who had early seizures), the remaining clean data
   may not represent a comparable behavioral state to the clean data from controls who had
   no such clustering.

**Recommended mitigations (research practice):**
- Match total data duration across patients and controls before connectivity analysis by
  randomly downsampling control data to match the shortest patient dataset.
- Report data retention rates per participant as a quality metric.
- Test whether connectivity estimates correlate with data retention fraction as a sensitivity
  analysis.
- Consider IED-inclusive and IED-exclusive connectivity analyses as parallel analyses to
  characterize IED effects on resting-state connectivity.

[EXPERT NOTE: These mitigations are research best practices, not universally adopted
standards. The field lacks consensus guidelines on minimum data duration and data matching
procedures for epilepsy rsFC studies.]

---

## Multimodal Connectivity Integration Notes

Bad segment rejection performed in Tutorial 14 directly conditions the quality of all
downstream connectivity analyses, including those that integrate functional and structural
connectivity:

**Functional-structural integration:** Connectivity analyses that compare MEG/EEG functional
connectivity to DTI-derived structural connectivity (e.g., white matter tractography) require
reliable functional connectivity estimates. If functional connectivity is estimated from
insufficiently clean or insufficiently long data, the functional-structural coupling that
the analysis seeks to demonstrate may be obscured by noise. Structural connectivity, being
derived from diffusion MRI acquired in a separate session, is unaffected by EEG/MEG artifact
rejection decisions; the asymmetry in data quality between modalities must be acknowledged
in any multimodal integration.

**Source-space versus sensor-space connectivity:** Bad segment rejection has identical effects
regardless of whether connectivity is subsequently computed in sensor space or source space.
Source estimation (beamforming, minimum-norm) is a linear operation applied to cleaned data;
it does not recover data quality from segments that were not rejected but should have been.
Spurious sensor-space connectivity from artifact propagates into source-space connectivity
maps through the inverse solution.

**Epileptogenicity Index and structural-functional integration:** Research using the
Epileptogenicity Index (EI) to identify putative seizure onset zones requires clean ictal
and early post-ictal recordings — specifically the segments most likely to be problematic from
an artifact standpoint due to ictal muscle activity and movement. The tension between artifact
rejection and retention of clinically relevant ictal data is unresolved in the field.
[CITATION NEEDED: Bartolomei et al. EI methodology papers] [EXPERT NOTE: EI analysis
workflows typically apply specialized artifact handling procedures distinct from resting-state
bad segment rejection; they should not share the same bad segment markers.]

---

## Summary of Connectivity Analyst Checklist After Tutorial 14

Before proceeding to connectivity analysis, verify:

- [ ] All bad segments are marked and will be excluded from epoching.
- [ ] Total remaining clean data duration meets minimum requirements for the planned
      connectivity metric and frequency resolution (see duration table above).
- [ ] Data retention fraction is documented per recording and per participant.
- [ ] Clean segments will be treated as independent epochs, not concatenated, for connectivity
      estimation.
- [ ] In epilepsy patients, IED-containing segments have been handled according to whether the
      connectivity analysis is resting-state (exclude) or epileptiform-network (segregate,
      do not discard).
- [ ] For MEG data, SQUID jumps have been resolved before MaxFilter to prevent artifact
      propagation to all channels.
- [ ] SSP projectors applied for artifact suppression are documented, with assessment of
      whether their topographies overlap with neural sources of interest for the connectivity
      question.
- [ ] Differential data loss between patient and control groups has been characterized and
      addressed.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments. Bad segment rejection
decisions and their downstream effects on connectivity estimates must be carefully documented
and reported as part of any publication. Clinical interpretation of connectivity findings
requires integration with full clinical evaluation by qualified multidisciplinary teams.

CONNECTIVITY ENRICHMENT: docs/processed/tutorial-badsegments-connectivity-enriched.md
