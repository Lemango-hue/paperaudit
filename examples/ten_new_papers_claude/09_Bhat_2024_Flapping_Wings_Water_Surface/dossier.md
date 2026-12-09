# Review dossier — 09_Bhat_2024_Flapping_Wings_Water_Surface

**Proximity to the water surface markedly enhances the force production on underwater flapping wings**

Verdicts by: anthropic:claude-haiku-5-5

> **Recommendation: Major revision** (confidence low)
> **4** VERIFIED · **0** CONTRADICTED · **11** CANNOT BE ASSESSED
> **71 of 71 citations** re-opened in the source files and confirmed
>
> **What matters most**
> 1. The SLE lift peak at h/c = 0.07, and the 'slight decrease' closer to the surface, rest on a comparison with essentially one clearance (h/c = 0). Only 3 trials are taken per clearance, and the stated sensor accuracy is about 10% of peak-to-peak force. No error bars, trial-to-trial spread on the means or statistical test are reported, so this non-monotonic feature, a headline result, cannot be distinguished from measurement uncertainty. The same applies to the word 'significantly' in the abstract. [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 6 · methods · sentence p6.s3]
> 2. The mechanistic explanations (stronger LEV in the confined gap, surface deformation deflecting the mirroring effect) are offered without any flow visualisation, PIV or measurement of free-surface deformation or wave generation. They remain hypotheses. In the Discussion and Conclusion they are nonetheless used to explain the SLE/STE difference and the peak. [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s5]
> 3. Clearance h is defined to the topmost wing edge, but the wing pitches by ±45° about a spanwise axis. The instantaneous gap between the leading or trailing edge and the surface therefore varies through the stroke, and it varies differently for SLE and STE depending on where the pitch axis sits on the chord. It is not stated at what phase h was set. As a result, the SLE vs STE comparison and the assignment of the STE monotonic trend to the leading edge being 'further away' are confounded by geometry rather than surface physics. [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 5 · methods · sentence p5.s13]

| # | Claim | Status | Basis | Page |
|---|---|---|---|---|
| 1 | Motivated by underwater, amphibian robots and several underwater experimental… | VERIFIED | text only | 1 |
| 2 | The mean lift and drag coefficients in both upright and inverted orientations… | CANNOT BE ASSESSED | text only | 1 |
| 3 | In the upright orientation, the mean lift coefficient was slightly decreased… | CANNOT BE ASSESSED | text only | 1 |
| 4 | The study revealed an enhancement in aerodynamic forces closer to the water… | CANNOT BE ASSESSED | text only | 1 |
| 5 | The STE arrangement shows a monotonic decrease in mean lift coefficient with… | CANNOT BE ASSESSED | text only | 10 |
| 6 | The aerodynamic performance of a flapping wing in close proximity to the water… | VERIFIED | text only | 9 |
| 7 | The wing was prescribed to undergo symmetric hovering kinematics with the… | VERIFIED | text only | 9 |
| 8 | The time traces of the lift and drag coefficients were observed to undergo… | CANNOT BE ASSESSED | text only | 10 |
| 9 | The peak instantaneous lift and drag coefficients occur at t/T = 0.25. | CANNOT BE ASSESSED | text only | 10 |
| 10 | The SLE arrangement shows a peak mean lift coefficient at h/c = 0.07, with… | CANNOT BE ASSESSED | text only | 10 |
| 11 | As expected, the cycle-averaged lift and drag coefficients decreased with… | CANNOT BE ASSESSED | text only | 10 |
| 12 | Overall, the results indicate up to 60% enhancement in aerodynamic forces when… | CANNOT BE ASSESSED | text only | 10 |
| 13 | CL and CD reach their maximum close to midstroke, where the instantaneous… | VERIFIED | text only | 7 |
| 14 | The peak values of CL and CD are reached before t/T = 0.25. | CANNOT BE ASSESSED | text only | 7 |
| 15 | Lift and drag decrease as the wing moves away from the surface, and at higher… | CANNOT BE ASSESSED | text only | 7 |

## Summary

