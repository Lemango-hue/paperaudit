# Review dossier — 01_Meigs_2008_Type_2_Diabetes

**Genotype Score in Addition to Common Risk Factors for Prediction of Type 2 Diabetes**

Verdicts by: anthropic:claude-haiku-5-5

> **Recommendation: Minor revision** (confidence low)
> **5** VERIFIED · **0** CONTRADICTED · **10** CANNOT BE ASSESSED
> **77 of 77 citations** re-opened in the source files and confirmed
>
> **What matters most**
> 1. Statistics do not add up: 17 (80.0): 17 is 0.8% of the column's 2120, not 80%. [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 4 · methods · sentence p4.s14]
> 2. The 'at birth' perspective is tested in adults with a model containing sex only, ignoring age. The score's gain shrinks once age is added (C 0.729 to 0.741, P = 0.05). The younger-subgroup benefit (<50 years) comes from an unplanned stratification whose age-by-score interaction was not significant (P = 0.37), among many P values reported without correction for multiple testing. Recommending screening at birth or in youth therefore extrapolates beyond the evidence. [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 10 · discussion · sentence p10.s10]
> 3. The inference that family history carries nongenetic information rests on family history and the score being independently associated. The authors themselves note that the 18 SNPs explain only a minority of heritability, so residual genetic risk captured by family history explains this pattern equally well. The independence does not show nongenetic transmission. [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 10 · discussion · sentence p10.s23]

| # | Claim | Status | Basis | Page |
|---|---|---|---|---|
| 1 | Multiple genetic loci have been convincingly associated with the risk of type… | CANNOT BE ASSESSED | related verified claims | 1 |
| 2 | We genotyped single-nucleotide polymorphisms (SNPs) at 18 loci associated with… | CANNOT BE ASSESSED | text only | 1 |
| 3 | There were 255 new cases of diabetes during 28 years of follow-up. | CANNOT BE ASSESSED | paper's own transcription | 1 |
| 4 | The mean (±SD) genotype score was 17.7±2.7 among subjects in whom diabetes… | VERIFIED | statistics recomputed (rough check) | 1 |
| 5 | The sex-adjusted odds ratio for diabetes was 1.12 per risk allele (95%… | CANNOT BE ASSESSED | text only | 1 |
| 6 | The C statistic for the sex-adjusted model improved significantly from 0.534… | VERIFIED | paper's own transcription | 1 |
| 7 | In the model adjusted for sex and family history of diabetes, the genotype… | VERIFIED | paper's own transcription | 1 |
| 8 | In the model adjusted for the common clinical risk factors, the genotype score… | VERIFIED | paper's own transcription | 1 |
| 9 | The genotype score appropriately reclassified at most 4% of subjects. | CANNOT BE ASSESSED | text only | 1 |
| 10 | A genotype score based on 18 risk alleles predicted new cases of diabetes in… | CANNOT BE ASSESSED | text only | 1 |
| 11 | The genotype score was associated with a 12% increase in the relative risk of… | VERIFIED | text only | 10 |
| 12 | In the model adjusted for sex alone, the genotype score appropriately… | CANNOT BE ASSESSED | text only | 6 |
| 13 | In models adjusted for sex and family history or for simple clinical risk… | CANNOT BE ASSESSED | text only | 6 |
| 14 | Among subjects younger than 50 years, adding the genotype score substantially… | CANNOT BE ASSESSED | text only | 6 |
| 15 | Among subjects aged 50 years or older, adding the genotype score did not… | CANNOT BE ASSESSED | text only | 6 |

## Summary

The authors genotyped SNPs at 18 diabetes-associated loci in 2377 Framingham Offspring Study participants and built a genotype score from risk-allele counts. Over 28 years of follow-up there were 255 new diabetes cases, and the score was higher among those who developed diabetes (17.7±2.7 versus 17.1±2.6). The sex-adjusted odds ratio was 1.12 per risk allele. The C statistic rose from 0.534 to 0.581 when the score was added to a sex-only model, but changed little in the model with clinical risk factors (0.900 to 0.901). Reclassification improved for at most 4% of subjects. The authors conclude the score predicted incident diabetes but offered only slightly better prediction than common risk factors alone.

**Key findings of this review**

- Statistics do not add up: 17 (80.0): 17 is 0.8% of the column's 2120, not 80%. [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 4 · methods · sentence p4.s14]
- Headline claim 2 is stated, but the tool found no independent passage or data cell that checks it: We genotyped single-nucleotide polymorphisms (SNPs) at 18 loci associated with diabetes in 2377 participants… [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s12]
- Headline claim 3 is stated, but the tool found no independent passage or data cell that checks it: There were 255 new cases of diabetes during 28 years of follow-up. [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s15]
- Headline claim 5 is stated, but the tool found no independent passage or data cell that checks it: The sex-adjusted odds ratio for diabetes was 1.12 per risk allele (95% confidence interval, 1.07 to 1.17). [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s17]
- Headline claim 9 is stated, but the tool found no independent passage or data cell that checks it: The genotype score appropriately reclassified at most 4% of subjects. [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s21]

## Expert assessment

In 2377 Framingham Offspring participants with 255 incident cases, an unweighted 18-SNP genotype score was modestly associated with type 2 diabetes (odds ratio 1.12 per allele). It improved discrimination over sex alone, but not detectably over self-reported family history or the simple clinical model (C 0.900 vs 0.901). The central negative conclusion about clinical added value is well supported by the design: a prospective community cohort, nested comparisons of models, and C statistic, reclassification and calibration analyses. The main reservations concern secondary interpretations: utility for screening at birth or in youth, an age-subgroup benefit, and nongenetic content of family history, all of which go beyond what the data show.

**Do the conclusions follow from the evidence?** Yes. The main conclusion is supported: the score predicts diabetes but adds little discrimination once common risk factors are known. Discussion statements about screening at birth and about nongenetic family-history effects are more speculative than presented. “predicted new cases of diabetes in the community but provided only a slightly better prediction of risk than knowledge of common risk factors alone” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s25]

