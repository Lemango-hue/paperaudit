# Review dossier — 07_Schwartz_2022_Gender_Mentoring_Life_Sciences

**Impact of gender on the formation and outcome of formal mentoring relationships in the life sciences**

Verdicts by: anthropic:claude-haiku-5-5

> **Recommendation: Major revision** (confidence low)
> **5** VERIFIED · **0** CONTRADICTED · **10** CANNOT BE ASSESSED
> **83 of 83 citations** re-opened in the source files and confirmed
>
> **What matters most**
> 1. Claim 8: Causal wording ('contribute to') rests on observational regression; the paper defers causal tests to future work [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s16]
> 2. Continuation is defined as having trainees listed in AFT. The analysis is restricted to relationships whose records were manually edited by users, leaving 26% of eligible relationships. Which labs get curated is likely related to mentor prominence, lab size and community engagement, and plausibly to mentor gender. Trainee count is itself the number of AFT-listed trainees. Documentation density could therefore produce both the status–continuation slope and part of the mentor-gender gap. No analysis shows that curation probability is independent of mentor status or gender. [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 5 · results · sentence p5.s16]
> 3. The 'explanation' of the mentor-gender effect by status is an observational covariate adjustment, not a mediation test. Several status metrics can be consequences rather than causes of trainee success: h-index accrues partly from papers with trainees, and trainee count and funding grow with productive trainees. Status may also proxy unmeasured mentor or lab quality. Attenuation of the gender coefficient therefore does not show that unequal resources cause lower continuation. Wording such as 'in turn affect' and 'contribute to women's attrition' should be framed as association. [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 9 · discussion · sentence p9.s11]

| # | Claim | Status | Basis | Page |
|---|---|---|---|---|
| 1 | Student and mentor gender are both associated with differences in rates of… | VERIFIED | text only | 1 |
| 2 | Trainees of women mentors are less likely to take on positions as academic… | CANNOT BE ASSESSED | text only | 1 |
| 3 | The effect of mentor gender on trainee continuation to academic mentorship is… | CANNOT BE ASSESSED | text only | 1 |
| 4 | The effect of mentor gender can be explained at least partially by gender… | CANNOT BE ASSESSED | text only | 1 |
| 5 | Because trainees and mentors tend to be of the same gender, the association… | CANNOT BE ASSESSED | related verified claims | 1 |
| 6 | On average, gender homophily in graduate training is unrelated to mentor status. | CANNOT BE ASSESSED | text only | 1 |
| 7 | Mentors who are NAS members, HHMI grantees, or Nobel laureates train men… | VERIFIED | figure read from the image | 1 |
| 8 | Gender inequities in mentors' access to resources and prestige contribute to… | CANNOT BE ASSESSED | text only | 1 |
| 9 | In all fields and all years, gender homophily in mentoring relationships was… | VERIFIED | data cell | 3 |
| 10 | Gender homophily occurs among all general research areas examined. | VERIFIED | figure read from the image | 3 |
| 11 | Homophily varied considerably across research areas, strongest in humanities… | VERIFIED | figure read from the image | 4 |
| 12 | The degree of homophily within a research area was uncorrelated with its… | CANNOT BE ASSESSED | text only | 4 |
| 13 | In 6 of the 7 broad research areas, there was a significant linear decrease in… | CANNOT BE ASSESSED | text only | 4 |
| 14 | Among narrow research areas with more than 1,000 students, 10/29 showed a… | CANNOT BE ASSESSED | data cell | 4 |
| 15 | The fraction of women beginning careers as mentors increased from 1970 to 2015. | CANNOT BE ASSESSED | text only | 4 |

## Summary

The paper analyzes formal PhD and postdoctoral mentoring relationships in the life sciences from 2000 to 2020 to examine why women leave academic research. It reports that both student and mentor gender are associated with differences in trainees' continuation to positions allowing academic mentorship. Trainees of women mentors are less likely to become academic mentors, but this effect is substantially reduced after controlling for mentor status measures, suggesting gender disparities in mentors' social and financial resources partly explain it. Because trainees and mentors often share gender, this disproportionately affects women trainees. Gender homophily is generally unrelated to mentor status, except among mentors with outstanding distinctions (NAS membership, HHMI grants, or Nobel Prizes), who train men students at higher rates than their most successful colleagues. The authors conclude that gender inequities in access to resources and prestige contribute to women's attrition from independent research positions.

**Key findings of this review**