The paper reports water-tank experiments on a rectangular flapping wing at Re = 3400 with prescribed kinematics, measuring aerodynamic forces to study how proximity to the water surface affects force production. Both upright and inverted orientations were tested. Mean lift and drag coefficients in both orientations decreased significantly, by up to 60%, as the distance from the water surface increased. For the upright orientation, mean lift was slightly reduced very close to the surface, with a peak at a normalized clearance of h/c = 0.07. The authors conclude that aerodynamic forces are enhanced closer to the water surface, motivated by underwater amphibian robots and the distinct response of a deformable, mobile air-water interface compared with solid surfaces.

**Key findings of this review**

- Headline claim 2 is stated, but the tool found no independent passage or data cell that checks it: The mean lift and drag coefficients in both upright and inverted orientations decreased significantly (by up… [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 1 · abstract · sentence p1.s13]
- Headline claim 3 is stated, but the tool found no independent passage or data cell that checks it: In the upright orientation, the mean lift coefficient was slightly decreased very close to the water… [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 1 · abstract · sentence p1.s14]
- Headline claim 4 is stated, but the tool found no independent passage or data cell that checks it: The study revealed an enhancement in aerodynamic forces closer to the water surface. [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 1 · abstract · sentence p1.s15]
- Headline claim 5 is stated, but the tool found no independent passage or data cell that checks it: The STE arrangement shows a monotonic decrease in mean lift coefficient with increasing h/c, similar to… [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 10 · conclusion · sentence p10.s5]
- Headline claim 8 is stated, but the tool found no independent passage or data cell that checks it: The time traces of the lift and drag coefficients were observed to undergo similar trends irrespective of… [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 10 · conclusion · sentence p10.s2]

## Expert assessment

The paper measures lift and drag on a rotationally flapping rectangular wing at Re = 3400 while stepping its clearance from the water surface (h/c from 0 to about 2.2) in upright (SLE) and inverted (STE) orientations. It reports that cycle-averaged forces rise by up to about 60% near the surface, with a non-monotonic lift peak at h/c = 0.07 for SLE. The broad trend of force enhancement near the surface is plausibly supported by the fine, systematic clearance sweep. The fine-scale features (the h/c = 0.07 peak) and all mechanistic explanations rest on unquantified uncertainty and no flow or surface measurements.

**Do the conclusions follow from the evidence?** Only in part. The general enhancement of forces near the surface is supported. The SLE peak at h/c = 0.07 and its attribution to LEV strength and a deflected mirroring effect go beyond what force data with no reported uncertainty and no flow or surface measurements can show. “The peak at h=c ¼ 0:07 observed in the SLE case might be attributed to the optimal space available to form a strong leading-edge vortex” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 10 · conclusion · sentence p10.s6]

**Major concerns**

- The SLE lift peak at h/c = 0.07, and the 'slight decrease' closer to the surface, rest on a comparison with essentially one clearance (h/c = 0). Only 3 trials are taken per clearance, and the stated sensor accuracy is about 10% of peak-to-peak force. No error bars, trial-to-trial spread on the means or statistical test are reported, so this non-monotonic feature, a headline result, cannot be distinguished from measurement uncertainty. The same applies to the word 'significantly' in the abstract. “with an accuracy of 12.5 mN (i. e. *10% of the typical peak-to-peak force magnitudes in this work)” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 6 · methods · sentence p6.s3]
- The mechanistic explanations (stronger LEV in the confined gap, surface deformation deflecting the mirroring effect) are offered without any flow visualisation, PIV or measurement of free-surface deformation or wave generation. They remain hypotheses. In the Discussion and Conclusion they are nonetheless used to explain the SLE/STE difference and the peak. “at sufficiently low h=c, the free surface would be highly deformed, and thus, the mirroring effect would be deflected at an angle” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s5]
- Clearance h is defined to the topmost wing edge, but the wing pitches by ±45° about a spanwise axis. The instantaneous gap between the leading or trailing edge and the surface therefore varies through the stroke, and it varies differently for SLE and STE depending on where the pitch axis sits on the chord. It is not stated at what phase h was set. As a result, the SLE vs STE comparison and the assignment of the STE monotonic trend to the leading edge being 'further away' are confounded by geometry rather than surface physics. “the clearance between the water surface and the topmost wing edge h was initially fixed and the wing was allowed to flap for 10 cycles” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 5 · methods · sentence p5.s13]

**Minor concerns**

