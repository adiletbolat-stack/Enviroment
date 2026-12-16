# Statistical Analysis Plan

**Study:** Anticipated Mourning of AI Companion Loss: A Bootstrap-Based Secondary Analysis  
**Version:** `ai-loss-e2-protocol-v1.2`  
**Status at protocol freeze:** Researcher-approved and frozen in code/configuration before outcome inspection. At that point, no empirical hypotheses had yet been tested. Licensing, consent compatibility, provenance, and institutional ethics questions remain unresolved; no applicable prohibition has been identified in the reviewed project materials.

**Execution status (2026-12-16):** The frozen plan was executed as documented in [Stage 4 empirical results](STAGE_4_EMPIRICAL_RESULTS.md) and [Stage 5 robustness report](STAGE_5_ROBUSTNESS_REPORT.md), with curated aggregate artifacts under `evidence/empirical/`. This retrospective status note records execution; it does not imply that decisions made after outcome analysis were preregistered. The repository owner subsequently reported successful Docker build, retained-suite, evidence-consistency, and figure-regeneration validation; see the [final reproducibility audit](../FINAL_REPRODUCIBILITY_AUDIT.md). Those checks do not establish a fresh full respondent-level reproduction or independent public-repository verification.

The researcher accepted the observable-screening cohort and this plan on 2026-12-16. This acceptance locks the methodological decisions below; it is not an institutional determination or data-use permission. The researcher reports instructor confirmation that this type of secondary analysis is suitable for the course. The exact upstream revision remains a documented provenance limitation; the immutable local-file SHA-256 is recorded for reproducibility.

## Primary estimands

For each of seven conditions, the score is the arithmetic mean of its two anticipated-mourning items, provided both are present, numeric, and within [0,100]. Zero is valid. A missing or invalid item does not become zero; no one-item composite, reverse scoring, clipping, or imputation is allowed. The six estimands are the mean complete-pair differences `aicomp - app`, `aicomp - brand`, `aicomp - game`, `aicomp - voice`, `aicomp - pet`, and `aicomp - car`. Report each valid paired `n` independently.

## Primary inference

The independent resampling unit is the participant. For each contrast, resample its valid paired differences with replacement, retaining the observed paired sample size, and calculate 5,000 means. Use the 2.5th and 97.5th percentiles for a marginal 95% percentile interval. The bounded batch size is 256, the seed is 42, and the vectorized kernel is primary; the sequential implementation is the reference. For a given index batch both implementations must agree to numerical tolerance. Resampling contrast samples separately does not produce simultaneous intervals.

Use a two-sided paired t-test as the reference test, including the mean difference, standard error, statistic, degrees of freedom, raw p-value, and parametric 95% interval where defined. Apply Holm correction once to the six-test primary family at α=.05. Cohen's `dz` is the mean paired difference divided by the sample standard deviation of the paired differences; it is distinct from independent-groups Cohen's `d`. For constant differences, the standard error is correctly reported as zero, while the t-statistic, p-value, parametric interval, and `dz` are undefined and remain null. A p=1 placeholder may be used internally for the Holm family calculation only; no p-value or adjusted decision is reported for an unestimable contrast. Do not fabricate finite statistics for constant differences.

## Descriptive and measurement summaries

For each condition report valid `n`, missing `n`, mean, median, sample SD, IQR, minimum, maximum, and percentile bootstrap interval when disclosure review allows. For each contrast report complete-pair `n`, mean/median/SD of differences, percentile and paired-t intervals, `dz`, and raw/Holm-adjusted p-values. Report two-item inter-item Pearson correlation and Spearman–Brown reliability as descriptive measurement diagnostics only, with explicit undefined statuses for fewer than two complete pairs or constant items. Reliability is not construct validation.

## Missingness and validation

Require strict numeric conversion and the configured 0–100 range. Malformed or out-of-range outcome values fail fast with a field-only error; their source values are never echoed. Valid item-level missingness is retained and counted separately in aggregate quality summaries. No automatic coercion into valid scores, clipping, arbitrary outlier removal, or imputation is allowed. Primary contrasts use their own complete pairs. A separate sensitivity comparison uses only participants with all seven condition scores and states that its effective population may differ.

## Robustness analyses

1. **Bootstrap Monte Carlo stability:** B ∈ {1,000, 5,000, 10,000}; compare endpoint changes and interval widths.
2. **Seed sensitivity:** fixed seeds {42, 123, 2026}, not selected after seeing outcomes.
3. **Uncertainty method:** percentile participant bootstrap versus paired-t interval; optional BCa only after validated implementation.
4. **Rank-based sensitivity:** Wilcoxon signed-rank and a Friedman omnibus on complete seven-condition blocks. These do not estimate the primary mean difference; document their assumptions and interpretation.
5. **Missing-data strategy:** contrast-specific complete pairs versus complete seven-condition blocks, with sample sizes and estimates.
6. **Sample selection:** alternative profiles only with documented methodological justification; never choose based on significance. The observable-screening cohort uses only source fields available in the supplied CSV and explicitly leaves residence and AI-companion eligibility unresolved. It is not the preregistered eligible sample. The verified-original-eligibility profile remains a separate optional profile requiring custodian-verified flags. Residence is not present in the source and cannot be invented.
7. **Implementation equivalence:** compare sequential and vectorized kernels using identical participant resampling indices; report this separately from empirical statistical robustness.

## Assumptions and edge cases

The paired design assumes independent participants and preserves all within-participant pairing. The paired-t reference additionally relies on the participant-level difference distribution being sufficiently well behaved for mean-based t inference, especially at small sample sizes; the bootstrap interval is reported as a complementary uncertainty estimator, not an automatic remedy for dependence or selection bias. Wilcoxon is supplementary rank/location-shift inference and requires its own symmetry/measurement assumptions; Friedman requires complete seven-condition blocks and independent blocks. Fewer than two valid observations is unestimable. Constant differences yield SE=0 but undefined t, p, parametric interval, and Cohen's `dz`; the row remains explicitly unestimable for the primary t test. Invalid item values fail fast; valid missing values remain missing.

## Configuration and interpretation

The versioned configuration is `configs/profiles/ai_loss_e2.yaml`. It is the source for seed, replicates, batch size, confidence level, α, contrast family, and sensitivity settings. Report original 0–100 points first; standardized effects and rank-based results are supplementary. Interpret estimates as associations in a selected survey cohort, not causal effects or population prevalence. Technical execution checks the frozen protocol, schema, cohort profile, and exact input hash. External questions remain separately recorded unless evidence resolves them or an applicable restriction is identified.

## Aggregate disclosure

Do not export participant keys, rows, or participant-level arrays. The repository applies a project-level minimum-cell `k=10` safeguard before result publication; this is a technical safeguard, not an identified external policy or institutional privacy determination. Review counts, extrema, tables, figures, logs, and metadata for disclosure risk before release.
