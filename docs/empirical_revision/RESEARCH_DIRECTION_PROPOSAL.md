# Research Direction Proposal — Stage 1

**Status:** provisional; requires researcher and instructor approval. No empirical results or hypothesis tests were generated.

## Proposed title

**A Reproducible Bootstrap and Robustness Audit of Anticipated Mourning in AI Loss E2**

This title describes a secondary-analysis/methods audit and does not imply that the original comparison is undiscovered. The source E2 already examined anticipated mourning across the same seven entities.

## Problem and defensible gap

The original E2 comparison is published, and its analysis code includes paired t-tests and several robustness checks. A defensible contribution is narrower: transparently reproduce the six paired contrasts from an eligible release, add participant-level bootstrap uncertainty intervals for the raw mean differences, and assess whether conclusions are sensitive to a documented eligibility discrepancy and dependence-aware analysis choices. This is a reproduction plus methodological extension/robustness assessment, not a novel claim that AI companion users mourn more than other entities.

There is a specific audit reason to consider such a reanalysis: the public script includes a frequency ANCOVA on long-form repeated rows without a participant term, and `cohen.d(x,y)` is called with the package’s default `paired=FALSE`. The preregistration specifies U.S. residency while the visible script has no explicit residency filter and the local dataset schema has no location field. These are source-implementation questions, not proof that the published results are invalid; the full paper, supplement and preprocessing script must be checked first.

## Recommended research questions

1. **RQ1 — Reproduction and uncertainty:** Among participants who meet a custodian-verified and approved E2 eligibility rule, what are the six within-participant mean differences in anticipated mourning between the AI-companion condition and each preregistered comparison entity, and how do participant-bootstrap intervals compare with the published intervals?
2. **RQ2 — Robustness:** Are the direction and magnitude of those six estimates stable under the verified original screening/scoring procedure and prespecified participant-preserving alternatives, including an independently resolved U.S.-residence criterion and appropriate dependence-aware inference?

Do not retain a usage-characteristics RQ as a primary question: the preregistration already makes hours/week an ANCOVA covariate and the code contains companion/user-characteristic analyses. Reconsider only after reviewing the full final supplement and identifying an uncovered estimand. No separate causal claim is justified by these observational variables.

## Estimands and candidate hypotheses

For participant `i` and entity `c`, define each condition score only when both source items are present, using the source arithmetic mean `M_ic = (Y_ic1 + Y_ic2)/2`. Define `D_ic = M_i,aicomp - M_i,c`; the target for each of six comparisons is the population mean paired difference `E(D_ic)` in 0–100 response points. Positive values mean higher anticipated mourning for the AI-companion condition.

The preregistration’s primary expectation is greater anticipated mourning for AI companion than for other nonliving entities. The plan's post-hoc tests are described as t-tests; the visible script performs two-sided paired t-tests. The new project should not add directional or alternative hypotheses until the exact protocol and analysis family are approved. A bootstrap interval is an uncertainty method, not a new hypothesis.

## Preliminary analysis method (not approved for execution)

- **Primary summaries:** for each condition and contrast, disclose approved aggregate paired `n`, missingness, mean/SD, median and raw mean difference. Never expose small cells or participant rows.
- **Primary estimator:** mean of the participant-level paired differences, complete pairs per contrast.
- **Primary uncertainty:** percentile/bootstrap interval resampling participants, preserving the pair. For joint claims across six comparisons, either control the family in advance (e.g. Holm for p-values) or use a suitable simultaneous interval procedure; do not describe six marginal intervals as simultaneous.
- **Reference comparison:** paired t-test and published estimate/interval, after reproducing exact scoring and sample criteria. Define the standardized effect explicitly. Do not copy `cohen.d(x,y)` as paired d without verifying the published definition.
- **Supplementary:** Wilcoxon signed-rank for symmetric location-shift sensitivity (not a mean estimator); Friedman for a complete-seven-condition rank omnibus (not six pairwise mean differences); descriptive completeness/missingness. Any frequency model is exploratory, explicitly noncausal, and must cluster/represent repeated measures by participant.
- **Missing data:** no imputation in Stage 1. Preserve item-level missingness; use both items for a composite and complete pairs for a contrast. Report denominators per contrast under an approved disclosure threshold.
- **Multiplicity:** determine the hypothesis family before outcome inspection. The preregistration does not establish the proposed project’s exact family or correction rule; the existing local Holm proposal is not a registered plan.

## Scope and limitations

The outcome is anticipated response to a hypothetical loss scenario, not observed loss, clinical bereavement, a grief diagnosis, dependence, loneliness, or social isolation. The data are observational survey responses from a selected online community and are subject to selection, measurement, recall and generalizability limits. The data may include incomplete responses and uncertain eligibility. Reproducing an estimate does not validate the construct or establish population prevalence. Bootstrap agreement does not establish inferential validity.

## Why this direction

It preserves the real-data requirement without pretending that the original E2 comparison is new, uses the existing participant-level bootstrap as a statistical instrument, and narrows the paper to one outcome family plus a transparent robustness question. If licensing, data privacy, U.S. eligibility or institutional review cannot be resolved, the direction remains a proposal and no empirical analysis proceeds.

## Approvals needed

- Instructor approval for changing the finalized computational paper back to the original E2 survey topic.
- Researcher approval of the exact title, estimands, hypothesis family, and analysis choices.
- Institutional ethics determination and data-use/right-to-use documentation for the exact release.
- Custodian resolution of the residence filter, source-version match, and an allowlisted release.

## Sources

- [Nature Human Behaviour article](https://doi.org/10.1038/s41562-026-02569-3)
- [AsPredicted #199522](https://aspredicted.org/z9pb-wym7.pdf)
- [Public E2 analysis script](https://github.com/Ethical-Intelligence-Lab/ai_loss/blob/main/e2_mourning/e2.R)
- [effsize default arguments](https://cran.r-project.org/web/packages/effsize/refman/effsize.html)
- [Current project protocol draft](../AI_LOSS_E2_ANALYSIS_PROTOCOL.md)