- There is an internal inconsistency on peak timing. The Results state the peaks occur before t/T = 0.25, while the Conclusion states they occur at t/T = 0.25. “The peak instantaneous lift and drag coefficients were observed at time t/T = 0.25.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 10 · conclusion · sentence p10.s3]
- Free-surface effects are known to depend on Froude number, yet Fr is neither reported nor varied. Only one Re, one frequency and one kinematic set were tested. Generalising to robot design and experiment-depth guidelines, and the title's 'markedly enhances', should be qualified accordingly. “the variation in the mean lift coefficient CL as a function of the surface clearance is sensitive to the Froude number Fr” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 2 · introduction · sentence p2.s19]
- The ground and ceiling comparison uses data from a different study at Re = 3600 with likely different wing and kinematics. Statements that the water surface behaves differently from a solid surface are therefore indirect. A rigid-lid control in the same rig would make the comparison direct. “the data for ceiling and ground effects for a wing flapping at a similar Re (Re = 3600) from [18] are also compared” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 8 · results · sentence p8.s7]
- Normalising by h/c = 2.2 as 'far-field' assumes the forces have converged there. Raising the flapper also changes the distance to the tank bottom and the immersion of the shaft and root structure, and neither is quantified. “have been normalized by the corresponding far-field values at h=c ¼ 2:2, i.e. by CL;far and CD;far, respectively” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 8 · results · sentence p8.s4]

**Strengths**

- The design is systematic and repeatable: the clearance is varied finely with a precise linear actuator, trials are repeated, and rest periods between runs let the wake decay. “The wing was held stationary for 2 minutes between every two experiments to allow the effects of the previously shed vorticity to diminish.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 5 · methods · sentence p5.s14]
- Gravitational and inertial loads are carefully separated using static calibrations in air and water plus in-air flapping. Phase averaging is then applied only over repeatable strokes. “the gravitational forces, obtained by interpolating the static wing results over the varying wing angle, were subtracted from the measured forces” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 6 · methods · sentence p6.s15]
- Wing geometry and root offset are held constant across all cases, so relative trends with clearance are internally comparable despite the root-offset bias. The full time-resolved datasets are shared. “In the current study, the same wing geometry and offset were maintained across all cases.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 4 · methods · sentence p4.s20]

Written by claude-opus-5-5; every point quotes the passage it rests on, and each quote was found again in the paper. It does not change any status above.

## Main claims

1. Motivated by underwater, amphibian robots and several underwater experimental studies on flapping wings, our study investigated the effects of the proximity of flapping wings to the water surface at low Reynolds numbers (Re = 3400).  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 1 · abstract · sentence p1.s10]
2. The mean lift and drag coefficients in both upright and inverted orientations decreased significantly (by up to 60%) as the distance from the water surface was increased.  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 1 · abstract · sentence p1.s13]
3. In the upright orientation, the mean lift coefficient was slightly decreased very close to the water surface, with its peak observed at a normalized clearance of h/c = 0.07.  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 1 · abstract · sentence p1.s14]
4. The study revealed an enhancement in aerodynamic forces closer to the water surface.  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 1 · abstract · sentence p1.s15]
5. The STE arrangement shows a monotonic decrease in mean lift coefficient with increasing h/c, similar to ground and ceiling effects studies.  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 10 · conclusion · sentence p10.s5], [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s7]
6. The aerodynamic performance of a flapping wing in close proximity to the water surface was investigated experimentally at Re = 3400.  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · conclusion · sentence p9.s16]
7. The wing was prescribed to undergo symmetric hovering kinematics with the stroke amplitude of 75˚ and pitch amplitude of 45˚.  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · conclusion · sentence p9.s17]
8. The time traces of the lift and drag coefficients were observed to undergo similar trends irrespective of the normalized clearance h=c. However, their magnitudes reduced with an increase in h=c, approaching the values of a normal hovering wing.  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 10 · conclusion · sentence p10.s2]
9. The peak instantaneous lift and drag coefficients occur at t/T = 0.25.  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 10 · conclusion · sentence p10.s3]
10. The SLE arrangement shows a peak mean lift coefficient at h/c = 0.07, with lower mean lift when moved closer to the surface.  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 10 · conclusion · sentence p10.s4]
11. As expected, the cycle-averaged lift and drag coefficients decreased with h=c. However, the SLE case experienced the highest mean lift coefficient at h=c ¼ 0:07 and a lower mean lift coefficient when moved closer to the surface.  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 10 · conclusion · sentence p10.s4]
12. Overall, the results indicate up to 60% enhancement in aerodynamic forces when the wing moves closer to the water surface.  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 10 · conclusion · sentence p10.s7]
13. CL and CD reach their maximum close to midstroke, where the instantaneous pitch angle is 45 degrees and the stroke velocity is maximum.  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s8]
14. The peak values of CL and CD are reached before t/T = 0.25.  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s11]
15. Lift and drag decrease as the wing moves away from the surface, and at higher h/c they approach the time traces at h/c = 2.22 with only minimal changes.  
   Stated at [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s17], [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s18]

