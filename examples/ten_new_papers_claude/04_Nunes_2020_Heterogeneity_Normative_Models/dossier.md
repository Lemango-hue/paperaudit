# Review dossier — 04_Nunes_2020_Heterogeneity_Normative_Models

**Measuring heterogeneity in normative models as the effective number of deviation patterns**

Verdicts by: anthropic:claude-haiku-5-5

> **Recommendation: Major revision** (confidence low)
> **5** VERIFIED · **0** CONTRADICTED · **10** CANNOT BE ASSESSED
> **85 of 85 citations** re-opened in the source files and confirmed
>
> **What matters most**
> 1. Normative-cohort deviances come from out-of-fold models (10-fold CV), while clinical-cohort deviances come from a single model trained on the entire normative sample. Fold-to-fold differences in model fit could make control deviation patterns more dispersed and inflate their ENDevs. This could produce part of the small control>autism gap independently of any clinical effect. The same asymmetry exists in the MNIST design, where other digits are scored with a model trained on all normative-class images. A design where both groups are scored by identically trained models is needed. [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 8 · results · sentence p8.s18]
> 2. ENDevs is presented as estimating the number of distinct ways a cohort deviates, but no experiment checks that it recovers a known number of deviation patterns. For example, there is no synthetic affected group built as a mixture of k subtypes with differing deviation profiles. The only synthetic case has one affected group, so the experiments show ENDevs is lower for a coherent group, not that its value counts patterns. [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 2 · introduction · sentence p2.s10]
> 3. The real-data evidence is weak. The autism–control difference is described as slight and is absent for the bottom-100c% deviances. The accumulation curves show neither group plateaus, so ENDevs is still sample-size dependent at N=199 per group. This does not support presenting the finding as consistent across real-world neuroimaging data. [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 10 · results · sentence p10.s16]

| # | Claim | Status | Basis | Page |
|---|---|---|---|---|
| 1 | Heterogeneity in the normative modeling setting can be measured as the… | VERIFIED | text only | 1 |
| 2 | Lower effective number of deviation patterns is associated with the presence… | CANNOT BE ASSESSED | text only | 1 |
| 3 | The association between lower effective number of deviation patterns and… | CANNOT BE ASSESSED | text only | 1 |
| 4 | The association between lower effective number of deviation patterns and… | CANNOT BE ASSESSED | text only | 1 |
| 5 | The Rényi heterogeneity measure satisfies the replication principle, so that a… | CANNOT BE ASSESSED | text only | 3 |
| 6 | Unlike variance and entropies, Rényi heterogeneity scales linearly with the… | CANNOT BE ASSESSED | text only | 3 |
| 7 | In the synthetic experiment, a clinical cohort will have a lower ENDevs than a… | VERIFIED | text only | 5 |
| 8 | There are no existing approaches for quantifying the absolute amount of… | CANNOT BE ASSESSED | text only | 2 |
| 9 | The cVAE was implemented with an 8-dimensional latent space. | CANNOT BE ASSESSED | text only | 6 |
| 10 | Standardized deviance for the image data was computed with the squared… | CANNOT BE ASSESSED | text only | 8 |
| 11 | The effective number of deviation patterns (ENDevs) is expected to be greatest… | VERIFIED | figure read from the image | 8 |
| 12 | In the MNIST experiment, the peak ENDevs occur when the clinical and normative… | CANNOT BE ASSESSED | text only | 10 |
| 13 | In the synthetic experiment, the affected group's ENDevs is lower than that of… | VERIFIED | figure read from the image | 10 |
| 14 | Sparsity of the c-deviant feature distributions increases inversely… | CANNOT BE ASSESSED | text only | 9 |
| 15 | The effective number of c-deviant features per subject increases with c. | VERIFIED | figure read from the image | 9 |

## Summary

The paper extends normative modeling, a method for characterizing how clinical cohorts deviate from a reference population on biological features, with an approach to measure heterogeneity within a cohort. The measure builds on Representational Rényi Heterogeneity, a generalization of diversity measures used across disciplines. Heterogeneity is defined as the effective number of coherent deviation patterns by which a sample differs from a normative distribution. The authors report that a lower effective number of deviation patterns is associated with systematic differences from a non-degenerate normative distribution. This is shown across a Gaussian process model applied to synthetic and real neuroimaging data, and a variational autoencoder applied to a handwritten image database.

**Key findings of this review**

- Headline claim 2 is stated, but the tool found no independent passage or data cell that checks it: Lower effective number of deviation patterns is associated with the presence of systematic differences from… [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 1 · abstract · sentence p1.s11]
- Headline claim 3 is stated, but the tool found no independent passage or data cell that checks it: The association between lower effective number of deviation patterns and systematic differences from the… [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 1 · abstract · sentence p1.s12]
- Headline claim 4 is stated, but the tool found no independent passage or data cell that checks it: The association between lower effective number of deviation patterns and systematic differences from the… [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 1 · abstract · sentence p1.s12]

