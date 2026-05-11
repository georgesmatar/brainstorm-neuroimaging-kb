# Master Glossary — Brainstorm Neuroimaging Learning System

> Built from 28 Brainstorm tutorials and enriched by domain expert agents.
> Research and education only. Not medical advice.
> Terms organized alphabetically within each category.
> Populated by: `/project:generate-technical-companion --scope all`

---

## Categories

- **anatomy** — Brain structures, atlases, surfaces, parcellations
- **signal** — EEG/MEG/SEEG signals, artifacts, epochs, responses
- **algorithm** — Computational methods, analysis algorithms
- **software** — Brainstorm, FreeSurfer, FSL, SPM12, MRtrix3
- **format** — File formats and data standards
- **clinical** — Epilepsy, surgery, drug resistance, clinical scales
- **connectivity** — Functional and structural connectivity metrics
- **statistics** — Statistical testing, correction methods
- **visualization** — Display, colormaps, surface rendering

---

## algorithm

## Batch reproducibility
**Category:** algorithm
**Difficulty:** intermediate
**Definition:** The property of a preprocessing pipeline that guarantees identical parameter values are applied to every subject and session in a dataset. Requires a saved pipeline file (not just a remembered procedure), a documented file naming convention that prevents version confusion, and a post-run audit mechanism. Essential for any group-level neuroimaging study and for multi-centre epilepsy cohort research.
**Mathematical basis:** N/A (organizational principle); ensures that the mapping y = F(x) is identical for all x in the dataset
**Brainstorm relevance:** Achieved through Pipeline Editor .mat save/load, file tagging, and the report viewer; generated .m scripts enable HPC-scale batch execution
**Related terms:** pipeline, pipeline editor, pipeline saving, report viewer, file tag, reproducibility, methods transparency
**Source:** Tutorial 9 — PipelineEditor (https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor)

## Operator non-commutativity
**Category:** algorithm
**Difficulty:** advanced
**Definition:** The mathematical property of most EEG/SEEG preprocessing operators whereby applying operators A then B produces a result different from applying B then A. The most consequential non-commutativities in practice involve bad channel marking relative to average reference computation, ICA relative to re-referencing, and filtering relative to epoching. Commutativity holds only for pairs of linear time-invariant filters applied to infinite-duration signals.
**Mathematical basis:** f_2(f_1(x)) ≠ f_1(f_2(x)) for non-linear or data-adaptive operators; holds as equality only for commutative linear operators
**Brainstorm relevance:** The Pipeline Editor enforces a user-specified operator ordering; Brainstorm does not automatically validate scientific correctness of the ordering
**Related terms:** pipeline, operator composition, preprocessing order, bad channel marking, average reference, ICA
**Source:** Tutorial 9 — PipelineEditor (https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor)

## Pipeline (neuroimaging)
**Category:** algorithm
**Difficulty:** intermediate
**Definition:** An ordered composition of mathematical operators applied sequentially to neuroimaging data. The pipeline defines a function mapping raw recordings to processed output. Because most EEG/SEEG preprocessing operators are non-commutative, the application order is a scientific decision equal in importance to individual parameter values. Two pipelines with the same operators in different orders produce scientifically distinct outputs.
**Mathematical basis:** y = f_n(f_{n-1}(...f_2(f_1(x))...)); non-commutativity: f_2(f_1(x)) ≠ f_1(f_2(x)) for most real operators
**Brainstorm relevance:** Implemented via the Pipeline Editor (Process1/Process2 panels); saved as .mat file; executable via GUI or generated .m script
**Related terms:** operator composition, non-commutativity, Pipeline Editor, batch reproducibility, plugin architecture
**Source:** Tutorial 9 — PipelineEditor (https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor)

---

## anatomy

*(Populated by companion-writer during /project:generate-technical-companion)*

---

## clinical

*(Populated by companion-writer during /project:generate-technical-companion)*

---

## connectivity

*(Populated by companion-writer during /project:generate-technical-companion)*

---

## format

*(Populated by companion-writer during /project:generate-technical-companion)*

---

## signal

## Common average reference (CAR)
**Category:** signal
**Difficulty:** intermediate
**Definition:** A re-referencing scheme in which the mean of all good channels is subtracted from each individual channel signal. Introduces spurious zero-lag coherence of approximately 1/C between all channel pairs (C = number of channels included in the average). Must be computed after bad channel exclusion; including bad channels in the average distributes their artifact values across all channels.
**Mathematical basis:** x_c^CAR[n] = x_c[n] - (1/C) * sum_{k=1}^{C} x_k[n]; spurious coherence ≈ 1/C
**Brainstorm relevance:** Applied via the Re-reference process in the Pipeline Editor; bad channel marking must precede CAR computation in the pipeline
**Related terms:** re-referencing, bipolar SEEG reference, Laplacian reference, coherence, volume conduction, imaginary coherence
**Source:** Tutorial 9 — PipelineEditor (https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor)

## Edge effect (filter transient)
**Category:** signal
**Difficulty:** intermediate
**Definition:** The unreliable signal segment at the start and end of a filtered data segment, caused by the filter's impulse response extending beyond the available data boundaries. Duration is approximately inversely proportional to the filter's lowest cutoff frequency (T_settle ≈ 1/f_cutoff for a 1st-order IIR high-pass). Avoided in practice by filtering continuous data before epoching rather than epoch-by-epoch.
**Mathematical basis:** For IIR high-pass with cutoff f_c: T_settle ≈ 1/f_c seconds [APPROX]; for FIR of order M: edge contamination extends M/2 samples from segment boundary
**Brainstorm relevance:** Brainstorm filters continuous raw recordings by default, minimizing edge effects; filtering after epoching (wrong order) restarts the filter transient at every epoch boundary
**Related terms:** FIR filter, IIR filter, bandpass filter, epoching, filter order, pipeline ordering
**Source:** Tutorial 9 — PipelineEditor (https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor)

## SEEG bipolar reference
**Category:** signal
**Difficulty:** intermediate
**Definition:** A re-referencing scheme for stereoelectroencephalography in which the potential difference between adjacent contacts on the same electrode shaft is computed (x_bip = x_a - x_{a+1}). Eliminates common-mode noise, localizes the signal to inter-contact cortical or white-matter tissue, and is standard for SEEG interpretation and connectivity analysis. Both contacts of a bipolar pair must be excluded if either is bad.
**Mathematical basis:** x_{a,a+1}^{bip}[n] = x_a[n] - x_{a+1}[n]; common-mode rejection ratio improves with contact spacing uniformity
**Brainstorm relevance:** Applied via Re-reference > SEEG bipolar in the Pipeline Editor; must follow bad contact marking in pipeline order
**Related terms:** re-referencing, common average reference, SEEG, electrode shaft, common-mode noise, volume conduction
**Source:** Tutorial 9 — PipelineEditor (https://neuroimage.usc.edu/brainstorm/Tutorials/PipelineEditor)

---

## software

*(Populated by companion-writer during /project:generate-technical-companion)*

---

## statistics

*(Populated by companion-writer during /project:generate-technical-companion)*

---

## visualization

*(Populated by companion-writer during /project:generate-technical-companion)*

---

_Research and education only. Not medical advice._
_Last updated: 2026-05-06_
