# Screening Pipeline Diagnostic and Correction

**Project:** AI Loss E2 secondary analysis  
**Date:** 2026-12-16  
**Branch:** `feat/ai-loss-empirical-analysis`  
**Frozen protocol:** `ai-loss-e2-protocol-v1.2`; no methodological amendment was made.

## Finding

The cohort shortfall in the earlier run was caused by a verified loader/source-encoding mismatch in the duplicate-flag column. The public E2 R script excludes duplicate rows with the literal condition `Q_RelevantIDDuplicate != "true"`. The supplied CSV encodes blank values in that character field as empty strings. Under the default `read.csv` behavior, empty character fields remain empty strings unless `""` is explicitly configured as a missing-value token. Consequently, the original literal R filter retains those blanks. The earlier Python CSV loader used pandas' default NA parsing, converted those blanks to missing values, and the project's fail-closed unknown policy then rejected them.

This is a **source-encoding / Python implementation defect**, not evidence that an unknown duplicate flag should generally be passed. The correction preserves empty strings only where they are the observed CSV encoding, reproduces exclusion of the exact lowercase `"true"` flag, and retains conservative failure for actual missing values or other unrecognized labels. An empty flag is treated as retained by the original script's literal filter; this reproduces code behavior and does not independently establish what the original field means.

## Screening-rule review

Diagnosis used only these six approved screening columns. Identifiers, free-text fields, and outcomes did not inform any screening decision. Counts for intermediate stages and rare flag values are intentionally omitted so that they cannot be inferred by subtraction from totals.

| Source field | Frozen source rule | Encoding and diagnostic conclusion | Disposition |
|---|---|---|---|
| `Finished` | Equal to 1 | Numeric completion indicator; malformed or missing values do not pass. | Rule unchanged; parsed numerically. |
| `att_1` | Equal to 2 | Numeric first attention item; unknown values do not pass. | Rule unchanged; parsed numerically. |
| `att_2` | Equal to 2 | Numeric second attention item; unknown values do not pass. | Rule unchanged; parsed numerically. |
| `Q_RecaptchaScore` | Greater than 0.5 | Numeric score; missing or malformed values do not pass. | Rule and threshold unchanged; parsed numerically. Numeric versus character-style comparison was checked against the observed values and did not change the applied pass/fail result. |
| `Q_RelevantIDDuplicate` | Exclude exact `"true"` | Character field; blank CSV values are empty strings, not missing strings under the source's default R import. | Fixed loader incompatibility: preserve blank strings; exclude exact lowercase `"true"`; fail closed on actual missing or unknown values. |
| `comp_1` | Equal to 1 | Numeric comprehension item; unknown values do not pass. | Rule unchanged; parsed numerically. |

The [public E2 analysis script](https://github.com/Ethical-Intelligence-Lab/ai_loss/blob/main/e2_mourning/e2.R) documents these predicates. R's [read.table/read.csv documentation](https://stat.ethz.ch/R-manual/R-devel/library/utils/html/read.table.html) and [scan documentation](https://stat.ethz.ch/R-manual/R-devel/library/base/html/scan.html) describe how missing-value strings are applied during import. The profile records a pinned upstream commit, but exact byte/content correspondence between that pinned revision, the current public `main` script, and this supplied CSV has not been verified. The current public script is therefore used as the documented comparison source, and pinned-version parity remains a provenance limitation.

## Code and regression-test changes

- `src/datasets/ai_loss/e2.py` now reads the duplicate column as text with empty-string preservation, while continuing to load only the allowlisted analytical fields. The flag is interpreted using the source literal's exact lowercase match; unknown values remain conservative failures.
- `configs/profiles/ai_loss_e2.yaml` documents empty-character behavior for the observable and verified profiles without changing their predicates, thresholds, cohort definitions, or the separate optional `verified_original_eligibility` profile.
- `tests/test_ai_loss_e2.py` adds regression coverage for both the original literal duplicate filter and preservation of blank values by the CSV loader.
- Empirical output disclosure handling now omits subordinate denominators and intermediate screening counts where their combination with totals could reconstruct a suppressed small cell. The existing project-level `k=10` safeguard remains in force.
- The analysis protocol version, research questions, outcomes, contrasts, bootstrap settings, and inferential methods were not changed.

## Corrected execution

The corrected run used `data/external/data.csv` in the configured Docker image. It produced **120 records** in the observable-screening cohort, above the existing `k=10` aggregate-output safeguard. The exact source-file SHA-256 is retained in the ignored local run manifest and aggregate metadata; it does not establish authorization or byte-level upstream provenance.

The source file was not changed. The loader restricted analysis to the twenty allowlisted analytical columns; participant-level rows, identifiers, and free text remained local and were not exported. Aggregate outputs include the result bundle, checksums, eight aggregate tables/metadata artifacts, and three empirical figures under the ignored `results/ai_loss_e2/empirical/` directory. The reportable bundle includes only the input and final cohort totals for screening; it omits sequential exclusion and subordinate counts.

The full numerical result tables and interpretation are in [Stage 4 empirical results](STAGE_4_EMPIRICAL_RESULTS.md). Bootstrap, missingness, alternative-inference, implementation-equivalence, and reproducibility results are in [Stage 5 robustness report](STAGE_5_ROBUSTNESS_REPORT.md).

## Technical readiness and external status

**Technical Stage 4–5 execution: complete.** The analysis completed twice. After excluding volatile run identifiers and timestamps, the two output bundles were exactly equal. The full Docker test suite passed **99 tests**, with no skips reported. The three figures were generated in vector PDF and PNG formats. The final result is a secondary analysis of an observable screened cohort, not a verified replication of the original eligible population.

**External questions: unresolved, not converted into a prohibition.** Licensing/reuse terms, consent compatibility, local-file provenance, privacy-handling basis, and institutional ethics determination remain unresolved or unverified. The researcher reports that the instructor confirmed course suitability; this is a report of course-level suitability only. The project materials reviewed for this execution identify no specific applicable policy, dataset term, or other restriction that prohibits this local aggregate analysis. This finding is not an approval, waiver, or determination that no external requirement applies.

**Stage 6: conditional readiness.** Empirical execution and technical verification are complete. Any later manuscript should state the observable cohort scope and unresolved external-status limitations accurately. The separate strict verified-eligibility profile remains available only for a suitably supplied, custodian-verified input and was not used here.
