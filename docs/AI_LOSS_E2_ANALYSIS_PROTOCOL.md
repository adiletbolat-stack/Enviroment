# AI Loss E2 Secondary Analysis Protocol

**Protocol version:** `ai-loss-e2-protocol-v1.1`  
**Status:** draft for researcher approval; not approved and not preregistered. Empirical execution remains disabled.

This is a proposed secondary analysis of Study 2's anticipated-mourning survey. It is not a clinical grief, emotional dependence, or isolation measure. The paper and preregistration are linked from the [implementation report](AI_LOSS_E2_IMPLEMENTATION_REPORT.md).

## Research questions and estimands

**Primary RQ.** Among eligible respondents, what is the mean within-participant difference in anticipated mourning between the AI companion and each of six non-AI entity conditions?

For respondent `i` and entity condition `c`, let `M_ic` be the mean of the two mourning items when both are observed. Define `D_ic = M_i,aicomp - M_ic` and `Delta_c = E(D_ic)`. The raw-scale estimand is in 0-100 response points. The paired standardized effect is `d_z = mean(D_c) / SD(D_c)`, where `SD` uses the sample denominator (`n-1`). Positive differences mean greater anticipated mourning for the AI-companion condition.

The six confirmatory contrasts are AI companion versus favorite app, brand, game, voice assistant, pet, and car. Each is two-sided. The original preregistration specified ANCOVAs and post-hoc AI-versus-other t-tests; the six-test family with Holm correction below is a proposed secondary-analysis specification and must not be described as preregistered.

## Primary analysis

- Complete paired participants are used separately for each contrast; report each paired `n`.
- Report mean and median paired difference, sample SD, `d_z`, paired t statistic with `df=n-1`, two-sided p-value, and a marginal 95% Student-t interval for the mean difference.
- Calculate the 95% percentile interval from 5,000 participant-level bootstrap resamples. Resample respondents (the unit), preserving paired condition values. Fixed seed: 42.
- Apply Holm adjustment across the six primary mourning p-values; family-wise alpha is 0.05. The six marginal t intervals are not simultaneous intervals.
- A contrast with fewer than two finite pairs is not estimable. Keep it in the six-member family with `p=1` solely for the Holm calculation, and suppress its adjusted inferential result. For all-zero paired differences, report mean/median/SD as zero, `d_z` and t statistic/interval as undefined, and use explicit `p=1` convention. For constant nonzero differences, report `d_z`, t statistic, t p-value, and t interval as undefined; the bootstrap interval is the degenerate observed difference. Never replace undefined statistics with zeros.

## Sensitivity and exploratory analyses

**Wilcoxon signed-rank.** Apply to the same complete pair differences, two-sided, SciPy's `zero_method="wilcox"` and `correction=False`. Use exact calculation only when there are no zero differences, no tied nonzero absolute differences and `n <= 50`; otherwise use the normal approximation. Preserve SciPy approximation warnings in the result. It is a rank-based test; a location-shift interpretation requires a suitably symmetric difference distribution. It does not estimate the raw-scale mean difference.

**Friedman.** Apply an omnibus complete-block test to respondents with all seven mourning composites. It tests rank differences across entity conditions and does not identify pairwise effects. Report complete-block `n`, chi-square with six degrees of freedom and p-value. With fewer than two complete blocks, it is not estimable; all-tied blocks have chi-square zero and explicit `p=1` convention. This is not the primary estimand.

**Frequency exploration.** Source-reported hours/week are modeled as a within/between decomposition. For respondent `i`, `Fbar_i` is the mean observed frequency across conditions and `Fwithin_ic = F_ic-Fbar_i`. Fit `mourning_ic ~ condition + Fbar_i + Fwithin_ic` and use participant-clustered covariance with a cluster-based t reference using `df=G-1` for `G` participants. This is an observational association, not a causal effect. Report the two coefficients, cluster-robust SEs, 95% intervals, p-values, number of respondents and long rows. It is exploratory and not part of the primary Holm family.

