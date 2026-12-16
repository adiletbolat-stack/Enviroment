# Stage 4 Readiness Report: AI Loss E2

**Historical pre-execution report (2025-12-15):** The NOT READY decision and statements that no respondent data had been analyzed describe the readiness assessment at that date. Stage 4/5 analysis was later executed under the observable-screening profile. Current results are in [Stage 4](empirical_revision/STAGE_4_EMPIRICAL_RESULTS.md) and [Stage 5](empirical_revision/STAGE_5_ROBUSTNESS_REPORT.md); external data-use, consent, provenance, privacy-basis, and institutional-ethics questions remain unresolved or unverified. No external approval is inferred.

**Date:** 2026-12-15  
**Decision:** methodology and engineering preparation completed; empirical execution is **NOT READY** and remains disabled. No respondent data were opened, downloaded, or analyzed. No protocol approval, preregistration, commit, or push was made.

## 1. Stage 3 implementation audit

The isolated `ai_loss_e2` path is separate from the historical student/marker pipeline. Fixture and benchmark runs use generated values and ignored `results/ai_loss_e2/` paths. Review covered item scoring, complete-pair estimands, repeated-measures reshaping, eligibility, bootstrap, Holm, source method, frequency model, privacy/provenance gates, result bundle, and execution-mode separation.

Verified defects corrected:

1. **Zero-variance t inference:** all-zero differences previously reported `t=0` and a point-valued t interval; constant nonzero differences also received a point-valued t interval. The implementation now leaves the undefined t statistic and t interval null. The all-zero p-value is explicitly identified as a convention. Constant nonzero paired bootstrap intervals remain degenerate at the constant observed difference.
2. **Outcome-specific missingness in source ANCOVA:** the Python port previously dropped a row if the *other* outcome was missing. It now uses complete cases for the modeled outcome, frequency and entity only, matching model-specific R `na.omit` behavior.
3. **Source factor/reference specification:** condition is explicitly treatment-coded with sorted levels and `aicomp` reference; Type-I term order remains frequency then entity. Coefficients, standard errors and residual df are included in the port output.
4. **Eligibility mismatch:** the preregistration specifies U.S. residence, while the visible R exclusion block does not apply that criterion. A separate custodian flag, `study_population_eligible`, was added. Both this and exact source-derived `ai_companion_eligible` must be documented before empirical eligibility can be trusted.
5. **Small-cell outputs:** the empirical result writer now blocks if a primary contrast or model sample is below provisional `k=10` and suppresses smaller audit counts as `<10`. This floor is not a privacy review and requires approval.
6. **Reproducibility metadata:** result bundles now record commit and dirty status where available, source/config/script fingerprint, Docker image ID, Python/packages, OS, CPU model/count, visible RAM and container limits. Git runs inside Docker with a per-command `safe.directory` setting. No global Git setting was changed.

The legacy `reports/tables.tex` synthetic RQ3 table remains explicitly watermarked; it contains no AI Loss result. Existing untracked audit reports were preserved.

## 2. Proposed methodology lock

The versioned protocol is `ai-loss-e2-protocol-v1.1`, still **draft**. The primary outcome is the two-item anticipated-mourning composite (both items required; 0-100 scale, no reverse scoring). The estimand is `D_ic = M_i,aicomp - M_ic`, for six two-sided comparisons: app, brand, game, voice assistant, pet and car. Report raw mean/median difference, sample SD, paired `d_z`, paired t statistic (`df=n-1`), two-sided raw p-value, marginal 95% t interval and 5,000 participant-resampled percentile 95% interval using seed 42. Holm adjusts the six p-values at family-wise alpha 0.05.

Wilcoxon signed-rank is a rank-based sensitivity (exact only with no zero/ties and `n<=50`, otherwise asymptotic with warnings retained). Friedman is a complete-block rank omnibus and is not a pairwise estimand. Frequency is exploratory: respondent-mean and condition-specific deviation in hours/week, participant-clustered standard errors, no causal interpretation. The source ANCOVA port is a separate unclustered Type-I long-row comparison, not primary inference. Alternative scoring/missingness rules are excluded unless justified and approved in advance. An ordinal mixed model is optional future work and is explicitly not implemented.

The proposed six-test correction is a transparent secondary-analysis choice; the preregistration specified ANCOVAs and post-hoc AI-versus-condition t-tests without this Holm family. The protocol has not been approved or preregistered on the researcher's behalf.

## 3. Independent correctness checks

