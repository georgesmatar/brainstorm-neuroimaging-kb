---
agent: connectivity-expert
source_tutorial: stimdelays
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "Research and education only. Not medical advice."
---

# Connectivity Expert Enrichment: Tutorial 8 — Stimulation Delays

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.

---

## Connectivity Analysis Context

Tutorial 8 addresses stimulation delay characterization and correction — a preprocessing topic
that appears to be purely methodological but carries significant downstream consequences for
every event-locked connectivity analysis. The tutorial itself does not perform any connectivity
computation. However, the precision of stimulus timestamps is a hard prerequisite for the
validity of the following connectivity families:

- Phase-Locking Value (PLV) and Phase-Lag Index (PLI): event-related phase synchrony
- Coherence and imaginary coherence computed within event-locked epochs
- Granger causality and Partial Directed Coherence (PDC) applied to epoched data
- Phase-Amplitude Coupling (PAC) time-locked to stimulus onset
- Amplitude Envelope Correlation (AEC) within event-defined time windows
- Cross-spectral connectivity used in beamformer source-space analysis

The jitter documented in this tutorial (Delay #1, std = 0.3 ms over a range of 11.5–12.8 ms)
is small in absolute terms, but its effect on phase-sensitive measures is frequency-dependent
and non-negligible at high frequencies. The sections below quantify these effects metric by
metric.

---

## Step-by-Step Expert Notes

### Step 1: Understanding the Three Delay Types

**Connectivity perspective:**

The tutorial distinguishes three delay categories with distinct connectivity implications:

1. **Delay #1 — jittered production delay (std = 0.3 ms, range 11.5–12.8 ms)**
   This is the critical delay for connectivity analyses. Jitter introduces trial-to-trial
   phase variability that directly corrupts phase-sensitive measures. The magnitude of
   corruption is frequency-dependent. For a sinusoidal oscillation at frequency f, a timing
   jitter of sigma_t seconds introduces a phase jitter of:

   sigma_phi = 2 * pi * f * sigma_t

   For the reported std = 0.3 ms = 0.0003 s:
   - At 10 Hz (alpha): sigma_phi = 2*pi*10*0.0003 = 0.019 rad (~1.1 degrees) — negligible
   - At 40 Hz (gamma): sigma_phi = 2*pi*40*0.0003 = 0.075 rad (~4.3 degrees) — small
   - At 100 Hz (HFO range): sigma_phi = 2*pi*100*0.0003 = 0.188 rad (~10.8 degrees) — relevant
   - At 250 Hz (HFO): sigma_phi = 2*pi*250*0.0003 = 0.471 rad (~27 degrees) — substantial

   For PLV, epoch-averaged phase coherence degrades as approximately:
   PLV_observed ≈ PLV_true * exp(-sigma_phi^2 / 2)

   This is a von Mises distribution attenuation factor. At 250 Hz with uncorrected jitter,
   PLV is attenuated by a factor of exp(-0.471^2 / 2) ≈ 0.895. This is a systematic
   underestimation of true phase synchrony, not random noise — it biases the measure.

   [EXPERT NOTE: The attenuation formula PLV_observed = PLV_true * exp(-sigma_phi^2/2) is
   an approximation valid when the phase jitter distribution is approximately Gaussian and
   small relative to 2*pi. For larger jitter or non-Gaussian distributions, the bias is more
   complex. This approximation is standard in the ERP literature but should be verified for
   extreme cases.]

   [UNCERTAIN: The exact attenuation formula for PAC and for coherence under jitter conditions
   has not been systematically derived and published with the same rigor as the PLV formula.
   The general principle (jitter corrupts phase-sensitive measures proportionally to frequency)
   is well established, but precise bias expressions for these measures require further
   verification in the connectivity literature.]

2. **Delay #2 — constant transmission delay (std = 0.08 ms, mean 4.9 ms)**
   A constant delay does not degrade within-condition phase synchrony measures because it
   shifts all epochs by the same amount. PLV, PLI, and coherence within a condition are
   unaffected by a constant shift. However, constant delays matter for:
   - Cross-condition latency comparisons
   - Granger causality: a constant lag in stimulus timing introduces a spurious apparent
     latency in the causal chain from stimulus to neural response. If researchers use the
     stimulus timestamp as a reference node in a directed connectivity network, a 4.9 ms
     constant offset will appear as a systematic 4.9 ms lead of the "stimulus node" over
     brain responses that is actually artifactual.
   - Directed Transfer Function (DTF) and PDC analyses that include the stimulus channel
     as a node in the multivariate autoregressive (MVAR) model.

3. **Delay #3 — CTF anti-aliasing filter delay (4 samples = 1.67 ms at 2400 Hz)**
   This delay affects the timing relationship between analog channels (MEG, EEG, audio)
   and digital channels (stim, response). If connectivity is computed between a brain
   signal (analog) and a stimulus channel (digital), the 1.67 ms analog-digital offset
   creates a spurious apparent zero-lag offset. In coherence analysis, this manifests as
   a small phase rotation at all frequencies between analog and digital channel pairs.
   At 300 Hz: 1.67 ms corresponds to a phase shift of 2*pi*300*0.00167 = 3.14 rad = 180
   degrees — a polarity inversion at this frequency. At lower frequencies the phase shift
   is smaller but still systematic.

   [EXPERT NOTE: Most connectivity analyses in Brainstorm operate on brain-to-brain channel
   pairs (both analog), so Delay #3 cancels out within those pairs. The delay only matters
   when a digital channel (stim or response) is included as a node in connectivity analyses,
   which is atypical but relevant for some stimulus-brain coupling paradigms.]

**Volume conduction / reference note:**
This step is pre-recording characterization. No electrode reference or volume conduction
issue applies here.

**Epilepsy network application:**
In Single Pulse Electrical Stimulation (SPES) paradigms used during SEEG presurgical
evaluation, the stimulus channel timing precision determines the accuracy of cortico-cortical
evoked potential (CCEP) latency measurements. CCEP connectivity networks derived from SPES
responses are increasingly used as research tools to characterize epileptic network structure.
[EXPERT NOTE: CCEP-based connectivity is an active research area; its clinical validity
for SOZ localization remains investigational. See [CITATION NEEDED: Keller et al. CCEP
epilepsy network papers] for representative literature.]

Jitter in SPES triggers would degrade the detection of early-latency CCEPs (N1 component,
typically 10–50 ms post-stimulus) where ms-scale timing precision matters most for
latency-based connectivity inference.

**Graph theory integration:**
Not directly applicable at this step. However, if a CCEP connectivity matrix is to be
constructed (nodes = SEEG contacts, edge weights = N1 amplitude or latency), trigger
precision directly determines the reliability of edge weight estimates.

---

### Step 2: Evaluate the Delay Visually

**Connectivity perspective:**
Visual evaluation of the offset between the digital stim channel (UPPT001) and the analog
audio channel (UADC001) serves as an empirical characterization of the epoch alignment
error. From a connectivity standpoint, this step establishes the magnitude of the phase
error that would exist without correction.

The ~13 ms mean offset observed visually corresponds to a phase error at 40 Hz of:
2*pi*40*0.013 = 3.27 rad — nearly a full half-cycle. This means that for gamma-band
connectivity analyses without correction, the stimulus-locked phase reference would be
essentially random with respect to the actual auditory stimulus onset, completely
invalidating any phase-locked gamma connectivity computation.

[EXPERT NOTE: This calculation highlights that for high-frequency connectivity analyses
(gamma, HFO), even moderate delays of ~10 ms completely destroy phase alignment across
trials. The fact that delay correction is rarely emphasized in connectivity tutorials is
a gap in the field — most connectivity papers do not explicitly report whether and how
stimulus delays were corrected.]

**Volume conduction / reference note:**
Not applicable to this step.

**Epilepsy network application:**
Indirect. The visual confirmation step mirrors the practice of verifying SPES trigger
timing before CCEP analysis in epilepsy research.

---

### Step 3: Detect Analog Triggers — Standard Tones

**Connectivity perspective:**
This step replaces the jittered digital triggers with audio-channel-derived triggers, thereby
eliminating the principal source of epoch misalignment for connectivity analyses.

The detection algorithm places a trigger at:

   t_i such that A(t_i) > X * std(A_entire_file) AND (t_i - t_{i-1}) > min_ISI

where A is the audio signal amplitude. This produces triggers aligned to the rising edge
of the physical stimulus, 2 samples after the last flat sample.

Connectivity implications of the corrected triggers:

1. **Phase-Locking Value (PLV):**
   After correction, trial-to-trial phase jitter is reduced from std = 0.3 ms to
   approximately the precision of the audio threshold crossing, which is determined by the
   sampling rate (1/2400 s = 0.42 ms per sample) and the rise time of the audio signal.
   [UNCERTAIN: The exact residual timing precision after analog trigger detection at
   2400 Hz sampling rate depends on the audio signal's rise time, which is not specified
   in the tutorial source. A conservative estimate of 0.5–1.0 sample = 0.21–0.42 ms
   residual jitter is plausible.]

   Using the attenuation formula from Step 1, residual jitter of 0.42 ms at 100 Hz:
   sigma_phi = 2*pi*100*0.00042 = 0.264 rad; attenuation factor = exp(-0.264^2/2) = 0.966
   This represents a 3.4% underestimation of true PLV — generally acceptable for most
   research purposes.

2. **Granger Causality and PDC/DTF sensitivity to temporal precision:**
   Granger causality tests whether past values of signal X improve the prediction of
   current values of signal Y beyond Y's own past. In event-related Granger analyses,
   epochs are aligned to stimulus onset and an MVAR model is fit to the epoch-averaged
   or concatenated epoched data.

   Timing imprecision affects Granger causality through two mechanisms:
   a. **Epoch misalignment in averaged data:** If averaging is performed before Granger
      analysis (as in some event-related implementations), jitter smears the averaged
      waveform and reduces the amplitude of time-locked transients. Since Granger causality
      in the event-related domain is sensitive to the temporal ordering of response peaks
      across channels, smeared responses reduce the discriminability of causal direction.
   b. **Increased residual variance in MVAR models fit to concatenated epochs:** Jitter
      means that the "same" time point relative to stimulus onset actually corresponds to
      different phases of ongoing activity across trials. This increases the non-stationarity
      of concatenated epoch data, which violates the stationarity assumption of MVAR models.
      [EXPERT NOTE: MVAR models for Granger causality assume weak stationarity (constant
      mean and covariance structure). Jitter-induced non-stationarity is a subtle assumption
      violation that is rarely discussed in connectivity methods papers but can inflate false
      positive rates for causal detection. The magnitude of this effect for the jitter levels
      in this tutorial (std = 0.3 ms) is likely small for low-frequency analyses but has not
      been formally quantified.]

3. **Phase-Amplitude Coupling (PAC):**
   PAC measures the coupling between the phase of a low-frequency oscillation and the
   amplitude of a high-frequency oscillation: PAC = |mean_t[A_high(t) * exp(i*phi_low(t))]|
   (Modulation Index, Tort et al. method). When computed within event-locked epochs,
   jitter in stimulus timing introduces random phase offsets in phi_low(t) across trials.
   This degrades the event-related component of PAC. The effect is strongest when the
   low-frequency signal is itself stimulus-locked (e.g., auditory steady-state response
   or N1/P2 phase reset), and less important for intrinsic PAC unrelated to stimulus timing.
   [EXPERT NOTE: PAC analysis is highly sensitive to artifact and signal-to-noise ratio.
   Stimulus-locked PAC analyses specifically require corrected trigger timing.]

**Volume conduction / reference note:**
Analog trigger detection from the audio channel is immune to electrode-level volume
conduction concerns; it is a physical measurement of acoustic energy, not a neural signal.
The trigger correction itself introduces no volume conduction artifact.

**Epilepsy network application:**
In auditory mismatch negativity (MMN) paradigms applied to epilepsy patients for cognitive
network assessment, trigger correction following this method ensures that inter-subject and
inter-condition comparisons of N1/MMN connectivity are not confounded by condition-dependent
jitter differences.

[EXPERT NOTE: Research suggests that epileptic networks alter auditory processing as
reflected in MMN amplitude and latency. Studies investigating MMN-related connectivity
in epilepsy depend on trigger precision of the kind established by this tutorial.
[CITATION NEEDED: MMN connectivity in epilepsy — specific papers required.]]

---

### Step 4: Detect Analog Triggers — Deviant Tones

**Connectivity perspective:**
This step is the repetition of Step 3 for the deviant condition. From a connectivity
standpoint, the critical point is condition-specific trigger correction. If standard and
deviant tones have different audio signal morphologies (they do — different frequencies),
they may have different rise-time profiles, which could in principle introduce a small
systematic timing difference between conditions even after correction.

[UNCERTAIN: Whether standard (1000 Hz) and deviant (2000 Hz) tones at the same intensity
have measurably different rise times at the audio transducer output, leading to condition-
specific residual delays, is not addressed in the tutorial and would depend on the specific
hardware used. This is unlikely to matter for most connectivity analyses but could be
relevant for fine-grained latency comparisons between conditions.]

For connectivity analyses comparing standard vs. deviant conditions (e.g., comparing
N1-related phase synchrony), it is important that both conditions are corrected with the
same methodology to ensure any residual timing offsets are symmetric.

**Volume conduction / reference note:** Not applicable.

**Epilepsy network application:** See Step 3. Same principles apply to deviant condition
trigger correction.

---

### Step 5: Cleanup and Rename Corrected Triggers

**Connectivity perspective:**
This data management step has indirect but concrete connectivity consequences. In Brainstorm
connectivity pipelines, epoch selection is based on event group names. If original and
corrected event groups coexist under different names, a user not aware of the correction
history might accidentally epoch the data using the original (jittered) event groups for
connectivity analysis. Renaming the corrected groups to the canonical condition names
('standard', 'deviant') enforces correct trigger usage in all downstream analyses.

[EXPERT NOTE: Version control for trigger corrections is an underappreciated issue in
multi-session MEG/EEG datasets. Best practice is to document the trigger correction
procedure in the analysis log alongside the connectivity results, so that reviewers can
verify that corrected triggers were used.]

**Volume conduction / reference note:** Not applicable.
**Epilepsy network application:** Data hygiene step applicable to any multi-session
epilepsy network analysis pipeline.

---

### Step 6: Read Events from Digital Response Channel

**Connectivity perspective:**
Accurate button press timing from UDIO001 enables stimulus-response connectivity analyses.
The tutorial documents that button bouncing can produce spurious multiple transitions.
For connectivity analyses, the implication is:

- If button press events are used as reference events for connectivity analyses (e.g.,
  movement-related synchrony, or response-locked functional connectivity between motor
  and other regions), spurious button bounce events would contaminate the epoch set with
  non-movement-locked noise, degrading connectivity estimates.

- The minimum-event-duration rejection filter (reject events shorter than X samples) is
  a preprocessing step analogous to artifact rejection in connectivity pipelines.

The 4-sample digital-to-analog delay (Delay #3) applies in reverse here: the button press
recorded in UDIO001 is 1.67 ms earlier in the digital timeline than the physical button
press would appear in an analog recording. For stimulus-response latency analyses, this
offset should be considered.

[UNCERTAIN: Whether the 4-sample anti-aliasing delay applies symmetrically to UDIO001
(response) vs. UPPT001 (stim), or whether both are digital channels subject to the same
reference frame, is not clarified in the tutorial source. If both UDIO001 and UPPT001 are
digital channels, their relative timing is accurate and no correction is needed for response
latency computation. This requires verification against CTF system documentation.]

**Volume conduction / reference note:** Not applicable to digital channels.
**Epilepsy network application:** Response-locked connectivity analyses in epilepsy
cognitive assessments require accurate response timestamps.

---

### Step 7: Final Delay Assessment

**Connectivity perspective:**
The tutorial concludes that a 1.6 ms residual constant delay remains after correction and
is accepted without further action. This decision is appropriate for standard ERP analyses
but warrants specific consideration for connectivity applications:

**Residual constant delay and zero-lag connectivity:**
Phase-Lag Index (PLI) and weighted PLI (wPLI) are designed to be immune to zero-lag
interactions, discarding the imaginary component of the cross-spectrum at zero phase lag.
A constant 1.6 ms delay introduces a non-zero phase lag at all frequencies:

   phi_residual(f) = 2*pi*f*0.0016 s

At 10 Hz: phi = 0.10 rad (~5.7 degrees) — below PLI's sensitivity
At 40 Hz: phi = 0.40 rad (~23 degrees) — detectable by PLI; not a zero-lag artifact
At 100 Hz: phi = 1.01 rad (~57 degrees) — substantial; affects imaginary coherence sign
At 250 Hz: phi = 2.51 rad (~144 degrees) — near anti-phase

This means that for connectivity analyses in the high-frequency range (gamma, HFO),
the 1.6 ms residual constant delay introduces a systematic phase offset between the
neural response and the stimulus reference that grows with frequency. For imaginary
coherence and PLI analyses at high frequencies, this residual delay would not be confused
with volume conduction (since it is not zero-lag) but would need to be accounted for
in the interpretation of phase relationships.

[EXPERT NOTE: The decision to accept a 1.6 ms constant residual delay is reasonable for
alpha/beta-band ERP and connectivity analyses (phi < 10 degrees at these frequencies), but
researchers planning HFO-range connectivity analyses or precise latency-based causal modeling
should consider whether additional correction is warranted. The tutorial's conclusion
that the residual delay is "not corrected" should be revisited for each specific analysis
context.]

**Granger causality and residual constant delay:**
A constant delay in the stimulus reference does not bias Granger causality estimates between
brain-to-brain channel pairs, because the delay is in the stimulus channel, not in the
inter-channel neural data. However, if the stimulus timestamp is included as an exogenous
variable in an MVAR model (which is uncommon but possible), the 1.6 ms offset would appear
as a systematic latency shift in the estimated causal influence from stimulus to brain.

**Volume conduction / reference note:** Not applicable.

**Epilepsy network application:**
For HFO-based connectivity and epileptogenicity analyses where precise timing of high-
frequency activity relative to stimulus is critical, the 1.6 ms residual delay should be
explicitly documented and its frequency-specific phase implications noted.

[EXPERT NOTE: The Epileptogenicity Index (EI, Bartolomei et al.) is a time-frequency
measure of how early a region shows ictal activity. [CITATION NEEDED: Bartolomei et al.
original EI paper] For stimulus-evoked variants of epileptogenicity assessment (using
interictal or ictal responses to SPES), stimulus timing precision of the kind ensured by
this tutorial is directly relevant.]

---

## Key Connectivity Concepts Introduced

| Concept | Formula / Expression | Limitations | Epilepsy Use |
|---|---|---|---|
| Phase jitter attenuation of PLV | PLV_obs = PLV_true * exp(-sigma_phi^2/2), where sigma_phi = 2*pi*f*sigma_t | Approximation valid for small, Gaussian jitter; frequency-dependent | Auditory evoked connectivity in MMN paradigms |
| Frequency-dependent phase error from timing jitter | phi_error = 2*pi*f*sigma_t | Grows linearly with frequency; negligible at low f, substantial at HFO range | HFO-based connectivity requires sub-ms trigger precision |
| Residual constant delay phase shift | phi_residual(f) = 2*pi*f*delta_t | Systematic bias; not volume conduction artifact; grows with frequency | HFO connectivity analyses; CCEP latency measurements |
| MVAR stationarity assumption and jitter | Jitter increases non-stationarity of concatenated epoch data | Magnitude of effect depends on jitter magnitude and frequency band; not formally quantified for small jitter | Granger causality / PDC in event-related epilepsy paradigms |
| PAC attenuation by stimulus timing jitter | Phase jitter in phi_low degrades event-related MI estimate | Effect strongest when low-frequency phase is stimulus-locked | Theta/gamma PAC in SPES epilepsy mapping |

---

## Multimodal Connectivity Integration Notes

**Structural connectivity:**
Trigger correction is a prerequisite for functional connectivity computation but does not
directly involve structural connectivity (DTI-based tractography or FA-weighted connectomes).
However, in multimodal integration studies that correlate structural and functional connectivity
(e.g., comparing tractography-derived structural connectivity matrices with PLV-based
functional connectivity matrices), the reliability of the functional connectivity estimates
depends on trigger precision at the epoching stage. Unreliable functional connectivity
matrices due to trigger jitter would degrade structure-function correlation analyses.

**Source-space connectivity:**
Beamformer source reconstruction (LCMV, DICS) applied to event-locked data uses the
cross-spectral density matrix computed from the epoched data. Epoch misalignment from
jitter corrupts the cross-spectral density matrix in a frequency-dependent manner,
analogously to the PLV attenuation described above. This propagates into source-space
connectivity via the beamformer spatial filter. Corrected triggers from this tutorial's
workflow therefore benefit all source-space connectivity analyses, not just sensor-space
measures.

[EXPERT NOTE: The interaction between trigger correction quality and source-space
connectivity accuracy has not, to my knowledge, been systematically studied with formal
sensitivity analyses in the published MEG/EEG literature. This represents a methodological
gap. [CITATION NEEDED: Any systematic study of jitter effects on source-space connectivity
in MEG.]]

**SEEG multimodal integration:**
In SEEG-based epilepsy network research, SPES trigger precision (analogous to the trigger
correction demonstrated here) determines the quality of CCEP-based functional connectivity
networks. When these are co-registered with structural connectivity from DTI tractography
to build multimodal epilepsy networks, trigger imprecision specifically degrades the
functional layer of the joint model, potentially leading to structure-function discordance
that is artifactual rather than biologically meaningful.

[EXPERT NOTE: Research suggests that discordance between CCEP-based and tractography-based
connectivity in SEEG reflects both true neurophysiological differences (polysynaptic vs.
direct anatomical connections) and methodological artifacts including trigger timing errors.
Distinguishing these sources of discordance requires careful preprocessing of the kind
illustrated in this tutorial. All claims about structure-function concordance in epilepsy
network research should be considered investigational.]

---

## Summary: Connectivity Analysis Checklist Derived from This Tutorial

For any event-locked connectivity analysis using Brainstorm (or any platform):

1. Characterize all stimulus delays before epoching. Identify jittered vs. constant delays.
2. Correct jittered delays using analog signal-derived triggers (audio, photodiode) following
   the method demonstrated in this tutorial.
3. Document residual constant delays and compute their phase equivalent at the highest
   frequency of interest: phi = 2*pi*f_max*delta_t_residual.
4. If phi_residual > 0.2 rad at the highest analysis frequency, consider additional correction.
5. For HFO-range analyses (>80 Hz), require trigger precision < 0.5 ms. The standard
   (0.3 ms jitter) in this tutorial is at the margin — correction is strongly recommended.
6. Verify that corrected event labels are used in all connectivity pipelines, not the
   original (jittered) labels.
7. Report trigger correction methodology in publications alongside connectivity methods.

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
Connectivity metrics are research tools, not diagnostic instruments.
Clinical interpretation of any connectivity finding requires integration with full
clinical evaluation by qualified epilepsy multidisciplinary teams.

CONNECTIVITY ENRICHMENT: docs/processed/tutorial-stimdelays-connectivity-enriched.md
