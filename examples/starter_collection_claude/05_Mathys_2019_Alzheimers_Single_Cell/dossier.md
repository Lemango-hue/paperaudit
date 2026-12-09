# Review dossier — 05_Mathys_2019_Alzheimers_Single_Cell

**Single-cell transcriptomic analysis of Alzheimer’s disease**

Verdicts by: anthropic:claude-haiku-5-5

> **Recommendation: Major revision** (confidence low)
> **8** VERIFIED · **0** CONTRADICTED · **7** CANNOT BE ASSESSED
> **78 of 78 citations** re-opened in the source files and confirmed
>
> **What matters most**
> 1. The subpopulation–trait and subpopulation–sex associations (Fig. 3a–d) are tested by hypergeometric overrepresentation of cells, not individuals. Thousands of non-independent nuclei from 24 versus 24 donors are therefore treated as independent observations, which inflates significance. The 3+3 random-subject resampling (Extended Data Fig. 7d) helps but is aggregated by meta-p over 100 overlapping trials, which is not an individual-level test. A donor-level analysis of subpopulation proportions is needed before the female overrepresentation can be considered established. [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 7 · methods · sentence p7.s66]
> 2. The sex-specific response claim (Fig. 4) rests on comparing median gene–trait correlations computed separately in 24 females and 24 males. No formal sex-by-pathology interaction test is reported. With only 12 individuals per sex per pathology group, shifts in median correlation across 17,926 genes could reflect a few influential individuals, or sex differences in the range of pathology within each subsample. 'Qualitatively distinct' responses therefore need an explicit interaction model and replication. [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 5 · body · sentence p5.s14]
> 3. The inference that the strongest changes appear early is drawn from cross-sectional contrasts that are not comparable. No- versus early-pathology spans a larger pathological distance than early- versus late-pathology, and the subgroups come from k-means clustering with differing sizes. Fewer cell-type-specific DEGs in the late-versus-early contrast is therefore expected regardless of disease timing, and temporal ordering cannot be inferred from these DEG counts. [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 3 · body · sentence p3.s89]

| # | Claim | Status | Basis | Page |
|---|---|---|---|---|
| 1 | Analysis of 80,660 single-nucleus transcriptomes from the prefrontal cortex of… | VERIFIED | text only | 1 |
| 2 | The strongest disease-associated changes appear early in pathological… | VERIFIED | text only | 1 |
| 3 | Genes upregulated at late stages of pathology are common across cell types and… | VERIFIED | text only | 1 |
| 4 | Female cells are overrepresented in disease-associated subpopulations. | VERIFIED | text only | 1 |
| 5 | Transcriptional responses differ substantially between sexes in several cell… | CANNOT BE ASSESSED | text only | 1 |
| 6 | Myelination-related processes are recurrently perturbed in multiple cell… | CANNOT BE ASSESSED | related verified claims | 1 |
| 7 | The study identified 1,031 unique DEGs implicating all major cell types… | VERIFIED | figure read from the image | 2 |
| 8 | Neurons show a strong repression signature: 75% of DEGs in excitatory and 95%… | CANNOT BE ASSESSED | text only | 2 |
| 9 | The smaller numbers of DEGs in non-neuronal populations probably reflect… | CANNOT BE ASSESSED | text only | 2 |
| 10 | The response to AD pathology is heterogeneous between cell types, with changes… | CANNOT BE ASSESSED | text only | 2 |
| 11 | RT–qPCR in NeuN-positive nuclei corroborated significant differential… | VERIFIED | figure read from the image | 2 |
| 12 | Bulk RNA-seq data from the ROSMAP cohorts (n = 484) validated the DEGs… | CANNOT BE ASSESSED | text only | 2 |
| 13 | Bulk data are dominated by expression changes observed at the single-cell… | VERIFIED | text only | 2 |
| 14 | Bulk RNA-seq cannot capture DEGs with opposite directionality in different… | CANNOT BE ASSESSED | text only | 2 |
| 15 | APOE is strongly upregulated in microglia but downregulated in astrocytes in… | VERIFIED | figure read from the image | 2 |

## Summary

