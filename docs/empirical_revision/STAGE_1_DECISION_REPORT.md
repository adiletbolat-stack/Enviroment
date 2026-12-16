# Stage 1 Decision Report

**Historical Stage 1 snapshot (2026-12-16):** The statements below that no empirical results or implementation work had occurred describe the initial audit only. Stage 4/5 analysis was subsequently completed; see [Stage 4 results](STAGE_4_EMPIRICAL_RESULTS.md), [Stage 5 robustness](STAGE_5_ROBUSTNESS_REPORT.md), and the [current governance record](DATA_GOVERNANCE.md). External licensing/reuse, consent compatibility, provenance, privacy basis, and institutional ethics remain unresolved or unverified.

**Date:** 2026-12-16  
**Starting revision:** clean `main` / `origin/main` at `f8bb044d4d5f6273813bd1dd174ffa018f2920aa`; this already contains the `final-exam` merge.  
**Working branch:** `feat/ai-loss-empirical-analysis`.  
**Work performed:** source/repository review, local file schema/provenance audit, software/examination review, and seven documentation reports. No implementation, hypothesis test, empirical result, commit, or push.

## Consolidated findings

- The selected real survey source is relevant and structurally supports the seven-condition repeated-measures question. The source study already investigated the main AI-companion versus entity anticipated-mourning comparison. A bootstrap reanalysis alone is not a new substantive discovery.
- Best defensible direction is a clearly labeled reproduction/methodological extension and robustness audit: reproduce the six paired mean differences, add participant-level bootstrap uncertainty, and audit dependence-aware inference and documented eligibility. Keep usage associations secondary or omit them unless full supplement review proves an uncovered, justified estimand.
- Researcher-provided local `data.csv` is 463 × 81, 193,128 bytes, SHA-256 `41D5848A1D27F3B22F02015A21EEC14EC09FDCFE8B0002CD3E60B0C046297DBF`. It is strict-UTF-8-valid, comma-separated. Its exact source revision is unverified. It contains non-empty direct identifier/contact, timestamp, response-ID, entity-name and free-text fields; it is not suitable for analysis or repository tracking as supplied.
- Published repository documentation says the released survey data were de-identified. The local copy’s sensitive schema differs materially from that statement. Public accessibility and publication data availability do not establish a right to use the local copy.
- The preregistration requires U.S. residence, but the visible R inclusion block does not implement that criterion, and the local schema contains no location/residence header. Public preprocessing/recruitment evidence was insufficient to resolve this. The script also appears to call an ordinary long-row ANCOVA without participant clustering and `cohen.d(x,y)` without paired arguments; verify the final paper/supplement before characterizing published estimates.
- Profile remains draft and empirical execution disabled. No respondent values, empirical effect estimates, or quality counts were exported. No raw file was copied to the repository.

## Recommended research questions

1. Among custodian-verified eligible E2 respondents, what are the six within-person mean anticipated-mourning differences and how do participant-bootstrap intervals compare with published estimates?
2. Are directions/magnitudes robust under verified original inclusion/scoring and preapproved participant-preserving alternatives, particularly after the U.S.-residency rule and analysis dependence are resolved?

## Preliminary methods

Use the paired difference in the two-item score as the mean estimand; complete pairs per contrast; participant bootstrap preserving pairing; published paired t method as the reference; a predeclared multiplicity family; Wilcoxon only as a rank/location-shift sensitivity; Friedman only as a complete-block rank omnibus. Any usage regression is exploratory, noncausal, and must account for repeated measures by participant. No tests/results in Stage 1.

## Decision gates

| Gate | Status | Basis |
|---|---|---|
| G1 Scientifically defensible direction | CONDITIONAL | Reproduction/robustness contribution is plausible, but core comparison already published; full supplement review needed. |
| G2 Verified dataset provenance | BLOCKED | Local checksum/dimensions verified; exact release/source commit parity not verified. |
| G3 Appropriate real-world variables | CONDITIONAL | Candidate items and seven conditions present; local release contains unnecessary sensitive fields and residence is unavailable. |
| G4 Documented measurement/scoring | CONDITIONAL | Preregistration and R code support two-item arithmetic means and 0–100 ratings; full instrument and final-paper mapping not checked. |
| G5 Defensible sample selection | BLOCKED | U.S. criterion is in preregistration, absent from visible R filter, unavailable in local schema; external enforcement unverified. |
| G6 Data-use eligibility | BLOCKED | Dataset-specific rights/secondary-use basis not established; no license was visible in reviewed repo listing. |
| G7 Privacy/confidentiality safeguards | BLOCKED | Researcher copy contains direct identifiers/contact fields, timestamps, entity names and participant free text; approved de-identified release absent. |
| G8 Institutional ethics requirements | BLOCKED | No applicable approval/exemption record; existing protocol is draft. |
| G9 Feasible statistical methodology | CONDITIONAL | Paired mean/bootstrap analysis is feasible in principle; method family, dependence, exclusions and disclosure policy need approval. |
| G10 Examination compatibility | CONDITIONAL | Prior project artifacts support 4-page paper constraints, but actual current rubric/ABET documents and a presentation artifact were not located; instructor approval for changed topic is not evidenced. |

**Research feasibility: CONDITIONAL GO.**  
**Empirical execution authorization: NOT READY.**

## Critical blockers and decisions

1. Researcher/instructor must approve returning from the completed computational topic to AI Loss E2; prior approval for an earlier scope change is not evidence of approval for this new revision.
2. Institution must determine whether review/approval or exemption is required for the proposed secondary analysis.
3. Data custodian/rightsholder must document a lawful data-use basis and provide an allowlisted de-identified copy with pinned source revision and checksum.
4. Custodian must resolve U.S.-residency eligibility, `consent` semantics, app eligibility, and one-row-per-participant linkage without releasing identifiers.
5. Obtain the full final paper and supplement, `process.R`, and exact pinned repository revision to resolve study mapping, published effect-size definition, repeated-measures ANCOVA, missingness, exclusions and corrections.
6. Confirm the actual exam brief/ABET rubric and obtain a presentation source; neither was found as a local artifact. Do not rewrite the old paper, deck, or reviewer response in this stage.

## Recommended Stage 2 scope

Resolve the approval and provenance questions first. Stage 2 should create only the approved release specification and analysis-plan lock, not run hypotheses until all data and ethics gates pass. If the gates fail, stop or seek researcher approval for a different eligible dataset; do not switch automatically. Continue to keep original synthetic benchmarks and finalized computational research separate and recoverable.

## Deliverables

- [Research gap audit](RESEARCH_GAP_AUDIT.md)
- [Real dataset audit](REAL_DATASET_AUDIT.md)
- [Data dictionary](DATA_DICTIONARY.md)
- [Data governance assessment](DATA_GOVERNANCE.md)
- [Research direction proposal](RESEARCH_DIRECTION_PROPOSAL.md)
- [Project reuse and migration plan](PROJECT_REUSE_AND_MIGRATION_PLAN.md)
- [Stage 1 decision report](STAGE_1_DECISION_REPORT.md)
