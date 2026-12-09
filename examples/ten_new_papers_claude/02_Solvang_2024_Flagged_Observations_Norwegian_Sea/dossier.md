# Review dossier — 02_Solvang_2024_Flagged_Observations_Norwegian_Sea

**Flagged observation analyses as a tool for scoping and communication in integrated ecosystem assessments**

Verdicts by: anthropic:claude-haiku-5-5

> **Recommendation: Major revision** (confidence low)
> **1** VERIFIED · **0** CONTRADICTED · **10** CANNOT BE ASSESSED
> **76 of 76 citations** re-opened in the source files and confirmed
>
> **What matters most**
> 1. put multiplies per-year tail probabilities as if the residuals were independent. All j forecasts, however, share one origin and one extrapolated trend, so an error in the predicted slope shifts every residual in the same direction and makes them positively correlated. The tail probabilities also appear to use only the observation variance rather than the forecast variance, which grows with horizon. Under these conditions the product overstates how unusual a one-sided run is, and the tendencies flagged for RFW, MacB, MacL, BWR and BWW may partly reflect this rather than genuine unexpected change. [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 6 · methods · sentence p6.s24]
> 2. No simulation or retrospective test shows how often FOs or put flags arise when nothing unusual happens, or how often real shifts are detected. The examples have no known truth, so they cannot show that the flags are meaningful. Without such calibration the 0.05^j threshold has no demonstrated interpretation. It is also applied loosely: BWB and RFW lie above it but are still read as possible tendencies. [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 11 · methods · sentence p11.s24]
> 3. The forecast bands and put depend directly on two variances, and both are handled questionably. The observation-noise variance is set to the total variance of the series, which absorbs trend variation and widens the bands. The system variance Q is chosen by grid search, and nearly all series sit at the lowest grid value, suggesting the optimum may lie outside the searched range. Which series get flagged may therefore be driven by these choices. A sensitivity analysis, or full maximum-likelihood estimation of both variances, is needed. [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 11 · methods · sentence p11.s17]

| # | Claim | Status | Basis | Page |
|---|---|---|---|---|
| 1 | The algorithm obtains one- or more-years-ahead prediction values using all… | CANNOT BE ASSESSED | text only | 1 |
| 2 | Observations from the most recent years that fall outside forecast bands… | CANNOT BE ASSESSED | text only | 1 |
| 3 | A procedure is also presented for assessing whether the combined information… | CANNOT BE ASSESSED | text only | 1 |
| 4 | Flagged observations can provide the basis for communicating with managers and… | CANNOT BE ASSESSED | text only | 1 |
| 5 | FO analysis corresponds to a scoping exercise in an integrated ecosystem… | VERIFIED | text only | 14 |
| 6 | The Bayesian state space framework with Kalman filter used here appears more… | CANNOT BE ASSESSED | text only | 14 |
| 7 | Null hypothesis testing with autoregressive or auto-correlation models for… | CANNOT BE ASSESSED | text only | 14 |
| 8 | Unexpected tendencies were still identified in the examples despite the… | CANNOT BE ASSESSED | text only | 14 |
| 9 | FO analysis, using a seven-years prediction, shows observations from two of… | CANNOT BE ASSESSED | text only | 15 |
| 10 | FO analysis provides a different perspective of recent change than anomaly… | CANNOT BE ASSESSED | text only | 15 |
| 11 | The cumulative output of FO analysis gives an overview of recent dynamics of… | CANNOT BE ASSESSED | text only | 15 |

## Summary

The paper proposes Flagged Observation analysis, a procedure for screening many ecosystem time series in integrated ecosystem assessments to decide which ones to prioritise for closer study. It fits a structural time series model with a stochastic trend in state space form, with the trend estimated by a Kalman filter that predicts the recent years using only earlier data. Forecast bands around these predictions are then used to identify recent observations falling outside them, which are flagged. A further procedure tests whether the most recent observations jointly form a pattern deviating from the predicted trend. The authors also suggest flagged observations can support communication with managers and stakeholders about recent ecosystem change. Two worked examples illustrate the framework.

**Key findings of this review**