The paper reports single-nucleus transcriptomes from 80,660 cells in the prefrontal cortex of 48 individuals spanning varying degrees of Alzheimer's disease pathology. Across six major brain cell types, the authors identify transcriptionally distinct subpopulations linked to pathology, involving regulators of myelination, inflammation, and neuron survival. Strongest disease-associated changes appear early and are cell-type specific, while late-stage upregulated genes are shared across cell types and mainly reflect a global stress response. The authors also report that female cells are overrepresented in disease-associated subpopulations and that transcriptional responses differ between sexes in several cell types, including oligodendrocytes. They conclude that myelination-related processes are recurrently perturbed across cell types, suggesting a key role in disease pathophysiology, and present the dataset as a resource.

**Key findings of this review**

- Headline claim 5 is stated, but the tool found no independent passage or data cell that checks it: Transcriptional responses differ substantially between sexes in several cell types, including… [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 1 · abstract · sentence p1.s11]

## Expert assessment

This study profiles 80,660 single-nucleus transcriptomes from prefrontal cortex of 48 ROSMAP individuals, half with AD pathology, and reports cell-type-specific differential expression, pathology-associated subpopulations, stage-dependent changes and sex-dependent responses. The cell-type-resolved DEG catalogue is reasonably robust: DEGs had to pass a Poisson mixed model that accounts for the individual, and they were checked against qPCR, RNAscope and bulk RNA-seq. The more interpretive claims rest on weaker analyses. These are the sex differences, the early-versus-late temporal ordering, the late-stage stress signature and the 'key role' of myelination. Each relies on cell-level enrichment tests, small sex-by-pathology strata, cross-sectional contrasts or curated gene lists rather than formal tests.

**Do the conclusions follow from the evidence?** Only in part. The descriptive conclusion that all major cell types show cell-type-specific transcriptional changes in AD pathology is supported. The claims that myelination has a key role, and that the sexes respond in qualitatively distinct ways, go beyond what the analyses establish. “suggesting that myelination has a key role in Alzheimer’s disease pathophysiology” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 1 · abstract · sentence p1.s12]

**Major concerns**

- The subpopulation–trait and subpopulation–sex associations (Fig. 3a–d) are tested by hypergeometric overrepresentation of cells, not individuals. Thousands of non-independent nuclei from 24 versus 24 donors are therefore treated as independent observations, which inflates significance. The 3+3 random-subject resampling (Extended Data Fig. 7d) helps but is aggregated by meta-p over 100 overlapping trials, which is not an individual-level test. A donor-level analysis of subpopulation proportions is needed before the female overrepresentation can be considered established. “by assessing, within each sub-cluster, the overrepresentation of cells isolated from individuals annotated with the corresponding trait” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 7 · methods · sentence p7.s66]
- The sex-specific response claim (Fig. 4) rests on comparing median gene–trait correlations computed separately in 24 females and 24 males. No formal sex-by-pathology interaction test is reported. With only 12 individuals per sex per pathology group, shifts in median correlation across 17,926 genes could reflect a few influential individuals, or sex differences in the range of pathology within each subsample. 'Qualitatively distinct' responses therefore need an explicit interaction model and replication. “we found contrasting, qualitatively distinct responses between sexes, involving multiple cell types (Supplementary Table 8)” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 5 · body · sentence p5.s14]
- The inference that the strongest changes appear early is drawn from cross-sectional contrasts that are not comparable. No- versus early-pathology spans a larger pathological distance than early- versus late-pathology, and the subgroups come from k-means clustering with differing sizes. Fewer cell-type-specific DEGs in the late-versus-early contrast is therefore expected regardless of disease timing, and temporal ordering cannot be inferred from these DEG counts. “suggesting that major transcriptional changes appear early in pathological progression” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 3 · body · sentence p3.s89]
- The late-stage shared upregulation of heat-shock and chaperone genes (HSP90AA1, HSPA1A, HSPB1, CRYAB) matches the classic signature of agonal state, hypoxia and post-mortem tissue stress. The paper does not show that these genes survive adjustment for post-mortem interval, RNA quality or terminal illness in the early- versus late-pathology contrast. Interpreting them as a proteostasis response to pathology is therefore not yet secure. “Shared upregulated genes are involved in protein folding (for example, HSP90AA1 and HSPA1A)” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 3 · body · sentence p3.s92]

**Minor concerns**

