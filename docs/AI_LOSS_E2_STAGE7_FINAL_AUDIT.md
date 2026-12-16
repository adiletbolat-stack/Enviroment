# Stage 7 final scientific audit

**Audit date:** 2026-12-15  
**Scope:** Stage 6 IEEE project and evidence in Stages 4–5. No benchmark was rerun; no algorithm or research design was changed. The historical paper under `reports/ieee/` was preserved.

## 1. Scientific accuracy findings

Source inspection of `src/analysis/bootstrap.py` and `src/ai_loss_e2_cli.py`, plus the checked-in Stage 5 tables, supports the manuscript's computational claims:

- Both methods process `B` resamples of `n` participant differences: time is `O(Bn)` for each.
- The implementation generates bounded index batches of at most `q=256`, and the vectorized method gathers/reduces each batch. Both retain `B` estimates for quantiles. Auxiliary storage is `O(B+qn)` for vectorized batching, which is `O(B+n)` for fixed `q`; sequential row gathers need `O(n)` temporary space in addition to bounded index batches and `B` estimates. This makes the manuscript's stated overall `O(B+qn)` auxiliary bound conservative and accurate for the shared batch generator.
- Benchmark pairs call both implementations with the same `run_seed`, so they receive identical resampling indices. Order is balanced and randomized within the measured set.
- `benchmark_comparison.csv` contains 12 rows for `n={100,500,1,000,5,000}` and `B={1,000,5,000,10,000}`. Every row records 20 warm-ups per implementation and 100 measured pairs.
- All 12 rows report maximum absolute difference `0.0`. Observed median paired speedup ranges from 1.0397x to 10.0795x (reported as 1.04x–10.08x).
- The speedup statistic is the median of within-pair sequential/vectorized timing ratios; its interval is the percentile bootstrap interval over those paired ratios.
- Process peak RSS and additional RSS are separately labeled. Absolute process peak RSS is 164.91–173.12 MiB; additional RSS is 21.02–29.25 MiB sequential and 21.34–29.30 MiB vectorized. These process measurements are not presented as an asymptotic auxiliary-memory comparison.
- The results discuss possible gather/indexing/allocation/cache effects as hypotheses, not causal findings.
- RQ1 (observed numerical agreement), RQ2 (runtime speedup), and RQ3 (scaling and memory) are answered explicitly in Results and Conclusion. The manuscript limits equivalence to the tested cases and does not imply universal mathematical equivalence.

No unsupported behavioral inference was found. The manuscript states that workloads were fabricated, no respondent-level records were analyzed, AI Loss is a motivating application, published aggregate findings are not this project's findings, R/Python parity is unverified, the protocol is a proposal, and the original study was not reproduced. It does not claim anticipated-mourning scores measure clinical grief, dependence, or social isolation.

## Current test-suite reassessment — 2026-12-16

The repository owner reported a subsequent pre-patch run of 78 passed, 20 failed, and 3 skipped in 28.19 seconds. Every reported failure was in `tests/test_paper_artifacts.py` or `tests/test_task3.py`; the suite composition had changed since the 81-test Stage 7 run later in this report. The owner separately reported the official aggregate evidence verifier passed 16/16 SHA-256 checks and the 7 descriptive, 6 paired-contrast, and 54 sensitivity rows were consistent.

The legacy synthetic manuscript test module was removed because its 28 checks target retired Part A / synthetic RQ2 manuscript artifacts and the disconnected historical paper generator. In `tests/test_task3.py`, three fixture-only utility regressions remain: row-wise/vectorized author aggregation equivalence, warm-up/error handling, and seeded paired bootstrap reproducibility. Four checks tied to absent Task 3 summary CSVs, measurements, figures, and their historical notebook/README table were removed. The README now marks that latency table as archival context whose source logs and derived CSVs are not in this checkout. Current empirical checks for aggregate integrity and figure regeneration remain in `tests/test_public_evidence.py`; AI Loss screening, scoring, inference, robustness, disclosure, and CLI behavior remain covered in `tests/test_ai_loss_e2.py`.

No expected scientific result or assertion was weakened, and no skip/xfail was introduced. The following paragraph records the agent's status at the time of the legacy-test patch; it has since been superseded by the owner-run validation note below.

At that earlier point, post-patch pytest, official numeric bundle verification, and figure regeneration were pending because Docker was unavailable in the agent environment. A read-only PowerShell check confirmed artifact hashes and row counts only. The agent did not run Python or pytest on the host.

### Latest owner-performed validation update — 2026-12-16