## Expert assessment

The paper proposes the effective number of deviation patterns (ENDevs), a Rényi-heterogeneity index built from the per-subject top-100c% deviant features of a normative model. It illustrates the index on one synthetic simulation, on MNIST digit classes and on ABIDE autism versus control neuroimaging data. The synthetic and MNIST results behave as expected. The real-data difference is small, sample-size dependent and possibly affected by an asymmetry in how normative and clinical deviances are computed. The index is also never validated against a known number of deviation subtypes, so the general claim that lower ENDevs tracks systematic deviation rests on a few illustrative cases rather than a demonstrated property.

**Do the conclusions follow from the evidence?** Only in part. The measure is well defined and behaves as hypothesized in the synthetic and MNIST illustrations. The abstract's general association, and especially its consistency on real neuroimaging data, goes beyond what three illustrative experiments, one of them showing only a slight effect, can establish. “We show that lower effective number of deviation patterns is associated with the presence of systematic differences” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 1 · abstract · sentence p1.s11]

**Major concerns**

- Normative-cohort deviances come from out-of-fold models (10-fold CV), while clinical-cohort deviances come from a single model trained on the entire normative sample. Fold-to-fold differences in model fit could make control deviation patterns more dispersed and inflate their ENDevs. This could produce part of the small control>autism gap independently of any clinical effect. The same asymmetry exists in the MNIST design, where other digits are scored with a model trained on all normative-class images. A design where both groups are scored by identically trained models is needed. “trained on these 132 features using the entire normative sample to obtain standardized deviance scores for the clinical group” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 8 · results · sentence p8.s18]
- ENDevs is presented as estimating the number of distinct ways a cohort deviates, but no experiment checks that it recovers a known number of deviation patterns. For example, there is no synthetic affected group built as a mixture of k subtypes with differing deviation profiles. The only synthetic case has one affected group, so the experiments show ENDevs is lower for a coherent group, not that its value counts patterns. “which estimates the number of distinct ways in which a cohort deviates from the normative distribution” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 2 · introduction · sentence p2.s10]
- The real-data evidence is weak. The autism–control difference is described as slight and is absent for the bottom-100c% deviances. The accumulation curves show neither group plateaus, so ENDevs is still sample-size dependent at N=199 per group. This does not support presenting the finding as consistent across real-world neuroimaging data. “neither group achieves a consistent plateau value for ENDevs, suggesting that further sampling will likely discover further novel variation” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 10 · results · sentence p10.s16]

**Minor concerns**

- In the synthetic experiment, the affected group differs only in its covariate distribution, which the model conditions on. Its deviations may therefore reflect GP extrapolation outside the training covariate range rather than a disorder-like shift in the response function. Only one parameterization and one draw of N=50 were examined. Varying effect size, group size and generative structure would show how robust the ENDevs difference is. “NAffected = 50 sampled from an “affected” group characterized by different covariate distributions” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 5 · results · sentence p5.s19]
- Group comparisons rely on visual comparison of bootstrap 95% CIs across several thresholds and three deviance definitions, with no formal test or multiplicity consideration. A permutation test of the group difference in ENDevs (shuffling labels) would be more appropriate. Bootstrap resampling with replacement duplicates subjects and may also bias ENDevs downward; this should be discussed. “Means and 95% confidence intervals were compared between the autism and control subsamples.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 8 · results · sentence p8.s20]
- Features were retained only if the control model explained >20% of variance. This choice may shape which deviation patterns can appear in either group, and its influence on the ENDevs comparison is not examined, for instance through sensitivity to the cutoff. “Only features for which the model could explain an average > 20% of variance over folds were kept” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 8 · results · sentence p8.s16]

**Strengths**

- The heterogeneity index rests on Rényi heterogeneity with a γ = α·β decomposition. This gives interpretable units (effective numbers) and links the measure to established diversity theory. “the effective number of deviation patterns Pb qðZ; cÞ, divided by the effective number of c-deviant features per subject, Pa qðZ; cÞ” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 4 · body · sentence p4.s14]
- Heterogeneity accumulation curves are used to check whether sample size suffices, and the authors openly report that they do not plateau. “To evaluate the degree to which our sample size is sufficient to capture ENDevs in control and autism groups, we plotted heterogeneity accumulation curves.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 8 · results · sentence p8.s24]
- The MNIST experiment is a clean sanity check: the hypothesis is stated in advance, and every normative class serves as its own reference. Code and data are provided for all three experiments. “We hypothesized that the ENDevs (β−heterogeneity; Eq 10) will be greatest when i = j” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 8 · results · sentence p8.s9]