- Claim 8: Causal wording ('contribute to') rests on observational regression; the paper defers causal tests to future work [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s16]
- Headline claim 2 is stated, but the tool found no independent passage or data cell that checks it: Trainees of women mentors are less likely to take on positions as academic mentors than trainees of men… [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s10]
- Headline claim 3 is stated, but the tool found no independent passage or data cell that checks it: The effect of mentor gender on trainee continuation to academic mentorship is substantially reduced after… [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s10]
- Headline claim 4 is stated, but the tool found no independent passage or data cell that checks it: The effect of mentor gender can be explained at least partially by gender disparities in social and… [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s11]
- Headline claim 6 is stated, but the tool found no independent passage or data cell that checks it: On average, gender homophily in graduate training is unrelated to mentor status. [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s13]

## Expert assessment

Using the crowdsourced Academic Family Tree with gender inferred from first names, the paper shows that same-gender mentoring (homophily) is positive across all fields and years and mostly declining over time. In a life-science subset, trainees of men mentors continue to academic mentorship more often, and this mentor-gender association shrinks when mentor status metrics are added. The descriptive homophily results are well supported by a large, externally validated dataset and a sensible composition-normalized measure. The continuation and status analyses are weaker. They rest on a heavily filtered, crowd-edited subsample, use status metrics that can be partly caused by trainees' own success, ignore clustering of trainees within mentors, and are then described in causal terms ('explained', 'contribute to') that the observational design cannot carry.

**Do the conclusions follow from the evidence?** Only in part. Homophily and the raw gender gaps in continuation are supported. The claim that mentor-gender effects are explained by unequal resources, and that these inequities cause women's attrition, goes beyond an observational covariate-adjustment analysis with possible reverse causation and selection in the outcome. “the effect of mentor gender can be explained at least partially by gender disparities in social and financial resources available to mentors” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s11]

**Major concerns**

- Continuation is defined as having trainees listed in AFT. The analysis is restricted to relationships whose records were manually edited by users, leaving 26% of eligible relationships. Which labs get curated is likely related to mentor prominence, lab size and community engagement, and plausibly to mentor gender. Trainee count is itself the number of AFT-listed trainees. Documentation density could therefore produce both the status–continuation slope and part of the mentor-gender gap. No analysis shows that curation probability is independent of mentor status or gender. “we further limited the analysis to the subset of training relationships with stop dates before 2010 and whose records had been manually edited by AFT users” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 5 · results · sentence p5.s16]
- The 'explanation' of the mentor-gender effect by status is an observational covariate adjustment, not a mediation test. Several status metrics can be consequences rather than causes of trainee success: h-index accrues partly from papers with trainees, and trainee count and funding grow with productive trainees. Status may also proxy unmeasured mentor or lab quality. Attenuation of the gender coefficient therefore does not show that unequal resources cause lower continuation. Wording such as 'in turn affect' and 'contribute to women's attrition' should be framed as association. “are distributed unevenly by gender and in turn affect trainees’ retention in academia as formal mentors” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 9 · discussion · sentence p9.s11]
- The logistic models treat 26,420 trainees as independent even though they are nested within 11,112 mentors. With no clustered errors or mentor random effects, confidence intervals and p values are likely too small. The headline 'up to 49%' reduction is tested with a t test between marginal effects from shuffled and unshuffled fits on the same data, which are not independent samples; the inferential basis of these p values is unclear. A standard comparison of nested models with mentor-clustered inference would be more appropriate. “controlling for mentor status reduces the apparent effect of mentor gender on trainee retention as academic mentors by up to 49%” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 7 · results · sentence p7.s11]
- The finding that elite awardees (NAS/HHMI/Nobel) train more men comes from t tests against top-decile mentors and a regression with only award, mentor gender and status rank. Mentor seniority, subfield and institution are not included. Awardees are likely older and concentrated in particular subfields and institutions, all of which could shift the proportion of men trainees. The 'special case' interpretation is therefore not yet separated from these confounders. “based on award receipt, mentor gender, and success rank showed an effect for award” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 9 · results · sentence p9.s3]

**Minor concerns**

