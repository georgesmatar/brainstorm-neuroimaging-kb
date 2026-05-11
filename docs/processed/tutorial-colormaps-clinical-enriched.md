---
agent: epilepsy-clinician
source_tutorial: colormaps
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Colormaps
enriched_at: 2026-05-05T00:00:00
medical_disclaimer: "RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE. Consult qualified epileptologists for clinical decisions."
---

# Epilepsy Clinician Enrichment: Tutorial 18 — Colormaps

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**

---

## Clinical Motivation

At first glance, colormap configuration appears to be a cosmetic software preference. From a clinical
epilepsy neuroimaging perspective, it is considerably more consequential than that. The colormap and
its amplitude-mapping settings are the final transformation between a computed neural quantity — source
power, statistical Z-score, spectral amplitude — and the visual judgment made by a researcher or
clinician reading the image. A poorly chosen colormap does not merely look unappealing; it can suppress
genuine signal, exaggerate noise, and produce apparent "hotspots" in source images that have no
counterpart in the underlying data.

In the context of pre-surgical epilepsy evaluation, Brainstorm-generated source localization images
(Tutorials 22-23), time-frequency maps (Tutorial 24), and statistical contrasts (Tutorial 26) are
produced for research analysis and, in some center workflows, are presented at multidisciplinary
epilepsy surgery conferences alongside MRI, PET, SPECT, and scalp EEG findings. The credibility and
interpretability of those images depends partly on visualization standards that this tutorial addresses.

This tutorial is most directly relevant to the Phase I non-invasive evaluation workflow, where
results from distributed source imaging, spike mapping, and high-frequency oscillation (HFO) detection
are compiled into a visual picture of the putative seizure onset zone. The same considerations apply
to Phase II SEEG data that is visualized as source projections or contact-level time-frequency maps.

---

## Step-by-Step Clinical Notes

### Step 1: Accessing Colormap Menus

**Clinical relevance:** Brainstorm maintains independent colormaps for anatomy, EEG/MEG sensor
recordings, source maps, statistical maps, and time-frequency displays. In a pre-surgical workup
research workflow, a researcher will typically have anatomy surfaces, sensor topographies, source
amplitude maps, and statistical contrast maps open simultaneously. Understanding that each data type
has its own colormap prevents inadvertent changes to the anatomy display scale while adjusting
source map settings — a mistake that could, for example, make a focal cortical dysplasia (FCD)
MRI overlay appear incorrectly normalized.

**Pre-surgical evaluation phase:** Phase I (non-invasive) and Phase II (invasive SEEG/ECoG) —
applies to any visualization step in the workflow.

**Syndrome-specific notes:** Applicable to all focal epilepsy syndromes (TLE, FLE, FCD, MRI-negative
epilepsy). MRI-negative epilepsy (MRE) deserves particular mention: in this population, researchers
rely most heavily on source imaging and connectivity maps because structural MRI provides no
localizing information. The quality of the colormap settings directly affects the legibility of
subtle source amplitude gradients that may represent the only converging evidence for a putative
seizure onset zone.

**Drug resistance context:** Not directly applicable at this step.

---

### Step 2: Configuring Standard Color Arrays

**Clinical relevance:** The choice between perceptually uniform colormaps (viridis, magma) and
non-uniform colormaps (jet, rainbow) has known consequences for neuroimaging interpretation. The
jet colormap, which remains widely used in legacy publications, creates sharp artificial boundaries
at blue-cyan and yellow-red transitions. In epilepsy source imaging, these artificial boundaries can
appear as focal "hotspots" that a reader could misinterpret as localizing evidence for the seizure
onset zone.

This is not a hypothetical concern. Borland and Taylor (2007) described how the rainbow/jet colormap
produces false contour lines and misleads readers about data topology. Subsequent computational
neuroimaging work has confirmed that this effect extends to EEG/MEG source maps and fMRI activation
maps. [CITATION NEEDED: neuroimaging-specific colormap perceptual uniformity literature]

For epilepsy research publications presenting source localization results, the field is moving toward
perceptually uniform colormaps as a reporting standard, though no universal consensus guideline has
been published for epilepsy neuroimaging specifically. [UNCERTAIN: formal consensus publication on
epilepsy neuroimaging colormap standards]

**Pre-surgical evaluation phase:** Phase I (non-invasive); applies to any research visualization
of source images.

**Syndrome-specific notes:** FCD research is particularly affected. FCD lesions on source maps
typically present as subtle, spatially confined elevations in gamma-band or HFO power. With a
non-uniform colormap, these subtle elevations can be masked in the yellow-green perceptual plateau
of jet, or alternatively, noise in the same spectral range can appear artificially prominent if it
falls in the jet colormap's perceptually steep blue-to-cyan transition zone.