**Major concerns**

- The 'at birth' perspective is tested in adults with a model containing sex only, ignoring age. The score's gain shrinks once age is added (C 0.729 to 0.741, P = 0.05). The younger-subgroup benefit (<50 years) comes from an unplanned stratification whose age-by-score interaction was not significant (P = 0.37), among many P values reported without correction for multiple testing. Recommending screening at birth or in youth therefore extrapolates beyond the evidence. “This finding might be useful for genetic screening at birth or in youth, before obvious risk factors have developed.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 10 · discussion · sentence p10.s10]
- The inference that family history carries nongenetic information rests on family history and the score being independently associated. The authors themselves note that the 18 SNPs explain only a minority of heritability, so residual genetic risk captured by family history explains this pattern equally well. The independence does not show nongenetic transmission. “This suggests that family history as a risk factor for diabetes conveys more than heritable genetic information” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 10 · discussion · sentence p10.s23]

**Minor concerns**

- rs689 (INS) was included because it had previously been associated with diabetes in this same cohort. This circular selection may inflate the score's association and discrimination in this sample. A sensitivity analysis excluding rs689 would help. “We added one SNP, rs689, in the INS locus, that we had previously found to be associated with diabetes (P = 0.02)” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 4 · methods · sentence p4.s7]
- Family history was self-reported only at exam 6 (1995–1998) but applied to risk periods starting in 1971. Participants who had already developed diabetes may report parental diabetes differently, which could bias the family-history comparison. “In the sixth examination cycle (1995 through 1998), participants completed a self-administered questionnaire that asked about family history of disease.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 3 · methods · sentence p3.s8]
- Reclassification tables and the net reclassification improvement count person-examinations (6130), not individuals. The abstract's 'at most 4% of the subjects' therefore counts some persons more than once. In model 1 nearly everyone falls in the 2 to <8% category, which limits how informative the NRI can be. “Net reclassification improvement for 255 cases of diabetes among 6130 person-examinations was based on pooled logistic-regression models” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 9 · results · sentence p9.s39]
- Only 2776 of 5124 offspring were genotyped, and 2377 had complete data. Who was available for genotyping (e.g., survival to later exams) is not described, so selection could affect incidence estimates. In addition, one Table 2 genotype frequency (17 (80.0)) is internally inconsistent. “Of the 5124 participants in the Framingham Offspring Study, 2776 were genotyped for 18 SNPs.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 3 · methods · sentence p3.s3]

**Strengths**

- The prospective community cohort with repeated examinations uses GEE to account for relatedness, a sound approach for a family-based sample. “The use of generalized estimating equations accounts for the presence of related persons in the sample” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 5 · methods · sentence p5.s5]
- The genotype score is tested against nested, clinically meaningful reference models (sex; sex plus family history; a validated simple clinical model), using discrimination, reclassification and calibration. “We constructed a series of genotype-score models that were adjusted for sex, for sex and self-reported family history of diabetes” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 5 · methods · sentence p5.s8]
- Robustness checks with a weighted score and with categorical risk factors give consistent results. “Findings were similar with use of a score in which loci were weighted according to previous evidence of their association with diabetes.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 10 · discussion · sentence p10.s13]

