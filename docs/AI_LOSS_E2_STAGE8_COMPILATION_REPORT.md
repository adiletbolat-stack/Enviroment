# Stage 8 вЂ” Final IEEE paper compilation report

**Historical Stage 8 validation snapshot:** Test counts and paper compilation checks in this report refer to the Stage 8 paper-compilation task. The latest owner-performed project validation is recorded in the [final reproducibility audit](FINAL_REPRODUCIBILITY_AUDIT.md): Docker build succeeded, pytest reported 69 passed/0 failed/0 skipped, aggregate evidence checks passed, and six public-verification figure files were regenerated. These later checks do not replace or claim a new paper compilation.

## Outcome

The Stage 6 paper compiled successfully into an actual four-page IEEE conference PDF. It uses the official `IEEEtran` conference class and its standard two-column layout. All four rendered pages, bibliography order, figures, table, equations, and cross-references were inspected. The final build has no LaTeX/BibTeX warnings, undefined citations/references, missing graphics, or overfull/underfull boxes.

## Compilation environment

- Host: Windows with Docker Desktop and WSL 2; Docker Engine client/server 29.8.2.
- Docker resources reported: 8 CPUs and 7.68 GiB RAM; the benchmark environment also records Intel Core i5-9300H and no cgroup CPU or memory limit.
- Container base: `debian:bookworm-slim`, pinned to `sha256:e67eeead736ff7bbe258ef088bff683635c561b1fcfefad0806c1df4ab49ce0e`.
- TeX: TeX Live 2022/Debian; pdfTeX 3.141592653-2.6-1.40.24; BibTeX 0.99d; latexmk 4.79; IEEEtran class v1.8b and `IEEEtran.bst`.
- Debian packages: `latexmk` 1:4.79-1; `texlive-fonts-recommended` 2022.20230122-3; `texlive-latex-base` and `texlive-latex-recommended` 2022.20230122-3; `texlive-latex-extra` and `texlive-publishers` 2022.20230122-4; `texlive-pictures` 2022.20230122-3; `poppler-utils` 22.12.0-2+deb12u3.
- The LaTeX environment is isolated in `docker/ieee-latex/Dockerfile`; the research Python image was not changed.

## Reproduction commands

From the repository root in PowerShell with Docker Desktop running:

```powershell
.\scripts\build_stage6_paper.ps1 -Clean
```

The script builds the image and runs the equivalent compilation command:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error \
  -outdir=/workspace/reports/ieee/stage6_bootstrap_build/current main.tex
