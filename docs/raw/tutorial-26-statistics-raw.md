---
source_url: https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
tutorial_number: 26
tutorial_slug: statistics
fetched_at: 2026-05-04T00:00:00
links_found:
  - url: https://neuroimage.usc.edu/brainstorm/Introduction
    text: Introduction
  - url: https://neuroimage.usc.edu/bst/download.php
    text: Download
  - url: https://neuroimage.usc.edu/brainstorm/Installation
    text: Installation
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials
    text: Tutorials
  - url: https://neuroimage.usc.edu/forums/
    text: Forum
  - url: https://neuroimage.usc.edu/brainstorm/Training
    text: Courses
  - url: https://neuroimage.usc.edu/brainstorm/Community
    text: Community
  - url: https://neuroimage.usc.edu/brainstorm/Pub
    text: Publications
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Difference
    text: "25"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Statistics
    text: "26"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows
    text: "27"
  - url: https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting
    text: "28"
extraction_quality: partial
extraction_notes: WebFetch summarized content rather than returning full verbatim page text. Core concepts, methods, examples, and structure are captured. References include Maris & Oostendveld (2007). Two fetch attempts both returned summarized output.
---

# Tutorial 26: Statistics

## Authors
[CONTENT GAP: Author names not returned by WebFetch — expected: Francois Tadel, Elizabeth Bock, Dimitrios Pantazis, Richard Leahy, Sylvain Baillet based on other tutorials in series]

## Overview

This comprehensive guide covers statistical testing methods for analyzing brain responses in MEG/EEG data, specifically using an auditory oddball experiment to test differences between deviant and standard beeps.

---

## Key Concepts

### Random Variables and Distributions

"We are interested in comparing the brain signals recorded for two populations or two experimental conditions A and B." Data distributions can be visualized through histograms and tested for normality using the Shapiro-Wilk test.

### Hypothesis Testing Framework

Statistical inference follows these steps:
- Define null hypothesis (H0: "A=B") and alternative hypothesis
- State assumptions about samples
- Select appropriate test statistic
- Calculate p-value representing probability of observing results under null hypothesis
- Reject null hypothesis if p-value < significance level α

---

## Parametric vs. Nonparametric Tests

### Parametric Tests — Student's t-test

These assume data follows normal distributions and use parameters like mean and variance. Variants include:
- One-sample t-test (testing against known mean)
- Dependent t-test (paired samples)
- Independent two-sample tests (equal or unequal variance)

The test works well with "unbalanced number of samples" and requires "very little memory" for computation.

### Multiple Comparisons Correction

**Bonferroni Correction**: Sets significance cutoff at α/Ntest. Very conservative for correlated tests (adjacent sensors/time points).

**FDR (False Discovery Rate)**: The Benjamini-Hochberg procedure controls expected proportion of false positives rather than probability of any false positive. Generally less conservative than Bonferroni while controlling type I error rates. FDR is a good choice for correcting p-values for multiple comparisons.

### Nonparametric Permutation Tests

These methods "do not require any assumption on the distribution of the data." They:
- Assume exchangeability under null hypothesis
- Build permutation distribution through Monte Carlo sampling
- Compare observed statistic to randomization distribution
- Require substantial memory and computation time

**Cluster-based Correction**: Using FieldTrip integration, this nonparametric approach groups neighboring channels, time points, or frequency bins into clusters. The test statistic becomes the largest cluster extent rather than individual values. This solves the multiple comparisons problem but provides less spatial-temporal specificity in results.

[NOTE: "Cluster-based approach just allows us to report that the two conditions are different, without specifying where or when."]

---

## Practical Considerations

### When to Use Parametric vs. Nonparametric

Parametric tests suit normally-distributed data with "optimized" estimation. Nonparametric tests offer reliability for non-normal distributions but require "a lot more memory" and computation time.

### Data Distribution Checks

The Shapiro-Wilk normality test and Q-Q plots help assess whether data meet parametric test assumptions. Time-frequency power and rectified source values typically violate normality assumptions.

