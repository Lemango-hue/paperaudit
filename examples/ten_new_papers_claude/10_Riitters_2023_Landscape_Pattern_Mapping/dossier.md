# Review dossier — 10_Riitters_2023_Landscape_Pattern_Mapping

**Mapping landscape ecological patterns using numeric and categorical maps**

Verdicts by: anthropic:claude-haiku-5-5

> **Recommendation: Minor revision** (confidence low)
> **4** VERIFIED · **0** CONTRADICTED · **10** CANNOT BE ASSESSED
> **85 of 85 citations** re-opened in the source files and confirmed
>
> **What matters most**
> 1. The benchmarks compare execution time without showing that each package computes the same quantity with the same settings. Number of gray levels, quantization, neighbor or shift rule, and ordered versus symmetric co-occurrence matrices all matter. The landscapemetrics pairs also differ by name and likely by formula (e.g., lsm_l_contag vs EvennessOrderedAdj, lsm_l_siei vs GSEvenness). The speed differences may partly reflect different workloads. Output agreement between packages should be checked and settings reported. [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · results · sentence p10.s5]
> 2. Headline claim 6 is stated, but the tool found no independent passage or data cell that checks it: Comparisons of computational efficiency indicate a substantial GraySpatCon advantage over related software… [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 1 · abstract · sentence p1.s14]
> 3. Headline claim 7 is stated, but the tool found no independent passage or data cell that checks it: GraySpatCon showed a significant advantage in computational efficiency compared with alternate software. [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · conclusion · sentence p11.s22]

| # | Claim | Status | Basis | Page |
|---|---|---|---|---|
| 1 | Landscape ecologists traditionally use raster maps of classified features and… | VERIFIED | text only | 1 |
| 2 | GraySpatCon calculates and maps a variety of landscape pattern metrics from… | VERIFIED | text only | 1 |
| 3 | The 51 GraySpatCon metrics are calculated from the frequencies of input pixel… | VERIFIED | text only | 1 |
| 4 | GraySpatCon conducts either a moving window analysis producing a continuous… | CANNOT BE ASSESSED | related verified claims | 1 |
| 5 | In the R desktop environment, we demonstrate several metrics using an example… | VERIFIED | text only | 1 |
| 6 | Comparisons of computational efficiency indicate a substantial GraySpatCon… | CANNOT BE ASSESSED | text only | 1 |
| 7 | GraySpatCon showed a significant advantage in computational efficiency… | CANNOT BE ASSESSED | text only | 11 |
| 8 | Through these efforts we hope to stimulate increased attention to application… | CANNOT BE ASSESSED | text only | 11 |
| 9 | In the moving window comparisons, GraySpatCon was substantially faster than… | CANNOT BE ASSESSED | text only | 11 |
| 10 | In the global analysis comparisons, GraySpatCon was substantially faster than… | CANNOT BE ASSESSED | text only | 11 |
| 11 | The stability of the maximum Gini-Simpson metric value across window sizes… | CANNOT BE ASSESSED | text only | 9 |
| 12 | Perception of pattern depends on the observer, so the choice of metrics and… | CANNOT BE ASSESSED | text only | 8 |
| 13 | Ecologists use scalograms to suggest scale domains over which pattern-process… | CANNOT BE ASSESSED | text only | 9 |
| 14 | Alternate software may be required for metrics not implemented in GraySpatCon,… | CANNOT BE ASSESSED | text only | 11 |

## Summary

The paper introduces GraySpatCon, an open-source tool for calculating and mapping 51 landscape pattern metrics from both the patch-corridor-matrix and landscape gradient conceptual models, using either categorical or numeric raster maps. Metrics are derived from pixel value frequencies and/or pixel adjacencies, and the tool supports moving window analysis producing continuous maps as well as global analysis yielding single values. The authors describe an implementation in the GuidosToolbox desktop application for interactive use and demonstrate several metrics in R using a percent tree cover map, including a multi-scale moving window analysis to identify scale domains. They report substantially better computational efficiency than related R software.

**Key findings of this review**

