# Review dossier — 03_Kotze_2021_Rabies_Elimination_Model

**Modelling the factors affecting the probability for local rabies elimination by strategic control**

Verdicts by: anthropic:claude-haiku-5-5

> **Recommendation: Major revision** (confidence low)
> **5** VERIFIED · **0** CONTRADICTED · **10** CANNOT BE ASSESSED
> **90 of 90 citations** re-opened in the source files and confirmed
>
> **What matters most**
> 1. Initial incidence is a per-capita rate, so the absolute number of rabid dogs introduced grows with population size: one introduction per month for small populations versus 2 to 14 for 5,400 dogs. Transmission is frequency-dependent, so per-dog contact does not change with size. The 'small population' effect may therefore largely reflect fewer seeded cases rather than population size itself, and the Discussion's own explanation via fewer infected dogs points the same way. Population size and absolute seed number need to be varied independently, e.g. a fixed number of introductions across sizes. [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 5 · methods · sentence p5.s16]
> 2. The model simulates a single, closed, non-spatial population; no metapopulation, corridors or between-subpopulation connectivity are represented. The recommendations to fragment metapopulations with vaccinated immune corridors, target high-betweenness nodes and withdraw resources from small subpopulations are therefore not tested by the study. They should be framed as hypotheses. [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 15 · discussion · sentence p15.s10]
> 3. Each simulation runs for only one year. The proposed mechanism by which reduced fecundity helps, slower erosion of herd immunity through turnover, mostly acts over longer horizons. The weak fecundity effect, and the conclusion that sterilization funds should not be diverted from vaccination, may therefore be an artefact of the time window rather than a property of the intervention. [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 17 · discussion · sentence p17.s26]

| # | Claim | Status | Basis | Page |
|---|---|---|---|---|
| 1 | Dog rabies has been recognized from ancient times and remains widespread… | CANNOT BE ASSESSED | text only | 1 |
| 2 | It is often quoted that reducing population turnover (typically through… | CANNOT BE ASSESSED | text only | 1 |
| 3 | Smaller dog populations, lower infectivity and lower incidence (such as when… | VERIFIED | text only | 1 |
| 4 | Lower fecundity and lower in-migration had weak effects on the probability for… | VERIFIED | text only | 1 |
| 5 | Most guidelines for rabies control call for at least 70% vaccination coverage… | CANNOT BE ASSESSED | text only | 1 |
| 6 | Lower infectivity rates are present in areas with more restricted dog… | CANNOT BE ASSESSED | related verified claims | 1 |
| 7 | Control measures cannot ensure epidemic elimination but push stochastic… | CANNOT BE ASSESSED | related verified claims | 18 |
| 8 | Strategic allocation of resources that considers the host ecology and the… | CANNOT BE ASSESSED | text only | 18 |
| 9 | Dog ecologies differ substantially between rabies endemic areas, so one… | CANNOT BE ASSESSED | text only | 18 |
| 10 | Vaccination remains the most effective way to control rabies. | CANNOT BE ASSESSED | text only | 18 |
| 11 | Uniform coverage of areas with vaccination coverage of at least 70% remains… | CANNOT BE ASSESSED | text only | 18 |
| 12 | The most important factors advancing local rabies elimination are smaller… | VERIFIED | text only | 18 |
| 13 | Population sizes of 600 or less could reliably affect elimination (>90%) when… | VERIFIED | text only | 11 |
| 14 | Elimination at small population sizes was less dependent on the values of the… | VERIFIED | figure read from the image | 11 |
| 15 | P(elim.) decreased exponentially as the population size increased. | CANNOT BE ASSESSED | text only | 10 |

## Summary

The paper examines factors influencing the probability of local dog-mediated rabies elimination, including immunity, fecundity, dog population size, infectivity (bite rates), in-migration of immune-naïve dogs, and initial incidence. An individual-based stochastic transmission model generated a dataset across combinations of these factors, analysed with logistic regression using elimination as the outcome. Smaller dog populations, lower infectivity, and lower incidence (such as epidemics starting from single introductions) strongly increased elimination probability across wide vaccination levels, while lower fecundity and in-migration had weak effects. The authors argue these findings can inform strategic allocation of resources in rabies control programs, noting that 70% vaccination coverage is a common guideline but is often unachievable under resource constraints.

**Key findings of this review**

- Headline claim 1 is stated, but the tool found no independent passage or data cell that checks it: Dog rabies has been recognized from ancient times and remains widespread across the developing world with an… [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s7]
- Headline claim 2 rests only on cited prior work, not on this paper's evidence: It is often quoted that reducing population turnover (typically through sterilizations) raises the… [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s11]
- Headline claim 5 rests only on cited prior work, not on this paper's evidence: Most guidelines for rabies control call for at least 70% vaccination coverage of dogs. [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s28]
- Headline claim 8 is stated, but the tool found no independent passage or data cell that checks it: Strategic allocation of resources that considers the host ecology and the local disease epidemiology can be… [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 18 · conclusion · sentence p18.s8]
- Headline claim 9 is stated, but the tool found no independent passage or data cell that checks it: Dog ecologies differ substantially between rabies endemic areas, so one strategy cannot fit all situations. [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 18 · conclusion · sentence p18.s9]

## Expert assessment

The paper runs a full-factorial sweep of seven parameters through an existing individual-based stochastic rabies model over a one-year horizon and summarises elimination probability with a fractional logistic meta-model. It concludes that small populations, low infectivity and low initial incidence favour elimination, while fecundity and in-migration matter little. The simulation work is extensive and transparent, but several headline findings are partly built into the design: seeding scales with population size, the one-year horizon limits fecundity effects, and the ranges for some factors are narrow. The policy recommendations on corridors, fragmentation and sterilization go beyond what a non-spatial, single-population, one-year model can show.

**Do the conclusions follow from the evidence?** Only in part. Within the model, the strong effects of immunity, infectivity and incidence are supported. The population-size effect is confounded with the absolute number of seeded cases. The guidance on immune corridors and on deprioritising sterilization goes beyond what the simulations tested. “The most important factors advancing local eliminations are smaller populations, lower contact rates (infectivity) and lower incidence.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 18 · conclusion · sentence p18.s13]

**Major concerns**

- Initial incidence is a per-capita rate, so the absolute number of rabid dogs introduced grows with population size: one introduction per month for small populations versus 2 to 14 for 5,400 dogs. Transmission is frequency-dependent, so per-dog contact does not change with size. The 'small population' effect may therefore largely reflect fewer seeded cases rather than population size itself, and the Discussion's own explanation via fewer infected dogs points the same way. Population size and absolute seed number need to be varied independently, e.g. a fixed number of introductions across sizes. “all smaller populations had only one introduction for two months” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 5 · methods · sentence p5.s16]
- The model simulates a single, closed, non-spatial population; no metapopulation, corridors or between-subpopulation connectivity are represented. The recommendations to fragment metapopulations with vaccinated immune corridors, target high-betweenness nodes and withdraw resources from small subpopulations are therefore not tested by the study. They should be framed as hypotheses. “They could attempt to fragment large metapopulations into progressively smaller sub-populations by vaccinating corridors to prevent virus passage between the subpopulations.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 15 · discussion · sentence p15.s10]
- Each simulation runs for only one year. The proposed mechanism by which reduced fecundity helps, slower erosion of herd immunity through turnover, mostly acts over longer horizons. The weak fecundity effect, and the conclusion that sterilization funds should not be diverted from vaccination, may therefore be an artefact of the time window rather than a property of the intervention. “Each simulation was only run for one year.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 17 · discussion · sentence p17.s26]
- The cost comparison in Table 3 contrasts two interventions of very different scale over a one-year window: sterilizing 939 bitches versus vaccinating 11,340 dogs up to 100% immunity. A cost per percentage point of P(elim.) from single scenario points does not support a general claim that vaccination is the most cost-effective intervention. “More so since vaccination is the most cost-effective intervention (Table 3).” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 17 · discussion · sentence p17.s8]