- 'Uncorrelated with gender composition' rests on only 7 broad areas (S4 Fig). The 29 narrow areas show r = 0.36 to 0.37 with p = 0.05 to 0.06. That is a borderline positive association, not evidence of no relationship, and the abstract-level framing should reflect this. “The degree of homophily within a research area was uncorrelated with its gender composition” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s4]
- The temporal-trend tests run per broad field and per narrow field (29 areas), plus the many status comparisons, total 19 reported P values with no correction for multiple testing. Counts such as '6 of 7' and '10/29' significant should be reported with a correction or stated as unadjusted. “In 6 of the 7 broad research areas, there was a significant linear decrease in homophily between 2000 and 2020” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s7]
- Award status is assigned by fuzzy string matching at a 95% similarity threshold. Common or similar names could produce false positives or misses, directly affecting the award group. The match accuracy should be validated, as was done for gender. “then linked to researcher first names using fuzzy string matching.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 17 · methods · sentence p17.s20]
- Excluding individuals without genderize probabilities or with ambiguous names likely removes some name origins (for example, East Asian names) disproportionately. This could bias composition and continuation estimates if international trainees differ in continuation; the representativeness of excluded individuals is not examined. “Gender probabilities were available for 93.7% of individuals in AFT.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 3 · results · sentence p3.s11]

**Strengths**

- Gender inference is validated against independent photo ratings, and the gender thresholds are balanced for error with a sensitivity analysis (S2 Table). The dataset's gender composition also closely matches NSF survey data (r = 0.97). “We found a high rate of agreement between classification based on first names via genderize.io and scorers’ reports based on photos” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 15 · methods · sentence p15.s2]
- The very large multidisciplinary sample spans 2000–2020, and data and code are publicly deposited, allowing replication of the homophily results across 73 narrow fields. “The resulting dataset included 109,784 mentors, 23,721 postdocs, and 365,446 students from a wide range of research areas” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 3 · results · sentence p3.s14]

Written by claude-opus-5-5; every point quotes the passage it rests on, and each quote was found again in the paper. It does not change any status above.

## Main claims

1. Student and mentor gender are both associated with differences in rates of student continuation to positions that allow formal academic mentorship.  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s9]
2. Trainees of women mentors are less likely to take on positions as academic mentors than trainees of men mentors.  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s10]
3. The effect of mentor gender on trainee continuation to academic mentorship is substantially reduced after controlling for several measurements of mentor status.  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s10]
4. The effect of mentor gender can be explained at least partially by gender disparities in social and financial resources available to mentors.  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s11]
5. Because trainees and mentors tend to be of the same gender, the association between mentor gender and academic continuation disproportionately impacts women trainees.  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s12]
6. On average, gender homophily in graduate training is unrelated to mentor status.  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s13]
7. Mentors who are NAS members, HHMI grantees, or Nobel laureates train men graduate students at higher rates than their most successful colleagues.  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s14], [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s15]
8. Gender inequities in mentors' access to resources and prestige contribute to women's attrition from independent research positions.  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s16]
9. In all fields and all years, gender homophily in mentoring relationships was positive (median homophily across all fields and years = 20.5%).  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 3 · results · sentence p3.s23]
10. Gender homophily occurs among all general research areas examined.  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 3 · results · sentence p3.s22]
11. Homophily varied considerably across research areas, strongest in humanities and social sciences and least in physical sciences and engineering.  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s3]
12. The degree of homophily within a research area was uncorrelated with its gender composition.  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s4]
13. In 6 of the 7 broad research areas, there was a significant linear decrease in homophily between 2000 and 2020.  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s7]
14. Among narrow research areas with more than 1,000 students, 10/29 showed a significant decrease in homophily and 19/29 showed no significant temporal trend.  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s8]
15. The fraction of women beginning careers as mentors increased from 1970 to 2015.  
   Stated at [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s12]

## Evidence check

### Claim 1 — VERIFIED

Basis: text only

Multiple results and discussion passages state that both trainee gender and mentor gender are associated with differing continuation rates to academic mentorship positions, matching the claim's direction and scope. The cited passages state the result.
- related passage (not independent): “trainees of men mentors have higher continuation rates than trainees of women mentors.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 9 · discussion · sentence p9.s9]
- related passage (not independent): “Being a man or the trainee of a man was also associated with greater continuation rates.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 7 · results · sentence p7.s6]
- supports: “we find that both student and mentor gender are associated with different rates of trainee advancement to an academic mentorship role” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 2 · introduction · sentence p2.s24]
- related passage (not independent): “women graduate students and postdocs have lower continuation rates than men,” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 9 · discussion · sentence p9.s8]
- issue: Association language is correlational; passages are consistent with the claim's wording, which does not imply causation.

