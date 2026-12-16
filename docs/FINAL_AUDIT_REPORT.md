# Final repository audit

**Audit date:** 2026-12-16  
**Branch:** feat/ai-loss-empirical-analysis  
**Publication actions:** none; no files were staged, committed, pushed, merged, or tagged.

## Summary

The available empirical repository revision, aggregate evidence, current README, and supplied final paper PDF were audited. Full submission integration is incomplete because the final manuscript source archive, editable presentation, speaker script, defense Q&A, and Stage 6.2 report were not supplied. The paper PDF is verified as four pages and rendered/visually reviewed. The five-slide presentation PDF was reviewed from its supplied local copy and deliberately left outside this repository at the researcher's direction.
## Repository and changes

The working tree contains pre-existing empirical implementation changes across the E2 profile, loader, scoring, inference, reporting, CLI, tests, and ignore rules. Those changes were preserved. This stage adds the empirical-facing README, governance/reproducibility/submission documentation, curated aggregate evidence, a checksum verifier, the final paper PDF and the presentation PDF kept outside the repository by instruction, and the empirical response letter. The previous Stage 6.1 manuscript is retained and identified as historical.

There were no staged changes at the audit start. The current stage did not stage or commit any files.

## Final artifact inventory

Available and imported:

- reports/ieee/final_empirical/FINAL_PAPER.pdf вЂ” 4 US-letter pages; rendered and visually inspected.
- submission/RESPONSE_TO_REVIEWERS.docx вЂ” imported empirical response; 34 individual response-status paragraphs.
- evidence/empirical/ вЂ” five aggregate tables, six publication figures (PDF and PNG), analysis configuration, aggregate verification summary, manifest, and README.
- docs/empirical_revision/FINAL_REVIEWER_CONSISTENCY_MATRIX.md
- docs/empirical_revision/FINAL_SUBMISSION_CONSISTENCY_REPORT.md
- docs/REPRODUCIBILITY.md
- docs/DATA_GOVERNANCE.md
- docs/FINAL_SUBMISSION_CHECKLIST.md
- submission/README.md

The five-slide presentation PDF was rendered and visually inspected from its supplied local copy; it is not a repository artifact, by researcher instruction.

Missing exact supplied artifacts and expected destinations:

- FINAL_PAPER_OVERLEAF.zip в†’ reports/ieee/final_empirical_overleaf.zip
- FINAL_PAPER_REPORT.md в†’ reports/ieee/final_empirical/FINAL_PAPER_REPORT.md
- final_presentation.pptx в†’ reports/presentation/final_empirical/FINAL_PRESENTATION.pptx
- SPEAKER_SCRIPT.md в†’ submission/SPEAKER_SCRIPT.md
- DEFENSE_QA.md в†’ submission/DEFENSE_QA.md
- Stage 6.2 presentation report в†’ docs/empirical_revision/STAGE_6_2_PRESENTATION_REPORT.md

No replacement files were fabricated. The Stage 6.1 archive is not treated as the source of the final paper.

## Empirical evidence and reproduction

The local source file hash equals the expected SHA-256:

41d5848a1d27f3b22f02015a21eec14ec09fdcfe8b0002cd3e60b0c046297dbf

The final empirical CLI run on the audited code completed in Docker and wrote to ignored results/ai_loss_e2/final_verification_stage7/, leaving canonical results unchanged. Input cohort: 463 records; observable cohort: 120 screened records. The five public aggregate tables (descriptive, paired contrasts, reliability, bootstrap sensitivity, missingness sensitivity) matched the stored canonical run exactly. All 54 bootstrap sensitivity cells preserved direction and excluded zero; widths ranged from 8.40 to 11.83. Friedman П‡ВІ(6)=80.9416, p=2.28276e-15. Maximum sequential/vectorized discrepancy was 0.0 at tolerance 1e-12. Strict verified-eligibility sensitivity remains unavailable.

Only disclosure-reviewed aggregates were copied to evidence/empirical. The screening-summary JSON, participant records, individual scores, raw dataset, and small-cell screening counts were not copied. The missingness table passed the k=10 count check.

