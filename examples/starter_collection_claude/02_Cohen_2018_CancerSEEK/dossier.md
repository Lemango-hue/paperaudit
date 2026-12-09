# Review dossier — 02_Cohen_2018_CancerSEEK

**Detection and localization of surgically resectable cancers with a multi-analyte blood test**

Verdicts by: anthropic:claude-haiku-5-5

> **Recommendation: Major revision** (confidence low)
> **6** VERIFIED · **0** CONTRADICTED · **9** CANNOT BE ASSESSED
> **78 of 78 citations** re-opened in the source files and confirmed
>
> **What matters most**
> 1. Spectrum bias: cases are clinically detected cancers, many presumably symptomatic, and mostly stage II–III. Sensitivity in an asymptomatic screening population, where the test is intended to be used, is likely lower, as the 43% stage I sensitivity already suggests. Yet the headline sensitivities are presented as relevant to cancers without screening tests. [02_Cohen_2018_CancerSEEK · paper.pdf · p. 1 · abstract · sentence p1.s24]
> 2. The controls exclude people with autoimmune disease, chronic kidney disease and dysplasia, and are about 9 years younger (median 55 vs 64). Protein markers such as CA19-9, CEA, OPN and TIMP-1 rise with age and with inflammatory or renal conditions. Specificity is therefore likely overestimated, and age may partly drive the discrimination; no age matching or adjustment is reported. [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s8]
> 3. The 8 proteins were chosen from 39 by their ability to discriminate cases from controls in this same sample set. Cross-validation is reported only for the classifier, so selection may be optimistic unless feature selection was nested within folds. No independent external validation cohort is presented. [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s14]

| # | Claim | Status | Basis | Page |
|---|---|---|---|---|
| 1 | CancerSEEK, a blood test assessing circulating protein levels and mutations in… | VERIFIED | text only | 1 |
| 2 | CancerSEEK tests were positive in a median of 70% of the eight cancer types… | CANNOT BE ASSESSED | text only | 1 |
| 3 | CancerSEEK sensitivities ranged from 69 to 98% for detection of five cancer… | CANNOT BE ASSESSED | recomputed from data | 1 |
| 4 | The specificity of CancerSEEK was greater than 99%, with only 7 of 812 healthy… | CANNOT BE ASSESSED | text only | 1 |
| 5 | CancerSEEK localized the cancer to a small number of anatomic sites in a… | VERIFIED | text only | 1 |
| 6 | The sensitivity of amplicon-based detection follows a fractional power law… | VERIFIED | text only | 2 |
| 7 | Raising the number of amplicons beyond the plateau would not detect… | CANNOT BE ASSESSED | text only | 2 |
| 8 | The 61-amplicon panel detected at least one mutation in 82%, two mutations in… | VERIFIED | text only | 2 |
| 9 | The panel detected a larger fraction of tumors than predicted by COSMIC data… | CANNOT BE ASSESSED | text only | 2 |
| 10 | Multiplex-PCR labeling each original template molecule with a DNA barcode… | CANNOT BE ASSESSED | text only | 2 |
| 11 | Partitioning plasma DNA into multiple replicate aliquots increased the… | CANNOT BE ASSESSED | text only | 2 |
| 12 | Eight of 39 reproducibly measured protein biomarkers were particularly useful… | CANNOT BE ASSESSED | text only | 2 |
| 13 | The probabilistic rather than deterministic nature of the approach used to… | CANNOT BE ASSESSED | text only | 3 |
| 14 | The median sensitivity of CancerSEEK among the eight cancer types evaluated… | VERIFIED | figure read from the image | 3 |
| 15 | The median sensitivity of CancerSEEK ranged from 98% in ovarian cancers to 33%… | VERIFIED | recomputed from data | 3 |

## Summary

The paper describes CancerSEEK, a blood test that assesses circulating protein levels and mutations in cell-free DNA to detect eight common cancer types. Applied to 1005 patients with nonmetastatic, clinically detected cancers of the ovary, liver, stomach, pancreas, esophagus, colorectum, lung, or breast, the test was positive in a median of 70% of cancer types. Sensitivity ranged from 69% to 98% for five cancers (ovary, liver, stomach, pancreas, esophagus) lacking screening tests for average-risk individuals. Specificity exceeded 99%, with 7 of 812 healthy controls testing positive. The test also localized the cancer to a few anatomic sites in a median of 83% of patients.

**Key findings of this review**