**Source reference method.** The audited R script fits separate ordinary long-row Type-I ANCOVAs with frequency entered before entity. This reference port uses the same order and treatment factor reference `aicomp`, with complete cases on the modeled outcome and frequency. It does not model respondent clustering and is not the proposed primary inferential method. R/Python numerical parity has not been established.

Alternative scoring or missingness rules are not part of this protocol. Both items are required per composite, item responses must lie in 0-100, and missing items are not imputed. Any justified alternative must be specified and approved before outcome access.

## Instrument and source-code verification

The source maps seven conditions: `aicomp`, `app`, `brand`, `game`, `voice`, `pet`, `car`. Mourning items are `mourn_{1,2}_{condition}_1`; disappointment items are `disap_{1,2}_{condition}_1`; frequency is `freq_{condition}`. The two-item score is the arithmetic mean and no reversal is specified. Preregistration item wording: mourning, "I would mourn the loss of my [entity]" and "Life would have less meaning for me due to the loss of my [entity]"; disappointment, "I would be disappointed" and "I would feel frustrated." The 100-point anchors are Strongly Disagree and Strongly Agree. The preregistration says disappointment is asked first; the two mourning questions are randomly ordered. The paper reports randomized entity order. The supplied analysis schema has no order fields, so order effects cannot be re-estimated.

The R exclusion sequence is `Finished == 1`; both attention checks equal 2; reCAPTCHA score greater than 0.5; duplicate flag not equal to the string `true`; and comprehension check equal to 1. The script then derives app-name regex flags and excludes a specified list of general assistants/non-companion entries. The app-name free text and administrative identifiers are not accepted by the Python adapter. An authorized custodian must provide a binary `ai_companion_eligible` based on the exact audited source predicate and document the derivation. Separately, the preregistration specifies U.S. residence, but the visible R exclusion block does not implement that criterion. The custodian must resolve this discrepancy and provide `study_population_eligible`, without releasing the underlying residence value. Neither flag's derivation is verified yet, so empirical mode remains blocked.

Source code applies the formula `aov(outcome ~ frequency + entity)` on long rows without respondent strata or cluster covariance. Source `t.test(..., paired=TRUE)` compares AI with each entity; the proposed protocol adds a prespecified Holm family. Source R output was not run. A source-code port is not empirical reproduction.

## Multiplicity, deviations and validity limits

Only the six primary mourning tests form the primary family. Disappointment may be summarized descriptively; if inferential disappointment contrasts are later retained, they form a separately approved six-test family. Frequency terms remain exploratory and separate. The original preregistration lists a target of 200 and a U.S. residence criterion; source-code and preregistration differences must be reviewed with the custodian/researcher and documented before execution.

The measure records hypothetical anticipated responses, not observed bereavement. The two-item composites have limited breadth. The sample is self-selected and is not assumed representative. Randomized presentation order cannot be reanalyzed from the available schema. The project contribution should be framed as a transparent participant-aware secondary analysis and estimator-sensitivity audit, not as novel discovery of the original finding.

## Approval record

Before empirical execution, the researcher must approve this exact protocol version, the six-test family, missingness and exclusion rules, population/companion eligibility derivation, source-method comparison, disclosure threshold, and interpretation. No approval or preregistration is represented by this document. The profile remains `draft` and `empirical_execution_enabled: false` until separate human governance actions are completed.

## Source references

- [Published paper, Nature Human Behaviour](https://doi.org/10.1038/s41562-026-02569-3)
- [Study preregistration #199,522](https://aspredicted.org/z9pb-wym7.pdf)
- [Public E2 R analysis script](https://github.com/Ethical-Intelligence-Lab/ai_loss/blob/main/e2_mourning/e2.R) (the profile pins commit `2559483e3b7a794abef25861eefcdf769ad9cec9`; reconfirm exact content parity before Stage 5)
