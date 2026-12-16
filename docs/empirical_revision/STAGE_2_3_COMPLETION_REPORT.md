# Stage 2–3 Completion Report

**Historical Stage 2–3 snapshot (2026-12-16):** The statements below that empirical analysis had not occurred describe the end of Stages 2–3. Stage 4/5 analysis was subsequently completed; see [Stage 4 results](STAGE_4_EMPIRICAL_RESULTS.md), [Stage 5 robustness](STAGE_5_ROBUSTNESS_REPORT.md), and the [current governance record](DATA_GOVERNANCE.md). External licensing/reuse, consent compatibility, provenance, privacy basis, and institutional ethics remain unresolved or unverified.

**Study:** Anticipated Mourning of AI Companion Loss: A Bootstrap-Based Secondary Analysis  
**Branch:** `feat/ai-loss-empirical-analysis`  
**Base commit:** `f8bb044d4d5f6273813bd1dd174ffa018f2920aa`

## Summary

The v1.2 secondary-analysis protocol and statistical plan are documented, the existing E2 analysis path has been extended, and real-data operations remain fail-closed. Synthetic-only validation coverage was added. The local CSV was identified and its file metadata verified without reading participant values into the analysis pipeline. No empirical hypothesis test, respondent-level analysis, benchmark rerun, paper rewrite, commit, or push occurred.

## Status

| Area | Status | Evidence / blocker |
|---|---|---|
| Research protocol | **READY FOR APPROVAL** | New v1.2 protocol and SAP define title, RQs, estimand, tests, bootstrap, effects, multiplicity, and robustness. Researcher/instructor/institution/custodian approval is outstanding. |
| Pipeline implementation | **STAGE 3.1 UPDATED** | The original strict 23-column contract did not fit the local CSV. Stage 3.1 retains that reviewed-release profile and adds a 20-column observable-screening profile with internal source-row linkage and explicit unresolved eligibility status. |
| Automated validation | **STAGE 3.1 VERIFIED IN DOCKER** | The prior implementation added 11 synthetic test functions (not 10); Stage 3.1 repaired failures and ran the full suite. See `STAGE_3_1_VALIDATION_REPORT.md` for actual collected/pass counts. |
| Real dataset availability | **AVAILABLE; OBSERVABLE SCHEMA COMPATIBLE** | Local `data/external/data.csv`; 463 records, 81 columns, and verified SHA-256. The Stage 2 strict schema matched 20 of 23 required headers; Stage 3.1 supports those 20 under a distinct observable cohort. |
| Real-data preparation | **BLOCKED BY AUTHORIZATION** | Observable schema is compatible; data-use/consent/ethics/privacy gates are pending and source revision is unverified. |
| Empirical execution | **NOT READY** | Profile remains `draft` and disabled; observable-cohort scope approval is pending. Do not claim the preregistered population. |
| Stage 4 | **CONDITIONAL GO FOR EXECUTION PLANNING** | Docker tests and synthetic pipeline validation pass. Resolve provenance, rights, consent/privacy, institutional ethics, and approval of cohort scope before any real-data loading. No empirical Stage 4 analysis has begun. |

## Tests

Historical Stage 2–3 source counts were 52 test functions before its changes plus 11 additions, or 63 defined functions; the initial implementation had not yet been executed. Those counts are source-function counts, not pytest collection counts. Stage 3.1 results are recorded separately in `STAGE_3_1_VALIDATION_REPORT.md`; Python and pytest were run only inside `ai-companion-markers`.

## Remaining blockers and next steps

1. Verify the exact E2 data/source commit and obtain separate data-use, privacy, consent, protocol, and institutional ethics determinations.
2. If the observable cohort is approved, document its restricted scope and the unresolved participant/residence/companion eligibility limits. Do not call it the preregistered cohort.
3. Keep empirical execution disabled until the applicable evidence is independently reviewed. No empirical outcome analysis is included in Stage 3.1.

## Repository state

Working branch remains `feat/ai-loss-empirical-analysis`. The raw CSV remains ignored and untracked. Pre-existing tracked load-test/benchmark summaries under `data/processed/` are preserved; no E2 respondent records or E2 result bundles are tracked. Research code, config, docs, tests, and the manifest template are modified/added. No commit or push was made.