### Claim 2 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “trainees of men mentors have higher continuation rates than trainees of women mentors.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 9 · discussion · sentence p9.s9]
- issue: The supporting statement is explicitly limited to the life sciences; the claim makes no field restriction.
- issue: The claim is stated without the paper's qualification that the effect is substantially reduced after controlling for mentor status metrics.
- issue: The evidence is a discussion summary; the underlying regression coefficients for the unadjusted effect are not quoted in the passages.

### Claim 3 — CANNOT BE ASSESSED

Basis: text only

**Verified in part: the evidence backs only part of the claim; the rest could not be checked.**

**Why it cannot be assessed:** Not shown: The first reviewer's concerns are minor. The claim says 'several measurements' rather than all, and the paper itself reports a range of reductions with 'up to 49%'.

The results directly state that including status measures substantially reduced the mentor-gender effect, by up to 49% (p<0.002), across all status metrics. This matches the claim's wording. The evidence backs the finding but not the strength of its wording.
- related passage (not independent): “Including a measure of mentor status in the model substantially reduced the effect of mentor gender.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 7 · results · sentence p7.s8]
- related passage (not independent): “controlling for mentor status reduces the apparent effect of mentor gender on trainee retention as academic mentors by up to 49%” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 7 · results · sentence p7.s11]
- related passage (not independent): “For all measures of mentor status, the magnitude of the mentor-gender effect was reduced relative to a model in which mentor status was randomized.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 7 · results · sentence p7.s9]
- issue: The first reviewer's concerns are minor. The claim says 'several measurements' rather than all, and the paper itself reports a range of reductions with 'up to 49%'.
- issue: The paper limits the analysis to life sciences, but the claim does not assert generality beyond that.
- issue: The shuffled-status comparison is a valid control for the 'with versus without status' contrast.
- issue: Causal wording, but the methods describe an observational/correlational design.

### Claim 4 — CANNOT BE ASSESSED

Basis: text only

**Verified in part: the evidence backs only part of the claim; the rest could not be checked.**

**Why it cannot be assessed:** Not shown: The reduction is statistical and correlational; causality is not tested, but the claim's wording is hedged. It is the authors' interpretation: no result, table or data of the paper tests it directly.

Controlling for status metrics (funding, labor, prestige) substantially reduced the mentor-gender effect, which establishes partial explanation. The claim's hedge 'at least partially' matches this and does not assert a causal result. The evidence backs the finding but not the strength of its wording.
- related passage (not independent): “Including a measure of mentor status in the model substantially reduced the effect of mentor gender.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 7 · results · sentence p7.s8]
- related passage (not independent): “controlling for mentor status reduces the apparent effect of mentor gender on trainee retention as academic mentors by up to 49%” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 7 · results · sentence p7.s11]
- related passage (not independent): “an apparent effect of mentor gender can be explained by differences in the resources and prestige associated with men versus women mentor groups.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 12 · discussion · sentence p12.s18]
- context: “status (defined here as access to funding, labor, and prestige markers such as citations)” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 5 · results · sentence p5.s8]
- issue: The reduction is statistical and correlational; causality is not tested, but the claim's wording is hedged.
- issue: Trainee count was the one metric without a significant reduction, so the explanation does not hold equally for every metric.
- issue: Causal wording, but the methods describe an observational/correlational design.

### Claim 5 — CANNOT BE ASSESSED

Basis: related verified claims

**No passage matching this claim was found by the tool; supported by claim 1 (VERIFIED), which share its key terms.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- supported by claim 1 (VERIFIED): “Student and mentor gender are both associated with differences in rates of student continuation to positions that allow formal academic mentorship.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s9]
- related passage (not independent): “graduate-level mentoring relationships are formed at higher rates between trainees and mentors of the same gender.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 9 · discussion · sentence p9.s5]
- related passage (not independent): “trainees of men mentors have higher continuation rates than trainees of women mentors.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 9 · discussion · sentence p9.s9]
- issue: The 'disproportionately impacts' conclusion is an inferred causal-style interpretation of correlational regression results.
- issue: The passages do not test whether homophily and mentor-gender effects combine in the way the claim assumes.

### Claim 6 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “did not show a relationship with mentor status for any individual status metric or the aggregate status metric” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 7 · results · sentence p7.s25]
- context: “homophily is unrelated to markers of mentor status, with the exception of receipt of a prestigious award.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 12 · discussion · sentence p12.s10]
- issue: The award exception is not mentioned in the claim sentence itself, but it is addressed in the following abstract sentence and is hedged by 'On average'.
- issue: The analysis covers life sciences only, though the claim does not say so.