The repository owner subsequently reported: Docker build **SUCCESS** in 156.5 seconds; pytest **69 passed, 0 failed, 0 skipped** in 20.94 seconds; the official verifier matched **16/16 SHA-256 checksums** and confirmed numerical consistency for **7 descriptive summaries, 6 paired contrasts, and 54 sensitivity combinations**; figure regeneration **SUCCESS**, with six files in `results/public_verification/figures`. These results are owner-performed and are not presented as an independent run by the audit author. They do not establish a fresh full respondent-level reproduction or independent public-repository verification.

## 2. Corrections made

1. Corrected the B=5,000, n=100 prose speedup from 9.81x to the table/evidence value 10.08x.
2. Removed an unnecessary BibTeX `and others` after the already complete Wilson et al. author list.
3. Added machine-readable aggregate benchmark, memory, and numerical-equivalence CSVs under `reports/ieee/stage6_bootstrap/evidence/`. These are submission-safe synthetic engineering evidence and contain no respondent records.
4. Updated this report and the compliance checklist to distinguish static checks from requirements that remain unverified until compiled.

## 3. Bibliography verification

All 15 scholarly entries were checked against DOI, publisher, journal, or institutional records. Author order/names, title, publication year, venue, DOI, and available volume/issue/pages agree with the records. Long author lists in the NumPy and SciPy software papers are abbreviated with `and others`, which IEEE bibliography style renders as *et al.* The 2026 Nature Human Behaviour article is online-first and has no volume/pages recorded in the current entry. The Holm issue and pages, and all other available issue/article-number metadata, were checked. The titles are relevant to bootstrap inference, repeated-measures resampling, multiple testing, scientific Python, benchmark methodology, reproducibility, or the motivating chatbot/AI-companion context.

| Entry | Verification | Peer reviewed? |
|---|---|---|
| Efron (1979), bootstrap/jackknife | DOI, Annals of Statistics 7(1), 1–26 confirmed | Yes |
| Efron & Tibshirani (1986), bootstrap accuracy | DOI, Statistical Science 1(1), 54–75 confirmed | Yes |
| Carpenter & Bithell (2000), bootstrap intervals | DOI, Statistics in Medicine 19(9), 1141–1164 confirmed | Yes |
| Field & Welsh (2007), clustered bootstrap | DOI, JRSS Series B 69(3), 369–390 confirmed | Yes |
| Holm (1979), sequential testing | JSTOR record confirms Scandinavian Journal of Statistics 6(2), 65–70; DOI confirmed | Yes |
| Harris et al. (2020), NumPy | Nature record confirms title, author order, 585, 357–362, DOI | Yes |
| Virtanen et al. (2020), SciPy | Nature Methods/PubMed confirm title, 17(3), 261–272, DOI | Yes |
| Kalibera & Jones (2013), benchmarking | ACM DOI and Kent repository confirm ISMM, 63–74 | Yes |
| Wilson et al. (2014), scientific computing | PLOS confirms title, 12(1), e1001745, DOI and complete 13-author list | Yes |
| Sandve et al. (2013), reproducibility | PLOS/PubMed confirm authors, 9(10), e1003285, DOI | Yes |
| De Freitas et al. (2026), AI-companion mourning | Publisher confirms authors, title, journal, DOI, online-first status and peer review | Yes |
| Banks (2024), AI-companion loss | SAGE confirms author, title, 41(12), 3547–3572, DOI | Yes |
| Croes & Antheunis (2021), Mitsuku relationships | SAGE confirms authors, title, 38(1), 279–300, DOI | Yes |
| Skjuve et al. (2021), chatbot companion | Elsevier confirms authors, journal, 149, article 102601, DOI | Yes |
| Skjuve et al. (2022), longitudinal relationship study | Elsevier/institutional record confirms authors, journal, 168, article 102903, DOI | Yes |
| AsPredicted record 199522 | Public preregistration URL and title checked; it is a research record, not a publication | **No** |