Written by claude-opus-5-5; every point quotes the passage it rests on, and each quote was found again in the paper. It does not change any status above.

## Main claims

1. Multiple genetic loci have been convincingly associated with the risk of type 2 diabetes mellitus.  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s8]
2. We genotyped single-nucleotide polymorphisms (SNPs) at 18 loci associated with diabetes in 2377 participants of the Framingham Offspring Study.  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s12]
3. There were 255 new cases of diabetes during 28 years of follow-up.  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s15]
4. The mean (±SD) genotype score was 17.7±2.7 among subjects in whom diabetes developed and 17.1±2.6 among those in whom diabetes did not develop (P<0.001).  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s16]
5. The sex-adjusted odds ratio for diabetes was 1.12 per risk allele (95% confidence interval, 1.07 to 1.17).  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s17]
6. The C statistic for the sex-adjusted model improved significantly from 0.534 without the genotype score to 0.581 with the score (P = 0.01).  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s18], [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 5 · results · sentence p5.s28]
7. In the model adjusted for sex and family history of diabetes, the genotype score did not significantly improve the C statistic (0.595 without versus 0.615 with the score, P = 0.11).  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s19], [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 5 · results · sentence p5.s29]
8. In the model adjusted for the common clinical risk factors, the genotype score did not significantly improve the C statistic (0.900 without versus 0.901 with the score, P = 0.49).  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s20]
9. The genotype score appropriately reclassified at most 4% of subjects.  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s21]
10. A genotype score based on 18 risk alleles predicted new cases of diabetes in the community but provided only a slightly better prediction of risk than knowledge of common risk factors alone.  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s25]
11. The genotype score was associated with a 12% increase in the relative risk of diabetes per risk allele, a very modest but significant association.  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 10 · discussion · sentence p10.s4]
12. In the model adjusted for sex alone, the genotype score appropriately reclassified 4.1% of participants (P = 0.004), primarily by reclassifying lower-risk persons into higher-risk categories.  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 6 · results · sentence p6.s15]
13. In models adjusted for sex and family history or for simple clinical risk factors, the genotype score appropriately reclassified no more than 2.6% of participants (P≥0.17).  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 6 · results · sentence p6.s16]
14. Among subjects younger than 50 years, adding the genotype score substantially improved discrimination (C statistic 0.532 to 0.609; P = 0.009; net reclassification improvement 11.9%, P = 0.009).  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 6 · results · sentence p6.s18]
15. Among subjects aged 50 years or older, adding the genotype score did not significantly improve discrimination (C statistic 0.530 to 0.558; P = 0.20).  
   Stated at [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 6 · results · sentence p6.s18]

## Evidence check

### Claim 1 — CANNOT BE ASSESSED

Basis: related verified claims

**No passage matching this claim was found by the tool; supported by claim 11 (VERIFIED), which share its key terms.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- supported by claim 11 (VERIFIED): “The genotype score was associated with a 12% increase in the relative risk of diabetes per risk allele, a very modest but significant association.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 10 · discussion · sentence p10.s4]
- context: “We tested the hypothesis that knowledge of these loci allows better prediction of risk than knowledge of common phenotypic risk factors alone.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s9]
- context: “95% CI | — | 1.07–1.17” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 7 · results · sentence p7.s9]
- issue: The claim is prior-literature background, uncited in the passages.
- issue: Genotype score OR ~1.11-1.12 only indirectly suggests association.

### Claim 2 — CANNOT BE ASSESSED

Basis: text only

**Verified in part: the evidence backs only part of the claim; the rest could not be checked.**

**Why it cannot be assessed:** Not shown: Only some of the 18 SNP rows are shown. What it rests on is not among the supplied files: error: controlled access (dbGaP): needs an approved data-access request; The journal supplementary appendix is linked here (PubMed Central appendix). The download returned a verification page during assembly. The supplied data do not hold what it needs: No table reports 2377 participants. Figure 1b's participants_at_risk column sums to 2434 (605 + 1562 + 267), which does not match the claimed 2377. The tables also do not state the number of loci or the genotyping sample directly, so the claim's sample size ca….

The table titles support 18 SNPs analysed in Framingham Offspring participants, but no passage gives the sample size of 2377.
- related passage (not independent): “Genotype Frequencies, and Individual Associations with Diabetes among Participants in the Framingham Offspring Study for 18 Single-Nucleotide Polymorphisms (SNPs)” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 3 · methods · sentence p3.s11]
- issue: Only some of the 18 SNP rows are shown

### Claim 3 — CANNOT BE ASSESSED

Basis: paper's own transcription