### Claim 7 — VERIFIED

Basis: figure read from the image

**Figure 5A shows it: In every status column the 'Award' points sit above the rank-10 points: men mentors are about 57–60% men students versus about 50%, and women mentors about 45–46% versus about 30–35%..**

The results state that prizewinning mentors trained a greater percentage of men than the highest-status mentors, which matches the claim. 'Their most successful colleagues' is a reasonable paraphrase of the highest-status mentors. The paper states this; the tool found nothing independent to check it against.
- related passage (not independent): “mentors that received a prestigious award tended to train more men students than high-status mentors that were not prizewinners (Fig 5A).” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 7 · results · sentence p7.s26]
- related passage (not independent): “The percentage of men trained by mentors that received prestigious awards was greater than mentors at the highest status” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 7 · results · sentence p7.s27]
- figure check (shows it): In every status column the 'Award' points sit above the rank-10 points: men mentors are about 57–60% men students versus about 50%, and women mentors about 45–46% versus about 30–35%. [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 9 · Figure 5A (read from the image)]
- issue: No effect size or significance test appears in the passages, but the direction is stated directly.
- issue: The claim does not say that the comparison is between prizewinners and high-status non-prizewinners, though this is a minor wording point.

### Claim 8 — CANNOT BE ASSESSED

Basis: text only

**Verified in part: the evidence backs only part of the claim; the rest could not be checked.**

**Why it cannot be assessed:** Not shown: Causal wording ('contribute to') rests on observational regression; the paper defers causal tests to future work. It is the authors' interpretation: no result, table or data of the paper tests it directly.

The statistical mediation of the mentor-gender association by mentor status supports a model of contribution. However, the data are observational and the paper itself says causality remains to be tested. The outcome measured is continuation as a formal academic mentor.
- related passage (not independent): “These findings support a model in which mentors’ access to funding and labor, as well as prestige markers such as citations, are distributed unevenly by gender and in turn affect trainees’ retention in academia as formal mentors.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 9 · discussion · sentence p9.s11]
- related passage (not independent): “these disparities in mentor status may contribute to ongoing challenges around the retention of women trainees in academic research.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 9 · discussion · sentence p9.s12]
- context: “they may be used to drive experiments that test causal relationships.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 12 · discussion · sentence p12.s19]
- related passage (not independent): “we find a substantial portion of this latter association is accounted for by the observation that men mentors in life sciences also have higher average rank in traditional measures of status.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 9 · discussion · sentence p9.s10]
- issue: Causal wording ('contribute to') rests on observational regression; the paper defers causal tests to future work
- issue: Outcome measured is continuation to academic mentorship, not 'independent research positions' generally
- issue: Mentor status explains only a substantial portion, not all, of the association
- issue: Mentor-status analysis was done in life sciences only, while the claim is general

### Claim 9 — VERIFIED

Basis: data cell

The claim's sentence reports the data directly, and p3.s22 corroborates that homophily appears in all areas examined. The 20.3% figure is a different quantity (73 narrow fields), so it does not conflict with the 20.5% figure. The paper states this and the data reproduce its numbers.
- reports (the claim's own sentence): “In all fields and all years, homophily was positive, indicating a tendency for mentors and students of the same gender to associate (median homophily across all fields and years = 20.5%).” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 3 · results · sentence p3.s23]
- related passage (not independent): “Gender homophily occurs among all general research areas we examined (Fig 1A and 1B).” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 3 · results · sentence p3.s22]
- context: “median homophily across 73 fields with any women mentors = 20.3%).” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 3 · results · sentence p3.s24]
- data: 20.5% [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · fetched/zenodo_4722020/make_figures.ipynb [cell 37 output], row 1 (Overall median homophily), column 'value 1']
- figure check (does not show it): Homophily points in all seven field panels sit above the dashed 0% line, but the figure gives no 20.5% median; panel C's median line is near 0–20% and cannot be read to that precision. [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · Figure 1B (read from the image)]
- issue: The per-field, per-year values are not in the passages, so 'all fields and all years' rests on the paper's own statement and Fig 1.
- issue: The first reviewer's concerns about 20.3% vs 20.5% and the lack of uncertainty estimates do not undermine the claim, because the claim is about the sign and the median of homophily.

### Claim 10 — VERIFIED

Basis: figure read from the image

