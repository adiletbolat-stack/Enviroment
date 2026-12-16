# Stage 6.1 — Empirical IEEE Paper Report

**Status:** Completed; manuscript compiles to four pages and the packaged source independently rebuilds to four pages.
**Branch:** `feat/ai-loss-empirical-analysis`
**Scope:** Replaced the previous computational manuscript as the active research paper while preserving that historical paper, its figures, and the underlying empirical protocol. No benchmark or respondent-level analysis was rerun for this typesetting stage.

## Manuscript transformation

The revised paper uses the approved title, preserves Anna Merkulova and Adilet Bolat and their Narxoz University/SCOM3001 affiliation, and presents the Stage 4–5 AI Loss E2 secondary analysis. It has the four required main sections: Introduction, Methodology, Results and Discussion, and Limitations and Conclusion. Related work appears in the Introduction; robustness appears in Results and Discussion.

The abstract has **207 words**, Index Terms has **6 terms**, and the Introduction has **4 explicit contributions** and both frozen research questions. The Methodology contains **4 numbered equations**, a vector architecture diagram, and a compact `booktabs` configuration table. Results contains a six-contrast comparison of percentile bootstrap and paired-t confidence intervals, with paired effects and Holm-adjusted tests, and a two-panel empirical figure. The conclusion answers RQ1 and RQ2 and identifies future work.

The parameter table records the primary 120-record cohort, 7 conditions, 6 contrasts, 5,000 resamples, 95% percentile intervals, seed 42, batch cap 256, paired-t reference, Cohen's `d_z`, Holm at 0.05, and complete pairs. The prose records sensitivity settings B={1,000, 5,000, 10,000} and seeds {42, 123, 2026}.

## Empirical evidence incorporated

The frozen protocol is `ai-loss-e2-protocol-v1.2` (SHA-256 `a1adec0697b065c71cfd0f5baa1d662a03320da232330efb149fdc2799559ee8`). The supplied local CSV contains 463 records and 81 fields; the analytical loader uses 20 allowlisted columns, excluding identifiers and free text. Observable screening applies completion, two attention checks, reCAPTCHA >0.5, duplicate-flag exclusion, and comprehension. Correctly preserving blank-string source semantics for the duplicate flag restored the documented source filter; it did not change thresholds or select on outcomes. The resulting cohort is **120 screened records**, not 120 verified unique people. Each of 7 two-item scores and all 6 paired contrasts has n=120.

The local input hash in the aggregate bundle is `41d5848a1d27f3b22f02015a21eec14ec09fdcfe8b0002cd3e60b0c046297dbf`. Its correspondence to an exact upstream repository revision remains unverified. The manuscript includes the hash prefix/suffix and points to the full hash in aggregate metadata.

Condition summaries (mean, SD, median, marginal bootstrap 95% CI; 0–100 scale) checked against `STAGE_4_EMPIRICAL_RESULTS.md` and the aggregate bundle:

| Condition | Mean | SD | Median | 95% CI |
|---|---:|---:|---:|---:|
| AI companion | 64.03 | 27.51 | 71.50 | [59.20, 68.81] |
| App | 54.41 | 30.71 | 55.00 | [48.75, 59.77] |
| Brand | 46.56 | 33.46 | 50.75 | [40.59, 52.31] |
| Game character | 54.67 | 30.74 | 60.25 | [49.11, 60.26] |
| Voice assistant | 52.95 | 32.95 | 54.75 | [47.16, 58.79] |
| Pet | 74.80 | 20.19 | 80.00 | [71.15, 78.40] |
| Car | 52.43 | 30.29 | 54.25 | [47.11, 57.67] |

For RQ1, AI-minus-comparator estimates were +9.62 app, +17.47 brand, +9.36 game character, +11.08 voice assistant, −10.77 pet, and +11.60 car. All six paired-t tests remained significant after Holm adjustment; all marginal bootstrap intervals excluded zero. Bootstrap-minus-t interval widths ranged from −0.61 to +0.15 points. The paper describes this as a close comparison for the same mean-difference estimand, not proof of universal bootstrap superiority.

For RQ2, 54/54 bootstrap settings retained the primary direction and excluded zero; interval widths ranged from 8.40 to 11.83 points. Paired-t and Wilcoxon checks agreed in direction. Friedman complete-block result: χ²(6)=80.94, p=2.28×10⁻¹⁵. Contrast-specific and complete-seven-condition analyses used the same 120 records and agree; this is a consistency check, not a missingness-mechanism test. The separate verified-original-eligibility profile was unavailable because custodian eligibility fields were absent. Thus RQ2 is answered only for evaluated inference/configuration dimensions, not alternative eligibility definitions.

Two-item Spearman–Brown reliability ranged 0.349 (pet) to 0.872 (brand), reported as internal consistency rather than construct validity. Sequential and bounded-batch vectorized outputs had zero observed numerical discrepancy at tolerance 10⁻¹² across the six tested condition comparisons. The frozen pipeline was run twice with numerically identical aggregate results after volatile identifiers/timestamps were excluded. Stage 5 records 99 passing Docker tests and no skips. Those results were reused; the suite was not rerun in Stage 6.1.

## Architecture, graphics, and baseline

Figure 1 is a vector PDF diagram created for the empirical workflow. It shows local CSV loading, allowlisted fields, observable screening, two-item scoring and paired differences, common seeded index inputs, the sequential reference and primary bounded-batch vectorized bootstrap in parallel, B-estimate storage, percentile intervals, paired-t/Holm and supplementary checks, implementation equivalence, the local privacy boundary, and aggregate-only export. It does not depict fictitious services or export respondent rows.