The new [statistical verification record](AI_LOSS_E2_STATISTICAL_VERIFICATION.md) documents hand calculations and comparisons to SciPy/statsmodels for score construction, difference direction, mean/median, sample SD, `d_z`, paired t/p, t intervals, bootstrap percentile quantiles, Wilcoxon zeros/ties, complete-block Friedman, Holm adjustment, participant-level frequency decomposition, clustered covariance, and wide/long linkage. Tests cover all-zero and constant nonzero differences, insufficient pairs, all missing values, partial availability, duplicate participants, invalid/nonfinite scores/frequency, degenerate bootstrap results, and the empirical disclosure floor.

The final complete suite passed: `python -m pytest -q -rs` in Docker — **79 passed** (27.73 s), with no skips or warnings.

Statistical references use fabricated fixtures only. The `statsmodels` cluster covariance is independently re-evaluated on the constructed long table. The source ANCOVA test verifies outcome-specific complete-case counts; no empirical estimates are involved.

## 4. R reference parity

The R source was inspected statically at the public [E2 analysis script](https://github.com/Ethical-Intelligence-Lab/ai_loss/blob/main/e2_mourning/e2.R). The repository profile pins source commit `2559483e3b7a794abef25861eefcdf769ad9cec9`; the exact relationship between the currently viewed `main` content and that configured commit should be reconfirmed before Stage 5. The `ai-companion-markers` image has `/usr/bin/git` but no `Rscript`; no R installation was attempted. No respondent CSV was fetched or executed. The source-method label remains **“source-code-based Python port; not numerically verified against R.”** Python estimator checks do not constitute R parity or reproduction of reported empirical values.

Source review recorded the two-item averaging, seven-condition order, outcome-specific `aov` formula, untransformed hours/week covariate, Type-I term order, default treatment contrasts/reference category, source exclusions, complete-pair t-test intent, rank omnibus, and lack of p-value correction. It also identifies the R Shapiro-Wilk residual, Levene, frequency-by-entity slope-interaction diagnostics, Friedman, and eta-squared confidence intervals; the Python reference port does not implement those assumption/effect-size outputs. The R script's displayed `var.test` setting does not change a paired t-test. The pre-registration/source discrepancy about residence is unresolved and blocks use of the custodian eligibility field.

## 5. Expanded synthetic benchmark

The full requested matrix completed with no skipped cases: `n={100, 500, 1000, 5000}`, `B={1000, 5000, 10000}`, 20 warm-up calls per implementation and 100 balanced measured pairs per scenario. Both implementations used identical seed/index batches within each measured pair. Generation of the participant vector was excluded from the timed region; resampling-index generation is part of the timed bootstrap kernel. Memory was measured in separate subprocesses using process `ru_maxrss`, which includes NumPy-native allocations.

Values below are seconds converted to milliseconds; each latency cell is median (IQR; p95). Speedup is the median of paired sequential/vectorized time ratios with percentile bootstrap 95% CI over the 100 measured pairs.

| n | B | Sequential ms (IQR; p95) | Vectorized ms (IQR; p95) | Paired speedup (95% CI) |
|---:|---:|---:|---:|---:|
| 100 | 1,000 | 7.687 (2.650; 14.723) | 0.896 (0.509; 2.566) | 8.38 (8.05-8.86) |
| 100 | 5,000 | 40.371 (9.077; 60.832) | 4.114 (1.556; 7.305) | 10.08 (9.29-10.61) |
| 100 | 10,000 | 74.758 (25.790; 165.669) | 7.611 (3.526; 19.669) | 9.78 (9.55-10.05) |
| 500 | 1,000 | 8.857 (2.054; 14.329) | 2.772 (1.406; 4.919) | 3.16 (3.03-3.28) |
| 500 | 5,000 | 49.914 (11.028; 85.608) | 17.124 (6.688; 29.222) | 2.98 (2.82-3.15) |
| 500 | 10,000 | 95.762 (17.433; 164.277) | 32.211 (9.381; 71.084) | 3.11 (3.01-3.23) |
| 1,000 | 1,000 | 13.462 (2.857; 18.881) | 6.821 (2.554; 10.506) | 1.95 (1.85-2.09) |
| 1,000 | 5,000 | 67.276 (8.963; 85.800) | 37.269 (8.820; 55.924) | 1.84 (1.75-1.91) |
| 1,000 | 10,000 | 135.974 (18.823; 181.815) | 73.694 (11.326; 97.391) | 1.87 (1.82-1.91) |
| 5,000 | 1,000 | 51.215 (6.657; 71.549) | 49.191 (6.459; 64.968) | 1.04 (1.02-1.07) |
| 5,000 | 5,000 | 238.241 (26.999; 288.020) | 224.163 (33.581; 312.199) | 1.04 (1.01-1.07) |
| 5,000 | 10,000 | 449.949 (42.877; 548.257) | 419.693 (55.335; 540.261) | 1.07 (1.04-1.08) |

Numerical results were identical for every measured pair (`max_abs_equivalence_error = 0.0`). All 24 memory profiles succeeded. Absolute process peak RSS ranged 164.91-173.12 MiB; additional RSS above worker baseline ranged 21.02-29.25 MiB for sequential and 21.34-29.30 MiB for vectorized. At maximum workload, vectorized additional RSS was 29.30 MiB. Docker reported 8 visible CPUs, Intel Core i5-9300H, 7.68 GiB visible RAM, no cgroup CPU/RAM cap (`cpu.max=max`, `memory.max=max`), Python 3.11.9, image ID `sha256:a313c9c4769e2b894ab8fded6621a62b3ae9fafe283869add800286ce237bb3b`.

Speedup falls from roughly 8-10x at 100 participants to near parity at 5,000. The benchmark shows the vectorized advanced-indexing path approaching the sequential NumPy reduction cost as each batch gathers larger participant vectors; cache/memory-bandwidth pressure is a plausible explanation, not an isolated causal diagnosis. The existing 256-row bounded batches preserve the estimator exactly and keep measured additional RSS modest. No resample reduction or semantic change was made. These are fabricated-kernel timings only, not real survey runtime estimates. Full machine-readable values, including all RAM details, are under ignored `results/ai_loss_e2/benchmark/`.

## 6. Reproducibility and privacy gate

Benchmark bundle reports Git HEAD `eeadcbdb01bf772f4254b168ac01dabfe7d34673`, dirty working tree `true`, source fingerprint `ffed1e440e8405799525c3de6700a47a6d7ffd13fdb0faf1789b8672cc794756`, profile SHA-256 `f0db8c3d64b14b3137ae5ada0e24ff183147a3a8d736c33ac96d1b6bad41fa91`, protocol SHA-256 `4617159cabb92f2361aee8aff4f871069ed3a6fe9c2034d4600e34f207157c4a`, image ID, packages and environment. Dirty status is explicit; HEAD is not represented as the tested source revision. The fingerprint is the source/config identifier for the working tree.

The empirical CLI was invoked with nonexistent input/manifest paths. It exited with code 3 and `Repository profile remains draft/disabled` before either path was opened. This verifies the closed-by-default gate. The strict v1.1 schema rejects extras before record ingestion, and preflight requires source/protocol/authorization records, source commit, matching hash, privacy status and separate approvals. A manifest is consistency evidence, not proof of legal authority. The [readiness checklist](AI_LOSS_E2_EMPIRICAL_READINESS_CHECKLIST.md) and [custodian handoff](AI_LOSS_E2_DATA_CUSTODIAN_SPECIFICATION.md) enumerate external requirements.

## 7. IEEE paper readiness

The [methodology draft](../reports/ieee/ai_loss_e2_methodology_draft.tex) now contains a proposed title, gap, RQs, contributions, estimand, statistical plan, computational benchmark plan, architecture flow, planned tables/figures, limitations and data statement. E2 citations were added to the IEEE bibliography. The paper remains a methodology draft: empirical Results and Conclusion sections are pending; no fixture output is inserted as empirical evidence. The pre-registration plan difference and already-published central findings are explicitly acknowledged.

## 8. Exact requirements for Stage 5

Stage 5 must not begin empirical execution until a researcher approves protocol v1.1, the data owner documents lawful secondary-use authority, the privacy reviewer approves the release and `k=10` disclosure policy, and the custodian resolves U.S. residence and validates both eligibility flags. Then Stage 5 may run the documented gate in order: provenance, privacy/header, schema, eligibility/exclusion accounting, scoring, participant reshape, primary inference, sensitivities, source reference comparison, aggregate disclosure, figures/tables, and reviewed IEEE artifacts. Capture checksum before/after, Git HEAD/dirty flag/fingerprint, exact Docker image, package/hardware/memory metadata and seeds. Any small primary contrast blocks report generation. R parity remains a separate optional validation; no empirical reproduction may be claimed without it.
