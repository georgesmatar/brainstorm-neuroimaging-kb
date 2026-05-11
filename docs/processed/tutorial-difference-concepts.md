# Tutorial 25 — Difference

**Source:** https://neuroimage.usc.edu/brainstorm/Tutorials/Difference
**Medical Disclaimer:** This content is for research and education only. No output constitutes medical advice.
**Extraction Quality:** partial

## Steps

### Step 1: Understanding sign of signals
- **What:** Determine appropriate signal representation (raw, absolute value, or norm) before computing differences between conditions.
- **Why:** Rectified signals destroy frequency and phase information, making them inappropriate for TF or connectivity analysis.
- **Mathematical Basis:** Constrained: A-B preserves sign; |A|-|B| computes difference of magnitudes. Unconstrained: `Norm(X-Y) = sqrt((Ax-Bx)^2+(Ay-By)^2+(Az-Bz)^2)`; `Norm(X)-Norm(Y)`.
- **Epilepsy:** Applying absolute value before differencing would mask lateralization effects and polarity-dependent phenomena.

### Step 2: MEG/EEG sensor difference
- **What:** Compute A-B at sensor level; never |A|-|B| for sensor data.
- **Why:** Sign of MEG/EEG sensor signals is physically meaningful (reflects dipole polarity).
- **Mathematical Basis:** `|A|-|B|` at 175ms can equal zero even when A and B are maximally different (at zero-crossing).
- **Common Mistakes:** Using |A|-|B| at sensor level is explicitly stated as wrong: "Never use an absolute value on sensor data."

### Step 3: Constrained source difference
- **What:** Compute A-B or |A|-|B| on constrained source maps with guidance on when to use each.
- **Mathematical Basis:** A-B: correct amplitude, ambiguous sign. |A|-|B|: meaningful sign (indicates which condition has larger magnitude). `|A|^2-|B|^2`: difference of power.
- **Common Mistakes:** Interpreting sign of A-B as indicating which condition is stronger is incorrect.
- **Clinical Relevance:** A-B detects where/when ictal vs. interictal activity differs; |A|-|B| indicates which state has greater power.

### Step 4: Unconstrained source difference
- **What:** Compute vector-based differences for unconstrained source models using Norm(X-Y) or Norm(X)-Norm(Y).
- **Mathematical Basis:** `Norm(X-Y) = sqrt((Ax-Bx)^2+(Ay-By)^2+(Az-Bz)^2)`: always positive, sensitive to both amplitude and orientation. `Norm(X)-Norm(Y)`: signed, sensitive to amplitude changes only.
- **Common Mistakes:** Confusing the two — Norm(X-Y) captures orientation changes; Norm(X)-Norm(Y) misses pure rotation effects.

### Step 5: Source normalization and difference
- **What:** Apply Z-score, dSPM, or sLORETA to source maps then compute differences; avoid rectifying before normalization.
- **Why:** Normalization brings subjects to same value range; rectification before normalization biases Z-scores.
- **Mathematical Basis:** Valid: `Zscore(A)-Zscore(B)`. Invalid: `Zscore(abs(A))` — inflates Z-scores.
- **Key Parameters:** Normalization method: Z-score | dSPM | sLORETA; Baseline window: [-100, -1.7] ms.

### Step 6: Computing absolute difference (|A|-|B|) in Brainstorm
- **What:** Run Process2 pipeline: |deviant|-|standard| → band-pass 0-40 Hz → Z-score normalization.
- **Key Parameters:** Use absolute values: checked; Band-pass: 0-40 Hz; Baseline: [-100, -1.7] ms.
- **Common Mistakes:** Short epochs are not ideal for filtering below 40 Hz — edge artifacts can contaminate results.
- **Epilepsy:** Same pipeline applies: |ictal|-|interictal| identifies regions with greater seizure-related activity.

### Step 7: Computing relative difference (A-B) in Brainstorm
- **What:** Re-run pipeline with absolute values disabled to compute A-B for higher sensitivity condition detection.
- **Why:** A-B shows higher contrast between conditions than |A|-|B|.
- **Key Parameters:** Use absolute values: unchecked.
- **Common Mistakes:** Misinterpreting sign of A-B as indicating condition direction — sign depends on dipole orientation.

### Step 8: Difference of means across all trials
- **What:** Use Process2 to compute average of all deviant trials minus average of all standard trials.
- **Why:** More direct contrast using all available data rather than pre-averaged files.
- **Key Parameters:** Files A: ~80 deviant trials; Files B: ~400 standard trials; uniform sampling to match sizes.
- **Epilepsy:** Directly applicable to interictal vs. ictal trial comparison with large numbers of epochs.

### Step 9: Time-frequency differences
- **What:** Compute differences between TF maps of two conditions using power differences.
- **Why:** TF power values are always positive, eliminating the sign ambiguity present in time-domain data.
- **Mathematical Basis:** Original TF: `power(TF(A)) - power(TF(B))`; Normalized TF: `Normalize(power(TF(A))) - Normalize(power(TF(B)))`.
- **Clinical Relevance:** Essential for comparing ictal vs. interictal oscillatory patterns (HFOs, gamma band).

## Key Concepts

| Term | Definition |
|---|---|
| Constrained sources | Source model with one dipole orientation fixed per vertex |
| Unconstrained sources | Source model with three dipole orientations (x,y,z) per grid point |
| Rectified signal | Signal transformed by absolute value or norm |
| A-B difference | Simple subtraction; correct amplitude, ambiguous sign |
| \|A\|-\|B\| difference | Difference of absolute values; meaningful sign, ambiguous amplitude |
| Norm(X-Y) | For unconstrained: norm of vector difference, always positive |
| Norm(X)-Norm(Y) | For unconstrained: signed difference of norms |
| Process2 tab | Interface tab for two-condition processing pipelines (FilesA and FilesB) |

## Parameters

| Parameter | Value | Notes |
|---|---|---|
| Use absolute values | boolean | Determines |A|-|B| (checked) or A-B (unchecked) |
| Low-pass filter cutoff | 40 Hz | Applied after difference computation |
| Baseline for Z-score | [-100, -1.7] ms | Pre-stimulus window |
| Average method | Arithmetic average | Weighted has no importance for single trials |

## Menu Paths

- Difference > Difference A-B
- File > Reload last pipeline
- Pre-process > Band-pass filter
- Standardize > Baseline normalization
- File > Uniform number of files
- Test > Difference of means
- Right-click > Colormap > Uncheck Absolute values

## Clinical Connections

- Difference of means applicable to ictal vs. interictal comparisons in epilepsy research
- Critical: never apply absolute value to sensor data — masks lateralization effects and polarity-dependent phenomena
- TF power differences identify frequency-specific epileptic biomarkers (HFOs, gamma band)
- Z-scored difference maps enable group-level comparison across epilepsy patients

## Mathematical Concepts

- Vector norm difference: `Norm(X-Y) = sqrt((Ax-Bx)^2 + (Ay-By)^2 + (Az-Bz)^2)`
- Difference of norms: `Norm(X) - Norm(Y) = sqrt(Ax^2+Ay^2+Az^2) - sqrt(Bx^2+By^2+Bz^2)`
- Power difference: `|A|^2 - |B|^2`