Written by claude-opus-5-5; every point quotes the passage it rests on, and each quote was found again in the paper. It does not change any status above.

## Main claims

1. Heterogeneity in the normative modeling setting can be measured as the effective number of deviation patterns, i.e. the effective number of coherent patterns by which a sample of data differ from a distribution of normative variation.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 1 · abstract · sentence p1.s10]
2. Lower effective number of deviation patterns is associated with the presence of systematic differences from a (non-degenerate) normative distribution.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 1 · abstract · sentence p1.s11]
3. The association between lower effective number of deviation patterns and systematic differences from the normative distribution is consistent across a Gaussian process model applied to synthetic and real-world neuroimaging data.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 1 · abstract · sentence p1.s12]
4. The association between lower effective number of deviation patterns and systematic differences from the normative distribution is consistent across a variational autoencoder applied to a handwritten image database.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 1 · abstract · sentence p1.s12]
5. The Rényi heterogeneity measure satisfies the replication principle, so that a 50% increase in Rényi heterogeneity corresponds to a 50% increase of variation in the system.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 3 · body · sentence p3.s26], [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 3 · body · sentence p3.s27]
6. Unlike variance and entropies, Rényi heterogeneity scales linearly with the system's number of distinct configurations.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 3 · body · sentence p3.s26]
7. In the synthetic experiment, a clinical cohort will have a lower ENDevs than a sample of individuals drawn from the distribution of normative variation.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 5 · results · sentence p5.s26]
8. There are no existing approaches for quantifying the absolute amount of heterogeneity using normative modeling.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 2 · body · sentence p2.s41]
9. The cVAE was implemented with an 8-dimensional latent space.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 6 · results · sentence p6.s14]
10. Standardized deviance for the image data was computed with the squared Fisher-Hotelling-Rao distance in place of the squared Euclidean distance, because the cVAE output is a matrix of Bernoulli parameters on pixel values.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 8 · results · sentence p8.s2]
11. The effective number of deviation patterns (ENDevs) is expected to be greatest when the clinical digit class matches the normative digit class.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 8 · results · sentence p8.s9]
12. In the MNIST experiment, the peak ENDevs occur when the clinical and normative cohorts are of the same digit class, across multiple extreme value thresholds.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 10 · results · sentence p10.s8]
13. In the synthetic experiment, the affected group's ENDevs is lower than that of the unaffected subsample.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 10 · results · sentence p10.s5]
14. Sparsity of the c-deviant feature distributions increases inversely proportional to c.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 9 · results · sentence p9.s7]
15. The effective number of c-deviant features per subject increases with c.  
   Stated at [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 9 · results · sentence p9.s7], [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 9 · results · sentence p9.s9]

## Evidence check

### Claim 1 — VERIFIED

Basis: text only

The paper defines ENDevs as a Rényi heterogeneity measure of the effective number of distinct deviation patterns relative to a normative distribution, which matches the claim's definition; the passages present it as a method proposal with synthetic experiments. The cited passages state the result.
- related passage (not independent): “the effective number of deviation patterns (ENDevs), which estimates the number of distinct ways in which a cohort deviates from the normative distribution.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 2 · introduction · sentence p2.s10]
- related passage (not independent): “the effective number of deviation patterns (ENDevs) is essentially a measure of the effective number of distinct subjects in the sample with respect to the representation generated by the normative model.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 3 · body · sentence p3.s60]
- context: “We show that lower effective number of deviation patterns is associated with the presence of systematic differences from a (non-degenerate) normative distribution.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 1 · abstract · sentence p1.s11]
- supports: “This paper has identified a method of measuring heterogeneity in clinical cohorts under the normative modeling paradigm.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 11 · discussion · sentence p11.s4]
- issue: Validation is limited to synthetic data and one ABIDE table; the claim that it measures heterogeneity generally rests on the proposed formalism rather than broad empirical testing.
- issue: Claim's 'coherent patterns' wording is a paraphrase of the paper's framing; the paper's discussion notes that formal conditions for clinical cohorts remain future work (p12.s20).

