# Stage 7.2 Legacy Cleanup Report

## A. Executive summary

This pass inventoried the current branch, separated the final AI Loss E2 workflow from earlier research iterations, checked static references for the old synthetic pipeline, verified the local dataset fingerprint, and removed three generated Python cache directories. The cleanup inventory is [LEGACY_CLEANUP_INVENTORY.md](LEGACY_CLEANUP_INVENTORY.md).

The tracked legacy implementation has **not** been removed. A single proposed operation covered many tracked datasets, reports, figures, and test modules; automatic approval review rejected that operation because its scope could remove still-needed research artifacts or dependencies. I did not retry the deletion through narrower commands. The worktree therefore remains a mixed historical/current repository and does not meet the Stage 7.2 simplification acceptance criteria.

## B. Removed files

No tracked source, test, dataset, report, figure, or manuscript files were removed.

Removed generated, untracked cache directories:

- `scripts/__pycache__/`
- `src/__pycache__/`
- `tests/__pycache__/`

A copy of the supplied presentation PDF was briefly copied into `reports/presentation/` while checking an earlier audit discrepancy, then removed immediately after the researcher clarified that the presentation must not be integrated. The original Downloads copy was not changed and no presentation file remains in the repository.

The repository-level `.pytest_cache/` was identified but Windows returned access denied when enumerating or deleting it. It was preserved. The `tmp/` directory had no files at the final inspection.

### Proposed legacy removals, not executed

The original synthetic behavioral pipeline is a coherent candidate removal set: `src/bench_rq2.py`, `src/benchmark_comparison.py`, `src/benchmark.py`, `src/collect.py`, `src/load_dataset.py`, `src/load_test.py`, `src/make_figures.py`, `src/make_paper_artifacts.py`, `src/metrics.py`, `src/parse_logs.py`, `src/process_data.py`, `src/stats.py`, `src/visualize.py`; `tests/test_metrics.py`, `tests/test_paper_artifacts.py`, `tests/test_pipeline.py`, `tests/test_task3.py`; its old configs, sample and processed data, generated results, figures, and paper assets. Their paths and static dependency notes are in the inventory. These files are tracked in Git history, and static references connect them to their legacy tests and the fallback branch of `scripts/run_all.sh`.

The proposed group deletion was rejected by the automatic approval review with the reason that it included broad tracked directories, historical papers, datasets, figures, and tests based on inferred obsolescence. No attempt was made to bypass that review. A focused deletion plan and post-change test run are still needed.

## C. Consolidated documentation

No existing scientific documents were deleted or merged in this pass. The inventory identifies the canonical current records: `docs/empirical_revision/RESEARCH_PROTOCOL.md`, `docs/empirical_revision/STATISTICAL_ANALYSIS_PLAN.md`, `docs/empirical_revision/DATA_DICTIONARY.md`, `docs/empirical_revision/STAGE_4_EMPIRICAL_RESULTS.md`, `docs/empirical_revision/STAGE_5_ROBUSTNESS_REPORT.md`, `docs/DATA_GOVERNANCE.md`, `docs/REPRODUCIBILITY.md`, `docs/empirical_revision/FINAL_REVIEWER_CONSISTENCY_MATRIX.md`, `docs/FINAL_SUBMISSION_CHECKLIST.md`, and `docs/FINAL_AUDIT_REPORT.md`. Historical files remain until unique content and links are reconciled.

## D. Preserved legacy and reusable components

- `src/analysis/bootstrap.py` and the paired inference modules remain because the empirical analysis uses them and current E2 tests import their sequential/vectorized methods.
- The Stage 6 bootstrap paper, archive, and associated reports remain under review because older reproducibility and reviewer-response documents cite them. Their status as useful historical evidence versus redundant project material has not been conclusively reconciled.
- Stage 6.1 empirical materials and the untracked imported final PDF/DOCX are preserved. Untracked unique files were not treated as recoverable from Git history.
- `reports/real_world_dataset_migration_audit.md` and historical project notes remain to preserve the documented reasons for the scope change.

## E. Dependency verification

Static searches showed that the old marker-analysis modules are referenced by the legacy tests, their own workflow helpers, and documentation. The current empirical CLI imports its E2 dataset, scoring, inference, bootstrap, sensitivity, and aggregate-reporting modules directly from the separate `src/` packages. The final paper and presentation PDFs have no source-code dependency.

Dynamic imports, clean-archive execution, and post-removal dependency behavior were not verified. Docker is not available in this session, and the userвЂ™s prior execution constraint prohibits using host Python for tests. Dependency removals were not attempted.

## F. Test changes and validation

No test files or assertions were removed or changed by this cleanup pass. The repository still contains five tracked test modules: `tests/test_ai_loss_e2.py` plus four legacy test modules listed in the inventory.

