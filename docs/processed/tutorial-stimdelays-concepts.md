# Tutorial 8: Stimulation Delays — Structured Concepts

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/StimDelays
**Authors:** Francois Tadel, Elizabeth Bock
**Extracted:** 2026-05-04
**Prerequisites:** Tutorials 1-7 completed; AEF#01 and AEF#02 linked with event markers

> **Note for beginners:** "This entire tutorial can be considered as advanced. It is very important to correct for the stimulation delays in your experiments, but if you are not using any stimulation device, you do not need this information."

---

## Overview

This tutorial characterizes and corrects three sources of delay between digital stimulus trigger timestamps and actual stimulus arrival at the subject. The primary correction replaces jittered digital stim channel triggers with analog audio channel-derived triggers, eliminating trial-to-trial timing variability. The tutorial also demonstrates parsing a digital response channel for accurate button press timing.

---

## The Three Delay Types

| Delay | Source | Value | Type | Action |
|---|---|---|---|---|
| Delay #1 | Sound production (software + soundcard) | 11.5–12.8 ms (std=0.3 ms) | Jittered | **Must correct** — degrades ERP quality |
| Delay #2 | Sound transmission (tubes in MEG room) | 4.8–5.0 ms (std=0.08 ms) | Constant | Not corrected — too small, no jitter |
| Delay #3 | CTF anti-aliasing filter | 4 samples = 1.67 ms at 2400 Hz | Constant negative | Eliminated when using audio channel triggers |

---

## Steps — Ten Dimensions Framework

### Step 1: Understanding the Three Delay Types

| Dimension | Detail |
|---|---|
| **What** | Characterize three distinct delay sources between the digital trigger and actual stimulus arrival at the subject. |
| **Why** | Jittered delays smear the time-locked ERP response; constant delays shift latency but don't smear. |
| **Data** | Acquisition system hardware/software documentation; measured delay values. |
| **Formats** | N/A — conceptual step |
| **Math** | Delay #1: 11.5–12.8 ms (std=0.3 ms). Delay #2: 4.8–5.0 ms (std=0.08 ms). Delay #3: 4/2400 = 1.67 ms. |
| **Failures** | Ignoring Delay #1 jitter degrades ERP amplitude and latency precision; ignoring Delay #3 shifts analog-digital timing by 1.67 ms. |
| **Verify** | Visual inspection of UPPT001 and UADC001 confirms ~13 ms offset between trigger and audio onset. |
| **Epilepsy** | Indirect — applies to SPES and stimulation paradigms in SEEG presurgical evaluation. |
| **Connectivity** | Indirect — stimulus timing accuracy affects event-related connectivity analyses. |
| **Pipeline** | Prerequisite for all trigger correction steps; determines which delays require compensation. |

---

### Step 2: Evaluate the Delay Visually

| Dimension | Detail |
|---|---|
| **What** | Display stim channel (UPPT001) and audio channel (UADC001) simultaneously to measure the delay between digital trigger and sound onset. |
| **Why** | Visual confirmation motivates and validates the correction procedure. |
| **Data** | AEF#01; UPPT001 digital stim channel; UADC001 analog audio channel. |
| **Formats** | `.ds`, `.mat` |
| **Math** | N/A — visual measurement; delay observable as horizontal offset between channels. |
| **Failures** | Downsampled 440 Hz tone at 600 Hz is poorly represented visually; source notes this explicitly. |
| **Verify** | ~13 ms visible offset between UPPT001 trigger rising edge and UADC001 audio onset; 0.200 s display window recommended. |
| **Epilepsy** | Indirect — applicable to SPES paradigms in epilepsy evaluation. |
| **Connectivity** | Indirect — foundational timing verification. |
| **Pipeline** | Establishes the need for analog trigger detection before proceeding. |

**Parameters:**

| Parameter | Value | Notes |
|---|---|---|
| Display window | 0.200 s | Short window needed to see ms-scale delays |

---

### Step 3: Detect Analog Triggers — Standard Tones

| Dimension | Detail |
|---|---|
| **What** | Run Detect analog triggers on UADC001 to create corrected 'standard_fix' event markers aligned to actual audio onset. |
| **Why** | Replacing jittered digital triggers with audio-derived triggers eliminates Delay #1 variability, improving ERP quality. |
| **Data** | UADC001 audio channel; existing 'standard' event group as reference. |
| **Formats** | `.mat` (data_0raw_*.mat updated with new events) |
| **Math** | Threshold detection: trigger when A(t) > X * std(A_entire_file); min inter-event interval prevents re-triggering within one stimulus; reference events constrain search window. |
| **Failures** | Threshold too low: false detections at noise. Too high: missed triggers. Min ISI too short: detects each oscillation cycle. No reference events: standard and deviant audio grouped together. |
| **Verify** | 'standard_fix' group appears with 200 events; markers placed consistently on audio signal rising portion, 2 samples after last flat sample. |
| **Epilepsy** | Indirect — methodology applies to SEEG stimulation paradigms. |
| **Connectivity** | Indirect — improved trigger timing enhances event-related connectivity. |
| **Pipeline** | Creates corrected triggers that replace original digital triggers for all subsequent analysis. |

