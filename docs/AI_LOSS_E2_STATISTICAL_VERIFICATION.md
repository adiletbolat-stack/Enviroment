# AI Loss E2 Statistical Verification

**Scope:** fabricated fixtures and code-level references only. No respondent records or published empirical values were loaded. Python and pytest checks use Docker image `ai-companion-markers`.

## Estimator audit and independent references

| Component | Independent verification | Degenerate / missing behavior |
|---|---|---|
| Two-item score | Hand-calculated fixture values; source expression is `(item1+item2)/2`. | One missing item leaves score missing; nonfinite or out-of-range values reject. |
| Paired contrast | Hand direction check and SciPy `ttest_rel`; `D = AI - comparison`. | Pairwise finite complete cases; `<2` pairs unestimable. |
| SD and `d_z` | Compared with NumPy sample SD (`ddof=1`) and direct ratio. | SD zero => `d_z` null. |
| Paired t and CI | Compared with SciPy paired t and direct Student-t interval formula. | Constant differences => t and t interval null. All-zero uses explicit p=1 convention, not a fake t=0. |
| Wilcoxon | Compared with SciPy using two-sided, Wilcox zero removal, no continuity correction. Exact only when there are no zeros/ties and `n<=50`; otherwise use asymptotic approximation, preserving SciPy warnings. Includes mixed zero/ties. | All-zero difference vector => p=1 convention; other zero/tie behavior follows the stated SciPy call. |
| Bootstrap | Same participant index batches compared sequential vs bounded-batch vectorized to tolerance `1e-12`; percentile limits independently checked on a fixed estimate vector. | Requires at least 2 finite pairs and 5,000+ resamples for inference; constant nonzero differences produce a degenerate observed bootstrap interval. |
| Friedman | Complete-block count and all-tied behavior tested; partial rows excluded. | Fewer than 2 complete blocks unestimable; all tied blocks report chi-square 0, p=1 convention. |
| Holm | Adjusted values compared with a hand-calculated three-test example. | Six planned tests retained; unestimable p=1 used only in adjustment and no adjusted result attributed to that comparison. |
| Frequency decomposition | Within-participant deviations independently centered to zero per participant; coefficient/clustered SE compared with statsmodels cluster covariance. Uses cluster-based t reference with `df = number of participants - 1`. | Association only; missing rows are omitted, participant remains cluster unit. Rank-deficient or constant-outcome models are explicitly unestimable. |
| Reshape / linkage | Wide-long roundtrip and unique participant-condition checks. | Duplicate participant keys and duplicate long pairs rejected; absent conditions are restored as missing. |

The disclosure-control tests verify small-cell suppression and a fail-closed rule when any mourning/disappointment contrast, complete-block Friedman sample or model sample is below the provisional minimum of 10. That threshold requires human privacy-review approval before empirical mode.

## Verified source-analysis specification

The pinned R source uses two-item arithmetic means for mourning/disappointment, weekly frequency as recorded, `factor(entity_type)` and a long-row `aov(outcome ~ frequency + entity)` with frequency entered first. Under R's default treatment contrasts and sorted entity levels, `aicomp` is the reference. `aov` applies model-specific `na.omit` to response, frequency and entity. The source separately reports model ANOVA/F output and eta-squared, checks assumptions, runs a Friedman test, then runs AI-versus-each paired t-tests. It also runs a variance test to set `var.equal`, which does not change the paired t statistic. The paired family is not multiplicity-adjusted in the script.

The source review recorded the two-item averaging, seven-condition order, outcome-specific `aov` formula, untransformed hours/week covariate, Type-I term order, default treatment contrasts/reference category, source exclusions, complete-pair t-test intent, rank omnibus, and lack of p-value correction. The R script also prints Shapiro-Wilk residual-normality p-values, Levene variance-homogeneity p-values, frequency-by-entity slope-interaction p-values, Friedman results, and `effectsize::eta_squared` with confidence intervals. These assumption checks and effect-size intervals are not implemented in the Python reference port and must not be implied by its label. The Python port uses outcome-specific complete rows (it no longer deletes rows because the *other* outcome is missing), explicit alphabetical factor levels, `aicomp` reference, and Type-I ANOVA term order. It returns coefficients, standard errors, coefficient intervals, residual and term degrees of freedom, F tests, and model N. It remains unverified against R's actual outputs. The frequency model is separately participant-clustered and is not a port of the R ANCOVA.

The published pre-registration lists U.S. residence; the visible source R exclusion block does not. This discrepancy is documented and requires custodian resolution before an eligible sample can be accepted. The R script prints failed-attention participant IDs and tables app names; do not execute it against respondent data.

## R/Python parity

The current `ai-companion-markers` image has not yet been confirmed to contain R. No R packages have been installed. Source R was inspected statically, no respondent CSV was downloaded/read, and no published empirical result was reproduced. Python's SciPy/statsmodels outputs are verified against independent formulas/library references, not against R. The source-method label must remain "source-code-based Python port; not numerically verified against R" until a pinned, legally permitted R fixture run compares the design matrix, coefficients, SEs, residual df, Type-I F tests and p-values within a documented tolerance.

## Benchmark method

The updated benchmark uses fabricated inputs for `n=100,500,1000,5000` and `B=1000,5000,10000`, 20 warm-ups per implementation and 100 balanced paired measured runs. Each pair uses the same resampling indices/seed. It reports median, IQR, p95, paired speedup median and percentile 95% CI, and maximum absolute numeric difference. A separate subprocess uses process peak RSS (`resource.getrusage`) so NumPy-native allocations are included. The timed scope excludes generation of the participant vector; index generation remains in the kernel. RAM and container limits are captured independently. Benchmark outputs remain fabricated workload results and do not estimate empirical runtime.

Full benchmark measurements will be recorded in the Stage 4 readiness report after the requested matrix completes. If any process fails or is skipped for memory, retain and report that case explicitly; do not silently omit it.