- Headline claim 6 is stated, but the tool found no independent passage or data cell that checks it: Comparisons of computational efficiency indicate a substantial GraySpatCon advantage over related software… [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 1 · abstract · sentence p1.s14]
- Headline claim 7 is stated, but the tool found no independent passage or data cell that checks it: GraySpatCon showed a significant advantage in computational efficiency compared with alternate software. [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · conclusion · sentence p11.s22]
- Headline claim 8 is stated, but the tool found no independent passage or data cell that checks it: Through these efforts we hope to stimulate increased attention to application of numeric maps in ecology and… [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · conclusion · sentence p11.s26]

## Expert assessment

The paper introduces GraySpatCon, an open-source program that computes 51 pixel-based pattern metrics for categorical or numeric rasters, either in moving windows or globally. It illustrates the program on a percent tree cover map and benchmarks it against glcm, fastGLCM and landscapemetrics. The software description is clear and reproducible. The efficiency claim and the scale-domain illustration are weaker: the benchmarks do not show that the competing packages compute equivalent quantities, and the plateau in the scalogram may come from the bounds of the metric rather than from landscape structure.

**Do the conclusions follow from the evidence?** Only in part. Functionality and availability are well documented. The claimed 'significant advantage in computational efficiency' rests on a few timing trials whose computational equivalence across packages is not demonstrated, and no statistical test was done. “our comparisons with alternate software indicated a significant advantage in computational efficiency” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · conclusion · sentence p11.s22]

**Major concerns**

- The benchmarks compare execution time without showing that each package computes the same quantity with the same settings. Number of gray levels, quantization, neighbor or shift rule, and ordered versus symmetric co-occurrence matrices all matter. The landscapemetrics pairs also differ by name and likely by formula (e.g., lsm_l_contag vs EvennessOrderedAdj, lsm_l_siei vs GSEvenness). The speed differences may partly reflect different workloads. Output agreement between packages should be checked and settings reported. “We compared Gray- SpatCon moving window analyses of four second-order Haralick [43] texture metrics with the R packages glcm [34] and fastGLCM [35] (Table 3).” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · results · sentence p10.s5]

**Minor concerns**

- Timings are the mean of three trials on one machine using Sys.time. For landscapemetrics lsm_l_siei, only one trial finished. No variability is reported, and it is unclear whether file input/output for the external executable is included. 'Significant' should be softened or supported with replicate variability. “1One trial completed in this time; two others were stopped after 3 hours.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s10]
- The landscapemetrics moving-window comparison uses only a 3x3 window, while other analyses use 31x31. How relative performance scales with window size and map size is therefore untested. “for practical reasons the smallest possible window size was used” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · Table 4 · sentence p11.s1]
- Global-analysis differences are sub-second for two metrics (0.18 vs 0.17 s; 0.36 vs 0.17 s). At these times, fixed overheads likely dominate, so 'substantially faster' adds little practical information. “In the global analysis comparisons, GraySpatCon was substantially faster than landscapemetrics for two of the three metrics tested.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s18]

**Strengths**

- The metric definitions are explicit, including the ordered versus unordered adjacency construction. The paper also states which metrics are meaningless for nominal or numeric inputs. “for example, the correlation metric is meaningless when using nominal data, and the landscape mosaic metric is meaningless when using numeric data” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 3 · methods · sentence p3.s9]
- Source code, executables, example data and R scripts are released under CC0, and the R scripts were reviewed by colleagues. This makes the examples and benchmarks reproducible. “the source code for GraySpatCon is distributed on GitHub under CC0 (CC0 1.0 Universal [CC0 1.0] Public Domain Dedication)” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · conclusion · sentence p11.s25]
- The authors explicitly acknowledge redundancy among metrics and caution against indiscriminate use. “We recognize the algebraic and geometric correlations among many of the metrics, and we do not advocate mindless calculation or application of them.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 3 · methods · sentence p3.s12]

Written by claude-opus-5-5; every point quotes the passage it rests on, and each quote was found again in the paper. It does not change any status above.

## Main claims

1. Landscape ecologists traditionally use raster maps of classified features and metrics suggested by the patch-corridor-matrix model, with less attention given to the landscape gradient model and numeric raster maps.  
   Stated at [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 1 · abstract · sentence p1.s7], [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 1 · abstract · sentence p1.s8]
2. GraySpatCon calculates and maps a variety of landscape pattern metrics from both conceptual models using either categorical or numeric maps.  
   Stated at [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 1 · abstract · sentence p1.s9]