- Headline claim 1 is stated, but the tool found no independent passage or data cell that checks it: The algorithm obtains one- or more-years-ahead prediction values using all past information from the data. [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 1 · abstract · sentence p1.s12]
- Headline claim 2 is stated, but the tool found no independent passage or data cell that checks it: Observations from the most recent years that fall outside forecast bands around the predicted trend may be… [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 1 · abstract · sentence p1.s14]
- Headline claim 3 is stated, but the tool found no independent passage or data cell that checks it: A procedure is also presented for assessing whether the combined information from all the most recent… [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 1 · abstract · sentence p1.s16]
- Headline claim 4 is stated, but the tool found no independent passage or data cell that checks it: Flagged observations can provide the basis for communicating with managers and stakeholders about recent… [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 1 · abstract · sentence p1.s17]

## Expert assessment

The paper proposes Flagged Observation (FO) analysis. A second-order stochastic trend model fitted by Kalman filter produces multistep-ahead forecasts for the most recent years, and observations falling outside forecast bands, or forming a run on one side of the trend (put), are flagged for prioritisation in integrated ecosystem assessments. The method is coherently described, built on established state-space machinery, and illustrated on AMO and 16 Norwegian Sea series with code supplied. However, the evidence for its usefulness is purely illustrative: the operating characteristics of the flags are never assessed. The put statistic also relies on an independence assumption that multistep forecast errors from a common origin do not satisfy, so the flags reported in the examples cannot yet be read as reliable signals of unexpected change.

**Do the conclusions follow from the evidence?** Only in part. The procedure is shown to be implementable and to produce plausible-looking flags. The claims that it reliably identifies unexpected change, and that it improves scoping and stakeholder dialogue, are asserted rather than demonstrated, since there is no ground truth, simulation or user evaluation. “the approach should be useful for facilitating the necessary dialogue between scientists and stakeholders about recent ecosystem change within the process of an IEA” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 15 · discussion · sentence p15.s8]

**Major concerns**

- put multiplies per-year tail probabilities as if the residuals were independent. All j forecasts, however, share one origin and one extrapolated trend, so an error in the predicted slope shifts every residual in the same direction and makes them positively correlated. The tail probabilities also appear to use only the observation variance rather than the forecast variance, which grows with horizon. Under these conditions the product overstates how unusual a one-sided run is, and the tendencies flagged for RFW, MacB, MacL, BWR and BWW may partly reflect this rather than genuine unexpected change. “upper/lower probabilities are calculated based on the residuals expressing the difference between the observations and the predicted trend, which can be assumed to follow an identical independent distribution” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 6 · methods · sentence p6.s24]
- No simulation or retrospective test shows how often FOs or put flags arise when nothing unusual happens, or how often real shifts are detected. The examples have no known truth, so they cannot show that the flags are meaningful. Without such calibration the 0.05^j threshold has no demonstrated interpretation. It is also applied loosely: BWB and RFW lie above it but are still read as possible tendencies. “The put of this pattern is slightly larger but close to 0.053 (Table 3), suggesting that there may be a tendency for an increase in biomass beyond the expected.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 11 · methods · sentence p11.s24]
- The forecast bands and put depend directly on two variances, and both are handled questionably. The observation-noise variance is set to the total variance of the series, which absorbs trend variation and widens the bands. The system variance Q is chosen by grid search, and nearly all series sit at the lowest grid value, suggesting the optimum may lie outside the searched range. Which series get flagged may therefore be driven by these choices. A sensitivity analysis, or full maximum-likelihood estimation of both variances, is needed. “The Q for most time series were estimated as 0.01, which gives a smoothed predicted trend.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 11 · methods · sentence p11.s17]

**Minor concerns**

- Single-year FOs are declared at the 70% band, where roughly 30% of observations would fall outside by chance. Applied across 16 series and three years, many such flags are expected under no change. This multiplicity should be acknowledged in the prioritisation guidance. “the only FOs for a single year is one estimate of recruitment (HerR), which falls above the 70% FB” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 13 · methods · sentence p13.s12]
- For AMO, conclusions change with the choice of recent window (3 versus 7 years). The paper gives no principled guidance for choosing j, which leaves room for analyst-driven selection. “suggesting that an assessment group may need to look differently at change over these two time periods” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 9 · methods · sentence p9.s20]
- The comparison with anomaly plots uses a constant-mean anomaly. That is a weak comparator; detrended anomalies or simple trend-extrapolation residuals would be a fairer benchmark. The Box-Jenkins argument is likewise theoretical rather than shown. “We argue that the same interpretation is less evident from an anomaly plot of the same time series” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 15 · discussion · sentence p15.s5]

**Strengths**