## Evidence check

### Claim 1 — VERIFIED

Basis: text only

The passages state the study experimentally examined a wing near the water surface at Re = 3400, motivated by amphibian/underwater flapping-wing robots, and report a significant effect of proximity on forces. The claim's framing and Re value match. The cited passages state the result.
- supports: “A rectangular wing was flapped symmetrically underwater at the Reynolds number of Re = 3400” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 3 · introduction · sentence p3.s7]
- related passage (not independent): “The present study involves an experimental investigation of the proximity of the water surface on an underwater flapping wing.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 3 · introduction · sentence p3.s6]
- context: “underwater flapping wings are of great interest to biologically inspired amphibian robots [7, 8]” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 1 · introduction · sentence p1.s26]
- related passage (not independent): “our measurements show a significant influence of the proximity of the water surface on the lift and drag coefficients.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s10]
- issue: The motivation is partly drawn from cited literature [7-11]; the claim itself is a description of the study's aim rather than a result, so the motivational part is context rather than a finding.

### Claim 2 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: No simulation or analysis code is available; `data/` contains only the CSV result tables (the authors' `Figshare_data_to_upload` folder). The supplied data do not hold what it needs: The visible tables are per-simulation CSVs named by a numeric suffix (e.g. _000, _007, _177) with time-series columns CL, CD, Phi_deg, Psi_deg, t_T. Nothing shown maps each suffix to a distance from the water surface, so I cannot tell which runs form the 'near….

- contradicts: “the mean lift coefficient was slightly decreased very close to the water surface with its peak being observed at the normalized clearance of h=c ¼ 0:07.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 1 · abstract · sentence p1.s14]
- contradicts: “The variation in the mean aerodynamic forces with the clearance shows a different trend very close to the free surface” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s11]
- context: “Overall, our measurements show a significant influence of the proximity of the water surface on the lift and drag coefficients.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s10]
- related passage (not independent): “In both SLE and STE cases, the values of CL and CD approach those for the far-field case with minimal surface effects.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s9]
- issue: Upright lift is non-monotonic, with a peak at h/c=0.07 and a slight decrease very close to the surface.
- issue: 'Decreased significantly' with distance is not backed by statistical tests; the passages only say the surface has a significant influence.

### Claim 3 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “Thus, the peak CL is observed with a clearance of h=c ¼ 0:07.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s6]
- context: “The variations in (a) the mean lift coefficient normalized by the far-field mean lift coefficient (CL=CL;far)” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · Figure 6 · sentence p9.s1]
- context: “The variation in the mean aerodynamic forces with the clearance shows a different trend very close to the free surface” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s11]
- issue: The 'slightly decreased' magnitude near the surface is not quantified in the passages shown.
- issue: Numbers not found in the cited evidence: 0.07

### Claim 4 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “The sudden force enhancements after approaching the water surface will require appropriate controls to be applied to those robots.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s13]
- context: “Overall, our measurements show a significant influence of the proximity of the water surface on the lift and drag coefficients.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s10]
- issue: The first reviewer's concern about a different trend very close to the free surface compared with a solid surface (p9.s11) is a comparison with solid boundaries, not a denial of enhancement.
- issue: The claim is hedged with "overall", so the lack of per-condition detail does not undermine it.
- issue: 1 quote(s) proposed by the model were not found verbatim and were discarded.

