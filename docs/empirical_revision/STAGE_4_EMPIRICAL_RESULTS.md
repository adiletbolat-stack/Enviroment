# Stage 4 — Empirical Results

**Study:** Anticipated Mourning of AI Companion Loss: A Bootstrap-Based Secondary Analysis  
**Protocol:** `ai-loss-e2-protocol-v1.2` (frozen; SHA-256 `a1adec0697b065c71cfd0f5baa1d662a03320da232330efb149fdc2799559ee8`)  
**Execution:** Docker image `ai-companion-markers`; observable screening profile; seed 42; 5,000 participant-level bootstrap resamples; batch size 256.  
**Run:** `empirical-20261216T124557Z`; exact input-file SHA-256 is retained in the local ignored run manifest and aggregate metadata.

**Protocol digest context (2026-12-16):** The recorded SHA-256 is the protocol document fingerprint associated with this execution. A dated status-only annotation was later added to the protocol document to distinguish historical pre-execution status from current status; it does not change the statistical plan or screening criteria. The recorded execution-time digest is retained as historical provenance. A fresh full respondent-level reproduction has not been performed against the annotated document.

## Screening diagnosis and result

The original public E2 analysis script applies `Finished == 1`, two attention checks equal to 2, a reCAPTCHA score greater than 0.5, `Q_RelevantIDDuplicate != "true"`, and comprehension equal to 1. The focused screening diagnosis found that the supplied CSV encodes blank values in the duplicate-flag character column as empty strings. R's default `read.csv` behavior preserves empty character fields as `""` unless the caller explicitly makes the empty string an NA value. Therefore, the original literal `!= "true"` filter retains blank strings. The earlier Python loader had converted those blanks to missing values and conservatively excluded them, which was an implementation/source-encoding mismatch. The six screening rules and their thresholds have not changed.

The loader now reads the duplicate flag as text with empty fields preserved, passes the empty-string representation as the source script does, excludes the exact lowercase `true` value, and continues to fail closed on other unknown or missing flag values. Numeric screening fields are explicitly parsed numerically, and unknown/malformed screening values fail their predicate. Only the six approved screening columns were used to diagnose this discrepancy; identifiers, free text, and outcome fields were not used to make screening decisions. No intermediate sequential exclusion counts are reported because complementary counts could reveal small groups.

Applying the corrected source-faithful rule produced an **observable-screening cohort of 120 source records** from the supplied file. This passes the project's existing aggregate-reporting minimum of `k=10`. The row-order index preserves within-row pairing but does not establish unique participants. Residence, original-study eligibility, consent compatibility, and participant uniqueness remain unverified or unresolved; results describe only this observable cohort and do not reproduce the verified original population.

## Seven descriptive summaries

Scores are two-item condition means on the 0–100 scale. All seven summaries use the 120 included records. Intervals are marginal 95% percentile participant-bootstrap intervals; they are not simultaneous intervals.

| Condition | Mean | SD | Median | IQR | Range | Bootstrap 95% CI |
|---|---:|---:|---:|---:|---:|---:|
| AI companion | 64.03 | 27.51 | 71.50 | 37.00 | 0–100 | [59.20, 68.81] |
| App | 54.41 | 30.71 | 55.00 | 52.13 | 0–100 | [48.75, 59.77] |
| Brand | 46.56 | 33.46 | 50.75 | 66.75 | 0–100 | [40.59, 52.31] |
| Game character | 54.67 | 30.74 | 60.25 | 53.13 | 0–100 | [49.11, 60.26] |
| Voice assistant | 52.95 | 32.95 | 54.75 | 58.63 | 0–100 | [47.16, 58.79] |
| Pet | 74.80 | 20.19 | 80.00 | 33.63 | 20–100 | [71.15, 78.40] |
| Car | 52.43 | 30.29 | 54.25 | 55.13 | 0–100 | [47.11, 57.67] |

## Six prespecified paired contrasts

Differences are AI companion minus comparison condition. Each contrast uses the within-row paired observations. The table reports the mean difference, marginal percentile bootstrap CI, paired t-test p-value adjusted across the six tests with Holm's method, and Cohen's paired-sample `dz`.

| Contrast | Mean difference | Bootstrap 95% CI | Holm-adjusted *p* | Cohen's *dz* |
|---|---:|---:|---:|---:|
| AI companion − app | 9.62 | [4.27, 15.25] | 0.001341 | 0.300 |
| AI companion − brand | 17.47 | [11.92, 23.35] | 1.22×10⁻⁷ | 0.549 |
| AI companion − game character | 9.36 | [4.40, 14.70] | 0.000779 | 0.333 |
| AI companion − voice assistant | 11.08 | [5.79, 16.52] | 0.000407 | 0.367 |
| AI companion − pet | −10.77 | [−15.08, −6.59] | 0.0000154 | −0.447 |
| AI companion − car | 11.60 | [6.02, 17.58] | 0.000576 | 0.351 |

All six paired t-tests reject at family-wise α=.05 after Holm correction, and all six bootstrap intervals exclude zero. In this selected observable cohort, anticipated mourning was higher for the AI companion than for app, brand, game character, voice assistant, and car, and lower than for pet. This is an association in the supplied survey records, not a causal or population-level conclusion.

## Additional diagnostics and artifacts

The complete-block Friedman omnibus was χ²(6)=80.94, *p*=2.28×10⁻¹⁵. Supplementary Wilcoxon signed-rank results point in the same direction as the paired mean differences. Two-item Spearman–Brown reliability estimates ranged from 0.349 (pet) to 0.872 (brand); these are descriptive internal-consistency estimates, not evidence of construct validity.

The aggregate bundle, checksums, eight tabular/metadata artifacts, and three empirical figures were generated under `results/ai_loss_e2/empirical/` (ignored local outputs). The published screening summary contains the input total and cohort total only; subordinate counts are omitted to prevent reconstruction of suppressed cells. The source CSV was not modified, and outputs contain no participant rows, identifiers, or free text.

## RQ1 answer and limitations

For the 120-record observable-screening cohort, the six prespecified paired comparisons show statistically distinguishable anticipated-mourning scores after Holm correction, with five positive AI-companion differences and one negative difference for pet. The analysis does not establish verified unique participants, original-study eligibility, residence, consent compatibility, or representativeness. Licensing/reuse terms, exact local-file provenance, privacy-handling basis, and institutional ethics status remain unresolved. The researcher reports that the course instructor confirmed course suitability; this is not an ethics or data-rights determination. No specific applicable prohibition was identified in the reviewed project materials. The separate `verified_original_eligibility` profile remains optional and was not substituted for the observable cohort.

## Reproduction

Run the frozen analysis and all artifacts inside the configured Docker image:

```powershell
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode empirical --input data/external/data.csv --manifest results/ai_loss_e2/empirical_manifest.json --output results/ai_loss_e2
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m pytest -q -rs
```

The local empirical manifest is ignored by Git and binds the exact input checksum to the frozen protocol for reproducibility.
