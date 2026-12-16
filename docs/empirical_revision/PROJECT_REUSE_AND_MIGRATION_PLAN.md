# Project Reuse and Migration Plan

No implementation or repository reorganization was performed. Existing research artifacts remain intact. The only branch change was creating `feat/ai-loss-empirical-analysis` from verified clean `main` at `f8bb044`.

## Existing architecture

The current repository is a finalized computational study plus preserved coursework history. It contains sequential and bounded-batch paired-mean bootstrap kernels (`src/analysis/bootstrap.py`), an E2 schema/loader (`src/datasets/ai_loss/e2.py`), paired contrasts and methods (`src/analysis/paired_inference.py`), an empirical CLI with provenance and gates (`src/ai_loss_e2_cli.py`), profiles and governance documents, synthetic fixtures and unit tests, separate synthetic benchmarks, aggregate evidence, visualization utilities, Docker/dependency files, reproduction and evidence verification scripts, a four-page IEEE computational paper, reviewer response, and historical materials.

At the Stage 1 planning snapshot, the local E2 profile was `protocol_status: draft` and empirical execution was disabled. This historical status was superseded by the researcher-approved protocol lock in [RESEARCH_PROTOCOL.md](RESEARCH_PROTOCOL.md); external execution basis remains unresolved.

## Component reuse matrix

| Component | Decision | Rationale / later requirement |
|---|---|---|
| `bootstrap_means_sequential`, `bootstrap_means_vectorized`, `index_batches` | Reuse unchanged as statistical kernels | Resample one participant vector of paired differences; retain as transparent correctness check. Do not make speed the new primary result. |
| Synthetic bootstrap benchmark and verification evidence | Retain as supplementary technical evidence | Clearly segregate from real empirical results; do not use generated workloads as participant findings. No rerun needed for Stage 1. |
| `src/datasets/ai_loss/e2.py` | Reused and adapted to the supplied source | Stage 3.1 supports a 20-field observable-screening profile and retains the stricter 23-field custodian-reviewed profile. The source is technically compatible with the former, not the latter. |
| `paired_contrasts` / `friedman_omnibus` | Reuse with adaptation after protocol approval | Pair-preserving logic and missing-data distinctions are useful; confirm all-zero/constant rules, multiplicity family and report contents with statistician/researcher. |
| Existing AI Loss profile and empirical gate | Reuse with cohort-aware review, remain disabled | Do not enable until data-use rights, source checksum, consent/privacy and institutional status are resolved; approve the observable cohort scope or supply the strict verified eligibility fields. |
| Schema tests and synthetic fixtures | Reuse and extend | Stage 3.1 added and ran tests for both schemas, observable screening, source-row linkage, all seven conditions, missing pairs, sensitive-field exclusion, complete-block behavior, suppression, and aggregate-only outputs. |
| `scripts/verify_bootstrap.py`, synthetic evidence and reproduction runner | Retain for the historical computational paper | They verify synthetic benchmark evidence only; they do not verify E2 survey results. Add an empirical result verifier separately after approval. |
| Docker, `requirements.txt`, Python environment | Reuse with pinned audit runtime | Capture runtime/image ID and source fingerprint; R source cross-check may need a separate reproducible R environment, but avoid adding it until approved. |
| `src/reporting/research_figures.py` | Reuse with adaptation | Make only approved aggregate plots, suppress small groups, preserve paired design and confidence intervals. |
| Existing IEEE paper, presentation and Response to Reviewers | Archive/preserve as historical; revise only in a later authorized stage | They reflect computational topic. Stage 1 explicitly does not rewrite them. No presentation file was located in repository. |

## Missing functionality for a later empirical stage

1. For the verified original eligibility cohort, a custodian-issued, source-pinned, de-identified 23-field primary release and evidence that its key represents unique participants. The observable profile instead preserves source-row pairing without asserting participant uniqueness.
2. For the strict profile, approved `study_population_eligible` evidence resolving U.S. residency and `ai_companion_eligible` derived from pinned source logic. The observable cohort instead needs approval of the narrower scope while retaining both eligibility statuses as unresolved.
3. Source-analysis reconciliation: final publication/supplement to R script, effect-size definition, repeated-measures ANCOVA error structure, multiplicity, exclusions, and consent.
4. An approved estimand/analysis plan specifying six contrast family, CIs, bootstrap unit/replicates, missingness, disclosure threshold, and any participant-clustered usage analysis.
5. Tests proving participant-level resampling retains all repeated condition values jointly when simultaneous contrasts are estimated; no row-level data in logs, figures, bundles, test failures, or Git.
6. Release-specific result bundle containing only approved aggregate outputs, input/code/protocol hashes, environment, screening flow under disclosure limits, and reproducibility verifier.

## Proposed later pipeline

Institutional/right-to-use clearance → custodian verifies raw provenance and creates allowlisted export → inspect header and reject before reading unapproved columns → checksum/source/protocol validation → eligibility flags under reviewed derivation → validate ranges/linkage/missingness without emitting row data → score only verified two-item composites → preserve participant pairing for six differences → run approved analysis → disclosure check → aggregate-only artifacts → independent reproduction and paper/reviewer response update.

## Future publication materials

- **Paper:** replace the prior computational paper only after the empirical stage passes all gates. Keep the old paper and Overleaf archive recoverable. The empirical paper must describe the work as secondary analysis/reproduction or robustness extension, report exact eligibility and data-access constraints, distinguish published from new results, and fit the examination’s four-page requirement.
- **Presentation:** create or revise a 3–5 slide, five-minute narrative only after approval and analysis; answer the method and data-protection questions without exposing participant data. The repository currently has no presentation file to revise.
- **Response to Reviewers:** update the P352 response only after the revised manuscript exists. Do not claim comments resolved or reviewer accepted the new scope beforehand.

## Sources and safeguards

- [Current architecture](../AI_LOSS_E2_ARCHITECTURE.md)
- [Data contract](../AI_LOSS_E2_DATA_CONTRACT.md)
- [Empirical readiness checklist](../AI_LOSS_E2_EMPIRICAL_READINESS_CHECKLIST.md)
- [Protocol draft](../AI_LOSS_E2_ANALYSIS_PROTOCOL.md)
- [E2 loader](../../src/datasets/ai_loss/e2.py)
- [Paired inference](../../src/analysis/paired_inference.py)
- [Test suite](../../tests/test_ai_loss_e2.py)