### Claim 5 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- reports (the claim's own sentence): “In the STE case, however, a monotonic decrease in CL is observed.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s7]
- related passage (not independent): “The ceiling-effects studies on 3D flapping wings [18, 25, 51] report a monotonic increase in CL with a decrease in h=c.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 8 · results · sentence p8.s9]
- context: “The present data with SLE and STE arrangements are compared with the data for the ground and ceiling effects reported by [18].” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · Figure 6 · sentence p9.s1]
- issue: The passages describe the ceiling-effect trend in detail but do not spell out the ground-effect trend, so the 'similar to ground and ceiling effects' part rests mainly on the conclusion's assertion.
- issue: The claim's 'monotonic decrease' applies to the mean lift coefficient, while the cited trend is stated in terms of increasing CL with decreasing h/c; the equivalence is implicit rather than stated.

### Claim 6 — VERIFIED

Basis: text only

The passages state that experiments on an underwater flapping wing near the water surface were run at Re = 3400 and report measured lift/drag effects, which matches the claim's content. The cited passages state the result.
- supports: “A rectangular wing was flapped symmetrically underwater at the Reynolds number of Re = 3400 with kinematics similar to those of hovering bees and wasps.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 3 · introduction · sentence p3.s7]
- related passage (not independent): “The present study involves an experimental investigation of the proximity of the water surface on an underwater flapping wing.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 3 · introduction · sentence p3.s6]
- related passage (not independent): “Experiments were conducted on an underwater flapping wing placed in a water tank.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 3 · methods · sentence p3.s14]
- related passage (not independent): “Overall, our measurements show a significant influence of the proximity of the water surface on the lift and drag coefficients.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s10]
- issue: Re = 3400 is stated for the wing kinematics in the introduction and table; the table row shown is partially garbled in extraction.

### Claim 7 — VERIFIED

Basis: text only

The methods passage explicitly states the prescribed stroke amplitude of 75˚ and pitch amplitude of 45˚ for the wing kinematics, and the hovering (symmetric, normal) kinematics are described; the claim matches these values. The cited passages state the result.
- supports: “The stroke amplitude of ϕA = 75˚, pitch amplitude ψA = 45˚, and flapping frequency of f = 0.125 Hz were fixed.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 4 · methods · sentence p4.s26]
- related passage (not independent): “normal hovering kinematics were applied, in which the wing moved along a horizontal flapping stroke without any deviation from the stroke plane.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 4 · methods · sentence p4.s23]
- context: “where the instantaneous pitch angle is ψ = 45˚” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s8]
- issue: The claim uses 'symmetric' while the passages describe 'normal hovering kinematics' without the word symmetric explicitly; this is a minor terminology difference, and the introduction describes symmetric flapping only for prior work.

### Claim 8 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “In both SLE and STE cases, the values of CL and CD approach those for the far-field case with minimal surface effects.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s9]
- issue: The first reviewer's concerns are mostly about mean CL very near the free surface (peak at h/c=0.07, different SLE vs STE behavior). That concerns the cycle-averaged values, not the time-trace shapes the claim describes.
- issue: 'Normal hovering wing' is taken to mean the far-field case, which is a reasonable reading.
- issue: 2 quote(s) proposed by the model were not found verbatim and were discarded.

### Claim 9 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: No simulation or analysis code is available; `data/` contains only the CSV result tables (the authors' `Figshare_data_to_upload` folder). None of the 34 supplied table(s) holds its figures, and no passage of the paper other than its own sentence gives them.

- contradicts: “the peak values of CL and CD were observed to be reached before t/T = 0.25.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s11]
- related passage (not independent): “CL and CD values reach the maximum close to the midstroke,” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s8]
- context: “Beyond t/T = 0.25, the wing decelerates and hence, both CL and CD also start decreasing,” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s10]
- issue: p7.s11 says peaks occur before t/T = 0.25, not at it
- issue: p7.s8 says only 'close to the midstroke', so no exact peak time is reported
- issue: No table or figure data pins down the peak time; this is a wording discrepancy rather than a clear numeric contradiction

### Claim 10 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** No result, table or data of the paper reports it apart from the sentence that states it.

- related passage (not independent): “Thus, the peak CL is observed with a clearance of h=c ¼ 0:07.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s6]
- context: “This might be because, in this case, the leading edge is further away from the surface, having reduced influence from the mirroring effects than in the SLE case.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s8]
- issue: Claim is restricted to the SLE arrangement; evidence is from the paper's own measurements, which is appropriate.
- issue: 1 quote(s) proposed by the model were not found verbatim and were discarded.
- issue: Numbers not found in the cited evidence: 0.07

