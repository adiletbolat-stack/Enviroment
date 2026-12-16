# Stage 6.1 — Task 4 Compliance Checklist

This is an evidence-based author self-assessment against the supplied Task 4 rubric. It is not an official instructor grade. Evidence refers to `reports/ieee/stage6_empirical/` and its compiled `main.pdf`.

## Requirements and evidence

| Requirement | Status | Evidence | Remaining issue |
|---|---|---|---|
| Exactly four pages, including references | Verified | `pdfinfo`: 4 US Letter pages; project build and independent archive build. | None. |
| Official IEEE two-column conference template | Verified | `main.tex`: `\documentclass[conference]{IEEEtran}`; IEEEtran 1.8b, 10 pt. | None. |
| Four main numbered sections, IMRaD sequence | Verified | Introduction, Methodology, Results and Discussion, Limitations and Conclusion. | None. |
| Abstract 150–250 words | Verified | 207 words, one paragraph. | None. |
| Index Terms 4–6 | Verified | Six terms. | None. |
| Three or four contributions | Verified | Four `itemize` contributions in Section I. | None. |
| Explicit RQ1 and RQ2 plus answers | Verified | Questions in Section I; separate answers in Section IV. | RQ2 does not resolve unavailable eligibility sensitivity. |
| Real dataset and transparent screening | Verified | 463 source records/81 fields, 20 allowlisted columns, 120 observable screened records, six criteria, duplicate-flag source-semantics correction. | Unique participants and original population eligibility are unverified. |
| Mathematical formulation | Verified | Four numbered and referenced equations for composite, paired estimand, bootstrap interval, paired-t interval and `d_z`. | Marginal intervals only. |
| Empirical architecture diagram | Verified | Vector PDF Figure 1 shows local privacy boundary, data flow, paired differences, shared seed indices, two implementations, inference checks and aggregate export. | Dense labels are compact but legible at page scale. |
| Parameter table | Verified | Table I records cohort, conditions/contrasts, primary B, CI, seed, batch cap, paired t, `d_z`, Holm, alpha and complete-pair handling; sensitivity grid appears in prose. | None. |
| Fair baseline comparison | Verified | Table II compares paired-t and percentile-bootstrap 95% intervals for the same six mean paired differences and n=120. | No superiority claim is made. |
| Empirical figures and interpretation | Verified | Figure 2 condition means and paired contrasts; descriptive results, CIs, reliability and robustness interpreted in Section III. | Compact layout limits full display of all descriptive statistics. |
| Internal/external validity and governance limits | Verified | Section IV covers hypothetical outcomes, pair/measurement assumptions, selection, uniqueness, eligibility, provenance, consent, license, privacy basis, ethics status, and limited instructor confirmation. | Open issues remain open. |
| Future work | Verified | Custodian provenance/eligibility, independent verified cohort, broader interval coverage/generalizability. | Not claimed completed. |
| Peer-reviewed references | Verified | 14 relevant journal articles; all cited; no uncited entry. | No live Zotero sync. |
| BibTeX/IEEE citations | Verified | Clean `.bib`, IEEEtran numeric style, 14/14 cited keys resolve, no local file paths. | Manually curated; Zotero export not performed. |
| Automatic cross-references | Verified | 12 unique labels (4 sections, 4 equations, 2 figures, 2 tables); all referenced, zero undefined or duplicate labels. | None. |
| Build and visual quality | Verified with minor diagnostics | Clean project and independent archive builds; 4 pages; rendered all pages; no overfull boxes, clipping, overlap, or reference errors. | Three non-actionable underfull warnings remain. |
| Privacy in archive | Verified | ZIP contains manuscript, aggregate/vector figures, bibliography and README only. | Source dataset remains local and excluded. |

## Rubric score

| Criterion / subcriterion | Maximum | Provisional score | Evidence and deduction |
|---|---:|---:|---|
| 1. Page budget | 10 | 10 | Exactly four pages in both builds. |
| 1. Template compliance | 10 | 10 | Official two-column IEEEtran conference class; no geometry/font changes. |
| **Criterion 1 subtotal** | **20** | **20** | |
| 2. Introduction and contributions | 10 | 9 | Clear narrow gap, both RQs, four contributions; modest deduction for dense presentation. |
| 2. Methodology and rigor | 10 | 9 | Cohort, screening, equations, reproducible setup, privacy safeguards; strict eligibility profile unavailable. |
| 2. Results, discussion and limitations | 10 | 9 | Actual findings, baseline, robustness and validity limits; paper compresses full descriptive details. |
| **Criterion 2 subtotal** | **30** | **27** | |
| 3. Figure/table quality | 10 | 9 | Vector figures, clear captions, booktabs tables; compact labels/layout. |
| 3. Cross-referencing rigor | 15 | 15 | All 12 labels unique/referenced; zero unresolved citations or references. |
| **Criterion 3 subtotal** | **25** | **24** | |
| 4. Citation completeness | 10 | 10 | 14 relevant peer-reviewed publications, all used and resolved. |
| 4. BibTeX cleanliness | 5 | 4 | Clean IEEE-compatible bibliography; no live Zotero export/sync claim. |
| **Criterion 4 subtotal** | **15** | **14** | |
| 5. Academic tone | 5 | 5 | Formal, qualified interpretation; no causal/clinical overclaims. |
| 5. Typesetting precision | 5 | 4 | Consistent math and citations; three non-actionable underfull diagnostics. |
| **Criterion 5 subtotal** | **10** | **9** | |
| **Total** | **100** | **94** | **Provisional self-assessment; not an instructor grade.** |

## Build records

- Main PDF: `reports/ieee/stage6_empirical/main.pdf` — 4 pages.
- Overleaf ZIP: `reports/ieee/stage6_empirical_overleaf.zip` — independently compiled, 4 pages.
- Main source: `reports/ieee/stage6_empirical/main.tex`.
- Compilation image: `enviroment-ieee-latex:bookworm-2026-12` (TeX Live 2022; latexmk 4.79).
- Final log: three non-actionable underfull diagnostics; no compilation errors, unresolved citations/references, or overfull boxes.

## Stop point

Stage 6.1 is complete. Stage 6.2 has not been started. The score is provisional and does not replace instructor review. No commit, push, or merge was made.