**Minor concerns**

- Iterations in which the dog population went extinct were discarded. These were concentrated at zero immunity (9.4%), small populations and high infectivity, so excluding them conditions the estimates in exactly those cells. A sensitivity analysis treating them differently would help. “reaching 2.15% when the population size was set at the minimum value, 3.1% when the infectivity was set at a maximum and 9.4% when there was no herd immunity” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 5 · methods · sentence p5.s25]
- The 'weak' effects of exposure survival and in-migration hold only within deliberately narrow ranges (at most 0.001 and 10% per annum, with non-infective, immune-naive in-migrants). Statements about their importance should be explicitly conditioned on these ranges. “The effect of in-migration and exposure survival was mostly insubstantial at the observed ranges” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 13 · results · sentence p13.s6]
- With only five replicates per covariate pattern, the per-cell observed proportions are coarse. The 70-term regression meta-model adds a smoothing layer whose fit to individual cells, such as the 0.84 to 0.04 drop, is not quantified beyond the plots. “Due to the model’s stochastic nature, we ran five iterations for each combination.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 3 · methods · sentence p3.s7]
- All non-varied parameters are fixed at values from one South African setting. The claim that this is unlikely to change the direction of effects is asserted rather than tested, e.g. by varying turnover or the bite-distribution parameters. “it is our view that it is unlikely to change the direction of observed effects” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 18 · discussion · sentence p18.s3]

**Strengths**

- Regression predictions are plotted alongside observed simulation proportions, and boxplots show how dependent each effect is on the other variables. This makes the robustness of each factor visible. “a second series of plots were created that show the frequency distribution of the elimination probability by means of boxplots (Figs 7–12)” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 6 · methods · sentence p6.s20]
- The authors candidly acknowledge that their recommendations depend on subpopulations being at least partly isolated. “The less isolated the sub-populations are the less likely our findings are to hold true.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 17 · discussion · sentence p17.s22]

Written by claude-opus-5-5; every point quotes the passage it rests on, and each quote was found again in the paper. It does not change any status above.