3. The 51 GraySpatCon metrics are calculated from the frequencies of input pixel values and/or the pixel value adjacencies in an analysis region.  
   Stated at [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 1 · abstract · sentence p1.s10]
4. GraySpatCon conducts either a moving window analysis producing a continuous map of a pattern metric, or a global analysis producing a single metric value.  
   Stated at [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 1 · abstract · sentence p1.s11]
5. In the R desktop environment, we demonstrate several metrics using an example map of percent tree cover and illustrate a multi-scale moving window analysis to identify scale domains.  
   Stated at [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 1 · abstract · sentence p1.s13]
6. Comparisons of computational efficiency indicate a substantial GraySpatCon advantage over related software in the R environment.  
   Stated at [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 1 · abstract · sentence p1.s14]
7. GraySpatCon showed a significant advantage in computational efficiency compared with alternate software.  
   Stated at [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · conclusion · sentence p11.s22]
8. Through these efforts we hope to stimulate increased attention to application of numeric maps in ecology and related fields, and consistent treatment of nominal and numeric data where appropriate.  
   Stated at [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · conclusion · sentence p11.s26]
9. In the moving window comparisons, GraySpatCon was substantially faster than all three alternatives (glcm, fastGLCM, and landscapemetrics).  
   Stated at [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s17], [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · results · sentence p10.s5]
10. In the global analysis comparisons, GraySpatCon was substantially faster than landscapemetrics for two of the three metrics tested.  
   Stated at [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s18]
11. The stability of the maximum Gini-Simpson metric value across window sizes from 11x11 to 25x25 pixels suggests a plausible scale domain.  
   Stated at [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 9 · results · sentence p9.s8]
12. Perception of pattern depends on the observer, so the choice of metrics and resulting interpretations vary with study circumstances.  
   Stated at [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 8 · results · sentence p8.s5], [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 8 · results · sentence p8.s6]
13. Ecologists use scalograms to suggest scale domains over which pattern-process relationships may be stable.  
   Stated at [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 9 · results · sentence p9.s4]
14. Alternate software may be required for metrics not implemented in GraySpatCon, but the limited comparisons are a compelling argument to consider GraySpatCon when there is a choice.  
   Stated at [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s19]

## Evidence check

### Claim 1 — VERIFIED

Basis: text only

The abstract and introduction passages state that the patch-corridor-matrix model and categorical maps have dominated, with less attention to the gradient model and numeric maps, which matches the claim's interpretation. The passages are the paper's own framing rather than measured attention counts, so the 'traditionally' and 'less attention' characterization is asserted rather than quantified. The cited passages state the result.
- supports: “Despite the popularity of the patch-corridor-matrix conceptual model, its focus on metrics which describe discrete patches in fixed-area landscapes is inconsistent with the landscape gradient conceptual model,” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 2 · introduction · sentence p2.s8]
- context: “The advent of maps portraying numeric data (e.g., surface maps of greenness or percent vegetation cover) has contributed to the growing popularity of an alternate conceptual model known as the landscape gradient” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 2 · introduction · sentence p2.s2]
- related passage (not independent): “patch-corridor-matrix conceptual model [18] and spawned a generation of software for analysis of categorical maps [4]” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 2 · introduction · sentence p2.s1]
- issue: The claim of relative attention is a qualitative assertion; no bibliometric or usage data are presented to quantify the imbalance.

### Claim 2 — VERIFIED

Basis: text only

The passages state that GraySpatCon computes 51 metrics for both categorical and numeric inputs and produces maps via moving windows, matching the claim. Minor nuance: some metrics are not meaningful for all data types, and numeric data must be quantized to integers 0-100, which the claim does not mention. The cited passages state the result.
- supports: “to support analysis of a wide range of landscape pattern metrics used by landscape ecologists, including metrics applicable to categorical or numeric raster input data.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 2 · introduction · sentence p2.s7]
- related passage (not independent): “The 51 GraySpatCon metrics are calculated from frequencies of input pixel values and/or pixel value adjacencies,” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 2 · methods · sentence p2.s13]
- related passage (not independent): “Because quantized numeric data are ordinal and therefore categorical, all the metrics can be calculated for a given input map.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 3 · methods · sentence p3.s8]
- context: “in which landscape pattern is a spatially continuous property of a landscape.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 2 · introduction · sentence p2.s8]
- issue: Claim omits that numeric inputs must be quantized to integers in [0,100] and that some metrics are meaningless for certain data types (p3.s7, p3.s9).