**Verified in part: the evidence backs only part of the claim; the rest could not be checked.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: error: controlled access (dbGaP): needs an approved data-access request; The journal supplementary appendix is linked here (PubMed Central appendix). The download returned a verification page during assembly.

Key figures of the claim were not found in the backing passages. Multiple passages report 255 cases of diabetes over the 28-year follow-up, consistent with the claim. The count is across three examination periods and 6130 person-examinations, which the claim omits but does not contradict.
- related passage (not independent): “Through the end of follow-up, 255 cases of diabetes accumulated over 6130 person-examinations.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 5 · results · sentence p5.s22]
- related passage (not independent): “with 6130 person-examinations and 255 cases of diabetes observed over three periods” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 2 · methods · sentence p2.s26]
- context: “In a community-based sample followed for 28 years,” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 10 · discussion · sentence p10.s4]
- data: 255 [01_Meigs_2008_Type_2_Diabetes · data/figure_1b_diabetes_incidence_counts.csv, column 'incident_diabetes_cases': sum of 3 values]

### Claim 4 — VERIFIED

Basis: statistics recomputed (rough check)

**Rough check assuming independent observations (the paper accounts for related persons); points the same way as, but does not reproduce, the published P: 17.7 ± 2.7 vs 17.1 ± 2.6 with n = 255 and 2122 (n taken from the paper: 255 cases of 2377 participants): two-sample t = 3.37, P = 0.00086 (between 7.9e-05 and 0.0062 once the inputs' rounding is allowed for); the paper writes P < 0.001 (reproduction/reproduce_01.py).**

Text check: The results section of the paper reports exactly the same means, SDs, and P value as the claim, verbatim. The claim is a direct restatement of this reported result. The paper states this; the check rests on the statistics recomputed (rough check) below.
- related passage (not independent) (the claim's own sentence): “The mean (±SD) genotype score was 17.7±2.7 among subjects in whom diabetes developed and 17.1±2.6 among those in whom diabetes did not develop (P<0.001),” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 5 · results · sentence p5.s25]

### Claim 5 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: error: controlled access (dbGaP): needs an approved data-access request; The journal supplementary appendix is linked here (PubMed Central appendix). The download returned a verification page during assembly. The supplied data do not hold what it needs: The sex-adjusted per-allele odds ratio comes from a logistic regression whose output is not in the tables. Table figure_1b gives only grouped counts by genotype score (at-risk and incident cases), from which a crude estimate could be made but not the sex-adjus….

- related passage (not independent): “Odds ratio — 1.12” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 7 · results · sentence p7.s8]
- related passage (not independent): “95% CI | — | 1.07–1.17” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 7 · results · sentence p7.s9]
- issue: The table cells are fragmented, so the link between the 1.12 odds ratio and the 1.07–1.17 interval, and their labeling as the sex-adjusted per-risk-allele estimate, is inferred from layout rather than stated explicitly.
- issue: Other rows in Table 3 report different intervals (e.g., 1.05–1.17, 1.06–1.16) for related models, so the specific model must be identified to confirm the match.

### Claim 6 — VERIFIED

Basis: paper's own transcription

The sex-adjusted C statistics of 0.534 without and 0.581 with the genotype score, with P = 0.01, are reported consistently in the abstract, results text, and Table 3. The claim's wording 'improved significantly' matches the reported P value. The cited passages state the result and its numbers match the paper's own transcription of its table (not an independent reproduction).
- reports (the claim's own sentence): “The C statistic for the sexadjusted model was low (0.534) but improved significantly with the addition of the genotype score (0.581, P = 0.01), and the relative risk for diabetes increased by 12% per risk allele.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 5 · results · sentence p5.s28]
- supports: “C statistic | 0.534 | 0.581” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 7 · results · sentence p7.s11]
- related passage (not independent): “P value for difference | 0.01” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 7 · results · sentence p7.s13]
- data: 0.534 [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 2 (Sex), column 'c_statistic_without_score']
- data: 0.581 [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 2 (Sex), column 'c_statistic_with_score']
- data: 0.01 [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 2 (Sex), column 'p_value_for_difference']
- issue: The claim is correlational-model based; 'significantly' rests on a single P = 0.01 comparison, with no description of the test's details beyond a nonparametric comparison reference in the methods.

### Claim 7 — VERIFIED

Basis: paper's own transcription