```

It then runs `pdfinfo`, `pdftotext -layout`, and `pdftoppm -r 200 -png`, copies the compiled PDF to `reports/ieee/stage6_bootstrap/main.pdf`, and returns a nonzero status if the build fails or the page count is not four.

## Compilation and layout history

| Pass | PDF pages | Result |
|---|---:|---|
| Initial full compile | 4 | PDF generated, but the architecture TikZ diagram had a 212.39 pt overfull horizontal box; there was one underfull box, two overfull vertical boxes, and a `balance` package warning because balancing was called in the second column. |
| Layout iteration | 4 | Diagram and float layout were revised; compilation remained four pages, while box warnings still required correction. |
| Final build | 4 | Vertical architecture diagram, figures sized to one column, textual figure mention moved before the figure, and `\balance` placed immediately before the bibliography. No actionable warnings or box warnings remain. Bibliography is sequential and last-page columns are visually balanced. |

The initial PDF metadata and log are preserved in `reports/ieee/stage6_bootstrap_build/initial/`. The final PDF metadata and log are in `reports/ieee/stage6_bootstrap_build/current/`. All recorded layout passes remained four pages; the final file is 235,584 bytes, US Letter (612 Г— 792 pt), PDF 1.5.

## Final compile and log audit

- Exit status: success.
- Pages: 4, confirmed by `pdfinfo` (not estimated from source).
- LaTeX errors: 0.
- LaTeX/package/pdfTeX warnings in final log: 0.
- BibTeX warnings: 0.
- Undefined citations/references and unresolved rerun requests: 0.
- Overfull/underfull boxes: 0.
- Missing packages/figures and duplicate labels: 0.
- `IEEEtran` prints its standard informational reminder about final column equalization; it is not a build warning. The final columns were visually inspected.

## Content and evidence checks

- The source uses `\documentclass[conference]{IEEEtran}` and `\bibliographystyle{IEEEtran}`. The historical IEEE article was not edited.
- The abstract is 179 words and contains the synthetic-workload qualification; there are six Index Terms.
- The paper contains four contributions, RQ1вЂ“RQ3, three numbered equations, a participant-bootstrap architecture diagram, one comparison table, and two vector result figures.
- The 16 cited bibliography entries comprise 15 peer-reviewed publications and one separately identified preregistration. The preregistration is not counted as peer reviewed. BibTeX generated the final IEEE numeric bibliography. No live Zotero synchronization is claimed.
- All figures, the table, equations, and sections are referenced in prose before their visual placement; compiled cross-references resolve.
- Aggregate benchmark claims were checked against the Stage 5 CSVs. The paper preserves 12 configurations, 20 warm-ups and 100 paired measurements per configuration, zero maximum observed numerical discrepancy, 1.04xвЂ“10.08x median paired speedups, and `O(Bn)` time complexity for both implementations. The new discussion distinguishes timing-pair uncertainty from cross-machine uncertainty and does not claim a cause for the speedup decline.
- The paper states that no respondent-level records were processed, no behavioral results were reproduced, the protocol is unapproved, and R/Python parity is unverified. The benchmark was not rerun for Stage 8.
- The limitations now state that contrast-specific complete-case samples may differ when item/entity responses are missing; the fully observed synthetic vectors do not validate missing-data handling.
- The previously reported Docker test result remains 79 passed, no skips; tests were not rerun as part of typesetting.

## Visual inspection

Every 200-DPI page preview in `reports/ieee/stage6_bootstrap_build/current/` was inspected individually.

| Page | Findings |
|---|---|
| 1 | Title and carried-forward author block render; abstract and six terms are legible; introduction includes the gap, contributions, RQs, outline, and citations. The methodology begins at the bottom of the second column and continues naturally. Figure 1 is mentioned before it appears on page 2. |
| 2 | Equations (1)вЂ“(3) are numbered and legible; paired estimator, CI, implementation complexity, benchmark design, and execution environment are present. Architecture diagram fits within its column and is not clipped. |
| 3 | Runtime table and both plots are legible; all three visuals are cited in prose before placement. Results discuss numerical agreement, speedup intervals, memory, and scaling. No column overflow or overlap. |
| 4 | Internal/external validity, RQ answers, and future work continue before the complete numbered bibliography. The reference list is sequential (1вЂ“16); columns end at comparable heights. The lower part of the page retains open space, reflected in the conservative layout score; no artificial spacing or font compression was used. |

No clipped text, overlapping items, truncated figures/table, isolated subsection heading, or content outside the IEEE columns was observed.

## Task 4 grading audit

| Category | Max | Score | Evidence and remaining deduction |
|---|---:|---:|---|
| IEEE formatting and layout | 20 | 18 | Exact four pages, IEEEtran two-column layout, clean log, and balanced columns verified. Two points deducted for open space below the final-page content. |
| IMRaD structure and technical content | 30 | 28 | Required sections, contributions, estimator, experimental details, comparisons, limitations, and conclusions are present and evidence-aligned. |
| Visuals and cross-references | 25 | 23 | Figures/table/equations are legible, cited before placement, and resolve. Two points reserved for the compact size of plots in a two-column paper. |
| Bibliography and Zotero/BibTeX | 15 | 14 | 15 peer-reviewed items plus one clearly labeled preregistration; all entries cited and IEEE formatted. Live Zotero synchronization was not independently verified. |
| Academic style and typesetting | 10 | 8 | Hedged, qualified scientific claims and clean typesetting. Author details remain to be confirmed before external submission. |
| **Total** | **100** | **91** | Evidence-based readiness estimate, not an instructor grade. |

The paper satisfies the compiled four-page and source requirements. Before external submission, confirm author names, affiliation, course, and email addresses carried forward from the existing student paper, and check any course-specific submission rules. This is a draft package, not a camera-ready conference acceptance.

The regenerated Overleaf archive was extracted into a clean directory and compiled independently in the pinned container. It also produced four US-letter pages (235,584 bytes), with zero diagnostics; the archive contains 21 project files and excludes generated PDFs and LaTeX auxiliary files.

## Artifacts

- Final PDF: `reports/ieee/stage6_bootstrap/main.pdf`
- Overleaf ZIP: `reports/ieee/stage6_bootstrap_overleaf.zip`
- Final compilation log: `reports/ieee/stage6_bootstrap_build/current/main.log`
- Final PDF metadata/page count: `reports/ieee/stage6_bootstrap_build/current/pdfinfo.txt`
- Build environment: `reports/ieee/stage6_bootstrap_build/current/build-environment.txt`
- Independent archive validation: `reports/ieee/stage6_bootstrap_build/current/archive-validation.txt`, `archive-main.log`, and `archive-bibtex.blg`
- Final rendered pages: `reports/ieee/stage6_bootstrap_build/current/page-1.png` through `page-4.png`
- Build environment: `docker/ieee-latex/Dockerfile`
- Reproduction script: `scripts/build_stage6_paper.ps1`
- Updated project instructions: `reports/ieee/stage6_bootstrap/README.md`
- Updated compliance checklist: `docs/AI_LOSS_E2_TASK4_COMPLIANCE_CHECKLIST.md`
- Updated submission checklist: `docs/AI_LOSS_E2_FINAL_SUBMISSION_CHECKLIST.md`

## Proposed Git change set

If a commit is authorized later, limit it to the Stage 6 paper source/PDF/archive, Stage 8 build evidence, `docker/ieee-latex/`, `scripts/build_stage6_paper.ps1`, the Stage 6/8 documentation and checklists, and the narrowly scoped `.gitignore` entries for generated LaTeX auxiliaries. Do not include unrelated dirty files or historical paper files. No commit, push, merge, or tag was created for this task.

## Stage 8.1 final refinement (2026-12-15)

This section supersedes the earlier Stage 8 build metrics and 91/100 readiness estimate. The final Stage 8.1 PDF is 233,315 bytes, exactly four US-letter pages, compiled by the pinned IEEE Docker image. The Overleaf ZIP was regenerated, extracted to a clean folder, and compiled independently to the same 233,315-byte, four-page PDF.

Targeted edits added a compact, cross-referenced experimental parameter table; changed Figure 1 to shared inputs feeding sequential and bounded-batch vectorized branches; and corrected Eq. (3) to index participant differences as D_{J_{bj},c}, consistent with the preceding definition. Figure 3 now has larger axis labels and legend, retained logarithmic axes and original benchmark values, and no redundant figure-level title or footnote. Its float appears within Results before Limitations. Repeated numerical answers were removed from the Results close and retained explicitly for RQ1вЂ“RQ3 in the Conclusion. Internal benchmark-stage wording was removed from the article.

The final log has zero LaTeX, package, pdfTeX, BibTeX, undefined-reference, or rerun warnings and zero overfull/underfull boxes. No duplicate labels or missing figures were found. The final preview pages were inspected individually at 200 DPI; columns and references are balanced, the figures/table are legible, and no clipping or overlap was observed. Figure PDFs remain vector graphics; matching PNGs are 300 DPI. The archive contains 15 source, figure, README, and aggregate-evidence files and independently compiles without diagnostics.

Content checks remain: 179-word abstract, six Index Terms, four research contributions, complete IMRaD sections, three equations, architecture diagram, experimental-parameter and baseline-comparison tables, two result graphs, explicit internal and external validity limits, and 15 peer-reviewed references plus one preregistration. All three RQs are answered in the conclusion. The paired benchmark was not rerun; no respondent records were examined. The official IEEEtran conference class, font size, margins, and column dimensions were not changed.

### Updated Task 4 rubric estimate

| Category | Score | Evidence |
|---|---:|---|
| IEEE format and layout | 18/20 | Four-page IEEE conference PDF; clean compilation; final columns balanced. Deduction for unused lower-page whitespace. |
| IMRaD and technical content | 28/30 | Required sections, experiment settings, paired estimator, results, limitations, and all RQ answers. |
| Figures and cross-references | 24/25 | Parallel architecture, two tables, vector plots, legible axes, and resolved internal references. |
| Bibliography | 14/15 | 15 peer-reviewed publications and one separately identified preregistration; Zotero live sync not verified. |
| Academic style | 9/10 | Reduced repetition and publication-oriented wording; author metadata still requires external confirmation. |
| **Total** | **93/100** | Evidence-based readiness estimate, not an instructor grade. |

Final build outputs: final PDF and source at reports/ieee/stage6_bootstrap/, ZIP at reports/ieee/stage6_bootstrap_overleaf.zip, compiler log and 200-DPI page previews at reports/ieee/stage6_bootstrap_build/current/, and independent ZIP compilation at reports/ieee/stage6_bootstrap_build/archive_recheck/.