- The predicted trend for the recent years uses only data prior to them, giving a genuine out-of-sample comparison rather than in-sample smoothing. “the expected trend for these years is estimated through the statistical procedure by using only information from the years prior to them” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 1 · abstract · sentence p1.s13]
- MATLAB and R implementations and example data are supplied, making the procedure reproducible and readily usable by IEA groups. “MATLAB codes are given in S1 File (grid searching method for Q and the calculation of put)” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 7 · methods · sentence p7.s6]
- The paper clearly positions FOs as a generic prioritisation tool, distinct from early-warning indicators of critical transitions, which avoids overclaiming mechanistic meaning. “FO analysis focuses on identifying unexpected patterns of change that is not specific to any type of underlying dynamics or outcomes” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 2 · introduction · sentence p2.s21]

Written by claude-opus-5-5; every point quotes the passage it rests on, and each quote was found again in the paper. It does not change any status above.

## Main claims

1. The algorithm obtains one- or more-years-ahead prediction values using all past information from the data.  
   Stated at [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 1 · abstract · sentence p1.s12]
2. Observations from the most recent years that fall outside forecast bands around the predicted trend may be identified as flagged observations.  
   Stated at [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 1 · abstract · sentence p1.s14], [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 1 · abstract · sentence p1.s15]
3. A procedure is also presented for assessing whether the combined information from all the most recent observations form a pattern that deviates from the predicted trend and thus represents an unexpected tendency that may be flagged.  
   Stated at [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 1 · abstract · sentence p1.s16]
4. Flagged observations can provide the basis for communicating with managers and stakeholders about recent ecosystem change.  
   Stated at [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 1 · abstract · sentence p1.s17]
5. FO analysis corresponds to a scoping exercise in an integrated ecosystem assessment that guides the assessment work and can also be used for communication purposes.  
   Stated at [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s8]
6. The Bayesian state space framework with Kalman filter used here appears more theoretically appropriate than alternative approaches such as the Box Jenkins model for short marine time series.  
   Stated at [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s17]
7. Null hypothesis testing with autoregressive or auto-correlation models for short time series (fewer than 50 time points) can produce misleading results, including false positive and negative results.  
   Stated at [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s11], [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s13]
8. Unexpected tendencies were still identified in the examples despite the conservative threshold for put.  
   Stated at [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s25]
9. FO analysis, using a seven-years prediction, shows observations from two of the recent years falling outside the expected trend.  
   Stated at [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 15 · discussion · sentence p15.s4]
10. FO analysis provides a different perspective of recent change than anomaly plots, whose interpretation is less evident when the trend changes through time.  
   Stated at [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 15 · discussion · sentence p15.s3], [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 15 · discussion · sentence p15.s5]
11. The cumulative output of FO analysis gives an overview of recent dynamics of all measured ecosystem elements, highlighting variables with unexpected change, and should facilitate dialogue between scientists and stakeholders about recent ecosystem change.  
   Stated at [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 15 · discussion · sentence p15.s8]

## Evidence check

### Claim 1 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “The Kalman filter algorithm can make one- or multistep-ahead predictions in the numerical procedure.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 2 · introduction · sentence p2.s17]
- related passage (not independent): “In general, j-ahead prediction based on the observations until time point n is obtained by repeating the prediction step j times.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 5 · methods · sentence p5.s40]
- related passage (not independent): “Then, two-ahead prediction z(n+2|n) and variance V(n+2|n) are obtained by z(n+1|n) and V(n+1|n), respectively.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 5 · methods · sentence p5.s39]
- context: “the state estimation problem results in the estimation of the future state based on the present and past observations and is called prediction.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 4 · methods · sentence p4.s31]

### Claim 2 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- related passage (not independent): “but the observation for 2014 fall outside the 70% FB and for 2015 outside the 80% FB.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 8 · methods · sentence p8.s12]
- related passage (not independent): “FOs for individual years were observed for relative freshwater content (RFW), where the observation for 2018 fall outside the 80% FB and for 2019 outside the 95% FB.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 11 · methods · Figure 4 · sentence p11.s19]
- related passage (not independent): “For zooplankton biomass (ZooB), the estimate for 2017 fall above the 70% FB.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 11 · methods · sentence p11.s20]
- context: “only two single possible FOs are identified when looking at each of the seven most recent years individually,” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 8 · methods · sentence p8.s13]
- issue: The claim's 'may' hedging matches the paper, but the paper's examples are illustrative case-study results rather than a general validated criterion.