### Claim 11 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: No simulation or analysis code is available; `data/` contains only the CSV result tables (the authors' `Figshare_data_to_upload` folder). None of the 34 supplied table(s) holds its figures, and no passage of the paper other than its own sentence gives them.

- related passage (not independent): “Thus, the peak CL is observed with a clearance of h=c ¼ 0:07.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s6]
- context: “In the STE case, however, a monotonic decrease in CL is observed.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s7]
- issue: The first reviewer's concern about the SLE drag trend is minor, because the claim does not assert a drag peak.
- issue: 1 quote(s) proposed by the model were not found verbatim and were discarded.

### Claim 12 — CANNOT BE ASSESSED

Basis: text only

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: No simulation or analysis code is available; `data/` contains only the CSV result tables (the authors' `Figshare_data_to_upload` folder). The supplied data do not hold what it needs: The tables hold CL and CD time series for many files named by a numeric code (000 to 222), but nothing in the headers says what each code means physically (ground clearance or height ratio), which file is the 'closest to the surface' case, or which file is the….

- related passage (not independent): “the experiments show enhancements in the lift and drag forces acting on the wing when it moves closer to the surface in both arrangements.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 3 · introduction · sentence p3.s10]
- context: “However, the overall change in the peak values is approximately 50%, which is significant.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s19]
- issue: The 50% may refer to a different quantity (peak values, one condition) than the claim's overall aerodynamic forces. Since 60% is a maximum, other conditions might reach it, but the passages do not show that.

### Claim 13 — VERIFIED

Basis: text only

The results text directly reports that CL and CD peak near midstroke at a 45° pitch angle with near-maximum stroke velocity, and p7.s15 and p7.s10 corroborate the midstroke timing. The claim is a restatement of p7.s8, so the match is direct. The cited passages state the result.
- reports (the claim's own sentence): “CL and CD values reach the maximum close to the midstroke, where the instantaneous pitch angle is ψ = 45˚ and the flapping stroke velocity approaches the maximum.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s8]
- supports: “Thus, CL is expected to reach its peak at the midstroke when _ is maximum and α = 45˚, as has been observed in the current case.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s15]
- context: “Beyond t/T = 0.25, the wing decelerates and hence, both CL and CD also start decreasing, as expected.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s10]
- issue: p7.s8 says the stroke velocity 'approaches' its maximum, while the claim says it 'is' maximum; this is a minor strengthening.
- issue: p7.s15 contains a garbled symbol where the angular velocity should be, so the exact variable is inferred.

### Claim 14 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: No simulation or analysis code is available; `data/` contains only the CSV result tables (the authors' `Figshare_data_to_upload` folder). None of the 34 supplied table(s) holds its figures, and no passage of the paper other than its own sentence gives them.

- reports (the claim's own sentence): “Note that the peak values of CL and CD were observed to be reached before t/T = 0.25.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s11]
- related passage (not independent): “Beyond t/T = 0.25, the wing decelerates and hence, both CL and CD also start decreasing, as expected.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s10]
- context: “CL and CD values reach the maximum close to the midstroke,” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s8]

### Claim 15 — CANNOT BE ASSESSED

Basis: text only · text check: the passages state the claim

**The paper states this; the tool found nothing independent in the paper or its data to check it against.**