**Drug resistance context:** Research on source-based biomarkers of drug-resistant epilepsy (DRE)
relies on quantitative amplitude or power differences between patient and control groups, or between
seizure-free and non-seizure-free surgical outcome groups. These are investigational research
applications. The integrity of those quantitative comparisons depends on consistent and perceptually
faithful colormap settings across all figures in a study. ILAE 2010 defines drug resistance as
failure of adequate trials of two tolerated, appropriately chosen, and used antiseizure drug
schedules to achieve sustained seizure freedom; research investigating neuroimaging correlates of
DRE must apply rigorous methodological standards including visualization standards.

---

### Step 3: Creating Custom Color Arrays

**Clinical relevance:** Research centers that present neuroimaging results at multidisciplinary
epilepsy surgery conferences often have institutional standards for figure presentation. Custom
colormaps in Brainstorm allow a research group to match those standards, ensuring that source
localization images presented alongside MRI overlays, FDG-PET images, and SPECT subtraction maps
use a consistent, institution-specific color encoding.

A practically important use case is diverging colormaps for statistical contrast maps. When comparing
ictal versus interictal source power, or patient versus control group activity, the underlying data
is signed: positive values represent greater activity in condition A, negative values in condition B.
A sequential colormap (viridis) applied to signed data obscures this directionality. A custom
diverging colormap (e.g., blue-white-red) makes this distinction visually immediate. This matters
because the clinical interpretation of "increased ictal source power in region X" is qualitatively
different from "decreased source power in region X" and they should never be visually indistinguishable.

**Pre-surgical evaluation phase:** Primarily relevant to research reporting of Phase I and Phase II
data. Not a clinical decision tool.

**Syndrome-specific notes:** Relevant to any syndrome requiring group-level statistical source
imaging comparisons.

**Drug resistance context:** Investigational. Research groups using Brainstorm for DRE biomarker
studies benefit from custom colormaps that match publication standards for consistency across the
literature.

---

### Step 4: Color Mapping — Minimum/Maximum Bounds

**Clinical relevance:** This step carries the highest clinical relevance of any step in this
tutorial. The choice between Global and Local maximum mapping fundamentally determines what the
researcher sees in a source or sensor topography image.

**Global maximum** is essential for any analysis where the amplitude of an event relative to
background matters — which is nearly every clinically motivated analysis in epilepsy neuroimaging:

- Interictal epileptiform discharge (IED) source mapping: the IED peak should appear as the
  highest-amplitude event in a recording relative to background. With Local maximum mapping,
  background activity at any time point would appear as colorful and prominent as the IED peak,
  making source localization visually indeterminate.
- Ictal vs. interictal source amplitude comparison: comparing source power during seizure onset
  versus interictal baseline requires Global or Custom mapping so that both epochs are referenced
  to the same color scale.
- High-frequency oscillation (HFO) detection research: HFOs in the ripple (80-250 Hz) and fast
  ripple (250-500 Hz) bands are low-amplitude events. A Local maximum colormap applied to a
  broadband source power map will make background spindle activity in the same frequency range
  appear equivalent to a true HFO event. [CITATION NEEDED: HFO source imaging and visualization
  methodology literature]

**Local maximum** is appropriate for exploratory, non-quantitative review of spatial topography
patterns where the researcher is interested only in "where is the maximum at this moment" rather
than "how large is this event compared to other events." It is explicitly noted in the Brainstorm
tutorial documentation as potentially misleading for magnitude assessment.

**Custom bounds** with pre-specified amplitude ranges (e.g., in femtotesla for MEG or microvolts
for EEG) are the most rigorous option for publication figures, as they ensure full reproducibility
of the visual representation.

**The [-max, max] symmetrical range** option is critical for signed data. Diverging activity patterns
in SEEG contact voltage maps — where some contacts show increased discharge rate and others show
decreased activity during seizure — require a zero-anchored symmetric color scale. Using [min, max]
asymmetric mapping would shift the perceptual neutral point away from zero, misleading the reader
about which contacts are above and below baseline.

**Pre-surgical evaluation phase:** Phase I (non-invasive source imaging, sensor topography);
Phase II (SEEG time-frequency maps, contact-level activation maps).

**Syndrome-specific notes:**
- TLE (Temporal Lobe Epilepsy): hippocampal source amplitude at IED peak must be compared to
  background using Global mapping to assess lateralization confidence.
- FLE (Frontal Lobe Epilepsy): frontal lobe seizures propagate rapidly; ictal source maps must
  use consistent amplitude scaling to distinguish true onset from rapid propagation artifact.
- MRI-negative epilepsy: particularly dependent on correct amplitude mapping because there is no
  structural anchor — the source image is the primary localizing evidence, and its integrity is
  paramount.