- Headline claim 2 is stated, but the tool found no independent passage or data cell that checks it: CancerSEEK tests were positive in a median of 70% of the eight cancer types among 1005 patients with… [02_Cohen_2018_CancerSEEK · paper.pdf · p. 1 · abstract · sentence p1.s24]
- Headline claim 3 is stated, but the tool found no independent passage or data cell that checks it: CancerSEEK sensitivities ranged from 69 to 98% for detection of five cancer types (ovary, liver, stomach,… [02_Cohen_2018_CancerSEEK · paper.pdf · p. 1 · abstract · sentence p1.s26]
- Headline claim 4 is stated, but the tool found no independent passage or data cell that checks it: The specificity of CancerSEEK was greater than 99%, with only 7 of 812 healthy controls scoring positive. [02_Cohen_2018_CancerSEEK · paper.pdf · p. 1 · abstract · sentence p1.s27]

## Expert assessment

The paper reports a case-control evaluation of a combined cfDNA mutation (61-amplicon) and 8-protein blood test in 1005 patients with clinically detected stage I–III cancers of eight types and 812 healthy controls. Within this design it shows a cross-validated median sensitivity of 70% at >99% specificity, high plasma–tumor mutation concordance, and above-chance tissue-of-origin prediction. The main reservation is that a case-control design with symptomatic, already-diagnosed cancers and a younger, selectively healthy control group cannot establish screening performance. Sensitivity is lower in stage I, and specificity in a screening population with comorbidities is untested. Model development and thresholds were also tuned on the same cohort, with no independent validation set.

**Do the conclusions follow from the evidence?** Only in part. Detection and localization of clinically diagnosed cancers versus healthy controls is supported. Framing the test as an early-detection screening tool with >99% specificity goes beyond a case-control study of known cancers and highly selected controls. “Our study lays the conceptual and practical foundation for a single, multi-analyte blood test for cancers of many types.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 4 · body · sentence p4.s17]

**Major concerns**

- Spectrum bias: cases are clinically detected cancers, many presumably symptomatic, and mostly stage II–III. Sensitivity in an asymptomatic screening population, where the test is intended to be used, is likely lower, as the 43% stage I sensitivity already suggests. Yet the headline sensitivities are presented as relevant to cancers without screening tests. “We applied this test, called CancerSEEK, to 1005 patients with nonmetastatic, clinically detected cancers of the ovary, liver, stomach, pancreas, esophagus, colorectum, lung, or breast.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 1 · abstract · sentence p1.s24]
- The controls exclude people with autoimmune disease, chronic kidney disease and dysplasia, and are about 9 years younger (median 55 vs 64). Protein markers such as CA19-9, CEA, OPN and TIMP-1 rise with age and with inflammatory or renal conditions. Specificity is therefore likely overestimated, and age may partly drive the discrimination; no age matching or adjustment is reported. “The healthy control cohort consisted of 812 individuals of median age 55 (range 17 to 88) with no known history of cancer, high-grade dysplasia, autoimmune disease, or chronic kidney disease.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s8]
- The 8 proteins were chosen from 39 by their ability to discriminate cases from controls in this same sample set. Cross-validation is reported only for the classifier, so selection may be optimistic unless feature selection was nested within folds. No independent external validation cohort is presented. “Eight of the 39 proteins proved to be particularly useful for discriminating cancer patients from healthy controls (table S3).” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s14]

**Minor concerns**

- Stage I sensitivity rests on small per-type groups (e.g., 100% for liver, 20% for esophagus). These estimates are imprecise and need replication; per-type stage I counts and confidence intervals should be foregrounded. “The sensitivity for the earliest-stage cancers (stage I) was highest for liver cancer (100%) and lowest for esophageal cancer (20%).” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s19]
- Localization was evaluated only among the eight cancer types in a closed set, with gender as an input and esophagus/stomach merged. Accuracy when other cancers or benign conditions are present is unknown. Binomial P values against chance are a weak benchmark. “Without any clinical information about the patients, we were able to localize the source of the cancer to two anatomic sites in a median of 83% of these patients” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s30]
- The claim that the panel beat the COSMIC prediction because PCR sequencing is more sensitive is asserted as causal. Differences in cohort composition, or the detection of non-driver or artefactual variants, are alternative explanations that were not examined. “We were able to detect a larger fraction of tumors than predicted by the COSMIC data set because the PCR-based sequencing assay we used was more sensitive” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s23]
- The amplicon plateau and the claim that more amplicons would increase false positives come from public data modelling. The false-positive side was not tested empirically. “Once this plateau was reached, raising the number of amplicons would not detect substantially more cancers but would increase the probability of false-positive results.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s18]

**Strengths**

- Large multi-type cohort with a sizeable healthy control group. Performance is estimated by repeated 10-fold cross-validation rather than resubstitution. “The mean sensitivities and specificities were determined by 10 iterations of 10-fold crossvalidations.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s10]
- Plasma mutations were checked against matched primary tumours, supporting the tumour origin of detected ctDNA. “We found that the mutation in the plasma was identical to a mutation found in the primary tumor of the same individual in 138 (90%) of these 153 cases” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s22]
- The authors appropriately state that clinical utility requires prospective population studies, and they treat control positives conservatively. “To actually establish the clinical utility of CancerSEEK and to demonstrate that it can save lives, prospective studies of all incident cancer types in a large population will be required.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 4 · body · sentence p4.s20]