### Claim 3 — VERIFIED

Basis: text only

Methods passages state directly that the 51 metrics are computed from pixel value frequencies and/or adjacencies in the analysis window, matching the claim; the table entries confirm metrics fall into both categories (IT column O vs A). The cited passages state the result.
- supports: “The 51 GraySpatCon metrics are calculated from frequencies of input pixel values and/or pixel value adjacencies,” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 2 · methods · sentence p2.s13]
- related passage (not independent): “Depending on the metric, the moving window algorithm tracks the changing pixel values in a window (summarized in a frequency distribution) and/or the changing pixel value adjacencies in a window (summarized in an adjacency matrix, also known as a co-occurrence matrix).” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 2 · methods · sentence p2.s19]
- context: “Notation for metrics based on the frequency of pixel values (gray levels)” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 5 · methods · sentence p5.s3]
- context: “Notation for metrics based on the frequency of pixel value (gray level) adjacencies” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 5 · methods · sentence p5.s19]
- related passage (not independent): “• M x = GraySpatCon metric: 1, 2, 3, …, 51 (see Section 4) • F x = output map precision: 1 = 8-bit, 2 = 32-bit float.” [10_Riitters_2023_Landscape_Pattern_Mapping · supplements/S1_File_GuidosToolbox_guide.pdf · p. 6 · body · sentence p6.s3]
- issue: Claim is generic; passages describe 'analysis window' (moving window or global extent), which is consistent with 'analysis region'.

### Claim 4 — CANNOT BE ASSESSED

Basis: related verified claims · text check: the passages state the claim

**No passage matching this claim was found by the tool; supported by claims 2, 3 (VERIFIED), which share its key terms.**

**Why it cannot be assessed:** It describes what the method does; only running the method on the data would check it, and no output of it in the paper or the folder shows this.

- supported by claim 2 (VERIFIED): “GraySpatCon calculates and maps a variety of landscape pattern metrics from both conceptual models using either categorical or numeric maps.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 1 · abstract · sentence p1.s9]
- supported by claim 3 (VERIFIED): “The 51 GraySpatCon metrics are calculated from the frequencies of input pixel values and/or the pixel value adjacencies in an analysis region.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 1 · abstract · sentence p1.s10]
- related passage (not independent): “GraySpatCon is designed primarily for moving window analyses which produce continuous maps of pattern metrics.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 2 · methods · sentence p2.s13]
- related passage (not independent): “GraySpatCon optionally calculates metrics for a window defined as the entire map extent.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 2 · methods · sentence p2.s17]
- related passage (not independent): “GraySpatCon optionally performs a global analysis using the entire extent of the input data area, in which case the output is a text file instead of a map.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 3 · methods · sentence p3.s17]
- issue: Passages say global output is a text file rather than explicitly 'a single metric value'; the single-value wording is inferred rather than stated verbatim.
- issue: The 'either/or' framing is slightly stronger than 'designed primarily for moving window' with global as optional; the claim's exclusivity is reasonable but not explicitly stated.

### Claim 5 — VERIFIED

Basis: text only

