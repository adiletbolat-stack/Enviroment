# Anticipated Mourning of AI Companion Loss: A Bootstrap-Based Secondary Analysis

**Anna Merkulova and Adilet Bolat**

Narxoz University В· SCOM3001 вЂ” Research Methods В· Paper P352

This repository contains a secondary analysis of the AI Loss E2 survey. It estimates how respondents rated anticipated mourning for an AI companion compared with six other entities, using within-record paired contrasts and participant-level bootstrap intervals. It also preserves the project's earlier synthetic content-analysis and computational bootstrap benchmark work as historical research.

## Quick start: verify published aggregate evidence

This public-data-independent workflow checks the curated checksums and internal consistency of the aggregate bundle, runs the retained test suite (including synthetic fixtures), and regenerates the three empirical figures from the published aggregate bundle. It does **not** reproduce statistical inference from respondent records.

~~~powershell
docker build -t ai-companion-markers .
docker run --rm -v "$($PWD.Path):/work" -w /work ai-companion-markers python scripts/verify_evidence.py --regenerate-figures
docker run --rm -v "$($PWD.Path):/work" -w /work ai-companion-markers python -m pytest -q -rs
~~~

See the [public aggregate verification record](docs/FINAL_REPRODUCIBILITY_AUDIT.md) and this README's [full local-data reproduction instructions](#dataset-preparation-and-reproduction). The historical default `scripts/run_all.sh` pipeline is synthetic and is not the AI Loss E2 empirical entry point.

The supplied E2 CSV is not distributed here. The checked-in analysis uses an observable screening cohort; source-record uniqueness and original-study eligibility are not verified. Aggregate results do not grant permission to redistribute the dataset.

## Research objectives

1. Estimate within-record differences in anticipated mourning for an AI companion and six comparison entities while preserving repeated-measures pairing.
2. Assess how the estimated differences behave under alternative inferential procedures and the sample-selection checks available from the supplied fields.
3. Provide reproducible aggregate tables, figures, and verification evidence without publishing participant-level records.

## Research questions

**RQ1:** How does anticipated mourning for AI companion loss differ from anticipated mourning for other entities when estimated using participant-level bootstrap inference?

**RQ2:** How sensitive are the estimated differences to alternative statistical methods and defensible sample-selection procedures?

RQ1 is answered for the observable screened cohort. RQ2 is partially answered: inference-method and bootstrap-setting checks were stable, while strict verified-eligibility sensitivity could not be evaluated.

## Contribution and method

The study provides a reproducible secondary analysis of the AI Loss E2 survey with:

- Observable screening and a two-item, 0вЂ“100 anticipated-mourning composite for each of seven entities.
- Six within-record AI-companion-minus-comparator mean differences.
- Participant-level percentile bootstrap intervals (5,000 resamples, seed 42), paired t reference intervals, Holm correction across six tests, and Cohen's dz.
- Sensitivity checks across 54 bootstrap settings, alternative rank-based and complete-block inference, and sequential/vectorized numerical equivalence.
- Aggregate-only reporting, with analytical allowlisting and local handling of participant-level records.

The data flow loads 20 allowlisted fields from the 81-column source, screens 463 records to an observable cohort of 120 records, preserves within-record pairing, and exports aggregate tables and figures. The result is a secondary analysis, not a new survey, causal estimate, or independent replication of the original study.

## Main findings

Condition means are on the original 0вЂ“100 scale. Paired differences are AI companion minus comparator; positive values indicate a higher AI-companion score.

| Comparator | Mean paired difference | Bootstrap 95% CI | Holm-adjusted p | Cohen's dz |
|---|---:|---:|---:|---:|
| App | 9.62 | [4.27, 15.25] | 0.001341 | 0.300 |
| Brand | 17.47 | [11.92, 23.35] | 1.22e-7 | 0.549 |
| Game character | 9.36 | [4.40, 14.70] | 0.000779 | 0.333 |
| Voice assistant | 11.08 | [5.79, 16.52] | 0.000407 | 0.367 |
| Pet | -10.77 | [-15.08, -6.59] | 0.0000154 | -0.447 |
| Car | 11.60 | [6.02, 17.58] | 0.000576 | 0.351 |