Written by claude-opus-5-5; every point quotes the passage it rests on, and each quote was found again in the paper. It does not change any status above.

## Main claims

1. CancerSEEK, a blood test assessing circulating protein levels and mutations in cell-free DNA, can detect eight common cancer types.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 1 · abstract · sentence p1.s23]
2. CancerSEEK tests were positive in a median of 70% of the eight cancer types among 1005 patients with nonmetastatic, clinically detected cancers.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 1 · abstract · sentence p1.s24], [02_Cohen_2018_CancerSEEK · paper.pdf · p. 1 · abstract · sentence p1.s25]
3. CancerSEEK sensitivities ranged from 69 to 98% for detection of five cancer types (ovary, liver, stomach, pancreas, and esophagus) for which no screening tests are available for average-risk individuals.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 1 · abstract · sentence p1.s26]
4. The specificity of CancerSEEK was greater than 99%, with only 7 of 812 healthy controls scoring positive.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 1 · abstract · sentence p1.s27], [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s4]
5. CancerSEEK localized the cancer to a small number of anatomic sites in a median of 83% of the patients.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 1 · abstract · sentence p1.s28]
6. The sensitivity of amplicon-based detection follows a fractional power law with the number of amplicons, plateauing at about 60 amplicons.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s17]
7. Raising the number of amplicons beyond the plateau would not detect substantially more cancers but would increase the probability of false-positive results.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s18]
8. The 61-amplicon panel detected at least one mutation in 82%, two mutations in 47%, and more than two mutations in 8% of the 805 cancers evaluated.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s22]
9. The panel detected a larger fraction of tumors than predicted by COSMIC data because the PCR-based sequencing assay was more sensitive for detecting mutations than conventional genome-wide sequencing.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s23]
10. Multiplex-PCR labeling each original template molecule with a DNA barcode minimizes errors inherent to massively parallel sequencing.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s27], [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s28]
11. Partitioning plasma DNA into multiple replicate aliquots increased the signal-to-noise ratio and allowed identification of mutations present at lower prevalence than if all plasma DNA were evaluated at once.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s29], [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s31]
12. Eight of 39 reproducibly measured protein biomarkers were particularly useful for discriminating cancer patients from healthy controls.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s13], [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s14]
13. The probabilistic rather than deterministic nature of the approach used to call a sample positive is evident from the feature-exclusion sensitivity analysis.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s3]
14. The median sensitivity of CancerSEEK among the eight cancer types evaluated was 70%.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s15]
15. The median sensitivity of CancerSEEK ranged from 98% in ovarian cancers to 33% in breast cancers.  
   Stated at [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s15]

## Evidence check

### Claim 1 — VERIFIED

Basis: text only

The passages describe CancerSEEK as a blood test combining protein levels and cell-free DNA mutations, applied to patients with eight cancer types and reporting detection sensitivity for each. The claim's wording 'can detect' matches the reported per-type sensitivities, though the performance is moderate (median 70%, specificity >99%), so the claim is a fair but somewhat general summary. The cited passages state the result.
- related passage (not independent): “We applied this test, called CancerSEEK, to 1005 patients with nonmetastatic, clinically detected cancers of the ovary, liver, stomach, pancreas, esophagus, colorectum, lung, or breast.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 1 · abstract · sentence p1.s24]
- context: “CancerSEEK evaluates levels of eight proteins and the presence of mutations in 1933 distinct” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s32]
- supports: “The median sensitivity of CancerSEEK among the eight cancer types evaluated was 70%” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s15]
- related passage (not independent): “The median performance among the eight cancer types assessed was 70%.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · Figure 2 · sentence p3.s32]
- issue: The sensitivity figures are from a clinically detected patient cohort, not a screening population.

### Claim 2 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: The supplementary methods and figures PDF is linked here (PubMed Central supplement). The download returned a verification page during assembly. None of the 45 supplied table(s) holds its figures, and no passage of the paper other than its own sentence gives them.

- related passage (not independent): “The median sensitivity of CancerSEEK among the eight cancer types evaluated was 70%” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s15]
- related passage (not independent): “The median performance among the eight cancer types assessed was 70%.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · Figure 2 · sentence p3.s32]
- issue: Claim says 'nonmetastatic' while p2.s25 describes stage I to III cancers; this is a reasonable equivalence but not verbatim.

### Claim 3 — CANNOT BE ASSESSED

Basis: recomputed from data

**Verified in part: the evidence backs only part of the claim; the rest could not be checked.**