### Claim 2 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “Our first experiment used synthetic data to provide a simple illustration of how a “clinical” or “target” cohort will have a lower ENDevs than a sample of individuals drawn from the distribution of normative variation.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 5 · results · sentence p5.s26]
- contradicts: “Future work must formally identify the conditions under which clinical cohorts will have smaller effective numbers of deviation patterns than cohorts drawn from the normative distribution.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 12 · discussion · sentence p12.s20]
- context: “if the normative distribution is degenerate, then the clinical cohorts will almost certainly have a larger number of deviation patterns.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 12 · discussion · sentence p12.s21]
- related passage (not independent): “This finding is shown to be consistent across (A) application of a Gaussian process model to synthetic and real-world neuroimaging data,” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 1 · abstract · sentence p1.s12]
- issue: The association is shown only in a few illustrative datasets; there is no general or formal result.
- issue: The paper defers formal identification of conditions to future work.
- issue: The non-degenerate qualifier is addressed only indirectly, through the degenerate counterexample.
- issue: No statistical test of the association appears in the passages.

### Claim 3 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “a “clinical” or “target” cohort will have a lower ENDevs than a sample of individuals drawn from the distribution of normative variation.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 5 · results · sentence p5.s26]
- context: “As with our experiments on synthetic and MNIST data (Figs 3 and 4, respectively), differences in ENDevs between groups were attenuated as the extreme value threshold c was increased.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 10 · results · sentence p10.s15]
- context: “A Gaussian process normative model was fit to these data (implemented in GPyTorch v.1.1 [28])” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 5 · results · sentence p5.s18]
- figure check (does not show it): The figure plots only the synthetic cohort; no real-world neuroimaging results are shown, so consistency across datasets cannot be judged. [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 9 · Figure 3C (read from the image)]
- issue: Consistency across datasets is inferred only from p10.s15, which concerns attenuation with the threshold c rather than the association itself.
- issue: The claim says 'systematic differences from the normative distribution', but the passages only show a lower ENDevs for the synthetic clinical cohort.

### Claim 4 — CANNOT BE ASSESSED

Basis: text only

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

The passages describe the cVAE/MNIST setup, but none report ENDevs results for it or show that lower ENDevs is associated with systematic deviation from the normative distribution. The authors also say the conditions for this association remain future work. No passage matching this claim was found by the tool in the paper or its data.
- context: “Normative variation in this cohort was modeled using a convolutional variational autoencoder (cVAE) [30, 31].” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 6 · results · sentence p6.s9]
- context: “Future work must formally identify the conditions under which clinical cohorts will have smaller effective numbers of deviation patterns than cohorts drawn from the normative distribution.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 12 · discussion · sentence p12.s20]
- issue: No ENDevs results from the cVAE/MNIST experiment appear in the passages.
- issue: The MNIST passages are descriptive (setup, example deviation patterns) and do not test the association.
- issue: The discussion says the conditions for smaller ENDevs in clinical cohorts are not yet identified, which undercuts a claim of established consistency.

### Claim 5 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: The supplement has no separate data files for the synthetic-data and MNIST experiments. S1-S4 Fig (TIF figures) and the reviewer response attachment a. The supplied data do not hold what it needs: The claim is a theoretical property of the Rényi heterogeneity measure (replication principle, which holds by construction for the Rényi/Hill-number family of diversity measures), not a quantity computed from the provided tables. The tables contain autism neur….

- reports (the claim's own sentence): “A critical property of Re´nyi heterogeneity is satisfaction of the replication principle [15], which guarantees that Eqs 2 and 3 scale linearly with the system’s number of distinct configurations [22, 24].” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 3 · body · sentence p3.s26]
- reports (the claim's own sentence): “In other words, unlike variance and entropies, a 50% increase in Re´nyi heterogeneity corresponds to a 50% increase of variation in the system (illustrated graphically in S2 Fig, but for a proof of the replication principle see Nunes et al. [22]).” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 3 · body · sentence p3.s27]
- related passage (not independent): “the Re´nyi heterogeneity increases by 50% when the domain size increases by 50%.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 13 · appendix · sentence p13.s8]
- context: “on a unidimensional uniform distribution with domain size u” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 13 · appendix · sentence p13.s7]
- issue: The general proof is only cited to Nunes et al. [22], not given in the paper.
- issue: The in-paper illustration (S2 Fig) covers only a unidimensional uniform distribution with growing domain size.
- issue: '50% increase of variation' is interpretive; it is defined as effective number of configurations, not demonstrated independently.
- issue: Absolute wording (e.g. 'proves', 'always') that a single study rarely supports.

### Claim 6 — CANNOT BE ASSESSED

Basis: text only

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