### Claim 3 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- related passage (not independent): “We have also introduced a procedure for assessing the probability that the most recent observations together represent an unexpected tendency (put).” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s7]
- related passage (not independent): “Here we estimate the probability of an unexpected tendency (put) by multiplying the upper or lower probabilities, where the upper probabilities are calculated if all the observations from n+1 to n+j time points are located above the predicted trend,” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 6 · methods · sentence p6.s22]
- related passage (not independent): “If all the observations from n+1 to n+j consecutively fall either above or below the predicted trend, this is recognized as a potentially unexpected tendency.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 6 · methods · sentence p6.s21]
- related passage (not independent): “whether all the observations from the recent years together represent an unexpected tendency that is classified as a FO.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s4]
- issue: The claim's 'deviates from the predicted trend' is a consecutive-sign pattern test rather than a general deviation measure; the passages describe it as a probability of a tendency, which is consistent but narrower than the wording suggests.

### Claim 4 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- related passage (not independent): “the approach should be useful for facilitating the necessary dialogue between scientists and stakeholders about recent ecosystem change within the process of an IEA.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 15 · discussion · sentence p15.s8]
- related passage (not independent): “suggesting that there is not a tendency in the data that should be flagged for closer analyses or highlighted in communication with stakeholders.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 8 · methods · sentence p8.s14]
- issue: No empirical test of stakeholder communication; the support is discussion-level reasoning, but the claim itself is hedged and interpretive.

### Claim 5 — VERIFIED

Basis: text only

The passages show FO analysis is used to prioritize time series for further analysis, guide IEA work, and support communication. That is what the claim means by a scoping exercise, even though the exact term does not appear. The paper presents this as an interpretive framing, and the claim is worded the same way. The cited passages state the result.
- supports: “FO analysis is a practical tool for IAE groups for prioritizing time series for in depth analyses, communication, and other purposes.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 2 · introduction · sentence p2.s22]
- related passage (not independent): “which illustrate how FOs with different probabilities can be used to guide the work in an IEA.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s9]
- supports: “where it may be decided to follow some of them up by more detailed analyses within an integrated ecosystem assessment (IEA).” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s6]
- issue: The term 'scoping exercise' is not used in the passages; the equivalence is an interpretive label.
- issue: Communication use is described as an expected benefit ('should be useful') rather than demonstrated.

### Claim 6 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “effective fitting using this method, again, requires longer time series than what is normally available for marine ecosystems” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s16]
- related passage (not independent): “which may properly assess trends in short time series [57].” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s14]
- context: “are typically short (i.e., < 50 time points)” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s11]
- issue: No empirical comparison with Box-Jenkins was performed
- issue: Premises rely partly on cited work ([57], [19, 43])

### Claim 7 — CANNOT BE ASSESSED

Basis: text only