**Why it cannot be assessed:** Not shown: The statement that no screening tests exist for average-risk individuals is not backed; p2.s4 says only that no blood-based tests are in common clinical use for the eight types. What it rests on is not among the supplied files: The supplementary methods and figures PDF is linked here (PubMed Central supplement). The download returned a verification page during assembly.

The passages confirm the 98% upper bound for ovarian cancer and name the five cancer types. They do not give the 69% lower bound for those five types, and they do not state that no screening tests exist for average-risk individuals.
- related passage (not independent): “ranged from 98% in ovarian cancers to 33% in breast cancers (Fig. 2C).” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s15]
- context: “We then used CancerSEEK to study 1005 patients who had been diagnosed with stage I to III cancers of the ovary, liver, stomach, pancreas,” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s25]
- context: “We estimate the cost of the test to be less than $500,” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 4 · body · sentence p4.s18]
- data: 69 [02_Cohen_2018_CancerSEEK · data/supplementary_tables_S1_to_S11.xlsx [Table S4]: lowest per-type CancerSEEK sensitivity (%) among ovary, liver, stomach, pancreas and esophagus; the claim's range is 69 to 98%, and this RESULT is the lower bound = 68.89 (recomputed)]
- figure check (shows it): Bars read ovary ~98%, liver ~98%, stomach ~72%, pancreas ~72%, esophagus ~69%, so the five types span about 69–98%. [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · Figure 2C (read from the image)]
- issue: The statement that no screening tests exist for average-risk individuals is not backed; p2.s4 says only that no blood-based tests are in common clinical use for the eight types.
- issue: The passages give a 33%-98% range for all eight types, not the five-type range the claim describes.

### Claim 4 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: The supplementary methods and figures PDF is linked here (PubMed Central supplement). The download returned a verification page during assembly. None of the 45 supplied table(s) holds its figures, and no passage of the paper other than its own sentence gives them.

- reports (the claim's own sentence): “>99%; only 7 of the 812 individuals without known cancers scored positive.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s4]
- related passage (not independent): “The healthy control cohort consisted of 812 individuals” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s8]

### Claim 5 — VERIFIED

Basis: text only

The results state that the cancer was localized to two anatomic sites in a median of 83% of the patients with positive tests. "A small number of anatomic sites" is an acceptable paraphrase of "two". The abstract's "patients" is implicitly the positive-test cancer patients, which the passages identify. The cited passages state the result.
- supports: “we were able to localize the source of the cancer to two anatomic sites in a median of 83% of these patients” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s30]
- context: “to study the 626 cancer patients with positive CancerSEEK tests.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s29]
- issue: The denominator is the 626 patients with positive CancerSEEK tests, not all patients. The claim does not say so, but this is a minor looseness in wording.
- issue: "Small number" stands in for the exact figure of two sites.

### Claim 6 — VERIFIED

Basis: text only

The results text and the Fig. 1 caption both report the power-law relationship and the plateau at ~60 amplicons. The claim restates this and adds nothing the passages do not cover. The cited passages state the result.
- reports (the claim's own sentence): “Using publicly available sequencing data, we found that there was a fractional power law relationship between the number of amplicons required and the sensitivity of detection, with a plateau at ~60 amplicons (Fig. 1).” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s17]
- supports: “The sensitivity of detection increases with the number of amplicons but plateaus at ~60 amplicons.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · Figure 1 · sentence p2.s33]
- figure check (shows it): The curves rise steeply and then flatten after about 50–60 amplicons; the All cancers curve reaches ~63% near 60 amplicons and only ~71% by 200. [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · Figure 1 (read from the image)]
- issue: No fitted exponent or fit statistics are given for the power law. The paper itself reports the result only as a finding from COSMIC data, so this is not an overstatement by the claim.
- issue: The 'sensitivity' is a predicted detection proportion from COSMIC primary-tumor data, not measured assay sensitivity. The claim's wording is compatible with this.

### Claim 7 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- reports (the claim's own sentence): “Once this plateau was reached, raising the number of amplicons would not detect substantially more cancers but would increase the probability of false-positive results.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s18]
- related passage (not independent): “The sensitivity of detection increases with the number of amplicons but plateaus at ~60 amplicons.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · Figure 1 · sentence p2.s33]
- related passage (not independent): “This decreasing marginal utility defined the optimal number of amplicons.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s19]
- issue: The plateau is derived from COSMIC data, not from measured assay performance.

### Claim 8 — VERIFIED

Basis: text only