## Main claims

1. Dog rabies has been recognized from ancient times and remains widespread across the developing world with an estimated 59,000 people dying annually from the disease.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s7]
2. It is often quoted that reducing population turnover (typically through sterilizations) raises the probability for local elimination by maintaining herd immunity for longer.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s11]
3. Smaller dog populations, lower infectivity and lower incidence (such as when epidemics start with single introductions) strongly increased the probability for elimination at wide ranges of vaccination levels.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s16]
4. Lower fecundity and lower in-migration had weak effects on the probability for elimination.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s17]
5. Most guidelines for rabies control call for at least 70% vaccination coverage of dogs.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s28]
6. Lower infectivity rates are present in areas with more restricted dog movements and have higher probabilities for elimination at lower vaccination rates.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s31]
7. Control measures cannot ensure epidemic elimination but push stochastic processes in a direction that increases the likelihood of elimination.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 18 · conclusion · sentence p18.s7]
8. Strategic allocation of resources that considers the host ecology and the local disease epidemiology can be optimised if better estimates are available to predict local elimination probabilities.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 18 · conclusion · sentence p18.s8]
9. Dog ecologies differ substantially between rabies endemic areas, so one strategy cannot fit all situations.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 18 · conclusion · sentence p18.s9]
10. Vaccination remains the most effective way to control rabies.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 18 · conclusion · sentence p18.s10]
11. Uniform coverage of areas with vaccination coverage of at least 70% remains the surest route to rabies elimination success.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 18 · conclusion · sentence p18.s11]
12. The most important factors advancing local rabies elimination are smaller populations, lower contact rates (infectivity) and lower incidence.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 18 · conclusion · sentence p18.s13]
13. Population sizes of 600 or less could reliably affect elimination (>90%) when other independent variables were held at their default values.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 11 · results · sentence p11.s4]
14. Elimination at small population sizes was less dependent on the values of the other independent variables.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 11 · results · sentence p11.s5]
15. P(elim.) decreased exponentially as the population size increased.  
   Stated at [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 10 · results · sentence p10.s7]

## Evidence check

### Claim 1 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: The R scripts read `paramCombos.csv`, `simulationData.csv` and `binData.csv`, which are not part of the supplementary files; the paper's data availabi; Reviewer response-letter attachments of the PLOS record are not included. The supplied data do not hold what it needs: The provided tables are from a rabies elimination modelling study (simulation parameters, regression outputs, and figure scripts). None of them contain epidemiological data on human rabies deaths, so the 59,000 figure cannot be reproduced from the tables. The authors' code could not reproduce it here: S2_Script_transmission_model.R the R session ran out of time in it (run in one R session after S3_Script_rearrange_data_for_regression.R, S5_Script_figures.R); its output is kept in ran/code_S2_Script_transmission_model.R.Rout and read as evidence.

- related passage (not independent): “Rabies has persisted since ancient times, being the oldest known infectious disease to man [3].” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 2 · introduction · sentence p2.s10]
- context: “most of the globe is still in the endemic state.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 2 · introduction · sentence p2.s11]
- issue: The 59,000 annual deaths figure does not appear in any passage.
- issue: The claim cites no source for the 59,000 figure.
- issue: Numbers not found in the cited evidence: 59000

### Claim 2 — CANNOT BE ASSESSED

Basis: text only

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

The claim is presented as received wisdom. The paper backs it only by citing prior work [22], and the passages show no direct result of its own on turnover and elimination probability. The claim rests on cited prior work that is not in this collection.
- related passage (not independent): “Reduced fecundity equates to reduced population turnover rates, meaning that herd immunity through vaccination is sustained for longer [22].” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 4 · methods · sentence p4.s23]
- context: “Although frequently applied as an adjunct to vaccination campaigns, its efficacy has been questioned [1,20,22].” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 4 · methods · sentence p4.s24]
- issue: Support is via citation [22], not the paper's own data
- issue: No direct result linking fecundity reduction to P(elim.) in the passages
- issue: The paper notes sterilization efficacy has been questioned

### Claim 3 — VERIFIED

Basis: text only

The results show that population size, infectivity and incidence each strongly affect P(elim.) over the 0–40% immunity range. Their effects vanish at higher immunity. That range is wide, and the claim's wording matches it. The cited passages state the result.
- supports: “Low levels of immunity could result in high probabilities of elimination under ecological conditions of small populations, low infectivity and low initial incidence” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 13 · results · sentence p13.s19]
- related passage (not independent): “the probability for elimination, P(elim.) decreased exponentially as the population size increased” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 10 · results · sentence p10.s7]
- supports: “At low immunity levels (0–40%) the effect of infectivity was maximised,” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 11 · results · sentence p11.s8]
- supports: “At low immunity levels (0–40%) P(elim.) decreased substantially as annual incidence increased” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 13 · results · sentence p13.s9]
- issue: The first reviewer's concern is not decisive. The effects are limited to immunity below about 40%, but that is the 'wide range' the claim refers to.
- issue: The p10.s5 caveat concerns regression p-values and does not weaken the descriptive simulation results.