All 16 bibliography keys are cited and all citations resolve to an entry by static source check. No live Zotero synchronization was performed or claimed. Primary verification records include [Project Euclid on Efron](https://doi.org/10.1214/aos/1176344552), [Project Euclid on Efron and Tibshirani](https://doi.org/10.1214/ss/1177013815), [Oxford Academic on Field and Welsh](https://academic.oup.com/jrsssb/article-abstract/69/3/369/7109361), [Nature on NumPy](https://www.nature.com/articles/s41586-020-2649-2), [Nature Methods on SciPy](https://www.nature.com/articles/s41592-019-0686-2), [Kent repository on Kalibera and Jones](https://kar.kent.ac.uk/33611/), [PLOS on Wilson et al.](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.1001745), [PubMed on Sandve et al.](https://pubmed.ncbi.nlm.nih.gov/24204232/), and publisher records for [De Freitas et al.](https://doi.org/10.1038/s41562-026-02569-3), [Banks](https://doi.org/10.1177/02654075241269688), [Croes and Antheunis](https://doi.org/10.1177/0265407520959463), [Skjuve et al. 2021](https://doi.org/10.1016/j.ijhcs.2021.102601), and [Skjuve et al. 2022](https://doi.org/10.1016/j.ijhcs.2022.102903). Carpenter/Bithell and Holm metadata were checked against PubMed/publisher and JSTOR records respectively.

## 4. Compilation and visual inspection

No compiled Stage 6 PDF or compilation log was supplied or found. `reports/ieee/main.pdf` belongs to the preserved historical project and is not the Stage 6 paper. The available `ai-companion-markers` image and host do not provide `pdflatex`, BibTeX, `latexmk`, or `tectonic`. Therefore compilation status is **not compiled**, page count is **unverified**, and visual layout, reference resolution in a real build, overfull boxes, and last-page balance are **unverified**. No four-page claim is made. The source uses `IEEEtran` conference and does not alter IEEE geometry or column settings.

Static checks confirm: 179-word abstract; six index terms; unique labels; every `ref`/`eqref` target exists; figures/tables are referenced in prose before their source placement; equation labels are referenced; and all bibliography keys are cited. These checks do not replace a compiled PDF inspection.

## 5. Automated tests

Ran the existing complete test suite in the established Docker image:

```text
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m pytest -q -rs
79 passed in 26.10s
```

No skips were reported. The full benchmark was not rerun because no concrete reproducibility problem was identified; the audit used the Stage 4/5 result tables and source code.

## 6. Submission artifact inventory

- IEEE LaTeX source: `reports/ieee/stage6_bootstrap/main.tex` and `sections/*.tex`.
- Bibliography: `reports/ieee/stage6_bootstrap/references.bib`.
- Vector figures: `reports/ieee/stage6_bootstrap/figures/*.pdf`.
- Submission-safe aggregate evidence: `reports/ieee/stage6_bootstrap/evidence/*.csv` and `README.md`.
- Overleaf import archive: `reports/ieee/stage6_bootstrap_overleaf.zip`.
- Stage 4/5 methods and execution records: `docs/AI_LOSS_E2_REPRODUCIBILITY.md`, `docs/AI_LOSS_E2_STAGE4_READINESS_REPORT.md`, `docs/AI_LOSS_E2_STAGE5_EXECUTION_REPORT.md`, `docs/AI_LOSS_E2_FINAL_EXPERIMENTAL_RESULTS.md`.
- Claim evidence map: `docs/AI_LOSS_E2_PAPER_EVIDENCE_MAP.md`.
- Compiled Stage 6 PDF: **not present; remains required**.

The paper source depends only on files within its own project folder. The CSV evidence has been copied out of ignored `results/` paths. No raw respondent data, private information, or temporary compilation output is included.

## 7. Exact reproduction commands

From PowerShell at the repository root, use the established Docker image. The full benchmark command is documented but was deliberately not rerun for this audit:

```powershell
$imageId = docker image inspect --format '{{.Id}}' ai-companion-markers
docker run --rm -e AI_LOSS_DOCKER_IMAGE_ID=$imageId -v "${PWD}:/work" -w /work ai-companion-markers bash scripts/run_all.sh --profile ai_loss_e2 --mode benchmark --participants 100,500,1000,5000 --replicates 1000,5000,10000 --warmup-runs 20 --measured-runs 100
```

The suite run in this audit was:

```powershell
docker run --rm -v "${PWD}:/work" -w /work ai-companion-markers python -m pytest -q -rs
```

To compile the paper after uploading the Overleaf ZIP: set `main.tex` as the main document, choose pdfLaTeX, then run pdfLaTeX, BibTeX, pdfLaTeX, pdfLaTeX. Save the resulting four-page PDF and build log alongside the submission only after confirming the page count and inspecting every page.

## 8. Proposed Git commit

Proposed message: `Prepare Stage 6 IEEE paper submission package`.

Exact Stage 6/7 paths recommended for that commit:

```text
docs/AI_LOSS_E2_STAGE6_PAPER_REPORT.md
docs/AI_LOSS_E2_TASK4_COMPLIANCE_CHECKLIST.md
docs/AI_LOSS_E2_STAGE7_FINAL_AUDIT.md
docs/AI_LOSS_E2_FINAL_SUBMISSION_CHECKLIST.md
reports/ieee/stage6_bootstrap/
reports/ieee/stage6_bootstrap_overleaf.zip
```

This audit did not commit or push. Other dirty working-tree files from earlier stages were left untouched and should not be swept into this Stage 6 submission commit without separate review.