The paper's own illustration (S2 Fig, a uniform-distribution demonstration) shows linear scaling of Rényi heterogeneity versus variance and entropy, but the formal proof of the replication principle that guarantees linear scaling is explicitly deferred to the cited work Nunes et al. [22], so the general claim rests on external citation. The claim rests on cited prior work that is not in this collection.
- reports (the claim's own sentence): “A critical property of Re´nyi heterogeneity is satisfaction of the replication principle [15], which guarantees that Eqs 2 and 3 scale linearly with the system’s number of distinct configurations [22, 24].” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 3 · body · sentence p3.s26]
- related passage (not independent): “unlike variance and entropies, a 50% increase in Re´nyi heterogeneity corresponds to a 50% increase of variation in the system” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 3 · body · sentence p3.s27]
- context: “for a proof of the replication principle see Nunes et al. [22]).” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 3 · body · sentence p3.s27]
- related passage (not independent): “the Re´nyi heterogeneity increases by 50% when the domain size increases by 50%.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 13 · appendix · sentence p13.s8]
- issue: The general proof of linear scaling is cited externally to Nunes et al. [22] rather than shown in the paper.
- issue: The S2 Fig demonstration is a single illustrative case (uniform distribution), not a general result.
- issue: The claim's phrasing that Rényi heterogeneity scales linearly 'unlike variance and entropies' is a broad generalization supported mainly by citation.
- issue: Absolute wording (e.g. 'proves', 'always') that a single study rarely supports.

### Claim 7 — VERIFIED

Basis: text only

The discussion states that in the fully synthetic experiment, out-of-range (clinical) samples showed smaller ENDevs than within-normative samples, which matches the claim's direction. However, the passages give no numerical ENDevs values or statistical tests for the synthetic experiment itself, so the support is qualitative. The cited passages state the result.
- reports (the claim's own sentence): “Our first experiment used synthetic data to provide a simple illustration of how a “clinical” or “target” cohort will have a lower ENDevs than a sample of individuals drawn from the distribution of normative variation.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 5 · results · sentence p5.s26]
- supports: “In the fully synthetic and MNIST experiments, samples drawn from outside the normative range showed smaller ENDevs than samples drawn from within the normative distribution.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 12 · discussion · sentence p12.s9]
- related passage (not independent): “In all applications within our study, the ENDevs was lower for groups hypothesized to lie outside of some normative range.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 12 · discussion · sentence p12.s8]
- issue: No synthetic-experiment ENDevs values or confidence intervals are given in the passages; the directional result rests on the discussion's summary.
- issue: The claim's only direct textual match (p5.s26) is the paper's own framing sentence, so the evidence for the result is the discussion statement p12.s9.

### Claim 8 — CANNOT BE ASSESSED

Basis: text only

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

The claim is a universal negative about the literature. The passages only offer a hedged 'to our knowledge' statement and a general citation about heterogeneity measures, with no review of normative-modeling work. The claim's own sentence is not evidence. No passage matching this claim was found by the tool in the paper or its data.
- reports (the claim's own sentence): “However, there are no existing approaches for quantifying the absolute amount of heterogeneity using normative modeling.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 2 · body · sentence p2.s41]
- context: “To our knowledge, this is the first such explicitly defined heterogeneity measurement approach for the normative modeling framework.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 2 · introduction · sentence p2.s11]
- context: “The RRH theory was developed after previous work showed that there were no existing heterogeneity measures capable of application to the types of data used in modern psychiatric research [11, 34].” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 12 · discussion · sentence p12.s3]
- issue: Absolute negative claim with no literature survey or citation in the passages
- issue: The paper itself hedges with 'to our knowledge'
- issue: The cited [11, 34] concern heterogeneity measures in general, not normative modeling specifically

### Claim 9 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It describes what the method does; only running the method on the data would check it, and no output of it in the paper or the folder shows this.

- reports (the claim's own sentence): “Our cVAE was implemented in PyTorch (v. 1.5 for Python v. 3.7) with an 8-dimensional latent space.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 6 · results · sentence p6.s14]

### Claim 10 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- reports (the claim's own sentence): “Standardized deviance was computed using Eq 1, although we substituted the variance (squared Euclidean distance) with the squared Fisher-Hotelling-Rao distance (which is the Riemannian metric length distance between multinomial distributions) [32, 33], since the output of the cVAE is a 28 × 28 matrix of Bernoulli parameters on pixel values.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 8 · results · sentence p8.s2]
- issue: The first reviewer's concerns (no comparison with Euclidean, rationale given only by citation) apply to claims about benefit, which this claim does not make.

### Claim 11 — VERIFIED

Basis: figure read from the image

**Figure 4 shows it: In every normative-class panel (0–9), the dashed vertical line marking the maximum sits at the clinical class that matches the normative class, which is consistent with the stated expectation..**

The results state that Fig 4 shows peak ENDevs when the clinical and normative digit classes match, across four thresholds, which is the claimed direction. The support comes from a single MNIST experiment with cVAE normative models, and the passages do not show the peak-at-match pattern for every digit pair. The paper states this; the tool found nothing independent to check it against.
- reports (the claim's own sentence): “We hypothesized that the ENDevs (β−heterogeneity; Eq 10) will be greatest when i = j; that is, when the “clinical” cohort is sampled from the normative distribution.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 8 · results · sentence p8.s9]
- related passage (not independent): “Across multiple extreme value thresholds (c 2 {0.01, 0.02, 0.05, 0.1}), Fig 4 confirms our hypothesis that the peak ENDevs occur when the clinical and normative cohorts are of the same digit class.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 10 · results · sentence p10.s8]
- context: “Dashed vertical lines highlight maximal values of Pb 1.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 10 · results · sentence p10.s3]
- figure check (shows it): In every normative-class panel (0–9), the dashed vertical line marking the maximum sits at the clinical class that matches the normative class, which is consistent with the stated expectation. [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 10 · Figure 4 (read from the image)]
- issue: Evidence is from one synthetic-image experiment (MNIST with cVAE), not a general result.
- issue: The claim's own sentence (p8.s9) is a hypothesis statement and was not used as evidence.