**Parameters:**

| Parameter | Value | Notes |
|---|---|---|
| Event name | standard_fix | Name for new corrected event group |
| Channel name | UADC001 | Analog audio channel for detection |
| Amplitude threshold | X * std(signal) | Increase to reduce sensitivity [CONTENT GAP: exact value not specified] |
| Min duration between events | 100–700 ms [APPROX] | Between stimulus duration (100 ms) and ISI (>700 ms) |
| Apply band-pass filter | No | Not needed for broadband-visible effect |
| Reference events | standard | Constrains search to standard trigger neighborhoods |
| Detect falling edge | No | Rising edge = sound onset |
| Remove DC offset | No | Use with photodiode + pull-up resistor |
| Enable classification | No (optional) | Auto-classify event types by signal morphology |

---

### Step 4: Detect Analog Triggers — Deviant Tones

| Dimension | Detail |
|---|---|
| **What** | Repeat analog trigger detection for deviant tones using 'deviant' as reference, creating 'deviant_fix' markers. |
| **Why** | Both stimulus conditions require corrected triggers; reference event group ensures deviant-specific capture. |
| **Data** | UADC001 audio channel; 'deviant' reference events. |
| **Formats** | `.mat` (data_0raw_*.mat) |
| **Math** | Same threshold algorithm as standard; 'deviant' reference constrains detection to deviant neighborhoods. |
| **Failures** | Using 'standard' as reference would incorrectly assign deviant timing to standard neighborhoods. |
| **Verify** | 'deviant_fix' group appears with 40 events aligned to deviant audio onset. |
| **Epilepsy** | Indirect — applicable to response-triggered event detection in epilepsy paradigms. |
| **Connectivity** | Indirect — foundational timing correction. |
| **Pipeline** | Produces corrected deviant triggers for subsequent epoching. |

---

### Step 5: Cleanup and Rename Corrected Triggers

| Dimension | Detail |
|---|---|
| **What** | Delete original 'standard' and 'deviant' event groups; rename '_fix' groups to original names; save. |
| **Why** | Keeping both original and corrected triggers causes downstream confusion; standardized names ensure pipeline compatibility. |
| **Data** | Event structure in data_0raw_*.mat. |
| **Formats** | `.mat` (data_0raw_*.mat) |
| **Math** | N/A — file management step |
| **Failures** | Forgetting to save (answering NO to prompt) loses all corrections; incorrect renaming swaps condition labels. |
| **Verify** | Event list shows only 'standard' (200), 'deviant' (40), 'button' (40) with corrected timing. |
| **Epilepsy** | Indirect — data hygiene step. |
| **Connectivity** | Indirect — clean naming prevents downstream confusion. |
| **Pipeline** | Must complete for both AEF#01 and AEF#02 before proceeding. |

---

### Step 6: Read Events from Digital Response Channel

| Dimension | Detail |
|---|---|
| **What** | Parse the UDIO001 digital response channel to extract button press events directly from integer value transitions. |
| **Why** | Provides accurate button press timing by reading directly from the optical response device (negligible hardware delay). |
| **Data** | UDIO001 digital channel; AEF#01. |
| **Formats** | `.mat` (data_0raw_*.mat) |
| **Math** | Integer bit-field parsing: each bit of UDIO001 integer corresponds to one button; transitions detected as value changes. Reject events shorter than X samples to handle button bouncing and downsampling artifacts. |
| **Failures** | Button bouncing generates multiple transitions from one press; downsampling adds bit-wise artifacts at transitions; 'Reject events shorter than X' mitigates both. |
| **Verify** | New event category '64' appears with 40 occurrences matching expected button presses. |
| **Epilepsy** | Indirect — digital channel parsing applies to experiments with response boxes or intracranial stimulators. |
| **Connectivity** | Indirect — accurate response timing enables stimulus-response connectivity analyses. |
| **Pipeline** | Optional cleanup demonstrating digital channel parsing technique. |

**Parameters:**

| Parameter | Value | Notes |
|---|---|---|
| Channel | UDIO001 | Integer-valued digital response channel |
| Reject events shorter than X | [CONTENT GAP: not specified] | Eliminates button bounce and downsampling artifacts |

---

### Step 7: Final Delay Assessment