**Why it cannot be assessed:** Its figures come from an analysis whose data are not in the folder (Not available: `data/` holds only the yearly AMO series; the other WGINOR time series of the assessment are not provided. The code reads a file named `AMOS_exam; Not available: Reviewer-correspondence attachments of the PLOS record are not included.). The authors' code could not reproduce it here: S4_File_grid_search_Q.R stopped: it reads AMOS_exampledata_SupplementaryFileS4.txt, which the folder does not contain.

The passages establish that the study's series are short (<50 observations) and that the authors chose a Bayesian state-space approach over null hypothesis testing. The claim that NHST with AR/autocorrelation models misleads on short series is only backed by citing [57], not by any analysis in this paper. The claim rests on cited prior work that is not in this collection.
- context: “which may properly assess trends in short time series [57].” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s14]
- context: “Most of the time series examples in this study are short (i.e., < 50 observations),” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 7 · methods · sentence p7.s13]
- issue: The discussion sentence that contains the claim is the claim's own source sentence and is not counted as evidence.
- issue: p14.s14 frames the Bayesian approach as 'may properly assess' trends, which is hedged and does not establish the misleading-results claim for NHST.

### Claim 8 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- context: “It may be argued that this gives a conservative approach for identifying unexpected tendencies.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s24]
- related passage (not independent): “an unexpected decline is seen in spawning stock biomass (MacB), for which two of the three most recent years fall below the 80% FB and the third also below the predicted trend, with put well below 0.053” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 13 · methods · sentence p13.s7]
- related passage (not independent): “there are indications of unexpected declines in blue whiting individual growth, shown for weight at age 6 (BWW),” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 11 · methods · sentence p11.s25]
- related passage (not independent): “Year: put | AMO: 1.1e-08” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 11 · methods · Table 2 · sentence p11.s9]
- issue: The conservative framing is the authors' argument, not a demonstrated property.

### Claim 9 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “the observation for 2014 fall outside the 70% FB and for 2015 outside the 80% FB.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 8 · methods · sentence p8.s12]
- related passage (not independent): “only two single possible FOs are identified when looking at each of the seven most recent years individually,” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 8 · methods · sentence p8.s13]
- issue: The claim says 'two of the recent years' without specifying they are 2014 and 2015 or the band levels (70% and 80%); this is a minor omission rather than a conflict.

### Claim 10 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “recent change appears as deviations from a long-term mean, often estimated for the whole length of the time series” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 15 · discussion · sentence p15.s2]
- related passage (not independent): “FO analysis can provide useful additional information for the practical work in IEA groups,” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 15 · discussion · sentence p15.s7]
- issue: The claim is argued, not tested quantitatively. The supporting S1 Fig is not among the passages, but the claim is worded as an argued interpretation, so this does not reduce support.

### Claim 11 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** It is the authors' interpretation: no result, table or data of the paper tests it directly.

- related passage (not independent): “these increases in freshwater content point to a recent intensification of this that might require the attention in IEAs of the Norwegian Sea.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 11 · methods · Figure 4 · sentence p11.s19]
- related passage (not independent): “suggesting that there is not a tendency in the data that should be flagged for closer analyses or highlighted in communication with stakeholders.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 8 · methods · sentence p8.s14]
- related passage (not independent): “We have also illustrated how FO analysis can be applied using two examples,” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s9]
- issue: No evidence that the approach facilitates scientist-stakeholder dialogue; this is a prediction only.
- issue: 'All measured ecosystem elements' is demonstrated only for two example datasets.

## Data and code check

**Files read:** supplements/S1_Fig_AMO_anomalies_bar_plots.pdf, supplements/S1_Table_abbreviations_WGINOR_time_series.pdf, supplements/S2_Fig_monthly_and_longer_series_outputs.pdf

**Verified**

- nothing could be recomputed from the material provided

**Failed**

- none

**Could not be run**

- code/S1_File_grid_search_Q.m: not run
- code/S2_File_numerical_optimization_Q.m: not run
- code/S3_File_function_used_in_S2.m: not run
- code/S4_File_grid_search_Q.R: stopped: it reads AMOS_exampledata_SupplementaryFileS4.txt, which the folder does not contain
- code/S5_File_numerical_optimization_Q.R: stopped: it reads AMO_exampledata_SupplementaryFileS4.txt, which the folder does not contain

## Code against the methods

**Where the code differs from what the paper says**

- **residual tail probabilities from N(0, sigma_w^2) → pnorm of raw residuals with sd 1.** Paper compares put with 0.05^j after computing upper/lower tail probabilities; in the R numerical-optimization code the residuals are compared to N(0,1) without standardisation Paper: “where X is the random variable given by the Gaussian distribution with 0 and variance” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 6 · methods · sentence p6.s26] · code: `prob <- pnorm(res, 0, 1)` [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · code/S5_File_numerical_optimization_Q.R · line 280]
- **upper tail probability when observations above trend → always lower-tail cdf.** Paper's probabilities are upper tail if observations above the trend; code always uses the lower tail cdf Paper: “the upper probabilities are calculated if all the observations from n+1 to n+j time points are located above the predicted trend” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 6 · methods · sentence p6.s22] · code: `prob <- pnorm(stobs, 0, 1)` [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · code/S4_File_grid_search_Q.R · line 301]

**Where the code does what the paper says**

- Second-order trend model with state space form Paper: “we set the differential order as d = 2 to obtain a smooth trend for all time series data” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 5 · methods · sentence p5.s30] · code: `tr = 2; % trend's order` [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · code/S1_File_grid_search_Q.m · line 33]
- Grid search of Q in 0.01 to 0.1 Paper: “we set 0.01Q0.1 as a range of grid serach.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 8 · methods · sentence p8.s8] · code: `qqs = 0.01:0.01:0.1;` [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · code/S1_File_grid_search_Q.m · line 34]
- AIC from log-likelihood and number of parameters Paper: “AIC = −2l(θ)+2×number of parameters.” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 5 · methods · sentence p5.s23] · code: `aic = -2*f1 + 2 * npar;sig2s = sum(sig2(:,sigp:ordy));` [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · code/S1_File_grid_search_Q.m · line 197]
- Initial state zero and variance 0.1 Paper: “Setting the initial state z(1|0) as zero and the initial variance V(1|0) of the state as an arbitrary real number (e.g. 0.1)” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 4 · methods · sentence p4.s54] · code: `P = 0.1 * eye(tr,tr);` [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · code/S1_File_grid_search_Q.m · line 71]
- Prediction period 2014-2020 using data to 2013 for AMO, 1980-2020 Paper: “the seven-years ahead prediction for 2014–2020” [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 8 · methods · sentence p8.s7] · code: `sety = 2013;  % 2013 for 7 years-ahead-prediction` [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · code/S1_File_grid_search_Q.m · line 36]