The passages show several metrics demonstrated on a percent tree cover map in R, and a multi-scale moving window scalogram (Fig 6) used to illustrate scale domains, matching the claim's content. The claim is descriptive and the illustration is what the paper does, though the phrase 'identify scale domains' is only illustrated, not analyzed, as the paper itself notes it is beyond scope. The cited passages state the result.
- supports: “conducted all trials in the R desktop environment [64] using the map of percent tree cover described above” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · results · sentence p10.s4]
- supports: “Fig 5 illustrates the effect of changing the window size on the Gini-Simpson diversity metric as applied to the map of percent tree cover.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 9 · results · sentence p9.s6]
- related passage (not independent): “The plausible scale domain is a range of observation scales over which the maximum value is relatively stable.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · results · Figure 6 · sentence p10.s1]
- supports: “The example in Fig 6 used the maximum metric value over all windows to illustrate a simple scalogram.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 9 · results · sentence p9.s9]
- figure check (does not show it): The figure shows one metric (Gini-Simpson diversity) on percent tree cover at three window sizes (3x3, 11x11, 31x31), with ranges [0,0.889], [0,0.979] and [0,0.975]; it does not show the R environment, several metrics, or a scale-domain analysis. [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 9 · Figure 5 (read from the image)]
- figure check (shows it): The scalogram plots maximum Gini-Simpson diversity for percent tree cover across observation scales of about 5 to 45, with a labeled plausible scale domain of roughly 11 to 26 where values stay near 0.98; the R environment and the use of several metrics are not shown in the figure. [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · Figure 6A (read from the image)]
- issue: The paper explicitly states that identifying scale domains across locations is beyond the scope of the illustration; the claim's 'identify scale domains' slightly overstates a simple illustrative scalogram.
- issue: Some metric demonstrations are described as being in GuidosToolbox/GraySpatCon rather than R directly; the R-specific framing is supported mainly by the computational comparison passages.

### Claim 6 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- related passage (not independent): “In the moving window comparisons GraySpatCon was substantially faster than all three alternatives.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s17]
- related passage (not independent): “In the global analysis comparisons, GraySpatCon was substantially faster than landscapemetrics for two of the three metrics tested.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s18]
- context: “not possible because no other software implements all the GraySpatCon metrics.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · results · sentence p10.s3]
- issue: Global analysis advantage found for only 2 of 3 metrics tested
- issue: Comparisons are limited to a few metrics and packages (glcm, fastGLCM, landscapemetrics); the authors call them 'limited comparisons'
- issue: The general wording 'over related software' goes beyond these limited tests

### Claim 7 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “GraySpatCon was substantially faster than landscapemetrics for two of the three metrics tested.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s18]
- context: “not possible because no other software implements all the GraySpatCon metrics.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · results · sentence p10.s3]
- context: “we believe these limited comparisons are a compelling argument to consider using GraySpatCon when there is a choice.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s19]
- issue: Global analysis: faster for only two of three metrics, so the advantage is not general.
- issue: Comparisons are limited in scope (a few software packages and metrics; a full comparison was not possible).
- issue: Table 3 and Table 4 timing values are not in the passages, so the size of the advantage cannot be checked.
- issue: 'Significant' has no statistical test behind it; timings are means of three trials.

### Claim 8 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “The overall objective of our project is to stimulate and facilitate the application of landscape gradient data in ecological research.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 2 · introduction · sentence p2.s10]
- context: “Because quantized numeric data are ordinal and therefore categorical, all the metrics can be calculated for a given input map.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 3 · methods · sentence p3.s8]
- issue: Hoped-for outcome (increased attention) is not demonstrated
- issue: Only the intent and tool capability are documented

### Claim 9 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- reports (the claim's own sentence): “In the moving window comparisons GraySpatCon was substantially faster than all three alternatives.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s17]
- reports (the claim's own sentence): “We compared Gray- SpatCon moving window analyses of four second-order Haralick [43] texture metrics with the R packages glcm [34] and fastGLCM [35] (Table 3).” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · results · sentence p10.s5]
- reports: “and moving window analyses of one second-order and two first-order metrics with the R package landscapemetrics [20] (Table 4).” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s16]
- related passage (not independent): “3.7 minutes | 1.6 minutes | 17.2 seconds” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · results · Table 3 · sentence p10.s10]
- issue: No landscapemetrics moving-window timing values appear in the passages (Table 4 rows are headers only), so 'all three alternatives' is not directly verified.
- issue: The claim's 'substantially' is not quantified for landscapemetrics, and the sentence only restates the claim.
- issue: Only the Table 3 comparison against glcm and fastGLCM is supported by numbers; the 3x3 window size for landscapemetrics differs from the 31x31 window used in Table 3.

### Claim 10 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- reports (the claim's own sentence): “In the global analysis comparisons, GraySpatCon was substantially faster than landscapemetrics for two of the three metrics tested.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s18]
- context: “Table 4 row — Metric | Moving window (3 x 3): lsm_l_contag | EvennessOrderedAdj | Global analysis: lsm_l_contag | EvennessOrderedAdj” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · Table 4 · sentence p11.s6]
- related passage (not independent): “Global analysis: 0.36 seconds | 0.17 seconds” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · Table 4 · sentence p11.s7]
- related passage (not independent): “Global analysis: 8.11 seconds | 0.16 seconds” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · Table 4 · sentence p11.s9]
- issue: Table column alignment is inferred from flattened table rows, so the mapping of times to software and metrics relies on reading the row order.
- issue: Timings are means of three trials with no variance reported, and the 'substantially' qualifier rests on a 2x and a ~50x difference.

