# Final submission consistency report

## Sources reviewed

Compared the supplied four-page paper PDF and the five-slide presentation PDF from its local copy (not integrated in this repository at the researcher's direction), empirical response-to-reviewers DOCX, curated aggregate tables and metadata, frozen profile, reproducibility record, data-governance documentation, and root README. The final paper PDF is the authoritative scientific narrative. Aggregate evidence and the frozen protocol are the numerical sources of truth.

## Consistency findings

| Topic | Cross-artifact finding | Status |
|---|---|---|
| Research identity | Paper and presentation use вЂњAnticipated Mourning of AI Companion LossвЂќ; authors are Anna Merkulova and Adilet Bolat; Narxoz University and SCOM3001 appear in the article/repository materials. | Consistent |
| Research questions | Paper and README state the approved RQ1 and RQ2. Slides summarize both in shorter presentation wording and mark RQ1 answered within cohort and RQ2 partially answered. | Consistent in meaning |
| Dataset | Paper, presentation, profile, and metadata agree on the AI Loss E2 source, 463 source records, 81 source columns, 20 analytical fields, and a 120-record observable cohort. | Consistent |
| Cohort interpretation | All current materials qualify the 120 as screened records, not verified unique participants. | Consistent |
| Scoring and pairing | Current materials describe two-item 0вЂ“100 anticipated-mourning composites and six AI-companion-minus-comparator within-record contrasts. | Consistent |
| Primary inference | Paper, profile, README, and aggregate outputs agree on 5,000 participant-level bootstrap replicates, seed 42, marginal 95% percentile intervals, paired t reference intervals, Holm adjustment over six tests, and Cohen's dz. | Consistent |
| Empirical values | The five selected aggregate CSV tables match the independent final verification run exactly. The paper and slides reproduce the six rounded primary estimates and interval comparisons. | Consistent |
| Robustness | The paper, slide 4, and aggregate verification agree: 54 combinations, all directions preserved, all intervals excluded zero; Friedman П‡ВІ(6)=80.94, p=2.28e-15; maximum implementation discrepancy 0.0. | Consistent |
| Statistical versus computational baseline | The paper compares bootstrap and paired-t uncertainty for the same estimand. The computational sequential/vectorized equivalence check is described separately. The historical runtime benchmark is not presented as empirical psychology. | Consistent |
| Interpretation and limits | All materials qualify results as anticipated mourning in the observable cohort, state RQ2 is partial, and avoid causal or population-wide claims. Low pet reliability and unresolved eligibility are disclosed. | Consistent |
| Governance | Paper, README, presentation, response, and governance guide retain unresolved provenance, reuse, consent, privacy-basis, and institutional-ethics questions. Instructor confirmation is reported only as course-suitability confirmation. | Consistent |
| Public availability | The presentation says the empirical branch is not published; current Git status confirms the work remains local and uncommitted. | Consistent |

## Remaining cross-artifact gaps

1. The response DOCX says a manuscript source archive is reported available. The Stage 6.1 archive is available, but it is an earlier manuscript and does not establish the source archive for the imported authoritative final PDF. The final Overleaf ZIP is missing; the source-availability statement must be clarified in any future response-letter revision.
2. The response DOCX reports the source archive and reproducibility material as available to reviewers. The aggregate evidence and earlier source archive exist locally, but no public empirical branch or publication was verified. Public availability is therefore not established.
3. The editable five-slide presentation, speaker script, defense Q&A, and Stage 6.2 report were not supplied. The PDF can be checked for visual content and page count, but editable slide structure and those preparation materials cannot be audited.
4. Final paper source, bibliography database, and compilation log were not supplied. PDF-level page count and visual layout were checked, but source-level labels, BibTeX warnings, and independent recompilation remain unverified.
5. Original eligibility and unique participants remain unverified; the strict-profile sensitivity is not present. This is disclosed consistently and is a limitation rather than a numerical contradiction.
6. The supplied Task 5 archive contains the two original P352 reviews but no author commitment/response document. The only earlier response in the repository concerns the computational manuscript and explicitly says no earlier Task 5 response letter was located. Promised edits therefore cannot be independently compared against a submitted Task 5 commitment list.

No scientific value was silently altered. The final PDF is retained as supplied.