The Table 3 C statistics (0.595 without, 0.615 with the score) and the P value for the difference (0.11) match the claim, and the results text states the improvement was not significant in the sex- and family-history-adjusted model. The table layout places the P value under this model only by inference, since the row is not explicitly labelled with its model. The cited passages state the result and its numbers match the paper's own transcription of its table (not an independent reproduction).
- reports (the claim's own sentence): “In a model adjusted for sex and self-reported family history of diabetes, the C statistic was modest without the genotype score (0.595) and did not improve significantly with the score.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 5 · results · sentence p5.s29]
- supports: “C statistic 0.595 0.615” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 7 · results · sentence p7.s28]
- related passage (not independent): “P value for difference 0.11” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 7 · results · sentence p7.s30]
- data: 0.595 [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 3 (Sex and self-reported family history), column 'c_statistic_without_score']
- data: 0.615 [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 3 (Sex and self-reported family history), column 'c_statistic_with_score']
- data: 0.11 [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 3 (Sex and self-reported family history), column 'p_value_for_difference']

### Claim 8 — VERIFIED

Basis: paper's own transcription

Table 3 (Model 3, adjusted for simple clinical risk factors) reports a C statistic of 0.900 without and 0.901 with the genotype score, with P = 0.49 for the difference, and the text states it did not improve significantly. The cited passages state the result and its numbers match the paper's own transcription of its table (not an independent reproduction).
- supports: “C statistic | 0.900 | 0.901” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 8 · results · sentence p8.s30]
- related passage (not independent): “P value for difference | 0.49” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 8 · results · sentence p8.s32]
- related passage (not independent): “Model 3: adjusted for simple clinical risk factors” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 8 · results · sentence p8.s1]
- related passage (not independent): “Bwithout the genotype score (0.900) and did not improve significantly with the score,” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 6 · results · sentence p6.s12]
- data: 0.900 [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 4 (Clinical risk factors), column 'c_statistic_without_score']
- data: 0.901 [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 4 (Clinical risk factors), column 'c_statistic_with_score']
- data: 0.49 [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 4 (Clinical risk factors), column 'p_value_for_difference']
- issue: The claim's wording 'did not significantly improve' matches the non-significant P value; no further issues with the numbers.

### Claim 9 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: error: controlled access (dbGaP): needs an approved data-access request; The journal supplementary appendix is linked here (PubMed Central appendix). The download returned a verification page during assembly. The supplied data do not hold what it needs: The provided tables contain diabetes incidence counts by genotype score category and C-statistics with and without the score. Neither reports reclassification (e.g., net reclassification improvement or cross-tabulated risk categories with and without the score….

- related passage (not independent): “the genotype score appropriately reclassified 4.1% of the participants (P = 0.004),” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 6 · results · sentence p6.s15]
- related passage (not independent): “appropriately reclassified smaller proportions of participants (≤2.6%, P≥0.17).” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 6 · results · sentence p6.s16]
- issue: 4.1% is marginally above 4% literally; the abstract's wording relies on rounding

### Claim 10 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: error: controlled access (dbGaP): needs an approved data-access request; The journal supplementary appendix is linked here (PubMed Central appendix). The download returned a verification page during assembly. None of the 2 supplied table(s) holds its figures, and no passage of the paper other than its own sentence gives them.

- related passage (not independent): “the aggregate set of 18 SNPs was predictive of new cases of diabetes.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 11 · discussion · sentence p11.s11]
- related passage (not independent): “a genotype score for type 2 diabetes, based on 18 loci, was associated with a very modest but significant 12% increase in the relative risk of diabetes per risk allele.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 10 · discussion · sentence p10.s4]
- context: “Chi-square | 3.15” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 7 · results · sentence p7.s15]
- issue: The passages never state the incremental discrimination gain explicitly.

### Claim 11 — VERIFIED

Basis: text only

The 12% per risk allele figure is stated for the sex-adjusted model (p5.s28), and the discussion states the association remained significant after adjustment. The 11% figure refers to a different, more adjusted model, so it is a different quantity and not a contradiction. The cited passages state the result.
- supports: “the relative risk for diabetes increased by 12% per risk allele.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 5 · results · sentence p5.s28]
- context: “the genetic relative risk remained constant at 11% per risk allele.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 6 · results · sentence p6.s12]
- related passage (not independent): “Adjustment for family history and common risk factors did not diminish the size or significance of this association.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 10 · discussion · sentence p10.s5]
- issue: The 11% per risk allele in p6.s12 belongs to a different model, so it does not conflict with the claim.
- issue: No CI or P value for the relative risk itself appears in the passages; significance is inferred from the discussion statement and the C-statistic P=0.01.
- issue: 'Very modest' is an interpretive description.

### Claim 12 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: error: controlled access (dbGaP): needs an approved data-access request; The journal supplementary appendix is linked here (PubMed Central appendix). The download returned a verification page during assembly. The supplied data do not hold what it needs: The provided tables contain C-statistics (table_3_model_discrimination.csv) and diabetes incidence counts by genotype score category (figure_1b_diabetes_incidence_counts.csv). Neither gives the reclassification table (cases and non-cases moving between risk ca….