**Why it cannot be assessed:** What it rests on is not among the supplied files: No simulation or analysis code is available; `data/` contains only the CSV result tables (the authors' `Figshare_data_to_upload` folder). The supplied data do not hold what it needs: The claim is qualitative. It states that lift and drag decrease as h/c increases and that high-h/c time traces approach the h/c = 2.22 traces, but it gives no number that a computation could reproduce. Any RESULT would be my own construction rather than a valu….

- reports (the claim's own sentence): “In both SLE and STE arrangements, as the wing moves away from the surface, indicated by an increase in h=c, the values of CL and CD start to decrease.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s17]
- reports (the claim's own sentence): “At higher h=c, they appear to approach the time traces obtained at h=c ¼ 2:22 with only minimal changes.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s18]
- related passage (not independent): “In both SLE and STE cases, the values of CL and CD approach those for the far-field case with minimal surface effects.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 9 · results · sentence p9.s9]
- context: “However, the overall change in the peak values is approximately 50%, which is significant.” [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s19]
- issue: p7.s19 reports a ~50% change in peak values as significant, which sits uneasily with 'only minimal changes' if read as applying to all h/c; the claim is best read as applying only to the high-h/c regime.
- issue: The 'decrease' trend is stated for both SLE and STE, but p9.s7 notes a monotonic decrease in CL for STE only, so CD behaviour across arrangements is less explicitly characterised.
- issue: Numbers not found in the cited evidence: 2.22

## Data and code check

**Files read:** data/Figshare_data_to_upload/SLE_data_100hByC_000.csv, data/Figshare_data_to_upload/SLE_data_100hByC_007.csv, data/Figshare_data_to_upload/SLE_data_100hByC_011.csv, data/Figshare_data_to_upload/SLE_data_100hByC_022.csv, data/Figshare_data_to_upload/SLE_data_100hByC_033.csv, data/Figshare_data_to_upload/SLE_data_100hByC_044.csv, data/Figshare_data_to_upload/SLE_data_100hByC_055.csv, data/Figshare_data_to_upload/SLE_data_100hByC_067.csv, data/Figshare_data_to_upload/SLE_data_100hByC_078.csv, data/Figshare_data_to_upload/SLE_data_100hByC_089.csv, data/Figshare_data_to_upload/SLE_data_100hByC_100.csv, data/Figshare_data_to_upload/SLE_data_100hByC_111.csv, data/Figshare_data_to_upload/SLE_data_100hByC_133.csv, data/Figshare_data_to_upload/SLE_data_100hByC_155.csv, data/Figshare_data_to_upload/SLE_data_100hByC_177.csv, data/Figshare_data_to_upload/SLE_data_100hByC_200.csv, data/Figshare_data_to_upload/SLE_data_100hByC_222.csv, data/Figshare_data_to_upload/STE_data_100hByC_000.csv, data/Figshare_data_to_upload/STE_data_100hByC_007.csv, data/Figshare_data_to_upload/STE_data_100hByC_011.csv, data/Figshare_data_to_upload/STE_data_100hByC_022.csv, data/Figshare_data_to_upload/STE_data_100hByC_033.csv, data/Figshare_data_to_upload/STE_data_100hByC_044.csv, data/Figshare_data_to_upload/STE_data_100hByC_055.csv, data/Figshare_data_to_upload/STE_data_100hByC_067.csv, data/Figshare_data_to_upload/STE_data_100hByC_078.csv, data/Figshare_data_to_upload/STE_data_100hByC_089.csv, data/Figshare_data_to_upload/STE_data_100hByC_100.csv, data/Figshare_data_to_upload/STE_data_100hByC_111.csv, data/Figshare_data_to_upload/STE_data_100hByC_133.csv, data/Figshare_data_to_upload/STE_data_100hByC_155.csv, data/Figshare_data_to_upload/STE_data_100hByC_177.csv, data/Figshare_data_to_upload/STE_data_100hByC_200.csv, data/Figshare_data_to_upload/STE_data_100hByC_222.csv

**Verified**

- nothing could be recomputed from the material provided

**Analyses redone from the data**

- claim 1: not redone — the tool could not compute this claim's figure from the data files
- claim 2: not redone — the tool could not compute this claim's figure from the data files
- claim 3: not redone — the tool could not compute this claim's figure from the data files
- claim 6: not redone — the tool could not compute this claim's figure from the data files
- claim 7: not redone — the tool could not compute this claim's figure from the data files
- claim 9: not reproduced by the tool — its code gave t/T at which the instantaneous lift coefficient CL peaks (first SLE case; the claim also needs CD to peak at the same t/T, which is not checked here) = 0.15 from data/Figshare_data_to_upload/SLE_data_100hByC_000.csv, the paper reports 0.25; the code may compute another quantity or subset, so this is not counted against the paper
- claim 10: not redone — the tool could not compute this claim's figure from the data files
- claim 12: not redone — the tool could not compute this claim's figure from the data files
- claim 13: not reproduced by the tool — its code gave instantaneous pitch angle Phi_deg (degrees) at the time of maximum CL in one SLE case; the claim's midstroke pitch of 45 degrees is checked against this = 37.75 from data/Figshare_data_to_upload/SLE_data_100hByC_000.csv, the paper reports 45; the code may compute another quantity or subset, so this is not counted against the paper
- claim 14: not redone — the tool could not compute this claim's figure from the data files
- claim 15: not redone — the tool could not compute this claim's figure from the data files

**Failed**

- none

**Could not be run**

- nothing

## Reporting gaps

**Documented problems**

- none found

**Missing information**

- Claim 3: Numbers not found in the cited evidence: 0.07 [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 1 · abstract · sentence p1.s14]
- Claim 10: Numbers not found in the cited evidence: 0.07 [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 10 · conclusion · sentence p10.s4]
- Claim 15: Numbers not found in the cited evidence: 2.22 [09_Bhat_2024_Flapping_Wings_Water_Surface · paper.pdf · p. 7 · results · sentence p7.s17]
- Not in the supplied folder (its README): Not available: No simulation or analysis code is available; `data/` contains only the CSV result tables (the authors' `Figshare_data_to_upload` folder). [09_Bhat_2024_Flapping_Wings_Water_Surface · README.md, line 10]
- data/Figshare_data_to_upload/SLE_data_100hByC_000.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_000.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_000.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_007.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_007.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_007.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_011.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_011.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_011.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_022.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_022.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_022.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_033.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_033.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_033.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_044.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_044.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_044.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_055.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_055.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_055.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_067.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_067.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_067.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_078.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_078.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_078.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_089.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_089.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_089.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_100.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_100.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_100.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_111.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_111.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_111.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_133.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_133.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_133.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_155.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_155.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_155.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_177.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_177.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_177.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_200.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_200.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_200.csv]
- data/Figshare_data_to_upload/SLE_data_100hByC_222.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/SLE_data_100hByC_222.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/SLE_data_100hByC_222.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_000.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_000.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_000.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_007.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_007.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_007.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_011.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_011.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_011.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_022.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_022.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_022.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_033.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_033.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_033.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_044.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_044.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_044.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_055.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_055.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_055.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_067.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_067.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_067.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_078.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_078.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_078.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_089.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_089.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_089.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_100.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_100.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_100.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_111.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_111.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_111.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_133.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_133.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_133.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_155.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_155.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_155.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_177.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_177.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_177.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_200.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_200.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_200.csv]
- data/Figshare_data_to_upload/STE_data_100hByC_222.csv was extracted from the paper itself (Simulation datasets of force coefficients for flapping wings near the water surface (PLOS S1 Dataset). Extracted from the zip archive; inner path: Figshare_data_to_upload/STE_data_100hByC_222.csv.): agreement with it confirms the transcription, not an independent analysis. [09_Bhat_2024_Flapping_Wings_Water_Surface · sources.csv · data/Figshare_data_to_upload/STE_data_100hByC_222.csv]

## Questions for the authors

1. For Claim 2, what statistical test supports the claim that mean lift and drag decreased 'significantly' with distance from the surface, and what are the p-values or confidence intervals for the upright and inverted cases?
2. For Claims 2 and 12, the 'up to 60%' figure is reported alongside a 50% change elsewhere; which specific quantity, orientation, and h/c pair does the 60% refer to, and does the 50% refer to peak values for a single condition?
3. For Claims 3 and 10, what is the magnitude of the slight decrease in mean lift coefficient very close to the surface relative to the h/c = 0.07 peak, and how is h/c = 0.07 determined given the measurement resolution?
4. For Claims 9 and 14, what is the exact normalized time at which the peak CL and CD occur, and is it reported from data, given that the text describes peaks both 'before' and 'close to' midstroke at t/T = 0.25?
5. For Claim 13, can you quantify the stroke velocity and angular velocity at the time of peak CL and CD to confirm they coincide with maximum stroke velocity rather than merely approaching it?
6. For Claims 5 and 15, does the monotonic decrease of CL and CD with h/c hold for both SLE and STE arrangements, and what data support the ground-effect comparison and the 'minimal changes' at h/c = 2.22?

## Recommendation

**Major revision** (confidence: low). Headline claim 2 is stated, but the tool found no independent passage or data cell that checks it: The mean lift and drag coefficients in both upright and inverted orientations decreased significantly (by up… 4 of 15 main claims VERIFIED, 0 CONTRADICTED, 11 CANNOT BE ASSESSED; 0 documented problem(s). Most claims (11 of 15) could not be checked by the tool: a limit of the check, not a fault found in the paper. The expert assessment finds that the conclusions follow only in part from the evidence (3 major concerns).

---

Citations re-opened in the source files: **71 of 71 confirmed**.
