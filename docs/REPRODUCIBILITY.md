# Reproducibility

This guide separates public review of the aggregate evidence from reproduction that requires the restricted source dataset. Python, pytest, and analysis commands are run in Docker using the repository's Python 3.11.9 environment.

## Workflow A — Review without source data

From a clone at the repository root:

~~~powershell
docker build -t ai-companion-markers .
docker run --rm -v "$($PWD.Path):/work" -w /work ai-companion-markers python -m pytest -q -rs
docker run --rm -v "$($PWD.Path):/work" -w /work ai-companion-markers python scripts/verify_evidence.py
~~~

The final audit run reported 99 passed, 0 failed, and 0 skipped tests. The curated aggregate evidence is under evidence/empirical/; the imported final manuscript PDF is under reports/ieee/final_empirical/. The final manuscript Overleaf archive was not present in the supplied files; the Stage 6.1 archive is an earlier version and is not a substitute.

## Workflow B — Full empirical reproduction

The source dataset is not distributed. A permitted local copy must be placed at data/external/data.csv. The reported file fingerprint is SHA-256 41d5848a1d27f3b22f02015a21eec14ec09fdcfe8b0002cd3e60b0c046297dbf. The file's exact upstream revision is unverified.

The actual CLI accepts --mode empirical, --input, --manifest, and --output. After a local execution manifest has been completed with the frozen protocol/profile and matching checksum, run:

~~~powershell
docker run --rm -v "$($PWD.Path):/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode empirical --input data/external/data.csv --manifest data/external/approved_manifest.json --output results/ai_loss_e2/reproduced
~~~

This command form was checked against the CLI implementation and help. The example manifest path is not included and does not assert that external reuse, consent, privacy, or ethics questions have been resolved. The local final verification used a separate ignored output directory and did not overwrite canonical results. The source SHA-256 matched the expected fingerprint. Descriptive, contrast, reliability, bootstrap-sensitivity, and missingness-sensitivity tables matched the stored canonical run exactly.

The frozen analysis uses 20 allowlisted fields, observable screening, two-item composites, six complete within-record paired contrasts, 5,000 participant-level bootstrap resamples with seed 42, paired t reference intervals, Holm correction, and Cohen's dz. No imputation is used. Bootstrap robustness checks use three replicate counts and three seeds. The strict verified-eligibility profile remains separate and unavailable without custodian-derived eligibility fields. The empirical CLI command above also generates the condition-means, paired-contrast, and bootstrap-robustness figures in the run's empirical/figures directory.

The separate final verification run is under ignored results/ai_loss_e2/final_verification/ and is not a public artifact. Only disclosure-reviewed aggregate outputs are eligible for export. The raw CSV and individual records remain local.

## Workflow C — Manuscript reproduction

The authoritative imported manuscript is reports/ieee/final_empirical/FINAL_PAPER.pdf. It was verified as four US-letter pages and visually inspected. The final Overleaf ZIP and source files were not present in the supplied materials, so independent LaTeX recompilation and BibTeX verification of this final version could not be performed. Do not substitute the Stage 6.1 archive.

The IEEE conference project should compile with IEEEtran in conference mode and its supplied bibliography database/style. A complete source archive should include its main TeX file, section sources, figures, bibliography, and supplied main.bbl. With that archive extracted into the final empirical manuscript directory, the standard build form is:

~~~sh
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
~~~

This is the expected build workflow, not a verified build command for the missing final archive. The exact final package list, bibliography configuration, citation warnings, and source labels remain unverified. The older Stage 6.1 source and its compilation report are historical only.

The earlier Stage 6.1 manuscript source archive remains under reports/ieee/stage6_empirical_overleaf.zip for historical comparison only. Its prior compilation result does not establish compilation of the imported final manuscript.

## Workflow D — Historical benchmark reproduction

The original sequential/vectorized synthetic timing benchmark is supplementary historical work, distinct from the empirical survey analysis. Its instructions and evidence remain in reports/ieee/stage6_bootstrap/ and the historical section of README.md. The verified CLI is:

~~~powershell
docker run --rm -v "$($PWD.Path):/work" -w /work ai-companion-markers python scripts/reproduce.py full
~~~

The script's help was checked in Docker; the full benchmark was not rerun during this stage. The benchmark uses synthetic vectors; its performance results are not survey findings. Do not combine its timing data with empirical inference results.

## Environment

The final empirical execution used Python 3.11.9, NumPy 1.26.4, pandas 2.2.1, SciPy 1.12.0, statsmodels 0.14.1, Docker Desktop with Linux containers on WSL 2, 8 visible CPUs, and 8,242,027,544 visible RAM bytes. Dependencies are pinned in requirements.txt. The Docker build context excludes data/external and generated results.
