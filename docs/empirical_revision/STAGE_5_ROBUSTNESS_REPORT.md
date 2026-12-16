# Stage 5 — Robustness Evaluation

**Study:** Anticipated Mourning of AI Companion Loss: A Bootstrap-Based Secondary Analysis  
**Protocol:** `ai-loss-e2-protocol-v1.2`; unchanged from Stage 4  
**Execution:** completed in Docker on the corrected 120-record observable-screening cohort.  
**Primary run:** `empirical-20261216T124557Z`.

## Bootstrap sensitivity

The frozen sensitivity matrix crossed bootstrap resamples `B ∈ {1,000, 5,000, 10,000}` with seeds `{42, 123, 2026}` for each of six paired contrasts: 54 estimates across nine configurations. All 54 percentile 95% intervals excluded zero, and every estimate retained the sign of its primary contrast. Across the matrix, interval widths ranged from 8.40 to 11.83 points on the original 0–100 scale. The lower endpoints ranged from −15.19 to 12.23 and upper endpoints from −6.75 to 23.68; the endpoint ranges span the six different estimands and are not a common-effect interval. No sensitivity setting was selected based on its results.

## Alternative inference and missingness

Paired t-tests with a single Holm correction across the six primary contrasts all rejected at α=.05. The supplementary Wilcoxon signed-rank tests agreed in direction for all six contrasts. The complete-seven-condition-block analysis retained the same six mean differences and the same direction; its bootstrap intervals also excluded zero. The Friedman complete-block omnibus was χ²(6)=80.94, *p*=2.28×10⁻¹⁵. These rank-based results answer different inferential questions from the primary mean paired differences and are not treated as replacements for them.

The Stage 5 execution report states that the supplied observable cohort had analyzable two-item scores for each of the seven conditions for all 120 included records, so the complete-block sensitivity and contrast-specific analyses used the same cohort. This remediation did not recompute that claim from respondent records. No imputation or one-item scoring was introduced. The optional `verified_original_eligibility` profile could not be estimated from this file because the custodian-verified eligibility fields are absent. It remains distinct from the observable-screening profile.

The published `missingness_sensitivity.csv` intentionally omits small-cell count fields under disclosure control. Its blank estimate cells indicate that no alternative missingness-based cohort comparison is available; blanks are not zero estimates. Since the reported complete-pair and complete-block analyses use the same cohort, this is not an inferential sensitivity analysis for missing-data mechanisms and does not establish robustness to such mechanisms. RQ2 remains partially resolved.

## Measurement reliability

Two-item inter-item Pearson correlations / Spearman–Brown estimates were: AI companion 0.670 / 0.802; app 0.690 / 0.817; brand 0.773 / 0.872; game character 0.703 / 0.826; voice assistant 0.738 / 0.850; pet 0.211 / 0.349; car 0.579 / 0.733. These are descriptive internal consistency measures only. In particular, the lower pet estimate cautions against treating the two-item score as a highly consistent measure; reliability does not establish construct validity.

## Sequential/vectorized implementation equivalence

For each of the six paired conditions, the sequential reference and bounded-batch vectorized implementation used the same 5,000 participant resampling indices. The maximum absolute numerical discrepancy was 0.0 for every condition (tolerance 1e−12). This verifies implementation equivalence for the tested arrays and does not imply that either method resolves sampling, measurement, or external-validity limitations.

## Reproducibility verification

The frozen empirical command was run twice against `data/external/data.csv`, once to the primary results directory and once to a separate reproduction-check directory. After excluding volatile run identifiers and timestamps, the result bundles were exactly equal, including all numeric estimates and robustness outputs. Each run wrote eight aggregate artifacts, SHA-256 checksum files, and three figures. The source file was unchanged. The repository's automated Docker suite passed **99 tests**, with no skips reported.

## Answer to RQ2

Within the observable cohort and frozen analysis choices, the six empirical contrast directions were stable across all 54 bootstrap settings; all bootstrap intervals excluded zero. Paired t and Wilcoxon inferences agreed in direction, and the complete-seven-condition sensitivity preserved the primary mean estimates and their directions. The strict verified-eligibility sample-selection sensitivity remains unavailable, so robustness to the intended original-study eligibility definition is unknown. The evidence supports numerical and within-file statistical robustness checks, not generalizability to the source population.

## Limitations and remaining status

The source records are not verified unique participants, and residence and AI-companion eligibility are unavailable in the supplied file. Thus results concern the observable screened records, not a verified reproduction of the source study's eligible population. Licensing/reuse terms, consent compatibility, exact local-file provenance, privacy-handling basis, and institutional ethics status remain unresolved or unverified. The researcher reports instructor confirmation of course suitability only. No specific applicable prohibition was identified in the reviewed project materials; these open questions are not represented as approvals or as an established prohibition.

The aggregate results, machine-readable sensitivity matrix, implementation-equivalence results, and figures are under the ignored local path `results/ai_loss_e2/empirical/`. Small or complementary intermediate screening counts are not included in reports or exported bundles.
