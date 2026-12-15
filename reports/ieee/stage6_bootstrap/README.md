# Stage 6 IEEE paper project

This folder is a standalone, Overleaf-compatible source project for the Stage 6 paper. It is separate from the historical project in `reports/ieee/`.

## Compile in Overleaf

Upload the Overleaf ZIP as a new project, or upload the contents of this directory. Set main.tex as the main document and use pdfLaTeX. The expected sequence is pdfLaTeX, BibTeX, then pdfLaTeX twice. The figures are included as vector PDF files and as 300-DPI PNG previews.

## Compile from this repository

From the repository root on Windows with Docker Desktop running, execute:

```powershell
.\scripts\build_stage6_paper.ps1
```

The script builds the isolated `enviroment-ieee-latex:bookworm-2026-12` image from `docker/ieee-latex/Dockerfile`, uses `latexmk` to resolve pdfLaTeX, BibTeX, and cross-reference passes, then checks the page count with `pdfinfo`. The compiled PDF is written to `reports/ieee/stage6_bootstrap/main.pdf`; logs, PDF metadata, and 200-DPI page previews are saved under `reports/ieee/stage6_bootstrap_build/current/`.

## Source layout

- `main.tex`: IEEE conference document and title/abstract.
- `sections/`: Introduction, Methodology, Results and Discussion, Limitations and Conclusion.
- `references.bib`: cited sources; 22 cited publications; the unconfirmed preregistration has been removed.
- `figures/`: benchmark figures in vector PDF and 300-DPI PNG formats.
- `evidence/`: submission-safe aggregate benchmark tables; no respondent-level data.

## Evidence and reproduction

The paper reports the archived Stage 5 synthetic-kernel benchmark as primary evidence and a separately identified full verification run. No respondent-level records were processed. The source repository's Docker image and pipeline are required to reproduce the measurements; this paper ZIP alone contains no survey data and is not a benchmark execution environment. From the repository root, follow the instructions in `docs/AI_LOSS_E2_REPRODUCIBILITY.md` and the Stage 5 evidence report at `docs/AI_LOSS_E2_STAGE5_EXECUTION_REPORT.md`. Results are environment-specific and should be interpreted with the limitations in Section IV.

The separate verification logs and tables are under `evidence/verification_full/`. From repository root run `python scripts/verify_bootstrap.py full reports/ieee/stage6_bootstrap/evidence/verification_full` to reconstruct the supplied verification summaries. The older paper is preserved in `../stage6_bootstrap_pre_final/`.

## Verification status

The dedicated Debian Bookworm Docker build was verified with TeX Live 2022, `latexmk` 4.79, pdfTeX 1.40.24, BibTeX 0.99d, and IEEEtran 1.8b. The previous Stage 8.1 build is historical. The revised four-page paper was compiled with pdfLaTeX and BibTeX (IEEEtran) and visually inspected in a separate local environment. See `docs/FINAL_PAPER_REVISION_REPORT.md` for the current review. Docker was not rerun during this revision.