**Drug resistance context:** Investigational research using source imaging to identify neuroimaging
biomarkers of DRE (e.g., increased gamma-band power in the putative seizure onset zone) requires
Global or Custom amplitude mapping with explicitly reported bounds for reproducibility. This is a
research application only; no source imaging amplitude biomarker for DRE is currently in clinical use.

---

### Step 5: Colormap Management — Saving, Resetting, Display Options

**Clinical relevance:** In multi-patient research studies, consistent colormap configuration across
all subjects is a methodological requirement. If colormap settings drift between sessions (e.g., a
researcher inadvertently adjusts brightness by dragging the colorbar), the visual comparison of
source maps across patients becomes unreliable. Understanding the auto-save behavior and the reset
mechanism protects against this.

Hiding the colorbar in contact sheet exports and multi-panel publication figures is important for
figure legibility, but the colorbar (with its scale bar) must be included in at least one figure
panel of any publication showing amplitude data — removing the colorbar from a figure without
providing the scale elsewhere renders the quantitative information in the image uninterpretable.

**Pre-surgical evaluation phase:** Administrative/workflow step relevant throughout all phases.

**Syndrome-specific notes:** Not syndrome-specific.

**Drug resistance context:** Not directly applicable.

---

### Step 6: Perceptually Uniform Colormaps — viridis, magma, Turbo

**Clinical relevance:** The adoption of perceptually uniform colormaps in neuroimaging is a
methodological improvement with direct relevance to the reliability of visual analysis in epilepsy
research. The core argument is straightforward: if equal data differences must produce equal
perceived color differences, then the colormap must have linear lightness (L*) progression in
perceptual color space (CIELAB). The jet colormap fails this criterion; viridis, magma, and Turbo
meet it to varying degrees.

Borland and Taylor (2007) demonstrated that rainbow colormaps (of which jet is an instance) produce
false contour lines visible to observers, with the steep perceptual transitions creating artificial
"edges" that can be misread as anatomical or functional boundaries. [CITATION: Borland D, Taylor RM.
(2007). Rainbow color map (still) considered harmful. IEEE Computer Graphics and Applications. 27(2):14-17.]

For epilepsy source imaging, the consequence is that jet colormaps applied to distributed source
maps can create apparent focal maxima (hotspots) that are colormap artifacts rather than true
localizing features. This is particularly dangerous in MRI-negative epilepsy where the researcher
has no structural image to anchor the source map interpretation.

Colorblind accessibility is a separate but related concern. Approximately 8% of males and 0.5% of
females have red-green color vision deficiency. viridis was explicitly designed to be colorblind-safe
(deuteranopia, protanopia). Turbo is not fully colorblind-safe. [UNCERTAIN: whether Brainstorm's
Turbo implementation has been evaluated for colorblind accessibility — source does not address this]
For any figure that may be reviewed by a colorblind team member or published in a journal with
accessibility requirements, viridis is the more appropriate choice.

**Pre-surgical evaluation phase:** Relevant to all visualization steps in Phase I and Phase II
research workflows.

**Syndrome-specific notes:** Particularly important for MRI-negative epilepsy and FCD research,
where source map hotspots represent the primary localizing evidence and the risk of colormap
artifact being mistaken for a true finding is highest.

**Drug resistance context:** Investigational research investigating source imaging biomarkers of
DRE should use perceptually uniform colormaps and report colormap choice as a methodological
parameter. This is consistent with reproducible research standards being increasingly required
by neuroimaging journals. [CITATION NEEDED: neuroimaging reproducibility standards literature]

---

## Surgery Outcome Evidence Base

This tutorial does not directly address surgery outcome prediction. However, the indirect link is
important to articulate: source localization images generated in Brainstorm (Tutorials 22-23) are
used in research contexts to characterize the seizure onset zone, and the accuracy of that
characterization has been studied in relation to surgical outcomes.

Research on non-invasive source localization and surgical outcomes includes:

- Studies comparing spike source imaging localization with SEEG-confirmed seizure onset zones.
  [CITATION NEEDED: systematic review of EEG source imaging vs. SEEG concordance]
- Research on whether MRI-negative patients with concordant non-invasive findings achieve
  comparable seizure freedom rates to MRI-positive patients after resective surgery.
  [CITATION NEEDED: MRI-negative surgery outcome meta-analysis]

The visualization quality addressed in this tutorial (colormap choice, amplitude mapping) affects
the researcher's ability to correctly identify source localization maxima. A colormap artifact
mistaken for a true source localization peak — or a true peak suppressed by poor amplitude
mapping — would affect the quality of the pre-surgical hypothesis, which in turn affects SEEG
implantation strategy and ultimately surgical outcome.