### Claim 11 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: The GraySpatCon source code and operating-system binaries named in the archive readme are not included (executables were deliberately left out). `data. The supplied data do not hold what it needs: The provided tables are R printed-output logs (e.g., a logical FALSE, an error message, and a time difference of 1.118834 minutes). None contains Gini-Simpson values per window size, so the stability claim cannot be reproduced from them. The authors' code could not reproduce it here: GraySpatCon_Linux.R stopped with an error: 2: In system("./grayspatcon_lin64") : './grayspatcon_lin64' not found / 3: In file.rename(old, new) : / cannot rename file 'gscoutput' to 'gscoutput.bsq', reason 'El sistema no puede encontrar el archivo especificado' / Execution halted; its output is kept in ran/data_S2_Example_Data_Rscripts_GraySpatCon_Linux.R.Rout and read as evidence.

- reports (the claim's own sentence): “The stability of the maximum metric value in window sizes from 11x11 to 25x25 suggests a plausible scale domain, which could be tested for significance and subsequently compared to an ecological process which was measured at the same 21 observation scales.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 9 · results · sentence p9.s8]
- related passage (not independent): “The plausible scale domain is a range of observation scales over which the maximum value is relatively stable.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · results · Figure 6 · sentence p10.s1]
- issue: The stability across 11-25 is read from Fig 6 only. No quantitative stability measure and no significance test are reported, but the claim does not assert either.

### Claim 12 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- reports (the claim's own sentence): “While a visual comparison of the output maps may suggest the five metrics capture different aspects of the pattern of percent tree cover, the choice of metrics in a specific study naturally depends on the circumstances and the results and interpretations will vary accordingly.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 8 · results · sentence p8.s5]
- reports (the claim's own sentence): “Ultimately the perception of pattern depends on the observer.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 8 · results · sentence p8.s6]
- related passage (not independent): “investigations of habitat patterns for different species should use appropriate habitat data and metrics” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 8 · results · sentence p8.s7]
- issue: The observer-dependence premise is asserted rather than empirically tested.

### Claim 13 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- reports (the claim's own sentence): “In a broader view, ecologists are also interested in how pattern per se changes with observation scale in different landscapes; for example, “scalograms” [58] may suggest “scale domains” [59] over which pattern-process relationships may be stable.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 9 · results · sentence p9.s4]
- context: “The stability of the maximum metric value in window sizes from 11x11 to 25x25 suggests a plausible scale domain,” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 9 · results · sentence p9.s8]
- context: “The plausible scale domain is a range of observation scales over which the maximum value is relatively stable.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · results · Figure 6 · sentence p10.s1]
- issue: The claim attributes the usage to 'ecologists' generally, while the paper frames it as ecologists' interest with hedged language ('may suggest'); the paper's own illustration is a demonstration, not an established finding.

### Claim 14 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- reports (the claim's own sentence): “While alternate software may be required for metrics not implemented in GraySpatCon, we believe these limited comparisons are a compelling argument to consider using GraySpatCon when there is a choice.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s19]
- related passage (not independent): “not possible because no other software implements all the GraySpatCon metrics.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · results · sentence p10.s3]
- context: “GraySpatCon was substantially faster than landscapemetrics for two of the three metrics tested.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s18]
- context: “In the moving window comparisons GraySpatCon was substantially faster than all three alternatives.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 11 · results · sentence p11.s17]
- issue: The 'compelling argument' is the authors' judgment based on a limited set of metrics and timing comparisons; the passages do not establish broader superiority.
- issue: Comparisons were limited to speed on one map and a subset of metrics, not accuracy or full functionality.

## Data and code check

**Files read:** ran/data_S2_Example_Data_Rscripts_GSC_Comparisons_Windows.R.Rout, ran/data_S2_Example_Data_Rscripts_GraySpatCon_Linux.R.Rout, ran/data_S2_Example_Data_Rscripts_GraySpatCon_Windows.R.Rout, supplements/S1_File_GuidosToolbox_guide.pdf