- reports (the claim's own sentence): “In the model that was adjusted for sex alone, the genotype score appropriately reclassified 4.1% of the participants (P = 0.004), primarily by reclassifying lower-risk persons into higher-risk categories.” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 6 · results · sentence p6.s15]
- related passage (not independent): “Net reclassification improvement — % 4.1” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 9 · results · sentence p9.s11]
- related passage (not independent): “P value | 0.004” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 9 · results · sentence p9.s12]
- issue: The 'primarily by reclassifying lower-risk persons into higher-risk categories' detail is not verifiable from the table fragments shown; it rests on the sentence that restates the result.
- issue: The NRI and P value are consistent across passages, so no numerical contradiction was found.

### Claim 13 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: error: controlled access (dbGaP): needs an approved data-access request; The journal supplementary appendix is linked here (PubMed Central appendix). The download returned a verification page during assembly. The supplied data do not hold what it needs: The tables give only incident diabetes counts by genotype score category and C-statistics with p-values for discrimination. No reclassification statistic (such as NRI or percentage reclassified) is reported, so the 2.6% figure and its P value cannot be reprodu….

- reports (the claim's own sentence): “In the models adjusted for sex and family history or for simple clinical risk factors, the genotype score appropriately reclassified smaller proportions of participants (≤2.6%, P≥0.17).” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 6 · results · sentence p6.s16]
- related passage (not independent): “P value | 0.17” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 9 · results · sentence p9.s38]
- issue: The 2.6% ceiling is not separately verifiable from the table passages; only the P value (0.17) appears in the extracted Table 4 rows.
- issue: The sex-only model (4.1%, P=0.004) is outside the claim's scope and is not in conflict with it.

### Claim 14 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: error: controlled access (dbGaP): needs an approved data-access request; The journal supplementary appendix is linked here (PubMed Central appendix). The download returned a verification page during assembly. The supplied data do not hold what it needs: The claim concerns a subgroup of subjects younger than 50 years, with C statistics of 0.532 and 0.609 and an NRI of 11.9%. Table 3 reports C statistics only for Sex, Sex and self-reported family history, and Clinical risk factors models, with no age stratifica….