### Claim 12 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- reports (the claim's own sentence): “Across multiple extreme value thresholds (c 2 {0.01, 0.02, 0.05, 0.1}), Fig 4 confirms our hypothesis that the peak ENDevs occur when the clinical and normative cohorts are of the same digit class.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 10 · results · sentence p10.s8]
- context: “Dashed vertical lines highlight maximal values of Pb 1.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 10 · results · sentence p10.s3]
- context: “We hypothesized that the ENDevs (β−heterogeneity; Eq 10) will be greatest when i = j;” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 8 · results · sentence p8.s9]
- figure check (shows it): In all ten panels, every threshold curve (c=0.01, 0.02, 0.05, 0.1) peaks at the matching clinical class (e.g., about 40 at class 0 in the Class 0 panel and about 30 at class 9 in the Class 9 panel). [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 10 · Figure 4 (read from the image)]
- issue: The peak positions in Fig 4 are not visible in the passages, so the result rests on the paper's own statement.
- issue: The thresholds in the claim {0.01, 0.02, 0.05, 0.1} differ from the set listed in p8.s19 {0.01, 0.02, 0.03, 0.05, 0.07}. That passage may describe the autism analysis rather than MNIST, so this is not a clear contradiction.
- issue: No per-threshold statistics are given, so it is unclear whether the peak is at i=j for every digit and every threshold.

### Claim 13 — VERIFIED

Basis: figure read from the image

**Figure 3C shows it: The affected (red) γ-heterogeneity curve sits well below the unaffected (blue) curve, roughly 7-26 versus 18-29..**

The results text reports that Fig 3E shows the affected group's ENDevs is lower than the unaffected subsample's. The experiment's stated purpose and the discussion's summary say the same, and the caption confirms Fig 3E plots both groups. The claim is general and does not name a threshold. The paper states this; the tool found nothing independent to check it against.
- reports (the claim's own sentence): “across subjects. Indeed, Fig 3E confirms that the affected group’s ENDevs (Pb q; Eq 10) is lower than that of the unaffected subsample.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 10 · results · sentence p10.s5]
- related passage (not independent): “a “clinical” or “target” cohort will have a lower ENDevs than a sample of individuals drawn from the distribution of normative variation.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 5 · results · sentence p5.s26]
- context: “Panels C-E: The γ (Eq 7), α (Eq 9), and β heterogeneity (Eq 10), respectively, in the unaffected (blue), affected (red), and pooled (green) cohorts.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 9 · results · Figure 3 · sentence p9.s11]
- figure check (shows it): The affected (red) γ-heterogeneity curve sits well below the unaffected (blue) curve, roughly 7-26 versus 18-29. [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 9 · Figure 3C (read from the image)]
- issue: The synthetic-experiment passages give no numeric values or CIs; the support is the paper's description of Fig 3E.

### Claim 14 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- reports (the claim's own sentence): “Sparsity of the c-deviant feature distributions increases inversely proportional to c. Fig 3B shows that the distribution over c-deviant features in the pooled cohort (Eq 8) becomes more “peaked” with lower values of c. Together, Fig 3A and 3B suggest—and Fig 3C and 3D confirms—that the effective number of c-deviant features per subject (Pa” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 9 · results · sentence p9.s7]
- context: “Pooled distribution over c-deviant features (cðZ; cÞ; Eq 8), shown column-wise, across values of c (on x-axis).” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 9 · results · Figure 3 · sentence p9.s11]
- figure check (shows it): Heatmaps go from dense at c=1 to very sparse at c=0.01 for both groups. [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 9 · Figure 3A (read from the image)]
- issue: 'Inversely proportional' is a specific quantitative relationship; the passages describe only a qualitative trend, and no fit or test of a 1/c dependence is shown.
- issue: The sentence about Fig 3C and 3D confirming the trend is truncated, so the confirmatory evidence cannot be checked.
- issue: The c values examined are a sparse grid (0.01, 0.1, 0.3, 1), which cannot establish a proportionality.