## Tests and environment

Exact test command:

~~~powershell
docker run --rm -v "$($PWD.Path):/work" -w /work ai-companion-markers python -m pytest -q -rs
~~~

Result: **99 passed, 0 failed, 0 skipped**, 29.40 seconds. Environment: Python 3.11.9, NumPy 1.26.4, pandas 2.2.1, SciPy 1.12.0, statsmodels 0.14.1; Docker Desktop/Linux on WSL 2; eight visible CPUs and 8,242,027,544 visible RAM bytes. A sanitized record is in evidence/verification_full/pytest.txt.

The empirical manifest and source hash were checked. The dataset is ignored and untracked. The Docker build context excludes data/external. The curated evidence checksum verifier passes.

## Paper and presentation review

PDF metadata confirmed exactly four paper pages and five presentation slides. The four article pages and all five slides were rendered at 110 DPI and visually inspected. No clipped text, overlap, or unreadable figure/table was observed. The final manuscript follows an IEEE two-column layout. It contains a single 207-word abstract per the supplied response, six Index Terms, four contributions, four IMRaD-compatible sections, four displayed equations, two figures, two tables, and 14 numbered references.

Because the final source ZIP and LaTeX log were absent, no claim is made that this exact final PDF was independently recompiled, that its BibTeX run was checked, or that all source labels and compilation warnings were audited. Visual layout and page count are verified; source-level compilation is incomplete.

The imported response DOCX was parsed to verify its reviewer sections and 34 status paragraphs. It was not rendered to page images: the available Docker images do not contain LibreOffice/soffice. Therefore DOCX pagination and visual layout were not verified.

## Reviewer integration

Both original anonymous review PDFs were available for review. Counts: Reviewer 1, six major plus ten minor; Reviewer 2, eight major plus ten minor. The empirical response contains 34 status paragraphs. Independently recounted distribution: 19 Addressed, 11 Partially addressed, and four Superseded by revised research scope. These are author-side statuses; reviewer acceptance is not claimed. See the consistency matrix.

## Privacy, security, and governance

- data/external/data.csv is ignored and untracked; its Git history path query is empty.
- No raw survey data, participant-level outputs, or original reviews were copied into the submission package.
- Git ignore rules exclude the source data, local results, secrets, and generated caches.
- The source CSV is excluded from the Docker build context.
- Curated aggregate exports contain no participant-level rows; the disclosure threshold is k=10.
- Reuse terms, consent compatibility, provenance, privacy basis, and institutional ethics status remain unresolved. Instructor course-suitability confirmation is not represented as ethics approval.
- No specific applicable policy or dataset term establishing a categorical execution prohibition was identified. Technical execution status and external authorization status remain distinct.

## Final examination assessment

The supplied four-page Final Exam brief was audited. Its English requirements specify exactly four pages, a public GitHub repository, a five-minute pitch plus three-minute Q&A, and 3вЂ“5 slides. The Russian translation later says 4вЂ“5 pages and gives a four-slide timing outline; where these conflict, this audit follows the explicit English вЂњexactly 4 pagesвЂќ requirement and the common 3вЂ“5 slide range. The supplied paper is four pages and the supplied deck has five slides. Its timing labels cover 0:00вЂ“5:00 and split the 2:30вЂ“4:00 results block across two slides. No oral rehearsal or Q&A occurred.

The Task5_reviews_for_authors archive contains the two P352 peer-review PDFs, not an author commitment/response document. The repository has a previous response letter for the historical synthetic paper, but it does not establish the final Task 5 commitments for this empirical revision. The response-to-reviewers comparison against submitted Task 5 promises therefore remains unverified. Do not infer that reviewers accepted the changed research scope.

Artifact requirements have prior recorded evidence: the empirical method and results are documented, current reviewer responses are mapped, the earlier Stage 7 test run passed, and the supplied paper and presentation PDFs met the observed page/slide counts. Stage 7.2 did not rerun tests because Docker was unavailable. The full package remains incomplete until the missing source, editable presentation, script, Q&A, and Stage 6.2 report are supplied. The repository is not public, despite the brief's public-GitHub requirement.