All six primary bootstrap intervals excluded zero and all six paired tests remained significant after Holm correction. In the 54 prespecified bootstrap contrast-configuration combinations, all directions were preserved and all intervals excluded zero; interval widths ranged from 8.40 to 11.83 points. The complete-block Friedman test was П‡ВІ(6) = 80.94, p = 2.28 Г— 10вЃ»В№вЃµ. Sequential and bounded-batch vectorized implementations agreed with maximum absolute discrepancy 0.0 across six contrasts at tolerance 1e-12.

![Condition means and paired contrasts](evidence/empirical/figures/condition_means.png)

![Primary paired contrast intervals](evidence/empirical/figures/paired_contrast_forest.png)

## Limitations

- The outcome is anticipated mourning, not experienced bereavement or clinical grief.
- This is an observational secondary analysis.
- The 120 records are not verified to represent 120 unique participants.
- Original participant eligibility and the exact upstream revision are unverified.
- Strict verified-eligibility sensitivity was unavailable because custodian-derived fields were absent.
- The pet two-item composite has low SpearmanвЂ“Brown reliability (0.349); reliability does not establish construct validity.
- No simulation-based interval coverage, power, or Type I error validation was performed.
- Dataset reuse terms, consent compatibility, privacy basis, and institutional ethics status remain unresolved. Researcher-reported instructor confirmation concerns course suitability only and is not formal ethics or data-use approval.
- Results describe the available screened records and do not establish population-wide or causal conclusions.

## Repository map

| Path | Purpose |
|---|---|
| src/analysis/, src/datasets/, src/measurements/, src/reporting/ | Statistical procedures, E2 loading, scoring, and aggregate reporting |
| configs/profiles/ai_loss_e2.yaml | Frozen analysis profile and cohort definitions |
| tests/ | Automated regression and analysis tests |
| data/external/ | Local-only source dataset location and safe manifest template |
| evidence/empirical/ | Curated aggregate tables, metadata, checksums, and figures |
| reports/ieee/final_empirical/ | Imported authoritative final paper PDF |
| submission/ | Empirical response to reviewers and submission index |
| docs/ | Reproducibility, governance, audit, and reviewer-consistency documentation |
| reports/ieee/stage6_empirical/ | Earlier Stage 6.1 manuscript version; historical, not the imported final manuscript |
| reports/ieee/stage6_bootstrap/ | Historical synthetic computational benchmark paper and evidence |

## Installation and tests

The validated runtime is Python 3.11.9 with pinned dependencies in requirements.txt. Docker Desktop with Linux containers is the reference environment.

~~~powershell
docker build -t ai-companion-markers .
docker run --rm -v "$($PWD.Path):/work" -w /work ai-companion-markers python -m pytest -q -rs
~~~

**Latest owner-performed validation:** Docker image build succeeded in 156.5 seconds; pytest reported **69 passed, 0 failed, 0 skipped** in 20.94 seconds; the aggregate evidence verifier matched **16/16 SHA-256 checksums** and confirmed numerical consistency for **7 descriptive summaries, 6 paired contrasts, and 54 sensitivity combinations**. Figure regeneration succeeded with six output files in `results/public_verification/figures`. Earlier test counts below this section in historical reports refer to earlier repository states. These results verify the public aggregate bundle and retained test suite; they do not establish fresh full respondent-level reproduction or independent public-repository verification. Python, pytest, and Jupyter commands for this project are intended to run inside the documented Docker image.

## Dataset preparation and reproduction

The dataset is not included in Git or the Docker build context. An authorized analyst places the supplied E2 CSV at data/external/data.csv, verifies its SHA-256, and reviews the safe manifest template at data/external/ai_loss_e2_manifest.template.json. The locally analyzed file had SHA-256 41d5848a1d27f3b22f02015a21eec14ec09fdcfe8b0002cd3e60b0c046297dbf; exact correspondence to an upstream release remains unverified.

For checksum/internal-consistency review and figure regeneration without the source data, use the quick-start command above. The tests use synthetic fixtures where source data is unnecessary. These checks do not independently recompute inferential results.

After the required local dataset and a correctly completed execution manifest are available, full empirical reproduction uses:

~~~powershell
docker run --rm -v "$($PWD.Path):/work" -w /work ai-companion-markers python -m src.ai_loss_e2_cli --mode empirical --input data/external/data.csv --manifest data/external/approved_manifest.json --output results/ai_loss_e2/reproduced
~~~

This command also generates the three empirical figures under results/ai_loss_e2/reproduced/empirical/figures/. The approved_manifest.json name above is an example path for a locally prepared manifest, not an included approval or a claim that external governance conditions are resolved. The CLI checks the frozen protocol, schema version, dataset checksum, and cohort profile. See the [data governance record](docs/empirical_revision/DATA_GOVERNANCE.md) for scope and limitations.