### Claim 4 — VERIFIED

Basis: text only

The results and discussion describe the fecundity effect as weak or small and the in-migration effect as minimal or insubstantial, which matches the claim. The cited passages state the result.
- related passage (not independent): “A weak linear decrease in P(elim.) could be observed as fecundity increased (Fig 3).” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 12 · results · sentence p12.s8]
- supports: “In this study, in-migration had a minimal impact on the elimination probability.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 16 · discussion · sentence p16.s20]
- related passage (not independent): “The effect of in-migration and exposure survival was mostly insubstantial at the observed ranges” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 13 · results · sentence p13.s6]
- related passage (not independent): “The small effect of fecundity was overshadowed by the stronger effect of other independent variables” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 12 · results · sentence p12.s9]
- figure check (does not show it): The figure only plots fecundity: the predicted blue lines stay nearly flat across fecundity factors 0.5–1.5, around ~0.1 at no immunity and ~1.0 at ≥50% immune; no panel shows in-migration, so the joint claim cannot be checked. [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 7 · Figure 3 (read from the image)]
- issue: The first reviewer's concerns (range-specific effects, the discussion's caution on fecundity, no effect-size statistics) do not contradict the claim. The claim says 'weak', not 'none', and the paper itself qualifies the effects by the observed ranges.
- issue: The phrase 'lower in-migration' is slightly loose, since in-migration was tested over 0 to 0.1, but this does not change the finding.

### Claim 5 — CANNOT BE ASSESSED

Basis: text only

**Why it cannot be assessed:** What it rests on is not among the supplied files: The R scripts read `paramCombos.csv`, `simulationData.csv` and `binData.csv`, which are not part of the supplementary files; the paper's data availabi; Reviewer response-letter attachments of the PLOS record are not included. The supplied data do not hold what it needs: The claim summarizes external published rabies control guidelines, which are not in the provided tables. The tables contain simulation inputs and outputs (population, fecundity, infectivity, elimination probabilities, regression output) and no record of guidel…. The authors' code could not reproduce it here: S2_Script_transmission_model.R the R session ran out of time in it (run in one R session after S3_Script_rearrange_data_for_regression.R, S5_Script_figures.R); its output is kept in ran/code_S2_Script_transmission_model.R.Rout and read as evidence.

The claim about guidelines is backed in the paper only by the introduction's statement that 70% is widely quoted, citing external works [8–10]. The paper's own results do not survey guidelines. The claim rests on cited prior work that is not in this collection.
- related passage (not independent): “It is widely quoted that campaign managers should aim to achieve 70% vaccination coverage [8–10].” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 2 · introduction · sentence p2.s15]
- context: “Despite the common recommendation of 70% coverage,” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 2 · introduction · sentence p2.s19]
- issue: Support is by citation to external works [8-10], not the paper's own data.
- issue: 'Most guidelines' is not quantified; the passages say only 'widely quoted' and 'common recommendation'.
- issue: Model result that 70% immunity almost invariably eliminates epidemics (p13.s18) concerns simulations, not guideline content.

### Claim 6 — CANNOT BE ASSESSED

Basis: related verified claims · text check: the passages state the claim

**No passage matching this claim was found by the tool; supported by claim 3 (VERIFIED), which share its key terms.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- supported by claim 3 (VERIFIED): “Smaller dog populations, lower infectivity and lower incidence (such as when epidemics start with single introductions) strongly increased the probability for elimination at wide ranges of vaccination levels.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s16]
- related passage (not independent): “Low levels of immunity could result in high probabilities of elimination under ecological conditions of small populations, low infectivity and low initial incidence” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 13 · results · sentence p13.s19]
- related passage (not independent): “At low immunity levels (0–40%) the effect of infectivity was maximised, following an inverse sigmoid shape as the infectivity factor increased” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 11 · results · sentence p11.s8]
- context: “These same sub-populations often have lower bite rates (infectivity) due to better fences.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 16 · discussion · sentence p16.s17]
- related passage (not independent): “Such sub-populations will require lower intensity vaccination campaigns to achieve elimination” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 16 · discussion · sentence p16.s18]
- issue: 'Restricted dog movements' is mapped to lower infectivity only via the fences remark in the discussion, with no direct movement data
- issue: The evidence is from modelled scenarios, not empirical observation of areas

### Claim 7 — CANNOT BE ASSESSED

Basis: related verified claims

**No passage matching this claim was found by the tool; supported by claim 3 (VERIFIED), which share its key terms.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- supported by claim 3 (VERIFIED): “Smaller dog populations, lower infectivity and lower incidence (such as when epidemics start with single introductions) strongly increased the probability for elimination at wide ranges of vaccination levels.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s16]
- context: “The vaccination strategy increased the probability for elimination from 37% to 100%” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 14 · results · sentence p14.s30]
- related passage (not independent): “Immunity levels of 70% and above almost invariably led to epidemic elimination” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 13 · results · sentence p13.s18]
- related passage (not independent): “This strategy increased the probability for elimination 37% to 40%” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 14 · results · sentence p14.s27]
- context: “rabies virus lineages go extinct in sub-populations [33], independent of control measures [28].” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 15 · discussion · sentence p15.s5]
- issue: 'Cannot ensure elimination' is not directly established; p14.s30 reports an increase to 100% and p13.s18 reports 'almost invariably' elimination.
- issue: The interpretive framing of 'pushing stochastic processes' is not directly measured in the passages.