- reports (the claim's own sentence): “However, when the sample was stratified by age (<50 years vs. ≥50 years), discrimination with the addition of the genotype score appeared to be substantially better among younger subjects (C statistic, 0.532 to 0.609; P = 0.009; net reclassification improvement, 11.9%; P = 0.009) than among older subjects (C statistic, 0.530 to 0.558; P = 0.20; net” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 6 · results · sentence p6.s18]
- issue: The source hedges with 'appeared to be substantially better'; the claim drops this hedge and states the improvement as established.

### Claim 15 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: error: controlled access (dbGaP): needs an approved data-access request; The journal supplementary appendix is linked here (PubMed Central appendix). The download returned a verification page during assembly. The supplied data do not hold what it needs: The tables contain no age-stratified analysis (no subjects aged 50+ subset). Table 3 reports C statistics of 0.534 to 0.581 (P = 0.01) for a Sex model and 0.595 to 0.615 (P = 0.11) for a Sex and family history model, and neither matches the claimed 0.530 to 0….

- reports (the claim's own sentence): “However, when the sample was stratified by age (<50 years vs. ≥50 years), discrimination with the addition of the genotype score appeared to be substantially better among younger subjects (C statistic, 0.532 to 0.609; P = 0.009; net reclassification improvement, 11.9%; P = 0.009) than among older subjects (C statistic, 0.530 to 0.558; P = 0.20; net” [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 6 · results · sentence p6.s18]
- issue: The quoted sentence is truncated mid-parenthesis after the net reclassification figures, so the full context is not visible.
- issue: The paper's wording is 'appeared to be substantially better' for the younger group, so the claim's 'did not significantly improve' is a faithful reading of P = 0.20 only and does not address effect size.

## Data and code check

**Files read:** data/figure_1b_diabetes_incidence_counts.csv, data/table_3_model_discrimination.csv, supplements/correction.pdf

**Fetched (cited by the paper, not in its folder)**

- dbgap phs000007.v36.p17 (https://www.ncbi.nlm.nih.gov/projects/gap/cgi-bin/study.cgi?study_id=phs000007.v36.p17): nothing fetched (controlled access (dbGaP): needs an approved data-access request) [01_Meigs_2008_Type_2_Diabetes · README.md · line 9]

**Verified**

- c_statistic_without_score 0.534 within [0.502, 0.565] [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 2 (Sex), column 'c_statistic_without_score']
- c_statistic_without_score 0.595 within [0.560, 0.630] [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 3 (Sex and self-reported family history), column 'c_statistic_without_score']
- c_statistic_without_score 0.900 within [0.880, 0.919] [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 4 (Clinical risk factors), column 'c_statistic_without_score']
- c_statistic_with_score 0.581 within [0.546, 0.617] [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 2 (Sex), column 'c_statistic_with_score']
- c_statistic_with_score 0.615 within [0.579, 0.652] [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 3 (Sex and self-reported family history), column 'c_statistic_with_score']
- c_statistic_with_score 0.901 within [0.881, 0.920] [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 4 (Clinical risk factors), column 'c_statistic_with_score']
- claim 3: 255 matches the paper's own transcription of its table [01_Meigs_2008_Type_2_Diabetes · data/figure_1b_diabetes_incidence_counts.csv, column 'incident_diabetes_cases': sum of 3 values]
- claim 6: 0.534 matches the paper's own transcription of its table [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 2 (Sex), column 'c_statistic_without_score']
- claim 6: 0.581 matches the paper's own transcription of its table [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 2 (Sex), column 'c_statistic_with_score']
- claim 6: 0.01 matches the paper's own transcription of its table [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 2 (Sex), column 'p_value_for_difference']
- claim 7: 0.595 matches the paper's own transcription of its table [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 3 (Sex and self-reported family history), column 'c_statistic_without_score']
- claim 7: 0.615 matches the paper's own transcription of its table [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 3 (Sex and self-reported family history), column 'c_statistic_with_score']
- claim 7: 0.11 matches the paper's own transcription of its table [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 3 (Sex and self-reported family history), column 'p_value_for_difference']
- claim 8: 0.900 matches the paper's own transcription of its table [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 4 (Clinical risk factors), column 'c_statistic_without_score']
- claim 8: 0.901 matches the paper's own transcription of its table [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 4 (Clinical risk factors), column 'c_statistic_with_score']
- claim 8: 0.49 matches the paper's own transcription of its table [01_Meigs_2008_Type_2_Diabetes · data/table_3_model_discrimination.csv, row 4 (Clinical risk factors), column 'p_value_for_difference']

**Statistics redone from the text and the data (no model)**

- 17.7 ± 2.7 vs 17.1 ± 2.6 with n = 255 and 2122 (n taken from the paper: 255 cases of 2377 participants): two-sample t = 3.37, P = 0.00086 (between 7.9e-05 and 0.0062 once the inputs' rounding is allowed for); the paper writes P < 0.001 — consistent; rough check assuming independent observations (the paper accounts for related persons), not a reproduction (backs claim 4) · script `reproduction/reproduce_01.py` [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s16]
- 2.6 with CI 1.68 to 4.02; its log mid-point is 2.599 — consistent [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 6 · results · sentence p6.s32]
- 1.91 with CI 1.44 to 2.55 — consistent [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 7 · results · sentence p7.s3]
- 1.82 with CI 1.37 to 2.43 — consistent [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 7 · results · sentence p7.s3]
- 17 (80.0): 17 is 0.8% of the column's 2120, not 80% — does not add up [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 4 · methods · sentence p4.s14]
- 41/605 = 6.8% (95% CI 5.0–9.1), 169/1562 = 10.8% (95% CI 9.4–12.5), 45/267 = 16.9% (95% CI 12.8–21.8); chi-square(2) = 20.60, P = 3.4e-05; Cochran-Armitage trend z = 4.48, P = 7.5e-06 — new computation (not reported in the paper); rough check assuming independent observations (the paper accounts for related persons), not a reproduction · script `reproduction/reproduce_06.py` [01_Meigs_2008_Type_2_Diabetes · data/figure_1b_diabetes_incidence_counts.csv, columns 'incident_diabetes_cases' / 'participants_at_risk', rows 2-4]

**Analyses redone from the data**

- claim 2: not redone — the tool could not compute this claim's figure from the data files
- claim 5: not redone — the tool could not compute this claim's figure from the data files
- claim 9: not redone — the tool could not compute this claim's figure from the data files
- claim 10: not redone — the tool could not compute this claim's figure from the data files
- claim 11: not redone — the tool could not compute this claim's figure from the data files
- claim 12: not redone — the tool could not compute this claim's figure from the data files
- claim 13: not redone — the tool could not compute this claim's figure from the data files
- claim 14: not redone — the tool could not compute this claim's figure from the data files
- claim 15: not redone — the tool could not compute this claim's figure from the data files

**Failed**

- statistics: 17 (80.0): 17 is 0.8% of the column's 2120, not 80% [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 4 · methods · sentence p4.s14]

**Could not be run**

- nothing

## Reporting gaps

**Documented problems**

- Statistics do not add up: 17 (80.0): 17 is 0.8% of the column's 2120, not 80%. [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 4 · methods · sentence p4.s14]

**Methods concerns** (questions for the authors; they do not change any verdict)

- 16 P values are reported and the paper names no correction for multiple testing. [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s16] [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s18]

**Missing information**

- Claim 1 cannot be checked against the material provided: Multiple genetic loci have been convincingly associated with the risk of type 2 diabetes mellitus. [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 1 · abstract · sentence p1.s8]
- A published correction: the supplied paper already shows its corrected value(s) (4.6×10−5 for rs864745); it also redraws figure 1A; no reported number of the supplied paper changes: In Table 2, the footnote symbol next to the P Value column head should be deleted, and in the data for rs864745, the value under Published P Value should read 4.6×10−5. In Figure 1, Panel A, the curves are incorrect relative to the y axis. We regret the errors. [01_Meigs_2008_Type_2_Diabetes · supplements/correction.pdf · p. 1 · front matter · sentence p1.s7]
- Not in the supplied folder (its README): error: controlled access (dbGaP): needs an approved data-access request [01_Meigs_2008_Type_2_Diabetes · fetched/SOURCES.md, line 8]
- Not in the supplied folder (its README): The journal supplementary appendix is linked here (PubMed Central appendix). The download returned a verification page during assembly. [01_Meigs_2008_Type_2_Diabetes · README.md, line 8]
- Not in the supplied folder (its README): Participant-level Framingham genetic and clinical data are managed under controlled access. The dbGaP entry describes access and available datasets. Framingham Heart Study in dbGaP [01_Meigs_2008_Type_2_Diabetes · README.md, line 9]
- data/figure_1b_diabetes_incidence_counts.csv was extracted from the paper itself (Counts reported in the Figure 1B caption. Score limits use the minimum and maximum observed scores.): agreement with it confirms the transcription, not an independent analysis. [01_Meigs_2008_Type_2_Diabetes · sources.csv · data/figure_1b_diabetes_incidence_counts.csv]
- data/table_3_model_discrimination.csv was extracted from the paper itself (C statistics and confidence intervals extracted from Table 3.): agreement with it confirms the transcription, not an independent analysis. [01_Meigs_2008_Type_2_Diabetes · sources.csv · data/table_3_model_discrimination.csv]

## Questions for the authors

1. 17 (80.0): 17 is 0.8% of the column's 2120, not 80% (recomputed 0.8% against the published 80%). Which value is correct, or is it a typographical error? [01_Meigs_2008_Type_2_Diabetes · paper.pdf · p. 4 · methods · sentence p4.s14]
2. Claim 2: Can you provide the full list of all 18 SNPs with their risk alleles, effect sizes, and genotyping quality metrics, since the table extract shows only some of them?
3. Claims 5 and 11: Please state explicitly in the text which model yields the per-risk-allele odds ratio of 1.12 (95% CI 1.07 to 1.17), and reconcile it with the 11% per-allele estimate and the other intervals (1.05–1.17, 1.06–1.16) reported for related models.
4. Claims 9, 12 and 13: Please report the net reclassification improvement with confidence intervals for each model, and clarify whether 4.1% is rounded to 4% in the abstract and how the 'no more than 2.6%' figure was derived.
5. Claim 10: What is the absolute incremental gain in C statistic (and its confidence interval) attributable to the genotype score over common risk factors, so that 'slightly better' can be quantified?
6. Claim 6: What specific test was used to compare C statistics (e.g., DeLong or bootstrap), and was it appropriate given the correlated models being compared?
7. Claims 14 and 15: Given the subgroup analyses by age, were these subgroups prespecified, and is there a formal test of interaction between genotype score and age group that supports the contrast between younger and older participants?
8. Claim 3 and the table statistics: Please confirm the number of incident cases (255) and the percentage column entries in the reclassification tables, since one entry (17, listed as 80.0%) appears inconsistent with its column total.

## Recommendation

**Minor revision** (confidence: low). Statistics do not add up: 17 (80.0): 17 is 0.8% of the column's 2120, not 80%. 5 of 15 main claims VERIFIED, 0 CONTRADICTED, 10 CANNOT BE ASSESSED (2 of them verified in part); 1 documented problem(s). Most claims (8 of 15) could not be checked by the tool: a limit of the check, not a fault found in the paper.

---

Citations re-opened in the source files: **77 of 77 confirmed**.