**Verified**

- nothing could be recomputed from the material provided

**Analyses redone from the data**

- claim 3: not redone — the tool could not compute this claim's figure from the data files
- claim 11: not redone — the tool could not compute this claim's figure from the data files

**Failed**

- none

**Could not be run**

- data/S2_Example_Data_Rscripts/GraySpatCon_Linux.R: stopped with an error: 2: In system("./grayspatcon_lin64") : './grayspatcon_lin64' not found / 3: In file.rename(old, new) : / cannot rename file 'gscoutput' to 'gscoutput.bsq', reason 'El sistema no puede encontrar el archivo especificado' / Execution halted; its output is kept in ran/data_S2_Example_Data_Rscripts_GraySpatCon_Linux.R.Rout and read as evidence
- data/S2_Example_Data_Rscripts/GraySpatCon_Windows.R: stopped with an error: 2: In system("grayspatcon64.exe") : 'grayspatcon64.exe' not found / 3: In file.rename(old, new) : / cannot rename file 'gscoutput' to 'gscoutput.bsq', reason 'El sistema no puede encontrar el archivo especificado' / Execution halted; its output is kept in ran/data_S2_Example_Data_Rscripts_GraySpatCon_Windows.R.Rout and read as evidence
- data/S2_Example_Data_Rscripts/GSC_Comparisons_Windows.R: did not finish within 90 s; what it printed before is kept; its output is kept in ran/data_S2_Example_Data_Rscripts_GSC_Comparisons_Windows.R.Rout and read as evidence

## Code against the methods

**Where the code differs from what the paper says**

- **default 32-bit floating point output → B parameter set to 1 (8-bit)/5 with header edited.** GraySpatCon output precision: the paper says 32-bit float is the default, but the code sets B to 1 in the main scripts and 5 in the comparison script. Paper: “The default output precision in GraySpatCon is 32-bit floating point, with optional conversion to 8-bit integer precision.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 3 · methods · sentence p3.s16] · code: `writeLines(c("F 2", "A 1", "B 1"), fileConn)` [10_Riitters_2023_Landscape_Pattern_Mapping · data/S2_Example_Data_Rscripts/GraySpatCon_Windows.R · line 62]

**Where the code does what the paper says**

- The scalogram window-size comparisons: the code uses 31x31 windows for the Haralick comparison with glcm. Paper: “We compared Gray- SpatCon moving window analyses of four second-order Haralick [43] texture metrics with the R packages glcm [34] and fastGLCM [35]” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · results · sentence p10.s5] · code: `glcm(R0, n_grey = 101, window = c(31, 31), shift = list(c(0,-1), c(1,0)),` [10_Riitters_2023_Landscape_Pattern_Mapping · data/S2_Example_Data_Rscripts/GSC_Comparisons_Windows.R · line 25]
- Global analysis option is G=1 versus moving window G=0. Paper: “GraySpatCon optionally performs a global analysis using the entire extent of the input data area” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 3 · methods · sentence p3.s17] · code: `Gpar <- 0  # G=0 for moving window, or G=1 for global extent` [10_Riitters_2023_Landscape_Pattern_Mapping · data/S2_Example_Data_Rscripts/GraySpatCon_Windows.R · line 33]
- Execution time is measured with Sys.time() before and after. Paper: “Execution time was measured by the R function Sys.time() before and after the relevant function or program.” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 10 · results · sentence p10.s24] · code: `start_time <- Sys.time()` [10_Riitters_2023_Landscape_Pattern_Mapping · data/S2_Example_Data_Rscripts/GSC_Comparisons_Windows.R · line 219]
- Optional exclusion of zero-valued pixels is the P parameter. Paper: “GraySpatCon optionally omits those pixels from calculations” [10_Riitters_2023_Landscape_Pattern_Mapping · paper.pdf · p. 3 · methods · sentence p3.s14] · code: `Ppar <- 0  # P parameter; 1 = exclude input zero values, 0 = do not exclude them` [10_Riitters_2023_Landscape_Pattern_Mapping · data/S2_Example_Data_Rscripts/GraySpatCon_Windows.R · line 35]