- The myelination theme is built from a hand-picked set of top DEGs with literature links to myelin or axons (LINGO1, ERBIN, CNTNAP2, NEGR1, BEX1, NTNG1). No enrichment test against a background is reported for these genes across cell types, so 'recurrently perturbed' is a curated observation rather than a statistical finding. “Top DEGs included LINGO1, which was upregulated in excitatory neurons and oligodendrocytes” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s148]
- The 95% cell-type specificity of DEGs is partly a consequence of the much lower power in less abundant glial types, which the authors themselves acknowledge. Genes truly shared across cell types may fail detection in glia, so the degree of specificity is likely overstated. “The vast majority of DEGs (95%) were perturbed only in neurons or in a single glial cell type” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s145]
- The WMH analysis concludes that there is an association in females but not in males. This compares significance across groups of very different size (399 females versus 106 males) rather than testing a sex-by-cognition interaction. It also comes from a different, much larger sample than the snRNA-seq cohort, so it only loosely supports the oligodendrocyte interpretation. “We found a significant association between the volume of white-matter lesions and lower cognition (cogn_global_lv) in female subjects, but not in males” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 5 · body · sentence p5.s26]
- The protein-level confirmation of the Oli0 (CRYAB, QDPR) and Mic1 (MHC-II) subpopulations comes from single experiments on one AD-pathology and one no-pathology individual, without quantification. These images are illustrative rather than validating. “Immunohistochemistry confirmed that cell subsets of the oligodendrocyte lineage (oligodendrocytes and oligodendrocyte precursor cells) express high levels of CRYAB or QDPR” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 4 · body · sentence p4.s74]

**Strengths**

- The cohort design is balanced on key covariates. The 48 individuals are drawn from a single well-characterized cohort, with equal numbers of each sex per group and matching for age and education. “Individuals were balanced between sexes (12 each), and matched for age (medians 86.7 (AD-pathology) and 87.1 (no-pathology))” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 7 · methods · sentence p7.s11]
- DEG counts require significance in both a cell-level test and a Poisson mixed model that accounts for individual of origin. This reduces the pseudoreplication problem common in snRNA-seq case–control comparisons. “only genes that were significantly supported by both models using the criteria FDR-corrected P < 0.01 in a two sided Wilcoxon-rank sum test” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 8 · methods · sentence p8.s26]
- The APOE result concretely shows the added value of single-cell resolution: opposite directions in microglia and astrocytes would be masked in bulk tissue. “we found that APOE was strongly upregulated in microglia but downregulated in astrocytes” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s144]

Written by claude-opus-5-5; every point quotes the passage it rests on, and each quote was found again in the paper. It does not change any status above.

## Main claims

1. Analysis of 80,660 single-nucleus transcriptomes from the prefrontal cortex of 48 individuals with varying degrees of Alzheimer's disease pathology identified transcriptionally distinct subpopulations across six major brain cell types, including those associated with pathology and characterized by regulators of myelination, inflammation, and neuron survival.  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 1 · abstract · sentence p1.s8], [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 1 · abstract · sentence p1.s9]
2. The strongest disease-associated changes appear early in pathological progression and are highly cell-type specific.  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 1 · abstract · sentence p1.s10]
3. Genes upregulated at late stages of pathology are common across cell types and primarily involved in the global stress response.  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 1 · abstract · sentence p1.s10]
4. Female cells are overrepresented in disease-associated subpopulations.  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 1 · abstract · sentence p1.s11]
5. Transcriptional responses differ substantially between sexes in several cell types, including oligodendrocytes.  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 1 · abstract · sentence p1.s11]
6. Myelination-related processes are recurrently perturbed in multiple cell types, suggesting that myelination has a key role in Alzheimer's disease pathophysiology.  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 1 · abstract · sentence p1.s12]
7. The study identified 1,031 unique DEGs implicating all major cell types between AD-pathology and no-pathology individuals.  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s134]
8. Neurons show a strong repression signature: 75% of DEGs in excitatory and 95% in inhibitory neurons are downregulated, whereas most DEGs in oligodendrocytes, astrocytes, and microglia are upregulated (53–63%).  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s135]
9. The smaller numbers of DEGs in non-neuronal populations probably reflect reduced power in lower-abundance cell types.  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s136]
10. The response to AD pathology is heterogeneous between cell types, with changes in gene expression, including directionality, conditional on cell type.  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s137], [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s150]
11. RT–qPCR in NeuN-positive nuclei corroborated significant differential expression for five of the six genes tested, including both upregulated and downregulated genes.  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s139]
12. Bulk RNA-seq data from the ROSMAP cohorts (n = 484) validated the DEGs identified in the snRNA-seq data.  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s140]
13. Bulk data are dominated by expression changes observed at the single-cell level in excitatory neurons and oligodendrocytes, so changes in other cell types, particularly microglia, are not well captured.  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s141], [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s142]
14. Bulk RNA-seq cannot capture DEGs with opposite directionality in different cell types.  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s143]
15. APOE is strongly upregulated in microglia but downregulated in astrocytes in AD pathology.  
   Stated at [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s144]