The claim's numbers (82%, 47%, 8%, 805 cancers, 61-amplicon panel) match the reported results verbatim, and the figure caption corroborates the 82% figure. The passages do not separately corroborate the 47% and 8% values, but nothing contradicts them. The cited passages state the result.
- reports (the claim's own sentence): “In practice, the panel performed considerably better, detecting at least one mutation in 82%, two mutations in 47%, and more than two mutations in 8% of the 805 cancers evaluated in our study (Fig. 1, colored dots; fig. S1; and table S2).” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s22]
- supports: “Colored dots indicate the fraction of cancers detected by using the 61-amplicon panel used in 805 cancers evaluated in our study, which averaged 82%.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · Figure 1 · sentence p2.s33]
- context: “we designed a 61amplicon panel, with each amplicon querying an average of 33 base pairs (bp) within one of 16 genes” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s20]
- figure check (does not show it): The All cancers dot at 61 amplicons sits at ~82%, but the figure does not show the 47% (two mutations) or 8% (more than two mutations) breakdowns. [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · Figure 1 (read from the image)]

### Claim 9 — CANNOT BE ASSESSED

Basis: text only

**Verified in part: the evidence backs only part of the claim; the rest could not be checked.**

**Why it cannot be assessed:** Not shown: The causal explanation (greater assay sensitivity) has no direct evidence in the passages, and no head-to-head comparison with genome-wide sequencing is given. It is the authors' interpretation: no result, table or data of the paper tests it directly.

The passages show that the panel detected more tumors than COSMIC predicted. The explanation, that the PCR assay is more sensitive than genome-wide sequencing, is only asserted in the claim's own sentence. No passage compares the two methods or tests this explanation.
- reports (the claim's own sentence): “We were able to detect a larger fraction of tumors than predicted by the COSMIC data set because the PCR-based sequencing assay we used was more sensitive for detecting mutations than conventional genome-wide sequencing.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s23]
- related passage (not independent): “the panel performed considerably better, detecting at least one mutation in 82%, two mutations in 47%, and more than two mutations in 8% of the 805 cancers” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s22]
- related passage (not independent): “this panel would theoretically detect 41% (liver) to 95% (pancreas) of the cancers in the Catalog of Somatic Mutations in Cancer (COSMIC) data set” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s21]
- issue: The causal explanation (greater assay sensitivity) has no direct evidence in the passages, and no head-to-head comparison with genome-wide sequencing is given.
- issue: The 82% figure is an average over 805 cancers, while the COSMIC predictions are per tumor type, so the comparison is not like for like.
- issue: The COSMIC prediction is 41–95% in p2.s21 but 60–100% in p2.s24, so the predicted ranges are not consistent across passages.

### Claim 10 — CANNOT BE ASSESSED

Basis: text only

**Why it cannot be assessed:** It describes what the method does; only running the method on the data would check it, and no output of it in the paper or the folder shows this.