### Claim 8 — CANNOT BE ASSESSED

Basis: text only

**Verified in part: the evidence backs only part of the claim; the rest could not be checked.**

**Why it cannot be assessed:** Not shown: No optimisation analysis of resource allocation is reported.

The passages show that local ecology affects elimination probabilities and recommend re-estimating them, but they do not test that allocation is optimised by better estimates.
- related passage (not independent): “This will optimise the precision achievable from a stochastic model.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 17 · discussion · sentence p17.s31]
- related passage (not independent): “It is therefore better for campaign managers to re-establish the expected probabilities for elimination and their subsequent strategies at least annualy.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 17 · discussion · sentence p17.s30]
- context: “baseline infectivity rates can differ substantially even in the same city (40%) and have substantial impact on the local probabilities for elimination.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 15 · discussion · sentence p15.s29]
- issue: No optimisation analysis of resource allocation is reported
- issue: Link between better estimates and optimised allocation is argued, not demonstrated
- issue: Optimising model precision is not the same as optimising resource allocation

### Claim 9 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- related passage (not independent): “baseline infectivity rates can differ substantially even in the same city (40%) and have substantial impact on the local probabilities for elimination.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 15 · discussion · sentence p15.s29]
- related passage (not independent): “a rabid dog from a setting where dogs roam freely will find it easier to effectively contact other dogs than one from a society where dogs are locked behind solid walls.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 15 · discussion · sentence p15.s28]
- related passage (not independent): “Ecologies that combined a low initial incidence (small, new outbreaks) with low infectivity (low contact rates between dogs) and small sub-populations maximised the probability for elimination” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 13 · results · sentence p13.s15]
- context: “The only constant, it seems, would be that vaccination remains the most effective way to control rabies.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 18 · conclusion · sentence p18.s10]
- issue: No empirical comparison of dog ecologies across different endemic areas; the evidence is simulation-based plus one N'Djamena example.
- issue: The paper says vaccination is the most effective control method everywhere, which partly conflicts with 'one strategy cannot fit all'.

### Claim 10 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- related passage (not independent): “raising herd immunity is the most effective way to control dog rabies.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 17 · discussion · sentence p17.s7]
- related passage (not independent): “Sterilization: 0.40 | Vaccination: 1.00” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 14 · results · Table 3 · sentence p14.s18]
- issue: Evidence is from a simulation model, and the claim is phrased for 'rabies' generally rather than dog rabies.
- issue: The word 'remains' implies a comparison with earlier practice that is not itself tested.

### Claim 11 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: The R scripts read `paramCombos.csv`, `simulationData.csv` and `binData.csv`, which are not part of the supplementary files; the paper's data availabi; Reviewer response-letter attachments of the PLOS record are not included. The supplied data do not hold what it needs: The claim is a qualitative conclusion about vaccination strategy, not a specific reported number. The tables contain no vaccination coverage variable or spatially uniform versus heterogeneous coverage labels. Columns such as Initial_immunity and Exposure_survi…. The authors' code could not reproduce it here: S2_Script_transmission_model.R the R session ran out of time in it (run in one R session after S3_Script_rearrange_data_for_regression.R, S5_Script_figures.R); its output is kept in ran/code_S2_Script_transmission_model.R.Rout and read as evidence.

- related passage (not independent): “Immunity levels of 70% and above almost invariably led to epidemic elimination regardless of the values allocated to other independent variables” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 13 · results · sentence p13.s18]
- context: “Immunity levels of 40% or more had a P(elim.) >90% when the other independent variables were held at their default values” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 13 · results · sentence p13.s17]
- issue: 'Uniform' coverage is not isolated as a variable in the passages; uniformity is inferred from the model of immunity levels and from the cost discussion
- issue: Evidence comes from simulation, not field data
- issue: 'Surest' is not compared against alternative strategies, but 'almost invariably' elimination at >=70% effectively supports it

### Claim 12 — VERIFIED

Basis: text only

The results state that small populations, low infectivity and low initial incidence maximise the probability of elimination, which matches the claim. The first reviewer's concerns do not outweigh this: the claim is itself a model-based finding, and p12.s6 only shows that population size matters less when infectivity is low, which is an interaction and not a contradiction. The cited passages state the result.
- supports: “Ecologies that combined a low initial incidence (small, new outbreaks) with low infectivity (low contact rates between dogs) and small sub-populations maximised the probability for elimination (Fig 13).” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 13 · results · sentence p13.s15]
- related passage (not independent): “Low levels of immunity could result in high probabilities of elimination under ecological conditions of small populations, low infectivity and low initial incidence” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 13 · results · sentence p13.s19]
- figure check (shows it): Across the infectivity panels the cells are dark blue (high P(elim.)) at infectivity 0.5 and grow paler as infectivity rises, and within panels they are paler at larger population sizes and higher initial incidence. [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 12 · Figure 13 (read from the image)]
- issue: Population size becomes less important when infectivity is below 0.75 (p12.s6).