## Evidence check

### Claim 1 — VERIFIED

Basis: text only

The passages report 80,660 single-nucleus transcriptomes from 48 individuals with varying AD pathology, six major cell types, and pathology-associated subpopulations; the myelination/neuron-survival gene characterization is supported by the DEG discussion, though inflammation-related subpopulation characterization is less directly shown in the passages. The cited passages state the result.
- supports: “here we profile 80,660 droplet-based single-nucleus cortical transcriptomes across 48 individuals with varying degrees of AD pathology” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 1 · introduction · sentence p1.s20]
- related passage (not independent): “well as 40 transcriptionally distinct subpopulations of cells, some of which are preferentially overrepresented in AD pathology and” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 5 · discussion · sentence p5.s51]
- related passage (not independent): “LINGO1, which was upregulated in excitatory neurons and oligodendrocytes and is a negative regulator of neuronal survival, axonal integrity, and oligodendrocyte differentiation and myelination26,27;” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s148]
- related passage (not independent): “the cellular subpopulations Ex4, In0, Ast1, and Oli0 were associated with cells that were isolated from subjects with AD-pathology traits—that” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 4 · body · sentence p4.s65]
- issue: The claim is largely a restatement of the abstract's data description; the passages provide the underlying numbers.

### Claim 2 — VERIFIED

Basis: text only

The passages report that early-pathology changes were large and cell-type specific (95-96% of DEGs in neurons or a single glial type) and that late-stage upregulated genes were shared across cell types with a stress-response association, matching the claim. Minor issue: the 'strongest' changes being early is inferred from DEG counts comparisons rather than an explicit magnitude ranking, and the 95% vs 96% figures differ slightly between passages (same quantity described in different sections, likely rounding/different gene sets). The cited passages state the result.
- supports: “suggesting that major transcriptional changes appear early in pathological progression.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 3 · body · sentence p3.s89]
- supports: “Both up- and downregulated DEGs were highly cell-type specific, with nearly all genes (96%) perturbed either in neurons (excitatory and inhibitory) or in a single glial cell type.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 3 · body · sentence p3.s88]
- related passage (not independent): “Whereas perturbations in gene expression were largely cell-type specific at an early stage of pathology, genes upregulated in late-stage pathology tended to be common across cell types and were associated with a global stress response.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 5 · discussion · sentence p5.s56]
- context: “large-scale transcriptional changes occur before individuals develop severe pathological features” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 3 · body · sentence p3.s87]
- issue: 'Strongest' is not directly quantified as effect size; the evidence is DEG counts and cell-type specificity fractions.
- issue: The cell-type specificity fraction is reported as 95% in one place (p2.s145) and 96% in another (p3.s88), presumably different gene sets or rounding.
- issue: The early-vs-late 'common across cell types' and stress-response claims rest on only 11 genes (p-caption Fig. 2e), a small set.

### Claim 3 — VERIFIED

Basis: text only

The results and discussion state that late-stage upregulated genes are shared across cell types and linked to a generalized stress response, matching the claim. Minor overstatement: 'primarily' is stronger than the paper's 'associated with' and 'also associated with autophagy, apoptosis', and the shared set is only 11 genes in the GO analysis. The cited passages state the result.
- supports: “genes upregulated in late-stage pathology tended to be common across cell types and were associated with a global stress response.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 5 · discussion · sentence p5.s56]
- supports: “Comparison of the late-pathology and early-pathology groups revealed common upregulated genes that were shared across cell types” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 3 · body · sentence p3.s90]
- related passage (not independent): “Shared upregulated genes are involved in protein folding (for example, HSP90AA1 and HSPA1A),” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 3 · body · sentence p3.s92]
- issue: 'Primarily involved' overstates; passages say shared genes are involved in protein folding, chaperones, autophagy, apoptosis and generalized stress response.
- issue: The GO enrichment rests on only 11 genes common to ≥5 cell types, a small basis for a general claim.

### Claim 4 — VERIFIED

Basis: text only