**Figure 1A shows it: In all seven broad fields, women mentors' trainees have a higher share of women than men mentors' trainees, and every homophily series in panel B lies above 0%..**

The paper states that homophily was positive in all fields and all years, which matches the claim for the general (broad) research areas it examined. The claim is limited to the general areas examined, so the narrower-area caveat does not apply. The paper states this; the tool found nothing independent to check it against.
- reports (the claim's own sentence): “Gender homophily occurs among all general research areas we examined (Fig 1A and 1B).” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 3 · results · sentence p3.s22]
- related passage (not independent): “In all fields and all years, homophily was positive, indicating a tendency for mentors and students of the same gender to associate” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 3 · results · sentence p3.s23]
- context: “The degree of homophily varied considerably across research areas, with the strongest homophily in humanities and social sciences and the least in physical sciences and engineering” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s3]
- figure check (shows it): In all seven broad fields, women mentors' trainees have a higher share of women than men mentors' trainees, and every homophily series in panel B lies above 0%. [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · Figure 1A (read from the image)]
- issue: The first reviewer's concern about the 73 narrow fields with any women mentors does not bear on the claim, which refers to general research areas.
- issue: Per-area values are not given as text, but p3.s23 states the result explicitly.

### Claim 11 — VERIFIED

Basis: figure read from the image

**Figure 1B shows it: Humanities and social sciences sit highest (about 20–30%), while physical sciences and engineering sit lowest (about 10%)..**

The results sentence explicitly reports the variation across research areas and the direction of the strongest and weakest areas, and the passage is labeled as reporting the data. No passage contradicts it, but the underlying S4A figure and per-area values are not included, so the field-level ranking cannot be checked numerically. The paper states this; the tool found nothing independent to check it against.
- reports (the claim's own sentence): “The degree of homophily varied considerably across research areas, with the strongest homophily in humanities and social sciences and the least in physical sciences and engineering (S4A Fig).” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s3]
- context: “This trend is also apparent at the level of narrower fields (Figs 1C and S4 and S1 Table, median homophily across 73 fields with any women mentors = 20.3%).” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 3 · results · sentence p3.s24]
- figure check (shows it): Humanities and social sciences sit highest (about 20–30%), while physical sciences and engineering sit lowest (about 10%). [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · Figure 1B (read from the image)]
- issue: The ranking (strongest in humanities/social sciences, least in physical sciences/engineering) rests on S4A Fig, whose values are not in the passages.
- issue: No statistical test of between-area differences is reported in the passages; 'varied considerably' is a qualitative description.

### Claim 12 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- reports (the claim's own sentence): “The degree of homophily within a research area was uncorrelated with its gender composition (S4B and S4C Fig).” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s4]
- contradicts: “showed a trend toward correlation between homophily and the fraction of women mentors or students” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s5]
- context: “there is only a weak correlation between homophily and research area” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 12 · discussion · sentence p12.s5]
- issue: Narrow areas (n=29) show r≈0.36–0.37, p=0.05–0.06, a trend toward correlation.

### Claim 13 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: This folder is intentionally PDF-only. The paper states that all of its data are on Zenodo (https://doi.org/10.5281/zenodo.4722020). The supplementary; Data availability statement of the paper: "All data used in this study are available from the Zenodo repository (DOI: 10.5281/zenodo.4722020).". None of the 29 supplied table(s) holds its figures, and no passage of the paper other than its own sentence gives them.

- reports (the claim's own sentence): “In 6 of the 7 broad research areas, there was a significant linear decrease in homophily between 2000 and 2020 (Fig 1B, p<0.05, t test on linear regression with time as independent variable and homophily as dependent variable).” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s7]
- related passage (not independent): “Lines show a linear regression of homophily as a function of graduation year. P values indicate significance of temporal trend.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · Figure 1 · sentence p4.s1]
- figure check (shows it): Six fields show declining regression lines with p ≤ 0.0032; Engineering is not significant (p = 0.4042). [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · Figure 1B (read from the image)]
- issue: The only direct report is the claim's own sentence in the results (p4.s7); the per-area p-values are shown in Fig 1B, which is not reproduced in the text, so the individual significance levels could not be independently checked.
- issue: The narrow-area result (10/29 significant decreases, p4.s8) is a different level of analysis and does not bear on the broad-area claim.

### Claim 14 — CANNOT BE ASSESSED

Basis: data cell · text check: the passages state the claim

**Verified in part: the data back 10, 19; 1000, 29 are stated only in the claim's own sentence.**

