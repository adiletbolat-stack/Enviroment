# Empirical Pipeline Implementation Report

**Study:** Anticipated Mourning of AI Companion Loss: A Bootstrap-Based Secondary Analysis  
**Starting commit:** `f8bb044d4d5f6273813bd1dd174ffa018f2920aa`  
**Branch:** `feat/ai-loss-empirical-analysis`  
**Snapshot:** This report documented the Stage 2–3 state before Stage 3.1. Current validation and schema status are in [STAGE_3_1_VALIDATION_REPORT.md](STAGE_3_1_VALIDATION_REPORT.md). No empirical participant analysis has been performed.

## Components reused and changed

| Area | Reused / changed implementation |
|---|---|
| Dataset | Stage 2–3 initially implemented the strict 23-field contract. Stage 3.1 retains it as the reviewed-release profile and adds the actual 20-field observable-screening schema. |
| Bootstrap | Reused sequential/vectorized kernels in `src/analysis/bootstrap.py`; enabled configured 1,000-replicate robustness runs while retaining batched participant resampling. |
| Paired inference | Extended `src/analysis/paired_inference.py` with configurable batch/alpha and paired-t standard error; existing paired test, Cohen's `dz`, Holm, Wilcoxon, and Friedman methods remain. |
| Measurement | Extended `src/measurements/ai_loss_e2.py` with inter-item Pearson correlation and Spearman–Brown summaries and explicit degenerate statuses. |
| Robustness | Added `src/analysis/empirical_sensitivity.py` for B/seed comparisons, interval widths, and contrast-specific versus complete-seven-condition-block sensitivity. |
| Governance | Stage 2–3 added fail-closed provenance. Stage 3.1 keeps authorization separate from schema inspection; all real-data gates remain closed. |
| Reporting | Stage 2–3 added bundle checksums and disclosure guards. Stage 3.1 adds aggregate-artifact exports and three synthetic-watermarked figure functions. |
| CLI | Stage 2–3 added the modes; Stage 3.1 `inspect` and synthetic `validate` were executed in Docker. Real modes remain gated. |

No dependency was missing from `requirements.txt`; NumPy, pandas, SciPy, statsmodels, PyYAML, and pytest are already pinned. No requirements or Docker image changes were made. The existing final paper, Overleaf archive, historical results, prior reviews, and older protocols were not changed.

## Dataset integration status

The local source file at `data/external/data.csv` exists. Non-analytical metadata verification found 463 CSV records, 81 headers, and SHA-256 `41D5848A1D27F3B22F02015A21EEC14EC09FDCFE8B0002CD3E60B0C046297DBF`. The Stage 2 strict schema matched 20 of 23 fields and lacked the pseudonymous key and two custodian eligibility decisions. Stage 3.1 confirms compatibility with the alternative 20-field observable-screening profile. No participant values were printed or loaded into empirical analysis.

The file is ignored by `.gitignore` and `.dockerignore`, and `git ls-files` confirms it is not tracked. Existing tracked `data/processed/` files are historical load-test/benchmark summaries documented by the original project; they are preserved and are not E2 respondent records. New processed participant data and E2 results remain ignored. The E2 profile remains draft/disabled. The exact source release/commit match, data-use basis, consent scope, U.S.-residence eligibility, companion eligibility, institutional determination, and an approved privacy-reviewed release remain unresolved.

## Tests and commands

The Stage 2–3 implementation added 11 tests (not 10), moving from 52 to 63 defined test functions. Pytest collection is a separate count. Stage 3.1's actual collected and passed counts, commands, and container versions are documented in `STAGE_3_1_VALIDATION_REPORT.md`.

Required container commands after Docker becomes available:

```powershell
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m pytest -q -rs
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode inspect --input data/external/data.csv
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode validate
```

The inspect/validate commands were later executed in Docker during Stage 3.1. Approved preparation and empirical commands remain blocked by profile/governance gates; see `STAGE_3_1_VALIDATION_REPORT.md`.

## Known implementation limits

- The observable cohort does not verify consent, residence, or companion eligibility and is not the preregistered eligible sample.
- The source commit recorded in the existing profile is marked `reported_unverified`; empirical mode explicitly blocks until exact source revision verification is recorded.
- The v1.2 protocol remains draft. Data rights, privacy, consent, eligibility, and ethics approvals are not established by this software.
- The full paper/supplement and source preprocessing script were not resolved in Stage 1; claims about exact published study mapping remain qualified.
- Real-data authorization and exact source-revision verification remain blockers; Stage 3.1 did not run empirical hypothesis tests.