The paper reports, via hypergeometric overrepresentation tests, that AD-pathology-associated subpopulations are enriched with female cells, and controls for individual contribution and pathology severity. The claim matches this directly. The cited passages state the result.
- supports: “AD-pathology-associated cell subpopulations (Ex4, Ast1, Oli0, and Mic1) were enriched with female cells,” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 4 · body · sentence p4.s88]
- supports: “This overrepresentation of female cells was not a result of the disproportionate cell contribution of particular individuals” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 4 · body · sentence p4.s89]
- supports: “We observed that cells isolated from female individuals were overrepresented in many of the AD-pathology-associated cell subpopulations;” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 5 · discussion · sentence p5.s63]
- issue: Overrepresentation is 'many' subpopulations per discussion, not all disease-associated ones; the claim's generality is slightly broader than the four named subpopulations.
- issue: Overrepresentation is correlational; the paper itself acknowledges differential vulnerability as an alternative explanation (p5.s62), which the claim does not reflect.

### Claim 5 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “we found contrasting, qualitatively distinct responses between sexes, involving multiple cell types” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 5 · body · sentence p5.s14]
- related passage (not independent): “The most extreme differences were observed in neurons and oligodendrocytes.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 5 · body · sentence p5.s15]
- related passage (not independent): “responses between sexes were contrasting and qualitatively distinct, particularly in neurons and oligodendrocytes.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 5 · discussion · sentence p5.s63]
- related passage (not independent): “In males, increased pathology correlated with a global transcriptional activation in oligodendrocytes,” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 5 · body · sentence p5.s16]
- issue: The paper calls differences in other cell types 'more subtle', but the claim only says 'several cell types, including oligodendrocytes', so this is not a real overstatement.
- issue: The paper has no formal interaction test, but the claim does not require one.

### Claim 6 — CANNOT BE ASSESSED

Basis: related verified claims

**No passage matching this claim was found by the tool; supported by claim 1 (VERIFIED), which share its key terms.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- supported by claim 1 (VERIFIED): “Analysis of 80,660 single-nucleus transcriptomes from the prefrontal cortex of 48 individuals with varying degrees of Alzheimer's disease pathology identified transcriptionally distinct subpopulations across six major brain cell types, including those associated with pathology and characterized by regulators of myelination, inflammation, and neuron survival.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 1 · abstract · sentence p1.s8]
- related passage (not independent): “Myelination-related genes were recurrently perturbed not only in oligodendrocytes and oligodendrocyte precursor cells, but also in cells of most major cell types—possibly” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 5 · discussion · sentence p5.s53]
- context: “types—possibly indicating a major regulatory response to maintain myelin integrity.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 5 · discussion · sentence p5.s53]
- context: “The vast majority of DEGs (95%) were perturbed only in neurons or in a single glial cell type,” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s145]
- issue: 'Key role' is causal/strong wording, but the data are correlational transcriptomic perturbations.
- issue: The discussion hedges the finding as 'possibly indicating a major regulatory response to maintain myelin integrity', which is a compensatory-response reading rather than a pathogenic role.
- issue: The 'recurrent' perturbation applies to myelination-related genes among top DEGs, while 95% of DEGs are cell-type specific.

### Claim 7 — VERIFIED

Basis: figure read from the image

**Figure 1H shows it: Panel h is labelled 'Genes (n = 1,031)' with DEG bars for all six cell types, and panel b gives DEG counts for every cell type..**

The number 1,031 unique DEGs spanning all major cell types is reported directly in the results sentence and consistently in the Fig. 1h caption (n = 1,031 DEGs). The only issue is that the claim restates the result sentence itself, but the figure caption independently corroborates the count. The paper states this; the tool found nothing independent to check it against.
- reports (the claim's own sentence): “We compared levels of gene expression in cells isolated from AD-pathology versus no-pathology individuals by cell type (Methods), and identified 1,031 unique differentially expressed genes (DEGs) that implicated all major cell types (Fig. 1a, b, Supplementary Table 2).” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s134]
- related passage (not independent): “h, Binary plots indicating with bars whether a gene (column) is a DEG in a given cell type (rows) or not (n = 1,031 DEGs).” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · Figure 1 · sentence p2.s127]
- note: The published correction swaps column labels of supplementary table 2 (early.pathology.mean, late. pathology.mean); this claim does not name those columns (supplements/author_correction.pdf).
- figure check (shows it): Panel h is labelled 'Genes (n = 1,031)' with DEG bars for all six cell types, and panel b gives DEG counts for every cell type. [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · Figure 1H (read from the image)]
- issue: Non-neuronal cell types have substantially fewer DEGs, so 'all major cell types' is supported only in the sense of at least one DEG per type.