### Claim 15 — VERIFIED

Basis: figure read from the image

**Figure 3D shows it: α-heterogeneity rises from about 3 to about 24 as threshold c increases..**

The results text states that Fig 3A-D show, and Fig 3C-D confirm, that the effective number of c-deviant features per subject increases with c. This is the paper's own reported result. It is backed by the mechanism of peakedness decreasing as c grows. The numerical data sit in figures that are not visible here. The paper states this; the tool found nothing independent to check it against.
- reports (the claim's own sentence): “Sparsity of the c-deviant feature distributions increases inversely proportional to c. Fig 3B shows that the distribution over c-deviant features in the pooled cohort (Eq 8) becomes more “peaked” with lower values of c. Together, Fig 3A and 3B suggest—and Fig 3C and 3D confirms—that the effective number of c-deviant features per subject (Pa” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 9 · results · sentence p9.s7]
- reports (the claim's own sentence): “q; Eq 7) should increase with c.” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 9 · results · sentence p9.s9]
- context: “Panel B: Pooled distribution over c-deviant features (cðZ; cÞ; Eq 8), shown column-wise, across values of c” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 9 · results · Figure 3 · sentence p9.s11]
- figure check (shows it): α-heterogeneity rises from about 3 to about 24 as threshold c increases. [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 9 · Figure 3D (read from the image)]
- issue: No numeric values for the trend are given in the passages; the support rests on the authors' statement about the figures.
- issue: The wording 'should increase' mixes expectation with confirmation.
- issue: The claim does not specify which cohort (unaffected, affected or pooled) the trend applies to.

## Data and code check

**Files read:** code/S1_File_synthetic_data_experiment.ipynb, code/S2_File_MNIST_experiment.ipynb, code/S3_File_autism_neuroimaging_experiment.ipynb, data/S1_Table_covariate_distribution.csv, data/S2_Table_features_included.xlsx, data/S4_File_demographic_clinical_variables.csv, data/S5_File_neuroimaging_variables.csv

**Verified**

- nothing could be recomputed from the material provided

**Analyses redone from the data**

- claim 5: not redone — the tool could not compute this claim's figure from the data files

**Failed**

- none

**Could not be run**

- code/S1_File_synthetic_data_experiment.ipynb: notebook: the outputs stored in it were read (1 cell output(s) with numbers, each number citable to its cell and line); not re-executed
- code/S2_File_MNIST_experiment.ipynb: notebook: the outputs stored in it were read (2 cell output(s) with numbers, each number citable to its cell and line); not re-executed
- code/S3_File_autism_neuroimaging_experiment.ipynb: notebook: the outputs stored in it were read (4 cell output(s) with numbers, each number citable to its cell and line); not re-executed

## Code against the methods

**Where the code differs from what the paper says**

- **c in {1, 0.3, 0.05, 0.01} → c in [1, 0.3, 0.1, 0.01].** Synthetic experiment uses a threshold grid in the figure of 1, 0.3, 0.1, 0.01, whereas the paper lists 1, 0.3, 0.05, 0.01 Paper: “for various extreme value thresholds c 2 {1, 0.3, 0.05, 0.01}, stratified by group” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 9 · results · sentence p9.s6] · code: `for i, pct in enumerate([1, 0.3, 0.1, 0.01]):` [04_Nunes_2020_Heterogeneity_Normative_Models · code/S1_File_synthetic_data_experiment.ipynb · line 707]

**Where the code does what the paper says**

- MNIST 10-fold cross-validation for the normative cohort Paper: “fitting a cVAE to that digit's images under 10-fold cross-validation” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 7 · results · sentence p7.s3] · code: `cv = KFold(n_splits=10)` [04_Nunes_2020_Heterogeneity_Normative_Models · code/S2_File_MNIST_experiment.ipynb · line 436]
- 8-dimensional latent space Paper: “with an 8-dimensional latent space” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 6 · results · sentence p6.s14] · code: `latent_dims = 8` [04_Nunes_2020_Heterogeneity_Normative_Models · code/S2_File_MNIST_experiment.ipynb · line 68]
- Synthetic: 50 subjects per group and 30 features Paper: “NUnaffected = 50 subjects from the normative distribution” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 5 · results · sentence p5.s19] · code: `npergroup = 50; nfeatures = 30` [04_Nunes_2020_Heterogeneity_Normative_Models · code/S1_File_synthetic_data_experiment.ipynb · line 67]
- Uniform weights on subjects in the alpha heterogeneity Paper: “we set wi = 1/N for all individual observations or subjects” [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 4 · body · sentence p4.s34] · code: `w = np.repeat(1/P.shape[0], P.shape[0])` [04_Nunes_2020_Heterogeneity_Normative_Models · code/S1_File_synthetic_data_experiment.ipynb · line 624]