### Claim 13 — VERIFIED

Basis: text only

The claim's own sentence is the results statement itself and counts as data. It is echoed by the truncated p12.s3, and the 600 threshold matches the tested population sizes. Holding the other variables at their defaults, with population size varied, is how the paper plots each variable (p6.s17). The cited passages state the result.
- reports (the claim's own sentence): “Population sizes of 600 or less could reliably affect elimination (>90%) when other independent variables were held at their default values.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 11 · results · sentence p11.s4]
- supports: “less could reliably produce elimination (>90%) when other independent variables were held at their default values.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 12 · results · sentence p12.s3]
- context: “{200; 600; 1,800; 5,400; 16,200}” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 3 · methods · Table 1 · sentence p3.s12]
- issue: The first reviewer's objection that the default population is 5,400 does not hold. Population size is the variable being varied, and the other variables sit at their defaults.

### Claim 14 — VERIFIED

Basis: figure read from the image

**Figure 13 shows it: The population-size-200 column stays fairly blue in every panel, even at infectivity 1.5, while the larger sizes fade to near white as infectivity and incidence rise..**

Fig 7 varies the other parameters across their ranges, and the text notes interquartile ranges grow with population size. That means small populations show narrower spread, i.e. less dependence on the other variables, which matches the claim. The paper states this; the tool found nothing independent to check it against.
- reports (the claim's own sentence): “Elimination at small population sizes was less dependent on the values of the other independent variables (Fig 7.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 11 · results · sentence p11.s5]
- related passage (not independent): “Notice the increasing sizes of the interquartile ranges as population size increases).” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 11 · results · sentence p11.s6]
- context: “The range of possible values when other parameters not shown in this plot are varied over their ranges.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 9 · results · Figure 7 · sentence p9.s13]
- context: “It appeared that where dog contact rates could be lowered by more than 25% (infectivity < 0.75), the population size became less important (Fig 13).” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 12 · results · sentence p12.s6]
- figure check (shows it): The population-size-200 column stays fairly blue in every panel, even at infectivity 1.5, while the larger sizes fade to near white as infectivity and incidence rise. [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 12 · Figure 13 (read from the image)]
- figure check (shows it): In the low-immunity panels the boxes are narrow at population size 200 and widen steadily toward 16200, which nearly spans 0 to 1 in the no-immunity panel, so the spread from the other variables is smaller at small sizes. [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 9 · Figure 7 (read from the image)]
- issue: The evidence is a qualitative reading of boxplot interquartile ranges, with no quantitative measure of dependence.

### Claim 15 — CANNOT BE ASSESSED

Basis: text only

**Verified in part: the evidence backs only part of the claim; the rest could not be checked.**

**Why it cannot be assessed:** Not shown: No fitted exponential form or fit statistics are given in the passages; only two endpoint values are reported.

The passages show P(elim.) falling with population size (0.84 to 0.04 across 200–16,200 at one immunity level). They never show that the decline is exponential, since no functional form or fit is reported.
- reports (the claim's own sentence): “Generally, the probability for elimination, P(elim.) decreased exponentially as the population size increased (see Fig 1).” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 10 · results · sentence p10.s7]
- related passage (not independent): “increasing population from 200 to 16,200 resulted in a decrease of P(elim.) from 0.84 to 0.04.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 11 · results · sentence p11.s3]
- context: “The effect of population size was maximised at 10% immunity at” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 10 · results · sentence p10.s8]
- context: “The proportion of elimination events from the transmission model (red circles) and the prediction from the regression model (blue line).” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 6 · methods · Figure 1 · sentence p6.s23]
- figure check (shows it): In the low-immunity panels P(elim.) drops steeply from about 1.0 at small population sizes to near 0 by about 5000, then levels off, a decay shape consistent with exponential; at 60% immunity and above it stays at about 1.0 across all sizes. [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 6 · Figure 1 (read from the image)]
- issue: No fitted exponential form or fit statistics are given in the passages; only two endpoint values are reported.
- issue: The claim is stated generally, but the effect depends on herd immunity (maximised at 10%, P(elim.) approaching 1 at high immunity).
- issue: Fig 1 is only described in its caption, not quantified.

## Data and code check

**Files read:** data/S1_Table_excluded_iterations.csv, data/S1_Text_alternative_regression_results.log, data/S2_Text_optimal_model_results.txt, fetched/zenodo_4362497/RabiesElimination-v1.0/BEdata.csv, fetched/zenodo_4362497/RabiesElimination-v1.0/binData.csv, fetched/zenodo_4362497/RabiesElimination-v1.0/paramCombos.csv, fetched/zenodo_4362497/RabiesElimination-v1.0/simulationData.csv, ran/code_S3_Script_rearrange_data_for_regression.R.Rout, ran/code_S5_Script_figures.R.Rout, supplements/S1_Fig_scatterplots.pdf