### Claim 8 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: The single-nucleus RNA sequencing and ROSMAP donor metadata are available through Synapse under the access terms shown there. The archive contains the. None of the 32 supplied table(s) holds its figures, and no passage of the paper other than its own sentence gives them.

- reports (the claim's own sentence): “Neurons showed a strong signature of repression—75% of DEGs in excitatory and 95% in inhibitory neurons were downregulated— whereas most DEGs in oligodendrocytes, astrocytes, and microglia were upregulated (53–63%).” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s135]
- context: “In contrast with upregulated genes, downregulated genes mostly showed cell-type-specific changes.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 3 · body · sentence p3.s94]

### Claim 9 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- reports (the claim's own sentence): “The numbers of DEGs for non-neuronal populations were substantially smaller, probably owing to reduced power in lower-abundance cell types.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s136]
- context: “Owing to their low cell counts, pericyte and endothelial cell populations were excluded from differential analyses.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 8 · methods · sentence p8.s27]
- issue: No power analysis or abundance-matched comparison
- issue: Alternative biological explanations (weaker glial responses) not excluded

### Claim 10 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- reports (the claim's own sentence): “These contrasting observations on the number and dominant directionality of DEGs reveal a heterogeneous response to AD pathology between cell types—a recurrent theme that we observed throughout the study.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s137]
- reports (the claim's own sentence): “Overall, these results indicate that all major cell types are affected at the transcriptional level by AD pathology, and that single-cell-level resolution is critical because changes in gene expression—including directionality—can be conditional on cell type.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s150]
- related passage (not independent): “In contrast with upregulated genes, downregulated genes mostly showed cell-type-specific changes.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 3 · body · sentence p3.s94]
- context: “Bulk RNA-seq data also cannot capture DEGs with opposite directionality in different cell types.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s143]

### Claim 11 — VERIFIED

Basis: figure read from the image

**Figure 1C shows it: qPCR bars show significance for BEX1 (*), STMN1 (**), BEX3 (***), LINGO1 (*), MTRNR2L8 (*) and NS for DHFR, giving five of six genes significant..**

The results sentence reports exactly the claimed outcome, and the Fig. 1c caption describes the design (NeuN+ FACS nuclei, n = 8 vs 8, two-tailed t-test, with an NS category), which is consistent with some genes being significant and others not. However, the passages do not show the per-gene P values, so the five-of-six count rests on the authors' own statement. The paper states this; the tool found nothing independent to check it against.
- reports (the claim's own sentence): “Quantitative PCR with reverse transcription (RT–qPCR) in nuclei staining positive for the neuronal marker NeuN (isolated by fluorescence-activated cell sorting) corroborated significant differential expression for five of the six genes tested, including both upregulated and downregulated genes (Fig. 1c).” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s139]
- context: “NeuN-positive nuclei were isolated by fluorescence-activated cell sorting (n = 8 AD-pathology individuals and n = 8 no-pathology individuals).” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · Figure 1 · sentence p2.s127]
- context: “***P < 0.001, **P < 0.01, *P < 0.05; NS, P > 0.05 (Student’s two-tailed t-test).” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · Figure 1 · sentence p2.s127]
- figure check (shows it): qPCR bars show significance for BEX1 (*), STMN1 (**), BEX3 (***), LINGO1 (*), MTRNR2L8 (*) and NS for DHFR, giving five of six genes significant. [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · Figure 1C (read from the image)]
- issue: The per-gene P values and the identity of the six genes are not visible in the passages; the count rests on the authors' summary sentence.
- issue: The caption's use of an NS category is consistent with the claim but does not itself confirm which gene was non-significant.

### Claim 12 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: The single-nucleus RNA sequencing and ROSMAP donor metadata are available through Synapse under the access terms shown there. The archive contains the. The supplied data do not hold what it needs: The claim's n = 484 (ROSMAP bulk RNA-seq sample size) does not appear in the available tables. The snRNA-seq metadata (supplementary_table_01 [S1]) covers only 48 individuals, and supplementary_table_03 covers 47. The bulk_comparison sheet gives only cell-type….