Read by claude-sonnet-5-5 from 3 code file(s); every point quotes the paper sentence and the code line it rests on, both found again in their files. A difference is a question for the authors, not a verdict on a claim.

## Reporting gaps

**Documented problems**

- Claim 5: Absolute wording (e.g. 'proves', 'always') that a single study rarely supports. [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 3 · body · sentence p3.s26]
- Claim 6: Absolute wording (e.g. 'proves', 'always') that a single study rarely supports. [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 3 · body · sentence p3.s26]

**Missing information**

- Claim 4 cannot be checked against the material provided: The association between lower effective number of deviation patterns and systematic differences from the normative distribution is consistent across a variational autoencoder applied to a handwritten image database. [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 1 · abstract · sentence p1.s12]
- Claim 6 cannot be checked against the material provided: Unlike variance and entropies, Rényi heterogeneity scales linearly with the system's number of distinct configurations. [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 3 · body · sentence p3.s26]
- Claim 8 cannot be checked against the material provided: There are no existing approaches for quantifying the absolute amount of heterogeneity using normative modeling. [04_Nunes_2020_Heterogeneity_Normative_Models · paper.pdf · p. 2 · body · sentence p2.s41]
- Not in the supplied folder (its README): Not available: The supplement has no separate data files for the synthetic-data and MNIST experiments. S1-S4 Fig (TIF figures) and the reviewer response attachment are not included. [04_Nunes_2020_Heterogeneity_Normative_Models · README.md, line 11]
- Code code/S1_File_synthetic_data_experiment.ipynb not run: notebook: the outputs stored in it were read (1 cell output(s) with numbers, each number citable to its cell and line); not re-executed [04_Nunes_2020_Heterogeneity_Normative_Models · code/S1_File_synthetic_data_experiment.ipynb]
- Code code/S2_File_MNIST_experiment.ipynb not run: notebook: the outputs stored in it were read (2 cell output(s) with numbers, each number citable to its cell and line); not re-executed [04_Nunes_2020_Heterogeneity_Normative_Models · code/S2_File_MNIST_experiment.ipynb]
- Code code/S3_File_autism_neuroimaging_experiment.ipynb not run: notebook: the outputs stored in it were read (4 cell output(s) with numbers, each number citable to its cell and line); not re-executed [04_Nunes_2020_Heterogeneity_Normative_Models · code/S3_File_autism_neuroimaging_experiment.ipynb]

## Questions for the authors

1. For claim 2 and 3, can you provide a quantitative test (e.g., a statistical test or confidence intervals) of the association between lower ENDevs and systematic deviation from the normative distribution, for both the synthetic and the real neuroimaging data?
2. For claim 4, can you report the ENDevs results from the cVAE/MNIST experiment directly testing whether lower ENDevs tracks systematic differences from the normative distribution?
3. For claim 5 and 6, can you include a self-contained proof or derivation of the replication principle and linear scaling of Rényi heterogeneity in the paper, rather than relying on Nunes et al. [22], and clarify what '50% increase of variation' means operationally?
4. For claim 8, can you provide a literature survey supporting the claim that no existing approaches quantify absolute heterogeneity in normative modeling, and temper the wording accordingly?
5. For claim 12, can you confirm which threshold set (0.01, 0.02, 0.05, 0.1 versus 0.01, 0.02, 0.03, 0.05, 0.07) was used for the MNIST experiment and show the peak ENDevs locations in Fig 4 numerically?
6. For claim 14, can you fit or test the proposed inverse-proportional dependence of sparsity on c over a denser grid of c values, and complete the truncated sentence describing the Fig 3C and 3D confirmation?
7. For claims 7, 13 and 15, can you report the numeric ENDevs values with confidence intervals for the synthetic experiment and specify which cohort (unaffected, affected or pooled) the c-trend in claim 15 applies to?

## Recommendation

**Major revision** (confidence: low). Headline claim 2 is stated, but the tool found no independent passage or data cell that checks it: Lower effective number of deviation patterns is associated with the presence of systematic differences from… 5 of 15 main claims VERIFIED, 0 CONTRADICTED, 10 CANNOT BE ASSESSED; 2 documented problem(s). Most claims (10 of 15) could not be checked by the tool: a limit of the check, not a fault found in the paper. The expert assessment finds that the conclusions follow only in part from the evidence (3 major concerns).

---

Citations re-opened in the source files: **85 of 85 confirmed**.