The only passages stating the claim are the paper's own sentences, which cite ref 24 for the error-minimization point. No passage reports data on sequencing error rates with or without barcoding. No passage matching this claim was found by the tool in the paper or its data.
- reports (the claim's own sentence): “First, we used multiplex-PCR to directly and uniquely label each original template molecule with a DNA barcode.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s27]
- reports (the claim's own sentence): “This design minimizes the errors inherent to massively parallel sequencing (24) and makes efficient use of the small amount of cellfree DNA present in plasma.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s28]
- issue: No empirical comparison or error-rate data for barcoded versus non-barcoded sequencing in the passages
- issue: Error-minimization is backed only by citation (24) and the paper's own assertion
- issue: Passages marked as reporting data are only the claim's own sentences, so they add no independent evidence

### Claim 11 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- reports (the claim's own sentence): “Additionally, we divided the total amount of DNA recovered from plasma into multiple aliquots and performed independent assays on each replicate.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s29]
- reports (the claim's own sentence): “Because the sensitivity of detection is often limited by the fraction of mutant alleles in each replicate, this partitioning strategy allowed us to increase the signal-to-noise ratio and identify mutations present at lower prevalence than possible if all of the plasma DNA was evaluated at once.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s31]
- related passage (not independent): “this decreases the number of DNA molecules per well; however, it increases the fraction of each mutant molecule per well, making the mutants easier to detect.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s30]
- issue: No data compare partitioned and unpartitioned assays, so the signal-to-noise gain is not measured.
- issue: No lower detection limit or prevalence figure is given to show mutations were found at lower prevalence.
- issue: The claim is a restatement of the paper's own rationale ('Because...'), which counts as reasoning, not evidence.

### Claim 12 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: The supplementary methods and figures PDF is linked here (PubMed Central supplement). The download returned a verification page during assembly. None of the 45 supplied table(s) holds its figures, and no passage of the paper other than its own sentence gives them.

- reports (the claim's own sentence): “We found that 39 of these proteins could be reproducibly evaluated through a single immunoassay platform, and we then used this platform to assay all plasma samples (table S3).” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s13]
- reports (the claim's own sentence): “Eight of the 39 proteins proved to be particularly useful for discriminating cancer patients from healthy controls (table S3).” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s14]
- issue: The claim's specific numbers rest on table S3, which is not among the passages, so the per-protein discrimination statistics cannot be checked.
- issue: No AUC or sensitivity/specificity values for the eight proteins are given in the passages; 'particularly useful' is a qualitative description.

### Claim 13 — CANNOT BE ASSESSED

Basis: text only

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

The only support is the claim's own sentence pointing to fig. S4. The passages contain none of the fig. S4 data, so they do not show that the approach is probabilistic. Passage p3.s7 describes a rule that looks deterministic, which does not help the claim. No passage matching this claim was found by the tool in the paper or its data.
- reports (the claim's own sentence): “The probabilistic rather than deterministic nature of the approach used here to call a sample positive is evident from fig. S4; each panel represents the sensitivity of CancerSEEK when one specific feature was excluded from the analysis.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s3]
- context: “The presence of a mutation in an assayed gene or an elevation in the level of any of these proteins would classify a patient as positive.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s7]
- issue: Fig. S4 results are not included in the passages, so the claim cannot be checked.
- issue: The any-feature-positive rule in p3.s7 reads as deterministic; the passages do not reconcile this with the claim.

### Claim 14 — VERIFIED

Basis: figure read from the image

**Figure 2C shows it: The eight bars read ~98, 98, 72, 72, 69, 65, 59, 33%, giving a median of about 70%, consistent with the 70% stated in the caption..**

The figure caption and results sentence both report the median sensitivity across the eight cancer types as 70%, matching the claim exactly. The paper states this; the tool found nothing independent to check it against.
- reports (the claim's own sentence): “The median sensitivity of CancerSEEK among the eight cancer types evaluated was 70% (P < 10−96 one-sided binomial test) and ranged from 98% in ovarian cancers to 33% in breast cancers (Fig. 2C).” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s15]
- related passage (not independent): “The median performance among the eight cancer types assessed was 70%.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · Figure 2 · sentence p3.s32]
- figure check (shows it): The eight bars read ~98, 98, 72, 72, 69, 65, 59, 33%, giving a median of about 70%, consistent with the 70% stated in the caption. [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · Figure 2C (read from the image)]
- issue: The only support is the paper's own reporting of the figure; the claim's value appears in both the results text and the Fig. 2 caption without contradiction.

### Claim 15 — VERIFIED

Basis: recomputed from data

The claim's numbers (98% ovarian, 33% breast, range across the eight cancer types) match the results sentence exactly, and the Fig. 2C caption supports the per-tumor-type presentation. The paper states this and the data reproduce its numbers.
- reports (the claim's own sentence): “The median sensitivity of CancerSEEK among the eight cancer types evaluated was 70% (P < 10−96 one-sided binomial test) and ranged from 98% in ovarian cancers to 33% in breast cancers (Fig. 2C).” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s15]
- data: 33% [02_Cohen_2018_CancerSEEK · data/supplementary_tables_S1_to_S11.xlsx [Table S4]: CancerSEEK test sensitivity (% positive) among breast cancer patients, all stages = 33.49 (recomputed)]
- figure check (shows it): Ovary is the highest bar at ~98% and breast the lowest at ~33%. [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · Figure 2C (read from the image)]
- issue: Figure 2C caption gives only error bars for per-type sensitivity; the specific 98% and 33% values are reported only in the text, not visible in the caption.

## Data and code check

**Files read:** data/supplementary_tables_S1_to_S11.xlsx, fetched/github_CancerSEEKv1/MEGA Protein Dataset for Logistic Regression_ December 9_ 2017.xlsx, fetched/github_CancerSEEKv1/MEGA Protein Dataset for Random Forest_ December 9_ 2017.xlsx, fetched/github_CancerSEEKv1/ReadMe.txt, fetched/github_CancerSEEKv1/Results/OnlyThisProtein/_Round 1.csv, fetched/github_CancerSEEKv1/Results/OnlyThisProtein/_Round 10.csv, fetched/github_CancerSEEKv1/Results/OnlyThisProtein/_Round 2.csv, fetched/github_CancerSEEKv1/Results/OnlyThisProtein/_Round 3.csv, fetched/github_CancerSEEKv1/Results/OnlyThisProtein/_Round 4.csv, fetched/github_CancerSEEKv1/Results/OnlyThisProtein/_Round 5.csv, fetched/github_CancerSEEKv1/Results/OnlyThisProtein/_Round 6.csv, fetched/github_CancerSEEKv1/Results/OnlyThisProtein/_Round 7.csv, fetched/github_CancerSEEKv1/Results/OnlyThisProtein/_Round 8.csv, fetched/github_CancerSEEKv1/Results/OnlyThisProtein/_Round 9.csv, fetched/github_CancerSEEKv1/Results/RFDatawithCtdna8proteins.csv, fetched/github_CancerSEEKv1/Results/RFDatawithCtdna8proteinswithoutCA125.csv, fetched/github_CancerSEEKv1/Results/RFDatawithCtdna8proteinswithoutCA199.csv, fetched/github_CancerSEEKv1/Results/RFDatawithCtdna8proteinswithoutCEA.csv, fetched/github_CancerSEEKv1/Results/RFDatawithCtdna8proteinswithoutCtdna.csv, fetched/github_CancerSEEKv1/Results/RFDatawithCtdna8proteinswithoutHGF.csv, fetched/github_CancerSEEKv1/Results/RFDatawithCtdna8proteinswithoutMyeloperoxidase.csv, fetched/github_CancerSEEKv1/Results/RFDatawithCtdna8proteinswithoutOPN.csv, fetched/github_CancerSEEKv1/Results/RFDatawithCtdna8proteinswithoutProlactin.csv, fetched/github_CancerSEEKv1/Results/RFDatawithCtdna8proteinswithoutTIMP1.csv, fetched/github_CancerSEEKv1/Results/RemoveThisPrtoein/_Round 1.csv, fetched/github_CancerSEEKv1/Results/RemoveThisPrtoein/_Round 10.csv, fetched/github_CancerSEEKv1/Results/RemoveThisPrtoein/_Round 2.csv, fetched/github_CancerSEEKv1/Results/RemoveThisPrtoein/_Round 3.csv, fetched/github_CancerSEEKv1/Results/RemoveThisPrtoein/_Round 4.csv, fetched/github_CancerSEEKv1/Results/RemoveThisPrtoein/_Round 5.csv, fetched/github_CancerSEEKv1/Results/RemoveThisPrtoein/_Round 6.csv, fetched/github_CancerSEEKv1/Results/RemoveThisPrtoein/_Round 7.csv, fetched/github_CancerSEEKv1/Results/RemoveThisPrtoein/_Round 8.csv, fetched/github_CancerSEEKv1/Results/RemoveThisPrtoein/_Round 9.csv, fetched/github_CancerSEEKv1/Results/ResultSummary.txt

**Fetched (cited by the paper, not in its folder)**

- github cristomasetti/CancerSEEKv1 (https://github.com/cristomasetti/CancerSEEKv1): 40 file(s) fetched into `fetched/` [02_Cohen_2018_CancerSEEK · README.md · line 9]

**Verified**

- claim 3: 69 reproduced by recomputation from the data [02_Cohen_2018_CancerSEEK · data/supplementary_tables_S1_to_S11.xlsx [Table S4]: lowest per-type CancerSEEK sensitivity (%) among ovary, liver, stomach, pancreas and esophagus; the claim's range is 69 to 98%, and this RESULT is the lower bound = 68.89 (recomputed)]
- claim 15: 33% reproduced by recomputation from the data [02_Cohen_2018_CancerSEEK · data/supplementary_tables_S1_to_S11.xlsx [Table S4]: CancerSEEK test sensitivity (% positive) among breast cancer patients, all stages = 33.49 (recomputed)]

**Analyses redone from the data**

- claim 2: not redone — the tool could not compute this claim's figure from the data files
- claim 3: reproduced — lowest per-type CancerSEEK sensitivity (%) among ovary, liver, stomach, pancreas and esophagus; the claim's range is 69 to 98%, and this RESULT is the lower bound = 68.89 (paper: 69) from data/supplementary_tables_S1_to_S11.xlsx [Table S4]
- claim 4: not redone — the tool could not compute this claim's figure from the data files
- claim 5: not redone — the tool could not compute this claim's figure from the data files
- claim 6: not redone — the tool could not compute this claim's figure from the data files
- claim 8: not redone — the tool could not compute this claim's figure from the data files
- claim 12: not redone — the tool could not compute this claim's figure from the data files
- claim 14: not redone — the tool could not compute this claim's figure from the data files
- claim 15: reproduced — CancerSEEK test sensitivity (% positive) among breast cancer patients, all stages = 33.49 (paper: 33%) from data/supplementary_tables_S1_to_S11.xlsx [Table S4]

**Failed**

- none

**Could not be run**

- fetched/ (5 code files): code fetched from the repository the paper cites: read, not run

## Code against the methods

**Where the code differs from what the paper says**

- none found

**Where the code does what the paper says**

- Mean sensitivity/specificity from 10 repeats of 10-fold cross-validation Paper: “The mean sensitivities and specificities were determined by 10 iterations of 10-fold crossvalidations.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s10] · code: `cvRuns = 10` [02_Cohen_2018_CancerSEEK · fetched/github_CancerSEEKv1/Analysis_1.R · line 13]
- Logistic regression (binomial family) combines mutation and protein features Paper: “incorporated them into a logistic regression algorithm that took into account both mutation data and protein biomarker levels” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s9] · code: `family="binomial",` [02_Cohen_2018_CancerSEEK · fetched/github_CancerSEEKv1/Analysis_3.R · line 339]
- Test thresholded at 99% specificity using the 99th percentile of control scores Paper: “>99%; only 7 of the 812 individuals without known cancers scored positive.” [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s4] · code: `ThisThresh99 <- ProbPredictions[which(Master4ClassificationwithClass$CancerStatus==F)] %>%` [02_Cohen_2018_CancerSEEK · fetched/github_CancerSEEKv1/Analysis_3.R · line 385]

Read by claude-sonnet-5-5 from 4 code file(s); every point quotes the paper sentence and the code line it rests on, both found again in their files. A difference is a question for the authors, not a verdict on a claim.

## Reporting gaps

**Documented problems**

- none found

**Methods concerns** (questions for the authors; they do not change any verdict)

- The case group is older than the control group (age 64 vs 55) and the paper does not say the groups were age-matched or the comparison adjusted for age; age may confound the difference. [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s3] [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s8]

**Missing information**

- Claim 10 cannot be checked against the material provided: Multiplex-PCR labeling each original template molecule with a DNA barcode minimizes errors inherent to massively parallel sequencing. [02_Cohen_2018_CancerSEEK · paper.pdf · p. 2 · body · sentence p2.s27]
- Claim 13 cannot be checked against the material provided: The probabilistic rather than deterministic nature of the approach used to call a sample positive is evident from the feature-exclusion sensitivity analysis. [02_Cohen_2018_CancerSEEK · paper.pdf · p. 3 · body · sentence p3.s3]
- Not in the supplied folder (its README): The supplementary methods and figures PDF is linked here (PubMed Central supplement). The download returned a verification page during assembly. [02_Cohen_2018_CancerSEEK · README.md, line 8]
- Code fetched/github_CancerSEEKv1/Analysis_1.R not run: fetched from the repository the paper cites: read, not run [02_Cohen_2018_CancerSEEK · fetched/github_CancerSEEKv1/Analysis_1.R]
- Code fetched/github_CancerSEEKv1/Analysis_1.sh not run: fetched from the repository the paper cites: read, not run [02_Cohen_2018_CancerSEEK · fetched/github_CancerSEEKv1/Analysis_1.sh]
- Code fetched/github_CancerSEEKv1/Analysis_2.R not run: fetched from the repository the paper cites: read, not run [02_Cohen_2018_CancerSEEK · fetched/github_CancerSEEKv1/Analysis_2.R]
- Code fetched/github_CancerSEEKv1/Analysis_3.R not run: fetched from the repository the paper cites: read, not run [02_Cohen_2018_CancerSEEK · fetched/github_CancerSEEKv1/Analysis_3.R]
- Code fetched/github_CancerSEEKv1/Analysis_4.r not run: fetched from the repository the paper cites: read, not run [02_Cohen_2018_CancerSEEK · fetched/github_CancerSEEKv1/Analysis_4.r]

## Questions for the authors

1. Claim 3: Can the authors provide a citation or evidence that no screening tests exist for average-risk individuals for ovary, liver, stomach, pancreas, and esophagus cancers, and reconcile the 69–98% range with the 33–98% range reported for all eight types?
2. Claim 4 and Claim 1: Given that the sensitivity estimates come from a clinically detected cohort, what specificity and sensitivity would be expected in an asymptomatic screening population, and can the authors report performance in such a cohort?
3. Claims 6 and 7: What exponent and goodness-of-fit statistics support the fractional power-law claim, and can the authors show measured (not COSMIC-predicted) detection rates versus amplicon number to justify the plateau at about 60 amplicons?
4. Claim 9: Can the authors provide a direct head-to-head comparison of the targeted PCR-based assay against genome-wide sequencing on the same tumors to support the claim that greater assay sensitivity explains the excess detection over COSMIC predictions?
5. Claims 10 and 11: Can the authors provide empirical error-rate data comparing barcoded versus non-barcoded sequencing, and a comparison of partitioned versus unpartitioned plasma assays showing the signal-to-noise gain and lower detectable prevalence?
6. Claim 13: How does the any-feature-positive calling rule described in the main text reconcile with the claim that the approach is probabilistic, and what do the feature-exclusion results in Fig. S4 show?
7. Claim 12: Can the authors report AUC and sensitivity/specificity values for each of the eight discriminative protein biomarkers, drawn from table S3, to substantiate the 'particularly useful' description?

## Recommendation

**Major revision** (confidence: low). Headline claim 2 is stated, but the tool found no independent passage or data cell that checks it: CancerSEEK tests were positive in a median of 70% of the eight cancer types among 1005 patients with… 6 of 15 main claims VERIFIED, 0 CONTRADICTED, 9 CANNOT BE ASSESSED (2 of them verified in part); 0 documented problem(s). The expert assessment finds that the conclusions follow only in part from the evidence (3 major concerns).

---

Citations re-opened in the source files: **78 of 78 confirmed**.