- reports (the claim's own sentence): “A similar analysis of DEGs using high-quality bulk RNA sequencing (RNA-seq) data from the ROSMAP cohorts (n = 484) validated the DEGs that we identified in our snRNA-seq data (Fig. 1d, e).” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s140]
- related passage (not independent): “bulk data are dominated by expression changes observed at the single-cell level in excitatory neurons and oligodendrocytes (Fig. 1f).” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s141]
- contradicts: “Consequently, changes in other cell types are not well captured, with microglia particularly underrepresented.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s142]
- context: “the corresponding values from bulk RNA-seq (e) (ROSMAP cohorts; n = 484, P < 0.01).” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · Figure 1 · sentence p2.s127]
- figure check (shows it): Panel e shows bulk RNA-seq z-scores alongside the snRNA-seq top DEGs in d, with largely matching colours. [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · Figure 1E (read from the image)]
- issue: The claim reads as if all DEGs were validated, but the passages support concordance mainly for excitatory neuron and oligodendrocyte changes.
- issue: The paper itself says bulk data poorly capture microglia and opposite-direction DEGs.
- issue: No quantitative concordance statistic is given in the text, and the figure values are not reported.

### Claim 13 — VERIFIED

Basis: text only

The claim is a reported result from the paper's own analysis. Fig. 1f's caption describes the global consistency analysis, the Methods describe the resampling approach, and the discussion repeats the conclusion. The claim matches the paper's statements closely. The cited passages state the result.
- reports (the claim's own sentence): “In addition, a rank permutation test (Methods) revealed that bulk data are dominated by expression changes observed at the single-cell level in excitatory neurons and oligodendrocytes (Fig. 1f).” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s141]
- reports (the claim's own sentence): “Consequently, changes in other cell types are not well captured, with microglia particularly underrepresented.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s142]
- supports: “bulk RNA is dominated by expression signals of neurons and oligodendrocytes),” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 5 · discussion · sentence p5.s51]
- context: “Bulk RNA-seq data also cannot capture DEGs with opposite directionality in different cell types.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s143]
- figure check (shows it): Consistency z-scores are highest for Ex (10.29) and Oli (2.66 vs others), lower for In (7.75?), Ast (5.21), Opc (0.12), and lowest for Mic (-2.43). [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · Figure 1F (read from the image)]
- issue: The first reviewer's causal concern is minor: the claim does not attribute the pattern to reduced power.

### Claim 14 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- reports (the claim's own sentence): “Bulk RNA-seq data also cannot capture DEGs with opposite directionality in different cell types.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s143]
- related passage (not independent): “APOE was strongly upregulated in microglia but downregulated in astrocytes” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s144]
- related passage (not independent): “single-cell-level resolution is critical because changes in gene expression—including directionality—can be conditional on cell type.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s150]
- context: “bulk data are dominated by expression changes observed at the single-cell level in excitatory neurons and oligodendrocytes” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s141]
- issue: 'Cannot' is an absolute, but the paper gives only a conceptual argument and one example.

### Claim 15 — VERIFIED

Basis: figure read from the image

**Figure 1G shows it: APOE differential z-score is positive for Mic (about 3, ***) and negative for Ast (about -1.5, *)..**