Read by claude-sonnet-5-5 from 3 code file(s); every point quotes the paper sentence and the code line it rests on, both found again in their files. A difference is a question for the authors, not a verdict on a claim.

## Reporting gaps

**Documented problems**

- none found

**Missing information**

- Not in the supplied folder (its README): Not available: The GraySpatCon source code and operating-system binaries named in the archive readme are not included (executables were deliberately left out). `data/S2_File_example_data_and_R_scripts/` holds the R scripts, two example GeoTIFF maps and the readme. [10_Riitters_2023_Landscape_Pattern_Mapping · README.md, line 11]
- Code data/S2_Example_Data_Rscripts/GraySpatCon_Linux.R failed: stopped with an error: 2: In system("./grayspatcon_lin64") : './grayspatcon_lin64' not found / 3: In file.rename(old, new) : / cannot rename file 'gscoutput' to 'gscoutput.bsq', reason 'El sistema no puede encontrar el archivo especificado' / Execution halted; its output is kept in ran/data_S2_Example_Data_Rscripts_GraySpatCon_Linux.R.Rout and read as evidence [10_Riitters_2023_Landscape_Pattern_Mapping · data/S2_Example_Data_Rscripts/GraySpatCon_Linux.R]
- Code data/S2_Example_Data_Rscripts/GraySpatCon_Windows.R failed: stopped with an error: 2: In system("grayspatcon64.exe") : 'grayspatcon64.exe' not found / 3: In file.rename(old, new) : / cannot rename file 'gscoutput' to 'gscoutput.bsq', reason 'El sistema no puede encontrar el archivo especificado' / Execution halted; its output is kept in ran/data_S2_Example_Data_Rscripts_GraySpatCon_Windows.R.Rout and read as evidence [10_Riitters_2023_Landscape_Pattern_Mapping · data/S2_Example_Data_Rscripts/GraySpatCon_Windows.R]
- Code data/S2_Example_Data_Rscripts/GSC_Comparisons_Windows.R failed: did not finish within 90 s; what it printed before is kept; its output is kept in ran/data_S2_Example_Data_Rscripts_GSC_Comparisons_Windows.R.Rout and read as evidence [10_Riitters_2023_Landscape_Pattern_Mapping · data/S2_Example_Data_Rscripts/GSC_Comparisons_Windows.R]

## Questions for the authors

1. For Claim 6, 7, and 10: can the authors report the timing values from Tables 3 and 4 with variance (not just means of three trials) and state which metrics and software the global-analysis advantage does and does not hold for?
2. For Claim 9: can the authors provide the landscapemetrics moving-window timing values explicitly and quantify the speedup, so that 'substantially faster than all three alternatives' can be verified?
3. For Claims 6, 7 and 14: what statistical test, if any, supports the word 'significant', and would the authors either remove it or add a formal comparison across repeated runs and multiple maps?
4. For Claim 11: can the authors give a quantitative stability measure (e.g., coefficient of variation or change in the Gini-Simpson maximum) across window sizes 11 to 25 to support the scale-domain interpretation?
5. For Claim 2: can the authors specify which of the 51 metrics are invalid for categorical versus numeric inputs, and document the integer quantization step for numeric maps in [0,100]?
6. The supplementary R scripts for the GraySpatCon example (GraySpatCon_Linux.R and GraySpatCon_Windows.R) fail because the executable names (grayspatcon_lin64, grayspatcon64.exe) are not found and output renaming fails; can the authors correct the paths and executable names and confirm the scripts run end to end on both platforms?
7. The Windows comparison script (GSC_Comparisons_Windows.R) did not finish within the time limit; can the authors state expected run time and provide a reduced-size option so the reported comparisons can be reproduced?

## Recommendation

**Minor revision** (confidence: low). Headline claim 6 is stated, but the tool found no independent passage or data cell that checks it: Comparisons of computational efficiency indicate a substantial GraySpatCon advantage over related software… 4 of 14 main claims VERIFIED, 0 CONTRADICTED, 10 CANNOT BE ASSESSED; 0 documented problem(s). Most claims (10 of 14) could not be checked by the tool: a limit of the check, not a fault found in the paper.

---

Citations re-opened in the source files: **85 of 85 confirmed**.