Provisional artifact-only estimates: methodology 23/25; reviewer integration 18/25; code/documentation 8/10; reproducibility 7/10; presentation structure 4/5; visual quality 4/5. These sum to 64/80 assessable artifact points. Reviewer commitments cannot be cross-checked; full empirical reruns require a local source file; the final Overleaf source is missing. Presentation timing has not been rehearsed. Technical mastery during questioning and critical defense during the oral examination are not scored.

Task 4 assessment is evidence-based but not fully source-audited: four-page IEEE visual format is verified; 14 numbered references, six Index Terms, abstract and sections are visible; source-level bibliography/label/compile-warning checks remain incomplete without the Overleaf archive.

| Task 4 criterion | Maximum | Evidence and verified compliance | Remaining limit | Provisional assessment |
|---|---:|---|---|---:|
| IEEE formatting and layout | 20 | Imported PDF is exactly four letter pages and visually uses a two-column IEEE conference layout | No final source or TeX log to verify class options or box warnings | 18 |
| IMRaD and technical content | 30 | Four main sections, two RQs, four contributions, equations, method, results, discussion, limitations, and conclusion | Four-page constraint limits methodological detail | 28 |
| Cross-referencing and visuals | 25 | Architecture diagram, results figure, parameter table, paired-results table, and readable captions appear in the PDF | Source labels and automated cross-reference targets cannot be checked without TeX source | 23 |
| Bibliography and Zotero compatibility | 15 | Fourteen numbered references are visible; sources are cited in the article | Final .bib and live Zotero/BibTeX workflow were not supplied for verification | 13 |
| Academic style | 10 | Scientific interpretation distinguishes association, uncertainty, and study limitations | Source-level typography lint unavailable | 9 |
| **Provisional total** | **100** | **PDF-level audit only** | **Not an external grade or complete source audit** | **91** |

ABET 3.2 was checked against the supplied indicator PDF. The rubric assesses presentation organization/logical flow, verbal delivery, audience adaptation/visual translation, and Q&A; the oral portion is 25% of its parent task. The deck visibly covers problem/gap, method, results, robustness, and conclusions with readable visual summaries. The speaker script and defense Q&A are missing, and spoken delivery, timing, audience interaction, and live Q&A remain unassessed.

ABET 4.3 was checked against the supplied indicator PDF. Its four dimensions are baseline selection/problem framing, methodological trade-offs/resource constraints, risk and scope boundaries, and ethical/professional responsibility. The paper justifies a paired-t reference for the same paired mean estimand as the bootstrap, explains inferential limits, and discloses cohort/provenance risks. External reuse, consent, privacy-basis, and ethics conditions remain unresolved; the evidence supports transparent boundary-setting, not formal approval or release authorization. No performance score is assigned for oral defense.

## Remaining blockers and readiness

- Final Overleaf source archive and compilation report are missing.
- Editable PPTX, speaker script, defense Q&A, and presentation-stage report are missing.
- External data governance and release conditions remain unresolved.
- Current branch is local and uncommitted; publication was not verified.

Technical submission readiness: **CONDITIONAL GO** вЂ” available PDFs, evidence, tests, and documentation are prepared; package completeness is blocked by missing deliverables.  
Reproducibility readiness: **CONDITIONAL GO** вЂ” the supplied data produced exact aggregate matches and public aggregate checksums verify; independent access to the source data remains restricted.  
Public release readiness: **NO-GO** вЂ” final package files are missing and external reuse/consent/privacy/ethics questions remain unresolved.

## Git release preparation

No paths are staged. This Stage 7.2 cleanup pass did not stage, commit, push, merge, or tag any changes. The proposed cleanup commit message is `Remove obsolete research iterations and simplify final empirical repository`. Do not use the publication command block retained in earlier audit material as authorization; the current researcher instruction requires stopping before staging or publication.