Read by claude-sonnet-5-5 from 5 code file(s); every point quotes the paper sentence and the code line it rests on, both found again in their files. A difference is a question for the authors, not a verdict on a claim.

## Reporting gaps

**Documented problems**

- none found

**Missing information**

- Claim 7 cannot be checked against the material provided: Null hypothesis testing with autoregressive or auto-correlation models for short time series (fewer than 50 time points) can produce misleading results, including false positive and negative results. [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · paper.pdf · p. 14 · discussion · sentence p14.s11]
- Not in the supplied folder (its README): Not available: `data/` holds only the yearly AMO series; the other WGINOR time series of the assessment are not provided. The code reads a file named `AMOS_exampledata_SupplementaryFileS4.txt` (R grid search) / `AMO_exampledata_SupplementaryFileS4.txt` (R optimisation), while the supplied data file  [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · README.md, line 12]
- Not in the supplied folder (its README): Not available: Reviewer-correspondence attachments of the PLOS record are not included. [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · README.md, line 13]
- Code code/S1_File_grid_search_Q.m not run: [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · code/S1_File_grid_search_Q.m]
- Code code/S2_File_numerical_optimization_Q.m not run: [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · code/S2_File_numerical_optimization_Q.m]
- Code code/S3_File_function_used_in_S2.m not run: [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · code/S3_File_function_used_in_S2.m]
- Code code/S4_File_grid_search_Q.R failed: stopped: it reads AMOS_exampledata_SupplementaryFileS4.txt, which the folder does not contain [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · code/S4_File_grid_search_Q.R]
- Code code/S5_File_numerical_optimization_Q.R failed: stopped: it reads AMO_exampledata_SupplementaryFileS4.txt, which the folder does not contain [02_Solvang_2024_Flagged_Observations_Norwegian_Sea · code/S5_File_numerical_optimization_Q.R]

## Questions for the authors

1. Claim 7: Can you provide direct evidence or a cited simulation study showing that NHST with autoregressive models on short series (<50 points) yields false positives and negatives, since the current discussion only frames the Bayesian approach as 'may properly assess' trends?
2. Claims 5, 4 and 11: Do you have any empirical evidence, such as a stakeholder workshop or survey, that flagged observation outputs actually improve communication or facilitate dialogue with managers, or should these be reframed as hypotheses?
3. Claim 6: Could you include an empirical comparison of the Bayesian state space/Kalman filter approach against a Box-Jenkins model on one or more of the example marine time series to support the claim that it is more appropriate?
4. Claim 3: Can you clarify how the consecutive-sign pattern test relates to a general measure of deviation from the predicted trend, and report its sensitivity to the number of recent observations considered?
5. Claim 8: What quantitative evidence shows the chosen threshold is conservative, for example the false-flag rate under simulated data with no true change?
6. Claim 9: Please state explicitly which recent years (e.g., 2014 and 2015) were flagged and at which forecast band levels (70% and 80%) for the seven-year prediction example.
7. Code availability: The R scripts S4 and S5 stop because they reference example data files (AMOS_exampledata_SupplementaryFileS4.txt and AMO_exampledata_SupplementaryFileS4.txt) that are absent from the code folder, and the MATLAB scripts S1–S3 did not run. Can you supply the missing data files and verify that all supplementary code runs end-to-end from the repository?

## Recommendation

**Major revision** (confidence: low). Headline claim 1 is stated, but the tool found no independent passage or data cell that checks it: The algorithm obtains one- or more-years-ahead prediction values using all past information from the data. 1 of 11 main claims VERIFIED, 0 CONTRADICTED, 10 CANNOT BE ASSESSED; 0 documented problem(s). Most claims (10 of 11) could not be checked by the tool: a limit of the check, not a fault found in the paper. The expert assessment finds that the conclusions follow only in part from the evidence (3 major concerns).

---

Citations re-opened in the source files: **76 of 76 confirmed**.