| Dimension | Detail |
|---|---|
| **What** | Calculate net residual delay after trigger correction and decide whether further compensation is needed. |
| **Why** | Understanding residual delays enables informed decisions about whether they affect analysis conclusions. |
| **Data** | Measured delay values; knowledge of hardware pipeline. |
| **Formats** | N/A — analytical reasoning step |
| **Math** | Residual = Delay #2 - over-compensation = 4.9 ms - 3.3 ms = 1.6 ms constant. Delay #3 eliminated (audio channel is analog, same filter as MEG). |
| **Failures** | 1.6 ms accepted as negligible for ERP analysis; may matter for HFO timing studies. |
| **Verify** | Decision documented: 1.6 ms residual constant delay accepted. |
| **Epilepsy** | Indirect — ms-scale precision relevant for HFO timing studies in epilepsy. |
| **Connectivity** | Indirect — residual constant delays affect zero-lag assumptions in some connectivity measures. |
| **Pipeline** | Documentation step concluding delay correction; informs ERP latency interpretation. |

**Parameters:**

| Parameter | Value | Notes |
|---|---|---|
| Residual constant delay | 1.6 ms | Delay #2 (4.9 ms) minus over-compensation (3.3 ms); accepted |

---

## Delay Summary After Correction

| Delay | Before Correction | After Correction |
|---|---|---|
| Delay #1 (production, jittered) | 11.5–12.8 ms | Eliminated — replaced by audio triggers |
| Delay #2 (transmission, constant) | 4.8–5.0 ms | 4.9 ms remains (accepted) |
| Delay #3 (CTF anti-aliasing, constant) | -1.67 ms | Eliminated — using analog audio channel |
| Over-compensation from audio detection | N/A | -3.3 ms (constant) |
| **Net residual** | — | **+1.6 ms constant** |

---

## Key Terms

| Term | Definition | Category |
|---|---|---|
| Stimulation delay | Time lag between trigger timestamp and actual stimulus at subject | signal |
| Jitter | Trial-to-trial variability in delay degrading ERP quality | signal |
| Analog trigger detection | Detecting events from continuous analog signal rather than digital stim channel | algorithm |
| Amplitude threshold | Detection criterion as multiple of signal standard deviation | algorithm |
| Rising edge | Positive-going transition indicating stimulus onset | signal |
| Falling edge | Negative-going transition indicating stimulus offset | signal |
| Anti-aliasing filter delay | 4-sample CTF lag between analog and digital channels | signal |
| UPPT001 | CTF digital stim channel recording trigger pulses | signal |
| UADC001 | CTF analog audio channel recording copy of sound signal | signal |
| UDIO001 | CTF digital response channel recording button press inputs | signal |
| Button bouncing | Multiple spurious transitions from one button press | signal |
| DC offset removal | Mean subtraction to center signal around zero for detection | algorithm |
| Photodiode | Optical sensor for precise visual stimulus timing | software |

---

## Menu Paths

- `File > Detect analog triggers`
- `File > Read events from channel`
- `Right-click raw link > Stim > Display time series`
- `Right-click raw link > ADC V > Display time series`

---

## Mathematical Concepts

| Concept | Formula | Description |
|---|---|---|
| Threshold trigger detection | trigger when A(t) > X * std(A), with min_isi constraint | Event placed when signal exceeds X standard deviations |
| CTF anti-aliasing delay | 4 samples / 2400 Hz = 1.67 ms | Constant lag between analog and digital CTF channels |
| Net residual delay | 4.9 ms - 3.3 ms = 1.6 ms | Final constant delay after correction pipeline |

---

## Concept Connections

| From | Relationship | To |
|---|---|---|
| Jitter | contrasts | ERP signal quality |
| Analog trigger detection | enables | Delay #1 correction |
| Digital channel | contrasts | Analog channel |
| Corrected triggers | prerequisite | Epoching |
| Anti-aliasing filter | enables | Delay #3 |
| Photodiode | enables | Visual trigger correction |
| Button bouncing | enables | Event rejection filter |

---

## Clinical Connections

- Stimulation delay correction applies directly to Single Pulse Electrical Stimulation (SPES) in SEEG presurgical evaluation.
- Jitter reduction improves detection of evoked responses to intracranial stimulation used in cortical mapping.
- Photodiode-based correction applies to visual evoked potential paradigms used in functional mapping.
- Understanding analog vs. digital channel timing differences is essential for any SEEG recording with external stimulators.

## Content Gaps

- [CONTENT GAP: Exact amplitude threshold value used in tutorial not specified in source text]
- [CONTENT GAP: Minimum duration threshold for button bounce rejection not specified in source]
- [CONTENT GAP: Multiple tutorial images not extractable from raw source (delays_sketch_small.gif, delays_evaluate.gif, delays_detect.gif, delays_results.gif, delays_deviant.gif, delays_final.gif, delays_button.gif, delays_button_detect.gif, delays_button_fix.gif, delays_button_final.gif, delays_video.png)]

---

_Research and education only. Not medical advice._