### Central Limit Theorem

Group-level analyses (testing subject averages) tend toward normal distributions even when individual trial distributions are non-normal, making parametric tests more appropriate at the group level.

### Sample Size Concerns

The tutorial emphasizes that observed effects without statistical significance testing depend on arbitrary amplitude thresholds. Formal testing requires adequate sample sizes; fewer than 10 subjects typically cannot show very significant effects.

### Directionality Problem

Relative t-statistics lack meaningful sign interpretation at the source level due to dipole orientation effects. Combining t-test results with difference-of-means calculations (using absolute values) reveals effect directionality.

### Source-Level Statistics

Non-rectified current density maps can use parametric tests (follow normal distributions), but "rectified source maps" show "definitely not" normal distributions, requiring nonparametric approaches instead.

---

## Implementation Examples

### Example 1: Parametric t-test on Recordings

Extract values from specific sensors at specific times, then run parametric t-tests. The tutorial demonstrates testing sensor MLP57 at 160ms across all trials from both standard and deviant conditions.

### Example 2: Permutation Testing

Nonparametric equivalent to parametric t-test, requiring substantially more RAM and computation time. Results typically match parametric tests when data meet normality assumptions.

### Example 3: Cluster-Based Correction

Apply FieldTrip's cluster-based approach on the same recording data, producing spatio-temporal clusters rather than individual data point statistics.

### Example 4: Source-Level Testing

Extend testing to source reconstructions. Non-rectified current density maps follow normal distributions; rectified maps do not, so parametric tests are inappropriate for absolute values.

### Example 5: Scout-Based Testing

Test specific regions of interest directly, reducing multiple comparisons burden and computation demands compared to whole-brain source testing.

### Example 6: Time-Frequency Analysis

Test time-frequency decompositions using permutation approaches on individual trial spectrograms. Power values are non-normally distributed, making nonparametric methods more appropriate.

---

## File Structure and Output

Statistical test results are saved with:
- **pmap**: p-values for all data points
- **tmap**: t-values for all data points
- **df**: degrees of freedom
- **Correction**: Type of multiple comparison correction applied

---

## Advanced Topics

### Converting Statistic Results
Apply statistical thresholds to convert stat files into regular matrices for further processing.

### Simulating Recordings from Scouts
Map thresholded scout time series back onto the cortex and simulate MEG recordings. Input signals must correspond to "minimum norm current density maps" with appropriate physical units rather than statistical t-values. Useful for validating localization.

### SPM Export
Alternative workflows for exporting data to SPM for independent statistical analysis.

---

## Reference Materials

- Maris & Oostendveld (2007): Nonparametric statistical testing of EEG- and MEG-data
- FieldTrip documentation
- FieldTrip video tutorials
- Forum discussions: common questions about multiple comparisons, cluster neighborhoods, and citation practices for nonparametric tests

---

## Internal Links

- [Introduction](https://neuroimage.usc.edu/brainstorm/Introduction)
- [Download](https://neuroimage.usc.edu/bst/download.php)
- [Installation](https://neuroimage.usc.edu/brainstorm/Installation)
- [Tutorials](https://neuroimage.usc.edu/brainstorm/Tutorials)
- [Forum](https://neuroimage.usc.edu/forums/)
- [Courses](https://neuroimage.usc.edu/brainstorm/Training)
- [Community](https://neuroimage.usc.edu/brainstorm/Community)
- [Publications](https://neuroimage.usc.edu/brainstorm/Pub)
- [Tutorial 25: Difference](https://neuroimage.usc.edu/brainstorm/Tutorials/Difference)
- [Tutorial 27: Workflows](https://neuroimage.usc.edu/brainstorm/Tutorials/Workflows)
- [Tutorial 28: Scripting](https://neuroimage.usc.edu/brainstorm/Tutorials/Scripting)

[CONTENT GAP: Full step-by-step process instructions with exact menu paths, parameter values, and screenshots were not captured due to WebFetch summarization. The six implementation examples likely contain detailed UI navigation steps.]