**Fetched (cited by the paper, not in its folder)**

- zenodo 4362497 (https://zenodo.org/records/4362497): 4 file(s) fetched into `fetched/` [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s33]

**Verified**

- nothing could be recomputed from the material provided

**Analyses redone from the data**

- claim 1: not redone — the tool could not compute this claim's figure from the data files
- claim 5: not redone — the tool could not compute this claim's figure from the data files
- claim 11: not redone — the tool could not compute this claim's figure from the data files
- claim 13: not redone — the tool could not compute this claim's figure from the data files

**Failed**

- none

**Could not be run**

- code/S1_Script_in_text_calculations.R: the R session stopped before this script (run in one R session after S3_Script_rearrange_data_for_regression.R, S5_Script_figures.R, S2_Script_transmission_model.R, S4_Script_regression_models.R)
- code/S2_Script_transmission_model.R: the R session ran out of time in it (run in one R session after S3_Script_rearrange_data_for_regression.R, S5_Script_figures.R); its output is kept in ran/code_S2_Script_transmission_model.R.Rout and read as evidence
- code/S3_Script_rearrange_data_for_regression.R: stopped with an error: Error in `$<-.data.frame`(`*tmp*`, Observed, value = 0) : / replacement has 1 row, data has 0 / Calls: source ... withVisible -> eval -> eval -> $<- -> $<-.data.frame / Execution halted; its output is kept in ran/code_S3_Script_rearrange_data_for_regression.R.Rout and read as evidence
- code/S4_Script_regression_models.R: the R session stopped before this script (run in one R session after S3_Script_rearrange_data_for_regression.R, S5_Script_figures.R, S2_Script_transmission_model.R)

## Code against the methods

**Where the code differs from what the paper says**

- **fractional logistic regression on proportions → binomial GLM on individual-iteration binary outcomes.** Paper describes a fractional logistic regression on the proportion of eliminations per covariate pattern; code fits a binomial logit GLM on expanded individual 0/1 outcomes Paper: “We then modelled this proportion using a fractional logistic regression model and included the seven targeted parameters as covariates” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 5 · methods · sentence p5.s31] · code: `family =binomial(link = 'logit'),data=binData)` [03_Kotze_2021_Rabies_Elimination_Model · code/S4_Script_regression_models.R · line 23]
- **smaller populations had only one introduction → ceiling(incidence*pop/12) dogs per month, scaled by population.** Paper says the incidence lowest level is 1/9 of max; sizes of 5400 get two dogs at lowest incidence. Code's exposed dogs per month depends on ceiling of incidence*pop/12 (not a fixed one introduction for smaller populations) Paper: “all smaller populations had only one introduction for two months” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 5 · methods · sentence p5.s16] · code: `dogsPerMonthExposed   <- ceiling(paramCombos[c,'epidemicSize']*initialPopSize/12)  # USER CHOICE` [03_Kotze_2021_Rabies_Elimination_Model · code/S2_Script_transmission_model.R · line 738]

**Where the code does what the paper says**

- Five iterations per parameter combination Paper: “we ran five iterations for each combination” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 3 · methods · sentence p3.s7] · code: `iterations      <- 5` [03_Kotze_2021_Rabies_Elimination_Model · code/S2_Script_transmission_model.R · line 12]
- Population sizes range 200 to 16,200 with five levels Paper: “allowed it to vary over a large range (200 to 16,200)” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 5 · methods · sentence p5.s7] · code: `initialPopSizeList    <- c(200, 600, 1800, 5400, 16200) #representing a 300% increase at each subsequent level` [03_Kotze_2021_Rabies_Elimination_Model · code/S2_Script_transmission_model.R · line 17]
- Immunity has eleven levels from 0 to 1 Paper: “Immunity had eleven levels” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 4 · methods · sentence p4.s12] · code: `initialFracImmuneList <- seq(0, 1, length.out=11)` [03_Kotze_2021_Rabies_Elimination_Model · code/S2_Script_transmission_model.R · line 22]
- Elimination recorded after one year if no exposed or infective dogs; extinct populations discarded Paper: “if no infectious or exposed individuals were present in the population at the simulation end-point, an elimination success (i.e. 1) was recorded” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 5 · methods · sentence p5.s22] · code: `qElimination[i] <- sum(resultsMatrix[(i*365), 'infective', ] + resultsMatrix[(i*365), 'exposed', ] == 0)` [03_Kotze_2021_Rabies_Elimination_Model · code/S2_Script_transmission_model.R · line 1021]
- Maximum survival probability 0.001 for exposure survival Paper: “We selected a low maximum probability to survive rabies challenge of 0.001.” [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 5 · methods · sentence p5.s3] · code: `survivalProbList      <- seq(0, 0.001, length.out=5)` [03_Kotze_2021_Rabies_Elimination_Model · code/S2_Script_transmission_model.R · line 21]