The saved earlier Stage 7 log records 99 passing tests, but that is historical evidence only. The suite was **not rerun during Stage 7.2**: `docker` is absent from PATH and the expected Docker Desktop executable paths were not present. Host Python was not used. Current Stage 7.2 test status is therefore unverified.

The evidence verifier was not rerun for the same reason. Its prior successful log remains available but is not claimed as a current Stage 7.2 validation. The local evidence manifest and checksums were not modified in this pass.

## G. Repository comparison

The baseline was measured before adding the Stage 7.2 inventory/report, excluding `.git`, virtual environments, Python/tool caches, `tmp/`, and the private dataset. The post-pass count includes this report and the inventory. Cache directories are excluded from both measurements, so cache removal is not represented as a size reduction.

| Metric | Before Stage 7.2 | After this pass | Change |
|---|---:|---:|---:|
| Tracked files | 232 | 232 | 0 |
| Tracked Python files | 41 | 41 | 0 |
| Tracked test files | 5 | 5 | 0 |
| Tracked Markdown/RST/TXT files | 49 | 49 | 0 |
| Tracked PDF/PPTX/DOCX artifacts | 20 | 20 | 0 |
| Working-tree files, exclusions above | 553 | 555 | +2 documentation files |
| Working-tree bytes, same exclusions | 26,974,078 | 27,071,637 | Inventory/report and documentation alignment updates; no tracked artifacts removed |
| PDF/PPTX/DOCX files in working tree | 63 | 63 | 0 |
| ZIP archives in working tree | 2 | 2 | 0 |

The historical `.git` object store was not measured as a cleanup target and was not rewritten.

## H. Scientific integrity

No empirical source, analytical code, protocol, aggregate table, figure, or canonical result was edited or deleted. The local source dataset remains present, ignored, and untracked. Its current SHA-256 is `41d5848a1d27f3b22f02015a21eec14ec09fdcfe8b0002cd3e60b0c046297dbf`, matching the expected fingerprint. No participant-level values were printed or added to the repository.

The analysis characteristics remain 463 input records, 81 source columns, 20 allowlisted fields, 120 screened records, seven entities, six paired contrasts, 5,000 primary bootstrap resamples, seed 42, batch size 256, marginal 95% percentile intervals, paired t reference tests, Holm correction, CohenвЂ™s dz, and 54 robustness combinations.

## I. Remaining uncertainties and blockers

- The legacy synthetic pipeline has not been removed; its four test modules still run as part of the complete suite.
- The computational bootstrap manuscript and its archive are still cited by historical reports. Their safe retirement requires reconciling those references first.
- The final paper source archive `reports/ieee/final_empirical_overleaf.zip` and `reports/ieee/final_empirical/FINAL_PAPER_REPORT.md` are missing.
- The editable presentation `reports/presentation/final_empirical/FINAL_PRESENTATION.pptx`, `submission/SPEAKER_SCRIPT.md`, `submission/DEFENSE_QA.md`, and `docs/empirical_revision/STAGE_6_2_PRESENTATION_REPORT.md` are missing.
- The final presentation PDF remains in Downloads and was deliberately not copied into the repository, per the researcher’s instruction.
- Docker Desktop/CLI was unavailable, so tests, evidence verification, import smoke tests, and reproduction smoke tests were not run in this pass.
- The repository-level `.pytest_cache/` could not be accessed for cleanup.
- Dataset licensing, consent compatibility, provenance, and institutional ethics questions remain unresolved as documented elsewhere.

## J. Repository structure

The current top-level structure remains unchanged apart from this report and the inventory:

```text
configs/                 # E2 profile plus legacy configurations
data/                    # private external dataset path, legacy sample/results, documentation
docs/                    # current empirical records and historical stage reports
evidence/                # publication-safe empirical evidence and verification logs
notebooks/               # historical analysis notebook and notes
reports/                 # final paper PDF and historical manuscripts; presentation excluded by instruction
results/                 # historical tracked outputs and ignored E2 run outputs
scripts/                 # current wrapper/verifier and historical benchmark scripts
src/                     # current E2 implementation plus legacy synthetic modules
submission/              # imported reviewer response and submission index
tests/                   # final E2 tests plus legacy synthetic regression tests
```

## K. Git state and restrictions

Branch: `feat/ai-loss-empirical-analysis`. No staging, commit, push, merge, tag, reset, or history rewrite occurred. `git diff --check` reports no whitespace errors. Git prints line-ending conversion warnings for `README.md` and `data/external/ai_loss_e2_manifest.template.json` (LF will become CRLF); these are warnings, not diff-check errors.

## L. Cleanup readiness

**NO-GO.** The current tree still includes the obsolete implementation and generated materials, final submission artifacts are missing, and required Stage 7.2 validation could not run. The complete legacy deletion request was rejected by automatic approval review due to its broad inferred scope; no alternative destructive operation was attempted.

Proposed cleanup commit message (not executed): `Remove obsolete research iterations and simplify final empirical repository`.