**RESEARCH AND EDUCATION ONLY. Outcome statistics vary by center, patient selection, syndrome,
and technique. Individual results vary. These statements are from published research and do not
constitute clinical predictions.**

Engel Classification (reference): Class I = seizure freedom (Ia: completely free; Ib: non-disabling
auras only); Class II = worthwhile improvement; Class III = worthwhile improvement doubtful;
Class IV = no improvement.

ILAE Outcome Scale (reference): 1 = completely seizure free; 2 = 3 or fewer seizure days per year;
3 = 50% or greater reduction; 4 = less than 50% reduction to 100% increase; 5 = more than 100%
increase; 6 = death.

---

## Drug Resistance Research Context

Drug-resistant epilepsy (DRE) is defined by the ILAE 2010 criteria as failure of adequate trials
of two tolerated, appropriately chosen and used antiseizure drug schedules (whether as monotherapy
or in combination) to achieve sustained seizure freedom. Approximately 30% of people with epilepsy
develop DRE. [CITATION NEEDED: Kwan et al., 2010. Epilepsia.]

Research on neuroimaging biomarkers of DRE — including source imaging amplitude markers, network
topology measures, and spectral power patterns — is investigational only. No source imaging
colorimetric or amplitude finding is in clinical use as a DRE biomarker. The visualization
standards addressed in this tutorial are prerequisites for methodologically sound DRE biomarker
research, not tools for clinical DRE classification.

Specifically: research groups using Brainstorm to compare source power maps between drug-responsive
and drug-resistant patient groups must use:
- Consistent, pre-specified colormap settings across all subjects (not auto-adjusted Local maxima)
- Perceptually uniform colormaps to avoid systematic visualization artifacts
- Custom amplitude bounds referenced to a physiologically meaningful scale (not patient-specific local maxima)
- Reported colormap name, amplitude range, and normalization method in their methods section

These requirements are analogous to the requirement to report MRI acquisition parameters in
structural neuroimaging studies — they are methodological prerequisites for reproducible research,
not clinical decision tools.

---

## Ethics Note

Visualization standards carry an underappreciated ethical dimension in clinical epilepsy research.
Source localization images created in Brainstorm, when presented at multidisciplinary epilepsy
surgery conferences, contribute to the team's hypothesis about the seizure onset zone. If those
images contain colormap artifacts — apparent hotspots that do not reflect the underlying data —
they could influence the team's thinking about which brain region to target for SEEG implantation
or resection, even when the images are nominally presented as research context rather than
clinical guidance.

The ethical principle at stake is that research tools presented in clinical contexts should not
systematically mislead. Using jet colormaps that create artificial focal maxima in source images,
or using Local maximum mapping that makes background activity appear equivalent to ictal discharge
peaks, introduces a systematic bias in how the data is presented — even if no individual step
is fraudulent.

Researchers using Brainstorm source imaging in any context adjacent to clinical decision-making
are advised to:
1. Use perceptually uniform colormaps (viridis or magma) for all source and statistical maps.
2. Use Global or Custom amplitude mapping for any comparison between events or conditions.
3. Report colormap and amplitude mapping parameters in any presentation or publication.
4. Be explicit with clinical team members about the difference between research-context source
   images and clinically validated diagnostic tools.

The boundary between research tool and clinical decision support is ethically load-bearing and
must be maintained explicitly, not implicitly.

---

## Visualization Standards Summary for Epilepsy Neuroimaging Research

The following represents a practical synthesis for researchers using Brainstorm in epilepsy
pre-surgical evaluation research. These are research recommendations, not clinical guidelines.

| Data type | Recommended colormap | Amplitude mapping | Range option |
|---|---|---|---|
| IED source amplitude | viridis or magma | Global | [min, max] or Custom |
| Ictal source power | viridis or magma | Global or Custom | [min, max] or Custom |
| Statistical contrast (ictal vs. interictal) | Custom diverging (blue-white-red) | Custom | [-max, max] |
| SEEG time-frequency power | magma or viridis | Global or Custom | [min, max] |
| Anatomy surface overlay | gray or bone | Custom | [min, max] |
| HFO detection map | magma | Custom (physiological bounds) | [min, max] |

[EXPERT NOTE: These recommendations are based on general perceptual uniformity principles and
common neuroimaging reporting practices, not on a published epilepsy-specific visualization
standard. No consensus guideline for epilepsy neuroimaging visualization has been published
as of the knowledge cutoff date.]

---

**RESEARCH AND EDUCATION ONLY. NOT MEDICAL ADVICE.**
**Consult qualified epileptologists and neurosurgeons for all clinical decisions.**
**Outcome statistics are from published research; individual results vary.**
**All claims about drug resistance biomarkers are hedged as investigational research only.**