## Final submission materials

- [Final four-page IEEE paper PDF](reports/ieee/final_empirical/FINAL_PAPER.pdf) вЂ” imported and visually verified.
- The five-slide presentation PDF was visually verified from the supplied local copy, but is intentionally not included in this repository at the researcher's direction.
- [Empirical response to reviewers](submission/RESPONSE_TO_REVIEWERS.docx) вЂ” imported; individual statuses reconciled in the reviewer matrix.
- [Aggregate evidence and figures](evidence/empirical/).
- [Submission index](submission/README.md).

The final Overleaf ZIP, final paper compilation report, editable presentation PPTX, speaker script, defense Q&A, and Stage 6.2 presentation report were not present in the supplied files. The [historical Stage 6.1 Overleaf archive](reports/ieee/stage6_empirical_overleaf.zip) is retained for comparison and is not the final paper source. These items are listed in the submission index and final audit. The presentation PDF was deliberately left outside this repository at the researcher's direction.

## Method and audit notes

- [Methodological justification and frozen analysis plan](docs/empirical_revision/STATISTICAL_ANALYSIS_PLAN.md)
- [Methodological trade-offs and statistical verification](docs/AI_LOSS_E2_STATISTICAL_VERIFICATION.md)
- [Research risks, governance status, and safeguards](docs/empirical_revision/DATA_GOVERNANCE.md)
- [Remediation report and latest reproducibility verification](docs/FINAL_REPRODUCIBILITY_AUDIT.md)
- [Historical Docker procedure and its scope](docs/AI_LOSS_E2_REPRODUCIBILITY.md)
- [Final repository reassessment](docs/AI_LOSS_E2_STAGE7_FINAL_AUDIT.md)

**Historical Stage 9 note:** At that audit, remote synchronization could not be refreshed and a cached `origin/main` ref appeared one commit ahead of local `main`. Current public publication status remains unconfirmed; no independent public-repository verification is claimed here.

## References and attribution

The analysis concerns the AI Loss E2 study. Source materials: [AI Loss repository](https://github.com/Ethical-Intelligence-Lab/ai_loss), including its [E2 analysis script](https://github.com/Ethical-Intelligence-Lab/ai_loss/blob/main/e2_mourning/e2.R). Primary publication: De Freitas et al., вЂњMourning the Loss of AI Companions,вЂќ *Nature Human Behaviour* (2026), DOI [10.1038/s41562-026-02569-3](https://doi.org/10.1038/s41562-026-02569-3).

The repository's code and the third-party study and dataset have distinct authorship and rights. No new repository license is granted here. Aggregate evidence does not grant permission to redistribute the survey dataset.

## Historical research

Earlier synthetic behavioral content-analysis work and the sequential/vectorized bootstrap runtime benchmark remain available for coursework and reproducibility. Their synthetic outcomes and performance measurements are historical/supplementary; they are not the empirical findings summarized above. To repeat the historical synthetic timing benchmark in Docker, use python scripts/reproduce.py full; its CLI also offers quick and --parent PATH options. It creates synthetic workloads and must not be interpreted as survey evidence.

The following request-latency measurements are a separate historical Task 3 experiment, taken from the archived synthetic summary. They are not AI Loss E2 results and use a different workload and unit of observation.

The historical summary is retained here for context. The small paired-comparison JSONL sample is present, but the load-test measurements and derived `data/processed` summary CSVs are not; the displayed table cannot be regenerated from this checkout.

| Implementation | n measured | Errors (rate) | Median (p25вЂ“p75), ms | Median 95% CI, ms | Mean В± SD, ms | p95 (95% CI), ms | p99 (95% CI), ms | Speedup (paired 95% CI) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline (naive row-wise) | 120 | 0 (0.0%) | 1.980 (1.537вЂ“2.625) | [1.800, 2.292] | 2.275 В± 0.942 | 4.329 [3.724, 4.994] | 5.128 [4.346, 5.228] | reference |
| Proposed (vectorized) | 120 | 0 (0.0%) | 27.360 (25.381вЂ“33.576) | [26.602, 28.726] | 30.787 В± 7.519 | 46.142 [40.714, 50.247] | 56.049 [46.620, 58.741] | 0.074Г— [0.069, 0.079] |