**Why it cannot be assessed:** Not shown: Claim says 'more than 1,000 students' while the paper says 'at least 1,000'; minor wording difference. What it rests on is not among the supplied files: This folder is intentionally PDF-only. The paper states that all of its data are on Zenodo (https://doi.org/10.5281/zenodo.4722020). The supplementary; Data availability statement of the paper: "All data used in this study are available from the Zenodo repository (DOI: 10.5281/zenodo.4722020).".

The paper's results sentence reports exactly the claimed counts (10/29 significant decrease, 19/29 no significant trend) for narrow research areas with at least 1,000 students, and the methods confirm the n=29 subset. The claim's wording ('more than 1,000' vs 'at least 1,000') is a minor discrepancy in threshold wording only. The paper states this and the data reproduce its numbers.
- reports (the claim's own sentence): “At the level of narrow research areas with more than 1,000 students, 10/29 showed a significant decrease and 19/29 showed no significant temporal trends (S6 Fig and S1 Table).” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s8]
- context: “only fields with at least 1,000 students (29/73 fields with any women mentors) were included.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 15 · methods · sentence p15.s25]
- data: 10 [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · fetched/zenodo_4722020/make_figures.ipynb [cell 45 output], row 2 (significant decrease), column 'value 1']
- data: 19 [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · fetched/zenodo_4722020/make_figures.ipynb [cell 45 output], row 4 (no significant change), column 'value 1']
- issue: Claim says 'more than 1,000 students' while the paper says 'at least 1,000'; minor wording difference.

### Claim 15 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- reports (the claim's own sentence): “The fraction of women beginning careers as mentors increased over time from 1970 to 2015 (S7A Fig).” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s12]
- context: “Heatmaps show (A) fraction women mentors, (B) fraction women students, and (C) homophily, grouped by year that mentor began independent career” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 18 · appendix · sentence p18.s37]
- issue: The analysis covers only mentors with at least 2 trainees, but the claim does not say it covers all mentors.
- issue: Passage p4.s10 gives n = 37,962 mentors and p18.s37 gives n = 37,692 mentors, which looks like a typo and does not affect the claim.

## Data and code check

**Files read:** fetched/zenodo_4722020/first_names.csv, fetched/zenodo_4722020/gender_photo_validation_data.csv, fetched/zenodo_4722020/make_figures.ipynb

**Fetched (cited by the paper, not in its folder)**