The results sentence and the Fig. 1g caption report the data directly: APOE is up in microglia and down in astrocytes in AD-pathology versus no-pathology individuals. The first reviewer's concerns are mostly beyond what the claim asserts. The paper states this; the tool found nothing independent to check it against.
- reports (the claim's own sentence): “With snRNA-seq, we found that APOE was strongly upregulated in microglia but downregulated in astrocytes (FDR-corrected P < 0.01, two-sided Wilcoxon ranksum test) (Fig. 1g), which is consistent with studies of AD in human induced pluripotent stem cells22 and in mouse models23–25.” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · sentence p2.s144]
- related passage (not independent): “g, Differential expression of APOE in microglia (n = 955 cells, 24 AD-pathology individuals; n = 965 cells, 24 no-pathology individuals) and astrocytes” [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · body · Figure 1 · sentence p2.s127]
- figure check (shows it): APOE differential z-score is positive for Mic (about 3, ***) and negative for Ast (about -1.5, *). [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 2 · Figure 1G (read from the image)]
- issue: Fig. 1g caption gives P = 0.001 and P = 0.05 (Poisson mixed model), which differs from the FDR < 0.01 Wilcoxon wording in the text. These are different tests, so this is not a contradiction.
- issue: 'Strongly' is not quantified with an effect size in the passages.

## Data and code check

**Files read:** data/supplementary_table_01.xlsx, data/supplementary_table_02.xlsx, data/supplementary_table_03.xlsx, data/supplementary_table_04.xlsx, data/supplementary_table_05.xlsx, data/supplementary_table_06.xlsx, data/supplementary_table_07.xlsx, data/supplementary_table_08.xls, supplements/author_correction.pdf, supplements/reporting_summary.pdf, supplements/supplementary_information.pdf

**Fetched (cited by the paper, not in its folder)**

- synapse syn18485175 (https://www.synapse.org/#!Synapse:syn18485175): nothing fetched (Synapse: needs a Synapse account and a signed data-use agreement) [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 9 · acknowledgments · sentence p9.s42]
- synapse syn3157322 (https://www.synapse.org/#!Synapse:syn3157322): nothing fetched (Synapse: needs a Synapse account and a signed data-use agreement) [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 9 · acknowledgments · sentence p9.s43]
- code available only on request from the authors: nothing public to fetch [05_Mathys_2019_Alzheimers_Single_Cell · paper.pdf · p. 9 · acknowledgments · sentence p9.s49]

**Verified**

- nothing could be recomputed from the material provided

**Analyses redone from the data**

- claim 1: not redone — the tool could not compute this claim's figure from the data files
- claim 7: not redone — the tool could not compute this claim's figure from the data files
- claim 8: not reproduced by the tool — its code gave percentage of excitatory-neuron DEGs (individual model, no-pathology vs pathology block) with negative fold change (downregulated) = 80.3 from data/supplementary_table_02.xlsx [Ex], the paper reports 75%; the code may compute another quantity or subset, so this is not counted against the paper
- claim 12: not redone — the tool could not compute this claim's figure from the data files

**Failed**

- none

**Could not be run**

- nothing

## Reporting gaps

**Documented problems**

- A published correction changes the paper: In Supplementary Table 2, for the worksheets labelled ‘Ex’, ‘In’, ‘Ast’, ‘Oli’, ‘Opc’ and ‘Mic’, the column labels ‘early.pathology.mean’ and ‘late. pathology.mean’ were inadvertently reversed under the ‘early-pathology vs late-pathology differential expression’ heading (that is, columns Y and Z in each worksheet). In the Acknowledgements section of this Article, the funding statement should have included that the work was supported in part by the Cure Alzheimer’s Fund (CAF). [05_Mathys_2019_Alzheimers_Single_Cell · supplements/author_correction.pdf · p. 1 · abstract · sentence p1.s8]

**Missing information**

- Not in the supplied folder (its README): The single-nucleus RNA sequencing and ROSMAP donor metadata are available through Synapse under the access terms shown there. The archive contains the public paper supplements. Sequencing dataset · ROSMAP metadata [05_Mathys_2019_Alzheimers_Single_Cell · README.md, line 9]

## Questions for the authors

1. For Claim 2, can you reconcile the 95% and 96% cell-type specificity fractions reported in different places and state which gene set each figure refers to?
2. For Claim 3, can you report how the GO enrichment behaves when the analysis is extended beyond the 11 genes shared by at least five cell types, and whether the 'global stress response' conclusion holds for a larger gene set?
3. For Claim 4, can you quantify the sex-stratified overrepresentation (e.g., per-subpopulation proportions and a test with correction) and address whether differential vulnerability of female cells, rather than altered state, could explain it?
4. For Claim 6, can you provide evidence distinguishing a causal pathogenic role of myelination from a compensatory response, or else reword the claim to match the correlational data?
5. For Claim 9, can you perform an abundance-matched or downsampling power analysis showing whether the lower non-neuronal DEG counts persist when cell numbers are equalized?
6. For Claims 11 and 12, can you report the per-gene RT–qPCR P values, the identity of all six genes, and a quantitative concordance statistic between snRNA-seq and bulk ROSMAP fold changes for each cell type?
7. For Claim 15, can you give effect sizes (log fold changes) for APOE in microglia and astrocytes alongside the Poisson mixed model and Wilcoxon results so that 'strongly' can be assessed?

## Recommendation

**Major revision** (confidence: low). Headline claim 5 is stated, but the tool found no independent passage or data cell that checks it: Transcriptional responses differ substantially between sexes in several cell types, including… 8 of 15 main claims VERIFIED, 0 CONTRADICTED, 7 CANNOT BE ASSESSED; 1 documented problem(s). The expert assessment finds that the conclusions follow only in part from the evidence (4 major concerns).

---

Citations re-opened in the source files: **78 of 78 confirmed**.