Read by claude-sonnet-5-5 from 4 code file(s); every point quotes the paper sentence and the code line it rests on, both found again in their files. A difference is a question for the authors, not a verdict on a claim.

## Reporting gaps

**Documented problems**

- none found

**Missing information**

- Claim 1: Numbers not found in the cited evidence: 59000 [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s7]
- Claim 2 cannot be checked against the material provided: It is often quoted that reducing population turnover (typically through sterilizations) raises the probability for local elimination by maintaining herd immunity for longer. [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s11]
- Claim 5 cannot be checked against the material provided: Most guidelines for rabies control call for at least 70% vaccination coverage of dogs. [03_Kotze_2021_Rabies_Elimination_Model · paper.pdf · p. 1 · abstract · sentence p1.s28]
- Not in the supplied folder (its README): Not available: The R scripts read `paramCombos.csv`, `simulationData.csv` and `binData.csv`, which are not part of the supplementary files; the paper's data availability statement points to a Zenodo record (10.5281/zenodo.4362497) for additional intermediate data. That record is not included here. [03_Kotze_2021_Rabies_Elimination_Model · README.md, line 12]
- Not in the supplied folder (its README): Not available: Reviewer response-letter attachments of the PLOS record are not included. [03_Kotze_2021_Rabies_Elimination_Model · README.md, line 13]
- Code code/S1_Script_in_text_calculations.R not run: the R session stopped before this script (run in one R session after S3_Script_rearrange_data_for_regression.R, S5_Script_figures.R, S2_Script_transmission_model.R, S4_Script_regression_models.R) [03_Kotze_2021_Rabies_Elimination_Model · code/S1_Script_in_text_calculations.R]
- Code code/S2_Script_transmission_model.R failed: the R session ran out of time in it (run in one R session after S3_Script_rearrange_data_for_regression.R, S5_Script_figures.R); its output is kept in ran/code_S2_Script_transmission_model.R.Rout and read as evidence [03_Kotze_2021_Rabies_Elimination_Model · code/S2_Script_transmission_model.R]
- Code code/S3_Script_rearrange_data_for_regression.R failed: stopped with an error: Error in `$<-.data.frame`(`*tmp*`, Observed, value = 0) : / replacement has 1 row, data has 0 / Calls: source ... withVisible -> eval -> eval -> $<- -> $<-.data.frame / Execution halted; its output is kept in ran/code_S3_Script_rearrange_data_for_regression.R.Rout and read as evidence [03_Kotze_2021_Rabies_Elimination_Model · code/S3_Script_rearrange_data_for_regression.R]
- Code code/S4_Script_regression_models.R not run: the R session stopped before this script (run in one R session after S3_Script_rearrange_data_for_regression.R, S5_Script_figures.R, S2_Script_transmission_model.R) [03_Kotze_2021_Rabies_Elimination_Model · code/S4_Script_regression_models.R]

## Questions for the authors

1. Claim 1: What is the source for the estimate of 59,000 annual human rabies deaths, and can you cite the specific WHO or other primary report that gives this figure?
2. Claims 2 and 5: Can you provide the explicit citations and quote the exact guideline documents supporting the statements about population turnover and the 70% vaccination coverage threshold, and state how many guidelines recommend it?
3. Claims 3, 12 and 15: Given that the R scripts S3 (data rearrangement, stopped on a zero-row replacement error), S2 (transmission model, ran out of time) and S4/S1 (not run) did not complete, can you rerun the full pipeline and report the regression coefficients, effect sizes and fit statistics underlying the claimed factor rankings and the exponential decline in P(elim.)?
4. Claim 14: Can you quantify dependence on other variables (for example, variance decomposition or interquartile range widths per population size) rather than relying on a visual reading of boxplots?
5. Claims 8 and 11: Did you run any analysis of resource allocation or cost-optimisation, and if not, can you reword the claims to reflect that only elimination probability was modelled?
6. Claims 6 and 9: Can you provide empirical dog movement or ecology data from the endemic areas to support the links between restricted movement, infectivity, and the need for area-specific strategies, beyond the simulated scenarios and the N'Djamena example?
7. Claim 4 and 2: Can you report the effect sizes for fecundity and in-migration over the full tested ranges, and clarify whether the fecundity-reduction effect was tested directly or only inferred from the cited literature?

## Recommendation

**Major revision** (confidence: low). Headline claim 1 is stated, but the tool found no independent passage or data cell that checks it: Dog rabies has been recognized from ancient times and remains widespread across the developing world with an… 5 of 15 main claims VERIFIED, 0 CONTRADICTED, 10 CANNOT BE ASSESSED (2 of them verified in part); 0 documented problem(s). Most claims (8 of 15) could not be checked by the tool: a limit of the check, not a fault found in the paper. The expert assessment finds that the conclusions follow only in part from the evidence (4 major concerns).

---

Citations re-opened in the source files: **90 of 90 confirmed**.