- zenodo 4722020 (https://zenodo.org/records/4722020): 5 file(s) fetched into `fetched/` [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · introduction · sentence p1.s29]
- data available only on request from the authors: nothing public to fetch [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 20 · appendix · sentence p20.s3]

**Verified**

- claim 9: 20.5% found in the data [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · fetched/zenodo_4722020/make_figures.ipynb [cell 37 output], row 1 (Overall median homophily), column 'value 1']
- claim 14: 10 found in the data [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · fetched/zenodo_4722020/make_figures.ipynb [cell 45 output], row 2 (significant decrease), column 'value 1']
- claim 14: 19 found in the data [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · fetched/zenodo_4722020/make_figures.ipynb [cell 45 output], row 4 (no significant change), column 'value 1']

**Failed**

- none

**Could not be run**

- fetched/ (2 code files): code fetched from the repository the paper cites: read, not run

## Code against the methods

**Where the code differs from what the paper says**

- none found

**Where the code does what the paper says**

- Gender threshold of 0.75 for men, with a balanced threshold derived for women by equalizing cumulative error Paper: “Following this procedure with a fixed threshold of p0.75 for including putative men” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 14 · methods · sentence p14.s20] · code: `gender_thresh_m = 0.75` [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · fetched/zenodo_4722020/make_figures.ipynb · line 575]
- Training relationships limited to end dates 2000-2020, with business excluded from homophily analyses Paper: “We examined training relationships with end dates between 2000 and 2020, excluding data from training areas focused on business and clinical medicine” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 3 · results · sentence p3.s13] · code: `homophily_excluded_fields = ['none', 'business']` [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · fetched/zenodo_4722020/make_figures.ipynb · line 62]
- Continuation analysis restricted to stop dates before 2010 and to edited (non-ProQuest) records Paper: “we further limited the analysis to the subset of training relationships with stop dates before 2010 and whose records had been manually edited by AFT users” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 5 · results · sentence p5.s16] · code: `(cng_tc.stop <= max_cont_year)` [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · fetched/zenodo_4722020/make_figures.ipynb · line 101]
- Mentor subset with at least 2 trainees and career start between 1970 and 2015 Paper: “We examined the subset of mentors with at least 2 trainees and independent career start dates after 1970” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s10] · code: `mentor_age_keep =  (cng_tc.mentor_tcount0 > 1) & ~(cng_tc.broad_field.isin(homophily_excluded_fields)) &\` [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · fetched/zenodo_4722020/make_figures.ipynb · line 118]
- Linear regression of homophily on year per broad field Paper: “t test on linear regression with time as independent variable and homophily as dependent variable” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s7] · code: `fits = x.groupby('broad_field').apply(lambda df: ols('homophily ~ stop',df).fit())` [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · fetched/zenodo_4722020/make_figures.ipynb · line 967]
- Simulation with 1,000 mentors and trainees Paper: “S3 Fig shows results from simulations including 1,000 mentors and 1,000 trainees.” [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 15 · methods · sentence p15.s22] · code: `h = homophily_simulation(1,1000,[ft,ft],[fm,fm],[bias,bias],[bias,bias],h_fun)` [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · fetched/zenodo_4722020/make_figures.ipynb · line 907]

Read by claude-sonnet-5-5 from 2 code file(s); every point quotes the paper sentence and the code line it rests on, both found again in their files. A difference is a question for the authors, not a verdict on a claim.

## Reporting gaps

**Documented problems**

- Claim 3: Causal wording, but the methods describe an observational/correlational design. [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s10]
- Claim 4: Causal wording, but the methods describe an observational/correlational design. [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s11]
- Claim 8: Causal wording ('contribute to') rests on observational regression; the paper defers causal tests to future work [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 1 · abstract · sentence p1.s16]

**Methods concerns** (questions for the authors; they do not change any verdict)

- 19 P values are reported and the paper names no correction for multiple testing. [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s5] [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · paper.pdf · p. 4 · results · sentence p4.s7]

**Missing information**

- Not in the supplied folder (its README): This folder is intentionally PDF-only. The paper states that all of its data are on Zenodo (https://doi.org/10.5281/zenodo.4722020). The supplementary figures and tables of the PLOS record are not included. [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · README.md, line 9]
- Not in the supplied folder (its README): Data availability statement of the paper: "All data used in this study are available from the Zenodo repository (DOI: 10.5281/zenodo.4722020)." [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · README.md, line 10]
- Code fetched/zenodo_4722020/make_figures.ipynb not run: fetched from the repository the paper cites: read, not run; its stored outputs were read (27 cell output(s) with numbers) [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · fetched/zenodo_4722020/make_figures.ipynb]
- Code fetched/zenodo_4722020/nsf_fields.py not run: fetched from the repository the paper cites: read, not run [07_Schwartz_2022_Gender_Mentoring_Life_Sciences · fetched/zenodo_4722020/nsf_fields.py]

## Questions for the authors

1. For Claims 3, 4 and 8, can the authors state explicitly whether any causal identification strategy was used, and if not, reword the 'explained by' and 'contribute to' language to reflect the observational regression design?
2. For Claim 3, what are the exact percentage reductions in the mentor-gender coefficient for each mentor-status metric, and how does the 'up to 49%' figure compare with the reduction for the trainee-count metric?
3. For Claim 4, why was trainee count the only metric without a significant reduction, and does this weaken the conclusion that social and financial resources explain the gender effect?
4. For Claim 2, can the authors report the unadjusted regression coefficient for mentor gender on trainee continuation to academic mentorship in a table, rather than only in the discussion?
5. For Claim 12, given the narrow-area correlations of r≈0.36–0.37 (p=0.05–0.06), can the authors report a formal test and confidence interval and justify the 'uncorrelated' conclusion?
6. For Claim 11, can the authors provide a statistical test of between-area differences in homophily, since the ranking currently rests only on the S4A figure?
7. For Claim 15, please correct the mentor count discrepancy (37,962 vs 37,692) and confirm whether the analysis is restricted to mentors with at least two trainees.

## Recommendation

**Major revision** (confidence: low). Claim 8: Causal wording ('contribute to') rests on observational regression; the paper defers causal tests to future work 5 of 15 main claims VERIFIED, 0 CONTRADICTED, 10 CANNOT BE ASSESSED (4 of them verified in part); 3 documented problem(s). The expert assessment finds that the conclusions follow only in part from the evidence (4 major concerns).

---

Citations re-opened in the source files: **83 of 83 confirmed**.