Figure 2 combines the seven condition means with marginal bootstrap intervals and the six paired mean differences with a zero reference. Table II is the Task 4 baseline comparison: conventional paired-t intervals versus percentile bootstrap intervals for the *same* six paired mean-difference estimands and the same n=120 complete pairs. It also reports mean differences, interval-width differences, `d_z`, and Holm-adjusted p-values. This is the methodological baseline; pets and other entities are comparison conditions, not algorithmic baselines.

## Literature and bibliography audit

The paper bibliography has **14 relevant peer-reviewed journal articles**, all cited and resolving. Eight publications were carried forward from the earlier computation paper (including the same Croes paper with a normalized key); six additional HCI/statistical-method sources were added: Brandtzaeg et al., Ta et al., Pentina et al., Lakens, Wilcoxon, and Friedman. Fourteen other computation/runtime/software references were removed from this manuscript because they did not support the empirical behavioral question. The old paper and its bibliography remain intact.

Entries were manually curated in a Zotero-compatible BibTeX file and compiled with IEEEtran numeric citations. No live Zotero export or synchronization was performed. The audit found 14 unique bibliography keys, 14 unique cited keys, no uncited entries, no missing entries, no local paths, and no duplicate keys. The original AI Loss article is linked through the publisher DOI in the `.bib`; repository documentation is linked in the text and is not counted as peer reviewed.

The supplied `Response_to_Reviewers_P352.md` covers two reviews but describes the prior computational-paper scope; its scope claims are historical and were not treated as approval of this empirical manuscript. The prior Task 4 checklist also concerns the old computational paper. This report evaluates the supplied Stage 6.1/Task 4 specification. A separate local final-exam instruction document was not found in the repository search.

## Cross-reference audit

The structural audit found 12 unique labels: four sections, four equations, two figures, and two tables. All 12 labels are referenced in manuscript text; no duplicate labels, undefined refs, undefined citations, or uncited bibliography entries were found. Figures and tables are introduced through `\ref` before their float environments; equations are introduced and cited with `\eqref` before placement. The compiled log contains no unresolved citation/reference notices.

## Compilation and visual verification

The paper uses `\documentclass[conference]{IEEEtran}` and the official IEEEtran 1.8b conference class at 10 pt, two-column, US Letter. Margins, font size, and column dimensions were not changed. The existing image `enviroment-ieee-latex:bookworm-2026-12` was used (TeX Live 2022, latexmk 4.79). The final PDF has **4 pages** (612×792 pt). All four pages were rendered and visually inspected; equations and captions are readable, the tables and figures are not clipped, the baseline table note clears its rule, and the final references/columns fit on page four.

No compilation errors, undefined references/citations, duplicate labels, or overfull boxes remain. The log retains three non-actionable underfull diagnostics (two paragraph/line-fit and one float-page vertical-fit warning); these correspond to no visible clipping or overlapping content. The separate architecture source also compiles as vector PDF.

The Overleaf ZIP was extracted to a separate directory and compiled independently with the same Docker image and `latexmk`; it produced **4 pages** and the same PDF byte size as the project build. It contains the LaTeX sources, BibTeX, README, final PDF, and three required vector PDFs, with no CSV, response rows, credentials, private metadata, or build cache.

## Provisional Task 4 score

| Criterion | Maximum | Provisional | Evidence / deduction |
|---|---:|---:|---|
| IEEE formatting and layout | 20 | 20 | Exact four pages; official two-column IEEE conference class; standard geometry. |
| IMRaD structure and technical content | 30 | 27 | Four sections, RQs/contributions, equations, architecture, parameters, fair baseline, results and threats; −3 because strict eligibility robustness is unavailable and descriptive SD/median values are verified in the report but not all tabulated in the compressed paper. |
| Cross-referencing and visual elements | 25 | 24 | All 12 labels resolve; vector diagrams/plots and booktabs tables; −1 for dense four-page layout and compact graph labels. |
| Zotero/BibTeX integration | 15 | 14 | Fourteen relevant peer-reviewed sources, all cited, clean IEEE BibTeX; −1 because no live Zotero synchronization/export was performed. |
| Academic style and typesetting | 10 | 9 | Hedged academic English and consistent notation; −1 for the three non-actionable underfull diagnostics. |
| **Total** | **100** | **94** | Provisional self-assessment only, not an instructor grade. |

## Remaining limitations and release status

Participant uniqueness, original-study eligibility/residency, precise upstream revision correspondence, license/reuse terms, consent compatibility, privacy-handling basis, and institutional ethics status remain unverified or unresolved. The researcher-reported instructor confirmation is limited to course suitability; it is not formal ethics approval or data-use authorization. The manuscript claims no causal effect, actual bereavement, clinical construct, or population-wide inference. No respondent-level data are included in the manuscript or archive.

**Stage 6.2 readiness: CONDITIONAL GO** — paper and package are technically verified; the unresolved provenance and governance questions remain explicitly documented for the next stage. No commit, push, or merge was performed.

The requested ZIP has a specific .gitignore exception so it is visible as a deliverable; the local compilation/visual-QA directory remains ignored. git diff --check reported no whitespace errors (it emitted only the repository's existing LF-to-CRLF advisory for data/external/ai_loss_e2_manifest.template.json).
